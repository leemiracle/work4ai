<!-- source: DeepWiki mcp.deepwiki.com · repo x64dbg/ScyllaHide · page 6 Developer Guide · fetched 2026-11-16 -->

# Developer Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/build.yml](.github/workflows/build.yml)
- [Documentation/ScyllaHideDocumentation.tex](Documentation/ScyllaHideDocumentation.tex)
- [LICENSE](LICENSE)
- [README.md](README.md)
- [ScyllaHideGenericPlugin/ScyllaHideGenericPlugin.vcxproj.filters](ScyllaHideGenericPlugin/ScyllaHideGenericPlugin.vcxproj.filters)
- [ScyllaHideIDAProPlugin/ScyllaHideIDAProPlugin.vcxproj.filters](ScyllaHideIDAProPlugin/ScyllaHideIDAProPlugin.vcxproj.filters)
- [ScyllaHideIDAServer/ScyllaHideIDAServer.vcxproj.filters](ScyllaHideIDAServer/ScyllaHideIDAServer.vcxproj.filters)
- [ScyllaHideOlly1Plugin/ScyllaHideOlly1Plugin.vcxproj.filters](ScyllaHideOlly1Plugin/ScyllaHideOlly1Plugin.vcxproj.filters)
- [ScyllaHideOlly2Plugin/ScyllaHideOlly2Plugin.vcxproj.filters](ScyllaHideOlly2Plugin/ScyllaHideOlly2Plugin.vcxproj.filters)
- [ScyllaHideTEPlugin/ScyllaHideTEPlugin.vcxproj.filters](ScyllaHideTEPlugin/ScyllaHideTEPlugin.vcxproj.filters)
- [changelog.txt](changelog.txt)
- [release.bat](release.bat)

</details>



