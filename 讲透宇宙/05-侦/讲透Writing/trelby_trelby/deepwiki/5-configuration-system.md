<!-- source: DeepWiki mcp.deepwiki.com · repo trelby/trelby · page 5 Configuration System · fetched 2026-11-12 -->

# Configuration System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- debian/changelog
- doc/version.xml
- setup.cfg
- tests/fixtures/test.trelby
- tests/test_changetype.py
- tests/test_movement.py
- trelby/config.py
- trelby/misc.py
- trelby/util.py

</details>



This document describes Trelby's configuration system, which manages both global application settings and script-specific settings. The configuration system provides a framework for storing, loading, saving, and applying various settings that control the behavior and appearance of the application.

## Configuration Architecture

The Trelby configuration system is built around several core classes that manage different aspects of the application's settings. These classes form a hierarchy that allows both global and script-specific settings to coexist.

```mermaid
classDiagram
    class "ConfigGlobal" {
        +types: dict
        +commands: list
        +load(string)
        +save(): string
        +recalc()
        +getType(lineType)
    }
    
    class "Config" {
        +types: dict
        +pdfFonts: dict
        +load(string)
        +save(): string
        +recalc()
        +getType(lineType)
    }
    
    class "ConfigGui" {
        +fonts: list
        +tt2fi(TextType)
        +lt2textColor(lineType)
    }
    
    class "TypeGlobal" {
        +lt: lineType
        +ti: TypeInfo
        +newTypeEnter
        +newTypeTab
        +nextTypeTab
        +prevTypeTab
    }
    
    class "Type" {
        +lt: lineType
        +ti: TypeInfo
        +screen: TextType
        +export: TextType
        +beforeSpacing
        +intraSpacing
        +indent
        +width
    }
    
    class "TextType" {
        +isCaps: bool
        +isBold: bool
        +isItalic: bool
        +isUnderlined: bool
    }
    
    class "Command" {
        +name: string
        +desc: string
        +keys: list
        +isMovement: bool
        +isFixed: bool
        +isMenu: bool
    }
    
    ConfigGlobal "1" -- "*" TypeGlobal: contains
    ConfigGlobal "1" -- "*" Command: contains
    Config "1" -- "*" Type: contains
    Config "1" -- "*" PDFFontInfo: contains
    Type "1" -- "2" TextType: contains
```

**Diagram: Configuration System Classes**

Sources: [trelby/config.py:372-605](), [trelby/config.py:608-1106](), [trelby/config.py:1357-1483]()

The configuration system consists of three main components:

1. **ConfigGlobal** - Manages application-wide settings that apply regardless of which script is open
2. **Config** - Manages script-specific settings that are stored with each screenplay file
3. **ConfigGui** - Handles GUI-specific settings, particularly fonts and colors that need wxWidgets objects

Each script element type (Scene, Action, Character, etc.) has its configuration managed through **Type** objects (for script-specific settings) and **TypeGlobal** objects (for global behavior).

## Configuration Data Flow

This diagram illustrates how configuration data flows through the Trelby application:

```mermaid
flowchart TD
    subgraph "Storage"
        ConfigFiles["Config Files"]
        ScriptFiles["Script Files"]
    end
    
    subgraph "Configuration Objects"
        ConfigGlobal["ConfigGlobal\n(Global settings)"]
        Config["Config\n(Script-specific settings)"]
        ConfigGui["ConfigGui\n(UI rendering settings)"]
    end
    
    subgraph "Application Components"
        MyApp["MyApp"]
        MyFrame["MyFrame"]
        MyCtrl["MyCtrl\n(Editor component)"]
        Screenplay["Screenplay\n(Data model)"]
    end
    
    ConfigFiles --> ConfigGlobal
    ScriptFiles --> Config
    ConfigGlobal --> ConfigGui
    ConfigGlobal --> MyApp
    ConfigGlobal --> MyFrame
    Config --> Screenplay
    ConfigGui --> MyCtrl
    Config --> MyCtrl
```

**Diagram: Configuration Data Flow**

Sources: [trelby/config.py:372-605](), [trelby/config.py:608-1106](), [trelby/misc.py:15-75]()

Configuration settings flow from storage files into the appropriate configuration objects, which are then used by various components of the application. The `ConfigGlobal` object influences application-wide behavior, while the `Config` object controls script-specific formatting and behavior.

## Configuration File Locations

Trelby stores its configuration in platform-specific locations:

| Platform | Configuration Path |
|----------|-------------------|
| Unix/Linux | `~/.config/trelby` or `~/.trelby` |
| Windows | `%USERPROFILE%\Trelby\conf` |

The file path is determined during application initialization in `misc.init()`:

Sources: [trelby/misc.py:23-73]()

## Script-Specific Configuration (Config)

The `Config` class manages script-specific settings that control how a particular screenplay is formatted and behaves. These settings are stored within the screenplay file itself.

### Key Script-Specific Settings

- **Element formatting**: Indent, width, spacing for each element type (Action, Character, Dialogue, etc.)
- **Font settings**: Font size, styles (bold, italic, etc.) for screen display and export
- **Page settings**: Margins, paper size, pagination rules
- **PDF generation options**: TOC settings, scene numbers, notes handling

```mermaid
flowchart TD
    subgraph "Config"
        ScriptSettings["Script Settings"]
        ElementTypes["Element Types"]
        PDFSettings["PDF Settings"]
    end
    
    subgraph "Element Types"
        Scene["Scene"]
        Action["Action"]
        Character["Character"]
        Dialogue["Dialogue"]
        Paren["Parenthetical"]
        Transition["Transition"]
        Shot["Shot"]
        Note["Note"]
    end
    
    subgraph "Settings Per Element"
        Formatting["Formatting\n- beforeSpacing\n- intraSpacing\n- indent\n- width"]
        ScreenStyle["Screen Display\n- isCaps\n- isBold\n- isItalic\n- isUnderlined"]
        ExportStyle["Export Format\n- isCaps\n- isBold\n- isItalic\n- isUnderlined"]
    end
    
    ScriptSettings --> ElementTypes
    ElementTypes --> Scene & Action & Character & Dialogue & Paren & Transition & Shot & Note
    Scene --> Formatting & ScreenStyle & ExportStyle
```

**Diagram: Script-Specific Configuration Structure**

Sources: [trelby/config.py:372-605](), [tests/fixtures/test.trelby:1-134]()

The `Config` class stores each element type's formatting in a dictionary called `types`, where the keys are line types (constants like `screenplay.ACTION`, `screenplay.CHARACTER`) and values are `Type` objects containing all formatting parameters.

### Configuration in Script Files

Script-specific configuration is stored at the beginning of each screenplay file, within a section marked by `#Begin-Config` and `#End-Config` tags. This can be seen in the sample script file:

Sources: [tests/fixtures/test.trelby:1-134]()

## Global Configuration (ConfigGlobal)

The `ConfigGlobal` class manages application-wide settings that apply to all scripts and affect general application behavior.

### Key Global Settings

- **Keyboard shortcuts**: Mapping of keys to commands
- **Element type behavior**: What happens when pressing Enter/Tab in each element type
- **Colors**: Default colors for the UI elements
- **Fonts**: Font specifications for normal, bold, italic, and bold-italic text
- **Application behavior**: Capitalization rules, auto-pagination, mouse wheel behavior

```mermaid
flowchart TD
    subgraph "ConfigGlobal"
        GeneralSettings["General Settings"]
        TypeBehaviors["Element Type Behaviors"]
        Commands["Commands/Keyboard Shortcuts"]
        Colors["Colors"]
    end
    
    subgraph "Element Type Behaviors"
        EnterBehavior["New Type on Enter"]
        TabBehavior["New Type on Tab"]
        NextTabBehavior["Next Type on Tab"]
        PrevTabBehavior["Prev Type on Shift+Tab"]
    end
    
    GeneralSettings --> Settings["- capitalize\n- capitalizeI\n- recenterOnScroll\n- paginateInterval\n- splashTime"]
    TypeBehaviors --> EnterBehavior & TabBehavior & NextTabBehavior & PrevTabBehavior
    Commands --> KeyboardShortcuts["Keyboard Shortcuts\n(e.g., Ctrl+S for save)"]
```

**Diagram: Global Configuration Structure**

Sources: [trelby/config.py:608-1106]()

The most extensive part of the global configuration is the command system, which maps keyboard shortcuts to specific functions in the application. Each command has properties like:
- Name and description
- Default key combinations 
- Flags for special behavior (movement commands, fixed commands, menu-related commands)

### ElementType Navigation Flow

A key aspect of the global configuration is controlling how elements transition to other element types when using Tab and Enter:

```mermaid
flowchart LR
    Scene --> |"Enter"| Action
    Scene --> |"Tab"| Character
    
    Action --> |"Enter"| Action
    Action --> |"Tab"| Character
    
    Character --> |"Enter"| Dialogue
    Character --> |"Tab"| Parenthetical
    
    Dialogue --> |"Enter"| Character
    Dialogue --> |"Tab"| Action
    
    Parenthetical --> |"Enter"| Dialogue
    Parenthetical --> |"Tab"| Action
    
    Transition --> |"Enter"| Scene
    
    Note --> |"Enter"| Action
```

**Diagram: Element Type Navigation Flow**

Sources: [trelby/config.py:622-684](), [tests/test_changetype.py:1-68]()

## GUI Configuration (ConfigGui)

The `ConfigGui` class handles GUI-specific settings, particularly those that involve wxWidgets objects that cannot be directly serialized. It translates color and font settings from `ConfigGlobal` into actual wxWidgets objects:

- **Fonts**: Converts font specifications to wxFont objects
- **Colors**: Converts color values to wxColour objects
- **Pens and Brushes**: Creates wxPen and wxBrush objects for drawing

Sources: [trelby/config.py:1357-1483]()

## Configuration System Initialization

The configuration system is initialized when Trelby starts up:

1. Default paths are determined based on platform in `misc.init()`
2. Default configuration objects are created with sensible defaults
3. Configuration files are loaded if they exist
4. Platform-specific adjustments are made (like setting appropriate default fonts)

```mermaid
sequenceDiagram
    participant App as "Trelby Application"
    participant Misc as "misc.py"
    participant ConfigGl as "ConfigGlobal"
    participant ConfigObj as "Config"
    participant ConfigGuiObj as "ConfigGui"
    
    App->>Misc: init()
    Misc->>Misc: Determine platform
    Misc->>Misc: Set confPath
    App->>ConfigGl: Create instance
    ConfigGl->>ConfigGl: setupVars()
    ConfigGl->>ConfigGl: Set defaults
    App->>ConfigGl: load(config_str)
    ConfigGl->>ConfigGl: Parse and apply settings
    App->>ConfigGl: setDefaults()
    ConfigGl->>ConfigGl: setDefaultFonts()
    ConfigGl->>ConfigGl: findPDFViewer()
    App->>ConfigGuiObj: Create instance(ConfigGl)
    ConfigGuiObj->>ConfigGuiObj: Convert colors to wxColours
    ConfigGuiObj->>ConfigGuiObj: Create fonts, pens, brushes
    App->>ConfigObj: Create instance for script
    ConfigObj->>ConfigObj: Set default element types
    App->>ConfigObj: load(script_config)
```

**Diagram: Configuration Initialization Process**

Sources: [trelby/misc.py:23-73](), [trelby/config.py:372-467](), [trelby/config.py:608-1106](), [trelby/config.py:1357-1483]()

## Saving and Loading Configuration

### Configuration Loading

Configuration is loaded from string format using the `load()` methods of the respective configuration classes. For example, when loading a screenplay file, the configuration section is extracted and passed to `Config.load()`:

Sources: [trelby/config.py:538-549](), [trelby/config.py:1211-1224]()

### Configuration Saving

When saving configuration, the `save()` methods convert the settings to string format:

Sources: [trelby/config.py:551-561](), [trelby/config.py:1226-1236]()

## Example: Element Type Configuration

The following table shows some of the default settings for different element types as defined in the `Config` class:

| Element Type | Indent | Width | Before Spacing | Screen Caps | Export Caps |
|--------------|--------|-------|---------------|------------|------------|
| Scene        | 0      | 60    | 10            | Yes        | Yes        |
| Action       | 0      | 60    | 10            | No         | No         |
| Character    | 22     | 38    | 10            | Yes        | Yes        |
| Dialogue     | 10     | 35    | 0             | No         | No         |
| Parenthetical| 16     | 25    | 0             | No         | No         |
| Transition   | 45     | 20    | 10            | Yes        | Yes        |
| Shot         | 0      | 60    | 10            | Yes        | Yes        |
| Note         | 5      | 55    | 10            | No         | No         |

Sources: [trelby/config.py:387-453](), [tests/fixtures/test.trelby:16-133]()

## Related Pages

For more information about how screenplay formatting works with the configuration system, see the [Screenplay Data Model](#2.2).

For details on the editor components that use this configuration, see [UI Components](#2.1).

For information on import and export systems that interact with configuration, see [Export and Rendering](#4).

---

