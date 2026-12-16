<!-- source: DeepWiki mcp.deepwiki.com · repo dnSpyEx/dnSpy · page 4 Debugger System · fetched 2026-11-16 -->

# Debugger System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.Metadata/DmdDispatcher.cs](Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.Metadata/DmdDispatcher.cs)
- [Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.Metadata/DmdObject.cs](Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.Metadata/DmdObject.cs)
- [Extensions/dnSpy.Debugger/dnSpy.Debugger/DbgUI/DebugMenuCommands.cs](Extensions/dnSpy.Debugger/dnSpy.Debugger/DbgUI/DebugMenuCommands.cs)
- [Extensions/dnSpy.Debugger/dnSpy.Debugger/DbgUI/Debugger.cs](Extensions/dnSpy.Debugger/dnSpy.Debugger/DbgUI/Debugger.cs)
- [Extensions/dnSpy.Debugger/dnSpy.Debugger/DbgUI/DebuggerImpl.cs](Extensions/dnSpy.Debugger/dnSpy.Debugger/DbgUI/DebuggerImpl.cs)
- [Extensions/dnSpy.Debugger/dnSpy.Debugger/DbgUI/DocumentViewerCommands.cs](Extensions/dnSpy.Debugger/dnSpy.Debugger/DbgUI/DocumentViewerCommands.cs)
- [Extensions/dnSpy.Debugger/dnSpy.Debugger/DbgUI/KeyboardShortcutCommands.cs](Extensions/dnSpy.Debugger/dnSpy.Debugger/DbgUI/KeyboardShortcutCommands.cs)
- [Extensions/dnSpy.Debugger/dnSpy.Debugger/DbgUI/ToolbarButtonCommands.cs](Extensions/dnSpy.Debugger/dnSpy.Debugger/DbgUI/ToolbarButtonCommands.cs)
- [Extensions/dnSpy.Debugger/dnSpy.Debugger/Disassembly/Commands.cs](Extensions/dnSpy.Debugger/dnSpy.Debugger/Disassembly/Commands.cs)
- [Extensions/dnSpy.Debugger/dnSpy.Debugger/Disassembly/DisassemblyOperations.cs](Extensions/dnSpy.Debugger/dnSpy.Debugger/Disassembly/DisassemblyOperations.cs)
- [Extensions/dnSpy.Debugger/dnSpy.Debugger/Impl/DbgAppDomainImpl.cs](Extensions/dnSpy.Debugger/dnSpy.Debugger/Impl/DbgAppDomainImpl.cs)
- [Extensions/dnSpy.Debugger/dnSpy.Debugger/Impl/DbgEngineAppDomainImpl.cs](Extensions/dnSpy.Debugger/dnSpy.Debugger/Impl/DbgEngineAppDomainImpl.cs)
- [Extensions/dnSpy.Debugger/dnSpy.Debugger/Impl/DbgEngineModuleImpl.cs](Extensions/dnSpy.Debugger/dnSpy.Debugger/Impl/DbgEngineModuleImpl.cs)
- [Extensions/dnSpy.Debugger/dnSpy.Debugger/Impl/DbgEngineThreadImpl.cs](Extensions/dnSpy.Debugger/dnSpy.Debugger/Impl/DbgEngineThreadImpl.cs)
- [Extensions/dnSpy.Debugger/dnSpy.Debugger/Impl/DbgManagerImpl.cs](Extensions/dnSpy.Debugger/dnSpy.Debugger/Impl/DbgManagerImpl.cs)
- [Extensions/dnSpy.Debugger/dnSpy.Debugger/Impl/DbgModuleImpl.cs](Extensions/dnSpy.Debugger/dnSpy.Debugger/Impl/DbgModuleImpl.cs)
- [Extensions/dnSpy.Debugger/dnSpy.Debugger/Impl/DbgObjectFactoryImpl.cs](Extensions/dnSpy.Debugger/dnSpy.Debugger/Impl/DbgObjectFactoryImpl.cs)
- [Extensions/dnSpy.Debugger/dnSpy.Debugger/Impl/DbgRuntimeImpl.cs](Extensions/dnSpy.Debugger/dnSpy.Debugger/Impl/DbgRuntimeImpl.cs)
- [Extensions/dnSpy.Debugger/dnSpy.Debugger/Impl/DbgThreadImpl.cs](Extensions/dnSpy.Debugger/dnSpy.Debugger/Impl/DbgThreadImpl.cs)
- [Extensions/dnSpy.Debugger/dnSpy.Debugger/Properties/dnSpy.Debugger.Resources.Designer.cs](Extensions/dnSpy.Debugger/dnSpy.Debugger/Properties/dnSpy.Debugger.Resources.Designer.cs)
- [Extensions/dnSpy.Debugger/dnSpy.Debugger/Properties/dnSpy.Debugger.Resources.resx](Extensions/dnSpy.Debugger/dnSpy.Debugger/Properties/dnSpy.Debugger.Resources.resx)
- [Extensions/dnSpy.Debugger/dnSpy.Debugger/Settings/DebuggerAppSettingsPage.cs](Extensions/dnSpy.Debugger/dnSpy.Debugger/Settings/DebuggerAppSettingsPage.cs)
- [Extensions/dnSpy.Debugger/dnSpy.Debugger/Settings/DebuggerSettingsImpl.cs](Extensions/dnSpy.Debugger/dnSpy.Debugger/Settings/DebuggerSettingsImpl.cs)
- [Extensions/dnSpy.Debugger/dnSpy.Debugger/TheExtension.cs](Extensions/dnSpy.Debugger/dnSpy.Debugger/TheExtension.cs)
- [Extensions/dnSpy.Debugger/dnSpy.Debugger/Themes/wpf.styles.templates.xaml](Extensions/dnSpy.Debugger/dnSpy.Debugger/Themes/wpf.styles.templates.xaml)
- [Extensions/dnSpy.Debugger/dnSpy.Debugger/ToolWindows/FormatterUtils.cs](Extensions/dnSpy.Debugger/dnSpy.Debugger/ToolWindows/FormatterUtils.cs)
- [Extensions/dnSpy.Debugger/dnSpy.Debugger/ToolWindows/Modules/ModuleFormatter.cs](Extensions/dnSpy.Debugger/dnSpy.Debugger/ToolWindows/Modules/ModuleFormatter.cs)
- [Extensions/dnSpy.Debugger/dnSpy.Debugger/ToolWindows/Modules/ModulesSaver.cs](Extensions/dnSpy.Debugger/dnSpy.Debugger/ToolWindows/Modules/ModulesSaver.cs)
- [Extensions/dnSpy.Debugger/dnSpy.Debugger/dnSpy.Debugger.csproj](Extensions/dnSpy.Debugger/dnSpy.Debugger/dnSpy.Debugger.csproj)
- [dnSpy/dnSpy.Contracts.Debugger.DotNet.CorDebug/dnSpy.Contracts.Debugger.DotNet.CorDebug.csproj](dnSpy/dnSpy.Contracts.Debugger.DotNet.CorDebug/dnSpy.Contracts.Debugger.DotNet.CorDebug.csproj)
- [dnSpy/dnSpy.Contracts.Debugger.DotNet.Mono/dnSpy.Contracts.Debugger.DotNet.Mono.csproj](dnSpy/dnSpy.Contracts.Debugger.DotNet.Mono/dnSpy.Contracts.Debugger.DotNet.Mono.csproj)
- [dnSpy/dnSpy.Contracts.Debugger/DbgAppDomain.cs](dnSpy/dnSpy.Contracts.Debugger/DbgAppDomain.cs)
- [dnSpy/dnSpy.Contracts.Debugger/DbgManager.cs](dnSpy/dnSpy.Contracts.Debugger/DbgManager.cs)
- [dnSpy/dnSpy.Contracts.Debugger/DbgMessageEventArgs.cs](dnSpy/dnSpy.Contracts.Debugger/DbgMessageEventArgs.cs)
- [dnSpy/dnSpy.Contracts.Debugger/DbgModule.cs](dnSpy/dnSpy.Contracts.Debugger/DbgModule.cs)
- [dnSpy/dnSpy.Contracts.Debugger/DbgObject.cs](dnSpy/dnSpy.Contracts.Debugger/DbgObject.cs)
- [dnSpy/dnSpy.Contracts.Debugger/DbgRuntime.cs](dnSpy/dnSpy.Contracts.Debugger/DbgRuntime.cs)
- [dnSpy/dnSpy.Contracts.Debugger/DbgThread.cs](dnSpy/dnSpy.Contracts.Debugger/DbgThread.cs)
- [dnSpy/dnSpy.Contracts.Debugger/DebuggerSettings.cs](dnSpy/dnSpy.Contracts.Debugger/DebuggerSettings.cs)
- [dnSpy/dnSpy.Contracts.Debugger/Engine/DbgEngine.cs](dnSpy/dnSpy.Contracts.Debugger/Engine/DbgEngine.cs)
- [dnSpy/dnSpy.Contracts.Debugger/Engine/DbgEngineAppDomain.cs](dnSpy/dnSpy.Contracts.Debugger/Engine/DbgEngineAppDomain.cs)
- [dnSpy/dnSpy.Contracts.Debugger/Engine/DbgEngineMessage.cs](dnSpy/dnSpy.Contracts.Debugger/Engine/DbgEngineMessage.cs)
- [dnSpy/dnSpy.Contracts.Debugger/Engine/DbgEngineMessageKind.cs](dnSpy/dnSpy.Contracts.Debugger/Engine/DbgEngineMessageKind.cs)
- [dnSpy/dnSpy.Contracts.Debugger/Engine/DbgEngineModule.cs](dnSpy/dnSpy.Contracts.Debugger/Engine/DbgEngineModule.cs)
- [dnSpy/dnSpy.Contracts.Debugger/Engine/DbgEngineThread.cs](dnSpy/dnSpy.Contracts.Debugger/Engine/DbgEngineThread.cs)
- [dnSpy/dnSpy.Contracts.Debugger/Engine/DbgObjectFactory.cs](dnSpy/dnSpy.Contracts.Debugger/Engine/DbgObjectFactory.cs)
- [dnSpy/dnSpy.Contracts.Debugger/Evaluation/DbgValueNodeEvaluationOptions.cs](dnSpy/dnSpy.Contracts.Debugger/Evaluation/DbgValueNodeEvaluationOptions.cs)
- [dnSpy/dnSpy.Contracts.Debugger/dnSpy.Contracts.Debugger.csproj](dnSpy/dnSpy.Contracts.Debugger/dnSpy.Contracts.Debugger.csproj)
- [dnSpy/dnSpy.Contracts.DnSpy/Bookmarks/BMObject.cs](dnSpy/dnSpy.Contracts.DnSpy/Bookmarks/BMObject.cs)
- [dnSpy/dnSpy.Contracts.DnSpy/Bookmarks/Bookmark.cs](dnSpy/dnSpy.Contracts.DnSpy/Bookmarks/Bookmark.cs)
- [dnSpy/dnSpy.Contracts.DnSpy/Bookmarks/BookmarkLocationFormatter.cs](dnSpy/dnSpy.Contracts.DnSpy/Bookmarks/BookmarkLocationFormatter.cs)
- [dnSpy/dnSpy.Contracts.DnSpy/Bookmarks/BookmarkSettings.cs](dnSpy/dnSpy.Contracts.DnSpy/Bookmarks/BookmarkSettings.cs)
- [dnSpy/dnSpy.Contracts.DnSpy/Bookmarks/BookmarksService.cs](dnSpy/dnSpy.Contracts.DnSpy/Bookmarks/BookmarksService.cs)
- [dnSpy/dnSpy.Contracts.DnSpy/Documents/Tabs/DocViewer/ToolTips/IDocumentViewerToolTipProvider.cs](dnSpy/dnSpy.Contracts.DnSpy/Documents/Tabs/DocViewer/ToolTips/IDocumentViewerToolTipProvider.cs)
- [dnSpy/dnSpy/Bookmarks/DotNet/BookmarkFormatterService.cs](dnSpy/dnSpy/Bookmarks/DotNet/BookmarkFormatterService.cs)
- [dnSpy/dnSpy/Bookmarks/DotNet/BookmarkLocationFormatterProviderImpl.cs](dnSpy/dnSpy/Bookmarks/DotNet/BookmarkLocationFormatterProviderImpl.cs)
- [dnSpy/dnSpy/Bookmarks/DotNet/BookmarkLocationSerializerImpl.cs](dnSpy/dnSpy/Bookmarks/DotNet/BookmarkLocationSerializerImpl.cs)
- [dnSpy/dnSpy/Bookmarks/DotNet/DotNetBookmarkFactoryImpl.cs](dnSpy/dnSpy/Bookmarks/DotNet/DotNetBookmarkFactoryImpl.cs)
- [dnSpy/dnSpy/Bookmarks/DotNet/DotNetBookmarkLocationFactory.cs](dnSpy/dnSpy/Bookmarks/DotNet/DotNetBookmarkLocationFactory.cs)
- [dnSpy/dnSpy/Bookmarks/DotNet/DotNetBookmarkLocationFormatter.cs](dnSpy/dnSpy/Bookmarks/DotNet/DotNetBookmarkLocationFormatter.cs)
- [dnSpy/dnSpy/Bookmarks/DotNet/DotNetMethodBodyBookmarkLocationImpl.cs](dnSpy/dnSpy/Bookmarks/DotNet/DotNetMethodBodyBookmarkLocationImpl.cs)
- [dnSpy/dnSpy/Bookmarks/DotNet/DotNetTokenBookmarkLocationImpl.cs](dnSpy/dnSpy/Bookmarks/DotNet/DotNetTokenBookmarkLocationImpl.cs)
- [dnSpy/dnSpy/Bookmarks/DotNet/IDotNetBookmarkLocation.cs](dnSpy/dnSpy/Bookmarks/DotNet/IDotNetBookmarkLocation.cs)
- [dnSpy/dnSpy/Bookmarks/DotNet/TextEditor/TextViewDotNetMethodBodyBookmarkLocationProvider.cs](dnSpy/dnSpy/Bookmarks/DotNet/TextEditor/TextViewDotNetMethodBodyBookmarkLocationProvider.cs)
- [dnSpy/dnSpy/Bookmarks/DotNet/TextEditor/TextViewDotNetTokenBookmarkLocationProvider.cs](dnSpy/dnSpy/Bookmarks/DotNet/TextEditor/TextViewDotNetTokenBookmarkLocationProvider.cs)
- [dnSpy/dnSpy/Bookmarks/Impl/BookmarkLocationFormatterService.cs](dnSpy/dnSpy/Bookmarks/Impl/BookmarkLocationFormatterService.cs)
- [dnSpy/dnSpy/Bookmarks/ToolWindows/Bookmarks/BookmarkContext.cs](dnSpy/dnSpy/Bookmarks/ToolWindows/Bookmarks/BookmarkContext.cs)
- [dnSpy/dnSpy/Bookmarks/ToolWindows/Bookmarks/BookmarkFormatter.cs](dnSpy/dnSpy/Bookmarks/ToolWindows/Bookmarks/BookmarkFormatter.cs)
- [dnSpy/dnSpy/Bookmarks/ToolWindows/Bookmarks/TextViewTaggers.cs](dnSpy/dnSpy/Bookmarks/ToolWindows/Bookmarks/TextViewTaggers.cs)