This guide provides essential information for developers who want to build, modify, or extend ScyllaHide. It covers the build system requirements, compilation process, project architecture, and guidance for creating new plugins. For information about specific anti-debugging techniques implemented in ScyllaHide, see [Anti-Debugging Techniques](#4).

## Build Environment Setup

### Requirements

To build ScyllaHide from source, you'll need:

- **Visual Studio 2019** (recommended) or newer
- **Windows SDK**
- **C++ Development Tools**
- **Optional: VC++ 14.27 toolchain** (required for Windows XP compatibility)

The build system uses MSBuild to compile both 32-bit and 64-bit configurations.

### Build Process

ScyllaHide uses a batch script (`release.bat`) to streamline the build process:

```mermaid
flowchart TD
    subgraph "Build Process"
        init["Initialize Environment"]
        detect["Detect Visual Studio"]
        xpTools["Install XP Toolchain (if needed)"]
        build32["Build Win32 Configuration"]
        build64["Build x64 Configuration"]
        structure["Create Release Directory Structure"]
        copy["Copy Files to Appropriate Locations"]
    end

    init --> detect
    detect --> xpTools
    xpTools --> build32
    build32 --> build64
    build64 --> structure
    structure --> copy
```

To build ScyllaHide:

1. Clone the repository
2. Open a Visual Studio Developer Command Prompt
3. Run `release.bat`

The script will:
- Detect your Visual Studio installation
- Install required toolchain components if missing (for XP support)
- Build both 32-bit and 64-bit configurations
- Create the release directory structure
- Copy all required files to their correct locations

Sources: [release.bat:1-143](), [.github/workflows/build.yml:1-54]()

## Project Architecture

ScyllaHide follows a modular architecture pattern with core components and debugger-specific plugins:

```mermaid
flowchart TD
    subgraph "Core Libraries"
        HookLib["HookLibrary<br>Anti-debugging implementation"]
        InjectorCLI["InjectorCLI<br>DLL injection system"]
    end

    subgraph "Generic Components"
        Injector["Injector<br>Generic injection functions"]
        OptionsDialog["OptionsDialog<br>Configuration UI"]
        AttachDialog["AttachDialog<br>Process attachment"]
    end

    subgraph "Debugger Plugins"
        Olly1["OllyDbg v1 Plugin"]
        Olly2["OllyDbg v2 Plugin"]
        IDA["IDA Pro Plugin"]
        IDAServer["IDA Server"]
        x64dbg["x64dbg Plugin"]
        TE["TitanEngine Plugin"]
        Generic["Generic Plugin"]
    end

    HookLib <--> InjectorCLI
    
    InjectorCLI --> Injector
    Injector --> Olly1 & Olly2 & IDA & x64dbg & TE & Generic
    OptionsDialog --> Olly1 & Olly2 & IDA & x64dbg & TE & Generic
    AttachDialog --> Olly1 & Olly2 & IDA & x64dbg & TE & Generic
    
    IDA <--> IDAServer
```

### Directory Structure

After building, the following directory structure is created:

| Directory | Contents |
|-----------|----------|
| `Release/` | Root directory with shared components |
| `Release/Olly1/` | OllyDbg v1 plugin and dependencies |
| `Release/Olly2/` | OllyDbg v2 plugin and dependencies |
| `Release/IDA/` | IDA Pro plugin, server and dependencies |
| `Release/x64dbg/x32/plugins/` | x64dbg 32-bit plugin files |
| `Release/x64dbg/x64/plugins/` | x64dbg 64-bit plugin files |
| `Release/TitanEngine/` | TitanEngine plugin files |
| `Release/Generic/` | Generic plugin and dependencies |

Sources: [release.bat:92-142]()

## Creating New Plugins

To create a new plugin for ScyllaHide, you need to understand the plugin architecture and how it integrates with both the debugger and the core functionality.

### Plugin Architecture

ScyllaHide plugins follow a common structure:

```mermaid
flowchart TD
    subgraph "Plugin Components"
        PluginMain["Plugin Main<br>Entry point & debugger interface"]
        ExceptionHandler["Exception Handler<br>Manages exceptions"]
        UI["User Interface<br>Options & dialogs"]
    end

    subgraph "InjectorCLI Components"
        DynamicMapping["DynamicMapping<br>Maps DLL into process memory"]
        RemoteHook["RemoteHook<br>Remote API hooking"]
        ApplyHooking["ApplyHooking<br>Applies hooks"]
    end

    subgraph "Debugger API"
        DebuggerCallbacks["Debugger Callbacks<br>Event processing"]
        Menus["Menu Integration"]
        Windows["UI Windows"]
    end

    PluginMain --> DebuggerCallbacks
    PluginMain --> Menus
    PluginMain --> Injector["Injector.cpp<br>Handles injection"]
    Injector --> DynamicMapping & RemoteHook & ApplyHooking
    PluginMain --> ExceptionHandler
    UI --> Windows
    UI --> OptionsDialog["OptionsDialog.cpp<br>Settings UI"]
    UI --> AttachDialog["AttachDialog.cpp<br>Process attachment"]
```

### Required Steps

1. **Create a new project**: Use one of the existing plugins as a template
2. **Include common components**:
   - `InjectorCLI/DynamicMapping.cpp`
   - `InjectorCLI/RemoteHook.cpp`
   - `InjectorCLI/ApplyHooking.cpp`
   - `PluginGeneric/Injector.cpp`
   - `PluginGeneric/OptionsDialog.cpp`
   - `PluginGeneric/AttachDialog.cpp`

3. **Implement debugger-specific interface**: Create appropriate entry points and event handlers for the target debugger
4. **Hook into debugger events**: Add code to detect process start/attach events to trigger the injection process

### Plugin Integration Example

Here's a simplified diagram of how plugins integrate with debuggers and the core functionality:

```mermaid
sequenceDiagram
    participant Debugger
    participant Plugin as ScyllaHide Plugin
    participant Core as ScyllaHide Core
    participant Target as Target Process

    Debugger->>Plugin: Debug event (process start/attach)
    Plugin->>Plugin: Load settings from INI
    Plugin->>Core: Call startInjection(pid, options)
    Core->>Target: Open process & suspend threads
    Core->>Target: Map HookLibrary DLL into memory
    Core->>Target: Configure hook settings (HOOK_DLL_DATA)
    Core->>Target: Initialize hooks
    Core->>Target: Resume threads
    Debugger->>Plugin: Continue debugging
```

Sources: [ScyllaHideOlly1Plugin/ScyllaHideOlly1Plugin.vcxproj.filters:1-97](), [ScyllaHideOlly2Plugin/ScyllaHideOlly2Plugin.vcxproj.filters:1-94](), [ScyllaHideGenericPlugin/ScyllaHideGenericPlugin.vcxproj.filters:1-57]()

## Debugging and Testing Your Plugin

When developing new plugins or modifying existing ones, you should:

1. **Use a test application**: Create a simple application with known anti-debugging techniques
2. **Test with multiple configurations**: Verify functionality with different hook settings
3. **Debug the plugin**: Attach a second debugger to the first debugger to trace issues in the plugin itself

## Contributing Guidelines

When contributing to ScyllaHide:

1. **Follow existing code style**: Maintain consistent formatting and naming conventions
2. **Document changes**: Update relevant documentation for new features or modifications
3. **Test thoroughly**: Ensure changes work across all supported debuggers and platforms
4. **Build with `release.bat`**: Verify your changes build successfully with the release script

## Windows XP Compatibility

ScyllaHide maintains Windows XP compatibility in release builds through special toolchain requirements:

- Visual Studio 2019 with VC++ 14.27 toolchain
- Specific build flags set in project files

To build with XP support, the environment variable `USE_XP_TOOLCHAIN` must be set to `TRUE` (default in `release.bat`).

Sources: [release.bat:9-25]()

## License Information

ScyllaHide is licensed under the GNU General Public License v3. When modifying or extending ScyllaHide, ensure your changes comply with the GPL license requirements.

Sources: [LICENSE:1-675](), [README.md:18-19]()

---

