<!-- source: DeepWiki mcp.deepwiki.com · repo jmpews/Dobby · page 8 Plugin System · fetched 2026-11-16 -->

# Plugin System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.vscode/settings.json](.vscode/settings.json)
- [builtin-plugin/ImportTableReplace/dobby_import_replace.cc](builtin-plugin/ImportTableReplace/dobby_import_replace.cc)
- [builtin-plugin/ObjcRuntimeReplace/dobby_objc_message_hook.h](builtin-plugin/ObjcRuntimeReplace/dobby_objc_message_hook.h)
- [builtin-plugin/SupervisorCallMonitor/CMakeLists.txt](builtin-plugin/SupervisorCallMonitor/CMakeLists.txt)
- [builtin-plugin/SupervisorCallMonitor/mach_system_call_log_handler.cc](builtin-plugin/SupervisorCallMonitor/mach_system_call_log_handler.cc)
- [builtin-plugin/SupervisorCallMonitor/sensitive_api_monitor.cc](builtin-plugin/SupervisorCallMonitor/sensitive_api_monitor.cc)
- [builtin-plugin/SupervisorCallMonitor/supervisor_call_monitor.cc](builtin-plugin/SupervisorCallMonitor/supervisor_call_monitor.cc)
- [builtin-plugin/SupervisorCallMonitor/supervisor_call_monitor.h](builtin-plugin/SupervisorCallMonitor/supervisor_call_monitor.h)
- [builtin-plugin/SupervisorCallMonitor/system_call_log_handler.cc](builtin-plugin/SupervisorCallMonitor/system_call_log_handler.cc)
- [builtin-plugin/SymbolResolver/CMakeLists.txt](builtin-plugin/SymbolResolver/CMakeLists.txt)
- [builtin-plugin/SymbolResolver/macho/macho_ctx.cc](builtin-plugin/SymbolResolver/macho/macho_ctx.cc)
- [builtin-plugin/SymbolResolver/macho/macho_ctx.h](builtin-plugin/SymbolResolver/macho/macho_ctx.h)
- [builtin-plugin/SymbolResolver/pe/dobby_symbol_resolver.cc](builtin-plugin/SymbolResolver/pe/dobby_symbol_resolver.cc)
- [cmake/dobby.xcode.source.cmake](cmake/dobby.xcode.source.cmake)
- [tests/test_native.cpp](tests/test_native.cpp)

</details>



The Plugin System in Dobby provides a modular architecture that extends the core hooking functionality through specialized plugins. This system allows Dobby to separate concerns between its core interception mechanisms and additional capabilities such as symbol resolution, monitoring, and runtime manipulation.

