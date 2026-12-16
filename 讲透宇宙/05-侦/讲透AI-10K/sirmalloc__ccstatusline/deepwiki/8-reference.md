<!-- source: DeepWiki mcp.deepwiki.com · repo sirmalloc/ccstatusline · page 8 Reference · fetched 2026-11-19 -->

# Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/tui/components/GlobalOverridesMenu.tsx](src/tui/components/GlobalOverridesMenu.tsx)
- [src/tui/components/__tests__/GlobalOverridesMenu.test.ts](src/tui/components/__tests__/GlobalOverridesMenu.test.ts)
- [src/types/Settings.ts](src/types/Settings.ts)
- [src/types/index.ts](src/types/index.ts)
- [src/utils/__tests__/renderer-padding-side.test.ts](src/utils/__tests__/renderer-padding-side.test.ts)
- [src/widgets/__tests__/CurrentWorkingDir.test.ts](src/widgets/__tests__/CurrentWorkingDir.test.ts)
- [src/widgets/__tests__/CustomCommand.test.ts](src/widgets/__tests__/CustomCommand.test.ts)

</details>



This page provides comprehensive reference documentation for ccstatusline's types, APIs, configuration schemas, and core interfaces. It serves as the definitive guide for developers working with the codebase and users configuring advanced features.

