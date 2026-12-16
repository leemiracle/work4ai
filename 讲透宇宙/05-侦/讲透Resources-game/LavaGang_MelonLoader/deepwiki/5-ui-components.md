<!-- source: DeepWiki mcp.deepwiki.com · repo LavaGang/MelonLoader · page 5 UI Components · fetched 2026-11-16 -->

# UI Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Dependencies/MelonStartScreen/Core.cs](Dependencies/MelonStartScreen/Core.cs)
- [Dependencies/MelonStartScreen/ScreenRenderer.cs](Dependencies/MelonStartScreen/ScreenRenderer.cs)
- [Dependencies/MelonStartScreen/UI/Objects/UI_AnimatedImage.cs](Dependencies/MelonStartScreen/UI/Objects/UI_AnimatedImage.cs)
- [Dependencies/MelonStartScreen/UI/Objects/UI_Background.cs](Dependencies/MelonStartScreen/UI/Objects/UI_Background.cs)
- [Dependencies/MelonStartScreen/UI/Objects/UI_Image.cs](Dependencies/MelonStartScreen/UI/Objects/UI_Image.cs)
- [Dependencies/MelonStartScreen/UI/Objects/UI_Object.cs](Dependencies/MelonStartScreen/UI/Objects/UI_Object.cs)
- [Dependencies/MelonStartScreen/UI/Objects/UI_ProgressBar.cs](Dependencies/MelonStartScreen/UI/Objects/UI_ProgressBar.cs)
- [Dependencies/MelonStartScreen/UI/Objects/UI_Text.cs](Dependencies/MelonStartScreen/UI/Objects/UI_Text.cs)
- [Dependencies/MelonStartScreen/UI/UI_Utils.cs](Dependencies/MelonStartScreen/UI/UI_Utils.cs)
- [Dependencies/MelonStartScreen/UnhollowerMini/InternalObjectBase.cs](Dependencies/MelonStartScreen/UnhollowerMini/InternalObjectBase.cs)
- [MelonLoader/Attributes/VerifyLoaderVersionAttribute.cs](MelonLoader/Attributes/VerifyLoaderVersionAttribute.cs)
- [MelonLoader/InternalUtils/MelonStartScreen.cs](MelonLoader/InternalUtils/MelonStartScreen.cs)
- [MelonLoader/NativeUtils/NativeHooks.cs](MelonLoader/NativeUtils/NativeHooks.cs)
- [MelonLoader/Semver/SemVersion.cs](MelonLoader/Semver/SemVersion.cs)
- [MelonLoader/Utils/AssemblyVerifier.cs](MelonLoader/Utils/AssemblyVerifier.cs)
- [MelonLoader/Utils/SteamManifestReader.cs](MelonLoader/Utils/SteamManifestReader.cs)

</details>



MelonLoader includes a customizable start screen system that provides visual feedback during the mod loading process. This page documents the UI components of MelonLoader, focusing primarily on the MelonStartScreen - a visual loading interface displayed when a game with MelonLoader starts up.

## Start Screen Overview

The MelonStartScreen is an optional module that shows loading progress when launching a game with MelonLoader. It provides visual feedback about the mod loading process and can be customized with themes.

```mermaid
flowchart TD
    A["Game Launch"] --> B["MelonLoader Bootstrap"]
    B --> C{"Start Screen Enabled?"}
    C -->|"Yes"| D["MelonStartScreen Init"]
    C -->|"No"| F["Direct Game Start"]
    D --> E["Load UI Theme"]
    E --> G["Render Loading Screen"]
    G --> H["Process MelonLoader Events"]
    H --> I["Update Progress Display"]
    I --> J{"Loading Complete?"}
    J -->|"No"| G
    J -->|"Yes"| K["Transition to Game"]
    F --> K
```

Sources:
- [MelonLoader/InternalUtils/MelonStartScreen.cs]()
- [Dependencies/MelonStartScreen/Core.cs:41-93]()

## Architecture

The start screen system consists of multiple components working together to provide a smooth visual experience during loading:

```mermaid
classDiagram
    class MelonStartScreen {
        +LoadAndRun(functionToWaitForAsync)
    }
    
    class Core {
        +OnInitialize()
        -LoadAndRun(functionToWaitForAsync)
        -SubscribeToCoreCallbacks()
        -RegisterMessageCallbacks()
        -MainLoop()
    }
    
    class ScreenRenderer {
        +Init()
        +Render()
        +UpdateMainProgress(text, progress)
        +UpdateProgressFromLog(msg)
        +UpdateProgressFromMod(melon)
        +UpdateProgressState(step)
    }
    
    class UI_Style {
        +Init()
        +Render()
    }
    
    class UI_Theme {
        +Load()
    }
    
    class UI_Object {
        +Render()
        +Dispose()
    }
    
    MelonStartScreen --> Core
    Core --> ScreenRenderer
    ScreenRenderer --> UI_Style
    UI_Style --> UI_Theme
    UI_Theme --> UI_Object
```

Sources:
- [MelonLoader/InternalUtils/MelonStartScreen.cs]()
- [Dependencies/MelonStartScreen/Core.cs]()
- [Dependencies/MelonStartScreen/ScreenRenderer.cs]()

