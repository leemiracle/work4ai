<!-- source: DeepWiki mcp.deepwiki.com · repo aseprite/aseprite · page 8 Preferences and Configuration · fetched 2026-11-12 -->

# Preferences and Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .gitmodules
- CMakeLists.txt
- data/gui.xml
- data/pref.xml
- data/strings/en.ini
- data/widgets/options.xml
- docs/LICENSES.md
- src/CMakeLists.txt
- src/app/CMakeLists.txt
- src/app/commands/cmd_options.cpp
- src/app/commands/cmd_show.cpp
- src/app/commands/commands_list.h
- third_party/CMakeLists.txt

</details>



Aseprite's preferences system manages application settings, tool configurations, and document-specific options. The system is defined declaratively in XML, generates type-safe C++ code, and persists to INI files. Users modify preferences through the Options dialog or programmatically via the `app::Preferences` singleton.

## System Architecture

The preferences system consists of a declarative schema, generated C++ types, runtime storage, and a UI for user interaction.

**Preferences System Components**

```mermaid
graph TB
    subgraph "Schema Definition"
        PrefXML["data/pref.xml<br/>Declarative Schema"]
    end
    
    subgraph "Code Generation"
        GenTool["gen executable<br/>Code Generator"]
        PrefH["pref.xml.h<br/>Generated Types"]
        PrefCpp["pref.xml.cpp<br/>Serialization"]
    end
    
    subgraph "Runtime Components"
        Preferences["app::Preferences<br/>Singleton"]
        GlobalPrefs["Global Settings<br/>(section general, editor, etc.)"]
        DocPrefs["app::DocumentPreferences<br/>Per-Document Settings"]
        ToolPrefs["Tool Settings<br/>(section tool.*)"]
    end
    
    subgraph "Persistence"
        IniFile["aseprite.ini<br/>INI Storage"]
        IniModule["app::ini_file<br/>Read/Write"]
    end
    
    subgraph "User Interface"
        OptionsDialog["app::gen::Options<br/>Preferences Dialog"]
        PrefWidget["app::PrefWidget<br/>Binding Helper"]
    end
    
    PrefXML -->|input| GenTool
    GenTool -->|generates| PrefH
    GenTool -->|generates| PrefCpp
    
    PrefH --> Preferences
    PrefCpp --> Preferences
    
    Preferences --> GlobalPrefs
    Preferences --> DocPrefs
    Preferences --> ToolPrefs
    
    Preferences <-->|reads/writes| IniModule
    IniModule <--> IniFile
    
    OptionsDialog -->|displays/edits| Preferences
    PrefWidget -->|binds UI to| Preferences
```

Sources: [data/pref.xml:1-6](), [src/app/CMakeLists.txt:22-43](), [src/app/pref/preferences.cpp:1-50](), [data/widgets/options.xml:1-6]()

The `gen` tool processes `data/pref.xml` at build time to produce type-safe C++ classes. The runtime `app::Preferences` singleton provides access to all settings, which are persisted to `aseprite.ini` via the `app::ini_file` module.

## Preference Categories

Aseprite organizes preferences into three hierarchical levels, each serving different scopes of configuration.

**Preference Hierarchy**

```mermaid
graph TD
    Prefs["app::Preferences"]
    
    subgraph "Global Preferences"
        General["section general<br/>language, scaling, UI"]
        Editor["section editor<br/>zoom, scrolling, input"]
        Theme["section theme<br/>selected, font, mini_font"]
        ColorBar["section color_bar<br/>fg_color, bg_color, selector"]
        Experimental["section experimental<br/>feature flags"]
    end
    
    subgraph "Document Preferences"
        DocBg["Background settings<br/>per document or global"]
        DocGrid["Grid settings<br/>per document or global"]
        DocShow["Show flags<br/>(grid, slices, edges)"]
        DocOnion["Onion skin<br/>settings"]
    end
    
    subgraph "Tool Preferences"
        ToolSections["section tool.*<br/>per-tool settings"]
        SharedTool["section shared<br/>share_dynamics, share_ink"]
        BrushPrefs["section brush<br/>pattern"]
        EyedropperPrefs["section eyedropper<br/>channel, sample"]
    end
    
    Prefs --> General
    Prefs --> Editor
    Prefs --> Theme
    Prefs --> ColorBar
    Prefs --> Experimental
    
    Prefs -->|document(Doc*)| DocBg
    Prefs -->|document(Doc*)| DocGrid
    Prefs -->|document(Doc*)| DocShow
    Prefs -->|document(Doc*)| DocOnion
    
    Prefs --> ToolSections
    Prefs --> SharedTool
    Prefs --> BrushPrefs
    Prefs --> EyedropperPrefs
```

