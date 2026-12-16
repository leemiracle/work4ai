<!-- source: DeepWiki mcp.deepwiki.com · repo tklengyel/drakvuf · page 4 Plugin System · fetched 2026-11-16 -->

# Plugin System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [configure.ac](configure.ac)
- [meson.build](meson.build)
- [meson_options.txt](meson_options.txt)
- [src/main.cpp](src/main.cpp)
- [src/plugins/Makefile.am](src/plugins/Makefile.am)
- [src/plugins/meson.build](src/plugins/meson.build)
- [src/plugins/plugins.cpp](src/plugins/plugins.cpp)
- [src/plugins/plugins.h](src/plugins/plugins.h)
- [src/plugins/syscalls/check.cpp](src/plugins/syscalls/check.cpp)
- [src/plugins/syscalls/linux.cpp](src/plugins/syscalls/linux.cpp)
- [src/plugins/syscalls/linux.h](src/plugins/syscalls/linux.h)
- [src/plugins/syscalls/private.h](src/plugins/syscalls/private.h)
- [src/plugins/syscalls/private_2.h](src/plugins/syscalls/private_2.h)
- [src/plugins/syscalls/syscalls.cpp](src/plugins/syscalls/syscalls.cpp)
- [src/plugins/syscalls/syscalls.h](src/plugins/syscalls/syscalls.h)
- [src/plugins/syscalls/win.cpp](src/plugins/syscalls/win.cpp)
- [src/plugins/syscalls/win.h](src/plugins/syscalls/win.h)

</details>



The DRAKVUF Plugin System provides an extensible framework that allows the core DRAKVUF engine to be enhanced with specialized monitoring and analysis capabilities. Plugins are modular components that can register hooks for specific system events and perform custom analysis when those events are triggered. The plugin architecture makes it easy to add new analysis capabilities without modifying the core DRAKVUF code.