For step-by-step configuration instructions, see [Configuration Reference](#8.1). For visual examples and usage scenarios, see [Screenshots and Examples](#8.2).

## Core Type System

The ccstatusline type system is built around several key interfaces that define how widgets, settings, and rendering work together.

### Widget Interface Hierarchy

```mermaid
classDiagram
    class Widget {
        +getDefaultColor() string
        +getDescription() string  
        +getDisplayName() string
        +getCategory() string
        +getEditorDisplay(WidgetItem) WidgetEditorDisplay
        +render(WidgetItem, RenderContext, Settings) string
        +getCustomKeybinds() CustomKeybind[]
        +supportsRawValue() boolean
        +supportsColors(WidgetItem) boolean
        +handleEditorAction(string, WidgetItem) WidgetItem
    }
    
    class WidgetItem {
        +id string
        +type string
        +color string
        +backgroundColor string
        +bold boolean
        +character string
        +rawValue boolean
        +customText string
        +commandPath string
        +maxWidth number
        +preserveColors boolean
        +timeout number
        +merge boolean|"no-padding"
        +metadata Record~string,string~
    }
    
    class WidgetEditorDisplay {
        +displayText string
        +modifierText string
    }
    
    class CustomKeybind {
        +key string
        +label string
        +action string
    }
    
    Widget --> WidgetEditorDisplay : "returns"
    Widget --> CustomKeybind : "defines"
    WidgetItem --> Widget : "processed by"
```

Sources: [src/types/Widget.ts:25-57](), [src/types/index.ts:1-8]()

### Settings Schema Architecture

The configuration is managed using Zod schemas, facilitating validation and versioned migrations. The current version is `4` [src/types/Settings.ts:10-10]().

```mermaid
graph TB
    subgraph "Settings_Schema_Hierarchy"
        SettingsSchema["SettingsSchema"]
        SettingsSchema_v1["SettingsSchema_v1"]
        CURRENT_VERSION["CURRENT_VERSION = 4"]
        DEFAULT_SETTINGS["DEFAULT_SETTINGS"]
    end
    
    subgraph "Component_Schemas"
        WidgetItemSchema["WidgetItemSchema"]
        ColorLevelSchema["ColorLevelSchema"]  
        FlexModeSchema["FlexModeSchema"]
        PowerlineConfigSchema["PowerlineConfigSchema"]
        InstallationMetadataSchema["InstallationMetadataSchema"]
        GlobalNumberFormatSchema["GlobalNumberFormatSchema"]
    end
    
    SettingsSchema --> WidgetItemSchema
    SettingsSchema --> ColorLevelSchema
    SettingsSchema --> FlexModeSchema  
    SettingsSchema --> PowerlineConfigSchema
    SettingsSchema --> InstallationMetadataSchema
    SettingsSchema --> GlobalNumberFormatSchema
    CURRENT_VERSION --> SettingsSchema
    SettingsSchema --> DEFAULT_SETTINGS
```

Sources: [src/types/Settings.ts:9-95](), [src/types/PowerlineConfig.ts:4-13]()

## Render Context and Padding Data Flow

The rendering system uses a `RenderContext` object to provide widgets with data, and respects global padding settings that determine how widgets are spaced within the status line.

```mermaid
graph LR
    subgraph "External_Data_Sources"
        StatusJSON["StatusJSON"]
        GitRepo["Git Repository"]
        Transcript["Session JSONL"]
        TermWidth["Terminal Width"]
    end
    
    subgraph "Settings_Overrides"
        PaddingSide["defaultPaddingSide"]
        GlobalBold["globalBold"]
        Minimalist["minimalistMode"]
    end
    
    subgraph "RenderContext"
        data["data: StatusJSON"]
        terminalWidth["terminalWidth: number"]
        isPreview["isPreview: boolean"]
    end
    
    StatusJSON --> data
    TermWidth --> terminalWidth
    
    data --> Widget["Widget.render()"]
    terminalWidth --> Widget
    
    Widget --> Renderer["renderStatusLine()"]
    PaddingSide --> Renderer
    GlobalBold --> Renderer
    Minimalist --> Renderer
```

Sources: [src/types/RenderContext.ts:24-47](), [src/types/Settings.ts:72-79](), [src/utils/renderer.ts:16-61]()

## Global Overrides and Formatting

The TUI provides a `GlobalOverridesMenu` for managing system-wide settings that affect all widgets simultaneously, such as number formatting and minimalist mode.

| Setting | Impact | Code Reference |
|---------|--------|----------------|
| `defaultPaddingSide` | Controls if padding applies to `both`, `left`, or `right` | [src/types/Settings.ts:13-14]() |
| `numberFormat` | Global overrides for `token`, `speed`, `percent`, `memory`, and `cost` | [src/tui/components/GlobalOverridesMenu.tsx:35-56]() |
| `minimalistMode` | Toggles a simplified visual representation | [src/tui/components/GlobalOverridesMenu.tsx:72-72]() |
| `merge: "no-padding"` | Suppresses padding/separators between specific widgets | [src/utils/__tests__/renderer-padding-side.test.ts:111-154]() |

Sources: [src/tui/components/GlobalOverridesMenu.tsx:8-56](), [src/utils/__tests__/renderer-padding-side.test.ts:63-109]()

## Specialized Widget Behaviors

### Path Abbreviation
The `CurrentWorkingDirWidget` supports advanced path manipulation, including home directory abbreviation (`~`) and segment limiting (e.g., `~/.../Projects/app`). It preserves platform-specific separators during abbreviation [src/widgets/__tests__/CurrentWorkingDir.test.ts:72-168]().

### Custom Command Execution
The `CustomCommandWidget` allows external scripts to generate status line content. It pipes a JSON payload to the command's `stdin` containing the current `StatusJSON` and `terminal_width` [src/widgets/__tests__/CustomCommand.test.ts:56-74]().

## Core Settings Structure

The configuration supports up to 3 lines of widgets and detailed Powerline configuration, including theme persistence across lines.

```typescript
export const SettingsSchema = z.object({
    version: z.number().default(4),
    lines: z.array(z.array(WidgetItemSchema)).min(1),
    flexMode: FlexModeSchema.default('full-minus-40'),
    defaultPaddingSide: DefaultPaddingSideSchema.default('both'),
    gitCacheTtlSeconds: z.number().min(0).max(60).default(5),
    minimalistMode: z.boolean().default(false),
    powerline: PowerlineConfigSchema.default({
        enabled: false,
        separators: ['\uE0B0'],
        separatorInvertBackground: [false],
        autoAlign: false,
        continueThemeAcrossLines: false
    })
});
```

Sources: [src/types/Settings.ts:50-95](), [src/types/PowerlineConfig.ts:4-13]()

---