### Core Components

The MelonStartScreen is implemented as a module that:

1. Hooks into the Unity window creation process
2. Creates a rendering pipeline for UI elements
3. Monitors MelonLoader progress events
4. Updates the UI accordingly
5. Transitions to the game when loading is complete

The main entry point is the `LoadAndRun` method which initializes the start screen system and then runs the provided function (the actual MelonLoader initialization) asynchronously while displaying progress.

Sources:
- [Dependencies/MelonStartScreen/Core.cs:41-93]()
- [Dependencies/MelonStartScreen/ScreenRenderer.cs:10-53]()

### Native Hooks

The start screen relies on native hooks to intercept window creation and rendering events:

```mermaid
flowchart TD
    A["MelonStartScreen Core"] -->|"Uses"| B["NativeHook~User32SetTimerDelegate~"]
    B -->|"Hooks"| C["USER32.dll::SetTimer"]
    A --> D["ApplyUser32SetTimerPatch()"]
    D --> E["PEUtils.GetExportedFunctionPointer"]
    E --> F["Create Hook"]
    F --> G["User32SetTimerDetour"]
    A --> H["MainLoop()"]
    H --> I["ProcessMessages()"]
    I --> J["Render Screen"]
```

The system uses a hook on the Windows `USER32.dll::SetTimer` function to intercept Unity's window updates and inject its own rendering.

Sources:
- [Dependencies/MelonStartScreen/Core.cs:109-158]()
- [MelonLoader/NativeUtils/NativeHooks.cs]()

## UI Elements

The start screen UI is built from a hierarchy of UI objects that work together to create the interface:

```mermaid
classDiagram
    class UI_Object {
        +Render()
        +Dispose()
    }
    
    class UI_Background {
        -UI_Theme.cBackground config
        -UI_Image image
        -Texture2D solidTexture
        +Render()
        +Dispose()
    }
    
    class UI_Image {
        -UI_Theme.ImageSettings config
        -Texture2D MainTexture
        -float AspectRatio
        +Render()
        +Dispose()
    }
    
    class UI_AnimatedImage {
        -Texture2D[] textures
        -float frameDelayMS
        +Render()
        +Dispose()
    }
    
    class UI_Text {
        -UI_Theme.TextSettings config
        -Mesh mesh
        -string text
        -Font font
        +Render()
        +Dispose()
    }
    
    class UI_ProgressBar {
        -UI_Theme.cProgressBar config
        -float progress
        -UI_Text text
        -Texture2D innerTexture
        -Texture2D outerTexture
        +Render()
        +Dispose()
    }
    
    UI_Object <|-- UI_Background
    UI_Object <|-- UI_Image
    UI_Image <|-- UI_AnimatedImage
    UI_Object <|-- UI_Text
    UI_Object <|-- UI_ProgressBar
```

Sources:
- [Dependencies/MelonStartScreen/UI/Objects/UI_Object.cs]()
- [Dependencies/MelonStartScreen/UI/Objects/UI_Background.cs]()
- [Dependencies/MelonStartScreen/UI/Objects/UI_Image.cs]()
- [Dependencies/MelonStartScreen/UI/Objects/UI_AnimatedImage.cs]()
- [Dependencies/MelonStartScreen/UI/Objects/UI_Text.cs]()
- [Dependencies/MelonStartScreen/UI/Objects/UI_ProgressBar.cs]()

### Background

The background component provides a base layer for the UI. It can display either a solid color or an image (which can be stretched to fill the screen).

```
Background
└── Solid Color
└── Optional Image
```

Sources:
- [Dependencies/MelonStartScreen/UI/Objects/UI_Background.cs:7-47]()

### Images and Animations

The UI system supports both static and animated images:

1. `UI_Image` - Displays a static image with configurable positioning and scaling
2. `UI_AnimatedImage` - Extends `UI_Image` to support animated GIFs with frame timing

Images support various formats (.png, .jpg, .gif) and can maintain their aspect ratio if configured to do so.

Sources:
- [Dependencies/MelonStartScreen/UI/Objects/UI_Image.cs]()
- [Dependencies/MelonStartScreen/UI/Objects/UI_AnimatedImage.cs]()

### Text

Text rendering is provided by the `UI_Text` component which supports:

- Different fonts and sizes
- Rich text formatting
- Alignment and positioning
- Special placeholders for displaying MelonLoader information

The text component uses Unity's TextMeshGenerator to create meshes for rendering.

Sources:
- [Dependencies/MelonStartScreen/UI/Objects/UI_Text.cs]()

### Progress Bar

The progress bar component (`UI_ProgressBar`) visualizes the loading progress:

```
ProgressBar
├── Outer border (configurable color)
├── Inner fill (configurable color)
└── Optional text overlay
```

The progress bar is updated by the start screen core as MelonLoader loads mods and initializes.

Sources:
- [Dependencies/MelonStartScreen/UI/Objects/UI_ProgressBar.cs]()

## Theming System

The start screen supports customization through themes stored in the `UserData/MelonStartScreen/Themes` directory:

```mermaid
flowchart TD
    A["UI_Theme.Load()"] --> B["Find Theme Directory"]
    B --> C{"Random Theme Selected?"}
    C -->|"Yes"| D["Select Random Theme Folder"]
    C -->|"No"| E["Use Configured Theme Folder"]
    D --> F["Load Theme Configuration"]
    E --> F
    F --> G["Initialize UI_Style"]
    G --> H["Create UI Objects"]
```

Themes can customize:
- Background color or image
- Logo image (supports animation)
- Text styles and colors
- Progress bar appearance

Sources:
- [Dependencies/MelonStartScreen/UI/UI_Utils.cs:7-160]()

## Progress Tracking

The start screen monitors MelonLoader's initialization process and updates the UI accordingly:

| Phase | Description | Progress Display |
|-------|-------------|-----------------|
| Initialization | Basic MelonLoader setup | Initial progress |
| Assembly Loading | Loading core libraries | Incremental updates |
| Plugin Loading | Loading and initializing plugins | Progress per plugin |
| Mod Loading | Loading and initializing mods | Progress per mod |
| Application Start | Game initialization | Final progress |

The system uses event callbacks to monitor progress:

```mermaid
sequenceDiagram
    participant ML as "MelonLoader Core"
    participant MSS as "MelonStartScreen.Core"
    participant SR as "ScreenRenderer"
    participant UI as "UI Elements"
    
    ML->>MSS: SubscribeToCoreCallbacks()
    ML->>MSS: OnMelonInitializing(melon)
    MSS->>SR: UpdateProgressState(ModLoadStep)
    MSS->>SR: UpdateProgressFromMod(melon)
    SR->>UI: Update Progress Bar
    ML->>MSS: OnMelonsResolving(assembly)
    MSS->>SR: UpdateProgressState(ModLoadStep)
    MSS->>SR: UpdateProgressFromModAssembly(assembly)
    SR->>UI: Update Progress Bar
    ML->>MSS: OnApplicationStart()
    MSS->>SR: UpdateProgressState(ModLoadStep)
    SR->>UI: Update Progress Bar
    ML->>MSS: Finish()
    MSS->>SR: UpdateMainProgress("Starting game...", 1.0)
    SR->>UI: Final Render
```

Sources:
- [Dependencies/MelonStartScreen/Core.cs:248-286]()
- [Dependencies/MelonStartScreen/ScreenRenderer.cs:76-123]()

## Command Line Configuration

The start screen can be disabled through command line options:

```
--no-mss
```

This is useful for headless environments or for troubleshooting when the start screen might be causing issues.

Sources:
- [MelonLoader/InternalUtils/MelonStartScreen.cs:13-14]()

## Integration with MelonLoader Events

The start screen tightly integrates with MelonLoader's event system to provide visual feedback during the loading process:

```mermaid
flowchart TD
    A["MelonEvents.OnApplicationLateStart"] -->|"Subscribe"| B["Core.Finish()"]
    C["MelonEvents.OnApplicationStart"] -->|"Subscribe"| D["Core.OnApplicationStart()"]
    E["MelonBase.OnMelonInitializing"] -->|"Subscribe"| F["Core.OnMelonInitializing()"]
    G["MelonAssembly.OnAssemblyResolving"] -->|"Subscribe"| H["Core.OnMelonsResolving()"]
    
    B --> I["Final Render & Cleanup"]
    D --> J["Update Progress (Application Start)"]
    F --> K["Update Progress (Mod Init)"]
    H --> L["Update Progress (Assembly Load)"]
```

Sources:
- [Dependencies/MelonStartScreen/Core.cs:95-101]()
- [Dependencies/MelonStartScreen/Core.cs:248-286]()

## Version Compatibility

The start screen has specific Unity version compatibility:

- Minimum supported version: Unity 2018.1.0
- Maximum supported version: Unity 2020.3.21

The system uses version detection to determine if the start screen should be enabled, and selects appropriate rendering methods based on the detected Unity version.

Sources:
- [MelonLoader/InternalUtils/MelonStartScreen.cs:11-14]()
- [Dependencies/MelonStartScreen/Core.cs:43-45]()
- [Dependencies/MelonStartScreen/Core.cs:61-69]()

## Technical Implementation Notes

### Rendering Pipeline

The start screen renders directly to Unity's graphics device, intercepting the normal Unity rendering process during initialization:

1. `m_SetupPixelCorrectCoordinates` configures the coordinate system
2. `UI_Style.Render()` draws all UI elements
3. `GfxDevice.PresentFrame()` submits the frame to the graphics device

Sources:
- [Dependencies/MelonStartScreen/ScreenRenderer.cs:54-74]()

### Window Message Handling

The system intercepts window messages to handle:
- Window painting
- Mouse interactions
- Window resizing

This allows the start screen to remain responsive even while MelonLoader is busy loading mods.

Sources:
- [Dependencies/MelonStartScreen/Core.cs:188-245]()

## Conclusion

The MelonLoader start screen provides a polished loading experience with progress visualization and theming support. It integrates tightly with MelonLoader's core systems to provide real-time feedback during the mod loading process.

---