For information about creating custom plugins, see [Creating Custom Plugins](#5.3).

## Plugin Architecture Overview

The plugin system is built around a simple but powerful architecture that facilitates adding new capabilities to DRAKVUF through plugin modules.

```mermaid
graph TD
    subgraph "Core Components"
        DrakvufCore["drakvuf_c<br/>Core Orchestration"]
        PluginManager["drakvuf_plugins<br/>Plugin Manager"]
        PluginBase["plugin<br/>Base Class"]
        PluginEnum["drakvuf_plugin_t<br/>Plugin Enumeration"]
        PluginsOpt["plugins_options<br/>Configuration"]
    end
    
    subgraph "Plugin Implementations"
        Syscalls["syscalls"]
        FileTracer["filetracer"]
        ProcMon["procmon"]
        MemDump["memdump"]
        SocketMon["socketmon"]
        ApiMon["apimon"]
        OtherPlugins["Other Plugins..."]
    end
    
    DrakvufCore --> PluginManager
    PluginManager --> PluginBase
    PluginManager --> PluginEnum
    PluginManager --> PluginsOpt
    
    PluginBase --> Syscalls & FileTracer & ProcMon & MemDump & SocketMon & ApiMon & OtherPlugins
```

Sources: [src/plugins/plugins.h:361-391](src/plugins/plugins.h:361-391), [src/plugins/plugins.h:216-263](src/plugins/plugins.h:216-263), [src/plugins/plugins.cpp:153-156](src/plugins/plugins.cpp:153-156)

### Core Components

1. **Plugin Base Class**: All plugins inherit from the abstract `plugin` base class, which defines the common interface and lifecycle methods.
   
2. **Plugin Manager**: The `drakvuf_plugins` class manages the lifecycle of all plugins, handling initialization, start, and stop operations.

3. **Plugin Enumeration**: The `drakvuf_plugin_t` enum provides a comprehensive list of all available plugins in the system.

4. **Configuration System**: The `plugins_options` struct allows for configuring each plugin through command-line arguments.

Sources: [src/plugins/plugins.h:361-391](src/plugins/plugins.h:361-391), [src/plugins/plugins.h:393-405](src/plugins/plugins.h:393-405), [src/plugins/plugins.h:138-214](src/plugins/plugins.h:138-214)

## Plugin Lifecycle

The following sequence diagram illustrates the lifecycle of plugins in DRAKVUF:

```mermaid
sequenceDiagram
    participant User as "User/Command Line"
    participant Main as "main.cpp"
    participant DrakvufPlugins as "drakvuf_plugins"
    participant Plugin as "Plugin Instance"
    participant LibDrakvuf as "libdrakvuf"
    
    User->>Main: Command Line Args
    Main->>DrakvufPlugins: Create(drakvuf, output, os)
    
    loop For each enabled plugin
        Main->>DrakvufPlugins: start(plugin_id, options)
        DrakvufPlugins->>Plugin: Create & Initialize
        Plugin->>LibDrakvuf: Register Traps/Hooks
    end
    
    Note over Main,LibDrakvuf: Event Loop/Analysis Phase
    
    LibDrakvuf-->>Plugin: Event Callbacks
    Plugin-->>DrakvufPlugins: Process & Output Results
    
    Note over Main,LibDrakvuf: Cleanup Phase
    
    Main->>DrakvufPlugins: Cleanup/Shutdown
    loop For each active plugin
        DrakvufPlugins->>Plugin: stop()
        Plugin->>Plugin: stop_impl()
        Plugin->>LibDrakvuf: Unregister Hooks
    end
```

Sources: [src/main.cpp:414-487](src/main.cpp:414-487), [src/plugins/plugins.cpp:158-172](src/plugins/plugins.cpp:158-172), [src/plugins/plugins.h:366-373](src/plugins/plugins.h:366-373)

## Plugin Registration and Configuration

Plugins are registered and configured in the `main.cpp` file through command-line arguments. The configuration options are passed to the plugin system via the `plugins_options` struct.

### Command-Line Arguments

DRAKVUF parses command-line arguments to determine which plugins to enable and their configurations. For example:

- `-a <plugin>`: Activate a specific plugin
- `-x <plugin>`: Disable a specific plugin
- `-o <format>`: Set the output format for all plugins
- Plugin-specific options (e.g., `--procdump-dir <directory>`)

Sources: [src/main.cpp:181-412](src/main.cpp:181-412), [src/main.cpp:637-940](src/main.cpp:637-940)

### Plugin Configuration Structure

The `plugins_options` struct contains various configuration parameters for all plugins:

```
struct plugins_options {
    const char* dump_folder;            // For file extraction plugins
    const char* syscalls_filter_file;   // For syscalls plugin
    bool disable_sysret;                // For syscalls plugin
    const char* tcpip_profile;          // For socketmon plugin
    // Many more plugin-specific options...
}
```

Sources: [src/plugins/plugins.h:138-214](src/plugins/plugins.h:138-214)

## Plugin Implementation Model

The following diagram illustrates how a plugin integrates with the DRAKVUF core system:

```mermaid
flowchart TD
    subgraph "Plugin Implementation"
        PluginClass["Plugin Class<br/>(e.g., syscalls, filetracer)"]
        TrapCallback["Trap Callbacks<br/>Event Handlers"]
        OutputFormat["Formatted Output<br/>Processing Logic"]
    end
    
    subgraph "DRAKVUF Core"
        LibDrakvuf["libdrakvuf"]
        VMI["LibVMI"]
        TrapSystem["Trap System"]
    end
    
    subgraph "Guest VM"
        GuestOS["Guest Operating System"]
        KernelMem["Kernel Memory"]
        UserMem["User Memory"]
        SysCalls["System Calls"]
    end
    
    PluginClass --> TrapCallback
    PluginClass --> OutputFormat
    PluginClass --> LibDrakvuf
    LibDrakvuf --> TrapSystem
    LibDrakvuf --> VMI
    TrapSystem --> VMI
    VMI --> KernelMem
    VMI --> UserMem
    TrapCallback --> SysCalls
    SysCalls --> GuestOS
    GuestOS --> KernelMem
    GuestOS --> UserMem
```

Sources: [src/plugins/syscalls/syscalls.cpp:248-266](src/plugins/syscalls/syscalls.cpp:248-266), [src/plugins/syscalls/win.cpp:143-169](src/plugins/syscalls/win.cpp:143-169)

## Available Plugins

DRAKVUF comes with a wide range of built-in plugins for various analysis tasks. Each plugin focuses on a specific aspect of system monitoring. The availability of plugins depends on build configuration.

| Plugin ID | Name | Purpose | OS Support |
|-----------|------|---------|------------|
| `PLUGIN_SYSCALLS` | syscalls | Monitors system calls | Windows, Linux |
| `PLUGIN_FILETRACER` | filetracer | Tracks file operations | Windows, Linux |
| `PLUGIN_PROCMON` | procmon | Monitors process creation and termination | Windows, Linux |
| `PLUGIN_MEMDUMP` | memdump | Dumps memory regions on specific events | Windows |
| `PLUGIN_SOCKETMON` | socketmon | Monitors network socket activity | Windows |
| `PLUGIN_APIMON` | apimon | Monitors Windows API calls | Windows |
| `PLUGIN_REGMON` | regmon | Monitors registry operations | Windows |
| `PLUGIN_POOLMON` | poolmon | Monitors kernel pool allocations | Windows |
| `PLUGIN_EXMON` | exmon | Monitors Windows exceptions | Windows |
| `PLUGIN_OBJMON` | objmon | Monitors object creation | Windows |

Sources: [src/plugins/plugins.h:216-263](src/plugins/plugins.h:216-263), [src/plugins/plugins.h:313-358](src/plugins/plugins.h:313-358), [src/plugins/Makefile.am:109-425](src/plugins/Makefile.am:109-425)

## Plugin Enablement and Build System

Plugins can be enabled or disabled at build time through configuration options, as well as at runtime through command-line arguments.

### Build-Time Configuration

The build system uses configuration options to determine which plugins to compile:

```
option('plugin-syscalls', type : 'boolean', value : true)
option('plugin-poolmon', type : 'boolean', value : true)
option('plugin-filetracer', type : 'boolean', value : true)
# ...
```

Sources: [meson_options.txt:11-58](meson_options.txt:11-58), [configure.ac:153-602](configure.ac:153-602), [src/plugins/meson.build:11-196](src/plugins/meson.build:11-196)

### Runtime Enablement

At runtime, plugins can be enabled or disabled through command-line arguments:

```cpp
// Enable a specific plugin
static inline bool enable_plugin(char* _optarg, bool* plugin_list, bool* disabled_all)
{
    if (!*disabled_all)
    {
        disable_all_plugins(plugin_list);
        *disabled_all = true;
    }
    for (int i = 0; i < __DRAKVUF_PLUGIN_LIST_MAX; i++)
    {
        if (!strcmp(_optarg, drakvuf_plugin_names[i]))
        {
            plugin_list[i] = true;
            return true;
        }
    }
    return false;
}
```

Sources: [src/main.cpp:143-179](src/main.cpp:143-179), [src/main.cpp:723-730](src/main.cpp:723-730)

## Plugin System Implementation

The plugin system is implemented primarily in `src/plugins/plugins.cpp` and `src/plugins/plugins.h`. The key components are:

### Plugin Base Class

The `plugin` base class defines the interface that all plugins must implement:

```cpp
class plugin
{
public:
    virtual ~plugin() = default;
    bool stop();
    bool is_stopping() const;
    bool is_stopped() const;
protected:
    virtual bool stop_impl() = 0;
private:
    bool m_is_stopping = false;
    bool m_is_stopped = false;
};
```

The key method that derived plugins must implement is `stop_impl()`, which handles the clean shutdown of the plugin.

Sources: [src/plugins/plugins.h:361-391](src/plugins/plugins.h:361-391)

### Plugin Manager

The `drakvuf_plugins` class manages the lifecycle of all plugins:

```cpp
class drakvuf_plugins
{
private:
    drakvuf_t drakvuf;
    output_format_t output;
    os_t os;
    std::array<std::unique_ptr<plugin>, __DRAKVUF_PLUGIN_LIST_MAX> plugins;
public:
    drakvuf_plugins(drakvuf_t drakvuf, output_format_t output, os_t os);
    int start(drakvuf_plugin_t plugin, const plugins_options* config);
    int stop(drakvuf_plugin_t plugin);
};
```

This class provides methods to start and stop individual plugins, and it maintains the array of plugin instances.

Sources: [src/plugins/plugins.h:393-405](src/plugins/plugins.h:393-405), [src/plugins/plugins.cpp:153-156](src/plugins/plugins.cpp:153-156), [src/plugins/plugins.cpp:158-172](src/plugins/plugins.cpp:158-172)

### Example: Syscalls Plugin

The syscalls plugin is a good example of a typical DRAKVUF plugin. It monitors system calls made by processes in the guest VM:

```cpp
class syscalls : public pluginex
{
private:
    std::unique_ptr<syscalls_base> _win_syscalls;
    std::unique_ptr<syscalls_base> _linux_syscalls;

public:
    syscalls(drakvuf_t drakvuf, const syscalls_config* config, output_format_t output);
};
```

The syscalls plugin demonstrates how OS-specific implementations can be encapsulated within a plugin through the use of a common base class.

Sources: [src/plugins/syscalls/syscalls.cpp:260-266](src/plugins/syscalls/syscalls.cpp:260-266), [src/plugins/syscalls/syscalls.h:191-227](src/plugins/syscalls/syscalls.h:191-227)

## Conclusion

The DRAKVUF Plugin System provides a flexible and extensible framework for implementing various analysis capabilities. The architecture allows for easy addition of new plugins and configuration of existing ones. The system supports a wide range of plugins for monitoring different aspects of guest VM behavior, making DRAKVUF a powerful tool for dynamic malware analysis.

---

