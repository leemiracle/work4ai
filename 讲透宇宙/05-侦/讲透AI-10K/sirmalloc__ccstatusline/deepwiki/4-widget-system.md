<!-- source: DeepWiki mcp.deepwiki.com · repo sirmalloc/ccstatusline · page 4 Widget System · fetched 2026-11-19 -->

# Widget System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/tui/components/ItemsEditor.tsx](src/tui/components/ItemsEditor.tsx)
- [src/tui/components/items-editor/__tests__/input-handlers.test.ts](src/tui/components/items-editor/__tests__/input-handlers.test.ts)
- [src/tui/components/items-editor/input-handlers.ts](src/tui/components/items-editor/input-handlers.ts)
- [src/types/Widget.ts](src/types/Widget.ts)
- [src/utils/__tests__/renderer-exclude-auto-align.test.ts](src/utils/__tests__/renderer-exclude-auto-align.test.ts)
- [src/utils/__tests__/widgets.test.ts](src/utils/__tests__/widgets.test.ts)
- [src/utils/widget-manifest.ts](src/utils/widget-manifest.ts)
- [src/utils/widgets.ts](src/utils/widgets.ts)
- [src/widgets/CustomCommand.tsx](src/widgets/CustomCommand.tsx)
- [src/widgets/index.ts](src/widgets/index.ts)

</details>



The widget system provides a pluggable architecture for status line components in ccstatusline. Widgets are modular components that render specific pieces of information like model details, git status, token counts, or custom command output. Each widget implements a common interface for consistent rendering, configuration, and user interaction.

