<!-- source: DeepWiki mcp.deepwiki.com · repo omnetpp/omnetpp · page 4 User Interfaces · fetched 2026-11-22 -->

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

