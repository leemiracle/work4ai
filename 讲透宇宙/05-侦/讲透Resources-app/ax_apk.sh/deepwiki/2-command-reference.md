<!-- source: DeepWiki mcp.deepwiki.com · repo ax/apk.sh · page 2 Command Reference · fetched 2026-11-16 -->

# Command Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [apk.sh](apk.sh)

</details>



## Purpose and Scope

This document provides a comprehensive reference for all commands available in the apk.sh tool. It covers command syntax, available flags, and usage patterns for manipulating Android APK files. For specific details about individual commands, see their dedicated pages ([Pull Command](#2.1), [Decode Command](#2.2), [Build Command](#2.3), [Patch Command](#2.4), and [Rename Command](#2.5)). For advanced usage scenarios, refer to the [Advanced Usage](#3) section.

## Command Structure and Syntax

apk.sh follows a subcommand pattern where the main script (`apk.sh`) is invoked with a specific operation as the first argument, followed by required parameters and optional flags.

### Basic Syntax Pattern

```
apk.sh [SUBCOMMAND] [APK FILE|APK DIR|PKG NAME] [FLAGS]
```

### Command Hierarchy

```mermaid
flowchart TD
    A["apk.sh"]
    B["pull"]
    C["decode"]
    D["build"]
    E["patch"]
    F["rename"]
    G["sign"]
    
    A --> B
    A --> C
    A --> D
    A --> E
    A --> F
    A --> G
    
    B --> B1["Extract APK from device"]
    C --> C1["Convert APK to readable format"]
    D --> D1["Rebuild modified APK"]
    E --> E1["Inject Frida Gadget"]
    F --> F1["Change package name"]
    G --> G1["Sign & align APK"]
```

Sources: [apk.sh:9-23](), [apk.sh:856-864]()

## Available Commands

The following table provides a summary of all available commands:

| Command | Description | Required Arguments | Common Flags |
|---------|-------------|-------------------|-------------|
| `pull` | Pull an APK from a connected device or emulator | Package name | `-n, --net` |
| `decode` | Decode/disassemble an APK file | APK file path | `-r, --no-res`, `-s, --no-src`, `--only-main-classes` |
| `build` | Rebuild an APK from a decoded directory | APK directory | `-n, --net` |
| `patch` | Patch an APK with Frida Gadget | APK file path | `-a, --arch`, `-g, --gadget-conf`, `-n, --net`, `-r, --no-res`, `-s, --no-src` |
| `rename` | Change the package name of an APK | APK file path, New package name | `-n, --net` |
| `sign` | Sign an APK | APK file path | none |

Sources: [apk.sh:16-21](), [apk.sh:24-39]()

## Common Flags

The following flags can be used with multiple commands:

### Network Security Configuration Flag

```
-n, --net
```
Adds a permissive network security configuration to the APK during building. This can be used with the `patch`, `pull`, `build`, and `rename` commands.

### Resource Processing Flags

```
-r, --no-res
```
Skips resource decoding when using the `decode` or `patch` commands, equivalent to the apktool `-r` option.

```
-s, --no-src
```
Skips dex disassembly when using the `decode` or `patch` commands, equivalent to the apktool `-s` option. When used with the `patch` command, it enables direct bytecode manipulation without full disassembly.

```
--only-main-classes
```
Only disassembles the main dex classes when decoding, equivalent to apktool's `--only-main-classes` option.

Sources: [apk.sh:29-38](), [README.md:147-155]()

## Command Dependencies and Relationships

```mermaid
flowchart TD
    A["apk_pull()"]
    B["apk_decode()"]
    C["apk_build()"]
    D["apk_patch()"]
    E["apk_rename()"]
    F["apk_sign()"]
    
    A -.-> B
    A -.-> C
    D --> B
    D --> C
    E --> B
    E --> C
    C --> F
    
    A --> A1["ADB tools"]
    B --> B1["apktool"]
    C --> C1["apktool"]
    D --> D1["Frida gadget"]
    D -.-> D2["DEXPatch"]
    F --> F1["zipalign"]
    F --> F2["apksigner"]
    
    subgraph "Core Functions"
        B
        C
        F
    end
    
    subgraph "Complex Operations"
        A
        D
        E
    end
```

Sources: [apk.sh:221-273](), [apk.sh:275-510](), [apk.sh:512-634](), [apk.sh:636-654]()

## Command Execution Logic

### Command Execution Flow

When you run a command in apk.sh, the script follows this general process:

1. Checks dependencies and required tools
2. Validates command arguments
3. Executes appropriate internal function
4. Performs additional processing based on flags
5. Outputs result (usually a modified APK file)

```mermaid
sequenceDiagram
    participant User
    participant apksh as "apk.sh"
    participant deps as "Dependency Checker"
    participant cmd as "Command Functions"
    participant tools as "External Tools"
    
    User->>apksh: Run command
    apksh->>deps: Check dependencies
    deps->>apksh: Dependencies OK
    apksh->>cmd: Execute command function
    cmd->>tools: Use apktool/adb/etc.
    tools->>cmd: Tool output
    cmd->>apksh: Command result
    apksh->>User: Output/modified APK
```

Sources: [apk.sh:137-193](), [apk.sh:202-219]()

## Command Examples

### Pull Command

Extract an APK from a connected device:
```
apk.sh pull com.example.app
```

Extract an APK and add network security configuration:
```
apk.sh pull com.example.app --net
```

Sources: [apk.sh:512-634](), [README.md:27-31]()

### Decode Command

Disassemble an APK:
```
apk.sh decode example.apk
```

Disassemble without resource decoding:
```
apk.sh decode example.apk --no-res
```

Disassemble only main classes:
```
apk.sh decode example.apk --only-main-classes
```

Sources: [apk.sh:221-229](), [README.md:22]()

### Build Command

Rebuild a modified APK:
```
apk.sh build example_dir
```

Rebuild with permissive network security:
```
apk.sh build example_dir --net
```

Sources: [apk.sh:231-248](), [README.md:24]()

### Patch Command

Patch an APK to inject Frida Gadget:
```
apk.sh patch example.apk --arch arm
```

Patch with custom Frida Gadget configuration:
```
apk.sh patch example.apk --arch arm --gadget-conf config.json
```

Patch using direct bytecode manipulation:
```
apk.sh patch example.apk --arch arm --no-src
```

Sources: [apk.sh:275-510](), [README.md:34-42]()

### Rename Command

Change the package name of an APK:
```
apk.sh rename example.apk com.new.package.name
```

Sources: [apk.sh:636-654]()

### Sign Command

Sign an APK:
```
apk.sh sign example.apk
```

Sources: [apk.sh:250-273]()

## APK Processing Architecture

The following diagram shows the architectural relationships between the key processes in APK manipulation:

```mermaid
flowchart TD
    A["APK file"] --> B["Decode"]
    B --> C["Decoded APK directory"]
    C --> D["Modify"]
    D --> E["Rebuild"]
    E --> F["Unsigned APK"]
    F --> G["Align & Sign"]
    G --> H["Signed APK"]
    
    I["Android device"] --> J["Pull APK"]
    J --> A
    
    K["Frida gadget"] --> L["Patch APK"]
    L --> A
    
    M["Package rename"] --> A
    
    subgraph "apk.sh functions"
        B <--> B1["apk_decode()"]
        E <--> E1["apk_build()"]
        G <--> G1["apk_sign()"]
        J <--> J1["apk_pull()"]
        L <--> L1["apk_patch()"]
        M <--> M1["apk_rename()"] 
    end
```

Sources: [apk.sh:221-654]()

## Dependency Management

apk.sh automatically checks for and attempts to install required tools when you run commands. The tool dependencies include:

- apktool: APK disassembly and rebuilding
- apksigner: APK signing
- zipalign: APK alignment
- aapt: Android Asset Packaging Tool
- adb: Android Debug Bridge (for device communication)
- unxz: Decompression utility
- dexpatch: DEX patching tool

Sources: [apk.sh:58-66](), [apk.sh:88-193]()

## Note on Advanced Usage

This page provides a general reference for all available commands. For detailed information about specific commands, features, or advanced usage scenarios, please refer to the dedicated pages:

- [Pull Command](#2.1) - For detailed information on retrieving APKs from devices
- [Decode Command](#2.2) - For APK disassembly options
- [Build Command](#2.3) - For rebuilding and customizing APKs
- [Patch Command](#2.4) - For Frida Gadget injection details
- [Rename Command](#2.5) - For package renaming details
- [Working with Split APKs](#3.1) - For handling app bundles
- [Frida Gadget Configuration](#3.2) - For customizing Frida instrumentation

---

