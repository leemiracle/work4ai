<!-- source: DeepWiki mcp.deepwiki.com · repo FyroxEngine/Fyrox · page 2 Editor · fetched 2026-11-12 -->

# Editor

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- editor/src/lib.rs
- editor/src/menu/create.rs
- editor/src/menu/edit.rs
- editor/src/menu/file.rs
- editor/src/menu/mod.rs
- editor/src/menu/ui.rs
- editor/src/message.rs
- editor/src/scene/container.rs
- editor/src/scene/controller.rs
- editor/src/scene/dialog.rs
- editor/src/scene/mod.rs
- editor/src/ui_scene/menu.rs
- editor/src/ui_scene/mod.rs
- editor/src/world/menu.rs
- fyrox-ui/src/file_browser/field.rs
- fyrox-ui/src/node/constructor.rs
- fyrox-ui/src/node/container.rs

</details>



The Fyrox Editor is the central graphical application for creating and editing games using the Fyrox Engine. It provides a comprehensive environment for manipulating 3D/2D scenes, managing assets, and editing various game components. This page covers the architecture and main components of the editor itself, not the specific game development workflows or engine features.

For information about specific editing workflows, see the corresponding documentation pages such as [Scene Editor](#2.1), [Animation Editor](#2.6), or [TileMap Editor](#2.7).

## Architecture Overview

The editor lives in the `editor/` crate and is structured around the central `Editor` struct. Components communicate asynchronously through a `MessageSender`/`Receiver<Message>` channel pair. Scene state is isolated inside `EditorSceneEntry` objects managed by `SceneContainer`.

**Editor top-level component relationships**

```mermaid
graph TD
    Editor["Editor (editor/src/lib.rs)"]

    subgraph "Message Bus"
        MessageSender["MessageSender"]
        MessageReceiver["Receiver<Message>"]
    end

    subgraph "Scene Management"
        SceneContainer["SceneContainer"]
        EditorSceneEntry["EditorSceneEntry"]
        GameScene["GameScene"]
        UiScene["UiScene"]
        CommandStack["CommandStack"]
        InteractionModeContainer["InteractionModeContainer"]
    end

    subgraph "UI Panels"
        SceneViewer["SceneViewer"]
        WorldViewer["WorldViewer"]
        AssetBrowser["AssetBrowser"]
        CommandStackViewer["CommandStackViewer"]
        InspectorPlugin["InspectorPlugin"]
        LogPanel["LogPanel"]
    end

    subgraph "Editor Plugins"
        EditorPluginsContainer["EditorPluginsContainer"]
        AnimationEditorPlugin["AnimationEditorPlugin"]
        AbsmEditorPlugin["AbsmEditorPlugin"]
        TileMapEditorPlugin["TileMapEditorPlugin"]
        MaterialPlugin["MaterialPlugin"]
    end

    Editor --> MessageSender
    Editor --> MessageReceiver
    Editor --> SceneContainer
    Editor --> SceneViewer
    Editor --> WorldViewer
    Editor --> AssetBrowser
    Editor --> CommandStackViewer
    Editor --> InspectorPlugin
    Editor --> EditorPluginsContainer

    SceneContainer --> EditorSceneEntry
    EditorSceneEntry --> GameScene
    EditorSceneEntry --> UiScene
    EditorSceneEntry --> CommandStack
    EditorSceneEntry --> InteractionModeContainer

    EditorPluginsContainer --> AnimationEditorPlugin
    EditorPluginsContainer --> AbsmEditorPlugin
    EditorPluginsContainer --> TileMapEditorPlugin
    EditorPluginsContainer --> MaterialPlugin
```

Sources: [editor/src/lib.rs:615-670](), [editor/src/scene/container.rs:52-65](), [editor/src/lib.rs:154-166]()

## Editor Core

The `Editor` struct ([editor/src/lib.rs:615-670]()) is the central owner of all editor subsystems. It is constructed via `Editor::new` or `Editor::new_with_settings`, which initializes the `Engine`, builds the docking UI layout, instantiates all panels, and registers all editor plugins.

**Editor struct key fields**

| Field | Type | Purpose |
|---|---|---|
| `scenes` | `SceneContainer` | Manages all open scene entries |
| `message_sender` | `MessageSender` | Cloneable handle for sending `Message` values |
| `message_receiver` | `Receiver<Message>` | Processes incoming messages each frame |
| `engine` | `Engine` | Fyrox engine instance |
| `plugins` | `EditorPluginsContainer` | Registered editor plugins |
| `world_viewer` | `WorldViewer` | Scene hierarchy panel |
| `scene_viewer` | `SceneViewer` | Scene viewport panel |
| `asset_browser` | `AssetBrowser` | Asset file browser panel |
| `command_stack_viewer` | `CommandStackViewer` | Undo/redo history panel |
| `settings` | `Settings` | Persistent editor configuration |
| `mode` | `Mode` | Current editor mode (Edit/Build/Play) |
| `property_editors` | `Arc<PropertyEditorDefinitionContainer>` | Registered property editors |
| `docking_manager` | `Handle<DockingManager>` | Root docking layout widget |
| `startup_data` | `Option<StartupData>` | Initial working directory and scenes to open |
| `styles` | `FxHashMap<EditorStyle, StyleResource>` | Dark/light UI style resources |

The editor runs at a fixed timestep of `FIXED_TIMESTEP = 1.0 / 60.0` seconds ([editor/src/lib.rs:206]()).

**Editor mode state machine**

```mermaid
stateDiagram-v2
    [*] --> Edit
    Edit --> Build: "SwitchToBuildMode"
    Build --> Play: "build complete, play_after_build=true"
    Build --> Edit: "SwitchToEditMode / build failed"
    Play --> Edit: "SwitchToEditMode / process exits"
    Edit --> Play: "SwitchToBuildMode (play_after_build)"
```

The `Mode` enum ([editor/src/lib.rs:327-344]()) has three variants:

| Variant | Fields | Description |
|---|---|---|
| `Edit` | — | Normal scene editing |
| `Build` | `queue`, `process`, `play_after_build` | Project compilation in progress |
| `Play` | `process`, `active` | Game subprocess is running |

Sources: [editor/src/lib.rs:206](), [editor/src/lib.rs:327-344](), [editor/src/lib.rs:615-670](), [editor/src/lib.rs:718-790]()

### Message System

`MessageSender` ([editor/src/message.rs:127-172]()) wraps an `std::sync::mpsc::Sender<Message>`. It is `Clone` and `Send + Sync`, so any panel or plugin can hold a copy and enqueue messages. The `Editor` holds the single `Receiver<Message>` and processes all messages in its update loop.

**Message dispatch flow**

```mermaid
sequenceDiagram
    participant Panel as "Panel / Plugin"
    participant Sender as "MessageSender"
    participant Receiver as "Receiver<Message> (Editor)"
    participant Entry as "EditorSceneEntry"
    participant Controller as "dyn SceneController"
    participant Stack as "CommandStack"

    Panel->>Sender: "do_command(cmd) / send(Message::X)"
    Sender->>Receiver: "mpsc channel"
    Receiver->>Entry: "route by message variant"
    Entry->>Controller: "do_command / undo / redo"
    Controller->>Stack: "execute command"
    Stack-->>Controller: "command applied"
    Controller-->>Receiver: "scene updated"
```

**Selected `Message` enum variants** ([editor/src/message.rs:47-124]()):

| Variant | Purpose |
|---|---|
| `DoCommand(Command)` | Execute a command on the active scene |
| `UndoCurrentSceneCommand` | Undo the last command |
| `RedoCurrentSceneCommand` | Redo the last undone command |
| `SaveScene { id, path }` | Save scene with given UUID to path |
| `LoadScene(PathBuf)` | Load a scene file |
| `NewScene` / `NewUiScene` | Create empty game/UI scene |
| `CloseScene(Uuid)` | Close scene by UUID |
| `SelectionChanged { old_selection }` | Notify panels of selection change |
| `SetInteractionMode(Uuid)` | Switch the active interaction mode |
| `SwitchToBuildMode { play_after_build }` | Start a build |
| `SwitchToEditMode` | Return to edit mode |
| `OpenAnimationEditor` / `OpenAbsmEditor` | Open plugin windows |
| `OpenMaterialEditor(MaterialResource)` | Open material editor for resource |
| `ShowInAssetBrowser(PathBuf)` | Navigate asset browser to path |
| `ForceSync` | Force all panels to sync with model |
| `SetAssetBrowserCurrentDir(PathBuf)` | Navigate asset browser directory |

`MessageSender` also exposes convenience methods: `do_command`, `do_command_group`, and `send_command` for common patterns ([editor/src/message.rs:139-171]()).

Sources: [editor/src/message.rs:47-172]()

## Scene Management

`SceneContainer` ([editor/src/scene/container.rs:466-580]()) manages all open scenes. It always contains a `null_scene` entry (backed by `NullSceneController`) that is active when no real scene is open, ensuring the rest of the editor never needs to handle a `None` scene.

**Scene management type hierarchy**

```mermaid
classDiagram
    class SceneContainer {
        -null_scene: "EditorSceneEntry"
        +entries: "Vec<EditorSceneEntry>"
        -current_scene: "Option<usize>"
        +add_and_select(entry)
        +set_current_scene(id: Uuid) bool
        +current_scene_entry_ref() "&EditorSceneEntry"
        +entry_by_scene_id(id: Uuid) "Option<&EditorSceneEntry>"
    }

    class EditorSceneEntry {
        +has_unsaved_changes: bool
        +path: "Option<PathBuf>"
        +selection: Selection
        +command_stack: CommandStack
        +controller: "Box<dyn SceneController>"
        +interaction_modes: InteractionModeContainer
        +current_interaction_mode: "Option<Uuid>"
        +id: Uuid
        +new_game_scene(...)
        +new_ui_scene(...)
        +new_null_scene(...)
        +need_save() bool
        +save(path, settings, engine)
        +set_interaction_mode(engine, mode)
    }

    class SceneController {
        <<interface>>
        +on_key_up() bool
        +on_key_down() bool
        +on_mouse_move()
        +on_mouse_up()
        +on_mouse_down()
        +on_mouse_wheel()
        +on_drag_over()
        +on_drop()
        +render_target() "Option<TextureResource>"
        +file_type() FileType
        +save() "Result<String,String>"
        +do_command()
        +undo()
        +redo()
        +clear_command_stack()
        +on_before_render()
        +on_after_render()
        +update() "Option<TextureResource>"
        +is_interacting() bool
        +on_destroy()
        +on_message() bool
        +command_names() "Vec<String>"
    }

    class GameScene {
        +scene: "Handle<Scene>"
        +scene_content_root: "Handle<Node>"
        +editor_objects_root: "Handle<Pivot>"
        +camera_controller: CameraController
        +clipboard: Clipboard
        +graph_switches: GraphUpdateSwitches
        +highlighter: "Option<Rc<RefCell<HighlightRenderPass>>>"
        +grid: "Handle<Mesh>"
    }

    class UiScene {
        +ui: UserInterface
        +render_target: TextureResource
        +clipboard: Clipboard
        +ui_update_switches: UiUpdateSwitches
    }

    class NullSceneController {
    }

    SceneContainer "1" *-- "0..*" EditorSceneEntry
    EditorSceneEntry --> SceneController
    SceneController <|-- GameScene
    SceneController <|-- UiScene
    SceneController <|-- NullSceneController
```

Each `EditorSceneEntry` can be constructed with `new_game_scene`, `new_ui_scene`, or `new_null_scene`. During construction, the appropriate set of `InteractionMode` implementations is registered ([editor/src/scene/container.rs:91-196]()).

`GameScene` renders into an off-screen `TextureResource` render target and freezes physics simulation (via `GraphUpdateSwitches`) while editing. Editor-only nodes (camera, grid, gizmos) are parented under `editor_objects_root` and kept separate from `scene_content_root` during save via `make_purified_scene` ([editor/src/scene/mod.rs:255-268]()).

`UiScene` wraps a second `UserInterface` instance and also renders to an off-screen render target ([editor/src/ui_scene/mod.rs:81-88]()).

Sources: [editor/src/scene/container.rs:52-465](), [editor/src/scene/mod.rs:133-152](), [editor/src/ui_scene/mod.rs:81-113](), [editor/src/scene/controller.rs:43-172]()

## Scene Viewer

`SceneViewer` ([editor/src/scene_viewer/]()), housed in `editor/src/scene_viewer/`, is the panel that renders the active scene to an off-screen texture and displays it as an `Image` widget. It owns the `SceneGizmo` (a small orientation cube rendered in a corner). Interaction mode toolbar buttons are displayed above the scene frame.

Key responsibilities:
- Hosts the `frame: Handle<Image>` that displays the rendered scene texture
- Hosts the `selection_frame` overlay widget for rubber-band selection
- Contains toolbar buttons that send `Message::SetInteractionMode(uuid)` when clicked
- Forwards mouse and keyboard events from the scene frame to the active `EditorSceneEntry`

See page [2.1]() for a detailed description of `SceneViewer`.

Sources: [editor/src/lib.rs:139-146](), [editor/src/lib.rs:810-811]()

## Camera Controller

`CameraController` (in `editor/src/camera/`) is owned by `GameScene` and manages the editor camera rig. It provides ray-cast based object picking via `pick(&graph, PickingOptions)` and handles mouse/keyboard navigation events forwarded from `EditorSceneEntry`. See page [2.8]() for further detail on the interaction mode system and camera navigation.

Sources: [editor/src/scene/mod.rs:139](), [editor/src/scene/mod.rs:206-221]()

## Interaction Modes

Each `EditorSceneEntry` owns an `InteractionModeContainer` holding the set of `InteractionMode` implementations registered for that scene type. The active mode receives forwarded mouse/keyboard events. See page [2.8]() for full documentation.

**Modes registered per scene type**

| Scene Type | Registered Modes |
|---|---|
| `GameScene` | `SelectInteractionMode`, `MoveInteractionMode`, `RotateInteractionMode`, `ScaleInteractionMode`, `EditNavmeshMode`, `TerrainInteractionMode` |
| `UiScene` | `UiSelectInteractionMode`, `MoveWidgetsInteractionMode` |

Sources: [editor/src/scene/container.rs:109-141](), [editor/src/scene/container.rs:162-178]()

## Command System

All scene mutations go through `CommandTrait` implementations stored in `CommandStack`. This provides undo/redo for all editing operations. See page [2.5]() for full documentation. The key types are:

- `Command` — type-erased wrapper around `Box<dyn CommandTrait>` ([editor/src/command/]()), routed as `Message::DoCommand`
- `CommandStack` — owns the executed and undone command lists; bounded by `max_history_entries`
- `GameSceneContext` — context object injected during command execution for game scenes, providing mutable access to the scene, selection, clipboard, and sender
- `CommandGroup` — groups multiple commands into one atomic undo/redo unit

Sources: [editor/src/message.rs:47-48](), [editor/src/scene/mod.rs:773-782]()

## Settings System

`Settings` (in `editor/src/settings/`) is loaded at startup via `Settings::load()` and persisted to disk. It is passed by reference throughout the editor.

| Settings Category | Key Controlled Behavior |
|---|---|
| `general` | Max history entries, editor style (`EditorStyle::Dark` / `Light`) |
| `graphics` | Draw grid, rendering quality |
| `selection` | Ignore back faces, picking options |
| `camera` | Speed, zoom speed, zoom range |
| `move_mode_settings` | Grid snapping for move mode |
| `rotate_mode_settings` | Angle snapping for rotate mode |
| `key_bindings` | Configurable keyboard shortcuts |
| `scene_settings` | Per-scene camera position (keyed by `PathBuf`) |
| `recent` | `RecentFiles` list for the File menu |
| `windows` | Window size, position, maximized state |
| `debugging` | Show physics, show bounds, save scene as text |

Components subscribe to `SettingsMessage::Changed` via an `mpsc::Sender<SettingsMessage>` pushed into `settings.subscribers` ([editor/src/scene/mod.rs:203-204]()).

Sources: [editor/src/settings/](), [editor/src/scene/mod.rs:151](), [editor/src/lib.rs:741-751]()

## Editor UI and Docking System

The root UI is a `Grid` widget containing the menu bar and a `DockingManager`. All major panels are arranged as `Tile` nodes inside the docking manager. The default layout is constructed in `Editor::new_with_settings` ([editor/src/lib.rs:853-960]()).

**Default docking layout (simplified)**

```mermaid
graph TD
    RootGrid["root_grid: Handle<Grid>"]
    Menu["menu.menu (row 0)"]
    DockingManager["docking_manager: Handle<DockingManager> (row 1)"]

    RootGrid --> Menu
    RootGrid --> DockingManager

    DockingManager --> TopRow["Vertical split (75% / 25%)"]

    TopRow --> Upper["Horizontal tiles"]
    TopRow --> Lower["Horizontal tiles"]

    Upper --> WorldOutliner["WorldViewer.window (25%)"]
    Upper --> CenterRight["Horizontal split (66%)"]

    CenterRight --> SceneViewerTile["SceneViewer.window() (66%)"]
    CenterRight --> InspectorTile["inspector_plugin.window (34%)"]

    Lower --> BottomLeft["Horizontal split (80%)"]
    Lower --> BottomRight["Horizontal split (50%)"]

    BottomLeft --> AssetBrowserTile["asset_browser.window (80%)"]
    BottomLeft --> CommandStackTile["command_stack_viewer.window (20%)"]

    BottomRight --> AudioTile["audio_panel.window (50%)"]
    BottomRight --> LogTile["log panel (50%)"]
```

The menu bar is composed of `FileMenu`, `EditMenu`, `CreateEntityRootMenu`, `ViewMenu`, `UtilsMenu`, and `HelpMenu`, each implemented in `editor/src/menu/`.

**File menu keyboard shortcuts**

| Action | Shortcut |
|---|---|
| New Scene | `Ctrl+N` |
| New UI Scene | — |
| Load Scene | `Ctrl+L` |
| Save Scene | `Ctrl+S` |
| Save Scene As | `Ctrl+Shift+S` |
| Save All | `Ctrl+Alt+S` |
| Close Current Scene | `Ctrl+Q` |
| Exit | `Alt+F4` |

The **Create** menu is dynamically populated from `SerializationContext.node_constructors` for game scenes, and from `WidgetConstructorContainer` for UI scenes ([editor/src/menu/create.rs:128-165]()).

Sources: [editor/src/lib.rs:853-960](), [editor/src/menu/mod.rs:61-70](), [editor/src/menu/file.rs:52-103](), [editor/src/menu/create.rs:50-115]()

## Project and File Management

Scene file management is coordinated through `Message` variants dispatched from `FileMenu`. Game scenes are saved as `.rgs` files and UI scenes as `.ui` files.

**Scene save flow**

```mermaid
sequenceDiagram
    participant FileMenu as "FileMenu (editor/src/menu/file.rs)"
    participant Sender as "MessageSender"
    participant Editor as "Editor update loop"
    participant Entry as "EditorSceneEntry"
    participant Controller as "GameScene / UiScene"
    participant FS as "File System"

    FileMenu->>Sender: "Message::SaveScene { id, path }"
    Sender->>Editor: "mpsc channel"
    Editor->>Entry: "entry.save(path, settings, engine)"
    Entry->>Controller: "controller.save(path, settings, engine)"
    Controller->>FS: "Visitor::save_ascii_to_file(path)"
    FS-->>Controller: "Ok"
    Controller-->>Editor: "Result<String, String>"
```

`GameScene::save` calls `make_purified_scene` first, which clones the scene excluding `editor_objects_root` nodes, then serializes with `Visitor` ([editor/src/scene/mod.rs:270-298]()).

When a scene has unsaved changes and the user tries to close or open another scene, `SaveSceneConfirmationDialog` intercepts the action and prompts the user ([editor/src/lib.rs:377-518]()). The `SaveSceneConfirmationDialogAction` enum encodes what to do after saving: open load dialog, load a specific scene, make a new scene, or close the scene.

The `StartupData` struct ([editor/src/lib.rs:351-362]()) carries the initial `working_directory` and a list of `scenes` to open at launch, as well as a `named_objects` flag for the graphics context.

Sources: [editor/src/menu/file.rs:363-481](), [editor/src/scene/mod.rs:270-298](), [editor/src/lib.rs:351-518]()

## Asset Browser

`AssetBrowser` (in `editor/src/asset/`) displays the project file system and generates asset previews. Assets can be dragged from the browser into the scene viewport. When a `Model` asset is dragged over the `SceneViewer`, `GameScene::on_drag_over` instantiates a preview instance; on drop, an `AddModelCommand` is issued ([editor/src/scene/mod.rs:577-706]()).

See page [2.4]() for full documentation.

Sources: [editor/src/lib.rs:811](), [editor/src/scene/mod.rs:577-706]()

## World Viewer

`WorldViewer` (in `editor/src/world/`) displays the scene graph hierarchy as a tree widget and synchronizes with the active scene. Right-clicking a node opens `SceneNodeContextMenu` (for game scenes) or `WidgetContextMenu` (for UI scenes). See page [2.2]() for full documentation.

Sources: [editor/src/lib.rs:184](), [editor/src/lib.rs:825-833]()

## Property Inspector

The inspector is implemented as an `InspectorPlugin` (in `editor/src/plugins/inspector/`). It holds a `head: Handle<UiNode>` that other panels (e.g., `BBCodePanel`, `ParticleSystemPreviewControlPanel`, `MeshControlPanel`) attach auxiliary widgets to. Property editors are registered in `Arc<PropertyEditorDefinitionContainer>` and passed through the editor as `property_editors`. See page [2.3]() for full documentation.

The `Selection` enum allows typed access to the current selection context:
- `as_graph()` → `Option<&GraphSelection>` — selected scene nodes
- `as_ui()` → `Option<&UiSelection>` — selected UI widgets
- `as_navmesh()` → `Option<&NavmeshSelection>` — selected navmesh elements
- `as_absm()` → `Option<&AbsmSelection>` — selected ABSM states/transitions
- `as_animation()` → `Option<&AnimationSelection>` — selected animation tracks

Sources: [editor/src/lib.rs:804-807](), [editor/src/lib.rs:842-848](), [editor/src/scene/mod.rs:44-98]()

## Building and Running Games

The editor triggers builds via `Message::SwitchToBuildMode { play_after_build }`. The `Mode::Build` variant carries a `VecDeque<CommandDescriptor>` queue of build steps (from `fyrox-build-tools`) and a `Option<std::process::Child>` for the running subprocess. When `play_after_build` is `true`, the game process is launched automatically on successful build as `Mode::Play` ([editor/src/lib.rs:327-344]()).

`BuildWindow` (from `fyrox_build_tools`) is displayed during compilation. The optional `ExportWindow` handles the export pipeline for distribution builds.

Sources: [editor/src/lib.rs:327-344](), [editor/src/lib.rs:636]()

## Plugin System

`EditorPluginsContainer` (in `editor/src/plugin/`) holds a `Vec<Box<dyn EditorPlugin>>`. The `EditorPlugin` trait receives callbacks on selection changes, incoming `Message` values, and UI messages.

**Built-in editor plugins**

```mermaid
graph LR
    EditorPluginsContainer["EditorPluginsContainer"]

    EditorPluginsContainer --> AbsmEditorPlugin["AbsmEditorPlugin\n(editor/src/plugins/absm/)"]
    EditorPluginsContainer --> AnimationEditorPlugin["AnimationEditorPlugin\n(editor/src/plugins/animation/)"]
    EditorPluginsContainer --> ColliderPlugin["ColliderPlugin\n(editor/src/plugins/collider/)"]
    EditorPluginsContainer --> CurveEditorPlugin["CurveEditorPlugin\n(editor/src/plugins/curve_editor/)"]
    EditorPluginsContainer --> MaterialPlugin["MaterialPlugin\n(editor/src/plugins/material/)"]
    EditorPluginsContainer --> ReflectionProbePlugin["ReflectionProbePlugin\n(editor/src/plugins/probe/)"]
    EditorPluginsContainer --> RagdollPlugin["RagdollPlugin\n(editor/src/plugins/ragdoll/)"]
    EditorPluginsContainer --> SettingsPlugin["SettingsPlugin\n(editor/src/plugins/settings/)"]
    EditorPluginsContainer --> UiStatisticsPlugin["UiStatisticsPlugin\n(editor/src/plugins/stats/)"]
    EditorPluginsContainer --> TileMapEditorPlugin["TileMapEditorPlugin\n(editor/src/plugins/tilemap/)"]
    EditorPluginsContainer --> InspectorPlugin["InspectorPlugin\n(editor/src/plugins/inspector/)"]
```

The `InspectorPlugin` is instantiated separately and its `head` and `window` handles are stored directly on `Editor` because multiple panels attach children to `inspector_plugin.head`. The remaining plugins are stored in `plugins: EditorPluginsContainer`.

Property editors for custom types can be added by accessing `editor.property_editors: Arc<PropertyEditorDefinitionContainer>` ([editor/src/lib.rs:669]()).

Sources: [editor/src/lib.rs:154-166](), [editor/src/lib.rs:647](), [editor/src/lib.rs:669](), [editor/src/lib.rs:842-843]()

## Conclusion

The Fyrox Editor provides a comprehensive environment for game development with the Fyrox Engine. Its component-based architecture, flexible UI, and extensive tools make it suitable for a wide range of game development projects. The editor seamlessly integrates with the engine's core systems while providing an intuitive interface for manipulating game assets and scenes.

For more detailed information about specific aspects of the editor, see the [Scene Editor](#2.1), [Inspector](#2.3), [Asset Browser](#2.4), or other related pages.

---

