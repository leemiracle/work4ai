<!-- source: DeepWiki mcp.deepwiki.com · repo gazebosim/gz-sim · page 8 GUI Framework · fetched 2026-11-19 -->

# GUI Framework

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/gui/CMakeLists.txt](src/gui/CMakeLists.txt)
- [src/gui/Gui.cc](src/gui/Gui.cc)
- [src/gui/GuiFileHandler.hh](src/gui/GuiFileHandler.hh)
- [src/gui/GuiRunner.cc](src/gui/GuiRunner.cc)
- [src/gui/GuiRunner.hh](src/gui/GuiRunner.hh)
- [src/gui/plugins/CMakeLists.txt](src/gui/plugins/CMakeLists.txt)
- [src/gui/plugins/component_inspector/Boolean.qml](src/gui/plugins/component_inspector/Boolean.qml)
- [src/gui/plugins/component_inspector/ComponentInspector.cc](src/gui/plugins/component_inspector/ComponentInspector.cc)
- [src/gui/plugins/component_inspector/ComponentInspector.hh](src/gui/plugins/component_inspector/ComponentInspector.hh)
- [src/gui/plugins/component_inspector/ComponentInspector.qml](src/gui/plugins/component_inspector/ComponentInspector.qml)
- [src/gui/plugins/component_inspector/ComponentInspector.qrc](src/gui/plugins/component_inspector/ComponentInspector.qrc)
- [src/gui/plugins/component_inspector/Float.qml](src/gui/plugins/component_inspector/Float.qml)
- [src/gui/plugins/component_inspector/Gravity.qml](src/gui/plugins/component_inspector/Gravity.qml)
- [src/gui/plugins/component_inspector/Integer.qml](src/gui/plugins/component_inspector/Integer.qml)
- [src/gui/plugins/component_inspector/Pose3d.cc](src/gui/plugins/component_inspector/Pose3d.cc)
- [src/gui/plugins/component_inspector/Pose3d.hh](src/gui/plugins/component_inspector/Pose3d.hh)
- [src/gui/plugins/component_inspector/Pose3d.qml](src/gui/plugins/component_inspector/Pose3d.qml)
- [src/gui/plugins/component_inspector/String.qml](src/gui/plugins/component_inspector/String.qml)
- [src/gui/plugins/component_inspector/TypeHeader.qml](src/gui/plugins/component_inspector/TypeHeader.qml)
- [src/gui/plugins/component_inspector/Types.hh](src/gui/plugins/component_inspector/Types.hh)
- [src/gui/plugins/component_inspector/Vector3d.qml](src/gui/plugins/component_inspector/Vector3d.qml)

</details>



The GUI Framework provides the graphical user interface for Gazebo Sim. It is built on **gz-gui** (which uses Qt/QML) and operates as a client that connects to the simulation server via **gz-transport**. The framework receives simulation state updates, displays them to users, and sends control commands back to the server.

## Architecture Overview

The GUI framework consists of three main components: the GUI application (`gz::gui::Application`), the `GuiRunner` for state synchronization, and the plugin system for extensibility.

**Core GUI Components**

```mermaid
graph TB
    createGui["createGui()"] --> Application["gz::gui::Application"]
    Application --> MainWindow["gz::gui::MainWindow"]
    Application --> AboutDialogHandler["AboutDialogHandler"]
    Application --> GuiFileHandler["GuiFileHandler"]
    Application --> PathManager["PathManager"]
    
    createGui --> GuiRunner["GuiRunner(worldName)"]
    
    GuiRunner --> ECM["EntityComponentManager<br/>(GUI-side copy)"]
    GuiRunner --> TransportNode["transport::Node"]
    GuiRunner --> EventManager["EventManager"]
    GuiRunner --> SystemLoader["SystemLoader"]
    
    TransportNode -->|"/world/{name}/state"| ServerState["Server State Updates"]
    TransportNode -->|"/world/{name}/control/state"| ServerControl["Server Control"]
    
    MainWindow --> LoadedPlugins["Loaded GUI Plugins"]
    LoadedPlugins --> GuiSystem["GuiSystem plugins"]
    LoadedPlugins --> StandardPlugins["gz::gui::Plugin"]
    
    GuiSystem --> ECM
    ECM -->|"Update()"| GuiSystem
```

Sources: [src/gui/Gui.cc:315-667](), [src/gui/GuiRunner.cc:53-106]()

The framework follows a client-server model where:
- The **GUI application** manages the main window and UI components.
- **GuiRunner** synchronizes simulation state from the server to the GUI.
- **Plugins** extend functionality and visualize/control simulation entities.