Sources: [data/pref.xml:151-177](), [data/pref.xml:473-510](), [src/app/commands/cmd_options.cpp:270-275]()

1. **Global Preferences**: Application-wide settings (screen scale, language, GPU acceleration). Accessed via `Preferences::instance().general`, `.editor`, etc.

2. **Document Preferences**: Settings that can differ per document (background, grid, onion skin). Accessed via `Preferences::instance().document(doc)`. When `doc` is `nullptr`, returns global defaults.

3. **Tool Preferences**: Settings for individual tools (brush size, ink type, opacity). Organized under `tool.*` sections in the schema.

Each preference is defined in [data/pref.xml:1-510]() with a type, ID, and default value.

## Storage and Persistence

Preferences persist to `aseprite.ini` files using a simple INI format. The storage location varies based on the application mode.

**Configuration File Location**

```mermaid
flowchart TD
    AppInit["app::App::initialize()"]
    
    CheckPortable["Check for aseprite.ini<br/>in app directory"]
    
    PortableMode["Portable Mode<br/>Use app directory"]
    StandardMode["Standard Mode<br/>Use user config directory"]
    
    LoadIni["app::load_gui_config()<br/>Reads aseprite.ini"]
    
    PrefsSingleton["app::Preferences::instance()<br/>Populated from INI"]
    
    Runtime["Application Runtime<br/>Preferences accessed via singleton"]
    
    SaveCheck{{"GUI Mode?"}}
    SaveIni["app::save_gui_config()<br/>Writes aseprite.ini"]
    SkipSave["Skip save<br/>(batch mode)"]
    
    AppInit --> CheckPortable
    CheckPortable -->|"aseprite.ini exists"| PortableMode
    CheckPortable -->|"not found"| StandardMode
    
    PortableMode --> LoadIni
    StandardMode --> LoadIni
    
    LoadIni --> PrefsSingleton
    PrefsSingleton --> Runtime
    
    Runtime --> SaveCheck
    SaveCheck -->|"Yes"| SaveIni
    SaveCheck -->|"No"| SkipSave
```

Sources: [src/app/app.cpp:682-690](), [src/app/modules/gui.cpp:280-354](), [src/app/app.cpp:647-654]()

- **Portable Mode**: If `aseprite.ini` exists in the application directory, all configuration is stored there. Useful for USB drives or shared installations.

- **Standard Mode**: Configuration stored in platform-specific user directories (`~/.config/aseprite` on Linux, `%APPDATA%\Aseprite` on Windows, etc.).

- **Batch Mode Behavior**: When running in batch/command-line mode, preferences are loaded but modifications are not saved, ensuring reproducible script behavior.

The INI file uses section names matching the XML schema (e.g., `[general]`, `[editor]`, `[tool.pencil]`).

## Programmatic Access

Application code accesses preferences through the `app::Preferences` singleton, which provides type-safe access to all settings.

**Preference Access Patterns**

```mermaid
graph TB
    subgraph "Code Usage"
        UserCode["Application Code"]
        GetInstance["Preferences::instance()"]
        GlobalAccess["Access Global Settings<br/>.general.screenScale()<br/>.editor.zoomWithWheel()"]
        DocAccess["Access Document Settings<br/>.document(doc).bg.type()"]
        ToolAccess["Access Tool Settings<br/>.tool(tool).brush.size()"]
    end
    
    subgraph "Preferences Singleton"
        PrefInstance["app::Preferences"]
        GlobalSections["Global Sections"]
        DocPrefs["DocumentPreferences Map<br/>per-document overrides"]
        ToolMap["Tool Settings Map"]
    end
    
    UserCode --> GetInstance
    GetInstance --> PrefInstance
    
    PrefInstance --> GlobalAccess
    PrefInstance --> DocAccess
    PrefInstance --> ToolAccess
    
    GlobalAccess --> GlobalSections
    DocAccess --> DocPrefs
    ToolAccess --> ToolMap
```

Sources: [src/app/pref/preferences.cpp:50-100](), [src/app/commands/cmd_show.cpp:24-28]()

**Example: Accessing Global Preferences**

```cpp
// Get the singleton instance
Preferences& pref = Preferences::instance();

// Access global settings
int screenScale = pref.general.screenScale();
std::string language = pref.general.language();
bool gpuAccel = pref.general.gpuAcceleration();
```

