<!-- source: DeepWiki mcp.deepwiki.com · repo o3de/o3de · page 2 Editor Core Systems · fetched 2026-11-12 -->

# Editor Core Systems

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- Code/Editor/Core/EditorActionsHandler.cpp
- Code/Editor/Core/EditorActionsHandler.h
- Code/Editor/CryEdit.cpp
- Code/Editor/CryEdit.h
- Code/Editor/CryEditDoc.cpp
- Code/Editor/EditorPreferencesPageGeneral.cpp
- Code/Editor/EditorPreferencesPageGeneral.h
- Code/Editor/EditorPreferencesPageViewportGeneral.cpp
- Code/Editor/EditorPreferencesPageViewportGeneral.h
- Code/Editor/GameEngine.cpp
- Code/Editor/IEditor.h
- Code/Editor/IEditorImpl.cpp
- Code/Editor/IEditorImpl.h
- Code/Editor/Lib/Tests/IEditorMock.h
- Code/Editor/MainWindow.cpp
- Code/Editor/MainWindow.h
- Code/Editor/QtUtilWin.h
- Code/Editor/Settings.cpp
- Code/Editor/Settings.h
- Code/Editor/ViewPane.cpp
- Code/Editor/ViewPane.h
- Code/Editor/ViewportTitleDlg.cpp
- Code/Editor/ViewportTitleDlg.h
- Code/Editor/ViewportTitleDlg.ui
- Code/Editor/editor_lib_files.cmake
- Code/Framework/AzCore/AzCore/Script/ScriptAsset.cpp
- Code/Framework/AzCore/AzCore/Script/ScriptAsset.h
- Code/Framework/AzCore/AzCore/Script/ScriptContextDebug.h
- Code/Framework/AzCore/AzCore/Script/ScriptSystemComponent.h
- Code/Framework/AzFramework/AzFramework/Script/ScriptComponent.cpp
- Code/Framework/AzFramework/AzFramework/Script/ScriptComponent.h
- Code/Framework/AzManipulatorTestFramework/Tests/BusCallTest.cpp
- Code/Framework/AzToolsFramework/AzToolsFramework/API/ToolsApplicationAPI.h
- Code/Framework/AzToolsFramework/AzToolsFramework/ActionManager/ActionManagerRegistrationNotificationBus.h
- Code/Framework/AzToolsFramework/AzToolsFramework/Application/ToolsApplication.cpp
- Code/Framework/AzToolsFramework/AzToolsFramework/Application/ToolsApplication.h
- Code/Framework/AzToolsFramework/AzToolsFramework/AzToolsFrameworkModule.cpp
- Code/Framework/AzToolsFramework/AzToolsFramework/ComponentMode/ComponentModeActionHandler.cpp
- Code/Framework/AzToolsFramework/AzToolsFramework/ComponentMode/ComponentModeActionHandler.h
- Code/Framework/AzToolsFramework/AzToolsFramework/Editor/ActionManagerIdentifiers/EditorActionUpdaterIdentifiers.h
- Code/Framework/AzToolsFramework/AzToolsFramework/Editor/ActionManagerIdentifiers/EditorContextIdentifiers.h
- Code/Framework/AzToolsFramework/AzToolsFramework/Editor/ActionManagerIdentifiers/EditorMenuIdentifiers.h
- Code/Framework/AzToolsFramework/AzToolsFramework/Editor/ActionManagerIdentifiers/EditorToolBarIdentifiers.h
- Code/Framework/AzToolsFramework/AzToolsFramework/Editor/EditorSettingsAPIBus.h
- Code/Framework/AzToolsFramework/AzToolsFramework/Entity/EditorEntitySortComponent.cpp
- Code/Framework/AzToolsFramework/AzToolsFramework/Entity/EditorEntitySortComponent.h
- Code/Framework/AzToolsFramework/AzToolsFramework/ToolsComponents/ScriptEditorComponent.cpp
- Code/Framework/AzToolsFramework/AzToolsFramework/ToolsComponents/ScriptEditorComponent.h
- Code/Framework/AzToolsFramework/AzToolsFramework/UI/Outliner/EntityOutlinerRequestBus.h
- Code/Framework/AzToolsFramework/AzToolsFramework/Viewport/ViewportSettings.cpp
- Code/Framework/AzToolsFramework/AzToolsFramework/Viewport/ViewportSettings.h
- Code/Framework/AzToolsFramework/AzToolsFramework/Viewport/ViewportTypes.cpp
- Code/Framework/AzToolsFramework/AzToolsFramework/Viewport/ViewportTypes.h
- Code/Framework/AzToolsFramework/AzToolsFramework/ViewportSnapping/EntitySnapDragHandler.cpp
- Code/Framework/AzToolsFramework/AzToolsFramework/ViewportSnapping/EntitySnapDragHandler.h
- Code/Framework/AzToolsFramework/AzToolsFramework/ViewportSnapping/ViewportDragCancelBus.h
- Code/Framework/AzToolsFramework/AzToolsFramework/ViewportSnapping/ViewportSnapSourceBus.h
- Code/Framework/AzToolsFramework/AzToolsFramework/ViewportSnapping/ViewportSnapper.cpp
- Code/Framework/AzToolsFramework/AzToolsFramework/ViewportSnapping/ViewportSnapping.h
- Code/Framework/AzToolsFramework/AzToolsFramework/aztoolsframework_files.cmake
- Code/Framework/AzToolsFramework/Tests/AzToolsFrameworkTestHelpersTest.cpp