For information about specific built-in widgets, see [Built-in Widgets](#4.2). For custom widget development patterns, see [Custom and Advanced Widgets](#4.3). For the TUI interface that manages widgets, see [Configuration Screens](#5.2).

## Widget Architecture

The widget system is built around a central registry that manages widget implementations through a common interface. The `Widget` interface defines the contract that all widgets must implement, while the widget registry provides discovery and instantiation.

### Core Widget Interface

```mermaid
classDiagram
    class "Widget" as Widget {
        +getDefaultColor() string
        +getDescription() string  
        +getDisplayName() string
        +getCategory() string
        +getEditorDisplay(item: WidgetItem) WidgetEditorDisplay
        +render(item: WidgetItem, context: RenderContext, settings: Settings) string|null
        +getCustomKeybinds(item?: WidgetItem) CustomKeybind[]
        +getHideableStates() HideableState[]
        +renderEditor(props: WidgetEditorProps) ReactElement
        +supportsRawValue() boolean
        +supportsColors(item: WidgetItem) boolean
        +supportsNumberFormat() boolean
        +handleEditorAction(action: string, item: WidgetItem) WidgetItem|null
        +getNumericValue(context: RenderContext, item: WidgetItem) number|null
        +preservesRenderedColors(item: WidgetItem) boolean
    }
    
    class "WidgetItem" as WidgetItem {
        +id string
        +type string
        +color string
        +backgroundColor string
        +bold boolean
        +dim boolean|"parens"
        +numberFormat NumberFormat
        +character string
        +rawValue boolean
        +customText string
        +commandPath string
        +maxWidth number
        +preserveColors boolean
        +timeout number
        +merge boolean|"no-padding"
        +excludeFromAutoAlign boolean
        +metadata Record~string,string~
    }
    
    class "RenderContext" as RenderContext {
        +data StatusJSON
        +isPreview boolean
        +terminalWidth number
        +lineIndex number
    }
    
    class "CustomKeybind" as CustomKeybind {
        +key string
        +label string
        +action string
    }
    
    Widget --> WidgetItem : "renders"
    Widget --> RenderContext : "uses"
    Widget --> CustomKeybind : "defines"
```

Sources: [src/types/Widget.ts:47-72](), [src/types/Widget.ts:8-27]()

### Widget Registry System

The widget registry centralizes widget management and provides type-safe access to widget implementations. It maps widget type strings to concrete widget instances using a manifest-driven approach. The `WIDGET_MANIFEST` contains entries for over 80 functional widgets, from `model` [src/utils/widget-manifest.ts:20-20]() to `cache-timer` [src/utils/widget-manifest.ts:107-107]().

```mermaid
graph TB
    subgraph "Registry-Layer" [Registry Layer]
        WIDGET_MANIFEST["WIDGET_MANIFEST (Array)"]
        widgetRegistry["widgetRegistry (Map&lt;WidgetItemType, Widget&gt;)"]
        getWidget["getWidget(type: WidgetItemType)"]
        getAllWidgetTypes["getAllWidgetTypes(settings: Settings)"]
        resolveLegacyWidgetType["resolveLegacyWidgetType(type)"]
    end
    
    subgraph "Widget-Implementations" [Widget Implementations]
        ModelWidget["ModelWidget"]
        GitBranchWidget["GitBranchWidget"] 
        TokensInputWidget["TokensInputWidget"]
        ContextBarWidget["ContextBarWidget"]
        CustomCommandWidget["CustomCommandWidget"]
        VimModeWidget["VimModeWidget"]
        CurrentWorkingDirWidget["CurrentWorkingDirWidget"]
    end
    
    subgraph "Special-Layout-Types" [Special Layout Types]
        LAYOUT_WIDGET_MANIFEST["LAYOUT_WIDGET_MANIFEST"]
        Separator["'separator'"]
        FlexSeparator["'flex-separator'"]
    end
    
    WIDGET_MANIFEST -- "defines create()" --> widgetRegistry
    widgetRegistry -- "instantiates" --> ModelWidget
    widgetRegistry -- "instantiates" --> GitBranchWidget
    widgetRegistry -- "instantiates" --> CustomCommandWidget
    
    getWidget -- "look up" --> widgetRegistry
    getWidget -- "uses" --> resolveLegacyWidgetType
    getAllWidgetTypes -- "merges" --> WIDGET_MANIFEST
    getAllWidgetTypes -- "conditional" --> LAYOUT_WIDGET_MANIFEST
```

Sources: [src/utils/widget-manifest.ts:19-107](), [src/utils/widgets.ts:20-40](), [src/utils/widgets.ts:52-62]()

## Widget Lifecycle and Rendering

Widgets follow a predictable lifecycle from registration through rendering. The rendering process involves widget lookup, context preparation, and output generation.

### Widget Rendering Flow

The `getWidget` function resolves the requested type, including handling legacy aliases like `git-pr` (which maps to `git-review`) [src/utils/widgets.ts:25-29](), and returns the singleton instance from the registry [src/utils/widgets.ts:38-40]().

```mermaid
sequenceDiagram
    participant Renderer as "Renderer / ItemsEditor"
    participant Registry as "widgetRegistry"
    participant Widget as "Widget Implementation"
    participant Context as "RenderContext"
    
    Renderer->>Registry: getWidget(type)
    Registry->>Renderer: Widget instance
    
    Renderer->>Widget: render(item, context, settings)
    
    alt isPreview is true
        Widget->>Context: check isPreview
        Widget->>Renderer: simplified preview text (e.g., "[cmd: my-script.sh]")
    else Normal Mode
        Widget->>Context: access context.data (e.g., tokens, git)
        Widget->>Widget: process logic (e.g., execSync for CustomCommand)
        Widget->>Renderer: formatted output string
    end
    
    alt Error Handling
        Widget->>Renderer: "[Error]" or "[Timeout]" (for commands)
    end
```

Sources: [src/types/Widget.ts:53-53](), [src/widgets/CustomCommand.tsx:58-112](), [src/utils/widgets.ts:38-40]()

## Widget Capabilities and Features

Widgets support various advanced features including custom editors, keyboard shortcuts, color management, and configuration options.

### Widget Feature Matrix

| Feature | Interface Method | Purpose |
|---------|------------------|---------|
| Basic Rendering | `render()` | Core output generation [src/types/Widget.ts:53-53]() |
| Display Names | `getDisplayName()`, `getDescription()` | User-facing identification in catalog [src/types/Widget.ts:49-51]() |
| Editor Display | `getEditorDisplay()` | TUI list formatting showing active modifiers [src/types/Widget.ts:52-52]() |
| Custom Editors | `renderEditor()` | Interactive React/Ink configuration UI [src/types/Widget.ts:56-56]() |
| Keyboard Shortcuts | `getCustomKeybinds()` | Contextual actions (e.g., `(p)reserve colors` for commands) [src/widgets/CustomCommand.tsx:114-121]() |
| Color Support | `supportsColors()` | Dynamic color availability (e.g., disabled if preserveColors is on) [src/widgets/CustomCommand.tsx:132-135]() |
| Raw Value Mode | `supportsRawValue()` | Toggle between "Label: Value" and just "Value" [src/types/Widget.ts:57-57]() |
| Number Formatting | `supportsNumberFormat()` | Enables precision/formatting overrides for numeric data [src/types/Widget.ts:62-62]() |
| Color Preservation | `preservesRenderedColors()` | Prevents theme overrides when widget provides its own ANSI [src/utils/widgets.ts:48-50]() |

Sources: [src/types/Widget.ts:47-72](), [src/widgets/CustomCommand.tsx:21-136]()

### Custom Editor System

Widgets can provide interactive editors for complex configuration. The `CustomCommandWidget` demonstrates this by providing a specialized UI to edit the command path, width, and timeout [src/widgets/CustomCommand.tsx:140-171]().

```mermaid
stateDiagram-v2
    [*] --> ViewMode : Select Widget in ItemsEditor
    ViewMode --> ActionTriggered : Press Key (e.g., 'e' for edit)
    
    state ActionTriggered {
        [*] --> EditCommand : "edit-command" ('e')
        [*] --> EditWidth : "edit-width" ('w')
        [*] --> EditTimeout : "edit-timeout" ('t')
        [*] --> TogglePreserve : "toggle-preserve" ('p')
    }
    
    EditCommand --> ViewMode : Enter (save) / Esc (cancel)
    EditWidth --> ViewMode : Enter (save) / Esc (cancel)
    EditTimeout --> ViewMode : Enter (save) / Esc (cancel)
    TogglePreserve --> ViewMode : Immediate Update via handleEditorAction
```

Sources: [src/widgets/CustomCommand.tsx:114-121](), [src/widgets/CustomCommand.tsx:140-153]()

## Widget Item Configuration

Widget items are configured through the `WidgetItem` schema, which provides a flexible structure supporting various widget types and their specific configuration options.

### Configuration Schema

The `WidgetItemSchema` supports core visual properties and a flexible `metadata` record for widget-specific toggles. It also includes specific fields for advanced widgets like `commandPath` and `preserveColors` [src/types/Widget.ts:8-27]().

```mermaid
graph TB
    subgraph "Core-Schema" [WidgetItemSchema]
        Id["id: string"]
        Type["type: string"]
        Color["color?: string"]
        BGColor["backgroundColor?: string"]
        Bold["bold?: boolean"]
        Dim["dim?: boolean | 'parens'"]
        NumberFormat["numberFormat?: NumberFormat"]
        RawValue["rawValue?: boolean"]
        Merge["merge?: boolean | 'no-padding'"]
        AutoAlign["excludeFromAutoAlign?: boolean"]
        Metadata["metadata?: Record&lt;string, string&gt;"]
    end
    
    subgraph "Widget-Specific-Fields" [Widget-Specific Fields]
        CustomText["customText?: string"]
        CommandPath["commandPath?: string"]
        MaxWidth["maxWidth?: number"]
        PreserveColors["preserveColors?: boolean"]
        Timeout["timeout?: number"]
    end
    
    Id --- Type
    Type --- Metadata
    Metadata --- CustomText
    Metadata --- CommandPath
```

Sources: [src/types/Widget.ts:8-27](), [src/widgets/CustomCommand.tsx:27-48]()

### Alignment and Layout

Widgets can influence the overall layout of the status line through properties like `merge` (which joins a widget to its predecessor without separators) [src/tui/components/ItemsEditor.tsx:55-61]() and `excludeFromAutoAlign` (which prevents a widget from expanding a shared column width) [src/utils/__tests__/renderer-exclude-auto-align.test.ts:42-53]().

Sources: [src/tui/components/ItemsEditor.tsx:55-61](), [src/utils/__tests__/renderer-exclude-auto-align.test.ts:42-53]()

---

