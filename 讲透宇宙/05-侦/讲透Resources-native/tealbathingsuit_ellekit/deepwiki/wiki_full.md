# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [ellekit.xcodeproj/project.pbxproj](ellekit.xcodeproj/project.pbxproj)
- [packaging/postinst](packaging/postinst)
- [packaging/postrm](packaging/postrm)

</details>



ElleKit is a comprehensive function hooking and tweak injection framework designed for iOS and macOS operating systems. It provides mechanisms to modify code at runtime by patching memory pages directly, enabling developers to add or modify functionality in existing software without altering the original source code.

This document provides a high-level overview of ElleKit's architecture, its core components, and its capabilities. For detailed information about the function hooking system, see [Function Hooking System](#2.1), and for the injection system, see [Injection System](#3).

## Purpose and Features

ElleKit serves as a foundation for implementing tweaks and modifications on iOS and macOS, particularly in jailbroken environments. Its primary features include:

- C function hooking with direct memory page patching
- Objective-C method swizzling and class pair hooking
- ARM64 instruction assembly and disassembly
- Compatibility with existing tweak frameworks via MobileSubstrate and libhooker APIs
- Process injection via launchd integration
- Support for both arm64 and arm64e architectures (with Pointer Authentication Code handling)

Sources: [README.md:4-9](), [README.md:41-58]()

## System Architecture

ElleKit's architecture consists of several interdependent subsystems that work together to provide function hooking and code injection capabilities.

### Core Architecture Diagram

```mermaid
graph TD
    subgraph "ElleKit Core"
        Hook["Hook System"]
        Assembler["ARM64 Assembler"]
        ExHandler["Exception Handler"]
        PAC["Pointer Authentication"]
        MachO["Mach-O Utilities"]
    end
    
    subgraph "Injection"
        Loader["Loader"]
        Injector["libinjector.dylib"]
        Pspawn["pspawn.dylib"]
        LaunchdHook["launchd Integration"]
    end
    
    subgraph "Compatibility"
        MSLib["MobileSubstrate API"]
        LHLib["libhooker API"]
        NativeAPI["Native ElleKit API"]
    end
    
    Hook --> Assembler
    Hook --> ExHandler
    Hook --> PAC
    Hook --> MachO
    
    Loader --> Pspawn
    Pspawn --> LaunchdHook
    LaunchdHook --> Injector
    Injector --> Hook
    
    MSLib --> Hook
    LHLib --> Hook
    NativeAPI --> Hook
```

Sources: [ellekit.xcodeproj/project.pbxproj:28-94](), [ellekit.xcodeproj/project.pbxproj:295-570]()

### Function Hooking Flow

The function hooking system uses different strategies based on the target function's characteristics:

```mermaid
flowchart TD
    A["Hook Request"] --> B{"Distance Check"}
    B -->|"Within 128MB"| C["Direct Branch Patching"]
    B -->|"Beyond 128MB"| D["Exception Handler Method"]
    
    C --> E["Patch Memory with Branch Instruction"]
    D --> F["Set up Exception Port"]
    D --> G["Patch with brk #1 Instruction"]
    
    E & G --> H["Create Original Function Trampoline"]
    H --> I["Return Hook Information"]
    
    subgraph "Exception Handler Flow"
        J["Exception Triggered"]
        K["Handler Catches Exception"]
        L["Redirect to Replacement Function"]
        M["Resume Execution"]
        
        J --> K --> L --> M
    end
```

Sources: [README.md:59-64](), [README.md:66-84]()

## Core Components

ElleKit consists of several core components, each responsible for different aspects of the framework's functionality:

### Hook System

The hook system is the central component that manages function hooking. It determines the appropriate hooking strategy based on function size and distance, patches memory, and creates trampolines for original function execution.

Key files:
- `Hook.swift`: Implements the main hooking functionality
- `Orig.swift`: Manages original function preservation
- `Sizing.swift`: Determines function size for hooking strategy selection

Sources: [ellekit.xcodeproj/project.pbxproj:400-411]()

### ARM64 Assembler

A custom ARM64 assembler that generates machine code for various instructions needed in the hooking process. It supports instructions like branch instructions, data movement, arithmetic operations, and system calls.

Key files:
- `General.swift`: Basic assembler functionality
- `Branches.swift`: Branch instruction assembly
- `Math.swift`: Arithmetic instruction assembly
- `Register.swift`: Register manipulation
- `Execute.swift`: Code execution

Sources: [ellekit.xcodeproj/project.pbxproj:378-388]()

### Exception Handler

Used for hooking functions that are beyond the 128MB address range limitation of branch instructions. It sets up an exception port to catch breakpoint exceptions and redirects execution to replacement functions.

Key file:
- `Exception.swift`: Implements the exception handling mechanism

Sources: [ellekit.xcodeproj/project.pbxproj:433-437]()

### Trampoline System

Creates trampolines that preserve the original function behavior after hooking. It copies original instructions to a new memory location, fixes PC-relative addressing, and adds a jump back to the original function.

Key files:
- `Trampoline.swift`: Core trampoline functionality
- `Trampoline+Location.swift`: Manages trampoline memory locations

Sources: [ellekit.xcodeproj/project.pbxproj:297-302]()

## Injection System

The injection system is responsible for injecting ElleKit and tweaks into processes:

```mermaid
graph TD
    A["launchd"] -->|"Hooked by"| B["pspawn.dylib"]
    B -->|"Monitors"| C["Process Creation"]
    C -->|"Matches"| D{"Filter Check"}
    D -->|"Bundle ID/Path Match"| E["libinjector.dylib"]
    D -->|"No Match"| F["No Injection"]
    E -->|"Loads"| G["Tweaks"]
    G -->|"Hook"| H["Target Functions"]
```

Key components:
- `loader`: Injects pspawn.dylib into launchd
- `pspawn.dylib`: Hooks process creation in launchd
- `libinjector.dylib`: Loads and injects tweaks into target processes

Sources: [ellekit.xcodeproj/project.pbxproj:452-464](), [packaging/postinst:17-50]()

## API Compatibility

ElleKit provides compatibility with existing tweak frameworks by implementing their APIs:

| API | Description | Implementation File |
|-----|-------------|---------------------|
| MobileSubstrate API | Traditional tweak API used by many iOS tweaks | `MobileSubstrate.swift` |
| libhooker API | Modern alternative to Substrate | `Libhooker.swift` |
| Native ElleKit API | Direct access to ElleKit functionality | Various files |

Sources: [ellekit.xcodeproj/project.pbxproj:369-376](), [README.md:28-30]()

## Supported Platforms and Jailbreaks

ElleKit is designed to work with various jailbreaks and platforms:

| Platform | Architecture | Status |
|----------|--------------|--------|
| iOS 15-18 | arm64 | Supported |
| iOS 15-17 | arm64e | Supported |
| macOS Ventura | arm64/arm64e | Supported |

Jailbreak integration:
- Dopamine (iOS 15.0-16.6.1, A12-A15 + M1)
- palera1n (iOS 15.0+, A8-A11)
- meowbrek2 (iOS 15.0-15.8.1, A8-A11)

Sources: [README.md:15-26](), [packaging/postinst:28-51]()

## Function Hooking Mechanisms

ElleKit employs several hooking mechanisms based on the target function's characteristics:

### Direct Branch Patching

For functions within 128MB address range, ElleKit directly patches the function with a branch instruction to the replacement function. This is the most efficient hooking method.

### Exception Handler Method

For functions beyond the 128MB limit, ElleKit:
1. Sets up an exception port to catch breakpoint exceptions
2. Patches the target function with a `brk #1` instruction
3. When the exception is triggered, redirects execution to the replacement function

### Original Function Preservation

ElleKit preserves the original function by:
1. Creating a new executable memory page
2. Copying the original function's instructions (skipping the patched instruction)
3. Adding code to properly return to the original function flow

This allows hooks to call the original implementation when needed.

Sources: [README.md:59-84]()

## Building and Deployment

ElleKit can be built as a dynamic library or integrated as a Swift package:

- Using Xcode 14 to build the dynamic library
- Using `make deb` to build both the library and package
- Setting `MAC=1` for macOS library build
- Using Swift Package Manager for integration into Swift projects

During installation, ElleKit detects the jailbreak type and configures itself accordingly:
- For checkra1n-based jailbreaks (palera1n-c, odysseyra1n): runs the ElleKit loader
- For Dopamine/meowbrek2: relies on TweakLoader.dylib
- For Taurine/Odyssey: relies on TweakInject.dylib
- For unrecognized jailbreaks: runs the ElleKit loader

Sources: [README.md:36-38](), [packaging/postinst:28-51]()

---

# Page: Project Structure

# Project Structure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Package.swift](Package.swift)
- [ellekit.xcodeproj/project.pbxproj](ellekit.xcodeproj/project.pbxproj)

</details>