This page documents the plugin architecture, built-in plugins, and how they integrate with the core framework. For information about the core architecture, see [Core Architecture](#2).

## Plugin Architecture

The Dobby Plugin System follows a registration-based architecture where plugins register handlers or replace functionality through well-defined interfaces. Plugins typically integrate directly with Dobby's core hooking engine while maintaining a clean separation of concerns.

```mermaid
graph TD
    A["Dobby Core"] --> B["Plugin System"]
    
    B --> C["Symbol Resolver Plugin"]
    B --> D["Import Table Replace Plugin"]
    B --> E["SupervisorCall Monitor"]
    B --> F["ObjcRuntime Replace"]
    
    C --> G["Platform-specific Symbol Resolution"]
    C --> G1["Mach-O Symbols"]
    C --> G2["ELF Symbols"]
    C --> G3["PE Symbols"]
    
    D --> H["Import Table Modification"]
    E --> I["System/Mach Call Monitoring"]
    F --> J["Objective-C Method Swizzling"]
    
    A --> K["InterceptRouting"]
    A --> L["TrampolineBridge"]
    A --> M["InstructionRelocation"]
```

Sources: [builtin-plugin/SupervisorCallMonitor/supervisor_call_monitor.cc:8-40](), [builtin-plugin/SymbolResolver/CMakeLists.txt:1-53]()

## Built-in Plugins

Dobby includes several built-in plugins that extend its core functionality:

### Symbol Resolver Plugin

The Symbol Resolver plugin provides platform-specific symbol resolution across different executable formats:

- Mach-O resolver for Darwin platforms (macOS/iOS)
- ELF resolver for Linux/Android
- PE resolver for Windows

This plugin enables Dobby to locate function addresses by symbol name, which is crucial for hooking based on function names rather than addresses.

```mermaid
graph TB
    A["DobbySymbolResolver()"] --> B{"Platform Check"}
    B -->|"Darwin"| C["Mach-O Symbol Resolution"]
    B -->|"Linux/Android"| D["ELF Symbol Resolution"]
    B -->|"Windows"| E["PE Symbol Resolution"]
    
    C --> F["macho_ctx_t"]
    C --> G["symbol_resolve_options()"]
    
    D --> H["dlsym() + ELF Internal"]
    
    E --> I["LoadLibraryEx + GetProcAddress"]
    
    F --> J["iterate_symbol_table()"]
    F --> K["iterate_exported_symbol()"]
```

Sources: [builtin-plugin/SymbolResolver/macho/macho_ctx.cc:385-419](), [builtin-plugin/SymbolResolver/pe/dobby_symbol_resolver.cc:16-26]()

The Symbol Resolver plugin follows a platform-based architecture where symbol resolution strategies are implemented for each supported executable format. The main entry point is `DobbySymbolResolver()`, which branches to the appropriate platform-specific implementation.

### Import Table Replace Plugin

This plugin enables the modification of import tables in binary executables, allowing for the redirection of imported functions to custom implementations.

```mermaid
sequenceDiagram
    participant App as Application
    participant Dobby as DobbyImportTableReplace
    participant ImageFinder as Process Module Enumeration
    participant GOT as GOT Resolution
    
    App->>Dobby: DobbyImportTableReplace(image, symbol, fake_func, orig_func_ptr)
    Dobby->>ImageFinder: Find matching module
    ImageFinder-->>Dobby: Return module info
    Dobby->>GOT: get_global_offset_table_stub()
    GOT-->>Dobby: Return GOT stub location
    Dobby->>Dobby: Save original function pointer
    Dobby->>Dobby: Replace with fake function
    Dobby-->>App: Return success
```

Sources: [builtin-plugin/ImportTableReplace/dobby_import_replace.cc:146-192]()

The Import Table Replace plugin allows for hooking at the dynamic linking level, which can be more efficient than instruction patching in some cases. It specifically targets the Global Offset Table (GOT) on platforms like iOS/macOS to redirect function calls.

### SupervisorCall Monitor

The SupervisorCall Monitor plugin provides mechanisms to monitor and intercept system calls and Mach calls on Darwin systems. It registers handlers that are triggered when specific system calls occur.

```mermaid
graph TD
    A["supervisor_call_monitor_init()"] --> B["Setup"]
    B --> C["Create Logger"]
    B --> D["Enable Near Trampoline"]
    
    E["supervisor_call_monitor_register_handler()"] --> F["Register Callback"]
    F --> G["Add to g_supervisor_call_handlers"]
    
    H["supervisor_call_monitor_register_svc()"] --> I["Register SVC Address"]
    I --> J["DobbyInstrument()"]
    
    K["syscall_log_handler()/mach_syscall_log_handler()"] --> L["Process SVC"]
    L --> M["Log Call Information"]
```

Sources: [builtin-plugin/SupervisorCallMonitor/supervisor_call_monitor.cc:95-139](), [builtin-plugin/SupervisorCallMonitor/system_call_log_handler.cc:76-98]()

The SupervisorCall Monitor plugin includes specific handlers for different types of supervisor calls:

1. **System Call Monitor**: Logs standard system calls
2. **Mach System Call Monitor**: Logs Mach-specific system calls
3. **Sensitive API Monitor**: Monitors and potentially modifies sensitive API calls (e.g., ptrace)

### ObjcRuntime Replace

This plugin provides functionality to hook Objective-C methods by intercepting the message dispatch system. It's particularly useful for iOS/macOS applications.

```mermaid
graph TD
    A["DobbyHookMessageEx()"] --> B["Resolve Method Implementation"]
    B --> C["Hook Method"]
    
    D["install_objc_hook_name Macro"] --> E["Generate Hooking Code"]
    E --> F["Define fake_METHOD"]
    E --> G["Store orig_METHOD"]
    E --> H["Register Hook"]
```

Sources: [builtin-plugin/ObjcRuntimeReplace/dobby_objc_message_hook.h:10-14]()

The ObjcRuntime Replace plugin provides a simplified interface for hooking Objective-C methods through the `DobbyHookMessageEx()` function and the `install_objc_hook_name` macro.

## Plugin Registration

Plugins in Dobby follow a handler registration pattern, where plugins register callbacks that are triggered when specific events occur. This is exemplified by the SupervisorCall Monitor plugin:

```mermaid
sequenceDiagram
    participant App as Application
    participant Monitor as SupervisorCallMonitor
    participant Dobby as Dobby Core
    participant Handlers as Handler Vector
    
    App->>Monitor: supervisor_call_monitor_register_handler(handler)
    Monitor->>Handlers: Push handler to g_supervisor_call_handlers
    
    App->>Monitor: supervisor_call_monitor_register_svc(addr)
    Monitor->>Dobby: DobbyInstrument(addr, common_handler)
    
    Dobby->>Monitor: common_supervisor_call_monitor_handler()
    Monitor->>Handlers: Iterate handlers
    Handlers->>Handlers: Call each handler
```

Sources: [builtin-plugin/SupervisorCallMonitor/supervisor_call_monitor.cc:8-40](), [builtin-plugin/SupervisorCallMonitor/supervisor_call_monitor.h:10-24]()

The registration process typically involves:

1. Initializing the plugin system
2. Registering specific handlers or replacements
3. Setting up the necessary hooks via Dobby's core API (`DobbyHook`, `DobbyInstrument`, etc.)

## Plugin Integration Example

The following table illustrates how the different plugins integrate with Dobby's core:

| Plugin | Integration Method | Core API Used | Example Usage |
|--------|-------------------|--------------|--------------|
| Symbol Resolver | Public API: `DobbySymbolResolver` | N/A (Used by core) | `void *addr = DobbySymbolResolver("libsystem.dylib", "open");` |
| Import Table Replace | Public API: `DobbyImportTableReplace` | Memory modification | `DobbyImportTableReplace("libtest.dylib", "open", fake_open, &orig_open);` |
| SupervisorCall Monitor | Registration: `supervisor_call_monitor_register_handler` | `DobbyInstrument` | `supervisor_call_monitor_register_syscall_call_log_handler();` |
| ObjcRuntime Replace | Public API: `DobbyHookMessageEx` | `DobbyHook` | `DobbyHookMessageEx("NSString", "stringWithUTF8String:", fake_impl, &orig_impl);` |

Sources: [tests/test_native.cpp:10-73](), [builtin-plugin/SupervisorCallMonitor/system_call_log_handler.cc:95-98]()

## Plugin File Structure

The built-in plugins in Dobby are organized in the `builtin-plugin` directory with each plugin having its own subdirectory:

```mermaid
graph TD
    A["builtin-plugin/"] --> B["SymbolResolver/"]
    A --> C["ImportTableReplace/"]
    A --> D["SupervisorCallMonitor/"]
    A --> E["ObjcRuntimeReplace/"]
    
    B --> B1["macho/"]
    B --> B2["elf/"]
    B --> B3["pe/"]
    
    D --> D1["supervisor_call_monitor.cc"]
    D --> D2["system_call_log_handler.cc"]
    D --> D3["mach_system_call_log_handler.cc"]
    D --> D4["sensitive_api_monitor.cc"]
```

Sources: [builtin-plugin/SymbolResolver/CMakeLists.txt:11-46](), [builtin-plugin/SupervisorCallMonitor/CMakeLists.txt:1-24]()

Each plugin's CMakeLists.txt file defines the compilation units and dependencies required for that specific plugin. Plugins can be conditionally included based on the target platform and build configuration.

## Conclusion

The Plugin System in Dobby provides a modular approach to extending the core hooking functionality. The built-in plugins cover essential capabilities like symbol resolution, import table manipulation, system call monitoring, and Objective-C method swizzling. The registration-based architecture allows for a clean separation of concerns between the core hooking engine and extended functionality.

For developers looking to extend Dobby, the existing plugins provide patterns that can be followed to implement custom functionality while maintaining integration with the core framework.

---

