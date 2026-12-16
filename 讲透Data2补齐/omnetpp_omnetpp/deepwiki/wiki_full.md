# Page: OMNeT++ Overview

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

# Page: Getting Started and Installation

# Getting Started and Installation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/README.md](.github/README.md)
- [.gitignore](.gitignore)
- [.opp_shell/flake.lock](.opp_shell/flake.lock)
- [.opp_shell/flake.nix](.opp_shell/flake.nix)
- [Makefile.inc.in](Makefile.inc.in)
- [README](README)
- [configure](configure)
- [configure.in](configure.in)
- [configure.user.dist](configure.user.dist)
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
- [doc/src/installguide/ch-archlinux.rst](doc/src/installguide/ch-archlinux.rst)
- [doc/src/installguide/ch-build-options.rst](doc/src/installguide/ch-build-options.rst)
- [doc/src/installguide/ch-fedora.rst](doc/src/installguide/ch-fedora.rst)
- [doc/src/installguide/ch-generic-unix.rst](doc/src/installguide/ch-generic-unix.rst)
- [doc/src/installguide/ch-intro.rst](doc/src/installguide/ch-intro.rst)
- [doc/src/installguide/ch-macos.rst](doc/src/installguide/ch-macos.rst)
- [doc/src/installguide/ch-nixos.rst](doc/src/installguide/ch-nixos.rst)
- [doc/src/installguide/ch-opensuse.rst](doc/src/installguide/ch-opensuse.rst)
- [doc/src/installguide/ch-redhat.rst](doc/src/installguide/ch-redhat.rst)
- [doc/src/installguide/ch-supported-linux.rst](doc/src/installguide/ch-supported-linux.rst)
- [doc/src/installguide/ch-ubuntu.rst](doc/src/installguide/ch-ubuntu.rst)
- [doc/src/installguide/ch-windows-omnest.rst](doc/src/installguide/ch-windows-omnest.rst)
- [doc/src/installguide/ch-windows-omnetpp.rst](doc/src/installguide/ch-windows-omnetpp.rst)
- [doc/src/installguide/index.rst](doc/src/installguide/index.rst)
- [doc/src/prolog.rst](doc/src/prolog.rst)
- [include/omnetpp.h](include/omnetpp.h)
- [install.sh](install.sh)
- [setenv](setenv)
- [src/cmdenv/Makefile](src/cmdenv/Makefile)
- [src/common/Makefile](src/common/Makefile)
- [src/envir/Makefile](src/envir/Makefile)
- [src/eventlog/Makefile](src/eventlog/Makefile)
- [src/layout/Makefile](src/layout/Makefile)
- [src/nedxml/Makefile](src/nedxml/Makefile)
- [src/qtenv/Makefile](src/qtenv/Makefile)
- [src/scave/Makefile](src/scave/Makefile)
- [src/sim/Makefile](src/sim/Makefile)
- [src/utils/Makefile](src/utils/Makefile)
- [src/utils/flake.lock](src/utils/flake.lock)
- [src/utils/flake.nix](src/utils/flake.nix)
- [src/utils/opp_makemake](src/utils/opp_makemake)
- [ui/org.omnetpp.cdt/src/org/omnetpp/cdt/build/Makefile.TEMPLATE](ui/org.omnetpp.cdt/src/org/omnetpp/cdt/build/Makefile.TEMPLATE)
- [ui/org.omnetpp.doc/.gitignore](ui/org.omnetpp.doc/.gitignore)
- [ui/org.omnetpp.doc/content/toc.xml](ui/org.omnetpp.doc/content/toc.xml)
- [ui/org.omnetpp.doc/plugin.xml](ui/org.omnetpp.doc/plugin.xml)

</details>



This page documents the installation and environment configuration process for OMNeT++. It covers the automated dependency management via `install.sh`, environment activation using `setenv`, platform-specific prerequisites, and the verification of the installation using sample simulations.

## Installation Overview

The OMNeT++ installation process follows a workflow centered around the `configure` script and the `install.sh` utility:
1.  **Prerequisites**: Installing system-level dependencies (compilers, libraries for GUI and 3D visualization) [doc/src/installguide/ch-ubuntu.rst:19-54]().
2.  **Configuration**: Detecting the system environment via the `configure` script and generating `Makefile.inc` [doc/src/installguide/ch-supported-linux.rst:142-150]().
3.  **Compilation**: Building the simulation kernel, user interfaces, and accompanying utilities using the top-level `make` command [doc/src/installguide/ch-supported-linux.rst:164-168]().

### Dependency Management with `install.sh`

The `install.sh` script is the primary tool for preparing a fresh system. It detects the host operating system (Ubuntu, Fedora, RHEL/AlmaLinux, OpenSUSE, Arch) and uses native package managers (`apt`, `dnf`, `zypper`, `pacman`) to install required packages [install.sh:118-195](). It also handles the creation and population of a Python virtual environment (`.venv`) required for analysis tools [install.sh:98-115]().

| Flag | Description |
| :--- | :--- |
| `--no-gui` | Skips dependencies for Qtenv and the IDE (e.g., `qt6-base-dev`, `libwebkit2gtk-4.1-0`) [install.sh:34](). |
| `--no-3d` | Skips OpenSceneGraph dependencies for Qtenv 3D support [install.sh:35](). |
| `--no-build` | Only installs dependencies without running `./configure` and `make` [install.sh:36](). |
| `-y` | Assumes "yes" for all interactive prompts [install.sh:33](). |

**Sources:** [install.sh:17-36](), [install.sh:118-195](), [install.sh:98-115](), [doc/src/installguide/ch-supported-linux.rst:7-17]()

---

## Environment Configuration

OMNeT++ requires specific environment variables to function. These are managed by the `setenv` script, which must be sourced or executed before running build tools [setenv:5-11]().

### The `setenv` Script

The `setenv` script initializes the shell environment. It can be **sourced** to modify the current shell or **executed** to run a specific command in a subshell [setenv:13-18]().

**Key Environment Variables Set:**
*   `PATH`: Includes the `bin` directory for access to `opp_run`, `opp_makemake`, etc. [setenv:154]().
*   `PYTHONPATH`: Includes the `python` directory for result analysis tools [setenv:155]().
*   `OMNETPP_IMAGE_PATH`: Points to the simulation icons and bitmaps [setenv:156]().
*   `__omnetpp_root_dir`: Internal variable used to verify the installation directory [setenv:157]().

#### Logic Flow of `setenv`

The following diagram illustrates how `setenv` handles different platforms and shell states:

**Environment Setup Logic**
```mermaid
graph TD
    "Start"["setenv script called"] --> "Sourced"{"Is Sourced?"}
    "Sourced" -- "Yes" --> "NixCheck"{"Is NixOS?"}
    "Sourced" -- "No" --> "ExecArgs"{"Has Args?"}
    
    "NixCheck" -- "Yes" --> "NixShell"["nix print-dev-env"]
    "NixCheck" -- "No" --> "PythonVenv"["Activate .venv"]
    
    "ExecArgs" -- "No" --> "Error"["Print Error & Exit"]
    "ExecArgs" -- "Yes" --> "ExecNix"{"Is NixOS?"}
    
    "ExecNix" -- "Yes" --> "NixDev"["exec nix develop"]
    "ExecNix" -- "No" --> "SourceAndExec"["source setenv && exec $@"]
    
    "PythonVenv" --> "BrewCheck"{"Is macOS + Brew?"}
    "BrewCheck" -- "Yes" --> "BrewPaths"["Export Brew Path/LDFLAGS"]
    "BrewCheck" -- "No" --> "PathCleanup"["opp_path_cleanup"]
    
    "BrewPaths" --> "PathCleanup"
    "PathCleanup" --> "End"["Environment Ready"]
```
**Sources:** [setenv:58-113](), [setenv:143-162]()

---

## Platform-Specific Instructions

### Linux
`install.sh` supports major distributions including Ubuntu, Fedora, AlmaLinux, RHEL, OpenSUSE, and Arch Linux [install.sh:126-195](). It automates the installation of `clang`, `lld`, `qt6`, and `libxml2`. On Ubuntu, users may need to adjust `ptrace_scope` to allow debugging of simulation processes [doc/src/installguide/ch-ubuntu.rst:96-120]().

### macOS
On macOS, `setenv` relies on **Homebrew** to provide dependencies like `qt@6`, `bison`, `flex`, and `pkg-config` [setenv:104-114]().
*   **Security**: Users must explicitly allow the Terminal to run unsigned code under "Development Tools" in System Preferences [doc/src/installguide/ch-macos.rst:77-89]().
*   **Apple Silicon**: If an `x86_64` package is detected on an `arm64` machine, `setenv` attempts to trigger Rosetta 2 emulation [setenv:169-174]().

### NixOS
NixOS support is provided via Flakes. The `.opp_shell/flake.nix` file defines a reproducible development environment including `devTools` (compilers, `gnumake`), `ideDependencies` (GTK, WebKit), and `runtimeLibs` (Qt6, OpenSceneGraph) [.opp_shell/flake.nix:15-107]().
*   `setenv` detects NixOS and automatically invokes `nix develop` or `nix print-dev-env` [setenv:77-83]().
*   It configures `NIX_LD_LIBRARY_PATH` to ensure unpatched binaries find their runtime dependencies [.opp_shell/flake.nix:119-121]().

**Sources:** [setenv:101-113](), [.opp_shell/flake.nix:1-150](), [doc/src/installguide/ch-ubuntu.rst:96-120](), [doc/src/installguide/ch-macos.rst:77-89]()

---

## Building and Configuration

### The Configuration System
The `configure` script (generated from `configure.in`) detects installed software and writes results to `Makefile.inc` [configure.in:149-155](). Users can customize the build via `configure.user` [configure.in:146-147](). The script performs sanity checks, such as ensuring `setenv` was correctly sourced by verifying `PYTHONPATH` and `PATH` [configure.in:129-135]().

### The Makefile System
The build system uses a recursive make structure. `Makefile.inc.in` serves as the template for platform-specific configurations like `CFLAGS`, `LDFLAGS`, and library suffixes [Makefile.inc.in:137-146](). `opp_makemake` is used to generate project-specific Makefiles by scanning for `.cc`, `.msg`, and `.ned` files [src/utils/opp_makemake:22-54]().

**Build System Entity Mapping**
```mermaid
graph LR
    subgraph "Configuration_Space"
        "C_user"["configure.user"]
        "C_script"["configure script"]
        "M_inc"["Makefile.inc"]
    end

    subgraph "Code_Entity_Space"
        "M_top"["Top-level Makefile"]
        "BASE_LIBS"["src/sim, src/envir, src/common"]
        "SAMPLES_DIR"["samples/aloha, samples/tictoc"]
        "MAKEMAKE"["src/utils/opp_makemake"]
    end

    "C_user" --> "C_script"
    "C_script" --> "M_inc"
    "M_inc" --> "M_top"
    "M_top" -- "make base" --> "BASE_LIBS"
    "M_top" -- "make samples" --> "SAMPLES_DIR"
    "MAKEMAKE" -- "generates" --> "SAMPLES_DIR"
```
**Sources:** [configure.in:146-155](), [Makefile.inc.in:41-65](), [src/utils/opp_makemake:22-54](), [src/sim/Makefile:11-23](), [src/envir/Makefile:11-33]()

---

## Verifying the Installation

After a successful build, the installation can be verified by running the sample simulations.

1.  **Environment Activation**: Ensure the environment is active. Verify the virtual environment by checking if `.venv/bin/activate` exists and is sourced by `setenv` [setenv:69-72]().
2.  **Run a Sample**: The `samples/` directory contains various models. Verification can be done by running a sample from the terminal:
    ```bash
    cd samples/aloha
    ./aloha
    ```
    By default, samples run using the **Qtenv** graphical environment [doc/src/installguide/ch-supported-linux.rst:191-193]().
3.  **Parallel Simulation**: Verification of MPI support can be done if `WITH_PARSIM=yes` was set in `configure.user` and the appropriate MPI libraries were detected [configure.user.dist:111-113]().

**Sources:** [doc/src/installguide/ch-supported-linux.rst:191-193](), [setenv:96-99](), [configure.user.dist:111-113](), [src/sim/Makefile:81-85]()

---

# Page: Sample Simulations and Tutorials

# Sample Simulations and Tutorials

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [misc/gdb/gdbinit](misc/gdb/gdbinit)
- [misc/gdb/gdbinit.py](misc/gdb/gdbinit.py)
- [misc/gdb/libstdcxx/v6/printers.py](misc/gdb/libstdcxx/v6/printers.py)
- [misc/gdb/omnetpp/__init__.py](misc/gdb/omnetpp/__init__.py)
- [misc/gdb/omnetpp/printers.py](misc/gdb/omnetpp/printers.py)
- [python/omnetpp/llmtool/__init__.py](python/omnetpp/llmtool/__init__.py)
- [python/omnetpp/llmtool/__main__.py](python/omnetpp/llmtool/__main__.py)
- [python/omnetpp/llmtool/cpp-coding-guidelines.txt](python/omnetpp/llmtool/cpp-coding-guidelines.txt)
- [python/omnetpp/llmtool/cpp-improve.txt](python/omnetpp/llmtool/cpp-improve.txt)
- [python/omnetpp/llmtool/llmtool.py](python/omnetpp/llmtool/llmtool.py)
- [python/omnetpp/llmtool/patch-format.txt](python/omnetpp/llmtool/patch-format.txt)
- [releng/misc/tag-changelogs](releng/misc/tag-changelogs)
- [releng/misc/update-changelogs](releng/misc/update-changelogs)
- [samples/aloha/Host.cc](samples/aloha/Host.cc)
- [samples/aloha/Host.h](samples/aloha/Host.h)
- [samples/aloha/Host.ned](samples/aloha/Host.ned)
- [samples/aloha/Server.cc](samples/aloha/Server.cc)
- [samples/aloha/Server.h](samples/aloha/Server.h)
- [samples/aloha/Server.ned](samples/aloha/Server.ned)
- [samples/cqn/omnetpp.ini](samples/cqn/omnetpp.ini)
- [samples/embedding/model/AbstractFifo.h](samples/embedding/model/AbstractFifo.h)
- [samples/embedding/model/Source.cc](samples/embedding/model/Source.cc)
- [samples/embedding2/model/Host.h](samples/embedding2/model/Host.h)
- [samples/embedding2/model/Server.h](samples/embedding2/model/Server.h)
- [samples/fifo/AbstractFifo.h](samples/fifo/AbstractFifo.h)
- [samples/histograms/Histograms.cc](samples/histograms/Histograms.cc)
- [samples/histograms/Histograms.ned](samples/histograms/Histograms.ned)
- [samples/histograms/README.txt](samples/histograms/README.txt)
- [samples/histograms/omnetpp.ini](samples/histograms/omnetpp.ini)
- [samples/neddemo/MeshNetwork.ned](samples/neddemo/MeshNetwork.ned)
- [samples/neddemo/omnetpp.ini](samples/neddemo/omnetpp.ini)
- [samples/osg-earth/ChannelController.cc](samples/osg-earth/ChannelController.cc)
- [samples/osg-earth/ChannelController.h](samples/osg-earth/ChannelController.h)
- [samples/osg-earth/ChannelController.ned](samples/osg-earth/ChannelController.ned)
- [samples/osg-earth/MobileNode.cc](samples/osg-earth/MobileNode.cc)
- [samples/osg-earth/MobileNode.h](samples/osg-earth/MobileNode.h)
- [samples/osg-earth/MobileNode.ned](samples/osg-earth/MobileNode.ned)
- [samples/osg-earth/OsgEarthNet.ned](samples/osg-earth/OsgEarthNet.ned)
- [samples/osg-earth/OsgEarthScene.cc](samples/osg-earth/OsgEarthScene.cc)
- [samples/osg-earth/OsgEarthScene.h](samples/osg-earth/OsgEarthScene.h)
- [samples/osg-earth/README.txt](samples/osg-earth/README.txt)
- [samples/osg-earth/RambleNode.cc](samples/osg-earth/RambleNode.cc)
- [samples/osg-earth/RambleNode.h](samples/osg-earth/RambleNode.h)
- [samples/osg-earth/RambleNode.ned](samples/osg-earth/RambleNode.ned)
- [samples/osg-earth/WaypointTrackerNode.cc](samples/osg-earth/WaypointTrackerNode.cc)
- [samples/osg-earth/WaypointTrackerNode.h](samples/osg-earth/WaypointTrackerNode.h)
- [samples/osg-earth/boston.earth](samples/osg-earth/boston.earth)
- [samples/osg-earth/cow.osgb](samples/osg-earth/cow.osgb)
- [samples/osg-earth/omnetpp.ini](samples/osg-earth/omnetpp.ini)
- [samples/osg-indoor/Person.cc](samples/osg-indoor/Person.cc)
- [samples/osg-indoor/Person.h](samples/osg-indoor/Person.h)
- [samples/osg-indoor/README.txt](samples/osg-indoor/README.txt)
- [samples/osg-indoor/omnetpp.ini](samples/osg-indoor/omnetpp.ini)
- [samples/osg-intro/OsgIntro.ned](samples/osg-intro/OsgIntro.ned)
- [samples/osg-intro/OsgScene.cc](samples/osg-intro/OsgScene.cc)
- [samples/osg-intro/README.txt](samples/osg-intro/README.txt)
- [samples/osg-intro/omnetpp.ini](samples/osg-intro/omnetpp.ini)
- [samples/osg-intro/openstreetmap.earth](samples/osg-intro/openstreetmap.earth)
- [samples/osg-intro/openstreetmap_flat.earth](samples/osg-intro/openstreetmap_flat.earth)
- [samples/osg-intro/readymap.earth](samples/osg-intro/readymap.earth)
- [samples/osg-satellites/ChannelController.cc](samples/osg-satellites/ChannelController.cc)
- [samples/osg-satellites/ChannelController.h](samples/osg-satellites/ChannelController.h)
- [samples/osg-satellites/ChannelController.ned](samples/osg-satellites/ChannelController.ned)
- [samples/osg-satellites/Clock.cc](samples/osg-satellites/Clock.cc)
- [samples/osg-satellites/Clock.ned](samples/osg-satellites/Clock.ned)
- [samples/osg-satellites/GroundStation.cc](samples/osg-satellites/GroundStation.cc)
- [samples/osg-satellites/GroundStation.h](samples/osg-satellites/GroundStation.h)
- [samples/osg-satellites/GroundStation.ned](samples/osg-satellites/GroundStation.ned)
- [samples/osg-satellites/OsgEarthNet.ned](samples/osg-satellites/OsgEarthNet.ned)
- [samples/osg-satellites/OsgEarthScene.cc](samples/osg-satellites/OsgEarthScene.cc)
- [samples/osg-satellites/OsgEarthScene.h](samples/osg-satellites/OsgEarthScene.h)
- [samples/osg-satellites/OsgEarthScene.ned](samples/osg-satellites/OsgEarthScene.ned)
- [samples/osg-satellites/README.txt](samples/osg-satellites/README.txt)
- [samples/osg-satellites/Satellite.cc](samples/osg-satellites/Satellite.cc)
- [samples/osg-satellites/Satellite.h](samples/osg-satellites/Satellite.h)
- [samples/osg-satellites/Satellite.ned](samples/osg-satellites/Satellite.ned)
- [samples/osg-satellites/earth.jpg](samples/osg-satellites/earth.jpg)
- [samples/osg-satellites/makefrag](samples/osg-satellites/makefrag)
- [samples/osg-satellites/omnetpp.ini](samples/osg-satellites/omnetpp.ini)
- [samples/osg-satellites/simple.earth](samples/osg-satellites/simple.earth)
- [samples/routing/node/Routing.cc](samples/routing/node/Routing.cc)
- [samples/routing/omnetpp.ini](samples/routing/omnetpp.ini)
- [samples/wiredphy/omnetpp.ini](samples/wiredphy/omnetpp.ini)
- [test/anim/figureapi/TestBase.cc](test/anim/figureapi/TestBase.cc)
- [test/anim/figureapi/TestBase.h](test/anim/figureapi/TestBase.h)
- [test/core/cHistogram_infinity_1.test](test/core/cHistogram_infinity_1.test)
- [test/core/cHistogram_infinity_2.test](test/core/cHistogram_infinity_2.test)
- [test/fingerprint/samples.csv](test/fingerprint/samples.csv)
- [test/fingerprint/tests.csv](test/fingerprint/tests.csv)
- [ui/org.omnetpp.doc/content/samples/samples.html](ui/org.omnetpp.doc/content/samples/samples.html)

</details>



OMNeT++ bundles a variety of sample simulations designed to serve as both a testing ground for the framework and a primary learning resource for users. These samples range from basic "Hello World" style tutorials to complex demonstrations of 3D visualization, parallel simulation, and advanced statistical analysis.

## Overview of Bundled Samples

The samples demonstrate specific features of the simulation kernel, the NED language, and the visualization capabilities of the Qtenv and Cmdenv interfaces. They are often referenced in the Simulation Manual to provide concrete implementations of theoretical concepts like discrete event loops, hierarchical modules, and message passing [ui/org.omnetpp.doc/content/samples/samples.html:29-32]().

| Sample | Key Concepts Demonstrated | Manual Relation |
| :--- | :--- | :--- |
| **TicToc** | Basic discrete event simulation, `cSimpleModule`, `cMessage`, gates, and connections. | Ch. "Simple Modules" (Basics) [ui/org.omnetpp.doc/content/samples/samples.html:36-41]() |
| **Aloha** | Statistical collection, collision modeling, parameter studies, and `cCanvas` animation [samples/aloha/Host.cc:16-62](). | Ch. "Result Recording" [ui/org.omnetpp.doc/content/samples/samples.html:166-171]() |
| **Fifo / CQN** | Queuing theory, single-server queues, and closed queuing networks. | Ch. "Configuring Simulations" [ui/org.omnetpp.doc/content/samples/samples.html:96-98](), [ui/org.omnetpp.doc/content/samples/samples.html:109-111]() |
| **Routing** | Network layer protocols, shortest path calculation using `cTopology`. | Ch. "Simulation Library" (Topology) [ui/org.omnetpp.doc/content/samples/samples.html:200-202]() |
| **OSG Demos** | 3D visualization using OpenSceneGraph and osgEarth [samples/osg-satellites/Satellite.cc:12-30](). | Ch. "Canvas and Graphics" [ui/org.omnetpp.doc/content/samples/samples.html:211-213]() |
| **Histograms** | Density estimation using `cHistogram` and other objects [samples/histograms/Histograms.cc:20-25](). | Ch. "Result Recording" [ui/org.omnetpp.doc/content/samples/samples.html:69-72]() |
| **NED Demo** | Topology generation (mesh, star, grid) using NED patterns. | Ch. "The NED Language" [ui/org.omnetpp.doc/content/samples/samples.html:54-57]() |

Sources: [ui/org.omnetpp.doc/content/samples/samples.html:29-32](), [samples/aloha/Host.cc:16-62](), [ui/org.omnetpp.doc/content/samples/samples.html:36-41](), [ui/org.omnetpp.doc/content/samples/samples.html:166-171](), [ui/org.omnetpp.doc/content/samples/samples.html:96-98](), [ui/org.omnetpp.doc/content/samples/samples.html:109-111](), [ui/org.omnetpp.doc/content/samples/samples.html:200-202](), [samples/osg-satellites/Satellite.cc:12-30](), [ui/org.omnetpp.doc/content/samples/samples.html:211-213](), [samples/histograms/Histograms.cc:20-25](), [ui/org.omnetpp.doc/content/samples/samples.html:69-72](), [ui/org.omnetpp.doc/content/samples/samples.html:54-57]()

---

## 2D and 3D Visualization Samples

OMNeT++ provides extensive APIs for visualizing simulation state. The samples demonstrate two primary modes: the 2D Canvas API and the 3D OSG/osgEarth integration.

### Canvas API (2D)
The `aloha` sample demonstrates the use of `cCanvas` and `cFigure` objects to visualize radio propagation. `Host.cc` uses `cRingFigure` and `cOvalFigure` to represent expanding transmission rings [samples/aloha/Host.cc:135-155](). These figures are updated in `refreshDisplay()` based on simulation time and propagation speed [samples/aloha/Host.cc:166-174]().

### OSG and osgEarth (3D)
The `osg-satellites` and `osg-earth` samples demonstrate 3D visualization by wrapping an OpenSceneGraph scene within a `cOsgCanvas` [samples/osg-earth/OsgEarthScene.cc:54-66]().

*   **`osg-earth`**: Shows `MobileNode` objects moving across geospatial data. It uses `osgEarth::GeoTransform` to position models using longitude/latitude [samples/osg-earth/MobileNode.cc:63-68](). It also demonstrates "trails" using `osgEarth::Annotation::FeatureNode` [samples/osg-earth/MobileNode.cc:126-131]().
*   **`osg-satellites`**: Implements orbital mechanics. Satellites are positioned via `osgEarth::GeoTransform` [samples/osg-satellites/Satellite.cc:98-105]() and orbits are drawn using `osg::Geometry` [samples/osg-satellites/Satellite.cc:132-150](). It uses a `ChannelController` to manage line-of-sight (LOS) connections [samples/osg-satellites/ChannelController.cc:91-113]().

#### 3D Visualization Implementation
The following diagram illustrates how simulation entities map to the OpenSceneGraph (OSG) nodes used for rendering.

**Diagram: Mapping Simulation Components to 3D OSG Entities**
```mermaid
graph TD
    subgraph "Code Entity Space (C++ / NED / OSG)"
        A["OsgEarthNet (samples/osg-earth/OsgEarthNet.ned)"] --> B["OsgEarthScene (samples/osg-earth/OsgEarthScene.cc)"]
        B --> C["MapNode (osgEarth::MapNode)"]
        D["Satellite (samples/osg-satellites/Satellite.ned)"] --> E["modelURL (satellite.osgb)"]
        D --> F["geoTransform (osgEarth::GeoTransform)"]
        G["GroundStation (samples/osg-satellites/GroundStation.cc)"] --> H["modelURL (dishlow.osgb)"]
        J["cOsgCanvas (src/sim/cosgcanvas.h)"] --> K["setScene(osg::Node*)"]
    end

    subgraph "Natural Language / Simulation Space"
        I["3D Geospatial Environment"]
        L["Orbital Satellite"]
        M["Terrestrial Ground Station"]
    end

    C -.-> I
    E -.-> L
    F -.-> L
    H -.-> M
    K -.-> I
```
Sources: [samples/aloha/Host.cc:135-155](), [samples/aloha/Host.cc:166-174](), [samples/osg-earth/OsgEarthScene.cc:54-66](), [samples/osg-earth/MobileNode.cc:63-68](), [samples/osg-earth/MobileNode.cc:126-131](), [samples/osg-satellites/Satellite.cc:98-105](), [samples/osg-satellites/Satellite.cc:132-150](), [samples/osg-satellites/ChannelController.cc:91-113](), [samples/osg-satellites/Satellite.ned](), [samples/osg-satellites/GroundStation.cc](), [samples/osg-earth/OsgEarthNet.ned](), [samples/osg-earth/OsgEarthScene.cc]()

---

## Result Analysis and Statistics Samples

The `aloha` and `histograms` samples demonstrate how to collect and analyze data using signals and statistics.

### Statistical Collection
In `Server.cc` (Aloha), the simulation records collisions and successful receptions using the `emit()` function on registered signals [samples/aloha/Server.cc:34-40]().
*   **`collisionSignal`**: Emits a `cTimestampedValue` when a collision occurs [samples/aloha/Server.cc:64-65]().
*   **`receiveSignal`**: Records successful packet reception durations [samples/aloha/Server.cc:58-60]().

### Histogram Strategies
The `histograms` sample exercises different estimation strategies. It demonstrates the density estimation and histogram classes (such as `cHistogram`, `cKSplit`) by generating random numbers and feeding them into various density estimation objects [samples/histograms/Histograms.cc:20-25]().

**Diagram: Data Flow from Simple Module to Results**
```mermaid
sequenceDiagram
    participant M as "Server::handleMessage() (samples/aloha/Server.cc)"
    participant K as "cComponent::emit(simsignal_t, long)"
    participant R as "cResultRecorder (src/sim/)"
    participant F as "Output Files (.vec/.sca)"

    M->>K: "emit(collisionSignal, 1)"
    K->>R: "fire(component, timestamp, value)"
    R->>F: "recordScalar() / recordVector()"
```
Sources: [samples/aloha/Server.cc:34-40](), [samples/aloha/Server.cc:64-65](), [samples/aloha/Server.cc:58-60](), [samples/histograms/Histograms.cc:20-25](), [samples/aloha/Server.cc:48-114](), [samples/aloha/Server.h:10-40]()

---

## Contributed Utilities and Misc

The `misc/` directory and other subfolders contain helper tools for debugging and result processing.

### GDB and LLDB Helpers
OMNeT++ provides Python scripts for GDB/LLDB to enable pretty-printing of complex framework types.
*   **GDB Pretty Printers**: Located in `misc/gdb/`, these scripts format `SimTime` and `cObject` hierarchies into human-readable strings during debugging sessions [misc/gdb/gdbinit.py:33-39]().
*   **Implementation**: `SimTimePrinter` converts internal 64-bit integer values and scale exponents into decimal strings [misc/gdb/omnetpp/printers.py:68-80](). `cObjectPrinter` uses GDB's `parse_and_eval` to call `getFullPath()` and `str()` on the debugged process [misc/gdb/omnetpp/printers.py:84-148]().

### LLM Tools
The `llmtool` is a Python utility for using Large Language Models to proofread, improve, or generate documentation (neddoc) for NED and C++ files within the project [python/omnetpp/llmtool/llmtool.py:98-108]().

### Embedding and Extension Examples
The `embedding` sample demonstrates how to use OMNeT++ as a library within another C++ application, covering `cSimulation` setup and event loop orchestration [ui/org.omnetpp.doc/content/samples/samples.html:240-242](). The `plugin-exts` section covers extending the framework with custom schedulers or result managers [ui/org.omnetpp.doc/content/samples/samples.html:245-247]().

Sources: [misc/gdb/gdbinit.py:33-39](), [misc/gdb/omnetpp/printers.py:68-80](), [misc/gdb/omnetpp/printers.py:84-148](), [python/omnetpp/llmtool/llmtool.py:98-108](), [ui/org.omnetpp.doc/content/samples/samples.html:240-242](), [ui/org.omnetpp.doc/content/samples/samples.html:245-247]()

---

## Running the Samples

Samples are configured via `omnetpp.ini` files which contain sections like `[General]` and `[Config <name>]` [samples/aloha/omnetpp.ini:1-3](), [samples/cqn/omnetpp.ini:1-3](), [samples/histograms/omnetpp.ini:1-3](), [samples/neddemo/omnetpp.ini:1-3](), [samples/osg-earth/omnetpp.ini:1-3](), [samples/osg-indoor/omnetpp.ini:1-3](), [samples/osg-intro/omnetpp.ini:1-3](), [samples/osg-satellites/omnetpp.ini:1-3](), [samples/routing/omnetpp.ini:1-3](), [samples/wiredphy/omnetpp.ini:1-3]().

1.  **Configuration**: Configurations define network setups, parameters, and limits (e.g., `sim-time-limit`, `cpu-time-limit`) [samples/osg-satellites/omnetpp.ini:4-5]().
2.  **Execution**:
    *   **Executable**: Compiled samples like `aloha` can be run directly from their respective directories, e.g., `./aloha -f omnetpp.ini -c PureAloha1 -r 0` [test/fingerprint/samples.csv:3]().
    *   **Shared Library**: Samples can be loaded via `opp_run -l <library>` [ui/org.omnetpp.doc/content/samples/samples.html:125-126]().
    *   **User Interface**: Explicitly select via `-u Qtenv` (GUI) or `-u Cmdenv` (CLI) [samples/osg-satellites/omnetpp.ini:2]().
3.  **Testing**: The `opp_test` tool can be used to run regression tests on samples by comparing simulation logs against `.test` file patterns. The `test/fingerprint/samples.csv` and `test/fingerprint/tests.csv` files list various sample configurations and their expected fingerprints for automated testing [test/fingerprint/samples.csv:1-51](), [test/fingerprint/tests.csv:1-25]().

Sources: [samples/aloha/omnetpp.ini:1-3](), [samples/cqn/omnetpp.ini:1-3](), [samples/histograms/omnetpp.ini:1-3](), [samples/neddemo/omnetpp.ini:1-3](), [samples/osg-earth/omnetpp.ini:1-3](), [samples/osg-indoor/omnetpp.ini:1-3](), [samples/osg-intro/omnetpp.ini:1-3](), [samples/osg-satellites/omnetpp.ini:1-3](), [samples/routing/omnetpp.ini:1-3](), [samples/wiredphy/omnetpp.ini:1-3](), [samples/osg-satellites/omnetpp.ini:4-5](), [test/fingerprint/samples.csv:3](), [ui/org.omnetpp.doc/content/samples/samples.html:125-126](), [samples/osg-satellites/omnetpp.ini:2](), [test/fingerprint/samples.csv:1-51](), [test/fingerprint/tests.csv:1-25]()

---

# Page: Core Simulation Framework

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

# Page: Simulation Kernel and Environment

# Simulation Kernel and Environment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [include/omnetpp/cboolparimpl.h](include/omnetpp/cboolparimpl.h)
- [include/omnetpp/ccommbuffer.h](include/omnetpp/ccommbuffer.h)
- [include/omnetpp/cdoubleparimpl.h](include/omnetpp/cdoubleparimpl.h)
- [include/omnetpp/cdynamicexpression.h](include/omnetpp/cdynamicexpression.h)
- [include/omnetpp/cenvir.h](include/omnetpp/cenvir.h)
- [include/omnetpp/cevent.h](include/omnetpp/cevent.h)
- [include/omnetpp/ceventheap.h](include/omnetpp/ceventheap.h)
- [include/omnetpp/cexception.h](include/omnetpp/cexception.h)
- [include/omnetpp/cexpression.h](include/omnetpp/cexpression.h)
- [include/omnetpp/cfingerprint.h](include/omnetpp/cfingerprint.h)
- [include/omnetpp/cfutureeventset.h](include/omnetpp/cfutureeventset.h)
- [include/omnetpp/chasher.h](include/omnetpp/chasher.h)
- [include/omnetpp/cintparimpl.h](include/omnetpp/cintparimpl.h)
- [include/omnetpp/clifecyclelistener.h](include/omnetpp/clifecyclelistener.h)
- [include/omnetpp/clog.h](include/omnetpp/clog.h)
- [include/omnetpp/cmessage.h](include/omnetpp/cmessage.h)
- [include/omnetpp/cnedfunction.h](include/omnetpp/cnedfunction.h)
- [include/omnetpp/cnullenvir.h](include/omnetpp/cnullenvir.h)
- [include/omnetpp/cobjectparimpl.h](include/omnetpp/cobjectparimpl.h)
- [include/omnetpp/cpacket.h](include/omnetpp/cpacket.h)
- [include/omnetpp/cpar.h](include/omnetpp/cpar.h)
- [include/omnetpp/cparimpl.h](include/omnetpp/cparimpl.h)
- [include/omnetpp/csimulation.h](include/omnetpp/csimulation.h)
- [include/omnetpp/cstringparimpl.h](include/omnetpp/cstringparimpl.h)
- [include/omnetpp/cvalue.h](include/omnetpp/cvalue.h)
- [include/omnetpp/cxmlparimpl.h](include/omnetpp/cxmlparimpl.h)
- [include/omnetpp/errmsg.h](include/omnetpp/errmsg.h)
- [include/omnetpp/platdep/intlimits.h](include/omnetpp/platdep/intlimits.h)
- [include/omnetpp/simtime.h](include/omnetpp/simtime.h)
- [include/omnetpp/simtimemath.h](include/omnetpp/simtimemath.h)
- [include/omnetpp/simutil.h](include/omnetpp/simutil.h)
- [samples/dyna/Client.cc](samples/dyna/Client.cc)
- [src/cmdenv/cmdenv.cc](src/cmdenv/cmdenv.cc)
- [src/cmdenv/cmdenv.h](src/cmdenv/cmdenv.h)
- [src/common/expression.cc](src/common/expression.cc)
- [src/common/expression.h](src/common/expression.h)
- [src/common/expression.lex](src/common/expression.lex)
- [src/common/expression.y](src/common/expression.y)
- [src/common/exprnode.cc](src/common/exprnode.cc)
- [src/common/exprnode.h](src/common/exprnode.h)
- [src/common/exprnodes.cc](src/common/exprnodes.cc)
- [src/common/exprnodes.h](src/common/exprnodes.h)
- [src/common/exprvalue.cc](src/common/exprvalue.cc)
- [src/common/exprvalue.h](src/common/exprvalue.h)
- [src/common/intutil.cc](src/common/intutil.cc)
- [src/common/intutil.h](src/common/intutil.h)
- [src/envir/envirbase.cc](src/envir/envirbase.cc)
- [src/envir/envirbase.h](src/envir/envirbase.h)
- [src/envir/evmain.cc](src/envir/evmain.cc)
- [src/envir/logformatter.cc](src/envir/logformatter.cc)
- [src/envir/logformatter.h](src/envir/logformatter.h)
- [src/envir/main.cc](src/envir/main.cc)
- [src/envir/startup.cc](src/envir/startup.cc)
- [src/sim/cboolparimpl.cc](src/sim/cboolparimpl.cc)
- [src/sim/cdoubleparimpl.cc](src/sim/cdoubleparimpl.cc)
- [src/sim/cdynamicexpression.cc](src/sim/cdynamicexpression.cc)
- [src/sim/cenvir.cc](src/sim/cenvir.cc)
- [src/sim/cevent.cc](src/sim/cevent.cc)
- [src/sim/ceventheap.cc](src/sim/ceventheap.cc)
- [src/sim/cexception.cc](src/sim/cexception.cc)
- [src/sim/cfingerprint.cc](src/sim/cfingerprint.cc)
- [src/sim/chasher.cc](src/sim/chasher.cc)
- [src/sim/cintparimpl.cc](src/sim/cintparimpl.cc)
- [src/sim/clifecyclelistener.cc](src/sim/clifecyclelistener.cc)
- [src/sim/clog.cc](src/sim/clog.cc)
- [src/sim/cmessage.cc](src/sim/cmessage.cc)
- [src/sim/cnedfunction.cc](src/sim/cnedfunction.cc)
- [src/sim/cobjectparimpl.cc](src/sim/cobjectparimpl.cc)
- [src/sim/cpacket.cc](src/sim/cpacket.cc)
- [src/sim/cpar.cc](src/sim/cpar.cc)
- [src/sim/cparimpl.cc](src/sim/cparimpl.cc)
- [src/sim/csimulation.cc](src/sim/csimulation.cc)
- [src/sim/cstringparimpl.cc](src/sim/cstringparimpl.cc)
- [src/sim/cvalue.cc](src/sim/cvalue.cc)
- [src/sim/cxmlparimpl.cc](src/sim/cxmlparimpl.cc)
- [src/sim/errmsg.cc](src/sim/errmsg.cc)
- [src/sim/expressionfilter.cc](src/sim/expressionfilter.cc)
- [src/sim/nedfunctions.cc](src/sim/nedfunctions.cc)
- [src/sim/nedsupport.cc](src/sim/nedsupport.cc)
- [src/sim/nedsupport.h](src/sim/nedsupport.h)
- [src/sim/simtime.cc](src/sim/simtime.cc)
- [src/sim/simtimemath.cc](src/sim/simtimemath.cc)
- [src/sim/util.cc](src/sim/util.cc)
- [test/common/intutil_1.test](test/common/intutil_1.test)
- [test/common/makefrag](test/common/makefrag)
- [test/core/NED_gatesize_1.test](test/core/NED_gatesize_1.test)
- [test/core/NED_randompars_1.test](test/core/NED_randompars_1.test)
- [test/core/SimTime_1.test](test/core/SimTime_1.test)
- [test/core/SimTime_2.test](test/core/SimTime_2.test)
- [test/core/SimTime_3.test](test/core/SimTime_3.test)
- [test/core/SimTime_6.test](test/core/SimTime_6.test)
- [test/core/SimTime_7.test](test/core/SimTime_7.test)
- [test/core/SimTime_ctor_1.test](test/core/SimTime_ctor_1.test)
- [test/core/SimTime_div_1.test](test/core/SimTime_div_1.test)
- [test/core/SimTime_inUnit_1.test](test/core/SimTime_inUnit_1.test)
- [test/core/SimTime_n1.test](test/core/SimTime_n1.test)
- [test/core/SimTime_preciseDiv_1.test](test/core/SimTime_preciseDiv_1.test)
- [test/core/SimTime_ttoa_1.test](test/core/SimTime_ttoa_1.test)
- [test/core/SimTime_ustr_1.test](test/core/SimTime_ustr_1.test)
- [test/core/c++-int64.test](test/core/c++-int64.test)
- [test/core/c++-intcasts.test](test/core/c++-intcasts.test)
- [test/core/c++-intlimits.test](test/core/c++-intlimits.test)
- [test/core/cGate_getters_1.test](test/core/cGate_getters_1.test)
- [test/core/cHasher_2.test](test/core/cHasher_2.test)
- [test/core/cLog_14.test](test/core/cLog_14.test)
- [test/core/cLog_15.test](test/core/cLog_15.test)
- [test/core/cModule_gates_1.test](test/core/cModule_gates_1.test)
- [test/core/cModule_gates_2.test](test/core/cModule_gates_2.test)
- [test/core/cPacket_refcounting_1.test](test/core/cPacket_refcounting_1.test)
- [test/core/cRuntimeError_fmt_1.test](test/core/cRuntimeError_fmt_1.test)
- [test/core/cStringTokenizer_1.test](test/core/cStringTokenizer_1.test)
- [test/core/cValue_formatQuantity_1.test](test/core/cValue_formatQuantity_1.test)
- [test/core/cValue_getBestUnit_1.test](test/core/cValue_getBestUnit_1.test)
- [test/core/cmdenv_simtimelimit_3.test](test/core/cmdenv_simtimelimit_3.test)
- [test/core/ev_out_1.test](test/core/ev_out_1.test)
- [test/core/simutil_1.test](test/core/simutil_1.test)
- [ui/org.omnetpp.main/about.properties](ui/org.omnetpp.main/about.properties)
- [ui/org.omnetpp.main/plugin.properties](ui/org.omnetpp.main/plugin.properties)

</details>



## Purpose and Scope

This page describes the core simulation kernel (`cSimulation`) and environment layer (`cEnvir`, `EnvirBase`) that together orchestrate discrete event simulation execution in OMNeT++. The simulation kernel manages the event loop, component lifecycle, and simulation time, while the environment provides configuration, user interfaces, logging, and result recording.

## Architecture Overview

The simulation kernel and environment work together through a well-defined interface. The kernel is UI-independent, delegating all system-level tasks (I/O, configuration, result collection) to the environment implementation.

Title: Simulation Architecture Overview
```mermaid
graph TB
    subgraph "Simulation Kernel (src/sim)"
        cSimulation["cSimulation<br/>Main orchestrator"]
        FES["cFutureEventSet<br/>Event queue"]
        Scheduler["cScheduler<br/>Event selection"]
    end
    
    subgraph "Environment Interface (include/omnetpp)"
        cEnvir["cEnvir<br/>Abstract interface"]
    end
    
    subgraph "Environment Implementations (src/envir, src/cmdenv)"
        EnvirBase["EnvirBase<br/>Common implementation"]
        Cmdenv["Cmdenv<br/>Command-line UI"]
        Qtenv["Qtenv<br/>Graphical UI"]
    end
    
    subgraph "Components (src/sim)"
        SystemModule["System Module<br/>Network root"]
        Components["Modules & Channels"]
    end
    
    cSimulation --> FES
    cSimulation --> Scheduler
    cSimulation --> cEnvir
    cSimulation --> SystemModule
    SystemModule --> Components
    
    cEnvir <|.. EnvirBase
    EnvirBase <|-- Cmdenv
    EnvirBase <|-- Qtenv
    
    EnvirBase -.->|configures| cSimulation
    EnvirBase -.->|creates| SystemModule
```
Sources: [src/sim/csimulation.cc:116-130](), [src/envir/envirbase.h:123-188](), [src/cmdenv/cmdenv.cc:57-83]()

## The Simulation Kernel (cSimulation)

The `cSimulation` class is the central orchestrator that manages simulation execution. It maintains the component registry, the future event set (FES), and controls simulation time progression.

### Key Responsibilities

| Responsibility | Implementation |
|---------------|----------------|
| Component Registry | Maps IDs to `cComponent` instances [src/sim/csimulation.cc:116-125]() |
| Event Queue Management | Owns and delegates to `cFutureEventSet` (FES) [src/sim/csimulation.cc:127-127]() |
| Event Execution | Implemented via `executeEvent()` and `doRun()` [src/sim/csimulation.cc:580-650]() |
| Simulation Time | Tracks `simTime()` and `eventNumber()` via `SimTime` [src/sim/csimulation.h:100-101]() |
| Network Lifecycle | Coordinates setup via `setupNetwork()` and `deleteNetwork()` [src/sim/csimulation.cc:138-144]() |

### Event Loop

The core event processing loop retrieves events from the FES and dispatches them to the appropriate components.

Title: Event Loop Data Flow
```mermaid
sequenceDiagram
    participant Envir as "Environment (EnvirBase)"
    participant Sim as "cSimulation"
    participant FES as "cFutureEventSet"
    participant Scheduler as "cScheduler"
    participant Module as "cSimpleModule"
    
    Envir->>Sim: "executeEvent()"
    loop "Until simulation end"
        Sim->>Scheduler: "takeNextEvent()"
        Scheduler->>FES: "removeFirst()"
        FES-->>Scheduler: "event"
        Scheduler-->>Sim: "event"
        Note over Sim: "Update simTime()"
        Sim->>Module: "executeEvent(event)"
        Note over Module: "May schedule new events"
        Sim->>Envir: "simulationEvent(event)"
        Note over Envir: "Logging, eventlog"
    end
```
Sources: [src/sim/csimulation.cc:580-650](), [src/sim/csimulation.cc:125-129]()

## The Environment Layer (cEnvir)

The environment layer provides an abstraction between the simulation kernel and the user interface, configuration system, and I/O operations.

### cEnvir Interface
The `cEnvir` abstract class defines the interface that the simulation kernel uses to interact with the system [include/omnetpp/cenvir.h:75-200]().

*   **Configuration**: Accesses settings via `cConfiguration` [include/omnetpp/cenvir.h:48-49]().
*   **Result Recording**: Provides hooks for recording scalars and vectors via `outScalarManager` and `outvectorManager` [src/envir/envirbase.h:157-158]().
*   **Lifecycle Callbacks**: Receives notifications like `componentInitBegin()` and `simulationEvent()` [include/omnetpp/cenvir.h:126-135]().

### EnvirBase Implementation
`EnvirBase` provides a common base implementation shared by both Cmdenv and Qtenv, managing critical infrastructure like RNGs and output managers.

Title: EnvirBase Resource Management
```mermaid
graph TB
    subgraph "EnvirBase (src/envir/envirbase.h)"
        Config["Configuration Management"]
        RNG["RNG Setup & Mapping"]
        Results["Result File Managers"]
        Lifecycle["Lifecycle Listeners"]
    end
    
    subgraph "Managed Entities"
        ConfigEx["cConfigurationEx (src/envir/envirbase.h:126)"]
        VectorMgr["cIOutputVectorManager (src/envir/envirbase.h:157)"]
        ScalarMgr["cIOutputScalarManager (src/envir/envirbase.h:158)"]
        EventlogMgr["cIEventlogManager (src/envir/envirbase.h:156)"]
        SnapshotMgr["cISnapshotManager (src/envir/envirbase.h:159)"]
    end
    
    Config --> ConfigEx
    Results --> VectorMgr
    Results --> ScalarMgr
    Results --> EventlogMgr
    Results --> SnapshotMgr
```
Sources: [src/envir/envirbase.h:123-172](), [src/envir/envirbase.cc:140-147]()

## Simulation Lifecycle

The simulation lifecycle progresses through distinct phases, orchestrated by `EnvirBase` and `cSimulation`.

### Lifecycle Phases

1.  **Setup**: Coordinated by `setupUserInterface()`. It reads configuration, loads libraries via `CFGID_LOAD_LIBS`, and initializes global lists [src/envir/startup.cc:53-163]().
2.  **Network Building**: `cSimulation::setupNetwork()` instantiates the system module and submodules [src/sim/csimulation.cc:138-138]().
3.  **Initialization**: Components are initialized via `initialize()`. OMNeT++ supports multi-stage initialization tracked by `simulationStage` [src/sim/csimulation.cc:123-123]().
4.  **Run**: The event loop executes events until a termination condition is met (time limit, empty FES, or `cTerminationException`) [src/sim/csimulation.cc:580-650]().
5.  **Finish**: Successful simulations call `finish()` on all components to record final statistics [src/sim/csimulation.cc:138-144]().
6.  **Cleanup**: `deleteNetwork()` destroys all modules and channels, followed by environment shutdown [src/sim/csimulation.cc:138-144]().

Sources: [src/sim/csimulation.cc:131-144](), [src/envir/envirbase.cc:191-192](), [src/envir/startup.cc:96-163]()

## Event Scheduling and Time

### cFutureEventSet (FES)
The FES stores events scheduled for the future. The default implementation is `cEventHeap`, which uses a binary heap [src/sim/csimulation.cc:127-127](). It can be swapped via the `futureeventset-class` configuration [src/envir/envirbase.cc:147-147]().

### SimTime
Simulation time uses a 64-bit fixed-point representation (`int64_t` raw value) with a global resolution (scale exponent) [src/sim/simtime.cc:31-35]().
*   **Precision**: Set via `SimTime::setScaleExp()`, ranging from 0 (seconds) to -18 (attoseconds) [src/sim/simtime.cc:67-81]().
*   **Overflow Protection**: Arithmetic operations like `checkedAdd` and `checkedSub` detect integer overflows [include/omnetpp/simtime.h:126-140]().

Sources: [src/sim/simtime.cc:25-81](), [src/sim/csimulation.cc:127-128](), [include/omnetpp/simtime.h:66-150]()

## Logging and Exception Handling

### Logging (cLog and LogFormatter)
OMNeT++ provides a logging framework that supports log levels and prefix formatting.
*   **cLog**: The main entry point for logging (e.g., `EV << "message"`) [include/omnetpp/clog.h:28-40]().
*   **LogFormatter**: `EnvirBase` uses `LogFormatter` to apply prefixes based on format strings like `[%l]\t` (log level) or `%J` (source component) [src/envir/envirbase.h:142-148](), [src/envir/logformatter.cc:122-153]().

### Exception Handling (cException)
The kernel uses `cException` and its subclasses for error reporting.
*   **cRuntimeError**: Used for fatal simulation errors [src/sim/cexception.cc:91-105]().
*   **cTerminationException**: Thrown when a simulation reaches a legitimate end (e.g., time limit or empty FES) [src/sim/csimulation.cc:89-89]().

Sources: [src/sim/clog.cc:22-40](), [src/sim/cexception.cc:91-105](), [src/envir/envirbase.h:142-148](), [src/envir/logformatter.cc:30-102]()

## Expression Engine

OMNeT++ includes a powerful expression engine used for NED parameters and dynamic calculations.

### cDynamicExpression and cValue
*   **cValue**: A variant type representing values (int, double, string, bool, pointer) with optional units [src/sim/cvalue.cc:25-50]().
*   **cDynamicExpression**: Encapsulates a compiled expression tree that can be evaluated at runtime [src/sim/cdynamicexpression.cc:64-66](). It uses an internal `Expression` object from `common/expression.h` to manage the AST and evaluation logic [src/sim/cdynamicexpression.cc:73-75]().
*   **AST and Evaluation**: The engine uses an Abstract Syntax Tree (AST) represented by `Expression::AstNode` [src/common/expression.cc:34-65](). It supports constant folding via `performConstantFolding` [src/common/expression.cc:178-183]().

### NED Functions
Functions defined in NED (e.g., `acos()`, `pow()`, `fmod()`) are registered via `Define_NED_Function` and implemented in C++ [src/sim/nedfunctions.cc:49-55](). These functions are integrated into the expression engine via `NedFunctionTranslator` [src/sim/cdynamicexpression.cc:97-98]().

Sources: [src/sim/cdynamicexpression.cc:43-174](), [src/sim/cvalue.cc:25-50](), [src/common/expression.cc:34-183](), [src/sim/nedfunctions.cc:61-124]()

## Environment Implementations

### Cmdenv (Command-line Interface)
Cmdenv is optimized for batch execution and performance. It supports "Express Mode" which minimizes console output [src/cmdenv/cmdenv.cc:72-72]().
*   **Configuration**: Uses `cmdenv-config-name` and `cmdenv-runs-to-execute` [src/cmdenv/cmdenv.cc:65-66]().
*   **Status Updates**: Periodically prints progress and performance data in express mode via `doStatusUpdate()` [src/cmdenv/cmdenv.cc:80-83]().

### Qtenv (Graphical Interface)
Qtenv provides runtime visualization and inspection. It integrates with the kernel via the `cEnvir` interface, allowing users to watch message flow and inspect component states.

Sources: [src/cmdenv/cmdenv.cc:63-83](), [src/envir/envirbase.h:123-124](), [src/cmdenv/cmdenv.h:59-132]()

---

# Page: Component Model (cModule, cChannel, cMessage)

# Component Model (cModule, cChannel, cMessage)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [include/omnetpp/carray.h](include/omnetpp/carray.h)
- [include/omnetpp/cchannel.h](include/omnetpp/cchannel.h)
- [include/omnetpp/cclassdescriptor.h](include/omnetpp/cclassdescriptor.h)
- [include/omnetpp/ccomponent.h](include/omnetpp/ccomponent.h)
- [include/omnetpp/cdataratechannel.h](include/omnetpp/cdataratechannel.h)
- [include/omnetpp/cdelaychannel.h](include/omnetpp/cdelaychannel.h)
- [include/omnetpp/cdisplaystring.h](include/omnetpp/cdisplaystring.h)
- [include/omnetpp/cdynamicdescriptor.h](include/omnetpp/cdynamicdescriptor.h)
- [include/omnetpp/cenum.h](include/omnetpp/cenum.h)
- [include/omnetpp/cevent.h](include/omnetpp/cevent.h)
- [include/omnetpp/ceventheap.h](include/omnetpp/ceventheap.h)
- [include/omnetpp/cfsm.h](include/omnetpp/cfsm.h)
- [include/omnetpp/cfutureeventset.h](include/omnetpp/cfutureeventset.h)
- [include/omnetpp/cgate.h](include/omnetpp/cgate.h)
- [include/omnetpp/clifecyclelistener.h](include/omnetpp/clifecyclelistener.h)
- [include/omnetpp/cmatchexpression.h](include/omnetpp/cmatchexpression.h)
- [include/omnetpp/cmessage.h](include/omnetpp/cmessage.h)
- [include/omnetpp/cmessageprinter.h](include/omnetpp/cmessageprinter.h)
- [include/omnetpp/cmodule.h](include/omnetpp/cmodule.h)
- [include/omnetpp/cmsgpar.h](include/omnetpp/cmsgpar.h)
- [include/omnetpp/cnamedobject.h](include/omnetpp/cnamedobject.h)
- [include/omnetpp/cobject.h](include/omnetpp/cobject.h)
- [include/omnetpp/coutvector.h](include/omnetpp/coutvector.h)
- [include/omnetpp/cownedobject.h](include/omnetpp/cownedobject.h)
- [include/omnetpp/cpacket.h](include/omnetpp/cpacket.h)
- [include/omnetpp/cpacketqueue.h](include/omnetpp/cpacketqueue.h)
- [include/omnetpp/cpatternmatcher.h](include/omnetpp/cpatternmatcher.h)
- [include/omnetpp/cqueue.h](include/omnetpp/cqueue.h)
- [include/omnetpp/crandom.h](include/omnetpp/crandom.h)
- [include/omnetpp/cregistrationlist.h](include/omnetpp/cregistrationlist.h)
- [include/omnetpp/csimplemodule.h](include/omnetpp/csimplemodule.h)
- [include/omnetpp/csoftowner.h](include/omnetpp/csoftowner.h)
- [include/omnetpp/cstringtokenizer.h](include/omnetpp/cstringtokenizer.h)
- [include/omnetpp/ctopology.h](include/omnetpp/ctopology.h)
- [include/omnetpp/cvaluearray.h](include/omnetpp/cvaluearray.h)
- [include/omnetpp/cvaluecontainer.h](include/omnetpp/cvaluecontainer.h)
- [include/omnetpp/cvalueholder.h](include/omnetpp/cvalueholder.h)
- [include/omnetpp/cvaluemap.h](include/omnetpp/cvaluemap.h)
- [include/omnetpp/cwatch.h](include/omnetpp/cwatch.h)
- [include/omnetpp/distrib.h](include/omnetpp/distrib.h)
- [include/omnetpp/index.h](include/omnetpp/index.h)
- [include/omnetpp/regmacros.h](include/omnetpp/regmacros.h)
- [samples/queueinglib/Fork.cc](samples/queueinglib/Fork.cc)
- [samples/queueinglib/Fork.h](samples/queueinglib/Fork.h)
- [samples/queueinglib/Join.h](samples/queueinglib/Join.h)
- [src/common/matchexpression.cc](src/common/matchexpression.cc)
- [src/common/matchexpression.h](src/common/matchexpression.h)
- [src/common/matchexpression.y](src/common/matchexpression.y)
- [src/common/matchexpressionlexer.cc](src/common/matchexpressionlexer.cc)
- [src/common/matchexpressionlexer.h](src/common/matchexpressionlexer.h)
- [src/common/patternmatcher.cc](src/common/patternmatcher.cc)
- [src/common/patternmatcher.h](src/common/patternmatcher.h)
- [src/envir/matchablefield.cc](src/envir/matchablefield.cc)
- [src/envir/matchablefield.h](src/envir/matchablefield.h)
- [src/envir/matchableobject.cc](src/envir/matchableobject.cc)
- [src/envir/matchableobject.h](src/envir/matchableobject.h)
- [src/envir/objectprinter.cc](src/envir/objectprinter.cc)
- [src/nedxml/opp_msgc](src/nedxml/opp_msgc)
- [src/sim/carray.cc](src/sim/carray.cc)
- [src/sim/cchannel.cc](src/sim/cchannel.cc)
- [src/sim/cclassdescriptor.cc](src/sim/cclassdescriptor.cc)
- [src/sim/ccomponent.cc](src/sim/ccomponent.cc)
- [src/sim/ccomponenttype.cc](src/sim/ccomponenttype.cc)
- [src/sim/cdataratechannel.cc](src/sim/cdataratechannel.cc)
- [src/sim/cdelaychannel.cc](src/sim/cdelaychannel.cc)
- [src/sim/cdisplaystring.cc](src/sim/cdisplaystring.cc)
- [src/sim/cdynamicdescriptor.cc](src/sim/cdynamicdescriptor.cc)
- [src/sim/cenum.cc](src/sim/cenum.cc)
- [src/sim/cevent.cc](src/sim/cevent.cc)
- [src/sim/ceventheap.cc](src/sim/ceventheap.cc)
- [src/sim/cfsm.cc](src/sim/cfsm.cc)
- [src/sim/cgate.cc](src/sim/cgate.cc)
- [src/sim/clifecyclelistener.cc](src/sim/clifecyclelistener.cc)
- [src/sim/cmatchexpression.cc](src/sim/cmatchexpression.cc)
- [src/sim/cmessage.cc](src/sim/cmessage.cc)
- [src/sim/cmodule.cc](src/sim/cmodule.cc)
- [src/sim/cmsgpar.cc](src/sim/cmsgpar.cc)
- [src/sim/cnamedobject.cc](src/sim/cnamedobject.cc)
- [src/sim/cobject.cc](src/sim/cobject.cc)
- [src/sim/cobjectfactory.cc](src/sim/cobjectfactory.cc)
- [src/sim/coutvector.cc](src/sim/coutvector.cc)
- [src/sim/cownedobject.cc](src/sim/cownedobject.cc)
- [src/sim/cpacket.cc](src/sim/cpacket.cc)
- [src/sim/cpacketqueue.cc](src/sim/cpacketqueue.cc)
- [src/sim/cpatternmatcher.cc](src/sim/cpatternmatcher.cc)
- [src/sim/cproperties.cc](src/sim/cproperties.cc)
- [src/sim/cqueue.cc](src/sim/cqueue.cc)
- [src/sim/crandom.cc](src/sim/crandom.cc)
- [src/sim/cregistrationlist.cc](src/sim/cregistrationlist.cc)
- [src/sim/csimplemodule.cc](src/sim/csimplemodule.cc)
- [src/sim/csoftowner.cc](src/sim/csoftowner.cc)
- [src/sim/cstringtokenizer.cc](src/sim/cstringtokenizer.cc)
- [src/sim/ctopology.cc](src/sim/ctopology.cc)
- [src/sim/cvaluearray.cc](src/sim/cvaluearray.cc)
- [src/sim/cvaluecontainer.cc](src/sim/cvaluecontainer.cc)
- [src/sim/cvalueholder.cc](src/sim/cvalueholder.cc)
- [src/sim/cvaluemap.cc](src/sim/cvaluemap.cc)
- [src/sim/cwatch.cc](src/sim/cwatch.cc)
- [src/sim/distrib.cc](src/sim/distrib.cc)
- [test/anim/refreshdisplay/RobustnessTest.ned](test/anim/refreshdisplay/RobustnessTest.ned)
- [test/anim/refreshdisplay/RobustnessTester.cc](test/anim/refreshdisplay/RobustnessTester.cc)
- [test/anim/refreshdisplay/SimtimeFigure.cc](test/anim/refreshdisplay/SimtimeFigure.cc)
- [test/anim/refreshdisplay/SimtimeFigure.h](test/anim/refreshdisplay/SimtimeFigure.h)
- [test/anim/refreshdisplay/omnetpp.ini](test/anim/refreshdisplay/omnetpp.ini)
- [test/common/patternmatcher_1.test](test/common/patternmatcher_1.test)
- [test/core/cFigure_raiseAbove_1.test](test/core/cFigure_raiseAbove_1.test)
- [test/core/cModule_msg_ownership_1.test](test/core/cModule_msg_ownership_1.test)
- [test/core/cPacketQueue_1.test](test/core/cPacketQueue_1.test)
- [test/core/cStringTokenizer_2.test](test/core/cStringTokenizer_2.test)
- [test/core/distrib_wrongparams_1.test](test/core/distrib_wrongparams_1.test)
- [test/core/figure_create_1.test](test/core/figure_create_1.test)
- [test/core/figure_create_2.test](test/core/figure_create_2.test)
- [test/core/figure_create_n1.test](test/core/figure_create_n1.test)
- [test/core/msg_enum_1.test](test/core/msg_enum_1.test)
- [test/core/msg_sizetype_1.test](test/core/msg_sizetype_1.test)

</details>



This page documents the hierarchical component model of OMNeT++, which defines how simulation models are structured using modules, channels, gates, and messages. The model is implemented via a C++ class hierarchy rooted in `cComponent`, providing a standardized framework for building modular, discrete event simulations.

## Core Component Class Hierarchy

The OMNeT++ simulation kernel uses a strictly defined class hierarchy to manage the simulation entities. `cComponent` serves as the common base for both modules and channels.

Title: OMNeT++ Core Component Hierarchy
```mermaid
classDiagram
    class "cObject" {
        +getName()
        +getFullPath()
    }
    class "cOwnedObject" {
        +getOwner()
    }
    class "cSoftOwner" {
        +forEachChild(v)
    }
    class "cComponent" {
        -cComponentType* componentType
        -cPar* parArray
        +initialize()
        +finish()
        +handleParameterChange()
        +emit(signalID, value)
    }
    class "cModule" {
        -cGate** gates
        +isSimple()
        +getParentModule()
        +getSubmodule()
        +deleteModule()
    }
    class "cSimpleModule" {
        +handleMessage(msg)
        +activity()
        +scheduleAt(time, msg)
        +send(msg, gateName)
    }
    class "cChannel" {
        +processMessage(msg, options, t)
        +isTransmissionChannel()
    }
    class "cDatarateChannel" {
        -double datarate
        -simtime_t delay
        +calculateDuration(msg)
    }

    "cObject" <|-- "cOwnedObject"
    "cOwnedObject" <|-- "cSoftOwner"
    "cSoftOwner" <|-- "cComponent"
    "cComponent" <|-- "cModule"
    "cComponent" <|-- "cChannel"
    "cModule" <|-- "cSimpleModule"
    "cChannel" <|-- "cDatarateChannel"
```
Sources: [include/omnetpp/ccomponent.h:50-63](), [include/omnetpp/cmodule.h:48-49](), [src/sim/ccomponent.cc:74-92](), [src/sim/cmodule.cc:54-59]()

### Key Classes and Roles
*   **cComponent**: Provides the foundation for parameters (`cPar`), signals, and lifecycle methods (`initialize`/`finish`). [src/sim/ccomponent.cc:74-92]()
*   **cModule**: Represents a structural unit. Compound modules are instances of `cModule` that contain submodules, while simple modules derive from `cSimpleModule`. [src/sim/cmodule.cc:54-59]()
*   **cSimpleModule**: The active element where user code resides. It implements behavior via `handleMessage()` (event-driven) or `activity()` (coroutine-based via `cCoroutine`). [src/sim/csimplemodule.cc:84-88](), [src/sim/csimplemodule.cc:89-132]()
*   **cChannel**: Models the medium between gates. It can perform message processing, such as adding delay or modeling bit errors. [src/sim/cchannel.cc:32-35]()
*   **cGate**: Connection points on modules. Gates are linked via `nextGate` and `prevGate` pointers to form paths for `cMessage` objects. [src/sim/cgate.cc:153-186]()

## Module Hierarchy and Navigation

OMNeT++ models are strictly hierarchical. Every simulation has one **System Module** (the root), which is managed by `cSimulation`. [src/sim/ccomponent.cc:208-211]()

### Navigation and Iteration
The framework provides specialized iterators to traverse the module tree without exposing internal data structures.

| Iterator | Purpose | File Reference |
| :--- | :--- | :--- |
| `cModule::SubmoduleIterator` | Iterates through submodules of a compound module. | [include/omnetpp/cmodule.h:148-210]() |
| `cModule::GateIterator` | Iterates through all gates (input and output) of a module. | [include/omnetpp/cmodule.h:67-115]() |
| `cModule::ChannelIterator` | Walks through channels contained within a module's connections. | [include/omnetpp/cmodule.h:227-230]() |

### Path Resolution
Modules can be located using string paths (e.g., `".submodule[2].gate"`) via `getModuleByPath()`. [src/sim/ccomponent.cc:213-216]()

## Component Lifecycle

The lifecycle of a component is managed by the simulation kernel and involves several distinct stages, from construction to deletion.

Title: Component Lifecycle States
```mermaid
stateDiagram-v2
    [*] --> Created : "Constructor"
    Created --> Built : "buildInside() (NED)"
    Built --> Initializing : "callInitialize()"
    Initializing --> Initialized : "Stage N complete"
    Initialized --> Running : "handleMessage()"
    Running --> Finishing : "callFinish()"
    Finishing --> Deleting : "deleteModule()"
    Deleting --> [*] : "Destructor"
```
Sources: [src/sim/ccomponent.cc:149-159](), [src/sim/cmodule.cc:99-115]()

### Initialization Stages
Components support multi-stage initialization to resolve inter-module dependencies. A module tracks this via `lastCompletedInitStage`. The kernel calls `initialize()` for every component in the network for stage 0, then stage 1, and so on. [src/sim/ccomponent.cc:81-82](), [src/sim/ccomponent.cc:149-153]()

### Deletion Mechanism
Modules must never be deleted using the C++ `delete` operator directly. Instead, `deleteModule()` must be called. This ensures that:
1.  **Recursive Deletion**: All submodules are recursively deleted via `doDeleteModule()`. [src/sim/cmodule.cc:137-145]()
2.  **Safe Disconnection**: Connections and gates are safely disconnected before the module object is destroyed. [src/sim/cmodule.cc:130-134]()
3.  **Registry Cleanup**: The module is removed from the simulation's component registry via `deregisterComponent`. [src/sim/ccomponent.cc:100-101]()

## Communication: Messages and Packets

Communication between modules occurs primarily via message passing, managed by the Future Event Set (FES).

### cMessage and cPacket
*   **cMessage**: The basic unit of discrete events. It contains metadata like `messageId`, `messageKind`, and `creationTime`. [src/sim/cmessage.cc:48-55]()
*   **cPacket**: A subclass of `cMessage` that adds networking-specific fields like bit length for transmission modeling. [src/sim/cpacket.cc:32-40]()

### Data Flow via Gates and Channels
When a message is sent via `send()`, it traverses a chain of gates and channels. `cDatarateChannel` specifically models transmission duration and propagation delay.

Title: Message Delivery Data Flow
```mermaid
sequenceDiagram
    participant SM as "cSimpleModule"
    participant G_OUT as "cGate (Output)"
    participant CH as "cDatarateChannel"
    participant G_IN as "cGate (Input)"
    participant DEST as "cSimpleModule (Dest)"

    SM->>G_OUT: "send(msg)"
    G_OUT->>CH: "processMessage(msg, options, t)"
    Note over CH: "calculateDuration(msg)"
    CH->>G_IN: "result.delay = delay"
    G_IN->>DEST: "arrival"
    Note over DEST: "handleMessage(msg)"
```
Sources: [src/sim/csimplemodule.cc:89-132](), [src/sim/cdataratechannel.cc:145-175](), [src/sim/cgate.cc:153-186]()

### Send Options
The `SendOptions` struct allows specifying various parameters for message transmission, such as `sendDelay`, `propagationDelay`, and `duration`. It also supports transmission updates for ongoing transmissions, which is crucial for modeling dynamic network conditions like preemption. [include/omnetpp/csimplemodule.h:82-155]()

Title: SendOptions Configuration
```mermaid
graph TD
    A[SendOptions] --> B{after(delay)}
    A --> C{propagationDelay(delay)}
    A --> D{duration(duration)}
    A --> E{transmissionId(txid)}
    A --> F{finishTx(txid)}
    A --> G{updateTx(txid)}
    F --> H[isUpdate=true, remainingDuration=SIMTIME_ZERO]
    G --> I[isUpdate=true, remainingDuration=DURATION_UNSPEC]
    E --> J[transmissionId_ = txid]
    B --> K[sendDelay = delay]
    C --> L[propagationDelay_ = delay]
    D --> M[duration_ = duration]
```
Sources: [include/omnetpp/csimplemodule.h:82-155]()

## Parameters and Expressions

Components are configured using `cPar` objects, which represent NED parameters. [src/sim/ccomponent.h:87-89]()

*   **Implementations**: Parameters use specialized implementation classes like `cIntParImpl`, `cDoubleParImpl`, `cObjectParImpl`, and `cXMLParImpl`. [src/sim/ccomponent.cc:29-30](), [src/sim/ccomponenttype.cc:29-30]()
*   **Evaluation**: Parameters can store constants or expressions via `cDynamicExpression`. [src/sim/cdynamicexpression.cc:157-173]()
*   **NED Functions**: Expressions can invoke NED functions registered via `Define_NED_Function`. [src/sim/nedfunctions.cc:49-55]()
*   **Ownership**: Object parameters ensure they manage the lifecycle of the objects they hold. [src/sim/ccomponent.cc:106-107]()

## Signals and Listeners

Signals provide a loose-coupling mechanism for statistics collection and model monitoring.

*   **Registration**: Signals are registered as `simsignal_t` (an integer ID) via `registerSignal()`. [src/sim/ccomponent.cc:58-59]()
*   **Emission**: Components call `emit()` to broadcast data to listeners. [src/sim/ccomponent.cc:156-158]()
*   **Listening**: Classes implementing `cIListener` subscribe to signals. The kernel manages a `signalTable` per component to track these subscriptions. [include/omnetpp/ccomponent.h:113-114]()

## Display Strings and Canvas

The visual representation of components in GUIs is controlled by `cDisplayString` and the `cCanvas` API.

*   **cDisplayString**: Stored as a `cDisplayString` object which parses tag-based strings (e.g., icon, position). [src/sim/ccomponent.cc:86-86]()
*   **cCanvas and cFigure**: Every module has a canvas (`cCanvas`) accessible via `getCanvas()`. It contains a hierarchy of `cFigure` objects for 2D drawing. [include/omnetpp/cmodule.h:31-31]()
*   **Refresh**: The `refreshDisplay()` method is called by the UI to allow modules to update their visual state or figures. [src/sim/ccomponent.cc:167-171]()

## Utility Containers and Introspection

The kernel provides specialized containers and introspection tools to manage simulation data and facilitate UI interaction.

### Utility Containers
*   **cQueue**: A queue for `cObject` items, often used for packet buffers. [include/omnetpp/cqueue.h:35-40]()
*   **cTopology**: A utility class for discovering network topology and calculating shortest paths. [src/sim/cmodule.cc:710-715]() (Note: Reference to usage in module context)
*   **cArray**: A dynamic array for storing `cObject` pointers. [src/sim/cmodule.cc:30-30]()
*   **cValueArray / cValueMap**: Containers for `cValue` objects, used in dynamic expressions and NED function arguments. [src/sim/cvaluearray.cc:20-25](), [src/sim/cvaluemap.cc:20-25]()

### Introspection (cWatch and cClassDescriptor)
*   **cWatch**: Allows exposing C++ variables to GUI inspectors. [include/omnetpp/cwatch.h:35-40]()
*   **cClassDescriptor**: Provides reflective metadata about C++ classes, used by inspectors to expose kernel classes to the UI. [src/sim/cclassdescriptor.cc:25-30]()

Sources:
- [src/sim/ccomponent.cc:74-170]()
- [src/sim/cmodule.cc:54-192]()
- [src/sim/csimplemodule.cc:84-175]()
- [src/sim/cdataratechannel.cc:145-175]()
- [include/omnetpp/ccomponent.h:50-142]()
- [include/omnetpp/cmodule.h:48-240]()
- [src/sim/cgate.cc:153-186]()
- [src/sim/cmessage.cc:48-55]()
- [src/sim/cpacket.cc:32-40]()
- [src/sim/cclassdescriptor.cc:25-30]()
- [src/sim/cvaluearray.cc:20-25]()
- [src/sim/cvaluemap.cc:20-25]()
- [src/sim/cdynamicexpression.cc:157-173]()
- [src/sim/nedfunctions.cc:49-55]()
- [include/omnetpp/csimplemodule.h:82-155]()
- [include/omnetpp/cqueue.h:35-40]()
- [include/omnetpp/cwatch.h:35-40]()

---

# Page: Canvas and Graphics API (cFigure)

# Canvas and Graphics API (cFigure)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [doc/src/manual/appendix-display-strings.tex](doc/src/manual/appendix-display-strings.tex)
- [doc/src/manual/ch-graphics.tex](doc/src/manual/ch-graphics.tex)
- [include/omnetpp/ccanvas.h](include/omnetpp/ccanvas.h)
- [include/omnetpp/cosgcanvas.h](include/omnetpp/cosgcanvas.h)
- [include/omnetpp/osgutil.h](include/omnetpp/osgutil.h)
- [src/qtenv/modulelayouter.cc](src/qtenv/modulelayouter.cc)
- [src/qtenv/modulelayouter.h](src/qtenv/modulelayouter.h)
- [src/qtenv/osgcanvasinspector.cc](src/qtenv/osgcanvasinspector.cc)
- [src/qtenv/osgcanvasinspector.h](src/qtenv/osgcanvasinspector.h)
- [src/sim/ccanvas.cc](src/sim/ccanvas.cc)
- [src/sim/cosgcanvas.cc](src/sim/cosgcanvas.cc)
- [src/sim/sim_std.msg](src/sim/sim_std.msg)
- [test/anim/canvas/ArrangeFigures.cc](test/anim/canvas/ArrangeFigures.cc)
- [test/anim/canvas/CanvasTest.ned](test/anim/canvas/CanvasTest.ned)
- [test/anim/canvas/Icon.ned](test/anim/canvas/Icon.ned)
- [test/anim/canvas/TextHalo.ned](test/anim/canvas/TextHalo.ned)
- [test/anim/canvas/TextUtf8.ned](test/anim/canvas/TextUtf8.ned)
- [ui/org.omnetpp.common.core/src/org/omnetpp/common/displaymodel/IDisplayString.java](ui/org.omnetpp.common.core/src/org/omnetpp/common/displaymodel/IDisplayString.java)
- [ui/org.omnetpp.common.core/src/org/omnetpp/common/util/EnumSpec.java](ui/org.omnetpp.common.core/src/org/omnetpp/common/util/EnumSpec.java)
- [ui/org.omnetpp.common/src/org/omnetpp/common/editor/text/NedCompletionHelper.java](ui/org.omnetpp.common/src/org/omnetpp/common/editor/text/NedCompletionHelper.java)
- [ui/org.omnetpp.common/src/org/omnetpp/common/properties/EnumComboboxPropertyDescriptor.java](ui/org.omnetpp.common/src/org/omnetpp/common/properties/EnumComboboxPropertyDescriptor.java)
- [ui/org.omnetpp.figures/src/org/omnetpp/figures/CompoundModuleFigure.java](ui/org.omnetpp.figures/src/org/omnetpp/figures/CompoundModuleFigure.java)
- [ui/org.omnetpp.figures/src/org/omnetpp/figures/ConnectionFigure.java](ui/org.omnetpp.figures/src/org/omnetpp/figures/ConnectionFigure.java)
- [ui/org.omnetpp.figures/src/org/omnetpp/figures/ConnectionKindFigure.java](ui/org.omnetpp.figures/src/org/omnetpp/figures/ConnectionKindFigure.java)
- [ui/org.omnetpp.figures/src/org/omnetpp/figures/SubmoduleFigure.java](ui/org.omnetpp.figures/src/org/omnetpp/figures/SubmoduleFigure.java)
- [ui/org.omnetpp.figures/src/org/omnetpp/figures/layout/CompoundModuleLayout.java](ui/org.omnetpp.figures/src/org/omnetpp/figures/layout/CompoundModuleLayout.java)
- [ui/org.omnetpp.figures/src/org/omnetpp/figures/layout/ISubmoduleConstraint.java](ui/org.omnetpp.figures/src/org/omnetpp/figures/layout/ISubmoduleConstraint.java)
- [ui/org.omnetpp.figures/src/org/omnetpp/figures/layout/VectorArrangementParameters.java](ui/org.omnetpp.figures/src/org/omnetpp/figures/layout/VectorArrangementParameters.java)
- [ui/org.omnetpp.ned.editor/src/org/omnetpp/ned/editor/graph/actions/TogglePinAction.java](ui/org.omnetpp.ned.editor/src/org/omnetpp/ned/editor/graph/actions/TogglePinAction.java)
- [ui/org.omnetpp.ned.editor/src/org/omnetpp/ned/editor/graph/commands/SetConstraintCommand.java](ui/org.omnetpp.ned.editor/src/org/omnetpp/ned/editor/graph/commands/SetConstraintCommand.java)
- [ui/org.omnetpp.ned.editor/src/org/omnetpp/ned/editor/graph/dialogs/PropertiesDialog.java](ui/org.omnetpp.ned.editor/src/org/omnetpp/ned/editor/graph/dialogs/PropertiesDialog.java)
- [ui/org.omnetpp.ned.editor/src/org/omnetpp/ned/editor/graph/figures/ModuleTypeFigure.java](ui/org.omnetpp.ned.editor/src/org/omnetpp/ned/editor/graph/figures/ModuleTypeFigure.java)
- [ui/org.omnetpp.ned.editor/src/org/omnetpp/ned/editor/graph/figures/NedIconFigure.java](ui/org.omnetpp.ned.editor/src/org/omnetpp/ned/editor/graph/figures/NedIconFigure.java)
- [ui/org.omnetpp.ned.editor/src/org/omnetpp/ned/editor/text/assist/NedCompletionProcessor.java](ui/org.omnetpp.ned.editor/src/org/omnetpp/ned/editor/text/assist/NedCompletionProcessor.java)
- [ui/org.omnetpp.ned.model/src/org/omnetpp/ned/model/DisplayString.java](ui/org.omnetpp.ned.model/src/org/omnetpp/ned/model/DisplayString.java)

</details>



## Purpose and Scope

This page documents the **Canvas and Graphics API**, OMNeT++'s 2D drawing API for creating interactive visualizations within simulation models. The API centers on the `cCanvas` class (drawing surface) and `cFigure` class hierarchy (graphical objects). Using this API, simulation modules can display lines, curves, polygons, images, text, and other graphical elements on the canvas alongside the standard network visualization in Qtenv. [include/omnetpp/ccanvas.h:38-59]()

Figures can be specified declaratively in NED files using `@figure` properties, or created and manipulated programmatically at runtime in C++ code. Every module has its own default canvas accessible via `cModule::getCanvas()`, and additional canvases can be created as needed. [src/sim/ccanvas.cc:144](), [include/omnetpp/ccanvas.h:2250-2260]()

This page also covers the 3D visualization capabilities provided by `cOsgCanvas`, which wraps OpenSceneGraph (OSG) for geospatial and high-fidelity 3D rendering. [include/omnetpp/cosgcanvas.h:42-50]()

---

## System Architecture

The canvas API sits between the simulation model code and the Qtenv rendering backend, providing a data-driven graphics system. Figures are essentially data storage classes; actual rendering is performed by the UI backend (e.g., `FigureRenderer` classes in Qtenv). [include/omnetpp/ccanvas.h:54-55]()

**Canvas API Architecture and Data Flow**

```mermaid
graph TB
    subgraph "Simulation_Model_Layer"
        ModuleCode["cModule / cSimpleModule"]
        RefreshDisplay["refreshDisplay() override"]
        NEDFile["NED File @figure properties"]
    end
    
    subgraph "Canvas_API_Layer"
        Canvas["cCanvas getCanvas()"]
        RootFigure["cGroupFigure getRootFigure()"]
        FigureTypes["cFigure subclasses cLineFigure, cRectangleFigure, cTextFigure, cImageFigure, etc."]
        FigureFactory["Figure Factory figureFactories map"]
        OsgCanvas["cOsgCanvas getOsgCanvas()"]
    end
    
    subgraph "Qtenv_Rendering_Backend"
        FigureRenderer["FigureRenderer system"]
        DisplayUpdate["DisplayUpdateController"]
        OsgViewer["Qtenv OSG Viewer"]
    end
    
    ModuleCode -->|"getCanvas()"| Canvas
    ModuleCode -->|"getOsgCanvas()"| OsgCanvas
    ModuleCode -->|"addFigure()"| RootFigure
    RefreshDisplay -->|"setText(), setPosition(), etc"| FigureTypes
    NEDFile -->|"parsed at init"| FigureFactory
    FigureFactory -->|"creates"| FigureTypes
    Canvas -->|"contains"| RootFigure
    RootFigure -->|"parent of"| FigureTypes
    DisplayUpdate -->|"invokes before render"| RefreshDisplay
    FigureRenderer -->|"reads"| FigureTypes
    OsgCanvas -->|"wraps osg::Node"| OsgViewer
```

**Sources:** [include/omnetpp/ccanvas.h:38-60](), [src/sim/ccanvas.cc:1-55](), [src/sim/ccanvas.cc:144-145](), [include/omnetpp/cosgcanvas.h:42-50]()

---

## Core Classes

The canvas system is built around a small set of core classes:

| Class | Purpose | Key Characteristics |
|-------|---------|---------------------|
| `cCanvas` | Container for 2D figures | Every module has one; manages a figure tree starting from a root figure. [include/omnetpp/ccanvas.h:2250-2260]() |
| `cFigure` | Abstract base for all figures | Provides common properties: visibility, transform, tags, tooltip, and Z-index. [include/omnetpp/ccanvas.h:60-70]() |
| `cAbstractShapeFigure` | Base for shape figures | Adds line styling (color, width, style) and fill properties. [include/omnetpp/ccanvas.h:1034-1040]() |
| `cAbstractTextFigure` | Base for text figures | Adds font, alignment, and halo properties. [include/omnetpp/ccanvas.h:1660-1670]() |
| `cAbstractImageFigure` | Base for image figures | Adds image data, anchor, and interpolation properties. [include/omnetpp/ccanvas.h:1930-1940]() |
| `cOsgCanvas` | Wrapper for 3D OSG scenes | Holds an `osg::Node*` pointer for 3D scene graphs. [include/omnetpp/cosgcanvas.h:42-50]() |

**Figure Class Hierarchy**

```mermaid
classDiagram
    class cOwnedObject {
        <<base>>
    }
    
    class cFigure {
        +int id
        +bool visible
        +Transform transform
        +double zIndex
        +string tags
        +addFigure(cFigure* f)
        +removeFigure(cFigure* f)
    }
    
    class cGroupFigure {
        +addFigure(cFigure* f)
    }
    
    class cAbstractShapeFigure {
        +Color lineColor
        +LineStyle lineStyle
        +Color fillColor
        +double opacity
    }
    
    class cAbstractTextFigure {
        +Font font
        +string text
        +Color color
    }
    
    class cAbstractImageFigure {
        +string imageName
        +Anchor anchor
    }
    
    class cOsgCanvas {
        +osg::Node* scene
        +setScene(osg::Node* n)
        +setViewerStyle(ViewerStyle s)
    }

    cOwnedObject <|-- cFigure
    cOwnedObject <|-- cOsgCanvas
    cFigure <|-- cGroupFigure
    cFigure <|-- cAbstractShapeFigure
    cFigure <|-- cAbstractTextFigure
    cFigure <|-- cAbstractImageFigure
    cAbstractShapeFigure <|-- cLineFigure
    cAbstractShapeFigure <|-- cRectangleFigure
```

**Sources:** [include/omnetpp/ccanvas.h:60-2149](), [src/sim/ccanvas.cc:39-54](), [include/omnetpp/cosgcanvas.h:42-150](), [src/sim/sim_std.msg:159-186]()

---

## Figure Types and Properties

OMNeT++ provides a comprehensive set of built-in figure types registered in the factory system via `Register_Figure` macros. [src/sim/ccanvas.cc:39-54]()

### 2D Figure Types

| Figure Class | Registration Name | Key Geometry Properties |
|-------------|-------------------|-------------------------|
| `cLineFigure` | "line" | `start`, `end`, `startArrowhead`, `endArrowhead` [include/omnetpp/ccanvas.h:1374]() |
| `cArcFigure` | "arc" | `bounds`, `startAngle`, `endAngle` [include/omnetpp/ccanvas.h:1422]() |
| `cPolylineFigure`| "polyline" | `points[]`, `smooth` [include/omnetpp/ccanvas.h:1473]() |
| `cRectangleFigure`| "rectangle" | `bounds`, `cornerRadius` [include/omnetpp/ccanvas.h:1519]() |
| `cOvalFigure` | "oval" | `bounds` [include/omnetpp/ccanvas.h:1555]() |
| `cRingFigure` | "ring" | `bounds`, `innerSize` [include/omnetpp/ccanvas.h:1578]() |
| `cPieSliceFigure`| "pieslice" | `bounds`, `startAngle`, `endAngle` [include/omnetpp/ccanvas.h:1604]() |
| `cPolygonFigure` | "polygon" | `points[]`, `smooth` [include/omnetpp/ccanvas.h:1631]() |
| `cPathFigure` | "path" | `path` (SVG-like command string) [include/omnetpp/ccanvas.h:1898]() |
| `cTextFigure` | "text" | `position`, `text`, `font` [include/omnetpp/ccanvas.h:1765]() |
| `cImageFigure` | "image" | `position`, `image` [include/omnetpp/ccanvas.h:2018]() |
| `cPixmapFigure` | "pixmap" | `pixmap` (direct RGBA manipulation) [include/omnetpp/ccanvas.h:2113]() |
| `cGroupFigure` | "group" | Hierarchical logical grouping [src/sim/ccanvas.cc:39]() |

**Sources:** [src/sim/ccanvas.cc:39-54](), [src/sim/ccanvas.cc:99-141](), [include/omnetpp/ccanvas.h:1370-2149]()

### Styling and Transforms

Figures use logical **Canvas Units** independent of pixels, allowing for interactive zooming. [include/omnetpp/ccanvas.h:49]()

- **Transformations:** `cFigure::Transform` represents a 3x3 affine matrix supporting `translate()`, `rotate()`, `scale()`, and `skew()`. Transforms are cumulative along the figure tree. [include/omnetpp/ccanvas.h:206-249]()
- **Z-Ordering:** Controlled via `zIndex`. Higher values appear on top of lower values. [include/omnetpp/ccanvas.h:331]() Methods like `raiseAbove()`, `lowerBelow()`, `raiseToTop()`, and `lowerToBottom()` manipulate the sibling order. [include/omnetpp/ccanvas.h:338-341]()
- **Colors:** `cFigure::Color` supports RGB components and parsing HTML-style strings (`#rrggbb`) or English names. [include/omnetpp/ccanvas.h:111-156]() Predefined constants (BLACK, WHITE, etc.) and palettes `GOOD_DARK_COLORS` and `GOOD_LIGHT_COLORS` are available. [src/sim/ccanvas.cc:56-94]()
- **Styles:** Enums for `LineStyle`, `CapStyle`, `JoinStyle`, and `FillRule` are registered in the simulation kernel. [src/sim/sim_std.msg:50-53]()

---

## NED Integration (@figure)

Figures can be declared in NED using the `@figure` property. These properties are parsed during module initialization to build the initial canvas state. [src/sim/ccanvas.cc:144]()

```ned
simple VisualizationModule {
    @figure[bg](type=rectangle; pos=0,0; size=400,300; fillColor=lightgrey);
    @figure[status](type=text; pos=200,10; text="Initializing..."; anchor=n);
}
```

The parser recognizes property keys including `type`, `visible`, `tooltip`, `tags`, `transform`, `zIndex`, `bounds`, `pos`, `size`, `color`, `font`, and `image`. [src/sim/ccanvas.cc:99-141](). The `cCanvas` class uses a `figureFactories` map to instantiate specific subclasses based on the `type` string. [src/sim/ccanvas.cc:144]()

---

## 3D Visualization (cOsgCanvas)

The `cOsgCanvas` class enables 3D visualization by wrapping an OpenSceneGraph scene. It minimizes direct linker dependencies on OSG libraries, allowing them to be loaded dynamically by the environment. [include/omnetpp/cosgcanvas.h:28-41]()

### Viewer Styles and Hints
`cOsgCanvas` provides hints to the GUI for configuring the 3D viewer:
- **Viewer Styles:** `STYLE_GENERIC` (standard 3D) or `STYLE_EARTH` (geospatial/osgEarth). [include/omnetpp/cosgcanvas.h:49-52]()
- **Camera Manipulators:** Supports `CAM_AUTO`, `CAM_TERRAIN`, `CAM_TRACKBALL`, and `CAM_EARTH`. [include/omnetpp/cosgcanvas.h:60-66]()
- **Field of View:** `fieldOfViewAngle` (fovy) and clipping planes `zNear`/`zFar` control perspective. [include/omnetpp/cosgcanvas.h:138-142]()

### Viewpoints
Two types of viewpoints are supported:
1. **Generic Viewpoint:** Defined by `eye`, `center`, and `up` vectors. [include/omnetpp/cosgcanvas.h:85-98]()
2. **Earth Viewpoint:** Defined by geographical coordinates (`longitude`, `latitude`, `altitude`) plus `heading`, `pitch`, and `range`. [include/omnetpp/cosgcanvas.h:111-130]()

**Sources:** [include/omnetpp/cosgcanvas.h:42-150](), [src/sim/cosgcanvas.cc:1-100]()

---

## Display Update Mechanism

Visualization updates should be performed in the `refreshDisplay()` virtual method of a module. This method is called by the GUI (Qtenv) before each display update. [doc/src/manual/ch-graphics.tex:72-81]()

**Refresh Display Lifecycle**

```mermaid
sequenceDiagram
    participant Qtenv
    participant Module as cModule
    participant Canvas as cCanvas / cOsgCanvas
    
    Note over Qtenv: GUI Frame Update Triggered
    Qtenv->>Module: refreshDisplay() (const)
    Module->>Canvas: findFigure("status")
    Module->>Canvas: setPosition(), setText()
    Module->>Canvas: update 3D scene nodes
    Note over Qtenv: Render updated Canvas Data
```

**Implementation rules:**
- `refreshDisplay()` is intended strictly for visual updates and should not affect simulation state. [doc/src/manual/ch-graphics.tex:126-138]()
- It is invoked only under graphical UIs (Qtenv), not in command-line mode (Cmdenv). [doc/src/manual/ch-graphics.tex:93-94]()
- It is called right before display updates: after network setup, before/after events in Step mode, and periodically in Express mode. [doc/src/manual/ch-graphics.tex:108-113]()

**Sources:** [doc/src/manual/ch-graphics.tex:69-121](), [include/omnetpp/ccanvas.h:38-59]()

---

## Implementation Details

### Figure ID and Factory
Every figure is assigned a unique simulation-wide `id` via `cFigure::lastId`. [src/sim/ccanvas.cc:142](). Figures are registered in a global map `figureFactories` which allows the simulation kernel to instantiate them by name. [src/sim/ccanvas.cc:144]()

### Memory Management
Figures are `cOwnedObject` instances. Adding a figure to a canvas or another figure (as a child) transfers ownership. [include/omnetpp/ccanvas.h:60](). `cOsgCanvas` also manages its `osg::Node` via reference counting; `setScene()` increments the reference count. [include/omnetpp/cosgcanvas.h:133-171]()

### Tags and Filtering
Figures support a **tagging system**. Tags are strings that can be assigned to figures to allow bulk operations or GUI-side filtering. [include/omnetpp/ccanvas.h:351-360](). The `cCanvas` provides methods like `findFigure()` and `findFiguresByTag()` to locate objects in the figure tree. [include/omnetpp/ccanvas.h:2348-2358]()

**Sources:** [src/sim/ccanvas.cc:142-144](), [include/omnetpp/ccanvas.h:351-360](), [include/omnetpp/cosgcanvas.h:133-171](), [include/omnetpp/ccanvas.h:2348-2358]()

---

# Page: Result Recording and Statistics

# Result Recording and Statistics

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [include/omnetpp/cabstracthistogram.h](include/omnetpp/cabstracthistogram.h)
- [include/omnetpp/chistogram.h](include/omnetpp/chistogram.h)
- [include/omnetpp/chistogramstrategy.h](include/omnetpp/chistogramstrategy.h)
- [include/omnetpp/cksplit.h](include/omnetpp/cksplit.h)
- [include/omnetpp/clistener.h](include/omnetpp/clistener.h)
- [include/omnetpp/cprecolldensityest.h](include/omnetpp/cprecolldensityest.h)
- [include/omnetpp/cpsquare.h](include/omnetpp/cpsquare.h)
- [include/omnetpp/cresultfilter.h](include/omnetpp/cresultfilter.h)
- [include/omnetpp/cresultlistener.h](include/omnetpp/cresultlistener.h)
- [include/omnetpp/cresultrecorder.h](include/omnetpp/cresultrecorder.h)
- [include/omnetpp/cstatistic.h](include/omnetpp/cstatistic.h)
- [include/omnetpp/cstddev.h](include/omnetpp/cstddev.h)
- [include/omnetpp/envirext.h](include/omnetpp/envirext.h)
- [include/omnetpp/platdep/config.h.in](include/omnetpp/platdep/config.h.in)
- [include/omnetpp/resultfilters.h](include/omnetpp/resultfilters.h)
- [include/omnetpp/resultrecorders.h](include/omnetpp/resultrecorders.h)
- [include/omnetpp/statsum_t.h](include/omnetpp/statsum_t.h)
- [src/common/omnetppscalarfilewriter.cc](src/common/omnetppscalarfilewriter.cc)
- [src/common/omnetppscalarfilewriter.h](src/common/omnetppscalarfilewriter.h)
- [src/common/omnetppvectorfilewriter.cc](src/common/omnetppvectorfilewriter.cc)
- [src/common/omnetppvectorfilewriter.h](src/common/omnetppvectorfilewriter.h)
- [src/common/sqliteresultfileschema.cc](src/common/sqliteresultfileschema.cc)
- [src/common/sqlitescalarfilewriter.cc](src/common/sqlitescalarfilewriter.cc)
- [src/common/sqlitescalarfilewriter.h](src/common/sqlitescalarfilewriter.h)
- [src/common/sqlitevectorfilewriter.cc](src/common/sqlitevectorfilewriter.cc)
- [src/common/sqlitevectorfilewriter.h](src/common/sqlitevectorfilewriter.h)
- [src/common/statistics.cc](src/common/statistics.cc)
- [src/common/statistics.h](src/common/statistics.h)
- [src/common/statsum_t.h](src/common/statsum_t.h)
- [src/envir/eventlogfilemgr.cc](src/envir/eventlogfilemgr.cc)
- [src/envir/eventlogfilemgr.h](src/envir/eventlogfilemgr.h)
- [src/envir/eventlogwriter.pl](src/envir/eventlogwriter.pl)
- [src/envir/omnetppoutscalarmgr.cc](src/envir/omnetppoutscalarmgr.cc)
- [src/envir/omnetppoutscalarmgr.h](src/envir/omnetppoutscalarmgr.h)
- [src/envir/omnetppoutvectormgr.cc](src/envir/omnetppoutvectormgr.cc)
- [src/envir/omnetppoutvectormgr.h](src/envir/omnetppoutvectormgr.h)
- [src/envir/resultfileutils.cc](src/envir/resultfileutils.cc)
- [src/envir/resultfileutils.h](src/envir/resultfileutils.h)
- [src/envir/sqliteoutscalarmgr.cc](src/envir/sqliteoutscalarmgr.cc)
- [src/envir/sqliteoutscalarmgr.h](src/envir/sqliteoutscalarmgr.h)
- [src/envir/sqliteoutvectormgr.cc](src/envir/sqliteoutvectormgr.cc)
- [src/envir/sqliteoutvectormgr.h](src/envir/sqliteoutvectormgr.h)
- [src/eventlog/enums.h](src/eventlog/enums.h)
- [src/eventlog/eventlogdefs.h](src/eventlog/eventlogdefs.h)
- [src/eventlog/eventlogentries.pl](src/eventlog/eventlogentries.pl)
- [src/eventlog/eventlogentries.txt](src/eventlog/eventlogentries.txt)
- [src/eventlog/eventlogentry.cc](src/eventlog/eventlogentry.cc)
- [src/eventlog/eventlogentry.h](src/eventlog/eventlogentry.h)
- [src/sim/cabstracthistogram.cc](src/sim/cabstracthistogram.cc)
- [src/sim/chistogram.cc](src/sim/chistogram.cc)
- [src/sim/chistogramstrategy.cc](src/sim/chistogramstrategy.cc)
- [src/sim/cksplit.cc](src/sim/cksplit.cc)
- [src/sim/clistener.cc](src/sim/clistener.cc)
- [src/sim/cprecolldensityest.cc](src/sim/cprecolldensityest.cc)
- [src/sim/cpsquare.cc](src/sim/cpsquare.cc)
- [src/sim/cresultfilter.cc](src/sim/cresultfilter.cc)
- [src/sim/cresultlistener.cc](src/sim/cresultlistener.cc)
- [src/sim/cresultrecorder.cc](src/sim/cresultrecorder.cc)
- [src/sim/cstatistic.cc](src/sim/cstatistic.cc)
- [src/sim/cstddev.cc](src/sim/cstddev.cc)
- [src/sim/resultfilters.cc](src/sim/resultfilters.cc)
- [src/sim/resultrecorders.cc](src/sim/resultrecorders.cc)
- [test/core/NED_xmldoc_1.test](test/core/NED_xmldoc_1.test)
- [test/core/cHistogram_default_1.test](test/core/cHistogram_default_1.test)
- [test/core/cHistogram_getCDF_1.test](test/core/cHistogram_getCDF_1.test)
- [test/core/cModule_deleteModule_2.test](test/core/cModule_deleteModule_2.test)
- [test/core/cModule_deleteModule_n2.test](test/core/cModule_deleteModule_n2.test)
- [test/core/cOutVector_attr_1.test](test/core/cOutVector_attr_1.test)
- [test/core/cOutVector_record_1.test](test/core/cOutVector_record_1.test)
- [test/core/cOutVector_record_5.test](test/core/cOutVector_record_5.test)
- [test/core/cSimpleModule_recordScalar_1.test](test/core/cSimpleModule_recordScalar_1.test)
- [test/core/cSimpleModule_recordScalar_2.test](test/core/cSimpleModule_recordScalar_2.test)
- [test/core/cSimpleModule_recordScalar_3.test](test/core/cSimpleModule_recordScalar_3.test)
- [test/core/cStdDev_merge_n1.test](test/core/cStdDev_merge_n1.test)
- [test/core/cStdDev_weighted_basic_1.test](test/core/cStdDev_weighted_basic_1.test)
- [test/core/cStdDev_weighted_merge_1.test](test/core/cStdDev_weighted_merge_1.test)
- [test/core/fingerprint_1.test](test/core/fingerprint_1.test)
- [test/core/inifile_wildcards_1.test](test/core/inifile_wildcards_1.test)
- [test/core/lib/statnode.ned](test/core/lib/statnode.ned)
- [test/core/statistic_dynamic_1.test](test/core/statistic_dynamic_1.test)
- [test/core/statistic_filters_1.test](test/core/statistic_filters_1.test)
- [test/core/statistic_filters_2.test](test/core/statistic_filters_2.test)
- [test/core/statistic_histogram_1.test](test/core/statistic_histogram_1.test)
- [test/core/statistic_histogram_2.test](test/core/statistic_histogram_2.test)
- [test/core/statistic_histogram_3.test](test/core/statistic_histogram_3.test)
- [test/core/statistic_manual_1.test](test/core/statistic_manual_1.test)
- [test/core/statistic_multi_1.test](test/core/statistic_multi_1.test)
- [test/core/statistic_record_3.test](test/core/statistic_record_3.test)
- [test/core/statistic_source_4.test](test/core/statistic_source_4.test)
- [test/core/statistic_timeweighted_1.test](test/core/statistic_timeweighted_1.test)
- [test/core/statistic_title_1.test](test/core/statistic_title_1.test)

</details>



## Purpose and Scope

This page documents the mechanisms and APIs in OMNeT++ for collecting and recording simulation results. It covers the signal/listener infrastructure, result filters and recorders, declared statistics via `@statistic` properties, histogram classes (`cHistogram`, `cKSplit`), and output file formats (.vec, .sca, SQLite). It also details the output managers responsible for persisting these results to disk and the eventlog recording system.

**Sources:** [src/sim/resultfilters.cc:1-22](), [src/sim/resultrecorders.cc:1-23](), [include/omnetpp/cstatistic.h:1-30]()

## Architecture Overview

Result recording in OMNeT++ uses a signal-based publish-subscribe mechanism that decouples data generation from data collection. Modules emit values via signals, and the framework attaches result filter and recorder objects as listeners to process and record the data.

### Data Flow from Signal to File

The following diagram bridges the conceptual "Signal Space" to the C++ classes responsible for processing and persistence.

Title: Data Flow from cComponent to Storage
```mermaid
graph TB
    subgraph "Signal_Source_cComponent"
        Module["cSimpleModule::emit(simsignal_t, double)"]
    end
    
    subgraph "Processing_Chain_cResultListener"
        Filter["cResultFilter<br/>(e.g., MeanFilter, SumFilter)"]
        Recorder["cResultRecorder<br/>(e.g., VectorRecorder, HistogramRecorder)"]
    end
    
    subgraph "Output_Management_Envir"
        ScaMgr["OmnetppOutputScalarManager<br/>SqliteOutputScalarManager"]
        VecMgr["OmnetppOutputVectorManager<br/>SqliteOutputVectorManager"]
    end

    Module -->|"receiveSignal()"| Filter
    Filter -->|"fire()"| Recorder
    Recorder -->|"recordScalar() / recordInOutputVector()"| ScaMgr
    Recorder -->|"recordInOutputVector()"| VecMgr
```

**Sources:** [src/sim/cresultlistener.cc:1-50](), [src/sim/cresultfilter.cc:1-40](), [src/sim/cresultrecorder.cc:30-60](), [src/envir/omnetppoutscalarmgr.cc:129-150]()

## Signal Mechanism

The signal mechanism provides a publish-subscribe infrastructure for components to emit typed values.

### Signal Registration and Emitting
Signals are identified by `simsignal_t` values. Modules emit signals using the `emit()` method. The framework then notifies all subscribed `cIListener` objects.

Key classes and methods:
- `cComponent::registerSignal(const char *name)`: Maps a string name to a `simsignal_t` ID.
- `cComponent::emit(simsignal_t id, double value)`: Broadcasts a value to listeners.
- `cIListener`: The base interface for any object that wants to receive signals [include/omnetpp/cresultlistener.h:25-50]().

**Sources:** [include/omnetpp/cresultlistener.h:25-50](), [src/sim/cresultlistener.cc:1-30]()

## Result Filters and Recorders

Result filters and recorders are specialized signal listeners that process and persist data.

### cResultFilter
Filters transform signal values before they reach a recorder. They can be chained via the `fire()` method [src/sim/cresultfilter.cc:1-40]().
- `WarmupPeriodFilter`: Absorbs input values during the warm-up period and lets everything through afterwards [src/sim/resultfilters.cc:38-43]().
- `MeanFilter`: Produces the time-weighted or unweighted mean [src/sim/resultfilters.cc:97-101]().
- `DemuxFilter`: Demultiplexes its input to several outputs based on the `details` object name [src/sim/resultfilters.cc:52-57]().
- `PacketBytesFilter`: Expects a `cPacket` and outputs its length in bytes [src/sim/resultfilters.cc:138-142]().
- `IdentityFilter`: An identity filter that lets through all input unchanged [src/sim/resultfilters.cc:112-115]().

**Sources:** [src/sim/resultfilters.cc:38-152](), [src/sim/cresultfilter.cc:1-40]()

### cResultRecorder
Recorders are the "sinks" of the chain. They interact with the simulation environment (`cEnvir`) to write data to disk.
- `VectorRecorder`: Records the input values to an output vector [src/sim/resultrecorders.cc:42-45]().
- `TotalCountRecorder`: Records the count of the input values, including NaN and nullptr values [src/sim/resultrecorders.cc:46-49]().
- `HistogramRecorder`: Records the histogram of the input values [src/sim/resultrecorders.cc:109-113]().
- `KSplitRecorder`: Records the histogram using the k-split algorithm (`cKSplit` class) [src/sim/resultrecorders.cc:124-128]().

**Sources:** [src/sim/resultrecorders.cc:42-128](), [src/sim/cresultrecorder.cc:1-60]()

## Declared Statistics (@statistic)

The `@statistic` NED property allows users to define recording requirements declaratively. 

### Wiring Process
1. **Parsing**: The framework parses the `source` and `record` attributes from the property.
2. **Filter Creation**: Filters are instantiated. For example, `source=mean(packetDelay)` creates a `MeanFilter` subscribed to the `packetDelay` signal.
3. **Recorder Creation**: Recorders are created for each mode in `record` (e.g., `record=vector,stats`).
4. **Attributes**: Recorders extract metadata (unit, title, interpolation mode) from the `@statistic` property to save as result attributes [src/sim/cresultrecorder.cc:78-155]().

**Sources:** [src/sim/cresultrecorder.cc:78-155](), [src/sim/resultfilters.cc:31-34]()

## Statistical Data Collection Classes

OMNeT++ provides several classes for on-the-fly statistical analysis.

### cHistogram
`cHistogram` is the generic class for weighted and unweighted distributions. It stores data as `binEdges` and `binValues` [include/omnetpp/chistogram.h:28-32]().
- **Strategies**: `cIHistogramStrategy` objects encapsulate bin management [include/omnetpp/chistogram.h:39-46]().
- **Default**: `cDefaultHistogramStrategy` uses pre-collection and auto-extension with bin merging [src/sim/chistogramstrategy.cc:177-222]().
- **Fixed Range**: `cFixedRangeHistogramStrategy` uses explicit `lo` and `hi` bounds [src/sim/chistogramstrategy.cc:38-74]().

**Sources:** [include/omnetpp/chistogram.h:28-153](), [src/sim/chistogramstrategy.cc:25-222]()

### Advanced Algorithms
- `cKSplit`: Implements the k-split algorithm in 1 dimension [src/sim/cksplit.cc:8-11](). It uses a hierarchy of grids and supports cell splitting based on observation counts [src/sim/cksplit.cc:46-56]().
- `cPSquare`: Implements the $P^2$ algorithm for quantile estimation [src/sim/resultrecorders.cc:119-123]().
- `cStdDev`: Provides basic statistics such as mean, standard deviation, min, and max [src/sim/cstddev.cc:1-12](). It uses `std::fma()` for numerical stability in variance calculation [src/sim/cstddev.cc:204-205]().

**Sources:** [src/sim/cksplit.cc:74-100](), [src/sim/cstddev.cc:45-60](), [src/sim/cstddev.cc:191-212](), [src/sim/cpsquare.cc:1-100]()

## Output Management and File Formats

### Output Managers
The simulation environment uses manager classes to handle persistence. These classes implement `cIOutputScalarManager` and `cIOutputVectorManager` [include/omnetpp/envirext.h:100-150]().

- **SQLite Backend**: `SqliteOutputScalarManager` and `SqliteOutputVectorManager` use an internal `SqliteScalarFileWriter` and `SqliteVectorFileWriter` respectively to record data into SQLite databases [src/envir/sqliteoutscalarmgr.cc:52-54](), [src/envir/sqliteoutvectormgr.cc:52-54]().
- **OMNeT++ Native Backend**: `OmnetppOutputScalarManager` and `OmnetppOutputVectorManager` handle traditional `.sca` and `.vec` text files [src/envir/omnetppoutscalarmgr.cc:52-54](), [src/envir/omnetppoutvectormgr.cc:52-54]().

### Persistence Flow
Title: Persistence from Memory to SQLite
```mermaid
graph LR
    subgraph "Code_Entities"
        ObjHist["cHistogram"]
        ObjSca["recordScalar()"]
        ObjPar["recordParameter()"]
    end

    subgraph "Manager_Logic"
        SqlScaMgr["SqliteOutputScalarManager"]
        SqlWriter["SqliteScalarFileWriter"]
    end

    subgraph "Storage_Artifacts"
        DB["SQLite_DB_.sqlite"]
    end

    ObjHist --> SqlScaMgr
    ObjSca --> SqlScaMgr
    ObjPar --> SqlScaMgr
    
    SqlScaMgr -->|"writer.recordScalar()"| SqlWriter
    SqlWriter --> DB
```

**Sources:** [src/envir/sqliteoutscalarmgr.cc:97-176](), [src/envir/sqliteoutscalarmgr.cc:54-91](), [src/envir/omnetppoutscalarmgr.cc:1-100](), [src/common/sqlitescalarfilewriter.cc:1-100](), [src/common/sqlitevectorfilewriter.cc:1-100]()

## Eventlog Recording

The `EventlogFileManager` is responsible for writing the eventlog file (`.elog`), which contains exactly one entry per line [src/envir/eventlogfilemgr.h:41-46]().

### Features and Configuration
- **Snapshots and Indices**: To support efficient reading of large files, the manager periodically writes snapshots and indices [src/envir/eventlogfilemgr.h:41-44]().
- **Filtering**: Recording can be limited by simulation time intervals (`eventlog-recording-intervals`) or by specific modules (`module-eventlog-recording`) [src/envir/eventlogfilemgr.cc:71-72]().
- **Message Details**: The `eventlog-message-detail-pattern` allows users to specify which message fields are recorded using a match expression [src/envir/eventlogfilemgr.cc:53-70]().
- **Implementation**: It uses `EventlogWriter` to format entries and `FileLock` to ensure exclusive access during simulation [src/envir/eventlogfilemgr.cc:36-40]().

**Sources:** [src/envir/eventlogfilemgr.cc:45-72](), [src/envir/eventlogfilemgr.h:102-138](), [src/envir/eventlogfilemgr.cc:111-122](), [src/eventlog/eventlogentries.txt:1-100](), [src/eventlog/eventlogentries.pl:1-100]()

## Configuration Options

The behavior of result recording is controlled via `omnetpp.ini` options.

| Option | Description | Manager/Class |
|--------|-------------|---------|
| `output-scalar-file` | Filename for scalar results [src/envir/sqliteoutscalarmgr.cc:42]() | `SqliteOutputScalarManager` |
| `output-scalar-db-commit-freq` | Frequency of SQLite commits (default 100,000) [src/envir/sqliteoutscalarmgr.cc:45]() | `SqliteOutputScalarManager` |
| `**.scalar-recording` | Per-component toggle for scalar recording [src/envir/sqliteoutscalarmgr.cc:114]() | All Managers |
| `**.bin-recording` | Toggle for histogram bin recording [src/envir/sqliteoutscalarmgr.cc:156]() | All Managers |
| `eventlog-file` | Name of the generated eventlog file [src/envir/eventlogfilemgr.cc:47]() | `EventlogFileManager` |
| `eventlog-max-size` | Maximum size of the eventlog before truncation [src/envir/eventlogfilemgr.cc:48]() | `EventlogFileManager` |
| `eventlog-snapshot-frequency` | Frequency of full state snapshots in eventlog [src/envir/eventlogfilemgr.cc:50]() | `EventlogFileManager` |

**Sources:** [src/envir/sqliteoutscalarmgr.cc:39-51](), [src/envir/sqliteoutscalarmgr.cc:114-198](), [src/envir/eventlogfilemgr.cc:47-52](), [test/core/cSimpleModule_recordScalar_1.test:1-45](), [test/core/statistic_timeweighted_1.test:1-100](), [test/core/statistic_filters_1.test:1-100](), [test/core/cHistogram_default_1.test:1-100](), [test/core/statistic_histogram_1.test:1-80](), [test/core/statistic_histogram_2.test:1-85](), [test/core/statistic_histogram_3.test:1-100](), [test/core/fingerprint_1.test:1-100]()

---

# Page: Parallel Distributed Simulation

# Parallel Distributed Simulation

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



The parallel distributed simulation (parsim) subsystem in OMNeT++ allows a single simulation model to be partitioned and executed across multiple processes. This is achieved through conservative synchronization algorithms, primarily the **Null Message Algorithm**, and various communication backends to synchronize simulation time and exchange messages between partitions.

## Partitioning and Model Structure

In a parallel simulation, the model is split into several **Logical Processes (LPs)**. Each LP runs a part of the module hierarchy. When a simulation is run in parallel, the `cSimulation` object is only responsible for a subset of the modules, while the rest are represented by placeholders.

### Placeholder Modules and Proxy Gates
When a connection crosses the boundary between two LPs, the simulation kernel uses specialized objects to bridge the gap:
*   **`cPlaceholderModule`**: Represents a module that resides in a different LP. It serves as a structural placeholder in the local module tree so that the hierarchy remains consistent across all processes. It is a subclass of `cModule` but does not contain simple module logic.
*   **`cProxyGate`**: A specialized gate type (`cGate`) used when a connection leaves the local LP. It does not have a local `nextGate` in the same process; instead, it is managed by the parsim partition to forward messages to the remote LP.

### Component Association Diagram
The following diagram shows how the parsim-specific entities relate to the standard simulation kernel classes.

**Parsim Entity Relationship**
```mermaid
graph TD
    subgraph "Local_LP_(Process_0)"
        M1["cSimpleModule (Local)"]
        G1["cGate"]
        PG1["cProxyGate"]
        M1 --> G1
        G1 --> PG1
    end

    subgraph "Remote_LP_(Process_1)"
        PH["cPlaceholderModule"]
        G2["cGate"]
        M2["cSimpleModule (Remote)"]
        PH --> G2
        G2 --> M2
    end

    PG1 -. "Communication_Backend (MPI/Pipes)" .-> PH
    
    style PG1 stroke-dasharray: 5 5
    style PH stroke-dasharray: 5 5
```
Sources: `[src/sim/csimulation.cc:116-130]()` (Conceptual basis for partitioning), `[src/envir/envirbase.h:136-139]()` (Partition management references).

## Synchronization: The Null Message Algorithm

OMNeT++ primarily implements the **Null Message Algorithm** (via `cNullMessageProtocol`) to ensure causality in parallel execution. This is a conservative synchronization protocol that prevents an LP from processing an event at time $t$ until it is certain no event with time $t' < t$ will arrive from another LP.

### Lookahead Calculation
Causality is maintained by calculating **lookahead**. Lookahead is the minimum simulation time increment an LP can guarantee before it sends its next message to a neighbor. In OMNeT++, lookahead is typically derived from the link delays (propagation delay) of the connections between LPs. Advanced lookahead can be implemented using specialized classes like `cAdvLinkDelayLookahead` `[src/sim/parsim/cadvlinkdelaylookahead.h:1-25]()`.

### `cNullMessageProtocol`
This class manages the sending of "Null Messages"—special synchronization packets that carry no data but update the receiver's **EIT (Earliest Incoming Time)**.
*   **EIT**: The timestamp of the next potential event from a specific neighbor.
*   The simulation can only advance to time $t$ if $t \leq \min(EIT_i)$ for all incoming links $i$.

The protocol is selected via the `parsim-synchronization-class` configuration option `[src/envir/envirbase.cc:142]()`, which defaults to `omnetpp::cNullMessageProtocol` `[src/envir/envirbase.cc:142]()`.

Sources: `[src/envir/envirbase.cc:142]()`, `[src/sim/parsim/cadvlinkdelaylookahead.h:1-25]()`

## Communication Backends

The parsim subsystem abstracts the physical communication layer via the `cParsimCommunications` interface `[src/sim/parsim/cparsimcomm.h:30-33]()`. The backend is selected in the `omnetpp.ini` configuration using the `parsim-communications-class` option `[src/envir/envirbase.cc:141]()`.

| Backend | Implementation Class | Description |
| :--- | :--- | :--- |
| **MPI** | `cMPICommunications` | Uses Message Passing Interface. Standard for clusters. |
| **Named Pipes** | `cNamedPipeCommunications` | Uses OS-level named pipes. |
| **File-based** | `cFileCommunications` | Uses the filesystem to exchange messages. |

### Data Flow and Serialization
When a message is sent through a `cProxyGate`, it must be converted into a bitstream for transmission. `cCommBuffer` classes provide the serialization logic. These classes were moved from the `parsim/` directory to `sim/` to make them available even if the simulation kernel was compiled without parsim support, as they are now used for features like fingerprinting `[src/sim/ChangeLog:104-109]()`.

The `parsimPack()` and `parsimUnpack()` functions in `cEvent` and `cMessage` are no longer protected by `#ifdef WITH_PARSIM`, allowing them to be called regardless of the kernel build configuration `[src/sim/ChangeLog:98-102]()`. These methods support various fingerprint ingredients including message control info (`g`) and contents (`b`) `[src/sim/ChangeLog:93-97]()` `[include/omnetpp/ChangeLog:135-138]()`.

**Parsim Communication Flow**
```mermaid
sequenceDiagram
    participant SM as "cSimpleModule"
    participant PG as "cProxyGate"
    participant PP as "cParsimPartition"
    participant CB as "cParsimCommunications"
    participant R_PP as "Remote_cParsimPartition"
    
    SM->>PG: "send(msg, gate)"
    PG->>PP: "processOutgoingMessage(msg)"
    Note over PP: "Calls msg->parsimPack(buffer)"
    PP->>CB: "send(buffer, destProcId)"
    CB-->>R_PP: "[Network Transfer]"
    R_PP->>R_PP: "msg = deserialize(buffer)"
    Note over R_PP: "Calls msg->parsimUnpack(buffer)"
    R_PP->>R_PP: "scheduleArrival(msg)"
```
Sources: `[src/sim/ChangeLog:93-109]()`, `[src/sim/ChangeLog:98-102]()`, `[include/omnetpp/ChangeLog:135-144]()` (Serialization logic and buffer availability), `[src/sim/parsim/cparsimcomm.h:30-33]()`, `[src/envir/envirbase.cc:141]()`.

## Configuration and Setup

Parallel simulation is enabled and configured through global configuration options. Recent fixes ensure that the MPI implementation of parsim is correctly built when requested by including `platdep/config.h` before checking `WITH_MPI` or `WITH_PARSIM` macros `[src/sim/ChangeLog:189-194]()` `[src/envir/ChangeLog:108-112]()`.

### Key Configuration Options
*   `parallel-simulation`: Boolean to enable parsim `[src/envir/envirbase.cc:138]()`.
*   `parsim-num-partitions`: Number of parallel processes to use `[src/envir/envirbase.cc:139]()`.
*   `parsim-communications-class`: Selects the `cParsimCommunications` implementation `[src/envir/envirbase.cc:141]()`.
*   `parsim-synchronization-class`: Selects the `cParsimSynchronizer` algorithm `[src/envir/envirbase.cc:142]()`.

Sources: `[src/sim/ChangeLog:189-194]()`, `[src/envir/ChangeLog:108-112]()`, `[src/envir/envirbase.cc:138-142]()`

## Key Classes Reference

*   **`cParsimPartition`**: Orchestrates parallel simulation within a single process, managing the local event queue and communication with other partitions. Defined in `src/sim/parsim/cparsimpartition.h`.
*   **`cParsimCommunications`**: Abstract interface for the underlying message passing layer (MPI, Pipes, etc.) `[src/sim/parsim/cparsimcomm.h:30-33]()`.
*   **`cNullMessageProtocol`**: The primary conservative synchronization algorithm implementation. Defined in `src/sim/parsim/cnullmsgprot.h`.
*   **`cCommBuffer`**: Classes for serializing simulation objects. Now part of the core sim kernel to support fingerprints and other features `[src/sim/ChangeLog:104-109]()` `[include/omnetpp/ChangeLog:140-144]()`.
*   **`cPlaceholderModule`**: Represents a module located in a different partition. Defined in `src/sim/parsim/cplaceholdermodule.h`.
*   **`cProxyGate`**: Gate that forwards messages to a different partition. Defined in `src/sim/parsim/cproxygate.h`.

Sources: `[src/sim/ChangeLog:93-109]()`, `[src/sim/ChangeLog:189-194]()`, `[src/envir/ChangeLog:108-112]()`, `[include/omnetpp/ChangeLog:135-144]()`, `[src/sim/parsim/cparsimcomm.h:30-33]()`

---

# Page: Build System and Environment Setup

# Build System and Environment Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Makefile](Makefile)
- [Makefile.inc.in](Makefile.inc.in)
- [configure](configure)
- [configure.in](configure.in)
- [configure.user.dist](configure.user.dist)
- [include/omnetpp.h](include/omnetpp.h)
- [releng/build-omnetpp-ide-linux](releng/build-omnetpp-ide-linux)
- [releng/makedist-core](releng/makedist-core)
- [releng/makedist-linux.aarch64](releng/makedist-linux.aarch64)
- [releng/makedist-linux.x86_64](releng/makedist-linux.x86_64)
- [releng/makedist-macos.aarch64](releng/makedist-macos.aarch64)
- [releng/makedist-macos.x86_64](releng/makedist-macos.x86_64)
- [releng/makedist-win32.x86_64](releng/makedist-win32.x86_64)
- [releng/overlay/win32.x86_64/install_vcenv.sh](releng/overlay/win32.x86_64/install_vcenv.sh)
- [releng/overlay/win32.x86_64/mingwenv.cmd](releng/overlay/win32.x86_64/mingwenv.cmd)
- [releng/overlay/win32.x86_64/opp_shell.cmd](releng/overlay/win32.x86_64/opp_shell.cmd)
- [releng/overlay/win32.x86_64/tools/win32.x86_64/dev/mqueue/.empty](releng/overlay/win32.x86_64/tools/win32.x86_64/dev/mqueue/.empty)
- [releng/overlay/win32.x86_64/tools/win32.x86_64/dev/shm/.empty](releng/overlay/win32.x86_64/tools/win32.x86_64/dev/shm/.empty)
- [releng/overlay/win32.x86_64/tools/win32.x86_64/etc/profile.d/omnetpp.sh](releng/overlay/win32.x86_64/tools/win32.x86_64/etc/profile.d/omnetpp.sh)
- [releng/overlay/win32.x86_64/vcenv.cmd](releng/overlay/win32.x86_64/vcenv.cmd)
- [releng/overlay/win32.x86_64/vcpkg.json](releng/overlay/win32.x86_64/vcpkg.json)
- [src/cmdenv/Makefile](src/cmdenv/Makefile)
- [src/common/Makefile](src/common/Makefile)
- [src/envir/Makefile](src/envir/Makefile)
- [src/eventlog/Makefile](src/eventlog/Makefile)
- [src/layout/Makefile](src/layout/Makefile)
- [src/nedxml/Makefile](src/nedxml/Makefile)
- [src/qtenv/Makefile](src/qtenv/Makefile)
- [src/scave/Makefile](src/scave/Makefile)
- [src/sim/Makefile](src/sim/Makefile)
- [src/utils/Makefile](src/utils/Makefile)
- [src/utils/opp_makemake](src/utils/opp_makemake)
- [ui/org.omnetpp.cdt/src/org/omnetpp/cdt/build/Makefile.TEMPLATE](ui/org.omnetpp.cdt/src/org/omnetpp/cdt/build/Makefile.TEMPLATE)

</details>



The OMNeT++ build system and environment setup encompass the entire lifecycle of preparing, configuring, building, and distributing the simulation framework. This includes dependency management, cross-platform configuration, compilation, and packaging for multiple operating systems (Linux, macOS, Windows) and architectures (x86_64, aarch64).

This page provides an overview of the build infrastructure. Detailed information is available in the following subsections:
- **[Configuration and Cross-Platform Building](#3.1)** — The autoconf-based configuration system and platform-specific build settings.
- **[Environment Setup (setenv, install.sh)](#3.2)** — The `setenv` script, `install.sh` dependency management, and NixOS integration.
- **[Distribution and Packaging](#3.3)** — Creating platform-specific distribution packages and Docker-based builds.

## Overview of the Build and Deployment Pipeline

The OMNeT++ build and deployment process involves multiple interconnected steps, from initial environment setup through distribution creation. The system relies on GNU Autoconf to generate a central `Makefile.inc` which is then consumed by both the framework's internal Makefiles and user-generated project Makefiles.

**Complete Build and Deployment Pipeline**

```mermaid
graph TD
    subgraph "1_Environment_Setup" ["1. Environment Setup"]
        ENV_A["setenv_script"]
        ENV_B["install_sh"]
        ENV_C["configure_user"]
    end
    
    subgraph "2_Configuration" ["2. Configuration"]
        CONF_A["configure_script_autoconf"]
        CONF_B["Makefile_inc_platform_settings"]
    end
    
    subgraph "3_Compilation" ["3. Compilation"]
        BUILD_A["Component_Makefiles"]
        BUILD_B["opp_makemake_model_builds"]
        BUILD_C["Libraries_and_Executables"]
    end
    
    subgraph "4_Distribution" ["4. Distribution"]
        DIST_A["makedist_scripts"]
        DIST_B["Platform_specific_packages"]
    end
    
    ENV_A -->|"sets_PATH_PYTHONPATH"| CONF_A
    ENV_B -->|"installs_dependencies"| CONF_A
    ENV_C -->|"user_overrides"| CONF_A
    CONF_A -->|"generates"| CONF_B
    CONF_B -->|"included_by"| BUILD_A
    CONF_B -->|"included_by"| BUILD_B
    BUILD_A -->|"produces"| BUILD_C
    BUILD_B -->|"produces"| BUILD_C
    BUILD_C -->|"packaged_by"| DIST_A
    DIST_A -->|"creates"| DIST_B
```

Sources: [configure.in:6-147](), [Makefile.inc.in:1-71](), [src/utils/opp_makemake:22-54]()

## Environment Setup: setenv and install.sh

Before building OMNeT++, the shell environment must be configured to include the framework's binaries and Python modules.

### The setenv Script
The `setenv` script is the primary tool for shell configuration. It sets critical environment variables such as `PATH`, `PYTHONPATH`, and `OMNETPP_ROOT_DIR`. The configuration process explicitly checks if these variables are correctly set before allowing `configure` to proceed [configure.in:129-135]().

### The install.sh Script
The `install.sh` script automates dependency management. It identifies the host Linux distribution or macOS environment and uses the native package manager (e.g., `apt`, `dnf`, `brew`) to install required development tools and libraries. For details, see [Environment Setup (setenv, install.sh)](#3.2).

Sources: [configure.in:129-135]()

## Configuration: autoconf and Platform Detection

The configuration system is built on `autoconf` [configure.in:6-18]() and generates the `Makefile.inc` file which defines the build environment for the entire project.

**Configuration Architecture**

```mermaid
graph LR
    subgraph "Input_Files" ["Input Files"]
        IN_A["configure.in"]
        IN_B["configure.user"]
    end
    
    subgraph "Configuration_Process" ["Configuration Process"]
        PROC_A["autoconf"]
        PROC_B["configure_script"]
    end
    
    subgraph "Platform_Detection" ["Platform Detection"]
        PLAT_A["Detect_host_linux_macos_win32"]
        PLAT_B["Detect_arch_x86_64_aarch64"]
        PLAT_C["Find_compilers_clang_gcc"]
        PLAT_D["Check_libraries_Qt_libxml2"]
    end
    
    subgraph "Output" ["Output"]
        OUT_A["Makefile.inc"]
        OUT_B["Platform_specific_variables"]
    end
    
    IN_A -->|"generates"| PROC_A
    PROC_A --> PROC_B
    IN_B -->|"user_settings"| PROC_B
    PROC_B --> PLAT_A
    PROC_B --> PLAT_B
    PROC_B --> PLAT_C
    PROC_B --> PLAT_D
    PLAT_A --> OUT_A
    PLAT_B --> OUT_A
    PLAT_C --> OUT_A
    PLAT_D --> OUT_A
    OUT_A -->|"defines"| OUT_B
```

Sources: [configure.in:112-160](), [configure.user.dist:1-63](), [Makefile.inc.in:130-174]()

### Makefile.inc: Central Build Configuration
The `Makefile.inc` file (generated from `Makefile.inc.in`) contains all platform-specific settings. It defines the compilers (`CC`, `CXX`), flags (`CFLAGS`, `LDFLAGS`), and enabled features (`WITH_QTENV`, `WITH_OSG`, `WITH_PYTHON`) [Makefile.inc.in:14-23](). It also manages different build modes (debug, release, sanitize, coverage, profile) by appending suffixes like `_dbg` or `_sanitize` to library names via the `$D` variable [Makefile.inc.in:42-65](). For details, see [Configuration and Cross-Platform Building](#3.1).

Sources: [Makefile.inc.in:1-215](), [configure.user.dist:21-32]()

## Compilation: Component Builds and opp_makemake

OMNeT++ compilation involves building the framework libraries and then using those libraries to build simulation models.

### Framework Component Libraries
The framework is composed of several core C++ libraries, each with its own `Makefile` that includes the global `Makefile.inc` [src/sim/Makefile:5-6]().

| Library | Directory | Key Components |
| :--- | :--- | :--- |
| `liboppsim` | `src/sim` | Simulation kernel, `cSimulation`, `cModule` [src/sim/Makefile:11-55]() |
| `liboppcommon` | `src/common` | Expression engine, unit conversion, `sqlite3` [src/common/Makefile:11-44]() |
| `liboppenvir` | `src/envir` | Environment base, ini file reader, `opp_run` [src/envir/Makefile:12-59]() |
| `liboppscave` | `src/scave` | Result file management, vector/scalar loaders [src/scave/Makefile:11-48]() |
| `liboppqtenv` | `src/qtenv` | Qt GUI environment and rendering [src/qtenv/Makefile:1-12]() |

### User Model Compilation with opp_makemake
For simulation models, the `opp_makemake` tool generates Makefiles automatically. This Python script analyzes the source directory and creates rules for compiling `.cc` files, generating code from `.msg` files using `opp_msgtool` (via the `MSGC` variable), and linking against the required OMNeT++ libraries [src/utils/opp_makemake:22-54](). It supports features like deep directory scanning (`--deep`), shared library creation (`-s`), and custom makefile fragments (`-i`) [src/utils/opp_makemake:34-52]().

Sources: [src/utils/opp_makemake:1-61](), [ui/org.omnetpp.cdt/src/org/omnetpp/cdt/build/Makefile.TEMPLATE:1-150]()

## Distribution and Packaging

The distribution process involves packaging the compiled binaries, the Eclipse-based IDE, and documentation into platform-specific installers or archives. The framework includes scripts in the `releng/` directory (e.g., `releng/build-omnetpp-ide-linux`) to handle creation of distribution packages for release [Makefile:116-121](). Platform-specific packaging scripts like `releng/makedist-win32.x86_64`, `releng/makedist-macos.x86_64`, `releng/makedist-macos.aarch64`, `releng/makedist-linux.x86_64`, and `releng/makedist-linux.aarch64` handle the final assembly for different operating systems and architectures. For details, see [Distribution and Packaging](#3.3).

Sources: [Makefile:116-121](), [releng/build-omnetpp-ide-linux:1-10](), [releng/makedist-win32.x86_64:1-10](), [releng/makedist-macos.x86_64:1-10](), [releng/makedist-macos.aarch64:1-10](), [releng/makedist-linux.x86_64:1-10](), [releng/makedist-linux.aarch64:1-10]()

## Summary of Tools

| Tool | Language | Purpose |
| :--- | :--- | :--- |
| `configure` | Shell | Autoconf script for system detection and `Makefile.inc` generation. [configure:1-132]() |
| `opp_makemake` | Python | Makefile generator for OMNeT++ simulation projects. [src/utils/opp_makemake:1-21]() |
| `MSGC` | C++ | Message compiler tool (often `opp_msgtool`) that generates C++ classes from `.msg` files. [src/sim/Makefile:170-174]() |
| `NEDTOOL` | C++ | Utility for processing and validating NED files. [Makefile.inc.in:159-159]() |

Sources: [configure:1-132](), [src/utils/opp_makemake:1-21](), [src/sim/Makefile:170-174](), [Makefile.inc.in:159-159]()

---

# Page: Configuration and Cross-Platform Building

# Configuration and Cross-Platform Building

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Makefile](Makefile)
- [Makefile.inc.in](Makefile.inc.in)
- [configure](configure)
- [configure.in](configure.in)
- [configure.user.dist](configure.user.dist)
- [include/omnetpp.h](include/omnetpp.h)
- [include/omnetpp/cconfigreader.h](include/omnetpp/cconfigreader.h)
- [include/omnetpp/cconfiguration.h](include/omnetpp/cconfiguration.h)
- [include/omnetpp/ccontextswitcher.h](include/omnetpp/ccontextswitcher.h)
- [include/omnetpp/fileline.h](include/omnetpp/fileline.h)
- [include/omnetpp/platdep/platmisc.h](include/omnetpp/platdep/platmisc.h)
- [include/omnetpp/platdep/sockets.h](include/omnetpp/platdep/sockets.h)
- [include/omnetpp/platdep/timeutil.h](include/omnetpp/platdep/timeutil.h)
- [include/omnetpp/stringutil.h](include/omnetpp/stringutil.h)
- [releng/build-omnetpp-ide-linux](releng/build-omnetpp-ide-linux)
- [releng/makedist-core](releng/makedist-core)
- [releng/makedist-linux.aarch64](releng/makedist-linux.aarch64)
- [releng/makedist-linux.x86_64](releng/makedist-linux.x86_64)
- [releng/makedist-macos.aarch64](releng/makedist-macos.aarch64)
- [releng/makedist-macos.x86_64](releng/makedist-macos.x86_64)
- [releng/makedist-win32.x86_64](releng/makedist-win32.x86_64)
- [releng/overlay/win32.x86_64/install_vcenv.sh](releng/overlay/win32.x86_64/install_vcenv.sh)
- [releng/overlay/win32.x86_64/mingwenv.cmd](releng/overlay/win32.x86_64/mingwenv.cmd)
- [releng/overlay/win32.x86_64/opp_shell.cmd](releng/overlay/win32.x86_64/opp_shell.cmd)
- [releng/overlay/win32.x86_64/tools/win32.x86_64/dev/mqueue/.empty](releng/overlay/win32.x86_64/tools/win32.x86_64/dev/mqueue/.empty)
- [releng/overlay/win32.x86_64/tools/win32.x86_64/dev/shm/.empty](releng/overlay/win32.x86_64/tools/win32.x86_64/dev/shm/.empty)
- [releng/overlay/win32.x86_64/tools/win32.x86_64/etc/profile.d/omnetpp.sh](releng/overlay/win32.x86_64/tools/win32.x86_64/etc/profile.d/omnetpp.sh)
- [releng/overlay/win32.x86_64/vcenv.cmd](releng/overlay/win32.x86_64/vcenv.cmd)
- [releng/overlay/win32.x86_64/vcpkg.json](releng/overlay/win32.x86_64/vcpkg.json)
- [src/cmdenv/Makefile](src/cmdenv/Makefile)
- [src/common/Makefile](src/common/Makefile)
- [src/common/backwardutil.cc](src/common/backwardutil.cc)
- [src/common/backwardutil.h](src/common/backwardutil.h)
- [src/common/bigdecimal.cc](src/common/bigdecimal.cc)
- [src/common/bigdecimal.h](src/common/bigdecimal.h)
- [src/common/colorutil.h](src/common/colorutil.h)
- [src/common/commonutil.cc](src/common/commonutil.cc)
- [src/common/commonutil.h](src/common/commonutil.h)
- [src/common/csvwriter.cc](src/common/csvwriter.cc)
- [src/common/csvwriter.h](src/common/csvwriter.h)
- [src/common/filelock.cc](src/common/filelock.cc)
- [src/common/filelock.h](src/common/filelock.h)
- [src/common/filereader.cc](src/common/filereader.cc)
- [src/common/filereader.h](src/common/filereader.h)
- [src/common/fileutil.cc](src/common/fileutil.cc)
- [src/common/fileutil.h](src/common/fileutil.h)
- [src/common/jsonwriter.cc](src/common/jsonwriter.cc)
- [src/common/lcgrandom.h](src/common/lcgrandom.h)
- [src/common/opp_ctype.h](src/common/opp_ctype.h)
- [src/common/pooledstring.cc](src/common/pooledstring.cc)
- [src/common/pooledstring.h](src/common/pooledstring.h)
- [src/common/quantityformatter.cc](src/common/quantityformatter.cc)
- [src/common/quantityformatter.h](src/common/quantityformatter.h)
- [src/common/stringpool.cc](src/common/stringpool.cc)
- [src/common/stringpool.h](src/common/stringpool.h)
- [src/common/stringutil.cc](src/common/stringutil.cc)
- [src/common/stringutil.h](src/common/stringutil.h)
- [src/common/unitconversion.cc](src/common/unitconversion.cc)
- [src/common/unitconversion.h](src/common/unitconversion.h)
- [src/envir/Makefile](src/envir/Makefile)
- [src/envir/envirutils.cc](src/envir/envirutils.cc)
- [src/envir/envirutils.h](src/envir/envirutils.h)
- [src/envir/scenario.cc](src/envir/scenario.cc)
- [src/envir/scenario.h](src/envir/scenario.h)
- [src/envir/sectionbasedconfig.cc](src/envir/sectionbasedconfig.cc)
- [src/envir/sectionbasedconfig.h](src/envir/sectionbasedconfig.h)
- [src/envir/valueiterator.cc](src/envir/valueiterator.cc)
- [src/envir/valueiterator.h](src/envir/valueiterator.h)
- [src/eventlog/Makefile](src/eventlog/Makefile)
- [src/layout/Makefile](src/layout/Makefile)
- [src/nedxml/Makefile](src/nedxml/Makefile)
- [src/nedxml/dtdvalidationutils.cc](src/nedxml/dtdvalidationutils.cc)
- [src/nedxml/dtdvalidationutils.h](src/nedxml/dtdvalidationutils.h)
- [src/nedxml/nedtools.cc](src/nedxml/nedtools.cc)
- [src/nedxml/nedtools.h](src/nedxml/nedtools.h)
- [src/nedxml/opp_msgtool.cc](src/nedxml/opp_msgtool.cc)
- [src/nedxml/opp_msgtool.h](src/nedxml/opp_msgtool.h)
- [src/nedxml/opp_nedtool.cc](src/nedxml/opp_nedtool.cc)
- [src/nedxml/opp_nedtool.h](src/nedxml/opp_nedtool.h)
- [src/qtenv/Makefile](src/qtenv/Makefile)
- [src/qtenv/displaystringaccess.cc](src/qtenv/displaystringaccess.cc)
- [src/qtenv/displaystringaccess.h](src/qtenv/displaystringaccess.h)
- [src/scave/Makefile](src/scave/Makefile)
- [src/scave/filefingerprint.cc](src/scave/filefingerprint.cc)
- [src/scave/filefingerprint.h](src/scave/filefingerprint.h)
- [src/scave/scavedefs.h](src/scave/scavedefs.h)
- [src/scave/scaveutils.cc](src/scave/scaveutils.cc)
- [src/scave/scaveutils.h](src/scave/scaveutils.h)
- [src/sim/Makefile](src/sim/Makefile)
- [src/sim/cconfiguration.cc](src/sim/cconfiguration.cc)
- [src/sim/ccontextswitcher.cc](src/sim/ccontextswitcher.cc)
- [src/sim/cparsimcomm.cc](src/sim/cparsimcomm.cc)
- [src/sim/gettime.cc](src/sim/gettime.cc)
- [src/sim/opp_pooledstring.cc](src/sim/opp_pooledstring.cc)
- [src/sim/parsim/cadvlinkdelaylookahead.h](src/sim/parsim/cadvlinkdelaylookahead.h)
- [src/sim/stringutil.cc](src/sim/stringutil.cc)
- [src/utils/Makefile](src/utils/Makefile)
- [src/utils/opp_makemake](src/utils/opp_makemake)
- [test/common/csvwriter_1.test](test/common/csvwriter_1.test)
- [test/common/fileutil_exists_1.test](test/common/fileutil_exists_1.test)
- [test/common/lib/testutil.h](test/common/lib/testutil.h)
- [test/common/unitconversion_bestUnit_1.test](test/common/unitconversion_bestUnit_1.test)
- [test/common/unitconversion_bestUnit_bitbyte_1.test](test/common/unitconversion_bestUnit_bitbyte_1.test)
- [test/common/unitconversion_bestUnit_options_1.test](test/common/unitconversion_bestUnit_options_1.test)
- [test/core/LifecycleListener_1.test](test/core/LifecycleListener_1.test)
- [test/core/LifecycleListener_2.test](test/core/LifecycleListener_2.test)
- [test/core/NED_inheritance_namespace1.test](test/core/NED_inheritance_namespace1.test)
- [test/core/inifile_filename_1.test](test/core/inifile_filename_1.test)
- [test/core/lib/package.ned](test/core/lib/package.ned)
- [test/core/lib/sink.cc](test/core/lib/sink.cc)
- [test/core/lib/testchannel.cc](test/core/lib/testchannel.cc)
- [test/core/lib/testutil.cc](test/core/lib/testutil.cc)
- [test/core/lib/testutil.h](test/core/lib/testutil.h)
- [test/core/monotonic_clock_1.test](test/core/monotonic_clock_1.test)
- [test/core/msg_enum_2.test](test/core/msg_enum_2.test)
- [ui/org.omnetpp.cdt/src/org/omnetpp/cdt/build/Makefile.TEMPLATE](ui/org.omnetpp.cdt/src/org/omnetpp/cdt/build/Makefile.TEMPLATE)

</details>



This page explains the OMNeT++ configuration and build system, which is based on an autoconf-driven setup and a hierarchical Makefile structure. It covers the configuration process, the role of `opp_makemake` in generating project build files, and how the system supports multiple platforms (Linux, macOS, Windows/MinGW) and build modes (debug, release, sanitize, profile). It also documents the common utility library that provides the foundation for the simulation framework.

## 1. The Configuration System

The configuration process adapts the OMNeT++ source tree to the host system by detecting compilers, libraries, and features.

### 1.1 Configuration Flow and Files
The system uses `configure.in` to generate the `configure` script via Autoconf [configure.in:6-18](). Users customize the build by editing `configure.user` (derived from `configure.user.dist`) [configure.in:137-141]().

The configuration script verifies the environment by checking if `setenv` was sourced, ensuring `PATH` and `PYTHONPATH` include the OMNeT++ root [configure.in:129-135]().

#### Configuration Logic and Data Flow
The following diagram maps the natural language configuration steps to the specific code entities and files involved in the process.

**Title: OMNeT++ Configuration Pipeline**
```mermaid
graph TD
    subgraph "Input_Space [Code Entities]"
        CIN["configure.in"]
        CUD["configure.user.dist"]
        MIN["Makefile.inc.in"]
        VER["Version"]
    end

    subgraph "Logic_Space [Scripts & Macros]"
        CONF["configure (script)"]
        OPP_MACROS["OPP_CHECK_LIB<br/>OPP_CHECK_AND_RUN_LIB<br/>OPP_CHECK_LIB_NOLINK"]
        AC_MACROS["AC_PROG_CXX_OPTION<br/>AC_CANONICAL_HOST"]
    end

    subgraph "Output_Space [Generated Files]"
        MI["Makefile.inc"]
        CU["configure.user"]
        MILG["Makefile.inc.last_known_good"]
    end

    CIN -->|"autoconf"| CONF
    CUD -->|"cp (if missing)"| CU
    CU -->|"sourced by"| CONF
    VER -->|"cat/sed"| CONF
    CONF -->|"OPP_PROBLEM_PACKAGES"| SYSLIB["System Libraries<br/>(Qt, OSG, MPI, Python)"]
    SYSLIB --> OPP_MACROS
    CONF -->|"mv existing"| MILG
    CONF -->|"substitutes @VAR@"| MIN
    MIN --> MI
```
Sources: [configure.in:20-91](), [configure.in:118-120](), [configure.in:137-141](), [configure.in:147-155](), [Makefile.inc.in:1-10]()

### 1.2 Key Configuration Entities
The `configure` script defines several critical variables that propagate into `Makefile.inc`:

| Variable | Source/Role | Code Reference |
| :--- | :--- | :--- |
| `PREFER_CLANG` | Prefers LLVM/Clang over GCC if both exist. | [configure.user.dist:21-21]() |
| `PREFER_LLD` | Prefers LLVM-LLD over GNU linker. | [configure.user.dist:27-27]() |
| `WITH_QTENV` | Enables the Qt-based graphical runtime. | [configure.user.dist:78-78]() |
| `WITH_PARSIM` | Enables Parallel Distributed Simulation (MPI). | [configure.user.dist:111-112]() |
| `SHARED_LIBS` | Toggles between `.so/.dll` and `.a/.lib` output. | [configure.user.dist:141-146]() |

Sources: [configure.user.dist:21-146](), [Makefile.inc.in:14-31]()

## 2. Cross-Platform Build Support

OMNeT++ supports Linux, macOS, and Windows (via MinGW-w64/MSYS2). The build system abstracts platform differences using variables in `Makefile.inc`.

### 2.1 Platform Abstraction Layers
The system detects the host and target platforms during configuration to set appropriate suffixes and flags [configure.in:159-160](). It handles platform-specific path conversions, such as using `cygpath` for image paths on Windows [Makefile.inc.in:91-93]().

**Title: Platform Abstraction Class Diagram**
```mermaid
classDiagram
    class Makefile_inc {
        +PLATFORM "win32 | linux | macos"
        +SO_LIB_SUFFIX ".so | .dll | .dylib"
        +EXE_SUFFIX ".exe | (empty)"
        +SHLIB_LD "linker command"
        +LIB_PREFIX "lib"
    }
    class Windows_Specific {
        +DLL_LIB_SUFFIX ".dll"
        +IMPLIB_SUFFIX ".dll.a"
        +LDFLAG_IMPLIB "-Wl,--out-implib,"
    }
    class Unix_Specific {
        +SO_LIB_SUFFIX ".so"
        +PIC_FLAGS "-fPIC"
        +SHLIB_POSTPROCESS "strip/rpath logic"
    }
    Makefile_inc <|-- Windows_Specific : PLATFORM=win32
    Makefile_inc <|-- Unix_Specific : PLATFORM=linux
```
Sources: [configure.in:179-187](), [Makefile.inc.in:68-69](), [Makefile.inc.in:206-215](), [src/sim/Makefile:14-23]()

### 2.2 Windows/MinGW and MS-ABI Support
On Windows, the system can target the standard MinGW ABI or the `clang-msabi` toolchain, which allows linking against MSVC-compiled libraries.
- **MinGW**: Uses `gcc` or `clang` with GNU-style linking.
- **MS-ABI**: Uses `clang-cl` and `lld-link` to produce `.pdb` debug symbols and `.lib` import libraries [src/sim/Makefile:17-21]().
- **Workarounds**: On Windows with LLD, the build system uses `llvm-ar` to fix import libraries by removing the first file from the archive [ui/org.omnetpp.cdt/src/org/omnetpp/cdt/build/Makefile.TEMPLATE:142-144]().

Sources: [releng/makedist-win32.x86_64:1-100](), [src/sim/Makefile:17-21](), [ui/org.omnetpp.cdt/src/org/omnetpp/cdt/build/Makefile.TEMPLATE:91-106](), [ui/org.omnetpp.cdt/src/org/omnetpp/cdt/build/Makefile.TEMPLATE:142-144]()

## 3. Build Modes

OMNeT++ supports five primary build modes, each defined by specific compiler and linker flags in `Makefile.inc.in` [Makefile.inc.in:42-65]().

| Mode | Purpose | Key Compiler Flags | Code Reference |
| :--- | :--- | :--- | :--- |
| `release` | Production execution. | `-O3 -DNDEBUG=1 -g1 -ffp-contract=off` | [configure.in:198-198]() |
| `debug` | Development and debugging. | `-O0 -Wall` | [configure.in:197-197]() |
| `sanitize` | Memory/Undefined behavior checks. | `-g1 -fsanitize=leak,address,undefined` | [configure.in:201-201]() |
| `profile` | Performance analysis. | `-g -O2 -fno-omit-frame-pointer -fno-optimize-sibling-calls` | [configure.in:205-205]() |
| `coverage` | Code coverage reports. | `-fprofile-instr-generate -fcoverage-mapping` | [configure.in:203-203]()

The mode affects the binary suffix `$D` (e.g., `_dbg` for debug, `_sanitize` for sanitize) and the `CONFIGNAME` variable, which includes the toolchain name (e.g., `clang-msabi-debug`) [Makefile.inc.in:47-62](), [Makefile.inc.in:106-106]().

Sources: [configure.in:197-206](), [Makefile.inc.in:42-65](), [Makefile.inc.in:106-106]()

## 4. Project Makefile Generation (opp_makemake)

`opp_makemake` is a Python utility that generates project-specific Makefiles [src/utils/opp_makemake:1-7](). It automates the inclusion of OMNeT++ headers, linking of kernel libraries, and processing of MSG/NED files.

### 4.1 Data Flow in opp_makemake
The tool uses `Makefile.TEMPLATE` to generate the final `Makefile` based on command-line arguments and directory scanning.

**Title: opp_makemake Generation Process**
```mermaid
flowchart LR
    subgraph "Input_Data"
        ARGS["Command Line Args<br/>(-O, -f, --deep, --make-so)"]
        SCAN["Directory Scanner<br/>(finds .cc, .msg, .ned, .sm)"]
        FRAG["makefrag / -i Fragment"]
    end

    subgraph "Processing_Logic [opp_makemake.py]"
        TEMPLATE["Makefile.TEMPLATE"]
        PARSER["argparse.ArgumentParser"]
        GEN["Template Processor"]
    end

    subgraph "Output_Files"
        MF["Makefile"]
        O_DIR["$O (Output Dir)"]
    end

    ARGS --> PARSER
    SCAN --> GEN
    FRAG --> GEN
    PARSER --> GEN
    TEMPLATE --> GEN
    GEN --> MF
    MF -->|"defines"| O_DIR
```
Sources: [src/utils/opp_makemake:22-54](), [ui/org.omnetpp.cdt/src/org/omnetpp/cdt/build/Makefile.TEMPLATE:1-54](), [ui/org.omnetpp.cdt/src/org/omnetpp/cdt/build/Makefile.TEMPLATE:110-112]()

### 4.2 Important opp_makemake Features
- **Deep Builds**: `--deep` scans the entire directory tree for source files and automatically adds include paths for every subdirectory [src/utils/opp_makemake:34-34]().
- **Shared vs Static**: `--make-so` (shared) or `--make-lib` (static) determines the target type [src/utils/opp_makemake:44-45]().
- **User Interface Selection**: `-u Qtenv` or `-u Cmdenv` links the appropriate environment libraries [src/utils/opp_makemake:47-47]().
- **MSGC Integration**: The generated Makefile includes rules to run `opp_msgtool` (aliased as `$(MSGC)`) on `.msg` files to produce `_m.cc` and `_m.h` files [ui/org.omnetpp.cdt/src/org/omnetpp/cdt/build/Makefile.TEMPLATE:170-174]().
- **Out-of-Directory Builds**: The `-O` option specifies the output tree, defaulting to `out/` [src/utils/opp_makemake:33-33]().

Sources: [src/utils/opp_makemake:33-34](), [src/utils/opp_makemake:44-45](), [src/utils/opp_makemake:47-47](), [ui/org.omnetpp.cdt/src/org/omnetpp/cdt/build/Makefile.TEMPLATE:170-174]()

## 5. Common Utility Library

The `common` library provides foundational utilities used across all OMNeT++ subsystems, including string manipulation, file I/O, unit conversion, and platform-independent wrappers.

### 5.1 String and File Utilities
- **String Manipulation**: `stringutil.cc` provides high-performance string operations like `opp_trim`, `opp_quotestr`, and `opp_parsequotedstr` [src/common/stringutil.cc:43-53](), [src/common/stringutil.cc:163-191](). It includes a robust `printf`-style formatter `opp_stringf` [src/common/stringutil.cc:204-209]().
- **File Operations**: `fileutil.cc` abstracts filesystem differences (e.g., path separators, directory creation) and provides utilities like `opp_abspath` and `opp_mkdirp` [src/common/fileutil.cc:1-10]().
- **BigDecimal**: `bigdecimal.cc` implements high-precision decimal arithmetic, essential for accurate simulation time representation [src/common/bigdecimal.cc:25-30]().

### 5.2 Unit Conversion
The `UnitConversion` class handles physical units and their conversions (e.g., time, bitrates, distances). It uses a `unitTable` containing linear and logarithmic units [src/common/unitconversion.cc:39-135]().

### 5.3 Platform Dependency (platdep)
The `platdep` directory contains headers that bridge platform-specific APIs. This includes timing functions, dynamic library loading, and process management [src/common/stringutil.cc:24-24]().

**Title: Common Utility Library Structure**
```mermaid
classDiagram
    class StringUtil {
        +opp_trim(std::string)
        +opp_quotestr(std::string)
        +opp_stringf(const char*, ...)
        +opp_isblank(const char*)
    }
    class FileUtil {
        +opp_mkdirp(const char*)
        +opp_abspath(const char*)
        +opp_splitpath(const char*)
    }
    class UnitConversion {
        +unitTable[]
        +convert(double, const char*, const char*)
        +parseQuantity(const char*, std::string&)
    }
    class BigDecimal {
        -int64_t intVal
        -int scale
        +operator+()
        +str()
    }
    class CommonUtil {
        +opp_runtime_error
        +opp_isspace(char)
    }
    StringUtil ..> CommonUtil
    FileUtil ..> CommonUtil
    UnitConversion ..> StringUtil
```
Sources: [src/common/stringutil.h:26-215](), [src/common/stringutil.cc:30-233](), [src/common/bigdecimal.cc:25-30](), [src/common/unitconversion.cc:39-135](), [src/common/commonutil.h:24-25](), [include/omnetpp/platdep/platmisc.h:1-10](), [include/omnetpp/platdep/timeutil.h:1-10]()

## 6. Build Infrastructure Implementation

The top-level build orchestrates the compilation of core components (`common`, `sim`, `envir`, `qtenv`, etc.) and samples.

### 6.1 Component Build Order
Components are built in a specific order to satisfy internal dependencies [Makefile:123-132]().
- `sim` (the kernel) depends on `nedxml` and `common` [Makefile:128-128]().
- `envir` depends on `sim` [Makefile:125-125]().
- `cmdenv` and `qtenv` depend on `envir` [Makefile:126-126]().
- `qtenv` also depends on `layout` [Makefile:127-127]().

Sources: [Makefile:123-132]()

### 6.2 Incremental Builds and COPTS
To ensure correctness when configuration changes, Makefiles track compiler options in a hidden file `.last-copts`. If `COPTS` changes, all object files are invalidated.

```makefile
# Example from src/sim/Makefile:98-102
COPTS_FILE = $O/.last-copts
ifneq ("$(COPTS)","$(shell cat $(COPTS_FILE) 2>/dev/null || echo '')")
  $(shell $(MKPATH) "$O")
  $(file >$(COPTS_FILE),$(COPTS))
endif
```
Sources: [src/sim/Makefile:98-102]()

### 6.3 Library and Binary Placement
- **Shared Libraries**: Placed in `$(OMNETPP_BIN_DIR)` on Windows (as DLLs) and `$(OMNETPP_LIB_DIR)` on Unix [src/sim/Makefile:14-23]().
- **Static Libraries**: Always placed in `$(OMNETPP_LIB_DIR)` [src/sim/Makefile:143-148]().
- **Executables**: `opp_run` and sample binaries are placed in `$(OMNETPP_BIN_DIR)` via copy rules [src/sim/Makefile:157-162]().

Sources: [Makefile.inc.in:77-80](), [src/sim/Makefile:14-23](), [src/sim/Makefile:143-148](), [src/sim/Makefile:157-162]()

---

# Page: Environment Setup (setenv, install.sh)

# Environment Setup (setenv, install.sh)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.opp_shell/flake.lock](.opp_shell/flake.lock)
- [.opp_shell/flake.nix](.opp_shell/flake.nix)
- [doc/src/installguide/ch-archlinux.rst](doc/src/installguide/ch-archlinux.rst)
- [doc/src/installguide/ch-build-options.rst](doc/src/installguide/ch-build-options.rst)
- [doc/src/installguide/ch-fedora.rst](doc/src/installguide/ch-fedora.rst)
- [doc/src/installguide/ch-generic-unix.rst](doc/src/installguide/ch-generic-unix.rst)
- [doc/src/installguide/ch-intro.rst](doc/src/installguide/ch-intro.rst)
- [doc/src/installguide/ch-macos.rst](doc/src/installguide/ch-macos.rst)
- [doc/src/installguide/ch-nixos.rst](doc/src/installguide/ch-nixos.rst)
- [doc/src/installguide/ch-opensuse.rst](doc/src/installguide/ch-opensuse.rst)
- [doc/src/installguide/ch-redhat.rst](doc/src/installguide/ch-redhat.rst)
- [doc/src/installguide/ch-supported-linux.rst](doc/src/installguide/ch-supported-linux.rst)
- [doc/src/installguide/ch-ubuntu.rst](doc/src/installguide/ch-ubuntu.rst)
- [doc/src/installguide/ch-windows-omnest.rst](doc/src/installguide/ch-windows-omnest.rst)
- [doc/src/installguide/ch-windows-omnetpp.rst](doc/src/installguide/ch-windows-omnetpp.rst)
- [doc/src/installguide/index.rst](doc/src/installguide/index.rst)
- [install.sh](install.sh)
- [setenv](setenv)
- [src/utils/flake.lock](src/utils/flake.lock)
- [src/utils/flake.nix](src/utils/flake.nix)

</details>



## Purpose and Scope

This document describes the OMNeT++ environment setup system, which prepares the user's shell and system for building and using OMNeT++. This includes the `setenv` shell script for configuring environment variables and the `install.sh` script for installing system dependencies across various Linux distributions, macOS, and NixOS.

The environment setup system performs two key functions:
1.  **Environment configuration** via `setenv`: Sets `PATH`, `LD_LIBRARY_PATH`, `PYTHONPATH`, and other variables required for OMNeT++ tools [[setenv:5-11]]().
2.  **Dependency management** via `install.sh`: Installs compilers, libraries, and Python packages needed to build OMNeT++ [[install.sh:26-36]]().

## Environment Setup Workflow

The typical workflow for setting up OMNeT++ involves running `install.sh` (which internally sources `setenv`) or manually sourcing `setenv` followed by building the framework.

### Setup Process Data Flow
The following diagram illustrates how the setup scripts interact with the system and each other.

**Diagram: Environment Initialization Data Flow**
```mermaid
graph TB
    User["User"]
    InstallSh["install.sh"]
    Setenv["setenv"]
    DetectOS["detect_os_and_pkg_manager"]
    InstallDeps["install_deps"]
    SetupPython["install_python_deps"]
    Venv[".venv/bin/activate"]
    
    User -->|"./install.sh"| InstallSh
    User -->|"source setenv"| Setenv
    InstallSh -->|sources| Setenv
    Setenv -->|sets| EnvVars["PATH, PYTHONPATH, etc."]
    InstallSh --> DetectOS
    DetectOS --> InstallDeps
    InstallDeps --> SetupPython
    SetupPython -->|"creates/activates"| Venv
    Setenv -->|"activates if exists"| Venv
```
Sources: [[setenv:5-15]](), [[setenv:96-99]](), [[install.sh:98-115]](), [[install.sh:118-207]]()

## The setenv Script

### Core Functionality
The `setenv` script [[setenv:1-100]]() is a Bash script designed to configure the shell environment. It supports two primary modes of operation:

| Mode | Syntax | Effect |
|------|--------|--------|
| **Sourcing** | `source setenv` | Configures the current shell session [[setenv:13-14]](). |
| **Executing** | `./setenv <command>` | Starts a command in a properly set up environment [[setenv:8-11]](). |

The script performs a root directory check by looking for `configure.user`, `include/omnetpp.h`, and the `Version` file [[setenv:38-45]]().

### Environment Variable Configuration
The script exports several critical variables to ensure tools like `opp_run` and the IDE function correctly:

*   **PATH**: Prepends `$__omnetpp_root_dir/bin` [[setenv:154]]().
*   **PYTHONPATH**: Prepends `$__omnetpp_root_dir/python` [[setenv:155]]().
*   **OMNETPP_IMAGE_PATH**: Prepends `$__omnetpp_root_dir/images` [[setenv:156]]().

### Platform-Specific Configuration

#### macOS with Homebrew
On macOS, if the `brew` command is available and the user is not already in a Nix shell, the script automatically detects and activates Homebrew-installed dependencies like `qt@6`, `bison`, `flex`, and `pkg-config` [[setenv:104-113]](). It also prepends the Homebrew `llvm` and `make` paths to the `PATH` [[setenv:106-111]]().

#### NixOS Integration
NixOS handling is specialized. If the script detects it is running on NixOS and not already inside an `opp_shell`, it uses Nix Flakes to load the environment [[setenv:79-83]]().
*   **Sourcing**: Invokes `nix print-dev-env` on the `.opp_shell` flake [[setenv:81]]().
*   **Executing**: Uses `exec nix develop` to enter the flake-defined shell [[setenv:93]]().

### Python Virtual Environment
The script checks for a local virtual environment at `$__root_dir/.venv/bin/activate`. If found, it is sourced at the very beginning of the script to ensure `PATH` modifications are handled correctly by the virtualenv activation logic [[setenv:69-72]]().

Sources: [[setenv:69-72]](), [[setenv:79-83]](), [[setenv:90-98]](), [[setenv:104-114]](), [[setenv:154-156]]()

## The install.sh Script

The `install.sh` script [[install.sh:1-37]]() provides a high-level entry point for new users to prepare their system.

### Dependency Installation (`install_deps`)
The script contains logic to detect the Linux distribution via `/etc/os-release` and use the appropriate package manager [[install.sh:119-207]]().

| Distribution | Package Manager | Key Packages Installed |
|--------------|-----------------|------------------------|
| **Ubuntu/Debian** | `apt` | `clang`, `lld`, `qt6-base-dev`, `libxml2-dev` [[install.sh:127-139]]() |
| **Fedora** | `dnf` | `qt6-qtbase-devel`, `libxml2-devel`, `ccache` [[install.sh:141-153]]() |
| **RHEL/AlmaLinux**| `dnf` | `epel-release`, `elfutils-devel` [[install.sh:155-167]]() |
| **OpenSUSE** | `zypper` | `python311-devel`, `libQt6Svg6` [[install.sh:169-188]]() |
| **Arch Linux** | `pacman` | `python`, `python-pip`, `libxml2`, `zlib` [[install.sh:190-202]]() |

### Python Dependency Management
The `install_python_deps` function [[install.sh:99-116]]() automates the creation of a virtual environment using `python3 -m venv .venv` [[install.sh:105]](). It then installs requirements from `python/requirements.txt` using `pip` [[install.sh:115]]().

### Configuration and Build
Unless the `--no-build` flag is provided [[install.sh:20]](), the script automatically transitions from dependency installation to framework compilation (behavior documented in installation guides):
1. Sets up the Python environment [[install.sh:99]]().
2. Detects and installs OS-specific packages [[install.sh:119]]().

Sources: [[install.sh:99-207]](), [[doc/src/installguide/ch-supported-linux.rst:139-168]]()

## NixOS Flake Integration

For NixOS users, the repository provides a Flake in `.opp_shell/flake.nix` [[.opp_shell/flake.nix:1-150]]() to provide a reproducible development environment.

### Code Entity Space: Nix Flake Components
The following diagram maps the Nix code entities to the system requirements.

**Diagram: NixOS Flake Code Entities**
```mermaid
classDiagram
    class Flake {
        <<file>>
        ".opp_shell/flake.nix"
    }
    class devTools {
        "ccache"
        "gcc"
        "lld"
        "gnumake"
        "bison"
        "flex"
    }
    class runtimeLibs {
        "zlib"
        "elfutils"
        "qt6.qtbase"
        "openscenegraph"
        "python3.withPackages"
    }
    class ideDependencies {
        "gtk3"
        "webkitgtk_4_1"
        "adw-gtk3"
    }
    class nativeEnv {
        "name: opp_shell"
        "shellHook()"
    }

    Flake --> devTools : "defines devTools"
    Flake --> runtimeLibs : "defines runtimeLibs"
    Flake --> ideDependencies : "defines ideDependencies"
    Flake --> nativeEnv : "creates nativeEnv via mkShell"
    nativeEnv ..> devTools : "nativeBuildInputs"
    nativeEnv ..> runtimeLibs : "buildInputs"
```
Sources: [[.opp_shell/flake.nix:15-107]](), [[.opp_shell/flake.nix:109-144]]()

### Shell Hook and Environment
The `shellHook` in the Nix flake ensures that once the shell is entered:
1. `LD_LIBRARY_PATH` is updated to include the Nix store paths for `runtimeLibs` [[.opp_shell/flake.nix:126]]().
2. `NIX_LD_LIBRARY_PATH` is set for unpatched binaries (like the Eclipse-based IDE) [[.opp_shell/flake.nix:120]]().
3. The `setenv` script is automatically sourced to finalize the OMNeT++ specific variables [[.opp_shell/flake.nix:140]]().

Sources: [[.opp_shell/flake.nix:122-143]]()

## Python Environment for Scave

The Python environment is particularly critical for the Scave (Simulation Result Analysis and Visualization) subsystem. The environment setup ensures that the required libraries (e.g., `matplotlib`, `numpy`, `pandas`) are available either in the virtual environment or the Nix shell [[.opp_shell/flake.nix:92-95]]() [[install.sh:115]]().

### Code Entity Space: Environment to Tooling Mapping
This diagram maps the environment configuration entities to the tools they enable.

**Diagram: Environment Entity Mapping**
```mermaid
graph LR
    subgraph "Configuration Scripts"
        SE["setenv"]
        INS["install.sh"]
        FLK[".opp_shell/flake.nix"]
    end

    subgraph "System Entities"
        VENV[".venv/bin/activate"]
        BREW["Homebrew (macOS)"]
        APT["apt (Ubuntu)"]
    end

    subgraph "OMNeT++ Tools"
        IDE["opp_ide"]
        RUN["opp_run"]
        MSGC["opp_msgc"]
        CHART["opp_charttool"]
    end

    INS -->|creates| VENV
    SE -->|activates| VENV
    SE -->|configures| BREW
    FLK -->|provides| RUN
    VENV -->|enables| CHART
    SE -->|sets PATH for| IDE
    SE -->|sets PATH for| RUN
    SE -->|sets PATH for| MSGC
```
Sources: [[setenv:8-11]](), [[setenv:104-113]](), [[install.sh:105]](), [[.opp_shell/flake.nix:15-34]]()

---

# Page: Distribution and Packaging

# Distribution and Packaging

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/build_release.yml](.github/workflows/build_release.yml)
- [.github/workflows/build_tests.yml](.github/workflows/build_tests.yml)
- [.github/workflows/main_tests.yml](.github/workflows/main_tests.yml)
- [Makefile](Makefile)
- [releng/.gitignore](releng/.gitignore)
- [releng/README](releng/README)
- [releng/build-omnetpp-dist](releng/build-omnetpp-dist)
- [releng/build-omnetpp-docker-images](releng/build-omnetpp-docker-images)
- [releng/build-omnetpp-ide-linux](releng/build-omnetpp-ide-linux)
- [releng/docker-build.sh](releng/docker-build.sh)
- [releng/dockerfiles/cross-compilers/Dockerfile](releng/dockerfiles/cross-compilers/Dockerfile)
- [releng/dockerfiles/cross-compilers/build](releng/dockerfiles/cross-compilers/build)
- [releng/dockerfiles/distrobuild-base/Dockerfile](releng/dockerfiles/distrobuild-base/Dockerfile)
- [releng/dockerfiles/distrobuild-base/build](releng/dockerfiles/distrobuild-base/build)
- [releng/dockerfiles/distrobuild/.gitignore](releng/dockerfiles/distrobuild/.gitignore)
- [releng/dockerfiles/distrobuild/Dockerfile](releng/dockerfiles/distrobuild/Dockerfile)
- [releng/dockerfiles/distrobuild/build](releng/dockerfiles/distrobuild/build)
- [releng/ide/java/build-ide-java](releng/ide/java/build-ide-java)
- [releng/ide/native/Makefile.inc.linux.aarch64](releng/ide/native/Makefile.inc.linux.aarch64)
- [releng/ide/native/Makefile.inc.linux.x86_64](releng/ide/native/Makefile.inc.linux.x86_64)
- [releng/ide/native/Makefile.inc.macos](releng/ide/native/Makefile.inc.macos)
- [releng/ide/native/Makefile.inc.win32.x86_64](releng/ide/native/Makefile.inc.win32.x86_64)
- [releng/ide/native/NOTE](releng/ide/native/NOTE)
- [releng/ide/native/build-ide-native](releng/ide/native/build-ide-native)
- [releng/ide/native/force_link_glibc_2.34.h](releng/ide/native/force_link_glibc_2.34.h)
- [releng/makedist](releng/makedist)
- [releng/makedist-core](releng/makedist-core)
- [releng/makedist-linux.aarch64](releng/makedist-linux.aarch64)
- [releng/makedist-linux.x86_64](releng/makedist-linux.x86_64)
- [releng/makedist-macos.aarch64](releng/makedist-macos.aarch64)
- [releng/makedist-macos.x86_64](releng/makedist-macos.x86_64)
- [releng/makedist-omnetpp.sh](releng/makedist-omnetpp.sh)
- [releng/makedist-win32.x86_64](releng/makedist-win32.x86_64)
- [releng/overlay/win32.x86_64/install_vcenv.sh](releng/overlay/win32.x86_64/install_vcenv.sh)
- [releng/overlay/win32.x86_64/mingwenv.cmd](releng/overlay/win32.x86_64/mingwenv.cmd)
- [releng/overlay/win32.x86_64/opp_shell.cmd](releng/overlay/win32.x86_64/opp_shell.cmd)
- [releng/overlay/win32.x86_64/tools/win32.x86_64/dev/mqueue/.empty](releng/overlay/win32.x86_64/tools/win32.x86_64/dev/mqueue/.empty)
- [releng/overlay/win32.x86_64/tools/win32.x86_64/dev/shm/.empty](releng/overlay/win32.x86_64/tools/win32.x86_64/dev/shm/.empty)
- [releng/overlay/win32.x86_64/tools/win32.x86_64/etc/profile.d/omnetpp.sh](releng/overlay/win32.x86_64/tools/win32.x86_64/etc/profile.d/omnetpp.sh)
- [releng/overlay/win32.x86_64/vcenv.cmd](releng/overlay/win32.x86_64/vcenv.cmd)
- [releng/overlay/win32.x86_64/vcpkg.json](releng/overlay/win32.x86_64/vcpkg.json)
- [ui/.mvn/extensions.xml](ui/.mvn/extensions.xml)
- [ui/.mvn/maven.config](ui/.mvn/maven.config)
- [ui/features/org.omnetpp.ide.omnetpp/.project](ui/features/org.omnetpp.ide.omnetpp/.project)
- [ui/features/org.omnetpp.ide.omnetpp/build.properties](ui/features/org.omnetpp.ide.omnetpp/build.properties)
- [ui/features/org.omnetpp.ide/feature.xml](ui/features/org.omnetpp.ide/feature.xml)
- [ui/features/org.omnetpp.ide/p2.inf](ui/features/org.omnetpp.ide/p2.inf)
- [ui/org.omnetpp.ide.nativelibs.win32.x86_64/META-INF/MANIFEST.MF](ui/org.omnetpp.ide.nativelibs.win32.x86_64/META-INF/MANIFEST.MF)
- [ui/org.omnetpp.ide.nativelibs.win32.x86_64/build.properties](ui/org.omnetpp.ide.nativelibs.win32.x86_64/build.properties)
- [ui/org.omnetpp.ide.nativelibs/common.i](ui/org.omnetpp.ide.nativelibs/common.i)
- [ui/org.omnetpp.ide.nativelibs/eventlog.i](ui/org.omnetpp.ide.nativelibs/eventlog.i)
- [ui/org.omnetpp.ide.nativelibs/jprogressmonitor.cc](ui/org.omnetpp.ide.nativelibs/jprogressmonitor.cc)
- [ui/org.omnetpp.ide.nativelibs/jprogressmonitor.h](ui/org.omnetpp.ide.nativelibs/jprogressmonitor.h)
- [ui/org.omnetpp.ide.nativelibs/loadlib.i](ui/org.omnetpp.ide.nativelibs/loadlib.i)
- [ui/org.omnetpp.ide.nativelibs/map_oldapi.i](ui/org.omnetpp.ide.nativelibs/map_oldapi.i)
- [ui/org.omnetpp.ide.nativelibs/nedxml.i](ui/org.omnetpp.ide.nativelibs/nedxml.i)
- [ui/org.omnetpp.ide.nativelibs/stacktrace.i](ui/org.omnetpp.ide.nativelibs/stacktrace.i)
- [ui/pom.xml](ui/pom.xml)
- [ui/releng/org.omnetpp.ide.configuration/omnetpp-update-sites.xml](ui/releng/org.omnetpp.ide.configuration/omnetpp-update-sites.xml)
- [ui/releng/org.omnetpp.ide.omnetpp.product/omnetpp.product](ui/releng/org.omnetpp.ide.omnetpp.product/omnetpp.product)

</details>



This page describes the OMNeT++ distribution and packaging infrastructure. It covers the `makedist` scripts, Docker-based build environments, platform-specific package creation for Linux, macOS, and Windows, and the IDE build process using Maven/Tycho.

## Overview

The distribution process transforms the source tree into installable packages for various platforms. This involves compiling the simulation kernel, utilities, and documentation, as well as building the Eclipse-based IDE for multiple architectures.

Key components of the distribution system:
- **`releng/makedist`**: The primary entry point for creating a distribution [releng/makedist:1-13]().
- **Docker Build Infrastructure**: Provides reproducible build environments with pre-installed toolchains [releng/docker-build.sh:6-19]().
- **Maven/Tycho**: Orchestrates the Java and Eclipse-based IDE build [ui/pom.xml:39-43]().
- **Platform Toolchains**: Bundled MinGW/Clang toolchains for Windows and macOS cross-compilation [releng/makedist:48-55]().

Sources: [releng/makedist:1-13](), [releng/docker-build.sh:6-19](), [ui/pom.xml:39-43](), [releng/makedist:48-55]()

## Distribution Script (makedist)

The `makedist` script handles the orchestration of the entire build process. It manages versioning, documentation generation, IDE compilation, and final archive creation.

### Data Flow and Execution Logic

"Distribution Pipeline"
```mermaid
graph TD
    Start["releng/makedist"] --> Version["Read 'Version' file & set BUILDID"]
    Version --> Preproc["Run releng/makedist-omnetpp.sh"]
    Preproc --> Tweak["Tweak configure.in & doc/ files"]
    Tweak --> Config["./configure (WITH_QTENV=no)"]
    
    subgraph "Documentation"
        Config --> Doc["make doc"]
    end
    
    subgraph "IDE Build"
        Doc --> IDENative["releng/ide/native/build-ide-native"]
        IDENative --> IDEJava["releng/ide/java/build-ide-java (Maven/Tycho)"]
    end
    
    subgraph "Packaging"
        IDEJava --> Export["git checkout-index to out/dist/"]
        Export --> CopyTools["Copy platform tools (MinGW/macOS)"]
        CopyTools --> Archive["Create .tgz / .7z"]
    end
    
    Archive --> End["Distribution Packages in out/dist/"]
```

**Implementation Details:**
- **Versioning**: The script extracts the version from the `Version` file and generates a `BUILDID` based on the date and git commit hash [releng/makedist:81-85]().
- **Edition Handling**: It sources edition-specific scripts like `releng/makedist-omnetpp.sh` to apply branding or commercial/academic logic [releng/makedist:92]().
- **Documentation**: It builds the Simulation Manual, User Guide, and API documentation using Doxygen and LaTeX [releng/makedist:136-144]().
- **Archive Creation**: It uses `git checkout-index` to ensure only version-controlled files (plus generated docs and IDE) are included in the package [releng/makedist:171]().

Sources: [releng/makedist:1-171](), [releng/makedist-omnetpp.sh:1-7]()

---

## Docker-Based Build Infrastructure

To ensure consistency across releases, OMNeT++ uses Docker containers for building distribution packages. This environment contains all necessary cross-compilers and Eclipse build dependencies.

### Build Image Hierarchy

"Docker Image Construction"
```mermaid
graph BT
    Base["distrobuild-base<br/>(Ubuntu 22.04 + macOS 13.3 SDK)"]
    Distro["distrobuild<br/>(ghcr.io/omnetpp/distrobuild)"]
    Repo["omnetpp-repo<br/>(Local Git Clone)"]
    Tools["tools/<br/>(Windows/macOS Toolchains)"]

    Distro --> Base
    Distro -.-> Repo
    Distro -.-> Tools
```

**Key Files:**
- **`releng/dockerfiles/distrobuild/Dockerfile`**: Defines the build environment. It copies the Windows/macOS toolchains into `/root/tools` and performs a "dummy build" of the IDE to warm the Maven cache [releng/dockerfiles/distrobuild/Dockerfile:1-37]().
- **`releng/docker-build.sh`**: Sources the environment and runs the container with specific variables like `BUILD_LINUX_X86_64_DISTRO` or `BUILD_WIN32_X86_64_DISTRO` [releng/docker-build.sh:14-19]().
- **`releng/dockerfiles/distrobuild/build`**: A shell script to automate the creation of the `distrobuild` image, cloning the local repo to the context directory for artifact caching [releng/dockerfiles/distrobuild/build:1-15]().

Sources: [releng/dockerfiles/distrobuild/Dockerfile:1-52](), [releng/docker-build.sh:1-28](), [releng/dockerfiles/distrobuild/build:1-15]()

---

## IDE Build Process (Maven/Tycho)

The OMNeT++ IDE is built using Apache Maven and the Eclipse Tycho plugin. This allows building Eclipse plugins, features, and products from the command line.

### Tycho Configuration

The root `ui/pom.xml` defines the target platforms and environments [ui/pom.xml:73-79]():

| OS | Window System | Architecture |
|----|---------------|--------------|
| linux | gtk | x86_64 |
| linux | gtk | aarch64 |
| win32 | win32 | x86_64 |
| macosx | cocoa | x86_64 |
| macosx | cocoa | aarch64 |

### Native Library Integration
The IDE requires native helper libraries (e.g., for NED loading or result file indexing). These are built by `releng/ide/native/build-ide-native` and packaged into host-specific fragments defined in the IDE feature [ui/features/org.omnetpp.ide/feature.xml:38-59](). These fragments include:
- `org.omnetpp.ide.nativelibs.linux.x86_64` [ui/features/org.omnetpp.ide/feature.xml:39-42]()
- `org.omnetpp.ide.nativelibs.linux.aarch64` [ui/features/org.omnetpp.ide/feature.xml:45-48]()
- `org.omnetpp.ide.nativelibs.win32.x86_64` [ui/features/org.omnetpp.ide/feature.xml:56-59]()
- `org.omnetpp.ide.nativelibs.macosx` [ui/features/org.omnetpp.ide/feature.xml:51-54]()

### Maven Profiles
The POM uses profiles to distinguish between `omnetpp` and `omnest` (commercial) builds. The `omnetpp` profile uses `maven-antrun-plugin` to replace version tokens and set `IS_COMMERCIAL = false` in Java source files [ui/pom.xml:117-148]().

Sources: [ui/pom.xml:1-113](), [ui/features/org.omnetpp.ide/feature.xml:1-153](), [ui/releng/org.omnetpp.ide.omnetpp.product/omnetpp.product:1-81]()

---

## Platform-Specific Build Configurations

OMNeT++ provides specific build logic for different platforms used during distribution packaging, particularly for Windows where a complete toolchain is bundled.

### Windows (x86_64) Packaging
The Windows build utilizes a specific `Makefile.inc` fragment [releng/ide/native/Makefile.inc.win32.x86_64:1-10]().
- **Toolchain**: Uses `x86_64-w64-mingw32-clang` and related utilities [releng/ide/native/Makefile.inc.win32.x86_64:125-154]().
- **Linking**: Defaults to static libraries (`SHARED_LIBS = no`) for the IDE native helper to ensure portability [releng/ide/native/Makefile.inc.win32.x86_64:31]().
- **Binaries**: Produces `.exe` executables and `.dll` shared libraries [releng/ide/native/Makefile.inc.win32.x86_64:189-195]().

### Linux Build Modes
The build system supports multiple modes defined in `Makefile.inc`:
- **release**: Optimized build with `-O3` [releng/ide/native/Makefile.inc.linux.x86_64:131]().
- **debug**: Build with `-O0` and debug symbols [releng/ide/native/Makefile.inc.linux.x86_64:130]().
- **sanitize**: Enables AddressSanitizer and UndefinedBehaviorSanitizer [releng/ide/native/Makefile.inc.linux.x86_64:129]().

Sources: [releng/ide/native/Makefile.inc.win32.x86_64:1-255](), [releng/ide/native/Makefile.inc.linux.x86_64:1-133]()

---

## Continuous Integration and Release Workflow

GitHub Actions are used to automate the creation of release artifacts and verify them across multiple environments.

### Build Release Workflow (`build_release.yml`)

"CI/CD Release Pipeline"
```mermaid
graph LR
    Push["Push to Master"] --> BuildIDE["Job: build_ide<br/>(releng/build-omnetpp-dist)"]
    BuildIDE --> Upload["Upload Artifacts<br/>(linux, macos, windows)"]
    
    Upload --> TestNative["Job: install_natively<br/>(Ubuntu, macOS, Windows)"]
    Upload --> TestDocker["Job: install_in_docker<br/>(Fedora, Arch, Debian, etc.)"]
    
    TestNative --> Verify["Run Aloha Sample"]
    TestDocker --> Verify
```

**Workflow Steps:**
1. **`build_ide`**: Executes `releng/build-omnetpp-dist` on an Ubuntu runner to create the distribution archives [.github/workflows/build_release.yml:45-47]().
2. **Artifact Upload**: Stores the resulting `.tgz` and `.7z` files as GitHub Action artifacts [.github/workflows/build_release.yml:50-61]().
3. **Verification**: Downloads the artifacts on various operating systems, runs `./install.sh -y`, and executes the `aloha` sample simulation in `Cmdenv` to ensure the package is functional [.github/workflows/build_release.yml:122-128]().
4. **Docker Testing**: Validates the Linux distribution across multiple base images including `ubuntu`, `fedora`, `archlinux`, and `debian` [.github/workflows/build_release.yml:130-165]().

Sources: [.github/workflows/build_release.yml:1-165]()

---

# Page: User Interfaces

# User Interfaces

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [include/omnetpp/cenvir.h](include/omnetpp/cenvir.h)
- [include/omnetpp/cnullenvir.h](include/omnetpp/cnullenvir.h)
- [include/omnetpp/csimulation.h](include/omnetpp/csimulation.h)
- [src/cmdenv/cmdenv.cc](src/cmdenv/cmdenv.cc)
- [src/cmdenv/cmdenv.h](src/cmdenv/cmdenv.h)
- [src/envir/envirbase.cc](src/envir/envirbase.cc)
- [src/envir/envirbase.h](src/envir/envirbase.h)
- [src/envir/evmain.cc](src/envir/evmain.cc)
- [src/envir/main.cc](src/envir/main.cc)
- [src/envir/startup.cc](src/envir/startup.cc)
- [src/qtenv/comboselectiondialog.cc](src/qtenv/comboselectiondialog.cc)
- [src/qtenv/comboselectiondialog.ui](src/qtenv/comboselectiondialog.ui)
- [src/qtenv/compoundmoduleitem.cc](src/qtenv/compoundmoduleitem.cc)
- [src/qtenv/compoundmoduleitem.h](src/qtenv/compoundmoduleitem.h)
- [src/qtenv/inspector.cc](src/qtenv/inspector.cc)
- [src/qtenv/inspector.h](src/qtenv/inspector.h)
- [src/qtenv/inspectorutil.cc](src/qtenv/inspectorutil.cc)
- [src/qtenv/inspectorutil.h](src/qtenv/inspectorutil.h)
- [src/qtenv/mainwindow.cc](src/qtenv/mainwindow.cc)
- [src/qtenv/mainwindow.h](src/qtenv/mainwindow.h)
- [src/qtenv/mainwindow.ui](src/qtenv/mainwindow.ui)
- [src/qtenv/modulecanvasviewer.cc](src/qtenv/modulecanvasviewer.cc)
- [src/qtenv/modulecanvasviewer.h](src/qtenv/modulecanvasviewer.h)
- [src/qtenv/moduleinspector.cc](src/qtenv/moduleinspector.cc)
- [src/qtenv/moduleinspector.h](src/qtenv/moduleinspector.h)
- [src/qtenv/qtenv.cc](src/qtenv/qtenv.cc)
- [src/qtenv/qtenv.h](src/qtenv/qtenv.h)
- [src/qtenv/qtenv.pro](src/qtenv/qtenv.pro)
- [src/qtenv/qtutil.cc](src/qtenv/qtutil.cc)
- [src/qtenv/qtutil.h](src/qtenv/qtutil.h)
- [src/qtenv/runselectiondialog.cc](src/qtenv/runselectiondialog.cc)
- [src/qtenv/runselectiondialog.h](src/qtenv/runselectiondialog.h)
- [src/qtenv/runselectiondialog.ui](src/qtenv/runselectiondialog.ui)
- [src/qtenv/submoduleitem.cc](src/qtenv/submoduleitem.cc)
- [src/qtenv/submoduleitem.h](src/qtenv/submoduleitem.h)
- [src/sim/csimulation.cc](src/sim/csimulation.cc)
- [ui/org.omnetpp.main/about.properties](ui/org.omnetpp.main/about.properties)
- [ui/org.omnetpp.main/plugin.properties](ui/org.omnetpp.main/plugin.properties)

</details>



This page provides an overview of the user interface (UI) systems in OMNeT++, focusing on the two primary environments for running and interacting with simulations: the graphical **Qtenv** and the command-line **Cmdenv**. Both interfaces are implementations of the simulation environment class `EnvirBase`, which bridges the simulation kernel to the user.

## Architecture Overview

OMNeT++ separates the simulation engine from the user interface. The `cEnvir` interface defines how the kernel communicates with the outside world [include/omnetpp/cenvir.h:43-43](), and `EnvirBase` provides a common base for concrete UI implementations [src/envir/envirbase.h:123-123](). Concrete applications are registered using the `Register_OmnetApp` macro [src/qtenv/qtenv.cc:130-130]().

### Interface Hierarchy and Logic Flow
The following diagram illustrates how the simulation kernel interacts with the concrete UI implementations through the `cEnvir` abstraction.

Title: Simulation Environment Class Hierarchy
```mermaid
graph TD
    subgraph "Simulation_Kernel_Space"
        cSimulation["class cSimulation (src/sim/csimulation.cc)"]
    end

    subgraph "Environment_Abstraction"
        cEnvir["class cEnvir (include/omnetpp/cenvir.h)"]
        EnvirBase["class EnvirBase (src/envir/envirbase.h)"]
    end

    subgraph "User_Interface_Space"
        Qtenv["class Qtenv (src/qtenv/qtenv.h)"]
        Cmdenv["class Cmdenv (src/cmdenv/cmdenv.h)"]
    end

    cSimulation -->|calls| cEnvir
    cEnvir <|-- EnvirBase
    EnvirBase <|-- Qtenv
    EnvirBase <|-- Cmdenv
```

Sources:
- [src/envir/envirbase.h:123-124]()
- [src/qtenv/qtenv.h:107-108]()
- [src/cmdenv/cmdenv.h:55-55]()
- [src/sim/csimulation.cc:116-120]()

## Qtenv: Graphical User Interface

Qtenv is the primary environment for debugging, animating, and interactively exploring simulations. It is built on the Qt framework and provides a rich set of "Inspectors" to visualize the simulation state [src/qtenv/qtenv.cc:130-130]().

### Main Components
*   **MainWindow**: The top-level container managing the toolbar, status bars, and the docking system for inspectors [src/qtenv/mainwindow.cc:76-168](). It hosts the `simTimeLabel` and `eventNumLabel` for real-time status [src/qtenv/mainwindow.cc:121-134]().
*   **Inspectors**: Specialized windows for different object types. The `InspectorFactory` [src/qtenv/inspectorfactory.h:35-35]() determines which inspector to open for a given `cObject`. Common types include `ModuleInspector` [src/qtenv/moduleinspector.cc:92-150]() and `LogInspector` [src/qtenv/qtenv.h:53-53]().
*   **ModuleCanvasViewer**: Manages the 2D graphical representation of module hierarchies, connections, and message animations [src/qtenv/modulecanvasviewer.cc:68-142](). It uses a `CanvasRenderer` to draw `cFigure` objects [src/qtenv/modulecanvasviewer.cc:98-99]().
*   **LogBuffer**: A high-performance buffer that stores simulation log lines and message traffic for display in inspectors [src/qtenv/qtenv.h:30-30]().

For detailed information on the GUI application structure, see **[Qtenv: Qt-based Graphical Interface](#4.1)**.

### Rendering and Animation
Qtenv uses a layered rendering approach in the `ModuleCanvasViewer`. It translates simulation objects like `cFigure` and `cMessage` into graphical items using a dedicated rendering pipeline.
*   **FigureRenderer**: Logic for rendering various `cFigure` types into the Qt graphics scene [src/qtenv/figurerenderers.cc:1-50]().
*   **MessageAnimator**: Handles the visual "hops" of messages between modules and manages animation playback speed [src/qtenv/qtenv.h:58-58]().
*   **DisplayUpdateController**: Orchestrates the refresh rate and timing of GUI updates relative to simulation time [src/qtenv/qtenv.h:57-57]().

For details on the graphics pipeline, see **[Qtenv Rendering and Animation](#4.2)**.

Sources:
- [src/qtenv/qtenv.cc:130-130]()
- [src/qtenv/mainwindow.cc:76-168]()
- [src/qtenv/modulecanvasviewer.cc:72-99]()
- [src/qtenv/moduleinspector.cc:92-150]()

## Cmdenv: Command-line Interface

Cmdenv is optimized for batch execution and high-performance simulation runs where a GUI is not required, such as on clusters or for large-scale parameter studies [src/cmdenv/cmdenv.cc:1-15]().

### Key Features
*   **Express Mode**: A high-performance execution mode (controlled by `cmdenv-express-mode`) that minimizes console output to periodic status updates [src/cmdenv/cmdenv.cc:72-72]().
*   **Batch Processing**: Capability to run multiple iterations of a configuration sequentially. The `cmdenv-stop-batch-on-error` option determines behavior when a single run fails [src/cmdenv/cmdenv.cc:68-68]().
*   **Output Redirection**: Directs simulation `stdout` to per-run log files using configurable naming patterns via `cmdenv-output-file` [src/cmdenv/cmdenv.cc:70-71]().
*   **Fake GUI Mode**: Can invoke `refreshDisplay()` periodically even in CLI mode to support models that rely on display updates for logic [src/cmdenv/cmdenv.cc:84-84]().

For details on CLI configuration and batch execution, see **[Cmdenv: Command-line Interface](#4.3)**.

Sources:
- [src/cmdenv/cmdenv.cc:63-85]()
- [src/cmdenv/cmdenv.h:55-75]()

## Interface Comparison

| Feature | Qtenv (GUI) | Cmdenv (CLI) |
| :--- | :--- | :--- |
| **Primary Use** | Debugging, Visualization | Batch runs, Performance |
| **Execution Control** | Interactive via `MainWindow` actions [src/qtenv/mainwindow.h:103-107]() | Config-driven via `run()` [src/envir/envirbase.cc:191-191]() |
| **Animation** | Real-time 2D/3D via `MessageAnimator` [src/qtenv/qtenv.h:58-58]() | None (or `cmdenv-fake-gui`) [src/cmdenv/cmdenv.cc:84-84]() |
| **Log Handling** | Interactive `LogInspector` [src/qtenv/qtenv.h:53-53]() | Streamed to `stdout` or File [src/cmdenv/cmdenv.cc:70-71]() |
| **Stack Allocation** | Uses `qtenv-extra-stack` [src/qtenv/qtenv.cc:140-140]() | Uses `cmdenv-extra-stack` [src/cmdenv/cmdenv.cc:67-67]() |

## Common Environment Logic (`EnvirBase`)

Both interfaces inherit from `EnvirBase`, which implements the `cEnvir` interface and provides common simulation infrastructure [src/envir/envirbase.h:123-123]().

### Code Entity Relationship
The following diagram maps the logical environment features to the specific classes and files in the `envir` and UI directories.

Title: Environment Infrastructure Mapping
```mermaid
graph LR
    subgraph "Configuration_Management"
        EnvirOptions["struct EnvirOptions (src/envir/envirbase.h)"]
        Config_Options["CFGID_* (src/envir/envirbase.cc)"]
    end

    subgraph "Execution_Logic"
        EnvirBase_run["EnvirBase::run() (src/envir/envirbase.cc)"]
    end

    subgraph "Interface_Implementations"
        Qtenv_Class["class Qtenv (src/qtenv/qtenv.h)"]
        Cmdenv_Class["class Cmdenv (src/cmdenv/cmdenv.h)"]
    end

    EnvirOptions --> EnvirBase_run
    Config_Options --> EnvirBase_run
    EnvirBase_run --> Qtenv_Class
    EnvirBase_run --> Cmdenv_Class
```

Sources:
- [src/envir/envirbase.cc:112-150]()
- [src/envir/envirbase.h:77-127]()
- [src/qtenv/qtenv.h:73-102]()

---

# Page: Qtenv: Qt-based Graphical Interface

# Qtenv: Qt-based Graphical Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [doc/src/userguide/cpp-development.rst](doc/src/userguide/cpp-development.rst)
- [doc/src/userguide/ide-extensions.rst](doc/src/userguide/ide-extensions.rst)
- [doc/src/userguide/ini-editor.rst](doc/src/userguide/ini-editor.rst)
- [doc/src/userguide/intro.rst](doc/src/userguide/intro.rst)
- [doc/src/userguide/launcher.rst](doc/src/userguide/launcher.rst)
- [doc/src/userguide/msg-editor.rst](doc/src/userguide/msg-editor.rst)
- [doc/src/userguide/ned-editor.rst](doc/src/userguide/ned-editor.rst)
- [doc/src/userguide/neddoc.rst](doc/src/userguide/neddoc.rst)
- [doc/src/userguide/qtenv.rst](doc/src/userguide/qtenv.rst)
- [doc/src/userguide/result-analysis.rst](doc/src/userguide/result-analysis.rst)
- [doc/src/userguide/sequence-chart.rst](doc/src/userguide/sequence-chart.rst)
- [src/qtenv/canvasinspector.cc](src/qtenv/canvasinspector.cc)
- [src/qtenv/canvasinspector.h](src/qtenv/canvasinspector.h)
- [src/qtenv/canvasviewer.cc](src/qtenv/canvasviewer.cc)
- [src/qtenv/canvasviewer.h](src/qtenv/canvasviewer.h)
- [src/qtenv/chartgriditem.cc](src/qtenv/chartgriditem.cc)
- [src/qtenv/chartgriditem.h](src/qtenv/chartgriditem.h)
- [src/qtenv/comboselectiondialog.cc](src/qtenv/comboselectiondialog.cc)
- [src/qtenv/comboselectiondialog.h](src/qtenv/comboselectiondialog.h)
- [src/qtenv/comboselectiondialog.ui](src/qtenv/comboselectiondialog.ui)
- [src/qtenv/compoundmoduleitem.cc](src/qtenv/compoundmoduleitem.cc)
- [src/qtenv/compoundmoduleitem.h](src/qtenv/compoundmoduleitem.h)
- [src/qtenv/fileeditor.cc](src/qtenv/fileeditor.cc)
- [src/qtenv/fileeditor.h](src/qtenv/fileeditor.h)
- [src/qtenv/fileeditor.ui](src/qtenv/fileeditor.ui)
- [src/qtenv/genericobjectinspector.cc](src/qtenv/genericobjectinspector.cc)
- [src/qtenv/genericobjectinspector.h](src/qtenv/genericobjectinspector.h)
- [src/qtenv/genericobjecttreemodel.cc](src/qtenv/genericobjecttreemodel.cc)
- [src/qtenv/genericobjecttreemodel.h](src/qtenv/genericobjecttreemodel.h)
- [src/qtenv/genericobjecttreenodes.cc](src/qtenv/genericobjecttreenodes.cc)
- [src/qtenv/genericobjecttreenodes.h](src/qtenv/genericobjecttreenodes.h)
- [src/qtenv/highlighteritemdelegate.h](src/qtenv/highlighteritemdelegate.h)
- [src/qtenv/histograminspector.cc](src/qtenv/histograminspector.cc)
- [src/qtenv/histograminspector.h](src/qtenv/histograminspector.h)
- [src/qtenv/histograminspectorconfigdialog.cc](src/qtenv/histograminspectorconfigdialog.cc)
- [src/qtenv/histograminspectorconfigdialog.h](src/qtenv/histograminspectorconfigdialog.h)
- [src/qtenv/histogramview.cc](src/qtenv/histogramview.cc)
- [src/qtenv/histogramview.h](src/qtenv/histogramview.h)
- [src/qtenv/icons.qrc](src/qtenv/icons.qrc)
- [src/qtenv/icons/tools/filter_active.svg](src/qtenv/icons/tools/filter_active.svg)
- [src/qtenv/icons/tools/filter_off.svg](src/qtenv/icons/tools/filter_off.svg)
- [src/qtenv/icons/tools/sort.svg](src/qtenv/icons/tools/sort.svg)
- [src/qtenv/imagecache.cc](src/qtenv/imagecache.cc)
- [src/qtenv/imagecache.h](src/qtenv/imagecache.h)
- [src/qtenv/inspector.cc](src/qtenv/inspector.cc)
- [src/qtenv/inspector.h](src/qtenv/inspector.h)
- [src/qtenv/inspectorutil.cc](src/qtenv/inspectorutil.cc)
- [src/qtenv/inspectorutil.h](src/qtenv/inspectorutil.h)
- [src/qtenv/layersdialog.cc](src/qtenv/layersdialog.cc)
- [src/qtenv/layersdialog.h](src/qtenv/layersdialog.h)
- [src/qtenv/logbuffer.cc](src/qtenv/logbuffer.cc)
- [src/qtenv/logbuffer.h](src/qtenv/logbuffer.h)
- [src/qtenv/logfilterdialog.cc](src/qtenv/logfilterdialog.cc)
- [src/qtenv/logfilterdialog.h](src/qtenv/logfilterdialog.h)
- [src/qtenv/logfilterdialog.ui](src/qtenv/logfilterdialog.ui)
- [src/qtenv/logfinddialog.cc](src/qtenv/logfinddialog.cc)
- [src/qtenv/logfinddialog.h](src/qtenv/logfinddialog.h)
- [src/qtenv/logfinddialog.ui](src/qtenv/logfinddialog.ui)
- [src/qtenv/loginspector.cc](src/qtenv/loginspector.cc)
- [src/qtenv/loginspector.h](src/qtenv/loginspector.h)
- [src/qtenv/mainwindow.cc](src/qtenv/mainwindow.cc)
- [src/qtenv/mainwindow.h](src/qtenv/mainwindow.h)
- [src/qtenv/mainwindow.ui](src/qtenv/mainwindow.ui)
- [src/qtenv/modulecanvasviewer.cc](src/qtenv/modulecanvasviewer.cc)
- [src/qtenv/modulecanvasviewer.h](src/qtenv/modulecanvasviewer.h)
- [src/qtenv/moduleinspector.cc](src/qtenv/moduleinspector.cc)
- [src/qtenv/moduleinspector.h](src/qtenv/moduleinspector.h)
- [src/qtenv/objecttreeinspector.cc](src/qtenv/objecttreeinspector.cc)
- [src/qtenv/objecttreeinspector.h](src/qtenv/objecttreeinspector.h)
- [src/qtenv/outputvectorinspector.cc](src/qtenv/outputvectorinspector.cc)
- [src/qtenv/outputvectorinspector.h](src/qtenv/outputvectorinspector.h)
- [src/qtenv/outputvectorinspectorconfigdialog.cc](src/qtenv/outputvectorinspectorconfigdialog.cc)
- [src/qtenv/outputvectorinspectorconfigdialog.h](src/qtenv/outputvectorinspectorconfigdialog.h)
- [src/qtenv/outputvectorview.cc](src/qtenv/outputvectorview.cc)
- [src/qtenv/outputvectorview.h](src/qtenv/outputvectorview.h)
- [src/qtenv/preferencesdialog.cc](src/qtenv/preferencesdialog.cc)
- [src/qtenv/preferencesdialog.h](src/qtenv/preferencesdialog.h)
- [src/qtenv/preferencesdialog.ui](src/qtenv/preferencesdialog.ui)
- [src/qtenv/qtenv.cc](src/qtenv/qtenv.cc)
- [src/qtenv/qtenv.h](src/qtenv/qtenv.h)
- [src/qtenv/qtenv.pro](src/qtenv/qtenv.pro)
- [src/qtenv/qtutil.cc](src/qtenv/qtutil.cc)
- [src/qtenv/qtutil.h](src/qtenv/qtutil.h)
- [src/qtenv/runselectiondialog.cc](src/qtenv/runselectiondialog.cc)
- [src/qtenv/runselectiondialog.h](src/qtenv/runselectiondialog.h)
- [src/qtenv/runselectiondialog.ui](src/qtenv/runselectiondialog.ui)
- [src/qtenv/rununtildialog.cc](src/qtenv/rununtildialog.cc)
- [src/qtenv/rununtildialog.h](src/qtenv/rununtildialog.h)
- [src/qtenv/submoduleitem.cc](src/qtenv/submoduleitem.cc)
- [src/qtenv/submoduleitem.h](src/qtenv/submoduleitem.h)
- [src/qtenv/textviewerproviders.cc](src/qtenv/textviewerproviders.cc)
- [src/qtenv/textviewerproviders.h](src/qtenv/textviewerproviders.h)
- [src/qtenv/textviewerwidget.cc](src/qtenv/textviewerwidget.cc)
- [src/qtenv/textviewerwidget.h](src/qtenv/textviewerwidget.h)
- [src/qtenv/timelinegraphicsview.cc](src/qtenv/timelinegraphicsview.cc)
- [src/qtenv/timelinegraphicsview.h](src/qtenv/timelinegraphicsview.h)
- [src/qtenv/timelineinspector.cc](src/qtenv/timelineinspector.cc)
- [src/qtenv/timelineinspector.h](src/qtenv/timelineinspector.h)
- [src/qtenv/vectorplotitem.cc](src/qtenv/vectorplotitem.cc)
- [src/qtenv/vectorplotitem.h](src/qtenv/vectorplotitem.h)

</details>



This document describes Qtenv, the Qt-based graphical user interface for OMNeT++ simulations. Qtenv provides interactive simulation execution, visual inspection of network topology and module state, message animation, and log viewing capabilities. It is one of the two primary user interface implementations in OMNeT++; for the command-line interface, see [Cmdenv: Command-line Interface]().

## Overview

Qtenv is a Qt5-based GUI that allows users to execute simulations interactively, visualize network topology, animate message passing, inspect simulation objects, and view logs. It extends `EnvirBase` from the environment layer and implements the `cEnvir` interface to receive simulation events from the kernel.

The system is organized around the concept of **inspectors**—modular UI components that display different views of simulation objects. The main window embeds several inspectors by default and allows opening additional inspector windows for any simulation object.

**Sources:** [src/qtenv/qtenv.h:107-108](), [src/qtenv/qtenv.cc:121-130]()

## Architecture Overview

The following diagram bridges the natural language concepts of the GUI to the specific C++ classes that implement them.

### Entity Relationship Diagram

```mermaid
graph TB
    subgraph "Qt_Application_Layer"
        QApp["QApplication<br/>(Qt Framework)"]
        MainWin["MainWindow<br/>(mainwindow.cc)"]
    end
    
    subgraph "Qtenv_Core_Subsystem"
        Qtenv["Qtenv<br/>(qtenv.cc)"]
        DispUpdate["DisplayUpdateController<br/>(displayupdatecontroller.cc)"]
        MsgAnim["MessageAnimator<br/>(messageanimator.cc)"]
        LogBuf["LogBuffer<br/>(logbuffer.cc)"]
        ModLayout["ModuleLayouter<br/>(modulelayouter.cc)"]
        Icons["ImageCache<br/>(imagecache.cc)"]
    end
    
    subgraph "Inspector_Framework"
        InspBase["Inspector<br/>(inspector.cc)"]
        ModInsp["ModuleInspector<br/>(moduleinspector.cc)"]
        LogInsp["LogInspector<br/>(loginspector.cc)"]
        GenInsp["GenericObjectInspector<br/>(genericobjectinspector.cc)"]
        TimeInsp["TimeLineInspector<br/>(timelineinspector.cc)"]
        TreeInsp["ObjectTreeInspector<br/>(objecttreeinspector.cc)"]
        CanvasInsp["CanvasInspector<br/>(canvasinspector.cc)"]
    end
    
    subgraph "Visualization_Engine"
        CanvasView["ModuleCanvasViewer<br/>(modulecanvasviewer.cc)"]
        CanvasRend["CanvasRenderer<br/>(canvasrenderer.cc)"]
        FigRend["FigureRenderers<br/>(figurerenderers.cc)"]
    end
    
    subgraph "Simulation_Kernel_Interface"
        SimCore["cSimulation<br/>(csimulation.cc)"]
        EnvBase["EnvirBase<br/>(envirbase.cc)"]
    end
    
    QApp --> MainWin
    MainWin --> Qtenv
    Qtenv --> DispUpdate
    Qtenv --> MsgAnim
    Qtenv --> LogBuf
    Qtenv --> ModLayout
    Qtenv --> Icons
    
    Qtenv --> InspBase
    InspBase --> ModInsp
    InspBase --> LogInsp
    InspBase --> GenInsp
    InspBase --> TimeInsp
    InspBase --> TreeInsp
    InspBase --> CanvasInsp
    
    MainWin --> ModInsp
    MainWin --> LogInsp
    MainWin --> GenInsp
    MainWin --> TimeInsp
    MainWin --> TreeInsp
    MainWin --> CanvasInsp
    
    ModInsp --> CanvasView
    CanvasView --> CanvasRend
    CanvasRend --> FigRend
    
    SimCore --> EnvBase
    EnvBase --> Qtenv
```

**Sources:** [src/qtenv/qtenv.h:106-215](), [src/qtenv/mainwindow.h:53-196](), [src/qtenv/inspector.h:17-100](), [src/qtenv/modulecanvasviewer.h:68-142]()

## Qtenv Core Class

The `Qtenv` class is the central coordinator, implementing the environment interface that receives events from the simulation kernel. It manages the simulation lifecycle and the collection of active inspectors.

### Simulation State Machine

Qtenv tracks the simulation status using the `eState` enumeration, which dictates UI availability and behavior.

```mermaid
stateDiagram-v2
    [*] --> SIM_NONET
    SIM_NONET --> SIM_NEW: "newNetwork() / newRun()"
    SIM_NEW --> SIM_RUNNING: "runSimulation()"
    SIM_RUNNING --> SIM_READY: "stop / event processed"
    SIM_READY --> SIM_RUNNING: "continue execution"
    SIM_READY --> SIM_TERMINATED: "simulation ends normally"
    SIM_RUNNING --> SIM_TERMINATED: "simulation ends normally"
    SIM_RUNNING --> SIM_ERROR: "exception / crash"
    SIM_READY --> SIM_ERROR: "exception"
    SIM_TERMINATED --> SIM_FINISHCALLED: "finishSimulation()"
    SIM_FINISHCALLED --> SIM_NONET: "deleteNetwork()"
    SIM_ERROR --> SIM_NONET: "rebuild / reset"
    SIM_RUNNING --> SIM_BUSY: "inside idle() call"
    SIM_BUSY --> SIM_RUNNING: "return from idle()"
```

**Sources:** [src/qtenv/qtenv.h:118-127](), [src/qtenv/qtenv.cc:121-130]()

### Key Responsibilities

| Responsibility | Implementation Detail |
|----------------|-----------------------|
| **Qt Management** | Instantiates `QApplication` and the `MainWindow`. [src/qtenv/qtenv.cc:28-80]() |
| **Execution Loop** | Handles `RunMode` (`RUNMODE_NORMAL`, `FAST`, `STEP`, `EXPRESS`). [src/qtenv/qtenv.h:150-157]() |
| **Inspector Registry** | Maintains `typedef std::list<Inspector*> InspectorList` to track all active objects. [src/qtenv/qtenv.h:165-166]() |
| **Animation Sync** | Coordinates `MessageAnimator` and `DisplayUpdateController`. [src/qtenv/qtenv.h:57-58]() |
| **Preference Handling** | Uses `QSettings` to store/restore geometry and simulation options. [src/qtenv/qtenv.h:36-39]() |

**Sources:** [src/qtenv/qtenv.cc:121-130](), [src/qtenv/qtenv.h:107-166]()

## MainWindow and UI Layout

The `MainWindow` class (defined in `mainwindow.h`) manages the primary window layout, toolbars, and status displays. It utilizes a `Ui::MainWindow` generated from `mainwindow.ui`.

### Toolbar and Status Components

The main toolbar is dynamically populated with simulation controls. It also includes:
- **Animation Speed Slider**: A `QSlider` that maps to playback speed using a logarithmic scale via `playbackSpeedToSliderValue` and `sliderValueToPlaybackSpeed`. [src/qtenv/mainwindow.cc:103-116](), [src/qtenv/mainwindow.h:98-99]()
- **Status Labels**: `simTimeLabel` for current simulation time and `eventNumLabel` for the current event number. [src/qtenv/mainwindow.cc:121-134]()
- **Identicon**: A `QToolButton` showing a unique icon generated from the simulation seed via `RandomIconGenerator`. [src/qtenv/mainwindow.cc:149-155](), [src/qtenv/mainwindow.h:180-186]()

### Simulation Control Logic

Execution is triggered by actions like `on_actionRun_triggered()` which calls `runSimulation(RUNMODE_NORMAL)` via `stopOrRunSimulation`. The GUI state is updated via `setGuiForRunmode()`, which enables/disables buttons based on whether the simulation is running or paused. [src/qtenv/mainwindow.cc:104-107](), [src/qtenv/mainwindow.h:88, 104]()

**Sources:** [src/qtenv/mainwindow.cc:76-168](), [src/qtenv/mainwindow.h:53-196](), [src/qtenv/mainwindow.ui:4-220]()

## Inspector System

Inspectors are specialized widgets for interacting with `cObject` instances. Every inspector inherits from the `Inspector` base class.

### Inspector Types and Factories

Inspectors are created using an `InspectorFactory`. Each factory defines which objects it supports and its "quality" score (used to select the default inspector).

| Inspector Class | Supported Object | Inspector Type |
|-----------------|------------------|----------------|
| `ModuleInspector` | `cModule` | `INSP_GRAPHICAL` |
| `LogInspector` | `cComponent` | `INSP_LOG` |
| `GenericObjectInspector` | `cObject` | `INSP_OBJECT` |
| `CanvasInspector` | `cCanvas` | `INSP_GRAPHICAL` |
| `TimelineInspector` | `cSimulation` | `INSP_TIMELINE` |
| `ObjectTreeInspector` | `cObject` | `INSP_OBJECTTREE` |

**Sources:** [src/qtenv/moduleinspector.cc:64-79](), [src/qtenv/loginspector.cc:57-68](), [src/qtenv/genericobjectinspector.cc:57-68](), [src/qtenv/canvasinspector.cc:49-60](), [src/qtenv/timelineinspector.cc:57-68](), [src/qtenv/objecttreeinspector.cc:57-68]()

### GenericObjectInspector

The `GenericObjectInspector` provides a tree-based view of any `cObject`. It uses `GenericObjectTreeModel` to reflect the object's fields (from `cClassDescriptor`) and its child objects.

- **Modes**: Supports sorting by name via `sortByNameAction`. [src/qtenv/genericobjectinspector.cc:106-111]()
- **Editing**: Uses `HighlighterItemDelegate` to allow in-place editing of parameters, which triggers `DisplayUpdateController::pause()` to ensure simulation safety during edits. [src/qtenv/genericobjectinspector.cc:84-89]()

**Sources:** [src/qtenv/genericobjectinspector.cc:74-174](), [src/qtenv/genericobjecttreemodel.h:20-50]()

## Module Visualization

The visualization of modules and their internals is handled by `ModuleInspector` and `ModuleCanvasViewer`.

### ModuleCanvasViewer Rendering

`ModuleCanvasViewer` is a `QGraphicsView` that manages a `QGraphicsScene` with several layers:
- `backgroundLayer`: For the module background and grid. [src/qtenv/modulecanvasviewer.cc:72]()
- `rangeLayer`: For visualization of transmission ranges. [src/qtenv/modulecanvasviewer.cc:73]()
- `submoduleLayer`: For submodule icons and labels. [src/qtenv/modulecanvasviewer.cc:74]()
- `figureLayer`: For `cFigure` objects rendered via `CanvasRenderer`. [src/qtenv/modulecanvasviewer.cc:75, 98-99]()
- `animationLayer`: For message transmission animations. [src/qtenv/modulecanvasviewer.cc:76]()
- `bubbleLayer`: For `bubble()` call results. [src/qtenv/modulecanvasviewer.cc:77]()

**Sources:** [src/qtenv/modulecanvasviewer.cc:68-100](), [src/qtenv/qtutil.cc:101-102]()

### Interaction and Data Flow

```mermaid
sequenceDiagram
    participant Kernel as Simulation_Kernel
    participant Qtenv as Qtenv_Core
    participant ModInsp as ModuleInspector
    participant Viewer as ModuleCanvasViewer
    participant Rend as CanvasRenderer

    Kernel->>Qtenv: refreshDisplay()
    Qtenv->>ModInsp: refresh()
    ModInsp->>Viewer: redraw()
    Viewer->>Rend: setCanvas()
    Rend->>Rend: check figure change flags
    Rend->>Viewer: update QGraphicsItems
```

**Sources:** [src/qtenv/modulecanvasviewer.cc:149-157](), [src/qtenv/moduleinspector.cc:160-170](), [src/qtenv/qtenv.cc:107-128]()

## Log and Message Viewing

The `LogInspector` provides a text-based view of simulation logs and message traffic.

### Implementation Components

- **LogBuffer**: A buffer storing `LogBuffer::Entry` objects containing events, log lines, and message sends. [src/qtenv/logbuffer.h:35-80]()
- **TextViewerWidget**: A custom scroll area that renders formatted text with ANSI color support via `terminalPalette`. It supports both `lightThemeTerminalPalette` and `darkThemeTerminalPalette`. [src/qtenv/textviewerwidget.cc:36-72]()
- **Content Providers**: `ModuleOutputContentProvider` bridges the `LogBuffer` to the `TextViewerWidget` using `EventEntryLinesProvider` or `EventEntryMessageLinesProvider`. [src/qtenv/textviewerproviders.cc:169-188]()

### Log Modes

The `LogInspector` toggles between two primary modes:
1. **Log Mode**: Displays standard output (`EV << ...`) for the inspected component. [src/qtenv/loginspector.cc:90-95]()
2. **Messages Mode**: Displays a columnar view of message traffic, utilizing `cMessagePrinter` to format packet headers. [src/qtenv/loginspector.cc:83-87]()

**Sources:** [src/qtenv/loginspector.cc:70-160](), [src/qtenv/textviewerproviders.cc:169-188]()

## Animation and Update Control

Simulation speed and visual smoothness are managed by two core controllers.

### MessageAnimator

`MessageAnimator` manages the lifecycle of message animations. It tracks message sends, deliveries, and direct sends to provide visual feedback on the `ModuleCanvasViewer`. [src/qtenv/qtenv.h:58](), [src/qtenv/moduleinspector.cc:157]()

### DisplayUpdateController

`DisplayUpdateController` determines when the UI should refresh based on the simulation `RunMode` and the `playbackSpeed`. It communicates with the `MainWindow` to update the speed slider and manages the pause/resume state of the UI during interactive events like field editing. [src/qtenv/mainwindow.cc:160-162](), [src/qtenv/genericobjectinspector.cc:87-89]()

**Sources:** [src/qtenv/qtenv.h:57-58](), [src/qtenv/mainwindow.cc:160-162](), [src/qtenv/genericobjectinspector.cc:84-89]()

## Utility Dialogs

Qtenv includes several specialized dialogs for simulation setup and object discovery:
- **RunSelectionDialog**: Allows the user to select a configuration and run number at startup. [src/qtenv/runselectiondialog.cc:33-50]()
- **FilteredObjectListDialog**: (Referenced via `FindObjectsDialog`) used for finding and inspecting objects based on class name or path filters. [src/qtenv/mainwindow.cc:123, 130]()
- **InspectorListBox**: A utility for managing lists of inspectors, limited to `INSPECTORLISTBOX_MAX_ITEMS`. [src/qtenv/qtutil.cc:72]()

**Sources:** [src/qtenv/mainwindow.cc:123-130](), [src/qtenv/qtutil.cc:72](), [src/qtenv/runselectiondialog.cc:33-50]()

---

# Page: Qtenv Rendering and Animation

# Qtenv Rendering and Animation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [include/omnetpp/cconfigoption.h](include/omnetpp/cconfigoption.h)
- [include/omnetpp/onstartup.h](include/omnetpp/onstartup.h)
- [src/envir/appreg.cc](src/envir/appreg.cc)
- [src/envir/fsutils.cc](src/envir/fsutils.cc)
- [src/envir/fsutils.h](src/envir/fsutils.h)
- [src/qtenv/animationcontrollerdialog.cc](src/qtenv/animationcontrollerdialog.cc)
- [src/qtenv/animationcontrollerdialog.ui](src/qtenv/animationcontrollerdialog.ui)
- [src/qtenv/canvasrenderer.cc](src/qtenv/canvasrenderer.cc)
- [src/qtenv/canvasrenderer.h](src/qtenv/canvasrenderer.h)
- [src/qtenv/comboselectiondialog.cc](src/qtenv/comboselectiondialog.cc)
- [src/qtenv/comboselectiondialog.ui](src/qtenv/comboselectiondialog.ui)
- [src/qtenv/compoundmoduleitem.cc](src/qtenv/compoundmoduleitem.cc)
- [src/qtenv/compoundmoduleitem.h](src/qtenv/compoundmoduleitem.h)
- [src/qtenv/connectionitem.cc](src/qtenv/connectionitem.cc)
- [src/qtenv/connectionitem.h](src/qtenv/connectionitem.h)
- [src/qtenv/displayupdatecontroller.cc](src/qtenv/displayupdatecontroller.cc)
- [src/qtenv/displayupdatecontroller.h](src/qtenv/displayupdatecontroller.h)
- [src/qtenv/exponentialspinbox.cc](src/qtenv/exponentialspinbox.cc)
- [src/qtenv/exponentialspinbox.h](src/qtenv/exponentialspinbox.h)
- [src/qtenv/figurerenderers.cc](src/qtenv/figurerenderers.cc)
- [src/qtenv/figurerenderers.h](src/qtenv/figurerenderers.h)
- [src/qtenv/graphicsitems.cc](src/qtenv/graphicsitems.cc)
- [src/qtenv/graphicsitems.h](src/qtenv/graphicsitems.h)
- [src/qtenv/inspector.cc](src/qtenv/inspector.cc)
- [src/qtenv/inspector.h](src/qtenv/inspector.h)
- [src/qtenv/inspectorutil.cc](src/qtenv/inspectorutil.cc)
- [src/qtenv/inspectorutil.h](src/qtenv/inspectorutil.h)
- [src/qtenv/iosgviewer.cc](src/qtenv/iosgviewer.cc)
- [src/qtenv/iosgviewer.h](src/qtenv/iosgviewer.h)
- [src/qtenv/mainwindow.cc](src/qtenv/mainwindow.cc)
- [src/qtenv/mainwindow.h](src/qtenv/mainwindow.h)
- [src/qtenv/mainwindow.ui](src/qtenv/mainwindow.ui)
- [src/qtenv/messageanimations.cc](src/qtenv/messageanimations.cc)
- [src/qtenv/messageanimations.h](src/qtenv/messageanimations.h)
- [src/qtenv/messageanimator.cc](src/qtenv/messageanimator.cc)
- [src/qtenv/messageanimator.h](src/qtenv/messageanimator.h)
- [src/qtenv/messageitem.cc](src/qtenv/messageitem.cc)
- [src/qtenv/messageitem.h](src/qtenv/messageitem.h)
- [src/qtenv/messageprintertagsdialog.cc](src/qtenv/messageprintertagsdialog.cc)
- [src/qtenv/modulecanvasviewer.cc](src/qtenv/modulecanvasviewer.cc)
- [src/qtenv/modulecanvasviewer.h](src/qtenv/modulecanvasviewer.h)
- [src/qtenv/moduleinspector.cc](src/qtenv/moduleinspector.cc)
- [src/qtenv/moduleinspector.h](src/qtenv/moduleinspector.h)
- [src/qtenv/osg/osgviewer.cc](src/qtenv/osg/osgviewer.cc)
- [src/qtenv/osg/osgviewer.h](src/qtenv/osg/osgviewer.h)
- [src/qtenv/qtenv.cc](src/qtenv/qtenv.cc)
- [src/qtenv/qtenv.h](src/qtenv/qtenv.h)
- [src/qtenv/qtenv.pro](src/qtenv/qtenv.pro)
- [src/qtenv/qtenvdefs.h](src/qtenv/qtenvdefs.h)
- [src/qtenv/qtutil.cc](src/qtenv/qtutil.cc)
- [src/qtenv/qtutil.h](src/qtenv/qtutil.h)
- [src/qtenv/runselectiondialog.cc](src/qtenv/runselectiondialog.cc)
- [src/qtenv/runselectiondialog.h](src/qtenv/runselectiondialog.h)
- [src/qtenv/runselectiondialog.ui](src/qtenv/runselectiondialog.ui)
- [src/qtenv/submoduleitem.cc](src/qtenv/submoduleitem.cc)
- [src/qtenv/submoduleitem.h](src/qtenv/submoduleitem.h)
- [src/sim/cconfigoption.cc](src/sim/cconfigoption.cc)
- [src/sim/onstartup.cc](src/sim/onstartup.cc)

</details>



## Overview

This page documents the rendering and animation subsystems within Qtenv's graphical user interface. These systems are responsible for translating simulation model graphics (defined using the `cCanvas`/`cFigure` API) into Qt visual elements, animating message transmissions through the network, and controlling the timing and execution of visual updates during simulation runs.

**Scope**: This page covers:
- The `FigureRenderer` system that converts simulation model figures to Qt graphics items.
- The `MessageAnimator` that creates and manages message transmission animations.
- The `DisplayUpdateController` that orchestrates display refresh timing.
- Graphics items for modules and connections (`SubmoduleItem`, `ConnectionItem`, `MessageItem`).
- The animation pipeline integration with the simulation event loop.

## System Architecture

The rendering system bridges the simulation kernel's logical representation of the model with the Qt Graphics View Framework.

### Rendering Pipeline Overview
The following diagram illustrates the relationship between simulation kernel objects and their visual counterparts in Qtenv.

Title: Qtenv Rendering Architecture
```mermaid
graph TB
    subgraph "Simulation Kernel Space (omnetpp/)"
        cCanvas["cCanvas (include/omnetpp/ccanvas.h)"]
        cFigure["cFigure (include/omnetpp/ccanvas.h)"]
        cMessage["cMessage (include/omnetpp/cmessage.h)"]
    end
    
    subgraph "Qtenv Rendering Space (qtenv/)"
        CanvasRenderer["CanvasRenderer (src/qtenv/canvasrenderer.cc)"]
        FigureRenderer["FigureRenderer (src/qtenv/figurerenderers.cc)"]
        MessageAnimator["MessageAnimator (src/qtenv/messageanimator.cc)"]
        DUC["DisplayUpdateController (src/qtenv/displayupdatecontroller.cc)"]
    end
    
    subgraph "Qt Entity Space (qtenv/)"
        QGraphicsScene["QGraphicsScene (Qt)"]
        PathItem["FigureRenderer::PathItem (src/qtenv/figurerenderers.cc)"]
        ConnectionItem["ConnectionItem (src/qtenv/connectionitem.cc)"]
        MessageItem["MessageItem (src/qtenv/messageitem.cc)"]
        ArrowheadItem["ArrowheadItem (src/qtenv/graphicsitems.cc)"]
    end
    
    cCanvas --> CanvasRenderer
    cFigure --> FigureRenderer
    cMessage --> MessageAnimator
    
    CanvasRenderer --> FigureRenderer
    FigureRenderer --> PathItem
    MessageAnimator --> MessageItem
    DUC --> MessageAnimator
    
    PathItem --> QGraphicsScene
    ConnectionItem --> QGraphicsScene
    MessageItem --> QGraphicsScene
    ConnectionItem --> ArrowheadItem
```

Sources: [src/qtenv/figurerenderers.cc:97-122](), [src/qtenv/messageanimator.cc:114-169](), [src/qtenv/displayupdatecontroller.cc:38-50](), [src/qtenv/graphicsitems.cc:32-50]()

## Figure Rendering System

The `FigureRenderer` system translates `cFigure` objects (like rectangles, polylines, or text) into `QGraphicsItem` instances.

### FigureRenderer Class Hierarchy

Qtenv provides a specialized renderer for every built-in figure type. These are registered in the class registry to allow dynamic lookup based on the figure's renderer class name [src/qtenv/figurerenderers.cc:37-53]().

| Renderer Class | Figure Type | Qt Implementation |
| :--- | :--- | :--- |
| `LineFigureRenderer` | `cLineFigure` | `AbstractLineFigureRenderer` [src/qtenv/figurerenderers.h:158-164]() |
| `RectangleFigureRenderer` | `cRectangleFigure` | `RectangleFigureRenderer` [src/qtenv/figurerenderers.cc:43]() |
| `TextFigureRenderer` | `cTextFigure` | `TextFigureRenderer` [src/qtenv/figurerenderers.cc:49]() |
| `ImageFigureRenderer` | `cImageFigure` | `ImageFigureRenderer` [src/qtenv/figurerenderers.cc:51]() |
| `GroupFigureRenderer` | `cGroupFigure` | `GroupFigureRenderer` (NullRenderer) [src/qtenv/figurerenderers.cc:38]() |

**Key Functions**:
- `FigureRenderer::getRendererFor(cFigure *figure)`: Factory method that returns a singleton renderer instance for a figure type by checking `rendererCache` [src/qtenv/figurerenderers.cc:97-122]().
- `FigureRenderer::render(const FigureRenderingArgs& args)`: The main entry point for creating or updating a `QGraphicsItem` [src/qtenv/figurerenderers.h:118]().

### PathItem Hit-Testing
A custom `PathItem` (derived from `QGraphicsPathItem`) is used for most shape figures. It overrides `shape()` to ensure that non-filled figures do not capture mouse clicks in their interior area. It calculates the shape based on whether the brush is visible and includes the stroke width if a pen is active [src/qtenv/figurerenderers.cc:55-81]().

Sources: [src/qtenv/figurerenderers.cc:37-53](), [src/qtenv/figurerenderers.cc:97-122](), [src/qtenv/figurerenderers.cc:55-81](), [src/qtenv/figurerenderers.h:158-164]()

## Module and Network Visualization

Specialized Qt Graphics Items manage the visual representation of network components.

### ConnectionItem
`ConnectionItem` handles the visual representation of gates and channels.
- **Display String Integration**: `ConnectionItemUtil::setupFromDisplayString` parses `ls` (line style), `t` (text), and `tt` (tooltip) tags from the channel or gate display string [src/qtenv/connectionitem.cc:109-153]().
- **Arrowheads**: Managed by `ArrowheadItem`. Visibility is controlled based on whether the connection is bidirectional (two-way) [src/qtenv/connectionitem.cc:154-160]().
- **Line Styles**: Supports `SolidLine`, `DashLine`, and `DotLine` via `ls` display string tag, implemented in `updateLineItem` [src/qtenv/connectionitem.cc:190-197]().
- **Two-way Connections**: Detects if a connection is bidirectional and adjusts rendering to avoid overlapping lines by setting `halfLength` to true [src/qtenv/connectionitem.cc:154-160]().

### Graphics Layers
The `GraphicsLayer` class provides a Z-ordered container for items within a `ModuleInspector`. It allows grouping items like submodules, connections, and animations into distinct layers [src/qtenv/graphicsitems.cc:153-159]().

Sources: [src/qtenv/connectionitem.cc:109-160](), [src/qtenv/connectionitem.cc:162-206](), [src/qtenv/graphicsitems.cc:153-159]()

## Message Animation System

The `MessageAnimator` coordinates the visual movement of messages across the network.

### Animation Pipeline
The animation of a message follows a specific lifecycle from the kernel's `send()` call to the final delivery.

Title: Message Animation Lifecycle
```mermaid
sequenceDiagram
    participant Kernel as "Simulation Kernel (cSimpleModule)"
    participant MA as "MessageAnimator (src/qtenv/messageanimator.cc)"
    participant MSP as "MessageSendPath (src/qtenv/messageanimator.h)"
    participant Anim as "Animation (src/qtenv/messageanimations.cc)"
    
    Kernel->>MA: "beginSend(msg, options)"
    MA->>MSP: "new MessageSendPath(msg)"
    
    loop For each hop
        Kernel->>MA: "messageSendHop()"
        MA->>MSP: "addHop(Hop)"
    end
    
    Kernel->>MA: "endSend(msg)"
    MA->>MA: "createAnimationsFromPath()"
    MA->>Anim: "new PropagationAnimation"
    
    loop updateAnimations()
        MA->>Anim: "advance()"
        Anim->>Anim: "update state (WAITING -> PLAYING -> FINISHED)"
    end
```

**Key Entities**:
- `MessageSendKey`: A unique identifier for a transmission based on message ID, transmission ID, and module/gate IDs [src/qtenv/messageanimator.cc:91-100]().
- `Animation`: Base class for specific behaviors. It manages a state machine: `PENDING` -> `WAITING` -> `PLAYING` -> `FINISHED` -> `DONE` [src/qtenv/messageanimations.h:78-81]().
- `AnimationSequence`: A composite animation that plays child animations one-by-one [src/qtenv/messageanimations.h:137-142]().
- `MethodcallAnimation`: Animates `ENTER_METHOD` calls between modules. Initiated by `methodcallBegin` and finalized by `methodcallEnd` [src/qtenv/messageanimator.cc:185-213]().

### Message Items
`MessageItem` subclasses (like `SymbolMessageItem` and `LineMessageItem`) render the moving message. `MessageItemUtil` handles the setup from display strings, including kind-based coloring [src/qtenv/messageitem.cc:138-150]().

Sources: [src/qtenv/messageanimator.cc:91-100](), [src/qtenv/messageanimator.cc:185-213](), [src/qtenv/messageanimations.cc:179-192](), [src/qtenv/messageanimations.h:78-81](), [src/qtenv/messageitem.cc:138-150]()

## Display Update Control

The `DisplayUpdateController` (DUC) manages the simulation clock vs. real-time animation clock.

### Run Modes and Timing
The DUC determines how much "animation time" should pass between simulation events in `animateUntilNextEvent()` [src/qtenv/displayupdatecontroller.cc:38-146]().

- **RUNMODE_NORMAL**: Standard simulation execution with full animation. The DUC advances `animationTime` and sleeps to match the `playbackSpeed` [src/qtenv/displayupdatecontroller.cc:80-81]().
- **RUNMODE_FAST**: Animations are updated, but frames are only rendered if the time since the last frame exceeds `1.0/minFrameRate` [src/qtenv/displayupdatecontroller.cc:84-93]().
- **RUNMODE_EXPRESS**: GUI updates are minimized; the controller returns immediately to allow the simulation to run at maximum speed [src/qtenv/displayupdatecontroller.cc:49-50]().

### Animation Speed Calculation
The controller computes the effective animation speed in `getAnimationSpeed()` by finding the minimum of:
1. Model-requested speed (`qtenv->computeModelAnimationSpeedRequest()`).
2. `MessageAnimator` requested speed for active transmissions (`msgAnim->getAnimationSpeed()`).
3. User-defined limits (min/max speed) via the current profile [src/qtenv/displayupdatecontroller.cc:154-183]().

Sources: [src/qtenv/displayupdatecontroller.cc:38-146](), [src/qtenv/displayupdatecontroller.cc:154-183]()

---

# Page: Cmdenv: Command-line Interface

# Cmdenv: Command-line Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [include/omnetpp/cconfigreader.h](include/omnetpp/cconfigreader.h)
- [include/omnetpp/cconfiguration.h](include/omnetpp/cconfiguration.h)
- [include/omnetpp/cenvir.h](include/omnetpp/cenvir.h)
- [include/omnetpp/cnullenvir.h](include/omnetpp/cnullenvir.h)
- [include/omnetpp/csimulation.h](include/omnetpp/csimulation.h)
- [include/omnetpp/fileline.h](include/omnetpp/fileline.h)
- [include/omnetpp/stringutil.h](include/omnetpp/stringutil.h)
- [src/cmdenv/cmdenv.cc](src/cmdenv/cmdenv.cc)
- [src/cmdenv/cmdenv.h](src/cmdenv/cmdenv.h)
- [src/common/colorutil.h](src/common/colorutil.h)
- [src/common/csvwriter.cc](src/common/csvwriter.cc)
- [src/common/csvwriter.h](src/common/csvwriter.h)
- [src/common/jsonwriter.cc](src/common/jsonwriter.cc)
- [src/common/pooledstring.cc](src/common/pooledstring.cc)
- [src/common/pooledstring.h](src/common/pooledstring.h)
- [src/common/stringpool.cc](src/common/stringpool.cc)
- [src/common/stringpool.h](src/common/stringpool.h)
- [src/common/stringutil.cc](src/common/stringutil.cc)
- [src/common/stringutil.h](src/common/stringutil.h)
- [src/envir/envirbase.cc](src/envir/envirbase.cc)
- [src/envir/envirbase.h](src/envir/envirbase.h)
- [src/envir/evmain.cc](src/envir/evmain.cc)
- [src/envir/inifilereader.cc](src/envir/inifilereader.cc)
- [src/envir/inifilereader.h](src/envir/inifilereader.h)
- [src/envir/main.cc](src/envir/main.cc)
- [src/envir/scenario.cc](src/envir/scenario.cc)
- [src/envir/scenario.h](src/envir/scenario.h)
- [src/envir/sectionbasedconfig.cc](src/envir/sectionbasedconfig.cc)
- [src/envir/sectionbasedconfig.h](src/envir/sectionbasedconfig.h)
- [src/envir/startup.cc](src/envir/startup.cc)
- [src/envir/valueiterator.cc](src/envir/valueiterator.cc)
- [src/envir/valueiterator.h](src/envir/valueiterator.h)
- [src/sim/cconfiguration.cc](src/sim/cconfiguration.cc)
- [src/sim/csimulation.cc](src/sim/csimulation.cc)
- [src/sim/opp_pooledstring.cc](src/sim/opp_pooledstring.cc)
- [src/sim/stringutil.cc](src/sim/stringutil.cc)
- [test/common/csvwriter_1.test](test/common/csvwriter_1.test)
- [test/core/inifile_filename_1.test](test/core/inifile_filename_1.test)
- [test/core/inifile_syntax_n8.test](test/core/inifile_syntax_n8.test)
- [test/core/inifile_syntax_n9.test](test/core/inifile_syntax_n9.test)
- [ui/org.omnetpp.main/about.properties](ui/org.omnetpp.main/about.properties)
- [ui/org.omnetpp.main/plugin.properties](ui/org.omnetpp.main/plugin.properties)

</details>



Cmdenv is OMNeT++'s command-line user interface implementation for running simulations in batch mode or from a terminal. It provides both an interactive debugging mode with detailed event logging and a high-performance express mode for production simulation runs. Cmdenv is the primary interface for automated simulation campaigns, cluster computing, and continuous integration environments.

For information about the graphical user interface, see [4.1 Qtenv: Qt-based Graphical Interface](). For the abstract environment interface that Cmdenv implements, see [2.1 Simulation Kernel and Environment]().

## Architecture and Class Hierarchy

Cmdenv implements the `cEnvir` interface by inheriting from `EnvirBase` [src/cmdenv/cmdenv.h:59](), which provides common functionality shared between different user interface implementations. It uses a specialized options structure, `CmdenvOptions`, which extends the base `EnvirOptions` with CLI-specific settings [src/cmdenv/cmdenv.h:30]().

**Class Hierarchy Diagram**

```mermaid
classDiagram
    class cEnvir {
        <<interface>>
        +simulationEvent(cEvent* event)
        +log(cLogEntry* entry)
        +isGUI() bool
        +isExpressMode() bool
        +loggingEnabled: bool
    }

    class EnvirBase {
        #cConfigurationEx* cfg
        #ArgList* args
        #EnvirOptions* opt
        #ostream out
        #Stopwatch stopwatch
        +run(int argc, char* argv[], cConfiguration* config)
        #setupNetwork()
        #prepareForRun()
    }

    class Cmdenv {
        #CmdenvOptions*& opt
        #static bool sigintReceived
        #int runsTried
        #FakeGUI* fakeGUI
        #doRun()
        #simulate()
        +printEventBanner(cEvent* event)
        +doStatusUpdate(Speedometer& speedometer)
    }

    class EnvirOptions {
        +size_t totalStack
        +bool parsim
        +string networkName
        +bool verbose
    }

    class CmdenvOptions {
        +string configName
        +string runFilter
        +bool expressMode
        +bool interactive
        +bool printEventBanners
        +bool printProgressUpdates
        +long statusFrequencyMs
        +bool fakeGUI
    }

    cEnvir <|-- EnvirBase
    EnvirBase <|-- Cmdenv
    EnvirBase o-- EnvirOptions
    Cmdenv o-- CmdenvOptions
    CmdenvOptions --|> EnvirOptions
```

Sources: [src/cmdenv/cmdenv.h:30-59](), [src/envir/envirbase.h:77-124](), [include/omnetpp/cenvir.h:75-160]()

## Registration and Instantiation

Cmdenv registers itself and its configuration options via global registration macros [src/cmdenv/cmdenv.cc:65-85](). The simulation launcher in `setupUserInterface` (located in `startup.cc`) picks a user interface from those registered in `omnetapps` [src/envir/startup.cc:146-148](). If a specific UI is not provided via the `-u` command-line argument, the system attempts to choose the "best" available UI [src/envir/startup.cc:141-153]().

Sources: [src/cmdenv/cmdenv.cc:62-85](), [src/envir/startup.cc:141-154](), [src/envir/appreg.h:22-50]()

## Configuration Options

Cmdenv provides extensive configuration through `omnetpp.ini` settings and command-line options.

### Run Selection Options

| Option | Type | Default | Description |
|--------|------|---------|-------------|
| `cmdenv-config-name` | string | nullptr | Specifies the name of the configuration to be run (for a value `Foo`, section `[Config Foo]` will be used from the ini file). See also `cmdenv-runs-to-execute`. The `-c` command line option overrides this setting. [src/cmdenv/cmdenv.cc:65]() |
| `cmdenv-runs-to-execute` | string | nullptr | Specifies which runs to execute from the selected configuration (see `cmdenv-config-name` option). It accepts a filter expression of iteration variables such as `$numHosts>10 && $iatime==1s`, or a comma-separated list of run numbers or run number ranges, e.g. `1,3..4,7..9`. If the value is missing, Cmdenv executes all runs in the selected configuration. The `-r` command line option overrides this setting. [src/cmdenv/cmdenv.cc:66]() |
| `cmdenv-stop-batch-on-error` | bool | true | Decides whether Cmdenv should skip the rest of the runs when an error occurs during the execution of one run. [src/cmdenv/cmdenv.cc:68]() |

### Execution Mode Options

| Option | Type | Default | Description | |
|--------|------|---------|-------------|---|
| `cmdenv-express-mode` | bool | true | Selects normal (debug/trace) or express mode. [src/cmdenv/cmdenv.cc:72]() |
| `cmdenv-interactive` | bool | false | Defines what Cmdenv should do when the model contains unassigned parameters. In interactive mode, it asks the user. In non-interactive mode (which is more suitable for batch execution), Cmdenv stops with an error. [src/cmdenv/cmdenv.cc:69]() |
| `cmdenv-fake-gui` | bool | false | Causes Cmdenv to lie to simulations that it is a GUI (`isGui()=true`), and to periodically invoke `refreshDisplay()` during simulation execution. [src/cmdenv/cmdenv.cc:84]() |
| `cmdenv-extra-stack` | B | "8KiB" | Specifies the extra amount of stack that is reserved for each `activity()` simple module when the simulation is run under Cmdenv. [src/cmdenv/cmdenv.cc:67]() |

### Logging Control Options

| Option | Type | Default | Description |
|--------|------|---------|-------------|
| `cmdenv-log-initialization` | bool | mode-dep | Specifies whether to enable logging during network initialization. The default depends on whether the simulation is run in express mode or not (see `cmdenv-express-mode`). [src/cmdenv/cmdenv.cc:73]() |
| `cmdenv-log-simulation` | bool | mode-dep | Specifies whether to enable logging during the simulation, i.e. event processing. The default depends on whether the simulation is run in express mode or not (see `cmdenv-express-mode`). [src/cmdenv/cmdenv.cc:74]() |
| `cmdenv-log-finalization` | bool | mode-dep | Specifies whether to enable logging during network finalization. The default depends on whether the simulation is run in express mode or not (see `cmdenv-express-mode`). [src/cmdenv/cmdenv.cc:75]() |
| `cmdenv-log-cleanup` | bool | false | Specifies whether to enable logging during network cleanup. [src/cmdenv/cmdenv.cc:76]() |
| `cmdenv-log-level` | string | "TRACE" | Specifies the per-component level of detail recorded by log statements. [src/cmdenv/cmdenv.cc:85]() |
| `cmdenv-log-prefix` | string | "[%l]\\t" | Specifies the format string that determines the prefix of each log line. [src/cmdenv/cmdenv.cc:83]() |
| `cmdenv-autoflush` | bool | false | Call `fflush(stdout)` after each event banner or status update; affects both express and normal mode. [src/cmdenv/cmdenv.cc:77]() |
| `cmdenv-event-banners` | bool | true | When `cmdenv-express-mode=false`: turns printing event banners on/off. [src/cmdenv/cmdenv.cc:78]() |
| `cmdenv-event-banner-details` | bool | false | When `cmdenv-express-mode=false`: print extra information after event banners. [src/cmdenv/cmdenv.cc:79]() |
| `cmdenv-progress-updates` | bool | true | When `cmdenv-express-mode=true`: print a periodic status update on the progress of the simulation. [src/cmdenv/cmdenv.cc:80]() |
| `cmdenv-status-frequency` | s | "2s" | When `cmdenv-express-mode=true`: print status update every n seconds. [src/cmdenv/cmdenv.cc:81]() |
| `cmdenv-performance-display` | bool | true | When `cmdenv-express-mode=true`: print detailed performance information. [src/cmdenv/cmdenv.cc:82]() |

Sources: [src/cmdenv/cmdenv.cc:63-85](), [src/cmdenv/cmdenv.h:30-54]()

## Execution Modes

Cmdenv operates in two distinct modes that optimize for different use cases, controlled by the `cmdenv-express-mode` setting [src/cmdenv/cmdenv.cc:72]().

**Execution Mode Logic**

```mermaid
graph TB
    subgraph "Normal/Debug Mode Logic"
        N1["simulate() Loop"]
        N2["takeNextEvent()"]
        N3["printEventBanner()"]
        N4["executeEvent()"]
        N5["Check sigintReceived"]

        N1 --> N2
        N2 --> N3
        N3 --> N4
        N4 --> N5
        N5 --> N1
    end

    subgraph "Express Mode Logic"
        E1["simulate() Loop"]
        E2["takeNextEvent()"]
        E3["Update Speedometer"]
        E4["doStatusUpdate() if freq reached"]
        E5["executeEvent()"]

        E1 --> E2
        E2 --> E3
        E3 --> E4
        E4 --> E5
        E5 --> E1
    end
```

### Normal Mode (Debug Mode)

Normal mode provides detailed feedback suitable for debugging:

- **Event Banners**: When `cmdenv-express-mode=false`, `printEventBanner()` displays event details. This can be toggled via `cmdenv-event-banners` [src/cmdenv/cmdenv.cc:78]().
- **Detailed Logging**: `loggingEnabled` is typically true, allowing TRACE/DEBUG output [include/omnetpp/cenvir.h:80]().
- **Interactive Support**: Prompts for parameter values when `cmdenv-interactive=true` via `askParameter()` [src/cmdenv/cmdenv.cc:69]().

### Express Mode

Express mode optimizes for performance:

- **Reduced Logging**: Simulation-time logging is suppressed to maximize throughput [src/cmdenv/cmdenv.cc:74]().
- **Periodic Updates**: Status updates are printed based on `cmdenv-status-frequency` [src/cmdenv/cmdenv.cc:81]().
- **Performance Metrics**: Displays events/sec, simsec/sec, and FES statistics if `cmdenv-performance-display` is enabled [src/cmdenv/cmdenv.cc:82]().

Sources: [src/cmdenv/cmdenv.cc:65-85](), [src/cmdenv/cmdenv.h:30-54](), [include/omnetpp/cenvir.h:80]()

## Run Execution Flow

Cmdenv orchestrates the execution of simulation runs via the `doRun()` loop [src/cmdenv/cmdenv.h:115](), integrating with `EnvirBase` lifecycle methods. The loop handles multiple runs sequentially in a single process.

**Complete Run Execution Sequence**

```mermaid
sequenceDiagram
    participant Main as "main()"
    participant Cmdenv as "Cmdenv"
    participant EnvirBase as "EnvirBase"
    participant Sim as "cSimulation"
    participant Config as "SectionBasedConfiguration"

    Main->>Cmdenv: run(argc, argv, config)
    Cmdenv->>EnvirBase: run()
    EnvirBase->>Cmdenv: doRun()

    loop For Each Run Number
        Cmdenv->>Config: activateConfig(configName, runNumber)
        Cmdenv->>EnvirBase: setupNetwork()
        EnvirBase->>Sim: setupNetwork()

        Cmdenv->>EnvirBase: prepareForRun()
        EnvirBase->>Sim: callInitialize()

        Cmdenv->>Cmdenv: simulate()

        loop Event Loop
            Cmdenv->>Sim: takeNextEvent()
            Cmdenv->>Cmdenv: handleMatchingEvent()
            Cmdenv->>Sim: executeEvent()
            Cmdenv->>Cmdenv: idle() / check signals
        end

        Cmdenv->>Sim: callFinish()
        Cmdenv->>Sim: deleteNetwork()
    end
```

The `doRun()` method in `Cmdenv` is responsible for iterating through the selected simulation runs. For each run, it performs the following steps:
1.  **Configuration Activation**: Calls `cfg->activateConfig(opt->configName.c_str(), runNumber)` [src/cmdenv/cmdenv.cc:789]() to load the specific configuration for the current run.
2.  **Network Setup**: Invokes `setupNetwork()` [src/envir/envirbase.cc:191]() to build the simulation network based on the configuration.
3.  **Preparation**: Calls `prepareForRun()` [src/envir/envirbase.cc:192]() which includes `cSimulation::callInitialize()` [src/sim/csimulation.cc:138]() to initialize modules.
4.  **Simulation**: Executes the main simulation loop via `simulate()` [src/cmdenv/cmdenv.cc:789]().
5.  **Finalization**: Calls `cSimulation::callFinish()` [src/sim/csimulation.cc:140]() for module finalization.
6.  **Network Teardown**: Calls `cSimulation::deleteNetwork()` [src/sim/csimulation.cc:141]() to clean up the simulation network.

Sources: [src/cmdenv/cmdenv.h:115](), [src/envir/envirbase.cc:191](), [src/sim/csimulation.cc:138-146](), [src/cmdenv/cmdenv.cc:789]()

## Fingerprint Checking

Cmdenv supports fingerprint-based regression testing. If a fingerprint is specified in the configuration, the simulation kernel calculates a hash of simulation events using `cFingerprintCalculator` [src/sim/csimulation.cc:101](). Cmdenv (via `EnvirBase`) checks this against the expected value at the end of the run and reports mismatches as errors [src/envir/envirbase.cc:51]().

Sources: [src/cmdenv/cmdenv.cc:44](), [src/sim/csimulation.cc:101](), [src/envir/envirbase.cc:51]()

## Signal Handling

Cmdenv installs signal handlers for `SIGINT` (Ctrl+C) and `SIGTERM` [src/cmdenv/cmdenv.h:130-131](). When a signal is caught, the `sigintReceived` flag is set to `true` [src/cmdenv/cmdenv.h:65](). The `simulate()` loop checks this flag after each event to stop the simulation gracefully, allowing the `finish()` methods to run.

Sources: [src/cmdenv/cmdenv.h:65](), [src/cmdenv/cmdenv.h:130-131]()

## Logging and Output Redirection

Cmdenv can redirect simulation output to files, which is essential for large-scale batch runs where console output would be overwhelming.

-   **Redirection**: If `cmdenv-redirect-output` is true, Cmdenv redirects the `out` stream to the file specified by `cmdenv-output-file` [src/cmdenv/cmdenv.cc:70-71](). The actual file handling is managed by `EnvirBase::redirectionFilename` and `EnvirBase::out` [src/envir/envirbase.h:134-135]().
-   **Prefixing**: Log lines are prefixed according to `cmdenv-log-prefix`, using `LogFormatter` to resolve tokens like `%l` (level) or `%J` (component) [src/cmdenv/cmdenv.cc:83](). The `LogFormatter` is a member of `EnvirBase` [src/envir/envirbase.h:142]().
-   **Autoflush**: `cmdenv-autoflush` ensures that `fflush(stdout)` is called after each event banner or status update [src/cmdenv/cmdenv.cc:77]().

Sources: [src/cmdenv/cmdenv.cc:70-83](), [src/envir/envirbase.h:134-142](), [src/cmdenv/cmdenv.h:45]()

---

# Page: NED and MSG Languages

# NED and MSG Languages

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [doc/etc/msg2.dtd](doc/etc/msg2.dtd)
- [src/nedxml/msg2.lex](src/nedxml/msg2.lex)
- [src/nedxml/msg2.y](src/nedxml/msg2.y)
- [src/nedxml/msganalyzer.cc](src/nedxml/msganalyzer.cc)
- [src/nedxml/msganalyzer.h](src/nedxml/msganalyzer.h)
- [src/nedxml/msgcodegenerator.cc](src/nedxml/msgcodegenerator.cc)
- [src/nedxml/msgcodegenerator.h](src/nedxml/msgcodegenerator.h)
- [src/nedxml/msgcompiler.cc](src/nedxml/msgcompiler.cc)
- [src/nedxml/msgcompiler.h](src/nedxml/msgcompiler.h)
- [src/nedxml/msggenerator.cc](src/nedxml/msggenerator.cc)
- [src/nedxml/msggenerator.h](src/nedxml/msggenerator.h)
- [src/nedxml/msgparser.cc](src/nedxml/msgparser.cc)
- [src/nedxml/msgparser.h](src/nedxml/msgparser.h)
- [src/nedxml/msgtypetable.cc](src/nedxml/msgtypetable.cc)
- [src/nedxml/msgtypetable.h](src/nedxml/msgtypetable.h)
- [src/nedxml/msgyyutil.cc](src/nedxml/msgyyutil.cc)
- [src/nedxml/ned2.lex](src/nedxml/ned2.lex)
- [src/nedxml/ned2.y](src/nedxml/ned2.y)
- [src/nedxml/nedparser.cc](src/nedxml/nedparser.cc)
- [src/nedxml/nedparser.h](src/nedxml/nedparser.h)
- [src/nedxml/nedyyutil.cc](src/nedxml/nedyyutil.cc)
- [src/nedxml/nedyyutil.h](src/nedxml/nedyyutil.h)
- [src/nedxml/yydefs.h](src/nedxml/yydefs.h)
- [src/nedxml/yyutil.cc](src/nedxml/yyutil.cc)
- [src/nedxml/yyutil.h](src/nedxml/yyutil.h)
- [test/core/msg_class_cplusplus_1.test](test/core/msg_class_cplusplus_1.test)
- [test/core/msg_class_recursion_1.test](test/core/msg_class_recursion_1.test)

</details>



## Introduction

The NED (Network Description) and MSG (Message Definition) languages are foundational domain-specific languages in the OMNeT++ framework. They allow modelers to describe network topologies and message structures at a high level, which the framework then translates into simulation components or C++ code. This separation of structure (NED/MSG) from behavior (C++ simple modules) is a core architectural principle of OMNeT++.

## Language Processing Architecture

The processing of these languages involves parsing source files into an Abstract Syntax Tree (AST), validating the tree, and either using it to build the network at runtime (NED) or generating C++ source code (MSG). The `nedxml` library provides the common infrastructure for both languages, including the `ASTNode` base class. The parsers are implemented using Flex and Bison, specifically `ned2.y`/`ned2.lex` [src/nedxml/ned2.y:1-15]() and `msg2.y`/`msg2.lex` [src/nedxml/msg2.y:1-15]().

### Code Entity Mapping: From Source to AST
The following diagram illustrates how the `nedxml` library components map language source files to internal code entities.

**NED/MSG Translation Pipeline**
```mermaid
graph TD
    subgraph "Natural Language Space (Files)"
        NED_FILE[".ned file"]
        MSG_FILE[".msg file"]
    end

    subgraph "Code Entity Space (nedxml library)"
        NP["NedParser"]
        MP["MsgParser"]
        AST["ASTNode / NedElement"]
        MC["MsgCompiler"]
        MA["MsgAnalyzer"]
        CG["MsgCodeGenerator"]
        TABLE["MsgTypeTable"]
    end

    NED_FILE -->|"[src/nedxml/ned2.y]"| NP
    MSG_FILE -->|"[src/nedxml/msg2.y]"| MP
    NP --> AST
    MP --> AST
    AST -->|"[src/nedxml/msgcompiler.cc:103]"| MC
    MC -->|"[src/nedxml/msganalyzer.cc:103]"| MA
    MA -->|"[src/nedxml/msganalyzer.cc:57]"| TABLE
    TABLE -->|"[src/nedxml/msgcodegenerator.cc:23]"| CG
    CG -->|".h / .cc"| CPP["Generated C++"]
```
Sources: [src/nedxml/ned2.y:70-75](), [src/nedxml/msg2.y:55-60](), [src/nedxml/msgcompiler.cc:103-105](), [src/nedxml/msganalyzer.cc:103-105](), [src/nedxml/msgcodegenerator.cc:65-78](), [src/nedxml/msgtypetable.h:39-41]()

## The NED Language

NED allows for the hierarchical description of a network. It defines `simple` modules (the C++ atoms), `compound` modules (the containers), and `channels` (the links).

- **Network Building**: At runtime, the network builder instantiates `cModule` and `cChannel` objects based on NED declarations. Built-in channels like `IdealChannel`, `DelayChannel`, and `DatarateChannel` are predefined in `NedParser` [src/nedxml/nedparser.cc:45-78]().
- **Parsing**: The grammar is defined in `ned2.y` [src/nedxml/ned2.y:27-45](). It supports keywords for topology definition such as `submodules`, `connections`, and `gates` [src/nedxml/ned2.y:30]().
- **Lexical Analysis**: The `ned2.lex` file defines tokens for NED, including complex types like `volatile` parameters and `xml` types [src/nedxml/ned2.lex:88-94]().
- **Expressions**: NED parameters support a rich expression system, including units and operators like `spaceship` (`<=>`) [src/nedxml/ned2.y:41]().

For details on syntax and the runtime builder, see **[NED Language and Network Building](#5.1)**.

## The MSG Language

The MSG language defines the data structures that travel between modules. The `opp_msgtool` utility compiles these into C++ classes derived from `cMessage` or `cPacket` [src/nedxml/msgcodegenerator.cc:43]().

### Message Compilation Pipeline
The compiler performs a multi-stage analysis using `MsgAnalyzer` to populate a `MsgTypeTable`, which `MsgCodeGenerator` then uses to produce C++ files [src/nedxml/msganalyzer.cc:103-105]()[src/nedxml/msgcodegenerator.cc:65-78]().

**MSG Compilation Flow**
```mermaid
flowchart LR
    subgraph "Analysis Stage"
        TABLE["MsgTypeTable"]
        ANALYZER["MsgAnalyzer"]
    end

    subgraph "Generation Stage"
        GEN["MsgCodeGenerator"]
        BASE["_Base Class"]
    end

    ANALYZER -->|"[src/nedxml/msganalyzer.cc:107]"| TABLE
    TABLE -->|"[src/nedxml/msgtypetable.h:76]"| GEN
    GEN -->|"[src/nedxml/msgcompiler.cc:38]"| BASE
    GEN -->|"[src/nedxml/msgcodegenerator.cc:70]"| HEADER["Class_m.h"]
    GEN -->|"[src/nedxml/msgcodegenerator.cc:74]"| SOURCE["Class_m.cc"]
```
Sources: [src/nedxml/msganalyzer.cc:107-122](), [src/nedxml/msgtypetable.h:76-96](), [src/nedxml/msgcompiler.cc:38-40](), [src/nedxml/msgcodegenerator.cc:65-78]()

- **C++ Modernization**: The MSG compiler supports properties like `@enum` for `enum class` declarations [src/nedxml/msgcompiler.cc:47]() and `@baseType` for underlying types [src/nedxml/msgcompiler.cc:48]().
- **Customization**: Using the `@customize` property allows developers to extend generated classes by generating a `_Base` class where logic can be overridden [src/nedxml/msgcompiler.cc:38]().
- **Parsim Support**: The generator produces boilerplate for `doParsimPacking` and `doParsimUnpacking` for standard containers like `std::vector`, `std::list`, and `std::map` to support parallel simulation [src/nedxml/msgcodegenerator.cc:95-215]().

For details on the compiler pipeline and code generation, see **[MSG Compiler and Code Generation](#5.2)**.

## IDE Tooling

The OMNeT++ IDE provides specialized Eclipse-based editors:
- **NED Editor**: Supports a graphical view for drawing topologies and a text view with syntax highlighting.
- **MSG Editor**: Provides syntax highlighting and validation for message definitions.
- **Documentation**: The documentation generator (`opp_neddoc`) uses the AST to produce hyperlinked HTML references for NED and MSG types.

For details on the Eclipse-based editors and documentation generator, see **[IDE NED and MSG Editors](#5.3)**.

## Command-Line Utilities

Primary tools are provided for CLI-based workflows:
- `opp_nedtool`: Used for validating NED files and converting between NED and XML.
- `opp_msgtool`: The primary message compiler utility [src/nedxml/msgcodegenerator.cc:43](). It handles the full pipeline from parsing `.msg` files to generating `.h` and `.cc` files.

Sources: [src/nedxml/msgcodegenerator.cc:43](), [src/nedxml/msgcompiler.cc:35-70]()

---

# Page: NED Language and Network Building

# NED Language and Network Building

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [doc/etc/ned2.dtd](doc/etc/ned2.dtd)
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
- [include/omnetpp/cboolparimpl.h](include/omnetpp/cboolparimpl.h)
- [include/omnetpp/ccomponenttype.h](include/omnetpp/ccomponenttype.h)
- [include/omnetpp/cdoubleparimpl.h](include/omnetpp/cdoubleparimpl.h)
- [include/omnetpp/cdynamicexpression.h](include/omnetpp/cdynamicexpression.h)
- [include/omnetpp/cexpression.h](include/omnetpp/cexpression.h)
- [include/omnetpp/cintparimpl.h](include/omnetpp/cintparimpl.h)
- [include/omnetpp/cnedfunction.h](include/omnetpp/cnedfunction.h)
- [include/omnetpp/cobjectparimpl.h](include/omnetpp/cobjectparimpl.h)
- [include/omnetpp/cpar.h](include/omnetpp/cpar.h)
- [include/omnetpp/cparimpl.h](include/omnetpp/cparimpl.h)
- [include/omnetpp/cstringparimpl.h](include/omnetpp/cstringparimpl.h)
- [include/omnetpp/cxmlparimpl.h](include/omnetpp/cxmlparimpl.h)
- [python/omnetpp/test.py](python/omnetpp/test.py)
- [src/nedxml/dtdclassgen.pl](src/nedxml/dtdclassgen.pl)
- [src/nedxml/msg2.lex](src/nedxml/msg2.lex)
- [src/nedxml/msg2.y](src/nedxml/msg2.y)
- [src/nedxml/msgparser.cc](src/nedxml/msgparser.cc)
- [src/nedxml/msgparser.h](src/nedxml/msgparser.h)
- [src/nedxml/msgyyutil.cc](src/nedxml/msgyyutil.cc)
- [src/nedxml/ned2.lex](src/nedxml/ned2.lex)
- [src/nedxml/ned2.y](src/nedxml/ned2.y)
- [src/nedxml/nedcrossvalidator.cc](src/nedxml/nedcrossvalidator.cc)
- [src/nedxml/nedcrossvalidator.h](src/nedxml/nedcrossvalidator.h)
- [src/nedxml/nedgenerator.cc](src/nedxml/nedgenerator.cc)
- [src/nedxml/nedgenerator.h](src/nedxml/nedgenerator.h)
- [src/nedxml/nedparser.cc](src/nedxml/nedparser.cc)
- [src/nedxml/nedparser.h](src/nedxml/nedparser.h)
- [src/nedxml/nedresourcecache.cc](src/nedxml/nedresourcecache.cc)
- [src/nedxml/nedresourcecache.h](src/nedxml/nedresourcecache.h)
- [src/nedxml/nedsyntaxvalidator.cc](src/nedxml/nedsyntaxvalidator.cc)
- [src/nedxml/nedsyntaxvalidator.h](src/nedxml/nedsyntaxvalidator.h)
- [src/nedxml/nedtypeinfo.cc](src/nedxml/nedtypeinfo.cc)
- [src/nedxml/nedtypeinfo.h](src/nedxml/nedtypeinfo.h)
- [src/nedxml/nedyyutil.cc](src/nedxml/nedyyutil.cc)
- [src/nedxml/nedyyutil.h](src/nedxml/nedyyutil.h)
- [src/nedxml/yydefs.h](src/nedxml/yydefs.h)
- [src/nedxml/yyutil.cc](src/nedxml/yyutil.cc)
- [src/nedxml/yyutil.h](src/nedxml/yyutil.h)
- [src/sim/cboolparimpl.cc](src/sim/cboolparimpl.cc)
- [src/sim/cdoubleparimpl.cc](src/sim/cdoubleparimpl.cc)
- [src/sim/cdynamicexpression.cc](src/sim/cdynamicexpression.cc)
- [src/sim/cintparimpl.cc](src/sim/cintparimpl.cc)
- [src/sim/cnedfunction.cc](src/sim/cnedfunction.cc)
- [src/sim/cobjectparimpl.cc](src/sim/cobjectparimpl.cc)
- [src/sim/cpar.cc](src/sim/cpar.cc)
- [src/sim/cparimpl.cc](src/sim/cparimpl.cc)
- [src/sim/cstringparimpl.cc](src/sim/cstringparimpl.cc)
- [src/sim/ctemporaryowner.cc](src/sim/ctemporaryowner.cc)
- [src/sim/ctemporaryowner.h](src/sim/ctemporaryowner.h)
- [src/sim/cxmlparimpl.cc](src/sim/cxmlparimpl.cc)
- [src/sim/nedfunctions.cc](src/sim/nedfunctions.cc)
- [src/sim/nedsupport.cc](src/sim/nedsupport.cc)
- [src/sim/nedsupport.h](src/sim/nedsupport.h)
- [src/sim/netbuilder/cdynamicchanneltype.cc](src/sim/netbuilder/cdynamicchanneltype.cc)
- [src/sim/netbuilder/cdynamicchanneltype.h](src/sim/netbuilder/cdynamicchanneltype.h)
- [src/sim/netbuilder/cdynamicmoduletype.cc](src/sim/netbuilder/cdynamicmoduletype.cc)
- [src/sim/netbuilder/cdynamicmoduletype.h](src/sim/netbuilder/cdynamicmoduletype.h)
- [src/sim/netbuilder/cnedloader.cc](src/sim/netbuilder/cnedloader.cc)
- [src/sim/netbuilder/cnedloader.h](src/sim/netbuilder/cnedloader.h)
- [src/sim/netbuilder/cnednetworkbuilder.cc](src/sim/netbuilder/cnednetworkbuilder.cc)
- [src/sim/netbuilder/cnednetworkbuilder.h](src/sim/netbuilder/cnednetworkbuilder.h)
- [test/core/NED_expr_refs_n1.test](test/core/NED_expr_refs_n1.test)
- [test/core/NED_functions_1.test](test/core/NED_functions_1.test)
- [test/core/NED_jsonparam_class_1.test](test/core/NED_jsonparam_class_1.test)
- [test/core/NED_jsonparam_gc_1.test](test/core/NED_jsonparam_gc_1.test)
- [test/core/NED_jsonparam_ownership_1.test](test/core/NED_jsonparam_ownership_1.test)
- [test/core/NED_omittedType_1.test](test/core/NED_omittedType_1.test)
- [test/core/NED_par_assignment_1.test](test/core/NED_par_assignment_1.test)
- [test/core/NED_par_mutability_1.test](test/core/NED_par_mutability_1.test)
- [test/core/NED_par_mutability_2.test](test/core/NED_par_mutability_2.test)
- [test/core/NED_paramcrossref_n1.test](test/core/NED_paramcrossref_n1.test)
- [test/core/NED_paramcrossref_n3.test](test/core/NED_paramcrossref_n3.test)
- [test/core/NED_submodule_like_params_1.test](test/core/NED_submodule_like_params_1.test)
- [test/core/NED_unit_n13.test](test/core/NED_unit_n13.test)
- [test/core/NED_xml_3.test](test/core/NED_xml_3.test)
- [test/core/NED_xmldoc_3.test](test/core/NED_xmldoc_3.test)
- [test/core/cDynamicExpression_resolver_1.test](test/core/cDynamicExpression_resolver_1.test)
- [test/core/cDynamicExpression_symboltable_1.test](test/core/cDynamicExpression_symboltable_1.test)
- [test/core/inifile_params_n1.test](test/core/inifile_params_n1.test)

</details>



## Purpose and Scope

This page covers the NED (Network Description) language and the process by which OMNeT++ transforms NED definitions into runtime simulation components. NED is a declarative language for describing the structure of simulation models, including module types, network topologies, connections, and parameters.

The implementation relies on a pipeline involving a lexer/parser (`ned2.lex`, `ned2.y`), a resource cache (`NedResourceCache`), and a network builder (`cNedNetworkBuilder`) that instantiates C++ objects from these declarations.

## NED Language Overview

### File Structure and Syntax
NED files use the `.ned` extension and consist of type declarations organized into packages [doc/src/manual/appendix-ned-ref.tex:10-11](). The grammar is defined in `ned2.y` [src/nedxml/ned2.y:1-70](), which uses a GLR parser to handle hierarchical module definitions [src/nedxml/ned2.y:74-88](). Key tokens include `MODULE`, `SIMPLE`, `NETWORK`, `CHANNEL`, `PARAMETERS`, `GATES`, and `CONNECTIONS` [src/nedxml/ned2.y:27-36]().

The lexical analyzer `ned2.lex` handles tokens for identifiers, numeric literals, and specialized states for string literals and properties. NED identifiers are case-sensitive and composed of letters, numbers, and underscores [doc/src/manual/appendix-ned-ref.tex:48-61]().

**Sources:** [src/nedxml/ned2.y:1-124](), [doc/src/manual/appendix-ned-ref.tex:1-61](), [src/nedxml/ned2.lex:1-126]()

## Component Types in NED

NED defines several primary component types that are transformed into C++ classes:

| NED Type | Runtime C++ Class | Description |
| :--- | :--- | :--- |
| `simple` | `cSimpleModule` | Atomic component with C++ implementation [doc/src/manual/ch-simple-modules.tex:6-7](). |
| `module` | `cModule` | Compound module containing submodules [doc/src/manual/ch-ned-lang.tex:10-11](). |
| `channel` | `cChannel` | Connection medium (e.g., `cDelayChannel`, `cDatarateChannel`) [doc/src/manual/appendix-ned-ref.tex:147-180](). |
| `network` | `cModuleType` | A compound module that can be instantiated as a top-level model [src/sim/netbuilder/cnednetworkbuilder.cc:62](). |

### Code Entity Association: NED to C++ Runtime
This diagram illustrates how NED source concepts map to specific C++ classes within the simulation kernel.

```mermaid
graph TD
    subgraph "Natural Language Space (NED Source)"
        S["NED Source (.ned files)"] --> T["NED Parser (ned2.y, ned2.lex)"]
    end
    subgraph "Code Entity Space (OMNeT++ Kernel)"
        T --> NedFileElement["NedFileElement (AST)"]
        NedFileElement --> NedResourceCache["NedResourceCache"]
        NedResourceCache --> NedTypeInfo["NedTypeInfo"]
        NedTypeInfo --> cComponentType["cComponentType (e.g., cModuleType, cChannelType)"]
        cComponentType --> cNedNetworkBuilder["cNedNetworkBuilder"]
        cNedNetworkBuilder --> cModule["cModule (runtime object)"]
        cNedNetworkBuilder --> cChannel["cChannel (runtime object)"]
        cModule --> cSimpleModule["cSimpleModule"]
        cChannel --> cDatarateChannel["cDatarateChannel"]
    end
```

**Sources:** [src/sim/netbuilder/cnednetworkbuilder.cc:108-114](), [src/sim/netbuilder/cnednetworkbuilder.cc:62](), [doc/src/manual/ch-simple-modules.tex:6-11](), [src/nedxml/ned2.y:1-70](), [src/nedxml/ned2.lex:1-126](), [src/nedxml/nedresourcecache.cc:41-48](), [src/nedxml/nedtypeinfo.cc:1-30]()

## NED Resource Management

The `NedResourceCache` is the central repository for all loaded NED types.

### NedResourceCache and NedTypeInfo
- **NedResourceCache**: Loads NED files from folders, parses them into `NedFileElement` trees, and stores them [src/nedxml/nedresourcecache.cc:41-48](). It also handles built-in declarations like `IdealChannel` and `DatarateChannel` [src/nedxml/nedresourcecache.cc:49-67]().
- **NedTypeInfo**: Provides resolved information about inheritance (`extends`), parameters, and gates for a specific NED type. It handles the resolution of fully qualified names and inheritance cycles [src/nedxml/nedtypeinfo.cc:1-30]().

### Loading Pipeline
1. `loadNedSourceFolder()` canonicalizes paths and determines package names [src/nedxml/nedresourcecache.cc:81-93]().
2. `doLoadNedFileOrText()` invokes the parser and validator [src/nedxml/nedresourcecache.cc:125-138]().
3. `addFile()` registers the `NedFileElement` and collects types [src/nedxml/nedresourcecache.cc:140-175]().

**Sources:** [src/nedxml/nedresourcecache.cc:41-175](), [src/nedxml/nedresourcecache.h:1-40](), [src/nedxml/nedtypeinfo.cc:1-30]()

## Network Building Process

The `cNedNetworkBuilder` class transforms static NED declarations into live C++ objects.

### Implementation of Network Setup

```mermaid
graph TD
    subgraph "NED Infrastructure"
        Loader["cNedLoader"] -- "getDecl()" --> Decl["cNedDeclaration"]
    end
    
    subgraph "Building Logic (cNedNetworkBuilder)"
        Builder["cNedNetworkBuilder"]
        Builder -- "addParametersAndGatesTo(cComponent*, cNedDeclaration*)" --> Comp["cComponent"]
        Builder -- "doAddParametersAndGatesTo(cComponent*, cNedDeclaration*)" --> Par["cPar"]
        Builder -- "doParams(cComponent*, ParametersElement*, bool, bool)" --> ParImpl["cParImpl (e.g., cIntParImpl)"]
        Builder -- "doGates(cModule*, GatesElement*)" --> Gate["cGate"]
        Builder -- "doAddConnection(cModule*, ConnectionElement*, int, int)" --> Chan["cChannel"]
        Builder -- "resolveGate(cModule*, const char*, int, int, bool)" --> GRes["cGate Resolution"]
        Builder -- "assignSubcomponentParams(cComponent*, NedElement*)" --> SubCompPar["Subcomponent Parameters"]
        Builder -- "assignParametersFromPatterns(cComponent*)" --> PatternPar["Pattern-based Parameters"]
    end

    Decl -- "AST Data (NedElement)" --> Builder
```

### Key Functions
- **addParametersAndGatesTo()**: Entry point for initializing a component's interface, handling both direct and inherited parameters and gates [src/sim/netbuilder/cnednetworkbuilder.cc:97-117]().
- **doAddParametersAndGatesTo()**: Recursively processes super types to ensure inherited parameters are added first [src/sim/netbuilder/cnednetworkbuilder.cc:119-143]().
- **assignParametersFromPatterns()**: Applies "deep" parameter assignments (patterns) from the network level [src/sim/netbuilder/cnednetworkbuilder.cc:116]().
- **doParams()**: Iterates through `ParamElement` nodes to create and assign `cPar` objects to the component [src/sim/netbuilder/cnednetworkbuilder.cc:164-170]().
- **doGates()**: Creates and configures gates for a module based on NED `GatesElement` [src/sim/netbuilder/cnednetworkbuilder.cc:141]().
- **doAddConnection()**: Creates `cChannel` objects and connects gates based on `ConnectionElement` [src/sim/netbuilder/cnednetworkbuilder.cc:300-305]().

**Sources:** [src/sim/netbuilder/cnednetworkbuilder.cc:97-175](), [src/sim/netbuilder/cnednetworkbuilder.h:48-120](), [src/sim/netbuilder/cnednetworkbuilder.cc:300-305]()

## Expression Handling and NED Functions

NED expressions are parsed into `cDynamicExpression` objects [src/sim/cdynamicexpression.cc:64-66](). The expression engine uses a translator system to map NED syntax to internal `Expression` AST nodes [src/sim/cdynamicexpression.cc:134-140]().

### NED Support Logic
The `nedsupport` namespace provides the bridge between the expression engine and the simulation kernel:
- **NedFunctionNode**: Evaluates NED functions by invoking `cNedFunction::invoke()` [src/sim/nedsupport.cc:94-109]().
- **getContextComponent()**: Resolves `this`, `parent`, or submodule references within expressions [src/sim/nedsupport.cc:118-135]().
- **makeNedValue() / makeExprValue()**: Converts between the internal `ExprValue` of the expression engine and the simulation kernel's `cValue` [src/sim/nedsupport.cc:44-68]().

### Built-in Functions
Functions are registered via `Define_NED_Function2` and implemented in `nedfunctions.cc`:
- **Math**: `acos`, `sin`, `pow`, `sqrt`, `fabs`, `min`, `max` [src/sim/nedfunctions.cc:61-124]().
- **Units**: `dropUnit`, `replaceUnit`, `convertUnit`, `unitOf` [src/sim/nedfunctions.cc:131-174]().
- **Strings**: `length`, `contains`, `substring` [src/sim/nedfunctions.cc:181-201]().

**Sources:** [src/sim/nedsupport.cc:38-175](), [src/sim/nedfunctions.cc:45-201](), [src/sim/cdynamicexpression.cc:64-140]()

## Properties and Metadata

Properties provide metadata for components and parameters.

- **getBooleanProperty()**: Utility to check for boolean NED properties (e.g., `@mutable`) [src/sim/netbuilder/cnednetworkbuilder.cc:87-95]().
- **@namespace**: Defines the C++ namespace for the component, often set in `package.ned` [src/nedxml/nedresourcecache.cc:166-168]().
- **@display**: Used for graphical visualization (display strings). These strings control icons, position, and layout in Qtenv [doc/src/manual/ch-ned-lang.tex:56-58]().

**Sources:** [src/sim/netbuilder/cnednetworkbuilder.cc:87-95](), [src/nedxml/nedresourcecache.cc:156-171](), [doc/src/manual/ch-ned-lang.tex:43-60]()

## Parameter Implementations

The `cPar` class uses a `cParImpl` backend to store values or expressions [src/sim/cpar.cc:39-60]().

| Class | Role |
| :--- | :--- |
| `cIntParImpl` | Stores `intval_t` values [src/sim/cintparimpl.cc:29-32](). |
| `cBoolParImpl` | Stores `bool` values [src/sim/cboolparimpl.cc:29-32](). |
| `cStringParImpl` | Stores string values [src/sim/cstringparimpl.cc:29-32](). |
| `cObjectParImpl` | Stores pointers to `cObject` instances [src/sim/cobjectparimpl.cc:29-32](). |
| `cXMLParImpl` | Stores `cXMLElement` pointers [src/sim/cxmlparimpl.cc:29-32]().
| `cDoubleParImpl` | Stores `double` values [src/sim/cdoubleparimpl.cc:29-32](). |

### Code Entity Space: Parameter Hierarchy
This diagram shows the relationship between the public `cPar` interface and its implementation classes.

```mermaid
classDiagram
    class cPar {
        +Type getType()
        +cParImpl* p
    }
    class cParImpl {
        <<abstract>>
        +bool isShared()
        +virtual int compare(cParImpl* other)
    }
    class cIntParImpl {
        +intval_t val
    }
    class cBoolParImpl {
        +bool val
    }
    class cStringParImpl {
        +std::string val
    }
    class cObjectParImpl {
        +cObject* obj
    }
    class cXMLParImpl {
        +cXMLElement* obj
    }
    class cDoubleParImpl {
        +double val
    }

    cPar *-- cParImpl
    cParImpl <|-- cIntParImpl
    cParImpl <|-- cBoolParImpl
    cParImpl <|-- cStringParImpl
    cParImpl <|-- cObjectParImpl
    cParImpl <|-- cXMLParImpl
    cParImpl <|-- cDoubleParImpl
```

**Sources:** [src/sim/cpar.cc:39-60](), [include/omnetpp/cpar.h:100-105](), [include/omnetpp/cparimpl.h:38-43](), [src/sim/cintparimpl.cc:29-32](), [src/sim/cboolparimpl.cc:29-32](), [src/sim/cstringparimpl.cc:29-32](), [src/sim/cobjectparimpl.cc:29-32](), [src/sim/cxmlparimpl.cc:29-32](), [src/sim/cdoubleparimpl.cc:29-32]()

---

# Page: MSG Compiler and Code Generation

# MSG Compiler and Code Generation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [doc/etc/msg2.dtd](doc/etc/msg2.dtd)
- [include/omnetpp/cclassdescriptor.h](include/omnetpp/cclassdescriptor.h)
- [include/omnetpp/cdynamicdescriptor.h](include/omnetpp/cdynamicdescriptor.h)
- [include/omnetpp/cenum.h](include/omnetpp/cenum.h)
- [include/omnetpp/cmessageprinter.h](include/omnetpp/cmessageprinter.h)
- [include/omnetpp/cregistrationlist.h](include/omnetpp/cregistrationlist.h)
- [include/omnetpp/cwatch.h](include/omnetpp/cwatch.h)
- [src/common/fileutil.cc](src/common/fileutil.cc)
- [src/common/fileutil.h](src/common/fileutil.h)
- [src/envir/matchablefield.cc](src/envir/matchablefield.cc)
- [src/envir/matchablefield.h](src/envir/matchablefield.h)
- [src/envir/matchableobject.cc](src/envir/matchableobject.cc)
- [src/envir/matchableobject.h](src/envir/matchableobject.h)
- [src/envir/objectprinter.cc](src/envir/objectprinter.cc)
- [src/nedxml/msganalyzer.cc](src/nedxml/msganalyzer.cc)
- [src/nedxml/msganalyzer.h](src/nedxml/msganalyzer.h)
- [src/nedxml/msgcodegenerator.cc](src/nedxml/msgcodegenerator.cc)
- [src/nedxml/msgcodegenerator.h](src/nedxml/msgcodegenerator.h)
- [src/nedxml/msgcompiler.cc](src/nedxml/msgcompiler.cc)
- [src/nedxml/msgcompiler.h](src/nedxml/msgcompiler.h)
- [src/nedxml/msggenerator.cc](src/nedxml/msggenerator.cc)
- [src/nedxml/msggenerator.h](src/nedxml/msggenerator.h)
- [src/nedxml/msgtypetable.cc](src/nedxml/msgtypetable.cc)
- [src/nedxml/msgtypetable.h](src/nedxml/msgtypetable.h)
- [src/nedxml/nedtools.cc](src/nedxml/nedtools.cc)
- [src/nedxml/nedtools.h](src/nedxml/nedtools.h)
- [src/nedxml/opp_msgc](src/nedxml/opp_msgc)
- [src/nedxml/opp_msgtool.cc](src/nedxml/opp_msgtool.cc)
- [src/nedxml/opp_msgtool.h](src/nedxml/opp_msgtool.h)
- [src/nedxml/opp_nedtool.cc](src/nedxml/opp_nedtool.cc)
- [src/nedxml/opp_nedtool.h](src/nedxml/opp_nedtool.h)
- [src/sim/carray.cc](src/sim/carray.cc)
- [src/sim/cclassdescriptor.cc](src/sim/cclassdescriptor.cc)
- [src/sim/cdynamicdescriptor.cc](src/sim/cdynamicdescriptor.cc)
- [src/sim/cenum.cc](src/sim/cenum.cc)
- [src/sim/cobjectfactory.cc](src/sim/cobjectfactory.cc)
- [src/sim/cregistrationlist.cc](src/sim/cregistrationlist.cc)
- [src/sim/cwatch.cc](src/sim/cwatch.cc)
- [test/common/fileutil_exists_1.test](test/common/fileutil_exists_1.test)
- [test/core/lib/Units.h](test/core/lib/Units.h)
- [test/core/msg_aliasing_1.test](test/core/msg_aliasing_1.test)
- [test/core/msg_class_cplusplus_1.test](test/core/msg_class_cplusplus_1.test)
- [test/core/msg_class_recursion_1.test](test/core/msg_class_recursion_1.test)
- [test/core/msg_cobject_customize_1.test](test/core/msg_cobject_customize_1.test)
- [test/core/msg_enum_1.test](test/core/msg_enum_1.test)
- [test/core/msg_fieldasstring_1.test](test/core/msg_fieldasstring_1.test)
- [test/core/msg_fromAnyPtr_1.test](test/core/msg_fromAnyPtr_1.test)
- [test/core/msg_getFieldValue_1.test](test/core/msg_getFieldValue_1.test)
- [test/core/msg_message_customize_1.test](test/core/msg_message_customize_1.test)
- [test/core/msg_namespace_3.test](test/core/msg_namespace_3.test)
- [test/core/msg_namespace_5.test](test/core/msg_namespace_5.test)
- [test/core/msg_namespace_foreignclass_1.test](test/core/msg_namespace_foreignclass_1.test)
- [test/core/msg_omnetpptypes_1.test](test/core/msg_omnetpptypes_1.test)
- [test/core/msg_sizetype_1.test](test/core/msg_sizetype_1.test)
- [test/core/msg_units_1.test](test/core/msg_units_1.test)

</details>



The MSG compiler transforms Message Definition Language (MSG) files into C++ code. MSG files define message types, packets, classes, structs, and enums using a domain-specific syntax. The compiler parses these definitions, analyzes type information and inheritance relationships, and generates C++ header and implementation files with constructors, accessors, serialization methods, and optional descriptor classes for runtime reflection.

## MSG Compiler Architecture

The MSG compiler is implemented as a pipeline with distinct phases: parsing, type analysis, and code generation. The `MsgCompiler` class orchestrates the process, delegating to specialized components.

**MSG Compiler Component Architecture**

```mermaid
graph TD
    MSGFile["example.msg"] --> MsgCompiler["MsgCompiler::generate()"]
    
    subgraph "Parsing Phase"
        MsgCompiler --> MsgParser["MsgParser::parseMsgFile()"]
        MsgParser --> AST["MsgFileElement*\n(Abstract Syntax Tree)"]
    end
    
    subgraph "Analysis Phase"
        AST --> Collector["MsgCompiler::collectTypes()"]
        Collector --> MsgAnalyzer["MsgAnalyzer"]
        MsgAnalyzer --> ExtractClass["extractClassInfo()"]
        MsgAnalyzer --> ExtractEnum["extractEnumInfo()"]
        MsgAnalyzer --> AnalyzeClass["analyzeClassOrStruct()"]
        MsgAnalyzer --> AnalyzeFields["analyzeFields()"]
        ExtractClass --> TypeTable["MsgTypeTable"]
        ExtractEnum --> TypeTable
        AnalyzeClass --> TypeTable
        AnalyzeFields --> TypeTable
    end
    
    subgraph "Code Generation Phase"
        TypeTable --> GenCode["MsgCompiler::generateCode()"]
        GenCode --> MsgCodeGen["MsgCodeGenerator"]
        MsgCodeGen --> GenClass["generateClass()"]
        MsgCodeGen --> GenStruct["generateStruct()"]
        MsgCodeGen --> GenEnum["generateEnum()"]
        MsgCodeGen --> GenDesc["generateDescriptorClass()"]
        GenClass --> HeaderFile["example_m.h"]
        GenStruct --> HeaderFile
        GenEnum --> HeaderFile
        GenDesc --> HeaderFile
        GenClass --> ImplFile["example_m.cc"]
        GenStruct --> ImplFile
        GenEnum --> ImplFile
        GenDesc --> ImplFile
    end
```

**Key Classes and Responsibilities**

| Class | Location | Responsibility |
|-------|----------|----------------|
| `MsgCompiler` | [src/nedxml/msgcompiler.cc:25-29]() | Orchestrates compilation pipeline; handles imports and built-in definitions. |
| `MsgParser` | [src/nedxml/msgparser.cc:98-101]() | Parses MSG text into AST using Bison/Flex parser. |
| `MsgAnalyzer` | [src/nedxml/msganalyzer.h:41-51]() | Extracts and analyzes type information from AST nodes. |
| `MsgTypeTable` | [src/nedxml/msgtypetable.h:39-40]() | Stores `ClassInfo` and `EnumInfo` structures for all defined types. |
| `MsgCodeGenerator` | [src/nedxml/msgcodegenerator.cc:23-26]() | Generates C++ header and implementation files. |

Sources: [src/nedxml/msgcompiler.cc:1-30](), [src/nedxml/msganalyzer.h:41-51](), [src/nedxml/msgtypetable.h:39-40](), [src/nedxml/msgcodegenerator.cc:65-87]()

## Compilation Pipeline

The compilation process follows a multi-stage pipeline. `opp_msgtool` acts as the command-line entry point, invoking `MsgCompiler`.

**MSG Compilation Sequence**

```mermaid
sequenceDiagram
    participant opp_msgtool
    participant MsgCompiler
    participant MsgParser
    participant MsgAnalyzer
    participant MsgTypeTable
    participant MsgCodeGen as MsgCodeGenerator
    
    opp_msgtool->>MsgCompiler: generate(fileElement, hFile, ccFile)
    
    Note over MsgCompiler: Phase 1: Built-in Types
    MsgCompiler->>MsgCompiler: importBuiltinDefinitions()
    MsgCompiler->>MsgParser: parseMsgText(BUILTIN_DEFINITIONS)
    MsgParser-->>MsgCompiler: ASTNode*
    
    Note over MsgCompiler: Phase 2: Process Imports
    loop For each import
        MsgCompiler->>MsgParser: parseMsgFile(importFile)
        MsgParser-->>MsgCompiler: MsgFileElement*
    end
    
    Note over MsgCompiler: Phase 3: Main File Analysis
    loop For each type declaration
        MsgCompiler->>MsgAnalyzer: extractClassInfo() or extractEnumInfo()
        MsgAnalyzer->>MsgTypeTable: addClass(classInfo)
    end
    
    Note over MsgCompiler: Phase 4: Type Resolution
    loop For each type
        MsgCompiler->>MsgAnalyzer: ensureAnalyzed(classInfo)
        MsgAnalyzer->>MsgAnalyzer: analyzeClassOrStruct()
        MsgAnalyzer->>MsgAnalyzer: analyzeFields()
    end
    
    Note over MsgCompiler: Phase 5: Code Generation
    MsgCompiler->>MsgCodeGen: openFiles(hFile, ccFile)
    loop For each class/struct
        MsgCompiler->>MsgCodeGen: generateClass() or generateStruct()
    end
    MsgCompiler->>MsgCodeGen: closeFiles()
```

Sources: [src/nedxml/msgcompiler.cc:35-120](), [src/nedxml/msganalyzer.cc:103-122](), [src/nedxml/msgcodegenerator.cc:65-87](), [src/nedxml/opp_msgtool.cc:97-126]()

### Built-in Type Definitions

The compiler loads built-in definitions from `MsgCompiler::BUILTIN_DEFINITIONS` before processing user files. This includes:

- **Property declarations**: `@property[customize]`, `@property[abstract]`, `@property[primitive]`. [src/nedxml/msgcompiler.cc:38-41]()
- **Type attributes**: `@property[opaque]`, `@property[byValue]`, `@property[cppType]`. [src/nedxml/msgcompiler.cc:42-50]()
- **Conversion templates**: `@property[fromString]`, `@property[toString]`, `@property[toValue]`. [src/nedxml/msgcompiler.cc:54-57]()

Each built-in type has properties that control its behavior:
- `@actually(typename)`: Specifies the actual C++ type name if different from MSG name. [src/nedxml/msganalyzer.cc:112-115]()
- `@primitive`: Marks as primitive (implies `@opaque @byValue @editable @subclassable(false) @supportsPtr(false)`). [src/nedxml/msgcompiler.cc:41-41]()
- `@defaultValue(val)`: Default value for fields of this type. [src/nedxml/msgcompiler.cc:49-49]()

Sources: [src/nedxml/msgcompiler.cc:35-70](), [src/nedxml/msganalyzer.h:92-145]()

### Type Analysis Process

`MsgAnalyzer` performs deep analysis of the AST to populate the type table:

1.  **Class Info Extraction** (`extractClassInfo()`):
    -   Determines if the node is a `class`, `struct`, `message`, or `packet`. [src/nedxml/msganalyzer.cc:107-122]()
    -   Extracts properties and inheritance (`extends`) information. [src/nedxml/msganalyzer.cc:111-117]()

2.  **Field Analysis** (`extractFields()`):
    -   Iterates through `FieldElement` children. [src/nedxml/msganalyzer.cc:162-184]()
    -   Identifies pointers (`isPointer`), arrays (`isArray`), and abstract fields. [src/nedxml/msganalyzer.cc:168-172]()
    -   Validates for duplicate field names within the same class. [src/nedxml/msganalyzer.cc:176-178]()

Sources: [src/nedxml/msganalyzer.cc:107-185](), [src/nedxml/msganalyzer.h:61-75]()

## Type Information Storage

`MsgTypeTable` stores type metadata in `ClassInfo` and `FieldInfo` structures. These structures drive code generation and descriptor creation.

**Type Information Data Model**

```mermaid
classDiagram
    class MsgTypeTable {
        +Property
        +Properties
        +FieldInfo
        +ClassInfo
        +EnumItem
    }
    
    class ClassInfo {
        +ASTNode* astNode
        +string keyword
        +string name
        +string qname
        +string extendsName
        +bool isClass
        +bool isEnum
        +FieldList fieldList
        +Properties props
    }
    
    class FieldInfo {
        +ASTNode* astNode
        +string name
        +string type
        +string typeQName
        +bool isAbstract
        +bool isPointer
        +bool isArray
        +string dataType
        +string getter
        +string setter
        +Properties props
    }
    
    class Properties {
        -vector~Property~ properties
        +add(Property)
        +get(name, index) Property*
    }
    
    MsgTypeTable --> ClassInfo : "manages"
    ClassInfo --> FieldInfo : "contains"
    ClassInfo --> Properties : "has"
    FieldInfo --> Properties : "has"
```

Sources: [src/nedxml/msgtypetable.h:44-259](), [src/nedxml/msganalyzer.cc:107-122]()

## MSG Properties Reference

Properties control code generation behavior. They are defined in `MsgCompiler::BUILTIN_DEFINITIONS` and validated in `MsgAnalyzer`.

**Common Properties**

| Property | Usage | Effect on Generated Code |
|----------|-------|--------------------------|
| `@customize` | class | Generates `ClassName_Base`; user implements `ClassName`. [src/nedxml/msgcompiler.cc:38]() |
| `@abstract` | field, class | Makes class or field abstract (pure virtual). [src/nedxml/msgcompiler.cc:39]() |
| `@existingClass`| class | Skip class generation; only generate descriptor. [src/nedxml/msgcompiler.cc:60]() |
| `@descriptor` | class | Controls descriptor generation (`true`/`false`/`readonly`). [src/nedxml/msgcompiler.cc:61]() |
| `@owned` | field | Field is an owned pointer (calls `take()`/`drop()`). [src/nedxml/msgtypetable.h:89-91]() |
| `@nopack` | field | Skip field in `parsimPack()`/`parsimUnpack()`. [src/nedxml/msgcompiler.cc:67]() |

Sources: [src/nedxml/msgcompiler.cc:35-90](), [src/nedxml/msganalyzer.h:95-145]()

## Generated Code Patterns

`MsgCodeGenerator` produces C++ code organized into header (`.h`) and implementation (`.cc`) files.

### Serialization and Parsim

The generator produces `parsimPack` and `parsimUnpack` methods for parallel simulation. It includes a boilerplate for standard containers like `std::vector`, `std::list`, `std::set`, and `std::map` to handle their elements recursively.

**Parsim Template Boilerplate Snippet**
```cpp
namespace omnetpp {
template<typename T, typename A>
void doParsimPacking(omnetpp::cCommBuffer *buffer, const std::vector<T,A>& v) {
    int n = v.size();
    doParsimPacking(buffer, n);
    for (int i = 0; i < n; i++)
        doParsimPacking(buffer, v[i]);
}
}
```
Sources: [src/nedxml/msgcodegenerator.cc:95-215]()

### Runtime Reflection (Descriptors)

For every MSG class/struct, the compiler can generate a `cClassDescriptor` subclass. These descriptors allow the simulation GUI (Qtenv) and other tools to inspect and modify objects at runtime.

-   **Field Metadata**: Descriptors store flags like `FD_ISARRAY`, `FD_ISCOMPOUND`, `FD_ISPOINTER`, and `FD_ISEDITABLE`. [include/omnetpp/cclassdescriptor.h:43-53]()
-   **String Conversion**: Descriptors provide `getFieldValueAsString()` and `setFieldValueAsString()` using utility functions like `long2string()` and `string2long()`. [src/sim/cclassdescriptor.cc:39-105]()
-   **Enum Support**: Descriptors use `cEnum` to map numeric values to string constants. [src/sim/cclassdescriptor.cc:107-164]()

Sources: [include/omnetpp/cclassdescriptor.h:39-181](), [src/sim/cclassdescriptor.cc:204-245]()

## Utilities: opp_msgtool and opp_nedtool

The MSG compiler is primarily invoked via `opp_msgtool` (often aliased as `opp_msgc`).

-   **opp_msgtool**: The main compiler utility. It supports parsing MSG files, validating against `msg2.dtd`, generating XML ASTs, and producing C++ code. [src/nedxml/opp_msgtool.cc:43-47](), [src/nedxml/opp_msgtool.cc:97-126]()
-   **opp_msgc**: A shell script wrapper around `opp_msgtool` for backward compatibility. [src/nedxml/opp_msgc:1-2]()
-   **opp_nedtool**: A multi-purpose tool for NED and MSG files, capable of validation and XML conversion. [src/nedxml/opp_nedtool.cc:228-230]()

**Dependency Generation**
`opp_msgtool` can generate makefile dependencies using the `-M` flag, identifying all imported MSG files required for a build. [src/nedxml/opp_msgtool.cc:209-220]()

Sources: [src/nedxml/opp_msgtool.cc:7-47](), [src/nedxml/opp_msgc:1-2](), [src/nedxml/opp_nedtool.cc:7-45]()

---

# Page: IDE NED and MSG Editors

# IDE NED and MSG Editors

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/layout/arrowcoords.cc](src/layout/arrowcoords.cc)
- [src/layout/arrowcoords.h](src/layout/arrowcoords.h)
- [src/nedxml/astbuilder.cc](src/nedxml/astbuilder.cc)
- [src/nedxml/astbuilder.h](src/nedxml/astbuilder.h)
- [src/nedxml/astnode.cc](src/nedxml/astnode.cc)
- [src/nedxml/astnode.h](src/nedxml/astnode.h)
- [src/nedxml/errorstore.cc](src/nedxml/errorstore.cc)
- [src/nedxml/exception.cc](src/nedxml/exception.cc)
- [src/nedxml/xmlastparser.cc](src/nedxml/xmlastparser.cc)
- [src/nedxml/xmlastparser.h](src/nedxml/xmlastparser.h)
- [src/nedxml/xmlgenerator.cc](src/nedxml/xmlgenerator.cc)
- [src/nedxml/xmlgenerator.h](src/nedxml/xmlgenerator.h)
- [src/qtenv/arrow.cc](src/qtenv/arrow.cc)
- [src/qtenv/arrow.h](src/qtenv/arrow.h)
- [src/utils/opp_neddoc](src/utils/opp_neddoc)
- [test/misc/neddoc/hyperlinking.ned](test/misc/neddoc/hyperlinking.ned)
- [ui/org.omnetpp.cdt/src/org/omnetpp/cdt/handlers/GotoCppDefinitionForNedTypeHandler.java](ui/org.omnetpp.cdt/src/org/omnetpp/cdt/handlers/GotoCppDefinitionForNedTypeHandler.java)
- [ui/org.omnetpp.common.core/src/org/omnetpp/common/ui/ColorSelector.java](ui/org.omnetpp.common.core/src/org/omnetpp/common/ui/ColorSelector.java)
- [ui/org.omnetpp.common.core/src/org/omnetpp/common/ui/RadioGroup.java](ui/org.omnetpp.common.core/src/org/omnetpp/common/ui/RadioGroup.java)
- [ui/org.omnetpp.common.core/src/org/omnetpp/common/util/CollectionUtils.java](ui/org.omnetpp.common.core/src/org/omnetpp/common/util/CollectionUtils.java)
- [ui/org.omnetpp.common/src/org/omnetpp/common/canvas/BorderedComposite.java](ui/org.omnetpp.common/src/org/omnetpp/common/canvas/BorderedComposite.java)
- [ui/org.omnetpp.common/src/org/omnetpp/common/editor/text/Keywords.java](ui/org.omnetpp.common/src/org/omnetpp/common/editor/text/Keywords.java)
- [ui/org.omnetpp.common/src/org/omnetpp/common/editor/text/NedCommentFormatter.java](ui/org.omnetpp.common/src/org/omnetpp/common/editor/text/NedCommentFormatter.java)
- [ui/org.omnetpp.common/src/org/omnetpp/common/editor/text/SyntaxHighlightHelper.java](ui/org.omnetpp.common/src/org/omnetpp/common/editor/text/SyntaxHighlightHelper.java)
- [ui/org.omnetpp.common/src/org/omnetpp/common/editor/text/TextDifferenceUtils.java](ui/org.omnetpp.common/src/org/omnetpp/common/editor/text/TextDifferenceUtils.java)
- [ui/org.omnetpp.common/src/org/omnetpp/common/image/ImageSelectionDialog.java](ui/org.omnetpp.common/src/org/omnetpp/common/image/ImageSelectionDialog.java)
- [ui/org.omnetpp.common/src/org/omnetpp/common/image/ImageUtils.java](ui/org.omnetpp.common/src/org/omnetpp/common/image/ImageUtils.java)
- [ui/org.omnetpp.common/src/org/omnetpp/common/util/ProcessUtils.java](ui/org.omnetpp.common/src/org/omnetpp/common/util/ProcessUtils.java)
- [ui/org.omnetpp.common/src/org/omnetpp/common/util/ResourceUtils.java](ui/org.omnetpp.common/src/org/omnetpp/common/util/ResourceUtils.java)
- [ui/org.omnetpp.common/src/org/omnetpp/common/util/UIUtils.java](ui/org.omnetpp.common/src/org/omnetpp/common/util/UIUtils.java)
- [ui/org.omnetpp.common/src/org/omnetpp/common/wizard/support/ProcessUtils.java](ui/org.omnetpp.common/src/org/omnetpp/common/wizard/support/ProcessUtils.java)
- [ui/org.omnetpp.common/src/org/omnetpp/eventlog/FilteredMessageDependency.java](ui/org.omnetpp.common/src/org/omnetpp/eventlog/FilteredMessageDependency.java)
- [ui/org.omnetpp.figures/src/org/omnetpp/figures/routers/CompoundModuleConnectionRouter.java](ui/org.omnetpp.figures/src/org/omnetpp/figures/routers/CompoundModuleConnectionRouter.java)
- [ui/org.omnetpp.figures/src/org/omnetpp/figures/routers/ConnectionRoutingConstraint.java](ui/org.omnetpp.figures/src/org/omnetpp/figures/routers/ConnectionRoutingConstraint.java)
- [ui/org.omnetpp.inifile.core/src/org/omnetpp/inifile/core/model/ParamResolutionStatus.java](ui/org.omnetpp.inifile.core/src/org/omnetpp/inifile/core/model/ParamResolutionStatus.java)
- [ui/org.omnetpp.inifile.editor/src/org/omnetpp/inifile/editor/actions/AddInifileKeysDialog.java](ui/org.omnetpp.inifile.editor/src/org/omnetpp/inifile/editor/actions/AddInifileKeysDialog.java)
- [ui/org.omnetpp.inifile.editor/src/org/omnetpp/inifile/editor/contentassist/InifileConfigKeyContentProposalProvider.java](ui/org.omnetpp.inifile.editor/src/org/omnetpp/inifile/editor/contentassist/InifileConfigKeyContentProposalProvider.java)
- [ui/org.omnetpp.inifile.editor/src/org/omnetpp/inifile/editor/contentassist/InifileModulePathContentProposalProvider.java](ui/org.omnetpp.inifile.editor/src/org/omnetpp/inifile/editor/contentassist/InifileModulePathContentProposalProvider.java)
- [ui/org.omnetpp.inifile.editor/src/org/omnetpp/inifile/editor/contentassist/InifileParamKeyContentProposalProvider.java](ui/org.omnetpp.inifile.editor/src/org/omnetpp/inifile/editor/contentassist/InifileParamKeyContentProposalProvider.java)
- [ui/org.omnetpp.inifile.editor/src/org/omnetpp/inifile/editor/contentassist/PerObjectConfigKeyContentProposalProvider.java](ui/org.omnetpp.inifile.editor/src/org/omnetpp/inifile/editor/contentassist/PerObjectConfigKeyContentProposalProvider.java)
- [ui/org.omnetpp.inifile.editor/src/org/omnetpp/inifile/editor/form/ParametersPage.java](ui/org.omnetpp.inifile.editor/src/org/omnetpp/inifile/editor/form/ParametersPage.java)
- [ui/org.omnetpp.inifile.editor/src/org/omnetpp/inifile/editor/form/SectionDialog.java](ui/org.omnetpp.inifile.editor/src/org/omnetpp/inifile/editor/form/SectionDialog.java)
- [ui/org.omnetpp.inifile.editor/src/org/omnetpp/inifile/editor/form/SectionsPage.java](ui/org.omnetpp.inifile.editor/src/org/omnetpp/inifile/editor/form/SectionsPage.java)
- [ui/org.omnetpp.inifile.editor/src/org/omnetpp/inifile/editor/text/InifileSourceViewerConfiguration.java](ui/org.omnetpp.inifile.editor/src/org/omnetpp/inifile/editor/text/InifileSourceViewerConfiguration.java)
- [ui/org.omnetpp.inifile.editor/src/org/omnetpp/inifile/editor/text/InifileTextEditorHelper.java](ui/org.omnetpp.inifile.editor/src/org/omnetpp/inifile/editor/text/InifileTextEditorHelper.java)
- [ui/org.omnetpp.inifile.editor/src/org/omnetpp/inifile/editor/text/assist/InifileCompletionProcessor.java](ui/org.omnetpp.inifile.editor/src/org/omnetpp/inifile/editor/text/assist/InifileCompletionProcessor.java)
- [ui/org.omnetpp.inifile.editor/src/org/omnetpp/inifile/editor/text/highlight/InifileCodeColorizerScanner.java](ui/org.omnetpp.inifile.editor/src/org/omnetpp/inifile/editor/text/highlight/InifileCodeColorizerScanner.java)
- [ui/org.omnetpp.inifile.editor/src/org/omnetpp/inifile/editor/text/util/InifileHyperlinkDetector.java](ui/org.omnetpp.inifile.editor/src/org/omnetpp/inifile/editor/text/util/InifileHyperlinkDetector.java)
- [ui/org.omnetpp.inifile.editor/src/org/omnetpp/inifile/editor/text/util/InifileTextHover.java](ui/org.omnetpp.inifile.editor/src/org/omnetpp/inifile/editor/text/util/InifileTextHover.java)
- [ui/org.omnetpp.inifile.editor/src/org/omnetpp/inifile/editor/text/util/NedElementDetector.java](ui/org.omnetpp.inifile.editor/src/org/omnetpp/inifile/editor/text/util/NedElementDetector.java)
- [ui/org.omnetpp.inifile.editor/src/org/omnetpp/inifile/editor/views/AbstractModuleView.java](ui/org.omnetpp.inifile.editor/src/org/omnetpp/inifile/editor/views/AbstractModuleView.java)
- [ui/org.omnetpp.inifile.editor/src/org/omnetpp/inifile/editor/views/InifileContentOutlinePage.java](ui/org.omnetpp.inifile.editor/src/org/omnetpp/inifile/editor/views/InifileContentOutlinePage.java)
- [ui/org.omnetpp.inifile.editor/src/org/omnetpp/inifile/editor/views/ModuleHierarchyView.java](ui/org.omnetpp.inifile.editor/src/org/omnetpp/inifile/editor/views/ModuleHierarchyView.java)
- [ui/org.omnetpp.inifile.editor/src/org/omnetpp/inifile/editor/views/ModuleParametersView.java](ui/org.omnetpp.inifile.editor/src/org/omnetpp/inifile/editor/views/ModuleParametersView.java)
- [ui/org.omnetpp.inifile.editor/src/org/omnetpp/inifile/editor/wizards/NewInifileWizard.java](ui/org.omnetpp.inifile.editor/src/org/omnetpp/inifile/editor/wizards/NewInifileWizard.java)
- [ui/org.omnetpp.msg.editor/src/org/omnetpp/msg/editor/wizard/NewMsgFileWizard.java](ui/org.omnetpp.msg.editor/src/org/omnetpp/msg/editor/wizard/NewMsgFileWizard.java)
- [ui/org.omnetpp.ned.core/plugin.xml](ui/org.omnetpp.ned.core/plugin.xml)
- [ui/org.omnetpp.ned.core/src/org/omnetpp/ned/core/IModuleTreeVisitor.java](ui/org.omnetpp.ned.core/src/org/omnetpp/ned/core/IModuleTreeVisitor.java)
- [ui/org.omnetpp.ned.core/src/org/omnetpp/ned/core/INedResources.java](ui/org.omnetpp.ned.core/src/org/omnetpp/ned/core/INedResources.java)
- [ui/org.omnetpp.ned.core/src/org/omnetpp/ned/core/ImmutableNedTypeResolver.java](ui/org.omnetpp.ned.core/src/org/omnetpp/ned/core/ImmutableNedTypeResolver.java)
- [ui/org.omnetpp.ned.core/src/org/omnetpp/ned/core/MsgResources.java](ui/org.omnetpp.ned.core/src/org/omnetpp/ned/core/MsgResources.java)
- [ui/org.omnetpp.ned.core/src/org/omnetpp/ned/core/NedCanvasFigureValidator.java](ui/org.omnetpp.ned.core/src/org/omnetpp/ned/core/NedCanvasFigureValidator.java)
- [ui/org.omnetpp.ned.core/src/org/omnetpp/ned/core/NedMarkerErrorStore.java](ui/org.omnetpp.ned.core/src/org/omnetpp/ned/core/NedMarkerErrorStore.java)
- [ui/org.omnetpp.ned.core/src/org/omnetpp/ned/core/NedResources.java](ui/org.omnetpp.ned.core/src/org/omnetpp/ned/core/NedResources.java)
- [ui/org.omnetpp.ned.core/src/org/omnetpp/ned/core/NedResourcesPlugin.java](ui/org.omnetpp.ned.core/src/org/omnetpp/ned/core/NedResourcesPlugin.java)
- [ui/org.omnetpp.ned.core/src/org/omnetpp/ned/core/NedTreeTraversal.java](ui/org.omnetpp.ned.core/src/org/omnetpp/ned/core/NedTreeTraversal.java)
- [ui/org.omnetpp.ned.core/src/org/omnetpp/ned/core/NedTypeInfo.java](ui/org.omnetpp.ned.core/src/org/omnetpp/ned/core/NedTypeInfo.java)
- [ui/org.omnetpp.ned.core/src/org/omnetpp/ned/core/NedTypeResolver.java](ui/org.omnetpp.ned.core/src/org/omnetpp/ned/core/NedTypeResolver.java)
- [ui/org.omnetpp.ned.core/src/org/omnetpp/ned/core/NedValidationJob.java](ui/org.omnetpp.ned.core/src/org/omnetpp/ned/core/NedValidationJob.java)
- [ui/org.omnetpp.ned.core/src/org/omnetpp/ned/core/NedValidator.java](ui/org.omnetpp.ned.core/src/org/omnetpp/ned/core/NedValidator.java)
- [ui/org.omnetpp.ned.core/src/org/omnetpp/ned/core/ParamUtil.java](ui/org.omnetpp.ned.core/src/org/omnetpp/ned/core/ParamUtil.java)
- [ui/org.omnetpp.ned.core/src/org/omnetpp/ned/core/refactoring/RefactoringTools.java](ui/org.omnetpp.ned.core/src/org/omnetpp/ned/core/refactoring/RefactoringTools.java)
- [ui/org.omnetpp.ned.core/src/org/omnetpp/ned/core/ui/misc/NedHyperlink.java](ui/org.omnetpp.ned.core/src/org/omnetpp/ned/core/ui/misc/NedHyperlink.java)
- [ui/org.omnetpp.ned.editor/src/org/omnetpp/ned/editor/NedEditor.java](ui/org.omnetpp.ned.editor/src/org/omnetpp/ned/editor/NedEditor.java)
- [ui/org.omnetpp.ned.editor/src/org/omnetpp/ned/editor/graph/GraphicalNedEditor.java](ui/org.omnetpp.ned.editor/src/org/omnetpp/ned/editor/graph/GraphicalNedEditor.java)
- [ui/org.omnetpp.ned.editor/src/org/omnetpp/ned/editor/graph/actions/ChooseIconAction.java](ui/org.omnetpp.ned.editor/src/org/omnetpp/ned/editor/graph/actions/ChooseIconAction.java)
- [ui/org.omnetpp.ned.editor/src/org/omnetpp/ned/editor/graph/actions/GNedContextMenuProvider.java](ui/org.omnetpp.ned.editor/src/org/omnetpp/ned/editor/graph/actions/GNedContextMenuProvider.java)
- [ui/org.omnetpp.ned.editor/src/org/omnetpp/ned/editor/graph/actions/GoToDefinitionAction.java](ui/org.omnetpp.ned.editor/src/org/omnetpp/ned/editor/graph/actions/GoToDefinitionAction.java)
- [ui/org.omnetpp.ned.editor/src/org/omnetpp/ned/editor/graph/actions/NedDirectEditAction.java](ui/org.omnetpp.ned.editor/src/org/omnetpp/ned/editor/graph/actions/NedDirectEditAction.java)
- [ui/org.omnetpp.ned.editor/src/org/omnetpp/ned/editor/graph/actions/NedSelectAllAction.java](ui/org.omnetpp.ned.editor/src/org/omnetpp/ned/editor/graph/actions/NedSelectAllAction.java)
- [ui/org.omnetpp.ned.editor/src/org/omnetpp/ned/editor/graph/actions/PropertiesAction.java](ui/org.omnetpp.ned.editor/src/org/omnetpp/ned/editor/graph/actions/PropertiesAction.java)
- [ui/org.omnetpp.ned.editor/src/org/omnetpp/ned/editor/graph/actions/ToggleConnectionBundlingAction.java](ui/org.omnetpp.ned.editor/src/org/omnetpp/ned/editor/graph/actions/ToggleConnectionBundlingAction.java)
- [ui/org.omnetpp.ned.editor/src/org/omnetpp/ned/editor/graph/commands/CloneCommand.java](ui/org.omnetpp.ned.editor/src/org/omnetpp/ned/editor/graph/commands/CloneCommand.java)
- [ui/org.omnetpp.ned.editor/src/org/omnetpp/ned/editor/graph/commands/CloneSubmoduleCommand.java](ui/org.omnetpp.ned.editor/src/org/omnetpp/ned/editor/graph/commands/CloneSubmoduleCommand.java)
- [ui/org.omnetpp.ned.editor/src/org/omnetpp/ned/editor/graph/commands/CreateConnectionCommand.java](ui/org.omnetpp.ned.editor/src/org/omnetpp/ned/editor/graph/commands/CreateConnectionCommand.java)
- [ui/org.omnetpp.ned.editor/src/org/omnetpp/ned/editor/graph/commands/CreateNedTypeElementCommand.java](ui/org.omnetpp.ned.editor/src/org/omnetpp/ned/editor/graph/commands/CreateNedTypeElementCommand.java)
- [ui/org.omnetpp.ned.editor/src/org/omnetpp/ned/editor/graph/commands/CreateSubmoduleCommand.java](ui/org.omnetpp.ned.editor/src/org/omnetpp/ned/editor/graph/commands/CreateSubmoduleCommand.java)
- [ui/org.omnetpp.ned.editor/src/org/omnetpp/ned/editor/graph/commands/ResizeCanvasFigureCommand.java](ui/org.omnetpp.ned.editor/src/org/omnetpp/ned/editor/graph/commands/ResizeCanvasFigureCommand.java)
- [ui/org.omnetpp.ned.editor/src/org/omnetpp/ned/editor/graph/commands/SetDocumentationCommand.java](ui/org.omnetpp.ned.editor/src/org/omnetpp/ned/editor/graph/commands/SetDocumentationCommand.java)
- [ui/org.omnetpp.ned.editor/src/org/omnetpp/ned/editor/graph/commands/SetInheritanceCommand.java](ui/org.omnetpp.ned.editor/src/org/omnetpp/ned/editor/graph/commands/SetInheritanceCommand.java)
- [ui/org.omnetpp.ned.editor/src/org/omnetpp/ned/editor/graph/commands/SetTypeOrLikeTypeCommand.java](ui/org.omnetpp.ned.editor/src/org/omnetpp/ned/editor/graph/commands/SetTypeOrLikeTypeCommand.java)
- [ui/org.omnetpp.ned.editor/src/org/omnetpp/ned/editor/graph/misc/ConnectionChooser.java](ui/org.omnetpp.ned.editor/src/org/omnetpp/ned/editor/graph/misc/ConnectionChooser.java)
- [ui/org.omnetpp.ned.editor/src/org/omnetpp/ned/editor/graph/misc/ModelFactory.java](ui/org.omnetpp.ned.editor/src/org/omnetpp/ned/editor/graph/misc/ModelFactory.java)
- [ui/org.omnetpp.ned.editor/src/org/omnetpp/ned/editor/graph/parts/CompoundModuleEditPart.java](ui/org.omnetpp.ned.editor/src/org/omnetpp/ned/editor/graph/parts/CompoundModuleEditPart.java)
- [ui/org.omnetpp.ned.editor/src/org/omnetpp/ned/editor/graph/parts/NedConnectionEditPart.java](ui/org.omnetpp.ned.editor/src/org/omnetpp/ned/editor/graph/parts/NedConnectionEditPart.java)
- [ui/org.omnetpp.ned.editor/src/org/omnetpp/ned/editor/graph/parts/TypesEditPart.java](ui/org.omnetpp.ned.editor/src/org/omnetpp/ned/editor/graph/parts/TypesEditPart.java)
- [ui/org.omnetpp.ned.editor/src/org/omnetpp/ned/editor/graph/parts/canvas/AbstractCanvasFigureEditPart.java](ui/org.omnetpp.ned.editor/src/org/omnetpp/ned/editor/graph/parts/canvas/AbstractCanvasFigureEditPart.java)
- [ui/org.omnetpp.ned.editor/src/org/omnetpp/ned/editor/graph/parts/canvas/AbstractCanvasImageEditPart.java](ui/org.omnetpp.ned.editor/src/org/omnetpp/ned/editor/graph/parts/canvas/AbstractCanvasImageEditPart.java)
- [ui/org.omnetpp.ned.editor/src/org/omnetpp/ned/editor/graph/parts/canvas/ArcEditPart.java](ui/org.omnetpp.ned.editor/src/org/omnetpp/ned/editor/graph/parts/canvas/ArcEditPart.java)
- [ui/org.omnetpp.ned.editor/src/org/omnetpp/ned/editor/graph/parts/canvas/IconEditPart.java](ui/org.omnetpp.ned.editor/src/org/omnetpp/ned/editor/graph/parts/canvas/IconEditPart.java)
- [ui/org.omnetpp.ned.editor/src/org/omnetpp/ned/editor/graph/parts/canvas/OvalEditPart.java](ui/org.omnetpp.ned.editor/src/org/omnetpp/ned/editor/graph/parts/canvas/OvalEditPart.java)
- [ui/org.omnetpp.ned.editor/src/org/omnetpp/ned/editor/graph/parts/canvas/PiesliceEditPart.java](ui/org.omnetpp.ned.editor/src/org/omnetpp/ned/editor/graph/parts/canvas/PiesliceEditPart.java)
- [ui/org.omnetpp.ned.editor/src/org/omnetpp/ned/editor/graph/parts/canvas/PlaceholderEditPart.java](ui/org.omnetpp.ned.editor/src/org/omnetpp/ned/editor/graph/parts/canvas/PlaceholderEditPart.java)
- [ui/org.omnetpp.ned.editor/src/org/omnetpp/ned/editor/graph/parts/canvas/RectangleEditPart.java](ui/org.omnetpp.ned.editor/src/org/omnetpp/ned/editor/graph/parts/canvas/RectangleEditPart.java)
- [ui/org.omnetpp.ned.editor/src/org/omnetpp/ned/editor/graph/parts/canvas/RingEditPart.java](ui/org.omnetpp.ned.editor/src/org/omnetpp/ned/editor/graph/parts/canvas/RingEditPart.java)
- [ui/org.omnetpp.ned.editor/src/org/omnetpp/ned/editor/graph/parts/outline/NedTreeEditPart.java](ui/org.omnetpp.ned.editor/src/org/omnetpp/ned/editor/graph/parts/outline/NedTreeEditPart.java)
- [ui/org.omnetpp.ned.editor/src/org/omnetpp/ned/editor/graph/parts/policies/CompoundModuleLayoutEditPolicy.java](ui/org.omnetpp.ned.editor/src/org/omnetpp/ned/editor/graph/parts/policies/CompoundModuleLayoutEditPolicy.java)
- [ui/org.omnetpp.ned.editor/src/org/omnetpp/ned/editor/graph/parts/policies/NedTypeContainerLayoutEditPolicy.java](ui/org.omnetpp.ned.editor/src/org/omnetpp/ned/editor/graph/parts/policies/NedTypeContainerLayoutEditPolicy.java)
- [ui/org.omnetpp.ned.editor/src/org/omnetpp/ned/editor/graph/properties/ChannelPropertySource.java](ui/org.omnetpp.ned.editor/src/org/omnetpp/ned/editor/graph/properties/ChannelPropertySource.java)
- [ui/org.omnetpp.ned.editor/src/org/omnetpp/ned/editor/graph/properties/CompoundModulePropertySource.java](ui/org.omnetpp.ned.editor/src/org/omnetpp/ned/editor/graph/properties/CompoundModulePropertySource.java)
- [ui/org.omnetpp.ned.editor/src/org/omnetpp/ned/editor/graph/properties/ConnectionPropertySource.java](ui/org.omnetpp.ned.editor/src/org/omnetpp/ned/editor/graph/properties/ConnectionPropertySource.java)
- [ui/org.omnetpp.ned.editor/src/org/omnetpp/ned/editor/graph/properties/SimpleModulePropertySource.java](ui/org.omnetpp.ned.editor/src/org/omnetpp/ned/editor/graph/properties/SimpleModulePropertySource.java)
- [ui/org.omnetpp.ned.editor/src/org/omnetpp/ned/editor/graph/properties/SubmodulePropertySource.java](ui/org.omnetpp.ned.editor/src/org/omnetpp/ned/editor/graph/properties/SubmodulePropertySource.java)
- [ui/org.omnetpp.ned.editor/src/org/omnetpp/ned/editor/graph/properties/util/ConnectionNameValidator.java](ui/org.omnetpp.ned.editor/src/org/omnetpp/ned/editor/graph/properties/util/ConnectionNameValidator.java)
- [ui/org.omnetpp.ned.editor/src/org/omnetpp/ned/editor/graph/properties/util/ExtendsPropertySource.java](ui/org.omnetpp.ned.editor/src/org/omnetpp/ned/editor/graph/properties/util/ExtendsPropertySource.java)
- [ui/org.omnetpp.ned.editor/src/org/omnetpp/ned/editor/graph/properties/util/NedNameValidator.java](ui/org.omnetpp.ned.editor/src/org/omnetpp/ned/editor/graph/properties/util/NedNameValidator.java)
- [ui/org.omnetpp.ned.editor/src/org/omnetpp/ned/editor/graph/properties/util/SubmoduleListPropertySource.java](ui/org.omnetpp.ned.editor/src/org/omnetpp/ned/editor/graph/properties/util/SubmoduleListPropertySource.java)
- [ui/org.omnetpp.ned.editor/src/org/omnetpp/ned/editor/graph/properties/util/SubmoduleNameValidator.java](ui/org.omnetpp.ned.editor/src/org/omnetpp/ned/editor/graph/properties/util/SubmoduleNameValidator.java)
- [ui/org.omnetpp.ned.editor/src/org/omnetpp/ned/editor/graph/properties/util/TypeNameValidator.java](ui/org.omnetpp.ned.editor/src/org/omnetpp/ned/editor/graph/properties/util/TypeNameValidator.java)
- [ui/org.omnetpp.ned.editor/src/org/omnetpp/ned/editor/graph/properties/util/TypePropertySource.java](ui/org.omnetpp.ned.editor/src/org/omnetpp/ned/editor/graph/properties/util/TypePropertySource.java)
- [ui/org.omnetpp.ned.editor/src/org/omnetpp/ned/editor/text/NedSelectionProvider.java](ui/org.omnetpp.ned.editor/src/org/omnetpp/ned/editor/text/NedSelectionProvider.java)
- [ui/org.omnetpp.ned.editor/src/org/omnetpp/ned/editor/text/assist/AbstractNedCompletionProcessor.java](ui/org.omnetpp.ned.editor/src/org/omnetpp/ned/editor/text/assist/AbstractNedCompletionProcessor.java)
- [ui/org.omnetpp.ned.editor/src/org/omnetpp/ned/editor/text/util/NedTextHover.java](ui/org.omnetpp.ned.editor/src/org/omnetpp/ned/editor/text/util/NedTextHover.java)
- [ui/org.omnetpp.ned.editor/src/org/omnetpp/ned/editor/wizards/AbstractNedFileWizard.java](ui/org.omnetpp.ned.editor/src/org/omnetpp/ned/editor/wizards/AbstractNedFileWizard.java)
- [ui/org.omnetpp.ned.editor/src/org/omnetpp/ned/editor/wizards/NewSimulationWizard.java](ui/org.omnetpp.ned.editor/src/org/omnetpp/ned/editor/wizards/NewSimulationWizard.java)
- [ui/org.omnetpp.ned.editor/src/org/omnetpp/ned/editor/wizards/support/NedUtils.java](ui/org.omnetpp.ned.editor/src/org/omnetpp/ned/editor/wizards/support/NedUtils.java)
- [ui/org.omnetpp.ned.model/etc/all-in-one.dtd](ui/org.omnetpp.ned.model/etc/all-in-one.dtd)
- [ui/org.omnetpp.ned.model/etc/dtdclassgen.pl](ui/org.omnetpp.ned.model/etc/dtdclassgen.pl)
- [ui/org.omnetpp.ned.model/src/org/omnetpp/ned/model/AbstractNedErrorStore.java](ui/org.omnetpp.ned.model/src/org/omnetpp/ned/model/AbstractNedErrorStore.java)
- [ui/org.omnetpp.ned.model/src/org/omnetpp/ned/model/INedElement.java](ui/org.omnetpp.ned.model/src/org/omnetpp/ned/model/INedElement.java)
- [ui/org.omnetpp.ned.model/src/org/omnetpp/ned/model/INedErrorStore.java](ui/org.omnetpp.ned.model/src/org/omnetpp/ned/model/INedErrorStore.java)
- [ui/org.omnetpp.ned.model/src/org/omnetpp/ned/model/NedElement.java](ui/org.omnetpp.ned.model/src/org/omnetpp/ned/model/NedElement.java)
- [ui/org.omnetpp.ned.model/src/org/omnetpp/ned/model/NedElementConstants.java](ui/org.omnetpp.ned.model/src/org/omnetpp/ned/model/NedElementConstants.java)
- [ui/org.omnetpp.ned.model/src/org/omnetpp/ned/model/NedTreeDifferenceUtils.java](ui/org.omnetpp.ned.model/src/org/omnetpp/ned/model/NedTreeDifferenceUtils.java)
- [ui/org.omnetpp.ned.model/src/org/omnetpp/ned/model/NedTreeUtil.java](ui/org.omnetpp.ned.model/src/org/omnetpp/ned/model/NedTreeUtil.java)
- [ui/org.omnetpp.ned.model/src/org/omnetpp/ned/model/ex/ClassElementEx.java](ui/org.omnetpp.ned.model/src/org/omnetpp/ned/model/ex/ClassElementEx.java)
- [ui/org.omnetpp.ned.model/src/org/omnetpp/ned/model/ex/CompoundModuleElementEx.java](ui/org.omnetpp.ned.model/src/org/omnetpp/ned/model/ex/CompoundModuleElementEx.java)
- [ui/org.omnetpp.ned.model/src/org/omnetpp/ned/model/ex/ConnectionElementEx.java](ui/org.omnetpp.ned.model/src/org/omnetpp/ned/model/ex/ConnectionElementEx.java)
- [ui/org.omnetpp.ned.model/src/org/omnetpp/ned/model/ex/EnumElementEx.java](ui/org.omnetpp.ned.model/src/org/omnetpp/ned/model/ex/EnumElementEx.java)
- [ui/org.omnetpp.ned.model/src/org/omnetpp/ned/model/ex/NedElementUtilEx.java](ui/org.omnetpp.ned.model/src/org/omnetpp/ned/model/ex/NedElementUtilEx.java)
- [ui/org.omnetpp.ned.model/src/org/omnetpp/ned/model/ex/NedFileElementEx.java](ui/org.omnetpp.ned.model/src/org/omnetpp/ned/model/ex/NedFileElementEx.java)
- [ui/org.omnetpp.ned.model/src/org/omnetpp/ned/model/ex/SubmoduleElementEx.java](ui/org.omnetpp.ned.model/src/org/omnetpp/ned/model/ex/SubmoduleElementEx.java)
- [ui/org.omnetpp.ned.model/src/org/omnetpp/ned/model/interfaces/IConnectableElement.java](ui/org.omnetpp.ned.model/src/org/omnetpp/ned/model/interfaces/IConnectableElement.java)
- [ui/org.omnetpp.ned.model/src/org/omnetpp/ned/model/interfaces/INedTypeInfo.java](ui/org.omnetpp.ned.model/src/org/omnetpp/ned/model/interfaces/INedTypeInfo.java)
- [ui/org.omnetpp.ned.model/src/org/omnetpp/ned/model/interfaces/INedTypeResolver.java](ui/org.omnetpp.ned.model/src/org/omnetpp/ned/model/interfaces/INedTypeResolver.java)
- [ui/org.omnetpp.ned.model/src/org/omnetpp/ned/model/interfaces/ISubmoduleOrConnection.java](ui/org.omnetpp.ned.model/src/org/omnetpp/ned/model/interfaces/ISubmoduleOrConnection.java)
- [ui/org.omnetpp.ned.model/src/org/omnetpp/ned/model/ui/NedModelLabelProvider.java](ui/org.omnetpp.ned.model/src/org/omnetpp/ned/model/ui/NedModelLabelProvider.java)
- [ui/org.omnetpp.ned.refactoring/.classpath](ui/org.omnetpp.ned.refactoring/.classpath)
- [ui/org.omnetpp.ned.refactoring/META-INF/MANIFEST.MF](ui/org.omnetpp.ned.refactoring/META-INF/MANIFEST.MF)
- [ui/org.omnetpp.ned.refactoring/build.properties](ui/org.omnetpp.ned.refactoring/build.properties)
- [ui/org.omnetpp.ned.refactoring/plugin.xml](ui/org.omnetpp.ned.refactoring/plugin.xml)
- [ui/org.omnetpp.ned.refactoring/src/org/omnetpp/ned/refactoring/AbstractNedMemberRenameRefactoring.java](ui/org.omnetpp.ned.refactoring/src/org/omnetpp/ned/refactoring/AbstractNedMemberRenameRefactoring.java)
- [ui/org.omnetpp.neddoc/plugin.xml](ui/org.omnetpp.neddoc/plugin.xml)
- [ui/org.omnetpp.neddoc/src/org/omnetpp/neddoc/DocumentationGenerator.java](ui/org.omnetpp.neddoc/src/org/omnetpp/neddoc/DocumentationGenerator.java)
- [ui/org.omnetpp.neddoc/src/org/omnetpp/neddoc/GenerateNeddocHandler.java](ui/org.omnetpp.neddoc/src/org/omnetpp/neddoc/GenerateNeddocHandler.java)
- [ui/org.omnetpp.neddoc/src/org/omnetpp/neddoc/GeneratorConfiguration.java](ui/org.omnetpp.neddoc/src/org/omnetpp/neddoc/GeneratorConfiguration.java)
- [ui/org.omnetpp.neddoc/src/org/omnetpp/neddoc/GeneratorConfigurationDialog.java](ui/org.omnetpp.neddoc/src/org/omnetpp/neddoc/GeneratorConfigurationDialog.java)
- [ui/org.omnetpp.neddoc/src/org/omnetpp/neddoc/NeddocApplication.java](ui/org.omnetpp.neddoc/src/org/omnetpp/neddoc/NeddocApplication.java)
- [ui/org.omnetpp.neddoc/src/org/omnetpp/neddoc/NeddocExtensions.java](ui/org.omnetpp.neddoc/src/org/omnetpp/neddoc/NeddocExtensions.java)
- [ui/org.omnetpp.neddoc/src/org/omnetpp/neddoc/properties/DocumentationGeneratorPropertyPage.java](ui/org.omnetpp.neddoc/src/org/omnetpp/neddoc/properties/DocumentationGeneratorPropertyPage.java)
- [ui/org.omnetpp.scave/src/org/omnetpp/scave/actions/SaveImageAction.java](ui/org.omnetpp.scave/src/org/omnetpp/scave/actions/SaveImageAction.java)

</details>



The OMNeT++ IDE provides a rich set of editors for defining simulation topologies (NED) and message structures (MSG). These editors are built on the Eclipse platform and utilize the Graphical Editing Framework (GEF) for visual design and the Eclipse Text framework for syntax-aware code editing.

## NED Resources and Type Management

The foundation of the IDE's NED support is `NedResources`, which manages all NED files within the workspace. It provides type resolution, consistency checking, and synchronization between the underlying text and the internal model.

### Key Components
*   **NedResources**: A singleton class that parses all NED files in the workspace and makes them available for other plugins [ui/org.omnetpp.ned.core/src/org/omnetpp/ned/core/NedResources.java:61-71](). It extends `NedTypeResolver` to handle the complexity of NED inheritance and name scoping [ui/org.omnetpp.ned.core/src/org/omnetpp/ned/core/NedResources.java:69]().
*   **NedTypeResolver**: Implements the logic for looking up NED types (modules, channels, interfaces) across projects and their dependencies [ui/org.omnetpp.ned.core/src/org/omnetpp/ned/core/NedTypeResolver.java:47](). It manages `ProjectData` which includes source folders, referenced projects, and tables for duplicate/reserved names [ui/org.omnetpp.ned.core/src/org/omnetpp/ned/core/NedTypeResolver.java:62-83]().
*   **NedTypeInfo**: Stores local and inherited members for a NED type, including parameters, gates, submodules, and inner types [ui/org.omnetpp.ned.core/src/org/omnetpp/ned/core/NedTypeInfo.java:55-100](). It uses a `needsRefreshInherited` flag to lazily recompute inherited members when the hierarchy changes [ui/org.omnetpp.ned.core/src/org/omnetpp/ned/core/NedTypeInfo.java:86-126]().
*   **Locking Mechanism**: `NedResources` uses a `ReentrantLock` to ensure thread-safe access from background validation jobs and UI threads [ui/org.omnetpp.ned.core/src/org/omnetpp/ned/core/NedResources.java:147-149]().
*   **NedValidator**: Performs consistency checks on NED files, validating package declarations, inheritance cycles, and member uniqueness [ui/org.omnetpp.ned.core/src/org/omnetpp/ned/core/NedValidator.java:85-115]().

### Data Flow: Text to Model
When a NED file is modified in the text editor, the changes are synchronized back to the `NedResources` cache:
1.  `setNedFileText()` is called with the new content [ui/org.omnetpp.ned.core/src/org/omnetpp/ned/core/NedResources.java:159]().
2.  The text is parsed into a temporary `targetTree` using `NedTreeUtil.parseNedText()` [ui/org.omnetpp.ned.core/src/org/omnetpp/ned/core/NedResources.java:167]().
3.  `NedTreeDifferenceUtils.applyTreeDifferences()` incrementally updates the existing model tree to match the new one, preserving object identities where possible to minimize UI flicker and notification overhead [ui/org.omnetpp.ned.core/src/org/omnetpp/ned/core/NedResources.java:173]().

### NED Type Management Architecture
Title: "NED Resource and Type Resolution Architecture"
```mermaid
graph TD
    subgraph "Workspace"
        IFile["IFile (.ned)"]
    end

    subgraph "NedCore Subsystem"
        NR["NedResources (Singleton)"]
        NTR["NedTypeResolver"]
        PD["ProjectData"]
        NTI["NedTypeInfo"]
        NFE["NedFileElementEx"]
        NV["NedValidator"]
    end

    IFile -->|Watched by| NR
    NR --|> NTR
    NTR -->|Caches| PD
    NTR -->|Maps| NFE
    PD -->|Contains| NTI
    NTI -->|Wraps| INedElement["INedElement (Model)"]
    NR -->|Triggers| NV
```
Sources: [ui/org.omnetpp.ned.core/src/org/omnetpp/ned/core/NedResources.java:69-120](), [ui/org.omnetpp.ned.core/src/org/omnetpp/ned/core/NedTypeResolver.java:47-92](), [ui/org.omnetpp.ned.core/src/org/omnetpp/ned/core/NedTypeInfo.java:112-127](), [ui/org.omnetpp.ned.core/src/org/omnetpp/ned/core/NedValidator.java:131-145]()

## Graphical NED Editor

The `GraphicalNedEditor` provides a drag-and-drop environment for building compound modules. It uses GEF to map NED model elements to graphical figures.

### Implementation Details
*   **GraphicalNedEditor**: The main editor class extending `GraphicalEditorWithFlyoutPalette` [ui/org.omnetpp.ned.editor/src/org/omnetpp/ned/editor/graph/GraphicalNedEditor.java:68](). It handles selection synchronization between text and graph views via `NedSelectionSynchronizer` [ui/org.omnetpp.ned.editor/src/org/omnetpp/ned/editor/graph/GraphicalNedEditor.java:140]().
*   **EditParts**: Act as the controller in the MVC pattern.
    *   `CompoundModuleEditPart`: Manages the visualization of compound modules and their submodule/connection children [ui/org.omnetpp.ned.editor/src/org/omnetpp/ned/editor/graph/parts/CompoundModuleEditPart.java:59](). It installs `CompoundModuleLayoutEditPolicy` for layout management [ui/org.omnetpp.ned.editor/src/org/omnetpp/ned/editor/graph/parts/CompoundModuleEditPart.java:81]().
    *   `SubmoduleEditPart`: Handles submodule lifecycle and visual properties.
*   **EditPolicies**:
    *   `CompoundModuleLayoutEditPolicy`: Handles cloning, creation, and resizing of submodules via commands like `CreateSubmoduleCommand` and `CloneSubmoduleCommand` [ui/org.omnetpp.ned.editor/src/org/omnetpp/ned/editor/graph/parts/policies/CompoundModuleLayoutEditPolicy.java:64-150]().
*   **Figures**: The visual representation in Draw2D.
    *   `CompoundModuleTypeFigure`: A specialized figure representing a compound module, used within the editor [ui/org.omnetpp.ned.editor/src/org/omnetpp/ned/editor/graph/figures/CompoundModuleTypeFigure.java:39]().

### Display Strings and Layout
Graphical attributes are stored in NED `@display` properties.
*   **Scale and Zoom**: `CompoundModuleEditPart` manages scaling and zoom factors for submodules and icons [ui/org.omnetpp.ned.editor/src/org/omnetpp/ned/editor/graph/parts/CompoundModuleEditPart.java:61-67]().
*   **Connection Bundling**: Supports toggling connection bundling to reduce visual clutter in complex topologies [ui/org.omnetpp.ned.editor/src/org/omnetpp/ned/editor/graph/parts/CompoundModuleEditPart.java:63-67]().
*   **NedElementUtilEx**: Provides static utilities to manipulate display string literals in the model tree, such as `getDisplayStringLiteral()` and `setDisplayStringLiteral()` [ui/org.omnetpp.ned.model/src/org/omnetpp/ned/model/ex/NedElementUtilEx.java:69-147]().

Sources: [ui/org.omnetpp.ned.editor/src/org/omnetpp/ned/editor/graph/GraphicalNedEditor.java:68-145](), [ui/org.omnetpp.ned.editor/src/org/omnetpp/ned/editor/graph/parts/CompoundModuleEditPart.java:59-131](), [ui/org.omnetpp.ned.editor/src/org/omnetpp/ned/editor/graph/parts/policies/CompoundModuleLayoutEditPolicy.java:64-150](), [ui/org.omnetpp.ned.model/src/org/omnetpp/ned/model/ex/NedElementUtilEx.java:52-147]()

## Text NED Editor and Content Assist

The text editor provides a standard coding experience with OMNeT++ specific enhancements.

### Syntax Highlighting
Syntax highlighting is implemented using scanners and detectors defined in `SyntaxHighlightHelper`.
*   **Tokens**: Defines standard tokens for keywords, types, functions, and documentation tags [ui/org.omnetpp.common/src/org/omnetpp/common/editor/text/SyntaxHighlightHelper.java:44-57]().
*   **Detectors**: Specialized detectors for NED-specific syntax like qualified names (`NedDottedWordDetector`) and special keywords like arrows (`NedSpecialWordDetector`) [ui/org.omnetpp.common/src/org/omnetpp/common/editor/text/SyntaxHighlightHelper.java:81-115]().

### Content Assist
The text editor handles code completion by analyzing the document and providing proposals.
*   **Keyword Proposals**: Based on current section (e.g., `simple`, `module`, `extends`).
*   **Type Proposals**: Suggests available module or channel types by querying `NedResources`.

### Code Editor Logic Space
Title: "Text Editor Content Assist Data Flow"
```mermaid
graph LR
    subgraph "UI_Space"
        TV["ITextViewer"]
        CP["NedCompletionProcessor"]
    end

    subgraph "Logic_Space"
        NR["NedResources"]
        SHH["SyntaxHighlightHelper"]
    end

    TV -->|Trigger_Assist| CP
    CP -->|lookup_types| NR
    CP -->|use_detectors| SHH
    NR -->|Return_Type_Info| CP
    CP -->|ICompletionProposal| TV
```
Sources: [ui/org.omnetpp.common/src/org/omnetpp/common/editor/text/SyntaxHighlightHelper.java:81-146](), [ui/org.omnetpp.ned.core/src/org/omnetpp/ned/core/NedResources.java:141-145]()

## MSG Editor

The MSG editor provides text-based capabilities for `.msg` files, which define the data structures for simulation messages and packets.

*   **Syntax Highlighting**: Managed by `MsgCodeColorizerScanner`, `MsgDocColorizerScanner`, and `MsgPrivateDocColorizerScanner` [ui/org.omnetpp.neddoc/src/org/omnetpp/neddoc/DocumentationGenerator.java:81-83]().
*   **Partitioning**: Uses `MsgSyntaxHighlightPartitionScanner` to distinguish between code, documentation, and private comments [ui/org.omnetpp.neddoc/src/org/omnetpp/neddoc/DocumentationGenerator.java:84]().

## NED Documentation Generator

The `DocumentationGenerator` (invoked via the IDE or `opp_neddoc`) creates HTML documentation from NED and MSG files.

### Generation Process
1.  **Model Traversal**: It iterates through all types defined in the project's NED and MSG files [ui/org.omnetpp.neddoc/src/org/omnetpp/neddoc/DocumentationGenerator.java:135-152]().
2.  **Diagram Export**: Uses `SVGDiagramExporter` and `NedFigureProvider` to generate SVG-based usage and inheritance diagrams [ui/org.omnetpp.neddoc/src/org/omnetpp/neddoc/DocumentationGenerator.java:88-90]().
3.  **Comment Processing**: Extracts and formats NED/MSG comments using `NedCommentFormatter`, supporting Doxygen-style tags [ui/org.omnetpp.neddoc/src/org/omnetpp/neddoc/DocumentationGenerator.java:68-69]().
4.  **Output**: Produces HTML pages for each file and type, along with index pages for simple modules, compound modules, and channels [ui/org.omnetpp.neddoc/src/org/omnetpp/neddoc/DocumentationGenerator.java:145-151]().

### Configuration
Users can configure the generation process via the `GeneratorConfigurationDialog`. Options include:
*   Inclusion of inheritance and usage diagrams [ui/org.omnetpp.neddoc/src/org/omnetpp/neddoc/GeneratorConfigurationDialog.java:71-74]().
*   Generation of source code listings and MSG definitions [ui/org.omnetpp.neddoc/src/org/omnetpp/neddoc/GeneratorConfigurationDialog.java:75-77]().
*   Doxygen integration and output directory selection [ui/org.omnetpp.neddoc/src/org/omnetpp/neddoc/GeneratorConfigurationDialog.java:80-90]().

Sources: [ui/org.omnetpp.neddoc/src/org/omnetpp/neddoc/DocumentationGenerator.java:134-153](), [ui/org.omnetpp.neddoc/src/org/omnetpp/neddoc/GeneratorConfigurationDialog.java:60-110]()

---

# Page: Result Analysis and Visualization

# Result Analysis and Visualization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [doc/src/manual/appendix-chart-api.tex](doc/src/manual/appendix-chart-api.tex)
- [doc/src/manual/tools/extract_chart_api.py](doc/src/manual/tools/extract_chart_api.py)
- [python/omnetpp/scave/_version.py](python/omnetpp/scave/_version.py)
- [python/omnetpp/scave/analysis.py](python/omnetpp/scave/analysis.py)
- [python/omnetpp/scave/chart.py](python/omnetpp/scave/chart.py)
- [python/omnetpp/scave/charttemplate.py](python/omnetpp/scave/charttemplate.py)
- [python/omnetpp/scave/ideplot.py](python/omnetpp/scave/ideplot.py)
- [python/omnetpp/scave/impl/chart_charttool.py](python/omnetpp/scave/impl/chart_charttool.py)
- [python/omnetpp/scave/impl/ideplot_matplotlib.py](python/omnetpp/scave/impl/ideplot_matplotlib.py)
- [python/omnetpp/scave/plot.py](python/omnetpp/scave/plot.py)
- [python/omnetpp/scave/results.py](python/omnetpp/scave/results.py)
- [python/omnetpp/scave/utils.py](python/omnetpp/scave/utils.py)
- [python/omnetpp/scave/vectorops.py](python/omnetpp/scave/vectorops.py)
- [python/requirements.txt](python/requirements.txt)
- [src/scave/omnetppresultfileloader.cc](src/scave/omnetppresultfileloader.cc)
- [src/scave/omnetppresultfileloader.h](src/scave/omnetppresultfileloader.h)
- [src/scave/opp_scavetool.cc](src/scave/opp_scavetool.cc)
- [src/scave/resultfilemanager.cc](src/scave/resultfilemanager.cc)
- [src/scave/resultfilemanager.h](src/scave/resultfilemanager.h)
- [src/scave/sqliteresultfileloader.cc](src/scave/sqliteresultfileloader.cc)
- [src/scave/sqliteresultfileloader.h](src/scave/sqliteresultfileloader.h)
- [src/utils/opp_charttool](src/utils/opp_charttool)
- [test/scave/analysis/anf_from_templates.py](test/scave/analysis/anf_from_templates.py)
- [test/scave/analysis/runtest](test/scave/analysis/runtest)
- [test/scave/charttemplates/generate_test.py](test/scave/charttemplates/generate_test.py)
- [test/scave/charttemplates/runtest](test/scave/charttemplates/runtest)
- [test/scave/charttemplates/testlib.py](test/scave/charttemplates/testlib.py)
- [ui/org.omnetpp.scave.pychart/python/omnetpp/scave/impl_ide/chart.py](ui/org.omnetpp.scave.pychart/python/omnetpp/scave/impl_ide/chart.py)
- [ui/org.omnetpp.scave.pychart/python/omnetpp/scave/impl_ide/results.py](ui/org.omnetpp.scave.pychart/python/omnetpp/scave/impl_ide/results.py)
- [ui/org.omnetpp.scave.pychart/src/org/omnetpp/scave/pychart/IChartProvider.java](ui/org.omnetpp.scave.pychart/src/org/omnetpp/scave/pychart/IChartProvider.java)
- [ui/org.omnetpp.scave/src/org/omnetpp/scave/assist/LegendFormatStringContentProposalProvider.java](ui/org.omnetpp.scave/src/org/omnetpp/scave/assist/LegendFormatStringContentProposalProvider.java)
- [ui/org.omnetpp.scave/src/org/omnetpp/scave/editors/ChartProvider.java](ui/org.omnetpp.scave/src/org/omnetpp/scave/editors/ChartProvider.java)

</details>



This page documents the multi-layered system for collecting, storing, querying, and visualizing simulation results in OMNeT++. The system spans result file formats, C++ libraries for file management, Eclipse-based IDE tools, Python APIs for scripting, and command-line utilities for batch processing.

For information about how simulation results are recorded during execution, see [Core Simulation Framework](#2). For details on the Eclipse IDE environment, see [User Interfaces](#4). For development workflows including result analysis, see [Development and API Guide](#7).

## System Overview

The result analysis system processes output files produced by simulations (.vec for time series data, .sca for summary statistics, or SQLite databases) and makes them available for browsing, querying, filtering, and visualization. The architecture consists of several integrated layers:

### Analysis Subsystem Architecture
```mermaid
graph TB
    subgraph "Result Files"
        VEC[".vec files"]
        SCA[".sca files"]
SQLITE[".sqlite files"]
        VCI[".vci Index"]
    end

    subgraph "C++ Scave Library"
        RFM["ResultFileManager"]
        IDLIST["IDList"]
        BINDINGS["scave_bindings"]
    end

    subgraph "Java/IDE Layer [ui/org.omnetpp.scave]"
        SCAVEEDITOR["ScaveEditor"]
        DATATABLE["DataTable"]
        PICKLER["ResultsPickler"]
    end

    subgraph "Python Analysis [python/omnetpp/scave]"
        RESULTSAPI["results.py"]
        UTILS["utils.py"]
        VECTOROPS["vectorops.py"]
        ANALYSIS["analysis.py"]
    end

    subgraph "Batch Tools"
        SCAVETOOL["opp_scavetool"]
        CHARTTOOL["opp_charttool"]
    end

    VEC --> RFM
    SCA --> RFM
    SQLITE --> RFM

    RFM -.->|SWIG| BINDINGS
    BINDINGS --> RESULTSAPI

    SCAVEEDITOR --> DATATABLE
    SCAVEEDITOR --> PICKLER
    PICKLER -.->|Shared Memory| RESULTSAPI

    RESULTSAPI --> UTILS
    RESULTSAPI --> VECTOROPS

    CHARTTOOL --> ANALYSIS
    ANALYSIS --> RESULTSAPI
    SCAVETOOL --> RFM
```

**Sources:**
- [python/omnetpp/scave/utils.py:1-30]()
- [python/omnetpp/scave/analysis.py:1-20]()
- [src/utils/opp_charttool:1-24]()
- [src/scave/resultfilemanager.h:102-126]()

## Result File Management (C++ Backend)

The core result processing functionality is implemented in the C++ Scave library. The `ResultFileManager` [src/scave/resultfilemanager.h:102]() is the central class for loading and managing result files. It maintains a pool of `ResultFile`, `Run`, and `FileRun` objects to represent the simulation metadata and data pointers.

### IDList and Result Identification
The system uses a 64-bit `ID` to uniquely identify result items within a `ResultFileManager`. The `IDList` class [src/scave/idlist.cc:42]() provides efficient container operations (union, intersect, filter) for these IDs. The ID bitmasking allows quick access to the item type (Scalar, Vector, etc.) and its position within the internal data structures [src/scave/resultfilemanager.h:165-181]().

### Result Data Entities
```mermaid
graph TB
    subgraph "ResultFileManager Entities"
        RFM["ResultFileManager"]
        IDL["IDList"]
        RI["ResultItem"]
    end

    subgraph "Specific Results [src/scave/resultitems.h]"
        SR["ScalarResult"]
        VR["VectorResult"]
        HR["HistogramResult"]
        PR["ParameterResult"]
    end

    subgraph "Data Loading [src/scave/]"
        ORFL["OmnetppResultFileLoader"]
        SRFL["SqliteResultFileLoader"]
        VFI["VectorFileIndexer"]
    end

    RFM --> RI
    RI --> SR
    RI --> VR
    RI --> HR
    RI --> PR
    IDL --> RI
    ORFL --> RFM
    SRFL --> RFM
    VFI --> RFM
```

For details, see [Result File Management (C++ Backend)](#6.1).

**Sources:**
- [src/scave/resultfilemanager.cc:76-108]()
- [src/scave/idlist.cc:42-100]()
- [src/scave/resultfilemanager.h:161-186]()

## ScaveEditor: Eclipse-based Analysis IDE

The Eclipse-based Analysis Tool provides interactive result browsing and visual chart management.

### Data Browsing
The `DataTable` class [ui/org.omnetpp.scave/src/org/omnetpp/scave/editors/datatable/DataTable.java:84]() is a high-performance virtual table capable of displaying millions of result items. It supports various `ColumnRole` types such as Module, Name, Value, and statistical fields (Mean, StdDev, etc.) [ui/org.omnetpp.scave/src/org/omnetpp/scave/editors/datatable/DataTable.java:102-130]().

### IDE-Python Integration
To enable Python-based analysis within the IDE, the system uses:
- **ResultsPickler**: Serializes C++ result metadata for consumption by Python [ui/org.omnetpp.ide.nativelibs/resultspickler.h:20]().
- **ShmManager**: Manages shared memory buffers for efficient transfer of large vector data [ui/org.omnetpp.ide.nativelibs/shmmanager.h:25]().

For details, see [ScaveEditor: Eclipse-based Analysis IDE](#6.2).

**Sources:**
- [ui/org.omnetpp.scave/src/org/omnetpp/scave/editors/datatable/DataTable.java:84-150]()
- [ui/org.omnetpp.ide.nativelibs/scave.i:36-37]()

## Python Analysis Tools (opp_charttool)

The system provides a bridge between the simulation results and the Python data science ecosystem (Pandas, Matplotlib, NumPy).

### Python API (omnetpp.scave)
The `omnetpp.scave` package provides several key modules:
- `results.py`: Provides access to simulation results as Pandas DataFrames [python/omnetpp/scave/results.py:1-4](). It supports both stateful (IDE-managed) and stateless (manual `read_result_files`) modes [python/omnetpp/scave/results.py:9-36]().
- `vectorops.py`: Implements transformations for output vectors, such as `aggregate()`, `merge()`, and `mean()` [python/omnetpp/scave/vectorops.py:1-30]().
- `analysis.py`: Handles the `.anf` file XML structure and chart execution lifecycle [python/omnetpp/scave/analysis.py:1-6]().

### Command-line Tool: opp_charttool
`opp_charttool` [src/utils/opp_charttool:1-5]() is a CLI utility to process `.anf` files. It supports:
- `info`: Lists inputs and charts in an analysis file [src/utils/opp_charttool:47]().
- `run`: Executes chart scripts and displays them using Matplotlib [src/utils/opp_charttool:55]().
- `imageexport` / `dataexport`: Batch exports charts to various formats (SVG, PNG, CSV) [src/utils/opp_charttool:58-67]().

For details, see [Python Analysis Tools (opp_charttool)](#6.3).

**Sources:**
- [python/omnetpp/scave/results.py:1-50]()
- [python/omnetpp/scave/vectorops.py:149-160]()
- [src/utils/opp_charttool:26-75]()

## Chart Types and Export Workflow

Charts in OMNeT++ are primarily Python scripts that generate plots.

### Workflow and Visualization
The system supports two plotting paths:
1. **Native Plots**: Rendered using Eclipse/SWT widgets (Line, Bar, Histogram) for high performance.
2. **Matplotlib Plots**: Flexible plotting using the standard Matplotlib library.

The `omnetpp.scave.utils` module provides mandatory lifecycle functions for chart scripts:
- `preconfigure_plot()` / `postconfigure_plot()`: Applies IDE visual settings [python/omnetpp/scave/utils.py:10-12]().
- `export_image_if_needed()` / `export_data_if_needed()`: Hooks for the automated export workflow [python/omnetpp/scave/utils.py:14-16]().

### Analysis Pipeline
| Component | Responsibility |
| :--- | :--- |
| **Filter Expressions** | Selecting data using patterns like `module =~ "**.host*" AND name =~ "pkSent*"` [python/omnetpp/scave/results.py:50-85](). |
| **Raw DataFrame** | Intermediate Pandas format containing `runID`, `type`, `module`, `name`, and data arrays [python/omnetpp/scave/results.py:88-123](). |
| **Vector Operations** | Decorator-based registry (`@vector_operation`) for custom data processing [python/omnetpp/scave/vectorops.py:103-123](). |

For details, see [Chart Types and Export Workflow](#6.4).

**Sources:**
- [python/omnetpp/scave/utils.py:1-17]()
- [python/omnetpp/scave/results.py:50-123]()
- [python/omnetpp/scave/vectorops.py:103-134]()

---

# Page: Result File Management (C++ Backend)

# Result File Management (C++ Backend)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/common/omnetppscalarfilewriter.cc](src/common/omnetppscalarfilewriter.cc)
- [src/common/omnetppscalarfilewriter.h](src/common/omnetppscalarfilewriter.h)
- [src/common/omnetppvectorfilewriter.cc](src/common/omnetppvectorfilewriter.cc)
- [src/common/omnetppvectorfilewriter.h](src/common/omnetppvectorfilewriter.h)
- [src/common/sqliteresultfileschema.cc](src/common/sqliteresultfileschema.cc)
- [src/common/sqlitescalarfilewriter.cc](src/common/sqlitescalarfilewriter.cc)
- [src/common/sqlitescalarfilewriter.h](src/common/sqlitescalarfilewriter.h)
- [src/common/sqlitevectorfilewriter.cc](src/common/sqlitevectorfilewriter.cc)
- [src/common/sqlitevectorfilewriter.h](src/common/sqlitevectorfilewriter.h)
- [src/envir/omnetppoutscalarmgr.cc](src/envir/omnetppoutscalarmgr.cc)
- [src/envir/omnetppoutscalarmgr.h](src/envir/omnetppoutscalarmgr.h)
- [src/envir/omnetppoutvectormgr.cc](src/envir/omnetppoutvectormgr.cc)
- [src/envir/omnetppoutvectormgr.h](src/envir/omnetppoutvectormgr.h)
- [src/envir/resultfileutils.cc](src/envir/resultfileutils.cc)
- [src/envir/resultfileutils.h](src/envir/resultfileutils.h)
- [src/envir/sqliteoutscalarmgr.cc](src/envir/sqliteoutscalarmgr.cc)
- [src/envir/sqliteoutscalarmgr.h](src/envir/sqliteoutscalarmgr.h)
- [src/envir/sqliteoutvectormgr.cc](src/envir/sqliteoutvectormgr.cc)
- [src/envir/sqliteoutvectormgr.h](src/envir/sqliteoutvectormgr.h)
- [src/scave/csvrecexporter.cc](src/scave/csvrecexporter.cc)
- [src/scave/csvrecexporter.h](src/scave/csvrecexporter.h)
- [src/scave/csvspreadexporter.cc](src/scave/csvspreadexporter.cc)
- [src/scave/csvspreadexporter.h](src/scave/csvspreadexporter.h)
- [src/scave/exporter.cc](src/scave/exporter.cc)
- [src/scave/exporter.h](src/scave/exporter.h)
- [src/scave/exportutils.cc](src/scave/exportutils.cc)
- [src/scave/exportutils.h](src/scave/exportutils.h)
- [src/scave/idlist.cc](src/scave/idlist.cc)
- [src/scave/idlist.h](src/scave/idlist.h)
- [src/scave/indexedvectorfilereader.cc](src/scave/indexedvectorfilereader.cc)
- [src/scave/indexedvectorfilereader.h](src/scave/indexedvectorfilereader.h)
- [src/scave/indexfilereader.cc](src/scave/indexfilereader.cc)
- [src/scave/indexfilereader.h](src/scave/indexfilereader.h)
- [src/scave/indexfileutils.cc](src/scave/indexfileutils.cc)
- [src/scave/indexfileutils.h](src/scave/indexfileutils.h)
- [src/scave/indexfilewriter.cc](src/scave/indexfilewriter.cc)
- [src/scave/indexfilewriter.h](src/scave/indexfilewriter.h)
- [src/scave/jsonexporter.cc](src/scave/jsonexporter.cc)
- [src/scave/jsonexporter.h](src/scave/jsonexporter.h)
- [src/scave/omnetppresultfileloader.cc](src/scave/omnetppresultfileloader.cc)
- [src/scave/omnetppresultfileloader.h](src/scave/omnetppresultfileloader.h)
- [src/scave/omnetppscalarfileexporter.cc](src/scave/omnetppscalarfileexporter.cc)
- [src/scave/omnetppvectorfileexporter.cc](src/scave/omnetppvectorfileexporter.cc)
- [src/scave/omnetppvectorfileexporter.h](src/scave/omnetppvectorfileexporter.h)
- [src/scave/opp_scavetool.cc](src/scave/opp_scavetool.cc)
- [src/scave/resultfilemanager.cc](src/scave/resultfilemanager.cc)
- [src/scave/resultfilemanager.h](src/scave/resultfilemanager.h)
- [src/scave/sqliteresultfileloader.cc](src/scave/sqliteresultfileloader.cc)
- [src/scave/sqliteresultfileloader.h](src/scave/sqliteresultfileloader.h)
- [src/scave/sqlitescalarfileexporter.cc](src/scave/sqlitescalarfileexporter.cc)
- [src/scave/sqlitevectorfileexporter.cc](src/scave/sqlitevectorfileexporter.cc)
- [src/scave/sqlitevectorfileexporter.h](src/scave/sqlitevectorfileexporter.h)
- [src/scave/vectorfileindex.cc](src/scave/vectorfileindex.cc)
- [src/scave/vectorfileindex.h](src/scave/vectorfileindex.h)
- [src/scave/vectorfileindexer.cc](src/scave/vectorfileindexer.cc)
- [src/scave/vectorutils.cc](src/scave/vectorutils.cc)
- [src/scave/vectorutils.h](src/scave/vectorutils.h)
- [src/scave/xyarray.h](src/scave/xyarray.h)
- [test/common/matchexpression_1.test](test/common/matchexpression_1.test)
- [test/common/matchexpression_2.test](test/common/matchexpression_2.test)
- [test/core/inifile_configexpr_1.test](test/core/inifile_configexpr_1.test)
- [test/core/param-recording_1.test](test/core/param-recording_1.test)
- [test/core/recordparams_1.test](test/core/recordparams_1.test)
- [test/core/resultfile_format_1.test](test/core/resultfile_format_1.test)
- [test/core/scalarfile_append_1.test](test/core/scalarfile_append_1.test)
- [test/core/scavetool_export_1.test](test/core/scavetool_export_1.test)
- [test/core/scavetool_query_1.test](test/core/scavetool_query_1.test)
- [test/misc/eventlog/eventlogtooltest.pl](test/misc/eventlog/eventlogtooltest.pl)
- [test/misc/scave/test.pl](test/misc/scave/test.pl)
- [test/misc/vectorrecordingperf/runtest](test/misc/vectorrecordingperf/runtest)
- [ui/org.omnetpp.common.core/src/org/omnetpp/common/ui/IconGridViewer.java](ui/org.omnetpp.common.core/src/org/omnetpp/common/ui/IconGridViewer.java)
- [ui/org.omnetpp.common.core/src/org/omnetpp/common/ui/LabeledIcon.java](ui/org.omnetpp.common.core/src/org/omnetpp/common/ui/LabeledIcon.java)
- [ui/org.omnetpp.common.core/src/org/omnetpp/common/ui/StyledTextUndoRedoManager.java](ui/org.omnetpp.common.core/src/org/omnetpp/common/ui/StyledTextUndoRedoManager.java)
- [ui/org.omnetpp.ide.nativelibs/idlist.i](ui/org.omnetpp.ide.nativelibs/idlist.i)
- [ui/org.omnetpp.ide.nativelibs/pickler.cc](ui/org.omnetpp.ide.nativelibs/pickler.cc)
- [ui/org.omnetpp.ide.nativelibs/pickler.h](ui/org.omnetpp.ide.nativelibs/pickler.h)
- [ui/org.omnetpp.ide.nativelibs/resultspickler.cc](ui/org.omnetpp.ide.nativelibs/resultspickler.cc)
- [ui/org.omnetpp.ide.nativelibs/resultspickler.h](ui/org.omnetpp.ide.nativelibs/resultspickler.h)
- [ui/org.omnetpp.ide.nativelibs/scave.i](ui/org.omnetpp.ide.nativelibs/scave.i)
- [ui/org.omnetpp.ide.nativelibs/sharedmemory.cc](ui/org.omnetpp.ide.nativelibs/sharedmemory.cc)
- [ui/org.omnetpp.ide.nativelibs/sharedmemory.h](ui/org.omnetpp.ide.nativelibs/sharedmemory.h)
- [ui/org.omnetpp.ide.nativelibs/shmmanager.cc](ui/org.omnetpp.ide.nativelibs/shmmanager.cc)
- [ui/org.omnetpp.ide.nativelibs/shmmanager.h](ui/org.omnetpp.ide.nativelibs/shmmanager.h)
- [ui/org.omnetpp.ide.nativelibs/src/org/omnetpp/scave/engineext/ResultFileManagerEx.java](ui/org.omnetpp.ide.nativelibs/src/org/omnetpp/scave/engineext/ResultFileManagerEx.java)
- [ui/org.omnetpp.scave.pychart/src/org/omnetpp/scave/pychart/IScaveResultsPickleProvider.java](ui/org.omnetpp.scave.pychart/src/org/omnetpp/scave/pychart/IScaveResultsPickleProvider.java)
- [ui/org.omnetpp.scave/src/org/omnetpp/scave/actions/ExportDataAction.java](ui/org.omnetpp.scave/src/org/omnetpp/scave/actions/ExportDataAction.java)
- [ui/org.omnetpp.scave/src/org/omnetpp/scave/actions/OpenChartAction.java](ui/org.omnetpp.scave/src/org/omnetpp/scave/actions/OpenChartAction.java)
- [ui/org.omnetpp.scave/src/org/omnetpp/scave/actions/ui/ViewModeAction.java](ui/org.omnetpp.scave/src/org/omnetpp/scave/actions/ui/ViewModeAction.java)
- [ui/org.omnetpp.scave/src/org/omnetpp/scave/charting/dataset/VectorDataLoader.java](ui/org.omnetpp.scave/src/org/omnetpp/scave/charting/dataset/VectorDataLoader.java)
- [ui/org.omnetpp.scave/src/org/omnetpp/scave/editors/IDListSelection.java](ui/org.omnetpp.scave/src/org/omnetpp/scave/editors/IDListSelection.java)
- [ui/org.omnetpp.scave/src/org/omnetpp/scave/editors/MemoizationCache.java](ui/org.omnetpp.scave/src/org/omnetpp/scave/editors/MemoizationCache.java)
- [ui/org.omnetpp.scave/src/org/omnetpp/scave/editors/ResultFileException.java](ui/org.omnetpp.scave/src/org/omnetpp/scave/editors/ResultFileException.java)
- [ui/org.omnetpp.scave/src/org/omnetpp/scave/editors/ResultFilesTracker.java](ui/org.omnetpp.scave/src/org/omnetpp/scave/editors/ResultFilesTracker.java)
- [ui/org.omnetpp.scave/src/org/omnetpp/scave/editors/ResultItemPropertySource.java](ui/org.omnetpp.scave/src/org/omnetpp/scave/editors/ResultItemPropertySource.java)
- [ui/org.omnetpp.scave/src/org/omnetpp/scave/editors/ResultsProvider.java](ui/org.omnetpp.scave/src/org/omnetpp/scave/editors/ResultsProvider.java)
- [ui/org.omnetpp.scave/src/org/omnetpp/scave/editors/ScaveEditor.java](ui/org.omnetpp.scave/src/org/omnetpp/scave/editors/ScaveEditor.java)
- [ui/org.omnetpp.scave/src/org/omnetpp/scave/editors/ScaveEditorActions.java](ui/org.omnetpp.scave/src/org/omnetpp/scave/editors/ScaveEditorActions.java)
- [ui/org.omnetpp.scave/src/org/omnetpp/scave/editors/ScaveNavigationLocation.java](ui/org.omnetpp.scave/src/org/omnetpp/scave/editors/ScaveNavigationLocation.java)
- [ui/org.omnetpp.scave/src/org/omnetpp/scave/editors/datatable/DataTable.java](ui/org.omnetpp.scave/src/org/omnetpp/scave/editors/datatable/DataTable.java)
- [ui/org.omnetpp.scave/src/org/omnetpp/scave/editors/datatable/DataTree.java](ui/org.omnetpp.scave/src/org/omnetpp/scave/editors/datatable/DataTree.java)
- [ui/org.omnetpp.scave/src/org/omnetpp/scave/editors/datatable/DataTreeContentProvider.java](ui/org.omnetpp.scave/src/org/omnetpp/scave/editors/datatable/DataTreeContentProvider.java)
- [ui/org.omnetpp.scave/src/org/omnetpp/scave/editors/datatable/IDataControl.java](ui/org.omnetpp.scave/src/org/omnetpp/scave/editors/datatable/IDataControl.java)
- [ui/org.omnetpp.scave/src/org/omnetpp/scave/editors/datatable/IDataListener.java](ui/org.omnetpp.scave/src/org/omnetpp/scave/editors/datatable/IDataListener.java)
- [ui/org.omnetpp.scave/src/org/omnetpp/scave/editors/datatable/VectorResultContentProvider.java](ui/org.omnetpp.scave/src/org/omnetpp/scave/editors/datatable/VectorResultContentProvider.java)
- [ui/org.omnetpp.scave/src/org/omnetpp/scave/editors/ui/BrowseDataPage.java](ui/org.omnetpp.scave/src/org/omnetpp/scave/editors/ui/BrowseDataPage.java)
- [ui/org.omnetpp.scave/src/org/omnetpp/scave/editors/ui/ChartPage.java](ui/org.omnetpp.scave/src/org/omnetpp/scave/editors/ui/ChartPage.java)
- [ui/org.omnetpp.scave/src/org/omnetpp/scave/editors/ui/ChartsPage.java](ui/org.omnetpp.scave/src/org/omnetpp/scave/editors/ui/ChartsPage.java)
- [ui/org.omnetpp.scave/src/org/omnetpp/scave/editors/ui/FormEditorPage.java](ui/org.omnetpp.scave/src/org/omnetpp/scave/editors/ui/FormEditorPage.java)
- [ui/org.omnetpp.scave/src/org/omnetpp/scave/editors/ui/InputsPage.java](ui/org.omnetpp.scave/src/org/omnetpp/scave/editors/ui/InputsPage.java)
- [ui/org.omnetpp.scave/src/org/omnetpp/scave/model2/ScaveModelUtil.java](ui/org.omnetpp.scave/src/org/omnetpp/scave/model2/ScaveModelUtil.java)
- [ui/org.omnetpp.scave/src/org/omnetpp/scave/wizard/ScaveExportWizard.java](ui/org.omnetpp.scave/src/org/omnetpp/scave/wizard/ScaveExportWizard.java)

</details>



## Purpose and Scope

This page documents the C++ backend for managing simulation result files in OMNeT++. The result file management system is responsible for loading, indexing, storing, and querying simulation outputs including scalars, vectors, parameters, statistics, and histograms from both text-based (`.sca`, `.vec`) and SQLite (`.sca`, `.vec`) result files.

The C++ backend provides the core data structures and algorithms used by both the Eclipse-based ScaveEditor (see [6.2]()) and Python-based analysis tools (see [6.3]()). For information about how results are recorded during simulation execution, see [2.4]().

Sources: [src/scave/resultfilemanager.h:1-102](), [src/scave/resultfilemanager.cc:1-80]()

## Architecture Overview

The result file management system consists of several key components that work together to provide efficient access to potentially large volumes of simulation data:

**Core Components Architecture**

```mermaid
graph TB
    subgraph "Frontend Layer"
        ScaveEditor["ScaveEditor<br/>(Java/Eclipse)"]
        PythonTools["Python Analysis<br/>Tools"]
        ScaveTool["opp_scavetool<br/>(CLI)"]
    end
    
    subgraph "SWIG Bindings"
        SwigInterface["scave.i<br/>SWIG Interface"]
    end
    
    subgraph "C++ Core Engine"
        RFM["ResultFileManager"]
        IDList["IDList"]
        ResultItems["ResultItem<br/>Hierarchy"]
        
        subgraph "File Loaders"
            OmnetppLoader["OmnetppResultFileLoader<br/>(text .sca/.vec)"]
            SqliteLoader["SqliteResultFileLoader<br/>(SQLite .sca/.vec)"]
        end
        
        subgraph "Indexing"
            VectorIndexer["VectorFileIndexer<br/>(.vci index files)"]
            VectorIndex["VectorFileIndex"]
        end
    end
    
    subgraph "Storage"
        TextFiles["Text Result Files<br/>.sca .vec"]
        SqliteFiles["SQLite Result Files<br/>.sca .vec"]
        IndexFiles["Vector Index Files<br/>.vci"]
    end
    
    ScaveEditor --> SwigInterface
    PythonTools --> SwigInterface
    ScaveTool --> RFM
    
    SwigInterface --> RFM
    SwigInterface --> IDList
    
    RFM --> OmnetppLoader
    RFM --> SqliteLoader
    RFM --> IDList
    RFM --> ResultItems
    
    OmnetppLoader --> VectorIndexer
    OmnetppLoader --> TextFiles
    SqliteLoader --> SqliteFiles
    
    VectorIndexer --> IndexFiles
    VectorIndexer --> VectorIndex
```

The `ResultFileManager` is the central class that coordinates all operations. It maintains in-memory indices of all loaded result items and delegates file loading to specialized loader classes. The `IDList` class provides an efficient way to work with sets of result items, particularly important for the Java and Python frontends where passing individual IDs would be inefficient.

Sources: [src/scave/resultfilemanager.h:102-135](), [ui/org.omnetpp.ide.nativelibs/scave.i:1-40](), [src/scave/opp_scavetool.cc:1-76]()

## Core Data Model

**Result File Structure**

```mermaid
graph TB
    subgraph "Organizational Structure"
        RFM["ResultFileManager"]
        RF["ResultFile<br/>(one per file)"]
        Run["Run<br/>(one per simulation run)"]
        FR["FileRun<br/>(intersection of<br/>File × Run)"]
    end
    
    subgraph "Result Items in FileRun"
        Scalar["ScalarResult"]
        Param["ParameterResult"]
        Vector["VectorResult"]
        Stats["StatisticsResult"]
        Hist["HistogramResult"]
    end
    
    subgraph "Metadata"
        RunAttrs["Run Attributes<br/>(configname, runnumber,<br/>experiment, etc.)"]
        Itervars["Iteration Variables"]
        ConfigEntries["Config Entries"]
        ItemAttrs["Result Item Attributes<br/>(unit, interpolationmode, etc.)"]
    end
    
    RFM -->|"fileList"| RF
    RFM -->|"runList"| Run
    RFM -->|"fileRunList"| FR
    
    RF -->|"fileRuns"| FR
    Run -->|"fileRuns"| FR
    
    FR -->|"scalarResults[]"| Scalar
    FR -->|"parameterResults[]"| Param
    FR -->|"vectorResults[]"| Vector
    FR -->|"statisticsResults[]"| Stats
    FR -->|"histogramResults[]"| Hist
    
    Run --> RunAttrs
    Run --> Itervars
    Run --> ConfigEntries
    Scalar --> ItemAttrs
    Vector --> ItemAttrs
```

The data model separates organizational concerns (files, runs) from the actual result data. A `FileRun` represents the intersection of a file and a run, as a single file may contain multiple runs or a single run may be split across multiple files.

Sources: [src/scave/resultfilemanager.h:139-148](), [src/scave/resultfilemanager.cc:81-108]()

### Result Item Hierarchy

All result items inherit from a common `ResultItem` base class. The types are defined as bitmask constants in `ResultFileManager`.

| Result Type | Constant | Class | Key Fields |
|-------------|----------|-------|------------|
| Parameter | `PARAMETER` | `ParameterResult` | `value` (string) |
| Scalar | `SCALAR` | `ScalarResult` | `value` (double) |
| Statistics | `STATISTICS` | `StatisticsResult` | count, mean, stddev, min, max |
| Histogram | `HISTOGRAM` | `HistogramResult` | extends Statistics, adds `bins` |
| Vector | `VECTOR` | `VectorResult` | `vectorId`, statistics |

Sources: [src/scave/resultfilemanager.h:161-163](), [src/scave/resultfilemanager.cc:171-178]()

## ID Encoding Scheme

The `ResultFileManager` uses 64-bit IDs to uniquely identify result items. The ID encoding packs multiple pieces of information into a single integer:

**ID Bit Layout**

```mermaid
graph LR
    subgraph "64-bit ID Structure"
        bit63["bit 63<br/>reserved"]
        bits58_62["bits 58-62<br/>(5 bits)<br/>type"]
        bits56_57["bits 56-57<br/>(2 bits)<br/>hosttype"]
        bits52_55["bits 52-55<br/>(4 bits)<br/>fieldid"]
        bits32_51["bits 32-51<br/>(20 bits)<br/>filerunid"]
        bits0_31["bits 0-31<br/>(32 bits)<br/>pos"]
    end
```

| Field | Bits | Purpose |
|-------|------|---------|
| Reserved | 63 | Used temporarily during sorting to mark selections |
| Type | 58-62 | Result type (Scalar, Vector, etc.) |
| Host Type | 56-57 | Container kind for field scalars (`HOSTTYPE_STATISTICS`, etc.) |
| Field ID | 52-55 | Which field (0 if not a field scalar) |
| File Run ID | 32-51 | Index into `fileRunList` |
| Position | 0-31 | Index within the specific result array in FileRun |

Sources: [src/scave/resultfilemanager.h:165-183](), [src/scave/resultfilemanager.cc:189-198]()

## ResultFileManager Class

The `ResultFileManager` is the central orchestrator for all result file operations.

### Key Responsibilities

1.  **File Loading**: Coordinates loading through `OmnetppResultFileLoader` and `SqliteResultFileLoader`.
2.  **Data Storage**: Maintains in-memory indices and string pools (`moduleNames`, `names`, `classNames`).
3.  **Querying**: Provides filtering and retrieval APIs using `IDList`.
4.  **Thread Safety**: Uses `ReentrantReadWriteLock` (when `THREADED` is defined).

Sources: [src/scave/resultfilemanager.h:136-158](), [src/scave/resultfilemanager.cc:47-53]()

### Loading Files

The `loadFile()` method handles the lifecycle of result files. It checks `LoadFlags` to determine if a reload is necessary (`RELOAD_IF_CHANGED`) and manages vector indexing (`ALLOW_INDEXING`).

Sources: [src/scave/resultfilemanager.h:108-126](), [src/scave/omnetppresultfileloader.cc:67-74]()

## IDList Class

The `IDList` class represents an immutable set of result item IDs. It is optimized for bulk operations and JNI transfer.

### Core Operations

-   **Set Operations**: `unionWith()`, `subtract()`, `intersect()`, `isSubsetOf()`.
-   **Filtering**: `getRange()`, `getSubsetByIndices()`, `filterByRun()`, `filterByTypes()`.
-   **Sorting**: Provides 20+ sorting methods (e.g., `sortByModule()`, `sortScalarsByValue()`).

Sources: [src/scave/idlist.h:49-145](), [src/scave/idlist.cc:42-142]()

### Sorting with Selection Preservation

Sorting methods in `IDList` accept `selectionIndices` to track UI selections across the sort operation. The implementation uses the reserved bit 63 of the ID to mark selected items during `std::stable_sort`.

Sources: [src/scave/idlist.cc:219-245](), [src/scave/idlist.h:72-73]()

## File Loading Implementation

### Text File Loading (OmnetppResultFileLoader)

The `OmnetppResultFileLoader` parses `.sca` and `.vec` files line-by-line using a `ParseContext`.

| Line Type | Action |
|-----------|--------|
| `run` | Flushes previous item and starts a new run context |
| `scalar` | Parses module, name, and double value |
| `par` | Parses module, name, and string value |
| `vector` | Parses ID, module, name, and column format |
| `statistic`| Starts a statistics context for subsequent `field` lines |
| `field` | Adds statistical fields (count, mean, min, max, etc.) |

Sources: [src/scave/omnetppresultfileloader.cc:88-191]()

### SQLite File Loading (SqliteResultFileLoader)

The `SqliteResultFileLoader` uses `sqlite3` prepared statements to load data from the OMNeT++ SQLite schema. It populates `ResultFileManager` by querying tables like `run`, `runAttr`, `scalar`, and `vector`.

Sources: [src/scave/sqliteresultfileloader.cc:68-183]()

## Command-line Utility: opp_scavetool

The `opp_scavetool` provides a CLI interface to the C++ backend.

-   **query**: List results, run attributes, or summaries using filter expressions. Modes include `-s` (summary), `-l` (list results), `-r` (list runs), and `-m` (list modules).
-   **export**: Convert results to CSV, JSON, or other formats via `Exporter` classes. Exporters include `CsvRecordsExporter`, `CsvSpreadExporter`, `JsonExporter`, and `SqliteScalarFileExporter`.
-   **index**: Generate `.vci` index files for vectors using `VectorFileIndexer`.

Sources: [src/scave/opp_scavetool.cc:59-126](), [src/scave/vectorfileindexer.cc:1-50](), [src/scave/exporter.h:1-50]()

## Python Data Transfer (ResultsPickler)

The `ResultsPickler` and `ShmManager` facilitate high-performance data transfer to Python (`omnetpp.scave` package).

**Python Data Transfer Flow**

```mermaid
sequenceDiagram
    participant Python as Python (results.py)
    participant Pickler as ResultsPickler (C++)
    participant SHM as ShmManager (C++)
    participant RFM as ResultFileManager (C++)

    Python->>Pickler: getCsvResultsPickle(filter)
    Pickler->>RFM: filterIDList()
    RFM-->>Pickler: IDList
    Pickler->>SHM: create("results")
    loop For each ResultItem
        Pickler->>Pickler: pickle metadata
    end
    opt If Vector Data Requested
        Pickler->>SHM: create("vecx", "vecy")
        Pickler->>Pickler: readVectorIntoShm(id)
        Pickler->>SHM: memcpy(vector_data)
    end
    Pickler-->>Python: List[ShmSendBufferPtr]
```

-   **ResultsPickler**: Serializes result metadata and data into Python's pickle format using `Pickler` and `ShmPickler`.
-   **ShmManager**: Manages shared memory buffers (`ShmSendBuffer`) to avoid copying large vector data during transfer between the IDE/C++ backend and the Python process.
-   **readVectorIntoShm**: Directly copies vector `xs` and `ys` arrays into shared memory for zero-copy access by NumPy in Python.

Sources: [ui/org.omnetpp.ide.nativelibs/resultspickler.cc:30-50](), [ui/org.omnetpp.ide.nativelibs/resultspickler.cc:110-150](), [ui/org.omnetpp.ide.nativelibs/shmmanager.cc:1-50]()

## Output Managers and Exporters

Simulation-side output managers handle the writing of result files during execution. They implement the `cIOutputScalarManager` and `cIOutputVectorManager` interfaces.

-   **OmnetppOutScalarMgr / OmnetppOutVectorMgr**: Write text-based files [src/envir/omnetppoutscalarmgr.cc:1-50](), [src/envir/omnetppoutvectormgr.cc:1-50]().
-   **SqliteOutScalarMgr / SqliteOutVectorMgr**: Write SQLite-based files [src/envir/sqliteoutscalarmgr.cc:54-203](), [src/envir/sqliteoutvectormgr.cc:1-50]().

Post-simulation, `Exporter` classes allow converting these formats:
-   **CsvRecordsExporter**: Generates a record-based CSV format suitable for Pandas/R [src/scave/csvrecexporter.cc:43-51]().
-   **CsvSpreadExporter**: Exports data in a spreadsheet-friendly CSV format [src/scave/csvspreadexporter.cc:1-50]().
-   **JsonExporter**: Exports results in JSON format [src/scave/jsonexporter.cc:1-50]().
-   **OmnetppScalarFileExporter / OmnetppVectorFileExporter**: Converts between text and SQLite formats [src/scave/omnetppscalarfileexporter.cc:1-50]().
-   **SqliteScalarFileExporter / SqliteVectorFileExporter**: Converts between text and SQLite formats [src/scave/sqlitescalarfileexporter.cc:1-50](), [src/scave/sqlitevectorfileexporter.cc:1-50]().

Sources: [src/scave/csvrecexporter.cc:43-51](), [src/scave/exporter.h:1-50](), [src/scave/opp_scavetool.cc:117-126]()

---

# Page: ScaveEditor: Eclipse-based Analysis IDE

# ScaveEditor: Eclipse-based Analysis IDE

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [include/omnetpp/platdep/platdefs.h](include/omnetpp/platdep/platdefs.h)
- [src/scave/fields.cc](src/scave/fields.cc)
- [src/scave/fields.h](src/scave/fields.h)
- [src/scave/idlist.cc](src/scave/idlist.cc)
- [src/scave/idlist.h](src/scave/idlist.h)
- [src/scave/resultitems.cc](src/scave/resultitems.cc)
- [src/scave/resultitems.h](src/scave/resultitems.h)
- [ui/org.omnetpp.cdt/src/org/omnetpp/cdt/build/MakefileTools.java](ui/org.omnetpp.cdt/src/org/omnetpp/cdt/build/MakefileTools.java)
- [ui/org.omnetpp.common.core/src/org/omnetpp/common/ui/AlternativeFilterCombo.java](ui/org.omnetpp.common.core/src/org/omnetpp/common/ui/AlternativeFilterCombo.java)
- [ui/org.omnetpp.common.core/src/org/omnetpp/common/ui/FilterCombo.java](ui/org.omnetpp.common.core/src/org/omnetpp/common/ui/FilterCombo.java)
- [ui/org.omnetpp.common.core/src/org/omnetpp/common/ui/IconGridViewer.java](ui/org.omnetpp.common.core/src/org/omnetpp/common/ui/IconGridViewer.java)
- [ui/org.omnetpp.common.core/src/org/omnetpp/common/ui/LabeledIcon.java](ui/org.omnetpp.common.core/src/org/omnetpp/common/ui/LabeledIcon.java)
- [ui/org.omnetpp.common.core/src/org/omnetpp/common/ui/StyledTextUndoRedoManager.java](ui/org.omnetpp.common.core/src/org/omnetpp/common/ui/StyledTextUndoRedoManager.java)
- [ui/org.omnetpp.common.core/src/org/omnetpp/common/util/FileUtils.java](ui/org.omnetpp.common.core/src/org/omnetpp/common/util/FileUtils.java)
- [ui/org.omnetpp.common/src/org/omnetpp/common/collections/IntRange.java](ui/org.omnetpp.common/src/org/omnetpp/common/collections/IntRange.java)
- [ui/org.omnetpp.common/src/org/omnetpp/common/collections/IntRangeSet.java](ui/org.omnetpp.common/src/org/omnetpp/common/collections/IntRangeSet.java)
- [ui/org.omnetpp.common/src/org/omnetpp/common/largetable/AbstractLargeTableRowRenderer.java](ui/org.omnetpp.common/src/org/omnetpp/common/largetable/AbstractLargeTableRowRenderer.java)
- [ui/org.omnetpp.common/src/org/omnetpp/common/largetable/ILargeTableRowRenderer.java](ui/org.omnetpp.common/src/org/omnetpp/common/largetable/ILargeTableRowRenderer.java)
- [ui/org.omnetpp.common/src/org/omnetpp/common/largetable/LargeTable.java](ui/org.omnetpp.common/src/org/omnetpp/common/largetable/LargeTable.java)
- [ui/org.omnetpp.common/src/org/omnetpp/common/util/Timer.java](ui/org.omnetpp.common/src/org/omnetpp/common/util/Timer.java)
- [ui/org.omnetpp.common/src/org/omnetpp/common/util/TimerQueue.java](ui/org.omnetpp.common/src/org/omnetpp/common/util/TimerQueue.java)
- [ui/org.omnetpp.ide.nativelibs/idlist.i](ui/org.omnetpp.ide.nativelibs/idlist.i)
- [ui/org.omnetpp.ide.nativelibs/src/org/omnetpp/scave/engineext/ResultFileManagerEx.java](ui/org.omnetpp.ide.nativelibs/src/org/omnetpp/scave/engineext/ResultFileManagerEx.java)
- [ui/org.omnetpp.scave.model/src/org/omnetpp/scave/model/InputFile.java](ui/org.omnetpp.scave.model/src/org/omnetpp/scave/model/InputFile.java)
- [ui/org.omnetpp.scave.model/src/org/omnetpp/scave/model/Inputs.java](ui/org.omnetpp.scave.model/src/org/omnetpp/scave/model/Inputs.java)
- [ui/org.omnetpp.scave.model/src/org/omnetpp/scave/model/Property.java](ui/org.omnetpp.scave.model/src/org/omnetpp/scave/model/Property.java)
- [ui/org.omnetpp.scave.model/src/org/omnetpp/scave/model/commands/CompoundCommand.java](ui/org.omnetpp.scave.model/src/org/omnetpp/scave/model/commands/CompoundCommand.java)
- [ui/org.omnetpp.scave.model/src/org/omnetpp/scave/model/commands/SetChartPropertyCommand.java](ui/org.omnetpp.scave.model/src/org/omnetpp/scave/model/commands/SetChartPropertyCommand.java)
- [ui/org.omnetpp.scave.pychart/python/omnetpp/internal/Gateway.py](ui/org.omnetpp.scave.pychart/python/omnetpp/internal/Gateway.py)
- [ui/org.omnetpp.scave.pychart/python/omnetpp/internal/PythonEntryPoint.py](ui/org.omnetpp.scave.pychart/python/omnetpp/internal/PythonEntryPoint.py)
- [ui/org.omnetpp.scave.pychart/python/omnetpp/internal/TimeAndGuard.py](ui/org.omnetpp.scave.pychart/python/omnetpp/internal/TimeAndGuard.py)
- [ui/org.omnetpp.scave.pychart/python/omnetpp/internal/backend_swtagg.py](ui/org.omnetpp.scave.pychart/python/omnetpp/internal/backend_swtagg.py)
- [ui/org.omnetpp.scave.pychart/python/omnetpp/scave/impl_ide/swtplot.py](ui/org.omnetpp.scave.pychart/python/omnetpp/scave/impl_ide/swtplot.py)
- [ui/org.omnetpp.scave.pychart/src/org/omnetpp/scave/pychart/ActionDescription.java](ui/org.omnetpp.scave.pychart/src/org/omnetpp/scave/pychart/ActionDescription.java)
- [ui/org.omnetpp.scave.pychart/src/org/omnetpp/scave/pychart/IMatplotlibFigureCanvas.java](ui/org.omnetpp.scave.pychart/src/org/omnetpp/scave/pychart/IMatplotlibFigureCanvas.java)
- [ui/org.omnetpp.scave.pychart/src/org/omnetpp/scave/pychart/IMatplotlibWidget.java](ui/org.omnetpp.scave.pychart/src/org/omnetpp/scave/pychart/IMatplotlibWidget.java)
- [ui/org.omnetpp.scave.pychart/src/org/omnetpp/scave/pychart/INativeChartPlotter.java](ui/org.omnetpp.scave.pychart/src/org/omnetpp/scave/pychart/INativeChartPlotter.java)
- [ui/org.omnetpp.scave.pychart/src/org/omnetpp/scave/pychart/IPlotWarningAnnotator.java](ui/org.omnetpp.scave.pychart/src/org/omnetpp/scave/pychart/IPlotWarningAnnotator.java)
- [ui/org.omnetpp.scave.pychart/src/org/omnetpp/scave/pychart/IPlotWidgetProvider.java](ui/org.omnetpp.scave.pychart/src/org/omnetpp/scave/pychart/IPlotWidgetProvider.java)
- [ui/org.omnetpp.scave.pychart/src/org/omnetpp/scave/pychart/IPythonEntryPoint.java](ui/org.omnetpp.scave.pychart/src/org/omnetpp/scave/pychart/IPythonEntryPoint.java)
- [ui/org.omnetpp.scave.pychart/src/org/omnetpp/scave/pychart/MatplotlibWidget.java](ui/org.omnetpp.scave.pychart/src/org/omnetpp/scave/pychart/MatplotlibWidget.java)
- [ui/org.omnetpp.scave.pychart/src/org/omnetpp/scave/pychart/PythonCallerThread.java](ui/org.omnetpp.scave.pychart/src/org/omnetpp/scave/pychart/PythonCallerThread.java)
- [ui/org.omnetpp.scave.pychart/src/org/omnetpp/scave/pychart/PythonOutputMonitoringThread.java](ui/org.omnetpp.scave.pychart/src/org/omnetpp/scave/pychart/PythonOutputMonitoringThread.java)
- [ui/org.omnetpp.scave.pychart/src/org/omnetpp/scave/pychart/PythonProcess.java](ui/org.omnetpp.scave.pychart/src/org/omnetpp/scave/pychart/PythonProcess.java)
- [ui/org.omnetpp.scave.pychart/src/org/omnetpp/scave/pychart/PythonProcessPool.java](ui/org.omnetpp.scave.pychart/src/org/omnetpp/scave/pychart/PythonProcessPool.java)
- [ui/org.omnetpp.scave.pychart/src/org/omnetpp/scave/pychart/test/MultiWidgetProvider.java](ui/org.omnetpp.scave.pychart/src/org/omnetpp/scave/pychart/test/MultiWidgetProvider.java)
- [ui/org.omnetpp.scave.pychart/src/org/omnetpp/scave/pychart/test/SingleWidgetProvider.java](ui/org.omnetpp.scave.pychart/src/org/omnetpp/scave/pychart/test/SingleWidgetProvider.java)
- [ui/org.omnetpp.scave.pychart/src/org/omnetpp/scave/pychart/test/Test.java](ui/org.omnetpp.scave.pychart/src/org/omnetpp/scave/pychart/test/Test.java)
- [ui/org.omnetpp.scave.templates/charttemplates/input_scalars_grouped.xswt](ui/org.omnetpp.scave.templates/charttemplates/input_scalars_grouped.xswt)
- [ui/org.omnetpp.scave/icons/full/obj16/configentry.png](ui/org.omnetpp.scave/icons/full/obj16/configentry.png)
- [ui/org.omnetpp.scave/src/org/omnetpp/scave/Markers.java](ui/org.omnetpp.scave/src/org/omnetpp/scave/Markers.java)
- [ui/org.omnetpp.scave/src/org/omnetpp/scave/actions/CopySelectionAsFilterAction.java](ui/org.omnetpp.scave/src/org/omnetpp/scave/actions/CopySelectionAsFilterAction.java)
- [ui/org.omnetpp.scave/src/org/omnetpp/scave/actions/CreateTempChartFromTemplateAction.java](ui/org.omnetpp.scave/src/org/omnetpp/scave/actions/CreateTempChartFromTemplateAction.java)
- [ui/org.omnetpp.scave/src/org/omnetpp/scave/actions/ExportDataAction.java](ui/org.omnetpp.scave/src/org/omnetpp/scave/actions/ExportDataAction.java)
- [ui/org.omnetpp.scave/src/org/omnetpp/scave/actions/OpenChartAction.java](ui/org.omnetpp.scave/src/org/omnetpp/scave/actions/OpenChartAction.java)
- [ui/org.omnetpp.scave/src/org/omnetpp/scave/actions/PlotAction.java](ui/org.omnetpp.scave/src/org/omnetpp/scave/actions/PlotAction.java)
- [ui/org.omnetpp.scave/src/org/omnetpp/scave/actions/analysismodel/SetChartFilterAction.java](ui/org.omnetpp.scave/src/org/omnetpp/scave/actions/analysismodel/SetChartFilterAction.java)
- [ui/org.omnetpp.scave/src/org/omnetpp/scave/actions/ui/SetFilterBySelectedCellAction.java](ui/org.omnetpp.scave/src/org/omnetpp/scave/actions/ui/SetFilterBySelectedCellAction.java)
- [ui/org.omnetpp.scave/src/org/omnetpp/scave/actions/ui/ViewModeAction.java](ui/org.omnetpp.scave/src/org/omnetpp/scave/actions/ui/ViewModeAction.java)
- [ui/org.omnetpp.scave/src/org/omnetpp/scave/assist/FilterExpressionProposalProvider.java](ui/org.omnetpp.scave/src/org/omnetpp/scave/assist/FilterExpressionProposalProvider.java)
- [ui/org.omnetpp.scave/src/org/omnetpp/scave/editors/ChartScriptEditor.java](ui/org.omnetpp.scave/src/org/omnetpp/scave/editors/ChartScriptEditor.java)
- [ui/org.omnetpp.scave/src/org/omnetpp/scave/editors/FilterCache.java](ui/org.omnetpp.scave/src/org/omnetpp/scave/editors/FilterCache.java)
- [ui/org.omnetpp.scave/src/org/omnetpp/scave/editors/IDListSelection.java](ui/org.omnetpp.scave/src/org/omnetpp/scave/editors/IDListSelection.java)
- [ui/org.omnetpp.scave/src/org/omnetpp/scave/editors/ResultFilesTracker.java](ui/org.omnetpp.scave/src/org/omnetpp/scave/editors/ResultFilesTracker.java)
- [ui/org.omnetpp.scave/src/org/omnetpp/scave/editors/ResultItemPropertySource.java](ui/org.omnetpp.scave/src/org/omnetpp/scave/editors/ResultItemPropertySource.java)
- [ui/org.omnetpp.scave/src/org/omnetpp/scave/editors/ScaveEditor.java](ui/org.omnetpp.scave/src/org/omnetpp/scave/editors/ScaveEditor.java)
- [ui/org.omnetpp.scave/src/org/omnetpp/scave/editors/ScaveEditorActions.java](ui/org.omnetpp.scave/src/org/omnetpp/scave/editors/ScaveEditorActions.java)
- [ui/org.omnetpp.scave/src/org/omnetpp/scave/editors/ScaveNavigationLocation.java](ui/org.omnetpp.scave/src/org/omnetpp/scave/editors/ScaveNavigationLocation.java)
- [ui/org.omnetpp.scave/src/org/omnetpp/scave/editors/datatable/DataTable.java](ui/org.omnetpp.scave/src/org/omnetpp/scave/editors/datatable/DataTable.java)
- [ui/org.omnetpp.scave/src/org/omnetpp/scave/editors/datatable/DataTree.java](ui/org.omnetpp.scave/src/org/omnetpp/scave/editors/datatable/DataTree.java)
- [ui/org.omnetpp.scave/src/org/omnetpp/scave/editors/datatable/DataTreeContentProvider.java](ui/org.omnetpp.scave/src/org/omnetpp/scave/editors/datatable/DataTreeContentProvider.java)
- [ui/org.omnetpp.scave/src/org/omnetpp/scave/editors/datatable/FilterBar.java](ui/org.omnetpp.scave/src/org/omnetpp/scave/editors/datatable/FilterBar.java)
- [ui/org.omnetpp.scave/src/org/omnetpp/scave/editors/datatable/FilteredDataPanel.java](ui/org.omnetpp.scave/src/org/omnetpp/scave/editors/datatable/FilteredDataPanel.java)
- [ui/org.omnetpp.scave/src/org/omnetpp/scave/editors/datatable/IDataControl.java](ui/org.omnetpp.scave/src/org/omnetpp/scave/editors/datatable/IDataControl.java)
- [ui/org.omnetpp.scave/src/org/omnetpp/scave/editors/datatable/IDataListener.java](ui/org.omnetpp.scave/src/org/omnetpp/scave/editors/datatable/IDataListener.java)
- [ui/org.omnetpp.scave/src/org/omnetpp/scave/editors/datatable/PanelType.java](ui/org.omnetpp.scave/src/org/omnetpp/scave/editors/datatable/PanelType.java)
- [ui/org.omnetpp.scave/src/org/omnetpp/scave/editors/ui/BrowseDataPage.java](ui/org.omnetpp.scave/src/org/omnetpp/scave/editors/ui/BrowseDataPage.java)
- [ui/org.omnetpp.scave/src/org/omnetpp/scave/editors/ui/ChartPage.java](ui/org.omnetpp.scave/src/org/omnetpp/scave/editors/ui/ChartPage.java)
- [ui/org.omnetpp.scave/src/org/omnetpp/scave/editors/ui/ChartsPage.java](ui/org.omnetpp.scave/src/org/omnetpp/scave/editors/ui/ChartsPage.java)
- [ui/org.omnetpp.scave/src/org/omnetpp/scave/editors/ui/FormEditorPage.java](ui/org.omnetpp.scave/src/org/omnetpp/scave/editors/ui/FormEditorPage.java)
- [ui/org.omnetpp.scave/src/org/omnetpp/scave/editors/ui/InputsPage.java](ui/org.omnetpp.scave/src/org/omnetpp/scave/editors/ui/InputsPage.java)
- [ui/org.omnetpp.scave/src/org/omnetpp/scave/editors/ui/InputsTree.java](ui/org.omnetpp.scave/src/org/omnetpp/scave/editors/ui/InputsTree.java)
- [ui/org.omnetpp.scave/src/org/omnetpp/scave/editors/ui/ScaveUtil.java](ui/org.omnetpp.scave/src/org/omnetpp/scave/editors/ui/ScaveUtil.java)
- [ui/org.omnetpp.scave/src/org/omnetpp/scave/model2/AndFilter.java](ui/org.omnetpp.scave/src/org/omnetpp/scave/model2/AndFilter.java)
- [ui/org.omnetpp.scave/src/org/omnetpp/scave/model2/FilterField.java](ui/org.omnetpp.scave/src/org/omnetpp/scave/model2/FilterField.java)
- [ui/org.omnetpp.scave/src/org/omnetpp/scave/model2/FilterHintsCache.java](ui/org.omnetpp.scave/src/org/omnetpp/scave/model2/FilterHintsCache.java)
- [ui/org.omnetpp.scave/src/org/omnetpp/scave/model2/ResultItemValueFormatter.java](ui/org.omnetpp.scave/src/org/omnetpp/scave/model2/ResultItemValueFormatter.java)
- [ui/org.omnetpp.scave/src/org/omnetpp/scave/model2/ResultSelectionFilterGenerator.java](ui/org.omnetpp.scave/src/org/omnetpp/scave/model2/ResultSelectionFilterGenerator.java)
- [ui/org.omnetpp.scave/src/org/omnetpp/scave/model2/ScaveModelUtil.java](ui/org.omnetpp.scave/src/org/omnetpp/scave/model2/ScaveModelUtil.java)
- [ui/org.omnetpp.scave/src/org/omnetpp/scave/python/ChartViewerBase.java](ui/org.omnetpp.scave/src/org/omnetpp/scave/python/ChartViewerBase.java)
- [ui/org.omnetpp.scave/src/org/omnetpp/scave/python/MatplotlibChartViewer.java](ui/org.omnetpp.scave/src/org/omnetpp/scave/python/MatplotlibChartViewer.java)
- [ui/org.omnetpp.scave/src/org/omnetpp/scave/python/NativeChartPlotter.java](ui/org.omnetpp.scave/src/org/omnetpp/scave/python/NativeChartPlotter.java)
- [ui/org.omnetpp.scave/src/org/omnetpp/scave/python/NativeChartViewer.java](ui/org.omnetpp.scave/src/org/omnetpp/scave/python/NativeChartViewer.java)
- [ui/org.omnetpp.scave/src/org/omnetpp/scave/wizard/ScaveExportWizard.java](ui/org.omnetpp.scave/src/org/omnetpp/scave/wizard/ScaveExportWizard.java)

</details>



## Overview

The `ScaveEditor` is the Eclipse-based multi-page editor for OMNeT++ Analysis (`.anf`) files. It provides an IDE for browsing simulation results, creating and editing charts, executing Python-based chart scripts, and exporting visualizations. The editor integrates three fixed pages (Inputs, Browse Data, Charts) with closable chart editor pages, and coordinates Python processes for chart script execution via a Py4J bridge.

This page documents the IDE-side Java/SWT implementation including `BrowseDataPage`, `ChartsPage`, `ChartScriptEditor`, and chart rendering via the Py4J bridge to Python.

## ScaveEditor Architecture

The `ScaveEditor` class [ui/org.omnetpp.scave/src/org/omnetpp/scave/editors/ScaveEditor.java:151-152]() serves as the main multi-page editor for Analysis files. It extends `MultiPageEditorPartExt` and coordinates multiple sub-pages, manages a `PythonProcessPool` for chart script execution [ui/org.omnetpp.scave/src/org/omnetpp/scave/editors/ScaveEditor.java:164](), and maintains the `Analysis` model object [ui/org.omnetpp.scave/src/org/omnetpp/scave/editors/ScaveEditor.java:214]().

Key responsibilities:
- Loading and saving `.anf` files using `AnalysisLoader` and `AnalysisSaver` [ui/org.omnetpp.scave/src/org/omnetpp/scave/editors/ScaveEditor.java:433-492]().
- Managing a `ResultFileManagerEx` instance, which provides the native library bridge to the C++ scave engine [ui/org.omnetpp.scave/src/org/omnetpp/scave/editors/ScaveEditor.java:250]().
- Providing caching support through `MemoizationCache` and `FilterCache` [ui/org.omnetpp.scave/src/org/omnetpp/scave/editors/ScaveEditor.java:261-266]().
- Creating and managing a `ChartTemplateRegistry` to instantiate charts from templates [ui/org.omnetpp.scave/src/org/omnetpp/scave/editors/ScaveEditor.java:165]().

### Editor Page Structure

**Diagram: ScaveEditor Multi-Page Structure**

```mermaid
graph TB
    ScaveEditor["ScaveEditor (MultiPageEditorPartExt)"]
    
    subgraph FixedPages ["Fixed Pages (always visible)"]
        InputsPage["InputsPage (Result File Management)"]
        BrowseDataPage["BrowseDataPage (FilteredDataTabFolder)"]
        ChartsPage["ChartsPage (IconGridViewer)"]
    end
    
    subgraph ClosablePages ["Closable Pages (per-chart)"]
        ChartPage1["ChartPage (Chart 1)"]
        ChartPage2["ChartPage (Chart 2)"]
    end
    
    ScaveEditor -->|"inputsPage"| InputsPage
    ScaveEditor -->|"browseDataPage"| BrowseDataPage
    ScaveEditor -->|"chartsPage"| ChartsPage
    ScaveEditor -->|"closablePages Map"| ChartPage1
    ScaveEditor -->|"closablePages Map"| ChartPage2
    
    ChartPage1 -->|"contains"| ChartScriptEditor1["ChartScriptEditor (PyEdit + Viewer)"]
```

The `ScaveEditor` maintains three fixed pages created in `doCreatePages()` [ui/org.omnetpp.scave/src/org/omnetpp/scave/editors/ScaveEditor.java:494-502]():

1.  **InputsPage** [ui/org.omnetpp.scave/src/org/omnetpp/scave/editors/ui/InputsPage.java:62](): Manages the `Inputs` model containing `InputFile` entries. It uses an `InputsTree` to display result files and folders [ui/org.omnetpp.scave/src/org/omnetpp/scave/editors/ui/InputsPage.java:83](). Wildcards are supported for pattern matching.
2.  **BrowseDataPage** [ui/org.omnetpp.scave/src/org/omnetpp/scave/editors/ui/BrowseDataPage.java:70](): Contains `FilteredDataTabFolder` with panels for All, Scalars, Parameters, Vectors, and Histograms [ui/org.omnetpp.scave/src/org/omnetpp/scave/editors/ui/BrowseDataPage.java:148-155]().
3.  **ChartsPage** [ui/org.omnetpp.scave/src/org/omnetpp/scave/editors/ui/ChartsPage.java:55](): Uses `IconGridViewer` to display charts organized in folders [ui/org.omnetpp.scave/src/org/omnetpp/scave/editors/ui/ChartsPage.java:85](). It manages the `AnalysisItem` hierarchy within the `.anf` file.

Sources: [ui/org.omnetpp.scave/src/org/omnetpp/scave/editors/ScaveEditor.java:151-266](), [ui/org.omnetpp.scave/src/org/omnetpp/scave/editors/ui/InputsPage.java:62-95](), [ui/org.omnetpp.scave/src/org/omnetpp/scave/editors/ui/BrowseDataPage.java:70-160](), [ui/org.omnetpp.scave/src/org/omnetpp/scave/editors/ui/ChartsPage.java:55-85]()

## BrowseDataPage Architecture

The `BrowseDataPage` provides a tabbed interface for browsing simulation results. It contains a `FilteredDataTabFolder` [ui/org.omnetpp.scave/src/org/omnetpp/scave/editors/ui/BrowseDataPage.java:148]() with several `FilteredDataPanel` instances:

*   **All**: Uses `DataTree` [ui/org.omnetpp.scave/src/org/omnetpp/scave/editors/datatable/DataTree.java:54]() with a `DataTreeContentProvider` [ui/org.omnetpp.scave/src/org/omnetpp/scave/editors/datatable/DataTreeContentProvider.java:56]() to show results hierarchically. It supports customizable levels like Experiment, Measurement, Replication, and Module Path [ui/org.omnetpp.scave/src/org/omnetpp/scave/editors/datatable/DataTreeContentProvider.java:57-62]().
*   **Scalars/Vectors/Histograms**: Use `DataTable` [ui/org.omnetpp.scave/src/org/omnetpp/scave/editors/datatable/DataTable.java:84]() for tabular views. The `DataTable` is built on `LargeTable` [ui/org.omnetpp.common/src/org/omnetpp/common/largetable/LargeTable.java:114](), a custom-drawn SWT control optimized for millions of rows. It renders data using `AbstractLargeTableRowRenderer` [ui/org.omnetpp.common/src/org/omnetpp/common/largetable/AbstractLargeTableRowRenderer.java:29]() and supports various column roles like `COL_FILE`, `COL_CONFIG`, `COL_MODULE`, `COL_NAME`, and `COL_SCALAR_VALUE` [ui/org.omnetpp.scave/src/org/omnetpp/scave/editors/datatable/DataTable.java:103-129]().

Each `FilteredDataPanel` supports filtering via a `FilterBar` [ui/org.omnetpp.scave/src/org/omnetpp/scave/editors/datatable/FilterBar.java:40](). Filtering can be performed using simple combo boxes (Experiment, Measurement, Replication, Module, Name) or advanced filter expressions. The `ResultSelectionFilterGenerator` [ui/org.omnetpp.scave/src/org/omnetpp/scave/model2/ResultSelectionFilterGenerator.java:29]() assists in generating filter expressions from selected data.

Sources: [ui/org.omnetpp.scave/src/org/omnetpp/scave/editors/ui/BrowseDataPage.java:70-160](), [ui/org.omnetpp.scave/src/org/omnetpp/scave/editors/datatable/DataTree.java:54-72](), [ui/org.omnetpp.scave/src/org/omnetpp/scave/editors/datatable/DataTreeContentProvider.java:56-101](), [ui/org.omnetpp.common/src/org/omnetpp/common/largetable/LargeTable.java:114-158](), [ui/org.omnetpp.scave/src/org/omnetpp/scave/editors/datatable/DataTable.java:84-130](), [ui/org.omnetpp.scave/src/org/omnetpp/scave/editors/datatable/FilterBar.java:40](), [ui/org.omnetpp.scave/src/org/omnetpp/scave/model2/ResultSelectionFilterGenerator.java:29]()

## ChartScriptEditor Architecture

`ChartScriptEditor` [ui/org.omnetpp.scave/src/org/omnetpp/scave/editors/ChartScriptEditor.java:138]() extends PyDev's `PyEdit` to provide Python syntax highlighting, checking, and content assist for chart scripts.

Key components:
*   **Model**: The `Chart` model object [ui/org.omnetpp.scave/src/org/omnetpp/scave/editors/ChartScriptEditor.java:141]().
*   **UI**: A `SashForm` [ui/org.omnetpp.scave/src/org/omnetpp/scave/editors/ChartScriptEditor.java:157]() splitting the Python editor and the plot output.
*   **Viewers**: `NativeChartViewer` or `MatplotlibChartViewer` depending on the chart type [ui/org.omnetpp.scave/src/org/omnetpp/scave/editors/ChartScriptEditor.java:173-179]().

### Chart Script Execution Flow

Script execution is managed via a `DelayedJob` [ui/org.omnetpp.scave/src/org/omnetpp/scave/editors/ChartScriptEditor.java:72]() to avoid excessive restarts during typing.

Execution flow:
1.  `refreshChart()` is triggered in the editor.
2.  `runPythonScript()` is called on the active viewer (e.g., `NativeChartViewer` [ui/org.omnetpp.scave/src/org/omnetpp/scave/python/NativeChartViewer.java:68]()).
3.  The viewer acquires a `PythonProcess` from the `PythonProcessPool` [ui/org.omnetpp.scave/src/org/omnetpp/scave/python/ChartViewerBase.java:114]().
4.  The script is sent to the Python process via the Py4J bridge, typically through the `PythonEntryPoint.execute()` method [ui/org.omnetpp.scave.pychart/python/omnetpp/internal/PythonEntryPoint.py:113]().

Sources: [ui/org.omnetpp.scave/src/org/omnetpp/scave/editors/ChartScriptEditor.java:138-179](), [ui/org.omnetpp.scave/src/org/omnetpp/scave/python/NativeChartViewer.java:68-100](), [ui/org.omnetpp.scave/src/org/omnetpp/scave/python/ChartViewerBase.java:114]()

## Python Integration via Py4J Bridge

The IDE uses Py4J for bidirectional Java-Python communication.

**Diagram: Py4J Communication Architecture**

```mermaid
graph TB
    subgraph "Java (IDE)"
        "ChartViewerBase"["ChartViewerBase"]
        "Py4JServer"["Py4J ClientServer"]
        "ResultFileManagerEx"["ResultFileManagerEx (Java)"]
        "INativeChartPlotter"["INativeChartPlotter (Java)"]
        "IPlotWidgetProvider"["IPlotWidgetProvider (Java)"]
        "IPlotWarningAnnotator"["IPlotWarningAnnotator (Java)"]
    end
    
    subgraph "Python Process"
        "Py4JClient"["Py4J ClientServer"]
        "PythonEntryPoint"["PythonEntryPoint.py"]
        "Gateway"["Gateway.py"]
        "omnetpp.scave.results"["omnetpp.scave.results (Python)"]
        "omnetpp.scave.chart"["omnetpp.scave.chart (Python)"]
        "omnetpp.scave.ideplot"["omnetpp.scave.ideplot (Python)"]
    end
    
    "ChartViewerBase" -->|"execute(script)"| "Py4JServer"
    "Py4JServer" <-->|"TCP/IP"| "Py4JClient"
    "Py4JClient" --> "PythonEntryPoint"
    "PythonEntryPoint" -->|"setResultsProvider(ResultFileManagerEx)"| "Gateway"
    "PythonEntryPoint" -->|"setNativeChartPlotter(INativeChartPlotter)"| "Gateway"
    "PythonEntryPoint" -->|"setPlotWidgetProvider(IPlotWidgetProvider)"| "Gateway"
    "PythonEntryPoint" -->|"setWarningAnnotator(IPlotWarningAnnotator)"| "Gateway"
    "PythonEntryPoint" -->|"exec(script)"| "UserScript"["User Chart Script"]
    "UserScript" -->|"omnetpp.scave.results"| "Gateway"
    "UserScript" -->|"omnetpp.scave.chart"| "Gateway"
    "UserScript" -->|"omnetpp.scave.ideplot"| "Gateway"
    "Gateway" -->|"Py4J call"| "ResultFileManagerEx"
    "Gateway" -->|"Py4J call"| "INativeChartPlotter"
    "Gateway" -->|"Py4J call"| "IPlotWidgetProvider"
    "Gateway" -->|"Py4J call"| "IPlotWarningAnnotator"
```

`PythonEntryPoint.py` [ui/org.omnetpp.scave.pychart/python/omnetpp/internal/PythonEntryPoint.py:77]() implements the Java interface `IPythonEntryPoint` [ui/org.omnetpp.scave.pychart/python/omnetpp/internal/PythonEntryPoint.py:85](). It initializes the execution context and sets up the `Gateway` with references to Java-side data providers like `ResultFileManagerEx` [ui/org.omnetpp.scave.pychart/python/omnetpp/internal/PythonEntryPoint.py:97-110](). The `execute()` method [ui/org.omnetpp.scave.pychart/python/omnetpp/internal/PythonEntryPoint.py:113]() runs the chart script, handling exceptions and reporting them back to the IDE via `IPlotWarningAnnotator` [ui/org.omnetpp.scave.pychart/python/omnetpp/internal/PythonEntryPoint.py:129-133]().

Sources: [ui/org.omnetpp.scave.pychart/python/omnetpp/internal/PythonEntryPoint.py:77-133](), [ui/org.omnetpp.scave.pychart/python/omnetpp/internal/Gateway.py]()

## Chart Viewer Implementations

### NativeChartViewer
`NativeChartViewer` [ui/org.omnetpp.scave/src/org/omnetpp/scave/python/NativeChartViewer.java:40]() renders charts using OMNeT++'s native SWT plot widgets: `BarPlot`, `LinePlot`, and `HistogramPlot` [ui/org.omnetpp.scave/src/org/omnetpp/scave/python/NativeChartViewer.java:50-59](). It uses a `NativeChartPlotter` [ui/org.omnetpp.scave/src/org/omnetpp/scave/python/NativeChartViewer.java:65]() which implements `INativeChartPlotter` [ui/org.omnetpp.scave.pychart/src/org/omnetpp/scave/pychart/INativeChartPlotter.java:10]() to receive data from Python and update the native C++-backed datasets. The `runPythonScript` method [ui/org.omnetpp.scave/src/org/omnetpp/scave/python/NativeChartViewer.java:68]() acquires a Python process, sets the `NativeChartPlotter` and `IPlotWarningAnnotator` on its entry point [ui/org.omnetpp.scave/src/org/omnetpp/scave/python/NativeChartViewer.java:99-100](), and then executes the script. After execution, it applies pending property changes and updates the plot [ui/org.omnetpp.scave/src/org/omnetpp/scave/python/NativeChartViewer.java:124-149]().

Sources: [ui/org.omnetpp.scave/src/org/omnetpp/scave/python/NativeChartViewer.java:40-149](), [ui/org.omnetpp.scave.pychart/src/org/omnetpp/scave/pychart/INativeChartPlotter.java:10]()

### MatplotlibChartViewer
`MatplotlibChartViewer` [ui/org.omnetpp.scave/src/org/omnetpp/scave/python/MatplotlibChartViewer.java:46]() displays figures using Matplotlib. It embeds a `MatplotlibWidget` [ui/org.omnetpp.scave/src/org/omnetpp/scave/python/MatplotlibChartViewer.java:87](). The `widgetProvider` callback [ui/org.omnetpp.scave/src/org/omnetpp/scave/python/MatplotlibChartViewer.java:57]() allows the Python process to request an IDE widget for rendering via `getWidget()` [ui/org.omnetpp.scave/src/org/omnetpp/scave/python/MatplotlibChartViewer.java:71](). The `runPythonScript` method [ui/org.omnetpp.scave/src/org/omnetpp/scave/python/MatplotlibChartViewer.java:90]() acquires a Python process, sets the `IPlotWidgetProvider` and `IPlotWarningAnnotator` on its entry point [ui/org.omnetpp.scave/src/org/omnetpp/scave/python/MatplotlibChartViewer.java:115-116](), and then executes the script. It also attempts to restore axis limits and the active action after the script runs [ui/org.omnetpp.scave/src/org/omnetpp/scave/python/MatplotlibChartViewer.java:136-155]().

Sources: [ui/org.omnetpp.scave/src/org/omnetpp/scave/python/MatplotlibChartViewer.java:46-155]()

## Python Process Management

`PythonProcessPool` [ui/org.omnetpp.scave.pychart/src/org/omnetpp/scave/pychart/PythonProcessPool.java:28]() maintains pre-started Python processes to eliminate the overhead of interpreter startup.

**Key Components:**
*   `availableProcesses`: A list of ready `PythonProcess` instances [ui/org.omnetpp.scave.pychart/src/org/omnetpp/scave/pychart/PythonProcessPool.java:33]().
*   `launcherThread`: Background thread that refills the pool when a process is consumed [ui/org.omnetpp.scave.pychart/src/org/omnetpp/scave/pychart/PythonProcessPool.java:34]().
*   `PythonProcess`: Wraps the OS process and Py4J gateway. It includes a `PythonOutputMonitoringThread` [ui/org.omnetpp.scave.pychart/src/org/omnetpp/scave/pychart/PythonOutputMonitoringThread.java:28]() to capture and redirect Python's stdout/stderr to the Eclipse Console.

Sources: [ui/org.omnetpp.scave.pychart/src/org/omnetpp/scave/pychart/PythonProcessPool.java:28-34](), [ui/org.omnetpp.scave/src/org/omnetpp/scave/editors/ScaveEditor.java:164](), [ui/org.omnetpp.scave.pychart/src/org/omnetpp/scave/pychart/PythonOutputMonitoringThread.java:28]()

---

# Page: Python Analysis Tools (opp_charttool)

# Python Analysis Tools (opp_charttool)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [doc/src/manual/appendix-chart-api.tex](doc/src/manual/appendix-chart-api.tex)
- [doc/src/manual/tools/extract_chart_api.py](doc/src/manual/tools/extract_chart_api.py)
- [misc/gdb/gdbinit](misc/gdb/gdbinit)
- [misc/gdb/gdbinit.py](misc/gdb/gdbinit.py)
- [misc/gdb/libstdcxx/v6/printers.py](misc/gdb/libstdcxx/v6/printers.py)
- [misc/gdb/omnetpp/__init__.py](misc/gdb/omnetpp/__init__.py)
- [misc/gdb/omnetpp/printers.py](misc/gdb/omnetpp/printers.py)
- [python/omnetpp/llmtool/__init__.py](python/omnetpp/llmtool/__init__.py)
- [python/omnetpp/llmtool/__main__.py](python/omnetpp/llmtool/__main__.py)
- [python/omnetpp/llmtool/cpp-coding-guidelines.txt](python/omnetpp/llmtool/cpp-coding-guidelines.txt)
- [python/omnetpp/llmtool/cpp-improve.txt](python/omnetpp/llmtool/cpp-improve.txt)
- [python/omnetpp/llmtool/llmtool.py](python/omnetpp/llmtool/llmtool.py)
- [python/omnetpp/llmtool/patch-format.txt](python/omnetpp/llmtool/patch-format.txt)
- [python/omnetpp/scave/_version.py](python/omnetpp/scave/_version.py)
- [python/omnetpp/scave/analysis.py](python/omnetpp/scave/analysis.py)
- [python/omnetpp/scave/chart.py](python/omnetpp/scave/chart.py)
- [python/omnetpp/scave/charttemplate.py](python/omnetpp/scave/charttemplate.py)
- [python/omnetpp/scave/ideplot.py](python/omnetpp/scave/ideplot.py)
- [python/omnetpp/scave/impl/chart_charttool.py](python/omnetpp/scave/impl/chart_charttool.py)
- [python/omnetpp/scave/impl/ideplot_matplotlib.py](python/omnetpp/scave/impl/ideplot_matplotlib.py)
- [python/omnetpp/scave/plot.py](python/omnetpp/scave/plot.py)
- [python/omnetpp/scave/results.py](python/omnetpp/scave/results.py)
- [python/omnetpp/scave/utils.py](python/omnetpp/scave/utils.py)
- [python/omnetpp/scave/vectorops.py](python/omnetpp/scave/vectorops.py)
- [python/requirements.txt](python/requirements.txt)
- [releng/misc/tag-changelogs](releng/misc/tag-changelogs)
- [releng/misc/update-changelogs](releng/misc/update-changelogs)
- [src/utils/opp_charttool](src/utils/opp_charttool)
- [test/scave/analysis/anf_from_templates.py](test/scave/analysis/anf_from_templates.py)
- [test/scave/analysis/runtest](test/scave/analysis/runtest)
- [test/scave/charttemplates/generate_test.py](test/scave/charttemplates/generate_test.py)
- [test/scave/charttemplates/runtest](test/scave/charttemplates/runtest)
- [test/scave/charttemplates/testlib.py](test/scave/charttemplates/testlib.py)
- [ui/org.omnetpp.scave.pychart/python/omnetpp/scave/impl_ide/chart.py](ui/org.omnetpp.scave.pychart/python/omnetpp/scave/impl_ide/chart.py)
- [ui/org.omnetpp.scave.pychart/python/omnetpp/scave/impl_ide/results.py](ui/org.omnetpp.scave.pychart/python/omnetpp/scave/impl_ide/results.py)
- [ui/org.omnetpp.scave.pychart/src/org/omnetpp/scave/pychart/IChartProvider.java](ui/org.omnetpp.scave.pychart/src/org/omnetpp/scave/pychart/IChartProvider.java)
- [ui/org.omnetpp.scave.templates/charttemplates/3dchart_itervars.py](ui/org.omnetpp.scave.templates/charttemplates/3dchart_itervars.py)
- [ui/org.omnetpp.scave.templates/charttemplates/barchart.py](ui/org.omnetpp.scave.templates/charttemplates/barchart.py)
- [ui/org.omnetpp.scave.templates/charttemplates/boxwhiskers.py](ui/org.omnetpp.scave.templates/charttemplates/boxwhiskers.py)
- [ui/org.omnetpp.scave.templates/charttemplates/histogramchart.py](ui/org.omnetpp.scave.templates/charttemplates/histogramchart.py)
- [ui/org.omnetpp.scave.templates/charttemplates/histogramchart_vectors.py](ui/org.omnetpp.scave.templates/charttemplates/histogramchart_vectors.py)
- [ui/org.omnetpp.scave.templates/charttemplates/linechart.py](ui/org.omnetpp.scave.templates/charttemplates/linechart.py)
- [ui/org.omnetpp.scave.templates/charttemplates/linechart_legacy.py](ui/org.omnetpp.scave.templates/charttemplates/linechart_legacy.py)
- [ui/org.omnetpp.scave.templates/charttemplates/linechart_separate.py](ui/org.omnetpp.scave.templates/charttemplates/linechart_separate.py)
- [ui/org.omnetpp.scave.templates/charttemplates/linechart_separate_mpl.properties](ui/org.omnetpp.scave.templates/charttemplates/linechart_separate_mpl.properties)
- [ui/org.omnetpp.scave.templates/charttemplates/lines_separate.xswt](ui/org.omnetpp.scave.templates/charttemplates/lines_separate.xswt)
- [ui/org.omnetpp.scave.templates/charttemplates/old/scatterchart.py](ui/org.omnetpp.scave.templates/charttemplates/old/scatterchart.py)
- [ui/org.omnetpp.scave.templates/charttemplates/scatterchart_itervars.py](ui/org.omnetpp.scave.templates/charttemplates/scatterchart_itervars.py)
- [ui/org.omnetpp.scave.templates/charttemplates/scatterchart_legacy.py](ui/org.omnetpp.scave.templates/charttemplates/scatterchart_legacy.py)
- [ui/org.omnetpp.scave/src/org/omnetpp/scave/assist/LegendFormatStringContentProposalProvider.java](ui/org.omnetpp.scave/src/org/omnetpp/scave/assist/LegendFormatStringContentProposalProvider.java)
- [ui/org.omnetpp.scave/src/org/omnetpp/scave/editors/ChartProvider.java](ui/org.omnetpp.scave/src/org/omnetpp/scave/editors/ChartProvider.java)

</details>



This document describes the Python-based command-line analysis tools in OMNeT++, centered around `opp_charttool`. These tools enable batch processing, automation, and scripting of chart generation and data export from simulation results. For the Eclipse-based interactive analysis IDE, see page 6.2.

## Overview of opp_charttool

The `opp_charttool` utility is a command-line tool for processing OMNeT++ Analysis (`.anf`) files outside the IDE [src/utils/opp_charttool:4-5](). It can execute chart scripts, export images, and export data files in batch mode or as part of automated workflows.

**opp_charttool Architecture**

```mermaid
graph TB
    subgraph "Command-Line Interface"
        CHARTTOOL["opp_charttool<br/>src/utils/opp_charttool"]
        ARGS["Command-Line Arguments"]
    end

    subgraph "Analysis File Processing"
        ANALYSIS["Analysis class<br/>python/omnetpp/scave/analysis.py"]
        ANF["Analysis (.anf) Files"]
        CHART["Chart objects"]
        WORKSPACE["Workspace class<br/>python/omnetpp/scave/analysis.py"]
    end

    subgraph "Chart Template System"
        TEMPLATES["ChartTemplate class<br/>python/omnetpp/scave/charttemplate.py"]
        TEMPLATE_FILES[".properties files<br/>.py script files<br/>.xswt dialog files"]
    end

    subgraph "Chart Script Execution"
        SCRIPT_EXEC["exec() in context"]
        CHART_MODULE["omnetpp.scave.chart<br/>impl/chart_charttool.py"]
        RESULTS_MODULE["omnetpp.scave.results<br/>impl/results_nativemodule.py"]
        UTILS_MODULE["omnetpp.scave.utils"]
        VECTOROPS_MODULE["omnetpp.scave.vectorops"]
        IDEPLOT_MODULE["omnetpp.scave.ideplot"]
    end

    subgraph "Plotting Backends"
        MPL["matplotlib"]
        IDEPLOT_MPL["ideplot_matplotlib.py<br/>(native chart emulation)"]
    end

    subgraph "Output"
        IMAGE["Image Files<br/>(png, svg, pdf)"]
        DATA["Data Files<br/>(csv, json)"]
    end

    ARGS --> CHARTTOOL
    CHARTTOOL --> ANALYSIS
    ANALYSIS --> ANF
    ANALYSIS --> CHART
    ANALYSIS --> WORKSPACE

    CHARTTOOL --> TEMPLATES
    TEMPLATES --> TEMPLATE_FILES

    CHART --> SCRIPT_EXEC
    SCRIPT_EXEC --> CHART_MODULE
    SCRIPT_EXEC --> RESULTS_MODULE
    SCRIPT_EXEC --> UTILS_MODULE
    SCRIPT_EXEC --> VECTOROPS_MODULE
    SCRIPT_EXEC --> IDEPLOT_MODULE

    UTILS_MODULE --> MPL
    UTILS_MODULE --> IDEPLOT_MPL
    IDEPLOT_MPL --> MPL

    SCRIPT_EXEC --> IMAGE
    SCRIPT_EXEC --> DATA
```

**Key Capabilities:**

- **Chart execution**: Run chart scripts defined in `.anf` files [src/utils/opp_charttool:55-57]().
- **Image export**: Export charts as PNG, SVG, PDF, or other formats [src/utils/opp_charttool:58-66]().
- **Data export**: Export underlying data as CSV or JSON [src/utils/opp_charttool:67-71]().
- **Template listing**: View available chart templates [src/utils/opp_charttool:72-75]().
- **Batch processing**: Process multiple charts in a single invocation [src/utils/opp_charttool:43-45]().
- **Workspace resolution**: Automatically resolve Eclipse workspace paths [python/omnetpp/scave/analysis.py:128-146]().

Sources: [src/utils/opp_charttool:1-25](), [python/omnetpp/scave/analysis.py:1-6]()

## Command-Line Usage

The `opp_charttool` command supports several subcommands defined in the `parse_command_line` function [src/utils/opp_charttool:26-92]().

### Basic Command Syntax

```bash
opp_charttool COMMAND [OPTIONS] anf_file [chart_selections...]
```

### Available Commands

| Command | Purpose |
|---------|---------|
| `info` | Display information about the analysis file and its charts (default) [src/utils/opp_charttool:47-47](). |
| `run` | Execute one or more chart scripts interactively [src/utils/opp_charttool:55-57](). |
| `imageexport` | Export charts as image files [src/utils/opp_charttool:58-66](). |
| `dataexport` | Export chart data files [src/utils/opp_charttool:67-71](). |
| `templates` | List available chart templates [src/utils/opp_charttool:72-75](). |

**Command Details**

```mermaid
graph LR
    subgraph "opp_charttool Commands"
        INFO["info<br/>(default command)"]
        RUN["run"]
        IMGEXP["imageexport"]
        DATAEXP["dataexport"]
        TMPL["templates"]
    end

    subgraph "Actions"
        LIST["List charts in .anf"]
        EXECUTE["Execute chart script"]
        SHOW["Show matplotlib window"]
        SAVE_IMG["Save image file"]
        SAVE_DATA["Save data file"]
        LIST_TMPL["List chart templates"]
    end

    INFO --> LIST
    RUN --> EXECUTE
    RUN --> SHOW
    IMGEXP --> EXECUTE
    IMGEXP --> SAVE_IMG
    DATAEXP --> EXECUTE
    DATAEXP --> SAVE_DATA
    TMPL --> LIST_TMPL
```

### Chart Selection

Charts can be selected by index (`-i`), name substring (`-n`), or positional arguments [src/utils/opp_charttool:43-45]():

```bash
# Select by index
opp_charttool run analysis.anf -i 1,3,6-10

# Select by name substring
opp_charttool run analysis.anf -n "throughput"

# Multiple selections (positional arguments)
opp_charttool run analysis.anf 1,3 "throughput" "delay"
```

Sources: [src/utils/opp_charttool:121-123]()

## The Analysis Module

The `omnetpp.scave.analysis` module provides classes for reading, writing, and editing OMNeT++ Analysis (`.anf`) files [python/omnetpp/scave/analysis.py:1-6]().

### Core Classes

**Analysis Module Class Hierarchy**

```mermaid
graph TD
    subgraph "Analysis File Structure"
        ANALYSIS["Analysis<br/>inputs: list<br/>root_folder: Folder"]
        FOLDER["Folder<br/>id: str<br/>name: str<br/>items: list"]
        CHART["Chart<br/>id: str<br/>name: str<br/>type: str<br/>script: str<br/>properties: dict"]
        DIALOGPAGE["DialogPage<br/>id: str<br/>label: str<br/>content: str"]
    end

    subgraph "Workspace Support"
        WORKSPACE["Workspace<br/>workspace_dir: str<br/>project_locations: dict"]
    end

    ANALYSIS -->|"contains"| FOLDER
    FOLDER -->|"contains"| CHART
    FOLDER -->|"contains"| FOLDER
    CHART -->|"has"| DIALOGPAGE
    ANALYSIS -->|"uses"| WORKSPACE
```

### Analysis Class

The `Analysis` class represents the contents of an `.anf` file [python/omnetpp/scave/analysis.py:289-293]().

| Attribute/Method | Description |
|------------------|-------------|
| `inputs` | List of workspace-relative input file patterns [python/omnetpp/scave/analysis.py:292](). |
| `root_folder` | Root `Folder` containing charts and subfolders [python/omnetpp/scave/analysis.py:293](). |
| `from_anf_file(filename)` | Static method to load an analysis from XML [python/omnetpp/scave/analysis.py:302-355](). |
| `to_anf_file(filename)` | Save the analysis back to XML [python/omnetpp/scave/analysis.py:357-376](). |
| `collect_charts(folder=None)` | Returns a flat list of all charts [python/omnetpp/scave/analysis.py:382-393](). |
| `run_chart(chart, wd, ...)` | Executes a chart script in a prepared environment [python/omnetpp/scave/analysis.py:408-468](). |

Sources: [python/omnetpp/scave/analysis.py:289-468]()

### Chart and Folder Classes

The `Chart` class represents an individual chart [python/omnetpp/scave/analysis.py:62-81](), while `Folder` provides hierarchical organization [python/omnetpp/scave/analysis.py:86-93]().

| Attribute | Description |
|-----------|-------------|
| `Chart.type` | "MATPLOTLIB", "BAR", "LINE", or "HISTOGRAM" [python/omnetpp/scave/analysis.py:70](). |
| `Chart.script` | The Python script to be executed [python/omnetpp/scave/analysis.py:77](). |
| `Chart.properties` | Key-value pairs passed to the script [python/omnetpp/scave/analysis.py:79](). |
| `Folder.items` | List of child `Chart` or `Folder` objects [python/omnetpp/scave/analysis.py:93](). |

Sources: [python/omnetpp/scave/analysis.py:62-102]()

## Result Analysis Package (omnetpp.scave)

The `omnetpp.scave` package contains the core Python API for accessing simulation results.

### Results Module (results.py)

Provides access to simulation results loaded from `.sca` and `.vec` files [python/omnetpp/scave/results.py:1-4](). It supports both stateful (configured via `set_inputs`) and stateless (using `read_result_files`) modes [python/omnetpp/scave/results.py:22-37]().

**Data Transfer (IDE vs CLI):**
Inside the IDE, data is transferred from the Java `ResultsProvider` to Python via Shared Memory (SHM) and Pickling [ui/org.omnetpp.scave.pychart/python/omnetpp/scave/impl_ide/results.py:12-35](). The `ResultsProvider` class in Java orchestrates this [ui/org.omnetpp.scave/src/org/omnetpp/scave/editors/ChartProvider.java:37-52](). It uses `ResultsPickler` (C++) to generate the data [ui/org.omnetpp.scave/src/org/omnetpp/scave/editors/ChartProvider.java:49](). In `opp_charttool`, the `results_nativemodule` handles loading directly from files [python/omnetpp/scave/analysis.py:17]().

**Key Functions:**
- `get_scalars(filter_or_dataframe, ...)`: Returns scalars in a Pandas DataFrame [python/omnetpp/scave/results.py:246-261]().
- `get_vectors(filter_or_dataframe, ...)`: Returns vectors with `vectime` and `vecvalue` arrays [python/omnetpp/scave/results.py:313-328]().
- `get_histograms(filter_or_dataframe, ...)`: Returns histograms with `binedges` and `binvalues` [python/omnetpp/scave/results.py:348-363]().

Sources: [python/omnetpp/scave/results.py:1-4](), [ui/org.omnetpp.scave.pychart/python/omnetpp/scave/impl_ide/results.py:12-35](), [ui/org.omnetpp.scave/src/org/omnetpp/scave/editors/ChartProvider.java:37-52]()

### Chart Module (chart.py)

The `omnetpp.scave.chart` module provides functions for interacting with the chart environment, such as retrieving chart properties and reporting errors.

**Key Functions:**
- `get_properties()`: Returns a dictionary of chart properties [python/omnetpp/scave/chart.py:31-36]().
- `set_properties(props)`: Sets chart properties [python/omnetpp/scave/chart.py:38-41]().
- `set_chart_name(name)`: Sets the chart's display name [python/omnetpp/scave/chart.py:43-46]().
- `set_chart_type(type)`: Sets the chart's type [python/omnetpp/scave/chart.py:48-51]().
- `ChartScriptError`: An exception class for errors originating from chart scripts [python/omnetpp/scave/chart.py:53-56]().

Sources: [python/omnetpp/scave/chart.py:1-56]()

### Utils Module (utils.py)

Contains high-level functions for plotting and data manipulation [python/omnetpp/scave/utils.py:1-17]().

**Standard Workflow Functions:**
- `preconfigure_plot(props)`: Sets up titles and axes based on properties [python/omnetpp/scave/utils.py:11]().
- `postconfigure_plot(props)`: Finalizes styling and legends [python/omnetpp/scave/utils.py:12]().
- `export_image_if_needed(props)`: Triggered by `imageexport` command [python/omnetpp/scave/utils.py:15]().
- `export_data_if_needed(df, props)`: Triggered by `dataexport` command [python/omnetpp/scave/utils.py:16]().

Sources: [python/omnetpp/scave/utils.py:1-17]()

## Vector Operations

The `omnetpp.scave.vectorops` module allows applying transformations to output vectors [python/omnetpp/scave/vectorops.py:1-6]().

**Registration and Usage:**
Operations are registered using the `@vector_operation` decorator [python/omnetpp/scave/vectorops.py:103-134](). They can be applied sequentially to a DataFrame using `perform_vector_ops(df, operations)` [python/omnetpp/scave/vectorops.py:76-79]().

**Common Operations:**
- `aggregate(df, function)`: Combines multiple vectors using 'sum', 'average', etc [python/omnetpp/scave/vectorops.py:149-155]().
- `movingavg(r, alpha)`: Applies exponential moving average [python/omnetpp/scave/vectorops.py:465-470]().
- `crop(r, t1, t2)`: Limits vector to a specific time range [python/omnetpp/scave/vectorops.py:377-381]().

Sources: [python/omnetpp/scave/vectorops.py:1-68]()

## Native Chart Emulation

When running in `opp_charttool`, native IDE charts (Bar, Line, Histogram) are emulated using Matplotlib via the `omnetpp.scave.ideplot` module [python/omnetpp/scave/ideplot.py:1-15](). The `omnetpp.scave.plot` module is a deprecated alias for `omnetpp.scave.ideplot` [python/omnetpp/scave/plot.py:1-9]().

**Emulation Logic:**
The `ideplot` module detects the environment using the `WITHIN_OMNETPP_IDE` environment variable [python/omnetpp/scave/chart.py:25](). If not in the IDE, it imports `omnetpp.scave.impl.ideplot_matplotlib` which maps native calls (like `plot()`, `bar()`, `hist()`) to standard `matplotlib.pyplot` commands [python/omnetpp/scave/ideplot.py:28]().

Sources: [python/omnetpp/scave/ideplot.py:1-40](), [python/omnetpp/scave/chart.py:58-62](), [python/omnetpp/scave/plot.py:1-9]()

## Chart Templates

Chart templates define reusable chart configurations, including the Python script, properties, and dialog pages. The `omnetpp.scave.charttemplate` module handles loading and managing these templates [python/omnetpp/scave/charttemplate.py:1-6]().

**Template Structure:**
A chart template typically consists of:
- A `.properties` file: Defines metadata and default property values.
- A `.py` script file: The Python code for generating the chart (e.g., [ui/org.omnetpp.scave.templates/charttemplates/barchart.py]()).
- An optional `.xswt` file: Describes the UI for the chart properties dialog in the IDE.

**Key Functions:**
- `load_chart_templates(dirs=None)`: Loads templates from specified directories or default locations [python/omnetpp/scave/charttemplate.py:10-13]().
- `get_chart_template_locations()`: Returns default template search paths [python/omnetpp/scave/charttemplate.py:15-18]().
- `ChartTemplate.create_chart(name, props)`: Creates a `Chart` object from the template, applying given properties [python/omnetpp/scave/charttemplate.py:100-106]().

Sources: [python/omnetpp/scave/charttemplate.py:1-6](), [ui/org.omnetpp.scave.templates/charttemplates/barchart.py:1-34]()

## Chart Script Environment

**Chart Script Execution Context**

```mermaid
graph TB
    subgraph "Chart Script Execution"
        EXEC["exec(chart.script)"]
    end

    subgraph "Module State (set by opp_charttool)"
        CHART_STATE["chart module state<br/>impl/chart_charttool.py"]
        RESULTS_STATE["results module state<br/>impl/results_nativemodule.py"]
    end

    subgraph "State Variables"
        CHART_PROPS["chart.properties<br/>(dict)"]
        CHART_NAME["chart.name<br/>(str)"]
        CHART_TYPE["chart.chart_type<br/>(str)"]
        INPUTS["results.inputs<br/>(list of file patterns)"]
    end

    subgraph "Available in Script"
        IMPORT["from omnetpp.scave import chart, results, utils, ideplot, vectorops"]
        GET_PROPS["chart.get_properties()"]
        GET_RESULTS["results.get_scalars(filter)"]
        PLOT["utils.plot_bars(df, props)"]
        VECTOR_OPS["vectorops.aggregate(df, 'average')"]
        IDEPLOT_CALLS["ideplot.plot()"]
    end

    EXEC --> CHART_STATE
    EXEC --> RESULTS_STATE

    CHART_STATE --> CHART_PROPS
    CHART_STATE --> CHART_NAME
    CHART_STATE --> CHART_TYPE

    RESULTS_STATE --> INPUTS

    IMPORT --> GET_PROPS
    IMPORT --> GET_RESULTS
    IMPORT --> PLOT
    IMPORT --> VECTOR_OPS
    IMPORT --> IDEPLOT_CALLS

    GET_PROPS --> CHART_PROPS
    GET_RESULTS --> INPUTS
```

The execution environment is initialized in `Analysis.run_chart()` [python/omnetpp/scave/analysis.py:408-468](). It sets up:
1. **Working Directory**: The directory of the `.anf` file [python/omnetpp/scave/analysis.py:429]().
2. **Inputs**: The result files are resolved and passed to `results_module.set_inputs()` [python/omnetpp/scave/analysis.py:440]().
3. **Properties**: The `chart_module` is populated with the chart's specific property dictionary [python/omnetpp/scave/analysis.py:443]().

Sources: [python/omnetpp/scave/analysis.py:408-468](), [python/omnetpp/scave/chart.py:31-36]()

## Python NED Utilities and LLM Tool

OMNeT++ includes several Python utilities for NED file manipulation and an LLM-based tool for code improvement.

- **NED Utilities**: Found in `python/omnetpp/ned/`, these include `ned.py` for NED loading, `nedast.py` for AST manipulation, and `nedlinter.py` for style checking.
- **LLM Tool**: The `llmtool` [python/omnetpp/llmtool/llmtool.py:1-10]() provides a CLI interface to leverage Large Language Models for tasks like C++ code improvement [python/omnetpp/llmtool/cpp-improve.txt:1-5]() and adhering to coding guidelines [python/omnetpp/llmtool/cpp-coding-guidelines.txt:1-10](). The main entry point is `python/omnetpp/llmtool/__main__.py`().
- **Interactive Shell**: The `opp_python_repl` utility provides an interactive Python shell pre-configured with the `omnetpp.scave` environment for exploring simulation results.

Sources: [python/omnetpp/llmtool/llmtool.py:1-10](), [python/omnetpp/llmtool/cpp-improve.txt:1-5](), [python/omnetpp/llmtool/cpp-coding-guidelines.txt:1-10](), [python/omnetpp/llmtool/__main__.py]()

## Summary of Subcommands

### Info Command
Lists the inputs and charts contained in the `.anf` file [src/utils/opp_charttool:107-120]().

### Run Command
Executes the chart scripts. If `--no-show` is not provided, it calls `plt.show()` after each script [src/utils/opp_charttool:223-228]().

### Export Commands (Image and Data)
Uses `utils.export_image_if_needed()` and `utils.export_data_if_needed()` inside the chart scripts. `opp_charttool` sets the appropriate properties (e.g., `is_export`, `export_filename`) before execution [src/utils/opp_charttool:192-212]().

Sources: [src/utils/opp_charttool:55-71](), [python/omnetpp/scave/utils.py:14-17]()

---

# Page: Chart Types and Export Workflow

# Chart Types and Export Workflow

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [doc/src/userguide/pictures/CPP-ConfigureProject3.png](doc/src/userguide/pictures/CPP-ConfigureProject3.png)
- [python/omnetpp/scave/delta_measurement.py](python/omnetpp/scave/delta_measurement.py)
- [ui/org.omnetpp.common.core/src/org/omnetpp/common/ui/FocusManager.java](ui/org.omnetpp.common.core/src/org/omnetpp/common/ui/FocusManager.java)
- [ui/org.omnetpp.common.core/src/org/omnetpp/common/ui/HelpLink.java](ui/org.omnetpp.common.core/src/org/omnetpp/common/ui/HelpLink.java)
- [ui/org.omnetpp.common.core/src/org/omnetpp/common/ui/IHasFocusManager.java](ui/org.omnetpp.common.core/src/org/omnetpp/common/ui/IHasFocusManager.java)
- [ui/org.omnetpp.common.core/src/org/omnetpp/common/ui/MultiPageEditorPartExt.java](ui/org.omnetpp.common.core/src/org/omnetpp/common/ui/MultiPageEditorPartExt.java)
- [ui/org.omnetpp.common.core/src/org/omnetpp/common/util/XmlUtils.java](ui/org.omnetpp.common.core/src/org/omnetpp/common/util/XmlUtils.java)
- [ui/org.omnetpp.common/src/org/omnetpp/common/ConfigurationPreferenceInitializer.java](ui/org.omnetpp.common/src/org/omnetpp/common/ConfigurationPreferenceInitializer.java)
- [ui/org.omnetpp.common/src/org/omnetpp/common/canvas/CachingCanvas.java](ui/org.omnetpp.common/src/org/omnetpp/common/canvas/CachingCanvas.java)
- [ui/org.omnetpp.common/src/org/omnetpp/common/properties/MergedPropertySource.java](ui/org.omnetpp.common/src/org/omnetpp/common/properties/MergedPropertySource.java)
- [ui/org.omnetpp.common/src/org/omnetpp/common/ui/SWTFactory.java](ui/org.omnetpp.common/src/org/omnetpp/common/ui/SWTFactory.java)
- [ui/org.omnetpp.common/src/org/omnetpp/common/util/GraphicsUtils.java](ui/org.omnetpp.common/src/org/omnetpp/common/util/GraphicsUtils.java)
- [ui/org.omnetpp.common/src/org/omnetpp/common/wizard/support/InfoLink.java](ui/org.omnetpp.common/src/org/omnetpp/common/wizard/support/InfoLink.java)
- [ui/org.omnetpp.ned.editor/src/org/omnetpp/ned/editor/graph/properties/util/MergedPropertySource.java](ui/org.omnetpp.ned.editor/src/org/omnetpp/ned/editor/graph/properties/util/MergedPropertySource.java)
- [ui/org.omnetpp.scave.model/src/org/omnetpp/scave/model/Analysis.java](ui/org.omnetpp.scave.model/src/org/omnetpp/scave/model/Analysis.java)
- [ui/org.omnetpp.scave.model/src/org/omnetpp/scave/model/AnalysisItem.java](ui/org.omnetpp.scave.model/src/org/omnetpp/scave/model/AnalysisItem.java)
- [ui/org.omnetpp.scave.model/src/org/omnetpp/scave/model/Chart.java](ui/org.omnetpp.scave.model/src/org/omnetpp/scave/model/Chart.java)
- [ui/org.omnetpp.scave.model/src/org/omnetpp/scave/model/ChartTemplate.java](ui/org.omnetpp.scave.model/src/org/omnetpp/scave/model/ChartTemplate.java)
- [ui/org.omnetpp.scave.model/src/org/omnetpp/scave/model/Folder.java](ui/org.omnetpp.scave.model/src/org/omnetpp/scave/model/Folder.java)
- [ui/org.omnetpp.scave.model/src/org/omnetpp/scave/model/commands/AddChartCommand.java](ui/org.omnetpp.scave.model/src/org/omnetpp/scave/model/commands/AddChartCommand.java)
- [ui/org.omnetpp.scave.model/src/org/omnetpp/scave/model/commands/MoveItemsWithinParentCommand.java](ui/org.omnetpp.scave.model/src/org/omnetpp/scave/model/commands/MoveItemsWithinParentCommand.java)
- [ui/org.omnetpp.scave.model/src/org/omnetpp/scave/model/commands/RemoveChartCommand.java](ui/org.omnetpp.scave.model/src/org/omnetpp/scave/model/commands/RemoveChartCommand.java)
- [ui/org.omnetpp.scave.model/src/org/omnetpp/scave/model/commands/SetChartContentsCommand.java](ui/org.omnetpp.scave.model/src/org/omnetpp/scave/model/commands/SetChartContentsCommand.java)
- [ui/org.omnetpp.scave.templates/charttemplates/input_vectors.xswt](ui/org.omnetpp.scave.templates/charttemplates/input_vectors.xswt)
- [ui/org.omnetpp.scave/icons/full/etool16/copyimage.png](ui/org.omnetpp.scave/icons/full/etool16/copyimage.png)
- [ui/org.omnetpp.scave/icons/full/etool16/formatnumbers.png](ui/org.omnetpp.scave/icons/full/etool16/formatnumbers.png)
- [ui/org.omnetpp.scave/icons/full/etool16/saveimage.png](ui/org.omnetpp.scave/icons/full/etool16/saveimage.png)
- [ui/org.omnetpp.scave/icons/full/obj/chart.png](ui/org.omnetpp.scave/icons/full/obj/chart.png)
- [ui/org.omnetpp.scave/plugin.xml](ui/org.omnetpp.scave/plugin.xml)
- [ui/org.omnetpp.scave/src/org/omnetpp/scave/AnalysisLoader.java](ui/org.omnetpp.scave/src/org/omnetpp/scave/AnalysisLoader.java)
- [ui/org.omnetpp.scave/src/org/omnetpp/scave/AnalysisSaver.java](ui/org.omnetpp.scave/src/org/omnetpp/scave/AnalysisSaver.java)
- [ui/org.omnetpp.scave/src/org/omnetpp/scave/LegacyAnalysisLoader.java](ui/org.omnetpp.scave/src/org/omnetpp/scave/LegacyAnalysisLoader.java)
- [ui/org.omnetpp.scave/src/org/omnetpp/scave/ScaveImages.java](ui/org.omnetpp.scave/src/org/omnetpp/scave/ScaveImages.java)
- [ui/org.omnetpp.scave/src/org/omnetpp/scave/actions/ClosePageAction.java](ui/org.omnetpp.scave/src/org/omnetpp/scave/actions/ClosePageAction.java)
- [ui/org.omnetpp.scave/src/org/omnetpp/scave/actions/ConfigureChartAction.java](ui/org.omnetpp.scave/src/org/omnetpp/scave/actions/ConfigureChartAction.java)
- [ui/org.omnetpp.scave/src/org/omnetpp/scave/actions/CopyImageToClipboardAction.java](ui/org.omnetpp.scave/src/org/omnetpp/scave/actions/CopyImageToClipboardAction.java)
- [ui/org.omnetpp.scave/src/org/omnetpp/scave/actions/CreateTempChartFromGalleryAction.java](ui/org.omnetpp.scave/src/org/omnetpp/scave/actions/CreateTempChartFromGalleryAction.java)
- [ui/org.omnetpp.scave/src/org/omnetpp/scave/actions/ExportChartAction.java](ui/org.omnetpp.scave/src/org/omnetpp/scave/actions/ExportChartAction.java)
- [ui/org.omnetpp.scave/src/org/omnetpp/scave/actions/ExportChartsAction.java](ui/org.omnetpp.scave/src/org/omnetpp/scave/actions/ExportChartsAction.java)
- [ui/org.omnetpp.scave/src/org/omnetpp/scave/actions/RefreshChartAction.java](ui/org.omnetpp.scave/src/org/omnetpp/scave/actions/RefreshChartAction.java)
- [ui/org.omnetpp.scave/src/org/omnetpp/scave/actions/RefreshResultFilesAction.java](ui/org.omnetpp.scave/src/org/omnetpp/scave/actions/RefreshResultFilesAction.java)
- [ui/org.omnetpp.scave/src/org/omnetpp/scave/actions/ReloadResultFilesAction.java](ui/org.omnetpp.scave/src/org/omnetpp/scave/actions/ReloadResultFilesAction.java)
- [ui/org.omnetpp.scave/src/org/omnetpp/scave/actions/ToggleAutoRefreshAction.java](ui/org.omnetpp.scave/src/org/omnetpp/scave/actions/ToggleAutoRefreshAction.java)
- [ui/org.omnetpp.scave/src/org/omnetpp/scave/actions/analysismodel/NewChartFromTemplateAction.java](ui/org.omnetpp.scave/src/org/omnetpp/scave/actions/analysismodel/NewChartFromTemplateAction.java)
- [ui/org.omnetpp.scave/src/org/omnetpp/scave/actions/analysismodel/NewChartFromTemplateGalleryAction.java](ui/org.omnetpp.scave/src/org/omnetpp/scave/actions/analysismodel/NewChartFromTemplateGalleryAction.java)
- [ui/org.omnetpp.scave/src/org/omnetpp/scave/actions/analysismodel/PasteAction.java](ui/org.omnetpp.scave/src/org/omnetpp/scave/actions/analysismodel/PasteAction.java)
- [ui/org.omnetpp.scave/src/org/omnetpp/scave/actions/ui/EnableQuantityFormatterAction.java](ui/org.omnetpp.scave/src/org/omnetpp/scave/actions/ui/EnableQuantityFormatterAction.java)
- [ui/org.omnetpp.scave/src/org/omnetpp/scave/actions/ui/OpenQuantityFormatterConfigurationDialogAction.java](ui/org.omnetpp.scave/src/org/omnetpp/scave/actions/ui/OpenQuantityFormatterConfigurationDialogAction.java)
- [ui/org.omnetpp.scave/src/org/omnetpp/scave/actions/ui/ToggleShowSourceAction.java](ui/org.omnetpp.scave/src/org/omnetpp/scave/actions/ui/ToggleShowSourceAction.java)
- [ui/org.omnetpp.scave/src/org/omnetpp/scave/assist/VectorOperationsContentProposalProvider.java](ui/org.omnetpp.scave/src/org/omnetpp/scave/assist/VectorOperationsContentProposalProvider.java)
- [ui/org.omnetpp.scave/src/org/omnetpp/scave/charting/BarPlot.java](ui/org.omnetpp.scave/src/org/omnetpp/scave/charting/BarPlot.java)
- [ui/org.omnetpp.scave/src/org/omnetpp/scave/charting/Bars.java](ui/org.omnetpp.scave/src/org/omnetpp/scave/charting/Bars.java)
- [ui/org.omnetpp.scave/src/org/omnetpp/scave/charting/CrossHair.java](ui/org.omnetpp.scave/src/org/omnetpp/scave/charting/CrossHair.java)
- [ui/org.omnetpp.scave/src/org/omnetpp/scave/charting/DeltaMeasurement.java](ui/org.omnetpp.scave/src/org/omnetpp/scave/charting/DeltaMeasurement.java)
- [ui/org.omnetpp.scave/src/org/omnetpp/scave/charting/DomainAxis.java](ui/org.omnetpp.scave/src/org/omnetpp/scave/charting/DomainAxis.java)
- [ui/org.omnetpp.scave/src/org/omnetpp/scave/charting/HistogramPlot.java](ui/org.omnetpp.scave/src/org/omnetpp/scave/charting/HistogramPlot.java)
- [ui/org.omnetpp.scave/src/org/omnetpp/scave/charting/Histograms.java](ui/org.omnetpp.scave/src/org/omnetpp/scave/charting/Histograms.java)
- [ui/org.omnetpp.scave/src/org/omnetpp/scave/charting/Legend.java](ui/org.omnetpp.scave/src/org/omnetpp/scave/charting/Legend.java)
- [ui/org.omnetpp.scave/src/org/omnetpp/scave/charting/LinePlot.java](ui/org.omnetpp.scave/src/org/omnetpp/scave/charting/LinePlot.java)
- [ui/org.omnetpp.scave/src/org/omnetpp/scave/charting/LinePlotSelection.java](ui/org.omnetpp.scave/src/org/omnetpp/scave/charting/LinePlotSelection.java)
- [ui/org.omnetpp.scave/src/org/omnetpp/scave/charting/LinearAxis.java](ui/org.omnetpp.scave/src/org/omnetpp/scave/charting/LinearAxis.java)
- [ui/org.omnetpp.scave/src/org/omnetpp/scave/charting/Lines.java](ui/org.omnetpp.scave/src/org/omnetpp/scave/charting/Lines.java)
- [ui/org.omnetpp.scave/src/org/omnetpp/scave/charting/PlotBase.java](ui/org.omnetpp.scave/src/org/omnetpp/scave/charting/PlotBase.java)
- [ui/org.omnetpp.scave/src/org/omnetpp/scave/charting/Title.java](ui/org.omnetpp.scave/src/org/omnetpp/scave/charting/Title.java)
- [ui/org.omnetpp.scave/src/org/omnetpp/scave/charting/dataset/IDataset.java](ui/org.omnetpp.scave/src/org/omnetpp/scave/charting/dataset/IDataset.java)
- [ui/org.omnetpp.scave/src/org/omnetpp/scave/charting/dataset/IGroupsSeriesDataset.java](ui/org.omnetpp.scave/src/org/omnetpp/scave/charting/dataset/IGroupsSeriesDataset.java)
- [ui/org.omnetpp.scave/src/org/omnetpp/scave/charting/dataset/IXYDataset.java](ui/org.omnetpp.scave/src/org/omnetpp/scave/charting/dataset/IXYDataset.java)
- [ui/org.omnetpp.scave/src/org/omnetpp/scave/charting/properties/PlotProperty.java](ui/org.omnetpp.scave/src/org/omnetpp/scave/charting/properties/PlotProperty.java)
- [ui/org.omnetpp.scave/src/org/omnetpp/scave/charttemplates/ChartTemplateRegistry.java](ui/org.omnetpp.scave/src/org/omnetpp/scave/charttemplates/ChartTemplateRegistry.java)
- [ui/org.omnetpp.scave/src/org/omnetpp/scave/editors/ui/ChartEditForm.java](ui/org.omnetpp.scave/src/org/omnetpp/scave/editors/ui/ChartEditForm.java)
- [ui/org.omnetpp.scave/src/org/omnetpp/scave/editors/ui/ChartTemplateGalleryDialog.java](ui/org.omnetpp.scave/src/org/omnetpp/scave/editors/ui/ChartTemplateGalleryDialog.java)
- [ui/org.omnetpp.scave/src/org/omnetpp/scave/editors/ui/ConfigureChartDialog.java](ui/org.omnetpp.scave/src/org/omnetpp/scave/editors/ui/ConfigureChartDialog.java)
- [ui/org.omnetpp.scave/src/org/omnetpp/scave/editors/ui/EditChartPagesDialog.java](ui/org.omnetpp.scave/src/org/omnetpp/scave/editors/ui/EditChartPagesDialog.java)
- [ui/org.omnetpp.scave/src/org/omnetpp/scave/editors/ui/ExportChartsDialog.java](ui/org.omnetpp.scave/src/org/omnetpp/scave/editors/ui/ExportChartsDialog.java)
- [ui/org.omnetpp.scave/src/org/omnetpp/scave/editors/ui/NewChartPageDialog.java](ui/org.omnetpp.scave/src/org/omnetpp/scave/editors/ui/NewChartPageDialog.java)
- [ui/org.omnetpp.scave/src/org/omnetpp/scave/editors/ui/QuantityFormatterOptionsConfigurationDialog.java](ui/org.omnetpp.scave/src/org/omnetpp/scave/editors/ui/QuantityFormatterOptionsConfigurationDialog.java)
- [ui/org.omnetpp.scave/src/org/omnetpp/scave/editors/ui/QuantityFormatterRegistry.java](ui/org.omnetpp.scave/src/org/omnetpp/scave/editors/ui/QuantityFormatterRegistry.java)
- [ui/org.omnetpp.scave/src/org/omnetpp/scave/editors/ui/QuantityFormatterUtils.java](ui/org.omnetpp.scave/src/org/omnetpp/scave/editors/ui/QuantityFormatterUtils.java)
- [ui/org.omnetpp.scave/src/org/omnetpp/scave/editors/ui/QuantityFormattingRule.java](ui/org.omnetpp.scave/src/org/omnetpp/scave/editors/ui/QuantityFormattingRule.java)
- [ui/org.omnetpp.scave/src/org/omnetpp/scave/jobs/ChartExport.java](ui/org.omnetpp.scave/src/org/omnetpp/scave/jobs/ChartExport.java)
- [ui/org.omnetpp.scave/src/org/omnetpp/scave/preferences/QuantityFormattersPreferencePage.java](ui/org.omnetpp.scave/src/org/omnetpp/scave/preferences/QuantityFormattersPreferencePage.java)
- [ui/org.omnetpp.scave/src/org/omnetpp/scave/python/GroupsSeriesDataset.java](ui/org.omnetpp.scave/src/org/omnetpp/scave/python/GroupsSeriesDataset.java)
- [ui/org.omnetpp.scave/src/org/omnetpp/scave/python/HistogramDataset.java](ui/org.omnetpp.scave/src/org/omnetpp/scave/python/HistogramDataset.java)
- [ui/org.omnetpp.scave/src/org/omnetpp/scave/python/XYDataset.java](ui/org.omnetpp.scave/src/org/omnetpp/scave/python/XYDataset.java)

</details>



This page documents the chart types available in the OMNeT++ Analysis Tool, the underlying script execution pipeline, and the workflow for configuring and exporting charts both in the IDE and via command-line tools.

## 1. Native vs. Matplotlib Charts

OMNeT++ supports two distinct rendering backends for visualizations: **Native Charts** (rendered using SWT/Draw2D for high performance with large datasets) and **Matplotlib Charts** (rendered using Python's Matplotlib library for publication-quality output).

### Native Chart Types
Native charts are implemented as Eclipse SWT widgets that perform direct drawing using the `org.eclipse.draw2d.Graphics` API. They are designed to handle millions of data points efficiently through caching and optimized coordinate mapping via `ICoordsMapping` [ui/org.omnetpp.scave/src/org/omnetpp/scave/charting/PlotBase.java:65-65](). They extend `ZoomableCachingCanvas` to provide smooth navigation over large virtual areas [ui/org.omnetpp.scave/src/org/omnetpp/scave/charting/PlotBase.java:65-65]().

| Chart Type | Implementation Class | Description |
|:-----------|:---------------------|:------------|
| **Line Plot** | `LinePlot` | Visualizes vectors (time series). Supports various draw styles (linear, steps, pins) and symbols via `LineProperties`. [ui/org.omnetpp.scave/src/org/omnetpp/scave/charting/LinePlot.java:81-106]() |
| **Bar Plot** | `BarPlot` | Visualizes scalars grouped by attributes. Supports grouped, stacked, and overlapping placements via `BarPlacement`. [ui/org.omnetpp.scave/src/org/omnetpp/scave/charting/BarPlot.java:60-82]() |
| **Histogram Plot** | `HistogramPlot` | Visualizes distribution data. Supports density and cumulative views via `HistogramProperties`. [ui/org.omnetpp.scave/src/org/omnetpp/scave/charting/HistogramPlot.java:57-90]() |

### Code Entity Mapping: Native Chart Hierarchy

Title: Native Charting Architecture
```mermaid
graph TD
    subgraph "Base Infrastructure"
        PB["PlotBase (ZoomableCachingCanvas)"]
        IV["IPlotViewer (Interface)"]
        CC["CachingCanvas"]
    end

    subgraph "Native Implementations"
        LP["LinePlot"]
        BP["BarPlot"]
        HP["HistogramPlot"]
    end

    subgraph "Components"
        LG["Legend"]
        CH["CrossHair"]
        AX["LinearAxis / DomainAxis"]
        TT["Tooltip"]
        BS["Bars / Lines / Histograms"]
    end

    CC --> PB
    IV -.-> PB
    PB --> LP
    PB --> BP
    PB --> HP

    LP --> LG
    LP --> CH
    LP --> AX
    LP --> BS
    BP --> AX
    BP --> TT
    BP --> BS
    HP --> AX
    HP --> TT
    HP --> BS
```
**Sources:** [ui/org.omnetpp.scave/src/org/omnetpp/scave/charting/PlotBase.java:65-84](), [ui/org.omnetpp.scave/src/org/omnetpp/scave/charting/LinePlot.java:81-115](), [ui/org.omnetpp.scave/src/org/omnetpp/scave/charting/BarPlot.java:60-91](), [ui/org.omnetpp.scave/src/org/omnetpp/scave/charting/HistogramPlot.java:57-90](), [ui/org.omnetpp.common/src/org/omnetpp/common/canvas/CachingCanvas.java:64-64]()

## 2. Chart Script Execution Pipeline

Every chart in an `.anf` file is defined by a Python script. The execution flow shares a common data transfer mechanism between the IDE and command-line tools like `opp_charttool`.

### Data Flow and Lifecycle

1.  **Script Trigger**: The user opens a chart in the IDE or runs `opp_charttool`.
2.  **Data Loading**: The script calls `omnetpp.scave.results` functions (e.g., `get_scalars()`). This triggers a C++ query via `ResultFileManager` [ui/org.omnetpp.scave/src/org/omnetpp/scave/editors/ui/ChartEditForm.java:65-65]().
3.  **Data Transfer**: Results are transferred to Python, often using shared memory for large vectors.
4.  **Plotting**:
    *   **Native**: The script calls plotting utilities like `utils.plot_bars()` [ui/org.omnetpp.scave.templates/charttemplates/barchart.py:29-29]() or `utils.plot_lines()` [ui/org.omnetpp.scave.templates/charttemplates/scatterchart_itervars.py:23-23](). This sends processed data back to Java where it is wrapped in an `IDataset` implementation like `XYDataset` [ui/org.omnetpp.scave/src/org/omnetpp/scave/python/XYDataset.java:75-75]() or `GroupsSeriesDataset` [ui/org.omnetpp.scave/src/org/omnetpp/scave/python/GroupsSeriesDataset.java:26-26]() and assigned to the native widget via `setDataset()` [ui/org.omnetpp.scave/src/org/omnetpp/scave/charting/PlotBase.java:152-158]().
    *   **Matplotlib**: The script uses standard `plt.plot()` calls. The resulting image is captured and displayed in a `MatplotlibChartViewer`.

**Sources:** [ui/org.omnetpp.scave/src/org/omnetpp/scave/python/XYDataset.java:75-75](), [ui/org.omnetpp.scave/src/org/omnetpp/scave/charting/PlotBase.java:152-158](), [ui/org.omnetpp.scave.templates/charttemplates/barchart.py:1-34](), [ui/org.omnetpp.scave.templates/charttemplates/scatterchart_itervars.py:1-37](), [ui/org.omnetpp.scave/src/org/omnetpp/scave/editors/ui/ChartEditForm.java:65-65]()

## 3. Chart Template Registry and UI

Charts are instantiated from **Templates**, which define the initial script and configuration UI.

### Template Management
*   **ChartTemplateRegistry**: Loads and maintains available templates from the OMNeT++ installation and user projects [ui/org.omnetpp.scave/src/org/omnetpp/scave/charttemplates/ChartTemplateRegistry.java:49-51]().
*   **Discovery**: It scans the `charttemplates` folder in referenced projects [ui/org.omnetpp.scave/src/org/omnetpp/scave/charttemplates/ChartTemplateRegistry.java:95-100](). Built-in templates are loaded from the Scave plugin folder [ui/org.omnetpp.scave/src/org/omnetpp/scave/charttemplates/ChartTemplateRegistry.java:75-77]().
*   **Metadata**: Templates are defined by `.properties` files specifying `id`, `name`, `type`, and `scriptFile` [ui/org.omnetpp.scave/src/org/omnetpp/scave/charttemplates/ChartTemplateRegistry.java:141-147]().
*   **XSWT Integration**: Templates include XSWT form definitions for their configuration pages [ui/org.omnetpp.scave/src/org/omnetpp/scave/charttemplates/ChartTemplateRegistry.java:163-165]().

### Configuration via XSWT
Chart properties are edited through dynamic dialogs defined in **XSWT** (XML-based SWT).
*   **ChartEditForm**: Populates a `CTabFolder` with pages defined in the chart's model, which are derived from the template [ui/org.omnetpp.scave/src/org/omnetpp/scave/editors/ui/ChartEditForm.java:106-112]().
*   **Validation**: The form ensures that all properties edited via XSWT widgets (mapped in `xswtWidgetMap`) are declared in the chart model [ui/org.omnetpp.scave/src/org/omnetpp/scave/editors/ui/ChartEditForm.java:143-158]().
*   **Content Assist**: Specialized providers are registered for filter expressions (e.g., `FilterExpressionProposalProvider`), legend formats, and native plot properties [ui/org.omnetpp.scave/src/org/omnetpp/scave/editors/ui/ChartEditForm.java:56-60]().

**Sources:** [ui/org.omnetpp.scave/src/org/omnetpp/scave/charttemplates/ChartTemplateRegistry.java:49-165](), [ui/org.omnetpp.scave/src/org/omnetpp/scave/editors/ui/ChartEditForm.java:79-158]()

## 4. Export Workflow

The Analysis Tool supports exporting both visual representations (images) and processed data.

### Image and Data Export Logic
Exporting is facilitated by the `omnetpp.scave` Python package and the IDE's export dialogs.
*   **Export Dialog**: `ExportChartsDialog` allows users to select charts, set target folders, and choose formats like PNG, SVG, or PDF [ui/org.omnetpp.scave/src/org/omnetpp/scave/editors/ui/ExportChartsDialog.java:64-124]().
*   **Batch Export**: `ExportChartsAction` triggers the batch export process [ui/org.omnetpp.scave/src/org/omnetpp/scave/actions/ExportChartsAction.java:37-56]().
*   **Python Support**: Chart scripts typically include calls to `utils.export_image_if_needed(props)` and `utils.export_data_if_needed(df, props)` to handle export requests from the IDE or CLI [ui/org.omnetpp.scave.templates/charttemplates/barchart.py:33-34]().
*   **Legacy Support**: `LegacyAnalysisLoader` allows importing charts from OMNeT++ versions older than 6.0, mapping old chart types to new native templates [ui/org.omnetpp.scave/src/org/omnetpp/scave/LegacyAnalysisLoader.java:49-52]().

Title: Chart Configuration and Export Components
```mermaid
graph LR
    subgraph "User Interface"
        CEF["ChartEditForm"]
        ECD["ExportChartsDialog"]
        ECA["ExportChartsAction"]
    end

    subgraph "Registry & Model"
        CTR["ChartTemplateRegistry"]
        CH["Chart (Model)"]
        CT["ChartTemplate"]
        CE["ChartExport (Job)"]
    end

    subgraph "Export & External"
        CLI["opp_charttool"]
        XSWT["XSWT Engine"]
        LAL["LegacyAnalysisLoader"]
    end

    CEF --> CH
    CEF --> XSWT
    ECA --> ECD
    ECD --> CE
    CTR --> CT
    CH --> CT
    CLI --> CTR
    LAL --> CTR
```
**Sources:** [ui/org.omnetpp.scave/src/org/omnetpp/scave/editors/ui/ChartEditForm.java:84-87](), [ui/org.omnetpp.scave/src/org/omnetpp/scave/charttemplates/ChartTemplateRegistry.java:49-61](), [ui/org.omnetpp.scave/src/org/omnetpp/scave/editors/ui/ExportChartsDialog.java:64-124](), [ui/org.omnetpp.scave/src/org/omnetpp/scave/actions/ExportChartsAction.java:29-56](), [ui/org.omnetpp.scave/src/org/omnetpp/scave/LegacyAnalysisLoader.java:49-52]()

### Plot Properties
Native plots support a wide array of properties defined in the `PlotProperty` enum:
*   **Common Properties**: `PROP_PLOT_TITLE`, `PROP_ANTIALIAS`, `PROP_BACKGROUND_COLOR`, `PROP_DISPLAY_LEGEND` [ui/org.omnetpp.scave/src/org/omnetpp/scave/charting/properties/PlotProperty.java:31-64]().
*   **Line Plot Specific**: `PROP_LINE_COLOR`, `PROP_SYMBOL_TYPE`, `PROP_LINE_DRAW_STYLE`, `PROP_X_AXIS_LOGARITHMIC` [ui/org.omnetpp.scave/src/org/omnetpp/scave/charting/LinePlot.java:84-106]().
*   **Bar Plot Specific**: `PROP_BAR_PLACEMENT`, `PROP_BAR_BASELINE`, `PROP_WRAP_LABELS` [ui/org.omnetpp.scave/src/org/omnetpp/scave/charting/BarPlot.java:63-82]().

**Sources:** [ui/org.omnetpp.scave/src/org/omnetpp/scave/charting/properties/PlotProperty.java:29-85](), [ui/org.omnetpp.scave/src/org/omnetpp/scave/charting/LinePlot.java:84-106](), [ui/org.omnetpp.scave/src/org/omnetpp/scave/charting/BarPlot.java:63-82]()

## 5. IDE and Command-Line Integration

The analysis system is designed for both interactive use and headless automation.

*   **Interactive Features**: The IDE provides features like `CrossHair` for `LinePlot`, which supports delta measurements (calculating differences between two points on the chart using keyboard shortcuts like 'x', 'y', or 'd') [ui/org.omnetpp.scave/src/org/omnetpp/scave/charting/CrossHair.java:49-163](). The `DeltaMeasurement` class handles the logic for these measurements [ui/org.omnetpp.scave/src/org/omnetpp/scave/charting/CrossHair.java:67-67]().
*   **Legend Interaction**: The `Legend` class allows users to toggle the visibility of individual series by clicking on legend items, which triggers `legendItemEnablementChanged()` in the parent plot [ui/org.omnetpp.scave/src/org/omnetpp/scave/charting/Legend.java:145-154]().
*   **Headless Execution**: Command-line tools like `opp_charttool` utilize the `ChartTemplateRegistry` to instantiate and run chart scripts without the Eclipse GUI, enabling CI/CD integration for result visualization.

**Sources:** [ui/org.omnetpp.scave/src/org/omnetpp/scave/charting/CrossHair.java:49-163](), [ui/org.omnetpp.scave/src/org/omnetpp/scave/charting/CrossHair.java:67-67](), [ui/org.omnetpp.scave/src/org/omnetpp/scave/charting/Legend.java:145-154](), [ui/org.omnetpp.scave/src/org/omnetpp/scave/charttemplates/ChartTemplateRegistry.java:49-55]()

---

# Page: Development and API Guide

# Development and API Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [doc/API-changes.txt](doc/API-changes.txt)
- [src/utils/opp_featuretool](src/utils/opp_featuretool)
- [src/utils/opp_fingerprinttest](src/utils/opp_fingerprinttest)
- [src/utils/opp_runall](src/utils/opp_runall)
- [src/utils/opp_test](src/utils/opp_test)
- [test/core/cLog_5.test](test/core/cLog_5.test)
- [test/core/inifile_iteration_3.test](test/core/inifile_iteration_3.test)
- [test/featuretool/badstatelist.test](test/featuretool/badstatelist.test)
- [test/featuretool/cleandefines.test](test/featuretool/cleandefines.test)
- [test/featuretool/cleanoptions.test](test/featuretool/cleanoptions.test)
- [test/featuretool/missingfilenedfolders.test](test/featuretool/missingfilenedfolders.test)
- [test/featuretool/missingfileoppfeatures.test](test/featuretool/missingfileoppfeatures.test)

</details>



## Purpose and Scope

This page provides resources for OMNeT++ developers working on simulation models or extending the framework. It covers API evolution, the development toolchain, and infrastructure for testing and debugging.

- **[API Evolution and Migration](#7.1)**: Documenting API changes across versions, deprecations, and migration paths for existing models.
- **[Development Workflow and Tools](#7.2)**: Explaining the toolchain including `opp_test`, `opp_makemake`, `opp_msgc`, and debugging utilities.
- **[IDE Integration (Eclipse CDT and Launch)](#7.3)**: Detailing how the IDE manages builds, launches, and native library bridges.

---

## API Evolution and Migration

OMNeT++ maintains detailed logs of API changes to assist developers in migrating models between versions.

### API Change Documentation
The primary sources for tracking changes are:
- `WHATSNEW.md`: High-level feature announcements and major changes.
- `doc/API-changes.txt`: Technical compatibility notes and deprecation warnings [doc/API-changes.txt:1-6]().
- `ChangeLog` files: Found in various source directories (e.g., `src/sim/`, `src/common/`), providing granular implementation history [doc/API-changes.txt:9-10]().

### Key Changes in Recent Versions

| Version | Significant API Changes |
| :--- | :--- |
| **6.4** | Added `cIRngManager` for pluggable RNG management [doc/API-changes.txt:38-43](). `WATCH()` became a universal macro supporting STL containers [doc/API-changes.txt:81-82](). `cPar` gained `unparse()` [doc/API-changes.txt:35-36](). `cException` refactored `appendMessage()`/`prependMessage()` [doc/API-changes.txt:63-68](). |
| **6.3** | `cExpression::Context` updated with `targetPar` (type `cPar*`) [doc/API-changes.txt:125-127](). `cCommBuffer` classes moved out of `parsim/` to be globally available [doc/API-changes.txt:136-139](). |
| **6.2** | Added `WATCH_EXPR()` and `WATCH_LAMBDA()` [doc/API-changes.txt:147-149](). `cTopology` gained lambda-based `extractFromNetwork()` [doc/API-changes.txt:150-153](). |
| **6.1** | `SimTime` constructors and error messages refined [doc/API-changes.txt:212-224](). `cEnum` methods now use `intval_t` [doc/API-changes.txt:191-193](). |

For a detailed guide on migrating existing models, see [API Evolution and Migration](#7.1).

**Sources:** [doc/API-changes.txt:1-193]()

---

## Development Workflow and Tools

The OMNeT++ development environment relies on a suite of command-line utilities and libraries to automate the build and test process.

### Build and Code Generation
- **opp_makemake**: Generates project Makefiles.
- **opp_msgtool**: Refactored for better type lookup and `cClassDescriptor` method generation (e.g., `getValueAsString`).
- **opp_featuretool**: This Python script (`src/utils/opp_featuretool`) manipulates OMNeT++ project features, reading configuration from `.oppfeatures` and managing feature states in `.oppfeaturestate` [src/utils/opp_featuretool:2-5, 19-21](). It can list features, enable/disable them, and generate compiler flags or definitions based on their state [src/utils/opp_featuretool:187-194]().
- **opp_msgc**: Modernized lexer/parser and improved support for `enum class` and `@underlyingType`.

### Testing and Debugging
- **opp_test**: This Python script (`src/utils/opp_test`) is the regression testing tool for OMNeT++ [src/utils/opp_test:2-4](). It uses the `omnetpp.test` library to run tests and report results [src/utils/opp_test:9-12]().
- **opp_fingerprinttest**: This tool (`src/utils/opp_fingerprinttest`) performs fingerprint-based regression tests by running simulations and comparing their output fingerprints against expected values [src/utils/opp_fingerprinttest:2-7](). It supports filtering and updating fingerprints, and can integrate into larger test suites [src/utils/opp_fingerprinttest:13-15, 133-141]().
- **opp_runall**: This Python script (`src/utils/opp_runall`) executes multiple OMNeT++ simulation runs in parallel, leveraging multiple CPUs [src/utils/opp_runall:2-4, 19-20](). It generates a temporary Makefile to manage batch execution of simulation commands [src/utils/opp_runall:67-68, 129-176]().
- **opp_dbgdap**: Internal helper script used by the IDE to launch the LSP4E DAP debugger.
- **opp_python_repl**: New script to start an IPython REPL with the OMNeT++ analysis packages pre-loaded.

### Common Library Utilities
- **Numerical Stability**: `cStdDev` and result filters now use Neumaier (KBN) compensated summation (`statsum_t`) and `std::fma()` for improved precision.
- **String and Data**: Added `opp_dtoa()` for locale-independent, round-trip capable double-to-string conversion.

For details on the development toolchain, see [Development Workflow and Tools](#7.2).

**Sources:** [src/utils/opp_test:2-13](), [src/utils/opp_featuretool:2-194](), [src/utils/opp_fingerprinttest:2-141](), [src/utils/opp_runall:2-176]()

---

## IDE Integration (Eclipse CDT and Launch)

The OMNeT++ IDE provides specialized tools for simulation development, building on Eclipse CDT.

### Project and Build Management
The IDE tracks project features and manages NED source folders. The **Project Installer** was improved to validate dependencies and apply file substitutions automatically.

### Simulation Launching and UI
- **LSP4E DAP Debugger**: The IDE now uses a new debugger integration, replacing older GDB-MI based approaches.
- **Inifile Editor**: Split into a core analysis engine and a UI plugin to allow other tools (like NED refactoring) to use its logic without the full UI.
- **NED Editor**: Added rename refactoring for types, submodules, and gates, with preview and undo support.
- **Qtenv Improvements**: Redesigned **Generic Object Inspector** with preferred display modes (Children vs Details).

For details on IDE internals, see [IDE Integration (Eclipse CDT and Launch)](#7.3).

---

## Code Entity to System Mapping

### Task to Entity Mapping
```mermaid
graph TD
    subgraph "Simulation Development"
        "Define Messages" --> "opp_msgc"
        "Manage Features" --> "opp_featuretool"
        "Configure Run" --> "cConfigurationEx"
    end

    subgraph "Testing & Verification"
        "Regression Test" --> "opp_test"
        "Fingerprint Check" --> "opp_fingerprinttest"
        "Parallel Execution" --> "opp_runall"
    end

    subgraph "Code Entities"
        "opp_test" --> "src/utils/opp_test"
        "opp_fingerprinttest" --> "src/utils/opp_fingerprinttest"
        "opp_runall" --> "src/utils/opp_runall"
        "opp_featuretool" --> "src/utils/opp_featuretool"
        "opp_msgc" --> "src/nedxml/opp_msgc"
        "cConfigurationEx" --> "src/envir/cconfiguration.h"
    end
```
**Sources:** [src/utils/opp_test:1-13](), [src/utils/opp_fingerprinttest:1-15](), [src/utils/opp_runall:1-16](), [src/utils/opp_featuretool:1-15](), [src/nedxml/opp_msgc](), [src/envir/cconfiguration.h]()

### Build and Code Generation Pipeline
```mermaid
graph LR
    subgraph "Source Files"
        "MSG files" --> "opp_msgc"
        "NED files" --> "cNedNetworkBuilder"
        "Project Features (.oppfeatures)" --> "opp_featuretool"
    end

    subgraph "Generated Artifacts"
        "opp_msgc" --> "Generated C++ Message Classes (.cc/.h)"
        "opp_featuretool" --> "Feature State (.oppfeaturestate)"
        "opp_featuretool" --> "NED Exclusions (.nedexclusions)"
    end

    subgraph "Build System"
        "Generated C++ Message Classes (.cc/.h)" --> "opp_makemake"
        "Feature State (.oppfeaturestate)" --> "opp_makemake"
        "NED Exclusions (.nedexclusions)" --> "opp_makemake"
        "opp_makemake" --> "Makefile"
    end

    "opp_msgc" --> "src/nedxml/opp_msgc"
    "cNedNetworkBuilder" --> "src/sim/netbuilder/cNedNetworkBuilder.h"
    "opp_featuretool" --> "src/utils/opp_featuretool"
    "opp_makemake" --> "src/utils/opp_makemake"
```
**Sources:** [src/utils/opp_featuretool:19-22](), [src/utils/opp_makemake](), [src/nedxml/opp_msgc](), [src/sim/netbuilder/cNedNetworkBuilder.h]()

---

# Page: API Evolution and Migration

# API Evolution and Migration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Version](Version)
- [doc/API-changes.txt](doc/API-changes.txt)
- [doc/src/manual/ChangeLog](doc/src/manual/ChangeLog)
- [include/omnetpp/ChangeLog](include/omnetpp/ChangeLog)
- [include/omnetpp/simkerneldefs.h](include/omnetpp/simkerneldefs.h)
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
- [ui/org.omnetpp.doc/META-INF/MANIFEST.MF](ui/org.omnetpp.doc/META-INF/MANIFEST.MF)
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



This document describes how the OMNeT++ API evolves across releases and provides guidance for migrating simulation models to newer versions of the framework. It covers the API stability policy, change categorization system, migration strategies, and common patterns encountered when updating models based on the `doc/API-changes.txt` guide and internal `ChangeLog` files.

For details about new features in specific releases, consult the `WHATSNEW.md` file.

## Purpose and Scope

This page addresses:
- Understanding API change categories and their impact.
- Locating relevant changes between OMNeT++ versions using `doc/API-changes.txt` [doc/API-changes.txt:1-10]().
- Planning and executing model migrations for core classes like `cComponent`, `cPar`, and `SimTime`.
- Resolving common compilation and runtime issues after upgrades.

The information here focuses on C++ API changes in the simulation kernel and core libraries.

## API Stability and Versioning

OMNeT++ follows semantic versioning. API stability guarantees differ by release type:

| Release Type | Version Pattern | API Stability | Example |
|--------------|----------------|---------------|---------|
| Major Release | X.0 | Breaking changes allowed [doc/API-changes.txt:176-177]() | 6.0 |
| Minor Release | X.Y (Y>0) | Backwards compatible (mostly) [doc/API-changes.txt:27-30]() | 6.4, 6.3, 6.2 |
| Patch Release | X.Y.Z | Bug fixes only [src/sim/ChangeLog:162-166]() | 6.0.1, 6.0.2 |

**Diagram: Release Types and Compatibility Guarantees**

```mermaid
graph TB
    Major["Major Release<br/>(e.g., 6.0)"]
    Minor1["Minor Release<br/>(e.g., 6.1)"]
    Minor2["Minor Release<br/>(e.g., 6.4)"]
    Patch1["Patch Release<br/>(e.g., 6.0.1)"]
    Patch2["Patch Release<br/>(e.g., 6.0.2)"]
    
    Major -->|"New features<br/>Breaking changes allowed"| Minor1
    Minor1 -->|"New features<br/>Backwards compatible"| Minor2
    Major -->|"Bug fixes only"| Patch1
    Patch1 -->|"Bug fixes only"| Patch2
    
    Major -.->|"Deprecations"| Minor1
    Minor1 -.->|"Removals"| Minor2
```
Sources: [doc/API-changes.txt:1-25](), [src/sim/ChangeLog:162-176]()

## Change Categories

OMNeT++ uses a standardized notation to categorize API changes in the `doc/API-changes.txt` file [doc/API-changes.txt:15-24]():

| Marker | Category | Description |
|--------|----------|-------------|
| `(+)` | New Feature | New class, method, or functionality. |
| `(!!!)` | Breaking Change | Incompatible change requiring code updates. |
| `(!)` | Minor Breaking | Incompatible but affects rarely used features. |
| `(-)` | Deprecated | Feature marked for future removal. |
| `(x)` | Removed | Previously deprecated feature removed. |
| `(i)` | Information | Note about behavior or usage. |

**Diagram: Change Category Lifecycle**

```mermaid
stateDiagram-v2
    [*] --> NewFeature: "Feature introduced (+)"
    NewFeature --> InUse: "Widely adopted"
    InUse --> Deprecated: "Better alternative exists (-)"
    Deprecated --> Removed: "After deprecation period (x)"
    Removed --> [*]
    
    InUse --> MinorBreaking: "Signature change needed (!)"
    MinorBreaking --> InUse: "Code updated"
    
    InUse --> BreakingChange: "Major redesign required (!!!)"
    BreakingChange --> InUse: "Code migrated"
```
Sources: [doc/API-changes.txt:14-24]()

## Documentation Structure

API changes are tracked across multiple files. The `doc/API-changes.txt` file is the primary migration guide [doc/API-changes.txt:1-6]().

**Diagram: Change Documentation Files and Relationships**

```mermaid
graph LR
    User["Simulation Developer"]
    
    APIChanges["doc/API-changes.txt<br/>Migration Guide"]
    WhatsNew["WHATSNEW.md<br/>Feature summaries"]
    
    SimChangelog["src/sim/ChangeLog<br/>Kernel implementation"]
    EnvirChangelog["src/envir/ChangeLog<br/>Environment layer"]
    NedxmlChangelog["src/nedxml/ChangeLog<br/>NED/MSG compiler"]
    QtenvChangelog["src/qtenv/ChangeLog<br/>Qtenv GUI"]
    
    IncludeChangelog["include/omnetpp/ChangeLog<br/>Header changes"]
    
    User -->|"Check first"| APIChanges
    User -->|"Feature overview"| WhatsNew
    
    APIChanges -.->|"Derived from"| SimChangelog
    APIChanges -.->|"Derived from"| EnvirChangelog
    APIChanges -.->|"Derived from"| IncludeChangelog
```
Sources: [doc/API-changes.txt:1-10](), [src/sim/ChangeLog:1-30]()

## Key Breaking Changes by Subsystem

### Component Model (cComponent, cModule)
- **RNG Management**: RNGs were removed from `EnvirBase` and moved into a dedicated `cIRngManager` class in the simulation kernel [src/envir/ChangeLog:11-12](). `cComponent::getRNG(k)` now strictly requires $k$ to be in the range $[0, getNumRNGs()-1]$ [doc/API-changes.txt:48-51]().
- **Signal Safety**: Refined error messages for undeclared signals now include the NED type name of the target module [src/sim/ChangeLog:119-124]().
- **Channel Deletion**: Direct deletion of a channel object is illegal; use `cGate::disconnect()` or `reconnectWith()` instead [src/sim/ChangeLog:155-157]().

### Parameters and Expressions (cPar, cExpression)
- **Unparse vs Str**: `cPar::unparse()` was added to produce faithful, parseable representations, while `str()` now formats quantities in the "best" measurement unit for human readability [src/sim/ChangeLog:64-67]().
- **Context Handling**: `cExpression::Context` now uses a `targetPar` pointer (`cPar*`) instead of `parName` to make the target parameter available to NED functions [doc/API-changes.txt:125-126]().

### Simulation Time (SimTime)
- **Error Messages**: Improved error messages in arithmetic operations involving `cPar` objects, using the `simtime_t:` prefix [src/sim/ChangeLog:212-222]().
- **Unit Parsing**: `UnitConversion` now allows underscores in units (e.g., `J_K`), which may affect parsing of tight strings like `1s200ms` (now requires a space) [src/common/ChangeLog:89-100]().

### Result Recording and Statistics
- **Numerical Stability**: `cStdDev`, `cHistogram`, and result filters now use `statsum_t` (Neumaier/KBN compensated summation) and `std::fma()` for improved numerical stability [src/sim/ChangeLog:14-17]().
- **Empty Vectors**: Empty vectors are now recorded by default in `.vec` files to distinguish between "no events occurred" and "not measured" [src/envir/ChangeLog:163-171]().
- **Rate Average**: New `RateAverageFilter` and `RateAverageRecorder` ("rateavg") implemented for throughput measurements [include/omnetpp/ChangeLog:117-119]().

### Environment and Configuration
- **Configuration Matching**: Wildcards are now accepted in config names (e.g., `seed-*-mt`) [src/envir/ChangeLog:115-118]().
- **Silent Mode**: New `-S` option for "really silent" execution, suppressing all stdout [src/envir/ChangeLog:91-92]().
- **Precision**: Default result file precision increased from 14 to 17 digits to ensure round-trip recovery [src/envir/ChangeLog:5-7]().

## Migration Process

### Step 1: Build Environment Setup
1. Run `./configure` to update `Makefile.inc`.
2. Ensure `setenv` is sourced to update paths for the new version [src/utils/ChangeLog:133-136]().

### Step 2: Fix Compilation and Macro Errors
Follow the `doc/API-changes.txt` backwards from your target version to your current version [doc/API-changes.txt:27-120]().

**Diagram: Migration Logic and Code Entities**

```mermaid
flowchart TD
    Start["Compile Model"]
    Errors{"Errors?"}
    
    WatchError["WATCH_RW/WATCH_OBJ"]
    EventlogError["cIEventlogManager::componentMethodBegin()"]
    ExceptionError["cException::prependMessage()"]
    
    FixWatch["Replace with universal WATCH() macro"]
    FixEventlog["Update signature to take const char*"]
    FixException["Update to printf-style format string"]
    
    Recompile["Recompile"]
    Success["Migration Complete"]
    
    Start --> Errors
    Errors -->|Macro Deprecation| WatchError
    Errors -->|Signature Change| EventlogError
    Errors -->|Signature Change| ExceptionError
    
    WatchError --> FixWatch
    EventlogError --> FixEventlog
    ExceptionError --> FixException
    
    FixWatch --> Recompile
    FixEventlog --> Recompile
    FixException --> Recompile
    Recompile --> Errors
    Errors -->|No| Success
```
Sources: [doc/API-changes.txt:63-89](), [include/omnetpp/ChangeLog:50-67]()

### Step 3: Runtime Verification
1. **Fingerprint Testing**: Use the overhauled `opp_fingerprinttest` script with new filtering options (`-f`/`-F`) to verify trajectories [src/utils/ChangeLog:5-12]().
2. **WATCH Redesign**: Verify inspectors in Qtenv. All specialized watch classes were replaced by `cWatch<T>`/`cPointerWatch<T>` delegated to `cClassDescriptor` [include/omnetpp/ChangeLog:63-68]().

## Version-Specific Guidance

### Migrating to 6.4
- **WATCH Macro**: `WATCH()` is now a universal macro. Specialized versions like `WATCH_RW`, `WATCH_PTR`, and `WATCH_VECTOR` are simple aliases and no longer provide type-specific behaviors like interactive assignment [doc/API-changes.txt:81-89]().
- **Exceptions**: `cException::prependMessage()` now takes a `printf`-style format string and no longer automatically inserts ": " [doc/API-changes.txt:65-68](). `cException` and its derivatives also support C++20 `std::format`-style formatting via the `_fmt` literal suffix [doc/API-changes.txt:59-61]().
- **RNGs**: Pluggable `cIRngManager` interface introduced. RNGs are no longer managed by `EnvirBase` [src/envir/ChangeLog:11-12]().
- **cValue Utilities**: New static methods `getBestUnit()`, `formatQuantity()`, and `formatQuantityInBestUnit()` available for result formatting [doc/API-changes.txt:30-33]().
- **`opp_dtoa()`**: A new overload `char *opp_dtoa(char *buf, double d, int numSignificantDigits = 6)` is available for locale-independent, round-trip-capable output [doc/API-changes.txt:56-58]().
- **`cIEventlogManager::componentMethodBegin()`**: The signature changed to take `const char*` instead of `fmt+va_list` [doc/API-changes.txt:69-71]().

### Migrating to 6.3
- **Parsim and CommBuffers**: `cCommBuffer` classes moved out of `sim/parsim/` and are available even without parsim support [src/sim/ChangeLog:106-110]().
- **NED Functions**: `cExpression::Context` target parameter pointer propagation enables more robust deep parameter assignments [src/sim/ChangeLog:89-91]().
- **`cCommBufferBase`**: Added `setMode()`/`getMode()` methods to allow `parsimPack()`/`parsimUnpack()` to have multiple operation modes [doc/API-changes.txt:128-130]().
- **Fingerprint Ingredients**: New fingerprint ingredients `MESSAGE_CONTROL_INFO='g'` and `MESSAGE_CONTENTS='b'` were added to `cSingleFingerprintCalculator` [doc/API-changes.txt:133-135]().

### Migrating to 6.2
- **Topology**: `cTopology::extractFromNetwork()` now supports `std::function` predicates for lambda-based selection [src/sim/ChangeLog:130-131]().
- **Figures**: `cAbstractTextFigure` provides text metric methods `getTextExtent()` and `getFontAscent()` [src/sim/ChangeLog:165-166]().
- **`cComponentType`**: Added `getDocumentation()` method [doc/API-changes.txt:154-155]().

Sources: [doc/API-changes.txt:1-120](), [src/sim/ChangeLog:1-187](), [src/envir/ChangeLog:1-188](), [include/omnetpp/ChangeLog:1-120](), [src/common/ChangeLog:1-150]()

---

# Page: Development Workflow and Tools

# Development Workflow and Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [images/logo/logo128.ico](images/logo/logo128.ico)
- [images/logo/logo128.png](images/logo/logo128.png)
- [images/logo/logo128m.ico](images/logo/logo128m.ico)
- [images/logo/logo128s.ico](images/logo/logo128s.ico)
- [images/logo/logo128s.png](images/logo/logo128s.png)
- [misc/gdb/gdbinit](misc/gdb/gdbinit)
- [misc/gdb/gdbinit.py](misc/gdb/gdbinit.py)
- [misc/gdb/libstdcxx/v6/printers.py](misc/gdb/libstdcxx/v6/printers.py)
- [misc/gdb/omnetpp/__init__.py](misc/gdb/omnetpp/__init__.py)
- [misc/gdb/omnetpp/printers.py](misc/gdb/omnetpp/printers.py)
- [python/omnetpp/llmtool/__init__.py](python/omnetpp/llmtool/__init__.py)
- [python/omnetpp/llmtool/__main__.py](python/omnetpp/llmtool/__main__.py)
- [python/omnetpp/llmtool/cpp-coding-guidelines.txt](python/omnetpp/llmtool/cpp-coding-guidelines.txt)
- [python/omnetpp/llmtool/cpp-improve.txt](python/omnetpp/llmtool/cpp-improve.txt)
- [python/omnetpp/llmtool/llmtool.py](python/omnetpp/llmtool/llmtool.py)
- [python/omnetpp/llmtool/patch-format.txt](python/omnetpp/llmtool/patch-format.txt)
- [releng/misc/tag-changelogs](releng/misc/tag-changelogs)
- [releng/misc/update-changelogs](releng/misc/update-changelogs)
- [releng/overlay/win32.x86_64/tools/win32.x86_64/usr/bin/shortcut.cmd](releng/overlay/win32.x86_64/tools/win32.x86_64/usr/bin/shortcut.cmd)
- [src/common/enumstr.cc](src/common/enumstr.cc)
- [src/common/fnamelisttokenizer.cc](src/common/fnamelisttokenizer.cc)
- [src/common/opp_ctype.h](src/common/opp_ctype.h)
- [src/common/quantityformatter.cc](src/common/quantityformatter.cc)
- [src/common/quantityformatter.h](src/common/quantityformatter.h)
- [src/common/unitconversion.cc](src/common/unitconversion.cc)
- [src/common/unitconversion.h](src/common/unitconversion.h)
- [src/envir/envirutils.cc](src/envir/envirutils.cc)
- [src/envir/envirutils.h](src/envir/envirutils.h)
- [src/nedxml/dtdvalidationutils.cc](src/nedxml/dtdvalidationutils.cc)
- [src/nedxml/dtdvalidationutils.h](src/nedxml/dtdvalidationutils.h)
- [src/qtenv/displaystringaccess.cc](src/qtenv/displaystringaccess.cc)
- [src/qtenv/displaystringaccess.h](src/qtenv/displaystringaccess.h)
- [src/utils/omnest](src/utils/omnest)
- [src/utils/omnetpp](src/utils/omnetpp)
- [src/utils/opp_featuretool](src/utils/opp_featuretool)
- [src/utils/opp_fingerprinttest](src/utils/opp_fingerprinttest)
- [src/utils/opp_ide](src/utils/opp_ide)
- [src/utils/opp_runall](src/utils/opp_runall)
- [src/utils/opp_test](src/utils/opp_test)
- [test/Makefile](test/Makefile)
- [test/anim/broadcast/sink.cc](test/anim/broadcast/sink.cc)
- [test/anim/broadcast2/sink.cc](test/anim/broadcast2/sink.cc)
- [test/anim/broadcast2/tx.cc](test/anim/broadcast2/tx.cc)
- [test/anim/canvas/PixmapAnimator.cc](test/anim/canvas/PixmapAnimator.cc)
- [test/anim/dynamic/Controller.cc](test/anim/dynamic/Controller.cc)
- [test/anim/layout/test-with-screenshots](test/anim/layout/test-with-screenshots)
- [test/build/test-builds](test/build/test-builds)
- [test/build/tweakconfigfile.pl](test/build/tweakconfigfile.pl)
- [test/common/enumstringiterator_1.test](test/common/enumstringiterator_1.test)
- [test/common/lib/testutil.h](test/common/lib/testutil.h)
- [test/common/runtest](test/common/runtest)
- [test/common/unitconversion_bestUnit_1.test](test/common/unitconversion_bestUnit_1.test)
- [test/common/unitconversion_bestUnit_bitbyte_1.test](test/common/unitconversion_bestUnit_bitbyte_1.test)
- [test/common/unitconversion_bestUnit_options_1.test](test/common/unitconversion_bestUnit_options_1.test)
- [test/core/LifecycleListener_1.test](test/core/LifecycleListener_1.test)
- [test/core/LifecycleListener_2.test](test/core/LifecycleListener_2.test)
- [test/core/NED_inheritance_namespace1.test](test/core/NED_inheritance_namespace1.test)
- [test/core/cLog_5.test](test/core/cLog_5.test)
- [test/core/inifile_iteration_3.test](test/core/inifile_iteration_3.test)
- [test/core/lib/package.ned](test/core/lib/package.ned)
- [test/core/lib/sink.cc](test/core/lib/sink.cc)
- [test/core/lib/testchannel.cc](test/core/lib/testchannel.cc)
- [test/core/lib/testutil.cc](test/core/lib/testutil.cc)
- [test/core/lib/testutil.h](test/core/lib/testutil.h)
- [test/core/msg_enum_2.test](test/core/msg_enum_2.test)
- [test/core/runtest](test/core/runtest)
- [test/core/signalreg/Makefile](test/core/signalreg/Makefile)
- [test/core/signalreg/signalreg.cc](test/core/signalreg/signalreg.cc)
- [test/core/signals_static_registration_1.test](test/core/signals_static_registration_1.test)
- [test/envir/runtest](test/envir/runtest)
- [test/featuretool/badstatelist.test](test/featuretool/badstatelist.test)
- [test/featuretool/cleandefines.test](test/featuretool/cleandefines.test)
- [test/featuretool/cleanoptions.test](test/featuretool/cleanoptions.test)
- [test/featuretool/missingfilenedfolders.test](test/featuretool/missingfilenedfolders.test)
- [test/featuretool/missingfileoppfeatures.test](test/featuretool/missingfileoppfeatures.test)
- [test/featuretool/runtest](test/featuretool/runtest)
- [test/makemake/deep_1.test](test/makemake/deep_1.test)
- [test/makemake/deep_X_1.test](test/makemake/deep_X_1.test)
- [test/makemake/deep_X_2.test](test/makemake/deep_X_2.test)
- [test/makemake/deep_X_3.test](test/makemake/deep_X_3.test)
- [test/makemake/deep_d_1.test](test/makemake/deep_d_1.test)
- [test/makemake/recursive_1.test](test/makemake/recursive_1.test)
- [test/makemake/recursive_2.test](test/makemake/recursive_2.test)
- [test/makemake/runtest](test/makemake/runtest)
- [test/makemake/submake_1.test](test/makemake/submake_1.test)
- [test/makemake/submake_2.test](test/makemake/submake_2.test)
- [test/scave/multi_project/runtest](test/scave/multi_project/runtest)
- [test/scave/workspace/expected.out](test/scave/workspace/expected.out)
- [test/scave/workspace/runtest](test/scave/workspace/runtest)
- [test/scave/workspace/workspace.py](test/scave/workspace/workspace.py)
- [ui/org.omnetpp.ide.nativelibs.macosx/build.properties](ui/org.omnetpp.ide.nativelibs.macosx/build.properties)

</details>



This page documents the development toolchain and workflow for creating simulation models with OMNeT++. It covers the regression testing framework, project feature management, debug adapters, and the common utility library that supports the simulation kernel and tools.

## Overview of the Development Toolchain

The OMNeT++ development workflow integrates specialized utilities for testing, building, and debugging. These tools ensure model correctness through fingerprints and regression tests, manage optional project features, and provide a standardized environment for C++ development.

### Toolchain Architecture

The following diagram maps high-level development tasks to the specific code entities and utilities that implement them.

**Development Toolchain Entity Map**
```mermaid
graph TB
    subgraph "Testing_&_Verification_Space"
        opp_test["opp_test (Python Wrapper)<br/>src/utils/opp_test"]
        OppTestClass["omnetpp.test.OppTest<br/>Test Runner Logic"]
        opp_fingerprinttest["opp_fingerprinttest<br/>src/utils/opp_fingerprinttest"]
        opp_runall["opp_runall<br/>src/utils/opp_runall"]
    end
    
    subgraph "Project_Management_Space"
        opp_featuretool["opp_featuretool<br/>src/utils/opp_featuretool"]
        FeatureClass["Feature Class<br/>src/utils/opp_featuretool:114"]
        FeatureStateClass["FeatureState Class<br/>src/utils/opp_featuretool:132"]
    end
    
    subgraph "Common_Library_Space"
        Expression["Expression Engine<br/>src/common/expression.cc"]
        UnitConversion["UnitConversion<br/>src/common/unitconversion.cc"]
        QuantityFormatter["QuantityFormatter<br/>src/common/quantityformatter.cc"]
    end
    
    subgraph "Debugging_Space"
        opp_dbgdap["opp_dbgdap<br/>LLDB DAP Adapter"]
        GDBPrinters["GDB Pretty-Printers<br/>misc/gdb/omnetpp/printers.py"]
        LLDBPrinters["LLDB Pretty-Printers<br/>misc/lldb/omnetpp/printers.py"]
    end

    opp_test -- "instantiates" --> OppTestClass
    opp_fingerprinttest -- "uses" --> opp_runall
    opp_featuretool -- "manages" --> FeatureClass
    FeatureClass -- "persisted in" --> FeatureStateClass
    Expression -- "uses" --> UnitConversion
    UnitConversion -- "uses" --> QuantityFormatter
```

**Sources**: [src/utils/opp_test:1-13](), [src/utils/opp_featuretool:114-143](), [src/common/unitconversion.cc:39-133](), [src/common/quantityformatter.cc:1-20](), [src/utils/opp_featuretool:114-130](), [src/utils/opp_featuretool:132-143]()

## Regression Testing Framework

OMNeT++ employs a robust testing infrastructure to ensure the simulation kernel and models behave as expected.

### opp_test: Regression Tool
`opp_test` is the primary tool for running regression tests. It is implemented as a Python script that utilizes the `omnetpp.test` library to orchestrate test execution [src/utils/opp_test:1-13]().
*   **Generation**: The tool is used to generate C++ code from `.test` files. For example, `opp_test gen -v --args $OPT -- $TESTFILES` generates test cases [test/core/runtest:31]().
*   **Execution**: It executes the resulting binaries and compares the output against expected results [src/utils/opp_test:9-12](). The `opp_test run` command is used for this purpose [test/core/runtest:34]().

### opp_fingerprinttest
This utility automates the verification of simulation "fingerprints"—checksums of simulation events that ensure a simulation remains deterministic.
*   **Data Input**: Accepts one or more CSV files with columns for working directory, command, simulation time limit, expected fingerprint, expected result, and tags [src/utils/opp_fingerprinttest:5-7]().
*   **Verification**: Reports mismatches as `FAIL` and creates new files with updated fingerprints to facilitate test suite maintenance [src/utils/opp_fingerprinttest:8-11]().
*   **Filtering**: Supports filtering by fingerprint types (e.g., `tplx`, `tl`, `rsz`) via `filterFingerprintGroup()` [src/utils/opp_fingerprinttest:87-107]() or regex matching against simulation titles [src/utils/opp_fingerprinttest:161-162]().
*   **Parallelism**: Uses the `multiprocessing` module to run multiple simulations concurrently [src/utils/opp_fingerprinttest:24]().

### opp_runall: Parallel Execution
To speed up large simulation batches, `opp_runall` manages parallel execution using multiple CPU cores. It is frequently invoked by testing scripts to handle batch simulation execution. For example, `opp_fingerprinttest` uses it internally to run simulations in parallel.

**Sources**: [src/utils/opp_test:1-13](), [src/utils/opp_fingerprinttest:5-11](), [src/utils/opp_fingerprinttest:87-107](), [src/utils/opp_fingerprinttest:161-162](), [src/utils/opp_fingerprinttest:24](), [test/core/runtest:31](), [test/core/runtest:34]()

## Project Feature Management

The `opp_featuretool` manages optional components within an OMNeT++ project. It manipulates metadata files to enable or disable specific functionalities without manual Makefile editing [src/utils/opp_featuretool:3-22]().

### Metadata Files
The tool operates on several key files in the project root [src/utils/opp_featuretool:19-22]():
*   `.oppfeatures`: Defines available features, descriptions, and dependencies.
*   `.oppfeaturestate`: Stores the current enablement status.
*   `.nedfolders`: Tracks folders containing NED files.
*   `.nedexclusions`: Lists NED packages to be excluded.

### Implementation Classes
*   **Feature**: Represents a feature definition, including `id`, `name`, `requires` (dependencies), and `compileFlags` [src/utils/opp_featuretool:114-130]().
*   **FeatureState**: Tracks the enablement status of a feature, storing its `id`, `enabled` status, and `ord` (order) [src/utils/opp_featuretool:132-143]().
*   **FeatureTool**: Implements commands like `list`, `enable`, and `disable` [src/utils/opp_featuretool:161-195](). It uses `xml.dom.minidom` for parsing feature metadata from `.oppfeatures` files [src/utils/opp_featuretool:86-91]().

**Sources**: [src/utils/opp_featuretool:19-22](), [src/utils/opp_featuretool:114-130](), [src/utils/opp_featuretool:132-143](), [src/utils/opp_featuretool:161-195](), [src/utils/opp_featuretool:86-91]()

## Common Library Utilities

The `common` library provides foundational services used across the simulation kernel and utilities.

### Unit Conversion and Quantity Formatting
The `UnitConversion` class provides built-in knowledge of physical units [src/common/unitconversion.h:26-28]().
*   **Unit Table**: Contains linear and logarithmic mappings for time (`s`, `ms`), data rates (`bps`, `kbps`), and power (`W`, `dBm`, `dBmW`) [src/common/unitconversion.cc:39-133](). The `Unit` struct defines properties like `name`, `mult` (multiplier to base unit), `mapping` (LINEAR or LOG10), and `baseUnitName` [src/common/unitconversion.h:34-49]().
*   **Parsing**: `parseQuantity()` converts strings like "100ms" or "10GB" into doubles, optionally converting to an `expectedUnit` [src/common/unitconversion.cc:117-134]().
*   **Best Unit Selection**: `getBestUnit()` and `formatInBestUnit()` automatically select the most readable unit for a given value based on `Options` like `kilobyteThreshold` [src/common/unitconversion.h:69-80](), [src/common/unitconversion.cc:152]().
*   **Formatting**: The `QuantityFormatter` class handles the actual string generation, including significant digits and group separators [src/common/quantityformatter.h:1-25](). The `formatQuantity` method orchestrates the formatting process, considering available space and desired precision [src/common/quantityformatter.cc:23-52]().

### Expression Engine
OMNeT++ features a generic expression evaluator for NED parameters and result analysis. The core logic resides in `src/common/expression.cc`.

**Expression Engine Component Map**
```mermaid
graph LR
    Parser["expression.y (Bison Parser)<br/>src/common/expression.y"]
    AST["AstNode Tree<br/>src/common/expression.h:41"]
    Translator["AstTranslator<br/>src/common/expression.h:62"]
    ExprNode["ExprNode Tree<br/>src/common/exprnode.h"]
    Factory["ExprNodeFactory<br/>src/common/exprnodes.h"]

    Parser -- "generates" --> AST
    AST -- "input to" --> Translator
    Translator -- "uses" --> Factory
    Factory -- "instantiates" --> ExprNode
    ExprNode -- "performs" --> Eval["Evaluation/Folding"]
```

*   **AST Nodes**: The engine parses expressions into an Abstract Syntax Tree (`AstNode`) with types such as `CONSTANT`, `OP`, `FUNCTION`, and `IDENT` [src/common/expression.h:41-59]().
*   **Evaluation Tree**: ASTs are translated into `ExprNode` trees (e.g., `AddNode`, `NegateNode`) for evaluation [src/common/expression.h:62-65](), [src/common/exprnodes.cc:37-72]().
*   **Constant Folding**: `performConstantFolding()` optimizes the tree by evaluating subtrees that contain only constants at compile/parse time [src/common/expression.cc:178-183]().
*   **Grammar**: The syntax is defined in `expression.y` (Bison), supporting arithmetic, logical, and bitwise operators [src/common/expression.y:165-230]().
*   **Dynamic Resolution**: The `DynamicResolver` class allows evaluation-time resolution of variables and functions [src/common/expression.h:123-132]().

**Sources**: [src/common/unitconversion.cc:39-152](), [src/common/expression.h:30-132](), [src/common/expression.cc:178-183](), [src/common/expression.y:165-230](), [src/common/exprnodes.cc:37-72](), [src/common/quantityformatter.h:1-25](), [src/common/unitconversion.h:34-49](), [src/common/unitconversion.h:69-80](), [src/common/quantityformatter.cc:23-52]()

## Build Environment and Debugging

### Build Configuration Testing
The `test-builds` script verifies the build system across different toolchains (Clang/GCC) and configurations [test/build/test-builds:1-55]().
*   **Toolchain Selection**: It toggles `PREFER_CLANG` and `PREFER_LLD` in `configure.user` using `tweakconfigfile.pl` [test/build/test-builds:101-111]().
*   **Feature Verification**: It checks for required features like `WITH_PYTHON`, `WITH_QTENV`, and `WITH_NETBUILDER` by asserting values in `Makefile.inc` [test/build/test-builds:115-121](), [test/build/test-builds:129-138]().
*   **Regression Check**: After building, it triggers `runtest` for `core`, `common`, and `envir` suites [test/build/test-builds:198-201]().

### Debugging and Introspection
*   **Pretty-Printers**: Python scripts in `misc/gdb` (e.g., `printers.py`) provide human-readable views of OMNeT++ objects like `cMessage` or `SimTime` within GDB [misc/gdb/omnetpp/printers.py:1-20](). Similar printers exist for standard library types in `misc/gdb/libstdcxx/v6/printers.py`. The `gdbinit` file loads these printers [misc/gdb/gdbinit]().
*   **DAP Support**: `opp_dbgdap` implements the Debug Adapter Protocol (DAP) for LLDB, allowing debuggers like VS Code or the OMNeT++ IDE to interface with the simulation.
*   **LLDB Integration**: The `.lldbinit` file and scripts in `misc/lldb` provide introspection capabilities for macOS and Linux users using the LLVM toolchain.

### Summary of Tooling Entities

| Code Entity | File Path | Role |
| :--- | :--- | :--- |
| `OppTest` | `src/utils/opp_test` | Python entry point for the regression test suite [src/utils/opp_test:11](). |
| `FeatureTool` | `src/utils/opp_featuretool` | Logic for managing `.oppfeatures` and project state [src/utils/opp_featuretool:161](). |
| `UnitConversion` | `src/common/unitconversion.cc` | Physical unit conversion and formatting [src/common/unitconversion.cc:39](). |
| `Expression` | `src/common/expression.cc` | Generic expression parsing and evaluation [src/common/expression.cc:128](). |
| `QuantityFormatter` | `src/common/quantityformatter.cc` | Formats numbers with units and separators [src/common/quantityformatter.cc:1-10](). |
| `opp_dbgdap` | `src/utils/opp_dbgdap` | LLDB Debug Adapter Protocol (DAP) server. |
| `printers.py` | `misc/gdb/omnetpp/printers.py` | GDB pretty-printers for OMNeT++ objects. |
| `printers.py` | `misc/lldb/omnetpp/printers.py` | LLDB pretty-printers for OMNeT++ objects. |

**Sources**: [src/utils/opp_test:11](), [src/utils/opp_featuretool:161](), [src/common/unitconversion.cc:39](), [src/common/expression.cc:128](), [test/build/test-builds:1-201](), [test/build/test-builds:101-111](), [test/build/test-builds:115-121](), [test/build/test-builds:129-138](), [test/build/test-builds:198-201](), [misc/gdb/omnetpp/printers.py:1-20](), [misc/gdb/libstdcxx/v6/printers.py](), [misc/gdb/gdbinit]()

---

# Page: IDE Integration (Eclipse CDT and Launch)

# IDE Integration (Eclipse CDT and Launch)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.lldbinit](.lldbinit)
- [python/omnetpp/lldb/__init__.py](python/omnetpp/lldb/__init__.py)
- [releng/ide/native/Makefile.inc.linux.aarch64](releng/ide/native/Makefile.inc.linux.aarch64)
- [releng/ide/native/Makefile.inc.linux.x86_64](releng/ide/native/Makefile.inc.linux.x86_64)
- [releng/ide/native/Makefile.inc.macos](releng/ide/native/Makefile.inc.macos)
- [releng/ide/native/Makefile.inc.win32.x86_64](releng/ide/native/Makefile.inc.win32.x86_64)
- [releng/ide/native/NOTE](releng/ide/native/NOTE)
- [releng/ide/native/force_link_glibc_2.34.h](releng/ide/native/force_link_glibc_2.34.h)
- [src/eventlog/event.cc](src/eventlog/event.cc)
- [src/eventlog/event.h](src/eventlog/event.h)
- [src/eventlog/eventlog.cc](src/eventlog/eventlog.cc)
- [src/eventlog/eventlog.h](src/eventlog/eventlog.h)
- [src/eventlog/eventlogindex.cc](src/eventlog/eventlogindex.cc)
- [src/eventlog/eventlogindex.h](src/eventlog/eventlogindex.h)
- [src/eventlog/filteredevent.cc](src/eventlog/filteredevent.cc)
- [src/eventlog/filteredevent.h](src/eventlog/filteredevent.h)
- [src/eventlog/filteredeventlog.cc](src/eventlog/filteredeventlog.cc)
- [src/eventlog/filteredeventlog.h](src/eventlog/filteredeventlog.h)
- [src/eventlog/ievent.cc](src/eventlog/ievent.cc)
- [src/eventlog/ievent.h](src/eventlog/ievent.h)
- [src/eventlog/ieventlog.cc](src/eventlog/ieventlog.cc)
- [src/eventlog/ieventlog.h](src/eventlog/ieventlog.h)
- [src/eventlog/opp_eventlogtool.cc](src/eventlog/opp_eventlogtool.cc)
- [src/utils/opp_dbgdap](src/utils/opp_dbgdap)
- [ui/org.omnetpp.cdt/plugin.xml](ui/org.omnetpp.cdt/plugin.xml)
- [ui/org.omnetpp.cdt/src/org/omnetpp/cdt/CDTUtils.java](ui/org.omnetpp.cdt/src/org/omnetpp/cdt/CDTUtils.java)
- [ui/org.omnetpp.cdt/src/org/omnetpp/cdt/OmnetppGCCScannerInfoCollector.java](ui/org.omnetpp.cdt/src/org/omnetpp/cdt/OmnetppGCCScannerInfoCollector.java)
- [ui/org.omnetpp.cdt/src/org/omnetpp/cdt/OmnetppProjectEnvironmentSupplier.java](ui/org.omnetpp.cdt/src/org/omnetpp/cdt/OmnetppProjectEnvironmentSupplier.java)
- [ui/org.omnetpp.cdt/src/org/omnetpp/cdt/build/BuildSpecification.java](ui/org.omnetpp.cdt/src/org/omnetpp/cdt/build/BuildSpecification.java)
- [ui/org.omnetpp.cdt/src/org/omnetpp/cdt/build/MakefileBuilder.java](ui/org.omnetpp.cdt/src/org/omnetpp/cdt/build/MakefileBuilder.java)
- [ui/org.omnetpp.cdt/src/org/omnetpp/cdt/build/Makemake.java](ui/org.omnetpp.cdt/src/org/omnetpp/cdt/build/Makemake.java)
- [ui/org.omnetpp.cdt/src/org/omnetpp/cdt/build/MakemakeOptions.java](ui/org.omnetpp.cdt/src/org/omnetpp/cdt/build/MakemakeOptions.java)
- [ui/org.omnetpp.cdt/src/org/omnetpp/cdt/build/MetaMakemake.java](ui/org.omnetpp.cdt/src/org/omnetpp/cdt/build/MetaMakemake.java)
- [ui/org.omnetpp.cdt/src/org/omnetpp/cdt/build/ProjectFeature.java](ui/org.omnetpp.cdt/src/org/omnetpp/cdt/build/ProjectFeature.java)
- [ui/org.omnetpp.cdt/src/org/omnetpp/cdt/build/ProjectFeaturesManager.java](ui/org.omnetpp.cdt/src/org/omnetpp/cdt/build/ProjectFeaturesManager.java)
- [ui/org.omnetpp.cdt/src/org/omnetpp/cdt/cache/NewConfigConfigurer.java](ui/org.omnetpp.cdt/src/org/omnetpp/cdt/cache/NewConfigConfigurer.java)
- [ui/org.omnetpp.cdt/src/org/omnetpp/cdt/handlers/CleanSelectedProjectsHandler.java](ui/org.omnetpp.cdt/src/org/omnetpp/cdt/handlers/CleanSelectedProjectsHandler.java)
- [ui/org.omnetpp.cdt/src/org/omnetpp/cdt/launch/OppVariableResolver.java](ui/org.omnetpp.cdt/src/org/omnetpp/cdt/launch/OppVariableResolver.java)
- [ui/org.omnetpp.cdt/src/org/omnetpp/cdt/launch/OppVariableResolver2.java](ui/org.omnetpp.cdt/src/org/omnetpp/cdt/launch/OppVariableResolver2.java)
- [ui/org.omnetpp.cdt/src/org/omnetpp/cdt/launch/SimulationGdbLaunchDelegate.java](ui/org.omnetpp.cdt/src/org/omnetpp/cdt/launch/SimulationGdbLaunchDelegate.java)
- [ui/org.omnetpp.cdt/src/org/omnetpp/cdt/launch/SimulationValgrindProfileLaunchDelegate.java](ui/org.omnetpp.cdt/src/org/omnetpp/cdt/launch/SimulationValgrindProfileLaunchDelegate.java)
- [ui/org.omnetpp.cdt/src/org/omnetpp/cdt/tmp/NewOmnetppCCProjectWizard.java](ui/org.omnetpp.cdt/src/org/omnetpp/cdt/tmp/NewOmnetppCCProjectWizard.java)
- [ui/org.omnetpp.cdt/src/org/omnetpp/cdt/tmp/OmnetCDTNewProjectWizard.java](ui/org.omnetpp.cdt/src/org/omnetpp/cdt/tmp/OmnetCDTNewProjectWizard.java)
- [ui/org.omnetpp.cdt/src/org/omnetpp/cdt/ui/FolderMakemakePropertyPage.java](ui/org.omnetpp.cdt/src/org/omnetpp/cdt/ui/FolderMakemakePropertyPage.java)
- [ui/org.omnetpp.cdt/src/org/omnetpp/cdt/ui/MakemakeOptionsPanel.java](ui/org.omnetpp.cdt/src/org/omnetpp/cdt/ui/MakemakeOptionsPanel.java)
- [ui/org.omnetpp.cdt/src/org/omnetpp/cdt/ui/MessageDialogWithCombo.java](ui/org.omnetpp.cdt/src/org/omnetpp/cdt/ui/MessageDialogWithCombo.java)
- [ui/org.omnetpp.cdt/src/org/omnetpp/cdt/ui/ProjectConfigurationUtils.java](ui/org.omnetpp.cdt/src/org/omnetpp/cdt/ui/ProjectConfigurationUtils.java)
- [ui/org.omnetpp.cdt/src/org/omnetpp/cdt/ui/ProjectFeaturesListener.java](ui/org.omnetpp.cdt/src/org/omnetpp/cdt/ui/ProjectFeaturesListener.java)
- [ui/org.omnetpp.cdt/src/org/omnetpp/cdt/ui/ProjectFeaturesPropertyPage.java](ui/org.omnetpp.cdt/src/org/omnetpp/cdt/ui/ProjectFeaturesPropertyPage.java)
- [ui/org.omnetpp.cdt/src/org/omnetpp/cdt/ui/ProjectMakemakePropertyPage.java](ui/org.omnetpp.cdt/src/org/omnetpp/cdt/ui/ProjectMakemakePropertyPage.java)
- [ui/org.omnetpp.cdt/src/org/omnetpp/cdt/wizard/FileBasedProjectTemplate.java](ui/org.omnetpp.cdt/src/org/omnetpp/cdt/wizard/FileBasedProjectTemplate.java)
- [ui/org.omnetpp.cdt/src/org/omnetpp/cdt/wizard/OmnetppCCProjectWizard.java](ui/org.omnetpp.cdt/src/org/omnetpp/cdt/wizard/OmnetppCCProjectWizard.java)
- [ui/org.omnetpp.cdt/template/emptylargeproject/template.properties](ui/org.omnetpp.cdt/template/emptylargeproject/template.properties)
- [ui/org.omnetpp.cdt/template/sourcesink/template.properties](ui/org.omnetpp.cdt/template/sourcesink/template.properties)
- [ui/org.omnetpp.cdt/template/tictoc/template.properties](ui/org.omnetpp.cdt/template/tictoc/template.properties)
- [ui/org.omnetpp.common.core/src/org/omnetpp/common/ui/GenericTreeLabelProvider.java](ui/org.omnetpp.common.core/src/org/omnetpp/common/ui/GenericTreeLabelProvider.java)
- [ui/org.omnetpp.common.core/src/org/omnetpp/common/ui/InputDialog.java](ui/org.omnetpp.common.core/src/org/omnetpp/common/ui/InputDialog.java)
- [ui/org.omnetpp.common.core/src/org/omnetpp/common/util/DisplayUtils.java](ui/org.omnetpp.common.core/src/org/omnetpp/common/util/DisplayUtils.java)
- [ui/org.omnetpp.common.core/src/org/omnetpp/common/util/StringUtils.java](ui/org.omnetpp.common.core/src/org/omnetpp/common/util/StringUtils.java)
- [ui/org.omnetpp.common/plugin.xml](ui/org.omnetpp.common/plugin.xml)
- [ui/org.omnetpp.common/src/org/omnetpp/common/IConstants.java](ui/org.omnetpp.common/src/org/omnetpp/common/IConstants.java)
- [ui/org.omnetpp.common/src/org/omnetpp/common/OmnetppDirs.java](ui/org.omnetpp.common/src/org/omnetpp/common/OmnetppDirs.java)
- [ui/org.omnetpp.common/src/org/omnetpp/common/OmnetppUtils.java](ui/org.omnetpp.common/src/org/omnetpp/common/OmnetppUtils.java)
- [ui/org.omnetpp.common/src/org/omnetpp/common/editor/OpenWebBrowserHandler.java](ui/org.omnetpp.common/src/org/omnetpp/common/editor/OpenWebBrowserHandler.java)
- [ui/org.omnetpp.common/src/org/omnetpp/common/editor/WebBrowserEditor.java](ui/org.omnetpp.common/src/org/omnetpp/common/editor/WebBrowserEditor.java)
- [ui/org.omnetpp.common/src/org/omnetpp/common/eventlog/EventLogEditor.java](ui/org.omnetpp.common/src/org/omnetpp/common/eventlog/EventLogEditor.java)
- [ui/org.omnetpp.common/src/org/omnetpp/common/eventlog/EventLogEntryPropertySource.java](ui/org.omnetpp.common/src/org/omnetpp/common/eventlog/EventLogEntryPropertySource.java)
- [ui/org.omnetpp.common/src/org/omnetpp/common/eventlog/EventLogEntryProposalProvider.java](ui/org.omnetpp.common/src/org/omnetpp/common/eventlog/EventLogEntryProposalProvider.java)
- [ui/org.omnetpp.common/src/org/omnetpp/common/eventlog/EventLogEntryReference.java](ui/org.omnetpp.common/src/org/omnetpp/common/eventlog/EventLogEntryReference.java)
- [ui/org.omnetpp.common/src/org/omnetpp/common/eventlog/EventLogFilterParameters.java](ui/org.omnetpp.common/src/org/omnetpp/common/eventlog/EventLogFilterParameters.java)
- [ui/org.omnetpp.common/src/org/omnetpp/common/eventlog/EventLogInput.java](ui/org.omnetpp.common/src/org/omnetpp/common/eventlog/EventLogInput.java)
- [ui/org.omnetpp.common/src/org/omnetpp/common/eventlog/EventLogProgressManager.java](ui/org.omnetpp.common/src/org/omnetpp/common/eventlog/EventLogProgressManager.java)
- [ui/org.omnetpp.common/src/org/omnetpp/common/eventlog/EventLogPropertySourceProvider.java](ui/org.omnetpp.common/src/org/omnetpp/common/eventlog/EventLogPropertySourceProvider.java)
- [ui/org.omnetpp.common/src/org/omnetpp/common/eventlog/EventLogSelection.java](ui/org.omnetpp.common/src/org/omnetpp/common/eventlog/EventLogSelection.java)
- [ui/org.omnetpp.common/src/org/omnetpp/common/eventlog/EventLogView.java](ui/org.omnetpp.common/src/org/omnetpp/common/eventlog/EventLogView.java)
- [ui/org.omnetpp.common/src/org/omnetpp/common/eventlog/EventNumberRangeSet.java](ui/org.omnetpp.common/src/org/omnetpp/common/eventlog/EventNumberRangeSet.java)
- [ui/org.omnetpp.common/src/org/omnetpp/common/eventlog/FilterEventLogDialog.java](ui/org.omnetpp.common/src/org/omnetpp/common/eventlog/FilterEventLogDialog.java)
- [ui/org.omnetpp.common/src/org/omnetpp/common/eventlog/GotoEventDialog.java](ui/org.omnetpp.common/src/org/omnetpp/common/eventlog/GotoEventDialog.java)
- [ui/org.omnetpp.common/src/org/omnetpp/common/eventlog/GotoSimulationTimeDialog.java](ui/org.omnetpp.common/src/org/omnetpp/common/eventlog/GotoSimulationTimeDialog.java)
- [ui/org.omnetpp.common/src/org/omnetpp/common/eventlog/IEventLogSelection.java](ui/org.omnetpp.common/src/org/omnetpp/common/eventlog/IEventLogSelection.java)
- [ui/org.omnetpp.common/src/org/omnetpp/common/eventlog/ModuleTreeItem.java](ui/org.omnetpp.common/src/org/omnetpp/common/eventlog/ModuleTreeItem.java)
- [ui/org.omnetpp.common/src/org/omnetpp/common/eventlog/ModuleTreeViewer.java](ui/org.omnetpp.common/src/org/omnetpp/common/eventlog/ModuleTreeViewer.java)
- [ui/org.omnetpp.common/src/org/omnetpp/common/project/NedSourceFoldersConfiguration.java](ui/org.omnetpp.common/src/org/omnetpp/common/project/NedSourceFoldersConfiguration.java)
- [ui/org.omnetpp.common/src/org/omnetpp/common/project/ProjectUtils.java](ui/org.omnetpp.common/src/org/omnetpp/common/project/ProjectUtils.java)
- [ui/org.omnetpp.common/src/org/omnetpp/common/virtualtable/IVirtualContentWidget.java](ui/org.omnetpp.common/src/org/omnetpp/common/virtualtable/IVirtualContentWidget.java)
- [ui/org.omnetpp.common/src/org/omnetpp/common/virtualtable/IVirtualTableContentProvider.java](ui/org.omnetpp.common/src/org/omnetpp/common/virtualtable/IVirtualTableContentProvider.java)
- [ui/org.omnetpp.common/src/org/omnetpp/common/virtualtable/LongVirtualTableContentProvider.java](ui/org.omnetpp.common/src/org/omnetpp/common/virtualtable/LongVirtualTableContentProvider.java)
- [ui/org.omnetpp.common/src/org/omnetpp/common/virtualtable/VirtualTable.java](ui/org.omnetpp.common/src/org/omnetpp/common/virtualtable/VirtualTable.java)
- [ui/org.omnetpp.common/src/org/omnetpp/common/wizard/XSWTDataBinding.java](ui/org.omnetpp.common/src/org/omnetpp/common/wizard/XSWTDataBinding.java)
- [ui/org.omnetpp.common/src/org/omnetpp/common/wizard/support/FileLink.java](ui/org.omnetpp.common/src/org/omnetpp/common/wizard/support/FileLink.java)
- [ui/org.omnetpp.common/src/org/omnetpp/common/wizards/NewOmnetppProjectWizard.java](ui/org.omnetpp.common/src/org/omnetpp/common/wizards/NewOmnetppProjectWizard.java)
- [ui/org.omnetpp.dsp/.classpath](ui/org.omnetpp.dsp/.classpath)
- [ui/org.omnetpp.dsp/plugin.xml](ui/org.omnetpp.dsp/plugin.xml)
- [ui/org.omnetpp.dsp/src/org/omnetpp/dsp/DSPUtils.java](ui/org.omnetpp.dsp/src/org/omnetpp/dsp/DSPUtils.java)
- [ui/org.omnetpp.dsp/src/org/omnetpp/dsp/launch/SimulationDSPLaunchDelegate.java](ui/org.omnetpp.dsp/src/org/omnetpp/dsp/launch/SimulationDSPLaunchDelegate.java)
- [ui/org.omnetpp.eventlogtable/src/org/omnetpp/eventlogtable/editors/EventLogTableContributor.java](ui/org.omnetpp.eventlogtable/src/org/omnetpp/eventlogtable/editors/EventLogTableContributor.java)
- [ui/org.omnetpp.eventlogtable/src/org/omnetpp/eventlogtable/editors/EventLogTableEditor.java](ui/org.omnetpp.eventlogtable/src/org/omnetpp/eventlogtable/editors/EventLogTableEditor.java)
- [ui/org.omnetpp.eventlogtable/src/org/omnetpp/eventlogtable/editors/EventLogTableLocation.java](ui/org.omnetpp.eventlogtable/src/org/omnetpp/eventlogtable/editors/EventLogTableLocation.java)
- [ui/org.omnetpp.eventlogtable/src/org/omnetpp/eventlogtable/editors/EventLogTableView.java](ui/org.omnetpp.eventlogtable/src/org/omnetpp/eventlogtable/editors/EventLogTableView.java)
- [ui/org.omnetpp.eventlogtable/src/org/omnetpp/eventlogtable/widgets/EventLogTable.java](ui/org.omnetpp.eventlogtable/src/org/omnetpp/eventlogtable/widgets/EventLogTable.java)
- [ui/org.omnetpp.eventlogtable/src/org/omnetpp/eventlogtable/widgets/EventLogTableContentProvider.java](ui/org.omnetpp.eventlogtable/src/org/omnetpp/eventlogtable/widgets/EventLogTableContentProvider.java)
- [ui/org.omnetpp.eventlogtable/src/org/omnetpp/eventlogtable/widgets/EventLogTableRowRenderer.java](ui/org.omnetpp.eventlogtable/src/org/omnetpp/eventlogtable/widgets/EventLogTableRowRenderer.java)
- [ui/org.omnetpp.ide.nativelibs.win32.x86_64/build.properties](ui/org.omnetpp.ide.nativelibs.win32.x86_64/build.properties)
- [ui/org.omnetpp.ide.nativelibs/common.i](ui/org.omnetpp.ide.nativelibs/common.i)
- [ui/org.omnetpp.ide.nativelibs/eventlog.i](ui/org.omnetpp.ide.nativelibs/eventlog.i)
- [ui/org.omnetpp.ide.nativelibs/jprogressmonitor.cc](ui/org.omnetpp.ide.nativelibs/jprogressmonitor.cc)
- [ui/org.omnetpp.ide.nativelibs/jprogressmonitor.h](ui/org.omnetpp.ide.nativelibs/jprogressmonitor.h)
- [ui/org.omnetpp.ide.nativelibs/loadlib.i](ui/org.omnetpp.ide.nativelibs/loadlib.i)
- [ui/org.omnetpp.ide.nativelibs/map_oldapi.i](ui/org.omnetpp.ide.nativelibs/map_oldapi.i)
- [ui/org.omnetpp.ide.nativelibs/nedxml.i](ui/org.omnetpp.ide.nativelibs/nedxml.i)
- [ui/org.omnetpp.ide.nativelibs/stacktrace.i](ui/org.omnetpp.ide.nativelibs/stacktrace.i)
- [ui/org.omnetpp.inifile.editor/css/default.css](ui/org.omnetpp.inifile.editor/css/default.css)
- [ui/org.omnetpp.inifile.editor/plugin.xml](ui/org.omnetpp.inifile.editor/plugin.xml)
- [ui/org.omnetpp.inifile.editor/src/org/omnetpp/inifile/editor/InifileEditorPreferencePage.java](ui/org.omnetpp.inifile.editor/src/org/omnetpp/inifile/editor/InifileEditorPreferencePage.java)
- [ui/org.omnetpp.inifile.editor/src/org/omnetpp/inifile/editor/contentassist/InifileValueContentProposalProvider.java](ui/org.omnetpp.inifile.editor/src/org/omnetpp/inifile/editor/contentassist/InifileValueContentProposalProvider.java)
- [ui/org.omnetpp.inifile.editor/src/org/omnetpp/inifile/editor/form/CheckboxFieldEditor.java](ui/org.omnetpp.inifile.editor/src/org/omnetpp/inifile/editor/form/CheckboxFieldEditor.java)
- [ui/org.omnetpp.inifile.editor/src/org/omnetpp/inifile/editor/form/CheckboxTableFieldEditor.java](ui/org.omnetpp.inifile.editor/src/org/omnetpp/inifile/editor/form/CheckboxTableFieldEditor.java)
- [ui/org.omnetpp.inifile.editor/src/org/omnetpp/inifile/editor/form/CheckboxTableFieldEditor2.java](ui/org.omnetpp.inifile.editor/src/org/omnetpp/inifile/editor/form/CheckboxTableFieldEditor2.java)
- [ui/org.omnetpp.inifile.editor/src/org/omnetpp/inifile/editor/form/ComboFieldEditor.java](ui/org.omnetpp.inifile.editor/src/org/omnetpp/inifile/editor/form/ComboFieldEditor.java)
- [ui/org.omnetpp.inifile.editor/src/org/omnetpp/inifile/editor/form/ComboTableFieldEditor.java](ui/org.omnetpp.inifile.editor/src/org/omnetpp/inifile/editor/form/ComboTableFieldEditor.java)
- [ui/org.omnetpp.inifile.editor/src/org/omnetpp/inifile/editor/form/ExpandableCheckboxFieldEditor.java](ui/org.omnetpp.inifile.editor/src/org/omnetpp/inifile/editor/form/ExpandableCheckboxFieldEditor.java)
- [ui/org.omnetpp.inifile.editor/src/org/omnetpp/inifile/editor/form/ExpandableComboFieldEditor.java](ui/org.omnetpp.inifile.editor/src/org/omnetpp/inifile/editor/form/ExpandableComboFieldEditor.java)
- [ui/org.omnetpp.inifile.editor/src/org/omnetpp/inifile/editor/form/ExpandableFieldEditor.java](ui/org.omnetpp.inifile.editor/src/org/omnetpp/inifile/editor/form/ExpandableFieldEditor.java)
- [ui/org.omnetpp.inifile.editor/src/org/omnetpp/inifile/editor/form/ExpandableTextFieldEditor.java](ui/org.omnetpp.inifile.editor/src/org/omnetpp/inifile/editor/form/ExpandableTextFieldEditor.java)
- [ui/org.omnetpp.inifile.editor/src/org/omnetpp/inifile/editor/form/FieldEditor.java](ui/org.omnetpp.inifile.editor/src/org/omnetpp/inifile/editor/form/FieldEditor.java)
- [ui/org.omnetpp.inifile.editor/src/org/omnetpp/inifile/editor/form/FormPage.java](ui/org.omnetpp.inifile.editor/src/org/omnetpp/inifile/editor/form/FormPage.java)
- [ui/org.omnetpp.inifile.editor/src/org/omnetpp/inifile/editor/form/GenericConfigPage.java](ui/org.omnetpp.inifile.editor/src/org/omnetpp/inifile/editor/form/GenericConfigPage.java)
- [ui/org.omnetpp.inifile.editor/src/org/omnetpp/inifile/editor/form/InifileFormEditor.java](ui/org.omnetpp.inifile.editor/src/org/omnetpp/inifile/editor/form/InifileFormEditor.java)
- [ui/org.omnetpp.inifile.editor/src/org/omnetpp/inifile/editor/form/RawConfigPage.java](ui/org.omnetpp.inifile.editor/src/org/omnetpp/inifile/editor/form/RawConfigPage.java)
- [ui/org.omnetpp.inifile.editor/src/org/omnetpp/inifile/editor/form/TableFieldEditor.java](ui/org.omnetpp.inifile.editor/src/org/omnetpp/inifile/editor/form/TableFieldEditor.java)
- [ui/org.omnetpp.inifile.editor/src/org/omnetpp/inifile/editor/form/TextFieldEditor.java](ui/org.omnetpp.inifile.editor/src/org/omnetpp/inifile/editor/form/TextFieldEditor.java)
- [ui/org.omnetpp.inifile.editor/src/org/omnetpp/inifile/editor/form/TextTableFieldEditor.java](ui/org.omnetpp.inifile.editor/src/org/omnetpp/inifile/editor/form/TextTableFieldEditor.java)
- [ui/org.omnetpp.inifile.editor/src/org/omnetpp/inifile/editor/views/NedInheritanceView.java](ui/org.omnetpp.inifile.editor/src/org/omnetpp/inifile/editor/views/NedInheritanceView.java)
- [ui/org.omnetpp.launch/plugin.xml](ui/org.omnetpp.launch/plugin.xml)
- [ui/org.omnetpp.launch/src/org/omnetpp/launch/IOmnetppLaunchConstants.java](ui/org.omnetpp.launch/src/org/omnetpp/launch/IOmnetppLaunchConstants.java)
- [ui/org.omnetpp.launch/src/org/omnetpp/launch/LaunchPlugin.java](ui/org.omnetpp.launch/src/org/omnetpp/launch/LaunchPlugin.java)
- [ui/org.omnetpp.launch/src/org/omnetpp/launch/LaunchStartup.java](ui/org.omnetpp.launch/src/org/omnetpp/launch/LaunchStartup.java)
- [ui/org.omnetpp.launch/src/org/omnetpp/launch/SimulationLaunchConfigurationTabGroup.java](ui/org.omnetpp.launch/src/org/omnetpp/launch/SimulationLaunchConfigurationTabGroup.java)
- [ui/org.omnetpp.launch/src/org/omnetpp/launch/SimulationLaunchShortcut.java](ui/org.omnetpp.launch/src/org/omnetpp/launch/SimulationLaunchShortcut.java)
- [ui/org.omnetpp.launch/src/org/omnetpp/launch/SimulationLauncherJob.java](ui/org.omnetpp.launch/src/org/omnetpp/launch/SimulationLauncherJob.java)
- [ui/org.omnetpp.launch/src/org/omnetpp/launch/SimulationRunLaunchDelegate.java](ui/org.omnetpp.launch/src/org/omnetpp/launch/SimulationRunLaunchDelegate.java)
- [ui/org.omnetpp.launch/src/org/omnetpp/launch/tabs/OmnetppLaunchUtils.java](ui/org.omnetpp.launch/src/org/omnetpp/launch/tabs/OmnetppLaunchUtils.java)
- [ui/org.omnetpp.launch/src/org/omnetpp/launch/tabs/OmnetppMainTab.java](ui/org.omnetpp.launch/src/org/omnetpp/launch/tabs/OmnetppMainTab.java)
- [ui/org.omnetpp.main/omnetpp_style.xml](ui/org.omnetpp.main/omnetpp_style.xml)
- [ui/org.omnetpp.main/plugin.xml](ui/org.omnetpp.main/plugin.xml)
- [ui/org.omnetpp.main/plugin_customization.ini](ui/org.omnetpp.main/plugin_customization.ini)
- [ui/org.omnetpp.main/src/org/omnetpp/ide/OmnetppDynamicPluginLoader.java](ui/org.omnetpp.main/src/org/omnetpp/ide/OmnetppDynamicPluginLoader.java)
- [ui/org.omnetpp.main/src/org/omnetpp/ide/OmnetppMainPlugin.java](ui/org.omnetpp.main/src/org/omnetpp/ide/OmnetppMainPlugin.java)
- [ui/org.omnetpp.main/src/org/omnetpp/ide/OmnetppStartup.java](ui/org.omnetpp.main/src/org/omnetpp/ide/OmnetppStartup.java)
- [ui/org.omnetpp.main/src/org/omnetpp/ide/ReportBugHandler.java](ui/org.omnetpp.main/src/org/omnetpp/ide/ReportBugHandler.java)
- [ui/org.omnetpp.main/src/org/omnetpp/ide/VersionChecker.java](ui/org.omnetpp.main/src/org/omnetpp/ide/VersionChecker.java)
- [ui/org.omnetpp.main/src/org/omnetpp/ide/installer/AbstractProjectInstaller.java](ui/org.omnetpp.main/src/org/omnetpp/ide/installer/AbstractProjectInstaller.java)
- [ui/org.omnetpp.main/src/org/omnetpp/ide/installer/DefaultProjectInstaller.java](ui/org.omnetpp.main/src/org/omnetpp/ide/installer/DefaultProjectInstaller.java)
- [ui/org.omnetpp.main/src/org/omnetpp/ide/installer/FirstStepsDialog.java](ui/org.omnetpp.main/src/org/omnetpp/ide/installer/FirstStepsDialog.java)
- [ui/org.omnetpp.main/src/org/omnetpp/ide/installer/InstallProjectJob.java](ui/org.omnetpp.main/src/org/omnetpp/ide/installer/InstallProjectJob.java)
- [ui/org.omnetpp.main/src/org/omnetpp/ide/installer/InstallProjectTask.java](ui/org.omnetpp.main/src/org/omnetpp/ide/installer/InstallProjectTask.java)
- [ui/org.omnetpp.main/src/org/omnetpp/ide/installer/InstallSimulationModelsDialog.java](ui/org.omnetpp.main/src/org/omnetpp/ide/installer/InstallSimulationModelsDialog.java)
- [ui/org.omnetpp.main/src/org/omnetpp/ide/installer/InstallSimulationModelsHandler.java](ui/org.omnetpp.main/src/org/omnetpp/ide/installer/InstallSimulationModelsHandler.java)
- [ui/org.omnetpp.main/src/org/omnetpp/ide/installer/OnClosingWelcomeView.java](ui/org.omnetpp.main/src/org/omnetpp/ide/installer/OnClosingWelcomeView.java)
- [ui/org.omnetpp.main/src/org/omnetpp/ide/installer/ProjectDescription.java](ui/org.omnetpp.main/src/org/omnetpp/ide/installer/ProjectDescription.java)
- [ui/org.omnetpp.main/src/org/omnetpp/ide/installer/ProjectInstallationOptions.java](ui/org.omnetpp.main/src/org/omnetpp/ide/installer/ProjectInstallationOptions.java)
- [ui/org.omnetpp.main/src/org/omnetpp/ide/variables/ImagePathResolver.java](ui/org.omnetpp.main/src/org/omnetpp/ide/variables/ImagePathResolver.java)
- [ui/org.omnetpp.main/src/org/omnetpp/ide/variables/NedPackageExclusionsResolver.java](ui/org.omnetpp.main/src/org/omnetpp/ide/variables/NedPackageExclusionsResolver.java)
- [ui/org.omnetpp.main/src/org/omnetpp/ide/variables/NedPathResolver.java](ui/org.omnetpp.main/src/org/omnetpp/ide/variables/NedPathResolver.java)
- [ui/org.omnetpp.main/src/org/omnetpp/ide/variables/OmnetppDirResolver.java](ui/org.omnetpp.main/src/org/omnetpp/ide/variables/OmnetppDirResolver.java)
- [ui/org.omnetpp.ned.core/src/org/omnetpp/ned/core/NedTypeHierarchyUtil.java](ui/org.omnetpp.ned.core/src/org/omnetpp/ned/core/NedTypeHierarchyUtil.java)
- [ui/org.omnetpp.ned.core/src/org/omnetpp/ned/core/ui/misc/NedSourceFoldersPropertyPage.java](ui/org.omnetpp.ned.core/src/org/omnetpp/ned/core/ui/misc/NedSourceFoldersPropertyPage.java)
- [ui/org.omnetpp.ned.editor/src/org/omnetpp/ned/editor/text/actions/OpenTypeHierarchyAction.java](ui/org.omnetpp.ned.editor/src/org/omnetpp/ned/editor/text/actions/OpenTypeHierarchyAction.java)
- [ui/org.omnetpp.ned.model/src/org/omnetpp/ned/model/ex/PropertyElementEx.java](ui/org.omnetpp.ned.model/src/org/omnetpp/ned/model/ex/PropertyElementEx.java)
- [ui/org.omnetpp.scave/src/org/omnetpp/scave/ScavePlugin.java](ui/org.omnetpp.scave/src/org/omnetpp/scave/ScavePlugin.java)
- [ui/org.omnetpp.scave/src/org/omnetpp/scave/actions/InputFileDialog.java](ui/org.omnetpp.scave/src/org/omnetpp/scave/actions/InputFileDialog.java)
- [ui/org.omnetpp.scave/src/org/omnetpp/scave/editors/datatable/FilteredDataTabFolder.java](ui/org.omnetpp.scave/src/org/omnetpp/scave/editors/datatable/FilteredDataTabFolder.java)
- [ui/org.omnetpp.scave/src/org/omnetpp/scave/views/VectorBrowserView.java](ui/org.omnetpp.scave/src/org/omnetpp/scave/views/VectorBrowserView.java)
- [ui/org.omnetpp.sequencechart/src/org/omnetpp/sequencechart/editors/SequenceChartContributor.java](ui/org.omnetpp.sequencechart/src/org/omnetpp/sequencechart/editors/SequenceChartContributor.java)
- [ui/org.omnetpp.sequencechart/src/org/omnetpp/sequencechart/widgets/SequenceChart.java](ui/org.omnetpp.sequencechart/src/org/omnetpp/sequencechart/widgets/SequenceChart.java)

</details>



The OMNeT++ IDE is built upon the Eclipse platform, extending the C/C++ Development Tooling (CDT) to support simulation-specific build workflows, configuration management, and execution. This integration encompasses specialized build managers for Makefile generation, a robust simulation launch framework, and high-performance viewers for large event log and sequence chart data.

## Build System Integration

OMNeT++ projects utilize a specialized build pipeline that manages metadata for features and Makefile generation before invoking the standard CDT build process.

### MakefileBuilder and MetaMakemake
The `MakefileBuilder` is an incremental project builder registered with the ID `org.omnetpp.cdt.MakefileBuilder` [ui/org.omnetpp.cdt/src/org/omnetpp/cdt/build/MakefileBuilder.java:56-56](). It ensures that Makefiles are kept up-to-date by analyzing the project structure and user-defined options.

Key responsibilities include:
*   **Order Validation**: Checking that the OMNeT++ builder precedes the CDT builder in the project description [ui/org.omnetpp.cdt/src/org/omnetpp/cdt/build/MakefileBuilder.java:160-170]().
*   **Makefile Generation**: Invoking `generateMakefiles()` which translates high-level project options into `opp_makemake` commands [ui/org.omnetpp.cdt/src/org/omnetpp/cdt/build/MakefileBuilder.java:80-80]().
*   **Error Synchronization**: Using `ProblemMarkerSynchronizer` to manage build-related error markers in the Eclipse Problems view [ui/org.omnetpp.cdt/src/org/omnetpp/cdt/build/MakefileBuilder.java:68-68]().
*   **Feature Validation**: Triggering `ProjectFeaturesManager.adjustProjectState()` to ensure CDT configuration matches enabled features [ui/org.omnetpp.cdt/src/org/omnetpp/cdt/build/MakefileBuilder.java:120-130]().

The `MetaMakemake` class is used by the builder to perform the actual translation of `MakemakeOptions` into command-line arguments for the `opp_makemake` tool [ui/org.omnetpp.cdt/src/org/omnetpp/cdt/build/MetaMakemake.java:59-60]().

### Project Features Management
The `ProjectFeaturesManager` handles the `.oppfeatures` file, allowing users to enable or disable optional project components (e.g., INET features like "TCP" or "IPv6") [ui/org.omnetpp.cdt/src/org/omnetpp/cdt/build/ProjectFeaturesManager.java:69-72]().
*   **State Persistence**: Feature enablements are stored in `.oppfeaturestate` [ui/org.omnetpp.cdt/src/org/omnetpp/cdt/build/ProjectFeaturesManager.java:63-63]().
*   **CDT Adjustment**: When features change, the manager updates CDT's include paths, source folders, and preprocessor symbols via `adjustProjectState()` [ui/org.omnetpp.cdt/src/org/omnetpp/cdt/build/ProjectFeaturesManager.java:169-175]().
*   **Symbol Generation**: It generates a C++ header file (the "defines file") containing macros for enabled features [ui/org.omnetpp.cdt/src/org/omnetpp/cdt/build/ProjectFeaturesManager.java:96-104]().

### MakemakeOptions
The `MakemakeOptions` class encapsulates the configuration for a single directory, such as whether it produces an executable, a shared library, or a static library [ui/org.omnetpp.cdt/src/org/omnetpp/cdt/build/MakemakeOptions.java:57-58](). These options are typically edited via the `MakemakeOptionsPanel`, which provides a multi-tab UI for Target, Scope, Compile, and Link settings [ui/org.omnetpp.cdt/src/org/omnetpp/cdt/ui/MakemakeOptionsPanel.java:167-172]().

**Sources:** [ui/org.omnetpp.cdt/src/org/omnetpp/cdt/build/MakefileBuilder.java:54-108](), [ui/org.omnetpp.cdt/src/org/omnetpp/cdt/build/ProjectFeaturesManager.java:63-110](), [ui/org.omnetpp.cdt/src/org/omnetpp/cdt/ui/MakemakeOptionsPanel.java:153-183](), [ui/org.omnetpp.cdt/src/org/omnetpp/cdt/build/MakemakeOptions.java:57-58]().

---

## Simulation Launch Framework

The launch framework provides the bridge between the Eclipse IDE and the simulation executable (usually `opp_run`).

### Launch Configuration and UI
The `OmnetppMainTab` is the primary UI for configuring a simulation run [ui/org.omnetpp.launch/src/org/omnetpp/launch/tabs/OmnetppMainTab.java:82-82](). It manages parameters such as:
*   **Executable**: Path to the simulation binary or `opp_run` [ui/org.omnetpp.launch/src/org/omnetpp/launch/tabs/OmnetppMainTab.java:87-89]().
*   **Inifile and Config**: Selection of the `.ini` file and the specific `[Config]` section [ui/org.omnetpp.launch/src/org/omnetpp/launch/tabs/OmnetppMainTab.java:96-97]().
*   **Environment**: Setting `NED_PATH`, `LD_LIBRARY_PATH`, and `OMNETPP_IMAGE_PATH` using `OmnetppLaunchUtils` [ui/org.omnetpp.launch/src/org/omnetpp/launch/tabs/OmnetppLaunchUtils.java:95-100]().

### SimulationLauncherJob
When a launch is triggered, the `SimulationLauncherJob` handles the background execution [ui/org.omnetpp.launch/src/org/omnetpp/launch/SimulationLauncherJob.java:38-38](). It calculates the necessary command-line arguments using `OmnetppLaunchUtils.createCommandLine()` [ui/org.omnetpp.launch/src/org/omnetpp/launch/SimulationLauncherJob.java:104-104]() and manages the process lifecycle within the Eclipse Debug framework. It tracks simulation progress and handles user cancellation by terminating the native process [ui/org.omnetpp.launch/src/org/omnetpp/launch/SimulationLauncherJob.java:128-141]().

### Launch Data Flow
| Component | Role |
| :--- | :--- |
| `OmnetppMainTab` | Collects user input (Ini file, Config, Run numbers) [ui/org.omnetpp.launch/src/org/omnetpp/launch/tabs/OmnetppMainTab.java:82-125]() |
| `OmnetppLaunchUtils` | Resolves variables, environment strings, and enumerates ini sections [ui/org.omnetpp.launch/src/org/omnetpp/launch/tabs/OmnetppLaunchUtils.java:94-130]() |
| `SimulationLauncherJob` | Spawns the native process and redirects output to the Eclipse Console [ui/org.omnetpp.launch/src/org/omnetpp/launch/SimulationLauncherJob.java:117-120]() |

**Sources:** [ui/org.omnetpp.launch/src/org/omnetpp/launch/tabs/OmnetppMainTab.java:82-155](), [ui/org.omnetpp.launch/src/org/omnetpp/launch/tabs/OmnetppLaunchUtils.java:94-160](), [ui/org.omnetpp.launch/src/org/omnetpp/launch/SimulationLauncherJob.java:38-160]().

---

## Ini File Editor and Analysis

The Ini file editor provides a form-based and text-based interface for editing `omnetpp.ini` files.

### Inifile Parsing and Analysis
The editor uses an `InifileParser` to read configuration files and handle `include` directives recursively via `ConfigEnumeratorCallback` [ui/org.omnetpp.launch/src/org/omnetpp/launch/tabs/OmnetppLaunchUtils.java:114-158]().

### ConfigRegistry and Form Pages
The `ConfigRegistry` contains the definitive list of all supported OMNeT++ configuration options (e.g., `sim-time-limit`, `cpu-time-limit`) [ui/org.omnetpp.inifile.editor/src/org/omnetpp/inifile/editor/form/GenericConfigPage.java:10-10](). The `GenericConfigPage` uses this registry to dynamically build form-based editors categorized into groups like `CAT_GENERAL`, `CAT_SCENARIO`, or `CAT_EVENTLOG` [ui/org.omnetpp.inifile.editor/src/org/omnetpp/inifile/editor/form/GenericConfigPage.java:43-58]().

**Sources:** [ui/org.omnetpp.launch/src/org/omnetpp/launch/tabs/OmnetppLaunchUtils.java:114-160](), [ui/org.omnetpp.inifile.editor/src/org/omnetpp/inifile/editor/form/GenericConfigPage.java:39-127]().

---

## Native Library Bridge (SWIG)

To achieve high performance for log processing and result analysis, the IDE uses a native C++ engine accessed via Java JNI.

### Performance Architecture
The native bridge allows the Java-based UI to query millions of events stored in an `.elog` file without loading the entire file into the JVM heap. The C++ `FileReader` and `EventLog` classes manage indexed access to the disk [ui/org.omnetpp.sequencechart/src/org/omnetpp/sequencechart/widgets/SequenceChart.java:104-109](). These are exposed to Java through SWIG interface files such as `eventlog.i` and `common.i`.

**Sources:** [ui/org.omnetpp.sequencechart/src/org/omnetpp/sequencechart/widgets/SequenceChart.java:104-109](), [ui/org.omnetpp.eventlogtable/src/org/omnetpp/eventlogtable/widgets/EventLogTable.java:47-52]().

---

## Visualization: Sequence Chart and Event Log Table

OMNeT++ provides specialized widgets for inspecting simulation execution history.

### SequenceChart
The `SequenceChart` is a custom `CachingCanvas` that visualizes message exchanges between modules [ui/org.omnetpp.sequencechart/src/org/omnetpp/sequencechart/widgets/SequenceChart.java:150-153]().
*   **Axes**: Horizontal lines representing modules, ordered by `IAxisRenderer` implementations like `AxisOrderByModuleId` or `ManualAxisOrder` [ui/org.omnetpp.sequencechart/src/org/omnetpp/sequencechart/widgets/SequenceChart.java:131-138]().
*   **Dependencies**: Arrows representing message sends and reuse, managed by `SequenceChartFacade` [ui/org.omnetpp.sequencechart/src/org/omnetpp/sequencechart/widgets/SequenceChart.java:107-107]().

### EventLogTable
The `EventLogTable` is a `VirtualTable` that displays a spreadsheet-like view of events [ui/org.omnetpp.eventlogtable/src/org/omnetpp/eventlogtable/widgets/EventLogTable.java:56-59]().
*   **Virtualization**: It uses an `EventLogTableContentProvider` to fetch `EventLogEntryReference` objects on demand from the native `EventLogTableFacade` [ui/org.omnetpp.eventlogtable/src/org/omnetpp/eventlogtable/widgets/EventLogTable.java:146-150]().
*   **Rendering**: The `EventLogTableRowRenderer` handles the drawing of event details, supporting both raw and descriptive modes [ui/org.omnetpp.eventlogtable/src/org/omnetpp/eventlogtable/widgets/EventLogTable.java:133-135]().

### Diagram: Event Log Data Flow
This diagram shows how native C++ entities are bridged to Eclipse UI components.

Title: Event Log Data Flow
```mermaid
graph TD
    subgraph "Native_C++_Space_(SWIG_wrapped)"
        EL["omnetpp::eventlog::EventLog"]
        FEL["omnetpp::eventlog::FilteredEventLog"]
        FR["omnetpp::eventlog::FileReader"]
    end

    subgraph "SWIG_JNI_Bridge_Facades"
        SC_FACADE["SequenceChartFacade"]
        EL_FACADE["EventLogTableFacade"]
    end

    subgraph "Java_/_Eclipse_Space"
        SC_WIDGET["SequenceChart_(CachingCanvas)"]
        EL_TABLE["EventLogTable_(VirtualTable)"]
        INPUT["EventLogInput"]
    end

    FR --> EL
    EL --> FEL
    FEL --> SC_FACADE
    FEL --> EL_FACADE
    
    SC_FACADE -- "JNI Call" --> SC_WIDGET
    EL_FACADE -- "JNI Call" --> EL_TABLE
    INPUT -- "Provides Data To" --> SC_WIDGET
    INPUT -- "Provides Data To" --> EL_TABLE
```
**Sources:** [ui/org.omnetpp.sequencechart/src/org/omnetpp/sequencechart/widgets/SequenceChart.java:100-115](), [ui/org.omnetpp.eventlogtable/src/org/omnetpp/eventlogtable/widgets/EventLogTable.java:69-72](), [ui/org.omnetpp.eventlogtable/src/org/omnetpp/eventlogtable/widgets/EventLogTable.java:143-163]().

---

## System Architecture Diagram

The following diagram maps the high-level IDE integration concepts to specific implementation classes.

Title: IDE Integration Architecture
```mermaid
graph LR
    subgraph "Build_Integration"
        MB["MakefileBuilder"]
        PFM["ProjectFeaturesManager"]
        BS["BuildSpecification"]
    end

    subgraph "Launch_Integration"
        MT["OmnetppMainTab"]
        LUT["OmnetppLaunchUtils"]
        CEC["ConfigEnumeratorCallback"]
        SLJ["SimulationLauncherJob"]
    end

    subgraph "Configuration_Editor"
        CR["ConfigRegistry"]
        GCP["GenericConfigPage"]
        IE["InifileEditor"]
    end

    MB --> PFM
    MB --> BS
    
    MT --> LUT
    LUT --> CEC
    LUT --> SLJ
    
    GCP --> CR
    IE --> GCP
```

**Sources:** [ui/org.omnetpp.cdt/src/org/omnetpp/cdt/build/MakefileBuilder.java:54-75](), [ui/org.omnetpp.launch/src/org/omnetpp/launch/tabs/OmnetppMainTab.java:82-100](), [ui/org.omnetpp.inifile.editor/src/org/omnetpp/inifile/editor/form/GenericConfigPage.java:39-80](), [ui/org.omnetpp.launch/src/org/omnetpp/launch/SimulationLauncherJob.java:38-62]().

## IDE Startup and Project Installer

The IDE startup is managed by the main plugin, which initializes the OMNeT++ environment within Eclipse. For new users, the `InstallSimulationModelsDialog` provides a curated interface to download and install simulation models (like INET) directly from official repositories [ui/org.omnetpp.main/src/org/omnetpp/ide/installer/InstallSimulationModelsDialog.java:49-53](). This process is facilitated by the `DefaultProjectInstaller`, which handles the workspace integration and metadata setup of the downloaded projects [ui/org.omnetpp.main/src/org/omnetpp/ide/installer/DefaultProjectInstaller.java:15-20]().

**Sources:** [ui/org.omnetpp.main/src/org/omnetpp/ide/installer/InstallSimulationModelsDialog.java:49-84](), [ui/org.omnetpp.main/src/org/omnetpp/ide/installer/DefaultProjectInstaller.java:15-20]().

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Version](Version)
- [doc/etc/msg2.dtd](doc/etc/msg2.dtd)
- [doc/src/manual/ChangeLog](doc/src/manual/ChangeLog)
- [doc/src/manual/appendix-chart-api.tex](doc/src/manual/appendix-chart-api.tex)
- [doc/src/manual/tools/extract_chart_api.py](doc/src/manual/tools/extract_chart_api.py)
- [include/omnetpp/ChangeLog](include/omnetpp/ChangeLog)
- [include/omnetpp/ccanvas.h](include/omnetpp/ccanvas.h)
- [include/omnetpp/cchannel.h](include/omnetpp/cchannel.h)
- [include/omnetpp/ccomponent.h](include/omnetpp/ccomponent.h)
- [include/omnetpp/cdataratechannel.h](include/omnetpp/cdataratechannel.h)
- [include/omnetpp/cdelaychannel.h](include/omnetpp/cdelaychannel.h)
- [include/omnetpp/cenvir.h](include/omnetpp/cenvir.h)
- [include/omnetpp/cgate.h](include/omnetpp/cgate.h)
- [include/omnetpp/cmodule.h](include/omnetpp/cmodule.h)
- [include/omnetpp/cmsgpar.h](include/omnetpp/cmsgpar.h)
- [include/omnetpp/cnullenvir.h](include/omnetpp/cnullenvir.h)
- [include/omnetpp/csimplemodule.h](include/omnetpp/csimplemodule.h)
- [include/omnetpp/csimulation.h](include/omnetpp/csimulation.h)
- [include/omnetpp/simkerneldefs.h](include/omnetpp/simkerneldefs.h)
- [python/omnetpp/scave/_version.py](python/omnetpp/scave/_version.py)
- [python/omnetpp/scave/analysis.py](python/omnetpp/scave/analysis.py)
- [python/omnetpp/scave/chart.py](python/omnetpp/scave/chart.py)
- [python/omnetpp/scave/charttemplate.py](python/omnetpp/scave/charttemplate.py)
- [python/omnetpp/scave/ideplot.py](python/omnetpp/scave/ideplot.py)
- [python/omnetpp/scave/impl/chart_charttool.py](python/omnetpp/scave/impl/chart_charttool.py)
- [python/omnetpp/scave/impl/ideplot_matplotlib.py](python/omnetpp/scave/impl/ideplot_matplotlib.py)
- [python/omnetpp/scave/plot.py](python/omnetpp/scave/plot.py)
- [python/omnetpp/scave/results.py](python/omnetpp/scave/results.py)
- [python/omnetpp/scave/utils.py](python/omnetpp/scave/utils.py)
- [python/omnetpp/scave/vectorops.py](python/omnetpp/scave/vectorops.py)
- [python/requirements.txt](python/requirements.txt)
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
- [src/nedxml/msganalyzer.cc](src/nedxml/msganalyzer.cc)
- [src/nedxml/msganalyzer.h](src/nedxml/msganalyzer.h)
- [src/nedxml/msgcodegenerator.cc](src/nedxml/msgcodegenerator.cc)
- [src/nedxml/msgcodegenerator.h](src/nedxml/msgcodegenerator.h)
- [src/nedxml/msgcompiler.cc](src/nedxml/msgcompiler.cc)
- [src/nedxml/msgcompiler.h](src/nedxml/msgcompiler.h)
- [src/nedxml/msggenerator.cc](src/nedxml/msggenerator.cc)
- [src/nedxml/msggenerator.h](src/nedxml/msggenerator.h)
- [src/nedxml/msgtypetable.cc](src/nedxml/msgtypetable.cc)
- [src/nedxml/msgtypetable.h](src/nedxml/msgtypetable.h)
- [src/qtenv/ChangeLog](src/qtenv/ChangeLog)
- [src/scave/ChangeLog](src/scave/ChangeLog)
- [src/sim/ChangeLog](src/sim/ChangeLog)
- [src/sim/ccanvas.cc](src/sim/ccanvas.cc)
- [src/sim/cchannel.cc](src/sim/cchannel.cc)
- [src/sim/ccomponent.cc](src/sim/ccomponent.cc)
- [src/sim/ccomponenttype.cc](src/sim/ccomponenttype.cc)
- [src/sim/cdataratechannel.cc](src/sim/cdataratechannel.cc)
- [src/sim/cdelaychannel.cc](src/sim/cdelaychannel.cc)
- [src/sim/cgate.cc](src/sim/cgate.cc)
- [src/sim/cmodule.cc](src/sim/cmodule.cc)
- [src/sim/cmsgpar.cc](src/sim/cmsgpar.cc)
- [src/sim/csimplemodule.cc](src/sim/csimplemodule.cc)
- [src/sim/csimulation.cc](src/sim/csimulation.cc)
- [src/sim/netbuilder/ChangeLog](src/sim/netbuilder/ChangeLog)
- [src/sim/sim_std.msg](src/sim/sim_std.msg)
- [src/utils/ChangeLog](src/utils/ChangeLog)
- [src/utils/opp_charttool](src/utils/opp_charttool)
- [test/ChangeLog](test/ChangeLog)
- [test/anim/canvas/ArrangeFigures.cc](test/anim/canvas/ArrangeFigures.cc)
- [test/anim/canvas/CanvasTest.ned](test/anim/canvas/CanvasTest.ned)
- [test/anim/canvas/Icon.ned](test/anim/canvas/Icon.ned)
- [test/anim/canvas/TextHalo.ned](test/anim/canvas/TextHalo.ned)
- [test/anim/canvas/TextUtf8.ned](test/anim/canvas/TextUtf8.ned)
- [test/core/msg_class_cplusplus_1.test](test/core/msg_class_cplusplus_1.test)
- [test/core/msg_class_recursion_1.test](test/core/msg_class_recursion_1.test)
- [test/scave/analysis/anf_from_templates.py](test/scave/analysis/anf_from_templates.py)
- [test/scave/analysis/runtest](test/scave/analysis/runtest)
- [test/scave/charttemplates/generate_test.py](test/scave/charttemplates/generate_test.py)
- [test/scave/charttemplates/runtest](test/scave/charttemplates/runtest)
- [test/scave/charttemplates/testlib.py](test/scave/charttemplates/testlib.py)
- [ui/ChangeLog](ui/ChangeLog)
- [ui/org.omnetpp.cdt/META-INF/MANIFEST.MF](ui/org.omnetpp.cdt/META-INF/MANIFEST.MF)
- [ui/org.omnetpp.common.core/META-INF/MANIFEST.MF](ui/org.omnetpp.common.core/META-INF/MANIFEST.MF)
- [ui/org.omnetpp.common/META-INF/MANIFEST.MF](ui/org.omnetpp.common/META-INF/MANIFEST.MF)
- [ui/org.omnetpp.doc/META-INF/MANIFEST.MF](ui/org.omnetpp.doc/META-INF/MANIFEST.MF)
- [ui/org.omnetpp.eventlogtable/META-INF/MANIFEST.MF](ui/org.omnetpp.eventlogtable/META-INF/MANIFEST.MF)
- [ui/org.omnetpp.figures/META-INF/MANIFEST.MF](ui/org.omnetpp.figures/META-INF/MANIFEST.MF)
- [ui/org.omnetpp.ide.nativelibs/META-INF/MANIFEST.MF](ui/org.omnetpp.ide.nativelibs/META-INF/MANIFEST.MF)
- [ui/org.omnetpp.inifile.editor/META-INF/MANIFEST.MF](ui/org.omnetpp.inifile.editor/META-INF/MANIFEST.MF)
- [ui/org.omnetpp.launch/META-INF/MANIFEST.MF](ui/org.omnetpp.launch/META-INF/MANIFEST.MF)
- [ui/org.omnetpp.main.omnetpp/META-INF/MANIFEST.MF](ui/org.omnetpp.main.omnetpp/META-INF/MANIFEST.MF)
- [ui/org.omnetpp.main/META-INF/MANIFEST.MF](ui/org.omnetpp.main/META-INF/MANIFEST.MF)
- [ui/org.omnetpp.main/about.properties](ui/org.omnetpp.main/about.properties)
- [ui/org.omnetpp.main/plugin.properties](ui/org.omnetpp.main/plugin.properties)
- [ui/org.omnetpp.msg.editor/META-INF/MANIFEST.MF](ui/org.omnetpp.msg.editor/META-INF/MANIFEST.MF)
- [ui/org.omnetpp.ned.core/META-INF/MANIFEST.MF](ui/org.omnetpp.ned.core/META-INF/MANIFEST.MF)
- [ui/org.omnetpp.ned.editor/META-INF/MANIFEST.MF](ui/org.omnetpp.ned.editor/META-INF/MANIFEST.MF)
- [ui/org.omnetpp.ned.model/META-INF/MANIFEST.MF](ui/org.omnetpp.ned.model/META-INF/MANIFEST.MF)
- [ui/org.omnetpp.neddoc/META-INF/MANIFEST.MF](ui/org.omnetpp.neddoc/META-INF/MANIFEST.MF)
- [ui/org.omnetpp.scave.builder/META-INF/MANIFEST.MF](ui/org.omnetpp.scave.builder/META-INF/MANIFEST.MF)
- [ui/org.omnetpp.scave.model/META-INF/MANIFEST.MF](ui/org.omnetpp.scave.model/META-INF/MANIFEST.MF)
- [ui/org.omnetpp.scave.pychart/python/omnetpp/scave/impl_ide/chart.py](ui/org.omnetpp.scave.pychart/python/omnetpp/scave/impl_ide/chart.py)
- [ui/org.omnetpp.scave.pychart/python/omnetpp/scave/impl_ide/results.py](ui/org.omnetpp.scave.pychart/python/omnetpp/scave/impl_ide/results.py)
- [ui/org.omnetpp.scave.pychart/src/org/omnetpp/scave/pychart/IChartProvider.java](ui/org.omnetpp.scave.pychart/src/org/omnetpp/scave/pychart/IChartProvider.java)
- [ui/org.omnetpp.scave/META-INF/MANIFEST.MF](ui/org.omnetpp.scave/META-INF/MANIFEST.MF)
- [ui/org.omnetpp.scave/src/org/omnetpp/scave/assist/LegendFormatStringContentProposalProvider.java](ui/org.omnetpp.scave/src/org/omnetpp/scave/assist/LegendFormatStringContentProposalProvider.java)
- [ui/org.omnetpp.scave/src/org/omnetpp/scave/editors/ChartProvider.java](ui/org.omnetpp.scave/src/org/omnetpp/scave/editors/ChartProvider.java)
- [ui/org.omnetpp.sequencechart/META-INF/MANIFEST.MF](ui/org.omnetpp.sequencechart/META-INF/MANIFEST.MF)

</details>





This page provides definitions and technical details for terms, jargon, and abbreviations used throughout the OMNeT++ codebase. It serves as a reference for onboarding engineers to understand the mapping between high-level simulation concepts and their implementation in C++, NED, MSG, and Python.

## Core Simulation Concepts

### Discrete Event Simulation (DES)
A simulation paradigm where state changes happen at discrete instances in time (events) and take zero time to occur. Between events, the system state remains constant.
*   **Implementation**: Managed by the simulation kernel classes. Orchestrated by `cSimulation` [src/sim/csimulation.cc:11-12]().

### Future Event Set (FES)
The primary data structure in the simulation kernel that stores events scheduled for the future, ordered by their arrival time.
*   **Implementation**: Default implementation is typically `cEventHeap`, managed by `cSimulation` [src/sim/csimulation.cc:36-36]().
*   **Interface**: `cFut...` [src/envir/envirbase.cc:146-146]().

### Simulation Time (`simtime_t`)
The virtual time within the model, distinct from CPU/real time.
*   **Implementation**: Represented by the `SimTime` class [src/envir/envirbase.cc:56-56]().
*   **Resolution**: Simulation time resolution is globally configured using decimal fixed-point representation [src/sim/ChangeLog:220-224]().

### Event Loop
The core execution mechanism that retrieves the next event from the FES, advances simulation time, and invokes the event handler.
*   **Implementation**: Managed by `cSimulation` and orchestrated by the environment (`EnvirBase`) [src/envir/envirbase.cc:62-62](). `Cmdenv` implements this loop for batch runs [src/cmdenv/cmdenv.cc:57-57]().

Sources: [src/sim/csimulation.cc:11-36](), [src/envir/envirbase.cc:62-146](), [src/sim/ChangeLog:220-224]().

---

## C++ API Entities

### `cObject`
The root base class for most classes in the OMNeT++ library. It defines basic services like ownership, metadata via `cClassDescriptor`, and reflection [src/cmdenv/cmdenv.cc:48-48]().

### `cComponent`
The common base class for modules (`cModule`) and channels (`cChannel`) [src/sim/ccomponent.cc:74-74]().
*   **Responsibility**: Manages parameters (`cPar`), gates, and signals for result recording [src/sim/ccomponent.cc:19-30]().

### `cModule`
The structural building block of a simulation [src/sim/cmodule.cc:54-54]().
*   **Simple Module**: Subclasses `cSimpleModule`. Contains the active C++ behavior [src/sim/csimplemodule.cc:1]().
*   **Compound Module**: Contains submodules and connections; defined primarily in NED.
*   **Lifecycle**: Modules must be deleted via `deleteModule()` rather than the C++ `delete` operator to ensure proper cleanup of the simulation hierarchy [src/sim/cmodule.cc:99-115]().

### `cMessage` & `cPacket`
Entities used to represent events and data packets.
*   **`cMessage`**: Represents an event; can be sent between modules or scheduled to self [src/sim/cmodule.cc:28-28]().
*   **`cPacket`**: A subclass of `cMessage` representing physical data packets with length and encapsulation [src/sim/csimulation.cc:30-30]().

### `cEnvir` / `EnvirBase`
The interface between the simulation kernel and the user interface. `EnvirBase` provides the common implementation for `Cmdenv` and `Qtenv` [src/envir/envirbase.cc:62-62]().

### Natural Language to Code Entity Mapping: Core Framework
The following diagram maps simulation concepts to the specific C++ classes that implement them.

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        A["SimulationKernel"]
        B["NetworkNode"]
        C["CommunicationLink"]
        D["Event/Data"]
        E["Time"]
    end

    subgraph "CodeEntitySpace(C++)"
        A --> |"orchestrates"| CS["cSimulation"]
        B --> |"implementedas"| CM["cModule"]
        CM --> |"behaviorin"| CSM["cSimpleModule"]
        C --> |"implementedas"| CC["cChannel"]
        D --> |"representedby"| MSG["cMessage"]
        E --> |"representedby"| ST["SimTime"]
    end

    CS --- [src/sim/csimulation.cc:11-11]
    CM --- [src/sim/cmodule.cc:54-54]
    CSM --- [src/sim/csimplemodule.cc:1-1]
    CC --- [src/sim/cchannel.cc:1-1]
    MSG --- [src/sim/cmodule.cc:28-28]
    ST --- [src/envir/envirbase.cc:56-56]
```
Sources: [src/sim/csimulation.cc:11-11](), [src/sim/cmodule.cc:28-54](), [src/sim/csimplemodule.cc:1-1](), [src/sim/cchannel.cc:1-1](), [src/envir/envirbase.cc:56-56]().

---

## NED and MSG Terms

### NED (Network Description)
A domain-specific language used to define the topology of a simulation model (modules, channels, connections).
*   **Network Builder**: Instantiates C++ objects from NED declarations.
*   **Functions**: NED functions allow running mathematical expressions or custom C++ functions [src/envir/envirbase.cc:53-54]().

### MSG (Message Definition)
A language for defining message and packet structures. The `opp_msgtool` utility generates C++ classes from `.msg` files [src/nedxml/msgcodegenerator.cc:43-43]().
*   **Compiler Pipeline**: Involves `MsgCompiler` [src/nedxml/msgcompiler.cc:1-1](), `MsgAnalyzer` [src/nedxml/msganalyzer.cc:103-107]() for semantic checks, and `MsgCodeGenerator` for emitting C++ [src/nedxml/msgcodegenerator.cc:23-24]().
*   **Type Table**: `MsgTypeTable` tracks types during code generation [src/nedxml/msgtypetable.h:1-10]().

### Parameters (`cPar`)
Variables defined in NED that can be assigned values in `omnetpp.ini`. They handle quantities and units [src/envir/envirbase.cc:39-39]().

---

## Result Analysis Terminology

### Scalar (.sca)
Results recorded at the end of the simulation, typically representing aggregates (mean, max, etc.).
*   **Manager**: Handled by `SqliteOutputScalarManager` or `OmnetppOutputScalarManager` [src/envir/envirbase.cc:114-117]().

### Vector (.vec)
Time-series data recorded during simulation.
*   **Manager**: Handled by `SqliteOutputVectorManager` or `OmnetppOutputVectorManager` [src/envir/envirbase.cc:113-116]().

### Scave
The "Simulation Collection and Analysis" subsystem.
*   **Python Bindings**: `omnetpp.scave` allows loading results into Pandas DataFrames [python/omnetpp/scave/utils.py:1-5]().
*   **Unit Conversion**: Handled by `sb.UnitConversion` in Python scripts [python/omnetpp/scave/utils.py:80-81]() and `UnitConversion` in C++ [src/common/unitconversion.h:1-1]().
*   **ResultFileManager**: C++ backend for loading and querying result files [src/scave/resultfilemanager.h:102-103]().
*   **DataTable**: UI component in the IDE for displaying large result sets [ui/org.omnetpp.scave.pychart/python/omnetpp/scave/impl_ide/results.py:1-1]().

### Natural Language to Code Entity Mapping: Result Analysis
The following diagram bridges user-facing analysis concepts to the underlying data management entities.

```mermaid
graph LR
    subgraph "NaturalLanguageSpace"
        R["SimulationResults"]
        S["OutputManagers"]
        V["TimeSeries"]
        U["UnitConversion"]
    end

    subgraph "CodeEntitySpace(C++/Python)"
        R --> |"managedby"| RFM["ResultFileManager"]
        S --> |"scalarsvia"| SOM["SqliteOutputScalarManager"]
        V --> |"vectorsvia"| VOM["SqliteOutputVectorManager"]
        U --> |"handledby"| UC["UnitConversion"]
    end

    RFM --- [src/scave/resultfilemanager.h:102-102]
    SOM --- [src/envir/envirbase.cc:114-114]
    VOM --- [src/envir/envirbase.cc:113-113]
    UC --- [python/omnetpp/scave/utils.py:81-81]
```
Sources: [python/omnetpp/scave/utils.py:1-81](), [src/envir/envirbase.cc:113-117](), [src/scave/resultfilemanager.h:102-102]().

---

## User Interfaces

### Cmdenv
The command-line user interface for running simulations, optimized for batch execution [src/cmdenv/cmdenv.cc:57-57]().
*   **Express Mode**: A high-performance execution mode with minimal console output [src/cmdenv/cmdenv.cc:72-72]().
*   **Autoflush**: Option to flush stdout after event banners to aid debugging [src/cmdenv/cmdenv.cc:77-77]().

### Qtenv
The Qt-based graphical user interface providing runtime animation and object inspection.
*   **Fake GUI**: A mode in `Cmdenv` that simulates a GUI environment for testing [src/cmdenv/cmdenv.cc:84-84]().
*   **Refresh Display**: Mechanism for updating UI elements during simulation [src/sim/ccomponent.cc:167-171]().

---

## Jargon & Abbreviations

| Term | Definition | Code Pointer |
| :--- | :--- | :--- |
| **Envir** | Short for "Environment", refers to the UI/Kernel interface layer. | [src/envir/envirbase.h:62]() |
| **Parsim** | Parallel Simulation; distributed execution subsystem. | [src/envir/envirbase.cc:81-86]() |
| **FES** | Future Event Set. | [src/envir/envirbase.cc:146]() |
| **NED** | Network Description language. | [src/envir/envirbase.cc:53]() |
| **MSG** | Message Definition language. | [src/nedxml/msgcodegenerator.cc:43]() |
| **RNG Manager** | Mechanism for managing random number generators. | [src/sim/csimulation.cc:71]() |
| **Fingerprint** | A hash of simulation events used for regression testing. | [src/envir/envirbase.cc:51]() |
| **VCI** | Vector Index file; used for fast access to `.vec` files. | [src/scave/resultfilemanager.h:117]() |

Sources: [src/envir/envirbase.cc:51-146](), [src/sim/csimulation.cc:71-71](), [src/scave/resultfilemanager.h:117-117]().