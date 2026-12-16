<!-- source: DeepWiki mcp.deepwiki.com · repo cyberbotics/webots · page 4 Graphical User Interface · fetched 2026-11-13 -->

# Graphical User Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/guide/images/context_menu.png](docs/guide/images/context_menu.png)
- [docs/guide/images/scene_tree.png](docs/guide/images/scene_tree.png)
- [resources/icons/dark/edit_field_button.png](resources/icons/dark/edit_field_button.png)
- [resources/icons/light/edit_field_button.png](resources/icons/light/edit_field_button.png)
- [resources/projects/libraries/qt_utils/motion_editor/ListWidget.cpp](resources/projects/libraries/qt_utils/motion_editor/ListWidget.cpp)
- [src/webots/app/WbPerspective.cpp](src/webots/app/WbPerspective.cpp)
- [src/webots/app/WbPerspective.hpp](src/webots/app/WbPerspective.hpp)
- [src/webots/core/WbAction.hpp](src/webots/core/WbAction.hpp)
- [src/webots/core/WbSimulationState.cpp](src/webots/core/WbSimulationState.cpp)
- [src/webots/core/WbSimulationState.hpp](src/webots/core/WbSimulationState.hpp)
- [src/webots/editor/WbTextBuffer.cpp](src/webots/editor/WbTextBuffer.cpp)
- [src/webots/editor/WbTextBuffer.hpp](src/webots/editor/WbTextBuffer.hpp)
- [src/webots/editor/WbTextEditor.cpp](src/webots/editor/WbTextEditor.cpp)
- [src/webots/editor/WbTextEditor.hpp](src/webots/editor/WbTextEditor.hpp)
- [src/webots/gui/WbGuiApplication.cpp](src/webots/gui/WbGuiApplication.cpp)
- [src/webots/gui/WbGuiApplication.hpp](src/webots/gui/WbGuiApplication.hpp)
- [src/webots/gui/WbMainWindow.cpp](src/webots/gui/WbMainWindow.cpp)
- [src/webots/gui/WbSimulationView.cpp](src/webots/gui/WbSimulationView.cpp)
- [src/webots/gui/WbSimulationView.hpp](src/webots/gui/WbSimulationView.hpp)
- [src/webots/gui/WbView3D.cpp](src/webots/gui/WbView3D.cpp)
- [src/webots/gui/WbView3D.hpp](src/webots/gui/WbView3D.hpp)
- [src/webots/scene_tree/WbSceneTree.hpp](src/webots/scene_tree/WbSceneTree.hpp)
- [src/webots/scene_tree/WbTreeView.cpp](src/webots/scene_tree/WbTreeView.cpp)
- [src/webots/scene_tree/WbTreeView.hpp](src/webots/scene_tree/WbTreeView.hpp)
- [src/webots/user_commands/WbActionManager.cpp](src/webots/user_commands/WbActionManager.cpp)
- [src/webots/user_commands/WbActionManager.hpp](src/webots/user_commands/WbActionManager.hpp)
- [src/webots/user_commands/WbContextMenuGenerator.cpp](src/webots/user_commands/WbContextMenuGenerator.cpp)
- [src/webots/user_commands/WbContextMenuGenerator.hpp](src/webots/user_commands/WbContextMenuGenerator.hpp)

</details>



