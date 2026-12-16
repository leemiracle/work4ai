<!-- source: DeepWiki mcp.deepwiki.com · repo jynew/jynew · page 7 Development Tools · fetched 2026-11-12 -->

# Development Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .gitignore
- jyx2/.gitignore
- jyx2/Assets/Editor/BuildTools.meta
- jyx2/Assets/Editor/BuildTools/Jyx2BuildTool.cs
- jyx2/Assets/Editor/BuildTools/Jyx2BuildTool.cs.meta
- jyx2/Assets/Editor/Jyx2MenuItems.cs
- jyx2/Assets/Editor/Jyx2MenuItems.cs.meta
- jyx2/Assets/Editor/Rotate_Terrain.cs.meta
- jyx2/Assets/Editor/SceneSwitcher.cs
- jyx2/Assets/Editor/SceneSwitcher.cs.meta
- jyx2/Assets/Editor/ToolbarExtender.meta
- jyx2/Assets/Editor/ToolbarExtender/ToolbarCallback.cs
- jyx2/Assets/Editor/ToolbarExtender/ToolbarCallback.cs.meta
- jyx2/Assets/Editor/ToolbarExtender/ToolbarExtender.cs
- jyx2/Assets/Editor/ToolbarExtender/ToolbarExtender.cs.meta
- jyx2/Assets/Resources/GlobalAssetConfig.asset
- jyx2/Assets/Scripts/LuaCore/LuaManager.cs

</details>



## Overview

This page documents the development tools and workflows available for Jyx2 developers. These tools are designed to streamline the development process, improve productivity, and facilitate common tasks within the Unity editor. The main focus is on custom editor extensions, build automation, and workflow optimizations specific to the Jyx2 codebase.

