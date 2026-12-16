<!-- source: DeepWiki mcp.deepwiki.com · repo deepnight/ldtk · page 6 Advanced Features · fetched 2026-11-12 -->

# Advanced Features

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- app/assets/appIcon.png
- app/assets/splash.html
- app/assets/tpl/editAppSettings.html
- app/assets/tpl/ruleEditor.html
- app/assets/tpl/rulesWizard.html
- app/buildAssets/icon.ico
- res/atlas/icons.aseprite
- src/electron.common/Settings.hx
- src/electron.main/ElectronMain.hx
- src/electron.renderer/data/def/AutoLayerRuleDef.hx
- src/electron.renderer/form/input/BoolInput.hx
- src/electron.renderer/page/Updating.hx
- src/electron.renderer/ui/RulePatternEditor.hx
- src/electron.renderer/ui/modal/dialog/EditAppSettings.hx
- src/electron.renderer/ui/modal/dialog/RuleEditor.hx
- src/electron.renderer/ui/modal/dialog/RuleGroupRemap.hx
- src/electron.renderer/ui/modal/dialog/RulesWizard.hx
- tests/atlas/grassAndDirt.aseprite
- tests/grassAndDirt.ldtk

</details>



This page documents the advanced capabilities of LDtk that extend beyond the basic editing features. These features enable more complex workflows, automation, and customization options for experienced users. For information about basic concepts like projects, levels, and layers, see the [Core Concepts](#2) section.

## Auto-Layer Rules System

The Auto-Layer Rules system is one of LDtk's most powerful features, allowing automatic generation of tile layers based on patterns in IntGrid layers. This can dramatically speed up level creation by automating repetitive tile placement tasks like drawing walls, platforms, and decorations.

```mermaid
flowchart TD
    subgraph "Auto-Layer System Components"
        RuleDef["AutoLayerRuleDef"]
        RuleEditor["Rule Editor UI"]
        RulesWizard["Rules Wizard UI"]
        RuleGroupRemap["Rule Group Remapping"]
        RulePatternEditor["Pattern Editor"]
        
        IntGridLayer["IntGrid Layer"] --> AutoLayer["Auto Layer"]
        RuleDef --> RuleMatching["Rule Matching\nEngine"]
        RuleMatching --> TileGeneration["Tile Generation"]
        TileGeneration --> AutoLayer
        
        RuleEditor --> RuleDef
        RulesWizard --> RuleDef
        RulePatternEditor --> RuleDef
        RuleGroupRemap --> RuleDef
    end
```

Sources: [src/electron.renderer/data/def/AutoLayerRuleDef.hx](), [src/electron.renderer/ui/modal/dialog/RuleEditor.hx](), [src/electron.renderer/ui/modal/dialog/RulesWizard.hx](), [src/electron.renderer/ui/RulePatternEditor.hx]()

### Rule Definitions

Each auto-layer rule is defined by the `AutoLayerRuleDef` class and contains:

- A pattern matrix (grid of values) that defines what to match in the source layer
- Tile IDs to place when the pattern matches
- Properties like chance, symmetry (flip X/Y), and positioning offsets

```mermaid
classDiagram
    class AutoLayerRuleDef {
        +uid: Int
        +size: Int
        +pattern: Array~Int~
        +tileRectsIds: Array~Array~Int~~
        +chance: Float
        +breakOnMatch: Bool
        +flipX: Bool
        +flipY: Bool
        +tileMode: AutoLayerRuleTileMode
        +outOfBoundsValue: Null~Int~
        +matches(): Bool
        +tidy(): Bool
        +updateUsedValues()
    }
```

Rules use a matrix of values that define patterns to match:
- Positive values (e.g., `+1`): Cell must contain this specific IntGrid value
- Negative values (e.g., `-1`): Cell must NOT contain this specific IntGrid value
- Zero: Cell can contain any value ("don't care")
- Special value `AUTO_LAYER_ANYTHING`: Matches any non-zero value (or any zero value if negative)

Sources: [src/electron.renderer/data/def/AutoLayerRuleDef.hx:4-95](), [src/electron.renderer/data/def/AutoLayerRuleDef.hx:340-393]()

### Rule Editor

The Rule Editor provides a graphical interface for creating and editing auto-layer rules. It allows users to:

1. Define the pattern matrix using an intuitive grid interface
2. Select tiles to be placed when the pattern matches
3. Configure properties like symmetry, probability, and tile offset

```mermaid
flowchart TD
    subgraph "Rule Editor Interface"
        PatternGrid["Pattern Grid Editor"]
        TilePicker["Tile Selection"]
        ValuePalette["IntGrid Value Palette"]
        Properties["Rule Properties"]
        
        PatternGrid --> Rule["Rule Definition"]
        TilePicker --> Rule
        ValuePalette --> PatternGrid
        Properties --> Rule
    end
```

The rule editor displays a grid where each cell can be set to require or forbid specific IntGrid values. The center of the grid represents where the tile will be placed when the pattern matches.

Sources: [src/electron.renderer/ui/modal/dialog/RuleEditor.hx:1-371](), [app/assets/tpl/ruleEditor.html:1-61]()

### Rules Wizard

For common patterns like walls, corners, and platforms, the Rules Wizard provides a simplified interface to create multiple related rules at once.

```mermaid
flowchart LR
    subgraph "Rules Wizard Process"
        SelectSource["Select IntGrid\nSource Value"] --> SelectOutput["Select Tile\nOutput Values"]
        SelectOutput --> ConfigureFragments["Configure Tile\nFragments"]
        ConfigureFragments --> GenerateRules["Generate\nRule Group"]
    end
```

The wizard defines a set of "wall fragments" (corner pieces, straight sections, etc.) and allows users to assign tiles to each fragment. It then automatically generates the appropriate rules with matching patterns.

Sources: [src/electron.renderer/ui/modal/dialog/RulesWizard.hx:5-61](), [src/electron.renderer/ui/modal/dialog/RulesWizard.hx:755-819](), [app/assets/tpl/rulesWizard.html:1-72]()

### Rule Pattern Editor

The pattern editor is a key component that provides the grid interface for defining rule patterns:

```mermaid
classDiagram
    class RulePatternEditor {
        +jRoot: JQuery
        -rule: AutoLayerRuleDef
        -sourceDef: LayerDef
        -layerDef: LayerDef
        -previewMode: Bool
        +new(rule, sourceDef, layerDef)
        -render()
    }
```

The pattern editor assigns meaning to different mouse buttons:
- Left click: Set "require this value" in a cell
- Right click: Set "forbid this value" in a cell
- Middle click: Clear the cell (don't care)

Sources: [src/electron.renderer/ui/RulePatternEditor.hx:1-253]()

### Rule Group Remapping

The Rule Group Remapping feature allows users to create variations of existing rule groups by:
- Remapping IntGrid values (e.g., changing walls from "stone" to "wood")
- Offsetting tile IDs to use different tilesets or tile regions
- Creating a new named rule group with the remapped values

This is particularly useful for creating visual variations of the same structural elements.

Sources: [src/electron.renderer/ui/modal/dialog/RuleGroupRemap.hx:1-226]()

## Settings Management

LDtk uses a comprehensive settings system that manages both application-wide settings and project-specific preferences.

```mermaid
flowchart TD
    subgraph "Settings System"
        GlobalSettings["Global Settings"] --> AppSettings["AppSettings Structure"]
        AppSettings --> Storage["LocalStorage"]
        
        ProjectSettings["Project-Specific\nSettings"] --> UIStates["UI States"]
        UIStates --> Storage
        
        ProjectTrust["Project Trust\nSystem"] --> TrustList["Trusted Projects List"]
        TrustList --> Storage
    end
```

Sources: [src/electron.common/Settings.hx:6-42](), [src/electron.common/Settings.hx:73-120]()

### Application Settings

LDtk stores a wide range of application settings, including:

| Setting Category | Examples |
|-----------------|----------|
| UI Appearance | `zenMode`, `grid`, `appUiScale`, `editorUiScale` |
| Behavior | `openLastProject`, `startFullScreen`, `autoInstallUpdates` |
| Performance | `useBestGPU`, `nearbyTilesRenderingDist` |
| Input | `mouseWheelSpeed`, `navigationKeys` |
| Visualization | `singleLayerMode`, `singleLayerModeIntensity`, `fieldsRender` |

The Settings UI allows users to customize these options through a graphical interface.

Sources: [src/electron.renderer/ui/modal/dialog/EditAppSettings.hx:1-256](), [app/assets/tpl/editAppSettings.html:1-190]()

### UI States

LDtk remembers UI configurations across sessions using a flexible UI state system:

```mermaid
classDiagram
    class Settings {
        +setUiStateInt(id, v, ?forProject)
        +getUiStateInt(id, ?forProject, def): Int
        +setUiStateBool(id, v, ?forProject)
        +getUiStateBool(id, ?forProject): Bool
        +storeUiDir(?project, uiId, path)
        +getUiDir(?project, uiId, ?defaultIfNotSet): String
    }
```

This system allows for:
- Global UI preferences (column counts, visibility toggles)
- Project-specific UI states
- Remembering file browser locations for different operations

Sources: [src/electron.common/Settings.hx:193-313]()

### Project Trust System

LDtk includes a trust system for projects that may contain external resources or custom extensions:

```mermaid
flowchart TD
    OpenProject["Open Project"] --> CheckTrust{"Is Project\nTrusted?"}
    CheckTrust -- "Yes" --> LoadNormally["Load Project\nNormally"]
    CheckTrust -- "No" --> CheckUntrusted{"Was Trust\nDecision Made?"}
    CheckUntrusted -- "No" --> AskUser["Prompt User\nAbout Trust"]
    CheckUntrusted -- "Yes" --> LoadSafely["Load Project\nWith Restrictions"]
    AskUser --> UserChoice{"User's\nChoice"}
    UserChoice -- "Trust" --> SetTrusted["Mark Project\nAs Trusted"]
    UserChoice -- "Don't Trust" --> SetUntrusted["Mark Project\nAs Untrusted"]
    SetTrusted --> LoadNormally
    SetUntrusted --> LoadSafely
```

Methods for managing project trust:
- `setProjectTrust(projectIid, trust)`
- `isProjectTrusted(projectIid)`
- `isProjectUntrusted(projectIid)`
- `wasProjectTrustAsked(projectIid)`

Sources: [src/electron.common/Settings.hx:159-210]()

## Multi-World Projects

LDtk supports organizing levels into multiple "worlds" within a single project, enabling better management of complex level collections.

```mermaid
flowchart TD
    Project["Project"] --> Definitions["Shared Definitions\n(Layers, Entities, Tilesets)"]
    Project --> World1["World 1"]
    Project --> World2["World 2"]
    Project --> WorldN["World N..."]
    
    World1 --> Level1_1["Level 1-1"]
    World1 --> Level1_2["Level 1-2"]
    
    World2 --> Level2_1["Level 2-1"]
    World2 --> Level2_2["Level 2-2"]
```

### Auto World Mode Switch

The application settings include an `autoWorldModeSwitch` option that controls when the editor automatically switches between world view and level view:

```
enum AutoWorldModeSwitch {
    Never;           // Never automatically switch between views
    ZoomOutOnly;     // Switch to world view when zooming out far enough
    ZoomInAndOut;    // Switch between views when zooming in or out
}
```

This setting helps users navigate between the level editing interface and the world overview more efficiently.

Sources: [src/electron.common/Settings.hx:61-65](), [src/electron.renderer/ui/modal/dialog/EditAppSettings.hx:45-59]()

## Error Handling and Crash Recovery

LDtk includes robust error handling and crash recovery mechanisms to prevent data loss and help troubleshoot issues.

### Application Startup and Error Handling

The application initialization process includes error handling for critical failures:

```mermaid
flowchart TD
    Start["Application Start"] --> AppReady["App Ready Event"]
    AppReady --> WindowInit["Window Initialization"]
    WindowInit --> LoadSettings["Load Settings"]
    LoadSettings --> OpenLastProject{"Open Last\nProject?"}
    
    OpenLastProject -- "Yes" --> TryOpenLast["Try Open Last Project"]
    TryOpenLast -- "Success" --> Ready["Editor Ready"]
    TryOpenLast -- "Fail" --> HandleError["Handle Error"]
    
    OpenLastProject -- "No" --> ShowHome["Show Home Screen"]
    ShowHome --> Ready
    
    HandleError --> LogError["Log Error Details"]
    LogError --> ShowError["Show Error to User"]
    ShowError --> Recover["Attempt Recovery"]
    Recover --> ShowHome
```

### Backup System

The application includes settings for automatic backups:
- `backupOnSave` - whether to create backups when saving
- `backupLimit` - maximum number of backup files to keep
- `backupRelPath` - relative path for backup storage

### Log System

LDtk maintains detailed logs that can be used for troubleshooting:
- The log can be accessed via the Settings panel
- Log files don't contain sensitive information
- Logs can be attached when reporting bugs

Sources: [src/electron.main/ElectronMain.hx:11-145](), [src/electron.renderer/ui/modal/dialog/EditAppSettings.hx:173-183]()

## Conclusion

LDtk's advanced features provide powerful tools for automating repetitive tasks, customizing the editing experience, and managing complex projects. The Auto-Layer Rules system in particular enables sophisticated procedural generation of tile layers, dramatically speeding up level design workflows.

Sources: [src/electron.common/Settings.hx](), [src/electron.renderer/data/def/AutoLayerRuleDef.hx](), [src/electron.renderer/ui/modal/dialog/RuleEditor.hx](), [src/electron.renderer/ui/modal/dialog/RulesWizard.hx](), [src/electron.renderer/ui/RulePatternEditor.hx]()

---

