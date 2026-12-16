<!-- source: DeepWiki mcp.deepwiki.com · repo ax/apk.sh · page 1 Overview · fetched 2026-11-16 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [apk.sh](apk.sh)

</details>



apk.sh is a command-line utility designed for Android APK (Android Package Kit) manipulation. It automates common tasks in Android application reverse engineering and modification by orchestrating external tools like apktool, apksigner, and adb. For detailed command references, see [Command Reference](#2).

## Purpose and Scope

This document provides a high-level overview of the apk.sh tool's architecture, components, and workflows. It covers the script's main functionality, dependencies, and execution flow to help developers understand how the system operates.

The primary capabilities of apk.sh include:
- Pulling APKs from Android devices
- Decompiling APKs to human-readable format
- Adding instrumentation (Frida Gadget) to APKs
- Rebuilding and signing modified APKs
- Handling split APKs (App Bundles)
- Renaming package identifiers

Sources: [apk.sh:8-39](), [README.md:1-17]()

## System Architecture

### Command Flow Diagram

```mermaid
flowchart TD
    A["apk.sh CLI"] --> B["Command Parser"]
    
    B --> C["pull"]
    B --> D["decode"]
    B --> E["build"]
    B --> F["patch"]
    B --> G["rename"]
    B --> H["sign"]
    
    C --> I["apk_pull()"]
    D --> J["apk_decode()"]
    E --> K["apk_build()"]
    F --> L["apk_patch()"]
    G --> M["apk_rename()"]
    H --> N["apk_sign()"]
    
    I --> O["APK Extraction & Combination"]
    J --> P["APK Disassembly"]
    K --> Q["APK Assembly"]
    L --> R["Frida Gadget Injection"]
    M --> S["Package Name Modification"]
    N --> T["APK Signing & Alignment"]
    
    Q --> N
    R --> K
    S --> K
```

Sources: [apk.sh:42-44](), [apk.sh:655-865]()

### Dependencies and Tool Management

The script manages several external dependencies required for APK manipulation:

```mermaid
flowchart TD
    A["apk.sh"] --> B["check_apk_tools()"]
    A --> C["check_dexpatch()"]
    
    B --> D["apktool"]
    B --> E["apksigner"]
    B --> F["zipalign"]
    B --> G["aapt"]
    B --> H["adb"]
    
    C --> I["dexpatch"]
    
    D --> J["APK Decompilation/Recompilation"]
    E --> K["APK Signing"]
    F --> L["APK Optimization"]
    G --> M["APK Resource Handling"]
    H --> N["Device Communication"]
    I --> O["Direct DEX Modification"]
    
    subgraph "Auto-installed if missing"
    D
    E
    F
    G
    H
    I
    end
```

Sources: [apk.sh:46-192]()

## Core Operations

### APK Pulling and Split APK Handling

```mermaid
flowchart TD
    A["apk_pull()"] --> B{"Is Split APK?"}
    B -->|"No"| C["Pull Single APK\nUsing ADB"]
    B -->|"Yes"| D["Create Directory\nfor Split APKs"]
    
    D --> E["Pull All Split APKs"]
    E --> F["Decode All Split APKs"]
    F --> G["Copy Files from\nSplit APKs to Base"]
    G --> H["Fix Resource IDs"]
    H --> I["Disable APK Splitting\nin Manifest"]
    I --> J["Build Combined APK"]
    
    C --> K["Return APK Path"]
    J --> K
```

The pull functionality extracts APK files from connected Android devices using ADB. It has specialized handling for split APKs (App Bundles), which are combined into a single APK for further processing.

Sources: [apk.sh:512-633](), [README.md:27-30]()

### APK Patching Process

```mermaid
flowchart TD
    A["apk_patch()"] --> B["Download Frida Gadget\nif Needed"]
    B --> C{"NO_DIS Flag Set?"}
    
    C -->|"Yes"| D["Use Direct\nBytecode Patching"]
    C -->|"No"| E["Decode APK\nwith apktool"]
    
    D --> F["Search for Target\nActivity in DEX Files"]
    F --> G["Patch DEX Using\nDEXpatch"]
    
    E --> H["Add Frida Gadget .so File"]
    H --> I["Find Main Activity\nin Smali Code"]
    I --> J["Patch Smali to\nLoad Frida Gadget"]
    
    G --> K{"NO_RES Flag\nNot Set?"}
    J --> K
    
    K -->|"Yes"| L["Add Internet Permission\nto Manifest"]
    K -->|"No"| M["Skip Manifest\nModification"]
    
    L --> N["Build Patched APK"]
    M --> N
    N --> O["Sign APK"]
```

The patch functionality injects Frida Gadget into an APK for dynamic instrumentation. It supports two methods:
1. Standard mode: Disassembles the APK and modifies smali code
2. Direct mode: Uses DEXpatch to modify DEX files without disassembly

Sources: [apk.sh:276-509](), [README.md:33-39]()

### Build and Sign Process

```mermaid
flowchart TD
    A["apk_build()"] --> B["Run apktool build"]
    B --> C["Call apk_sign()"]
    
    C --> D["Align APK with zipalign"]
    D --> E{"Keystore Exists?"}
    
    E -->|"No"| F["Generate New Keystore"]
    E -->|"Yes"| G["Use Existing Keystore"]
    
    F --> H["Sign APK with apksigner"]
    G --> H
```

The build and sign process rebuilds a modified APK directory and ensures the resulting APK is properly aligned and signed for installation on Android devices.

Sources: [apk.sh:221-273]()

## Command Interface

apk.sh exposes the following subcommands through its command-line interface:

| Command | Function | Purpose |
|---------|----------|---------|
| `pull` | `apk_pull()` | Extract APK from device |
| `decode` | `apk_decode()` | Disassemble APK to readable format |
| `build` | `apk_build()` | Rebuild APK from modified files |
| `patch` | `apk_patch()` | Inject Frida Gadget for instrumentation |
| `rename` | `apk_rename()` | Change package identifier |
| `sign` | `apk_sign()` | Sign and align APK for installation |

Common flags across commands:
- `-n, --net`: Add permissive network security configuration
- `-r, --no-res`: Skip resource decoding/processing
- `-s, --no-src`: Skip source code disassembly (DEX to smali)
- `-a, --arch <arch>`: Specify target architecture (for patching)
- `-g, --gadget-conf <json_file>`: Provide Frida Gadget configuration

Sources: [apk.sh:8-39](), [README.md:131-156]()

## Key Workflows

### Basic Usage Workflow

```mermaid
flowchart LR
    A["Android Device"] <--> B["apk.sh pull"]
    B --> C["APK File"]
    C --> D["apk.sh decode"]
    D --> E["Decoded APK Directory"]
    E -->|"Make Modifications"| F["Modified APK Directory"]
    F --> G["apk.sh build"]
    G --> H["Rebuilt APK"]
    H --> I["Android Device"]
```

### Instrumentation Workflow

```mermaid
flowchart LR
    A["APK File"] --> B["apk.sh patch --arch arm"]
    B --> C["Patched APK with Frida Gadget"]
    C --> D["Android Device"]
    D <--> E["Frida Client\n(frida, frida-trace)"]
```

Sources: [README.md:19-25](), [README.md:33-39]()

## Implementation Details

The script is organized into several functional sections:

1. **Initialization**: Sets up environment and variables
   ```
   APK_SH_HOME="${HOME}/.apk.sh"
   ```

2. **Dependency Management**: Functions to check for and install required tools
   ```
   check_apk_tools()
   check_dexpatch()
   install_cmdlinetools()
   install_buildtools()
   ```

3. **Core Operations**: Functions implementing the main operations
   ```
   apk_decode()
   apk_build()
   apk_sign()
   apk_patch()
   apk_pull()
   apk_rename()
   ```

4. **Command Parsing**: Logic that processes command-line arguments and dispatches to appropriate functions

Sources: [apk.sh:42-192](), [apk.sh:212-654](), [apk.sh:656-865]()

## Challenges and Solutions

1. **Split APK Handling**: Modern Android apps are often distributed as App Bundles (split APKs), which are combined using a sophisticated process:
   - Resource ID resolution
   - Manifest merging
   - Deactivation of split APK requirements

2. **Instrumentation Without Decompilation**: The `--no-src` flag enables direct DEX modification without decompiling/recompiling, which prevents potential errors during the rebuild process.

3. **Network Security Configuration**: The `-n` flag adds a permissive network security configuration, which is useful for intercepting HTTPS traffic during analysis.

Sources: [apk.sh:512-623](), [apk.sh:366-383](), [README.md:9-10]()

For more detailed information about specific commands, see the Command Reference section [Command Reference](#2) or explore advanced usage techniques in [Advanced Usage](#3).

---

