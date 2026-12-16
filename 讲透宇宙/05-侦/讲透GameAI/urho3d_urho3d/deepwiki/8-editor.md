<!-- source: DeepWiki mcp.deepwiki.com · repo urho3d/urho3d · page 8 Editor · fetched 2026-11-12 -->

# Editor

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- Source/Urho3D/AngelScript/SceneAPI.cpp
- Source/Urho3D/Core/Attribute.h
- Source/Urho3D/Graphics/ParticleEffect.cpp
- Source/Urho3D/Graphics/ParticleEffect.h
- Source/Urho3D/Urho2D/ParticleEffect2D.cpp
- bin/Data/EditorStrings.json
- bin/Data/Particle/Burst.xml
- bin/Data/Scripts/Editor.as
- bin/Data/Scripts/Editor/AttributeEditor.as
- bin/Data/Scripts/Editor/EditorActions.as
- bin/Data/Scripts/Editor/EditorColorWheel.as
- bin/Data/Scripts/Editor/EditorCubeCapture.as
- bin/Data/Scripts/Editor/EditorEventsHandlers.as
- bin/Data/Scripts/Editor/EditorHierarchyWindow.as
- bin/Data/Scripts/Editor/EditorInspectorWindow.as
- bin/Data/Scripts/Editor/EditorLayers.as
- bin/Data/Scripts/Editor/EditorParticleEffect.as
- bin/Data/Scripts/Editor/EditorPreferences.as
- bin/Data/Scripts/Editor/EditorResourceBrowser.as
- bin/Data/Scripts/Editor/EditorScene.as
- bin/Data/Scripts/Editor/EditorSettings.as
- bin/Data/Scripts/Editor/EditorSpawn.as
- bin/Data/Scripts/Editor/EditorUI.as
- bin/Data/Scripts/Editor/EditorUIElement.as
- bin/Data/Scripts/Editor/EditorView.as
- bin/Data/Textures/Editor/HSV20.png
- bin/Data/UI/EditorColorWheel.xml
- bin/Data/UI/EditorLayersWindow.xml
- bin/Data/UI/EditorParticleEffectWindow.xml
- bin/Data/UI/EditorPreferencesDialog.xml
- bin/Data/UI/EditorSettingsDialog.xml
- bin/Data/UI/EditorSpawnWindow.xml

</details>



The Urho3D Editor is a comprehensive scene editing tool implemented in AngelScript that provides a visual interface for creating and editing 3D scenes, UI layouts, and other game assets. This document explains the editor's interface, functionality, and common usage patterns.

