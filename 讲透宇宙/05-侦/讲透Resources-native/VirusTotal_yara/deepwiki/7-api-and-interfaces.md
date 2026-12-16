<!-- source: DeepWiki mcp.deepwiki.com · repo VirusTotal/yara · page 7 API and Interfaces · fetched 2026-11-16 -->

# API and Interfaces

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [cli/yara.c](cli/yara.c)
- [cli/yarac.c](cli/yarac.c)
- [docs/Makefile](docs/Makefile)
- [docs/capi.rst](docs/capi.rst)
- [docs/commandline.rst](docs/commandline.rst)
- [docs/index.rst](docs/index.rst)
- [docs/make.bat](docs/make.bat)
- [docs/modules.rst](docs/modules.rst)
- [docs/writingmodules.rst](docs/writingmodules.rst)
- [docs/writingrules.rst](docs/writingrules.rst)
- [docs/yarapython.rst](docs/yarapython.rst)
- [yara.man](yara.man)

</details>



This document provides an overview of the various ways to interact with YARA, including its application programming interfaces (APIs) and command-line tools. YARA offers multiple interfaces to accommodate different usage scenarios, from scripting and integration into other applications to direct command-line usage.

For detailed information about the C API, see [C API](#7.1). For in-depth documentation of command-line tools, refer to [Command Line Tools](#7.2).

## Overview of YARA's APIs and Interfaces

YARA provides several interfaces that allow users to leverage its pattern matching capabilities:

```mermaid
flowchart TD
    subgraph "End User Interfaces"
        CLI["Command Line Tools<br>(yara, yarac)"]
        PythonAPI["Python API<br>(yara-python)"]
    end
    
    subgraph "Core API"
        CAPI["C API<br>(libyara)"]
    end
    
    subgraph "Scanning Targets"
        Files["Files"]
        Memory["Process Memory"]
        Data["In-memory Data"]
    end
    
    CLI --> CAPI
    PythonAPI --> CAPI
    CAPI --> Files
    CAPI --> Memory
    CAPI --> Data
    
    ModSys["Module System"] --> CAPI
```

Sources: [docs/index.rst](), [docs/capi.rst](), [docs/yarapython.rst](), [docs/commandline.rst]()

## C API (libyara)

The C API is the foundation of YARA, providing core functionality through the `libyara` library. This API allows you to integrate YARA's capabilities directly into C/C++ applications.

```mermaid
sequenceDiagram
    participant App as "Application"
    participant LY as "libyara API"
    participant Rules as "Rules"
    participant Target as "Scan Target"
    
    App->>LY: yr_initialize()
    App->>LY: yr_compiler_create()
    App->>LY: yr_compiler_add_string/file()
    LY->>Rules: Compile Rules
    App->>LY: yr_compiler_get_rules()
    LY-->>App: YR_RULES*
    App->>LY: yr_rules_scan_file/mem/proc()
    LY->>Target: Scan
    LY-->>App: Callback invocation
    App->>LY: yr_rules_destroy()
    App->>LY: yr_finalize()
```

Sources: [docs/capi.rst:9-21](), [docs/capi.rst:23-120](), [docs/capi.rst:198-276]()

The typical workflow with the C API involves:

1. **Initialization**: Call `yr_initialize()` to set up the library
2. **Rule Compilation**: Create a compiler, add rules, and compile them
3. **Scanning**: Use compiled rules to scan files, memory, or processes
4. **Processing Results**: Through callbacks
5. **Cleanup**: Free resources and finalize the library

For a comprehensive reference of the C API functions and data structures, see [C API](#7.1).

## Python API (yara-python)

The Python API provides a Python-friendly interface to YARA through the `yara-python` module. This is often the most convenient way to integrate YARA into Python applications or scripts.

```mermaid
sequenceDiagram
    participant PyApp as "Python Application"
    participant PyAPI as "yara-python"
    participant Target as "Scan Target"
    
    PyApp->>PyAPI: import yara
    PyApp->>PyAPI: yara.compile(filepath/source/file)
    PyAPI-->>PyApp: Rules object
    PyApp->>PyAPI: rules.match(filepath/pid/data)
    PyAPI->>Target: Scan
    PyAPI-->>PyApp: Match results
    Note over PyApp,PyAPI: Optional: Save compiled rules
    PyApp->>PyAPI: rules.save(filepath)
```

Sources: [docs/yarapython.rst:9-40](), [docs/yarapython.rst:171-196]()

### Key Components of the Python API

| Component | Description | Example |
|-----------|-------------|---------|
| `yara.compile()` | Compiles YARA rules from files, strings, or file objects | `rules = yara.compile('/path/to/rules')` |
| `yara.load()` | Loads pre-compiled rules | `rules = yara.load('/path/to/compiled')` |
| `rules.match()` | Scans a file, process, or data with compiled rules | `matches = rules.match('/path/to/file')` |
| `rules.save()` | Saves compiled rules to a file | `rules.save('/path/to/save')` |
| `yara.set_config()` | Sets configuration options | `yara.set_config(stack_size=65536)` |

Sources: [docs/yarapython.rst:361-421]()

### Python API Callbacks

The Python API supports several callback mechanisms:

1. **Match Callbacks**: Process each rule match during scanning
2. **Module Callbacks**: Receive information from imported modules
3. **Warning Callbacks**: Handle warnings like too many matches
4. **Console Callbacks**: Handle log messages from the console module

```python
def match_callback(data):
    print(data)
    return yara.CALLBACK_CONTINUE

matches = rules.match('/path/to/file', callback=match_callback)
```

Sources: [docs/yarapython.rst:214-304]()

## Command-line Tools

YARA provides two main command-line tools:

```mermaid
flowchart LR
    subgraph "Command Line Tools"
        yara["yara<br>(Scanner)"]
        yarac["yarac<br>(Compiler)"]
    end
    
    Rules["Rules Source<br>(.yar files)"] --> yarac
    yarac --> CompiledRules["Compiled Rules<br>(.yarc files)"]
    CompiledRules --> yara
    Rules --> yara
    Files["Files/Directories/PIDs"] --> yara
    yara --> Results["Scan Results"]
```

Sources: [cli/yara.c](), [cli/yarac.c](), [docs/commandline.rst](), [yara.man]()

### yara

The `yara` tool is used to scan files, directories, or processes with YARA rules:

```
yara [OPTIONS] RULES_FILE TARGET
```

Key features:
- Scanning files, directories, or processes
- Multi-threading support for scanning directories
- Recursive directory scanning
- Various output formatting options
- Rule filtering by tags or identifiers
- External variable definition

Sources: [cli/yara.c:170-380](), [docs/commandline.rst:9-46]()

### yarac

The `yarac` tool compiles YARA rules into a binary format for faster loading:

```
yarac [OPTIONS] SOURCE_FILE OUTPUT_FILE
```

Compiling rules with `yarac` provides:
- Faster loading of rules
- Validation of rule syntax at compile time
- Option to define external variables

Sources: [cli/yarac.c:76-129](), [docs/commandline.rst:23-32]()

For a comprehensive list of options and examples for both tools, see [Command Line Tools](#7.2).

## Module System

YARA can be extended through modules that provide additional functionality for rules. Modules can define data structures and functions that can be used in YARA rules.

```mermaid
flowchart TD
    subgraph "YARA Rule"
        Import["import \"module\""]
        Usage["module.function()"]
    end
    
    subgraph "Module System"
        ModuleInterface["Module Interface"]
        
        subgraph "Built-in Modules"
            PE["PE Module"]
            ELF["ELF Module"]
            Hash["Hash Module"]
            Magic["Magic Module"]
            Time["Time Module"]
            Math["Math Module"]
            Dotnet["Dotnet Module"]
            String["String Module"]
            Console["Console Module"]
        end
    end
    
    Import --> ModuleInterface
    ModuleInterface --> PE
    ModuleInterface --> ELF
    ModuleInterface --> Hash
    ModuleInterface --> Magic
    ModuleInterface --> Time
    ModuleInterface --> Math
    ModuleInterface --> Dotnet
    ModuleInterface --> String
    ModuleInterface --> Console
    
    PE --> Usage
    ELF --> Usage
    Hash --> Usage
    Magic --> Usage
    Time --> Usage
    Math --> Usage
    Dotnet --> Usage
    String --> Usage
    Console --> Usage
```

Sources: [docs/modules.rst](), [docs/writingmodules.rst:7-16]()

### Built-in Modules

YARA includes several built-in modules:

| Module | Description |
|--------|-------------|
| PE | Parsing and analysis of Portable Executable files |
| ELF | Parsing and analysis of ELF files |
| Cuckoo | Integration with Cuckoo Sandbox analysis results |
| Magic | File type identification based on magic numbers |
| Hash | Cryptographic hash calculation |
| Math | Mathematical operations |
| Dotnet | Parsing and analysis of .NET assemblies |
| Time | Time-related functions |
| Console | Logging to console during scanning |
| String | String manipulation functions |

Sources: [docs/modules.rst:12-25]()

### Custom Module Development

YARA allows the development of custom modules to extend its functionality. Modules are written in C and built into YARA during compilation.

The key components of a YARA module include:

1. **Declaration Section**: Defines variables, structures, and functions available to rules
2. **Module Lifecycle Functions**:
   - `module_initialize`: Called during YARA initialization
   - `module_finalize`: Called during YARA finalization
   - `module_load`: Called when scanning a file
   - `module_unload`: Called after scanning a file

For detailed information on writing custom modules, refer to [Writing your own modules](http://yara.readthedocs.io/en/latest/writingmodules.html).

Sources: [docs/writingmodules.rst:17-245](), [docs/writingmodules.rst:486-512]()

## Integration Patterns

### C API Integration

```mermaid
sequenceDiagram
    participant App as "Application"
    participant YARA as "YARA C API"
    
    App->>YARA: Initialize YARA (yr_initialize)
    App->>YARA: Create compiler (yr_compiler_create)
    App->>YARA: Add rules (yr_compiler_add_string/file)
    App->>YARA: Get compiled rules (yr_compiler_get_rules)
    App->>YARA: Scan target (yr_rules_scan_file/mem/proc)
    YARA-->>App: Callback with match results
    App->>YARA: Clean up resources (yr_rules_destroy)
    App->>YARA: Finalize YARA (yr_finalize)
```

Sources: [docs/capi.rst:9-21](), [docs/capi.rst:23-120](), [docs/capi.rst:198-276]()

### Python API Integration

```mermaid
sequenceDiagram
    participant PyApp as "Python Application"
    participant YARA as "YARA Python API"
    
    PyApp->>YARA: Import module (import yara)
    PyApp->>YARA: Compile rules (yara.compile)
    PyApp->>YARA: Match targets (rules.match)
    YARA-->>PyApp: Return match results
    Note over PyApp,YARA: Optional callback processing
    PyApp->>YARA: (Optional) Save compiled rules (rules.save)
```

Sources: [docs/yarapython.rst:9-40](), [docs/yarapython.rst:171-196]()

## Best Practices

### Performance Optimization

1. **Compile rules once, use them multiple times**
   - In C: Get rules with `yr_compiler_get_rules()` and reuse them
   - In Python: Use `rules.save()` and `yara.load()`
   - In CLI: Use `yarac` to compile rules before scanning

2. **Use scanner objects in multi-threaded environments**
   - Create a scanner with `yr_scanner_create()`
   - Set external variables with `yr_scanner_define_*_variable()`
   - Share the same `YR_RULES` across scanners

3. **Configure optimal stack and string limits**
   - In C: Use `yr_set_configuration_uint32()`
   - In Python: Use `yara.set_config()`
   - In CLI: Use `--stack-size` and `--max-strings-per-rule` options

Sources: [docs/capi.rst:326-348](), [docs/yarapython.rst:334-358]()

### Memory Management

1. **Always destroy resources when finished**
   - Call `yr_rules_destroy()` for each `YR_RULES` instance
   - Call `yr_compiler_destroy()` for each `YR_COMPILER` instance
   - Call `yr_finalize()` at program termination

2. **Use fast scan mode when appropriate**
   - Set `SCAN_FLAGS_FAST_MODE` in C API
   - Use `fast=True` in Python API
   - Use `-f` option in command-line

Sources: [docs/capi.rst:303-316]()

### External Variable Handling

1. **Define variables at compile time when possible**
   - In C: Use `yr_compiler_define_*_variable()`
   - In Python: Use `externals` parameter in `yara.compile()`
   - In CLI: Use `-d` option

2. **Override variables at scan time when needed**
   - In C: Use `yr_rules_define_*_variable()`
   - In Python: Use `externals` parameter in `rules.match()`
   - With scanner: Use `yr_scanner_define_*_variable()`

Sources: [docs/capi.rst:121-135](), [docs/yarapython.rst:109-120]()

## Summary

YARA provides a range of APIs and interfaces to suit different use cases:

- **C API**: For deep integration into C/C++ applications
- **Python API**: For scripting and integration with Python applications
- **Command-line Tools**: For direct use from the terminal
- **Module System**: For extending YARA's functionality

Each interface provides access to YARA's powerful pattern matching capabilities while catering to different integration needs and programming environments.

---

