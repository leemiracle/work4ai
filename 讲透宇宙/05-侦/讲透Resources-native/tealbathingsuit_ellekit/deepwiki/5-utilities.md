<!-- source: DeepWiki mcp.deepwiki.com · repo tealbathingsuit/ellekit · page 5 Utilities · fetched 2026-11-16 -->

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

