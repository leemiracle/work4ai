# Page: Overview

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

# Page: Features and Capabilities

# Features and Capabilities

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE](LICENSE)
- [README.md](README.md)
- [change.log](change.log)

</details>



This document provides a comprehensive overview of the features and capabilities offered by MonkeyDev, a non-jailbreak iOS development toolkit. For information about installation procedures, see [Installation and Setup](#2), and for system architecture details, see [System Architecture](#1.2).

## Core Features

MonkeyDev is a powerful framework for iOS application development and modification that works without requiring a jailbroken device. It builds upon the foundation of iOSOpenDev with significant improvements in usability and functionality.

The core features of MonkeyDev include:

- Development of iOS tweaks and tools without jailbreaking
- Injection of dynamic libraries into iOS applications
- Reverse engineering capabilities for iOS applications
- Debugging support for both original and modified applications
- Integration with multiple analysis and development tools

```mermaid
graph TD
    A["MonkeyDev Core Features"] --> B["Tweak Development"]
    A --> C["App Modification"]
    A --> D["Reverse Engineering"]
    A --> E["Debugging Tools"]
    
    B --> B1["CaptainHook Tweak"]
    B --> B2["Logos Tweak"]
    B --> B3["Command-line Tool"]
    
    C --> C1["Dylib Injection"]
    C --> C2["Code Signing"]
    C --> C3["Resource Handling"]
    
    D --> D1["class-dump"]
    D --> D2["monkeyparser"]
    D --> D3["restore-symbol"]
    
    E --> E1["Cycript Integration"]
    E --> E2["Reveal Integration"]
    E --> E3["FridaGadget Integration"]
```

Sources: [README.md:5-8]()

## Development Capabilities

MonkeyDev supports multiple development approaches, allowing developers to create various types of iOS modifications:

| Development Type | Description |
|-----------------|-------------|
| CaptainHook Tweak | Method hooking using CaptainHook syntax |
| Logos Tweak | Method hooking using Logos syntax (from Theos) |
| Command-line Tool | Creating command-line utilities for iOS |

All development can be done within Xcode, providing a familiar environment for iOS developers with full access to debugging tools and code completion.

Sources: [README.md:7](), [README.md:18]()

## App Modification Capabilities

One of MonkeyDev's most powerful features is its ability to modify existing iOS applications without requiring a jailbreak. This process involves:

```mermaid
flowchart TD
    A["Original iOS App"] --> B["MonkeyDev Processing"]
    B --> C{"Insert Components"}
    C -->|"1"| D["Inject Custom Dylib"]
    C -->|"2"| E["Add Debugging Tools"]
    C -->|"3"| F["Modify Resources"]
    D --> G["Re-Sign Application"]
    E --> G
    F --> G
    G --> H["Modified iOS App"]
    
    subgraph "Injected Components"
        I["libsubstrate.dylib"]
        J["Custom Hooks"]
        K["RevealServer.framework"]
        L["Cycript Runtime"]
        M["FridaGadget.dylib"]
    end
    
    D --- I
    D --- J
    E --- K
    E --- L
    E --- M
```

The app modification process allows developers to:

1. Automatically integrate class-dump functionality to extract Objective-C class information
2. Restore symbols in stripped binaries for better analysis
3. Inject custom dynamic libraries for runtime modification
4. Add debugging tools like Reveal and Cycript
5. Re-sign the application for installation on non-jailbroken devices

Sources: [README.md:19](), [change.log:7-8]()

## Reverse Engineering Tools

MonkeyDev incorporates several powerful reverse engineering tools:

### monkeyparser

The `monkeyparser` utility serves as an all-in-one binary analysis and modification tool, replacing several separate utilities:

- Verifies if iOS apps and frameworks are decrypted
- Performs symbol restoration for stripped binaries
- Handles binary modification tasks previously requiring separate tools

### class-dump

Integrated class-dump functionality automatically extracts Objective-C class information from target applications, facilitating analysis and understanding of the target app's structure.

Sources: [change.log:3](), [change.log:7](), [README.md:19]()

## Debugging Capabilities

MonkeyDev provides extensive debugging capabilities for iOS applications:

```mermaid
graph TD
    A["Debugging Capabilities"] --> B["Runtime Analysis"]
    A --> C["UI Inspection"]
    A --> D["Dynamic Instrumentation"]
    A --> E["Application Dumping"]
    
    B --> B1["Cycript Integration"]
    B1 --> B11["Runtime Scripting"]
    B1 --> B12["Object Inspection"]
    B1 --> B13["Method Swizzling"]
    
    C --> C1["RevealServer Framework"]
    C1 --> C11["View Hierarchy"]
    C1 --> C12["Layout Inspection"]
    C1 --> C13["Runtime Modifications"]
    
    D --> D1["FridaGadget Integration"]
    D1 --> D11["JavaScript Injection"]
    D1 --> D12["Function Hooking"]
    D1 --> D13["Memory Analysis"]
    
    E --> E1["frida-ios-dump"]
    E1 --> E11["Decrypt IPA"]
    E1 --> E12["Extract Resources"]
```

The debugging tools included in MonkeyDev allow developers to:

1. Use Cycript for runtime scripting and manipulation
2. Inspect and modify the application's user interface with Reveal
3. Perform dynamic instrumentation using Frida
4. Extract and decrypt applications using frida-ios-dump

MonkeyDev configures these tools differently for Debug and Release builds:
- Debug builds include Cycript and Reveal for in-depth analysis
- Release builds can exclude these tools for smaller package size

Sources: [README.md:19-20](), [change.log:9](), [change.log:11-12]()

## Configuration Options

MonkeyDev can be configured through the `MDConfig.plist` file, allowing customization of the build and injection process. This provides flexibility in how tools are integrated into applications.

Some configuration options include:

| Configuration | Description |
|--------------|-------------|
| Build Type | Debug or Release configuration |
| Integration Tools | Which tools to include (Cycript, Reveal, etc.) |
| Code Signing | Signing identity and provisioning profile settings |
| SSH Settings | Remote device connection settings including passwords |

Sources: [change.log:13](), [change.log:5]()

## CocoaPods Integration

MonkeyDev supports integration via CocoaPods, allowing developers to:

1. Use third-party SDKs in non-jailbreak tweaks
2. Access a private repository of non-jailbreak tweak libraries
3. Simplify the distribution and integration of iOS modification components

This feature effectively creates a non-jailbreak tweak and SDK distribution platform using the familiar CocoaPods dependency manager.

Sources: [README.md:21](), [README.md:26]()

## Version History and Evolution

MonkeyDev has evolved through several versions, each adding significant capabilities:

| Version | Major Features Added |
|---------|---------------------|
| 3.0 | Replaced multiple tools with monkeyparser |
| 3.3 | Added SSH password support |
| 3.5 | Added app/framework verification |
| 3.8 | Added Debug/Release configuration options |
| 4.0 | Optimized directory structure, added quick re-signing |
| 4.1 | Integrated frida-ios-dump |
| 4.2 | Enhanced Cycript with network script loading |
| 4.3 | Added MDConfig.plist configuration |
| 4.4 | Added code-based Cycript script execution |

Sources: [change.log:3-14]()

## Summary

MonkeyDev provides a comprehensive suite of tools for iOS application development, modification, reverse engineering, and debugging without requiring a jailbroken device. Its features span from tweak development to application analysis, with continuous improvements adding more capabilities with each version.

The platform bridges the gap between jailbreak and non-jailbreak development, allowing developers to create sophisticated iOS modifications while maintaining the convenience of the Xcode development environment.

Sources: [README.md](), [change.log]()

---

# Page: System Architecture

# System Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE](LICENSE)
- [README.md](README.md)
- [Tools/pack.sh](Tools/pack.sh)
- [bin/md](bin/md)
- [bin/monkeyparser](bin/monkeyparser)

</details>



This document provides a comprehensive overview of the MonkeyDev system architecture, explaining how its components interact to enable iOS application modification without jailbreaking. For information about installing MonkeyDev, see [Installation and Setup](#2), and for details about specific tools, see [Command-Line Tools](#3).

## Core Components Overview

MonkeyDev is structured around several key components that work together to enable non-jailbreak iOS app modification.

```mermaid
graph TD
    subgraph "MonkeyDev Core Components"
        A["Command-Line Tools"] --> A1["md CLI Tool"]
        A --> A2["monkeyparser Utility"]
        
        B["iOS App Packaging"] --> B1["pack.sh Script"]
        
        C["Framework Components"] --> C1["libsubstrate.dylib"]
        C --> C2["libcycript.dylib"]
        C --> C3["RevealServer.framework"]
        C --> C4["FridaGadget.dylib"]
        
        D["Installation/Configuration"] --> D1["md-install"]
        D --> D2["md-update"]
        D --> D3["MDConfig.plist"]
    end
    
    B1 --> A2
    A1 --> B1
```

Sources: [README.md:7-8](), [bin/md:1-15](), [Tools/pack.sh:1-20]()

## Application Modification Workflow

The core functionality of MonkeyDev is modifying iOS applications by injecting dynamic libraries and applying necessary changes for non-jailbroken execution.

```mermaid
flowchart TD
    subgraph "Input Sources"
        A1["Target App (.app)"]
        A2["Target App (.ipa)"]
        A3["App from Device"]
    end
    
    subgraph "pack.sh Processing"
        B["Verification"]
        C["Copy to Build Path"]
        D{"Insert dylibs?"}
        E["Insert Custom Dylib"]
        F["Insert Framework Libraries"]
        G["Update Info.plist"]
        H["Code Signing"]
    end
    
    subgraph "Output"
        I["Modified iOS App"]
        J["Installation Package (.deb)"]
    end
    
    A1 --> B
    A2 --> B
    A3 --> B
    B --> C
    C --> D
    D -->|"Yes (MONKEYDEV_INSERT_DYLIB=YES)"| E
    D -->|"No"| G
    E --> F
    F --> G
    G --> H
    H --> I
    I --> J
```

Sources: [Tools/pack.sh:67-224]()

### App Modification Steps

The app modification process centers around the `pack.sh` script, which performs these key operations:

1. **Verification**: The target app is verified using `monkeyparser`
2. **Preparation**: The app is copied to the build directory
3. **Injection**: Custom dylib and framework libraries are injected
4. **Configuration**: Info.plist is updated with necessary changes
5. **Signing**: The modified app is code-signed using either `ldid` or `codesign`

| Parameter | Purpose | Default |
|-----------|---------|---------|
| MONKEYDEV_INSERT_DYLIB | Controls whether dylibs are inserted | YES |
| MONKEYDEV_TARGET_APP | Specifies target app path | Optional |
| MONKEYDEV_ADD_SUBSTRATE | Controls addition of substrate library | YES |
| MONKEYDEV_DEFAULT_BUNDLEID | Controls bundle ID modification | NO |

Sources: [Tools/pack.sh:24-28](), [Tools/pack.sh:146-156]()

## Command-Line Infrastructure

The `md` command-line tool serves as the primary interface for MonkeyDev operations, including Xcode build phase integration.

```mermaid
flowchart TD
    subgraph "md Command-Line Tool"
        A["md CLI Tool"]
        B["Action Handling"]
        C["Xcode Build Phase"]
        D["Logos Processing"]
    end
    
    subgraph "Build Scripts"
        E["xcodeBuildPhase"]
        F["xcodeBuildPhase_Logos"]
        G["buildPackage"]
        H["signCode"]
        I["managePackageOnDevice"]
    end
    
    subgraph "monkeyparser Functions"
        J["verify"]
        K["install"]
        L["unrestrict"]
        M["codesign"]
    end
    
    A --> B
    B --> C
    B --> D
    C --> E
    D --> F
    E --> G
    E --> H
    G --> I
    E --> J
    E --> K
    E --> L
    E --> M
```

Sources: [bin/md:39-47](), [bin/md:719-873](), [bin/md:679-716]()

### Xcode Build Phase Integration

The `md` tool integrates with Xcode through build phases that are automatically included in projects created from MonkeyDev templates.

1. **Logos Processing**: Processes `.xm` and `.x` files using Theos's `logos.pl` script
2. **Binary Modification**: Modifies the application binary to inject dylibs
3. **Package Building**: Builds Debian packages for distribution
4. **Device Installation**: Installs packages on connected devices

Sources: [bin/md:680-716](), [bin/md:719-873]()

## Runtime Architecture

When a MonkeyDev-modified application runs, the injected components alter its behavior through several mechanisms.

```mermaid
graph TD
    subgraph "Modified iOS App"
        A["App Binary"]
        B["Frameworks Directory"]
        
        B --> C["libTargetNameDylib.dylib"]
        B --> D["libsubstrate.dylib"]
        B --> E["RevealServer.framework"]
        B --> F["libcycript.dylib"]
        B --> G["FridaGadget.dylib"]
        
        A --> H{"App Execution"}
        H --> I["Original App Code"]
        H --> J["Injected Code"]
        
        J --> K["Function Hooking via substrate"]
        J --> L["UI Inspection via Reveal"]
        J --> M["Runtime Scripting via Cycript"]
        J --> N["Dynamic Instrumentation via Frida"]
    end
```

Sources: [Tools/pack.sh:146-156](), [README.md:7-8]()

### Injected Libraries

MonkeyDev injects several libraries into the target application to enable various modification capabilities:

| Library | Purpose | Injection Control |
|---------|---------|------------------|
| libTargetNameDylib.dylib | Custom code for app modification | Always inserted if MONKEYDEV_INSERT_DYLIB=YES |
| libsubstrate.dylib | Function hooking framework | Controlled by MONKEYDEV_ADD_SUBSTRATE |
| RevealServer.framework | UI inspection and analysis | Only in Debug builds |
| libcycript.dylib | Runtime scripting and exploration | Only in Debug builds |
| FridaGadget.dylib | Dynamic instrumentation and analysis | Optional |

Sources: [Tools/pack.sh:146-156]()

## Dynamic Library Injection Process

The process of injecting dynamic libraries into an iOS application involves several critical steps handled by the `monkeyparser` utility.

```mermaid
flowchart TD
    A["pack.sh"] -->|"Identifies"| B["App Binary Path"]
    B --> C["monkeyparser install"]
    B --> D["monkeyparser unrestrict"]
    
    C -->|"@executable_path/Frameworks/lib*.dylib"| E["Binary Modification"]
    D --> F["Binary Unrestriction"]
    
    E --> G["Modified Binary"]
    F --> G
    
    G --> H["Code Signing"]
```

Sources: [Tools/pack.sh:171-177]()

The key injection steps in `pack.sh` are:

1. Identifying the app binary from Info.plist
2. Calling `monkeyparser install` to modify the binary load commands
3. Calling `monkeyparser unrestrict` to modify the binary security settings
4. Setting proper executable permissions
5. Re-signing the binary

Sources: [Tools/pack.sh:171-177]()

## Installation and Update System

MonkeyDev includes a complete installation and update system managed through the `md` command.

```mermaid
flowchart TD
    A["User"] -->|"Install"| B["md-install"]
    A -->|"Update"| C["md-update"]
    A -->|"Uninstall"| D["md-uninstall"]
    
    B --> E["Download Base Components"]
    B --> F["Install Xcode Templates"]
    B --> G["Configure Environment"]
    
    C --> H["Update Components"]
    C --> I["Update Templates"]
    
    D --> J["Remove Components"]
    D --> K["Remove Templates"]
    D --> L["Clean Environment"]
```

Sources: [bin/md:1-15](), [README.md:5-6]()

## Integration with External Tools

MonkeyDev integrates with several external tools to provide its functionality:

| Tool | Purpose | Integration Point |
|------|---------|------------------|
| class-dump | Extract Objective-C class information | During app analysis |
| restore-symbol | Restore symbols in stripped binaries | During app analysis |
| Theos | Logos preprocessing and tweak building | For Logos-based tweaks |
| ldid/codesign | Code signing | During app packaging |
| sshpass | Password-based SSH authentication | For device operations |

Sources: [bin/md:799-801](), [bin/md:279-332](), [bin/md:702-709]()

## Core Configuration Options

MonkeyDev can be configured through several environment variables and build settings:

| Configuration Option | Purpose | Default |
|----------------------|---------|---------|
| MonkeyDevPath | Base installation path | /opt/MonkeyDev |
| MonkeyDevDeviceIP | Target device IP address | localhost |
| MonkeyDevDevicePort | Target device SSH port | 22 |
| MonkeyDevInstallOnAnyBuild | Install after any build | NO |
| MonkeyDevBuildPackageOnAnyBuild | Build package after any build | NO |
| MonkeyDevCopyOnBuild | Copy to device after build | NO |
| MonkeyDevInstallOnProfiling | Install when profiling | NO |
| MonkeyDevkillProcessOnInstall | Process to kill after install | None |
| MonkeyDevClearUiCacheOnInstall | Clear UI cache after install | NO |

Sources: [bin/md:13-19](), [bin/md:746-763](), [bin/md:812-869]()

## Data Flow Architecture

The overall data flow within the MonkeyDev system follows a consistent pattern across its various operations.

```mermaid
flowchart TD
    A["Source App"] --> B["MonkeyDev Processing"]
    C["Custom Code (Dylib)"] --> B
    D["Configuration"] --> B
    
    B --> E["Binary Modification"]
    B --> F["Resource Modification"]
    B --> G["Metadata Modification"]
    
    E --> H["Modified App"]
    F --> H
    G --> H
    
    H --> I["Installation"]
    H --> J["Packaging"]
    
    J --> K["Device Deployment"]
```

Sources: [Tools/pack.sh:67-232](), [bin/md:719-873]()

## Conclusion

MonkeyDev implements a sophisticated architecture that enables iOS application modification without requiring a jailbroken device. By combining binary modification, dynamic library injection, and build process integration, it provides a comprehensive framework for iOS application development and modification.

The key aspects of the architecture are:
1. The modular design separating CLI tools, packaging scripts, and frameworks
2. The flexible injection system for custom code and supporting libraries
3. The seamless integration with Xcode's build process
4. The comprehensive device management and deployment capabilities

---

# Page: Installation and Setup

# Installation and Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE](LICENSE)
- [README.md](README.md)
- [bin/md-install](bin/md-install)
- [bin/md-update](bin/md-update)

</details>



This document provides detailed instructions for installing, updating, and configuring MonkeyDev on your system. MonkeyDev is a non-jailbreak iOS development toolkit that allows you to modify iOS applications without requiring a jailbroken device. For an overview of MonkeyDev's features and capabilities, see [Features and Capabilities](#1.1).

## System Requirements

Before installing MonkeyDev, ensure your system meets the following requirements:

- macOS (10.12 or later recommended)
- Xcode (latest version recommended)
- Command-line tools for Xcode (can be installed via `xcode-select --install`)
- Administrative privileges (installation requires sudo access)

Sources: [README.md:1-10]()

## Installation Process

MonkeyDev uses a script-based installation process that downloads necessary components, sets up directory structures, and configures environment variables.

```mermaid
flowchart TD
    A["Start Installation"] --> B["Run md-install Script"]
    B --> C["Create /opt/MonkeyDev Directory"]
    C --> D["Download Components"]
    
    D --> D1["MonkeyDev Base Files"]
    D --> D2["Xcode Templates"]
    D --> D3["frida-ios-dump"]
    
    D1 --> E["Set up Directory Structure"]
    D2 --> F["Create Symlink to Templates"]
    D3 --> G["Configure Permissions"]
    
    E --> H["Modify User's Shell Profile"]
    F --> H
    G --> H
    
    H --> I["Configure iOS Command Line Tools"]
    I --> J["Installation Complete"]
```

To install MonkeyDev, follow these steps:

1. Open Terminal
2. Download the installation script and run it with administrator privileges:

```bash
sudo git clone https://github.com/AloneMonkey/MonkeyDev.git
cd MonkeyDev
sudo ./bin/md-install
```

The installation script performs the following tasks:

1. Creates `/opt/MonkeyDev` directory
2. Downloads necessary components from GitHub:
   - MonkeyDev base files
   - Xcode templates
   - frida-ios-dump tools
3. Creates a symbolic link from Xcode templates directory to MonkeyDev templates
4. Modifies your shell profile file (.zshrc, .bash_profile, etc.) to set environment variables:
   - `MonkeyDevPath=/opt/MonkeyDev`
   - `MonkeyDevDeviceIP=` (empty by default, can be configured later)
   - Adds `/opt/MonkeyDev/bin` to your PATH
5. Configures support for iOS command line tools in Xcode

You may need to restart your terminal or run `source ~/.zshrc` (or your corresponding profile file) to apply the environment variable changes.

Sources: [bin/md-install:1-377]()

## Directory Structure After Installation

After installation, MonkeyDev creates the following directory structure:

```mermaid
flowchart TD
    A["/opt/MonkeyDev"] --> B["bin/"]
    A --> C["templates/"]
    A --> D["Framework/"]
    
    B --> B1["md"]
    B --> B2["monkeyparser"]
    B --> B3["dump.py"]
    B --> B4["dump.js"]
    B --> B5["md-install"]
    B --> B6["md-update"]
    
    C --> C1["File Templates"]
    C --> C2["Project Templates"]
    
    userHome["User's Home Directory"] --> userTemplates["~/Library/Developer/Xcode/Templates/"]
    userTemplates --> symlink["MonkeyDev (Symlink to /opt/MonkeyDev/templates)"]
```

The installed directory structure includes:

- `/opt/MonkeyDev/bin/`: Contains executable tools and scripts
- `/opt/MonkeyDev/templates/`: Contains Xcode templates for MonkeyDev projects
- A symbolic link from `~/Library/Developer/Xcode/Templates/MonkeyDev` to `/opt/MonkeyDev/templates`

Sources: [bin/md-install:298-335]()

## Updating MonkeyDev

To update an existing MonkeyDev installation to the latest version:

```bash
sudo /opt/MonkeyDev/bin/md-update
```

The update script performs the following tasks:

1. Downloads the latest versions of:
   - MonkeyDev base files
   - Xcode templates
   - frida-ios-dump tools
2. Replaces the existing files with the downloaded ones

You can also update to a specific branch by specifying it as an argument:

```bash
sudo /opt/MonkeyDev/bin/md-update develop
```

Sources: [bin/md-update:1-153]()

## Configuration

### Environment Variables

MonkeyDev uses the following environment variables:

| Variable | Default Value | Purpose |
|----------|---------------|---------|
| `MonkeyDevPath` | `/opt/MonkeyDev` | Base directory for MonkeyDev installation |
| `MonkeyDevDeviceIP` | (empty) | IP address of the iOS device for remote operations |
| `PATH` | (includes `/opt/MonkeyDev/bin`) | System PATH extended to include MonkeyDev tools |

These variables are set in your shell profile file during installation.

### Configuring Device IP

To use remote debugging features, you need to set the `MonkeyDevDeviceIP` variable to your iOS device's IP address:

1. Open your shell profile file (e.g., `~/.zshrc` or `~/.bash_profile`)
2. Find the line `export MonkeyDevDeviceIP=`
3. Update it with your device's IP address, for example: `export MonkeyDevDeviceIP=192.168.1.100`
4. Save the file and reload it with `source ~/.zshrc` (or the appropriate profile file)

Sources: [bin/md-install:339-344]()

## Uninstalling MonkeyDev

To uninstall MonkeyDev:

1. Remove the MonkeyDev directory:
   ```bash
   sudo rm -rf /opt/MonkeyDev
   ```

2. Remove the symbolic link to Xcode templates:
   ```bash
   rm -rf ~/Library/Developer/Xcode/Templates/MonkeyDev
   ```

3. Edit your shell profile file (e.g., `~/.zshrc` or `~/.bash_profile`) to remove:
   - `export MonkeyDevPath=/opt/MonkeyDev`
   - `export MonkeyDevDeviceIP=`
   - The `/opt/MonkeyDev/bin` addition to your PATH

For more detailed information about uninstallation, see the dedicated [Uninstalling MonkeyDev](#2.3) page.

## Troubleshooting

### Common Installation Issues

1. **Permission Denied**: Ensure you're using `sudo` when running installation and update scripts
2. **Download Failures**: Verify your internet connection and try again
3. **Missing Command Line Tools**: Install Xcode command line tools with `xcode-select --install`

### Verification

To verify your installation is working correctly:

1. Open a new terminal window
2. Run `echo $MonkeyDevPath` to confirm the environment variable is set
3. Run `which monkeyparser` to verify the tools are in your PATH

If these commands don't show the expected output, try reloading your shell profile or restart your terminal.

Sources: [bin/md-install:30-47]()

## Next Steps

After successful installation:

1. Launch Xcode
2. Create a new project and you should see MonkeyDev templates available
3. Follow the [Creating Tweaks](#7.1) guide to start developing with MonkeyDev

For more information about the command-line tools included with MonkeyDev, see [Command-Line Tools](#3).

---

# Page: Installing MonkeyDev

# Installing MonkeyDev

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE](LICENSE)
- [README.md](README.md)
- [bin/md-install](bin/md-install)
- [bin/md-update](bin/md-update)

</details>



This document provides detailed instructions for installing MonkeyDev from scratch on macOS. MonkeyDev is a non-jailbreak iOS development toolkit that enables various iOS application modifications. For updating an existing installation, see [Updating MonkeyDev](#2.2).

## Prerequisites

Before installing MonkeyDev, ensure your system meets the following requirements:

| Requirement | Details |
|-------------|---------|
| Operating System | macOS (10.12 Sierra or newer recommended) |
| Xcode | Latest version recommended |
| Command Line Tools | Xcode Command Line Tools must be installed |
| Administrative privileges | Required to create directories in `/opt` |

Sources: [README.md:1-30]()

## Installation Overview

The installation process involves several key steps that download necessary components and configure your environment.

```mermaid
flowchart TD
    A["Check Prerequisites"] --> B["Download MonkeyDev Base"]
    B --> C["Download Xcode Templates"]
    C --> D["Download frida-ios-dump"]
    D --> E["Create Symbolic Links"]
    E --> F["Modify Shell Profile"]
    F --> G["Configure iOS Command Line Tools Support"]
    G --> H["Installation Complete"]

    style A fill:white,stroke:black
    style B fill:white,stroke:black
    style C fill:white,stroke:black
    style D fill:white,stroke:black
    style E fill:white,stroke:black
    style F fill:white,stroke:black
    style G fill:white,stroke:black
    style H fill:white,stroke:black
```

Sources: [bin/md-install:299-376]()

## Installation Steps

### 1. Install Command Line Tools

Ensure Xcode Command Line Tools are installed. Open Terminal and run:

```bash
xcode-select --install
```

### 2. Run the Installation Script

MonkeyDev provides an installation script that handles most of the setup process. You need to run this script with sudo privileges:

```bash
sudo /bin/bash -c "$(curl -fsSL https://raw.githubusercontent.com/AloneMonkey/MonkeyDev/master/bin/md-install)"
```

This command downloads and executes the installation script, which performs the following actions:

```mermaid
flowchart LR
    subgraph "Installation Script"
        A["Download Base Files"] --> B["Set Up Directory Structure"]
        B --> C["Configure Environment"]
        C --> D["Install Tools"]
    end

    subgraph "Directory Structure"
        E["MonkeyDevPath\n/opt/MonkeyDev"] --> F["bin/"]
        E --> G["templates/"]
        E --> H["lib/"]
        E --> I["include/"]
    end

    A -.-> E

    style A fill:white,stroke:black
    style B fill:white,stroke:black
    style C fill:white,stroke:black
    style D fill:white,stroke:black
    style E fill:white,stroke:black
    style F fill:white,stroke:black
    style G fill:white,stroke:black
    style H fill:white,stroke:black
    style I fill:white,stroke:black
```

Sources: [bin/md-install:1-7](), [bin/md-install:299-312]()

### 3. Installation Details

The installation script performs several key operations:

1. **Creates Base Directory**: Establishes `/opt/MonkeyDev` as the main directory
2. **Downloads Core Components**:
   - MonkeyDev base files (from GitHub repository)
   - Xcode templates
   - frida-ios-dump utilities

3. **Creates Symbolic Links**:
   - Links Xcode templates to `~/Library/Developer/Xcode/Templates/MonkeyDev`

4. **Modifies Shell Configuration**:
   - Updates your shell profile (`.zshrc`, `.bash_profile`, etc.) to include:
     - `MonkeyDevPath` environment variable
     - `MonkeyDevDeviceIP` environment variable
     - Adds MonkeyDev's bin directory to your PATH

5. **Configures iOS Command Line Tool Support**:
   - Modifies Xcode specifications to support iOS command line tools

Sources: [bin/md-install:313-375]()

## Installation Components and File Structure

The installation creates the following structure:

| Component | Location | Purpose |
|-----------|----------|---------|
| Main Directory | `/opt/MonkeyDev` | Contains all MonkeyDev files and tools |
| Binaries | `/opt/MonkeyDev/bin` | Contains executable tools like `dump.py` |
| Templates | `/opt/MonkeyDev/templates` | Contains Xcode project templates |
| Frameworks | `/opt/MonkeyDev/Frameworks` | Contains libraries and frameworks |
| User Templates | `~/Library/Developer/Xcode/Templates/MonkeyDev` | Symbolic link to MonkeyDev templates |

Sources: [bin/md-install:15-16](), [bin/md-install:323-335]()

## Environment Variables

The installation script adds several important environment variables to your shell profile:

```bash
export MonkeyDevPath=/opt/MonkeyDev
export MonkeyDevDeviceIP=
export PATH=/opt/MonkeyDev/bin:$PATH
```

These variables are essential for the proper functioning of MonkeyDev tools.

Sources: [bin/md-install:342-344]()

## Installation Component Relationships

The following diagram illustrates how the installed components interact:

```mermaid
graph TD
    A["MonkeyDev Components"] --> B["md-install Script"]
    A --> C["Command Line Tools"]
    A --> D["Xcode Integration"]
    A --> E["iOS App Modification"]
    
    B --> B1["downloadGithubTarball\nFunction"]
    B --> B2["modifyBashProfile\nFunction"]
    B --> B3["configureXcodeSupport\nFunction"]
    
    C --> C1["md CLI Tool\n/opt/MonkeyDev/bin/md"]
    C --> C2["monkeyparser\n/opt/MonkeyDev/bin/monkeyparser"]
    C --> C3["dump.py\n/opt/MonkeyDev/bin/dump.py"]
    
    D --> D1["Xcode Templates\n~/Library/Developer/Xcode/Templates/MonkeyDev"]
    D --> D2["Embedded-Device.xcspec\nModification"]
    
    E --> E1["libsubstrate.dylib"]
    E --> E2["RevealServer.framework"]
    E --> E3["FridaGadget.dylib"]
    
    style A fill:white,stroke:black,stroke-width:2px
    style B fill:white,stroke:black,stroke-width:1px
    style C fill:white,stroke:black,stroke-width:1px
    style D fill:white,stroke:black,stroke-width:1px
    style E fill:white,stroke:black,stroke-width:1px
    style B1 fill:white,stroke:black,stroke-width:1px
    style B2 fill:white,stroke:black,stroke-width:1px
    style B3 fill:white,stroke:black,stroke-width:1px
    style C1 fill:white,stroke:black,stroke-width:1px
    style C2 fill:white,stroke:black,stroke-width:1px
    style C3 fill:white,stroke:black,stroke-width:1px
    style D1 fill:white,stroke:black,stroke-width:1px
    style D2 fill:white,stroke:black,stroke-width:1px
    style E1 fill:white,stroke:black,stroke-width:1px
    style E2 fill:white,stroke:black,stroke-width:1px
    style E3 fill:white,stroke:black,stroke-width:1px
```

Sources: [bin/md-install:111-165](), [bin/md-install:299-312](), [bin/md-install:342-344]()

## Verifying the Installation

After installation, you should verify that everything is working correctly:

1. **Check Environment Variables**:
   Open a new Terminal window and verify that the MonkeyDev environment variables are set:
   ```bash
   echo $MonkeyDevPath
   ```
   This should output `/opt/MonkeyDev`.

2. **Check Xcode Templates**:
   Open Xcode and create a new project. You should see MonkeyDev templates in the template selection window.

3. **Check Binary Tools**:
   Verify that the MonkeyDev command-line tools are available:
   ```bash
   which dump.py
   ```
   This should output a path within `/opt/MonkeyDev/bin`.

Sources: [bin/md-install:342-344]()

## Common Installation Issues

| Problem | Possible Cause | Solution |
|---------|----------------|----------|
| Permission denied | Insufficient privileges | Use `sudo` when running the installation script |
| Script download fails | Network connectivity issues | Check your internet connection and try again |
| Environment variables not set | Shell didn't source profile | Close and reopen Terminal, or manually source your profile file |
| Templates not appearing in Xcode | Symbolic link issue | Check that the link exists and restart Xcode |
| Command not found errors | PATH not updated | Ensure your shell profile has the correct PATH addition |

Sources: [bin/md-install:41-48]()

## Next Steps

After successfully installing MonkeyDev, you can:

1. Explore the Xcode templates to create new MonkeyDev projects
2. Learn how to configure your development environment (see [Configuration](#2.4))
3. Start developing tweaks and modifications using the provided tools (see [Creating Tweaks](#7.1))
4. Use the command-line tools for tasks like class dumping and app analysis (see [Command-Line Tools](#3))

Sources: [README.md:5-22]()

---

# Page: Updating MonkeyDev

# Updating MonkeyDev

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [bin/md-install](bin/md-install)
- [bin/md-update](bin/md-update)
- [change.log](change.log)

</details>



This document explains how to update an existing MonkeyDev installation to the latest version or a specific branch. For instructions on installing MonkeyDev for the first time, see [Installing MonkeyDev](#2.1).

## Overview of the Update Process

MonkeyDev provides a dedicated command-line utility named `md-update` that handles the update process. This tool downloads the latest files from the MonkeyDev repositories and refreshes your installation.

## Update Workflow

### MonkeyDev Update Process

```mermaid
flowchart TD
    A["md-update script execution"] --> B["Environment setup"]
    B --> C["Download MonkeyDev base files"]
    C --> D["Download Xcode templates"]
    D --> E["Update frida-ios-dump components"]
    E --> F["Set permissions for executable files"]
    F --> G["Update complete"]
```

Sources: [bin/md-update:1-153]()

### How to Update MonkeyDev

To update MonkeyDev to the latest version (master branch):

```bash
sudo md-update
```

To update to a specific branch:

```bash
sudo md-update branch_name
```

The update script requires sudo privileges to modify files in the `/opt/MonkeyDev` directory.

Sources: [bin/md-update:136-140]()

## Components Updated

MonkeyDev's update process refreshes several key components of the system:

```mermaid
graph TD
    A["Components Updated"] --> B["MonkeyDev Base Files"]
    A --> C["Xcode Templates"]
    A --> D["frida-ios-dump Tool"]
    
    B --> B1["/opt/MonkeyDev"]
    C --> C1["/opt/MonkeyDev/templates"]
    D --> D1["/opt/MonkeyDev/bin/dump.py"]
    D --> D2["/opt/MonkeyDev/bin/dump.js"]
    
    B1 --> BA["Command-line utilities"]
    B1 --> BB["Framework components"]
    B1 --> BC["Configuration files"]
    
    C1 --> CA["Project templates"]
    C1 --> CB["File templates"]
```

Sources: [bin/md-update:143-151]()

### 1. Base Files Update

The script downloads the latest MonkeyDev base files from GitHub and updates the `/opt/MonkeyDev` directory. This includes:

- Command-line utilities
- Framework components
- Configuration files
- Scripts for iOS application packaging and manipulation

Sources: [bin/md-update:143-144]()

### 2. Xcode Templates Update

Updates all the Xcode project and file templates used by MonkeyDev, located in `/opt/MonkeyDev/templates`. These templates are essential for creating new MonkeyDev projects.

Sources: [bin/md-update:144]()

### 3. frida-ios-dump Update

Updates the frida-ios-dump tool components:
- `dump.py` - The main Python script for dumping iOS apps
- `dump.js` - The JavaScript component for the frida tool

The script also ensures proper executable permissions are set on these files.

Sources: [bin/md-update:147-151]()

## Update Implementation

The `md-update` script performs the following key operations:

```mermaid
flowchart TD
    A["md-update"] --> B["Set up environment variables"]
    B --> C["Prepare temporary directories"]
    C --> D["Download repository archives"]
    D --> E["Extract archives to temporary locations"]
    E --> F["Replace existing files with new ones"]
    F --> G["Update frida-ios-dump components"]
    G --> H["Set permissions"]
```

Sources: [bin/md-update:1-153]()

### Key Functions in the Update Script

| Function | Purpose |
|----------|---------|
| `downloadGithubTarball` | Downloads and extracts GitHub repository archives |
| `downloadFile` | Downloads individual files from URLs |
| `extractTar` | Extracts tar archives to specified locations |
| `getTempDir` | Creates temporary directories for the update process |
| `removeTempData` | Cleans up temporary files after update |

Sources: [bin/md-update:64-134]()

## Version History

MonkeyDev has undergone several significant updates, including:

- Version 4.4: Added support for executing Cycript scripts via code and using scripts for hook code
- Version 4.3: Optimized code and introduced MDConfig.plist for configuration
- Version 4.2: Integrated new Cycript with network script download support
- Version 4.1: Added frida-ios-dump integration for app dumping
- Version 4.0: Optimized directory structure and added quick-resign script
- Version 3.8: Added Debug/Release configuration options
- Version 3.7: Reduced binary file sizes to decrease download size
- Version 3.6: Improved class-dump and restore-symbol functionality
- Version 3.5: Added app/framework verification via monkeyparser
- Version 3.3: Added support for custom device passwords
- Version 3.0: Replaced multiple tools with monkeyparser

Sources: [change.log:1-14]()

## Troubleshooting Update Issues

### Common Issues

1. **Permission Errors**: If you see permission errors during the update, ensure you're using `sudo` with the update command.

2. **Download Failures**: Network issues may cause download failures. Check your internet connection and try again.

3. **Extraction Errors**: If file extraction fails, ensure you have sufficient disk space and that no processes are locking the MonkeyDev files.

### Post-Update Verification

After updating, you can verify the installation by:

1. Checking the MonkeyDev version:
   ```bash
   md --version
   ```

2. Creating a test project in Xcode using the MonkeyDev templates to ensure they were updated correctly.

## Update vs. Fresh Installation

In some cases, especially after major updates or if your installation has become corrupted, a fresh installation may be preferable to an update. If you encounter persistent issues after updating, consider uninstalling and reinstalling MonkeyDev. See [Uninstalling MonkeyDev](#2.3) for details on the removal process.

---

# Page: Configuration

# Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [bin/md](bin/md)
- [change.log](change.log)

</details>



This page documents the configuration options available in MonkeyDev and explains how to customize the system to suit your specific iOS development needs. For installation instructions, see [Installing MonkeyDev](#2.1).

## Overview of Configuration in MonkeyDev

MonkeyDev's configuration system allows you to customize various aspects of its behavior, from specifying target device information to controlling build and installation behavior. Configuration is managed through a combination of:

1. Environment variables
2. Build settings in Xcode
3. The MDConfig.plist configuration file

**Configuration Flow Diagram**

```mermaid
flowchart TD
    A["Environment Variables"] --> D["MonkeyDev System"]
    B["Build Settings"] --> D
    C["MDConfig.plist"] --> D
    D --> E["iOS App Packaging"]
    D --> F["Device Deployment"]
    D --> G["Build Process"]
```

Sources: [bin/md:6-21](), [change.log:13]()

## Environment Variables

MonkeyDev uses several environment variables to control its behavior. These can be set in your shell profile files (`.bash_profile`, `.zshrc`, etc.) or directly in Xcode build settings.

| Environment Variable | Default Value | Description |
|---------------------|---------------|-------------|
| `MonkeyDevPath` | `/opt/MonkeyDev` | Main installation path for MonkeyDev |
| `MonkeyDevDeviceIP` | `localhost` | IP address of the target iOS device |
| `MonkeyDevDevicePort` | `22` | SSH port of the target iOS device |
| `MonkeyDevDevicePassword` | - | Password for the target iOS device (for passwordless SSH connections) |
| `MonkeyDevTheosPath` | - | Path to Theos installation (required for Logos processing) |

These environment variables can be set in your shell profile using export statements:

```bash
export MonkeyDevPath=/opt/MonkeyDev
export MonkeyDevDeviceIP=192.168.1.100
export MonkeyDevDevicePort=22
export MonkeyDevDevicePassword=alpine
```

MonkeyDev automatically checks for these variables in common profile files:

```mermaid
flowchart TD
    A["Environment Variable Lookup"] --> B{"Check in Order"}
    B --> C["~/.zshrc"]
    B --> D["~/.bash_profile"] 
    B --> E["~/.bashrc"]
    B --> F["~/.bash_login"]
    B --> G["~/.profile"]
```

Sources: [bin/md:13-22](), [bin/md:75-104]()

## Build Settings

MonkeyDev provides several build settings that can be configured in Xcode to control the behavior of the build, packaging, and installation processes.

| Build Setting | Type | Description |
|---------------|------|-------------|
| `MonkeyDevCopyOnBuild` | YES/NO | Copy the built executable to the device after building |
| `MonkeyDevInstallOnAnyBuild` | YES/NO | Install the package on device after any build |
| `MonkeyDevBuildPackageOnAnyBuild` | YES/NO | Build a .deb package after any build |
| `MonkeyDevInstallOnProfiling` | YES/NO | Install the package on device when profiling |
| `MonkeyDevkillProcessOnInstall` | Process name | Kill specific process after installation (use "SpringBoard" for respring) |
| `MonkeyDevClearUiCacheOnInstall` | YES/NO | Clear UI cache after installation |

These settings can be configured in the build settings tab of your Xcode project or directly in the project's `.xcconfig` file.

```mermaid
flowchart LR
    A["Build Settings"] --> B{"Build Process"}
    B --> |"MonkeyDevCopyOnBuild=YES"| C["Copy to Device"]
    B --> |"MonkeyDevBuildPackageOnAnyBuild=YES"| D["Generate .deb Package"]
    B --> |"MonkeyDevInstallOnAnyBuild=YES"| E["Install on Device"]
    E --> |"MonkeyDevkillProcessOnInstall=SpringBoard"| F["Respring Device"]
    E --> |"MonkeyDevClearUiCacheOnInstall=YES"| G["Clear UI Cache"]
```

Sources: [bin/md:714-872]()

## MDConfig.plist Configuration File

Starting from version 4.3, MonkeyDev introduced the MDConfig.plist file for centralized configuration. This property list file allows you to configure various aspects of MonkeyDev without modifying environment variables or build settings.

The MDConfig.plist file is typically located in your project directory and contains key-value pairs for various configuration options.

**Example MDConfig.plist Structure**

```xml
<?xml version="1.0" encoding="UTF-8"?>
<!DOCTYPE plist PUBLIC "-//Apple//DTD PLIST 1.0//EN" "http://www.apple.com/DTDs/PropertyList-1.0.dtd">
<plist version="1.0">
<dict>
    <key>DeviceIP</key>
    <string>192.168.1.100</string>
    <key>DevicePort</key>
    <string>22</string>
    <key>DevicePassword</key>
    <string>alpine</string>
    <key>InstallOnAnyBuild</key>
    <true/>
    <key>ClearUICacheOnInstall</key>
    <true/>
</dict>
</plist>
```

MonkeyDev reads values from this file using the `defaults read` command as shown in [bin/md:336-345]().

Sources: [change.log:13](), [bin/md:336-345]()

## Configuration Hierarchy and Precedence

When multiple configuration sources define the same setting, MonkeyDev follows a specific precedence order to determine which value to use.

```mermaid
flowchart TD
    A["Configuration Precedence"] --> B["1. Xcode Build Settings"]
    A --> C["2. Environment Variables"]
    A --> D["3. MDConfig.plist"]
    A --> E["4. Default Values"]
```

For example, when determining the device IP to use for installation:

1. First, MonkeyDev checks the `MonkeyDevDeviceIP` build setting in Xcode
2. If not found, it checks the `MonkeyDevDeviceIP` environment variable
3. If still not found, it looks for the DeviceIP key in MDConfig.plist
4. If none are found, it uses the default value (localhost)

Sources: [bin/md:751-754](), [bin/md:578-580]()

## Package Configuration

MonkeyDev uses Debian package format (.deb) for deploying applications and tweaks to iOS devices. The package configuration is controlled by the DEBIAN/control file in your project's Package directory.

**Required Fields in control file:**

| Field | Description |
|-------|-------------|
| Package | Package identifier (e.g., com.example.tweak) |
| Version | Package version number |
| Architecture | Target architecture (iphoneos-arm) |
| Description | Package description |

MonkeyDev extracts these values during the build process to name and configure the package:

```mermaid
flowchart LR
    A["DEBIAN/control"] --> B["getControlFieldValue()"]
    B --> C["Package Name"]
    B --> D["Package Version"]
    B --> E["Architecture"]
    C --> F["Final Package Filename"]
    D --> F
    E --> F
    F --> G["package_id_version_arch.deb"]
```

Sources: [bin/md:351-386]()

## Installation Configuration

MonkeyDev provides several options for configuring how packages are installed on iOS devices. These settings control whether packages are automatically installed after building and what actions are performed post-installation.

```mermaid
flowchart TD
    A["Build Completed"] --> B{"MonkeyDevInstallOnAnyBuild?"}
    B -->|"Yes"| C["Install Package"]
    B -->|"No"| D{"Release Configuration?"}
    D -->|"Yes"| E{"MonkeyDevInstallOnProfiling?"}
    E -->|"Yes"| C
    C --> F{"MonkeyDevkillProcessOnInstall set?"}
    F -->|"Yes"| G["Kill Process/Respring"]
    C --> H{"MonkeyDevClearUiCacheOnInstall?"}
    H -->|"Yes"| I["Run uicache"]
```

Sources: [bin/md:830-869]()

## Configuration for SSH Authentication

MonkeyDev supports both password-based and key-based SSH authentication for connecting to iOS devices. If you're using password authentication, you can configure it using:

1. The `MonkeyDevDevicePassword` environment variable
2. The DevicePassword key in MDConfig.plist

If you're using key-based authentication, ensure your SSH keys are correctly set up and no password configuration is needed.

For password-based authentication, MonkeyDev uses the sshpass utility:

```mermaid
flowchart LR
    A["Device Communication"] -->|"Password set"| B["sshpass -p $MonkeyDevDevicePassword $command"]
    A -->|"No password"| C["Direct SSH command"]
```

Sources: [bin/md:214-226](), [bin/md:798-801]()

## Debugging Configuration

MonkeyDev allows configuration of different debugging tools based on the build configuration. In Debug builds, additional frameworks are automatically included.

| Build Configuration | Included Frameworks |
|---------------------|---------------------|
| Debug | Cycript, RevealServer, FridaGadget |
| Release | None by default |

This behavior can be seen in the change log entry for version 3.8:

> 3.8 可以选择Debug和Release，Release下不集成Cycript和Reveal

Sources: [change.log:9]()

## Common Configuration Scenarios

### Local Development with USB-Connected Device

```xml
<!-- MDConfig.plist -->
<dict>
    <key>DeviceIP</key>
    <string>localhost</string>
    <key>DevicePort</key>
    <string>2222</string>
    <key>InstallOnAnyBuild</key>
    <true/>
    <key>ClearUICacheOnInstall</key>
    <true/>
</dict>
```

With USB port forwarding: `iproxy 2222 22`

### Remote Device on Local Network

```xml
<!-- MDConfig.plist -->
<dict>
    <key>DeviceIP</key>
    <string>192.168.1.100</string>
    <key>DevicePort</key>
    <string>22</string>
    <key>DevicePassword</key>
    <string>alpine</string>
    <key>InstallOnAnyBuild</key>
    <true/>
</dict>
```

### CI/CD Environment

In Xcode build settings:
- Set `MonkeyDevBuildPackageOnAnyBuild` to `YES`
- Set `MonkeyDevInstallOnAnyBuild` to `NO`

This configuration ensures packages are built but not installed during automated builds.

---

# Page: Command-Line Tools

# Command-Line Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [bin/md](bin/md)
- [bin/monkeyparser](bin/monkeyparser)

</details>



MonkeyDev provides several command-line tools that facilitate iOS application development, modification, and deployment without requiring a jailbroken device. This page provides an overview of these tools and their core functionalities.

For detailed information about specific tools, see:
- [md CLI Tool](#3.1)
- [monkeyparser Utility](#3.2)
- [Class-Dump Utility](#3.3)

## Overview

The Command-Line Tools in MonkeyDev serve as the interface between developers and the MonkeyDev framework. They provide utilities for:

- Processing Logos files
- Building and packaging applications
- Installing packages on iOS devices
- Signing code
- Managing the MonkeyDev environment

Sources: [bin/md:6-38](), [bin/md:874-910]()

### Command-Line Tool Architecture

The diagram below illustrates the architecture of the command-line tools in MonkeyDev:

```mermaid
graph TD
    A["Command-Line Tools"] --> B["md CLI Tool"]
    A --> C["monkeyparser Utility"]
    A --> D["class-dump Utility"]
    
    B --> B1["Xcode Build Phase Integration"]
    B --> B2["Logos Processing"]
    B --> B3["Package Management"]
    B --> B4["Device Interaction"]
    
    C --> C1["Binary Modification"]
    C --> C2["Symbol Processing"]
    C --> C3["App Verification"]
    
    D --> D1["Class Extraction"]
    D --> D2["Header Generation"]
```

Sources: [bin/md:29-48]()

## The `md` CLI Tool

The `md` CLI tool is the primary interface for interacting with MonkeyDev. It provides a unified command-line interface for various operations, primarily used during Xcode build phases.

### Command Structure

The `md` command follows this general syntax:

```
md <action> [options] [arguments]
```

Where `<action>` is one of the available actions in the tool.

Sources: [bin/md:874-910]()

### Available Actions

The `md` CLI tool supports the following actions:

| Action | Description |
|--------|-------------|
| `--xcbp` | Used by Xcode as a build phase for projects created from MonkeyDev templates |
| `--xcbp-logos` | Used by Xcode as a build phase for processing Logos files |
| `--help` | Displays help information |

Sources: [bin/md:29-48](), [bin/md:912-925]()

### Action Processing Flow

The diagram below illustrates how the `md` CLI tool processes actions:

```mermaid
flowchart TD
    A["User Input"] --> B["Parse Arguments"]
    B --> C{"Determine Action"}
    C -->|"--xcbp"| D["xcodeBuildPhase()"]
    C -->|"--xcbp-logos"| E["xcodeBuildPhase_Logos()"]
    C -->|"--help"| F["showUsageAndExit()"]
    
    D --> G["Sign Code"]
    D --> H["Copy to Device (Optional)"]
    D --> I["Build Package (Optional)"]
    D --> J["Install Package (Optional)"]
    
    E --> K["Process .xm Files"]
    E --> L["Process .x Files"]
```

Sources: [bin/md:720-873](), [bin/md:680-716](), [bin/md:874-910]()

## Functionality Categories

The `md` CLI tool provides functionality in various categories as illustrated below:

```mermaid
graph TD
    A["md CLI Tool Functionality"] --> B["Logos Processing"]
    A --> C["Package Management"]
    A --> D["Code Signing"]
    A --> E["Device Interaction"]
    
    B --> B1["Process .xm to .mm"]
    B --> B2["Process .x to .m"]
    
    C --> C1["Build Debian Packages"]
    C --> C2["Install Packages on Device"]
    C --> C3["Remove Packages from Device"]
    
    D --> D1["Sign with ldid"]
    D --> D2["Sign with codesign"]
    
    E --> E1["Copy Files to Device"]
    E --> E2["Run Commands on Device"]
    E --> E3["Respring Device"]
    E --> E4["Clear UI Cache"]
```

Sources: [bin/md:283-331](), [bin/md:388-446](), [bin/md:447-491](), [bin/md:492-563](), [bin/md:564-609]()

### Logos Processing

The `md` CLI tool includes functionality to process Logos files (.xm and .x) into Objective-C++ (.mm) and Objective-C (.m) files. This allows developers to use the Logos preprocessing language to simplify the development of iOS tweaks.

The `Processor` function recursively scans directories for .xm and .x files and processes them using the Logos processor (`logos.pl` from Theos).

Sources: [bin/md:647-678](), [bin/md:680-716]()

### Package Management

The tool provides functions for building, installing, and managing Debian packages (.deb) on iOS devices:

| Function | Purpose |
|----------|---------|
| `buildPackage` | Builds a .deb package from a directory structure |
| `createDebianPackage` | Creates a Debian package file |
| `managePackageOnDevice` | Installs, removes, or purges packages on a device |

Sources: [bin/md:388-446](), [bin/md:447-491](), [bin/md:492-563]()

### Code Signing

The `signCode` function handles code signing, which is necessary for installing and running applications on iOS devices. It supports:

- Signing with `ldid` (for jailbroken devices)
- Signing with `codesign` (for non-jailbroken devices with a developer certificate)

Sources: [bin/md:283-331]()

### Device Interaction

The tool provides functions for interacting with iOS devices:

| Function | Purpose |
|----------|---------|
| `copyFileToDevice` | Copies files to an iOS device |
| `runFuncOnDevice` | Runs commands on an iOS device |
| `runCmdOnDevice` | Executes SSH commands on the device |

These functions support operations like respringing a device (restarting SpringBoard) or clearing the UI cache.

Sources: [bin/md:229-245](), [bin/md:564-609]()

## Integration with Xcode

The `md` CLI tool integrates with Xcode through build phases. When a project created from a MonkeyDev template is built in Xcode, the build phase runs:

1. `xcodeBuildPhase_Logos` - Processes Logos files before compilation
2. `xcodeBuildPhase` - Handles post-build tasks like signing, packaging, and installation

Configuration is provided through Xcode build settings, including:

| Build Setting | Purpose |
|---------------|---------|
| `MonkeyDevDeviceIP` | IP address of the target iOS device |
| `MonkeyDevDevicePort` | SSH port of the target iOS device (default: 22) |
| `MonkeyDevCopyOnBuild` | Whether to copy the built executable to the device |
| `MonkeyDevInstallOnAnyBuild` | Whether to install the package on any build |
| `MonkeyDevkillProcessOnInstall` | Process to kill after installation |
| `MonkeyDevClearUiCacheOnInstall` | Whether to clear the UI cache after installation |

Sources: [bin/md:39-45](), [bin/md:720-873]()

## The `monkeyparser` Utility

The `monkeyparser` utility is used for binary modification tasks. While not directly exposed in the `md` script, it's referenced in the system architecture and called by the build process for app verification and code injection tasks.

For detailed information, see [monkeyparser Utility](#3.2).

## The `class-dump` Utility

The `class-dump` utility extracts Objective-C class information from compiled binaries. This is valuable for reverse engineering iOS applications and frameworks, allowing developers to understand the internal structure of compiled code.

For detailed information, see [Class-Dump Utility](#3.3).

---

# Page: md CLI Tool

# md CLI Tool

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [bin/md](bin/md)
- [change.log](change.log)

</details>



The `md` CLI tool is the primary command-line interface for MonkeyDev operations. It integrates with Xcode's build process and provides essential functionality for iOS application modification, tweak development, and deployment to iOS devices. This document details the command structure, functionality, and usage patterns of the `md` command.

## Overview

The `md` tool is a bash script that serves as the central management utility for MonkeyDev operations. It performs crucial functions during the Xcode build process, handles code signing, facilitates device deployment, and manages package installation.

The tool is primarily designed to be called by Xcode's build system rather than used directly by developers, but understanding its operation helps in troubleshooting and extending MonkeyDev functionality.

```mermaid
flowchart TD
    A["md CLI Tool"] --> B["Xcode Build Phase Support"]
    A --> C["Logos Processing"]
    A --> D["Package Management"]
    A --> E["Device Deployment"]
    
    B --> B1["Binary Signing"]
    B --> B2["File Operations"]
    
    C --> C1["Processing .xm Files"]
    C --> C2["Processing .x Files"]
    
    D --> D1["Building .deb Packages"]
    D --> D2["Creating .zip Archives"]
    
    E --> E1["SSH Operations"]
    E --> E2["File Transfer"]
    E --> E3["Remote Command Execution"]
```

Sources: [bin/md:1-968]()

## Command Structure

The `md` command takes action arguments that determine its behavior. The main actions defined in the script include:

| Action | Description | Usage Context |
|--------|-------------|---------------|
| `--xcbp` | Xcode Build Phase | Invoked automatically by Xcode during build |
| `--xcbp-logos` | Logos Processor Build Phase | Processes `.xm` and `.x` files for tweak development |
| `--help` | Display help information | Manual invocation |

These commands are defined at the beginning of the script as action arrays:

```mermaid
classDiagram
    class "md CLI Tool" {
        Action_XcodeBuildPhase
        Action_XcodeBuildPhaseLogos
        Action_Help
        showUsageAndExit()
        cleanup()
        panic()
    }
    
    class "Action_XcodeBuildPhase" {
        ShortArg: --xcbp
        Function: xcodeBuildPhase
        RequireSudo: false
    }
    
    class "Action_XcodeBuildPhaseLogos" {
        ShortArg: --xcbp-logos
        Function: xcodeBuildPhase_Logos
        RequireSudo: false
    }
    
    class "Action_Help" {
        ShortArg: --help
        Function: (none)
        RequireSudo: false
    }
    
    "md CLI Tool" --> "Action_XcodeBuildPhase"
    "md CLI Tool" --> "Action_XcodeBuildPhaseLogos"
    "md CLI Tool" --> "Action_Help"
```

Sources: [bin/md:29-48]()

## Xcode Build Phase Integration

The primary function of the `md` tool is its integration with Xcode's build process. When a MonkeyDev project is built in Xcode, the build system automatically invokes the `md` tool with the `--xcbp` action.

### The Build Phase Process

The `xcodeBuildPhase()` function handles the build phase operations:

```mermaid
flowchart TD
    A["xcodeBuildPhase()"] --> B{"Check if ACTION == build"}
    B -->|Yes| C["Process built executable"]
    B -->|No| Z["Exit with error"]
    
    C --> D["Build product verification"]
    D --> E["Create LatestBuild symlink"]
    
    E --> F{"Release build or \nMonkeyDevInstallOnAnyBuild?"}
    F -->|Yes| G["Strip executable (if configured)"]
    F -->|No| I
    
    G --> H["Sign executable"]
    H --> I["Set file permissions"]
    
    I --> J{"MonkeyDevCopyOnBuild?"}
    J -->|Yes| K["Copy to device"]
    J -->|No| L
    
    K --> L{"Release or MonkeyDevInstallOnAnyBuild \nor MonkeyDevBuildPackageOnAnyBuild?"}
    L -->|Yes| M["Build Package"]
    L -->|No| P
    
    M --> N{"Install package?"}
    N -->|Yes| O["Install on device"]
    N -->|No| P["Complete build phase"]
    
    O --> P
```

Sources: [bin/md:719-873]()

Key operations during the build phase include:

1. Validating the built executable
2. Creating a symbolic link to the latest build
3. Optionally stripping the executable (for Release builds)
4. Signing the executable
5. Setting file permissions
6. Optionally copying the executable to a connected iOS device
7. Optionally building a `.deb` package
8. Optionally installing the package on the device

### Logos Processing

For tweak development, the `md` tool provides functionality to process Logos files during the build phase. When invoked with `--xcbp-logos`, it:

1. Recursively scans project directories for `.xm` and `.x` files
2. Processes these files using `logos.pl` from the Theos framework
3. Generates corresponding `.mm` and `.m` files

```mermaid
flowchart TD
    A["xcodeBuildPhase_Logos()"] --> B{"Check if ACTION == build"}
    B -->|Yes| C["Verify project file"]
    B -->|No| Z["Exit with error"]
    
    C --> D["Locate logos.pl processor"]
    D --> E["Call Processor() function"]
    
    E --> F["Recursively scan directories"]
    F --> G{"For each .xm/.x file"}
    
    G --> H{"File needs processing?"}
    H -->|Yes| I["Process with logos.pl"]
    H -->|No| J["Skip processing"]
    
    I --> K["Generate .mm/.m file"]
    K --> G
    J --> G
    
    G --> L["Complete Logos processing"]
```

Sources: [bin/md:647-678](), [bin/md:680-716]()

## Package Building and Deployment

The `md` tool includes functionality for building Debian packages (`.deb` files) for installation on iOS devices.

### Package Building Process

```mermaid
flowchart TD
    A["buildPackage()"] --> B["Prepare package directory"]
    B --> C["Remove unnecessary files"]
    C --> D["Set permissions on DEBIAN files"]
    
    D --> E["Get package name from control file"]
    E --> F["Create Debian package"]
    
    F --> G["createDebianPackage()"]
    G --> H["Create control.tar.gz"]
    H --> I["Create data.tar.gz"]
    I --> J["Create debian-binary file"]
    
    J --> K["Combine files into .deb using ar"]
    
    F --> L{"useZOption?"}
    L -->|Yes| M["Create ZIP archive"]
    L -->|No| N["Skip ZIP creation"]
    
    M --> O["Complete package build"]
    N --> O
```

Sources: [bin/md:390-446](), [bin/md:449-474](), [bin/md:476-491]()

### Device Deployment

The `md` tool can deploy built packages to iOS devices:

```mermaid
flowchart TD
    A["managePackageOnDevice()"] --> B{"Action type?"}
    
    B -->|install| C["Set operation parameters"]
    B -->|remove| D["Set operation parameters"]
    B -->|purge| E["Set operation parameters"]
    
    C --> F["Determine device address/port"]
    D --> F
    E --> F
    
    F --> G{"Action is install?"}
    G -->|Yes| H["Copy package to device"]
    G -->|No| I["Skip copy"]
    
    H --> J["Set package path on device"]
    J --> K["Execute dpkg command via SSH"]
    I --> K
    
    K --> L["Report success"]
```

Sources: [bin/md:494-563]()

## Utility Functions

The `md` tool provides several utility functions for common operations:

### File Operations

- `requireDir()`: Ensures a directory exists, optionally creating it
- `requireFile()`: Ensures a file exists, optionally creating it
- `copyFile()`: Copies files with error handling
- `changeMode()`: Changes file permissions
- `changeOwn()`: Changes file ownership

Sources: [bin/md:121-169]()

### Device Communication

- `copyFileToDevice()`: Transfers files to an iOS device via SSH/SCP
- `runCmdOnDevice()`: Executes commands on a connected iOS device
- `runFuncOnDevice()`: Executes specific functions on a device (reboot, respring, uicache)

Sources: [bin/md:214-226](), [bin/md:229-245](), [bin/md:566-609]()

### Code Signing

- `signCode()`: Signs executables using either `ldid` (for unsigned apps) or `codesign` (with a developer certificate)

Sources: [bin/md:283-331]()

## Configuration and Environment

The `md` tool uses several environment variables to configure its behavior:

| Variable | Description | Default |
|----------|-------------|---------|
| `MonkeyDevPath` | Installation path for MonkeyDev | `/opt/MonkeyDev` |
| `DefaultDeviceIP` | Default iOS device IP address | `localhost` |
| `DefaultDevicePort` | Default SSH port for device | `22` |
| `MonkeyDevDeviceIP` | Configured device IP address | From bash profile or default |
| `MonkeyDevDevicePort` | Configured SSH port | From bash profile or default |
| `MonkeyDevDevicePassword` | Device SSH password | Optional, enables password auth |
| `MonkeyDevCopyOnBuild` | Copy to device after build | Set in Xcode |
| `MonkeyDevInstallOnAnyBuild` | Install package on any build | Set in Xcode |
| `MonkeyDevBuildPackageOnAnyBuild` | Build package on any build | Set in Xcode |

Sources: [bin/md:13-17](), [bin/md:751-761]()

## Version History

Based on the change log, the `md` CLI tool has evolved over time with several key improvements:

| Version | Key Changes |
|---------|------------|
| 3.0 | Replaced restore-symbol, optool, unsign with monkeyparser |
| 3.3 | Added sshpass support for device password, renamed FrameworksForMac to MFrameworks |
| 3.5 | Added app/framework verification capability |
| 3.6 | Improved shell scripting, delegated class-dump and restore-symbol to monkeyparser |
| 3.7 | Reduced binary size |
| 3.8 | Added Debug/Release build options |
| 4.0 | Optimized directory structure, added quick re-signing script |
| 4.1 | Integrated frida-ios-dump |
| 4.2 | Integrated new cycript with network script loading |
| 4.3 | Code optimization, added MDConfig.plist configuration |
| 4.4 | Added support for executing cycript scripts from code |

Sources: [change.log:1-14]()

## Related Tools

The `md` CLI tool is part of MonkeyDev's command-line toolset. For information about other command-line tools, see:

- [monkeyparser Utility](#3.2) - For binary modification tasks
- [Class-Dump Utility](#3.3) - For extracting Objective-C class information
- [iOS Application Packaging](#4) - For understanding how MonkeyDev packages apps

---

# Page: monkeyparser Utility

# monkeyparser Utility

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Tools/pack.sh](Tools/pack.sh)
- [bin/monkeyparser](bin/monkeyparser)

</details>



## Overview

The `monkeyparser` utility is a core command-line tool in the MonkeyDev framework that handles various iOS application binary modification tasks. It serves as the primary mechanism for verifying, modifying, and preparing iOS applications for dynamic library injection and code signing. This document describes the functionality, commands, and usage patterns of the `monkeyparser` utility.

For information about the overall command-line interface, see [md CLI Tool](#3.1).

Sources: [Tools/pack.sh:7]()

## Location and Purpose

The `monkeyparser` utility is located at `/opt/MonkeyDev/bin/monkeyparser` after a standard MonkeyDev installation. It is one of the critical components in the iOS application modification workflow, responsible for:

1. Verifying target applications
2. Installing/injecting dynamic libraries
3. Removing code restrictions
4. Handling code signing

```mermaid
flowchart LR
    A["MonkeyDev System"] --> B["Command-Line Tools"]
    B --> C["monkeyparser Utility"]
    
    C --> D["Binary Verification"]
    C --> E["Dylib Injection"]
    C --> F["Restriction Removal"]
    C --> G["Code Signing"]
    
    H["pack.sh Script"] --> C
```

Sources: [Tools/pack.sh:7](), [Tools/pack.sh:58](), [Tools/pack.sh:174-175](), [Tools/pack.sh:226]()

## Core Commands

The `monkeyparser` utility provides several commands that perform specific binary modification tasks:

| Command | Purpose | Key Parameters |
|---------|---------|----------------|
| `verify` | Validates target application integrity | `-t` (target path), `-o` (output path) |
| `install` | Injects dynamic libraries into binaries | `-c` (command), `-p` (dylib path), `-t` (target binary) |
| `unrestrict` | Removes binary restrictions | `-t` (target binary) |
| `codesign` | Signs the modified application | `-i` (identity), `-t` (target path) |

Sources: [Tools/pack.sh:58](), [Tools/pack.sh:174-175](), [Tools/pack.sh:226]()

## Command Details and Usage

### verify

The `verify` command examines a target iOS application to ensure it is valid and can be properly modified. It performs various checks and can be configured to extract class information or restore symbols.

```
$MONKEYPARSER verify -t <target_app_path> -o <output_path>
```

Environment variables that affect the verify command:
- `MONKEYDEV_CLASS_DUMP`: Controls whether class information is dumped
- `MONKEYDEV_RESTORE_SYMBOL`: Controls symbol restoration

If verification fails, the command returns an exit code of 16.

```mermaid
flowchart TD
    A["verify Command"] --> B["Check App Structure"]
    B --> C["Validate Binary"]
    C --> D{"MONKEYDEV_CLASS_DUMP
    Enabled?"}
    D -->|"Yes"| E["Dump Class Information"]
    D -->|"No"| F["Skip Class Dump"]
    E --> G{"MONKEYDEV_RESTORE_SYMBOL
    Enabled?"}
    F --> G
    G -->|"Yes"| H["Restore Binary Symbols"]
    G -->|"No"| I["Skip Symbol Restoration"]
    H --> J["Generate Verification Result"]
    I --> J
    J --> K{"Verification
    Successful?"}
    K -->|"Yes"| L["Return Success (0)"]
    K -->|"No"| M["Return Error (16)"]
```

Sources: [Tools/pack.sh:58-64]()

### install

The `install` command injects a dynamic library path into a target binary. This is the core functionality that enables MonkeyDev to extend and modify existing iOS applications.

```
$MONKEYPARSER install -c <command> -p <dylib_path> -t <target_binary>
```

Parameters:
- `-c`: Command to execute (e.g., "load" to load the dylib)
- `-p`: Path to the dynamic library to inject (often using @executable_path/Frameworks/ notation)
- `-t`: Path to the target binary to modify

In the context of MonkeyDev, this command is typically used to inject the project's custom dylib into the application binary.

Sources: [Tools/pack.sh:174]()

### unrestrict

The `unrestrict` command removes code restrictions from the target binary, enabling more comprehensive modifications and injected code execution.

```
$MONKEYPARSER unrestrict -t <target_binary>
```

This command is typically run after the `install` command to ensure that the injected code can execute without platform restrictions.

Sources: [Tools/pack.sh:175]()

### codesign

The `codesign` command handles the application signing process, which is necessary for the modified application to run on non-jailbroken devices.

```
$MONKEYPARSER codesign -i <signing_identity> -t <target_app_path>
```

Parameters:
- `-i`: Code signing identity to use
- `-t`: Path to the target application bundle

Sources: [Tools/pack.sh:226]()

## Integration with pack.sh

The `monkeyparser` utility is primarily used by the `pack.sh` script, which orchestrates the entire application modification process. The script calls different `monkeyparser` commands at various stages:

1. During app verification:
   ```
   VERIFY_RESULT=`export MONKEYDEV_CLASS_DUMP=${MONKEYDEV_CLASS_DUMP};MONKEYDEV_RESTORE_SYMBOL=${MONKEYDEV_RESTORE_SYMBOL};"$MONKEYPARSER" verify -t "${TARGET_APP_PATH}" -o "${SRCROOT}/${TARGET_NAME}"`
   ```

2. During dylib injection:
   ```
   "$MONKEYPARSER" install -c load -p "@executable_path/Frameworks/lib""${TARGET_NAME}""Dylib.dylib" -t "${BUILD_APP_PATH}/${APP_BINARY}"
   "$MONKEYPARSER" unrestrict -t "${BUILD_APP_PATH}/${APP_BINARY}"
   ```

3. During code signing:
   ```
   ${MONKEYPARSER} codesign -i "${EXPANDED_CODE_SIGN_IDENTITY}" -t "${BUILD_APP_PATH}"
   ```

```mermaid
sequenceDiagram
    participant PS as "pack.sh"
    participant MP as "monkeyparser"
    participant App as "Target App"
    
    PS->>App: Copy to build directory
    PS->>MP: verify -t TARGET_APP_PATH
    MP->>App: Examine app structure
    MP-->>PS: Return verification result
    
    alt Verification Successful
        PS->>MP: install -c load -p DYLIB_PATH -t APP_BINARY
        MP->>App: Insert dylib load commands
        PS->>MP: unrestrict -t APP_BINARY
        MP->>App: Remove code restrictions
        
        PS->>MP: codesign -i IDENTITY -t BUILD_APP_PATH
        MP->>App: Apply code signature
    else Verification Failed
        PS-->>PS: Terminate with error
    end
```

Sources: [Tools/pack.sh:58-64](), [Tools/pack.sh:174-175](), [Tools/pack.sh:226]()

## Workflow Example

Below is a typical workflow showing how `monkeyparser` is used in the MonkeyDev application modification process:

```mermaid
flowchart TD
    A["iOS App"] --> B["pack.sh"]
    B -->|"verify"| C["monkeyparser"]
    C -->|"Verification Result"| D{"Verification
    Successful?"}
    
    D -->|"No"| E["Terminate with Error"]
    D -->|"Yes"| F["Continue Processing"]
    
    F --> G["Extract App Binary"]
    G -->|"install"| H["monkeyparser"]
    H --> I["Inject Dylib Path"]
    
    I -->|"unrestrict"| J["monkeyparser"]
    J --> K["Remove Restrictions"]
    
    K --> L["Update Info.plist"]
    L --> M["Add Resources"]
    
    M -->|"codesign"| N["monkeyparser"]
    N --> O["Sign Application"]
    
    O --> P["Modified iOS App"]
```

Sources: [Tools/pack.sh:58-64](), [Tools/pack.sh:174-175](), [Tools/pack.sh:226]()

## Technical Implementation Notes

The `monkeyparser` utility likely uses low-level binary manipulation techniques to:

1. Parse and modify the Mach-O binary format used by iOS applications
2. Insert LC_LOAD_DYLIB commands into the binary's load commands
3. Modify code signing information
4. Handle restrictions within the binary

While the exact implementation details are not provided in the available source files, the utility serves as an abstraction layer that simplifies these complex binary modification tasks for MonkeyDev users.

## Related Components

- [pack.sh Script](#4.1): Primary script that orchestrates the app modification process and calls `monkeyparser`
- [Dylib Injection](#4.2): Process that uses `monkeyparser` to inject dynamic libraries
- [Code Signing](#4.3): Process that uses `monkeyparser` for signing modified applications

Sources: [Tools/pack.sh]()

---

# Page: Class-Dump Utility

# Class-Dump Utility

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [bin/class-dump](bin/class-dump)

</details>



## Purpose and Overview

The Class-Dump utility in MonkeyDev is a reverse engineering tool designed to extract Objective-C class information from compiled binaries. It analyzes Mach-O files (iOS/macOS executables) and generates header files that expose the class interfaces, methods, properties, and instance variables. This documentation covers the Class-Dump utility's functionality, usage patterns, and integration within the MonkeyDev framework.

For information about other binary analysis utilities like the monkeyparser, see [monkeyparser Utility](#3.2).

## Functionality and Architecture

Class-Dump examines the Objective-C runtime information stored in a compiled binary and reconstructs class declarations that would otherwise be inaccessible without source code. This capability is essential for understanding application structure before implementing tweaks or modifications.

```mermaid
flowchart TD
    A["iOS Binary (.ipa/.app)"] --> B["Class-Dump Utility"]
    B --> C["Mach-O Header Analysis"]
    B --> D["Objective-C Runtime Info Extraction"]
    C --> E["Symbol Table Processing"]
    D --> F["Class Structure Reconstruction"]
    E --> G["Generated Header Files (.h)"]
    F --> G
    
    subgraph "Header Output"
        G --> H["Class Declarations"]
        G --> I["Method Signatures"]
        G --> J["Property Definitions"]
        G --> K["Protocol Declarations"]
    end
```

## Integration with MonkeyDev

Class-Dump integrates with other MonkeyDev components to facilitate the reverse engineering and modification workflow. It is particularly useful during the initial analysis phase before implementing hooks or modifications.

```mermaid
flowchart LR
    A["Target Application"] --> B["Class-Dump"]
    B --> C["Generated Headers"]
    C --> D["Developer Analysis"]
    D --> E["MonkeyDev Tweak Development"]
    E --> F["Substrate Hooking"]
    E --> G["Method Swizzling"]
    
    H["md Command Line Tool"] --> B
    I["Xcode Integration"] --> B
```

## Command Line Usage

The Class-Dump utility can be invoked through command line with various options to customize the output.

### Basic Syntax

```
class-dump [options] <path_to_binary>
```

### Common Options

| Option | Description |
|--------|-------------|
| `-H` | Generate complete header files |
| `-o <directory>` | Specify output directory for headers |
| `--arch <architecture>` | Specify architecture for fat binaries |
| `-S` | Sort methods by selector name |
| `-s` | Sort methods by declaration order |
| `-r` | Recursively dump frameworks |

## Usage Examples

### Example 1: Dumping an Application Binary

```
class-dump -H -o Headers /path/to/Application.app/Application
```

This command dumps the headers for the specified application binary into a directory named "Headers".

### Example 2: Extracting Specific Architecture Information

```
class-dump --arch arm64 -H -o Headers /path/to/Application.app/Application
```

This command extracts headers specifically for the arm64 architecture from a fat binary.

## Output Structure

The generated header files are organized in a hierarchy that mirrors the class relationships in the original application. Here's a typical structure:

```
Headers/
├── AppDelegate.h
├── UIViewController+Extensions.h
├── CustomViewController.h
├── Models/
│   ├── User.h
│   └── Profile.h
└── Frameworks/
    └── CustomFramework/
        └── CustomClass.h
```

## Integration with Development Workflow

Class-Dump is typically used early in the development workflow to understand the target application's structure before implementing modifications.

```mermaid
sequenceDiagram
    participant Developer
    participant "Class-Dump" as CD
    participant "Target App" as App
    participant "MonkeyDev" as MD
    participant "Modified App" as MApp
    
    Developer->>App: Obtain application binary
    Developer->>CD: Execute class-dump on binary
    CD->>Developer: Return header files
    Developer->>Developer: Analyze headers
    Developer->>MD: Implement tweak based on discovered classes
    MD->>MApp: Generate modified application
    Developer->>MApp: Test modifications
```

## Performance Considerations

Class-Dump operates on compiled binaries, which can be large and complex. For optimal performance:

1. Be specific about which architectures to analyze
2. Use output filtering to focus on relevant classes
3. Consider running class-dump on a subset of frameworks when dealing with large applications

## Limitations

- Class-Dump can only extract information available in the Objective-C runtime
- Swift classes without Objective-C compatibility are not accessible
- Private encrypted binaries may have limited information available
- Some compiler optimizations may affect the accuracy of reconstructed interfaces

## Related Tools

| Tool | Purpose | Relationship to Class-Dump |
|------|---------|----------------------------|
| monkeyparser | Binary modification utility | Uses class information for code injection |
| Cycript | Runtime code injection | Can leverage class information from dumps |
| Reveal | UI inspection | Works with class hierarchies identified in dumps |
| Hopper | Disassembler | More detailed analysis but slower than class-dump |

## Technical Implementation

Class-Dump analyzes the `__objc_classlist` section in Mach-O binaries to identify classes and their metadata. It then processes this information to recreate class declarations in the form of Objective-C header files.

The utility performs several key steps:
1. Parse the Mach-O header
2. Extract the Objective-C class list
3. Process class metadata to identify methods, properties, and ivars
4. Generate formatted header files with proper declarations
5. Organize output based on class relationships

## Troubleshooting

| Issue | Possible Cause | Solution |
|-------|---------------|----------|
| Empty output | Encrypted binary | Use on decrypted binary or partial extraction |
| Incomplete class information | Swift code without @objc | Focus on accessible Objective-C classes |
| Architecture mismatch | Fat binary containing multiple archs | Specify architecture with `--arch` |
| Segmentation fault | Corrupted binary | Verify binary integrity |

## See Also

- [monkeyparser Utility](#3.2) - For binary modification capabilities
- [md CLI Tool](#3.1) - For controlling the overall MonkeyDev workflow
- [Dylib Injection](#4.2) - For leveraging discovered class information in modifications

---

# Page: iOS Application Packaging

# iOS Application Packaging

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [MFrameworks/libsubstitute.dylib](MFrameworks/libsubstitute.dylib)
- [MFrameworks/substrate.h](MFrameworks/substrate.h)
- [Tools/mpack.sh](Tools/mpack.sh)
- [Tools/pack.sh](Tools/pack.sh)

</details>



This document explains how MonkeyDev handles the packaging and modification of iOS applications. The packaging system is a core component of MonkeyDev that handles inserting dynamic libraries, modifying application metadata, and managing the code signing process. For information about Dylib injection specifically, see [Dylib Injection](#4.2), and for details on the code signing process, see [Code Signing](#4.3).

## Overview of the Packaging Process

MonkeyDev's iOS application packaging system enables developers to modify iOS applications without requiring a jailbroken device. The system takes an existing application (either as an `.app` directory or `.ipa` file) and transforms it by injecting custom code and making necessary modifications to enable the app to run with the injected components.

```mermaid
flowchart TD
    A["Input App (.ipa/.app)"] --> B["pack.sh"]
    B --> C{"Insert dylibs?"}
    C -->|"Yes"| D["Insert libsubstrate.dylib"]
    C -->|"Yes"| E["Insert Custom Dylib"]
    C -->|"Yes"| F["Insert Debug Tools"]
    C -->|"No"| G["Skip Injection"]
    D --> H["Update Info.plist"]
    E --> H
    F --> H
    G --> H
    H --> I["Process Resources"]
    I --> J["Code Signing"]
    J --> K["Modified iOS App"]
    
    B <--> L["monkeyparser utility"]
```

Sources: [Tools/pack.sh:1-232]()

## The pack.sh Script

The `pack.sh` script is the central component of the iOS application packaging system. It orchestrates the entire process of modifying an iOS application, from preparing the target app to injecting libraries and handling code signing.

### Key Components and Variables

The script uses several important paths and variables:

| Variable | Purpose |
|----------|---------|
| `MONKEYDEV_PATH` | Path to the MonkeyDev installation |
| `TEMP_PATH` | Temporary directory for processing |
| `MONKEYPARSER` | Path to the monkeyparser utility |
| `BUILD_APP_PATH` | Path to the output application |
| `DEMOTARGET_APP_PATH` | Path to the default demo app |
| `FRAMEWORKS_TO_INJECT_PATH` | Path to frameworks for injection |
| `TARGET_APP_PUT_PATH` | Directory where target app is placed |

Sources: [Tools/pack.sh:1-22]()

### Configuration Options

The script supports several configuration options that control its behavior:

| Option | Default | Purpose |
|--------|---------|---------|
| `MONKEYDEV_INSERT_DYLIB` | YES | Controls whether to insert dynamic libraries |
| `MONKEYDEV_TARGET_APP` | Optional | Specifies the target application |
| `MONKEYDEV_ADD_SUBSTRATE` | YES | Controls whether to add substrate library |
| `MONKEYDEV_DEFAULT_BUNDLEID` | NO | Controls whether to use default bundle ID |

Sources: [Tools/pack.sh:24-28]()

## Target App Handling

The packaging system supports several methods for obtaining the target application:

1. Using an `.app` directory provided in the project
2. Using an `.ipa` file provided in the project
3. Pulling a decrypted application from a jailbroken device using the dump.py script
4. Using a built-in demo application if no target is provided

```mermaid
flowchart TD
    A["Start"] --> B{"App exists in\nproject directory?"}
    B -->|"Yes (.app)"| C["Use .app file"]
    B -->|"Yes (.ipa)"| D["Extract .ipa file"]
    B -->|"No"| E{"MONKEYDEV_TARGET_APP\nspecified?"}
    E -->|"Yes"| F["Pull from jailbreak\ndevice using dump.py"]
    E -->|"No"| G["Use demo app"]
    C --> H["Proceed with packaging"]
    D --> H
    F --> H
    G --> H
```

Sources: [Tools/pack.sh:80-123]()

## Dynamic Library Injection

If `MONKEYDEV_INSERT_DYLIB` is set to "YES", the packaging system will inject the following components into the application:

1. The custom dylib built for the project (`lib<TARGET_NAME>Dylib.dylib`)
2. Supporting frameworks from the MonkeyDev frameworks directory
3. Optionally, the substrate library for function hooking (if `MONKEYDEV_ADD_SUBSTRATE` is "YES")
4. Debug tools like RevealServer and Cycript (removed in release builds)

The dynamic libraries are injected into the application's Frameworks directory and loaded at runtime through modifications to the application's binary.

```mermaid
flowchart TD
    A["pack.sh"] --> B{"MONKEYDEV_INSERT_DYLIB\n== YES?"}
    B -->|"No"| C["Skip injection"]
    B -->|"Yes"| D["Create Frameworks directory\nif needed"]
    D --> E["Copy custom dylib"]
    E --> F["Copy supporting frameworks"]
    F --> G{"MONKEYDEV_ADD_SUBSTRATE\n== YES?"}
    G -->|"Yes"| H["Keep libsubstrate.dylib"]
    G -->|"No"| I["Remove libsubstrate.dylib"]
    H --> J{"isRelease()?"}
    I --> J
    J -->|"Yes"| K["Remove debug tools\n(RevealServer, Cycript)"]
    J -->|"No"| L["Keep debug tools"]
    K --> M["Modify app binary to\nload custom dylib"]
    L --> M
    M --> N["End"]
```

Sources: [Tools/pack.sh:140-157](), [Tools/pack.sh:170-178]()

### Library Loading Mechanism

The script uses the `monkeyparser` utility to modify the application binary and insert the necessary load commands for the custom dylib:

```
"$MONKEYPARSER" install -c load -p "@executable_path/Frameworks/lib""${TARGET_NAME}""Dylib.dylib" -t "${BUILD_APP_PATH}/${APP_BINARY}"
```

It also removes code signing restrictions from the binary:

```
"$MONKEYPARSER" unrestrict -t "${BUILD_APP_PATH}/${APP_BINARY}"
```

Sources: [Tools/pack.sh:173-177]()

## Information Property List Modifications

The packaging system makes several modifications to the application's Info.plist file:

1. Updates the bundle identifier (unless `MONKEYDEV_DEFAULT_BUNDLEID` is set to "YES")
2. Updates the display name in localized InfoPlist.strings files
3. Modifies the CFBundleIconFiles array to include the project's icon

These modifications ensure that the modified application has the correct metadata and can be distinguished from the original application.

Sources: [Tools/pack.sh:180-205]()

## Resource Handling

The script processes resources in the project's Resources directory and adds them to the output application. It handles different resource types appropriately:

- Storyboard files (.storyboard) are compiled using `ibtool`
- Other resources are copied directly to the application directory

Additionally, if the project uses CocoaPods, the script sources the CocoaPods script files to handle frameworks and resources:

```bash
if [[ -f "${SRCROOT}/Pods/Target Support Files/Pods-""${TARGET_NAME}""Dylib/Pods-""${TARGET_NAME}""Dylib-frameworks.sh" ]]; then
    source "${SRCROOT}/Pods/Target Support Files/Pods-""${TARGET_NAME}""Dylib/Pods-""${TARGET_NAME}""Dylib-frameworks.sh"
fi
```

Sources: [Tools/pack.sh:158-169](), [Tools/pack.sh:207-222]()

## Code Signing

After all modifications are made to the application, the final step is code signing. This is handled by a separate invocation of the `pack.sh` script with the "codesign" argument:

```mermaid
flowchart TD
    A["pack.sh codesign"] --> B["monkeyparser codesign"]
    B --> C{"MONKEYDEV_INSERT_DYLIB\n== NO?"}
    C -->|"Yes"| D["Remove lib${TARGET_NAME}Dylib.dylib"]
    C -->|"No"| E["Keep dylib"]
    D --> F["End"]
    E --> F
```

The script uses the `monkeyparser` utility to sign the application with the specified code signing identity:

```bash
${MONKEYPARSER} codesign -i "${EXPANDED_CODE_SIGN_IDENTITY}" -t "${BUILD_APP_PATH}"
```

Sources: [Tools/pack.sh:225-232]()

## Integration with Substrate

MonkeyDev includes a compatibility layer for Cydia Substrate called `libsubstitute.dylib`. This library enables function hooking and method swizzling, which are essential for many app modifications.

The substrate.h header file provides macros and functions for hooking Objective-C methods and C functions:

```mermaid
classDiagram
    class MSHookFunction {
        +void MSHookFunction(void* symbol, void* replace, void** result)
        +void MSHookFunction(Type_* symbol, Type_* replace, Type_** result)
        +void MSHookFunction(Type_* symbol, Type_* replace)
        +void MSHookFunction(const char* name, Type_* replace, Type_** result)
    }
    
    class MSHookMessage {
        +void MSHookMessageEx(Class _class, SEL sel, IMP imp, IMP* result)
        +void MSHookMessage(Class _class, SEL sel, Type_* imp, Type_** result)
    }
    
    class MSGetImageByName {
        +MSImageRef MSGetImageByName(const char* file)
    }
    
    class MSFindSymbol {
        +void* MSFindSymbol(MSImageRef image, const char* name)
    }
```

When MonkeyDev injects a custom dylib into an application, it can use these functions to hook into the application's code and modify its behavior at runtime.

Sources: [MFrameworks/substrate.h:73-86]()

## macOS Application Packaging

In addition to iOS application packaging, MonkeyDev also includes a script for macOS application packaging called `mpack.sh`. This script follows a similar workflow but is adapted for macOS applications:

1. Locates the target application in the project directory
2. Restores symbols in the application binary
3. Removes code signatures
4. Inserts the custom dylib and substrate library
5. Launches the modified application

Sources: [Tools/mpack.sh:1-58]()

## Conclusion

The iOS Application Packaging system is a critical component of MonkeyDev that enables developers to modify iOS applications without requiring a jailbroken device. It handles all aspects of the modification process, from preparing the target application to injecting custom code and managing code signing.

Key features of the packaging system include:

1. Support for multiple input formats (.app, .ipa, or direct from device)
2. Dynamic library injection for custom code
3. Integration with debugging tools (Reveal, Cycript)
4. Resource handling and Info.plist modifications
5. Proper code signing to enable app execution

This system provides the foundation for many of MonkeyDev's capabilities, including app reverse engineering, runtime modification, and non-jailbreak tweak development.

---

# Page: pack.sh Script

# pack.sh Script

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Tools/pack.sh](Tools/pack.sh)

</details>



## Purpose and Scope

The `pack.sh` script is the core component of MonkeyDev's iOS application packaging system. It handles the process of modifying iOS applications by injecting dynamic libraries, copying frameworks, managing resources, updating metadata, and preparing apps for code signing. This document details the functionality, workflow, and configuration options of this script.

For information about the dylib injection process specifically, see [Dylib Injection](#4.2). For details on code signing, see [Code Signing](#4.3).

## Overview

The `pack.sh` script serves as the primary build phase script that transforms a standard iOS application or IPA file into a modified application with injected functionality. It performs multiple operations including app verification, dylib injection, resource copying, and Info.plist modification.

```mermaid
flowchart TD
    start["Build Process Start"] --> pack["pack.sh Script"]
    pack --> checkApp["Verify App Integrity"]
    checkApp --> processApp["Process App/IPA"]
    processApp --> injectDylib["Inject Dynamic Libraries"]
    injectDylib --> updateInfo["Update Info.plist"]
    updateInfo --> copyResources["Copy Resources"]
    copyResources --> handleCocoaPods["Process CocoaPods"]
    handleCocoaPods --> codesign["Code Signing"]
    codesign --> finish["Modified App"]
```

Sources: [Tools/pack.sh:67-223](), [Tools/pack.sh:225-232]()

## Script Components and Structure

The script consists of several key functions and configuration variables that work together to process iOS applications.

### Key Path Variables

The script defines several important paths that determine where files are read from and written to:

| Variable | Purpose | Default Value |
|----------|---------|---------------|
| `MONKEYDEV_PATH` | Base installation path | `/opt/MonkeyDev` |
| `TEMP_PATH` | Temporary directory for processing | `${SRCROOT}/${TARGET_NAME}/tmp` |
| `BUILD_APP_PATH` | Output app location | `${BUILT_PRODUCTS_DIR}/${TARGET_NAME}.app` |
| `TARGET_APP_PUT_PATH` | Location for target app | `${SRCROOT}/${TARGET_NAME}/TargetApp` |
| `FRAMEWORKS_TO_INJECT_PATH` | Location of frameworks to inject | `${MONKEYDEV_PATH}/Frameworks/` |

Sources: [Tools/pack.sh:1-22]()

### Configuration Variables

The script uses several environment variables to control its behavior:

| Variable | Purpose | Default |
|----------|---------|---------|
| `MONKEYDEV_INSERT_DYLIB` | Whether to inject dylibs | `YES` |
| `MONKEYDEV_TARGET_APP` | Target app identifier | `Optional` |
| `MONKEYDEV_ADD_SUBSTRATE` | Whether to add substrate library | `YES` |
| `MONKEYDEV_DEFAULT_BUNDLEID` | Whether to use original bundle ID | `NO` |

Sources: [Tools/pack.sh:24-28]()

## Main Functions

### `isRelease()`

Determines if the build configuration is set to "Release" mode.

Sources: [Tools/pack.sh:30-36]()

### `panic()`

Error handling function that displays a message and exits with a specified code.

Sources: [Tools/pack.sh:38-47]()

### `checkApp()`

Validates the target application by:
1. Removing plugins and watch extensions
2. Deleting UISupportedDevices from Info.plist
3. Using the monkeyparser utility to verify app integrity

Sources: [Tools/pack.sh:49-65]()

### `pack()`

The main processing function that:
1. Creates temporary directories
2. Processes input app or IPA file
3. Copies app to build directory
4. Injects dynamic libraries
5. Updates Info.plist
6. Handles resources
7. Processes CocoaPods dependencies

Sources: [Tools/pack.sh:67-223]()

## Workflow Diagram

```mermaid
sequenceDiagram
    participant Build as "Xcode Build Process"
    participant Pack as "pack.sh"
    participant Parser as "monkeyparser"
    participant App as "Target App"
    participant Dylib as "Target Dylib"

    Build->>Pack: Trigger script
    Pack->>Pack: Setup environment
    Pack->>App: Extract/Copy target app
    Pack->>Parser: Verify app integrity
    Parser-->>Pack: Verification result
    Pack->>App: Copy frameworks
    
    alt MONKEYDEV_INSERT_DYLIB = YES
        Pack->>Dylib: Copy dylib to app frameworks
        Pack->>Parser: Install load command in binary
        Parser->>App: Modify app binary
        Parser->>App: Unrestrict app binary
    end

    Pack->>App: Update Info.plist
    Pack->>App: Copy resources
    
    alt Code signing required
        Pack->>Parser: Request code signing
        Parser->>App: Sign app
    end
```

Sources: [Tools/pack.sh:67-223](), [Tools/pack.sh:225-232]()

## The App Processing Pipeline

The `pack()` function implements a processing pipeline that transforms an input app into a modified output app.

```mermaid
flowchart LR
    subgraph "Input Sources"
        targetApp["Target App (.app)"]
        targetIpa["Target IPA (.ipa)"]
        jailbroken["Jailbroken Device"]
        demo["Demo Target App"]
    end

    subgraph "pack.sh Processing"
        extract["Extract/Copy App"]
        verify["Verify App"]
        frameworks["Copy Frameworks"]
        inject["Inject Dylib"]
        update["Update Info.plist"]
        resources["Copy Resources"]
    end

    subgraph "Output"
        modifiedApp["Modified App"]
    end

    targetApp -->|Found| extract
    targetIpa -->|Found| extract
    jailbroken -->|MONKEYDEV_TARGET_APP| extract
    
    extract -->|No Target App| demo
    demo --> verify
    
    extract --> verify
    verify --> frameworks
    frameworks --> inject
    inject --> update
    update --> resources
    resources --> modifiedApp
```

Sources: [Tools/pack.sh:67-123]()

## Dylib Injection Process

When `MONKEYDEV_INSERT_DYLIB` is set to `YES`, the script performs several operations to inject the dynamic library into the target application:

1. Copies the target dylib to the app's Frameworks directory
2. Copies additional frameworks from the MonkeyDev Frameworks directory
3. Conditionally includes libsubstrate.dylib based on the `MONKEYDEV_ADD_SUBSTRATE` setting
4. Removes debug frameworks in Release mode
5. Modifies the app binary to load the dylib at runtime

```mermaid
flowchart TD
    check["Check MONKEYDEV_INSERT_DYLIB"]
    check -->|"YES"| copyDylib["Copy Target Dylib"]
    check -->|"NO"| skip["Skip Injection"]
    
    copyDylib --> copyFrameworks["Copy MonkeyDev Frameworks"]
    copyFrameworks --> checkSubstrate["Check MONKEYDEV_ADD_SUBSTRATE"]
    
    checkSubstrate -->|"NO"| removeSubstrate["Remove libsubstrate.dylib"]
    checkSubstrate -->|"YES"| keepSubstrate["Keep libsubstrate.dylib"]
    
    removeSubstrate --> checkRelease["Check if Release Build"]
    keepSubstrate --> checkRelease
    
    checkRelease -->|"YES"| removeDebug["Remove Debug Frameworks"]
    checkRelease -->|"NO"| keepDebug["Keep Debug Frameworks"]
    
    removeDebug --> modifyBinary["Modify App Binary"]
    keepDebug --> modifyBinary
    
    modifyBinary --> unrestrict["Unrestrict Binary"]
    unrestrict --> chmod["Set Execute Permissions"]
```

Sources: [Tools/pack.sh:146-178]()

## Info.plist Modifications

The script makes several modifications to the app's Info.plist:

1. Updates the display name in the app's localized InfoPlist.strings files
2. Sets the bundle identifier based on the `MONKEYDEV_DEFAULT_BUNDLEID` setting
3. Updates the app icon information

Sources: [Tools/pack.sh:180-203]()

## Resource Handling

The script processes resources from two sources:

1. Custom resources in the `${TARGET_NAME}/Resources` directory
2. CocoaPods resources and frameworks

For custom resources, the script compiles storyboard files and copies other resources directly to the app.

Sources: [Tools/pack.sh:158-168](), [Tools/pack.sh:207-222]()

## Configuration Options

To effectively use the `pack.sh` script, you can configure the following environment variables:

| Variable | Description | Values | Default |
|----------|-------------|--------|---------|
| `MONKEYDEV_INSERT_DYLIB` | Controls whether dylib injection is performed | `YES`/`NO` | `YES` |
| `MONKEYDEV_TARGET_APP` | Specifies the target app bundle ID for pulling from jailbroken device | App bundle ID or `Optional` | `Optional` |
| `MONKEYDEV_ADD_SUBSTRATE` | Controls whether to include libsubstrate.dylib | `YES`/`NO` | `YES` |
| `MONKEYDEV_DEFAULT_BUNDLEID` | Controls whether to use the original or custom bundle ID | `YES`/`NO` | `NO` |
| `MONKEYDEV_CLASS_DUMP` | Passed to monkeyparser for class dumping | - | - |
| `MONKEYDEV_RESTORE_SYMBOL` | Passed to monkeyparser for symbol restoration | - | - |

Sources: [Tools/pack.sh:24-28](), [Tools/pack.sh:58]()

## Code Signing

The script supports code signing when invoked with the "codesign" argument. This triggers the monkeyparser to sign the app with the provided identity.

If `MONKEYDEV_INSERT_DYLIB` is set to `NO`, the script removes the target dylib from the app after code signing is complete.

Sources: [Tools/pack.sh:225-232]()

## Integration with Other MonkeyDev Components

The `pack.sh` script integrates with several other MonkeyDev components:

```mermaid
flowchart TD
    subgraph "MonkeyDev Components"
        pack["pack.sh"]
        monkey["monkeyparser"]
        createIPA["createIPA.command"]
        dump["dump.py"]
        frameworks["MonkeyDev Frameworks"]
    end
    
    subgraph "Xcode Build System"
        buildPhase["Build Phase"]
        product["Build Products"]
    end
    
    subgraph "Target Application"
        app["Target .app"]
        ipa["Target .ipa"]
        jailbreak["Jailbroken Device"]
    end
    
    buildPhase --> pack
    pack --> monkey
    pack --> createIPA
    pack --> dump
    
    app --> pack
    ipa --> pack
    jailbreak --> dump
    dump --> pack
    
    frameworks --> pack
    pack --> product
```

Sources: [Tools/pack.sh:1-22](), [Tools/pack.sh:58](), [Tools/pack.sh:89-92](), [Tools/pack.sh:174-177]()

## Summary

The `pack.sh` script is the central component in MonkeyDev's application modification system. It provides a comprehensive pipeline for transforming regular iOS applications into modified versions with injected functionality, custom resources, and updated metadata. Through a series of well-defined steps, it ensures that the resulting application maintains its functionality while incorporating the additional features provided by MonkeyDev.

---

# Page: Dylib Injection

# Dylib Injection

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Frameworks/libsubstrate.dylib](Frameworks/libsubstrate.dylib)
- [MFrameworks/libsubstitute.dylib](MFrameworks/libsubstitute.dylib)
- [MFrameworks/substrate.h](MFrameworks/substrate.h)
- [Tools/mpack.sh](Tools/mpack.sh)
- [Tools/pack.sh](Tools/pack.sh)
- [include/substrate.h](include/substrate.h)

</details>



This document explains how MonkeyDev performs dynamic library (dylib) injection into iOS applications. Dylib injection is the process of inserting custom code into existing iOS applications by forcing them to load additional dynamic libraries at runtime. This allows for modifying application behavior without changing the original source code.

For information about the specific frameworks that can be injected, see [Frameworks and Libraries](#5). For details on the overall packaging process, see [iOS Application Packaging](#4).

## Overview of Dylib Injection

MonkeyDev's dylib injection system enables developers to modify iOS applications by injecting custom dynamic libraries into the target application's binary. This is achieved through a combination of binary manipulation and runtime loading mechanisms.

The dylib injection process follows these key steps:

1. Building the custom dylib that contains the code to be injected
2. Copying necessary dynamic libraries to the target application's Frameworks directory
3. Modifying the target application's binary to load the custom dylib at startup
4. Setting up required dependencies, including libsubstrate.dylib

Sources: [Tools/pack.sh:146-156](), [Tools/pack.sh:173-178]()

## Injection Process

```mermaid
flowchart TD
    A["Target iOS App"] --> B["pack.sh"]
    B --> C{"MONKEYDEV_INSERT_DYLIB == YES?"}
    C -->|"Yes"| D["Copy Custom Dylib to App Frameworks"]
    C -->|"Yes"| E["Copy libsubstrate.dylib to App Frameworks"]
    C -->|"Yes"| F["Copy Debug Tools to App Frameworks"]
    C -->|"No"| G["Skip Injection"]
    D --> H["Use monkeyparser to Inject Dylib Load Commands"]
    E --> H
    F --> H
    G --> I["Continue App Packaging"]
    H --> I
```

The MonkeyDev packaging script checks if dylib injection is enabled via the `MONKEYDEV_INSERT_DYLIB` environment variable. If enabled, it copies both the custom-built dylib and the required substrate library to the application's Frameworks directory and then modifies the app binary to load these libraries at startup.

Sources: [Tools/pack.sh:146-156](), [Tools/pack.sh:173-178]()

## Components of Dylib Injection

```mermaid
graph LR
    A["lib{TARGET_NAME}Dylib.dylib"] -->|"Custom Code"| D["Target App Binary"]
    B["libsubstrate.dylib"] -->|"Function/Method Hooking"| D
    C["Debug Tools"] -->|"Optional"| D
    
    subgraph "App Package"
        D
        subgraph "Frameworks Directory"
            A
            B
            C
        end
    end
```

The main components involved in the dylib injection process are:

| Component | Description | Source |
|-----------|-------------|--------|
| lib{TARGET_NAME}Dylib.dylib | Custom-built dylib containing code to be injected into the target app | [Tools/pack.sh:147]() |
| libsubstrate.dylib | Core library providing function hooking capabilities | [Tools/pack.sh:148]() |
| RevealServer.framework | UI debugging tool (removed in release builds) | [Tools/pack.sh:153]() |
| libcycript*.dylib | Runtime scripting capabilities (removed in release builds) | [Tools/pack.sh:154]() |

Sources: [Tools/pack.sh:146-156]()

## Technical Implementation

MonkeyDev uses a utility called `monkeyparser` to perform the actual binary modification that injects the dylib load commands. The command used for injection is:

```
"$MONKEYPARSER" install -c load -p "@executable_path/Frameworks/lib""${TARGET_NAME}""Dylib.dylib" -t "${BUILD_APP_PATH}/${APP_BINARY}"
```

This command adds a dynamic library load command to the target app binary, instructing it to load the specified dylib from the relative path `@executable_path/Frameworks/` when the application starts.

The injection process modifies the Mach-O header of the binary to include the necessary LC_LOAD_DYLIB commands.

Sources: [Tools/pack.sh:173-178]()

## Runtime Behavior

```mermaid
sequenceDiagram
    participant App as "iOS App Process"
    participant Loader as "dyld (Dynamic Loader)"
    participant CustomDylib as "lib{TARGET_NAME}Dylib.dylib"
    participant Substrate as "libsubstrate.dylib"
    participant OriginalCode as "Original App Code"
    
    App->>Loader: Launch
    Loader->>App: Load main binary
    Loader->>CustomDylib: Load (via LC_LOAD_DYLIB)
    Loader->>Substrate: Load (via dependency)
    CustomDylib->>Substrate: Use for hooking
    Substrate->>OriginalCode: Hook methods/functions
    App->>OriginalCode: Execute
    OriginalCode->>CustomDylib: Call hooked methods
```

When an injected application launches:

1. The iOS dynamic loader (dyld) reads the Mach-O header and sees the custom load commands
2. The custom dylib is loaded into the application's memory space
3. The libsubstrate.dylib library is loaded to provide hooking capabilities
4. The custom dylib's constructor functions run, typically setting up hooks on target functions
5. When the app runs, calls to hooked functions are redirected to the custom implementations

Sources: [include/substrate.h:66-74](), [Tools/pack.sh:173-178]()

## Configuration Options

MonkeyDev provides several configuration options to control the dylib injection process:

| Option | Description | Default | Source |
|--------|-------------|---------|--------|
| MONKEYDEV_INSERT_DYLIB | Controls whether to inject dylibs | YES | [Tools/pack.sh:25]() |
| MONKEYDEV_ADD_SUBSTRATE | Controls whether to add libsubstrate.dylib | YES | [Tools/pack.sh:27]() |

For release builds, debug tools like RevealServer.framework and libcycript.dylib are automatically removed from the injection process.

Sources: [Tools/pack.sh:25-28](), [Tools/pack.sh:152-155]()

## Substrate Library

The libsubstrate.dylib library is a core component that provides the following capabilities to injected code:

1. **Function Hooking**: The ability to replace functions in the target app with custom implementations using `MSHookFunction`
2. **Objective-C Method Swizzling**: The ability to replace Objective-C methods with custom implementations using `MSHookMessageEx`
3. **Symbol Finding**: Utilities to find symbols in loaded images/binaries

Here's an example of how these capabilities might be used in a custom dylib:

```c
// Hooking a C function
void *original_function = NULL;
MSHookFunction((void *)target_function, (void *)replacement_function, &original_function);

// Hooking an Objective-C method
Class targetClass = objc_getClass("TargetClassName");
SEL targetSelector = @selector(targetMethod:);
MSHookMessageEx(targetClass, targetSelector, (IMP)replacement_method, (IMP *)&original_method);
```

Sources: [include/substrate.h:66-74](), [include/substrate.h:160-172]()

## Platform Differences

While the core dylib injection mechanics are similar across platforms, there are some differences in implementation:

1. **iOS**: Uses `pack.sh` and injects to the app's Frameworks directory
2. **macOS**: Uses `mpack.sh` and often injects to the Contents/MacOS directory

macOS applications follow a slightly different injection process, as shown in the `mpack.sh` script.

Sources: [Tools/pack.sh:146-156](), [Tools/mpack.sh:45-51]()

## Injection Techniques

MonkeyDev uses a few different technical approaches to ensure successful dylib injection:

1. **LC_LOAD_DYLIB Command**: The primary method is to add a load command to the Mach-O header that tells dyld to load the custom dylib.

2. **Unrestricting Binary**: The `monkeyparser` tool is also used to unrestrict the binary, which may bypass certain security restrictions:
   ```bash
   "$MONKEYPARSER" unrestrict -t "${BUILD_APP_PATH}/${APP_BINARY}"
   ```

3. **Code Signing**: After injection, the modified binary needs to be re-signed, which is handled by the codesign process.

Sources: [Tools/pack.sh:173-178](), [Tools/pack.sh:225-232]()

## Common Issues and Troubleshooting

When working with dylib injection, several common issues may arise:

1. **Binary Protection**: Some apps have protections that detect or prevent dylib injection.
2. **Compatibility Issues**: The injected code must be compatible with the target app's architecture.
3. **Symbol Resolution**: Hooked functions/methods must be correctly identified in the target binary.
4. **Load Order**: Ensuring dependencies are loaded in the correct order.

If injection fails, checking the following can help:
- Verify the app binary is properly unrestricted
- Ensure all required frameworks are correctly copied
- Confirm the architecture of your dylib matches the target app
- Check if the app implements any anti-tampering protections

Sources: [Tools/pack.sh:173-178]()

## Integration with MonkeyDev Build System

The dylib injection process is automatically integrated into MonkeyDev's build system. When building a project:

1. The custom dylib is built first
2. The `pack.sh` script is executed during the packaging phase
3. If `MONKEYDEV_INSERT_DYLIB` is set to "YES", the injection process occurs
4. The app is code signed after injection

This integration allows developers to focus on writing the code to be injected rather than handling the technical details of the injection process.

Sources: [Tools/pack.sh:67-233]()

---

# Page: Code Signing

# Code Signing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Tools/pack.sh](Tools/pack.sh)
- [bin/md](bin/md)

</details>



This document explains the code signing process in MonkeyDev, a critical component for creating installable iOS applications after modification. Code signing verifies the identity of the developer and ensures the integrity of the application when distributed to devices. For information about how injected libraries work with signing, see [Dylib Injection](#4.2).

## Overview of Code Signing in MonkeyDev

MonkeyDev provides two methods for code signing iOS applications:

1. **Apple's codesign tool** - Used when a valid developer certificate is provided
2. **ldid** - Used when no certificate is available (suitable for jailbroken devices)

The code signing process occurs during the Xcode build phase and during final packaging.

Sources: [bin/md:284-331](), [Tools/pack.sh:225-229]()

## Code Signing Tools and Decision Logic

```mermaid
flowchart TD
    A["signCode() Function"] --> B{"Identity Empty or '-'?"}
    B -->|"Yes"| C["Use ldid"]
    B -->|"No"| D["Use codesign"]
    C --> E{"CODE_SIGN_ENTITLEMENTS Set?"}
    D --> F{"CODE_SIGN_ENTITLEMENTS Set?"}
    E -->|"Yes"| G["ldid with -S and entitlements"]
    E -->|"No"| H["ldid with -S flag only"]
    F -->|"Yes"| I["codesign with -fs and entitlements"]
    F -->|"No"| J["codesign with -fs flag only"]
```

The `signCode()` function in MonkeyDev determines which tool to use based on the provided identity:

```bash
if [[ "$identityToSignWith" == "" || "$identityToSignWith" == "-" ]]; then
    # use ldid
    cmdBin="ldid"
else
    # use codesign
    cmdBin=`xcodebuild -sdk iphoneos -find codesign`
fi
```

Sources: [bin/md:296-322]()

## Code Signing Process Flow

```mermaid
sequenceDiagram
    participant BP as "Build Process"
    participant Pack as "pack.sh"
    participant MD as "md Tool"
    participant MP as "monkeyparser"
    participant CS as "codesign/ldid"
    
    Note over BP: Xcode Build Phase
    BP->>MD: Call xcodeBuildPhase()
    
    alt Static Library with No Identity
        MD->>BP: Skip signing
    else Platform not iphoneos
        MD->>BP: Skip signing
    else Normal iOS App
        MD->>MD: Call signCode()
        MD->>CS: Sign executable
        CS-->>MD: Return signed executable
    end
    
    Note over BP: Packaging Phase
    BP->>Pack: Call with "codesign" arg
    Pack->>MP: Call codesign command
    MP->>CS: Sign entire app bundle
    CS-->>MP: Return signed app
    MP-->>Pack: Return to pack.sh
    
    alt MONKEYDEV_INSERT_DYLIB is NO
        Pack->>Pack: Remove injected dylib
    end
```

The code signing in MonkeyDev happens at two key points:

1. During the Xcode build phase via the `md` tool's `xcodeBuildPhase()` function
2. During packaging via the `monkeyparser` tool's `codesign` command

Sources: [bin/md:790-794](), [Tools/pack.sh:225-229]()

## Implementation Details

### The signCode() Function

The `signCode()` function in the `md` command line tool handles executable signing:

1. Accepts an executable path and signing identity
2. Determines whether to use `codesign` or `ldid`
3. Configures appropriate signing parameters
4. Executes the signing operation

```bash
"$cmdBin" "${cmdArg[@]}" "$executableToSign" || panic $? "Failed."
```

Sources: [bin/md:284-331]()

### Entitlements Handling

MonkeyDev supports entitlements for both signing methods:

| Tool | Entitlements Flag |
|------|-------------------|
| ldid | `-S${PROJECT_DIR}/${entitlements}` |
| codesign | `--entitlements ${PROJECT_DIR}/${entitlements}` |

The entitlements file path is obtained from the `CODE_SIGN_ENTITLEMENTS` environment variable.

Sources: [bin/md:301-306](), [bin/md:317-321]()

### Code Signing in pack.sh

During the packaging process, code signing is triggered by passing the `codesign` argument to `pack.sh`:

```bash
if [[ "$1" == "codesign" ]]; then
    ${MONKEYPARSER} codesign -i "${EXPANDED_CODE_SIGN_IDENTITY}" -t "${BUILD_APP_PATH}"
    if [[ ${MONKEYDEV_INSERT_DYLIB} == "NO" ]];then
        rm -rf "${BUILD_APP_PATH}/Frameworks/lib${TARGET_NAME}Dylib.dylib"
    fi
fi
```

The `monkeyparser` utility handles the actual code signing of the entire application bundle.

Sources: [Tools/pack.sh:225-229]()

## Build Phase Signing Decision Logic

```mermaid
flowchart TD
    A["xcodeBuildPhase() Function"] --> B{"MACH_O_TYPE == 'staticlib' && \nCODE_SIGN_IDENTITY empty?"}
    B -->|"Yes"| C["Skip Signing\n(ldid fails on static libraries)"]
    B -->|"No"| D{"PLATFORM_NAME != 'iphoneos'?"}
    D -->|"Yes"| E["Skip Signing\n(not needed for non-iOS platforms)"]
    D -->|"No"| F["Call signCode(builtExecutable, EXPANDED_CODE_SIGN_IDENTITY)"]
    F --> G["Sign Executable"]
```

The `xcodeBuildPhase()` function includes logic to determine whether signing should be performed:

```bash
if [[ "$MACH_O_TYPE" == "staticlib" && "$CODE_SIGN_IDENTITY" == "" ]]; then
    echo "Skipping signing (since ldid would be used and it fails on static libraries)"
elif [[ "$PLATFORM_NAME" != "iphoneos" ]]; then
    echo "Skipping signing (since platform is not iphoneos)"
else
    signCode "$builtExecutable" "$EXPANDED_CODE_SIGN_IDENTITY"
fi
```

Sources: [bin/md:788-794]()

## Configuring Code Signing

To configure code signing for your MonkeyDev project, set these Xcode build settings:

| Setting | Description |
|---------|-------------|
| `CODE_SIGN_IDENTITY` | Identity name (e.g., "iPhone Developer") |
| `CODE_SIGN_ENTITLEMENTS` | Path to entitlements file |
| `EXPANDED_CODE_SIGN_IDENTITY` | Expanded identity value |
| `MONKEYDEV_INSERT_DYLIB` | Control whether to keep injected dylib after signing |

When `CODE_SIGN_IDENTITY` is empty or set to `-`, MonkeyDev will use `ldid` instead of `codesign`.

Sources: [bin/md:296-322](), [Tools/pack.sh:226-228]()

## Dynamic Library Handling

After code signing, if `MONKEYDEV_INSERT_DYLIB` is set to `"NO"`, the injected dylib will be removed:

```bash
if [[ ${MONKEYDEV_INSERT_DYLIB} == "NO" ]];then
    rm -rf "${BUILD_APP_PATH}/Frameworks/lib${TARGET_NAME}Dylib.dylib"
fi
```

This is useful when you only want to use the dylib for build-time modifications but don't want it in the final package.

Sources: [Tools/pack.sh:227-229]()

## Summary

MonkeyDev provides a flexible code signing system that supports both standard App Store distribution (via Apple's `codesign` tool) and jailbroken device distribution (via `ldid`). The signing process is integrated into the build phase and final packaging, and can be customized through various build settings.

Proper code signing is essential for creating installable applications on iOS devices, whether they are jailbroken or not. Understanding how code signing works in MonkeyDev helps ensure your modified applications can be successfully installed and run on target devices.

---

# Page: Frameworks and Libraries

# Frameworks and Libraries

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Frameworks/RevealServer.framework/RevealServer](Frameworks/RevealServer.framework/RevealServer)
- [Frameworks/libcycript.cy](Frameworks/libcycript.cy)
- [Frameworks/libcycript.dylib](Frameworks/libcycript.dylib)
- [Frameworks/libsubstrate.dylib](Frameworks/libsubstrate.dylib)
- [include/substrate.h](include/substrate.h)

</details>



This document provides detailed information about the core frameworks and libraries included with MonkeyDev. These components are essential for enabling runtime modifications, code injection, UI analysis, and debugging of iOS applications without requiring a jailbreak. For installation instructions, see [Installation and Setup](#2).

## Overview

MonkeyDev includes several powerful frameworks that enable developers to modify and analyze iOS applications. The following diagram illustrates the relationship between these frameworks and their integration into the overall system:

```mermaid
flowchart TB
    subgraph "MonkeyDev Frameworks"
        direction TB
        substrate["libsubstrate.dylib"]
        cycript["libcycript"]
        reveal["RevealServer.framework"]
        frida["FridaGadget.dylib"]
    end

    subgraph "iOS Application"
        direction TB
        app["App Binary"]
        frameworks["Frameworks Directory"]
        
        app --- frameworks
    end

    substrate -->|"Injected for\nmethod hooking"| frameworks
    cycript -->|"Runtime JavaScript\nscripting"| frameworks
    reveal -->|"UI inspection\nand analysis"| frameworks
    frida -->|"Dynamic\ninstrumentation"| frameworks

    subgraph "Developer Tools"
        direction TB
        xcode["Xcode"]
        reveal_app["Reveal App"]
        cycript_console["Cycript Console"]
        frida_scripts["Frida Scripts"]
    end

    reveal_app --- reveal
    cycript_console --- cycript
    frida_scripts --- frida
    xcode --- app
```

Sources: Based on system architecture diagrams and the organization of frameworks in the repository

## Core Frameworks

### libsubstrate.dylib

libsubstrate.dylib is a powerful code modification and injection framework based on Cydia Substrate. It enables:

- Runtime function and method hooking
- Code substitution
- Function redirection

The framework provides a C API for hooking Objective-C methods and C functions, allowing developers to modify the behavior of iOS applications without requiring source code access.

```mermaid
flowchart LR
    subgraph "libsubstrate API"
        MSHookFunction["MSHookFunction()"]
        MSHookMessage["MSHookMessageEx()"]
        MSFindSymbol["MSFindSymbol()"]
    end

    subgraph "Runtime Modification"
        original["Original Function/Method"]
        replacement["Replacement Implementation"]
        original --> replacement
    end

    MSHookFunction -->|"Hook C functions"| original
    MSHookMessage -->|"Hook Objective-C methods"| original
    MSFindSymbol -->|"Find function address"| original
```

#### Key Functions

libsubstrate provides several critical functions for method hooking:

| Function | Description |
|----------|-------------|
| `MSHookMessageEx` | Hooks an Objective-C class method, redirecting calls to your implementation |
| `MSHookFunction` | Hooks a C function, replacing it with your implementation |
| `MSFindSymbol` | Finds the address of a symbol in a specific image |

#### Usage Example

When using the substrate framework, a typical hooking pattern would be:

```objective-c
// Hook an Objective-C method
MSHookMessageEx(
    [SomeClass class],    // Target class
    @selector(methodName:),   // Target method
    (IMP)newMethod,       // Replacement implementation
    (IMP*)&originalMethod // Original method pointer
);

// Hook a C function
MSHookFunction(
    (void *)originalFunction,  // Target function
    (void *)replacementFunction, // Replacement function
    (void **)&originalFunctionPtr // Original function pointer
);
```

Sources: [include/substrate.h:1-15](), [Frameworks/libsubstrate.dylib]()

### Cycript Integration

Cycript is a JavaScript-like scripting language that allows runtime exploration and modification of iOS applications. MonkeyDev includes libcycript for advanced runtime debugging and manipulation.

#### Key Features

- JavaScript syntax with Objective-C integration
- Runtime object inspection
- Dynamic method calling
- Protocol exploration

```mermaid
flowchart TB
    subgraph "Cycript Runtime"
        cycript_core["Cycript Core"]
        javascript["JavaScript Engine"]
        objc_bridge["Objective-C Bridge"]
    end

    subgraph "iOS Application"
        runtime["iOS Runtime"]
        objects["Application Objects"]
    end

    developer["Developer"] -->|"Sends commands"| cycript_core
    cycript_core --- javascript
    cycript_core --- objc_bridge
    objc_bridge -->|"Interacts with"| runtime
    runtime --- objects
    cycript_core -->|"Returns results"| developer
```

#### Key Components in libcycript

The libcycript framework contains several important elements that enable its functionality:

| Component | Purpose |
|-----------|---------|
| Cycript JavaScript Runtime | Executes JavaScript code within the application context |
| Objective-C Bridge | Provides seamless access to Objective-C objects from JavaScript |
| Type Conversion System | Handles data conversion between JavaScript and Objective-C |
| Module System | Supports require() functionality for script inclusion |

MonkeyDev's libcycript.cy file implements various JavaScript functions for accessing and manipulating Objective-C objects from JavaScript:

```javascript
// Example from libcycript.cy
$cy_set(NSArray.prototype, {
    $cyg: function(key) {
        return objc_msgSend(this, "objectAtIndex:", key);
    },

    $cys: function(key, value) {
        return objc_msgSend(this, "setObject:atIndex:", value, key);
    },
});
```

Sources: [Frameworks/libcycript.cy:22-120](), [Frameworks/libcycript.cy:96-114]()

### RevealServer.framework

RevealServer.framework integrates the Reveal application with iOS apps for UI debugging and analysis. This framework enables real-time inspection of view hierarchies, constraints, and UI properties.

#### Key Capabilities

- Live view hierarchy inspection
- Constraint visualization and debugging
- UI measurements and spacing analysis
- Property modification at runtime

```mermaid
flowchart LR
    subgraph "Development Machine"
        reveal_app["Reveal App"]
    end

    subgraph "iOS Device/Simulator"
        ios_app["iOS App"]
        reveal_server["RevealServer.framework"]
        
        ios_app --- reveal_server
    end

    reveal_app <-->|"Network Connection\nJSON Protocol"| reveal_server
    reveal_server -->|"Monitors"| views["UIView Hierarchy"]
    reveal_server -->|"Inspects"| constraints["Auto Layout Constraints"]
    reveal_server -->|"Analyzes"| properties["UI Properties"]
```

#### Integration Process

RevealServer.framework is automatically injected into the application during the MonkeyDev build process. When the application runs:

1. RevealServer initializes and connects to the Reveal application over the network
2. It continuously monitors the application's view hierarchy
3. Reveal app displays the UI structure in real-time
4. Developers can modify properties from the Reveal interface

Sources: [Frameworks/RevealServer.framework/RevealServer]()

### FridaGadget Integration

FridaGadget.dylib enables dynamic instrumentation of iOS applications through Frida, a powerful dynamic code instrumentation toolkit.

#### Key Features

- Runtime JavaScript injection
- Function interception
- Memory manipulation
- Native code access

```mermaid
flowchart TB
    subgraph "Host Machine"
        frida_cli["Frida CLI"]
        custom_scripts["JavaScript Scripts"]
    end

    subgraph "iOS Device"
        app["iOS Application"]
        frida_gadget["FridaGadget.dylib"]
        
        app --- frida_gadget
    end

    frida_cli -->|"Connects to"| frida_gadget
    custom_scripts -->|"Executed by"| frida_gadget
    frida_gadget -->|"Instruments"| app_code["Application Code"]
    frida_gadget -->|"Monitors"| memory["Memory & Resources"]
    frida_gadget -->|"Hooks"| methods["Functions & Methods"]
```

#### Usage Patterns

FridaGadget is particularly useful for:

1. API monitoring and tracing
2. Security testing and bypass
3. Prototype patching
4. Dynamic analysis of closed-source applications

The framework is injected into the application during the MonkeyDev build process, allowing for remote connection from the Frida client tools.

## Framework Relationships and Integration

The frameworks included with MonkeyDev work together to provide a comprehensive app analysis and modification environment:

```mermaid
flowchart TD
    ios_app["iOS Application"]
    
    subgraph "Runtime Modification"
        substrate["libsubstrate.dylib"]
        hooks["Method Hooks"]
        patches["Code Patches"]
        
        substrate --> hooks
        substrate --> patches
    end
    
    subgraph "Analysis & Debugging"
        cycript["libcycript"]
        reveal["RevealServer.framework"]
        frida["FridaGadget.dylib"]
        
        cycript --> runtime_scripting["Runtime Scripting"]
        reveal --> ui_inspection["UI Inspection"]
        frida --> dynamic_instrumentation["Dynamic Instrumentation"]
    end
    
    ios_app --- substrate
    ios_app --- cycript
    ios_app --- reveal
    ios_app --- frida
    
    hooks --> analysis["Runtime Analysis"]
    patches --> modification["Behavior Modification"]
    
    analysis --- runtime_scripting
    analysis --- ui_inspection
    analysis --- dynamic_instrumentation
    
    modification --- runtime_scripting
    modification --- dynamic_instrumentation
```

Sources: Based on system architecture diagrams and the organization of frameworks in the repository

## Framework Configuration

MonkeyDev's pack.sh script automatically manages the injection of these frameworks during the build process. Developers can control which frameworks to include through:

- Project template settings
- Build settings configuration
- Custom script options

For more details on configuring these frameworks during the build process, see [iOS Application Packaging](#4).

## Summary

The frameworks and libraries included with MonkeyDev provide a comprehensive set of tools for application analysis, debugging, and modification. By integrating these components, developers can enhance their applications with runtime modifications, UI inspection capabilities, and advanced debugging features without requiring a jailbroken device.

Sources: Based on general repository analysis and functionality descriptions

---

# Page: libsubstrate.dylib

# libsubstrate.dylib

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Frameworks/libsubstrate.dylib](Frameworks/libsubstrate.dylib)
- [MFrameworks/libsubstitute.dylib](MFrameworks/libsubstitute.dylib)
- [MFrameworks/substrate.h](MFrameworks/substrate.h)
- [Tools/mpack.sh](Tools/mpack.sh)
- [include/substrate.h](include/substrate.h)

</details>



## Purpose and Overview

`libsubstrate.dylib` is a core framework component in MonkeyDev that provides powerful code injection and function hooking capabilities. It serves as the foundation for runtime modification of iOS applications, allowing developers to alter app behavior without requiring a jailbreak. This library is instrumental in MonkeyDev's ability to perform method swizzling, function hooking, and code replacement.

This document focuses specifically on the libsubstrate dynamic library and its integration within the MonkeyDev framework. For information about dylib injection mechanisms, see [Dylib Injection](#4.2).

## Core Functionality

`libsubstrate.dylib` provides several essential capabilities:

1. **Function hooking** - Allows replacing or intercepting C/C++ function calls
2. **Method swizzling** - Enables modification of Objective-C method implementations at runtime
3. **Symbol resolution** - Provides utilities to find and access symbols within binary images
4. **Cross-platform compatibility** - Works across various Apple platforms and architectures

### Key Function Interfaces

The library exposes several critical functions through its API:

| Function | Purpose |
|----------|---------|
| `MSHookFunction` | Replaces a C/C++ function implementation with custom code |
| `MSHookMessageEx` | Hooks Objective-C method implementations |
| `MSGetImageByName` | Retrieves a reference to a loaded binary image |
| `MSFindSymbol` | Locates a symbol within a binary image |

Sources: [include/substrate.h:66-74]()

## Architecture and Integration

`libsubstrate.dylib` functions as an essential bridge between the original application code and the developer's custom code. When MonkeyDev processes an application, it injects this library into the application's binary, which then facilitates the runtime modifications.

```mermaid
flowchart TD
    A["Target iOS App"] --> B["pack.sh"]
    B --> C{"Insert dylibs"}
    C -->|"Yes"| D["Insert libsubstrate.dylib"]
    D --> E["Insert Custom Dylib"]
    C -->|"No"| F["Skip Injection"]
    
    E --> G["Modified App Binary"]
    F --> G
    
    subgraph "Runtime"
        G --> H["App Execution"]
        H --> I["Original Code"]
        H --> J["Hooked Functions"]
        
        K["libsubstrate.dylib"] --> J
        L["Custom Dylib"] --> J
    end
    
    style K stroke-width:2px
    style J stroke-width:2px
```

Sources: [Tools/mpack.sh:45-51]()

## Code Injection Process

The library is injected into the target application during the packaging process. The following diagram illustrates how `libsubstrate.dylib` is integrated into the application:

```mermaid
sequenceDiagram
    participant P as "pack.sh"
    participant M as "monkeyparser"
    participant A as "App Binary"
    participant L as "libsubstrate.dylib"
    participant D as "Custom Dylib"
    
    P->>A: Check if already modified
    alt Not yet modified
        P->>L: Copy to app bundle
        P->>M: Request dylib insertion
        M->>A: Insert load command for libsubstrate.dylib
        M->>A: Update binary
    end
    P->>D: Copy custom dylib to app bundle
    Note over A: App now loads libsubstrate.dylib at startup
```

Sources: [Tools/mpack.sh:45-51]()

## Function Hooking Mechanism

At the core of `libsubstrate.dylib` is its function hooking capability. When an application is executed, the library intercepts specified function calls and redirects them to custom implementations.

```mermaid
flowchart LR
    A["Application Code"] -->|"Calls"| B["Original Function"]
    
    C["MSHookFunction()"] -->|"1. Store"| D["Original Implementation"]
    C -->|"2. Redirect"| E["Function Pointer"]
    
    A -->|"Calls"| E
    E -->|"Redirects to"| F["Custom Implementation"]
    F -->|"Optional call to"| D
    
    style C stroke-width:2px
    style E stroke-width:2px
    style F stroke-width:2px
```

Sources: [include/substrate.h:66-67](), [include/substrate.h:312-323]()

## API Design and Usage

The API is designed to be simple yet powerful, with template functions that provide type safety when hooking functions. Below are some of the key API patterns:

### Function Hooking

```cpp
// Hook a C/C++ function
void MSHookFunction(void *symbol, void *replace, void **result);

// Template version for type safety
template <typename Type_>
void MSHookFunction(Type_ *symbol, Type_ *replace, Type_ **result);
```

### Objective-C Method Hooking

```cpp
// Hook an Objective-C method
void MSHookMessageEx(Class _class, SEL sel, IMP imp, IMP *result);

// Template version
template <typename Type_>
void MSHookMessage(Class _class, SEL sel, Type_ *imp, Type_ **result);
```

Sources: [include/substrate.h:66-74](), [include/substrate.h:161-163]()

## Compatibility and Environment

`libsubstrate.dylib` is compatible with various platforms and environments. It includes specific implementations for:

- iOS devices with different architectures (ARM, ARM64)
- Objective-C runtime environments
- C/C++ applications

The library is designed to handle different runtime environments gracefully through preprocessor directives and platform-specific implementations.

## Comparison with Similar Technologies

`libsubstrate.dylib` in MonkeyDev is based on or compatible with Cydia Substrate, a well-known code modification framework in the iOS jailbreak community. However, it has been adapted to work without requiring a jailbreak.

| Feature | libsubstrate.dylib | Cydia Substrate | libsubstitute |
|---------|-------------------|----------------|---------------|
| Jailbreak Required | No | Yes | Varies |
| Function Hooking | Yes | Yes | Yes |
| Method Swizzling | Yes | Yes | Yes |
| Integration with MonkeyDev | Native | Compatibility Layer | Via Shim |
| Target Environment | iOS Apps without Jailbreak | Jailbroken iOS | Various |

Sources: [MFrameworks/substrate.h:5-17]()

## Technical Implementation

The library uses a variety of techniques to achieve function hooking:

1. **Memory modification** - Runtime patching of function prologues
2. **Symbol redirection** - Modifying the dynamic symbol table
3. **Message forwarding** - For Objective-C method swizzling

These techniques allow for seamless interception and modification of function calls without requiring source code modification.

```mermaid
graph TD
    A["Application Start"] --> B["libsubstrate.dylib loaded"]
    B --> C["Initialization"]
    C --> D["Apply Hooks"]
    D --> E{"Function Called"}
    
    E -->|"Hooked"| F["Custom Implementation"]
    E -->|"Not Hooked"| G["Original Implementation"]
    
    F -->|"Optional"| G
    
    subgraph "Hooking Process"
        H["1. Locate symbol"]
        I["2. Save original bytes"]
        J["3. Write jump instruction"]
    end
    
    D --> H
    H --> I
    I --> J
```

Sources: [include/substrate.h:66-67](), [include/substrate.h:312-323]()

## Integration Examples

When using MonkeyDev to modify applications, `libsubstrate.dylib` is automatically integrated into the process. Developers typically don't need to interact with it directly, but rather use the API provided through the substrate.h header.

Example of how MonkeyDev scripts handle the integration:

1. Copy `libsubstrate.dylib` to the target application bundle
2. Modify the application binary to load the library at startup
3. Ensure the custom dylibs can use substrate's API for hooking

Sources: [Tools/mpack.sh:45-51]()

## Summary

`libsubstrate.dylib` is a fundamental component of the MonkeyDev framework that enables powerful runtime code modification capabilities. It provides the core functionality required for function hooking and method swizzling, allowing developers to modify iOS application behavior without jailbreaking. The library serves as the foundation upon which MonkeyDev's code modification capabilities are built, making it an essential part of the non-jailbreak iOS app modification ecosystem.

---

# Page: Cycript Integration

# Cycript Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Frameworks/libcycript.cy](Frameworks/libcycript.cy)
- [Frameworks/libcycript.dylib](Frameworks/libcycript.dylib)

</details>



## Purpose and Scope

This document describes the Cycript integration in MonkeyDev, which provides runtime scripting and dynamic inspection capabilities for iOS applications. Cycript allows developers to explore and manipulate iOS applications at runtime using a JavaScript-like syntax with Objective-C extensions. For information about other debugging tools like Reveal, see [RevealServer Framework](#5.3), and for Frida integration, see [FridaGadget Integration](#5.4).

## Overview of Cycript

Cycript is a hybrid JavaScript/Objective-C interpreter that enables developers to explore and modify iOS applications at runtime. It combines the flexibility of JavaScript with direct access to Objective-C runtime features.

```mermaid
flowchart TD
    A["iOS Application"] --> B["Runtime Process"]
    B --> C["Injected Libraries"]
    C --> D["libcycript.dylib"]
    D --> E["JavaScript Engine"]
    D --> F["Objective-C Bridge"]
    E <--> G["Runtime Execution"]
    F <--> G
    G --> H["App Manipulation"]
    
    subgraph "Cycript Features"
        I["Object Inspection"]
        J["Method Swizzling"]
        K["Property Modification"]
        L["UI Manipulation"]
    end
    
    H --> I
    H --> J
    H --> K
    H --> L
```

Sources: [Frameworks/libcycript.cy:1-358]()

## Integration with MonkeyDev

MonkeyDev integrates Cycript as part of its framework components, allowing it to be injected into iOS applications. When an application is modified using MonkeyDev, the Cycript library can be included to enable runtime scripting capabilities.

```mermaid
flowchart TD
    A["MonkeyDev"] --> B["iOS App"]
    A --> C["libsubstrate.dylib"]
    A --> D["libcycript.dylib"]
    A --> E["Custom Tweak"]
    
    B --> F["Modified App"]
    C --> F
    D --> F
    E --> F
    
    F --> G["Runtime"]
    G --> H["Original Code"]
    G --> I["Injected Code"]
    I --> J["Cycript Interpreter"]
    
    J <--> K["JavaScript/Objective-C Bridge"]
    K <--> L["App Objects & Methods"]
```

Sources: [Frameworks/libcycript.cy:1-5]()

## Key Components

The Cycript integration in MonkeyDev consists of several key components:

1. **libcycript.dylib** - The core Cycript library that provides the JavaScript/Objective-C interpreter
2. **libcycript.cy** - A JavaScript file that extends Cycript functionality with additional utilities

### Extended JavaScript Types

The Cycript integration extends various JavaScript native types to make them more useful in the context of iOS application manipulation:

| Type | Extensions |
|------|------------|
| Boolean | Custom CYON serialization |
| Date | Custom CYON serialization |
| Error | Enhanced error reporting with stack traces |
| Number | Type identification and serialization |
| RegExp | Custom CYON serialization |

Sources: [Frameworks/libcycript.cy:24-93]()

### Objective-C Collection Integration

When the Objective-C bridge is available, the integration provides convenient accessors for Objective-C collection types:

| Collection Type | Extensions |
|----------------|------------|
| NSArray | `$cyg` method for indexed access, `$cys` method for setting values |
| NSDictionary | `$cyg` method for key-based access, `$cys` method for setting key-value pairs |

Sources: [Frameworks/libcycript.cy:95-115]()

## Module System

The Cycript integration implements a Node.js-like module system to allow for modular code organization and reuse.

```mermaid
flowchart LR
    A["require()"] --> B["require.resolve()"]
    B --> C{"Location Type?"}
    
    C -->|"Absolute Path"| D["Check for file"]
    C -->|"Relative Path"| E["Resolve from CWD"]
    C -->|"Module Name"| F["Search node_modules"]
    
    D --> G{"File exists?"}
    E --> G
    F --> G
    
    G -->|"Yes"| H["Load and Execute"]
    G -->|"No"| I["Error: Cannot find module"]
    
    F --> J["Search in Library Path"]
    F --> K["Search in Documents Path"]
```

Sources: [Frameworks/libcycript.cy:117-229]()

## Process Environment

The Cycript integration provides a Node.js-like `process` object that allows access to environment variables and system information:

| Process Property | Description |
|-----------------|-------------|
| `process.env` | Access to environment variables |
| `process.cwd()` | Returns the current working directory |
| `process.pid` | Returns the process ID |

Sources: [Frameworks/libcycript.cy:339-356]()

## Using Cycript with MonkeyDev

To use Cycript with a MonkeyDev-modified application:

1. Ensure the Cycript integration is included in your MonkeyDev project
2. Launch the modified application on a device or simulator
3. Connect to the application using Cycript
4. Use JavaScript with Objective-C syntax to interact with the application

### Common Usage Patterns

```javascript
// Get the application delegate
var delegate = [UIApplication sharedApplication].delegate;

// Access view controllers
var rootViewController = delegate.window.rootViewController;

// Modify properties at runtime
rootViewController.view.backgroundColor = [UIColor redColor];

// Call methods
[rootViewController viewDidLoad];

// Enumerate objects
for (var view in [rootViewController.view subviews]) {
    console.log(view);
}
```

## Integration with Other MonkeyDev Components

Cycript works alongside other MonkeyDev components to provide a comprehensive application manipulation toolkit:

```mermaid
flowchart TD
    A["MonkeyDev Runtime"] --> B["libsubstrate.dylib"]
    A --> C["libcycript.dylib"]
    A --> D["RevealServer.framework"]
    A --> E["FridaGadget.dylib"]
    
    B --> F["Method Hooking"]
    C --> G["Runtime Scripting"]
    D --> H["UI Inspection"]
    E --> I["Dynamic Instrumentation"]
    
    F <--> G
    G <--> H
    G <--> I
    
    subgraph "Application"
        J["Application Code"]
        K["UI Elements"]
        L["Runtime Objects"]
    end
    
    F --> J
    G --> J
    G --> K
    G --> L
    H --> K
    I --> J
    I --> L
```

Sources: [Frameworks/libcycript.cy:1-358]()

## Advantages of Cycript Integration

1. **Runtime Exploration**: Inspect objects, methods, and properties at runtime
2. **Dynamic Modification**: Change application behavior without recompiling
3. **Rapid Prototyping**: Test changes quickly without a full development cycle
4. **Debugging Aid**: Examine application state during debugging
5. **Learning Tool**: Understand how applications work by exploring their internals

## Limitations

1. **Performance Impact**: Runtime scripting can impact application performance
2. **Stability Concerns**: Incorrect manipulations can cause application crashes
3. **Security Implications**: Runtime scripting capabilities could be exploited if not properly secured

## Related Components

For more comprehensive iOS application modification, Cycript can be used alongside:

- [libsubstrate.dylib](#5.1) for function and method hooking
- [RevealServer Framework](#5.3) for UI inspection and visualization
- [FridaGadget Integration](#5.4) for dynamic instrumentation and code tracing

Sources: [Frameworks/libcycript.cy:1-358]()

---

# Page: RevealServer Framework

# RevealServer Framework

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Frameworks/RevealServer.framework/Info.plist](Frameworks/RevealServer.framework/Info.plist)
- [Frameworks/RevealServer.framework/RevealServer](Frameworks/RevealServer.framework/RevealServer)

</details>



## Purpose and Scope
The RevealServer Framework is a component integrated within MonkeyDev that provides runtime UI inspection capabilities for iOS applications. This document covers the technical details of the RevealServer Framework, its integration within MonkeyDev, and how it enables UI debugging of iOS applications.

For information about other frameworks included in MonkeyDev, see [Frameworks and Libraries](#5).

## Overview
RevealServer is a framework developed by Itty Bitty Apps that works in conjunction with the Reveal application - a visual debugging tool for iOS developers. When embedded in an iOS application, RevealServer enables the Reveal client (running on macOS) to connect to the application and inspect its UI hierarchy in real-time.

In the context of MonkeyDev, RevealServer acts as a debugging component that allows developers to analyze and understand the UI structure of iOS applications without requiring a jailbreak.

## Technical Specifications
The RevealServer Framework included in MonkeyDev has the following specifications based on its Information Property List:

| Property | Value |
|----------|-------|
| Bundle Identifier | com.ittybittyapps.RevealServer |
| Version | 14 |
| Build | 10107 |
| Minimum iOS Version | 8.0 |
| Supported Platforms | iPhoneOS |
| Device Family | iPhone (1) |

Sources: [Frameworks/RevealServer.framework/Info.plist:9-50]()

## Integration Architecture
The following diagram illustrates how RevealServer fits within the MonkeyDev architecture:

```mermaid
graph TD
    subgraph "MonkeyDev System"
        A["pack.sh Script"]
        B["iOS App Packaging"]
        C["Framework Integration"]
    end
    
    subgraph "Runtime Components"
        D["libsubstrate.dylib"]
        E["RevealServer.framework"]
        F["libcycript.dylib"]
        G["FridaGadget.dylib"]
    end
    
    subgraph "Modified iOS Application"
        H["App Binary"]
        I["Frameworks Directory"]
        J["UI Hierarchy"]
    end
    
    B --> A
    A --> C
    C --> E
    E --> I
    I --> J
    
    K["Reveal Client (macOS)"] <--> E
```

Sources: [Frameworks/RevealServer.framework/Info.plist]()

## Communication Flow
The following diagram illustrates how RevealServer communicates with the Reveal client application during runtime:

```mermaid
sequenceDiagram
    participant App as "iOS App"
    participant RevealServer as "RevealServer.framework"
    participant Client as "Reveal Client (macOS)"
    
    App->>RevealServer: Initialize during app launch
    RevealServer->>RevealServer: Start network service
    Client->>RevealServer: Discover and connect
    RevealServer->>App: Introspect UI hierarchy
    RevealServer->>Client: Send UI structure data
    Client->>RevealServer: Request property details
    RevealServer->>App: Query UI properties
    RevealServer->>Client: Send property values
    Client->>RevealServer: Modify property (optional)
    RevealServer->>App: Apply property change
    App->>RevealServer: UI update notification
    RevealServer->>Client: Send updated UI data
```

Sources: [Frameworks/RevealServer.framework/Info.plist]()

## Usage in MonkeyDev
To use the RevealServer Framework with a MonkeyDev project:

1. The framework is automatically included when using MonkeyDev templates with UI debugging capabilities
2. During the build process, `pack.sh` packages the framework with your application
3. When the application runs, RevealServer initializes and begins listening for connections
4. Open the Reveal client application on your Mac and connect to your running iOS application

## Functionality and Capabilities
RevealServer provides the following capabilities when used with the Reveal client:

1. **View Hierarchy Inspection**: Examine the complete UI hierarchy of the running application
2. **Property Examination**: View and modify properties of UI elements at runtime
3. **Layout Analysis**: Analyze layout constraints and view geometries
4. **3D Visualization**: View the UI layers in a 3D perspective to understand z-ordering
5. **Live Modification**: Make changes to UI properties and see them reflected immediately

## Compatibility and Requirements

Based on the included version of RevealServer.framework:

1. Requires iOS 8.0 or later for the target application
2. Compatible with iPhone devices
3. Requires the corresponding version of the Reveal client application
4. The iOS device and Mac running Reveal must be able to communicate over the network

Sources: [Frameworks/RevealServer.framework/Info.plist:45-50]()

## Security and Performance Considerations

When using the RevealServer Framework:

1. **Security Impact**: The framework exposes internal details of the application's UI
2. **Performance Overhead**: Including RevealServer adds processing and memory overhead
3. **Production Usage**: The framework should be removed from production builds
4. **Network Traffic**: RevealServer generates network traffic when connected to a Reveal client

## Related Components
RevealServer works alongside other MonkeyDev components:

1. **libsubstrate.dylib**: For function hooking ([libsubstrate.dylib](#5.1))
2. **Cycript Integration**: For runtime scripting ([Cycript Integration](#5.2))
3. **FridaGadget Integration**: For dynamic instrumentation ([FridaGadget Integration](#5.4))

---

# Page: FridaGadget Integration

# FridaGadget Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [bin/class-dump](bin/class-dump)

</details>



## Purpose and Scope
This document describes the integration of FridaGadget within the MonkeyDev framework. FridaGadget is a component of the Frida dynamic instrumentation toolkit that enables runtime analysis and modification of iOS applications. For information about other dynamic analysis tools in MonkeyDev, see [Cycript Integration](#5.2) and [RevealServer Framework](#5.3).

## What is FridaGadget?
FridaGadget is a dynamic library (`FridaGadget.dylib`) that, when injected into an iOS application, provides powerful dynamic instrumentation capabilities. Unlike traditional debugging approaches, FridaGadget allows developers to analyze and modify applications at runtime without source code access, making it particularly valuable for reverse engineering, security research, and dynamic analysis.

### Key Capabilities
- Dynamic function hooking and interception
- Memory inspection and modification
- Runtime method swizzling
- JavaScript-based instrumentation engine
- Non-jailbroken device support

## FridaGadget Architecture

**Frida Dynamic Instrumentation Components**

```mermaid
graph TD
    A["FridaGadget.dylib"] --> B["Core Engine"]
    B --> C["JavaScript Runtime"]
    B --> D["Interceptor Module"]
    B --> E["Memory Interface"]
    
    A --> F["Communication Layer"]
    F --> G["USB Protocol"]
    F --> H["Network Protocol"]
    
    I["Frida Client"] <--> F
    I --> J["Python/Node.js API"]
    I --> K["frida-tools CLI"]
```

Sources: Based on Frida architecture documentation

## Integration with MonkeyDev
MonkeyDev includes FridaGadget as one of its framework components. During the application packaging process, MonkeyDev can inject the FridaGadget library into iOS applications to enable dynamic instrumentation.

**MonkeyDev Integration Architecture**

```mermaid
graph TD
    A["MonkeyDev"] --> B["Framework Components"]
    B --> C["libsubstrate.dylib"]
    B --> D["libcycript.dylib"]
    B --> E["RevealServer.framework"]
    B --> F["FridaGadget.dylib"]
    
    A --> G["iOS App Packaging"]
    G --> H["pack.sh"]
    H --> I["Dylib Injection"]
    I --> J["FridaGadget Injection"]
    
    K["Modified iOS App"] --> L["App Binary"]
    K --> M["Embedded Frameworks"]
    M --> N["FridaGadget.dylib"]
```

Sources: Based on MonkeyDev architecture overview

## Instrumentation Workflow
When using FridaGadget with an application modified by MonkeyDev, the typical workflow follows these steps:

**FridaGadget Runtime Workflow**

```mermaid
sequenceDiagram
    participant Developer
    participant MonkeyDev
    participant App as "iOS Application"
    participant FridaGadget
    participant FridaClient
    
    Developer->>MonkeyDev: Configure to include FridaGadget
    MonkeyDev->>App: Package with FridaGadget.dylib
    Developer->>App: Deploy and launch
    App->>FridaGadget: Load at startup
    FridaGadget->>FridaGadget: Initialize
    FridaGadget->>FridaClient: Establish connection
    Developer->>FridaClient: Write JavaScript for instrumentation
    FridaClient->>FridaGadget: Send instrumentation code
    FridaGadget->>App: Instrument application
    App->>FridaGadget: Execute instrumented code
    FridaGadget->>FridaClient: Return results
    FridaClient->>Developer: Display information
```

Sources: Based on standard Frida operation patterns

## Configuration and Usage
To use FridaGadget with MonkeyDev, you need to:

1. Ensure FridaGadget is properly included in your MonkeyDev project
2. Install the Frida client tools (`pip install frida-tools`)
3. Connect to the device where your instrumented app is running
4. Create and run JavaScript instrumentation code via the Frida client

## Common Use Cases

| Use Case | Description |
|----------|-------------|
| Security Analysis | Examine security mechanisms and identify vulnerabilities |
| API Monitoring | Track and log API calls made by the application |
| Reverse Engineering | Understand internal workings of closed-source applications |
| Dynamic Patching | Fix issues or add features at runtime |
| Anti-tampering Bypass | Test bypass techniques for educational purposes |
| Prototyping | Test new functionality before permanent implementation |

## Example Instrumentation Scenarios

### Function Hooking
With FridaGadget, you can intercept method calls in the target application to observe parameters, modify return values, or implement custom behavior.

### Memory Analysis
FridaGadget allows examining and modifying memory regions, which is useful for understanding data structures and modifying application state.

### Network Traffic Inspection
You can monitor and potentially modify network communications by hooking into networking APIs used by the application.

## Troubleshooting
Common issues when using FridaGadget with MonkeyDev include:

1. **Connection Problems**: Ensure network connectivity between the device and Frida client.
2. **Compatibility Issues**: Verify FridaGadget is compatible with the iOS version.
3. **Injection Failures**: Check MonkeyDev configuration for proper FridaGadget inclusion.
4. **Script Errors**: Debug JavaScript errors in your instrumentation code.
5. **Device Trust**: Ensure development certificates are properly installed and trusted.

## Conclusion
FridaGadget integration in MonkeyDev provides powerful capabilities for dynamic analysis and modification of iOS applications. By combining MonkeyDev's app modification capabilities with Frida's dynamic instrumentation, developers can perform sophisticated runtime analysis without requiring a jailbroken device, making it an invaluable tool for security researchers, reverse engineers, and developers.

---

# Page: Target Application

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

# Page: UI Components

# UI Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Resource/TargetApp.app/Base.lproj/LaunchScreen.storyboardc/01J-lp-oVM-view-Ze5-6b-2t3.nib](Resource/TargetApp.app/Base.lproj/LaunchScreen.storyboardc/01J-lp-oVM-view-Ze5-6b-2t3.nib)
- [Resource/TargetApp.app/Base.lproj/LaunchScreen.storyboardc/UIViewController-01J-lp-oVM.nib](Resource/TargetApp.app/Base.lproj/LaunchScreen.storyboardc/UIViewController-01J-lp-oVM.nib)
- [Resource/TargetApp.app/Base.lproj/Main.storyboardc/BYZ-38-t0r-view-8bC-Xf-vdC.nib](Resource/TargetApp.app/Base.lproj/Main.storyboardc/BYZ-38-t0r-view-8bC-Xf-vdC.nib)
- [Resource/TargetApp.app/Base.lproj/Main.storyboardc/UIViewController-BYZ-38-t0r.nib](Resource/TargetApp.app/Base.lproj/Main.storyboardc/UIViewController-BYZ-38-t0r.nib)

</details>



This page documents the UI components within the target application bundled with MonkeyDev. These UI elements provide a basic interface for demonstrating MonkeyDev capabilities and serve as reference components that can be modified or extended in your own projects. For information about the broader target application architecture, see [Target Application](#6).

## Overview of MonkeyDev Target App UI

The MonkeyDev target application includes a simple user interface with basic components that serve as a demonstration platform. The UI consists of two primary screens: a main interface and a launch screen.

```mermaid
flowchart TD
    subgraph "Target Application UI"
        A["LaunchScreen.storyboardc"] --> |"App Start"| B["Main.storyboardc"]
        B --> |"User Action"| C["ChangeLog Display"]
    end
```

Sources: [Resource/TargetApp.app/Base.lproj/LaunchScreen.storyboardc/UIViewController-01J-lp-oVM.nib](), [Resource/TargetApp.app/Base.lproj/Main.storyboardc/UIViewController-BYZ-38-t0r.nib]()

## Main Screen Components

The main screen of the target application is represented by a `CustomViewController` class that extends `UIViewController`. This screen contains several UI elements:

1. A title label displaying "AloneMonkey"
2. A descriptive text label showing "You are the best!!!"
3. A "ShowChangeLog" button that triggers the display of a changelog
4. A text view (`changeLogInfo`) that displays changelog information when requested

```mermaid
classDiagram
    class "CustomViewController" {
        +showChangeLog(sender)
        -changeLogInfo: UITextView
    }
    class "UIViewController" {
    }
    "CustomViewController" --|> "UIViewController"
    
    class "Main UI Elements" {
        +AloneMonkey: UILabel
        +"You are the best!!!": UILabel
        +ShowChangeLog: UIButton
        +changeLogInfo: UITextView
    }
    "CustomViewController" --> "Main UI Elements": contains
```

Sources: [Resource/TargetApp.app/Base.lproj/Main.storyboardc/UIViewController-BYZ-38-t0r.nib](), [Resource/TargetApp.app/Base.lproj/Main.storyboardc/BYZ-38-t0r-view-8bC-Xf-vdC.nib]()

## UI Component Structure

The following diagram illustrates the hierarchical structure of the UI components in the main view:

```mermaid
graph TD
    A["CustomViewController View"] --> B["AloneMonkey Label"]
    A --> C["Descriptive Label"]
    A --> D["ShowChangeLog Button"]
    A --> E["changeLogInfo TextView"]
    
    D -->|"showChangeLog:"| E
```

Sources: [Resource/TargetApp.app/Base.lproj/Main.storyboardc/BYZ-38-t0r-view-8bC-Xf-vdC.nib]()

## Component Details

### Main Screen

The main screen UI elements have the following properties:

| Component | Type | Function | Notes |
|-----------|------|----------|-------|
| AloneMonkey | UILabel | Title display | Positioned at the top of the screen |
| Descriptive Label | UILabel | Shows "You are the best!!!" | Secondary information text |
| ShowChangeLog | UIButton | Triggers changelog display | Connected to `showChangeLog:` action |
| changeLogInfo | UITextView | Displays changelog content | Text view with scrolling capability |

The `showChangeLog:` action method is triggered when the user taps the ShowChangeLog button. This method updates the `changeLogInfo` text view to display changelog information.

Sources: [Resource/TargetApp.app/Base.lproj/Main.storyboardc/BYZ-38-t0r-view-8bC-Xf-vdC.nib]()

### Launch Screen

The launch screen is a simple view that displays while the application is loading. It appears to be a standard UIViewController with minimal customization, following iOS conventions for launch screens.

```mermaid
graph TD
    A["LaunchScreen UIViewController"] --> B["Main View"]
```

Sources: [Resource/TargetApp.app/Base.lproj/LaunchScreen.storyboardc/UIViewController-01J-lp-oVM.nib](), [Resource/TargetApp.app/Base.lproj/LaunchScreen.storyboardc/01J-lp-oVM-view-Ze5-6b-2t3.nib]()

## UI Interaction Flow

The following sequence diagram illustrates the typical user interaction flow with the UI components:

```mermaid
sequenceDiagram
    participant User
    participant MainView as "Main View (CustomViewController)"
    participant ChangeLogView as "changeLogInfo TextView"
    
    User->>MainView: Launch Application
    MainView->>User: Display Main UI
    User->>MainView: Tap "ShowChangeLog" Button
    MainView->>ChangeLogView: Update Text Content
    ChangeLogView->>User: Display Changelog Information
```

Sources: [Resource/TargetApp.app/Base.lproj/Main.storyboardc/BYZ-38-t0r-view-8bC-Xf-vdC.nib]()

## Customizing the UI

The target application's UI is designed to be a simple example that can be modified for your own purposes. When developing with MonkeyDev, you may:

1. Modify these existing UI components to suit your needs
2. Replace the entire UI with your own custom interface 
3. Use these components as reference when hooking into other applications

For more information on creating custom interfaces for your MonkeyDev projects, see [Creating Tweaks](#7.1).

## Integration with MonkeyDev

The UI components of the target application serve as a demonstration platform for MonkeyDev's capabilities. When used in conjunction with MonkeyDev's core features, these components can:

1. Demonstrate runtime modifications via method swizzling
2. Show visual changes resulting from code injection
3. Provide a testing ground for UI-related tweaks

For detailed information about debugging techniques that can be applied to these UI components, see [Debugging Techniques](#7.2).

---

# Page: Development Guide

# Development Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Frameworks/libsubstrate.dylib](Frameworks/libsubstrate.dylib)
- [LICENSE](LICENSE)
- [README.md](README.md)
- [Tools/pack.sh](Tools/pack.sh)
- [include/substrate.h](include/substrate.h)

</details>



## Purpose and Scope

This guide provides practical instructions for developing with MonkeyDev, a non-jailbreak iOS development toolkit. It covers the process of creating tweaks, debugging techniques, and best practices for effective development. For information about installation and setup, see [Installation and Setup](#2), or for details about the command-line tools, see [Command-Line Tools](#3).

## Development Workflow

The development process with MonkeyDev typically follows these steps:

1. Create a new project using MonkeyDev templates
2. Write code for your tweak or modification
3. Build the project with Xcode
4. MonkeyDev injects your code into the target application
5. Test the modified application
6. Debug and refine the code

### MonkeyDev Development Lifecycle

```mermaid
flowchart TD
    A["Create Project<br>(Xcode Template)"] --> B["Write Tweak Code<br>(Logos/CaptainHook)"]
    B --> C["Build Project"]
    C --> D["pack.sh Processing"]
    D --> D1["Dylib Injection"]
    D --> D2["Info.plist Modification"]
    D --> D3["Code Signing"]
    D1 --> E["Install on Device"]
    D2 --> E
    D3 --> E
    E --> F["Testing"]
    F --> G["Debugging<br>(Reveal/Cycript/Frida)"]
    G --> B
```

Sources: [Tools/pack.sh:1-232]()

## Project Structure

A typical MonkeyDev project follows this structure:

```mermaid
graph TD
    A["ProjectName/"] --> B["ProjectNameDylib/"]
    A --> C["TargetApp/"]
    A --> D["Resources/"]
    B --> E["Tweak.xm (Logos)<br>or<br>Tweak.m (CaptainHook)"]
    B --> F["Tweak.h (Headers)"]
    B --> G["fishhook/ (Optional)"]
    C --> H["Target.app<br>(original application)"]
    D --> I["Additional resources<br>to be injected"]
```

Sources: [Tools/pack.sh:13-22]()

## Creating Tweaks

MonkeyDev supports multiple tweaking methodologies:

### Types of Tweaks

| Type | Description | Use Case |
|------|-------------|----------|
| Logos Tweak | Uses a preprocessor macro language to simplify hooking methods | Simple to medium complexity tweaks |
| CaptainHook Tweak | Direct method swizzling with Objective-C | Complex tweaks with advanced requirements |
| Command-line Tool | Standalone utilities that interact with iOS | Analysis and utility tools |

### Basic Tweak Structure

When you create a new MonkeyDev project, the dylib template includes entry points for your code:

For Logos tweaks:
```
%hook ClassName
   // Override methods here
   - (void)methodName {
       %orig; // Call original implementation
       // Add your code here
   }
%end
```

For CaptainHook tweaks:
```
CHDeclareClass(ClassName);
CHMethod(0, void, ClassName, methodName) {
    CHSuper(0, ClassName, methodName);
    // Add your code here
}
```

### Injection Process

The core of MonkeyDev's functionality is the dynamic library injection process which occurs during the build phase:

```mermaid
flowchart LR
    A["Build Process"] --> B["pack.sh Script"]
    B --> C{"MONKEYDEV_INSERT_DYLIB=YES?"}
    C -->|Yes| D["Insert libTargetNameDylib.dylib"]
    C -->|No| E["Skip Injection"]
    D --> F["Update App Binary"]
    D --> G["Install libsubstrate.dylib"]
    F --> H["Code Signing"]
    G --> H
    E --> H
    H --> I["Modified iOS App"]
```

Sources: [Tools/pack.sh:146-155](), [Tools/pack.sh:174-178]()

## Debugging Techniques

MonkeyDev incorporates several debugging tools that make the development process more efficient:

### Integrated Debugging Tools

| Tool | Purpose | How it's Integrated |
|------|---------|---------------------|
| Reveal | UI inspection and analysis | Automatically injected as RevealServer.framework during non-release builds |
| Cycript | Runtime Objective-C and JavaScript bridge | Injected as libcycript.dylib for runtime exploration |
| FridaGadget | Dynamic instrumentation toolkit | Available as FridaGadget.dylib for advanced hooking |

### Debug Injection Mechanism

```mermaid
flowchart TD
    A["pack.sh"] --> B{"isRelease()?"}
    B -->|No| C["Include Debug Tools"]
    B -->|Yes| D["Skip Debug Tools"]
    C --> E["Insert RevealServer.framework"]
    C --> F["Insert libcycript.dylib"]
    C --> G["Insert FridaGadget.dylib"]
    D --> H["Production Build"]
    E --> I["Debug-Ready Build"]
    F --> I
    G --> I
```

Sources: [Tools/pack.sh:152-155]()

### Logging and Troubleshooting

When debugging your tweaks, you can add the following to your code:

1. NSLog statements for basic logging
2. Remote debugging with Cycript
3. UI inspection with Reveal
4. Runtime manipulation with Frida scripts

## Best Practices

### Code Organization

1. **Separation of Concerns**: Keep hooking logic separate from business logic
2. **Modular Design**: Split large tweaks into multiple files organized by functionality
3. **Resource Management**: Use the Resources directory for additional assets

### Performance Considerations

1. **Minimize Hook Count**: Only hook methods you actually need to modify
2. **Efficient Implementation**: Use direct method access when possible instead of messaging
3. **Cache Results**: Store computed values rather than recalculating repeatedly

### Dylib Injection Configuration

MonkeyDev provides several configuration options in the build settings:

| Setting | Purpose | Default Value |
|---------|---------|---------------|
| MONKEYDEV_INSERT_DYLIB | Controls whether to inject your dylib | YES |
| MONKEYDEV_ADD_SUBSTRATE | Controls whether to add libsubstrate | YES |
| MONKEYDEV_TARGET_APP | Specifies the target app name | Optional |
| MONKEYDEV_DEFAULT_BUNDLEID | Use original app bundle ID | NO |

Sources: [Tools/pack.sh:25-28]()

### Application Modification Workflow

The application modification process is handled primarily by the `pack.sh` script, which performs these operations:

```mermaid
flowchart TD
    A["pack.sh"] --> B["Prepare Environment"]
    B --> C["Locate Target App"]
    C --> D["Verify App"]
    D --> E["Copy App to Build Path"]
    E --> F{"Insert Dylib?"}
    F -->|Yes| G["Insert libTargetNameDylib.dylib"]
    F -->|No| H["Skip Injection"]
    G --> I["Add Frameworks"]
    I --> J["Load Resources"]
    H --> J
    J --> K["Update Info.plist"]
    K --> L["Add CocoaPods Resources"]
    L --> M["Code Signing"]
    M --> N["Finished Modified App"]
```

Sources: [Tools/pack.sh:67-223]()

## Extending MonkeyDev

### Adding Custom Frameworks

You can add custom frameworks to your MonkeyDev project by:

1. Including them in your Xcode project
2. Adding a build phase script to copy them to the Frameworks directory
3. Ensuring proper code signing

### Using CocoaPods with MonkeyDev

MonkeyDev integrates with CocoaPods for dependency management:

```mermaid
flowchart LR
    A["Podfile"] --> B["CocoaPods Process"]
    B --> C["Pods-TargetNameDylib"]
    C --> D["pack.sh CocoaPods Integration"]
    D --> E["Include Pod Frameworks"]
    D --> F["Include Pod Resources"]
    E --> G["Final Application"]
    F --> G
```

Sources: [Tools/pack.sh:208-221]()

The integration happens automatically during the build process as shown in the `pack.sh` script, which sources the CocoaPods scripts to include frameworks and resources.

## Troubleshooting Common Issues

| Issue | Possible Cause | Solution |
|-------|---------------|----------|
| App crashes on launch | Missing dependencies or incompatible hooks | Check logs, verify dylib compatibility |
| Dylib not being loaded | Incorrect injection configuration | Verify MONKEYDEV_INSERT_DYLIB is set to YES |
| Code signing failures | Invalid provisioning profile | Update provisioning profile, check entitlements |
| Method hook not working | Incorrect method signature or class name | Verify class dumping results, check method existence |

Sources: [Tools/pack.sh:58-64]()

## Advanced Techniques

### Objective-C Runtime Manipulation

MonkeyDev leverages libsubstrate.dylib for powerful Objective-C runtime manipulation:

```mermaid
flowchart TD
    A["Your Tweak"] --> B["libsubstrate.dylib"]
    B --> C["Method Swizzling"]
    B --> D["Class Hooking"]
    B --> E["Property Modification"]
    C --> F["Modified App Behavior"]
    D --> F
    E --> F
```

Sources: [Frameworks/libsubstrate.dylib]()

### Custom Resource Injection

The `pack.sh` script also handles custom resource injection:

```mermaid
flowchart LR
    A["Resources Directory"] --> B["pack.sh Processing"]
    B --> C{"File Type"}
    C -->|"Storyboard"| D["Compile with ibtool"]
    C -->|"Other Resources"| E["Direct Copy"]
    D --> F["Include in Application Bundle"]
    E --> F
```

Sources: [Tools/pack.sh:158-168]()

By following this development guide, you should be able to efficiently create, test, and refine your MonkeyDev projects to modify iOS applications without requiring a jailbreak.

---

# Page: Creating Tweaks

# Creating Tweaks

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Frameworks/libsubstrate.dylib](Frameworks/libsubstrate.dylib)
- [LICENSE](LICENSE)
- [README.md](README.md)
- [Tools/pack.sh](Tools/pack.sh)
- [include/substrate.h](include/substrate.h)

</details>



This documentation covers the process of creating and implementing tweaks using MonkeyDev. Tweaks are modifications to iOS applications that alter functionality or add new features without changing the original application's source code. This is achieved through method hooking and code injection.

For information on debugging tweaks, see [Debugging Techniques](#7.2). For best practices when creating tweaks, see [Best Practices](#7.3).

## What Are Tweaks in MonkeyDev?

Tweaks in MonkeyDev are dynamic libraries (dylibs) that get injected into target iOS applications. They hook into the application's methods at runtime to modify behavior. MonkeyDev supports both CaptainHook and Logos-style tweaks, providing flexibility for developers with different preferences.

The core of MonkeyDev's tweaking functionality relies on `libsubstrate.dylib`, which provides the method hooking capabilities necessary for runtime modification of iOS applications.

Sources: [README.md:16-20](), [Frameworks/libsubstrate.dylib:1-1]()

## Types of Tweaks

MonkeyDev supports two primary types of tweaks:

| Tweak Type | Description | Syntax |
|------------|-------------|--------|
| CaptainHook | Uses a C/C++ based hooking API | Relies on macros like `CHHook` |
| Logos | Uses a preprocessor with simplified syntax | Uses `%hook`, `%orig` syntax |

Both tweak types ultimately use the same underlying substrate hooking mechanism but differ in their syntax and organization.

Sources: [README.md:16-18]()

## Tweak Creation Workflow

### Tweak Creation Process Diagram

```mermaid
flowchart TD
    A["Create Project in Xcode"] --> B["Implement Hook Methods"]
    B --> C["Build Project"]
    C --> D["Dynamic Library Creation"]
    D --> E["Target App Selection"]
    E --> F["Dylib Injection via pack.sh"]
    F --> G["Code Signing"]
    G --> H["App Installation on Device"]
    
    subgraph "Core MonkeyDev Components"
        F
        I["libsubstrate.dylib"]
    end
    
    I -.-> F
```

Sources: [Tools/pack.sh:146-155](), [Tools/pack.sh:173-178]()

## Setting Up a Tweak Project

To create a tweak project with MonkeyDev:

1. Launch Xcode and create a new project
2. Select the appropriate MonkeyDev template:
   - MonkeyApp (for tweaking apps)
   - MonkeyAppDylib (for the dylib portion)

The project structure will include:
- A main project target 
- A dylib target where you'll implement your tweak logic

Sources: [README.md:16-20]()

## Tweak Implementation Architecture

### Component Interaction Diagram

```mermaid
flowchart TD
    A["iOS App"] --> B["App Binary"]
    C["MonkeyDev Tweak"] --> D["libTargetNameDylib.dylib"]
    
    subgraph "Runtime Components"
        E["libsubstrate.dylib"]
        F["Hooking Mechanism"]
    end
    
    D --> F
    E --> F
    F --> B
    
    B --> G["Modified App Behavior"]
```

Sources: [Tools/pack.sh:146-151](), [Tools/pack.sh:173-178]()

## Implementing a Tweak

The key steps in implementing a tweak include:

1. **Identifying target methods**: Determine which methods in the app you want to modify
2. **Creating hook implementations**: Write code to replace or augment the original methods
3. **Building and packaging**: Compile your tweak and inject it into the target app

### Method Hooking

The core of a tweak is method hooking. When you hook a method, you can:
- Execute code before the original method
- Modify parameters before calling the original method
- Replace the original method entirely
- Change the return value
- Execute code after the original method completes

Sources: [Frameworks/libsubstrate.dylib:1-1]()

### Sample Hook Structure

When creating a hook, you'll typically:

1. Identify the class and method to hook
2. Create a replacement implementation
3. Reference the original method when needed

MonkeyDev's dylib target is automatically configured to be injected by the `pack.sh` script into your target application.

Sources: [Tools/pack.sh:146-148](), [Tools/pack.sh:173-175]()

## Tweak Injection Process

### Dylib Injection Workflow

```mermaid
flowchart TD
    A["pack.sh Script"] --> B{"MONKEYDEV_INSERT_DYLIB=YES?"}
    B -->|Yes| C["Copy Tweak Dylib to Frameworks"]
    B -->|No| D["Skip Injection"]
    C --> E["Copy libsubstrate.dylib"]
    E --> F["Add Load Commands to Binary"]
    F --> G["Code Signing"]
    D --> G
```

MonkeyDev uses the `pack.sh` script to handle the injection of your dylib into the target application. This script:

1. Checks if dylib insertion is enabled (`MONKEYDEV_INSERT_DYLIB=YES`)
2. Copies your compiled dylib to the app's Frameworks directory
3. Copies `libsubstrate.dylib` if substrate addition is enabled (`MONKEYDEV_ADD_SUBSTRATE=YES`)
4. Updates the app binary to load your dylib at runtime
5. Handles code signing

Sources: [Tools/pack.sh:146-155](), [Tools/pack.sh:173-178]()

## Dylib Configuration

The `pack.sh` script uses several environment variables to control the dylib injection process:

| Variable | Default | Purpose |
|----------|---------|---------|
| `MONKEYDEV_INSERT_DYLIB` | YES | Controls whether to insert the tweak dylib |
| `MONKEYDEV_TARGET_APP` | Optional | Specifies the target app |
| `MONKEYDEV_ADD_SUBSTRATE` | YES | Controls whether to add libsubstrate.dylib |
| `MONKEYDEV_DEFAULT_BUNDLEID` | NO | Controls bundle ID handling |

These can be configured in your Xcode project settings.

Sources: [Tools/pack.sh:24-28]()

## Runtime Behavior

When a tweaked app launches:

1. The app's loader reads the load commands added by MonkeyDev
2. Your dylib and `libsubstrate.dylib` are loaded
3. Your hooks are registered with the substrate system
4. When hooked methods are called, your implementations are invoked

This allows your code to seamlessly integrate with the target application.

Sources: [Tools/pack.sh:173-178]()

## Common Challenges

When creating tweaks, you may encounter:

1. **Code signing issues**: Ensure your provisioning profile allows for app modification
2. **Symbol resolution failures**: If the app is obfuscated, you may need additional steps to identify methods
3. **Compatibility issues**: iOS updates can change APIs and break hooks
4. **Performance impact**: Excessive hooking can impact app performance

MonkeyDev provides tools to help address these challenges, including the `monkeyparser` utility for symbol processing.

Sources: [Tools/pack.sh:57-64]()

## Resources and Frameworks

MonkeyDev can also inject additional frameworks alongside your tweak:

- **RevealServer.framework**: Useful for UI inspection during development
- **libcycript.dylib**: Provides runtime scripting capabilities
- **Custom frameworks**: Additional frameworks your tweak may depend on

These resources are controlled by build settings and are typically removed in release builds.

Sources: [Tools/pack.sh:152-155]()

## Conclusion

Creating tweaks with MonkeyDev provides a powerful way to modify iOS applications without jailbreaking. By following the workflow outlined in this document, you can create, build, and deploy tweaks that enhance and modify application behavior.

Remember to refer to [Debugging Techniques](#7.2) for troubleshooting your tweaks and [Best Practices](#7.3) for guidance on creating efficient and maintainable tweaks.

---

# Page: Debugging Techniques

# Debugging Techniques

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Frameworks/RevealServer.framework/RevealServer](Frameworks/RevealServer.framework/RevealServer)
- [Frameworks/libcycript.cy](Frameworks/libcycript.cy)
- [bin/md](bin/md)

</details>



This document covers the various debugging techniques available when developing iOS applications and tweaks with MonkeyDev. For information about creating tweaks with MonkeyDev, see [Creating Tweaks](#7.1). For best practices in MonkeyDev development, see [Best Practices](#7.3).

## Overview of Debugging Tools

MonkeyDev integrates several powerful debugging tools that operate without requiring a jailbreak:

```mermaid
graph TD
    A["MonkeyDev Debugging"] --> B["Runtime Inspection"]
    A --> C["UI Debugging"]
    A --> D["Dynamic Instrumentation"]
    A --> E["Remote Debugging"]
    
    B --> B1["Cycript (libcycript.dylib)"]
    C --> C1["RevealServer.framework"]
    D --> D1["FridaGadget.dylib"]
    E --> E1["md CLI Tool SSH Commands"]
    E --> E2["Remote File Operations"]
    E --> E3["Process Management"]
```

Sources: [bin/md:4-17](), [Frameworks/libcycript.cy:1-22]()

## Debugging Library Integration

MonkeyDev automatically injects debugging libraries into your application during the build process:

| Library | Purpose | Injection Method |
|---------|---------|-----------------|
| `libcycript.dylib` | Runtime code inspection and modification | Injected by pack.sh |
| `RevealServer.framework` | UI inspection and modification | Injected by pack.sh |
| `FridaGadget.dylib` | Dynamic instrumentation | Injected by pack.sh |

These libraries are enabled through build settings and inserted during the application packaging process.

## Cycript Debugging

Cycript provides a JavaScript-like interface for inspecting and modifying Objective-C code at runtime.

### Connecting with Cycript

1. SSH into your device:
   ```bash
   ssh root@<device-ip>
   ```

2. Attach to your application:
   ```bash
   cycript -p <application-name>
   ```

### Useful Cycript Commands

| Command | Description |
|---------|-------------|
| `UIApp` | Get the UIApplication instance |
| `UIApp.keyWindow.recursiveDescription().toString()` | Print the view hierarchy |
| `choose(ClassName)` | Find all instances of a class |
| `*new ClassName` | Create a new instance of a class |

### MonkeyDev Cycript Extensions

MonkeyDev extends Cycript with useful functions:

```mermaid
graph TD
    A["Cycript Extensions"] --> B["Path Utilities"]
    A --> C["Object Inspection"]
    
    B --> B1["GetDocumentPath()"]
    B --> B2["GetLibraryPath()"]
    B --> B3["ResolveFile()"]
    B --> B4["ResolveFolder()"]
    
    C --> C1["typeid()"]
    C --> C2["$cyg and $cys methods"]
    C --> C3["toCYON()"]
```

Sources: [Frameworks/libcycript.cy:22-135](), [Frameworks/libcycript.cy:136-225]()

## Reveal UI Debugging

Reveal allows visual inspection and modification of the application's UI hierarchy.

### Using Reveal with MonkeyDev

1. Ensure your application includes `RevealServer.framework`
2. Open Reveal on your development machine
3. Connect to your device
4. Your application should appear in the available targets

### UI Debugging Capabilities

- Inspect complete view hierarchies
- Modify view properties in real-time
- Visualize constraints and layouts
- Capture UI state for debugging

## Frida Dynamic Instrumentation

Frida enables dynamic code instrumentation using JavaScript.

### Setting Up Frida

1. Ensure `FridaGadget.dylib` is included in your application
2. Install Frida tools on your development machine:
   ```bash
   pip install frida-tools
   ```
3. Connect to your application:
   ```bash
   frida -U -n "YourAppName"
   ```

### Sample Frida Script for Method Hooking

```javascript
// Hook a method to log arguments and return values
Interceptor.attach(ObjC.classes.ClassName['- methodName:'].implementation, {
  onEnter: function(args) {
    console.log('[+] Method called with argument:', ObjC.Object(args[2]));
  },
  onLeave: function(retval) {
    console.log('[+] Method returned:', ObjC.Object(retval));
  }
});
```

## Remote Debugging with MonkeyDev

MonkeyDev provides command-line tools for remote debugging through the `md` utility.

```mermaid
flowchart TD
    A["md Tool"] --> B["Remote Debugging Functions"]
    B --> C["runCmdOnDevice()"]
    B --> D["copyFileToDevice()"]
    B --> E["runFuncOnDevice()"]
    
    C --> F["SSH Command Execution"]
    D --> G["File Transfer to Device"]
    E --> H["Specific Functions"]
    
    H --> I["reboot"]
    H --> J["respring"]
    H --> K["uicache"]
    H --> L["Custom Commands"]
```

Sources: [bin/md:214-227](), [bin/md:229-245](), [bin/md:565-609]()

### SSH-Based Debugging

```bash
# Execute a command on the device
ssh root@<device-ip> <command>

# Example - view logs
ssh root@<device-ip> 'tail -f /var/log/system.log'
```

### Remote File Operations

The `copyFileToDevice` function enables copying files to the device for debugging:

```bash
scp -P<port> <local_file> root@<device-ip>:<remote_path>
```

### Process Management

The `runFuncOnDevice` function provides shortcuts for common debugging operations:

```bash
# Restart SpringBoard
ssh root@<device-ip> 'killall -9 SpringBoard'

# Clear UI cache
ssh root@<device-ip> 'su mobile -c uicache'
```

## Build-Time Debugging Features

MonkeyDev offers build settings that facilitate the debugging process:

| Build Setting | Description | Default |
|---------------|-------------|---------|
| `MonkeyDevCopyOnBuild` | Copies build to device after compilation | NO |
| `MonkeyDevInstallOnAnyBuild` | Installs package on device after any build | NO |
| `MonkeyDevClearUiCacheOnInstall` | Clears UI cache after installation | NO |
| `MonkeyDevkillProcessOnInstall` | Kills specified process after installation | "" |
| `MonkeyDevDeviceIP` | IP address of the device | "localhost" |
| `MonkeyDevDevicePort` | SSH port of the device | "22" |

Sources: [bin/md:752-861]()

## Debugging Workflow

A typical debugging workflow with MonkeyDev follows this pattern:

```mermaid
flowchart TD
    A["Build with MonkeyDev"] --> B["Deploy to Device"]
    B --> C["Connect to Device"]
    C --> D{"Select Debugging Approach"}
    
    D -->|"Runtime Inspection"| E["Use Cycript"]
    D -->|"UI Issues"| F["Use Reveal"]
    D -->|"Method Hooking"| G["Use Frida"]
    
    E --> H["Identify Issue"]
    F --> H
    G --> H
    
    H --> I["Fix Code"]
    I --> J["Rebuild and Test"]
    J --> K{"Issue Resolved?"}
    
    K -->|"Yes"| L["Complete"]
    K -->|"No"| C
```

## Advanced Debugging Techniques

### Automatic Crash Log Collection

To automatically collect crash logs from the device:

1. SSH into the device
2. Run the following command:
   ```bash
   scp -r root@<device-ip>:/var/mobile/Library/Logs/CrashReporter/ ./CrashLogs/
   ```

### Debugging dylib Injection Issues

If your dylib isn't loading correctly:

1. Check if the application binary has been correctly modified
   ```bash
   otool -L /path/to/app/binary
   ```

2. Examine launchd logs for dylib loading errors
   ```bash
   ssh root@<device-ip> 'tail -f /var/log/system.log | grep dlopen'
   ```

### Symbolic Breakpoints

Set symbolic breakpoints in Xcode to catch specific method calls:

1. Open the Breakpoint Navigator in Xcode
2. Add a Symbolic Breakpoint
3. Enter the method name (e.g., `-[ClassName methodName:]`)
4. Optionally add conditions or actions

## Xcode Build Phase Debugging

The `xcodeBuildPhase` function in `md` performs important build-time operations:

1. Validates the built executable
2. Creates a symbolic link to the latest build
3. Signs the code if necessary
4. Copies the build to the device if enabled
5. Builds and installs the package if enabled

Understanding this process helps diagnose build and deployment issues.

Sources: [bin/md:719-873]()

## Conclusion

MonkeyDev provides a comprehensive debugging toolkit for iOS application and tweak development without requiring a jailbreak. By combining Cycript for runtime inspection, Reveal for UI debugging, Frida for dynamic instrumentation, and the command-line tools for remote operations, developers can effectively diagnose and fix issues in their applications.

For more detailed information about creating tweaks, refer to [Creating Tweaks](#7.1), and for best practices in development, see [Best Practices](#7.3).

---

# Page: Best Practices

# Best Practices

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE](LICENSE)
- [README.md](README.md)
- [Tools/pack.sh](Tools/pack.sh)
- [bin/md](bin/md)

</details>



This document outlines recommended practices for effectively using MonkeyDev in your iOS application modification and development workflow. These guidelines will help you avoid common pitfalls, optimize your development process, and create more robust modifications. For specific instructions on creating tweaks, refer to [Creating Tweaks](#7.1), and for debugging guidance, see [Debugging Techniques](#7.2).

## Project Organization

Proper organization of your MonkeyDev projects can significantly improve development efficiency and maintainability.

### Recommended Project Structure

```
ProjectName/
├── ProjectNameDylib/         # Your main tweak code
│   ├── Logos files (.x, .xm) # Tweak implementation
│   └── Resources/            # Any resources for your tweak
├── TargetApp/                # Target iOS application
│   └── TargetApp.ipa         # IPA file of the app to modify
└── Package/                  # Package structure for deb creation
    └── DEBIAN/               # Control files for package
        ├── control           # Package metadata
        ├── postinst          # Post-installation script
        └── prerm             # Pre-removal script
```

Sources: [Tools/pack.sh:67-126](), [bin/md:749-827]()

### Directory Management Diagram

```mermaid
flowchart TD
    A["Project Root"] --> B["ProjectNameDylib"]
    A --> C["TargetApp"]
    A --> D["Package"]
    
    B --> B1["Logos Files (.x/.xm)"]
    B --> B2["Resource Files"]
    B --> B3["Headers"]
    
    C --> C1["TargetApp.ipa or App"]
    
    D --> D1["DEBIAN Folder"]
    D1 --> D2["control file"]
    D1 --> D3["installation scripts"]
    
    E["BUILD_APP_PATH"] --> E1["Processed App"]
    E --> E2["Frameworks Folder"]
    E2 --> E3["libProjectNameDylib.dylib"]
    E2 --> E4["libsubstrate.dylib"]
    E2 --> E5["RevealServer.framework"]
```

Sources: [Tools/pack.sh:12-27](), [bin/md:745-767]()

## Dylib Development

Follow these practices when developing dynamic libraries for injection into iOS applications.

### Code Organization

1. **Minimize Hook Footprint**: Only hook the necessary methods to achieve your goal. Excessive hooking can lead to performance issues and increase the chance of conflicts.

2. **Method Signature Accuracy**: Ensure that method signatures in your hooks exactly match the original methods, including argument types and return types.

3. **Error Handling**: Implement proper error handling to prevent your tweak from causing app crashes.

4. **Versioning Compatibility**: Add version checking to ensure your tweak is compatible with the target app version.

### Injection Management Diagram

```mermaid
flowchart TD
    A["iOS App Binary"] --> B["MonkeyDev Process"]
    B --> C["Dylib Injection"]
    C --> D["libProjectNameDylib.dylib"]
    C --> E["libsubstrate.dylib"]
    
    F["MONKEYDEV_INSERT_DYLIB\n(Configuration Flag)"] --> C
    
    G["pack.sh Script"] --> H["Executable Modification"]
    H --> I["Install Load Command"]
    I --> J["@executable_path/Frameworks/libProjectNameDylib.dylib"]
    
    K["monkeyparser utility"] --> I
```

Sources: [Tools/pack.sh:146-178]()

## Configuration Management

Properly configuring your MonkeyDev environment ensures consistent and reliable builds.

### Build Settings

| Setting | Purpose | Recommended Value | Notes |
|---------|---------|-------------------|-------|
| `MONKEYDEV_INSERT_DYLIB` | Controls whether to inject dylib | `YES` | Set to `NO` if you only need to repackage without code injection |
| `MONKEYDEV_ADD_SUBSTRATE` | Controls inclusion of substrate library | `YES` | Required for method hooking |
| `MONKEYDEV_TARGET_APP` | Specifies target application | App bundle ID | Use `Optional` for demo app |
| `MONKEYDEV_DEFAULT_BUNDLEID` | Controls bundle ID replacement | `NO` | Set to `YES` to keep original bundle ID |
| `MonkeyDevDeviceIP` | Target device IP address | Your device IP | Required for on-device testing |
| `MonkeyDevDevicePort` | SSH port for device | `22` | Change if custom SSH port |
| `MonkeyDevCopyOnBuild` | Copy to device after build | `YES` | For rapid testing |
| `MonkeyDevInstallOnAnyBuild` | Install after any build | Depends on workflow | `YES` for rapid iteration |

Sources: [Tools/pack.sh:24-28](), [bin/md:751-761]()

### Environment Variables

Configure these environment variables in your bash profile for a smoother workflow:

```
export MonkeyDevPath="/opt/MonkeyDev"
export MonkeyDevDeviceIP="192.168.1.x"  # Your device IP
export MonkeyDevDevicePort="22"         # SSH port
```

Sources: [bin/md:6-28]()

## Application Packaging

Proper packaging ensures your modified applications work correctly on target devices.

### Packaging Process Best Practices

1. **Verify Application Integrity**: Before packaging, ensure the target application is valid and properly extracted.

2. **Resource Management**: When adding custom resources, place them in the `Resources` directory of your tweak project. They will be automatically copied to the final application bundle.

3. **Framework Dependencies**: If your tweak depends on additional frameworks, include them properly to avoid runtime issues.

4. **Bundle ID Handling**: Decide whether to use the original bundle ID or a custom one based on your distribution needs.

5. **Code Signing**: Ensure you have valid signing certificates for distribution, especially for non-jailbroken devices.

### Packaging Workflow Diagram

```mermaid
flowchart TD
    A["TargetApp.ipa/app"] --> B["pack.sh"]
    B --> C{"Verify App"}
    C -->|Valid| D["Copy to BUILD_APP_PATH"]
    C -->|Invalid| E["Error: Invalid App"]
    
    D --> F["Insert Dylibs"]
    F --> G["libProjectNameDylib.dylib"]
    F --> H["libsubstrate.dylib"]
    F --> I["Debug Frameworks"]
    
    J["Add Resources"] --> D
    
    D --> K["Update Info.plist"]
    K --> L["Set BundleID"]
    K --> M["Update DisplayName"]
    
    D --> N["Code Signing"]
    N --> O["Sign with Identity"]
    N --> P["Sign with ldid"]
    
    Q["Release Mode"] --> R["Remove Debug Frameworks"]
    R --> I
```

Sources: [Tools/pack.sh:67-223]()

## Deployment Strategies

Choose the appropriate deployment strategy based on your development phase and target audience.

### Development Deployment

For rapid development iterations:

1. **Use `MonkeyDevCopyOnBuild`**: Enable this option to automatically copy the built application to your test device.

2. **Use `MonkeyDevInstallOnAnyBuild`**: Enable to automatically install on the device after each build.

3. **Configure Process Management**: Use `MonkeyDevkillProcessOnInstall` to automatically restart the target application or SpringBoard.

### Release Deployment

For distributing to end-users:

1. **Use Release Configuration**: Build with Release configuration to strip debug symbols and frameworks.

2. **Package as IPA**: Generate IPA files for distribution using the provided script.

3. **Consider Distribution Method**: For non-jailbroken devices, ensure proper code signing and provisioning.

Sources: [bin/md:815-869]()

## Debugging Techniques

Effective debugging can save hours of development time when working with MonkeyDev.

### Debug Tools Integration

| Tool | Purpose | When to Use |
|------|---------|-------------|
| RevealServer.framework | UI inspection | During UI modification development |
| Cycript | Runtime scripting | For runtime inspection and modification |
| FridaGadget.dylib | Dynamic instrumentation | For complex runtime analysis |
| class-dump | Header extraction | Initial analysis of target application |

Sources: [Tools/pack.sh:145-156]()

### Common Issues and Solutions

1. **App Crashes on Launch**: 
   - Check for dylib compatibility issues
   - Verify all required frameworks are included
   - Ensure code signing is properly configured

2. **Hooks Not Working**: 
   - Verify method signatures exactly match the original methods
   - Check if the application is obfuscated
   - Ensure libsubstrate is properly injected

3. **Resource Loading Issues**: 
   - Verify resources are in the correct location
   - Check bundle ID configurations
   - Examine Info.plist modifications

4. **Device Communication Problems**:
   - Verify device IP and port settings
   - Ensure SSH is properly configured on the device
   - Check network connectivity and firewalls

## Performance Optimization

Optimizing your tweaks ensures they don't adversely affect the target application's performance.

### Hooking Optimization

1. **Use Selective Hooking**: Only hook methods that are absolutely necessary for your functionality.

2. **Lazy Loading**: Defer initialization of resources until they're actually needed.

3. **Method Swizzling Caution**: Be careful with method swizzling, especially for frequently called methods.

4. **Threading Awareness**: Be mindful of threading contexts when hooking methods that run on specific threads.

### Memory Management

1. **Avoid Memory Leaks**: Properly manage object lifecycles, especially when dealing with Objective-C and C/C++ code.

2. **Minimize Global State**: Excessive global variables can lead to memory issues and make debugging harder.

3. **Resource Cleanup**: Implement proper cleanup when your tweak is unloaded or the application terminates.

## Security Considerations

Security should be a priority when developing MonkeyDev tweaks.

### Security Checklist

1. **Sensitive Data Handling**: Never store sensitive data in plaintext or in easily accessible locations.

2. **Avoid Excessive Privileges**: Don't request or use more privileges than necessary for your tweak.

3. **Respect Privacy**: Be transparent about what data your tweak collects and why.

4. **Input Validation**: Always validate inputs, especially when hooking methods that process external data.

5. **Code Obfuscation**: Consider obfuscating your tweak code to protect intellectual property, but don't rely on it for security.

### Ethical Development

1. **Legal Compliance**: Ensure your modifications comply with applicable laws and terms of service.

2. **Transparency**: Be clear about what your tweak does to the target application.

3. **No Malicious Code**: Never include harmful functionality in your tweaks.

Sources: [README.md:30-30]()

## CocoaPods Integration

MonkeyDev supports CocoaPods for managing dependencies in your tweak projects.

### CocoaPods Best Practices

1. **Use Private Specs Repo**: Utilize the MonkeyDevSpecs repository for non-jailbreak tweak dependencies.

2. **Dependency Management**: Keep dependencies minimal and up-to-date to avoid conflicts.

3. **Podfile Configuration**: Properly configure your Podfile to target the dylib target.

```
target 'YourProjectNameDylib' do
  pod 'DependencyName'
end
```

4. **Framework Integration**: MonkeyDev automatically handles embedding frameworks from CocoaPods.

Sources: [Tools/pack.sh:207-222](), [README.md:26-26]()

## Continuous Integration

Setting up CI/CD pipelines can streamline your MonkeyDev development workflow.

### CI Pipeline Recommendations

1. **Automated Building**: Configure automated builds to verify code changes.

2. **Testing Framework**: Implement a testing framework to validate tweak functionality.

3. **Version Management**: Use semantic versioning for your tweaks.

4. **Artifact Preservation**: Store build artifacts (IPAs, DEBs) for easy access and distribution.

## Conclusion

Following these best practices will help you develop more robust, efficient, and maintainable tweaks with MonkeyDev. The recommendations represent a balance between development speed, code quality, and user experience. As the iOS ecosystem evolves, staying updated with the latest techniques and tools is essential for successful tweak development.

Remember that iOS app modification comes with responsibilities. Always respect intellectual property, privacy, and security concerns when developing and distributing your tweaks.