<!-- source: DeepWiki mcp.deepwiki.com · repo piersdeseilligny/betterfountain · page 9 Configuration System · fetched 2026-11-12 -->

# Configuration System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- package.json
- src/configloader.ts
- src/noisetexture.png

</details>



## Purpose and Scope

The Configuration System manages all user-configurable settings for BetterFountain, including general behavior, PDF export options, and UI state persistence. This page documents how configuration is loaded from multiple sources, structured into typed objects, and consumed by various extension components.

For information about the actual configuration values and their effects on specific features, see [Configuration Reference](#9.3). For details on how configuration loading integrates with extension initialization, see [Extension Activation and Lifecycle](#2.1).

---

## Configuration Architecture Overview

The configuration system aggregates settings from three distinct sources and produces typed configuration objects consumed by all major extension components.

**Configuration Architecture Diagram**

```mermaid
graph TB
    subgraph Sources["Configuration Sources"]
        WS["vscode.workspace.getConfiguration()<br/>fountain.general<br/>fountain.pdf"]
        GS["context.globalState<br/>UI Persistence Keys"]
        TP["Title Page Metadata<br/>Font:, watermark:, etc."]
    end
    
    subgraph Loader["configloader.ts"]
        GFC["getFountainConfig()"]
        IUP["initFountainUIPersistence()"]
        CUP["changeFountainUIPersistence()"]
    end
    
    subgraph Objects["Configuration Objects"]
        FC["FountainConfig<br/>39 properties"]
        EC["ExportConfig<br/>Export-specific"]
        UP["uiPersistence<br/>4 properties"]
    end
    
    subgraph Consumers["Configuration Consumers"]
        Parser["afterwriting-parser.ts<br/>print filters"]
        PDF["pdfmaker.ts<br/>26 PDF settings"]
        Preview["Live Preview<br/>theme, texture, sync"]
        Stats["statistics.ts<br/>refresh triggers"]
        Outline["Outline Provider<br/>visibility flags"]
        Editor["Editor Behavior<br/>parenthetical helper"]
    end
    
    WS --> GFC
    GS --> IUP
    TP --> GFC
    
    GFC --> FC
    GFC --> EC
    IUP --> UP
    CUP --> GS
    CUP --> UP
    
    FC --> Parser
    FC --> PDF
    FC --> Preview
    FC --> Stats
    FC --> Editor
    UP --> Outline
```

**Sources:** [src/configloader.ts:1-127](), [package.json:114-320]()

---

## Configuration Sources

### Workspace Configuration

VS Code workspace settings provide the primary configuration source through two namespaces: `fountain.general` and `fountain.pdf`. Settings are defined in `package.json` and accessed via the VS Code API.

| Namespace | Properties | Purpose |
|-----------|-----------|---------|
| `fountain.general` | 7 settings | General extension behavior, preview options, editor helpers |
| `fountain.pdf` | 26 settings | PDF export formatting, page layout, content filters |

The `getFountainConfig()` function queries both namespaces and constructs a `FountainConfig` object:

[src/configloader.ts:83-126]()

```typescript
export var getFountainConfig = function(docuri:vscode.Uri):FountainConfig{
    var pdfConfig = vscode.workspace.getConfiguration("fountain.pdf", docuri);
    var generalConfig = vscode.workspace.getConfiguration("fountain.general", docuri);
    return {
        number_scenes_on_save: generalConfig.numberScenesOnSave,
        refresh_stats_on_save: generalConfig.refreshStatisticsOnSave,
        // ... 37 more properties
    }
}
```

**Sources:** [src/configloader.ts:83-126](), [package.json:114-320]()

### Global State Storage

UI state that should persist across VS Code sessions is stored in `context.globalState`. This storage mechanism is initialized during extension activation and provides a key-value store for UI preferences.

[src/configloader.ts:61-73]()

The `initFountainUIPersistence()` function loads all persisted keys from global state into the `uiPersistence` object and registers them as VS Code context keys for use in `when` clauses.

**Sources:** [src/configloader.ts:61-73]()

### Title Page Metadata

Title page metadata embedded in Fountain documents can override certain configuration values like fonts and watermarks. This is referenced in the architecture diagrams but the parsing logic is handled by the parser component.

**Sources:** Architecture diagrams

---

## Configuration Objects

### FountainConfig Class

The primary configuration object containing 39 properties divided between general settings (8) and PDF settings (31).

**FountainConfig Properties Structure**

```mermaid
graph LR
    subgraph FC["FountainConfig"]
        subgraph General["General Settings (8)"]
            G1["refresh_stats_on_save: boolean"]
            G2["refresh_pdfpreview_on_save: boolean"]
            G3["number_scenes_on_save: boolean"]
            G4["synchronized_markup_and_preview: boolean"]
            G5["preview_theme: string"]
            G6["preview_texture: boolean"]
            G7["parenthetical_newline_helper: boolean"]
        end
        
        subgraph PDF["PDF Settings (31)"]
            P1["embolden_scene_headers: boolean"]
            P2["show_page_numbers: boolean"]
            P3["print_profile: string"]
            P4["print_title_page: boolean"]
            P5["print_sections: boolean"]
            P6["print_synopsis: boolean"]
            P7["print_actions: boolean"]
            P8["print_dialogues: boolean"]
            P9["print_notes: boolean"]
            P10["scenes_numbers: string"]
            P11["print_watermark: string"]
            P12["...21 more PDF properties"]
        end
    end
```

[src/configloader.ts:3-40]()

| Category | Properties | Purpose |
|----------|-----------|---------|
| Save Triggers | `refresh_stats_on_save`, `refresh_pdfpreview_on_save`, `number_scenes_on_save` | Control automatic actions on document save |
| Preview | `preview_theme`, `preview_texture`, `synchronized_markup_and_preview` | Live preview appearance and behavior |
| PDF Formatting | `embolden_scene_headers`, `show_page_numbers`, `print_profile` | PDF visual formatting |
| Content Filters | `print_sections`, `print_synopsis`, `print_actions`, `print_dialogues`, `print_notes` | Control what appears in PDF |
| Layout | `double_space_between_scenes`, `each_scene_on_new_page`, `split_dialogue` | Page layout rules |
| Numbering | `scenes_numbers`, `number_sections`, `print_dialogue_numbers` | Numbering systems |
| Text Elements | `print_header`, `print_footer`, `print_watermark` | Header/footer/watermark content |
| Continuations | `text_more`, `text_contd`, `text_scene_continued`, `scene_continuation_top`, `scene_continuation_bottom` | Page break continuation text |
| Editor | `parenthetical_newline_helper` | Editor typing assistance |

**Sources:** [src/configloader.ts:3-40]()

### ExportConfig Class

Specialized configuration for export operations with character highlighting and change tracking.

[src/configloader.ts:42-45]()

```typescript
export class ExportConfig {
    highlighted_characters: Array<String>;
    highlighted_changes: { lines: Array<number>, highlightColor: Array<number> };
}
```

This configuration is used by the PDF export commands for specialized output modes (e.g., `fountain.exportpdfcustom`, `fountain.exportpdfchanges`).

**Sources:** [src/configloader.ts:42-45](), [package.json:366-373]()

### FountainUIPersistence Type

UI state persistence object with 4 boolean flags controlling outline visibility.

[src/configloader.ts:47-59]()

```typescript
export type FountainUIPersistence = {
    [key: string]: any,
    outline_visibleSynopses:boolean,
    outline_visibleNotes:boolean
    outline_visibleSections:boolean;
    outline_visibleScenes:boolean;
}
```

Default values are set at module initialization:

| Property | Default | Purpose |
|----------|---------|---------|
| `outline_visibleSynopses` | `true` | Show synopsis items in outline |
| `outline_visibleNotes` | `true` | Show notes in outline |
| `outline_visibleSections` | `true` | Show section headings in outline |
| `outline_visibleScenes` | `true` | Show scene headings in outline |

**Sources:** [src/configloader.ts:47-59]()

---

## Configuration Loading Process

**Configuration Loading Flow**

```mermaid
sequenceDiagram
    participant Ext as "extension.ts<br/>activate()"
    participant CL as "configloader.ts"
    participant VSC as "vscode.workspace<br/>.getConfiguration()"
    participant GS as "context.globalState"
    participant Ctx as "VS Code Context Keys"
    
    Note over Ext,Ctx: Extension Activation Phase
    Ext->>CL: initFountainUIPersistence(context)
    CL->>GS: globalState.keys()
    GS-->>CL: Array of keys
    loop Each persisted key
        CL->>GS: globalState.get(key)
        GS-->>CL: value
        CL->>CL: uiPersistence[key] = value
    end
    loop Each uiPersistence property
        CL->>Ctx: executeCommand('setContext',<br/>'fountain.uipersistence.'+key, value)
    end
    
    Note over Ext,Ctx: Configuration Access Phase
    Ext->>CL: getFountainConfig(docuri)
    CL->>VSC: getConfiguration("fountain.pdf", docuri)
    VSC-->>CL: pdfConfig
    CL->>VSC: getConfiguration("fountain.general", docuri)
    VSC-->>CL: generalConfig
    CL->>CL: Construct FountainConfig
    CL-->>Ext: FountainConfig object
    
    Note over Ext,Ctx: UI State Update Phase
    Ext->>CL: changeFountainUIPersistence(key, value)
    CL->>GS: globalState.update(key, value)
    CL->>CL: uiPersistence[key] = value
    CL->>Ctx: executeCommand('setContext',<br/>'fountain.uipersistence.'+key, value)
```

**Sources:** [src/configloader.ts:62-81](), [src/configloader.ts:83-126]()

### Initialization

The `initFountainUIPersistence()` function is called during extension activation to restore UI state from previous sessions:

1. Retrieves all keys from `context.globalState`
2. Loads each value into the `uiPersistence` object
3. Registers each property as a VS Code context key using `setContext` commands

Context keys enable conditional visibility in `package.json` `when` clauses.

**Sources:** [src/configloader.ts:62-73]()

### Configuration Access

Components access configuration by calling `getFountainConfig(docuri)`, which:

1. Accepts an optional document URI (defaults to active editor)
2. Queries `fountain.pdf` configuration namespace
3. Queries `fountain.general` configuration namespace  
4. Maps VS Code setting names (camelCase) to `FountainConfig` properties (snake_case)
5. Returns a fully populated `FountainConfig` object

**Sources:** [src/configloader.ts:83-126]()

### State Updates

UI state changes are persisted through `changeFountainUIPersistence()`:

[src/configloader.ts:75-81]()

```typescript
export var changeFountainUIPersistence = function(
    key:"outline_visibleSynopses"|"outline_visibleNotes"|"outline_visibleSections"|"outline_visibleScenes", 
    value:any
){
    if(extensionContext){
        extensionContext.globalState.update(key, value);
        uiPersistence[key] = value;
        vscode.commands.executeCommand('setContext', 'fountain.uipersistence.'+key, value);
    }
}
```

This function performs three actions atomically:
1. Updates the persistent global state storage
2. Updates the in-memory `uiPersistence` object
3. Updates the VS Code context key for UI reactivity

**Sources:** [src/configloader.ts:75-81]()

---

## Configuration Consumption Patterns

### Direct Property Access

Most consumers directly access `FountainConfig` properties after calling `getFountainConfig()`:

```typescript
const config = getFountainConfig(documentUri);
if (config.embolden_scene_headers) {
    // Apply bold formatting
}
```

### Save-Triggered Actions

Three boolean properties control automatic actions on document save:

| Property | Triggers | Handler |
|----------|----------|---------|
| `refresh_stats_on_save` | Statistics recalculation | `statistics.ts` |
| `refresh_pdfpreview_on_save` | PDF preview regeneration | PDF preview system |
| `number_scenes_on_save` | Scene renumbering | Scene numbering utility |

These are checked in the `onWillSaveTextDocument` event handler.

**Sources:** [package.json:119-133]()

### Print Filters

The parser and PDF generator respect content filter flags:

| Property | Filters |
|----------|---------|
| `print_actions` | Action blocks |
| `print_headers` | Scene headers |
| `print_dialogues` | Dialogue |
| `print_sections` | Section headings (#) |
| `print_synopsis` | Synopsis lines (=) |
| `print_notes` | Notes ([[text]]) |

These enable generating partial documents or focusing on specific screenplay elements.

**Sources:** [package.json:218-247]()

### UI Context Integration

The `uiPersistence` object is synchronized with VS Code context keys, enabling declarative UI control in `package.json`:

```json
{
    "when": "fountain.uipersistence.outline_visibleScenes"
}
```

This pattern allows menu items and commands to show/hide based on persisted UI state without manual DOM manipulation.

**Sources:** [src/configloader.ts:71-72](), [src/configloader.ts:79]()

---

## Configuration Schema Definition

The configuration schema is defined in `package.json` under the `contributes.configuration` array. Each setting includes:

- `type`: JSON schema type
- `default`: Default value
- `description`: User-facing documentation
- `enum`: Valid values for enumerated types
- `markdownDescription`: Rich formatted description with links

**General Settings Schema Structure**

[package.json:115-159]()

Example setting definition:
```json
{
    "fountain.general.previewTheme": {
        "type": "string",
        "enum": ["vscode", "paper"],
        "description": "The theme to be used in the live preview",
        "default": "vscode"
    }
}
```

**PDF Settings Schema Structure**

[package.json:161-320]()

PDF settings use more complex types including:
- Boolean flags for formatting options
- String enums for layout choices (`a4`, `usletter`)
- String enums for positioning (`none`, `left`, `right`, `both`)
- Free-form strings for custom text (`textMORE`, `textCONTD`)

**Sources:** [package.json:114-320]()

---

## Configuration Change Handling

### Configuration Change Events

VS Code fires `onDidChangeConfiguration` events when settings are modified. The extension can register handlers to respond to configuration changes:

```typescript
vscode.workspace.onDidChangeConfiguration(event => {
    if (event.affectsConfiguration('fountain')) {
        // Reload configuration and update state
    }
});
```

This mechanism allows dynamic reconfiguration without restarting VS Code.

**Sources:** Architecture diagrams

### Hot Reload Behavior

Different configuration changes trigger different reload behaviors:

| Configuration Type | Reload Behavior |
|-------------------|-----------------|
| PDF settings | Affects next PDF generation only |
| Preview settings | Requires preview panel refresh |
| Editor helpers | Takes effect immediately |
| Save triggers | Takes effect on next save |
| UI persistence | Updates immediately via context keys |

**Sources:** Architecture diagrams

---

## Configuration Storage Locations

### Workspace Settings

User settings are stored in `.vscode/settings.json` within the workspace or in user-level settings:

```json
{
    "fountain.general.previewTheme": "paper",
    "fountain.pdf.printProfile": "usletter",
    "fountain.pdf.showPageNumbers": true
}
```

### Global State

UI persistence is stored in VS Code's global state, which is extension-specific and workspace-independent. The storage location varies by platform:

- **Windows**: `%APPDATA%\Code\User\globalStorage\piersdeseilligny.betterfountain`
- **macOS**: `~/Library/Application Support/Code/User/globalStorage/piersdeseilligny.betterfountain`  
- **Linux**: `~/.config/Code/User/globalStorage/piersdeseilligny.betterfountain`

**Sources:** [src/configloader.ts:61-81]()

---

## Summary

The BetterFountain configuration system provides a three-tier architecture:

1. **Schema Definition** in `package.json` declares 33 user-facing settings
2. **Configuration Loader** (`configloader.ts`) aggregates settings from workspace configuration and global state
3. **Typed Objects** (`FountainConfig`, `ExportConfig`, `FountainUIPersistence`) provide type-safe access to settings

This architecture enables:
- Centralized configuration management
- Type-safe configuration access  
- Persistent UI state across sessions
- Context-aware setting defaults
- Dynamic reconfiguration without restarts

For detailed information about specific configuration properties and their effects, see [Configuration Reference](#9.3). For information about how UI state is managed by individual providers, see [UI Persistence](#9.2).

**Sources:** [src/configloader.ts:1-127](), [package.json:114-320]()

---

