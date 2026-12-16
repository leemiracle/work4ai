<!-- source: DeepWiki mcp.deepwiki.com · repo nccgroup/house · page 5 Scripting System · fetched 2026-11-16 -->

# Scripting System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [houseUtil.py](houseUtil.py)
- [scripts/enum/enum_skl.js](scripts/enum/enum_skl.js)
- [scripts/enum/env.js](scripts/enum/env.js)
- [scripts/hook/hook_dyload_frag.js](scripts/hook/hook_dyload_frag.js)

</details>



This document covers House's JavaScript template system, script generation pipeline, and Frida instrumentation capabilities. The scripting system is responsible for generating dynamic analysis scripts that are injected into target Android applications to perform hooking, enumeration, monitoring, and interception tasks.

For information about how scripts are loaded and executed in the target process, see [Core Components](#4). For details on using the scripting features through the web interface, see [User Interface Guide](#6).

## Script Types Overview

House supports several categories of JavaScript instrumentation scripts, each serving different analysis purposes:

| Script Type | Purpose | Template Location | Cache Location |
|-------------|---------|-------------------|----------------|
| Hook Scripts | Method hooking and tracing | `scripts/hook/` | `cache/current/hook_script.js` |
| Enumeration Scripts | Class/method discovery | `scripts/enum/` | `cache/current/enum_script.js` |
| Environment Scripts | Application context gathering | `scripts/enum/env.js` | `cache/current/env_script.js` |
| Monitor Scripts | API call monitoring | `scripts/monitor/` | `cache/current/monitor_script.js` |
| Intercept Scripts | Interactive function interception | `scripts/intercept/` | `cache/current/intercept_script.js` |
| Preload Scripts | Early instrumentation | `scripts/misc/` | `cache/current/preload_script.js` |

### Script Generation Architecture

```mermaid
graph TD
    A["User Request"] --> B["houseUtil.prepare_script_fragment()"]
    A --> C["houseUtil.build_hook_script()"]
    A --> D["houseUtil.build_enum_script()"]
    A --> E["houseUtil.build_monitor_script()"]
    
    B --> F["Template Selection"]
    C --> F
    D --> F
    E --> F
    
    F --> G["scripts/hook/hook_frag.js"]
    F --> H["scripts/enum/enum_skl.js"]
    F --> I["scripts/monitor/monitor_frag.js"]
    F --> J["scripts/intercept/intercept.js"]
    
    G --> K["render() Jinja2 Processing"]
    H --> K
    I --> K
    J --> K
    
    K --> L["Generated JavaScript"]
    L --> M["cache_script()"]
    M --> N["cache/current/*.js"]
    
    N --> O["Frida Script Loading"]
    O --> P["Target Android Process"]
```

Sources: [houseUtil.py:461-499](), [houseUtil.py:574-612](), [houseUtil.py:661-703](), [houseUtil.py:153-176]()

## Template System

House uses Jinja2 templating to generate JavaScript code dynamically based on user configuration and target application characteristics.

### Core Template Rendering

The `render()` function provides the foundation for all script generation:

```mermaid
graph LR
    A["Template Path"] --> B["render()"]
    C["Context Dictionary"] --> B
    B --> D["jinja2.Environment"]
    D --> E["FileSystemLoader"]
    E --> F["get_template()"]
    F --> G["template.render()"]
    G --> H["Generated JavaScript"]
```

The render function accepts a template path and context dictionary, then uses Jinja2 to process template variables and generate final JavaScript code.

Sources: [houseUtil.py:461-465]()

### Template Context Variables

Different script types use specific context variables for template rendering:

| Script Type | Key Context Variables | Description |
|-------------|----------------------|-------------|
| Hook Scripts | `clazz_name`, `method_name`, `overloadIndex` | Target class and method information |
| Monitor Scripts | `monitor_type`, `instruction` | Monitoring category and custom instructions |
| Environment Scripts | `packageName` | Target application package name |
| Enumeration Scripts | `option`, `class_to_find`, `class_pattern` | Enumeration type and search criteria |
| Dynamic Loading Scripts | `dyload_path`, `dynamicHookOption` | Dynamic class loader path and options |

Sources: [houseUtil.py:470-479](), [houseUtil.py:503-510](), [houseUtil.py:698-700]()

## Enumeration Scripts

The enumeration system discovers classes, methods, and system information from the target application.

### Enumeration Template Structure

```mermaid
graph TD
    A["scripts/enum/enum_skl.js"] --> B["enumAllClasses()"]
    A --> C["enumClassLoaders()"]
    A --> D["enumDexClasses()"]
    A --> E["findClasses()"]
    A --> F["enumMethods()"]
    A --> G["enumLibSo()"]
    
    B --> H["Java.enumerateLoadedClassesSync()"]
    C --> I["Java.enumerateClassLoadersSync()"]
    D --> J["DexFile.entries()"]
    E --> K["Pattern Matching"]
    F --> L["getDeclaredMethods()"]
    G --> M["Module.enumerateExportsSync()"]
    
    H --> N["Class List Output"]
    I --> N
    J --> N
    K --> N
    L --> N
    M --> N
```

The enumeration template supports multiple discovery modes controlled by Jinja2 conditional blocks:

- `enumAllClasses`: Lists all loaded Java classes
- `enumClassLoaders`: Discovers available class loaders  
- `enumDexClasses`: Extracts classes from DEX files
- `findClasses`: Pattern-based class searching
- `enumClassMethods`: Method enumeration for specific classes
- `enumLibSo`: Native library export enumeration

Sources: [scripts/enum/enum_skl.js:2-71](), [scripts/enum/enum_skl.js:80-128]()

### Environment Information Gathering

The environment script collects application context data:

```mermaid
graph LR
    A["scripts/enum/env.js"] --> B["ActivityThread.currentApplication()"]
    B --> C["getApplicationContext()"]
    C --> D["Context Methods"]
    
    D --> E["getFilesDir()"]
    D --> F["getCacheDir()"] 
    D --> G["getExternalCacheDir()"]
    D --> H["getPackageCodePath()"]
    
    E --> I["Environment Data JSON"]
    F --> I
    G --> I
    H --> I
    
    I --> J["env_signature + JSON"]
    J --> K["send() to House"]
```

Sources: [scripts/enum/env.js:5-32]()

## Hook Script Generation

Hook scripts enable method interception and argument/return value logging.

### Hook Script Build Pipeline

```mermaid
graph TD
    A["build_hook_script()"] --> B["hooks_list Configuration"]
    B --> C["Script Type Classification"]
    
    C --> D["Native Hook (.so)"]
    C --> E["Dynamic Loading Hook"]
    C --> F["Standard Java Hook"]
    
    D --> G["prepare_native_script_fragment()"]
    E --> H["build_dyload_script()"]
    F --> I["prepare_script_fragment()"]
    
    G --> J["Native Hook Code"]
    H --> K["Dynamic Loading Code"]
    I --> L["Java Hook Code"]
    
    J --> M["Template Rendering"]
    K --> M
    L --> M
    
    M --> N["scripts/hook/hook_tpl.js"]
    N --> O["Final Hook Script"]
    O --> P["cache/current/hook_script.js"]
```

The hook script builder processes the `hooks_list` configuration and generates appropriate script fragments based on target type (native libraries, dynamic classes, or standard Java classes).

Sources: [houseUtil.py:574-612](), [houseUtil.py:468-499](), [houseUtil.py:522-534](), [houseUtil.py:536-555]()

### Dynamic Loading Hook System

House supports hooking dynamically loaded classes through specialized templates:

```mermaid
graph LR
    A["build_dyload_script()"] --> B["Dynamic Path Dictionary"]
    B --> C["Target Array Processing"]
    C --> D["prepare_script_fragment()"]
    D --> E["Hook Fragment Generation"]
    
    E --> F["scripts/hook/hook_dyload_frag.js"]
    F --> G["DexClassLoader Hook"]
    G --> H["Class Loader Enumeration"]
    H --> I["Java.ClassFactory.get()"]
    I --> J["Dynamic Hook Injection"]
```

The dynamic loading system handles three modes:
- `existing`: Hook existing class loader instances
- `new`: Intercept new class loading operations  
- Default: Enumerate and hook all matching loaders

Sources: [houseUtil.py:536-555](), [scripts/hook/hook_dyload_frag.js:1-57]()

## Monitor Scripts

Monitor scripts provide automated API call monitoring across different categories.

### Monitor Script Configuration

```mermaid
graph TD
    A["build_monitor_script()"] --> B["scripts/monitor/monitor_hook.json"]
    B --> C["Monitor Configuration Switches"]
    
    C --> D["SWITCH_FILEIO"]
    C --> E["SWITCH_HTTP"]
    C --> F["SWITCH_WEBVIEW"]
    C --> G["SWITCH_SQL"]
    C --> H["SWITCH_IPC"]
    C --> I["SWITCH_MISC"]
    
    D --> J{"Enabled?"}
    E --> J
    F --> J
    G --> J
    H --> J
    I --> J
    
    J -->|Yes| K["prepare_monitor_fragment()"]
    J -->|No| L["Skip"]
    
    K --> M["scripts/monitor/monitor_frag.js"]
    M --> N["scripts/monitor/monitor_tpl.js"]
    N --> O["Final Monitor Script"]
```

Monitor scripts are built by processing the monitor configuration switches and generating fragments for each enabled monitoring category.

Sources: [houseUtil.py:661-691](), [houseUtil.py:502-520]()

## Script Caching and Deployment

### Cache Management

```mermaid
graph LR
    A["cache_script()"] --> B["Script Type Detection"]
    
    B --> C["enum_cache"]
    B --> D["hooks_cache"]
    B --> E["monitor_cache"]
    B --> F["intercept_cache"]
    B --> G["preload_cache"]
    
    C --> H["cache/current/enum_script.js"]
    D --> I["cache/current/hook_script.js"]
    E --> J["cache/current/monitor_script.js"]
    F --> K["cache/current/intercept_script.js"]
    G --> L["cache/current/preload_script.js"]
```

Generated scripts are cached in the `cache/current/` directory with specific filenames based on script type.

Sources: [houseUtil.py:153-176]()

### Script Loading and Execution

```mermaid
sequenceDiagram
    participant HU as "houseUtil"
    participant FS as "Frida Session"
    participant TP as "Target Process"
    
    HU->>HU: "Generate Script"
    HU->>HU: "cache_script()"
    HU->>FS: "session.create_script()"
    FS->>FS: "script.on('message', onMessage)"
    FS->>FS: "script.load()"
    FS->>TP: "Inject JavaScript"
    TP-->>FS: "Runtime Messages"
    FS-->>HU: "onMessage() Callback"
    HU-->>HU: "Process & Forward Messages"
```

Scripts are loaded into the target process through Frida's session management, with message handling callbacks processing runtime output.

Sources: [houseUtil.py:823-866](), [houseUtil.py:317-459]()

## Configuration Integration

### Configuration File Processing

The scripting system integrates with House's configuration management through JSON files:

| Configuration File | Purpose | Key Fields |
|-------------------|---------|------------|
| `config/hook_conf.json` | Hook targets | `packagename`, `hooks_list` |
| `config/enum_conf.json` | Enumeration settings | `enum_option`, `class_pattern`, `class_to_find` |
| `config/monitor_conf.json` | Monitor switches | `SWITCH_FILEIO`, `SWITCH_HTTP`, etc. |
| `config/intercept_conf.json` | Intercept targets | `classname`, `methodname`, `overloadIndex` |
| `config/preload_conf.json` | Preload options | `PRELOAD_STETHO`, `PRELOAD_SSLSTRIP` |

The `update_conf()` function synchronizes in-memory state with configuration files, ensuring script generation uses current settings.

Sources: [houseUtil.py:117-142](), [houseUtil.py:31-53]()

---

