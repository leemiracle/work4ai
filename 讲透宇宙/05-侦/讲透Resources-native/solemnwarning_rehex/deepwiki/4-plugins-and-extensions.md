<!-- source: DeepWiki mcp.deepwiki.com · repo solemnwarning/rehex · page 4 Plugins and Extensions · fetched 2026-11-16 -->

# Plugins and Extensions

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGES.txt](CHANGES.txt)
- [help/pages/bt-funcs.tt](help/pages/bt-funcs.tt)
- [plugins/binary-template/executor.lua](plugins/binary-template/executor.lua)
- [plugins/binary-template/executor_spec.lua](plugins/binary-template/executor_spec.lua)
- [plugins/binary-template/parser.lua](plugins/binary-template/parser.lua)
- [plugins/binary-template/parser_spec.lua](plugins/binary-template/parser_spec.lua)
- [plugins/binary-template/plugin.lua](plugins/binary-template/plugin.lua)
- [plugins/binary-template/templates/.gitignore](plugins/binary-template/templates/.gitignore)
- [src/CharacterEncoding.luadoc](src/CharacterEncoding.luadoc)
- [src/ClickText.hpp](src/ClickText.hpp)
- [src/LuaPluginLoader.cpp](src/LuaPluginLoader.cpp)
- [src/LuaPluginLoader.hpp](src/LuaPluginLoader.hpp)
- [src/lua-bindings/FuncWrapper.hpp](src/lua-bindings/FuncWrapper.hpp)
- [src/lua-bindings/rehex.i](src/lua-bindings/rehex.i)
- [src/lua-bindings/rehex_override.hpp](src/lua-bindings/rehex_override.hpp)
- [src/lua-bindings/rehex_rules.lua](src/lua-bindings/rehex_rules.lua)

</details>



REHex features an extensible architecture that allows for extending its functionality through plugins and binary templates. This page provides an overview of these extensibility features, their architecture, and how they can be used to enhance REHex's capabilities.