</details>



This page provides a high-level overview of the O3DE Editor's core infrastructure, focusing on the primary subsystems that enable UI frameworks, content authoring tools, viewport interaction, and asset management interfaces. The editor is built as a modular application leveraging `AzToolsFramework` and Qt, coordinated by the main application entry point `CCryEditApp` [Code/Editor/CryEdit.h:86-91]() and application lifecycle manager `ToolsApplication` [Code/Framework/AzToolsFramework/AzToolsFramework/Application/ToolsApplication.h:27-30]().

For details on specific major editor subsystems, see the following child pages:
- [Document Property Editor](#2.1) — Detailed documentation of the DPE UI framework, its DOM-based architecture, reflection integration, and how it enables generic property editing throughout the editor, including legacy `ReflectedPropertyEditor` and `EntityPropertyEditor` bridges.
- [Asset Browser](#2.2) — Documentation of the Asset Browser UI, including its model-view architecture, filtering system, user interactions, asset picker/editor widgets, and integration with the Asset Processor backend.
- [Prefab System](#2.3) — Comprehensive guide to the Prefab system, covering template-instance relationships, override propagation, prefab focus/outliner integration, runtime conversion to Spawnables, and editor integration.
- [Viewport and Editor Interaction](#2.4) — Documentation of the editor viewport system, camera controls, entity selection/transform manipulators, component modes, shape viewport edits, and the action/menu management framework.
- [Editor Application Shell and Legacy Tools](#2.5) — Documentation of the CryEdit application lifecycle (`CCryEditApp`), `MainWindow`, document and level management (`CCryEditDoc`), view pane manager (`QtViewPaneManager`), and legacy authoring tools such as TrackView animation editing.

## High-Level Editor System Overview

The O3DE Editor integrates various core systems responsible for window management, menus, toolbars, and asset interactions. The main window `MainWindow` [Code/Editor/MainWindow.h:243]() hosts diverse view panes and docks, while `ActionManagerSystemComponent` [Code/Framework/AzToolsFramework/AzToolsFramework/ActionManager/ActionManagerSystemComponent.h:12-13]() registers actions, menus, and toolbars.

**Diagram: "O3DE Editor Core System Architecture"**

```mermaid
graph TD
    "CCryEditApp[CCryEditApp]" --> "ToolsApplication[ToolsApplication]"
    "CCryEditApp" --> "MainWindow[MainWindow]"
    "MainWindow" --> "AzAssetBrowserWindow[AzAssetBrowserWindow]"
    "MainWindow" --> "CLayoutViewPane[CLayoutViewPane / Viewport]"
    "MainWindow" --> "ActionManagerSystemComponent[ActionManagerSystemComponent]"
    "ToolsApplication" --> "PrefabSystemComponent[PrefabSystemComponent]"
    "ToolsApplication" --> "PropertyManagerComponent[PropertyManagerComponent]"
```

Sources:
- [Code/Editor/CryEdit.h:86-91]()
- [Code/Editor/MainWindow.h:243]()
- [Code/Framework/AzToolsFramework/AzToolsFramework/Application/ToolsApplication.h:27-30]()
- [Code/Framework/AzToolsFramework/AzToolsFramework/ActionManager/ActionManagerSystemComponent.h:12-13]()
- [Code/Framework/AzToolsFramework/AzToolsFramework/Application/ToolsApplication.cpp:55-57]()

## Core Editor Subsystems Summary

The editor infrastructure is partitioned into several independent yet tightly coordinated subsystems. Below is a summary mapping high-level tool components to their core code entities:

| Subsystem | Main Code Classes / Interfaces | Role Overview |
|---|---|---|
| **Document Property Editor** | `PropertyManagerComponent`, `PropertyCtrl` [Code/Framework/AzToolsFramework/AzToolsFramework/UI/PropertyEditor/PropertyManagerComponent.h](), [Code/Editor/Controls/ReflectedPropertyControl/PropertyCtrl.h]() | DOM-backed reflection UI framework providing generic property inspection and editing for components and assets. For details, see [Document Property Editor](#2.1). |
| **Asset Browser** | `AzAssetBrowserWindow`, `AzAssetBrowserRequestHandler` [Code/Editor/MainWindow.h:91](), [Code/Editor/IEditorImpl.cpp:58]() | Asset management interface communicating with the Asset Processor backend for file filtering, thumbnails, and drag-and-drop. For details, see [Asset Browser](#2.2). |
| **Prefab System** | `PrefabSystemComponent`, `PrefabIntegrationManager` [Code/Framework/AzToolsFramework/AzToolsFramework/Application/ToolsApplication.cpp:55-57](), [Code/Framework/AzToolsFramework/AzToolsFramework/UI/Prefab/PrefabIntegrationManager.h]() | Template-instance hierarchical management, override tracking, and runtime spawnable conversion. For details, see [Prefab System](#2.3). |
| **Viewport & Interaction** | `CLayoutViewPane`, `EditorInteractionSystemComponent` [Code/Editor/ViewPane.h:67](), [Code/Framework/AzToolsFramework/AzToolsFramework/ViewportSelection/EditorInteractionSystemComponent.h]() | 3D rendering viewports, camera navigation, raycasting, and manipulator tools. For details, see [Viewport and Editor Interaction](#2.4). |
| **Application Shell & Legacy Tools** | `CCryEditApp`, `MainWindow`, `QtViewPaneManager` [Code/Editor/CryEdit.h:86-91](), [Code/Editor/MainWindow.h:243](), [Code/Editor/Core/EditorActionsHandler.h]() | Application lifecycle, dock/view management, level document handling (`CCryEditDoc`), and legacy authoring tools like TrackView. For details, see [Editor Application Shell and Legacy Tools](#2.5). |

Sources:
- [Code/Editor/MainWindow.h:91]()
- [Code/Editor/ViewPane.h:67-70]()
- [Code/Editor/IEditorImpl.cpp:58-60]()
- [Code/Framework/AzToolsFramework/AzToolsFramework/Application/ToolsApplication.cpp:55-57]()
- [Code/Editor/CryEdit.h:86-91]()

## System Integration and Action Management

Editor commands, hotkeys, and menu structures are centralized under the Action Management framework (`ActionManagerInterface`, `MenuManagerInterface`, `ToolBarManagerInterface`) [Code/Framework/AzToolsFramework/AzToolsFramework/ActionManager/Action/ActionManagerInterface.h](), [Code/Framework/AzToolsFramework/AzToolsFramework/ActionManager/Menu/MenuManagerInterface.h](), [Code/Framework/AzToolsFramework/AzToolsFramework/ActionManager/ToolBar/ToolBarManagerInterface.h](). `EditorActionsHandler` registers default bindings, toolbars, and context menus for viewports and panels [Code/Editor/Core/EditorActionsHandler.cpp:115-164]().

**Diagram: "Editor Action Management Integration"**

```mermaid
graph TD
    "EditorActionsHandler[EditorActionsHandler]" -->|"Registers actions"| "ActionManagerInterface[ActionManagerInterface]"
    "EditorActionsHandler" -->|"Registers menus"| "MenuManagerInterface[MenuManagerInterface]"
    "EditorActionsHandler" -->|"Registers toolbars"| "ToolBarManagerInterface[ToolBarManagerInterface]"
    "CLayoutViewPane[CLayoutViewPane]" -->|"Generates toolbar"| "ToolBarManagerInterface"
    "CLayoutViewPane" -->|"Shows context menu"| "MenuManagerInterface"
```

Sources:
- [Code/Editor/Core/EditorActionsHandler.cpp:115-164]()
- [Code/Editor/ViewPane.cpp:92-98]()

## Editor Data Flow and Persistence

The editor operates as an interactive authoring layer over AzCore reflection, Prefab files, and the Asset Processor pipeline. Global editor preferences and viewport options are managed via `SEditorSettings` (global instance `gSettings`) [Code/Editor/Settings.h:35-40]() and synchronized through settings registries and Qt configuration groups.

Sources:
- [Code/Editor/Settings.h:35-40]()
- [Code/Editor/MainWindow.cpp:135-225]()

---