For details on entry points and startup, see [GUI Application and Runner](#8.1).

## GUI Application and Runner

The GUI application is created through `createGui()` and executed via `runGui()`. These functions handle initialization, world discovery, plugin loading, and event loop execution. `GuiRunner` is responsible for synchronizing a specific world's state from the server to the GUI by maintaining a GUI-side copy of the `EntityComponentManager` (ECM).

**GUI Initialization Sequence**

```mermaid
sequenceDiagram
    participant CLI as "Command Line"
    participant createGui as "createGui()"
    participant Application as "gz::gui::Application"
    participant Node as "transport::Node"
    participant Server as "gz-sim-server"
    participant GuiRunner as "GuiRunner"
    
    CLI->>createGui: runGui(argc, argv)
    createGui->>createGui: defaultGuiConfigFile()
    createGui->>Application: new Application(argc, argv)
    
    createGui->>Node: Request("/gazebo/worlds")
    Node->>Server: Request world names
    Server-->>Node: msgs::StringMsg_V
    Node-->>createGui: worldsMsg.data()
    
    loop For each world name
        createGui->>GuiRunner: new GuiRunner(worldName)
        createGui->>Node: Request("/world/{name}/gui/info")
        Server-->>Node: msgs::GUI (plugin config)
        createGui->>createGui: parseDefaultPlugins()
        createGui->>Application: LoadPlugin(filename, pluginElem)
    end
    
    createGui->>Application: exec()
```

Sources: [src/gui/Gui.cc:315-667](), [src/gui/GuiRunner.cc:109-163]()

### Key State Synchronization
- **ECM Offset**: To avoid ID conflicts, the GUI ECM starts entity IDs at an offset of `math::MAX_I32 / 2` [src/gui/GuiRunner.cc:116-128]().
- **Thread Safety**: State updates arrive on a transport thread and are moved to the Qt thread via `OnStateQt()` using `QMetaObject::invokeMethod` [src/gui/GuiRunner.cc:112-112](), [src/gui/GuiRunner.cc:270-306]().
- **Update Loop**: A `QTimer` triggers `UpdatePlugins()` every 33ms, which calls `Update()` on all `GuiSystem` plugins [src/gui/GuiRunner.cc:154-157](), [src/gui/GuiRunner.cc:309-324]().
- **World Saving**: `GuiFileHandler` provides `SaveWorldAs` to trigger SDF generation via transport [src/gui/GuiFileHandler.hh:47-48]().

For details, see [GUI Application and Runner](#8.1).

## Component Inspector

The **Component Inspector** is a GUI plugin that allows users to view and modify components of a selected entity. It uses a `ComponentsModel` to manage data and specialized QML delegates to render different component types.

- **Data Model**: `ComponentsModel` (derived from `QStandardItemModel`) manages the list of components and their roles (e.g., `dataType`, `shortName`) [src/gui/plugins/component_inspector/ComponentInspector.hh:139-169]().
- **Type Handling**: The inspector uses specialized `setData` templates for types like `math::Vector3d`, `msgs::Light`, and `math::Pose3d` to prepare data for QML [src/gui/plugins/component_inspector/ComponentInspector.cc:175-220]().
- **QML Delegates**: Each component type has a corresponding QML file (e.g., `Pose3d.qml`, `Vector3d.qml`, `Boolean.qml`) mapped via `ComponentInspector.qml` [src/gui/plugins/component_inspector/ComponentInspector.qml:74-79](), [src/gui/plugins/component_inspector/ComponentInspector.qrc:1-22]().
- **State Modification**: User inputs are forwarded to C++ methods like `OnPose` or `OnLight` which typically use transport to update the simulation [src/gui/plugins/component_inspector/ComponentInspector.qml:93-112]().

For details, see [Component Inspector](#8.2).

## Entity Tree and Scene Interaction

The **Entity Tree** and related plugins provide a hierarchical view and interactive tools for the 3D scene.

- **Entity Selection**: The GUI coordinates selection via `gui::events::EntitiesSelected`. The `ComponentInspector` listens for these events to update the inspected entity [src/gui/plugins/component_inspector/ComponentInspector.cc:90-94]().
- **Contextual Actions**: `EntityContextMenu` provides entity-specific operations like wireframe toggling or removal.
- **Scene Tools**: A suite of plugins like `TransformControl`, `AlignTool`, and `ViewAngle` allow for direct manipulation of the simulation environment.

For details, see [Entity Tree and Scene Interaction](#8.3).

## Creating GUI Plugins

The GUI is highly extensible through the `GuiSystem` interface, which adds a simulation-aware `Update` loop to standard `gz::gui::Plugin` objects.

**GuiSystem Inheritance**

```mermaid
classDiagram
    class GzGuiPlugin["gz::gui::Plugin"] {
        +Configure()
    }
    class GuiSystem["gz::sim::GuiSystem"] {
        +Update(UpdateInfo, ECM)
    }
    class ComponentInspector {
        +Update(UpdateInfo, ECM)
        +LoadConfig(XMLElement)
    }
    GzGuiPlugin <|-- GuiSystem
    GuiSystem <|-- ComponentInspector
```

Sources: [src/gui/plugins/component_inspector/ComponentInspector.hh:175-236](), [src/gui/CMakeLists.txt:29-31]()

### Build System
The framework provides CMake macros to simplify plugin development:
- `gz_add_gui_library`: Handles MOC and resource compilation for GUI libraries [src/gui/plugins/CMakeLists.txt:19-53]().
- `gz_add_gui_plugin`: Wraps library creation and handles installation to the relative plugin directory [src/gui/plugins/CMakeLists.txt:76-128]().

For a guide on implementing your own plugins, see [Creating GUI Plugins](#8.4).

---