For information about building REHex from source code, see [Build System](#5.1).

## Overview of Extensibility in REHex

REHex offers two primary extension mechanisms:

1. **Lua Plugins** - General-purpose extensions written in Lua that can integrate with REHex and extend its functionality
2. **Binary Templates** - Specialized scripts that define and annotate binary file structures

```mermaid
graph TD
    subgraph "Plugin System Architecture"
        PluginLoader["LuaPluginLoader"]
        LuaPlugins["Lua Plugins"]
        wxBindings["wxWidgets Lua Bindings"]
        REHexBindings["REHex Lua Bindings"]
        BinaryTemplate["Binary Template Plugin"]
        
        PluginLoader --> LuaPlugins
        LuaPlugins --> wxBindings
        LuaPlugins --> REHexBindings
        LuaPlugins --> BinaryTemplate
    end
    
    subgraph "Binary Template System"
        Parser["Template Parser"]
        Executor["Template Executor"]
        TemplateFile["Template Files (.bt)"]
        BuiltInFunctions["Built-in Functions"]
        
        BinaryTemplate --> Parser
        BinaryTemplate --> Executor
        Executor --> BuiltInFunctions
        TemplateFile --> Parser
    end
    
    subgraph "REHex Core"
        Document["Document System"]
        DocumentCtrl["Document Controller"]
        DataTypes["Data Types System"]
    end
    
    BinaryTemplate --> Document
    LuaPlugins --> Document
    LuaPlugins --> DocumentCtrl
```

Sources: 
- [src/LuaPluginLoader.cpp:38-209]()
- [plugins/binary-template/plugin.lua:1-269]()
- [CHANGES.txt:213-219]()

## Lua Plugin System

REHex's Lua plugin system enables you to extend the application's functionality with custom scripts written in Lua. The system provides bindings to REHex's internal API and the wxWidgets UI framework.

### Plugin Loading Mechanism

Plugins are loaded from specific directories in the following order:

1. `.lua` files directly in plugin directories
2. `plugin.lua` files in subdirectories of plugin directories

```mermaid
sequenceDiagram
    participant App as "REHex App"
    participant Loader as "LuaPluginLoader"
    participant Plugins as "Lua Plugins"
    participant Bindings as "wxWidgets & REHex Bindings"
    
    App->>Loader: OnAppInit()
    Loader->>Loader: init()
    activate Loader
    Loader->>Bindings: Register bindings
    deactivate Loader
    
    Loader->>Loader: load_all_plugins()
    activate Loader
    Loader->>Plugins: For each plugin file
    Loader->>Loader: load_plugin()
    deactivate Loader
    
    App->>Loader: OnAppShutdown()
    Loader->>Loader: unload_all_plugins()
    Loader->>Loader: shutdown()
```

Sources:
- [src/LuaPluginLoader.cpp:39-57]()
- [src/LuaPluginLoader.cpp:107-163]()

### Available API

Lua plugins have access to the following REHex functionality:

- Document manipulation
- UI interaction
- Event handling
- Text output and logging

```mermaid
classDiagram
    class LuaAPI {
        +Document
        +MainWindow
        +BitOffset
        +CharacterEncoding
        +Utility Functions
    }
    
    class Document {
        +get_title()
        +get_filename()
        +read_data()
        +buffer_length()
        +get_comments()
        +set_comment()
        +set_data_type()
        +set_virt_mapping()
        +transact_begin()
        +transact_commit()
        +transact_rollback()
    }
    
    class MainWindow {
        +get_menu_bar()
        +get_file_menu()
        +get_edit_menu()
        +get_view_menu()
        +get_tools_menu()
        +get_help_menu()
        +active_document()
        +active_tab()
    }
    
    class Utilities {
        +print_debug()
        +print_info()
        +print_error()
        +bulk_updates_freeze()
        +bulk_updates_thaw()
    }
    
    LuaAPI -- Document
    LuaAPI -- MainWindow
    LuaAPI -- Utilities
```

Sources:
- [src/lua-bindings/rehex.i:1-158]()
- [src/lua-bindings/rehex_override.hpp:1-251]()

## Binary Template System

The Binary Template system allows you to define templates that describe binary file structures and automatically annotate them in REHex. Templates are written in a C-like language, parsed, and executed to analyze binary files.

### Template System Architecture

The Binary Template system is implemented as a Lua plugin with several key components:

```mermaid
graph TD
    subgraph "Binary Template Components"
        Plugin["plugin.lua - UI & Integration"]
        Parser["parser.lua - Template Language Parser"]
        Executor["executor.lua - Template Interpreter"]
        Interface["Template File Interface"]
    end
    
    subgraph "Template Language Features"
        Types["Data Types"]
        Structs["Structures"]
        Functions["Functions"]
        ControlFlow["Control Flow"]
        Variables["Variables"]
    end
    
    subgraph "REHex Integration"
        Comments["Document Comments"]
        DataTypes["Data Type Annotations"]
        FileReading["File Data Reading"]
    end
    
    Plugin --> Parser
    Plugin --> Executor
    Executor --> Interface
    Parser --> Types
    Parser --> Structs
    Parser --> Functions
    Parser --> ControlFlow
    Parser --> Variables
    Executor --> Comments
    Executor --> DataTypes
    Executor --> FileReading
```

Sources:
- [plugins/binary-template/plugin.lua:1-269]()
- [plugins/binary-template/parser.lua:1-634]()
- [plugins/binary-template/executor.lua:1-1004]()

### Template Language

Binary templates are written in a C-like language that supports:

- Variable declarations with various data types
- Struct definitions
- Functions
- Control flow (if/else, for, while, switch)
- Expressions and operators

#### Built-in Types

Binary templates support the following built-in data types:

| Type | Description | Size (bytes) |
|------|-------------|--------------|
| `char` | Signed 8-bit integer | 1 |
| `int8_t` | Signed 8-bit integer | 1 |
| `uint8_t` | Unsigned 8-bit integer | 1 |
| `int16_t` | Signed 16-bit integer | 2 |
| `uint16_t` | Unsigned 16-bit integer | 2 |
| `int` / `int32_t` | Signed 32-bit integer | 4 |
| `uint32_t` | Unsigned 32-bit integer | 4 |
| `int64_t` | Signed 64-bit integer | 8 |
| `uint64_t` | Unsigned 64-bit integer | 8 |
| `float` | 32-bit floating point | 4 |
| `double` | 64-bit floating point | 8 |
| `string` | Character string | Variable |

Sources:
- [plugins/binary-template/executor.lua:471-525]()

### Built-in Functions

Binary templates have access to a variety of built-in functions for working with binary data:

#### I/O Functions
- `BigEndian()` / `LittleEndian()` - Set the endianness for reading values
- `FEof()` - Check if at end of file
- `FileSize()` - Get file size
- `FSeek()` / `FSkip()` / `FTell()` - Position operations
- `ReadXXX()` functions - Read data of different types
- `ReadString()` - Read string with optional terminator

#### Array Functions
- `ArrayLength()` - Get array length
- `ArrayResize()` / `ArrayExtend()` - Modify array size
- `ArrayPush()` / `ArrayPop()` - Add/remove array elements

#### String Functions
- `Printf()` - Print to console
- `SPrintf()` - Format string
- `Error()` - Report error
- `StringLengthBytes()` - Get string length

#### Metadata Functions
- `SetComment()` - Set comment on file range

Sources:
- [plugins/binary-template/executor.lua:534-1004]()
- [help/pages/bt-funcs.tt:19-260]()

## Creating Plugins and Templates

### Creating Lua Plugins

Lua plugins should be `.lua` files placed in the REHex plugins directory. They have access to:

1. The `rehex` global table containing the REHex API
2. The wxWidgets API for UI interactions
3. Standard Lua libraries

Plugins can register hooks for different phases of the application lifecycle:

```lua
-- Example of registering a setup hook for the main window
local hook = rehex.MainWindow.SetupHookRegistration(
    rehex.MainWindow_SetupPhase_TOOLS_MENU_BOTTOM, 
    function(window)
        -- Add a new menu item
        local menu = window:get_tools_menu()
        local item = menu:Append(wx.wxID_ANY, "My Plugin Function")
        
        -- Connect an event handler
        window:Connect(item:GetId(), wx.wxEVT_COMMAND_MENU_SELECTED,
            function(event)
                -- Plugin functionality here
            end)
    end)
```

### Creating Binary Templates

Binary templates are written in a C-like language and saved as `.bt` files. They can be placed in the `templates` directory under the binary template plugin directory.

Example template:

```c
// Define the endianness
LittleEndian();

// Define a header structure
struct Header {
    uint32_t magic;     // Magic number
    uint32_t version;   // File version
    uint32_t count;     // Number of entries
};

// Read the header
Header header;

// Validate the header
if(header.magic != 0x12345678) {
    Error("Invalid magic number");
}

// Define entry structure
struct Entry {
    uint32_t id;
    uint32_t offset;
    uint32_t size;
    char name[32];
};

// Read the entries
Entry entries[header.count];
```

To execute a template:
1. Choose "Tools" > "Execute binary template / script..."
2. Select your template file
3. Choose to apply to the whole file, selection, or from cursor
4. The template will run and annotate the file with comments and data types

Sources:
- [plugins/binary-template/plugin.lua:63-268]()
- [help/pages/bt-funcs.tt:5-260]()

## Plugin System Integration

The plugin system integrates with various parts of REHex through events, hooks, and direct API access.

```mermaid
graph TD
    subgraph "Plugin Integration Points"
        AppHooks["App Setup Hooks"]
        MainWindowHooks["MainWindow Setup Hooks"]
        TabEvents["Tab Creation Events"]
        MenuSystem["Menu System"]
        DocumentAPI["Document API"]
    end
    
    subgraph "Hook Phases"
        AppPhases["App Phases:
        - EARLY
        - READY
        - DONE
        - SHUTDOWN"]
        
        MenuPhases["Menu Phases:
        - PRE
        - TOP
        - BOTTOM
        - POST"]
    end
    
    Plugins["Lua Plugins"] --> AppHooks
    Plugins --> MainWindowHooks
    Plugins --> TabEvents
    Plugins --> MenuSystem
    Plugins --> DocumentAPI
    
    AppHooks --> AppPhases
    MainWindowHooks --> MenuPhases
```

Sources:
- [src/lua-bindings/rehex.i:18-52]()
- [src/LuaPluginLoader.cpp:38-57]()

## Plugin Directories and Loading

REHex searches for plugins in the following directories:

1. Application plugin directory
2. User-specific plugin directory

To create a plugin, place a `.lua` file in one of these directories. For binary templates, place `.bt` files in the `templates` subdirectory of the binary template plugin directory.

Sources:
- [src/LuaPluginLoader.cpp:107-163]()
- [plugins/binary-template/plugin.lua:21-56]()

---

