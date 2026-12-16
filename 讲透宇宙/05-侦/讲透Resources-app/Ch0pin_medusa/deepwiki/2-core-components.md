<!-- source: DeepWiki mcp.deepwiki.com · repo Ch0pin/medusa · page 2 Core Components · fetched 2026-11-16 -->

# Core Components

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



This document provides a technical overview of the core components that make up the Medusa framework. It describes the primary systems, their responsibilities, and how they interact to enable dynamic analysis of Android and iOS applications. For more information about how to use these components, see [Basic Usage](#1.2).

## System Architecture Overview

Medusa consists of two primary executables (`medusa.py` and `mango.py`) along with several supporting libraries that form a comprehensive framework for analyzing mobile applications. Below is the architecture of the major components:

```mermaid
graph TD
    subgraph "Core Executables"
        medusa["medusa.py<br>Dynamic Analysis Engine"]
        mango["mango.py<br>APK Analysis Tool"]
    end
    
    subgraph "Component Libraries"
        modManager["ModuleManager<br>Module System"]
        natives["nativeHandler<br>Native Code Analysis"]
        libguava["Guava<br>APK Analysis Engine"]
        libadb["android_device<br>Device Communication"]
        db["apk_db<br>Analysis Database"]
    end
    
    medusa --> modManager
    medusa --> natives
    medusa --> libadb
    
    mango --> libguava
    mango --> libadb
    mango --> db
    
    libguava --> db
    
    subgraph "Target Environment"
        frida["Frida Server"]
        device["Mobile Device"]
    end
    
    medusa -.-> frida
    mango -.-> device
    frida --> device
    libadb --> device
```

Sources: [medusa.py:1-93](), [mango.py:1-68](), [libraries/natives.py:15-22](), [libraries/libguava.py:68-75](), [libraries/db.py:4-13]()

## Core Executables

### medusa.py - Dynamic Analysis Framework

The main component of the framework, `medusa.py`, provides runtime analysis capabilities for both Android and iOS applications. It manages the loading, staging, and compilation of analysis modules that define which behaviors to monitor or modify during application execution.

Key responsibilities:
- Managing modules through the `ModuleManager` class
- Communicating with Frida for instrumentation
- Handling native library analysis through the `nativeHandler` class
- Providing interactive CLI for dynamic analysis operations

### mango.py - APK Analysis Tool

The complementary tool, `mango.py`, focuses on static analysis of Android applications. It extracts and analyzes components of APK files, stores the results in a database, and provides utilities for common Android application analysis tasks.

Key responsibilities:
- Parsing and analyzing Android manifests
- Identifying application entry points (activities, services, receivers, etc.)
- Managing and querying analysis results through the database
- Providing tools for proxy configuration, certificate installation, and other device management tasks

Sources: [medusa.py:56-84](), [mango.py:55-64](), [README.md:109-149]()

## Module System Architecture

A key feature of Medusa is its extensible module system, which allows for targeted analysis of specific behaviors or subsystems within an application.

```mermaid
graph TD
    subgraph "Module Management"
        parser["Parser (medusa.py)"]
        modManager["ModuleManager"]
        moduleOps["Module Operations<br>add/compile/use/rem"]
    end
    
    subgraph "Module Lifecycle"
        available["Available Modules"]
        staged["Staged Modules"]
        compiled["Compiled Script<br>(agent.js)"]
        frida["Frida Execution"]
    end
    
    parser --> moduleOps
    moduleOps --> modManager
    modManager -- "load" --> available
    modManager -- "stage" --> staged
    modManager -- "compile" --> compiled
    compiled --> frida
    
    subgraph "Module Types"
        ssl["SSL Pinning Bypass"]
        crypto["Encryption Monitoring"]
        webview["WebView Analysis"]
        intent["Intent Monitoring"]
        file["File Operations"]
        native["Native Code Analysis"]
        spyware["Spyware Detection"]
    end
    
    available --> ssl
    available --> crypto
    available --> webview
    available --> intent
    available --> file
    available --> native
    available --> spyware
```

Sources: [medusa.py:73-75](), [medusa.py:173-184](), [medusa.py:203-269](), [medusa.py:436-447](), [libraries/Modules.py]()

### Module Management Process

The module system follows a clear workflow:

1. **Loading Modules**: The framework scans the modules directory and loads all available modules
2. **Staging Modules**: The user selects which modules to use for the current analysis session
3. **Compiling Modules**: The framework combines all staged modules into a single JavaScript file
4. **Execution**: The compiled script is injected into the target application via Frida

The scratchpad module provides a special area for adding custom code snippets during an analysis session.

Sources: [medusa.py:203-269](), [medusa.py:173-184](), [medusa.py:436-447]()

## Native Library Handler

For analyzing native code within applications, Medusa provides the `nativeHandler` class that enables various operations:

```mermaid
graph LR
    subgraph "nativeHandler"
        constructor["Constructor"]
        getModules["getModules()<br>Enumerate Libraries"]
        loadLibrary["loadLibrary()<br>Force Load Library"]
        memops["memops()<br>Memory Operations"]
        dump["dump()<br>Memory Dumping"]
    end
    
    subgraph "Operations"
        enumerate["enumerate<br>Export Functions"]
        memory["memraw<br>Raw Memory Access"]
        read["read_memory()<br>Memory Reading"]
        write["write_memory()<br>Memory Writing"]
        scan["scan_memory()<br>Pattern Scanning"]
    end
    
    constructor --> getModules
    constructor --> loadLibrary
    constructor --> memops
    memops --> read
    memops --> write
    memops --> scan
    memops --> dump
    
    medusa["medusa.py<br>Parser Class"] --> constructor
    
    subgraph "Target Application"
        native_libs["Native Libraries"]
        memory_regions["Memory Regions"]
    end
    
    getModules --> native_libs
    enumerate --> native_libs
    memory --> memory_regions
    read --> memory_regions
    write --> memory_regions
    scan --> memory_regions
    dump --> memory_regions
```

The native handler supports multiple operations:
- Enumerating loaded libraries
- Listing exported functions
- Reading and writing memory
- Searching for patterns in memory
- Dumping memory regions

This component bridges the gap between the high-level analysis performed by Medusa's JavaScript modules and the low-level native code within applications.

Sources: [libraries/natives.py:16-481](), [medusa.py:241-333]()

## Database System for Analysis Results

For `mango.py`, the analysis results are stored in a SQLite database through the `apk_db` class:

```mermaid
graph TD
    subgraph "Database Components"
        db["apk_db<br>SQLite Database"]
        guava["Guava<br>Analysis Engine"]
        parser["parser (mango.py)"]
    end
    
    parser --> guava
    parser --> db
    guava --> db
    
    subgraph "Database Tables"
        application["Application<br>Main App Info"]
        permissions["Permissions"]
        activities["Activities"]
        services["Services"]
        providers["Providers"]
        receivers["Receivers"]
        alias["ActivityAlias"]
        filters["IntentFilters"]
        notes["Notes"]
        secrets["Secrets"]
    end
    
    db --- application
    db --- permissions
    db --- activities
    db --- services
    db --- providers
    db --- receivers
    db --- alias
    db --- filters
    db --- notes
    db --- secrets
    
    subgraph "Analysis Functions"
        fill_app["fill_application_attributes()"]
        fill_perms["fill_permissions()"]
        fill_acts["fill_activities()"]
        fill_servs["fill_services()"]
        fill_provs["fill_providers()"]
        fill_recvs["fill_receivers()"]
        fill_alias["fill_activity_alias()"]
        fill_intents["fill_intent_filters()"]
        fill_secrets["fill_secrets()"]
    end
    
    guava --> fill_app
    guava --> fill_perms
    guava --> fill_acts
    guava --> fill_servs
    guava --> fill_provs
    guava --> fill_recvs
    guava --> fill_alias
    guava --> fill_intents
    guava --> fill_secrets
    
    fill_app --> application
    fill_perms --> permissions
    fill_acts --> activities
    fill_servs --> services
    fill_provs --> providers
    fill_recvs --> receivers
    fill_alias --> alias
    fill_intents --> filters
    fill_secrets --> secrets
```

The database system enables:
- Storage of application metadata and components
- Tracking of security-relevant details like permissions and exported components
- Queries to identify potential security issues or entry points
- Persistence of analysis results for future reference

Sources: [libraries/db.py:1-209](), [libraries/libguava.py:68-391](), [libraries/libmango.py:220-244]()

## Frida Integration

The core of Medusa's dynamic analysis capabilities is its integration with Frida, which enables runtime instrumentation of applications.

```mermaid
sequenceDiagram
    participant User
    participant Medusa as "medusa.py Parser Class"
    participant ModManager as "ModuleManager"
    participant Frida
    participant App as "Target Application"
    
    User->>Medusa: add/use modules
    User->>Medusa: compile
    Medusa->>ModManager: compile()
    ModManager-->>Medusa: JavaScript code
    Medusa->>Medusa: Write to agent.js
    
    User->>Medusa: run [package]
    alt spawn process
        Medusa->>Frida: spawn(package)
        Frida-->>Medusa: process ID
    else attach to running process
        Medusa->>Frida: attach(pid)
    end
    
    Medusa->>Frida: create_script(agent.js)
    Frida->>App: Inject instrumentation
    App-->>Frida: Events/callbacks
    Frida-->>Medusa: Messages
    Medusa->>User: Display results
```

Key aspects of Frida integration:
- Compiled modules are converted to JavaScript code that Frida can execute
- Frida can either spawn a new process for the application or attach to a running one
- Communication between Medusa and the instrumented application happens through Frida's messaging system
- Instrumentation can monitor, modify, or extend application behavior at runtime

Sources: [medusa.py:203-269](), [medusa.py:622-702]()

## Component Interaction Across Platforms

Medusa supports both Android and iOS platforms through specialized implementations:

| Feature | Android Support (medusa.py) | iOS Support (medusa_ios.py) |
|---------|----------------------------|----------------------------|
| Module System | Full support with Android-specific modules | Dedicated iOS modules with `.imed` extension |
| Native Analysis | Complete support for native library analysis | Basic support for native code |
| Device Interaction | Uses ADB for device communication | Uses direct Frida connection |
| UI Framework | CMD2-based interactive CLI | CMD2-based interactive CLI |
| Core Libraries | Full suite including natives, module management | Subset focused on iOS specifics |

The system includes platform-specific JavaScript core files (`android_core.js` vs `ios_core.js`) that provide the foundation for each platform's instrumentation capabilities.

Sources: [medusa.py:1-51](), [medusa_ios.py:1-51](), [medusa.py:140-156](), [medusa_ios.py:140-156]()

## Integration with External Tools

Medusa integrates with various external tools to enhance its functionality:

```mermaid
graph LR
    subgraph "Medusa Framework"
        medusa["medusa.py"]
        mango["mango.py"]
    end
    
    subgraph "External Dependencies"
        frida["Frida"]
        adb["ADB"]
        apktool["APKTool"]
        trufflehog["TruffleHog"]
        jdb["JDB"]
        zipalign["ZipAlign"]
        apksigner["APKSigner"]
    end
    
    medusa --> frida
    medusa --> adb
    
    mango --> adb
    mango --> apktool
    mango --> trufflehog
    mango --> jdb
    mango --> zipalign
    mango --> apksigner
    
    subgraph "Target Environment"
        device["Mobile Device"]
        apps["Applications"]
    end
    
    frida -.-> device
    adb -.-> device
    device --> apps
```

Medusa and Mango leverage these external tools to:
- Instrument applications at runtime (Frida)
- Communicate with devices (ADB)
- Unpack and analyze APK files (APKTool)
- Detect secrets in application code (TruffleHog)
- Debug application processes (JDB)
- Modify and sign application packages (ZipAlign, APKSigner)

Sources: [libraries/libmango.py:38-94](), [mango.py:22-37]()

## Conclusion

The core components of the Medusa framework work together to provide a comprehensive system for dynamic analysis of mobile applications. The modular design allows for extensibility while the tight integration with tools like Frida enables powerful runtime analysis capabilities.

For detailed information about specific components, refer to the dedicated pages:
- For more on medusa.py, see [medusa.py - Dynamic Analysis Framework](#2.1)
- For more on mango.py, see [mango.py - APK Analysis Tool](#2.2)
- For more on native library analysis, see [Native Library Analysis](#2.3)

---

