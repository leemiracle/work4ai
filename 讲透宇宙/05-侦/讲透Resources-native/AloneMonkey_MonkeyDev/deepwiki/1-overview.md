<!-- source: DeepWiki mcp.deepwiki.com · repo AloneMonkey/MonkeyDev · page 1 Overview · fetched 2026-11-16 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE](LICENSE)
- [README.md](README.md)
- [change.log](change.log)

</details>



MonkeyDev is a comprehensive toolkit for iOS application development and modification without requiring a jailbroken device. It is an enhanced version of iOSOpenDev, providing a streamlined workflow for iOS app analysis, modification, and debugging. This page introduces the core purpose and components of MonkeyDev.

## Purpose and Capabilities

MonkeyDev enables developers to:

1. Develop and test iOS tweaks without jailbreaking devices
2. Analyze and modify existing iOS applications
3. Inject custom code into third-party applications
4. Debug iOS applications with enhanced tools
5. Create CaptainHook Tweaks, Logos Tweaks, and Command-line Tools

The framework accomplishes these tasks through a combination of command-line utilities, build scripts, and runtime libraries that manipulate iOS application binaries and provide hooking capabilities at runtime.

Sources: [README.md:3-8]()

## Core Components

MonkeyDev consists of several key subsystems working together:

```mermaid
graph TD
    A["MonkeyDev"] --> B["Command-Line Tools"]
    A --> C["iOS App Packaging"]
    A --> D["Framework Components"]
    A --> E["Installation/Configuration"]
    
    B --> B1["md CLI Tool"]
    B --> B2["monkeyparser Utility"]
    
    C --> C1["pack.sh Script"]
    C --> C2["mpack.sh Script"]
    
    D --> D1["libsubstrate.dylib"]
    D --> D2["libcycript.dylib"]
    D --> D3["RevealServer.framework"]
    D --> D4["FridaGadget.dylib"]
    
    E --> E1["md-install"]
    E --> E2["md-update"]
    E --> E3["MDConfig.plist"]
```

The diagram above illustrates the primary components of MonkeyDev:

1. **Command-Line Tools**: Utilities for managing MonkeyDev and processing iOS applications
2. **iOS App Packaging**: Scripts for modifying, injecting code into, and re-signing iOS applications
3. **Framework Components**: Dynamic libraries that provide runtime functionality like method hooking
4. **Installation/Configuration**: Tools for setting up and configuring the MonkeyDev environment

Sources: [README.md:5-8](), [change.log:1-4]()

## Application Modification Workflow

One of MonkeyDev's primary functions is modifying iOS applications to include custom code and debugging tools. The following diagram illustrates this process:

```mermaid
flowchart TD
    A["iOS App Binary"] --> B["pack.sh"]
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
    I --> J["Modified iOS App"]
    
    subgraph "MonkeyDev Process"
        B
        MP["monkeyparser"]
    end
    
    B <--> MP
```

This workflow demonstrates how MonkeyDev processes an iOS application:

1. An iOS application binary is provided as input
2. The `pack.sh` script processes the application with assistance from `monkeyparser`
3. Various dynamic libraries can be injected into the application
4. Application metadata is updated via Info.plist modifications
5. The application is code-signed for installation on non-jailbroken devices
6. The result is a modified iOS application with injected code and debugging capabilities

Sources: [README.md:19-20](), [change.log:3-7]()

## Runtime Architecture

When a MonkeyDev-modified application runs, the injected components enable various runtime capabilities:

```mermaid
graph TD
    A["Modified iOS App"] --> B["App Binary"]
    A --> C["Frameworks Directory"]
    
    C --> D["libTargetNameDylib.dylib"]
    C --> E["libsubstrate.dylib"]
    C --> F["RevealServer.framework"]
    C --> G["libcycript.dylib"]
    
    B --> H{"App Execution"}
    H --> I["Original App Code"]
    H --> J["Injected Code"]
    
    J --> K["Function Hooking via substrate"]
    J --> L["UI Inspection via Reveal"]
    J --> M["Runtime Scripting via Cycript"]
    J --> N["Dynamic Instrumentation via Frida"]
```

This diagram shows the runtime components of a MonkeyDev-modified application:

1. **libTargetNameDylib.dylib**: Custom code injected by the developer
2. **libsubstrate.dylib**: Provides method hooking capabilities
3. **RevealServer.framework**: Enables UI inspection with Reveal
4. **libcycript.dylib**: Allows runtime JavaScript scripting

These components intercept and modify the application's behavior during execution, enabling developers to analyze and modify the application at runtime.

Sources: [README.md:7-8](), [README.md:19-20](), [change.log:11-14]()

## Feature Evolution

MonkeyDev has evolved significantly over time, with major feature additions in each version:

| Version | Key Features Added |
|---------|-------------------|
| 3.0     | Replaced restore-symbol, optool, unsign with monkeyparser |
| 3.3     | Added SSH password customization support |
| 3.5     | Added app and framework verification |
| 3.6     | Improved class-dump and restore-symbol integration |
| 3.8     | Added Debug/Release mode selection |
| 4.0     | Optimized directory structure, added quick re-signing |
| 4.1     | Integrated frida-ios-dump |
| 4.2     | Enhanced cycript with network script download |
| 4.3     | Added MDConfig.plist for configuration |
| 4.4     | Added support for executing cycript scripts through code |

Sources: [change.log:3-14]()

## Integration with Development Tools

MonkeyDev integrates with various development tools to provide a complete workflow:

1. **Xcode Integration**: MonkeyDev provides Xcode templates for different project types
2. **CocoaPods Support**: Allows integration of third-party SDKs and non-jailbreak plugins
3. **Command Line Workflow**: The `md` command provides a unified interface for various operations
4. **Debugging Tools**: Integration with tools like Reveal, Cycript, and Frida

For detailed information about installation and setup, see [Installation and Setup](#2). For information about specific components, refer to [Command-Line Tools](#3), [iOS Application Packaging](#4), and [Frameworks and Libraries](#5).

Sources: [README.md:17-21](), [change.log:1-2]()

## License and Disclaimer

MonkeyDev is released under the GNU General Public License v3.0, which allows free use, modification, and distribution with certain conditions. The project author provides a disclaimer that the software is for technical exchange only and prohibits commercial and illegal use.

Sources: [README.md:30](), [LICENSE:1-10]()

---