For information about the skill editor tool specifically, see [Skill Editor](#7.2).

## Quick Navigation System

The Jyx2 project implements a comprehensive quick navigation system that allows developers to quickly access important project resources, scenes, and files directly from the Unity Editor menu.

### Menu Navigation

The quick navigation system is implemented through a series of menu items that provide direct access to common development resources.

```mermaid
flowchart TD
    MainMenu["项目快速导航 (Project Quick Navigation)"] --> SceneNav["Scene Navigation"]
    MainMenu --> ScriptNav["Script Navigation"]
    MainMenu --> ResourceNav["Resource Navigation"]
    
    SceneNav --> |"技能编辑器\n(Skill Editor)"| SkillEditorScene["Jyx2SkillEditor.unity"]
    SceneNav --> |"全模型预览\n(All Models Preview)"| AllModelsScene["AllModels.unity"]
    
    ScriptNav --> |"蓝图脚本\n(Graph Scripts)"| EventsGraph["EventsGraph"]
    ScriptNav --> |"Lua脚本"| LuaScripts["Lua Scripts"]
    
    ResourceNav --> CharacterResources["Character Resources"]
    ResourceNav --> |"道具图标\n(Item Icons)"| ItemIcons["Item Icons"]
    ResourceNav --> |"音乐\n(Music)"| Music["Music Files"]
    ResourceNav --> |"音效\n(Sound Effects)"| SoundEffects["Sound Effects"]
    
    CharacterResources --> |"角色头像\n(Character Portraits)"| CharacterHeads["Character Heads"]
    CharacterResources --> |"角色模型\n(Character Models)"| CharacterModels["Character Models"]
    CharacterResources --> |"角色预设\n(Character Prefabs)"| CharacterPrefabs["Character Prefabs"]
    CharacterResources --> |"角色动作\n(Character Animations)"| CharacterAnimations["Character Animations"]
    CharacterResources --> |"角色动作控制器\n(Animation Controllers)"| AnimationControllers["Animation Controllers"]
```

Sources: [Assets/Editor/Jyx2MenuItems.cs:20-100]()

The `Jyx2MenuItems` class provides a set of static methods that navigate directly to specific resources. These menu items are accessible under the "项目快速导航" (Project Quick Navigation) menu in the Unity editor. Each menu item either:

1. Opens a specific scene using `SceneHelper.StartScene()`
2. Selects an asset in the project window using `NavigateToPath()`
3. Opens an external folder using `EditorUtility.RevealInFinder()`

### Scene Switcher

The Scene Switcher extends the Unity toolbar with custom buttons for quick access to commonly used scenes, particularly the main game scene.

```mermaid
classDiagram
    class ToolbarExtender {
        +List~Action~ LeftToolbarGUI
        +List~Action~ RightToolbarGUI
    }
    
    class ToolbarCallback {
        +Action OnToolbarGUI
        -OnUpdate()
        -OnGUI()
    }
    
    class SceneSwitchLeftButton {
        +OnToolbarGUI()
    }
    
    ToolbarCallback --> ToolbarExtender: Provides callbacks
    SceneSwitchLeftButton --> ToolbarExtender: Adds GUI action to LeftToolbarGUI
    
    note for SceneSwitchLeftButton "Adds 'P' button to start\nthe main game scene"
```

Sources: [Assets/Editor/SceneSwitcher.cs:1-43](), [Assets/Editor/ToolbarExtender/ToolbarExtender.cs:9-149](), [Assets/Editor/ToolbarExtender/ToolbarCallback.cs:14-80]()

The Scene Switcher leverages the `ToolbarExtender` framework to add custom buttons to the Unity toolbar. The main feature is a "P" button that immediately starts the main game scene (0_GameStart.unity).

## Build System

The Jyx2 project includes a custom build system to streamline the process of creating builds for different platforms.

### Build Process Flow

```mermaid
flowchart TD
    BuildStart["Start Build"] --> CheckScenes["Check Scenes in Build List"]
    CheckScenes -- "Valid" --> SwitchPlatform["Switch Platform if Needed"]
    CheckScenes -- "Invalid" --> BuildError["Build Error"]
    
    SwitchPlatform --> BuildAssetBundles["Build Asset Bundles"]
    BuildAssetBundles --> SetBuildParams["Set Build Parameters"]
    SetBuildParams --> GenLuaWrap["Generate Lua Wrap Code"]
    GenLuaWrap --> BuildPlayer["Build Player"]
    
    BuildPlayer --> BuildComplete["Build Complete"]
    
    subgraph "Platform Options"
        BuildForWindows["BuildForWindows()"]
        BuildForAndroid["BuildForAndroid()"]
        BuildForiOS["BuildForiOS()"]
    end
    
    BuildForWindows --> BuildStart
    BuildForAndroid --> BuildStart
    BuildForiOS --> BuildStart
```

Sources: [Assets/Editor/BuildTools/Jyx2BuildTool.cs:26-43](), [Assets/Editor/BuildTools/Jyx2BuildTool.cs:50-186]()

The build system is implemented in the `Jyx2BuildTool` class, which provides methods for building the game for different platforms (Windows, Android, iOS). The build process follows these key steps:

1. Check that all scenes in the build list exist
2. Switch to the target platform if necessary
3. Build asset bundles for the target platform
4. Set build parameters (including version number, compilation defines)
5. Generate Lua wrapper code
6. Build the final player executable

### Build Configuration

The build tool supports environment variables to configure the build process:

| Environment Variable | Purpose |
|---------------------|---------|
| CS_DEF_SYMBOL | Define compilation symbols |
| DEVLOPMENT | Enable development mode with debugging |
| IS_MONO | Use Mono scripting backend |
| BUILD_PATH | Specify output path for the build |
| DistributionSign | Enable distribution signing (for mobile) |

Sources: [Assets/Editor/BuildTools/Jyx2BuildTool.cs:252-297]()

## Lua Development Support

The project includes specialized tools for Lua development, which is a crucial part of the Jyx2 game scripting system.

### Hot Reload for Lua

The Lua Manager supports hot reloading of Lua scripts in the editor, which allows developers to modify Lua code without restarting the game.

```mermaid
flowchart TD
    LuaFile["Lua Script File"] --> HotReload{"HOTRELOAD_LUA_IN_EDITOR\nenabled?"}
    HotReload -- "Yes\n(Editor Mode)" --> FileSystemLoad["Load directly from filesystem"]
    HotReload -- "No" --> AssetBundleLoad["Load from Asset Bundle"]
    
    FileSystemLoad --> LuaExecution["Execute Lua Code"]
    AssetBundleLoad --> LuaExecution
    
    subgraph "LuaManager"
        HotReload
        FileSystemLoad
        AssetBundleLoad
        LuaExecution
    end
```

Sources: [Assets/Scripts/LuaCore/LuaManager.cs:31-32](), [Assets/Scripts/LuaCore/LuaManager.cs:214-242]()

The `LuaManager` class has a constant `HOTRELOAD_LUA_IN_EDITOR` (set to `true` by default) that enables direct loading of Lua scripts from the filesystem during editor play mode. This allows for immediate testing of script changes without rebuilding asset bundles.

## Project Structure Management

The project uses standard `.gitignore` files to manage which files are tracked by version control and which are excluded.

### Key Ignored Files

```mermaid
flowchart TD
    GitIgnore["Project .gitignore"] --> GeneratedFiles["Generated Files"]
    GitIgnore --> BuildFiles["Build Files"]
    GitIgnore --> TempFiles["Temporary Files"]
    GitIgnore --> ThirdParty["Third-party Packages"]
    
    GeneratedFiles --> XLuaGen["Assets/XLua/Gen/*"]
    GeneratedFiles --> StreamingAssets["Assets/StreamingAssets/*"]
    
    BuildFiles --> BuildFolders["build/, build_x64/, jyx2Win64Build/"]
    BuildFiles --> ModBuild["ModBuild/"]
    
    TempFiles --> UnityTempFolders["Library/, Temp/, Obj/, Logs/"]
    TempFiles --> DebugFiles["data/Debug/*, data/Cache/*"]
    TempFiles --> WpsTempFiles["~$*"]
    
    ThirdParty --> BrokenVector["Assets/BrokenVector*"]
```

Sources: [.gitignore:1-8](), [jyx2/.gitignore:1-84]()

The project uses a structured approach to version control exclusions, with separate rules for generated files, build outputs, temporary files, and third-party packages that don't need to be tracked.

## Editor Extensions

### Unity Toolbar Extensions

The project extends the Unity toolbar with custom buttons and functionality to improve workflow efficiency.

```mermaid
classDiagram
    class ToolbarExtender {
        +List~Action~ LeftToolbarGUI
        +List~Action~ RightToolbarGUI
        +OnGUI()
    }
    
    class ToolbarCallback {
        +Action OnToolbarGUI
        -OnUpdate()
        -OnGUI()
    }
    
    class CustomEditorTools {
        +SceneSwitchLeftButton
        +Jyx2MenuItems
    }
    
    ToolbarCallback -- ToolbarExtender: Provides toolbar access
    CustomEditorTools -- ToolbarExtender: Registers GUI actions
    
    note for ToolbarExtender "Framework for adding custom\nbuttons to Unity toolbar"
    note for CustomEditorTools "Project-specific toolbar extensions"
```

Sources: [Assets/Editor/ToolbarExtender/ToolbarExtender.cs:9-149](), [Assets/Editor/ToolbarExtender/ToolbarCallback.cs:14-80](), [Assets/Editor/SceneSwitcher.cs:1-43]()

The toolbar extension system consists of:

1. `ToolbarCallback` - Hooks into the Unity editor's toolbar using reflection
2. `ToolbarExtender` - Provides a framework for adding custom GUI elements to the left and right sides of the toolbar
3. Custom implementations like `SceneSwitchLeftButton` that add specific functionality to the toolbar

## Global Asset Configuration

The project includes a `GlobalAssetConfig` asset that centralizes configuration for development, including:

- Starting mod configuration
- Root Lua file references
- Default animation clips
- Default animator controllers
- Camera prefabs and settings
- Cached prefabs for development

Sources: [Assets/Resources/GlobalAssetConfig.asset:1-55]()

## Summary

The development tools in the Jyx2 project create an efficient workflow by providing:

1. Quick navigation to important resources and scenes
2. Streamlined build processes for multiple platforms
3. Lua hot-reloading for faster iteration
4. Custom editor extensions including toolbar modifications
5. Centralized asset configuration

These tools significantly improve developer productivity and maintain consistency across the project's many systems and assets.

---