**Example: Accessing Document Preferences**

```cpp
// Get preferences for the active document
Doc* activeDoc = context->activeDocument();
DocumentPreferences& docPref = pref.document(activeDoc);

// Check document-specific settings
bool showGrid = docPref.show.grid();
app::Color bgColor = docPref.bg.color1();

// Pass nullptr to get global defaults
DocumentPreferences& globalDefaults = pref.document(nullptr);
```

**Example: Modifying Preferences**

```cpp
// Toggle a setting
DocumentPreferences& docPref = pref.document(doc);
docPref.show.grid(!docPref.show.grid());

// The change is immediate and will be persisted on app exit (GUI mode)
```

Sources: [src/app/commands/cmd_show.cpp:70-84](), [src/app/commands/cmd_options.cpp:270-275]()

## Preferences Dialog

The Options dialog (`app::gen::Options`) provides a UI for editing preferences. It's invoked by the `OptionsCommand` and organized into sections via a sidebar listbox.

**Options Dialog Structure**

```mermaid
graph TB
    OptionsCmd["OptionsCommand<br/>Cmd+K / Preferences menu"]
    
    OptionsWin["app::gen::Options<br/>Main dialog window"]
    
    Sidebar["section_listbox<br/>Section navigation"]
    ContentPanel["panel<br/>Dynamic content area"]
    
    SectionGeneral["section_general<br/>vbox container"]
    SectionFiles["section_files<br/>vbox container"]
    SectionEditor["section_editor<br/>vbox container"]
    SectionTheme["section_theme<br/>vbox container"]
    SectionOther["Other sections...<br/>(bg, grid, undo, etc.)"]
    
    PrefWidgets["app::PrefWidget<br/>Binds UI controls to preferences"]
    
    OptionsCmd -->|shows| OptionsWin
    OptionsWin --> Sidebar
    OptionsWin --> ContentPanel
    
    Sidebar -->|selects| SectionGeneral
    Sidebar -->|selects| SectionFiles
    Sidebar -->|selects| SectionEditor
    Sidebar -->|selects| SectionTheme
    Sidebar -->|selects| SectionOther
    
    ContentPanel --> SectionGeneral
    ContentPanel --> SectionFiles
    ContentPanel --> SectionEditor
    ContentPanel --> SectionTheme
    ContentPanel --> SectionOther
    
    SectionGeneral --> PrefWidgets
    SectionFiles --> PrefWidgets
    SectionEditor --> PrefWidgets
```

Sources: [data/widgets/options.xml:6-33](), [src/app/commands/cmd_options.cpp:111-279](), [src/app/ui/pref_widget.cpp:1-50]()

The sidebar lists all preference sections. Selecting a section displays its corresponding container in the content panel. The `app::PrefWidget` helper class binds UI controls (checkboxes, sliders, comboboxes) to preference values, automatically syncing changes.

**Major Preference Sections**

| Section | Contents | Key Settings |
|---------|----------|--------------|
| General | UI fundamentals | Screen scale, language, GPU acceleration |
| Files | File handling | Default extensions, data recovery, recent files |
| Color | Color management | Color profiles, working RGB space |
| Editor | Editing behavior | Zoom settings, scrolling, right-click mode |
| Selection | Selection tools | Transform behavior, rotation algorithm |
| Timeline | Timeline UI | Selection behavior, drag-and-drop |
| Cursors | Cursor appearance | Native cursor, brush preview |
| Background | Canvas background | Checkerboard pattern, colors |
| Grid | Grid settings | Size, visibility, snap behavior |
| Theme | Visual appearance | Theme selection, fonts, variants |
| Extensions | Extension management | Enable/disable, install/uninstall |
| Experimental | Feature flags | Multiple windows, new rendering |

Sources: [data/widgets/options.xml:10-29](), [data/pref.xml:151-262]()

## Preference Types and Schema

The XML schema in `data/pref.xml` defines custom types and preference options using a structured format.

**Type Definitions**