For information about engine scripting, see [Scripting System](#6). For details on the rendering pipeline used by the editor, see [Rendering System](#4).

## Architecture Overview

The editor is built as a script application on top of the Urho3D engine, consisting of several interconnected systems that manage the editing environment.

```mermaid
graph TD
    MainEditor["Editor.as (Main Script)"] --> EditorUI["EditorUI.as (UI System)"]
    MainEditor --> EditorScene["EditorScene.as (Scene System)"]
    MainEditor --> EditorResourceBrowser["EditorResourceBrowser.as (Resources)"]
    
    EditorUI --> EditorToolBar["EditorToolBar.as"]
    EditorUI --> EditorSecondaryToolbar["EditorSecondaryToolbar.as"]
    EditorUI --> EditorView["EditorView.as (Viewport)"]
    
    EditorScene --> EditorActions["EditorActions.as (Undo/Redo)"]
    EditorScene --> EditorGizmo["EditorGizmo.as (Transform)"]
    
    EditorUI --> HierarchyWindow["EditorHierarchyWindow.as"]
    EditorUI --> InspectorWindow["EditorInspectorWindow.as"]
    EditorUI --> SpecializedEditors["Specialized Editors"]
    
    SpecializedEditors --> EditorMaterial["EditorMaterial.as"]
    SpecializedEditors --> EditorParticleEffect["EditorParticleEffect.as"]
    SpecializedEditors --> EditorTerrain["EditorTerrain.as"]
    SpecializedEditors --> EditorSpawn["EditorSpawn.as"]
```

Sources:
- bin/Data/Scripts/Editor.as
- bin/Data/Scripts/Editor/EditorView.as
- bin/Data/Scripts/Editor/EditorScene.as
- bin/Data/Scripts/Editor/EditorUI.as

## Editor Interface

The editor interface consists of several key elements that provide access to all editing functionality:

### Main Menu and Toolbars

The top menu bar offers comprehensive access to all editor functions:
- **File**: Scene loading/saving, import/export, and resource management
- **Edit**: Clipboard operations, transformation, and scene modifications
- **Create**: Node and component creation tools
- **View**: Window visibility controls
- **UI-layout**: Tools for UI element editing

The main toolbar provides quick access to common editing functions:
- Edit mode selection (Move, Rotate, Scale, Select)
- Axis mode selection (World, Local)
- Scene playback controls
- Picking mode selection

Sources:
- bin/Data/Scripts/Editor/EditorUI.as:67-102
- bin/Data/Scripts/Editor/EditorToolBar.as

### Viewports

The editor supports multiple viewport configurations for scene visualization:

```mermaid
classDiagram
    class ViewportContext {
        +Camera@ camera
        +Node@ cameraNode
        +Node@ cameraLookAtNode
        +Viewport@ viewport
        +float cameraYaw
        +float cameraPitch
        +UIElement@ viewportContextUI
        +uint viewportId
        +ResetCamera()
        +Update()
        +CreateViewportContextUI()
        +HandleResize()
    }
    
    class ViewportModes {
        VIEWPORT_SINGLE
        VIEWPORT_TOP
        VIEWPORT_BOTTOM
        VIEWPORT_LEFT
        VIEWPORT_RIGHT
        VIEWPORT_TOP_LEFT
        VIEWPORT_TOP_RIGHT
        VIEWPORT_BOTTOM_LEFT
        VIEWPORT_BOTTOM_RIGHT
        VIEWPORT_QUAD
    }
    
    ViewportContext --> "1" Camera : contains
    ViewportContext --> "1" Viewport : contains
    ViewportContext --> "1" Node : cameraNode
    ViewportContext --> "1" Node : cameraLookAtNode
```

The viewport system allows:
- Single, split, or quad view configurations
- Camera controls for panning, rotating, and zooming
- Grid visualization for spatial reference
- Transform gizmos for object manipulation

Sources:
- bin/Data/Scripts/Editor/EditorView.as:136-471
- bin/Data/Scripts/Editor/EditorView.as:673-746

### Editor Windows

The editor features several dockable windows that provide specialized functionality:

```mermaid
graph TD
    EditorWindows["Editor Windows"] --> HierarchyWindow["Hierarchy Window (Scene Tree)"]
    EditorWindows --> InspectorWindow["Inspector Window (Attributes)"]
    EditorWindows --> ResourceBrowser["Resource Browser (Assets)"]
    EditorWindows --> SpecializedWindows["Specialized Windows"]
    
    SpecializedWindows --> MaterialEditor["Material Editor"]
    SpecializedWindows --> ParticleEditor["Particle Effect Editor"]
    SpecializedWindows --> SpawnEditor["Spawn Editor"]
    SpecializedWindows --> TerrainEditor["Terrain Editor"]
    SpecializedWindows --> ColorWheel["Color Wheel"]
    SpecializedWindows --> LayerEditor["Layer Editor"]
    
    HierarchyWindow --> SceneTree["Scene Nodes & Components List"]
    InspectorWindow --> AttributeContainers["Node/Component Attribute Containers"]
    ResourceBrowser --> ResourceFilters["Resource Type Filters"]
    ResourceBrowser --> ResourcePreview["Resource Preview Panel"]
```

Sources:
- bin/Data/Scripts/Editor/EditorHierarchyWindow.as
- bin/Data/Scripts/Editor/EditorInspectorWindow.as
- bin/Data/Scripts/Editor/EditorResourceBrowser.as

## Scene Editing

Scene editing is the primary function of the editor, providing tools for creating and manipulating 3D scenes.

### Hierarchy Window

The hierarchy window displays the scene structure as a tree view, showing nodes and components:
- Nodes represent physical or logical entities in the scene
- Components add functionality to nodes (e.g., models, physics, audio)
- Selection in the hierarchy displays attributes in the inspector
- Context menu provides additional operations (create, delete, duplicate)

```mermaid
graph TD
    Scene["Scene"] --> Nodes["Nodes"]
    Nodes --> Components["Components"]
    
    Nodes --> Child1["Child Node 1"]
    Nodes --> Child2["Child Node 2"]
    
    Child1 --> ChildComponents1["Components"]
    Child2 --> ChildComponents2["Components"]
    
    Components --> StaticModel["StaticModel"]
    Components --> RigidBody["RigidBody"]
    Components --> CollisionShape["CollisionShape"]
    
    ChildComponents1 --> Light["Light"]
    ChildComponents2 --> Camera["Camera"]
```

Sources:
- bin/Data/Scripts/Editor/EditorHierarchyWindow.as:56-86
- bin/Data/Scripts/Editor/EditorHierarchyWindow.as:174-284

### Inspector Window

The inspector window displays and allows editing of attributes for selected objects:
- Shows attributes based on the selected object type
- Provides appropriate editors for different attribute types
- Allows creating and managing custom variables
- Shows node tags and component enabled state

Sources:
- bin/Data/Scripts/Editor/EditorInspectorWindow.as:126-173
- bin/Data/Scripts/Editor/AttributeEditor.as

### Gizmo System

The gizmo system provides visual manipulation tools for transforming objects:
- Move gizmo: Translate objects along X, Y, or Z axes
- Rotate gizmo: Rotate objects around X, Y, or Z axes
- Scale gizmo: Resize objects uniformly or along specific axes
- Options for world or local axis orientation

Sources:
- bin/Data/Scripts/Editor/EditorGizmo.as

### Undo/Redo System

The editor includes a comprehensive undo/redo system for reversible editing:
- Edit actions are recorded for undo/redo operations
- Supports multiple types of actions (create, delete, modify)
- Actions can be grouped for complex operations

Sources:
- bin/Data/Scripts/Editor/EditorActions.as:1-105

## Resource Management

The resource browser provides tools for managing and accessing game assets:

```mermaid
graph TD
    ResourceSystem["Resource Browser System"] --> ResourceDirs["Resource Directories"]
    ResourceSystem --> ResourceTypes["Resource Type Identifiers"]
    ResourceSystem --> BrowserUI["Browser UI Components"]
    
    ResourceDirs --> Cache["ResourceCache"]
    ResourceDirs --> DirectoryScanner["Directory Scanner"]
    
    ResourceTypes --> Models["Model/Animation Types"]
    ResourceTypes --> Materials["Material Types"]
    ResourceTypes --> Textures["Texture Types"]
    ResourceTypes --> Scripts["Script Types"]
    ResourceTypes --> Scenes["Scene Types"]
    ResourceTypes --> ParticleEffects["Particle Effect Types"]
    
    BrowserUI --> DirectoryList["Directory ListView"]
    BrowserUI --> FileList["File ListView"]
    BrowserUI --> PreviewPanel["Preview Panel (View3D)"]
    BrowserUI --> SearchFilter["Search & Filtering"]
```

The resource browser allows:
- Browsing resource directories and files
- Filtering resources by type
- Searching for specific resources
- Previewing compatible resources (models, materials, etc.)
- Dragging resources into the scene or inspector

Sources:
- bin/Data/Scripts/Editor/EditorResourceBrowser.as:146-169
- bin/Data/Scripts/Editor/EditorResourceBrowser.as:220-260

## Specialized Editors

The editor includes several specialized tools for specific content types:

### Particle Effect Editor

The particle effect editor provides a visual interface for creating and editing particle effects:
- Controls for emission parameters (rate, direction, velocity)
- Particle property configuration (size, color, rotation)
- Color and texture frame animation
- Real-time preview of effects

Sources:
- bin/Data/Scripts/Editor/EditorParticleEffect.as:28-58
- bin/Data/UI/EditorParticleEffectWindow.xml

### Material Editor

The material editor allows creating and modifying materials:
- Technique and shader selection
- Texture assignment for diffuse, normal, specular maps, etc.
- Material parameter adjustment
- Real-time preview

### Spawn Editor

The spawn editor provides tools for configuring object spawning:
- Controls for position, rotation, and scale randomization
- Spawn count and radius settings
- Parent/child relationship configuration
- Align-to-normal options

Sources:
- bin/Data/Scripts/Editor/EditorSpawn.as:29-77
- bin/Data/UI/EditorSpawnWindow.xml

### Other Specialized Tools

- **Terrain Editor**: For sculpting and texturing terrain
- **Layer Editor**: For managing rendering and physics layers
- **Color Wheel**: For precise color selection
- **Sound Type Editor**: For configuring sound categories

## Editor Settings and Preferences

The editor provides customization options through settings and preferences dialogs:

### Editor Settings

The settings dialog configures editor behavior:
- Camera settings (near/far clip, field of view, speed)
- Manipulation settings (move/rotate/scale steps, snap options)
- Hotkey modes (standard or Blender-style)
- Resource path handling

Sources:
- bin/Data/Scripts/Editor/EditorSettings.as:6-17
- bin/Data/UI/EditorSettingsDialog.xml

### Editor Preferences

The preferences dialog customizes editor appearance:
- UI colors for nodes, components, and attributes
- Default zone settings (ambient color, fog)
- Grid settings (color, size, subdivisions)
- Language selection

Sources:
- bin/Data/Scripts/Editor/EditorPreferences.as

## Editing Workflow

The typical editing workflow in the Urho3D Editor involves:

1. **Scene Creation/Loading**:
   - Create a new scene or load an existing one via the File menu
   - Configure scene parameters using the inspector

2. **Object Creation and Manipulation**:
   - Add nodes and components through the Create menu or hierarchy context menu
   - Position, rotate, and scale objects using transformation gizmos
   - Configure component properties in the inspector

3. **Resource Assignment**:
   - Browse and select resources through the resource browser
   - Assign models, materials, textures, etc., to objects via the inspector
   - Import external resources through the import options

4. **Testing and Refinement**:
   - Test scene behavior using the play/pause controls
   - Make adjustments to objects and properties as needed
   - Use the specialized editors for complex content

5. **Scene Saving and Export**:
   - Save the scene in Urho3D format
   - Export to other formats if needed

This workflow is supported by the various editor windows and tools described above, providing a comprehensive environment for game content creation.

Sources:
- bin/Data/Scripts/Editor/EditorScene.as:181-285
- bin/Data/Scripts/Editor/EditorGizmo.as
- bin/Data/Scripts/Editor/EditorImport.as

## Conclusion

The Urho3D Editor is a versatile tool for creating and manipulating 3D scenes, UI layouts, and other game content. Its modular design, comprehensive feature set, and intuitive interface make it a powerful asset for Urho3D engine development.

Key strengths include:
- Multiple viewport options for different viewing perspectives
- Comprehensive scene hierarchy and component management
- Extensive attribute editing capabilities
- Specialized editors for complex content types
- Resource management and preview functionality
- Undo/redo support for safe experimentation

The editor's AngelScript implementation also makes it highly customizable and extensible for specific project needs.

---

