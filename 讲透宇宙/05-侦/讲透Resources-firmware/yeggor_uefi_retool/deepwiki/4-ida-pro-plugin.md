<!-- source: DeepWiki mcp.deepwiki.com · repo yeggor/uefi_retool · page 4 IDA Pro Plugin · fetched 2026-11-16 -->

# IDA Pro Plugin

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [ida_plugin/README.md](ida_plugin/README.md)
- [ida_plugin/uefi_analyser.py](ida_plugin/uefi_analyser.py)
- [requirements.txt](requirements.txt)

</details>



The IDA Pro Plugin provides interactive UEFI firmware analysis capabilities within the IDA Pro disassembler environment. This plugin enables both real-time analysis of individual UEFI modules and visualization of pre-analyzed firmware dependencies and protocols.

For information about the CLI tool that generates analysis data consumed by this plugin, see [CLI Tool](#3). For details about the analysis algorithms and protocols, see [Analysis Features](#5).

## Plugin Architecture

The IDA plugin is structured around a main plugin entry point that integrates with IDA Pro's plugin system and provides access to multiple analysis and visualization components.

### Plugin Entry Point Structure

```mermaid
graph TB
    subgraph "IDA Pro Environment"
        IDA_API["idaapi"]
        IDA_UTILS["idautils"] 
        IDA_MENU["IDA File Menu"]
        IDA_HOTKEY["Ctrl+Alt+U Hotkey"]
    end
    
    subgraph "Plugin Entry Point"
        PLUGIN_ENTRY["PLUGIN_ENTRY()"]
        UEFI_ANALYSER_PLUGIN["UefiAnalyserPlugin"]
        MENU_HANDLER["MenuHandler"]
    end
    
    subgraph "Plugin Methods"
        INIT["init()"]
        RUN["run()"]
        LOAD_JSON["load_json_log()"]
        ANALYSE_ALL["_analyse_all()"]
        SELECT_LOG["_select_log()"]
    end
    
    subgraph "UI Components"
        UI_INIT["ui.init_menu()"]
        PROT_EXPLORER["prot_explorer.run()"]
        DEP_BROWSER["dep_browser.run()"]
        DEP_GRAPH["dep_graph.run()"]
    end
    
    PLUGIN_ENTRY --> UEFI_ANALYSER_PLUGIN
    UEFI_ANALYSER_PLUGIN --> INIT
    UEFI_ANALYSER_PLUGIN --> RUN
    UEFI_ANALYSER_PLUGIN --> LOAD_JSON
    
    INIT --> UI_INIT
    RUN --> ANALYSE_ALL
    LOAD_JSON --> SELECT_LOG
    ANALYSE_ALL --> PROT_EXPLORER
    SELECT_LOG --> DEP_BROWSER
    SELECT_LOG --> DEP_GRAPH
    
    IDA_HOTKEY --> RUN
    IDA_MENU --> MENU_HANDLER
    MENU_HANDLER --> LOAD_JSON
    
    UI_INIT --> IDA_API
    PROT_EXPLORER --> IDA_API
    DEP_BROWSER --> IDA_API
    DEP_GRAPH --> IDA_API
```

Sources: [ida_plugin/uefi_analyser.py:1-102]()

### Core Plugin Class Implementation

The plugin implements IDA Pro's standard plugin interface through the `UefiAnalyserPlugin` class, which inherits from `idaapi.plugin_t`. The plugin registers with specific flags and provides both hotkey and menu-based access.

```mermaid
graph TB
    subgraph "Plugin Registration"
        PLUGIN_FLAGS["flags = PLUGIN_MOD | PLUGIN_PROC | PLUGIN_FIX"]
        WANTED_NAME["wanted_name = 'UEFI_RETool'"]
        WANTED_HOTKEY["wanted_hotkey = 'Ctrl+Alt+U'"]
    end
    
    subgraph "Plugin Lifecycle"
        INIT_METHOD["init()"]
        RUN_METHOD["run(arg)"]
        TERM_METHOD["term()"]
    end
    
    subgraph "Plugin State"
        LAST_DIRECTORY["_last_directory"]
        MENU_HANDLER_INSTANCE["MenuHandler instance"]
    end
    
    subgraph "Error Handling"
        EXCEPTION_CATCH["Exception handling with traceback"]
        ERROR_PRINT["Print error messages with plugin name"]
    end
    
    PLUGIN_FLAGS --> INIT_METHOD
    WANTED_NAME --> INIT_METHOD
    WANTED_HOTKEY --> INIT_METHOD
    
    INIT_METHOD --> LAST_DIRECTORY
    INIT_METHOD --> MENU_HANDLER_INSTANCE
    
    RUN_METHOD --> EXCEPTION_CATCH
    EXCEPTION_CATCH --> ERROR_PRINT
```

Sources: [ida_plugin/uefi_analyser.py:18-41](), [ida_plugin/uefi_analyser.py:76-93]()

## Plugin Operation Modes

The plugin operates in two distinct modes: interactive analysis of the currently loaded module and visualization of pre-analyzed firmware data from JSON logs.

### Interactive Analysis Mode

When triggered via hotkey (`Ctrl+Alt+U`) or the plugins menu, the plugin performs real-time analysis of the currently loaded UEFI module in IDA Pro.

```mermaid
flowchart TD
    HOTKEY["Ctrl+Alt+U Pressed"]
    RUN_METHOD["run(arg)"]
    ANALYSE_ALL["_analyse_all()"]
    PROT_EXPLORER_RUN["prot_explorer.run()"]
    
    subgraph "Protocol Explorer Analysis"
        PROTOCOL_DETECTION["Protocol GUID Detection"]
        BOOT_SERVICES["Boot Services Analysis"]
        CODE_ANNOTATION["Code Comments & Naming"]
        UI_DISPLAY["Protocol Explorer Window"]
    end
    
    HOTKEY --> RUN_METHOD
    RUN_METHOD --> ANALYSE_ALL
    ANALYSE_ALL --> PROT_EXPLORER_RUN
    PROT_EXPLORER_RUN --> PROTOCOL_DETECTION
    PROT_EXPLORER_RUN --> BOOT_SERVICES
    PROT_EXPLORER_RUN --> CODE_ANNOTATION
    PROT_EXPLORER_RUN --> UI_DISPLAY
```

Sources: [ida_plugin/uefi_analyser.py:31-37](), [ida_plugin/uefi_analyser.py:71-73]()

### JSON Log Visualization Mode

When accessed through the File menu, the plugin loads pre-analyzed firmware data from JSON log files generated by the CLI tool.

```mermaid
flowchart TD
    FILE_MENU["File Menu -> uefi_retool..."]
    MENU_HANDLER["MenuHandler.activate()"]
    LOAD_JSON_LOG["load_json_log()"]
    SELECT_LOG["_select_log()"]
    FILE_DIALOG["QtWidgets.QFileDialog"]
    
    subgraph "JSON Processing"
        DEP_BROWSER_RUN["dep_browser.run(log_name)"]
        DEP_GRAPH_RUN["dep_graph.run(log_name)"]
    end
    
    subgraph "Visualization Components"
        DEPENDENCY_BROWSER["Dependency Browser Window"]
        DEPENDENCY_GRAPH["Dependency Graph Visualization"]
    end
    
    FILE_MENU --> MENU_HANDLER
    MENU_HANDLER --> LOAD_JSON_LOG
    LOAD_JSON_LOG --> SELECT_LOG
    SELECT_LOG --> FILE_DIALOG
    FILE_DIALOG --> DEP_BROWSER_RUN
    FILE_DIALOG --> DEP_GRAPH_RUN
    
    DEP_BROWSER_RUN --> DEPENDENCY_BROWSER
    DEP_GRAPH_RUN --> DEPENDENCY_GRAPH
```

Sources: [ida_plugin/uefi_analyser.py:42-47](), [ida_plugin/uefi_analyser.py:49-64](), [ida_plugin/uefi_analyser.py:81-87]()

## Plugin Component Integration

The plugin integrates multiple specialized components for different aspects of UEFI analysis, each imported from the `uefi_analyser` package.

| Component | Module | Purpose | Trigger |
|-----------|--------|---------|---------|
| Protocol Explorer | `prot_explorer` | Interactive protocol analysis of current module | Hotkey or Plugins menu |
| Dependency Browser | `dep_browser` | Tabular view of firmware dependencies | JSON log loading |
| Dependency Graph | `dep_graph` | Visual graph of module relationships | JSON log loading |
| UI Integration | `ui` | Menu system integration | Plugin initialization |

### Component Import Structure

```mermaid
graph LR
    subgraph "Main Plugin File"
        UEFI_ANALYSER_PY["uefi_analyser.py"]
    end
    
    subgraph "Imported Components"
        DEP_BROWSER_MOD["dep_browser"]
        DEP_GRAPH_MOD["dep_graph"] 
        PROT_EXPLORER_MOD["prot_explorer"]
        UI_MOD["ui"]
    end
    
    subgraph "External Dependencies"
        IDAAPI["idaapi"]
        IDAUTILS["idautils"]
        PYQT5["PyQt5.QtWidgets"]
    end
    
    UEFI_ANALYSER_PY --> DEP_BROWSER_MOD
    UEFI_ANALYSER_PY --> DEP_GRAPH_MOD
    UEFI_ANALYSER_PY --> PROT_EXPLORER_MOD
    UEFI_ANALYSER_PY --> UI_MOD
    
    UEFI_ANALYSER_PY --> IDAAPI
    UEFI_ANALYSER_PY --> IDAUTILS
    UEFI_ANALYSER_PY --> PYQT5
```

Sources: [ida_plugin/uefi_analyser.py:3-9]()

## Installation and Usage

### Installation Process

The plugin installation requires copying the plugin files to IDA Pro's plugins directory as described in the project documentation.

**Required Files:**
- `uefi_analyser.py` - Main plugin entry point
- `uefi_analyser/` - Directory containing all plugin components

**Installation Location:** `%IDA_DIR%/plugins/`

### Usage Patterns

The plugin provides multiple access methods for different analysis workflows:

1. **Direct Analysis:** Press `Ctrl+Alt+U` or use `Edit` → `Plugins` → `UEFI analyser` for immediate analysis
2. **Dependency Analysis:** Use `File` → `uefi_retool...` to load JSON logs from CLI analysis
3. **Batch Workflow:** Generate logs with CLI tool using `get-info` command, then load results in IDA

Sources: [ida_plugin/README.md:9-13](), [ida_plugin/README.md:29-39](), [README.md:9-17]()

## Error Handling and Diagnostics

The plugin implements comprehensive error handling with detailed error reporting that includes the plugin name and full stack traces for debugging purposes.

```mermaid
graph TB
    subgraph "Error Sources"
        PLUGIN_INIT["Plugin Initialization"]
        RUN_EXECUTION["Analysis Execution"]
        JSON_LOADING["JSON Log Loading"]
        FILE_DIALOG["File Dialog Operations"]
    end
    
    subgraph "Error Handling"
        EXCEPTION_CATCH["try/except blocks"]
        TRACEBACK_IMPORT["import traceback"]
        ERROR_FORMAT["f'[{NAME} error] {str(err)}\\n{traceback.format_exc()}'"]
        PRINT_OUTPUT["print() to IDA console"]
    end
    
    PLUGIN_INIT --> EXCEPTION_CATCH
    RUN_EXECUTION --> EXCEPTION_CATCH
    JSON_LOADING --> EXCEPTION_CATCH
    FILE_DIALOG --> EXCEPTION_CATCH
    
    EXCEPTION_CATCH --> TRACEBACK_IMPORT
    TRACEBACK_IMPORT --> ERROR_FORMAT
    ERROR_FORMAT --> PRINT_OUTPUT
```

Sources: [ida_plugin/uefi_analyser.py:34-37](), [ida_plugin/uefi_analyser.py:60-61](), [ida_plugin/uefi_analyser.py:84-87](), [ida_plugin/uefi_analyser.py:98-101]()

---

