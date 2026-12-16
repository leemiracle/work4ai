<!-- source: DeepWiki mcp.deepwiki.com · repo AloneMonkey/MonkeyDev · page 6 Target Application · fetched 2026-11-16 -->

# Target Application

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Resource/TargetApp.app/Assets.car](Resource/TargetApp.app/Assets.car)
- [Resource/TargetApp.app/TargetApp](Resource/TargetApp.app/TargetApp)

</details>



## Overview

The Target Application is a critical component within the MonkeyDev framework, serving as the container or destination for iOS application modification operations. It represents the iOS application binary that will be modified, injected with dynamic libraries, and repackaged as part of the MonkeyDev workflow.

This document covers the technical specification of the target application structure, its role in the MonkeyDev ecosystem, and how it integrates with the iOS application packaging system. For information about modifying specific aspects of target applications, see [Development Guide](#7) and [iOS Application Packaging](#4).

Sources: Resource/TargetApp.app/Assets.car

## Role in MonkeyDev Workflow

The Target Application serves as the foundation for MonkeyDev's non-jailbreak iOS application modification capabilities. It is the binary that undergoes transformation through the injection of dynamic libraries and code modifications.

```mermaid
flowchart TD
    A["iOS App (.ipa)"] --> B["pack.sh"]
    B --> C{"Insert dylibs?"}
    C -->|"Yes"| D["Insert libsubstrate.dylib"]
    C -->|"Yes"| E["Insert Custom Dylib"]
    C -->|"Yes"| F["Insert Debug Tools"]
    C -->|"No"| G["Skip Injection"]
    D --> H["Update Info.plist"]
    E --> H
    F --> H
    G --> H
    H --> I["Code Signing"]
    I --> J["Modified Target Application"]
    
    subgraph "MonkeyDev Processing"
        B
        C
        D
        E
        F
        G
        H
        I
    end
```

The diagram above illustrates how a standard iOS application is transformed into a modified target application through MonkeyDev's processing pipeline. The target application is the result of this process, containing the original application code along with injected libraries and modifications.

Sources: Resource/TargetApp.app/Assets.car

## Target Application Structure

The Target Application maintains the standard iOS application bundle structure, with additional components injected by MonkeyDev. The following diagram illustrates this structure:

```mermaid
graph TD
    A["TargetApp.app"] --> B["Binary Executable"]
    A --> C["Frameworks/"]
    A --> D["Info.plist"]
    A --> E["Assets.car"]
    A --> F["Other Resources"]
    
    C --> G["libTargetNameDylib.dylib"]
    C --> H["libsubstrate.dylib"]
    C --> I["RevealServer.framework"]
    C --> J["libcycript.dylib"]
    C --> K["FridaGadget.dylib"]
    
    B --> L["Original App Code"]
    B --> M["Injected Code"]
    
    M --> N["Hook Functions"]
    M --> O["UI Inspection"]
    M --> P["Runtime Scripting"]
```

This diagram shows the internal structure of a modified target application, including the primary binary executable, the frameworks directory containing injected dynamic libraries, and various resource files. The most important component is the frameworks directory, which houses the dynamic libraries responsible for modifying the application's behavior at runtime.

Sources: Resource/TargetApp.app/Assets.car

## Runtime Architecture

When a target application is launched, the injected dynamic libraries are loaded along with the original application code, enabling the modified behaviors and debugging capabilities that MonkeyDev provides.

```mermaid
sequenceDiagram
    participant U as "User"
    participant S as "iOS System"
    participant A as "Target App Binary"
    participant D as "libTargetNameDylib.dylib"
    participant SB as "libsubstrate.dylib"
    participant R as "RevealServer.framework"
    participant C as "libcycript.dylib"
    
    U->>S: Launch App
    S->>A: Load Binary
    A->>SB: Load Substrate
    A->>D: Load Custom Dylib
    A->>R: Load Reveal (if enabled)
    A->>C: Load Cycript (if enabled)
    
    SB->>A: Hook System Functions
    D->>A: Hook App Functions
    
    Note over A,D: App runs with modified behavior
    
    U->>R: Connect Reveal Inspector
    R->>A: Inspect UI Hierarchy
    
    U->>C: Connect Cycript Session
    C->>A: Execute Runtime Scripts
```

This sequence diagram illustrates the runtime loading and execution flow of a modified target application, showing how the different components interact during application launch and execution.

Sources: Resource/TargetApp.app/Assets.car

## Integration with MonkeyDev Tools

The target application is processed and modified using several key tools within the MonkeyDev ecosystem:

| Tool | Function | Target Application Integration |
|------|----------|--------------------------|
| pack.sh | Main packaging script | Processes the target app, injects dylibs, and handles code signing |
| monkeyparser | Binary modification utility | Analyzes and modifies the target application binary |
| class-dump | Class information extraction | Extracts Objective-C class information from the target application |
| md CLI | Command-line interface | Provides unified interface for managing target applications |

The target application serves as both input and output for these tools, undergoing transformation at each step of the process.

Sources: Resource/TargetApp.app/Assets.car

## Sample Target Application

MonkeyDev includes a sample Target Application (TargetApp.app) with a basic user interface that can be used for testing and experimentation. This sample application includes the necessary resources for developers to understand how MonkeyDev modifies iOS applications.

```mermaid
graph TD
    A["TargetApp.app"] --> B["AppIcon"]
    A --> C["Main Interface"]
    A --> D["Test Functions"]
    
    B --> B1["Icon Resources in Assets.car"]
    
    C --> C1["Main View Controller"]
    C --> C2["Navigation Elements"]
    
    D --> D1["Hookable Methods"]
    D --> D2["UI Components"]
```

The sample target application provides a controlled environment for developers to learn and experiment with MonkeyDev's capabilities before applying them to production applications.

Sources: Resource/TargetApp.app/Assets.car

## Assets and Resources

The target application contains various resources typical of an iOS application, including:

1. **Assets.car**: A compiled asset catalog containing images, icons, and other visual resources
2. **Info.plist**: Configuration file with application metadata
3. **UI Components**: Views, controllers, and other interface elements
4. **Executable Code**: The application's compiled binary code

When MonkeyDev processes a target application, it may modify these resources as needed to support the injected functionality.

Sources: Resource/TargetApp.app/Assets.car

## Development Workflow

Developers typically use the target application as part of the following workflow:

```mermaid
flowchart LR
    A["Original iOS App"] --> B["Import into MonkeyDev"]
    B --> C["Create Tweak Project"]
    C --> D["Develop Code Modifications"]
    D --> E["Build & Package"]
    E --> F["Modified Target App"]
    F --> G["Test on Device"]
    G -->|"Iterate"| D
```

This workflow demonstrates how developers use MonkeyDev to modify target applications, from importing the original app through to testing the modified version on a device.

Sources: Resource/TargetApp.app/Assets.car

## UI Components

The Target Application includes various UI components that can be modified and extended through MonkeyDev. For detailed information about these components, see [UI Components](#6.1).

The basic structure of the UI components in the target application follows standard iOS application architecture:

```mermaid
graph TD
    A["Application Delegate"] --> B["Window"]
    B --> C["Root View Controller"]
    C --> D["Navigation Controller"]
    D --> E["View Controllers"]
    E --> F["Views"]
    F --> G["UI Controls"]
    
    G --> G1["Buttons"]
    G --> G2["Labels"]
    G --> G3["Text Fields"]
    G --> G4["Tables"]
    G --> G5["Other Controls"]
```

This diagram illustrates the hierarchy of UI components in a typical iOS application, which applies to the target application within MonkeyDev.

Sources: Resource/TargetApp.app/Assets.car

## Summary

The Target Application is the iOS application binary that MonkeyDev modifies through dynamic library injection and code modification. It serves as both input and output for the MonkeyDev workflow, providing the foundation for creating tweaked iOS applications without requiring a jailbreak. Understanding the structure and role of the target application is essential for effectively utilizing MonkeyDev's capabilities.

---