</details>



## Overview

The Debugger System in dnSpy provides comprehensive debugging capabilities for .NET applications, supporting multiple runtimes including .NET Framework, .NET Core, and Mono. This page documents the architecture and key components of the debugging infrastructure, explaining how dnSpy manages debug sessions, processes, runtimes, and threads.

For information about how the debugger is implemented for specific runtimes, see [.NET Framework/Core Debugging](#4.2) and [Mono/.NET Runtime Debugging](#4.3). For information about expression evaluation during debugging, see [Expression Evaluation](#4.4).

## Architecture Overview

The dnSpy debugger follows a multi-layered architecture that separates the core debugging logic from the user interface and runtime-specific implementations.

```mermaid
graph TD
    subgraph "User Interface Layer"
        DebuggerUI["DebuggerImpl"]
        Windows["Debug Windows<br>(Locals, Watch, etc.)"]
        BreakpointUI["TextViewBreakpointService"]
    end
    
    subgraph "Debugger Management Layer"
        DbgManager["DbgManagerImpl<br>(Central Orchestrator)"]
        DbgProcess["DbgProcessImpl<br>(Debugged Process)"]
        DbgRuntime["DbgRuntimeImpl<br>(Runtime Environment)"]
        DbgThread["DbgThreadImpl<br>(Debugged Threads)"]
    end
    
    subgraph "Engine Layer"
        DbgEngine["DbgEngine<br>(Abstract Debug Engine)"]
        CorDebug["CorDebug Engine<br>(.NET Framework/Core)"]
        MonoDebug["Mono Debug Engine<br>(Mono/.NET Runtime)"]
    end
    
    DebuggerUI --> DbgManager
    Windows --> DbgManager
    BreakpointUI --> DbgManager
    
    DbgManager --> DbgProcess
    DbgProcess --> DbgRuntime
    DbgRuntime --> DbgThread
    
    DbgManager --> DbgEngine
    DbgEngine --> CorDebug
    DbgEngine --> MonoDebug
```

Sources:
- [dnSpy/dnSpy.Contracts.Debugger/DbgManager.cs:29-34]()
- [Extensions/dnSpy.Debugger/dnSpy.Debugger/Impl/DbgManagerImpl.cs:34-57]()
- [Extensions/dnSpy.Debugger/dnSpy.Debugger/DbgUI/DebuggerImpl.cs:52-89]()
- [dnSpy/dnSpy.Contracts.Debugger/Engine/DbgEngine.cs:30-40]()

## Core Components

### DbgManager: Central Orchestration

The `DbgManager` is the core coordinator of the debugging system. It manages processes, runtimes, and debug engines, and routes debug events to appropriate handlers. It follows an event-driven model where all operations occur on a dedicated debugger thread accessed through a dispatcher [dnSpy/dnSpy.Contracts.Debugger/DbgManager.cs:34-40]().

```mermaid
classDiagram
    class DbgManager {
        +DbgDispatcher Dispatcher
        +event Message
        +event IsDebuggingChanged
        +bool IsDebugging
        +DbgProcess[] Processes
        +string? Start(DebugProgramOptions)
        +void BreakAll()
        +void RunAll()
        +void StopDebuggingAll()
    }
    
    class DbgManagerImpl {
        -List~DbgProcessImpl~ processes
        -List~DbgEngine~ engines
        -void RaiseMessage_DbgThread()
        -void RemoveAppDomain_DbgThread()
    }
    
    DbgManager <|-- DbgManagerImpl
```

The `DbgManager` exposes several important events and properties:

- **Events**: For tracking process creation/exit, runtime creation/exit, thread creation/exit, exceptions, breakpoints, etc. [dnSpy/dnSpy.Contracts.Debugger/DbgManager.cs:46-148]().
- **State Properties**: `IsDebugging` [dnSpy/dnSpy.Contracts.Debugger/DbgManager.cs:170-175]() and `Processes` [dnSpy/dnSpy.Contracts.Debugger/DbgManager.cs:161-167]() to track the overall state.
- **Control Methods**: Methods to start debugging, break, continue, stop, etc. [dnSpy/dnSpy.Contracts.Debugger/DbgManager.cs:200-232]().

Sources:
- [dnSpy/dnSpy.Contracts.Debugger/DbgManager.cs:29-232]()
- [Extensions/dnSpy.Debugger/dnSpy.Debugger/Impl/DbgManagerImpl.cs:34-175]()

### Debug Engines

The `DbgEngine` abstract class defines the interface for platform-specific debug engines. Each engine is responsible for starting or attaching to a process and reporting debug events via `DbgEngineMessage` [dnSpy/dnSpy.Contracts.Debugger/Engine/DbgEngine.cs:30-50]().

```mermaid
classDiagram
    class DbgEngine {
        +DbgStartKind StartKind
        +DbgEngineRuntimeInfo RuntimeInfo
        +event Message
        +void Start(DebugProgramOptions)
        +void Break()
        +void Run()
        +void Terminate()
        +DbgInternalRuntime CreateInternalRuntime()
    }
    
    class DbgEngineImplCorDebug {
        +Implementation for .NET Framework/Core
    }
    
    class DbgEngineImplMono {
        +Implementation for Mono/.NET Runtime
    }
    
    DbgEngine <|-- DbgEngineImplCorDebug
    DbgEngine <|-- DbgEngineImplMono
```

The debug engines communicate with `DbgManager` by sending messages through the `Message` event [dnSpy/dnSpy.Contracts.Debugger/Engine/DbgEngine.cs:52-56](). These messages inform about various events like connection status, breakpoints, and exceptions.

Sources:
- [dnSpy/dnSpy.Contracts.Debugger/Engine/DbgEngine.cs:30-106]()
- [dnSpy/dnSpy.Contracts.Debugger/Engine/DbgEngineMessage.cs:1-10]()
- [dnSpy/dnSpy.Contracts.Debugger/Engine/DbgEngineMessageKind.cs:1-10]()

### Process, Runtime, and Thread Hierarchy

The debugger system models the debugging target as a hierarchy:

```mermaid
graph TD
    subgraph "Debug Hierarchy"
        DbgManagerImpl["DbgManagerImpl"] --> DbgProcessImpl["DbgProcessImpl"]
        
        DbgProcessImpl --> DbgRuntimeImpl[".NET Runtime"]
        
        DbgRuntimeImpl --> DbgAppDomainImpl["DbgAppDomainImpl"]
        DbgAppDomainImpl --> DbgModuleImpl["DbgModuleImpl"]
        
        DbgRuntimeImpl --> DbgThreadImpl["DbgThreadImpl"]
    end
```

- **DbgProcess**: Represents a debugged process [Extensions/dnSpy.Debugger/dnSpy.Debugger/Impl/DbgManagerImpl.cs:167-168]().
- **DbgRuntime**: Represents a runtime environment (e.g., .NET Framework, Mono) [Extensions/dnSpy.Debugger/dnSpy.Debugger/Impl/DbgRuntimeImpl.cs:35-42]().
- **DbgAppDomain**: Represents a .NET AppDomain within a runtime [Extensions/dnSpy.Debugger/dnSpy.Debugger/Impl/DbgRuntimeImpl.cs:45-51]().
- **DbgModule**: Represents a loaded assembly [Extensions/dnSpy.Debugger/dnSpy.Debugger/Impl/DbgRuntimeImpl.cs:54-60]().
- **DbgThread**: Represents a thread within a runtime [Extensions/dnSpy.Debugger/dnSpy.Debugger/Impl/DbgRuntimeImpl.cs:63-69]().

Sources:
- [dnSpy/dnSpy.Contracts.Debugger/DbgRuntime.cs:1-50]()
- [Extensions/dnSpy.Debugger/dnSpy.Debugger/Impl/DbgRuntimeImpl.cs:35-106]()
- [dnSpy/dnSpy.Contracts.Debugger/DbgThread.cs:1-50]()
- [Extensions/dnSpy.Debugger/dnSpy.Debugger/Impl/DbgThreadImpl.cs:1-50]()
- [Extensions/dnSpy.Debugger/dnSpy.Debugger/Impl/DbgModuleImpl.cs:1-50]()

## Messaging System

The debugger uses a messaging system for communication between components. All messages are routed through the `DbgManager` and delivered on the dispatcher thread [dnSpy/dnSpy.Contracts.Debugger/DbgManager.cs:30-40]().

### Message Types

The system defines various message types for different events:

| Message Category | Examples | Purpose |
|------------------|----------|---------|
| Process Events | `ProcessCreated`, `ProcessExited` | Track process lifecycle [dnSpy/dnSpy.Contracts.Debugger/DbgManager.cs:46-52]() |
| Runtime Events | `RuntimeCreated`, `RuntimeExited` | Track runtime lifecycle [dnSpy/dnSpy.Contracts.Debugger/DbgManager.cs:58-64]() |
| Module Events | `ModuleLoaded`, `ModuleUnloaded` | Track module loading [dnSpy/dnSpy.Contracts.Debugger/DbgManager.cs:82-88]() |
| Debug Events | `BoundBreakpoint`, `StepComplete` | Track debugging operations [dnSpy/dnSpy.Contracts.Debugger/DbgManager.cs:124-136]() |

Sources:
- [dnSpy/dnSpy.Contracts.Debugger/DbgMessageEventArgs.cs:28-103]()
- [Extensions/dnSpy.Debugger/dnSpy.Debugger/Impl/DbgManagerImpl.cs:59-148]()

## Debug Workflow

### Starting a Debug Session

The process for starting a debugging session flows from the UI through the `DbgManager` to the specific engine:

1. `DebuggerImpl.DebugProgram` is called from the UI [Extensions/dnSpy.Debugger/dnSpy.Debugger/DbgUI/DebuggerImpl.cs:115-121]().
2. `DbgManager.Start` is invoked with `DebugProgramOptions` [Extensions/dnSpy.Debugger/dnSpy.Debugger/DbgUI/DebuggerImpl.cs:129-132]().
3. The `DbgManagerImpl` initializes the engine and raises `MessageProcessCreated` [Extensions/dnSpy.Debugger/dnSpy.Debugger/Impl/DbgManagerImpl.cs:63-65]().

Sources:
- [Extensions/dnSpy.Debugger/dnSpy.Debugger/DbgUI/DebuggerImpl.cs:114-132]()
- [Extensions/dnSpy.Debugger/dnSpy.Debugger/Impl/DbgManagerImpl.cs:302-365]()

## UI Integration

The debugger system integrates with the dnSpy UI through the `DebuggerImpl` class, which implements the `Debugger` contract [Extensions/dnSpy.Debugger/dnSpy.Debugger/DbgUI/DebuggerImpl.cs:52]().

- **Menu Commands**: Main menu items for Start, Stop, and Continue are exported via `DebugMenuCommands` [Extensions/dnSpy.Debugger/dnSpy.Debugger/DbgUI/DebugMenuCommands.cs:42-132]().
- **Toolbar**: Execution control buttons (Step Into, Over, Out) are provided by `ToolbarButtonCommands` [Extensions/dnSpy.Debugger/dnSpy.Debugger/DbgUI/ToolbarButtonCommands.cs:1-50]().
- **Resources**: UI strings and icons are managed via `dnSpy_Debugger_Resources` [Extensions/dnSpy.Debugger/dnSpy.Debugger/Properties/dnSpy.Debugger.Resources.Designer.cs:24-180]().

Sources:
- [Extensions/dnSpy.Debugger/dnSpy.Debugger/DbgUI/Debugger.cs:23-81]()
- [Extensions/dnSpy.Debugger/dnSpy.Debugger/DbgUI/DebuggerImpl.cs:50-144]()
- [Extensions/dnSpy.Debugger/dnSpy.Debugger/DbgUI/DebugMenuCommands.cs:29-132]()

## Configuration and Settings

The debugger behavior is configured through the `DebuggerSettings` class [dnSpy/dnSpy.Contracts.Debugger/DebuggerSettings.cs:29]().

| Setting | Description |
|---------|-------------|
| `UseHexadecimal` | Display numbers in hexadecimal format [dnSpy/dnSpy.Contracts.Debugger/DebuggerSettings.cs:44]() |
| `PreventManagedDebuggerDetection` | Hide the debugger from detection [dnSpy/dnSpy.Contracts.Debugger/DebuggerSettings.cs:79]() |
| `AntiIsDebuggerPresent` | Patch native detection methods [dnSpy/dnSpy.Contracts.Debugger/DebuggerSettings.cs:84]() |
| `BreakAllProcesses` | Synchronize breaks across all debugged processes [dnSpy/dnSpy.Contracts.Debugger/DebuggerSettings.cs:109]() |

Sources:
- [dnSpy/dnSpy.Contracts.Debugger/DebuggerSettings.cs:29-195]()
- [Extensions/dnSpy.Debugger/dnSpy.Debugger/Settings/DebuggerSettingsImpl.cs:27-268]()
- [Extensions/dnSpy.Debugger/dnSpy.Debugger/Themes/wpf.styles.templates.xaml:67-97]()

## Integration with Other Systems

The debugger system integrates with several other dnSpy systems:

1. **Decompiler System**: Uses `DbgTextViewCodeLocationService` to map execution points to decompiled code [Extensions/dnSpy.Debugger/dnSpy.Debugger/DbgUI/DebuggerImpl.cs:64]().
2. **Metadata System**: Uses the `Dmd` (Debugger Metadata) system for type resolution during evaluation [Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.Metadata/DmdObject.cs:1-10]().
3. **Theming**: Debugger tool windows use the central theming system for syntax highlighting [dnSpy/dnSpy.Contracts.Debugger/DebuggerSettings.cs:54]().

Sources:
- [Extensions/dnSpy.Debugger/dnSpy.Debugger/DbgUI/DebuggerImpl.cs:64-66]()
- [Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.Metadata/DmdDispatcher.cs:1-10]()

---