The Graphical User Interface (GUI) provides the primary means for users to interact with Webots simulations. This document details the architecture of the GUI, its main components, and the mechanisms for user interaction. For information on the web-based interface, see [Web Interface and Streaming](#5).

## Overview

The Webots GUI is built using the Qt framework and is centered around the `WbMainWindow` class [src/webots/gui/WbMainWindow.cpp](). It integrates various components such as the 3D simulation view, scene tree, text editor, and console, providing a comprehensive environment for simulation development and analysis.

The GUI's core responsibilities include:
*   Displaying the 3D simulation environment.
*   Allowing users to manipulate the scene graph.
*   Providing tools for editing world files and robot controllers.
*   Managing simulation state and playback.
*   Handling user input through menus, toolbars, and direct 3D interaction.

## GUI System Architecture

The GUI system is structured around a main window (`WbMainWindow`) that orchestrates various dockable widgets and a central simulation view. User actions are managed centrally, ensuring consistent behavior across different interaction points.

```mermaid
graph TD
    subgraph "WbGuiApplication (Main Entry Point)"
        WbGuiApp[WbGuiApplication<br/>src/webots/gui/WbGuiApplication.cpp]
    end

    subgraph "WbMainWindow (Main Window - Cluster 6)"
        WbMainWin[WbMainWindow<br/>src/webots/gui/WbMainWindow.cpp]
        MenuBar[Menu Bar]
        MainToolbar[Main Toolbar]
        CentralWidget[Central Widget<br/>WbSimulationView]
        TextEditorDock[Text Editor Dock<br/>WbBuildEditor]
        ConsoleDock[Console Dock<br/>WbConsole]
    end

    subgraph "WbSimulationView (Central Simulation View)"
        WbSimView[WbSimulationView<br/>src/webots/gui/WbSimulationView.cpp]
        WbView3D[3D View<br/>WbView3D<br/>src/webots/gui/WbView3D.cpp]
        WbSceneTree[Scene Tree<br/>WbSceneTree<br/>src/webots/scene_tree/WbSceneTree.cpp]
    end

    subgraph "Action Management"
        WbActionMgr[WbActionManager<br/>src/webots/user_commands/WbActionManager.cpp]
        WbContextMenuGen[WbContextMenuGenerator<br/>src/webots/user_commands/WbContextMenuGenerator.cpp]
    end

    subgraph "State & Persistence"
        WbSimState[WbSimulationState<br/>src/webots/core/WbSimulationState.cpp]
        WbPerspective[WbPerspective<br/>src/webots/app/WbPerspective.cpp]
    end

    WbGuiApp --> WbMainWin
    WbMainWin --> MenuBar
    WbMainWin --> MainToolbar
    WbMainWin --> CentralWidget
    WbMainWin --> TextEditorDock
    WbMainWin --> ConsoleDock

    CentralWidget --> WbSimView
    WbSimView --> WbView3D
    WbSimView --> WbSceneTree

    MenuBar --> WbActionMgr
    MainToolbar --> WbActionMgr
    WbView3D --> WbActionMgr
    WbSceneTree --> WbActionMgr
    WbContextMenuGen --> WbActionMgr

    WbSimView --> WbSimState
    WbMainWin --> WbPerspective
    WbSimView --> WbPerspective
    WbSceneTree --> WbPerspective
```
Title: "GUI System Component Diagram"
Sources:
*   [src/webots/gui/WbMainWindow.cpp]()
*   [src/webots/gui/WbSimulationView.cpp]()
*   [src/webots/gui/WbView3D.cpp]()
*   [src/webots/scene_tree/WbSceneTree.cpp]()
*   [src/webots/user_commands/WbActionManager.cpp]()
*   [src/webots/user_commands/WbContextMenuGenerator.cpp]()
*   [src/webots/core/WbSimulationState.cpp]()
*   [src/webots/app/WbPerspective.cpp]()
*   [src/webots/gui/WbGuiApplication.cpp]()

## Main Window and Components

The `WbMainWindow` class [src/webots/gui/WbMainWindow.cpp]() serves as the top-level window for the Webots application. It manages the layout and interaction of various sub-components.

### `WbMainWindow`

The `WbMainWindow` class [src/webots/gui/WbMainWindow.cpp:15-219]() initializes the main application window, including the menu bar, toolbars, and dockable widgets. It connects signals from core application components, such as `WbApplication` and `WbSimulationState`, to update the GUI based on simulation events.

Key functionalities include:
*   **Initialization**: Sets up the main window, status bar, and applies styling [src/webots/gui/WbMainWindow.cpp:125-135]().
*   **Event Handling**: Connects to `WbApplication` signals for world loading, simulation state changes, and log messages [src/webots/gui/WbMainWindow.cpp:140-166]().
*   **Component Creation**: Calls `createMainTools()` [src/webots/gui/WbMainWindow.cpp:168]() and `createMenus()` [src/webots/gui/WbMainWindow.cpp:169]() to populate the window.
*   **Fullscreen Management**: Provides methods to toggle and manage fullscreen mode, including displaying relevant shortcuts [src/webots/gui/WbMainWindow.cpp:239-367]().
*   **Dock Widget Management**: Tracks and manages dockable widgets, allowing for maximization and minimization [src/webots/gui/WbMainWindow.cpp:369-373]().

### `WbSimulationView`

The `WbSimulationView` class [src/webots/gui/WbSimulationView.cpp]() is the central widget of `WbMainWindow`. It integrates the 3D view (`WbView3D`) and the scene tree (`WbSceneTree`) into a single, manageable component.

Key functionalities include:
*   **Layout Management**: Uses a `QSplitter` to arrange the `WbSceneTree` and `WbView3D`, allowing users to resize them dynamically [src/webots/gui/WbSimulationView.cpp:93-101]().
*   **Toolbar Creation**: Creates a dedicated toolbar for simulation controls, viewpoint actions, and rendering options [src/webots/gui/WbSimulationView.cpp:170-278]().
*   **Simulation Control**: Provides actions for pausing, stepping, and running the simulation at different speeds [src/webots/gui/WbSimulationView.cpp:305-309]().
*   **Screenshot and Video Recording**: Manages actions for taking screenshots and recording simulation videos [src/webots/gui/WbSimulationView.cpp:321-327]().
*   **Sound Control**: Includes a slider and actions for controlling simulation sound volume and muting [src/webots/gui/WbSimulationView.cpp:264-276]().

### `WbSceneTree`

The `WbSceneTree` class [src/webots/scene_tree/WbSceneTree.cpp]() displays the hierarchical structure of the simulation world, allowing users to select and manipulate nodes. It is a specialized `QTreeView` that integrates with the `WbFieldEditor` for property editing.

Key functionalities include:
*   **Node Visualization**: Presents the `WbNode` hierarchy in a tree-like structure.
*   **Selection Management**: Handles selection of nodes and emits signals for `WbView3D` to update its display.
*   **Context Menus**: Generates context-sensitive menus for nodes, providing actions like adding, deleting, or editing properties [src/webots/scene_tree/WbTreeView.cpp:123-130]().
*   **Field Editing**: Integrates `WbFieldEditor` to allow direct modification of node properties.

### `WbTextEditor`

The `WbTextEditor` class [src/webots/editor/WbTextEditor.cpp]() provides a multi-tab text editing environment for world files, robot controllers, and other source files. It supports syntax highlighting, code completion, and build actions.

Key functionalities include:
*   **Multi-tab Interface**: Manages multiple `WbTextBuffer` instances, each representing an open file.
*   **Syntax Highlighting**: Uses `WbSyntaxHighlighter` for language-specific syntax highlighting [src/webots/editor/WbTextBuffer.cpp:79]().
*   **Build Actions**: Provides actions for building and cleaning robot controllers [src/webots/editor/WbTextEditor.hpp:142-144]().
*   **File Operations**: Supports standard file operations like new, open, save, and revert [src/webots/editor/WbTextEditor.hpp:136-141]().

### `WbConsole`

The `WbConsole` class provides an output area for simulation messages, controller output, and system logs. It supports filtering and different log levels.

Sources:
*   [src/webots/gui/WbMainWindow.cpp]()
*   [src/webots/gui/WbSimulationView.cpp]()
*   [src/webots/scene_tree/WbSceneTree.cpp]()
*   [src/webots/editor/WbTextEditor.cpp]()
*   [src/webots/editor/WbTextBuffer.cpp]()
*   [src/webots/editor/WbTextBuffer.hpp]()
*   [src/webots/editor/WbTextEditor.hpp]()
*   [src/webots/scene_tree/WbTreeView.cpp]()

## Action Management System

The GUI utilizes a centralized action management system to ensure consistency and enable/disable actions based on the current application state.

### `WbActionManager`

The `WbActionManager` class [src/webots/user_commands/WbActionManager.cpp]() is a singleton that creates and stores all `QAction` objects used throughout the Webots GUI. It provides a unified interface for accessing and managing actions, ensuring that menu items, toolbar buttons, and context menu entries trigger the same underlying logic.

Key functionalities include:
*   **Action Registry**: Populates a hash map with `QAction` objects for various commands (e.g., `OPEN_WORLD`, `PAUSE`, `CUT`) [src/webots/user_commands/WbActionManager.cpp:71-444]().
*   **State Management**: Connects actions to slots that update their enabled/disabled state based on the simulation mode or focused widget [src/webots/user_commands/WbActionManager.cpp:48-49]().
*   **Focus Tracking**: Keeps track of the currently focused widget to enable context-specific actions (e.g., text editing actions when a text editor is focused) [src/webots/user_commands/WbActionManager.hpp:41-42]().

### `WbContextMenuGenerator`

The `WbContextMenuGenerator` namespace [src/webots/user_commands/WbContextMenuGenerator.cpp]() is responsible for dynamically generating context menus based on the selected node in the scene tree or the object clicked in the 3D view. It leverages `WbActionManager` to populate menus with relevant actions.

Key functionalities include:
*   **Context-Sensitive Menus**: Generates menus with actions appropriate for the `WbNode` or `WbField` under the mouse cursor [src/webots/user_commands/WbContextMenuGenerator.cpp:72-144]().
*   **Action Enabling**: Enables or disables specific action categories (e.g., robot actions, PROTO actions) based on the type of selected node [src/webots/user_commands/WbContextMenuGenerator.cpp:34-45]().

Sources:
*   [src/webots/user_commands/WbActionManager.cpp]()
*   [src/webots/user_commands/WbActionManager.hpp]()
*   [src/webots/user_commands/WbContextMenuGenerator.cpp]()
*   [src/webots/user_commands/WbContextMenuGenerator.hpp]()
*   [src/webots/core/WbAction.hpp]()

## 3D View and Interaction

The 3D view (`WbView3D`) is the primary visual component of the GUI, displaying the simulation world and allowing direct manipulation of objects.

### `WbView3D`

The `WbView3D` class [src/webots/gui/WbView3D.cpp]() is a `QOpenGLWidget` that renders the 3D simulation scene using the WREN rendering engine. It handles user input for camera control, object selection, and manipulation.

Key functionalities include:
*   **Rendering**: Manages the WREN rendering context (`WbWrenRenderingContext`) to draw the 3D scene [src/webots/gui/WbView3D.cpp:132-133]().
*   **Camera Control**: Implements various camera behaviors, including viewpoint following (tracking, mounted, pan and tilt) and restoration [src/webots/gui/WbView3D.cpp:147-150]().
*   **Projection Modes**: Supports both perspective and orthographic projection modes [src/webots/gui/WbView3D.cpp:153-156]().
*   **Rendering Modes**: Allows switching between plain and wireframe rendering [src/webots/gui/WbView3D.cpp:157-158]().
*   **Optional Renderings**: Provides options to visualize various debugging aids like coordinate systems, bounding objects, contact points, and sensor frustums [src/webots/gui/WbView3D.cpp:167-189]().
*   **User Interaction**: Processes mouse and keyboard events for object picking, dragging (translation, rotation, scaling), and applying forces/torques [src/webots/gui/WbView3D.cpp:105-113]().
*   **Virtual Reality Headset Support**: Integrates with VR headsets for immersive viewing [src/webots/gui/WbView3D.cpp:191-215]().

### Interaction Flow

User interaction in the 3D view involves a sequence of events that are processed to determine the intended action.

```mermaid
sequenceDiagram
    participant User
    participant WbView3D[WbView3D<br/>src/webots/gui/WbView3D.cpp]
    participant WbPicker[WbWrenPicker]
    participant WbSelection[WbSelection]
    participant WbDragEvent[WbAbstractDragEvent]
    participant WbNodeOps[WbNodeOperations]
    participant WbSimState[WbSimulationState<br/>src/webots/core/WbSimulationState.cpp]

    User->>WbView3D: MousePressEvent(event)
    WbView3D->>WbPicker: pick(event.pos())
    WbPicker-->>WbView3D: pickedObject (WbMatter/WbSolid)
    alt Object picked
        WbView3D->>WbSelection: setSelectedNode(pickedObject)
        WbView3D->>WbView3D: Determine drag type (translate, rotate, scale, force, torque)
        WbView3D->>WbDragEvent: Create appropriate WbDragEvent (e.g., WbDragSolidEvent)
        loop Dragging
            User->>WbView3D: MouseMoveEvent(event)
            WbView3D->>WbDragEvent: update(event)
            WbDragEvent->>WbNodeOps: applyTransform/Force/Torque
            WbNodeOps->>WbSimState: setModified()
            WbSimState->>WbView3D: refresh()
        end
        User->>WbView3D: MouseReleaseEvent(event)
        WbView3D->>WbDragEvent: finalize()
        WbView3D->>WbView3D: cleanupEvents()
    else No object picked
        WbView3D->>WbDragEvent: Create WbDragViewpointEvent
        loop Camera movement
            User->>WbView3D: MouseMoveEvent(event)
            WbView3D->>WbDragEvent: update(event)
            WbDragEvent->>WbView3D: updateViewpoint()
            WbView3D->>WbSimState: refresh()
        end
        User->>WbView3D: MouseReleaseEvent(event)
        WbView3D->>WbView3D: cleanupEvents()
    end
    User->>WbView3D: MouseDoubleClickEvent(event)
    WbView3D->>WbView3D: selectNode(event) / openFieldEditor()
    User->>WbView3D: KeyPressEvent(event)
    WbView3D->>WbActionManager: triggerAction(key_shortcut)
```
Title: "3D View User Interaction Flow"
Sources:
*   [src/webots/gui/WbView3D.cpp:105-113]()
*   [src/webots/gui/WbView3D.hpp:33-41]()
*   [src/webots/core/WbSimulationState.cpp]()

## Robot Windows

Webots provides a mechanism for robots to display custom graphical interfaces, known as "robot windows." These are typically HTML-based and allow for rich, interactive displays specific to a robot's functionality.

Robot windows are managed by the `WbRobotWindow` class, which is instantiated for each robot that defines a `window` field in its PROTO definition. These windows can display sensor data, control actuators, or provide other robot-specific visualizations.

The `WbPerspective` class [src/webots/app/WbPerspective.cpp]() stores the names of nodes that have active robot windows, allowing their state to be persisted across simulation sessions [src/webots/app/WbPerspective.cpp:126-129]().

Sources:
*   [src/webots/app/WbPerspective.cpp]()
*   `WbRobotWindow` (not explicitly listed in provided files, but implied by context)

## State Persistence

The GUI's layout and various settings are persisted using the `WbPerspective` class [src/webots/app/WbPerspective.cpp](). This allows users to save and restore their preferred workspace configuration for each world file.

### `WbPerspective`

The `WbPerspective` class [src/webots/app/WbPerspective.cpp]() manages the saving and loading of GUI-related settings for a specific world file. These settings are stored in a `.wbproj` file alongside the `.wbt` world file.

Key functionalities include:
*   **State Storage**: Stores the main window's dock/toolbar state (`mState`), minimized state (`mMinimizedState`), and the simulation view's splitter state (`mSimulationViewState`, `mSceneTreeState`) [src/webots/app/WbPerspective.hpp:47-65]().
*   **User Interaction Settings**: Persists the enabled/disabled state of various user interaction options (e.g., `DISABLE_SELECTION`, `LOCK_VIEWPOINT`) [src/webots/app/WbPerspective.hpp:104-110]().
*   **Rendering Settings**: Saves the current projection mode (`mProjectionMode`) and rendering mode (`mRenderingMode`) [src/webots/app/WbPerspective.hpp:113-116]().
*   **File Management**: Handles reading from and writing to the `.wbproj` file [src/webots/app/WbPerspective.cpp:228-296]().
*   **Backward Compatibility**: Includes logic to handle older `.wbproj` file formats [src/webots/app/WbPerspective.cpp:53-54]().

Sources:
*   [src/webots/app/WbPerspective.cpp]()
*   [src/webots/app/WbPerspective.hpp]()

---

