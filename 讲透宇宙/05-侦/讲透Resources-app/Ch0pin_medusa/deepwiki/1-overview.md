<!-- source: DeepWiki mcp.deepwiki.com · repo Ch0pin/medusa · page 1 Overview · fetched 2026-11-16 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [libraries/db.py](libraries/db.py)
- [libraries/libguava.py](libraries/libguava.py)
- [libraries/libmango.py](libraries/libmango.py)
- [libraries/native.med](libraries/native.med)
- [libraries/natives.py](libraries/natives.py)
- [mango.py](mango.py)
- [medusa.py](medusa.py)
- [medusa_ios.py](medusa_ios.py)

</details>



Medusa is a comprehensive dynamic analysis framework designed for Android and iOS applications. It provides a modular and extensible platform for security researchers, penetration testers, and reverse engineers to analyze mobile applications at runtime. This page introduces the framework's architecture, core components, and key capabilities.

For installation instructions, see [Installation and Setup](#1.1). For basic usage guidance, see [Basic Usage](#1.2).

## Framework Architecture

Medusa consists of two primary tools: `medusa.py` for dynamic analysis and `mango.py` for static APK analysis. The framework works by leveraging Frida for runtime instrumentation, allowing researchers to monitor and manipulate application behavior without modifying the application's code.

```mermaid
flowchart TD
    subgraph "Medusa Framework"
        direction TB
        Medusa["medusa.py<br>Dynamic Analysis"]
        Mango["mango.py<br>APK Analysis"]
        ModuleManager["ModuleManager<br>Module System"]
        NativeHandler["nativeHandler<br>Native Analysis"]
    end

    subgraph "Target Environment"
        FridaServer["Frida Server"]
        MobileApp["Mobile Application"]
        NativeLibs["Native Libraries"]
    end

    subgraph "Analysis Features"
        APIMonitoring["API Monitoring"]
        SSLBypass["SSL Pinning Bypass"]
        MemoryOps["Memory Operations"]
        IntentMon["Intent Monitoring"]
        SpywareDetection["Spyware Detection"]
    end

    Medusa --> ModuleManager
    Medusa --> NativeHandler
    Medusa --> FridaServer
    Mango --> MobileApp
    FridaServer --> MobileApp
    MobileApp --> NativeLibs
    ModuleManager --> APIMonitoring
    ModuleManager --> SSLBypass
    ModuleManager --> MemoryOps
    ModuleManager --> IntentMon
    ModuleManager --> SpywareDetection
    NativeHandler --> NativeLibs
```

**Diagram: Medusa Framework Architecture Overview**

Sources: [medusa.py:1-77](), [mango.py:1-54](), [README.md:1-11](), [libraries/natives.py:1-22]()

## Core Components

### medusa.py - Dynamic Analysis Framework

The central component of Medusa is `medusa.py`, which provides a command-line interface for interacting with mobile applications through Frida. It manages the loading, staging, and compilation of modules into JavaScript code that is injected into target applications.

Key responsibilities:
- Managing device connections
- Loading and compiling modules
- Instrumenting applications via Frida
- Handling native library analysis
- Monitoring application behavior

The `Parser` class in `medusa.py` serves as the main entry point and command interpreter, providing commands for module management, hooking, and runtime analysis.

### mango.py - APK Analysis Tool

Mango is Medusa's companion tool for static analysis of Android APKs. It parses APK files, extracts application components, and stores analysis results in a SQLite database for further reference.

Key capabilities:
- APK manifest parsing
- Entry point enumeration (exported activities, services, etc.)
- Deeplink analysis
- Database management of analyzed applications
- Proxy configuration for network interception

### Native Library Handler

The `nativeHandler` class provides capabilities for working with native libraries in Android applications, enabling:
- Enumeration of loaded libraries
- Listing exported functions
- Memory operations (read/write/search/dump)
- Forcing libraries to load

```mermaid
classDiagram
    class Parser {
        +ModuleManager modManager
        +nativeHandler native_handler
        +device
        +do_compile()
        +do_hook()
        +do_run()
        +do_memops()
    }
    
    class ModuleManager {
        +available[]
        +staged[]
        +add()
        +stage()
        +unstage()
        +compile()
        +getModule()
    }
    
    class nativeHandler {
        +modules[]
        +device
        +getModules()
        +dump()
        +memops()
        +memraw()
    }
    
    Parser --> ModuleManager : uses
    Parser --> nativeHandler : uses
```

**Diagram: Core Classes and Relationships**

Sources: [medusa.py:56-184](), [libraries/natives.py:16-481]()

## Module System

The module system is a central design element of Medusa that enables extensibility and flexibility. Modules are self-contained units of JavaScript code that can be selectively loaded, compiled, and executed against a target application.

```mermaid
flowchart LR
    subgraph "Module Management Flow"
        direction LR
        Available["Available<br>Modules"]
        Staged["Staged<br>Modules"]
        Compiled["Compiled<br>JavaScript"]
        Injection["Frida<br>Injection"]
        
        Available -- "stage()" --> Staged
        Staged -- "compile()" --> Compiled
        Compiled -- "run()" --> Injection
        Staged -- "unstage()" --> Available
    end
```

**Diagram: Module Management Workflow**

Sources: [medusa.py:173-184](), [medusa.py:130-270](), [medusa.py:336-367]()

Modules are stored in the `modules` directory with `.med` or `.imed` extensions (for Android and iOS respectively). The built-in scratchpad module (`scratchpad.med`) allows for quick custom code additions without creating a new module file.

The `ModuleManager` class handles module operations:
- Loading available modules
- Staging modules for use
- Compiling staged modules into a unified JavaScript
- Managing the scratchpad module

## Data Flow and Execution Model

When running Medusa against a target application, the following data flow occurs:

```mermaid
sequenceDiagram
    participant User
    participant Medusa as "medusa.py"
    participant ModuleSystem as "Module System"
    participant Frida as "Frida"
    participant App as "Target App"
    
    User->>Medusa: Select modules
    Medusa->>ModuleSystem: Stage modules
    User->>Medusa: Compile
    ModuleSystem->>Medusa: Generate JavaScript
    User->>Medusa: Run against app
    Medusa->>Frida: Create session
    Frida->>App: Inject JavaScript
    App->>Frida: Events/callbacks
    Frida->>Medusa: Forward results
    Medusa->>User: Display output
```

**Diagram: Data Flow During Analysis**

Sources: [medusa.py:362-422](), [medusa.py:130-166]()

## Key Capabilities

Medusa provides a wide range of analysis capabilities through its module system:

| Category | Capabilities | Module Examples |
|----------|--------------|----------------|
| SSL Security | SSL pinning bypass, certificate manipulation | `ssl_pinning/` modules |
| API Monitoring | Tracking API calls, method arguments, return values | Various per-API modules |
| Native Analysis | Library enumeration, function exports, memory operations | `native_library.med` |
| Intent Monitoring | Tracking intents, URI handling | `intents/` modules |
| Encryption | Crypto operations monitoring, key extraction | `encryption/` modules |
| UI Analysis | WebView monitoring, UI manipulation | `webview/` modules |
| File System | File operations tracking, content provider access | `file_system/` modules |
| Malware Analysis | Spyware detection, suspicious behavior monitoring | `spyware/` modules |

## Database Integration

Mango uses SQLite for storing and managing data about analyzed applications. The database schema includes tables for:

- Applications
- Activities
- Services
- Providers
- Receivers
- Intent Filters
- Permissions
- Notes
- Secrets

```mermaid
erDiagram
    Application ||--o{ Activities : contains
    Application ||--o{ Services : contains
    Application ||--o{ Providers : contains
    Application ||--o{ Receivers : contains
    Application ||--o{ ActivityAlias : contains
    Application ||--o{ IntentFilters : has
    Application ||--o{ Permissions : requires
    Application ||--o{ Notes : has
    Application ||--o{ Secrets : contains
    
    Application {
        string sha256
        string name
        string packageName
        string versionCode
        string androidManifest
    }
    
    Activities {
        string app_sha256
        string name
        string exported
        string permission
    }
    
    Services {
        string app_sha256
        string name
        string exported
        string permission
    }
```

**Diagram: Database Relationship Model (Simplified)**

Sources: [libraries/db.py:1-210](), [libraries/libguava.py:69-391]()

## Platform Support

While the core functionality is similar, Medusa provides specialized support for different mobile platforms:

- **Android**: Full support through `medusa.py` with comprehensive module selection
- **iOS**: Support through `medusa_ios.py` with platform-specific modules

Both versions use Frida for instrumentation but account for the different APIs and architecture of each platform.

## Integration with External Tools

Medusa integrates with several external tools:

1. **Frida**: Core dependency for dynamic instrumentation
2. **ADB**: For Android device communication
3. **Trufflehog**: For secret scanning in Mango
4. **Apktool**: For APK manipulation in Mango
5. **Stheno**: Subproject for enhanced intent monitoring

## Conclusion

Medusa provides a powerful, modular framework for dynamically analyzing mobile applications. Its extensible design makes it adaptable to diverse analysis needs, while the integration with Frida provides deep visibility into application behavior at runtime.

For detailed information about specific components, refer to the corresponding wiki pages in the Core Components and Module System sections.

Sources: [README.md:1-238](), [medusa.py:1-200](), [mango.py:1-112](), [libraries/natives.py:1-481](), [libraries/db.py:1-210](), [libraries/libguava.py:1-391]()

---