This document describes the organization of the ElleKit project, its main components, and how they relate to each other. It provides a roadmap to understand where different functionality is implemented in the codebase. For details on building and deployment, see [Building and Deployment](#1.2).

## Overview

ElleKit is a comprehensive function hooking and tweak injection system for iOS and macOS, structured as a modular codebase with several key components. The project uses Swift as its primary language with C support for low-level operations.

```mermaid
graph TD
    A["ElleKit Project Structure"]
    A --> B["Main Library Components"]
    A --> C["Injection System"]
    A --> D["Utilities & Support"]
    A --> E["Build Targets"]

    B --> B1["Core Hooking Engine"]
    B --> B2["Assembler"]
    B --> B3["API Compatibility Layers"]
    B --> B4["Exception Handler"]

    C --> C1["Loader"]
    C --> C2["pspawn.dylib"]
    C --> C3["libinjector.dylib"]

    D --> D1["Mach-O Utilities"]
    D --> D2["PAC Support"]
    D --> D3["Logging System"]
    D --> D4["Safe Mode"]

    E --> E1["libellekit.dylib"]
    E --> E2["pspawn.dylib"]
    E --> E3["libinjector.dylib"]
    E --> E4["libsafemode-ui.dylib"]
    E --> E5["Test Tools"]
```

Sources: [ellekit.xcodeproj/project.pbxproj:608-729](), [Package.swift:7-30]()

## Directory Structure

ElleKit's source code is organized into several main directories, each responsible for a specific aspect of the framework's functionality.

```mermaid
graph LR
    Root["Repository Root"] --> EK["ellekit/"]
    Root --> EKC["ellekitc/"]
    Root --> LD["launchd/"]
    Root --> LDR["loader/"]
    Root --> INJ["injector/"]
    Root --> SB["sb/"]
    Root --> TST["test/"]
    
    EK --> EK1["Assembler/"]
    EK --> EK2["API/"]
    EK --> EK3["Languages/"]
    EK --> EK4["ExceptionHandler/"]
    EK --> EK5["Mach-O/"]
    EK --> EK6["Misc/"]
    EK --> EK7["Threading/"]
    EK --> EK8["PAC/"]
    
    EKC --> EKC1["include/"]
    EKC --> EKC2["Source Files"]
    
    LD --> LD1["fishhook/"]
    LD --> LD2["safe mode/"]
    LD --> LD3["Source Files"]
```

Sources: [ellekit.xcodeproj/project.pbxproj:294-570]()

## Core Components

### Main Library (ellekit/)

The `ellekit` directory contains the core Swift code that implements the function hooking system and related utilities.

| Subdirectory | Purpose |
|--------------|---------|
| `Assembler/` | ARM64 instruction generation and manipulation |
| `API/` | Compatibility layers for existing hooking systems |
| `Languages/` | Language-specific hooking implementations |
| `ExceptionHandler/` | Exception handling for hooks and safe mode |
| `Mach-O/` | Utilities for working with Mach-O binary format |
| `Misc/` | Miscellaneous utility functions |
| `Threading/` | Thread-safe operations |
| `PAC/` | Pointer Authentication Code support |

Notable files:
- `Hook.swift`: Core hooking implementation
- `MobileSubstrate.swift`: MobileSubstrate API compatibility
- `Libhooker.swift`: libhooker API compatibility

Sources: [ellekit.xcodeproj/project.pbxproj:502-517]()

### C Components (ellekitc/)

The `ellekitc` directory contains C code that interfaces with the operating system at a lower level.

| Content | Purpose |
|---------|---------|
| `ellekitc.c` | Main C implementation |
| `routines.s` | Assembly routines |
| `JITLess.c` | JIT-less code execution |
| `include/` | Header files |

Sources: [ellekit.xcodeproj/project.pbxproj:304-323]()

### Injection System

The injection system consists of several components that work together to inject code into processes:

1. **loader**: Handles the initial setup for tweak injection
2. **launchd**: Contains code for hooking into the launchd process
3. **pspawn.dylib**: Monitors process creation through launchd
4. **injector**: Manages the actual injection of tweaks into processes

```mermaid
flowchart TD
    subgraph "Process Creation and Injection"
        Loader["loader"] --> |"loads into"| Launchd["launchd"]
        Launchd --> |"uses"| Pspawn["pspawn.dylib"]
        Pspawn --> |"monitors"| NewProcess["New Process Creation"]
        NewProcess --> |"if matched"| Injector["libinjector.dylib"]
        Injector --> |"loads"| Tweaks["Tweak Libraries"]
        Tweaks --> |"use"| ElleKit["libellekit.dylib"]
    end
```

Sources: [ellekit.xcodeproj/project.pbxproj:347-360](), [ellekit.xcodeproj/project.pbxproj:452-465](), [ellekit.xcodeproj/project.pbxproj:546-552]()

## Build Targets

ElleKit is organized into several build targets, each producing a specific binary component:

| Target Name | Output Binary | Purpose |
|-------------|--------------|---------|
| ellekit | libellekit.dylib | Core hooking library |
| launchd | pspawn.dylib | launchd integration for process monitoring |
| injector | libinjector.dylib | Code injection functionality |
| safemode-ui | libsafemode-ui.dylib | Safe mode user interface |
| loader | loader | Executable to set up the tweak system |
| test | test | Test executable |
| ptrauth-shim | ptrauth-shim | Pointer authentication utilities |

Sources: [ellekit.xcodeproj/project.pbxproj:778-784]()

## Code Organization

### Assembler System

The assembler system is responsible for generating and manipulating ARM64 instructions for hooking functions. It's organized into several specialized files:

```mermaid
classDiagram
    class "General.swift" {
        General instruction building
    }
    class "Branches.swift" {
        Branch instruction generation
    }
    class "Math.swift" {
        Mathematical instruction generation
    }
    class "Register.swift" {
        Register manipulation
    }
    class "Execute.swift" {
        Instruction execution
    }
    class "Rebind.swift" {
        PC-relative instruction rebinding
    }
    class "ptrauth.swift" {
        Pointer authentication
    }

    "General.swift" --> "Branches.swift"
    "General.swift" --> "Math.swift"
    "General.swift" --> "Register.swift"
    "Execute.swift" --> "General.swift"
    "Rebind.swift" --> "General.swift"
```

Sources: [ellekit.xcodeproj/project.pbxproj:378-389]()

### Hook Implementation

The hooking system provides various strategies for function hooking based on function size and distance:

```mermaid
flowchart TD
    Hook["Hook.swift"] -->|"uses"| Sizing["Sizing.swift"]
    Hook -->|"uses"| Trampoline["Trampoline/"]
    Hook -->|"uses"| Exception["Exception.swift"]
    Hook -->|"uses"| Slide["Slide.swift"]
    Hook -->|"uses"| PAC["PAC.swift"]
    Hook -->|"uses"| Orig["Orig.swift"]
    
    Trampoline -->|"contains"| TrampolineBase["Trampoline.swift"]
    Trampoline -->|"contains"| TrampolineLocation["Trampoline+Location.swift"]
    
    TrampolineBase -->|"uses"| Assembler["Assembler/"]
    Exception -->|"handles"| ExceptionCase["Runtime exceptions"]
```

Sources: [ellekit.xcodeproj/project.pbxproj:400-411](), [ellekit.xcodeproj/project.pbxproj:434-437]()

### API Compatibility

ElleKit provides compatibility with existing tweak development APIs:

```mermaid
classDiagram
    class "API" {
        API compatibility layers
    }
    class "MobileSubstrate.swift" {
        MobileSubstrate API implementation
    }
    class "Libhooker.swift" {
        libhooker API implementation
    }
    class "Hook.swift" {
        Core hooking functionality
    }

    API --> "MobileSubstrate.swift"
    API --> "Libhooker.swift"
    "MobileSubstrate.swift" --> "Hook.swift"
    "Libhooker.swift" --> "Hook.swift"
```

Sources: [ellekit.xcodeproj/project.pbxproj:369-376]()

### Mach-O Utilities

The Mach-O utilities provide functionality for working with Mach-O binaries, symbol resolution, and image inspection:

```mermaid
classDiagram
    class "Mach-O" {
        Mach-O utilities
    }
    class "Dyld.swift" {
        Dynamic linker interface
    }
    class "Image.swift" {
        Mach-O image handling
    }
    class "Symbols.swift" {
        Symbol resolution
    }
    class "Load Commands.swift" {
        Mach-O load command processing
    }

    "Mach-O" --> "Dyld.swift"
    "Mach-O" --> "Image.swift"
    "Mach-O" --> "Symbols.swift"
    "Mach-O" --> "Load Commands.swift"
```

Sources: [ellekit.xcodeproj/project.pbxproj:518-526]()

## Integration Between Components

The following diagram illustrates how the various components of ElleKit integrate with each other to provide a complete function hooking and tweak injection system:

```mermaid
flowchart TD
    subgraph "User Space"
        Tweaks["Tweak Libraries"]
    end
    
    subgraph "ElleKit Framework"
        CoreLib["libellekit.dylib"]
        CoreLib --> Assembler["Assembler System"]
        CoreLib --> API["API Compatibility Layer"]
        CoreLib --> ExHandler["Exception Handler"]
        CoreLib --> MachO["Mach-O Utilities"]
        CoreLib --> PAC["Pointer Authentication"]
    end
    
    subgraph "Injection System"
        LoaderExec["loader executable"]
        LoaderExec --> Launchd["launchd process"]
        Launchd --> Pspawn["pspawn.dylib"]
        Pspawn --> ProcessMonitor["Process Creation Monitor"]
        ProcessMonitor --> Injector["libinjector.dylib"]
    end
    
    subgraph "Safe Mode"
        SafeModeUI["libsafemode-ui.dylib"]
        Handler["Exception Handler"]
    end
    
    Tweaks --> API
    Injector --> Tweaks
    Injector --> CoreLib
    Handler --> SafeModeUI
    ExHandler --> Handler
```

Sources: [ellekit.xcodeproj/project.pbxproj:661-679](), [ellekit.xcodeproj/project.pbxproj:644-659](), [ellekit.xcodeproj/project.pbxproj:713-728]()

## Package Manager Structure

In addition to the Xcode project structure, ElleKit is also organized as a Swift Package Manager package with two main targets:

```mermaid
graph TD
    Package["ElleKit Package"] --> Targets["Targets"]
    Targets --> ElleKit["ellekit"]
    Targets --> ElleKitC["ellekitc"]
    ElleKit --> |"depends on"| ElleKitC
```

Sources: [Package.swift:7-30]()

This structure allows ElleKit to be used either as a standalone library or integrated into other Swift projects via the Swift Package Manager.

---

# Page: Building and Deployment

# Building and Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/build.yml](.github/workflows/build.yml)
- [Makefile](Makefile)
- [README.md](README.md)
- [packaging/control](packaging/control)
- [packaging/postinst](packaging/postinst)
- [packaging/postrm](packaging/postrm)
- [packaging/preinst](packaging/preinst)

</details>



This page explains the build process and deployment procedures for ElleKit across different platforms. It covers building the framework from source, creating distribution packages, and how ElleKit integrates with different jailbreak environments. For information about the project structure, see [Project Structure](#1.1).

## Build Requirements

Before building ElleKit, ensure you have the following prerequisites:

- macOS development environment
- Xcode 14 or later (Xcode 15.1 is used in CI)
- Command line tools installed
- For package building: `ldid`, `findutils`, `sed`, and `coreutils`

Sources: [README.md:35-38](), [.github/workflows/build.yml:42-51]()

## Build Configurations

ElleKit supports three main build configurations:

| Configuration | Description | Build Flag | Target |
|---------------|-------------|------------|--------|
| Debug         | Debug build with symbols | (default) | iOS |
| Release       | Optimized build for iOS | `RELEASE=1` | iOS |
| macOS         | Optimized build for macOS | `RELEASE=1 MAC=1` | macOS |

Sources: [Makefile:10-23](), [.github/workflows/build.yml:27-34]()

## Build Process

### Building from the Command Line

To build ElleKit, use the following commands:

```bash
# Build debug configuration for iOS
make

# Build release configuration for iOS
make RELEASE=1

# Build for macOS
make RELEASE=1 MAC=1
```

The build process includes compiling multiple components:
- `ellekit` - Core hooking library
- `injector` - Tweak injection system
- `launchd` - Process spawn interception
- `loader` - System integration loader
- `safemode-ui` - Safe mode interface

Sources: [Makefile:36-152](), [README.md:35-38]()

### Build Process Flow

```mermaid
flowchart TD
    A["Source Code"] --> |"xcodebuild"| B["Build Components"]
    B --> C1["libellekit.dylib"]
    B --> C2["libinjector.dylib"]
    B --> C3["pspawn.dylib"]
    B --> C4["loader"]
    B --> C5["libsafemode-ui.dylib"]
    
    C1 & C2 & C3 & C4 & C5 --> |"make deb"| D["Package Creation"]
    
    D --> E1["iOS Rootful Package"]
    D --> E2["iOS Rootless Package"]
    D --> E3["macOS Package"]
    
    E1 --> |"dpkg-deb"| F1["ellekit_version_iphoneos-arm.deb"]
    E2 --> |"dpkg-deb"| F2["ellekit_version_iphoneos-arm64.deb"]
    E3 --> |"tar"| F3["ellekit_version_macos.tar.gz"]
```

Sources: [Makefile:36-152](), [.github/workflows/build.yml:22-66]()

## Package Creation

ElleKit produces different package formats based on the target platform:

### iOS Packages

Two variants of iOS packages are created:

1. **Rootful** (`iphoneos-arm`): For traditional jailbreaks with full root access
   - Installation prefix: `/`
   - Architecture: `iphoneos-arm`

2. **Rootless** (`iphoneos-arm64`): For modern jailbreaks using a prefix path
   - Installation prefix: `/var/jb`
   - Architecture: `iphoneos-arm64`

The iOS package structure includes:

```
├── DEBIAN/
│   ├── control       # Package metadata
│   ├── preinst       # Pre-installation script
│   ├── postinst      # Post-installation script
│   └── postrm        # Post-removal script
└── [prefix]/
    ├── usr/lib/
    │   ├── libellekit.dylib             # Core library
    │   ├── libsubstrate.dylib           # Compatibility symlink
    │   ├── libhooker.dylib              # Compatibility symlink
    │   ├── libblackjack.dylib           # Compatibility symlink
    │   ├── TweakLoader.dylib            # Compatibility symlink
    │   ├── TweakInject.dylib            # Compatibility symlink
    │   ├── TweakInject/                 # Tweak directory
    │   └── ellekit/
    │       ├── libinjector.dylib        # Injection library
    │       ├── pspawn.dylib             # Process spawn interception
    │       └── MobileSafety.dylib       # Safe mode library
    ├── usr/libexec/ellekit/
    │   └── loader                       # ElleKit loader
    ├── etc/rc.d/
    │   └── ellekit-loader               # Startup symlink
    ├── Library/Frameworks/CydiaSubstrate.framework/
    │   └── CydiaSubstrate               # Compatibility symlink
    └── Library/MobileSubstrate/
        └── DynamicLibraries             # Symlink to TweakInject
```

Sources: [Makefile:57-111](), [packaging/control:1-14]()

### macOS Package

For macOS, ElleKit creates a `.tar.gz` archive with the following structure:

```
├── Library/
│   ├── TweakInject/
│   │   ├── ellekit.dylib                # Core library
│   │   └── pspawn.dylib                 # Process spawn interception
│   └── Frameworks/
│       ├── libsubstrate.dylib           # Compatibility symlink
│       └── ellekit.dylib                # Compatibility symlink
└── usr/local/
    ├── bin/
    │   └── loader                       # ElleKit loader
    ├── lib/
    │   └── libsubstrate.dylib           # Compatibility symlink
    └── share/doc/ellekit/
        └── LICENSE                      # License file
```

Sources: [Makefile:113-141]()

## CI/CD Pipeline

ElleKit uses GitHub Actions for continuous integration and deployment:

```mermaid
flowchart TD
    A["Code Push/PR"] --> B{"GitHub Actions Trigger"}
    
    B --> |"main branch\nor release"| C["CI Workflow"]
    
    C --> D["Setup Build Environment"]
    D --> E["Select Xcode 15.1"]
    E --> F["Install Required Tools"]
    
    F --> G1["Build Debug"]
    F --> G2["Build Release"]
    F --> G3["Build macOS"]
    
    G1 & G2 & G3 --> H["Upload Artifacts"]
    
    H --> I{"Is GitHub Release?"}
    I --> |"Yes"| J["Upload to GitHub Release"]
    I --> |"No"| K["Retain as Build Artifacts"]
```

The CI workflow:
1. Runs on every push to the main branch and pull requests
2. Uses macOS 13 runner with Xcode 15.1
3. Builds all three configurations (debug, release, macOS)
4. Uploads packages as build artifacts
5. For GitHub releases, attaches packages to the release

Sources: [.github/workflows/build.yml:1-67]()

## Deployment Architecture

```mermaid
flowchart TD
    subgraph "iOS"
        A1["ElleKit Loader"] --> |"startup"| B1["Launch Process"]
        
        B1 --> C1["pspawn.dylib"]
        C1 --> |"hooks"| D1["launchd"]
        
        D1 --> |"spawn"| E1["User Processes"]
        
        C1 --> |"monitors"| E1
        E1 --> |"filter match"| F1["libinjector.dylib"]
        F1 --> |"loads"| G1["libellekit.dylib"]
        F1 --> |"loads"| H1["Tweaks"]
        
        H1 --> |"use"| G1
    end
    
    subgraph "macOS"
        A2["ElleKit Loader"] --> |"startup"| B2["Launch Process"]
        
        B2 --> C2["pspawn.dylib"]
        C2 --> |"hooks"| D2["launchd"]
        
        D2 --> |"spawn"| E2["User Processes"]
        
        C2 --> |"monitors"| E2
        E2 --> |"filter match"| G2["ellekit.dylib"]
        G2 --> |"loads"| H2["Tweaks"]
    end
```

Sources: [Makefile:68-96](), [Makefile:118-134]()

## Jailbreak Integration

ElleKit adapts to different jailbreak environments through its post-installation script. The script detects the jailbreak type and determines whether to run the ElleKit loader or rely on the jailbreak's native tweak loading mechanism.

```mermaid
flowchart TD
    A["ElleKit Package Installation"] --> B["Post-Install Script"]
    
    B --> C{"Detect Jailbreak Type"}
    
    C --> |"checkra1n-based\n(palera1n, odysseyra1n)"| D1["Run ElleKit Loader"]
    C --> |"Dopamine/meowbrek2"| D2["Skip Loader - Use TweakLoader.dylib"]
    C --> |"Taurine/Odyssey"| D3["Skip Loader - Use TweakInject.dylib"]
    C --> |"Unrecognized"| D4["Run ElleKit Loader"]
    
    D1 & D2 & D3 & D4 --> E["Trigger Userspace Reboot"]
```

The jailbreak detection logic checks for specific files:
- `/dev/rmd0` - Indicates checkra1n-based jailbreak
- `/var/jb/.installed_dopamine`, `/var/jb/.installed_fugu15max`, etc. - Indicates Dopamine/meowbrek2
- `/.installed_taurine`, `/.installed_odyssey` - Indicates Taurine/Odyssey

Sources: [packaging/postinst:1-54]()

## Compatibility Considerations

ElleKit maintains compatibility with various jailbreak ecosystems through:

1. **Symbolic links**: Creates compatibility symlinks to emulate other tweak injection frameworks:
   - `libsubstrate.dylib` - CydiaSubstrate compatibility
   - `libhooker.dylib` - libhooker compatibility
   - `TweakLoader.dylib`/`TweakInject.dylib` - For various jailbreak loaders

2. **Directory structure**: Maintains compatibility with traditional directory structures:
   - Legacy: `/Library/MobileSubstrate/DynamicLibraries`
   - Modern: `/usr/lib/TweakInject`

3. **Package metadata**: Declares conflicts, replacements, and provisions for other tweak injectors to prevent conflicts while enabling compatibility:
   ```
   Conflicts: com.ex.substitute, org.coolstar.libhooker, science.xnu.substitute, mobilesubstrate, com.saurik.substrate.safemode
   Replaces: com.ex.libsubstitute, org.coolstar.libhooker, mobilesubstrate
   Provides: mobilesubstrate (= 99), org.coolstar.libhooker (= 1.6.9)
   ```

Sources: [Makefile:80-94](), [Makefile:131-133](), [packaging/control:6-8](), [packaging/preinst:8-34]()

---

# Page: Core Architecture

# Core Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ellekit.xcodeproj/project.pbxproj](ellekit.xcodeproj/project.pbxproj)
- [ellekit.xcodeproj/project.xcworkspace/xcuserdata/charlotte.xcuserdatad/UserInterfaceState.xcuserstate](ellekit.xcodeproj/project.xcworkspace/xcuserdata/charlotte.xcuserdatad/UserInterfaceState.xcuserstate)
- [ellekit/Mach-O/Dyld.swift](ellekit/Mach-O/Dyld.swift)
- [test/main.swift](test/main.swift)

</details>



This document provides an overview of ElleKit's core architecture, explaining the main components that enable function hooking and code interception capabilities. For information about the injection system itself, see [Injection System](#3).

## Overview

ElleKit's core architecture is designed to provide efficient and flexible function hooking on iOS and macOS. The core system handles the low-level mechanisms needed to intercept function calls and redirect them to custom implementations.

The architecture follows a layered approach, with the hook manager at the center, supported by various specialized subsystems that handle different aspects of code manipulation.

```mermaid
graph TD
    subgraph "Core Architecture"
        Hook["Hook Manager"]
        Tramp["Trampoline System"]
        ExHdl["Exception Handler"]
        PAC["Pointer Authentication"]
        Rebind["Instruction Rebinding"]
    end
    
    subgraph "Supporting Systems"
        Symbols["Symbol Resolution"]
        Dyld["Dyld Integration"]
        Memory["Memory Management"]
        Assembler["ARM64 Assembler"]
    end
    
    Hook --> Tramp
    Hook --> ExHdl
    Hook --> PAC
    Hook --> Rebind
    
    Hook --> Symbols
    Hook --> Dyld
    Hook --> Memory
    Hook --> Assembler
    
    subgraph "External APIs"
        MSub["MobileSubstrate API"]
        LHook["libhooker API"]
        Native["Native ElleKit API"]
    end
    
    MSub --> Hook
    LHook --> Hook
    Native --> Hook
```

Sources: [test/main.swift:54-57](), [ellekit/Mach-O/Dyld.swift:113-208]()

## Hooking Strategies

ElleKit employs several hooking strategies depending on the function size, distance, and platform requirements:

```mermaid
flowchart TD
    subgraph "Hook Selection"
        Start["Function Hook Request"] --> Analyze["Analyze Function"]
        Analyze --> Decision{"Determine Hooking Strategy"}
        
        Decision -->|"Small function"| SmallBranch["Direct Branch Patching"]
        Decision -->|"Medium distance"| MediumBranch["ADRP Branch Patching"]
        Decision -->|"Large function"| Trampoline["Trampoline Creation"]
        Decision -->|"Very large offset"| Exception["Exception Handler"]
        
        SmallBranch & MediumBranch & Trampoline & Exception --> Final["Return Original Function Pointer"]
    end
```

Sources: [test/main.swift:73-85]()

### Direct Branch Patching

For small functions or when the original and replacement functions are in close proximity, ElleKit uses direct branch instructions to patch the function entry. This is the most efficient approach as it has minimal overhead.

### ADRP Branch Patching

For medium-distance offsets, ElleKit uses ADRP (Address of Page) instructions to handle larger jumps between the original and replacement functions.

### Trampoline System

When direct branches cannot be used due to distance limitations, ElleKit creates trampolines - small code fragments that handle redirection from the original function to the replacement implementation.

```mermaid
sequenceDiagram
    participant Original as "Original Function"
    participant Trampoline as "Trampoline"
    participant Replacement as "Replacement Function"
    
    Note over Original: Function Call
    Original ->> Trampoline: Jump to Trampoline
    Note over Trampoline: 1. Save registers<br>2. Set up context<br>3. Rebind PC-relative instructions
    Trampoline ->> Replacement: Jump to Replacement
    Note over Replacement: Execute custom code
    Replacement -->> Original: Jump back (for partial hooks)
```

Sources: [test/main.swift:126-143]()

### Exception Handler Approach

For extreme cases where other methods aren't viable, ElleKit can use the exception handling mechanism. It places a breakpoint instruction, and when it triggers, redirects execution to the replacement function.

## Memory and Instruction Management

### Memory Protection Handling

ElleKit manages memory protection to ensure that code can be modified at runtime:

1. Temporarily changes page permissions to allow writing to code segments
2. Makes modifications to function entry points
3. Restores original memory protection settings
4. Ensures proper cache invalidation for modified instructions

### Instruction Rebinding

When creating trampolines or patching code, ElleKit needs to handle PC-relative instructions:

```mermaid
flowchart TD
    subgraph "Instruction Rebinding"
        Start["Original Instructions"] --> Analyze["Analyze Instruction Type"]
        
        Analyze --> Branch{"PC-relative?"}
        Branch -->|"Yes"| Adjust["Adjust offset for new location"]
        Branch -->|"No"| Keep["Keep instruction as is"]
        
        Adjust & Keep --> Assemble["Add to trampoline"]
        Assemble --> Next["Next instruction"]
        Next --> Branch
    end
```

Sources: [test/main.swift:412-460]()

## Pointer Authentication Code (PAC)

On ARM64e devices, ElleKit handles Pointer Authentication Code, a security feature that signs pointers to prevent tampering:

1. Identifies PAC-protected functions
2. Properly authenticates and signs pointers when redirecting execution
3. Maintains security guarantees while enabling function hooking

Sources: [ellekit/Mach-O/Dyld.swift:146-149]()

## Symbol Resolution System

ElleKit includes a robust symbol resolution system for finding function addresses:

1. Public API symbols through standard dynamic linker
2. Private symbols from shared cache and symbol tables
3. Supports both regular and Objective-C method symbols

```mermaid
flowchart LR
    subgraph "Symbol Resolution"
        Input["Symbol Name"] --> Type{"Symbol Type"}
        
        Type -->|"Public C Function"| DyldLookup["Dyld Symbol Lookup"]
        Type -->|"Private Symbol"| CacheLookup["Shared Cache Lookup"]
        Type -->|"Objective-C Method"| ObjcLookup["Class/Method Lookup"]
        
        DyldLookup & CacheLookup & ObjcLookup --> Resolve["Return Function Pointer"]
    end
```

Sources: [ellekit/Mach-O/Dyld.swift:113-208](), [test/main.swift:397-405]()

## Hook Configuration and Management

ElleKit provides several APIs for configuring and managing hooks:

| API | Purpose | Compatibility |
|-----|---------|--------------|
| `hook()` | Core hook function | Native ElleKit API |
| `MSHookFunction()` | Legacy hook function | MobileSubstrate Compatibility |
| `LHHookFunctions()` | Array-based hook function | libhooker Compatibility |
| `precisionHook()` | Direct address hooking | Native ElleKit API |
| `hardwareHook()` | Low-level hardware-assisted hooking | Native ElleKit API |

Sources: [test/main.swift:36](), [test/main.swift:457]()

## Integration with External APIs

ElleKit provides compatibility with existing tweak development APIs:

1. **MobileSubstrate Compatibility** - Implements the MSHookFunction API for compatibility with existing tweaks
2. **libhooker Compatibility** - Supports libhooker's hook function API
3. **Native API** - Provides its own modern API for direct usage

This compatibility layer ensures that ElleKit can be used with existing tweaks while also offering advanced features through its native API.

Sources: [test/main.swift:280-292]()

## Memory Model

ElleKit implements a careful memory management approach to ensure stability:

```mermaid
graph TD
    subgraph "Memory Regions"
        Code["Original Code Region"]
        TPool["Trampoline Pool"]
        Runtime["Runtime Metadata"]
    end
    
    subgraph "Protection"
        W_X["W^X Protection"]
        Cache["Cache Synchronization"]
        Verify["Integrity Verification"]
    end
    
    Code --> W_X
    TPool --> W_X
    TPool --> Cache
    Runtime --> Verify
```

The system ensures all memory operations follow proper W^X (Write XOR Execute) protection patterns, never allowing memory to be both writable and executable at the same time, maintaining security while enabling dynamic code modification.

Sources: [test/main.swift:207-229]()

## Relation to Other Subsystems

ElleKit's core architecture interacts with several other subsystems:

| Subsystem | Interaction |
|-----------|------------|
| Injection System | Consumes the core hooking capabilities to inject code into processes |
| Trampoline System | Provides space for hook redirection code |
| Exception Handling | Offers an alternative hooking method for special cases |
| API Compatibility | Exposes the core functionality through compatible APIs |
| Logging System | Records diagnostic information about hook operations |

For more details on these specific subsystems, refer to their dedicated documentation sections.

---

# Page: Function Hooking System

# Function Hooking System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ellekit.xcodeproj/project.xcworkspace/xcuserdata/charlotte.xcuserdatad/UserInterfaceState.xcuserstate](ellekit.xcodeproj/project.xcworkspace/xcuserdata/charlotte.xcuserdatad/UserInterfaceState.xcuserstate)
- [ellekit/Languages/C/Clobber.swift](ellekit/Languages/C/Clobber.swift)
- [ellekit/Languages/C/Hook.swift](ellekit/Languages/C/Hook.swift)
- [ellekit/Languages/JITLess.swift](ellekit/Languages/JITLess.swift)
- [ellekit/Mach-O/Dyld.swift](ellekit/Mach-O/Dyld.swift)
- [ellekitc/JITLess.c](ellekitc/JITLess.c)
- [test/main.swift](test/main.swift)
- [test/msgSendHook.mm](test/msgSendHook.mm)

</details>



The ElleKit Function Hooking System provides a robust mechanism for intercepting and redirecting function calls at runtime. This core component enables the modification of program behavior without altering the original executable code, serving as the foundation for runtime code injection and tweak functionality.

For information about the Trampoline System specifically, see [Trampoline System](#2.2). For details on Exception Handling used for hooking, see [Exception Handling](#2.3).

## Overview

The function hooking system implements several different hooking strategies that are automatically selected based on the target function's characteristics and context. The system prioritizes performance and reliability while accommodating various constraints like memory protection, function size, and relative address distance.

```mermaid
flowchart TD
    A["Function Hooking Request"]
    B{"Size & Distance Analysis"}
    C["Small Branch Hooking"]
    D["ADRP Branch Hooking"]
    E["Big Branch Hooking"]
    F["Trampoline Hooking"]
    G["Exception Handler Hooking"]
    H["Hook Applied"]
    
    A --> B
    B -->|"Small function<br>Small offset"| C
    B -->|"Medium function<br>Within 4GB"| D
    B -->|"Large function<br>Large offset"| E
    B -->|"Suitable for trampoline"| F
    B -->|"Tiny function<br>Beyond 4GB"| G
    
    C --> H
    D --> H
    E --> H
    F --> H
    G --> H
```

Sources: [ellekit/Languages/C/Hook.swift:28-152](), [ellekit/Languages/C/Clobber.swift:7-97]()

## Hook Function Implementation

The primary entry point for function hooking is the `hook()` function. This function takes a target pointer (the function to be hooked) and a replacement pointer (the function to execute instead), then returns a pointer to the original function that can be called by the replacement.

```mermaid
sequenceDiagram
    participant Client as "Client Code"
    participant Hook as "hook() Function"
    participant Analyzer as "Function Analyzer"
    participant Strategy as "Hooking Strategy"
    participant Memory as "Memory Patcher"
    
    Client->>Hook: hook(target, replacement)
    Hook->>Analyzer: Analyze target function
    Analyzer-->>Hook: Size and characteristics
    Hook->>Analyzer: Find safe register
    Analyzer-->>Hook: Register to use
    Hook->>Strategy: Select hooking strategy
    Strategy-->>Hook: Generated instruction bytes
    Hook->>Memory: Apply patch
    Memory-->>Hook: Success/failure status
    Hook-->>Client: Original function pointer
```

Sources: [ellekit/Languages/C/Hook.swift:28-152]()

### Hooking Strategies

The system selects the most appropriate hooking method based on the target function's size and the distance between the target and replacement functions:

#### 1. ADRP Branch (Medium Functions)

Used for medium-sized functions where the target and replacement are relatively close in memory (within 4GB). This approach uses the ADRP (Address Relative with Page) instruction combined with an additional instruction to load the replacement address.

```
// For functions with size >= 3 and branch offset < 4GB
// Uses ADRP branch technique
```

Sources: [ellekit/Languages/C/Hook.swift:69-82]()

#### 2. Big Branch (Large Offset)

For cases where the branch offset exceeds 128MB, a "big branch" approach is used that loads the full address of the replacement function and branches to it.

```
// For functions with size >= 4 and branch offset > 128MB
// Uses ldr x16, #8 + br x16 + 8-byte address
```

Sources: [ellekit/Languages/C/Hook.swift:83-97]()

#### 3. Trampoline Method

When direct branching isn't suitable, the system uses a trampoline approach. This involves allocating a new memory region, copying and modifying the original function's instructions, and redirecting execution.

```
// Used when direct branching isn't suitable
// Creates a Trampoline object to manage redirection
```

Sources: [ellekit/Languages/C/Hook.swift:98-105]()

#### 4. Exception Handler Method

For very small functions beyond a 4GB offset, an exception handler approach is used. This sets a breakpoint (BRK instruction) at the target, and the exception handler redirects execution to the replacement when triggered.

```
// For tiny functions beyond 4GB hook range
// Uses exception handler with breakpoint (brk #1)
```

Sources: [ellekit/Languages/C/Hook.swift:105-112]()

#### 5. Simple Branch (Small Offset)

For simple cases with small offsets, a direct branch instruction is used for maximum performance.

```
// Fastest and simplest approach
// Uses direct branch instruction (b offset)
```

Sources: [ellekit/Languages/C/Hook.swift:113-122]()

## Safe Register Selection

When patching code, the system needs to use a CPU register that won't conflict with the target function's register usage. The `findSafeRegister()` function analyzes the first few instructions of the target function to identify which registers are being used, ensuring that the hooking process doesn't corrupt register values.

```mermaid
flowchart LR
    A["Target Function"] --> B["Instruction Analysis"]
    B --> C{"Register Usage Detection"}
    C --> D["MOVZ Instruction Check"]
    C --> E["LDR Instruction Check"]
    C --> F["ADRP Instruction Check"]
    C --> G["ORR Instruction Check"]
    C --> H["BIC Instruction Check"]
    
    D & E & F & G & H --> I["Safe Register Selection"]
    I --> J["Return x16/x17/x15"]
```

The system preferentially selects registers x16, x17, or x15 as they are typically used as scratch registers in the ARM64 calling convention.

Sources: [ellekit/Languages/C/Clobber.swift:7-97]()

## Hardware-Based Hooking

When JIT (Just-In-Time) compilation isn't available or suitable, ElleKit provides a hardware-based hooking approach. This method uses hardware debug registers to set breakpoints at the target function addresses, allowing redirection to replacement functions when execution reaches those points.

```mermaid
flowchart TD
    A["Hardware Hook Request"] --> B["Set Debug Register"]
    B --> C["Configure Breakpoint Control Register"]
    C --> D["Apply To All Threads"]
    D --> E["Register Hook in Exception Handler"]
    E --> F["Hook Active"]

    F --> G["Execution Reaches Target"]
    G --> H["Debug Exception Triggered"]
    H --> I["Exception Handler"]
    I --> J["Redirect To Replacement"]
```

This approach is limited by the number of available hardware debug registers (typically 6 on ARM64), but provides a reliable mechanism when other methods cannot be used.

Sources: [ellekit/Languages/JITLess.swift:7-23](), [ellekitc/JITLess.c:153-280]()

## Memory Patching

The actual patching of memory is handled by `rawHook()`, which ensures thread safety during the patching operation by optionally stopping all threads, modifying the memory, and then resuming execution.

```mermaid
sequenceDiagram
    participant A as "hook() Function"
    participant B as "rawHook()"
    participant C as "Thread Manager"
    participant D as "Memory Functions"
    
    A->>B: Pass instructions to write
    alt Thread safety enabled
        B->>C: stopAllThreads()
    end
    B->>D: EKHookMemoryRaw()
    D-->>B: Result code
    alt Thread safety enabled
        B->>C: resumeAllThreads()
    end
    B-->>A: Return status
```

Sources: [ellekit/Languages/C/Hook.swift:165-181]()

## API and Usage

The primary function hooking API consists of:

1. `hook(_:_:_:)` - The main function for hooking
2. `patchFunction(_:_:)` - For directly patching instructions without a replacement function
3. `hardwareHook(_:_:_:)` - For hardware-based hooking

### Basic Usage Example

```swift
// Hook a function
let originalFunctionPtr = hook(targetFunction, replacementFunction)

// Call the original from the replacement
func replacementFunction() {
    // Do something before
    originalFunctionPtr?.makeCallable()()
    // Do something after
}
```

This pattern allows you to extend or modify the behavior of existing functions while still preserving their original functionality.

Sources: [ellekit/Languages/C/Hook.swift:28-152](), [test/main.swift:190-267]()

## Relationship to Other ElleKit Systems

The Function Hooking System is a core component of ElleKit that interacts with several other subsystems:

```mermaid
graph TB
    subgraph "Core Architecture"
        A["Function Hooking System"]
        B["Trampoline System"]
        C["Exception Handling"]
        D["Assembly Implementation"]
    end
    
    subgraph "Utilities"
        E["Mach-O Utilities"]
        F["Memory Protection"]
        G["Thread Management"]
    end
    
    subgraph "API Layers"
        H["MobileSubstrate API"]
        I["libhooker API"]
        J["Native ElleKit API"]
    end
    
    A <--> B
    A <--> C
    A --> D
    A --> E
    A --> F
    A --> G
    H --> A
    I --> A
    J --> A
```

The Function Hooking System provides the foundation for the various API compatibility layers, allowing ElleKit to work with existing tweak frameworks while providing its own optimized native API.

Sources: [ellekit/Languages/C/Hook.swift:28-152](), [ellekit/Languages/JITLess.swift:7-23]()

## Performance Considerations

The Function Hooking System prioritizes performance by selecting the most efficient hooking strategy based on the context:

1. Simple branch instructions are used whenever possible (fastest)
2. ADRP and Big Branch methods provide a balance of range and performance
3. Trampoline method offers flexibility at the cost of some performance overhead
4. Exception handler method has the highest overhead but provides maximum compatibility

The system automatically analyzes each hook request and selects the optimal approach based on memory layout, function size, and other factors.

Sources: [ellekit/Languages/C/Hook.swift:53-123]()

---

# Page: Trampoline System

# Trampoline System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ellekit/Assembler/Rebind.swift](ellekit/Assembler/Rebind.swift)
- [ellekit/Languages/C/Batch.swift](ellekit/Languages/C/Batch.swift)
- [ellekit/Languages/C/Hook.swift](ellekit/Languages/C/Hook.swift)
- [ellekit/Languages/C/Sizing.swift](ellekit/Languages/C/Sizing.swift)
- [ellekit/Languages/C/Trampoline/Trampoline+Location.swift](ellekit/Languages/C/Trampoline/Trampoline+Location.swift)
- [ellekit/Languages/C/Trampoline/Trampoline.swift](ellekit/Languages/C/Trampoline/Trampoline.swift)

</details>



## Purpose and Scope

The Trampoline System is a specialized function hooking mechanism used within ElleKit when direct branch patching methods aren't feasible. It creates auxiliary code segments ("trampolines") at strategic memory locations to facilitate function hooking where distance constraints or other limitations prevent simpler hooking approaches. This document details the internal workings of the trampoline system, including location finding, construction, and instruction rebinding.

For information about other hooking strategies, see [Function Hooking System](#2.1). For exception handling-based hooks (which are used when trampolines aren't possible), see [Exception Handling](#2.3).

Sources: [ellekit/Languages/C/Hook.swift:98-105](), [ellekit/Languages/C/Trampoline/Trampoline.swift:7-14]()

## Hooking Strategy Selection

The Trampoline System is one of several hooking strategies employed by ElleKit, selected based on constraints such as function size and distance between the target and replacement functions.

### Hooking Strategy Decision Flow

```mermaid
flowchart TD
    start["Hooking Request"] --> A{"Function Size and\nOffset Check"}
    
    A -->|"Size ≥ 3 AND\nOffset < 4GB"| B["ADRP Branch\n(Medium Distance)"]
    A -->|"Size ≥ 4 AND\nOffset > 128MB"| C["Big Branch\n(Large Distance)"]
    A -->|"Simple case failed\nTry Trampoline"| D{"Trampoline\nPossible?"}
    
    D -->|"Yes"| E["Use Trampoline\nHooking"]
    D -->|"No"| F["Use Exception\nHandler Method"]
    
    A -->|"Small function,\nShort distance"| G["Direct Branch\n(Fastest Method)"]
    
    E --> H["Find Trampoline\nLocation"]
    H --> I["Build Trampoline\nCode"]
    I --> J["Write Trampoline"]
    J --> K["Install Hook to\nTrampoline"]
```

The trampoline method is attempted when:
1. The function is too small for ADRP or big branch methods
2. The offset between the target and replacement is too large for direct branching
3. The code is in a location where a trampoline can be constructed (typically in the dyld shared cache)

Sources: [ellekit/Languages/C/Hook.swift:55-123]()

## Trampoline Structure

A trampoline consists of a pair of entry points - one that jumps to the original function and another that jumps to the replacement function. This allows both the original and replacement functions to be called as needed.

### Trampoline Memory Layout

```mermaid
flowchart TD
    subgraph "Trampoline"
        TP["Trampoline Memory"]
        OP["Original Function Entry\n(trampoline)"]
        RP["Replacement Function Entry\n(trampoline + 16)"]
    end
    
    subgraph "Original Control Flow"
        OF["Original Function"]
        RF["Replacement Function"]
    end
    
    OF -->|"Hook Installed"| RP
    RP -->|"Jump to replacement"| RF
    OP -->|"Jump to original"| OF
    
    RC["Replacement Code\nCalls Original"] -->|"Uses orig pointer"| OP
```

The trampoline is structured with two 16-byte sections:
1. First section: Code to jump to the original function
2. Second section: Code to jump to the replacement function

The hook is installed by patching the original function to branch to the second section of the trampoline.

Sources: [ellekit/Languages/C/Trampoline/Trampoline.swift:71-102](), [ellekit/Languages/C/Trampoline/Trampoline.swift:110-113]()

## Trampoline Location Finding

For trampolines to work effectively, they must be placed in executable memory that can be safely overwritten without affecting other code. ElleKit uses a specific strategy to find suitable locations.

```mermaid
flowchart TD
    start["Start Location Search"] --> scan["Scan Memory Near Target\n(base + 256 onwards)"]
    
    scan --> check1{"Found PACIBSP\nInstruction?"}
    check1 -->|"No"| continue["Continue Scanning"]
    continue --> check1
    
    check1 -->|"Yes"| check2{"Is function\nsize > 8?"}
    check2 -->|"No"| continue
    check2 -->|"Yes"| found["Found Suitable\nTrampoline Location"]
    
    found --> return["Return Location\nPointer"]
```

The location finder:
1. Scans memory starting from `base + 256`
2. Looks for `pacibsp` instructions (0xD503237F)
3. When found, checks if the following function is large enough (>8 instructions)
4. Returns the location if suitable

The trampoline system primarily targets functions in the dyld shared cache, as these are known to have a stable memory layout.

Sources: [ellekit/Languages/C/Trampoline/Trampoline+Location.swift:8-39](), [ellekit/Languages/C/Trampoline/Trampoline.swift:26-34]()

## Trampoline Construction Process

Once a suitable location is found, the trampoline must be constructed with the proper code to jump to both the original and replacement functions.

```mermaid
sequenceDiagram
    participant Hook as "Hook Function"
    participant Tramp as "Trampoline"
    participant Mem as "Memory System"
    participant Rebind as "Instruction Rebinder"
    
    Hook->>Tramp: initialize(base, target)
    Tramp->>Tramp: findLocation()
    Tramp->>Mem: getOriginal(trampoline)
    Mem-->>Tramp: Return original instructions
    Tramp->>Tramp: buildTrampoline()
    Tramp->>Rebind: For PC-relative instructions
    Rebind-->>Tramp: Return rebinded instructions
    Tramp->>Mem: writeTrampoline()
    Tramp->>Hook: hook(base, trampoline+16)
    Hook-->>Tramp: Return original function
```

The construction process:
1. Finds a suitable location for the trampoline
2. Prepares the original function's instructions (potentially rebinding them)
3. Builds the trampoline code with two sections:
   - Jump to original function
   - Jump to replacement function
4. Writes the trampoline code to memory
5. Hooks the original function to the replacement entry point of the trampoline

Sources: [ellekit/Languages/C/Trampoline/Trampoline.swift:16-55](), [ellekit/Languages/C/Trampoline/Trampoline.swift:73-108]()

## Instruction Rebinding

When relocating instructions (as needed for trampolines), PC-relative instructions must be "rebinded" to work correctly at the new memory location. This is critical for maintaining correct behavior of the relocated code.

### Rebinding Process for Different Instruction Types

```mermaid
flowchart TD
    inst["Original Instruction"] --> type{"Instruction Type"}
    
    type -->|"ADR"| adr["Rebind ADR\nAssemble Reference to Target"]
    type -->|"ADRP"| adrp["Rebind ADRP\nAssemble Reference to Target"]
    type -->|"B.cond"| bcond["Rebind Conditional Branch\nUse Branch Sequence"]
    type -->|"CBZ/CBNZ (64-bit)"| cbz64["Rebind 64-bit Compare Branch\nUse Branch Sequence"]
    type -->|"CBZ/CBNZ (32-bit)"| cbz32["Rebind 32-bit Compare Branch\nUse Branch Sequence"]
    type -->|"B/BL"| branch["Rebind Unconditional Branch\nUse Jump with Link if needed"]
    type -->|"Other"| other["Keep Original Instruction"]
    
    adr --> result["Rebinded Instruction"]
    adrp --> result
    bcond --> result
    cbz64 --> result
    cbz32 --> result
    branch --> result
    other --> result
```

The rebinding process:
1. Analyzes each instruction to determine if it's PC-relative
2. For PC-relative instructions (ADR, ADRP, branches, etc.), calculates the absolute target
3. Generates new code that has the same effect but works at the new location
4. For non-PC-relative instructions, keeps them unchanged

This allows code to be moved from one memory location to another while preserving its behavior.

Sources: [ellekit/Assembler/Rebind.swift:30-148]()

## Trampoline Method Limitations

The trampoline method has several limitations:

1. **Dyld Shared Cache Requirement**: Currently only works for functions in the dyld shared cache
   ```swift
   if info.dli_fname != nil && _dyld_shared_cache_contains_path(info.dli_fname) {
       print("in dyld cache")
   } else {
       return nil
   }
   ```

2. **Function Size Requirements**: Needs both the target function and the "victim" function (where the trampoline is placed) to be of sufficient size

3. **Debug Mode Only**: In release builds, the trampoline method is disabled:
   ```swift
   #if DEBUG
   #else
   return nil;
   #endif
   ```

4. **Thread Safety**: Requires stopping all threads during setup:
   ```swift
   stopAllThreads()
   defer { resumeAllThreads() }
   ```

Sources: [ellekit/Languages/C/Trampoline/Trampoline.swift:18-34](), [ellekit/Languages/C/Trampoline/Trampoline+Location.swift:16-21]()

## Relationship to Other Hooking Methods

The trampoline system is one part of ElleKit's multi-strategy approach to function hooking.

| Hooking Method | When Used | Advantages | Limitations |
|----------------|-----------|------------|-------------|
| Direct Branch | Small functions, short distance | Fastest, simplest | Limited range (±128MB) |
| ADRP Branch | Medium functions, medium distance | Extended range | Requires 3+ instructions |
| Big Branch | Large functions, large distance | Very long range | Requires 4+ instructions |
| Trampoline | Small functions, large distance | Can hook small functions at long distances | Needs dyld shared cache, debug mode only |
| Exception Handler | Very small functions, extreme distances | Works when all else fails | Performance overhead of exception handling |

Sources: [ellekit/Languages/C/Hook.swift:55-122]()

## Usage in Hook Function

The trampoline system is used in the main hooking function when other methods aren't suitable:

```swift
if !internalSkipChecks, let tramp = Trampoline(
   base: target,
   target: replacement
) {
    print("[+] ellekit: using trampoline method")
    
    return tramp.orig
}
```

This code attempts to create a trampoline when direct hooking methods aren't appropriate. If successful, it returns the original function pointer that can be used to call the original implementation.

Sources: [ellekit/Languages/C/Hook.swift:98-104]()

## Internal Implementation Details

The trampoline code generation uses low-level ARM64 assembly with a format that ensures reliable execution:

```
// First section (jump to original)
ldr x16, #8     // Load address into x16
br x16          // Branch to address in x16
[8-byte address] // Original function address

// Second section (jump to replacement)
ldr x16, #8     // Load address into x16  
br x16          // Branch to address in x16
[8-byte address] // Replacement function address
```

This approach is more reliable than direct branches for long distances as it loads absolute addresses rather than using relative offsets.

Sources: [ellekit/Languages/C/Trampoline/Trampoline.swift:91-97]()

---

# Page: Exception Handling

# Exception Handling

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ellekit/ExceptionHandler/Exception.swift](ellekit/ExceptionHandler/Exception.swift)
- [ellekit/Globals.swift](ellekit/Globals.swift)
- [ellekit/Languages/C/Orig.swift](ellekit/Languages/C/Orig.swift)
- [ellekit/Languages/Objective-C.swift](ellekit/Languages/Objective-C.swift)

</details>



## Purpose and Scope

ElleKit's exception handling system provides a crucial mechanism for function hooking when other approaches such as direct code patching or trampolines are not feasible. It leverages macOS/iOS Mach exception ports to intercept breakpoint exceptions at runtime, enabling the redirection of execution flow to replacement functions. This documentation explains the architecture and operation of the exception handling system in ElleKit and how it integrates with the broader function hooking framework.

For information about the main function hooking mechanisms, see [Function Hooking System](#2.1). For details on trampolines, see [Trampoline System](#2.2).

## Exception Handler Architecture

ElleKit implements a Mach-based exception handler that intercepts breakpoint exceptions and redirects execution to replacement functions. The architecture revolves around the `ExceptionHandler` class which manages the creation of Mach ports, exception message handling, and thread state manipulation.

```mermaid
classDiagram
    class ExceptionHandler {
        -port: mach_port_t
        -thread: DispatchQueue?
        +init()
        +startPortLoop()
        -portLoop(handler: ExceptionHandler?)
    }
    
    class "Global State" {
        +hooks: Dictionary
        +exceptionHandler: ExceptionHandler?
    }
    
    "Global State" --> ExceptionHandler : references
    
    note for ExceptionHandler "Manages exception port\nand intercepts breakpoints"
    note for "Global State" "Maps original function pointers\nto replacement functions"
```

The `ExceptionHandler` initializes a Mach port and sets it as the task's exception port for breakpoint exceptions. It then starts an asynchronous port loop on a dedicated dispatch queue to handle incoming exception messages.

Sources: [ellekit/ExceptionHandler/Exception.swift:20-52](), [ellekit/Globals.swift:9-11]()

## Exception Interception Process

When a breakpoint exception occurs, the exception handler processes it through a well-defined sequence of operations to redirect execution to the appropriate replacement function.

```mermaid
sequenceDiagram
    participant App as "Application Thread"
    participant EXC as "Exception Handler"
    participant Hooks as "hooks Dictionary"
    
    App->>App: Executes breakpoint instruction
    App-->>EXC: Mach exception message
    EXC->>EXC: Receive message on exception port
    EXC->>App: Get thread state (arm_thread_state64)
    EXC->>EXC: Extract instruction pointer (PC)
    EXC->>Hooks: Look up replacement for PC
    alt Replacement found
        Hooks-->>EXC: Return replacement function pointer
        EXC->>App: Set new PC value in thread state
        EXC->>App: Resume thread execution
    else No replacement found
        EXC->>App: Exit process (fallback)
    end
```

The interception process follows these steps:
1. A thread executes a breakpoint instruction (typically placed there by ElleKit)
2. The OS generates a Mach exception and sends it to the registered exception port
3. The exception handler receives the message in its port loop
4. It extracts the thread state, including the program counter (PC)
5. It looks up the original PC value in the global hooks dictionary
6. If a replacement is found, it updates the thread state with the new PC value
7. It resumes the thread execution, now pointing to the replacement function

Sources: [ellekit/ExceptionHandler/Exception.swift:61-175](), [ellekit/Globals.swift:9]()

## Integration with Function Hooking System

The exception handling system is one of several strategies employed by ElleKit for function hooking. It's typically used when direct code patching or trampolines aren't feasible, such as when the target and replacement functions are far apart in memory.

```mermaid
flowchart TD
    A["hook() function"] --> B{"Function Size and\nDistance Analysis"}
    
    B -->|"Small function"| C["Direct Branch Patching"]
    B -->|"Medium function"| D["ADRP Branch Patching"]
    B -->|"Large function"| E["Trampoline Creation"]
    B -->|"Very large offset"| F["Exception Handler"]
    
    F --> G["Insert Breakpoint at Target"]
    G --> H["Register in hooks Dictionary"]
    
    subgraph "Exception Handler System"
        I["ExceptionHandler"] --> J["Port Loop"]
        J --> K{"Exception Received?"}
        K -->|"Yes"| L["Look up in hooks"]
        L --> M["Redirect Execution"]
    end
    
    H -.-> L
```

The key integration points include:
1. The global `hooks` dictionary that maps original function pointers to their replacements
2. The `exceptionHandler` global variable that holds the singleton instance of the handler
3. The use of breakpoint instructions to trigger exceptions at the target function's entry point

Sources: [ellekit/Globals.swift:9-11](), [ellekit/Languages/C/Orig.swift:12-103]()

## Implementation Details

### Mach Port and Exception Registration

The `ExceptionHandler` initializes by creating a Mach port with the necessary rights and registers it to receive breakpoint exceptions.

```swift
public init() {
    var targetPort = mach_port_t()
    // Allocate port and set rights
    // ...
    #if arch(arm64) || _ptrauth(_arm64e)
    if task_set_exception_ports(
        mach_task_self_,
        exception_mask_t(EXC_MASK_BREAKPOINT),
        targetPort,
        EXCEPTION_DEFAULT,
        ARM_THREAD_STATE64
    ) != KERN_SUCCESS {
        print("[-] ellekit: can't set exception ports")
    }
    #endif
    // ...
}
```

Sources: [ellekit/ExceptionHandler/Exception.swift:25-48]()

### Exception Message Handling

The port loop receives and processes exception messages, extracting the thread state and PC value:

```swift
static func portLoop(_ `self`: ExceptionHandler?) {
    // Receive exception message
    // ...
    
    #if arch(x86_64)
    #else
    var state = arm_thread_state64()
    var stateCnt = mach_msg_type_number_t(ARM_THREAD_STATE64_COUNT)
    
    // Get thread state
    // ...
    
    #if _ptrauth(_arm64e)
    guard let formerPtr = state.__opaque_pc?.makeReadable() else {
        // ...
    }
    #else
    guard let formerPtr = UnsafeMutableRawPointer(bitPattern: UInt(state.__pc)) else {
        // ...
    }
    #endif
    
    if let newPtr = hooks[formerPtr] {
        // Replace PC with hook target
        // ...
        thread_resume(thread_port)
    } else {
        exit(1) // Fallback handling
    }
    #endif
}
```

Sources: [ellekit/ExceptionHandler/Exception.swift:61-175]()

### Thread State Manipulation

When a hooked function is intercepted, the exception handler replaces the PC value in the thread state:

```swift
if let newPtr = hooks[formerPtr] {
    #if _ptrauth(_arm64e)
    state.__opaque_pc = sign_pc(newPtr)
    #else
    state.__pc = UInt64(UInt(bitPattern: newPtr))
    #endif
    
    // Set updated thread state
    // ...
    thread_resume(thread_port)
}
```

This redirects execution from the original function to the replacement function.

Sources: [ellekit/ExceptionHandler/Exception.swift:151-170]()

## ARM64 and ARM64e Support

The exception handler implements platform-specific code paths to handle both standard ARM64 and ARM64e architectures with Pointer Authentication (PAC).

On ARM64e:
- PC values are stored as authenticated pointers (`__opaque_pc`)
- Pointers need to be stripped and re-signed when manipulating them

On standard ARM64:
- PC values are stored as plain `UInt64` values (`__pc`)
- No authentication is needed

Sources: [ellekit/ExceptionHandler/Exception.swift:139-157]()

## Performance Considerations

The exception-based hooking approach comes with performance implications:

1. **Higher Overhead**: Exception handling is slower than direct branch patching or trampolines because it involves kernel transitions and message passing.

2. **Last Resort Strategy**: The exception handler is typically used only when other hooking methods aren't feasible due to memory layout constraints.

3. **One-time Cost**: While the initial exception has overhead, once execution is redirected to the replacement function, subsequent calls follow normal execution paths.

## Relationship to Other Subsystems

The exception handling system is a key component of ElleKit's core architecture, working alongside:

1. **Function Hooking System** - Decides when to use exception-based hooking vs. other methods
2. **Trampoline System** - Provides an alternative hooking method when functions are close enough in memory
3. **Safe Mode** - May use exceptions to catch crashes and enter safe mode

For detailed information on how these systems interact, see:
- [Function Hooking System](#2.1)
- [Trampoline System](#2.2)
- [Safe Mode](#5.3)

## Conclusion

ElleKit's exception handling system provides a robust mechanism for function hooking when other approaches are not viable. By leveraging Mach exception ports and thread state manipulation, it enables the interception and redirection of execution at runtime, serving as a critical component in the overall function hooking framework.

---

# Page: Injection System

# Injection System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ellekitc/ellekitc.c](ellekitc/ellekitc.c)
- [ellekitc/include/ellekit.h](ellekitc/include/ellekit.h)
- [injector/injector.c](injector/injector.c)
- [launchd/Implementations.swift](launchd/Implementations.swift)
- [launchd/Rebinds.swift](launchd/Rebinds.swift)
- [launchd/entry.swift](launchd/entry.swift)

</details>



The Injection System is the core component of ElleKit responsible for dynamically loading tweak code into target processes. It works by intercepting process creation, filtering target processes based on bundle identifiers or executable names, and injecting the appropriate dylibs. This page describes the architecture and implementation of the injection system.

For information about the function hooking mechanisms used to modify behavior after injection, see [Function Hooking System](#2.1).

## Architecture Overview

The ElleKit injection system consists of multiple components working together to inject code into processes at launch time. The system is designed to be compatible with both rootful and rootless jailbreak environments, as well as supporting both iOS and macOS platforms.

```mermaid
graph TD
    subgraph "Process Creation"
        A["launchd"] --> |"creates"| B["New Process"]
    end
    
    subgraph "Injection System"
        C["pspawn.dylib"] --> |"hooks into"| A
        C --> |"intercepts"| B
        C --> |"determines injection"| D["Check bundle ID/executable"]
        D --> |"if matched"| E["libinjector.dylib"]
        E --> |"loads"| F["Tweak dylibs"]
        F --> |"modify"| B
    end
    
    subgraph "Safe Mode Protection"
        G["Safe Mode Check"] --> |"if enabled"| H["Skip injection"]
        G --> |"if disabled"| D
    end
```

Sources: [launchd/Implementations.swift:50-248](), [injector/injector.c:236-305](), [launchd/entry.swift:47-60]()

## Injection Flow

The injection process follows a specific sequence of events from process creation to tweak loading:

```mermaid
sequenceDiagram
    participant launchd as "launchd"
    participant pspawn as "pspawn.dylib"
    participant process as "Target Process"
    participant injector as "libinjector.dylib"
    participant tweaks as "Tweak dylibs"
    
    launchd->>+pspawn: posix_spawn/posix_spawnp call
    pspawn->>pspawn: Identify process path
    pspawn->>pspawn: Check blacklist
    pspawn->>pspawn: Check safe mode
    
    alt Process should be injected
        pspawn->>process: Add DYLD_INSERT_LIBRARIES environment
        pspawn->>process: Add sandbox extension
        process->>+injector: Load at process start
        injector->>injector: Check filters (bundle/executable)
        injector->>+tweaks: Load matching tweaks
        tweaks->>process: Modify behavior
    else Process blacklisted or safe mode
        pspawn->>process: Launch without injection
    end
    
    pspawn->>-launchd: Return from spawn
```

Sources: [launchd/Implementations.swift:50-248](), [injector/injector.c:307-345]()

## Key Components

### pspawn.dylib

The pspawn.dylib component serves as the entry point for the injection system by hooking into the launchd process and intercepting all process creation calls.

#### Function Hooking

pspawn.dylib hooks two key system functions:
- `posix_spawn`
- `posix_spawnp`

Both hooks redirect to the `spawn_replacement` function which implements the process interception and injection logic.

```mermaid
graph LR
    A["System posix_spawn calls"] --> B["Rebinds"]
    B --> C["spawn_replacement function"]
    C --> D["Process filtering"]
    D --> E["DYLD_INSERT_LIBRARIES injection"]
    E --> F["Original posix_spawn"]
```

Sources: [launchd/Rebinds.swift:11-87](), [launchd/Implementations.swift:50-69]()

#### Process Filtering

The injection system uses several criteria to determine whether a process should receive tweak injection:

1. Blacklist check - certain system processes are excluded from injection:
   - BlastDoor
   - mobile_assertion_agent
   - watchdog
   - webkit
   - jailbreakd
   - loader
   - GSSCred
   - Certain XPC services (especially on iOS 16+)

2. Safe mode check - if safe mode is enabled (`/var/mobile/.eksafemode` exists), regular tweaks are not injected.

Sources: [launchd/Implementations.swift:74-101](), [launchd/Implementations.swift:138-146]()

### libinjector.dylib

The libinjector.dylib component is responsible for the actual loading of tweak dylibs into the target process.

#### Tweak Loading Process

1. On library initialization, libinjector checks if safe mode is enabled
2. It scans the tweak directory for dylib files (location varies by platform and jailbreak type)
3. For each dylib, it checks if it should be loaded based on filter criteria
4. Loads tweak manager dylibs first (marked with `IsTweakManager` in their plists)
5. Then loads remaining dylib files that match the process

```mermaid
graph TD
    A["injector_init constructor"] --> B["Check safe mode"]
    B --> C["Scan tweak directory"]
    C --> D["For each dylib"]
    D --> E["Check filter criteria"]
    E --> F["Should inject?"]
    F --> |"Yes - Is TweakManager?"| G["Store for loading first"]
    F --> |"Yes - Regular tweak"| H["Load tweak dylib"]
    H --> I["Apply hooks to process"]
```

Sources: [injector/injector.c:238-305](), [injector/injector.c:307-345]()

#### Filter Criteria

libinjector uses several filter mechanisms to determine which tweaks should be loaded into a process:

1. **Bundle Filter**: Matches the process's bundle identifier against the tweak's `Filter > Bundles` array
2. **Class Filter**: Checks if any of the classes specified in `Filter > Classes` exist in the process
3. **Executable Filter**: Matches the process's executable name against the tweak's `Filter > Executables` array
4. **CoreFoundationVersion Filter**: Ensures the tweak is compatible with the current iOS/macOS version

Sources: [injector/injector.c:66-234]()

### Injection Mechanism

The actual injection occurs through the `DYLD_INSERT_LIBRARIES` environment variable, which is modified before the target process is launched:

```mermaid
graph TD
    A["spawn_replacement function"] --> B["Prepare environment"]
    B --> C["Check if process should be injected"]
    C --> |"Yes"| D["Add DYLD_INSERT_LIBRARIES=libinjector.dylib"]
    D --> E["Add sandbox extension"]
    E --> F["Launch process with modified environment"]
    F --> G["Dynamic linker loads injector"]
    G --> H["Injector loads tweaks"]
```

Sources: [launchd/Implementations.swift:110-122](), [launchd/Implementations.swift:147-248]()

## Platform-Specific Considerations

### Rootful vs. Rootless

The injection system supports both traditional (rootful) and modern (rootless) jailbreak environments:

| Environment | Tweak Directory | Path Detection |
|-------------|----------------|----------------|
| Rootful | `/usr/lib/TweakInject/` | Checks file existence at `/usr/lib/ellekit/pspawn.dylib` |
| Rootless | `/var/jb/usr/lib/TweakInject/` | Uses resolved symlink path |

Sources: [injector/injector.c:29-36](), [launchd/entry.swift:8-32]()

### iOS vs. macOS

The injection system has specific adaptations for each platform:

| Platform | Differences |
|----------|-------------|
| iOS | Uses both rootful and rootless paths, handles SpringBoard specially |
| macOS | Uses `/Library/TweakInject/` directory, has different bundle detection logic |

Special handling exists for SpringBoard on iOS, which serves as a trigger for tweak refreshing and safe mode toggling.

Sources: [launchd/Implementations.swift:124-127](), [launchd/Implementations.swift:169-243]()

## Safety Features

The injection system includes several safety measures:

1. **Safe Mode**: When enabled, regular tweaks are not loaded, only the safety module
2. **SpringBoard Crash Protection**: If SpringBoard fails to launch, safe mode is automatically enabled
3. **Process Blacklisting**: Critical system processes are excluded from injection
4. **Sandbox Extension**: Creates extensions to allow access to the tweak directory

Sources: [launchd/Implementations.swift:108-109](), [launchd/Implementations.swift:323-326](), [injector/injector.c:307-316]()

## Sandbox Extensions

To allow processes to access files outside their sandbox, the injection system creates and adds sandbox extensions:

```mermaid
graph LR
    A["spawn_replacement"] --> B["Create sandbox extension"]
    B --> C["Add extension to environment"]
    C --> D["Process consumes extension"]
    D --> E["Process can access restricted paths"]
```

On iOS, a read-only extension is created for `/var/jb`, while on macOS, a read-write extension is created for `/Library/TweakInject`.

Sources: [launchd/Implementations.swift:249-266](), [injector/injector.c:339-342]()

## Summary

The Injection System forms the foundation of ElleKit's tweak functionality by providing the mechanism to inject code into target processes. It uses low-level system function hooking to intercept process creation, applies sophisticated filtering to determine which processes should receive which tweaks, and includes safety measures to prevent system instability. The system is designed to be compatible with different jailbreak environments and platforms, making it a versatile solution for dynamic code injection.

---

# Page: launchd Integration

# launchd Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ellekit.xcodeproj/xcuserdata/charlotte.xcuserdatad/xcschemes/xcschememanagement.plist](ellekit.xcodeproj/xcuserdata/charlotte.xcuserdatad/xcschemes/xcschememanagement.plist)
- [launchd/Implementations.swift](launchd/Implementations.swift)
- [launchd/Rebinds.swift](launchd/Rebinds.swift)
- [launchd/entry.swift](launchd/entry.swift)
- [loader/main.swift](loader/main.swift)

</details>



This document explains how ElleKit integrates with launchd to enable process creation interception and tweak injection. The launchd integration is a core component of the injection system, allowing ElleKit to inject tweaks into target processes during their launch. For information about how tweaks are loaded and injected into processes, see [Tweak Injection](#3.3).

## Overview

Launchd is the first process that runs on macOS and iOS systems (PID 1) and is responsible for spawning all other processes. By integrating with launchd, ElleKit can monitor and modify the process creation chain, allowing it to inject code into newly created processes before they execute.

**Process Interception Flow**

```mermaid
flowchart TD
    A["launchd (PID 1)"] -->|"posix_spawn/posix_spawnp"| B["spawn_replacement()"]
    B -->|"Original function"| C["New Process Creation"]
    B -->|"Modify env vars"| D["DYLD_INSERT_LIBRARIES"]
    D -->|"Add pspawn.dylib"| E["For launchd/xpcproxy"]
    D -->|"Add libinjector.dylib"| F["For target processes"]
    C -->|"Process starts"| G["Dylibs loaded"]
    G -->|"If injector loaded"| H["Tweak loading process"]
```

Sources: [launchd/Implementations.swift:49-329](), [launchd/entry.swift:1-60]()

## Implementation Components

The launchd integration consists of three main components:

1. **Loader**: Injects pspawn.dylib into launchd
2. **Function Hooking**: Hooks process spawning functions
3. **Spawn Replacement**: Injects dylibs into newly created processes

```mermaid
graph TD
    subgraph "Injection Process"
        A["loader"] -->|"Inject into PID 1"| B["pspawn.dylib"]
        B -->|"Function Hooking"| C["posix_spawn/posix_spawnp hooks"]
        C -->|"Intercept spawns"| D["spawn_replacement()"]
        D -->|"Modify environment"| E["DYLD_INSERT_LIBRARIES"]
        E -->|"Inject into new process"| F["libinjector.dylib"]
    end
    
    subgraph "Key Files"
        G["loader/main.swift"]
        H["launchd/entry.swift"]
        I["launchd/Rebinds.swift"]
        J["launchd/Implementations.swift"]
    end
    
    G -.->|"Implements"| A
    H -.->|"Implements"| B
    I -.->|"Implements"| C
    J -.->|"Implements"| D
```

Sources: [loader/main.swift:1-210](), [launchd/entry.swift:1-60](), [launchd/Rebinds.swift:1-88]()

## Loader Mechanism

The loader is responsible for injecting pspawn.dylib into launchd. It works by:

1. Getting the task port for launchd (PID 1)
2. Creating a new thread in launchd's address space
3. This thread executes code that calls `dlopen()` to load pspawn.dylib

This is implemented in `loader/main.swift` and is designed to work with both rootful and rootless jailbreaks.

Sources: [loader/main.swift:11-207]()

## Function Hooking

Once pspawn.dylib is loaded into launchd, it hooks the process spawning functions:

| Function | Purpose |
|----------|---------|
| `posix_spawn` | Creates a new process |
| `posix_spawnp` | Creates a new process with PATH lookup |
| `sandbox_check_by_audit_token` | Used to bypass certain sandbox restrictions |

The hooking is done using either direct function hooking or fishhook depending on the environment:

```mermaid
flowchart TD
    A["Rebinds.performHooks()"] -->|"OS check"| B{"macOS or iOS?"}
    B -->|"macOS"| C["Direct hook()"]
    B -->|"iOS"| D["rebind() (fishhook)"]
    C -->|"Call"| E["pspawn.hook()"]
    D -->|"Call"| F["rebind_symbols_image()"]
    E --> G["Original functions stored"]
    F --> G
    G -->|"When called"| H["spawn_replacement()"]
```

Sources: [launchd/Rebinds.swift:37-87](), [launchd/entry.swift:46-60]()

## Process Filtering and Tweak Injection

When a new process is being spawned, the hooked `posix_spawn` functions call `spawn_replacement` which:

1. Identifies the process being spawned
2. Decides whether to inject tweaks based on blacklists and other criteria
3. Modifies the environment variables to include necessary dylibs

### Process Blacklisting

ElleKit maintains several blacklists to prevent injection into critical processes:

```
binaryBlacklist = [
    "BlastDoor",
    "mobile_assertion_agent",
    "watchdog",
    "webkit",
    "jailbreakd",
    "loader",
    "GSSCred"
]
```

Additionally, on iOS 16 and newer, certain XPC services are also blacklisted:

```
iOS16XPCBlacklist = [
    "com.apple.logd",
    "com.apple.notifyd",
    "com.apple.mobile.usermanagerd"
]
```

Sources: [launchd/Implementations.swift:44-101]()

### Injection Decision Flow

The process for deciding which dylibs to inject follows this logic:

```mermaid
flowchart TD
    A["spawn_replacement()"] -->|"Process path"| B{"Is it launchd?"}
    B -->|"Yes"| C["Inject pspawn.dylib"]
    B -->|"No"| D{"Is it xpcproxy?"}
    D -->|"Yes"| E{"Blacklisted?"}
    E -->|"No"| F["Inject pspawn.dylib"]
    E -->|"Yes"| G["No injection"]
    D -->|"No"| H{"Safe Mode?"}
    H -->|"Yes"| I{"Is it SpringBoard?"}
    I -->|"Yes"| J["Inject MobileSafety.dylib"]
    I -->|"No"| K["No injection"]
    H -->|"No"| L{"Blacklisted?"}
    L -->|"Yes"| M["No injection"]
    L -->|"No"| N["Inject libinjector.dylib"]
```

Sources: [launchd/Implementations.swift:71-247]()

## Environment Modification

The `spawn_replacement` function modifies the environment variables of the new process to inject the appropriate dylibs using the `DYLD_INSERT_LIBRARIES` environment variable.

### Key Function: Adding DYLD_INSERT_LIBRARIES

```swift
func addDYLDEnv(_ envKey: String) {
    guard !envKey.isEmpty else {
        return
    }
    
    if let firstEnvIndex, envKey != envp[firstEnvIndex] {
        let previousEnvKey = envp[firstEnvIndex].dropFirst("DYLD_INSERT_LIBRARIES=".count)
        envp[firstEnvIndex] = "DYLD_INSERT_LIBRARIES="+envKey + ":" + previousEnvKey
    } else {
        envp.append("DYLD_INSERT_LIBRARIES="+envKey)
    }
}
```

This function either adds a new `DYLD_INSERT_LIBRARIES` entry or appends to an existing one, allowing ElleKit to inject multiple dylibs into a process.

Sources: [launchd/Implementations.swift:110-122]()

## Special Cases

### SpringBoard

SpringBoard receives special handling because it's a critical process for iOS:

1. When SpringBoard is spawned, the tweak cache is refreshed
2. In safe mode, only the MobileSafety.dylib is injected into SpringBoard
3. If SpringBoard fails to launch, safe mode is activated

Sources: [launchd/Implementations.swift:104-126](), [launchd/Implementations.swift:323-326]()

### Sandbox Extensions

To ensure injected dylibs can access necessary files, ElleKit adds sandbox extensions:

```swift
#if os(macOS)
let file_extension = sandbox_extension_issue_file(
    APP_SANDBOX_READ_WRITE,
    ("/Library/TweakInject" as NSString).resolvingSymlinksInPath,
    0
)
#else
let file_extension = sandbox_extension_issue_file(
    APP_SANDBOX_READ,
    ("/var/jb" as NSString).resolvingSymlinksInPath,
    0
)
#endif
```

These extensions are added to the environment variables of the new process.

Sources: [launchd/Implementations.swift:249-266]()

## Path Determination

The launchd integration component determines the correct paths based on the environment (rootful or rootless):

```mermaid
flowchart TD
    A["loadPath()"] -->|"Check environment"| B{"Rootful or Rootless?"}
    B -->|"Rootful"| C["selfPath = /usr/lib/ellekit/pspawn.dylib"]
    B -->|"Rootless"| D["selfPath = /var/jb/usr/lib/ellekit/pspawn.dylib"]
    C --> E["Set related paths"]
    D --> E
    E -->|"Calculate"| F["sbHookPath = .../MobileSafety.dylib"]
    E -->|"Calculate"| G["injectorPath = .../libinjector.dylib"]
```

Sources: [launchd/entry.swift:8-32]()

## Integration with the Larger System

The launchd integration is a critical component in ElleKit's injection system:

1. The loader injects pspawn.dylib into launchd
2. pspawn.dylib hooks process spawning functions
3. When applicable processes are spawned, libinjector.dylib is injected
4. libinjector.dylib then loads and injects tweaks based on filtering rules

This chain enables the entire tweak ecosystem to function, making the launchd integration the foundation of ElleKit's tweak injection capability.

Sources: [launchd/Implementations.swift:1-329](), [loader/main.swift:1-210]()

---

# Page: Loader Mechanism

# Loader Mechanism

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ellekit.xcodeproj/xcuserdata/charlotte.xcuserdatad/xcschemes/xcschememanagement.plist](ellekit.xcodeproj/xcuserdata/charlotte.xcuserdatad/xcschemes/xcschememanagement.plist)
- [loader/launchd.swift](loader/launchd.swift)
- [loader/main.swift](loader/main.swift)
- [loader/pac.c](loader/pac.c)
- [loader/pac.h](loader/pac.h)

</details>



## Purpose and Scope

The Loader Mechanism is the entry point of ElleKit's tweak injection system, responsible for injecting `pspawn.dylib` into launchd (PID 1). Once injected, `pspawn.dylib` enables ElleKit to intercept process creation and inject tweaks into target processes. For information on how the injected `pspawn.dylib` interacts with launchd, see [launchd Integration](#3.1), and for details on how tweaks are injected into processes, refer to [Tweak Injection](#3.3).

Sources: [loader/main.swift:1-210]()

## System Architecture

The following diagram illustrates the architecture of the Loader Mechanism and its role in the ElleKit injection system:

```mermaid
graph TD
    subgraph "ElleKit Loader Component"
        main["main.swift"]
        pac["pac.c/h"]
        launchdUtils["launchd.swift"]
    end
    
    subgraph "Target Process"
        launchdProc["launchd (PID 1)"]
    end
    
    subgraph "Injected Components"
        pspawn["pspawn.dylib"]
    end
    
    main -->|"1. Gets task_port for PID 1"| launchdProc
    main -->|"2. Allocates memory"| launchdProc
    main -->|"3. Writes pspawn.dylib path"| launchdProc
    main -->|"4. Creates thread"| launchdProc
    launchdProc -->|"5. Loads via dlopen()"| pspawn
    pspawn -->|"6. Hooks posix_spawn()"| launchdProc
    
    main -.->|"Uses"| pac
    main -.->|"Uses"| launchdUtils
```

Sources: [loader/main.swift:17-29](), [loader/main.swift:56-64]()

## Technical Implementation

### Prerequisites Check

Before injection, the loader performs several checks:

```swift
// Check if in macOS safe mode
guard safe_boot() == 0 else {
    print("[-] not injecting, this is macOS safe mode")
    exit(1)
}

// Check for root permissions
guard getuid() == 0 else {
    print("[-] can't get launchd's task port without root permissions")
    exit(1)
}

// Check if pspawn.dylib exists
guard access(retain.str_c, F_OK) == 0 else {
    print("[-] the path \(retain.getPath()) doesn't exit, so we can't load it")
    fatalError()
}
```

Sources: [loader/main.swift:7-15](), [loader/main.swift:49-52](), [loader/pac.c:40-52]()

### Task Port Acquisition

The loader obtains the task port for launchd, which provides the capability to manipulate its memory and create threads:

```swift
var task: mach_port_t = 0
let pid_krt = task_for_pid(mach_task_self_, 1, &task)

guard pid_krt == KERN_SUCCESS else {
    print("[-] loader: no task for pid access ?")
    exit(1)
}
```

Sources: [loader/main.swift:17-24]()

### Memory Operations

The loader performs several memory operations in launchd's address space:

1. **Allocate memory for the dylib path**:
   ```swift
   var tweak_str_addr: mach_vm_address_t = 0
   assert(mach_vm_allocate(task, &tweak_str_addr, UInt64(vm_page_size), VM_FLAGS_ANYWHERE) == KERN_SUCCESS)
   assert(mach_vm_protect(task, tweak_str_addr, UInt64(vm_page_size), 0, VM_PROT_READ | VM_PROT_WRITE | VM_PROT_COPY) == KERN_SUCCESS)
   ```

2. **Write dylib path to allocated memory**:
   ```swift
   assert(mach_vm_write(task, tweak_str_addr, UInt(bitPattern: retain.str_c), mach_msg_type_number_t(vm_page_size)) == KERN_SUCCESS)
   ```

Sources: [loader/main.swift:28-30](), [loader/main.swift:56]()

### Platform-Specific Path Determination

ElleKit supports different installation paths based on the platform and jailbreak type:

```swift
static func getPath() -> String {
    #if os(macOS)
    return "/Library/TweakInject/pspawn.dylib"
    #else
    if access("/usr/lib/ellekit/pspawn.dylib", F_OK) == 0 {
        return "/usr/lib/ellekit/pspawn.dylib"  // Rootful path
    } else {
        return (("/var/jb/usr/lib/ellekit/pspawn.dylib" as NSString).resolvingSymlinksInPath)  // Rootless path
    }
    #endif
}
```

Sources: [loader/main.swift:32-47]()

### Assembly Routine Generation

The loader creates two assembly routines:

1. **`thread_target_routine`**: Executes `dlopen(pspawn_path, RTLD_NOW)` to load the dylib
2. **`thread_start_routine`**: Creates a pthread from the Mach thread to run the target routine

The routines are constructed using an `InstructionBuilder` to generate ARM64 assembly:

```swift
@InstructionBuilder
var thread_target_routine: [UInt8] {
    // Code that loads the pspawn.dylib using dlopen
    movk(.x0, tweak_str_addr % 65536)
    movk(.x0, (tweak_str_addr / 65536) % 65536, lsl: 16)
    // ...
    movz(.x1, Int(RTLD_NOW))
    // ...
    blr(.x14)  // Call dlopen
}
```

Sources: [loader/main.swift:66-88](), [loader/main.swift:97-115]()

### Thread Creation and State Setup

The thread creation approach differs between ARM64 and ARM64e architectures:

```mermaid
flowchart TD
    A["Setup thread state:
    - Set registers
    - Set PC to thread_start_routine
    - Set SP to allocated stack"]
    
    B{"Architecture?"}
    
    C["ARM64e:
    1. thread_create()
    2. thread_convert_thread_state()
    3. thread_set_state()"]
    
    D["ARM64:
    thread_create_running()"]
    
    E["Resume thread"]
    
    A --> B
    B -->|"ARM64e"| C
    B -->|"ARM64"| D
    C --> E
    D --> E
```

Sources: [loader/main.swift:119-196]()

#### Thread State Setup

```swift
var state = __darwin_arm_thread_state64()
bzero(&state, MemoryLayout.size(ofValue: state))

state.__x.2 = UInt64(UInt(bitPattern: pthread_target))
set_pc(pthread_starter, &state)
set_sp(sp_ptr, &state)
```

Sources: [loader/main.swift:119-128]()

#### ARM64e Implementation

```swift
#if _ptrauth(_arm64e)
guard thread_create(task, &thread) == KERN_SUCCESS else {
    // Error handling
}

// Convert thread state with PAC handling
let convert = withUnsafeMutablePointer(to: &state, {
    $0.withMemoryRebound(to: UInt32.self, capacity: MemoryLayout<__darwin_arm_thread_state64>.size, { statePtr in
        thread_convert_thread_state(
            thread,
            THREAD_CONVERT_THREAD_STATE_FROM_SELF,
            ARM_THREAD_STATE64,
            statePtr,
            mach_msg_type_number_t(MemoryLayout<__darwin_arm_thread_state64>.size / MemoryLayout<UInt32>.size),
            statePtr,
            &count
        )
    })
})

// Set thread state
let create = withUnsafeMutablePointer(to: &state, {
    $0.withMemoryRebound(to: UInt32.self, capacity: MemoryLayout<__darwin_arm_thread_state64>.size, { statePtr in
        thread_set_state(thread, ARM_THREAD_STATE64, statePtr, count)
    })
})
#endif
```

Sources: [loader/main.swift:133-178]()

#### ARM64 Implementation

```swift
#if !_ptrauth(_arm64e)
print("[*] using thread_create_running method")
guard withUnsafeMutablePointer(to: &state, {
    $0.withMemoryRebound(to: UInt32.self, capacity: MemoryLayout<__darwin_arm_thread_state64>.size, { statePtr in
        thread_create_running(task, ARM_THREAD_STATE64, statePtr, count, &thread)
    })
}) == KERN_SUCCESS else {
    print("[-] loader: failed to spawn thread")
    exit(1)
}
#endif
```

Sources: [loader/main.swift:179-196]()

### Thread Execution and Cleanup

After creating the thread, the loader executes it and performs cleanup:

```swift
DispatchQueue.global().async {
    thread_resume(thread)
    print("[+] loader: resumed thread state. waiting for launchd...")
    sleep(3)
    print("[+] loader: closed thread")
    thread_suspend(thread)
    thread_terminate(thread)
    print("[i] run `launchctl reboot userspace` to load your tweaks")
    exit(0)
}
```

Sources: [loader/main.swift:199-208]()

## Memory Management Utilities

The Loader Mechanism includes utilities for memory allocation and manipulation:

### Function Memory Allocation

```swift
func allocateFunction(_ patchBytes: [UInt8]) -> UnsafeMutableRawPointer {
    var page_address: mach_vm_address_t = 0
    assert(mach_vm_allocate(task, &page_address, UInt64(vm_page_size), VM_FLAGS_ANYWHERE) == KERN_SUCCESS)
    assert(mach_vm_protect(task, page_address, UInt64(vm_page_size), 0, VM_PROT_READ | VM_PROT_WRITE | VM_PROT_COPY) == KERN_SUCCESS)

    let write = patchBytes.withUnsafeBufferPointer { buf in
        mach_vm_write(task, page_address, .init(bitPattern: buf.baseAddress!), .init(buf.count * MemoryLayout<UInt8>.size))
    }

    assert(write == KERN_SUCCESS)

    assert(mach_vm_protect(task, page_address, UInt64(vm_page_size), 0, VM_PROT_READ | VM_PROT_EXECUTE) == KERN_SUCCESS)
    return UnsafeMutableRawPointer(bitPattern: UInt(page_address))!
}
```

### Stack Allocation

```swift
func allocateStack() -> UnsafeMutableRawPointer {
    var page_address: mach_vm_address_t = 0
    assert(mach_vm_allocate(task, &page_address, 65536, VM_FLAGS_ANYWHERE) == KERN_SUCCESS)
    assert(mach_vm_protect(task, page_address, 65536, 0, VM_PROT_READ | VM_PROT_WRITE) == KERN_SUCCESS)
    return UnsafeMutableRawPointer(bitPattern: UInt(page_address) + (65536 / 2))!
}
```

Sources: [loader/launchd.swift:7-27]()

## Pointer Authentication Handling

On ARM64e devices, the Loader Mechanism must handle Pointer Authentication Codes (PAC):

```c
void* sign_pointer(void* ptr) {
#if __arm64e__
    return ptrauth_sign_unauthenticated(ptrauth_strip(ptr, ptrauth_key_function_pointer), ptrauth_key_function_pointer, 0);
#else
    return ptr;
#endif
}

void* strip_pointer(void* ptr) {
#if __arm64e__
    return ptrauth_strip(ptr, ptrauth_key_function_pointer);
#else
    return ptr;
#endif
}
```

Sources: [loader/pac.c:9-34]()

## Detailed Execution Flow

The following sequence diagram illustrates the detailed execution flow of the Loader Mechanism:

```mermaid
sequenceDiagram
    participant Main as "loader/main.swift"
    participant PAC as "pac.c functions"
    participant LaunchdUtils as "launchd.swift"
    participant Launchd as "launchd (PID 1)"
    participant Thread as "Injected Thread"
    
    Main->>Main: Check safe_boot()
    Main->>Main: Check getuid() == 0
    Main->>PAC: task_for_pid(mach_task_self_, 1, &task)
    PAC-->>Main: Return task port
    
    Main->>Main: Determine pspawn.dylib path
    Main->>Launchd: mach_vm_allocate(tweak_str_addr)
    Launchd-->>Main: Return memory address
    Main->>Launchd: mach_vm_write(pspawn.dylib path)
    
    Main->>PAC: strip_pointer(dlsym functions)
    
    Main->>LaunchdUtils: Build thread_target_routine (dlopen code)
    LaunchdUtils-->>Main: Return ARM64 assembly bytes
    
    Main->>LaunchdUtils: Build thread_start_routine (pthread code)
    LaunchdUtils-->>Main: Return ARM64 assembly bytes
    
    Main->>LaunchdUtils: allocateFunction(thread_target_routine)
    LaunchdUtils-->>Main: Return executable memory pointer
    
    Main->>LaunchdUtils: allocateFunction(thread_start_routine)
    LaunchdUtils-->>Main: Return executable memory pointer
    
    Main->>LaunchdUtils: allocateStack()
    LaunchdUtils-->>Main: Return stack pointer
    
    Main->>Main: Setup thread state registers
    Main->>PAC: set_pc(pthread_starter, &state)
    Main->>PAC: set_sp(sp_ptr, &state)
    
    alt ARM64e
        Main->>Launchd: thread_create()
        Main->>Launchd: thread_convert_thread_state()
        Main->>Launchd: thread_set_state()
    else ARM64
        Main->>Launchd: thread_create_running()
    end
    
    Main->>Thread: thread_resume()
    
    Thread->>Thread: Execute thread_start_routine
    Thread->>Thread: Create pthread from mach thread
    Thread->>Thread: Execute thread_target_routine
    Thread->>Launchd: dlopen("/usr/lib/ellekit/pspawn.dylib", RTLD_NOW)
    
    Main->>Main: Sleep for 3 seconds
    Main->>Thread: thread_suspend()
    Main->>Thread: thread_terminate()
    
    Main->>Main: Print instruction to run userspace reboot
```

Sources: [loader/main.swift:1-210](), [loader/pac.c:1-34](), [loader/launchd.swift:1-47]()

## Completion and Next Steps

After successful injection, the loader instructs the user to run `launchctl reboot userspace` to activate the tweak injection system. When this command is executed, launchd restarts all user processes, and the injected `pspawn.dylib` intercepts process creation to inject tweaks into target applications.

Once these steps are completed, the ElleKit injection system is ready to intercept process creation and inject tweaks based on configuration. For details on subsequent stages of the injection pipeline, see:

- [launchd Integration](#3.1) for how `pspawn.dylib` hooks into launchd
- [Tweak Injection](#3.3) for how tweaks are loaded into target processes
- [Tweak Filtering](#3.4) for how ElleKit determines which tweaks to inject

Sources: [loader/main.swift:206-207]()

---

# Page: Tweak Injection

# Tweak Injection

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ellekitc/ellekitc.c](ellekitc/ellekitc.c)
- [ellekitc/include/ellekit.h](ellekitc/include/ellekit.h)
- [injector/injector.c](injector/injector.c)
- [launchd/Tweak.swift](launchd/Tweak.swift)
- [launchd/envp.swift](launchd/envp.swift)
- [launchd/launchd-Bridging-Header.h](launchd/launchd-Bridging-Header.h)

</details>



## Purpose and Overview

This page documents ElleKit's tweak injection system, which is responsible for loading and injecting tweak dylibs into target processes. The tweak injection system is one of the core components of ElleKit, working alongside the hooking mechanisms (see [Function Hooking System](#2.1) for details on the hooking implementation) to enable runtime code modification.

The tweak injection process handles discovering, filtering, and loading tweaks into appropriate processes based on predefined criteria, ensuring that tweaks only affect their intended targets.

Sources: [injector/injector.c:307-344]()

## Tweak Injection Architecture

### Tweak Injection Flow Diagram

```mermaid
flowchart TD
    A[New Process Created] --> B["launchd (with pspawn.dylib)"]
    B --> C{"Process matches\ninjection criteria?"}
    C -->|"Yes"| D["libinjector.dylib"]
    C -->|"No"| E["No tweaks injected"]
    
    D --> F["injection_init() constructor called"]
    F --> G{"Safe Mode\nEnabled?"}
    G -->|"Yes"| H["Skip injection"]
    G -->|"No"| I["tweaks_iterate()"]
    
    I --> J["Scan TweakInject directory"]
    J --> K["For each .dylib file"]
    K --> L{"tweak_needinject()"}
    L -->|"Yes"| M{"Is TweakManager?"}
    L -->|"No"| N["Skip this tweak"]
    
    M -->|"Yes"| O["Store in tweakManagers array"]
    M -->|"No"| P["Load TweakManagers first"]
    P --> Q["Load OldABI.dylib if needed"]
    Q --> R["dlopen() tweak dylib"]
```

Sources: [injector/injector.c:307-344](), [injector/injector.c:238-305]()

### Component Relationship

```mermaid
graph TD
    subgraph "Injection Process"
        A["libinjector.dylib"] -->|"constructor"| B["injection_init()"]
        B --> C["tweaks_iterate()"]
        C -->|"scans"| D["TweakInject Directory"]
        C -->|"calls"| E["tweak_needinject()"]
        E -->|"evaluates"| F["Tweak Filters"]
        C -->|"uses"| G["dlopen()"]
    end
    
    subgraph "Filter Criteria"
        F --> H["Bundle IDs"]
        F --> I["Executable Names"]
        F --> J["CoreFoundation Version"]
        F --> K["Objective-C Classes"]
    end
    
    subgraph "Path Locations"
        D -->|"rootful"| L["/usr/lib/TweakInject/"]
        D -->|"rootless"| M["/var/jb/usr/lib/TweakInject/"]
        D -->|"macOS"| N["/Library/TweakInject/"]
    end
```

Sources: [injector/injector.c:17-61](), [injector/injector.c:28-37](), [launchd/Tweak.swift:39-49]()

## Tweak Discovery and Loading

The tweak injection system follows these steps to discover and load tweaks:

1. When a new process is created, libinjector's constructor (`injection_init()`) is automatically called
2. The system checks if safe mode is enabled, skipping injection if it is
3. The appropriate TweakInject directory is scanned for .dylib files
4. Each tweak is evaluated against filtering criteria to determine if it should be injected
5. Tweaks marked as "TweakManagers" are loaded first, followed by regular tweaks

### Tweak Storage Locations

ElleKit supports multiple tweak storage locations depending on the environment:

| Environment | Tweak Directory Path |
|-------------|---------------------|
| iOS Rootful | `/usr/lib/TweakInject/` |
| iOS Rootless | `/var/jb/usr/lib/TweakInject/` |
| macOS | `/Library/TweakInject/` |

Sources: [injector/injector.c:28-37](), [launchd/Tweak.swift:39-49]()

## Tweak Filtering System

ElleKit's filtering system determines whether a tweak should be injected into a process based on various criteria specified in each tweak's accompanying .plist file.

### Filter Criteria

```mermaid
flowchart TD
    A["tweak_needinject()"] --> B["Read .plist file"]
    B --> C["Check IsTweakManager flag"]
    
    C --> D["Apply filters"]
    
    D --> E["CoreFoundationVersion"]
    E -->|"Version compatible?"| F["Continue"]
    E -->|"Version incompatible"| G["Reject tweak"]
    
    F --> H["Check Bundles filter"]
    H -->|"Bundle ID matches"| Z["Accept tweak"]
    H -->|"No match"| I["Check Classes filter"]
    
    I -->|"Class found"| Z
    I -->|"No match"| J["Check Executables filter"]
    
    J -->|"Executable matches"| Z
    J -->|"No match"| G
```

Sources: [injector/injector.c:66-234](), [launchd/Tweak.swift:7-37]()

### Filter Implementation

The filtering is implemented in the `tweak_needinject()` function, which:

1. Loads and parses the tweak's .plist file
2. Checks CoreFoundation version compatibility
3. Checks bundle ID filters against loaded bundles
4. Checks class filters against loaded Objective-C classes
5. Checks executable name filters against the current process name

A tweak is injected only if it passes at least one of the applicable filter criteria.

Sources: [injector/injector.c:66-234]()

## Tweak Loading Process

### TweakManagers

Some tweaks can be marked as "TweakManagers" using the `IsTweakManager` key in their .plist file. These tweaks are loaded first, before any regular tweaks, allowing them to set up infrastructure needed by other tweaks.

```mermaid
graph TD
    A["tweaks_iterate()"] --> B["Is tweak a TweakManager?"]
    B -->|"Yes"| C["Store in tweakManagers array"]
    B -->|"No"| D["Load all stored TweakManagers"]
    D --> E["Load compatibility libraries"]
    E --> F["Load the tweak dylib"]
```

Sources: [injector/injector.c:266-292]()

### Loading Implementation

The actual loading of tweaks is performed using the `dlopen()` function, which dynamically loads the tweak's dylib into the process's memory space. The code prioritizes loading in this order:

1. TweakManager tweaks (if any)
2. Compatibility layers like OldABI.dylib (if needed)
3. The actual tweak dylib

Sources: [injector/injector.c:275-292]()

## Special Considerations

### Safe Mode

ElleKit includes a safe mode mechanism that prevents tweaks from being injected:

1. When the `_MSSafeMode` environment variable is set to "1"
2. When the `_SafeMode` environment variable is set to "1"
3. When the file `/var/mobile/.eksafemode` exists

This allows users to boot their device without tweaks in case of stability issues.

Sources: [injector/injector.c:307-336]()

### SpringBoard Special Handling

For the SpringBoard process (`com.apple.springboard`), ElleKit loads the MobileSafety.dylib module, which provides additional safety features for this critical system process.

Sources: [injector/injector.c:324-332]()

### Rootless vs. Rootful Detection

ElleKit automatically detects whether it's running in a rootless or rootful environment by checking for the existence of `/var/jb/usr/lib/ellekit/libinjector.dylib`. This affects the paths used for loading tweaks and support libraries.

Sources: [injector/injector.c:320-322]()

## Integration with the Hooking System

After a tweak is loaded via the injection system, it can use ElleKit's hooking APIs to modify the behavior of the target process. This is where the tweak injection system connects with the function hooking system, allowing tweaks to:

1. Hook existing functions to modify their behavior
2. Add new functionality to the target process
3. Modify the user interface or behavior of applications

For more details on the hooking mechanisms, see [Function Hooking System](#2.1).

Sources: [ellekitc/include/ellekit.h:33-64]()

---

# Page: Tweak Filtering

# Tweak Filtering

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ellekitc/ellekitc.c](ellekitc/ellekitc.c)
- [ellekitc/include/ellekit.h](ellekitc/include/ellekit.h)
- [injector/injector.c](injector/injector.c)
- [launchd/Tweak.swift](launchd/Tweak.swift)
- [launchd/envp.swift](launchd/envp.swift)
- [launchd/launchd-Bridging-Header.h](launchd/launchd-Bridging-Header.h)

</details>



Tweak Filtering is the mechanism in ElleKit that determines which tweaks (dynamic libraries) should be injected into specific processes. It evaluates criteria specified in tweak metadata to ensure tweaks only affect their intended target applications, preventing unnecessary code execution and potential conflicts. For information about the actual injection process after filtering, see [Tweak Injection](#3.3).

## Overview of Tweak Filtering

Tweak Filtering analyzes metadata from each tweak's plist file to decide if the tweak should be loaded into the current process. This decision is based on multiple criteria including bundle identifiers, executable names, and CoreFoundation versions.

```mermaid
flowchart TD
    A["Process Start"] --> B["tweaks_iterate() Function"]
    B --> C["Scan for .dylib Files"]
    C --> D["For Each Tweak: tweak_needinject()"]
    D --> E{"Match Criteria?"}
    E -->|"Yes"| F["dlopen() Tweak"]
    E -->|"No"| G["Skip Tweak"]
    F --> H["Next Tweak"]
    G --> H
    H --> I{"More Tweaks?"}
    I -->|"Yes"| D
    I -->|"No"| J["Continue Process Execution"]
```

Sources: [injector/injector.c:66-234](), [injector/injector.c:238-305]()

## Filter Configuration

Each tweak must have a properly formatted plist file containing filter criteria. The filename must match the dylib name (e.g., `Example.dylib` must have `Example.plist`).

### Plist Structure

The filter plist has the following structure:

```
{
    "Filter": {
        "Bundles": ["com.example.app1", "com.example.app2"],
        "Executables": ["process1", "process2"],
        "Classes": ["ClassA", "ClassB"],
        "CoreFoundationVersion": [min_version, max_version]
    },
    "IsTweakManager": true/false
}
```

During process launch, ElleKit checks these criteria to determine if the tweak should be injected into the current process.

Sources: [injector/injector.c:102-138](), [launchd/Tweak.swift:7-14]()

## Filtering Criteria

ElleKit supports multiple filtering criteria that can be used independently or in combination:

### 1. Bundle Identifiers

The `Bundles` key contains an array of bundle identifiers. If the current process matches any bundle ID in this list, the tweak will be injected.

```mermaid
flowchart TD
    A["Check Bundles"] --> B{"Process through each Bundle ID"}
    B --> C{"CFBundleGetBundleWithIdentifier()"}
    C -->|"Found"| D["Return true - Inject Tweak"]
    C -->|"Not Found"| E{"Try lowercase version"}
    E -->|"Found"| D
    E -->|"Not Found"| F["Move to next criterion"]
```

Sources: [injector/injector.c:140-159](), [launchd/Tweak.swift:21-24]()

### 2. Objective-C Classes

The `Classes` key contains an array of Objective-C class names. If any of these classes exist in the current process, the tweak will be injected.

```mermaid
flowchart TD
    A["Check Classes"] --> B{"Process through each Class name"}
    B --> C{"objc_getClass()"}
    C -->|"Found"| D["Return true - Inject Tweak"]
    C -->|"Not Found"| E["Continue to next class"]
    E --> |"No more classes"| F["Move to next criterion"]
```

Sources: [injector/injector.c:161-181]()

### 3. Executable Names

The `Executables` key contains an array of executable names. If the current process's executable name matches any in this list, the tweak will be injected.

```mermaid
flowchart TD
    A["Check Executables"] --> B{"Get executable path"}
    B -->|"Using _NSGetExecutablePath()"| C{"Compare with each name"}
    B -->|"Using CFBundleGetMainBundle()"| C
    C -->|"Match"| D["Return true - Inject Tweak"]
    C -->|"No Match"| E["Return false - Don't Inject"]
```

Sources: [injector/injector.c:183-226](), [launchd/Tweak.swift:25-28]()

### 4. CoreFoundation Version

The `CoreFoundationVersion` key specifies version requirements. This can be:
- A single value (minimum version required)
- An array of two values (minimum and maximum versions)

```mermaid
flowchart TD
    A["Check CoreFoundationVersion"] --> B{"How many values?"}
    B -->|"One value"| C{"kCFCoreFoundationVersionNumber > specified?"}
    C -->|"Yes"| D["Return false - Don't Inject"]
    C -->|"No"| E["Continue checking other criteria"]
    B -->|"Two values"| F{"Version in range?"}
    F -->|"Yes"| E
    F -->|"No"| D
```

Sources: [injector/injector.c:110-138]()

## Implementation Details

The tweak filtering system is implemented in both C and Swift, with the C implementation handling the runtime filtering and the Swift implementation providing support for the launch daemon integration.

### C Implementation

The C implementation in `injector.c` contains the core filtering logic:

| Function | Purpose |
|----------|---------|
| `tweak_needinject()` | Determines if a tweak should be injected based on its plist criteria |
| `tweaks_iterate()` | Scans the tweak directory and processes each dylib file |
| `filter_dylib()` | Filters directory entries to only include dylib files |
| `injection_init()` | Constructor function that initiates the tweak filtering process |

Sources: [injector/injector.c:18-20](), [injector/injector.c:66-234](), [injector/injector.c:238-305](), [injector/injector.c:307-345]()

### Swift Implementation

The Swift implementation in `Tweak.swift` provides a more object-oriented approach:

| Class/Function | Purpose |
|----------------|---------|
| `Filter` struct | Models the filtering criteria from a plist file |
| `Tweak` class | Represents a tweak with its path and filtering criteria |
| `loadTweaks()` | Loads all tweaks from the appropriate directory |
| `getTweaksPath()` | Determines the correct path for tweaks based on environment |

```mermaid
classDiagram
    class Filter {
        +CoreFilter Filter
        +Bool? UnloadAfter
    }
    class CoreFilter {
        +[String]? Bundles
        +[String]? Executables
    }
    class Tweak {
        +String path
        +[String] bundles
        +[String] executables
        +init(tweak: String)
    }
    Filter --> CoreFilter
    Tweak ..> Filter: uses
```

Sources: [launchd/Tweak.swift:7-37](), [launchd/Tweak.swift:39-69]()

## Special Cases and Considerations

### Tweak Managers

Tweaks can be marked as "TweakManager" by including `"IsTweakManager": true` in their plist. Tweak managers are loaded before regular tweaks and can provide services to other tweaks.

```mermaid
flowchart TD
    A["tweak_needinject()"] --> B{"Is Tweak Manager?"}
    B -->|"Yes"| C["Store in tweakManagers array"]
    B -->|"No"| D["Load TweakManagers first"]
    D --> E["Then load regular tweak"]
```

ElleKit maintains an array of up to 20 tweak managers that are loaded before regular tweaks.

Sources: [injector/injector.c:63-64](), [injector/injector.c:104-108](), [injector/injector.c:266-274](), [injector/injector.c:275-278]()

### Environment Detection

ElleKit supports both traditional "rootful" jailbreaks and newer "rootless" ones. The paths for tweak directories differ based on the environment:

| Environment | Path |
|-------------|------|
| Rootful | `/usr/lib/TweakInject/` |
| Rootless | `/var/jb/usr/lib/TweakInject/` |
| macOS | `/Library/TweakInject/` |

The system detects which environment it's running in and uses the appropriate path.

Sources: [injector/injector.c:29-36](), [injector/injector.c:242-245](), [injector/injector.c:255-259](), [launchd/Tweak.swift:39-49]()

### Safe Mode

ElleKit includes a safe mode feature that disables tweak injection. Safe mode can be triggered by:

1. Setting `_MSSafeMode=1` environment variable
2. Setting `_SafeMode=1` environment variable
3. The presence of the `/var/mobile/.eksafemode` file

When safe mode is active, the tweak filtering process is skipped entirely.

Sources: [injector/injector.c:308-336]()

## Directory Structure and File Location

The following diagram illustrates how tweaks are organized in the file system:

```mermaid
flowchart LR
    A["TweakInject Directory"] --> B["Example1.dylib"]
    A --> C["Example1.plist"]
    A --> D["Example2.dylib"]
    A --> E["Example2.plist"]
    C --> F["Filter Criteria"]
    E --> G["Filter Criteria"]
    F --> H["Bundles, Executables, etc."]
    G --> H
```

The `tweaks_iterate()` function scans this directory structure, processes each dylib file, and checks if its corresponding plist indicates it should be injected into the current process.

Sources: [injector/injector.c:238-305](), [launchd/Tweak.swift:39-49](), [launchd/Tweak.swift:53-63]()

---

# Page: Advanced Features

# Advanced Features

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ellekit/API/Libhooker.swift](ellekit/API/Libhooker.swift)
- [ellekit/API/MobileSubstrate.swift](ellekit/API/MobileSubstrate.swift)
- [ellekit/Languages/C/Clobber.swift](ellekit/Languages/C/Clobber.swift)
- [ellekit/Languages/JITLess.swift](ellekit/Languages/JITLess.swift)
- [ellekit/PAC/PAC.swift](ellekit/PAC/PAC.swift)
- [ellekitc/JITLess.c](ellekitc/JITLess.c)
- [test/msgSendHook.mm](test/msgSendHook.mm)

</details>



This page documents the advanced functionality in ElleKit that extends beyond the core hooking mechanisms. These features provide additional capabilities for handling complex hooking scenarios, ensuring compatibility with existing tweak systems, and supporting advanced security features in modern Apple hardware.

For information about core hooking functionality, see [Core Architecture](#2), and for injection system details, see [Injection System](#3).

## API Compatibility Layer

ElleKit provides compatibility with existing tweak frameworks through its API compatibility layer. This allows tweaks written for other hooking systems to work without modification.

```mermaid
flowchart LR
    subgraph "Client Tweaks"
        MS_Tweaks["MobileSubstrate Tweaks"]
        LH_Tweaks["libhooker Tweaks"]
        Native_Tweaks["Native ElleKit Tweaks"]
    end
    
    subgraph "ElleKit API Compatibility Layer"
        MS_API["MobileSubstrate API"]
        LH_API["libhooker API"]
        Native_API["Native ElleKit API"]
    end
    
    subgraph "Core Functionality"
        Hook["hook()"]
        MessageHook["messageHook()"]
        RawHook["rawHook()"]
    end
    
    MS_Tweaks --> MS_API
    LH_Tweaks --> LH_API
    Native_Tweaks --> Native_API
    
    MS_API --> Hook
    MS_API --> MessageHook
    MS_API --> RawHook
    
    LH_API --> Hook
    LH_API --> MessageHook
    LH_API --> RawHook
    
    Native_API --> Hook
    Native_API --> MessageHook
    Native_API --> RawHook
```

Sources: [ellekit/API/MobileSubstrate.swift:1-106](), [ellekit/API/Libhooker.swift:1-127]()

### MobileSubstrate Compatibility

ElleKit implements the MobileSubstrate API functions to ensure compatibility with tweaks developed for Substrate. Key functions include:

| Function | Purpose | Implementation |
|----------|---------|----------------|
| `MSGetImageByName` | Retrieve a Mach-O image by name | [MobileSubstrate.swift:8-14]() |
| `MSFindSymbol` | Find a symbol in a specified image | [MobileSubstrate.swift:21-73]() |
| `MSHookFunction` | Hook a function | [MobileSubstrate.swift:75-81]() |
| `MSHookMessageEx` | Hook an Objective-C method | [MobileSubstrate.swift:88-91]() |
| `MSHookMemory` | Directly patch memory | [MobileSubstrate.swift:93-96]() |

### libhooker Compatibility

ElleKit also provides compatibility with libhooker, implementing its API according to the specification at https://libhooker.com:

| Function | Purpose | Implementation |
|----------|---------|----------------|
| `LHStrError` | Convert error code to string description | [Libhooker.swift:23-39]() |
| `LHPatchMemory` | Patch memory with provided data | [Libhooker.swift:41-52]() |
| `LHExecMemory` | Allocate executable memory | [Libhooker.swift:54-75]() |
| `LHHookFunctions` | Hook multiple functions at once | [Libhooker.swift:77-101]() |
| `LHFindSymbols` | Find multiple symbols in an image | [Libhooker.swift:113-126]() |

## Pointer Authentication Code (PAC) Support

ElleKit supports Apple's Pointer Authentication technology on ARM64e devices (A12 and newer). This security feature signs pointers to prevent their unauthorized modification, which adds complexity to function hooking.

```mermaid
flowchart TD
    A["Function Pointer"] -->|"sign_pointer()"| B["Signed Function Pointer"]
    B -->|"Call"| C["Execution"]
    B -->|"strip_pointer()"| A
    
    D["Function Hook"] -->|"PAC Aware Hooking"| E["Hook with PAC Support"]
    E -->|"Manage signatures"| F["Properly Signed Trampolines"]
```

Sources: [ellekit/PAC/PAC.swift:1-33]()

ElleKit provides utility methods to handle pointer authentication:

| Method | Purpose | Implementation |
|--------|---------|----------------|
| `makeCallable()` | Sign a pointer to make it executable | [PAC.swift:13-16]() |
| `makeReadable()` | Strip authentication from a pointer | [PAC.swift:18-21]() |

These methods ensure that when hooking functions on PAC-enabled systems, the appropriate authentication is maintained or applied to prevent crashes or security exceptions.

## JITLess Hooking

For scenarios where traditional hooking methods are not suitable, ElleKit provides JITLess hooking capabilities that use hardware breakpoints instead of code modifications.

```mermaid
sequenceDiagram
    participant App as "Application Code"
    participant Debug as "Debug Registers"
    participant Handler as "Exception Handler"
    participant Hook as "Hook Registry"
    
    App->>Debug: Execution reaches breakpoint
    Debug->>Handler: Generate exception
    Handler->>Hook: Look up replacement function
    Hook-->>Handler: Return replacement
    Handler-->>App: Redirect execution to replacement
```

Sources: [ellekit/Languages/JITLess.swift:1-23](), [ellekitc/JITLess.c:1-281]()

JITLess hooking works by:

1. Setting hardware breakpoints at the target function addresses
2. Registering an exception handler that captures when execution hits these breakpoints
3. Redirecting execution to replacement functions
4. Managing originals for callback preservation

This approach is particularly useful for:
- Functions that cannot be modified directly
- Scenarios where memory protection prevents traditional hooking
- Cases where instruction modification would trigger security measures

Implementation details:

| Component | Purpose | Implementation |
|-----------|---------|----------------|
| `EKLaunchExceptionHandler` | Initialize the exception handler | [JITLess.swift:7-14]() |
| `EKAddHookToRegistry` | Register a hook for exception handling | [JITLess.swift:16-19]() |
| `EKJITLessHook` | Set up hardware breakpoint for hooking | [JITLess.c:153-280]() |

## Register Clobber Analysis

ElleKit includes sophisticated analysis capabilities to identify which registers are safe to use during hooking operations. This is critical for preserving the original program state during hook execution.

```mermaid
flowchart TD
    A["Target Function"] -->|"Analyze Instructions"| B["Register Usage Scanner"]
    B -->|"Check MOVZ/LDR/ADRP usage"| C["Identify Used Registers"]
    C -->|"findSafeRegister()"| D["Select Safe Register"]
    D -->|"Return Register Number"| E["Hook Implementation"]
```

Sources: [ellekit/Languages/C/Clobber.swift:1-97]()

The register clobber analysis:

1. Scans the first few instructions of a function
2. Identifies which registers (x10-x17) are already used
3. Selects an unused register for hooking operations
4. Falls back to x16 if no safe register is found

This analysis helps ElleKit avoid corrupting the target program state by ensuring it doesn't overwrite registers that contain important data.

## Advanced Message Hooking

ElleKit includes support for hooking Objective-C message sends, which can be used for debugging or modifying application behavior at a deep level.

```mermaid
flowchart LR
    subgraph "Original Flow"
        Object --> objc_msgSend
        objc_msgSend --> Method
    end
    
    subgraph "Hooked Flow"
        Object2["Object"] --> Replacement["replacementObjc_msgSend"]
        Replacement -->|"Before processing"| Hook["hookmanager()"]
        Hook -->|"Call original"| Original["orig_objc_msgSend"]
        Original --> Method2["Method"]
        Hook -->|"After processing"| Return["Return to caller"]
    end
```

Sources: [test/msgSendHook.mm:1-374]()

The message hooking implementation in ElleKit allows:

1. Interception of all Objective-C method calls
2. Inspection of method arguments and return values
3. Modification of method behavior
4. Advanced debugging capabilities

This is accomplished through a carefully crafted assembly implementation that preserves all registers and properly handles the complex calling conventions of `objc_msgSend`.

## Integration Diagram

The following diagram shows how the advanced features integrate with the core ElleKit system:

```mermaid
graph TD
    subgraph "Core Hooking System"
        Hook["hook()"]
        MessageHook["messageHook()"]
        RawHook["rawHook()"]
    end
    
    subgraph "Advanced Features"
        API["API Compatibility Layer"]
        PAC["Pointer Authentication"]
        JITLess["JITLess Hooking"]
        Clobber["Register Clobber Analysis"]
    end
    
    subgraph "Security & System Integration"
        ExHandler["Exception Handler"]
        Memory["Memory Protection"]
    end
    
    API -->|"Maps to"| Hook
    API -->|"Maps to"| MessageHook
    API -->|"Maps to"| RawHook
    
    PAC -->|"Secures"| Hook
    PAC -->|"Secures"| JITLess
    
    JITLess -->|"Uses"| ExHandler
    JITLess -->|"Alternative to"| Hook
    
    Clobber -->|"Supports"| Hook
    Clobber -->|"Supports"| RawHook
    
    Memory -->|"Managed by"| Hook
    Memory -->|"Bypassed by"| JITLess
```

Sources: [ellekit/API/MobileSubstrate.swift:1-106](), [ellekit/API/Libhooker.swift:1-127](), [ellekit/PAC/PAC.swift:1-33](), [ellekit/Languages/JITLess.swift:1-23](), [ellekitc/JITLess.c:1-281](), [ellekit/Languages/C/Clobber.swift:1-97]()

This integration ensures that ElleKit provides a comprehensive function hooking solution that can adapt to various scenarios and security constraints in modern iOS and macOS systems.

---

# Page: API Compatibility

# API Compatibility

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ellekit/API/Libhooker.swift](ellekit/API/Libhooker.swift)
- [ellekit/API/MobileSubstrate.swift](ellekit/API/MobileSubstrate.swift)
- [ellekit/PAC/PAC.swift](ellekit/PAC/PAC.swift)

</details>



This page documents ElleKit's API compatibility layer, which allows tweaks developed for other hooking frameworks to work with ElleKit without modification. The compatibility layer implements APIs from established frameworks like MobileSubstrate and libhooker, mapping them to ElleKit's native hooking functionality.

For information about the core hooking system itself, see [Function Hooking System](#2.1) and [Trampoline System](#2.2).

## Overview

ElleKit provides compatibility with two major hooking APIs commonly used in the iOS jailbreak community:

1. **MobileSubstrate (Cydia Substrate)** - The original and widely-used tweak development API
2. **libhooker** - A modern hooking API designed for performance and stability

These compatibility layers allow existing tweaks to be loaded and executed without requiring developers to rewrite their code specifically for ElleKit.

```mermaid
flowchart TD
    subgraph "Client Tweaks"
        MS_Tweaks["MobileSubstrate Tweaks"]
        LH_Tweaks["libhooker Tweaks"]
        EK_Tweaks["Native ElleKit Tweaks"]
    end

    subgraph "API Compatibility Layer"
        MS_API["MobileSubstrate API"]
        LH_API["libhooker API"]
        EK_API["Native ElleKit API"]
    end

    subgraph "Core Implementation"
        Hook["hook()"]
        MessageHook["messageHook()"]
        RawHook["rawHook()"]
        HookIvar["hookIvar()"]
        HookClassPair["hookClassPair()"]
    end

    MS_Tweaks --> MS_API
    LH_Tweaks --> LH_API
    EK_Tweaks --> EK_API

    MS_API --> Hook
    MS_API --> MessageHook
    MS_API --> RawHook
    MS_API --> HookIvar
    MS_API --> HookClassPair

    LH_API --> Hook
    LH_API --> MessageHook
    LH_API --> RawHook

    EK_API --> Hook
    EK_API --> MessageHook
    EK_API --> RawHook
    EK_API --> HookIvar
    EK_API --> HookClassPair
```

Sources: [ellekit/API/MobileSubstrate.swift:1-106](), [ellekit/API/Libhooker.swift:1-127]()

## MobileSubstrate API Implementation

ElleKit implements the MobileSubstrate API through a set of C functions with the `MS` prefix. These functions are direct interfaces to ElleKit's core functionality and provide all the features expected by MobileSubstrate-compatible tweaks.

### Key Functions

| MobileSubstrate Function | Purpose | Implementation |
|--------------------------|---------|----------------|
| `MSGetImageByName` | Retrieves a handle to a loaded binary by name | Wraps ElleKit's image opening functionality |
| `MSFindSymbol` | Locates a symbol within a binary image | Looks up symbols in the specified binary or searches across all loaded binaries |
| `MSHookFunction` | Hooks a C function | Maps to ElleKit's core `hook()` function |
| `MSHookMessageEx` | Hooks an Objective-C method | Maps to ElleKit's `messageHook()` function |
| `MSHookClassPair` | Hooks an entire class | Maps to ElleKit's `hookClassPair()` function |
| `MSHookMemory` | Directly patches memory | Maps to ElleKit's `rawHook()` function |
| `MSHookIvar` | Accesses instance variables | Maps to ElleKit's `hookIvar()` function |

```mermaid
classDiagram
    class MSHookFunction {
        +function(symbol: UnsafeMutableRawPointer, replace: UnsafeMutableRawPointer, result: UnsafeMutablePointer<UnsafeMutableRawPointer?>?)
    }
    
    class MSHookMessageEx {
        +function(cls: AnyClass, sel: Selector, imp: IMP, result: UnsafeMutablePointer<UnsafeMutableRawPointer?>?)
    }
    
    class MSFindSymbol {
        +function(image: UnsafeRawPointer?, name: UnsafeRawPointer?) -> UnsafeRawPointer?
    }
    
    class MSHookMemory {
        +function(target: UnsafeMutableRawPointer, code: UnsafePointer<UInt8>!, size: mach_vm_size_t)
    }
    
    class CoreFunctions {
        +hook()
        +messageHook()
        +rawHook()
        +findSymbol()
    }
    
    MSHookFunction --> CoreFunctions : Uses hook()
    MSHookMessageEx --> CoreFunctions : Uses messageHook()
    MSFindSymbol --> CoreFunctions : Uses findSymbol()
    MSHookMemory --> CoreFunctions : Uses rawHook()
```

Sources: [ellekit/API/MobileSubstrate.swift:8-106]()

### Symbol Resolution

The MobileSubstrate compatibility layer provides robust symbol resolution through `MSFindSymbol`, which can:

1. Search in a specific binary image if provided
2. Search across all loaded binaries if no image is specified
3. Handle symbols with leading underscores
4. Search for private symbols in the dyld shared cache when available

This implementation ensures compatibility with tweaks that rely on MobileSubstrate's symbol resolution capabilities.

Sources: [ellekit/API/MobileSubstrate.swift:21-73]()

## libhooker API Implementation

ElleKit implements the libhooker API as defined in the libhooker specification. This implementation provides compatibility for tweaks developed for the libhooker framework.

### Key Functions

| libhooker Function | Purpose | Implementation |
|--------------------|---------|----------------|
| `LHHookFunctions` | Hooks multiple C functions at once | Maps to ElleKit's core `hook()` function |
| `LHFindSymbols` | Locates multiple symbols within a binary | Uses `MSFindSymbol` internally |
| `LHPatchMemory` | Directly patches memory | Maps to ElleKit's `rawHook()` function |
| `LHExecMemory` | Allocates executable memory | Handles allocation of RWX memory pages |
| `LHStrError` | Returns error string for error codes | Provides human-readable error messages |
| `LBHookMessage` | Hooks an Objective-C method (from libblackjack) | Maps to ElleKit's `messageHook()` function |

```mermaid
flowchart LR
    subgraph "libhooker API"
        LHHookFunctions["LHHookFunctions()"]
        LHPatchMemory["LHPatchMemory()"]
        LHFindSymbols["LHFindSymbols()"]
        LBHookMessage["LBHookMessage()"]
    end

    subgraph "ElleKit Core"
        hook["hook()"]
        rawHook["rawHook()"]
        MSFindSymbol["MSFindSymbol()"]
        messageHook["messageHook()"]
    end

    LHHookFunctions --> hook : "Maps to"
    LHPatchMemory --> rawHook : "Maps to"
    LHFindSymbols --> MSFindSymbol : "Uses"
    LBHookMessage --> messageHook : "Maps to"
```

Sources: [ellekit/API/Libhooker.swift:16-126]()

### Error Handling

The libhooker API implementation includes proper error handling with descriptive error messages through the `LHStrError` function:

- `LIBHOOKER_OK` (0): No errors
- `LIBBLACKJACK_ERR_NO_SELECTOR` (1): Objective-C selector not found
- `LIBHOOKER_ERR_SHORT_FUNC` (2): Function too short to hook
- `LIBHOOKER_ERR_CLOBBER` (3): Problematic instruction at start
- `LIBHOOKER_ERR_VM` (4): Memory page handling error
- `LIBHOOKER_ERR_NO_SYMBOL` (5): No symbol specified

Sources: [ellekit/API/Libhooker.swift:23-39]()

## API Interface to Core Functionality

Both the MobileSubstrate and libhooker APIs ultimately map to the same set of core functions in ElleKit:

```mermaid
flowchart TD
    subgraph "API Entry Points"
        MS["MSHookFunction()"]
        LH["LHHookFunctions()"]
    end

    subgraph "Core Functions"
        hook["hook()"]
        createTrampoline["Create Trampoline"]
        patchCode["Patch Code"]
        handlePAC["Handle Pointer Authentication"]
    end

    MS --> hook
    LH --> hook
    
    hook --> createTrampoline
    hook --> patchCode
    hook --> handlePAC
```

Sources: [ellekit/API/MobileSubstrate.swift:75-81](), [ellekit/API/Libhooker.swift:77-101]()

## Pointer Authentication Considerations

On ARM64e devices (newer iPhones and Macs), pointer authentication (PAC) is used to protect function pointers from tampering. ElleKit's API compatibility layer interacts with the PAC system to ensure pointers can be properly manipulated during hooking operations.

```mermaid
flowchart TD
    subgraph "Pointer Handling"
        FP["Function Pointer"]
        SP["Signed Pointer"]
        RP["Raw Pointer"]
    end
    
    subgraph "PAC Operations"
        sign["sign_pointer()"]
        strip["strip_pointer()"]
    end
    
    subgraph "Extensions"
        makeCallable["makeCallable()"]
        makeReadable["makeReadable()"]
    end
    
    FP --> sign --> SP
    SP --> strip --> RP
    
    makeCallable --> sign
    makeReadable --> strip
```

The compatibility layer uses these functions to ensure pointers are properly handled when:
1. Returning original function pointers to clients
2. Processing replacement function pointers
3. Managing executable memory

Sources: [ellekit/PAC/PAC.swift:1-32]()

## Integration with ElleKit's Injection System

The API compatibility layer is an essential part of ElleKit's tweak injection system, as it allows tweaks using different APIs to coexist:

```mermaid
flowchart TD
    subgraph "Tweak Loader"
        loader["ElleKit Loader"]
        injector["libinjector.dylib"]
    end
    
    subgraph "Tweak Filtering"
        filter["Bundle ID/Executable Filter"]
    end
    
    subgraph "API Layer"
        MSLayer["MobileSubstrate Compatibility"]
        LHLayer["libhooker Compatibility"]
        EKNative["Native ElleKit API"]
    end
    
    subgraph "Tweaks"
        MSTweaks["MobileSubstrate Tweaks"]
        LHTweaks["libhooker Tweaks"]
        EKTweaks["Native ElleKit Tweaks"]
    end
    
    loader --> injector
    injector --> filter
    filter --> MSLayer
    filter --> LHLayer
    filter --> EKNative
    
    MSLayer --> MSTweaks
    LHLayer --> LHTweaks
    EKNative --> EKTweaks
```

For more information on the injection system itself, see [Injection System](#3) and [Tweak Injection](#3.3).

Sources: [ellekit/API/MobileSubstrate.swift:1-106](), [ellekit/API/Libhooker.swift:1-127]()

---

# Page: Pointer Authentication

# Pointer Authentication

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [loader/launchd.swift](loader/launchd.swift)
- [loader/pac.c](loader/pac.c)
- [loader/pac.h](loader/pac.h)

</details>



## Purpose and Scope

This document describes ElleKit's implementation of Pointer Authentication Code (PAC) functionality, a security feature in ARM64e architectures that protects against memory corruption attacks. The document covers how ElleKit handles PAC when performing function hooking on ARM64e devices, including signing and stripping function pointers.

For information about the general hooking system, see [Function Hooking System](#2.1). For low-level implementation details of the assembly code generation, see [Assembly Implementation](#4.3).

## Introduction to Pointer Authentication

Pointer Authentication is a hardware security feature introduced in ARMv8.3-A architecture and implemented in Apple's ARM64e processors (found in newer iOS devices and Apple Silicon Macs). It adds cryptographic signatures to pointers to prevent their unauthorized modification.

```mermaid
flowchart TD
    A["Regular Pointer"] --> B["Pointer + PAC Signature"]
    B --> C["Hardware Verification"]
    C -->|"Valid"| D["Execution Continues"]
    C -->|"Invalid"| E["Execution Fails/Crashes"]
```

Sources: [loader/pac.c:9-15](), [loader/pac.c:28-34]()

When a function hook is installed on an ARM64e system, ElleKit must properly handle these signed pointers to ensure the system doesn't crash due to pointer authentication failures.

## PAC Implementation in ElleKit

ElleKit provides a small set of functions that abstract the pointer authentication operations. These functions are conditionally compiled based on the target architecture.

### Core PAC Functions

```mermaid
graph LR
    subgraph "ElleKit PAC API"
        A["sign_pointer()"] --> D["ARM64e ptrauth functions"]
        B["strip_pointer()"] --> D
        C["set_pc() / set_sp()"] --> E["ARM thread state functions"]
    end
    
    subgraph "Hooking System"
        F["Hook Function"] --> A
        F --> B
    end
    
    subgraph "Execution Control"
        G["Thread Manipulation"] --> C
    end
```

Sources: [loader/pac.h:8-11](), [loader/pac.c:9-34]()

### Key Functions

ElleKit implements four primary functions for handling pointer authentication:

1. `sign_pointer`: Signs a function pointer for use as a valid target address
2. `strip_pointer`: Removes authentication codes from a signed pointer 
3. `set_pc`: Sets the program counter in a thread state with appropriate signing
4. `set_sp`: Sets the stack pointer in a thread state

These functions are architecture-aware, containing conditional compilation blocks that only perform PAC operations on ARM64e devices.

## ARM64e-Specific Implementation

The pointer authentication implementation in ElleKit is conditionally compiled to only apply on ARM64e targets:

```mermaid
flowchart TD
    A["Function Call to sign_pointer/strip_pointer"] --> B{"Is ARM64e?"}
    B -->|"Yes"| C["Apply PAC Operations"]
    B -->|"No"| D["Pass-through Operations"]
    C --> E["Return Processed Pointer"]
    D --> E
```

Sources: [loader/pac.c:9-15](), [loader/pac.c:28-34]()

### Sign Pointer Implementation

On ARM64e devices, `sign_pointer` first strips any existing signatures (ensuring a clean base pointer) and then applies a new authentication code using the function pointer authentication key:

```
ptrauth_sign_unauthenticated(ptrauth_strip(ptr, ptrauth_key_function_pointer), 
                            ptrauth_key_function_pointer, 0)
```

On non-ARM64e devices, it simply returns the original pointer.

Sources: [loader/pac.c:9-15]()

### Strip Pointer Implementation

Similarly, `strip_pointer` removes the authentication code from a pointer on ARM64e devices using `ptrauth_strip`, while on other architectures it passes the pointer through unchanged:

```
ptrauth_strip(ptr, ptrauth_key_function_pointer)
```

Sources: [loader/pac.c:28-34]()

## Integration with Thread State Management

ElleKit provides functions to safely set the program counter (PC) and stack pointer (SP) in an ARM thread state, which is crucial for thread manipulation and exception handling:

```mermaid
graph TD
    A["set_pc()"] --> B["__darwin_arm_thread_state64_set_pc_fptr()"]
    C["set_sp()"] --> D["__darwin_arm_thread_state64_set_sp()"]
    B --> E["Thread State Updated with PAC-aware PC"]
    D --> F["Thread State Updated with SP"]
```

Sources: [loader/pac.c:17-26]()

The `set_pc` function is particularly important as it uses the Darwin-specific `__darwin_arm_thread_state64_set_pc_fptr` function, which handles pointer authentication correctly when setting the program counter, ensuring that the signed pointer is correctly processed.

## Role in the ElleKit Hooking System

Pointer authentication is a critical component of the function hooking system in ElleKit, especially on modern iOS devices. When ElleKit replaces a function with a hook, it must:

1. Strip authentication codes from the original function pointer
2. Sign replacement function pointers before they can be called
3. Properly handle thread state when manipulating execution

```mermaid
graph TD
    subgraph "Function Hooking Process"
        A["Original Function"] --> B["strip_pointer()"]
        B --> C["Store Original Instructions"]
        D["Replacement Function"] --> E["sign_pointer()"]
        E --> F["Install Hook"]
        C --> G["Create Trampoline"]
        G --> H["sign_pointer() for Trampoline Return"]
    end
```

Sources: [loader/pac.c:9-15](), [loader/pac.c:28-34]()

## Usage in Thread Manipulation

When ElleKit needs to manipulate threads, such as during exception handling or when creating execution contexts, it uses the PAC-aware functions to set the program counter:

```mermaid
flowchart LR
    subgraph "Thread Manipulation"
        A["Create Thread Context"] --> B["Allocate Stack"]
        B --> C["set_sp()"]
        A --> D["Prepare Function Pointer"]
        D --> E["sign_pointer()"]
        E --> F["set_pc()"]
    end
```

Sources: [loader/launchd.swift:7-47](), [loader/pac.c:17-26]()

The `launchd.swift` file shows how ElleKit allocates memory for function execution and stacks, which would then use the PAC functions to set up proper execution contexts.

## Summary

Pointer Authentication support in ElleKit is essential for its function hooking capabilities on modern ARM64e devices. The implementation provides a simple abstraction layer over the complex PAC operations, conditional compilation for cross-architecture compatibility, and proper integration with the thread state management and function hooking systems.

The PAC functionality ensures that ElleKit can safely manipulate function pointers and thread execution while respecting the security requirements of ARM64e systems.

Sources: [loader/pac.c](), [loader/pac.h](), [loader/launchd.swift]()

---

# Page: Assembly Implementation

# Assembly Implementation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ellekit/Assembler/Branches.swift](ellekit/Assembler/Branches.swift)
- [ellekit/Assembler/Execute.swift](ellekit/Assembler/Execute.swift)
- [ellekit/Assembler/General.swift](ellekit/Assembler/General.swift)
- [ellekit/Assembler/Math.swift](ellekit/Assembler/Math.swift)
- [ellekit/Assembler/Register.swift](ellekit/Assembler/Register.swift)
- [ellekit/Misc/Bits.swift](ellekit/Misc/Bits.swift)

</details>



This document details the ARM64 assembler implementation within ElleKit. The assembler provides a Swift-based Domain Specific Language (DSL) for generating and executing ARM64 assembly code at runtime. This is a critical component that powers ElleKit's function hooking capabilities by enabling dynamic code generation and memory patching.

For information about the pointer authentication handling, see [Pointer Authentication](#4.2).

## Architecture Overview

The assembler system consists of several interconnected components that work together to enable the creation, manipulation, and execution of ARM64 assembly code.

```mermaid
flowchart TD
    subgraph "Assembly System"
        A["Instruction Protocol"] --> B["Instruction Classes"]
        A --> C["InstructionBuilder"]
        B --> D["Execution System"]
        C --> D
        E["Register System"] --> B
        F["Bit Manipulation"] --> B
        F --> D
    end

    subgraph "Instruction Classes"
        B1["General Instructions"]
        B2["Branch Instructions"]
        B3["Memory Operations"]
        B4["Arithmetic Operations"]
    end

    B --> B1
    B --> B2
    B --> B3
    B --> B4
```

Sources: [ellekit/Assembler/General.swift:7-218](), [ellekit/Assembler/Execute.swift:12-94]()

## Core Components

### Instruction Protocol

The foundation of the assembler is the `Instruction` protocol, which defines the interface that all assembly instructions must implement.

```mermaid
classDiagram
    class Instruction {
        <<protocol>>
        +init(encoded: Int)
        +bytes() [UInt8]
    }
    
    Instruction <|-- MovInstruction
    Instruction <|-- BranchInstruction
    Instruction <|-- MemoryInstruction
    Instruction <|-- ArithmeticInstruction
    
    class MovInstruction {
        +movz
        +movk
    }
    
    class BranchInstruction {
        +b
        +bl
        +br
        +blr
        +cbz
        +cbnz
    }
    
    class MemoryInstruction {
        +ldr
        +str
    }
    
    class ArithmeticInstruction {
        +add
        +sub
    }
```

Sources: [ellekit/Assembler/General.swift:7-13]()

The protocol requires two main functions:
1. `init(encoded: Int)` - Initialize an instruction from its encoded representation
2. `bytes() -> [UInt8]` - Convert the instruction to a byte array for execution

### Register System

The register system provides a type-safe representation of ARM64 registers, supporting both 32-bit (w) and 64-bit (x) registers.

```swift
public enum Register {
    case w(Int)   // 32-bit registers
    case x(Int)   // 64-bit registers
    case sp       // Stack pointer
    case xzr      // Zero register (64-bit)
    case wzr      // Zero register (32-bit)
}
```

The system also includes predefined constants for all registers (x0-x30, w0-w30) and condition codes used in conditional instructions.

Sources: [ellekit/Assembler/Register.swift:7-119]()

### Instruction Classes

The assembler implements a variety of instruction classes that conform to the `Instruction` protocol, each representing a specific ARM64 instruction:

#### General Instructions
- `movz` - Move with zero
- `movk` - Move with keep
- `nop` - No operation
- `ret` - Return

#### Branch Instructions
- `b` - Branch
- `bl` - Branch with link
- `br` - Branch to register
- `blr` - Branch with link to register
- `cbz` - Compare and branch if zero
- `cbnz` - Compare and branch if not zero

#### Memory Operations
- `ldr` - Load register
- `str` - Store register
- `adr` - Address calculation
- `adrp` - Page address calculation

#### Arithmetic Operations
- `add` - Addition
- `sub` - Subtraction

Sources: [ellekit/Assembler/General.swift:41-317](), [ellekit/Assembler/Branches.swift:31-117](), [ellekit/Assembler/Math.swift:18-50]()

## Implementation Details

### Encoding and Decoding

Instructions are encoded as 32-bit integers that represent the binary machine code. The system provides utility functions to handle the encoding and decoding process:

1. `reverse()` - Swaps endianness for proper byte order
2. `bits()` - Extracts specific bit ranges from integers
3. `byteArray()` - Converts integers to byte arrays

Sources: [ellekit/Misc/Bits.swift:5-30](), [ellekit/Assembler/Execute.swift:56-58]()

### Branch and Jump Assembly

The system includes specialized functions for assembling branches and jumps:

```mermaid
flowchart TD
    A["assembleJump()"] --> B{"Distance Check"}
    B -->|"Small (< 128MB)"| C["Direct Branch (b/bl)"]
    B -->|"Medium"| D["Page-based Jump (adrp)"]
    B -->|"Large or specified"| E["Multi-instruction Jump"]
    E --> F["1. Load target address parts"]
    F --> G["2. Jump to register"]
```

The `assembleJump` function selects the most efficient method to jump to a target address based on the distance between the current position and the target:

1. For small offsets: Uses direct branches (`b`/`bl`)
2. For medium distances: Uses page-based addressing (`adrp`)
3. For large distances: Builds a multi-instruction sequence using `movk` instructions to load the target address

Sources: [ellekit/Assembler/Branches.swift:174-205]()

### Execution System

The execution system is responsible for executing the generated assembly code:

```mermaid
sequenceDiagram
    participant C as "Caller"
    participant E as "ExecutionSystem"
    participant M as "Memory"
    participant P as "Processor"
    
    C->>E: "Generate Instructions"
    E->>M: "Allocate Memory"
    E->>M: "Set RW Permissions"
    E->>M: "Write Code"
    E->>M: "Set RX Permissions"
    E->>P: "Execute Code"
    P-->>C: "Return Result"
```

The execution process involves:

1. Allocating a page of memory using `mach_vm_allocate`
2. Setting the memory permissions to read-write
3. Copying the generated code to the allocated memory
4. Changing the memory permissions to read-execute
5. Casting the memory address to a function pointer
6. Executing the function

Sources: [ellekit/Assembler/Execute.swift:12-54]()

## Domain Specific Language (DSL)

ElleKit implements a DSL for assembly using Swift's result builder pattern, making it easy to write and execute ARM64 assembly code.

### InstructionBuilder

The `InstructionBuilder` struct is the foundation of the DSL:

```swift
@resultBuilder
public struct InstructionBuilder {
    static public func buildBlock(_ components: Instruction...) -> [UInt8] {
        return Array(components.map { $0.bytes() }.joined())
    }
    // Other builder methods...
}
```

This allows for a clean, Swift-like syntax when writing assembly:

```swift
asm {
    movz(.x0, 42)
    ret()
}
```

Sources: [ellekit/Assembler/Execute.swift:79-94]()

### Execution Functions

The DSL provides two main functions for executing assembly code:

1. `asm<T>() -> T` - Executes the assembly code and returns a value of type T
2. `asm()` - Executes the assembly code with no return value

These functions handle the entire process of compiling and executing the assembly code.

Sources: [ellekit/Assembler/Execute.swift:61-67]()

## Integration with Function Hooking

The assembly implementation is a critical component of ElleKit's function hooking system, enabling the creation of trampolines and patches.

```mermaid
flowchart LR
    subgraph "Function Hooking"
        A["Hook Function"] --> B["Calculate Strategy"]
        B --> C["Generate Assembly"]
        C --> D["Execute Patches"]
    end
    
    subgraph "Assembly System"
        E["Assembly DSL"]
        F["Instruction Classes"]
        G["Execution System"]
    end
    
    C --> E
    E --> F
    F --> G
    G --> D
```

Key assembly functions used in hooking:

1. `assembleJump()` - Creates code to jump from the original function to the replacement
2. `redirectBranch()` - Modifies branch instructions to point to new targets
3. `assembleReference()` - Creates code to load a pointer reference

Sources: [ellekit/Assembler/Branches.swift:14-22](), [ellekit/Assembler/Branches.swift:174-215]()

## Usage Example

Here's a simplified example of how the assembly system might be used to create a hook:

1. Generate a trampoline that saves the original instructions
2. Create a jump to the replacement function
3. Execute the patched code

In ElleKit, this process is abstracted away by the function hooking system, but it relies on the assembly implementation to generate the necessary code.

Sources: [ellekit/Assembler/Execute.swift:61-67](), [ellekit/Assembler/Branches.swift:174-205]()

## Summary

The assembly implementation in ElleKit provides a powerful, Swift-based DSL for generating and executing ARM64 assembly code. This system is fundamental to ElleKit's function hooking capabilities, enabling dynamic code generation and memory patching. Key features include:

1. A protocol-based approach to representing assembly instructions
2. A comprehensive set of instruction classes for the ARM64 architecture
3. An execution system that handles memory allocation and protection
4. A result builder DSL for writing assembly in Swift
5. Specialized functions for generating trampolines and function hooks

This implementation allows ElleKit to perform low-level system modifications necessary for tweak development on iOS and macOS.

---

# Page: Utilities

# Utilities

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ellekit/Languages/C/Slide.swift](ellekit/Languages/C/Slide.swift)
- [ellekit/Mach-O/Image.swift](ellekit/Mach-O/Image.swift)
- [ellekit/Mach-O/Load Commands.swift](ellekit/Mach-O/Load Commands.swift)
- [ellekit/Mach-O/Symbols.swift](ellekit/Mach-O/Symbols.swift)
- [logger/Logger.swift](logger/Logger.swift)

</details>



This document provides a technical overview of the utility subsystems in ElleKit. These utilities serve as core infrastructure components that support the main hooking and injection mechanisms of the framework. This page covers general-purpose utilities that are used throughout the codebase, focusing on logging facilities and Mach-O binary manipulation tools.

For information about advanced features like API compatibility and pointer authentication, see [Advanced Features](#4). For details about the core hooking system, see [Core Architecture](#2).

## Logging System

ElleKit implements a flexible logging system that provides multiple logging channels with different capabilities. The logging system is designed to support debugging during development and troubleshooting in production environments, with configurable verbosity and output targets.

```mermaid
graph TD
    subgraph "ElleKit Logging System"
        A["print()"] --> B["log() function"]
        C["dprint()"] --> B
        D["tprint()"] --> E["TextLog.write()"]
        
        B --> F["Console Output"]
        B --> G["os.log Logger"]
        E --> H["File Output<br>(/var/jb/var/mobile/log.txt or<br>/Users/charlotte/log.txt)"]
        
        I["enableLogging flag<br>(.ekenablelogging file)"] --> E
    end
```
*Diagram: ElleKit Logging System Components*

Sources: [logger/Logger.swift:16-150]()

The logging system features:

1. **Multiple Logging Functions**:
   - `print()`: Overridden standard print function for logging with file and line information
   - `dprint()`: Debug print function with similar functionality to the overridden print
   - `tprint()`: Text log print function that writes to a file

2. **Configuration Options**:
   - Line number logging can be enabled/disabled via `ENABLE_LINE_LOGGING`
   - File extension logging can be enabled/disabled via `ENABLE_FILE_EXTENSION_LOGGING`
   - File-based logging can be enabled by creating a specific file (`.ekenablelogging`)

3. **Output Destinations**:
   - Console output (standard output)
   - System log via Apple's `os.log` framework (iOS 14+, macOS 11+)
   - File-based logging to a text file

The log files are stored at different locations depending on the operating system:
- iOS (rootless): `/var/jb/var/mobile/log.txt`
- iOS (rootful): `/private/var/mobile/log.txt`
- macOS: `/Users/charlotte/log.txt`

### Implementation Details

The logging system handles different types of objects intelligently:
- Class instances are logged using `String(reflecting:)` for more detailed output
- Data objects are converted to UTF-8 strings when possible
- Other objects are converted using `String(describing:)`

The system also avoids recursion by detecting if the process is `logd` to prevent infinite logging loops.

Sources: [logger/Logger.swift:16-150]()

## Mach-O Utilities

ElleKit includes a comprehensive set of utilities for working with Mach-O binaries, which are the native executable format for macOS and iOS. These utilities are critical for implementing function hooking as they enable ElleKit to locate symbols, parse binary structures, and find the correct addresses to hook.

```mermaid
graph TD
    subgraph "ElleKit Mach-O Utilities"
        A["findSymbol()"] --> B["Symbol Resolution"]
        C["getLinkedPaths()"] --> D["Library Dependency<br>Analysis"]
        E["getLinkedBundleIDs()"] --> D
        F["openImage()"] --> G["Image Loading"]
        H["slide()"] --> I["ASLR Compensation"]
        
        B --> J["Function Hooking<br>System"]
        D --> K["Tweak Filtering<br>System"]
        G --> B
        I --> J
    end
```
*Diagram: Mach-O Utilities Relationships*

Sources: [ellekit/Mach-O/Symbols.swift:19-151](), [ellekit/Mach-O/Load Commands.swift:36-130](), [ellekit/Mach-O/Image.swift:8-22](), [ellekit/Languages/C/Slide.swift:20-30]()

### Symbol Resolution

The symbol resolution functionality is implemented in the `findSymbol` function, which locates a specific symbol within a Mach-O image. This is crucial for hooking functions by name rather than by address.

The main steps in symbol resolution are:

1. Handle fat binaries by finding the correct architecture slice
2. Parse the Mach-O header to find the symbol table command
3. Resolve offsets by iterating through segments
4. Calculate the string table and symbol table locations
5. Iterate through symbols to find the requested one
6. Return the resolved address, adjusted for ASLR

```
flowchart TD
    A["Input: Mach Header Pointer + Symbol Name"] --> B["Check for FAT binary"]
    B -->|Yes| C["Find correct architecture slice"]
    B -->|No| D["Parse Mach-O header"]
    C --> D
    D --> E["Find symbol table command"]
    E --> F["Resolve offsets by segments"]
    F --> G["Find string and symbol tables"]
    G --> H["Iterate through symbols"]
    H --> I{"Symbol found?"}
    I -->|Yes| J["Return adjusted address"]
    I -->|No| K["Throw SymbolErr.noSymbol"]
```

Sources: [ellekit/Mach-O/Symbols.swift:19-151]()

### Library Dependency Analysis

ElleKit provides utilities to analyze the dependencies of a Mach-O binary:

1. `getLinkedPaths`: Extracts the paths of all dynamically linked libraries from a binary
2. `getLinkedBundleIDs`: Extracts the bundle IDs of linked frameworks

These functions parse the Mach-O load commands, specifically looking for `LC_LOAD_DYLIB` commands which indicate library dependencies.

| Function | Purpose | Return Type |
|----------|---------|-------------|
| `getLinkedPaths` | Gets paths of all linked dylibs | `[String]` |
| `getLinkedBundleIDs` | Gets bundle IDs of linked frameworks | `[String]` |

Sources: [ellekit/Mach-O/Load Commands.swift:36-130]()

### Image Loading

The `openImage` function provides a simple way to find and open a loaded Mach-O image by name. It utilizes the dyld functions to search through all loaded images in the current process.

```swift
// Opens a Mach-O image by searching for it in loaded dyld images
public func openImage(image path: String) throws -> UnsafePointer<mach_header>?
```

Sources: [ellekit/Mach-O/Image.swift:8-22]()

### ASLR Compensation

Address Space Layout Randomization (ASLR) shifts the base address of loaded binaries for security purposes. ElleKit provides the `slide` function to determine the ASLR slide value for a specific image, which is essential for adjusting addresses at runtime.

```mermaid
sequenceDiagram
    participant C as "Client Code"
    participant S as "slide() function"
    participant D as "dyld API"
    
    C->>S: "slide(for: 'libsystem.dylib')"
    S->>D: "_dyld_image_count()"
    D-->>S: "Image count"
    loop For each image
        S->>D: "_dyld_get_image_name(idx)"
        D-->>S: "Image name"
        S->>S: "Check if name contains target"
        alt Name matches target
            S->>D: "_dyld_get_image_vmaddr_slide(idx)"
            D-->>S: "ASLR slide value"
            S-->>C: "Return slide value"
        end
    end
    S-->>C: "Return nil if not found"
```
*Diagram: ASLR Slide Determination Process*

Sources: [ellekit/Languages/C/Slide.swift:20-30]()

## Integration with Other Subsystems

The utility components integrate with the larger ElleKit system in several key ways:

1. **Logging System**:
   - Used throughout the codebase for debugging and diagnostics
   - Critical for troubleshooting during tweak development
   - Supports both development and production environments

2. **Mach-O Utilities**:
   - Symbol Resolution: Used by the hooking system to find function addresses
   - Library Analysis: Used by the tweak filtering system to determine compatibility
   - ASLR Compensation: Used to adjust addresses in the hooking system

```mermaid
graph TD
    subgraph "Core ElleKit Subsystems"
        A["Core Hooking System"]
        B["Injection System"]
        C["Tweak Filtering"]
    end
    
    subgraph "Utility Subsystems"
        D["Logging System"]
        E["Symbol Resolution"]
        F["Library Analysis"]
        G["ASLR Compensation"]
    end
    
    D -->|"Used by"| A
    D -->|"Used by"| B
    D -->|"Used by"| C
    
    E -->|"Used by"| A
    F -->|"Used by"| C
    G -->|"Used by"| A
```
*Diagram: Utility Integration with Core Subsystems*

Sources: [ellekit/Mach-O/Symbols.swift:19-151](), [ellekit/Mach-O/Load Commands.swift:36-130](), [logger/Logger.swift:16-150](), [ellekit/Languages/C/Slide.swift:20-30]()

For more detailed information about specific utility subsystems, refer to:
- [Mach-O Utilities](#5.1)
- [Logging System](#5.2)
- [Safe Mode](#5.3)

---

# Page: Mach-O Utilities

# Mach-O Utilities

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ellekit/Languages/C/Slide.swift](ellekit/Languages/C/Slide.swift)
- [ellekit/Mach-O/Image.swift](ellekit/Mach-O/Image.swift)
- [ellekit/Mach-O/Load Commands.swift](ellekit/Mach-O/Load Commands.swift)
- [ellekit/Mach-O/Symbols.swift](ellekit/Mach-O/Symbols.swift)
- [logger/Logger.swift](logger/Logger.swift)

</details>



## Purpose and Scope

The Mach-O Utilities module provides essential functionality for working with Mach-O binaries in ElleKit. These utilities enable symbol resolution, load command processing, image inspection, and ASLR slide calculation, which are fundamental operations required for function hooking and tweak injection. This document outlines the key components and functions of the Mach-O Utilities system.

For information about how these utilities are used in the broader hooking system, see [Function Hooking System](#2.1).

Sources: [ellekit/Mach-O/Image.swift:1-22](), [ellekit/Mach-O/Symbols.swift:1-151](), [ellekit/Mach-O/Load Commands.swift:1-130](), [ellekit/Languages/C/Slide.swift:1-30]()

## Core Components

The Mach-O Utilities system is comprised of several core components, each serving a specific purpose in the ElleKit framework:

### Mach-O Utilities Architecture

```mermaid
graph TD
    subgraph "Mach-O Utilities"
        A["Symbol Resolution"] 
        B["Load Command Processing"]
        C["Image Handling"]
        D["ASLR Slide Calculation"]
    end
    
    subgraph "Core Hooking System"
        E["Hook Function"]
    end
    
    A -->|"findSymbol()"| E
    B -->|"getLinkedPaths()/getLinkedBundleIDs()"| F["Tweak Filtering"]
    C -->|"openImage()"| A
    D -->|"slide(for:)"| E
    
    subgraph "Supporting Structures"
        G["fat_arch"]
        H["mach_header_64"]
        I["load_command"]
        J["nlist_64"]
        K["symtab_command"]
        L["segment_command_64"]
    end
    
    A --> G
    A --> H
    A --> J
    A --> K
    A --> L
    
    B --> G
    B --> H
    B --> I
```

Sources: [ellekit/Mach-O/Image.swift:1-22](), [ellekit/Mach-O/Symbols.swift:1-151](), [ellekit/Mach-O/Load Commands.swift:1-130](), [ellekit/Languages/C/Slide.swift:1-30]()

## Symbol Resolution

Symbol resolution is a critical functionality that enables ElleKit to locate function symbols within Mach-O binaries. The `findSymbol` function in [ellekit/Mach-O/Symbols.swift]() provides this capability.

### Symbol Resolution Process

```mermaid
flowchart TD
    A["Input: machHeaderPointer, symbolName"] --> B{"Check if Fat Binary"}
    B -->|"Yes"| C["Extract Correct Architecture Slice"]
    B -->|"No"| D["Parse mach_header_64"]
    C --> D
    D --> E["Locate LC_SYMTAB command"]
    E --> F["Calculate symtab and strtab offsets"]
    F --> G["Iterate through symbol table"]
    G --> H{"Symbol name matches?"}
    H -->|"No"| I["Continue to next symbol"]
    I --> G
    H -->|"Yes"| J{"Valid address?"}
    J -->|"No"| K["Throw noAddress error"]
    J -->|"Yes"| L["Return symbol address"]
    G -->|"End of symbols"| M["Throw noSymbol error"]
```

Key aspects of the symbol resolution process:

1. **Fat Binary Handling**: Detects if the binary is a fat binary (contains multiple architectures) and extracts the appropriate slice for the current architecture [ellekit/Mach-O/Symbols.swift:26-49]().

2. **Symbol Table Navigation**: Locates the symtab command and calculates the string table and symbol table offsets [ellekit/Mach-O/Symbols.swift:58-109]().

3. **Symbol Matching**: Iterates through the symbol table, comparing each symbol name with the requested one [ellekit/Mach-O/Symbols.swift:119-148]().

4. **Address Calculation**: Returns the appropriate memory address when a match is found, taking into account the ASLR slide [ellekit/Mach-O/Symbols.swift:141-147]().

Sources: [ellekit/Mach-O/Symbols.swift:19-151]()

## Load Command Processing

Load command processing utilities help extract information about a binary's dependencies and other metadata from its Mach-O headers. ElleKit provides two main functions for this purpose:

1. `getLinkedPaths`: Extracts paths of all linked dylibs from a binary
2. `getLinkedBundleIDs`: Retrieves bundle IDs of linked frameworks

### Load Command Extraction Flow

```mermaid
flowchart TD
    A["Input: file path"] --> B["Open file handle"]
    B --> C["Read mach_header_64"]
    C --> D{"Is Fat Binary?"}
    D -->|"Yes"| E["Find appropriate architecture slice"]
    D -->|"No"| F["Process load commands directly"]
    E --> F
    F --> G["Iterate through load commands"]
    G --> H{"Command is LC_LOAD_DYLIB?"}
    H -->|"No"| I["Skip to next command"]
    I --> G
    H -->|"Yes"| J["Extract dylib path from command"]
    J --> K["Add path to result array"]
    K --> G
    G -->|"End of commands"| L["Return paths array"]
    M["getLinkedBundleIDs()"] --> A
    L --> N["Filter for .framework paths"]
    N --> O["Extract bundle IDs"]
    O --> P["Return bundle IDs array"]
```

Key functionality:

1. **File Parsing**: Opens and reads the target file, handling fat binaries appropriately [ellekit/Mach-O/Load Commands.swift:36-74]().

2. **Load Command Iteration**: Iterates through load commands to find LC_LOAD_DYLIB commands [ellekit/Mach-O/Load Commands.swift:83-112]().

3. **Path Extraction**: Extracts the path strings from dylib commands [ellekit/Mach-O/Load Commands.swift:91-108]().

4. **Bundle ID Resolution**: Converts framework paths to bundle IDs [ellekit/Mach-O/Load Commands.swift:117-129]().

Sources: [ellekit/Mach-O/Load Commands.swift:36-130]()

## Image Handling

The Image handling component provides a simple but essential function for locating and accessing Mach-O images in memory:

```swift
public func openImage(image path: String) throws -> UnsafePointer<mach_header>?
```

This function searches through loaded dylibs using dyld APIs to find one matching the given path and returns its mach_header pointer.

| Function | Purpose | Return Value |
|----------|---------|--------------|
| openImage(image:) | Locate a loaded image by path | Pointer to mach_header |

Sources: [ellekit/Mach-O/Image.swift:8-22]()

## ASLR Slide Calculation

Address Space Layout Randomization (ASLR) causes binaries to be loaded at different addresses each time. ElleKit provides utilities to calculate the "slide" value for adjusting addresses:

```swift
public func slide(for target: String) -> Int?
```

This function finds the ASLR slide for a specified image, which can then be used to adjust function addresses. It's integrated with the hooking system via:

```swift
public func hook(_ target: UnsafeMutableRawPointer, _ replacement: UnsafeMutableRawPointer, in image: String) -> UnsafeMutableRawPointer?
```

This function applies the slide value before hooking a function, ensuring that the correct address is targeted despite ASLR.

### Slide Calculation Process

```mermaid
flowchart LR
    A["Input: image name"] --> B["Iterate through loaded images"]
    B --> C{"Image name matches?"}
    C -->|"No"| D["Continue to next image"]
    D --> B
    C -->|"Yes"| E["Return ASLR slide value"]
    B -->|"No matches"| F["Return nil"]
    
    G["hook(target, replacement, in: image)"] --> H{"Get slide for image"}
    H -->|"Success"| I["Adjust target address"]
    H -->|"Failure"| J["Use original address"]
    I --> K["Call standard hook function"]
    J --> K
```

Sources: [ellekit/Languages/C/Slide.swift:8-30]()

## Integration with Hooking System

The Mach-O Utilities are essential components of ElleKit's function hooking system. They provide the necessary infrastructure for:

1. **Finding Function Symbols**: Symbol resolution utilities locate function addresses that need to be hooked.

2. **ASLR Adjustment**: Slide calculation ensures hooks work correctly despite address randomization.

3. **Dependency Analysis**: Load command processing helps understand binary dependencies, which is useful for tweak filtering.

```mermaid
graph TD
    subgraph "Function Hooking Flow"
        A["Identify Target Function"]
        B["Find Symbol Address"]
        C["Apply ASLR Slide"]
        D["Install Hook"]
    end
    
    subgraph "Mach-O Utilities"
        E["findSymbol()"]
        F["slide(for:)"]
        G["openImage()"]
        H["getLinkedPaths()"]
    end
    
    A --> G
    G --> E
    E --> B
    B --> F
    F --> C
    C --> D
    
    subgraph "Tweak Filtering"
        I["Analyze App Dependencies"]
        J["Decide Whether to Load Tweak"]
    end
    
    H --> I
    I --> J
```

Sources: [ellekit/Mach-O/Symbols.swift:19-151](), [ellekit/Languages/C/Slide.swift:8-30](), [ellekit/Mach-O/Load Commands.swift:36-130](), [ellekit/Mach-O/Image.swift:8-22]()

## Error Handling

The Mach-O Utilities use Swift's error handling system with custom error types to provide informative errors when operations fail:

| Error Type | Error Cases | Meaning |
|------------|-------------|---------|
| SymbolErr | .noSymbol | Symbol not found in binary |
| | .noAddress | Symbol found but has no valid address |
| | .badCachePath | Invalid dyld cache path |
| LinkPathError | .badMachO | Invalid Mach-O format |
| | .badPath | File path could not be opened |

This structured error handling allows calling code to handle different failure scenarios appropriately.

Sources: [ellekit/Mach-O/Symbols.swift:12-16](), [ellekit/Mach-O/Load Commands.swift:11-14]()

## Conclusion

The Mach-O Utilities module provides a foundational layer of functionality for ElleKit's hooking and tweak injection system. By abstracting the complexities of Mach-O binary parsing and manipulation, these utilities enable the rest of the system to focus on higher-level concerns like hook installation and tweak management.

---

# Page: Logging System

# Logging System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ellekit/Languages/C/Slide.swift](ellekit/Languages/C/Slide.swift)
- [ellekit/Mach-O/Image.swift](ellekit/Mach-O/Image.swift)
- [ellekit/Mach-O/Load Commands.swift](ellekit/Mach-O/Load Commands.swift)
- [ellekit/Mach-O/Symbols.swift](ellekit/Mach-O/Symbols.swift)
- [logger/Logger.swift](logger/Logger.swift)

</details>



The ElleKit Logging System provides comprehensive logging capabilities throughout the framework, offering flexible options for debugging and tracing code execution. This system supports both console output and file-based logging with configurable formatting options.

## Architecture Overview

The ElleKit logging system consists of multiple logging functions with different capabilities and outputs. It supports both the Apple unified logging system (os.log) for modern platforms and file-based logging for persistent debugging.

```mermaid
flowchart TD
    subgraph "Logging Entry Points"
        print["print() Override"]
        dprint["dprint()"]
        tprint["tprint()"]
    end

    subgraph "Core Implementation"
        log["log() Function"]
        textLog["TextLog Class"]
    end

    subgraph "Output Destinations"
        osLog["Apple Logger (os.log)"]
        fileLog["Log File"]
    end

    print --> log
    dprint --> log
    tprint --> textLog
    log --> osLog
    textLog --> fileLog

    classDef node font-family:monospace
```

Sources: [logger/Logger.swift:16-28](), [logger/Logger.swift:30-66](), [logger/Logger.swift:68-91](), [logger/Logger.swift:98-126](), [logger/Logger.swift:132-151]()

## Logging Components

### OS Logger

For platforms running iOS 14+, tvOS 14+, watchOS 8+, or macOS 11+, ElleKit uses Apple's unified logging system through the `Logger` class. This provides integration with system logging tools like Console.app.

```swift
@available(iOS 14.0, tvOS 14.0, watchOS 8.0, macOS 11.0, *)
public let logger = Logger(subsystem: "red.charlotte.ellekit", category: "all")
```

Sources: [logger/Logger.swift:13-14]()

### Text File Logger

The `TextLog` struct provides file-based logging capabilities, writing log messages to a text file. This is particularly useful for debug scenarios where console access may be limited.

```mermaid
flowchart LR
    A["TextLog.write()"] --> B{"enableLogging?"}
    B -->|Yes| C{"Platform Check"}
    B -->|No| D["Return (No Logging)"]
    
    C -->|iOS| E{"rootless?"}
    C -->|macOS| F["Log to /Users/charlotte/log.txt"]
    
    E -->|Yes| G["Log to /var/jb/var/mobile/log.txt"]
    E -->|No| H["Log to /private/var/mobile/log.txt"]
    
    G & H & F --> I["Append to existing log\nor create new file"]
```

The file-based logger is configurable with an opt-in approach. Logging is only enabled when a specific flag file exists:

- iOS: `/private/var/mobile/.ekenablelogging`
- macOS: `/Library/TweakInject/.ekenablelogging`

Sources: [logger/Logger.swift:30-66]()

## Logging Functions

ElleKit provides several logging functions to accommodate different use cases:

| Function | Purpose | Output | Source Information | Platform Support |
|----------|---------|--------|-------------------|-----------------|
| `print()` | Overrides standard print | Console (os.log) | Includes file/line | Debug builds |
| `dprint()` | Debug printing | Console (os.log) | Includes file/line | Debug builds |
| `tprint()` | Text file printing | File only | Includes file/line | All builds |

### dprint Function

The `dprint` function provides debug logging with file and line information included in the output:

```swift
dprint("This is a debug message") // Output: [FileName:42] This is a debug message
```

Sources: [logger/Logger.swift:16-28]()

### tprint Function

The `tprint` function writes logs exclusively to a text file, making it useful for collecting logs over time:

```swift
tprint("This message goes to the log file") // Written to log.txt
```

Sources: [logger/Logger.swift:68-91]()

### print Overrides

ElleKit overrides the standard `print` function to route output through its logging system:

```mermaid
flowchart TD
    A["print() Call"] --> B{"Argument Count"}
    B -->|Multiple Items| C["print(_:file:_:line:separator:)"]
    B -->|Single Item| D["print(_:file:line:)"]
    C & D --> E["log()"]
    E --> F["Format Output with File/Line"]
    F --> G{"OS Version Check"}
    G -->|iOS 14+, macOS 11+| H["logger.log()"]
    G -->|Older OS| I["No Output in Release"]
```

Sources: [logger/Logger.swift:98-126](), [logger/Logger.swift:132-151]()

## Configuration Options

The logging system has several configuration options defined at the top of the Logger.swift file:

```swift
private let ENABLE_LINE_LOGGING: Bool = true
private let ENABLE_FILE_EXTENSION_LOGGING: Bool = false
```

These options control:
- Whether to include line numbers in log messages
- Whether to include the file extension in the source file name

Additionally, file-based logging can be toggled by creating or removing the `.ekenablelogging` file in the appropriate location.

Sources: [logger/Logger.swift:10-11](), [logger/Logger.swift:37-43]()

## Implementation Details

### Log Message Formatting

The core `log` function handles the formatting of messages:

1. Converts input objects to strings
2. Provides special handling for class instances and Data objects
3. Formats with file and line information
4. Routes to the appropriate output destination

```mermaid
flowchart TD
    A["log() Function"] --> B["Format Items with Separator"]
    B --> C["Add File/Line Prefix"]
    C --> D{"DEBUG Build?"}
    D -->|Yes| E{"OS Version Check"}
    D -->|No| F["No Output"]
    E -->|iOS 14+, macOS 11+| G["logger.log()"]
    E -->|Older OS| H["No Output"]
```

Sources: [logger/Logger.swift:132-151]()

### Special Cases

The logger includes logic to avoid recursive logging by checking for the `logd` process:

```swift
var islogd: Bool = {
    ProcessInfo.processInfo.processName.contains("logd")
}()
```

When logging from within the system logging process itself, the output is suppressed to prevent potential infinite loops.

Sources: [logger/Logger.swift:128-130]()

## Usage Guidelines

The ElleKit logging system is designed to be used throughout the codebase for debugging and informational purposes. Here are some guidelines for effective use:

1. Use `dprint` for temporary debugging that will appear in the console
2. Use `tprint` for persistent logs that need to be collected from a device
3. Use the standard `print` function for general-purpose logging (it's automatically redirected)

For sensitive debugging where logs need to be collected from end-user devices, enable file logging by creating the `.ekenablelogging` file in the appropriate location.

Sources: [logger/Logger.swift:16-28](), [logger/Logger.swift:68-91](), [logger/Logger.swift:98-126]()

---

# Page: Safe Mode

# Safe Mode

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ellekit.xcodeproj/xcshareddata/xcschemes/ellekit.xcscheme](ellekit.xcodeproj/xcshareddata/xcschemes/ellekit.xcscheme)
- [ellekit.xcodeproj/xcshareddata/xcschemes/ptrauth-shim.xcscheme](ellekit.xcodeproj/xcshareddata/xcschemes/ptrauth-shim.xcscheme)
- [ellekit.xcodeproj/xcshareddata/xcschemes/safemode.xcscheme](ellekit.xcodeproj/xcshareddata/xcschemes/safemode.xcscheme)

</details>



## Purpose and Scope

This document describes ElleKit's Safe Mode functionality, which serves as a critical safety feature designed to protect the system from unstable or malfunctioning tweaks. Safe Mode provides a fallback environment where injection of tweaks is temporarily disabled, allowing users to troubleshoot and resolve issues caused by problematic extensions. For information about the exception handling system that supports Safe Mode, see [Exception Handling](#2.3).

## Overview

Safe Mode in ElleKit is a recovery mechanism that automatically activates when the system detects serious issues with tweak injection. It ensures system stability by temporarily disabling tweak loading, preventing boot loops, and giving users the opportunity to remove problematic tweaks before resuming normal operation.

```mermaid
flowchart TD
    A["System Boot/Operation"] -->|"Crash/Exception detected"| B["Safe Mode Trigger"]
    B -->|"Set safe mode flag"| C["Safe Mode Activation"]
    C --> D["Disable Tweak Injection"]
    C --> E["Display Safe Mode UI"]
    E -->|"User removes problematic tweaks"| F["Safe Mode Exit"]
    F -->|"Reset safe mode flag"| G["Normal System Operation"]
    G -->|"Crashes persist"| B
```

Sources: ellekit.xcodeproj/xcshareddata/xcschemes/safemode.xcscheme

## Safe Mode Triggering Mechanisms

ElleKit's Safe Mode can be activated through several mechanisms:

1. **Crash Detection**: When an application crashes repeatedly due to a tweak
2. **Exception Monitoring**: When unhandled exceptions occur during tweak execution
3. **Manual Activation**: User-initiated activation through specific key combinations or commands
4. **Boot Protection**: Automatic activation during boot if previous boot attempts failed

The Safe Mode detection system works closely with the Exception Handler component to identify when tweaks are causing system instability.

```mermaid
flowchart TD
    subgraph "Normal Operation"
        A1["Process Start"] --> A2["pspawn.dylib Monitors"]
        A2 --> A3["Tweak Injection"] 
        A3 --> A4["Exception Detected?"]
        A4 -->|"No"| A5["Continue Normal Operation"]
        A4 -->|"Yes"| B1
    end
    
    subgraph "Safe Mode Activation"
        B1["Crash/Exception Counter"] --> B2["Threshold Exceeded?"]
        B2 -->|"No"| A3
        B2 -->|"Yes"| B3["Write Safe Mode Flag"]
        B3 --> B4["Restart SpringBoard"]
    end
    
    subgraph "Safe Mode Operation"
        C1["Process Start"] --> C2["pspawn.dylib Checks Safe Mode Flag"]
        C2 -->|"Flag Found"| C3["Skip Tweak Injection"]
        C3 --> C4["Launch Safe Mode UI"]
        C4 --> C5["User Troubleshooting"]
        C5 -->|"Issue Fixed"| C6["Reset Safe Mode Flag"]
        C6 --> C7["Restart System"]
    end
```

Sources: ellekit.xcodeproj/xcshareddata/xcschemes/safemode.xcscheme

## Implementation Architecture

The Safe Mode system consists of several interconnected components that work together to provide system protection:

1. **safemode executable**: A standalone application that provides the Safe Mode interface
2. **launchd integration**: Safe Mode detection hooks in the process spawning system
3. **Persistent state management**: Safe Mode flags stored in NVRAM or the filesystem
4. **Exception handler integration**: Detection of crashes and exceptions

```mermaid
graph TD
    subgraph "Safe Mode Components"
        SafeModeExe["safemode executable"]
        SafeModeFlag["Safe Mode Flag File"]
        SafeModeUI["Safe Mode UI"]
    end
    
    subgraph "ElleKit Injection System"
        Pspawn["pspawn.dylib"]
        Injector["libinjector.dylib"]
        ExHandler["Exception Handler"]
    end
    
    subgraph "System Integration"
        LaunchdHook["launchd Hook"]
        SpringBoard["SpringBoard"]
    end
    
    ExHandler -->|"Detects crashes"| SafeModeFlag
    Pspawn -->|"Checks flag"| SafeModeFlag
    Pspawn -->|"Skips injection if flag exists"| Injector
    LaunchdHook -->|"Monitors processes"| Pspawn
    SafeModeFlag -->|"Triggers"| SafeModeExe
    SafeModeExe -->|"Displays"| SafeModeUI
    SafeModeUI -->|"Interacts with"| SpringBoard
```

Sources: ellekit.xcodeproj/xcshareddata/xcschemes/safemode.xcscheme

## Safe Mode User Interface

When Safe Mode is activated, ElleKit launches the `safemode` executable that provides a user interface allowing users to:

1. View information about why Safe Mode was activated
2. Access options for disabling or removing problematic tweaks
3. Restart the device to exit Safe Mode once issues are resolved
4. Temporarily stay in Safe Mode for troubleshooting

The UI is designed to be accessible even when the system is in a compromised state, ensuring users can recover their device without requiring a complete restore.

## Technical Implementation Details

The Safe Mode implementation involves several technical components:

1. **Flag Mechanism**: Safe Mode uses persistent flags to indicate its state
2. **Process Monitoring**: The `pspawn.dylib` component checks for the Safe Mode flag before injecting tweaks
3. **Crash Detection**: Exception handlers monitor for crashes and can trigger Safe Mode
4. **Root Access**: The Safe Mode executable runs as root to ensure it has the necessary permissions

```mermaid
sequenceDiagram
    participant "launchd" as L
    participant "pspawn.dylib" as P
    participant "SafeMode Flag" as F
    participant "libinjector.dylib" as I
    participant "safemode executable" as S
    participant "User" as U

    Note over L,P: Normal Process Spawning
    L->>P: Process Creation Request
    P->>F: Check Safe Mode Flag
    
    alt Safe Mode Active
        F->>P: Flag Present
        P->>L: Continue Without Injection
        Note over P,I: Tweaks Not Loaded
        P->>S: Ensure SafeMode UI Running
        S->>U: Display Safe Mode Interface
        U->>S: Troubleshoot & Fix Issues
        U->>S: Request Exit Safe Mode
        S->>F: Remove Safe Mode Flag
        S->>L: Request Restart
    else Normal Mode
        F->>P: No Flag Present
        P->>I: Request Tweak Injection
        I->>P: Load Tweaks
        P->>L: Continue With Tweaks
        Note over P,I: Tweaks Loaded Normally
    end
```

Sources: ellekit.xcodeproj/xcshareddata/xcschemes/safemode.xcscheme

## Safe Mode Interaction with Other Components

Safe Mode is integrated with several other components of the ElleKit system:

### Exception Handler Integration

The exception handler monitors for crashes and can trigger Safe Mode when repeated issues are detected.

### Process Spawn Integration

The `pspawn.dylib` component checks the Safe Mode flag before injecting tweaks, ensuring that when Safe Mode is active, tweaks are not loaded.

### Loader Integration

The ElleKit Loader respects the Safe Mode state and adjusts its behavior accordingly to ensure system stability.

### SpringBoard Integration

Safe Mode communicates with SpringBoard to display notifications and UI elements indicating that the system is in Safe Mode.

## Recovery From Safe Mode

Users can exit Safe Mode through several methods:

1. **UI Option**: Using the Safe Mode UI to exit after fixing issues
2. **Manual Flag Removal**: Advanced users can manually remove the Safe Mode flag
3. **Boot Options**: Some jailbreaks provide boot options to exit Safe Mode
4. **Jailbreak Re-application**: Reapplying the jailbreak often resets Safe Mode

It's important to note that exiting Safe Mode without addressing the underlying issue will likely cause the system to re-enter Safe Mode if the problematic tweak is still active.

## Best Practices for Developers

For tweak developers, ElleKit's Safe Mode provides important considerations:

1. **Proper Exception Handling**: Implement robust error handling in tweaks
2. **Crash Reporting**: Add crash reporting to identify issues quickly
3. **Safe Mode Detection**: Check for Safe Mode before performing critical operations
4. **Graceful Degradation**: Design tweaks to fail safely when possible

By following these practices, developers can minimize the likelihood of their tweaks causing the system to enter Safe Mode.

## Conclusion

ElleKit's Safe Mode is a critical safety feature that protects users from unstable tweaks by providing a fallback environment where tweaks are disabled. It works through a combination of crash detection, flag management, and user interface components to ensure that even when problems occur, users can recover their system without requiring advanced technical knowledge or a complete device restore.