```mermaid
graph LR
    subgraph "Type System"
        TypesSection["types section<br/>in pref.xml"]
        EnumTypes["enum types<br/>(e.g., RightClickMode)"]
        BuiltinTypes["Built-in types<br/>(bool, int, string, Color)"]
        CustomTypes["Custom types<br/>(e.g., app::Color, tools::InkType)"]
    end
    
    subgraph "Generated Code"
        GenEnum["Generated enum classes<br/>app::gen::RightClickMode"]
        GenGetter["Getter methods<br/>.rightClickMode()"]
        GenSetter["Setter methods<br/>.rightClickMode(value)"]
    end
    
    TypesSection --> EnumTypes
    TypesSection --> BuiltinTypes
    TypesSection --> CustomTypes
    
    EnumTypes -->|generates| GenEnum
    BuiltinTypes -->|generates| GenGetter
    CustomTypes -->|generates| GenGetter
    
    GenEnum --> GenGetter
    GenGetter --> GenSetter
```

Sources: [data/pref.xml:8-149](), [src/app/CMakeLists.txt:22-43]()

**Example Type Definition**

```xml
<enum id="RightClickMode">
  <value id="PAINT_BGCOLOR" value="0" />
  <value id="PICK_FGCOLOR" value="1" />
  <value id="ERASE" value="2" />
  <value id="SCROLL" value="3" />
  ...
</enum>
```

This generates `app::gen::RightClickMode` enum and corresponding preference accessors.

**Common Preference Types**

| XML Type | C++ Type | Example Usage |
|----------|----------|---------------|
| `bool` | `bool` | `gpu_acceleration` |
| `int` | `int` | `screen_scale`, `recent_items` |
| `double` | `double` | `data_recovery_period` |
| `std::string` | `std::string` | `language`, `theme.selected` |
| `app::Color` | `app::Color` | `cursor_color`, `bg_color` |
| Custom enum | Generated enum | `RightClickMode`, `BrushPreview` |

Sources: [data/pref.xml:8-149](), [data/pref.xml:151-262]()

## Child Pages

This section provides an overview of preferences and configuration. For detailed information on specific aspects:

- **8.1 Preferences System**: Deep dive into `data/pref.xml` schema, code generation by the `gen` tool, preference type definitions, and INI file serialization.

- **8.2 Tool and Editor Preferences**: Tool-specific settings (brush size, ink, opacity), per-tool persistence, `ContextBar` synchronization, and how preferences affect tool behavior.

- **8.3 UI and Workspace Configuration**: Keyboard shortcuts defined in `data/gui.xml`, window layout persistence, theme selection and customization, and UI-specific settings.

Sources: [data/pref.xml:1-510](), [data/gui.xml:1-1000](), [data/widgets/options.xml:1-1200]()

## Configuration Files

The actual preferences are stored in `.ini` files. When operating in portable mode (detected by the presence of `aseprite.ini` in the application directory), all configuration is stored with the application, making it easy to transfer settings between computers.

Sources: [src/app/app.cpp:682-690](), [src/app/modules/gui.cpp:280-354]()

## Reset Preferences

Users can reset various categories of preferences to their default values:

- Default values
- Recent files
- Window layout
- Tools and brushes

After resetting, the application may need to be restarted for some changes to take effect.

Sources: [data/widgets/options.xml:1064-1089](), [src/app/commands/cmd_options.cpp:506-524]()

## Command-Line Access

Some preferences and configuration options can be accessed or overridden through command-line parameters when launching Aseprite, particularly useful for automation and scripting scenarios.

Sources: [src/app/app.cpp:250-276]()

## Special Considerations

### Preferences and Batch Mode

When Aseprite runs in batch mode (non-GUI), preferences modifications are not saved. This ensures that scripts and automation have consistent behavior without permanently changing user preferences.

```
// Save preferences only if we are running in GUI mode. When we
// run in batch mode we might want to reset some preferences so
// the scripts have a reproducible behavior. Those reset
// preferences must not be saved.
```

Sources: [src/app/app.cpp:647-654]()

### Telemetry and Crash Reporting

Aseprite includes optional crash reporting capabilities that users can enable or disable:

```
<check id="share_crashdb"
       text="@home_view.share_crashdb"
       tooltip="@home_view.share_crashdb_tooltip" />
```

Sources: [data/widgets/options.xml:89-91](), [src/app/sentry_wrapper.cpp:47-51]()

### Experimental Features

Aseprite includes an experimental section for features that are still in development:

- Multiple windows
- New rendering engine
- Shaders for color selectors
- Native clipboard/file dialog usage

Sources: [data/pref.xml:246-259](), [data/widgets/options.xml:1090-1136]()

## Extension Preferences

Extensions can define their own preferences, which are then integrated into the preferences system. These are loaded and managed alongside built-in preferences.

Sources: [src/app/commands/cmd_options.cpp:482-486](), [src/app/commands/cmd_options.cpp:532-537]()

---

