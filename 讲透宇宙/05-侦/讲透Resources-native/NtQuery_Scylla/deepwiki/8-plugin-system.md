<!-- source: DeepWiki mcp.deepwiki.com · repo NtQuery/Scylla · page 8 Plugin System · fetched 2026-11-16 -->

# Plugin System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Scylla/DllInjectionPlugin.cpp](Scylla/DllInjectionPlugin.cpp)
- [Scylla/PluginLoader.cpp](Scylla/PluginLoader.cpp)

</details>



The Plugin System provides extensibility to Scylla by allowing external DLLs to assist with import resolution. This system enables third-party developers to create specialized plugins that can resolve imports which Scylla's built-in analysis cannot handle automatically. The plugin system supports both native Scylla plugins and legacy ImpRec plugins through a wrapper mechanism.

For information about the core import resolution system that plugins extend, see [Import Address Table Management](#6).

## Plugin Architecture Overview

The plugin system consists of two main components: plugin discovery and loading (`PluginLoader`), and plugin execution through DLL injection (`DllInjectionPlugin`). Plugins operate by receiving unresolved import data from Scylla, processing it within the target process context, and returning resolved import information.

**Plugin Discovery and Loading Flow**
```mermaid
flowchart TD
    A["PluginLoader::findAllPlugins()"] --> B["buildSearchString()"]
    B --> C["searchForPlugin() Scylla Plugins"]
    C --> D["isValidDllFile()"]
    D --> E["getScyllaPluginName()"]
    E --> F["ScyllaPluginNameW/A Export"]
    
    A --> G["buildSearchStringImprecPlugins()"]
    G --> H["searchForPlugin() ImpRec Plugins"]  
    H --> I["isValidImprecPlugin()"]
    I --> J["Trace Export"]
    
    F --> K["scyllaPluginList"]
    J --> L["imprecPluginList"]
```

Sources: [Scylla/PluginLoader.cpp:27-63](), [Scylla/PluginLoader.cpp:152-207](), [Scylla/PluginLoader.cpp:247-276]()

## Plugin Discovery and Loading

The `PluginLoader` class handles discovery and validation of plugins from the filesystem. It maintains separate lists for Scylla and ImpRec plugins and performs validation to ensure plugins are compatible.

### Directory Structure

| Plugin Type | Directory | Wrapper Required |
|-------------|-----------|------------------|
| Scylla Plugins | `Plugins\` | No |
| ImpRec Plugins | `ImpRec_Plugins\` | Yes (`Imprec_Wrapper_DLL.dll`) |

The plugin loader searches for DLL files using the pattern `*.dll` in both directories [Scylla/PluginLoader.cpp:10-13](). 

### Plugin Validation

Each discovered DLL undergoes validation:

1. **File Size Check**: Files must be at least 200 bytes but not exceed 4GB [Scylla/PluginLoader.cpp:97-102]()
2. **PE Format Validation**: Uses `PeParser` to verify valid PE format and export directory [Scylla/PluginLoader.cpp:242-244]()
3. **Export Function Check**: Validates required export functions exist

**Plugin Validation Process**
```mermaid
flowchart LR
    A["DLL File"] --> B{"File Size\n200+ bytes?"}
    B -->|Yes| C["isValidDllFile()"]
    B -->|No| D["Reject"]
    
    C --> E{"Valid PE +\nExports?"}
    E -->|No| D
    E -->|Yes| F{"Plugin Type?"}
    
    F -->|Scylla| G["Check ScyllaPluginNameW/A"]
    F -->|ImpRec| H["Check Trace Export"]
    
    G --> I{"Export Found?"}
    H --> J{"Export Found?"}
    
    I -->|Yes| K["Add to scyllaPluginList"]
    I -->|No| D
    J -->|Yes| L["Add to imprecPluginList"]
    J -->|No| D
```

Sources: [Scylla/PluginLoader.cpp:112-137](), [Scylla/PluginLoader.cpp:240-244](), [Scylla/PluginLoader.cpp:247-276]()

## Plugin Types

### Scylla Plugins

Native Scylla plugins must export either `ScyllaPluginNameW` or `ScyllaPluginNameA` function to provide their display name [Scylla/PluginLoader.cpp:163-194](). These functions return wide character or ANSI strings respectively.

```cpp
typedef const WCHAR * (__cdecl * def_ScyllaPluginNameW)();
typedef const char * (__cdecl * def_ScyllaPluginNameA)();
```

### ImpRec Plugins

Legacy ImpRec plugins must export a `Trace` function [Scylla/PluginLoader.cpp:256-260](). These plugins are supported through a wrapper DLL mechanism that translates between ImpRec and Scylla plugin interfaces.

```cpp
typedef bool (__cdecl * def_Imprec_Trace)();
```

The wrapper DLL path is constructed as `ImpRec_Plugins\Imprec_Wrapper_DLL.dll` [Scylla/PluginLoader.cpp:286-288]().

## Plugin Injection and Communication

The `DllInjectionPlugin` class handles plugin execution by injecting the plugin DLL into the target process and establishing communication through shared memory.

### Communication Architecture

**Plugin Injection and Data Exchange**
```mermaid
flowchart TB
    subgraph "Scylla Process"
        A["DllInjectionPlugin::injectPlugin()"] 
        B["FILE_MAPPING_NAME\n'ScyllaPluginExchange'"]
        C["SCYLLA_EXCHANGE Structure"]
        D["UNRESOLVED_IMPORT Array"]
    end
    
    subgraph "Target Process"
        E["Injected Plugin DLL"]
        F["Plugin Logic"]
        G["Import Resolution"]
    end
    
    A --> B
    B --> C
    C --> D
    D --> H["dllInjection()"]
    H --> E
    E --> F
    F --> G
    G --> I["Update Shared Memory"]
    I --> B
    B --> J["handlePluginResults()"]
```

Sources: [Scylla/DllInjectionPlugin.cpp:10-69](), [Scylla/DllInjectionPlugin.cpp:112-139]()

### File Mapping Communication

Communication uses a named file mapping object `ScyllaPluginExchange` [Scylla/DllInjectionPlugin.cpp:4](). The mapping size is calculated as:

```
sizeof(SCYLLA_EXCHANGE) + sizeof(UNRESOLVED_IMPORT) + (numberOfUnresolvedImports * sizeof(UNRESOLVED_IMPORT))
```

## Data Exchange Format

### SCYLLA_EXCHANGE Structure

The main communication structure contains:

| Field | Purpose |
|-------|---------|
| `status` | Plugin execution status (initialized to 0xFF) |
| `imageBase` | Target process image base address |
| `imageSize` | Target process image size |
| `numberOfUnresolvedImports` | Count of unresolved imports |
| `offsetUnresolvedImportsArray` | Offset to import array (always `sizeof(SCYLLA_EXCHANGE)`) |

### UNRESOLVED_IMPORT Structure

Each unresolved import is represented by:

| Field | Purpose |
|-------|---------|
| `InvalidApiAddress` | Virtual address of unresolved API |
| `ImportTableAddressPointer` | Virtual address in import table |

The array is terminated with an entry containing zeros [Scylla/DllInjectionPlugin.cpp:221-222]().

**Data Population Process**
```mermaid
flowchart LR
    A["moduleList"] --> B["getNumberOfUnresolvedImports()"]
    B --> C["createFileMapping()"]
    C --> D["SCYLLA_EXCHANGE Header"]
    D --> E["addUnresolvedImports()"]
    E --> F["UNRESOLVED_IMPORT Array"]
    F --> G["Plugin Injection"]
```

Sources: [Scylla/DllInjectionPlugin.cpp:155-187](), [Scylla/DllInjectionPlugin.cpp:189-223]()

## Plugin Results Processing

After plugin execution, results are processed based on the status code returned in the `SCYLLA_EXCHANGE` structure.

### Status Codes

| Status | Constant | Meaning | Action |
|--------|----------|---------|--------|
| Success | `SCYLLA_STATUS_SUCCESS` | Plugin resolved imports successfully | Update imports |
| Unknown Error | `SCYLLA_STATUS_UNKNOWN_ERROR` | Plugin encountered error | Log error |
| Unsupported Protection | `SCYLLA_STATUS_UNSUPPORTED_PROTECTION` | Unknown protection detected | Update partial results |
| Import Resolving Failed | `SCYLLA_STATUS_IMPORT_RESOLVING_FAILED` | Import resolution failed | Update partial results |
| Mapping Failed | `SCYLLA_STATUS_MAPPING_FAILED` | File mapping failed | Log error |

### Import Update Process

When plugins successfully resolve imports, the `updateImportsWithPluginResult()` function updates the import module list [Scylla/DllInjectionPlugin.cpp:254-303]():

1. Iterates through unresolved imports in the result array
2. Validates resolved API addresses using `apiReader->isApiAddressValid()`
3. Retrieves API information using `apiReader->getApiByVirtualAddress()`
4. Updates `ImportThunk` properties: `valid`, `suspect`, `apiAddressVA`, `hint`, `ordinal`, `name`, `moduleName`
5. Updates module name if previously unknown (marked with `?`)

**Plugin Result Processing Flow**
```mermaid
flowchart TD
    A["Plugin Execution Complete"] --> B["MapViewOfFile()"]
    B --> C["handlePluginResults()"]
    C --> D{"Plugin Status?"}
    
    D -->|SUCCESS| E["updateImportsWithPluginResult()"]
    D -->|UNKNOWN_ERROR| F["Log Error"]
    D -->|UNSUPPORTED_PROTECTION| E
    D -->|IMPORT_RESOLVING_FAILED| E
    D -->|MAPPING_FAILED| F
    
    E --> G["Validate API Addresses"]
    G --> H["Update ImportThunk Data"]
    H --> I["Update Module Names"]
```

Sources: [Scylla/DllInjectionPlugin.cpp:225-252](), [Scylla/DllInjectionPlugin.cpp:254-303]()

---

