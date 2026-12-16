# Page: Overview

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

# Page: Command Reference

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

# Page: Pull Command

# Pull Command

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [apk.sh](apk.sh)

</details>



## Purpose and Overview

The Pull Command is a core functionality of apk.sh that extracts APK files from connected Android devices or emulators. This command handles both standard single APKs and split APK bundles (app bundles). For split APKs, it performs the additional complex task of combining multiple APK components into a single, usable APK file that can be further analyzed or modified.

For information on modifying pulled APKs, see [Decode Command](#2.2), [Build Command](#2.3), or [Patch Command](#2.4).

Sources: [apk.sh:17-18](), [README.md:28-31]()

## Command Syntax

```
apk.sh pull [PKG NAME] [FLAGS]
```

### Parameters

- `PKG NAME`: The package name of the application to pull (e.g., `com.example.app`)

### Flags

- `-n, --net`: Add a permissive network security configuration when building the combined APK (for split APKs)

Sources: [apk.sh:10](), [apk.sh:29-30](), [README.md:147-151]()

## Workflow

### Pull Command Process Flow

```mermaid
flowchart TD
    A["apk.sh pull PKG_NAME"] --> B["Check if package exists on device"]
    B -->|"Package found"| C{"Is it a split APK?"}
    B -->|"Package not found"| X["Exit with error"]
    C -->|"No (single APK)"| D["Pull APK file using ADB"]
    C -->|"Yes (multiple APKs)"| E["Create directory for split APKs"]
    E --> F["Pull all split APKs into directory"]
    F --> G["Decode all split APKs"]
    G --> H["Copy files from split APKs to base APK"]
    H --> I["Fix resource identifiers"]
    I --> J["Disable APK splitting in manifest"]
    J --> K["Build combined APK"]
    D --> L["Done"]
    K --> L
```

Sources: [apk.sh:512-634]()

## Implementation Details

The Pull Command is implemented by the `apk_pull` function which performs the following steps:

1. Uses ADB to find the path(s) of the APK(s) for the given package
2. Determines if the application consists of a single APK or multiple split APKs
3. Handles the APK extraction differently based on this determination

### Standard APK Handling

For standard (non-split) APKs, the process is straightforward:

```mermaid
flowchart LR
    A["apk_pull function"] --> B["Get package path using ADB"]
    B --> C["Execute ADB pull command"]
    C --> D["APK file saved to current directory"]
```

The function executes a simple `adb pull` command to extract the APK file from the device to the current directory.

Sources: [apk.sh:626-633]()

### Split APK Handling

For split APKs (app bundles), the process is more complex and involves combining multiple APK components into a single APK:

```mermaid
flowchart TD
    A["Split APK Detection"] --> B["Create Directory (PACKAGE_split_apks)"]
    B --> C["Pull all split APKs using ADB"]
    C --> D["Decode each APK with apktool"]
    D --> E["Copy files from split APKs to base APK"]
    E --> F["Fix resource identifiers"]
    F --> G["Update AndroidManifest.xml"]
    G -->|"Set isSplitRequired=false"| H["Build combined APK"]
    G -->|"Set extractNativeLibs=true"| H
    H --> I["Sign APK with apk_sign"]
    I --> J["Final file.single.apk created"]
```

Sources: [apk.sh:524-625]()

## Key Technical Components

### Resource Identifier Fixing

One of the most complex aspects of handling split APKs is resolving the resource identifier conflicts. The script performs these steps:

1. Identifies all "APKTOOL_DUMMY" resource identifiers in the base APK
2. Finds the corresponding real names in the split APKs
3. Creates a replacement mapping file
4. Uses `sed` to replace all occurrences of dummy names with real names in XML files

This process ensures that the combined APK has consistent resource identifiers.

Sources: [apk.sh:578-602]()

### AndroidManifest Modifications

To ensure the combined APK works properly, the script modifies the AndroidManifest.xml with these changes:

1. Sets `android:isSplitRequired="false"` to disable APK splitting
2. Sets `com.android.vending.splits.required` to `false`
3. Sets `android:extractNativeLibs="true"` to ensure native libraries are properly extracted

These modifications ensure the combined APK can be installed and function correctly on a device.

Sources: [apk.sh:606-619]()

## Code Flow Sequence

The following diagram illustrates the sequence of function calls when executing the pull command:

```mermaid
sequenceDiagram
    participant User
    participant "apk.sh main" as Main
    participant "apk_pull()" as PullFunc
    participant "apk_decode()" as DecodeFunc
    participant "apk_build()" as BuildFunc
    participant "apk_sign()" as SignFunc
    
    User->>Main: apk.sh pull PKG_NAME
    Main->>PullFunc: apk_pull(PKG_NAME, BUILD_OPTS)
    
    alt Split APK
        PullFunc->>PullFunc: Create split_dir
        PullFunc->>PullFunc: Pull all APKs
        loop For each split APK
            PullFunc->>DecodeFunc: apk_decode(APK_NAME, OPTS)
        end
        PullFunc->>PullFunc: Copy files to base APK
        PullFunc->>PullFunc: Fix resource identifiers
        PullFunc->>PullFunc: Modify AndroidManifest.xml
        PullFunc->>BuildFunc: apk_build(SPLIT_DIR/base, OPTS)
        BuildFunc->>SignFunc: apk_sign(APK_NAME)
    else Single APK
        PullFunc->>PullFunc: adb pull PACKAGE_PATH
    end
```

Sources: [apk.sh:512-634](), [apk.sh:221-229](), [apk.sh:231-248](), [apk.sh:250-273]()

## Usage Examples

### Basic Usage

To pull a standard application APK:

```bash
./apk.sh pull com.example.app
```

This will extract the APK file for the specified package to the current directory.

### Handling Split APKs

To pull and combine a split APK (app bundle):

```bash
./apk.sh pull com.example.bundled.app
```

The command will:
1. Create a directory named `com.example.bundled.app_split_apks`
2. Pull all split APKs into that directory
3. Process and combine them into a single APK named `file.single.apk`

### Adding Network Security Configuration

To pull an APK and add a permissive network security configuration:

```bash
./apk.sh pull com.example.app --net
```

This is useful for applications that need modified network security settings for testing purposes.

Sources: [apk.sh:814-820](), [README.md:28-31]()

## Relationship to Other Commands

The Pull Command is typically the first step in the APK manipulation workflow. After pulling an APK, users often proceed to:

1. **Decode** the APK with `apk.sh decode` to examine its contents
2. **Patch** the APK with `apk.sh patch` to inject Frida Gadget for dynamic instrumentation
3. **Rename** the package with `apk.sh rename` to avoid conflicts with the original application

The following table summarizes how Pull Command fits in the overall workflow:

| Command | Purpose | Typical Sequence |
|---------|---------|-----------------|
| `pull` | Extract APK from device | First step |
| `decode` | Disassemble APK contents | After pulling |
| `build` | Rebuild modified APK | After modifications |
| `patch` | Inject Frida Gadget | After pulling or decoding |
| `rename` | Change package name | After pulling |

Sources: [apk.sh:16-21](), [README.md:19-25]()

---

# Page: Decode Command

# Decode Command

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [apk.sh](apk.sh)

</details>



The Decode Command is a core component of the apk.sh tool that extracts the contents of an Android APK (Android Package Kit) file into a readable and modifiable format. This command uses apktool to disassemble an APK file, converting binary resources and DEX bytecode into formats that can be inspected and modified. The decode operation is typically the first step in a workflow for analyzing or modifying Android applications.

For information about rebuilding decoded APKs, see [Build Command](#2.3).

## Command Syntax

```
apk.sh decode [APK FILE] [FLAGS]
```

### Parameters

- **APK FILE**: Path to the APK file you want to decode

### Flags

| Flag | Long Form | Description |
|------|-----------|-------------|
| `-r` | `--no-res` | Skip decoding of resources (i.e., apktool -r) |
| `-s` | `--no-src` | Skip disassembly of DEX files (i.e., apktool -s) |
| `--only-main-classes` | | Only disassemble the main DEX classes (useful for complex multi-dex applications) |

Sources: [apk.sh:10-38]()

## Implementation Details

The decode command is implemented by the `apk_decode()` function, which is a wrapper around the apktool utility. When invoked, the function performs the following operations:

1. Validates that the specified APK file exists
2. Processes any command flags into apktool options
3. Executes apktool with the appropriate parameters
4. Creates a directory with the decoded APK contents

### Command Flow Diagram

```mermaid
flowchart TD
    A["apk.sh decode [APK_NAME] [FLAGS]"] --> B["exit_if_not_exist(APK_NAME)"]
    B --> C["Process flags into APKTOOL_DECODE_OPTS"]
    C --> D["apk_decode(APK_NAME, APKTOOL_DECODE_OPTS)"]
    D --> E["java -jar $APKTOOL_PATH d $APK_NAME $DECODE_CMD_OPTS"]
    E --> F["APK_DIR/ (Named same as APK without .apk extension)"]
```

Sources: [apk.sh:703-735]()

### Decoding Process

```mermaid
flowchart LR
    A["APK File"] --> B["apk_decode()"]
    B --> C["apktool_$APKTOOL_VER.jar d"]
    
    C --> D["APK_DIR/"]
    
    D --> D1["AndroidManifest.xml"]
    D --> D2["smali/ (Disassembled Dalvik code)"]
    D --> D3["res/ (Decoded resources)"]
    D --> D4["assets/ (Raw application assets)"]
    D --> D5["apktool.yml (Build configuration)"]
```

Sources: [apk.sh:221-229]()

## Output Structure

The decode command creates a directory with the same name as the input APK file (without the .apk extension). This directory contains:

| Directory/File | Description |
|----------------|-------------|
| `smali/` | Disassembled DEX code in Smali format (unless `--no-src` flag was used) |
| `res/` | Decoded Android resources (unless `--no-res` flag was used) |
| `assets/` | Raw application assets |
| `AndroidManifest.xml` | Decoded Android manifest file |
| `apktool.yml` | Configuration file used by apktool for rebuilding |
| `original/` | Original files preserved by apktool, including signatures |

In multi-dex applications, additional smali code may be found in directories like `smali_classes2/`, `smali_classes3/`, etc.

Sources: [apk.sh:221-229](), [README.md:22]()

## Integration with Other Commands

The decode command is a fundamental component in the apk.sh workflow. It's used directly as a standalone command and indirectly by other commands that need to modify APK contents.

```mermaid
flowchart TD
    subgraph "APK Manipulation Workflow"
        A["apk.sh pull"] --> B["APK File"]
        B --> C["apk.sh decode"]
        C --> D["Decoded APK Directory"]
        D --> E["Manual Modifications"]
        E --> F["apk.sh build"]
        
        B --> G["apk.sh patch"]
        G --"internal call"--> C
        
        B --> H["apk.sh rename"]
        H --"internal call"--> C
    end
```

Sources: [apk.sh:342](), [apk.sh:642]()

## Common Usage Examples

### Basic Decoding

To decode an APK file with default settings:

```bash
apk.sh decode example.apk
```

This will create a directory named `example` with the decoded contents.

### Skip Resource Decoding

If you're only interested in the code and not the resources (faster operation):

```bash
apk.sh decode example.apk --no-res
```

### Skip DEX Disassembly 

If you're only interested in resources and not the code:

```bash
apk.sh decode example.apk --no-src
```

### Multi-DEX Applications

For complex applications with multiple DEX files that might cause problems during regular decoding:

```bash
apk.sh decode example.apk --only-main-classes
```

Sources: [apk.sh:703-735](), [README.md:22]()

## Technical Considerations

### Dependencies

The decode command relies on apktool, which is automatically downloaded and managed by apk.sh. If apktool is not found in the expected location, the script will download the latest version.

### Performance

- Decoding large APKs can be memory-intensive and time-consuming
- Using `--no-res` or `--no-src` can significantly speed up the process when you only need part of the APK contents
- Multi-dex applications may require more memory to decode

### Common Issues

- In some cases, highly obfuscated applications may cause errors during decoding
- Some modern apps use features that older versions of apktool may not fully support
- The `--only-main-classes` option can help if you encounter "already interned" errors with apktool

Sources: [apk.sh:137-147](), [README.md:42-43]()

## Summary

The decode command is an essential tool for APK analysis and modification. It provides a straightforward way to extract and convert an APK's contents into human-readable formats. By leveraging apktool's capabilities and providing convenient command-line options, it serves as a foundation for the other APK manipulation features in apk.sh.

---

# Page: Build Command

# Build Command

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [apk.sh](apk.sh)

</details>



## Purpose and Overview

The Build Command is a core feature of the apk.sh toolkit that rebuilds Android APK files from previously decoded directories. After making modifications to an APK's code or resources, this command packages everything back into a signed, installable APK. For information about extracting APK contents before building, see [Decode Command](#2.2).

```
apk.sh build [APK DIR] [FLAGS]
```

Sources: [apk.sh:12-13](), [apk.sh:662-702]()

## Command Syntax

### Parameters

| Parameter | Description | Required |
|-----------|-------------|----------|
| APK DIR   | Path to the directory containing the decoded APK files | Yes |

### Flags

| Flag | Long Flag | Description |
|------|-----------|-------------|
| -n   | --net     | Add a permissive network security configuration to the APK |

Sources: [apk.sh:29-30](), [apk.sh:684-687]()

## Build Process Overview

### Build Workflow Diagram

```mermaid
flowchart TD
    A["apk.sh build <dir>"] --> B["exit_if_not_exist()"]
    B --> C["apk_build()"]
    C --> D["Run apktool build"]
    D --> E["Generated APK"]
    E --> F["apk_sign()"]
    F --> G["zipalign optimization"]
    G --> H{"Keystore exists?"}
    H -->|"No"| I["Generate new keystore"]
    H -->|"Yes"| J["Use existing keystore"]
    I --> K["Sign with apksigner"]
    J --> K
    K --> L["Final signed APK: file.apk"]
```

Sources: [apk.sh:662-702](), [apk.sh:231-248](), [apk.sh:250-273]()

## Internal Implementation

The Build Command leverages multiple external tools to rebuild an APK:

1. **apktool**: Converts the decoded resources, smali code, and manifest back into an APK file
2. **zipalign**: Optimizes the APK by aligning uncompressed data on 4-byte boundaries
3. **apksigner**: Signs the APK so it can be installed on Android devices

### Build Function Implementation

```mermaid
flowchart LR
    A["APK_DIR input"] --> B["apk_build()"]
    B --> C["Extract output filename"]
    C --> D{"Network security flag?"}
    D -->|"Yes"| E["Create res/xml directory"]
    D -->|"No"| F["Skip"]
    E --> G["Execute BUILD_CMD"]
    F --> G
    G --> H["Call apk_sign()"]
    H --> I["Final APK output"]
    
    subgraph "BUILD_CMD Construction"
    J["BUILD_CMD_START='java -jar $APKTOOL_PATH b -d'"]
    K["BUILD_CMD='$BUILD_CMD_START $APK_DIR $BUILD_CMD_OPTS'"]
    end
```

Sources: [apk.sh:231-248]()

### Signing Process

```mermaid
flowchart TD
    A["apk_sign()"] --> B["Align APK with zipalign -p 4"]
    B --> C{"Keystore exists?"}
    C -->|"No"| D["Generate new RSA keystore"]
    C -->|"Yes"| E["Use existing keystore"]
    D --> F["Sign APK with apksigner"]
    E --> F
    F --> G["Replace original APK with signed version"]
```

Sources: [apk.sh:250-273]()

## Network Security Configuration

When using the `-n` or `--net` flag, the build command adds a permissive network security configuration to the APK. This creates a `res/xml` directory in the APK if it doesn't already exist. 

The network security configuration allows:
- Applications to trust user-installed certificates
- Network traffic inspection with tools like Burp Suite or Charles Proxy
- Debugging of HTTPS connections

This is particularly useful during application testing and security assessments. For detailed information about network security configurations, see [Network Security Configuration](#3.3).

Sources: [apk.sh:240-242](), [apk.sh:684-687]()

## Error Handling and Validation

The Build Command includes several error-handling mechanisms:

1. Validates that the APK directory exists before proceeding
2. Returns appropriate error messages if required parameters are missing
3. Checks for build tool availability through dependency verification

```mermaid
flowchart TD
    A["User runs build command"] --> B{"APK directory specified?"}
    B -->|"No"| C["Display error message"]
    B -->|"Yes"| D{"Directory exists?"}
    D -->|"No"| E["exit_if_not_exist() shows error"]
    D -->|"Yes"| F["Continue with build"]
    C --> G["Exit with error code 1"]
    E --> G
    F --> H["Build process completes"]
```

Sources: [apk.sh:663-667](), [apk.sh:211-219]()

## Common Issues and Troubleshooting

### Android Manifest Issues

The build command may encounter problems with newer Android manifest attributes. As noted in the source code comments:

```
It seems there is a problem with apktool build and manifest attribute android:dataExtractionRules
```

A common workaround is to remove unsupported attributes from the manifest before building.

### Native Libraries Extraction

If you encounter installation failures related to native libraries with errors like:

```
Failure [INSTALL_FAILED_INVALID_APK: Failed to extract native libraries, res=-2]
```

Ensure that `android:extractNativeLibs="true"` is set in the manifest.

Sources: [apk.sh:668-676]()

## Usage Examples

### Basic Usage

To rebuild an APK from a decoded directory:

```bash
./apk.sh build decoded_app_directory
```

This will generate a signed APK named `file.apk` in the current directory.

### Build with Network Security Configuration

To build an APK with a permissive network security configuration:

```bash
./apk.sh build decoded_app_directory --net
```

## Integration with Other Commands

The build command is typically used as part of a workflow with other apk.sh commands:

1. Use [Pull Command](#2.1) to obtain an APK from a device
2. Use [Decode Command](#2.2) to extract and potentially modify APK contents
3. Use Build Command to repackage the modified APK
4. (Optional) Use [Patch Command](#2.4) to inject Frida for dynamic analysis

For more advanced usage scenarios involving the build command, see [Advanced Usage](#3).

Sources: [apk.sh:9-14]()

---

# Page: Patch Command

# Patch Command

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [apk.sh](apk.sh)

</details>



## Purpose and Overview

The Patch Command is a core functionality of apk.sh that allows users to inject Frida Gadget into Android applications for dynamic instrumentation and runtime analysis. This command automatically handles all the necessary steps to inject the appropriate Frida Gadget shared library into an APK and modify the application code to load it at startup.

This page documents the patch command's syntax, functionality, and technical implementation. For information on Frida Gadget configuration options, see [Frida Gadget Configuration](#3.2).

Sources: [apk.sh:13-21](), [apk.sh:276-278]()

## Command Syntax

```
apk.sh patch [APK FILE] [FLAGS]
```

### Parameters

| Parameter | Description |
|-----------|-------------|
| APK FILE  | Path to the APK file to be patched |

### Flags

| Flag | Long Form | Description |
|------|-----------|-------------|
| `-a` | `--arch <arch>` | **Required**. Target architecture (arm, arm64, x86, x86_64) |
| `-g` | `--gadget-conf <json_file>` | Optional. Path to a Frida Gadget configuration file |
| `-n` | `--net` | Optional. Add permissive network security configuration |
| `-r` | `--no-res` | Optional. Skip resource decoding/modification |
| `-s` | `--no-src` | Optional. Use direct bytecode patching without disassembly |
| | `--only-main-classes` | Optional. Only disassemble main dex classes |

Sources: [apk.sh:24-39](), [apk.sh:753-783]()

## Patching Process Overview

The patch command uses one of two methods to inject Frida Gadget into an APK:

1. **Standard Method**: Disassembles the APK, modifies smali code, and rebuilds
2. **Direct Method**: Modifies DEX bytecode directly using DEXPatch without disassembly

### Patching Workflow Diagram

```mermaid
flowchart TD
    A["apk.sh patch &lt;apk_file&gt; --arch &lt;arch&gt;"] --> B["Download Frida Gadget if needed"]
    B --> C{"--no-src flag set?"}
    
    C -->|"Yes (Direct Method)"| D["Direct Bytecode Patching"]
    C -->|"No (Standard Method)"| E["Decode APK with apktool"]
    
    D --> F["Find target Activity in DEX"]
    F --> G["Patch DEX using DEXPatch"]
    
    E --> H["Add Frida Gadget .so file to APK"]
    H --> I["Find main Activity in smali code"]
    I --> J["Patch smali to load Frida Gadget"]
    
    G --> K{"--no-res flag not set?"}
    J --> K
    
    K -->|"Yes"| L["Add Internet permission to manifest"]
    K -->|"No"| M["Skip manifest modification"]
    
    L --> N["Build patched APK"]
    M --> N
    N --> O["Sign APK"]
    O --> P["Output: &lt;apk_name&gt;.gadget.apk"]
```

Sources: [apk.sh:276-509](), [apk.sh:366-383](), [apk.sh:383-503]()

## Implementation Details

### Frida Gadget Selection

The system automatically downloads the appropriate Frida Gadget based on the specified architecture and stores it in the `~/.apk.sh` directory for reuse.

```mermaid
flowchart LR
    A["Architecture Parameter"] --> B{"Select Gadget"}
    B --> C1["arm → frida-gadget-$VERSION-android-arm.so"]
    B --> C2["arm64 → frida-gadget-$VERSION-android-arm64.so"]
    B --> C3["x86 → frida-gadget-$VERSION-android-x86.so"]
    B --> C4["x86_64 → frida-gadget-$VERSION-android-x86_64.so"]
    
    C1 --> D["Map to lib/armeabi-v7a/"]
    C2 --> E["Map to lib/arm64-v8a/"]
    C3 --> F["Map to lib/x86/"]
    C4 --> G["Map to lib/x86_64/"]
    
    D & E & F & G --> H["Inject as libfrida-gadget.so"]
```

Sources: [apk.sh:295-308](), [apk.sh:312-324](), [apk.sh:347-348]()

### Standard Patching Method

When the standard method is used (default, without `--no-src`), the system:

1. Decodes the APK using apktool
2. Identifies the main Activity by examining the AndroidManifest.xml
3. Adds the Frida Gadget shared library to the appropriate architecture directory
4. Modifies the smali code of the main Activity to load the Frida Gadget at startup
5. Optionally adds Internet permission to the manifest
6. Rebuilds and signs the APK

The key code modification happens in the `<clinit>` method (static initializer) of the main Activity, where the system injects:

```smali
const-string v0, "frida-gadget"
invoke-static {v0}, Ljava/lang/System;->loadLibrary(Ljava/lang/String;)V
```

Sources: [apk.sh:383-403](), [apk.sh:447-450](), [apk.sh:469-470]()

### Direct Bytecode Patching Method

When the direct method is used (with `--no-src` flag), the system:

1. Locates the DEX file containing the main Activity
2. Uses DEXPatch to modify the bytecode directly to load the Frida Gadget
3. Rebuilds and signs the APK

This method is faster and avoids potential issues with smali disassembly/reassembly, but provides less visibility into the changes being made.

Sources: [apk.sh:366-382](), [apk.sh:374-377]()

### Finding the Main Activity

The system identifies the main Activity of the application (the entry point where code needs to be injected) using the `aapt` tool:

```bash
$AAPT dump badging $APK_NAME | grep launchable-activity | grep -Po "name='\K.*?(?=')"
```

If the application has a complex structure with multiple DEX files (multidex), the system will search through all of them to find the correct class file to modify.

Sources: [apk.sh:359-361](), [apk.sh:384-406]()

## Manifest Modifications

Unless the `--no-res` flag is set, the patch command also modifies the AndroidManifest.xml to:

1. Add Internet permission (`android.permission.INTERNET`) if not already present, allowing Frida to communicate over the network
2. Set `android:extractNativeLibs="true"` to ensure the Frida Gadget library is properly extracted during installation

Sources: [apk.sh:472-501]()

## Patching Options and Considerations

### Architecture Selection

The `--arch` parameter is mandatory and must match the target device architecture. Available options are:

- `arm`: For 32-bit ARM devices (most older Android phones)
- `arm64`: For 64-bit ARM devices (most modern Android phones)
- `x86`: For 32-bit x86 devices (some emulators)
- `x86_64`: For 64-bit x86 devices (most Android emulators)

If an incorrect architecture is specified, the application will crash when attempting to load the Frida Gadget.

Sources: [apk.sh:50](), [apk.sh:312-324]()

### Custom Gadget Configuration

The optional `--gadget-conf` parameter allows specifying a JSON configuration file for Frida Gadget. If provided, this configuration is placed alongside the Frida Gadget library as `libfrida-gadget.config.so`.

This configuration can control how Frida Gadget behaves, including:
- Network listening options
- Script loading and execution
- Persistence settings

Sources: [apk.sh:349-352]()

### Direct Bytecode Patching

The `--no-src` flag enables direct bytecode patching using the DEXPatch tool, which can be useful when:
- The APK uses obfuscation techniques that make smali disassembly difficult
- The standard patching method fails due to complex code structures
- You want a faster patching process with fewer temporary files

Sources: [apk.sh:366-383]()

## Example Usage

### Basic Patching

```bash
./apk.sh patch example.apk --arch arm64
```

### Patching with Custom Gadget Configuration

```bash
./apk.sh patch example.apk --arch arm64 --gadget-conf my_config.json
```

### Direct Bytecode Patching

```bash
./apk.sh patch example.apk --arch arm64 --no-src
```

### Minimal Patching (Skip Resources)

```bash
./apk.sh patch example.apk --arch arm64 --no-res
```

Sources: [README.md:38-40](), [README.md:147-155]()

## Related Components

The patch command relies on several external tools and internal functions:

- **apktool**: For APK disassembly and reassembly
- **DEXPatch**: For direct bytecode modification
- **apksigner**: For signing the modified APK
- **Frida Gadget**: The runtime instrumentation library from the Frida project

Internal functions:
- `apk_decode()`: Disassembles the APK
- `apk_build()`: Rebuilds and signs the APK
- `check_dexpatch()`: Ensures the DEXPatch tool is available

Sources: [apk.sh:88-97](), [apk.sh:342](), [apk.sh:507]()

## Troubleshooting

### Common Issues and Solutions

| Issue | Possible Solution |
|-------|------------------|
| "Can't find the dex with [Activity]" | Try using standard patching mode (without `--no-src`) |
| "Can't find the launchable-activity" | The APK may have an unusual structure; try examining the manifest manually |
| Installation fails with "Failed to extract native libraries" | Make sure `--no-res` is not used, as this sets `extractNativeLibs="true"` in the manifest |
| App crashes on startup | Verify you've selected the correct architecture with `--arch` |
| "INSTALL_FAILED_INVALID_APK" | This can happen due to native library extraction issues; try rebuilding without `--no-res` |

Sources: [apk.sh:379-381](), [apk.sh:394-399](), [apk.sh:614-619](), [README.md:40-42]()

---

# Page: Rename Command

# Rename Command

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [apk.sh](apk.sh)

</details>



## Purpose and Overview

The Rename Command is a feature within the apk.sh tool that allows users to change the package name of an Android APK file. This is useful for creating alternative versions of applications with unique identifiers, allowing them to be installed alongside the original app, or for avoiding package name conflicts.

Unlike manually editing AndroidManifest.xml and various code references, this command automates the process by leveraging apktool's renameManifestPackage feature.

Sources: [apk.sh:636-654](), [README.md:130-144]()

## Command Syntax

```
apk.sh rename [APK FILE] [PKG NAME] [FLAGS]
```

### Parameters

| Parameter | Description | Required |
|-----------|-------------|----------|
| APK FILE | Path to the APK file to be renamed | Yes |
| PKG NAME | New package name (e.g., com.example.newname) | Yes |

### Flags

| Flag | Description |
|------|-------------|
| `-n, --net` | Add a permissive network security configuration when building (optional) |

Sources: [apk.sh:824-840](), [README.md:151-152]()

## Workflow Process

The Rename Command follows a specific workflow to change an APK's package name:

### Rename Command Workflow

```mermaid
flowchart TD
    A["Input: APK + New Package Name"] --> B["Decode APK"]
    B --> C["Modify apktool.yml"]
    C --> D["Set 'renameManifestPackage' parameter"]
    D --> E["Rebuild APK"]
    E --> F["Sign APK"]
    F --> G["Output: file.renamed.apk"]
```

Sources: [apk.sh:636-654](), [apk.sh:821-841]()

### Integration with Core Functions

```mermaid
flowchart TD
    A["apk.sh rename command"] --> B["apk_rename function"]
    B -->|"Calls"| C["apk_decode"]
    C -->|"Creates"| D["Decoded APK Directory"]
    
    B -->|"Modifies"| E["apktool.yml file"]
    E -->|"Sets"| F["renameManifestPackage parameter"]
    
    B -->|"Calls"| G["apk_build"]
    G -->|"Uses modified yml"| H["Creates renamed APK"]
    
    G -->|"Always calls"| I["apk_sign"]
    I -->|"Signs using keystore"| J["Final signed APK"]
```

Sources: [apk.sh:636-654](), [apk.sh:246-247](), [apk.sh:250-272]()

## Implementation Details

### Package Renaming Mechanism

The rename command works by utilizing apktool's `renameManifestPackage` option, which is specified in the apktool.yml configuration file. When the APK is decoded, this file is created automatically. The script then modifies this file to include the new package name:

```bash
sed -i "s/renameManifestPackage:.*/renameManifestPackage: $PACKAGE/g" $APKTOOL_YML_PATH
```

This approach avoids the complexity of manually editing multiple files to change package references.

Sources: [apk.sh:644-648]()

### Build Process

After modifying the apktool.yml file, the command rebuilds the APK with the new package name:

1. The APK is built using apktool with the `--use-aapt2` flag
2. The output is named `file.renamed.apk`
3. The rebuilt APK is automatically signed using a keystore

Sources: [apk.sh:649-652](), [apk.sh:246-247]()

### Signing Process

The signing process is handled by the `apk_sign` function which:

1. Aligns the APK with zipalign (4-byte boundary alignment)
2. Generates a new keystore if one doesn't exist
3. Signs the APK using apksigner
4. Replaces the unsigned APK with the signed version

Sources: [apk.sh:250-272]()

## Usage Examples

### Basic Usage

To rename an APK's package:

```
./apk.sh rename target.apk com.new.package.name
```

This will produce a file named `file.renamed.apk` with the new package name.

### With Network Security Configuration

```
./apk.sh rename target.apk com.new.package.name --net
```

This will perform the package renaming and also add a permissive network security configuration, which can be useful for development and testing.

Sources: [apk.sh:836-839](), [README.md:151-152]()

## Technical Considerations

### Limitations

1. The `renameManifestPackage` feature in apktool has limitations and is not designed for all manual package name changes (as noted in the code comment referencing apktool issue #1753)
2. The command might not correctly handle all references to the package name within the app code
3. Resources with hardcoded package names may still reference the original package

### Internal Process Flow

```mermaid
flowchart TD
    A["apk.sh rename"] -->|"Input validation"| B["Check if APK exists"]
    B -->|"Success"| C["Parse package name"]
    C -->|"Success"| D["Process --net flag"]
    D --> E["Call apk_rename function"]
    
    E -->|"1. Decode APK"| F["apk_decode with redirect to /dev/null"]
    F -->|"2. Get APK directory"| G["APK_DIR=APK_NAME without .apk extension"]
    G -->|"3. Update config"| H["Modify apktool.yml"]
    H -->|"4. Build APK"| I["apk_build with --use-aapt2"]
    I -->|"5. Sign APK"| J["apk_sign with default keystore"]
    
    B -->|"Failure"| K["Exit with error"]
    C -->|"Failure"| L["Exit with error"]
```

Sources: [apk.sh:821-841](), [apk.sh:636-654](), [apk.sh:211-219]()

## Related Commands

For further manipulation of APKs, see:
- [Pull Command](#2.1) - For retrieving APKs from devices
- [Decode Command](#2.2) - For extracting APK contents
- [Build Command](#2.3) - For rebuilding modified APKs
- [Patch Command](#2.4) - For injecting Frida Gadget into APKs

Sources: [README.md:139-144]()

---

# Page: Advanced Usage

# Advanced Usage

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [apk.sh](apk.sh)

</details>



This document covers advanced usage scenarios and techniques for apk.sh beyond basic command operations. These include working with split APKs, configuring Frida Gadget for dynamic instrumentation, customizing network security settings, and performing direct bytecode manipulation. For basic command syntax and examples, refer to the [Command Reference](#2).

## Working with Split APKs

Modern Android apps often use Android App Bundles (AAB), which are delivered to devices as split APKs. The `apk.sh pull` command can automatically detect and handle these split APKs.

### Split APK Detection and Combining

```mermaid
flowchart TD
    A["adb shell pm path"] --> B["apk_pull function"]
    B --> C{"Multiple APKs?"}
    C -->|No| D["Pull single APK file"]
    C -->|Yes| E["Create split_dir"]
    E --> F["Pull all split APKs"]
    F --> G["Decode all APKs"]
    G --> H["Copy files from splits to base APK"]
    H --> I["Fix resource identifiers"]
    I --> J["Disable APK splitting in manifest"]
    J --> K["Build combined APK"]
    K --> L["Sign APK"]
```

The process involves:

1. Detecting if a package consists of multiple APK files
2. Creating a directory for the split APKs
3. Pulling all APKs from the device
4. Decoding all APKs with `apktool` using `--resource-mode dummy`
5. Copying non-XML resources from split APKs to the base APK
6. Fixing resource identifiers that use APKTOOL_DUMMY placeholders
7. Disabling APK splitting in the AndroidManifest.xml
8. Building and signing a single combined APK

Sources: [apk.sh:522-534](), [apk.sh:535-626]()

### Practical Example

When pulling a split APK, you might see output like this:

```
[>] Pulling com.example.app: Split apks detected!
[>] Pulling 5 apks in ./com.example.app_split_apks/
[>] Combining split APKs into a single APK...
[>] Walking extracted APKs dirs and copying files to the base APK...
[>] Fixing APKTOOL_DUMMY public resource identifiers...
[>] Disabling APK splitting
[>] Building with java -jar /path/to/apktool.jar b com.example.app_split_apks/base -o file.single.apk --use-aapt2
```

After this process completes, you'll have a single APK file (`file.single.apk`) that contains all the components from the split APKs.

Sources: [apk.sh:526-628]()

## Frida Gadget Configuration

The Frida Gadget injected by `apk.sh patch` can be extensively customized using a JSON configuration file.

### Patching Process with Custom Configuration

```mermaid
flowchart TD
    A["apk.sh patch"] --> B["Download Frida gadget for target arch"]
    B --> C{NO_DIS flag set?}
    C -->|Yes| D["Direct DEX patching"]
    C -->|No| E["Decode and patch smali"]
    D --> F["Search target Activity in DEX files"]
    F --> G["Patch DEX using DEXPatch"]
    E --> H["Inject Frida gadget .so file"]
    H --> I["Find main Activity in smali code"]
    I --> J["Patch smali to load Frida gadget"]
    J --> K["Add Internet permission if needed"]
    G --> K
    K --> L["Build patched APK"]
    L --> M["Sign APK"]
```

Sources: [apk.sh:286-343](), [apk.sh:366-507]()

### Configuration Options

Frida Gadget can be configured via a JSON file passed with the `--gadget-conf` parameter. This file is copied to the APK as `libfrida-gadget.config.so`.

#### Default Configuration (Listen Mode)

The default configuration causes Frida Gadget to listen for connections:

```json
{
  "interaction": {
    "type": "listen",
    "address": "127.0.0.1",
    "port": 27042,
    "on_port_conflict": "fail",
    "on_load": "wait"
  }
}
```

With this configuration, the app will pause at startup until a Frida client connects to it.

Sources: [README.md:49-60]()

#### Script Interaction Mode

For autonomous operation without requiring a connection, you can configure Gadget to load and execute a script:

```json
{
  "interaction": {
    "type": "script",
    "path": "/data/local/tmp/script.js",
    "on_change": "reload"
  }
}
```

This allows your script to run automatically when the app starts and reload when the script changes.

Sources: [README.md:66-75]()

### Implementation Steps

To use a custom Frida Gadget configuration:

1. Create a JSON configuration file
2. Patch the APK with the `--gadget-conf` option:
   ```
   ./apk.sh patch example.apk --arch arm64 --gadget-conf config.json
   ```
3. When using script interaction, push your script to the device:
   ```
   adb push script.js /data/local/tmp
   ```
4. Install and run the patched APK

Sources: [apk.sh:347-352](), [README.md:98-102]()

## Direct Bytecode Patching

For cases where standard decompilation and recompilation cause issues, apk.sh provides direct bytecode patching.

### Bytecode Manipulation Process

```mermaid
flowchart TD
    A["apk.sh patch --no-src"] --> B["Skip smali decompilation"]
    B --> C["Search for target Activity in DEX"]
    C --> D["Find DEX file containing Activity"]
    D --> E["Run DEXPatch on the DEX file"]
    E --> F["Replace original DEX with patched version"]
    F --> G["Build patched APK"]
```

This technique:
- Avoids decompiling and recompiling smali code
- Uses DEXPatch to directly modify the DEX bytecode
- Injects the `System.loadLibrary("frida-gadget")` call
- Preserves the original structure of the APK

Sources: [apk.sh:366-382]()

### When to Use Direct Bytecode Patching

Direct bytecode patching is useful in several scenarios:

1. When APKs fail to rebuild after standard decompilation
2. With heavily obfuscated applications
3. For faster processing of large APKs
4. When encountering "already interned" errors with apktool

To use direct bytecode patching, add the `--no-src` flag:

```
./apk.sh patch example.apk --arch arm --no-src
```

Sources: [README.md:9-10](), [apk.sh:779-783]()

## Network Security Configuration

Android enforces strict network security policies that can interfere with testing. The `-n, --net` flag adds a permissive network security configuration.

### Network Security Modification Process

```mermaid
flowchart TD
    A["apk.sh with --net flag"] --> B["During build process"]
    B --> C["Create res/xml directory"]
    C --> D["Create network_security_config.xml"]
    D --> E["Allow cleartext traffic"]
    D --> F["Trust user certificates"]
    E --> G["Update AndroidManifest.xml"]
    F --> G
    G --> H["Reference config in manifest"]
```

This configuration:
- Allows cleartext (non-HTTPS) traffic
- Trusts user-installed certificates for easier HTTPS interception
- Makes it possible to use tools like Burp Suite or Charles Proxy

Sources: [apk.sh:240-242]()

### Commands Supporting Network Security Configuration

The `-n, --net` flag can be used with multiple commands:

| Command | Effect |
|---------|--------|
| `patch` | Add network security config when patching |
| `build` | Add network security config when building |
| `pull` | Pull and rebuild with network security config |
| `rename` | Rename package and add network security config |

To use this feature:

```
./apk.sh patch example.apk --arch arm --net
```

Sources: [apk.sh:28-30](), [apk.sh:767-769](), [apk.sh:683-689]()

## Advanced Command-line Options

apk.sh provides several flags for fine-tuning its behavior:

| Flag | Description | Commands | Purpose |
|------|-------------|----------|---------|
| `-a, --arch <arch>` | Specify architecture (arm, arm64, x86, x86_64) | patch | Define target CPU architecture for Frida Gadget |
| `-g, --gadget-conf <file>` | Frida Gadget configuration | patch | Customize Frida Gadget behavior |
| `-n, --net` | Add network security config | build, patch, pull, rename | Allow HTTP traffic and user certs |
| `-r, --no-res` | Skip resource decoding | decode, patch | Speed up process, avoid resource errors |
| `-s, --no-src` | Skip DEX disassembly | decode, patch | Use direct bytecode manipulation |
| `--only-main-classes` | Only disassemble main DEX | decode | Handle multidex apps with errors |

### Special Case: Multidex Applications

For complex apps with multiple DEX files (multidex), apk.sh searches through all classes directories:

```mermaid
flowchart TD
    A["Find main Activity"] --> B["Check in smali directory"]
    B --> C{"Activity found?"}
    C -->|Yes| D["Patch smali file"]
    C -->|No| E["Check in smali_classes2"]
    E --> F{"Activity found?"}
    F -->|Yes| G["Patch smali file"]
    F -->|No| H["Continue checking classes3, etc."]
```

If you encounter issues with multidex apps, you can try using `--only-main-classes` to focus only on the primary DEX file:

```
./apk.sh decode example.apk --only-main-classes
```

Sources: [apk.sh:387-406](), [apk.sh:38-39]()

## Combining Advanced Options

The real power of apk.sh comes from combining multiple advanced options. Here are some practical use cases:

### Patching a Complex App with Direct Bytecode Manipulation

```
./apk.sh patch example.apk --arch arm64 --no-src --net
```

This command:
- Patches the APK to load Frida Gadget
- Uses direct bytecode manipulation (no smali decompilation)
- Adds a permissive network security configuration

### Working with Split APKs and Adding Instrumentation

```
./apk.sh pull com.example.app --net
./apk.sh patch file.single.apk --arch arm --gadget-conf script-config.json
```

This sequence:
- Pulls a split APK and combines it into a single APK
- Adds network security configuration
- Patches the combined APK with custom Frida Gadget configuration

### Renaming Package and Adding Instrumentation

```
./apk.sh rename original.apk com.modified.app
./apk.sh patch file.renamed.apk --arch x86_64 --no-res
```

This sequence:
- Renames the package to avoid conflicts with the original app
- Patches the renamed APK with Frida Gadget
- Skips resource decoding to speed up the process

Sources: [apk.sh:656-865]()

## Conclusion

The advanced usage features of apk.sh provide powerful tools for Android application analysis and instrumentation. By understanding these options and their combinations, you can handle complex APKs, automate instrumentation, and customize the behavior to meet specific testing needs.

For more details on specific commands, refer to the individual command documentation in the [Command Reference](#2) section.

---

# Page: Working with Split APKs

# Working with Split APKs

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [apk.sh](apk.sh)

</details>



## Purpose and Scope

This document explains how apk.sh handles Android App Bundles and Split APKs, which are Android's mechanism for optimizing app delivery by splitting functionality into multiple APK files. For security researchers and developers working with modern Android applications, understanding how to properly extract and manipulate split APKs is essential, as many popular apps now use this format. This page covers the detection, extraction, and recombination of split APKs into a single APK file that can be analyzed or modified.

For information on how to patch the resulting combined APK, see [Patch Command](2.4). For more detailed technical implementation details, see [Split APK Handling](4.3).

## Understanding Split APKs

Split APKs are part of Android's App Bundle distribution format, where an application is divided into multiple APK files to optimize delivery based on device capabilities.

### Split APK Structure

```mermaid
graph TD
    A["Android App Bundle"] --> B["base.apk (Core functionality)"]
    A --> C["split_config.arm64_v8a.apk (ARM64 native libraries)"]
    A --> D["split_config.xxhdpi.apk (High-density screen resources)"]
    A --> E["split_config.en.apk (English language resources)"]
    A --> F["split_feature_camera.apk (Optional feature module)"]
```

Sources: [README.md:6-7](), [README.md:27-30]()

Each component serves a specific purpose:
- **Base APK**: Contains the app's main code and essential resources
- **Configuration APKs**: Contain resources for specific device configurations (screen densities, CPU architectures)
- **Language APKs**: Contain translations and localized resources
- **Feature APKs**: Contain code and resources for optional features

## How apk.sh Handles Split APKs

When using the `pull` command, apk.sh automatically detects if a package consists of multiple APK files and initiates the appropriate workflow.

### Split APK Processing Flow

```mermaid
flowchart TD
    A["apk.sh pull <package_name>"] --> B{"Is Split APK?"}
    B -->|"No (single APK)"| C["Pull single APK file"]
    C --> K["Done"]
    
    B -->|"Yes (multiple APKs)"| D["Create directory for split APKs"]
    D --> E["Pull all split APKs"]
    E --> F["Decode all split APKs"]
    F --> G["Copy files from split APKs to base APK"]
    G --> H["Fix resource identifiers"]
    H --> I["Disable APK splitting in manifest"]
    I --> J["Build combined APK"]
    J --> K
```

Sources: [apk.sh:512-634](), [apk.sh:523-626]()

## Using the Pull Command with Split APKs

To extract and combine split APKs from a device, use the `pull` command:

```bash
./apk.sh pull com.example.app
```

If the package uses split APKs, you'll see output similar to:

```
[>] Pulling com.example.app: Split apks detected!
[>] Pulling X apks in ./com.example.app_split_apks/
[>] Combining split APKs into a single APK...
```

The result will be a file named `file.single.apk` that contains all components from the original split APKs.

Sources: [apk.sh:516-520](), [apk.sh:621-623]()

## Technical Implementation Details

### 1. Detection and Extraction

The script determines if a package consists of multiple APKs by checking how many paths are returned from `adb shell pm path`:

```
PACKAGE_PATH=`$ADB shell pm path "$PACKAGE" | sed 's/\r//' | cut -d ":" -f 2`
NUM_APK=`echo "$PACKAGE_PATH" | wc -l`
if [ $NUM_APK -gt 1 ]; then
    # Handle split APKs
    ...
```

Sources: [apk.sh:515-523]()

If multiple paths are detected, apk.sh:
1. Creates a directory named `<package_name>_split_apks`
2. Pulls all APK files into this directory using ADB

Sources: [apk.sh:524-534]()

### 2. Decoding Process

Each split APK is decoded using apktool with special options:

```
APKTOOL_DECODE_OPTS="--resource-mode dummy -o $APK_DIR 1>/dev/null"
apk_decode "$APK_NAME" "$APKTOOL_DECODE_OPTS"
```

The `--resource-mode dummy` flag is critical as it preserves resource IDs across the split APKs.

Sources: [apk.sh:538-546]()

### 3. File Combination Process

```mermaid
flowchart TD
    A["For each split APK"] --> B{"Is this the base APK?"}
    B -->|"Yes"| C["Skip (base is the target)"]
    B -->|"No"| D["For each file in split APK"]
    
    D --> E{"Is file AndroidManifest.xml,\napktool.yml, or original?"}
    E -->|"Yes"| F["Skip file"]
    E -->|"No"| G{"Is it a /res directory?"}
    
    G -->|"Yes"| H["Copy non-XML resources\nto base APK"]
    G -->|"No"| I["Copy entire directory\nto base APK"]
    
    H --> J["Next file"]
    I --> J
    J --> D
    C --> A
```

Sources: [apk.sh:549-577]()

The script walks through each decoded split APK and selectively copies files to the base APK directory with special handling:

- **AndroidManifest.xml, apktool.yml, original directory**: Skipped to avoid conflicts
- **XML resources in /res**: Skipped to avoid resource ID conflicts
- **Non-XML resources in /res**: Copied to maintain visual assets
- **All other files**: Copied directly to preserve functionality

### 4. Resource Identifier Fixing

One of the most complex parts of the process is fixing resource identifier references:

```mermaid
flowchart TD
    A["Find APKTOOL_DUMMY_ resources in base.apk public.xml"] --> B["For each dummy resource"]
    B --> C["Extract dummy name and resource ID"]
    C --> D["Find real name in other split APKs with same ID"]
    D --> E["Create replacement mapping: dummy name → real name"]
    E --> F["Apply replacements to all XML files in base APK"]
    F --> G["Resource identifiers fixed"]
```

Sources: [apk.sh:578-603]()

The process involves:
1. Extracting all resource IDs with "APKTOOL_DUMMY_" names from the base APK's public.xml file
2. For each dummy resource, finding the real name in the other split APKs
3. Creating a sed replacement mapping from dummy to real names
4. Applying the replacements to all XML files in the base APK

This ensures resources are properly referenced across what was previously separate APKs.

### 5. Manifest Modifications

The script modifies the AndroidManifest.xml to disable APK splitting:

```bash
# Disable APK splitting in the base manifest file
sed -i "s/android:isSplitRequired=\"true\"/android:isSplitRequired=\"false\"/g" $MANIFEST_PATH
sed -i "/com.android.vending.splits.required/s/true/false/g" $MANIFEST_PATH
```

It also ensures native libraries can be extracted during installation:

```bash
sed -i "s/android:extractNativeLibs=\"false\"/android:extractNativeLibs=\"true\"/g" $MANIFEST_PATH
```

Sources: [apk.sh:606-619]()

### 6. Building the Combined APK

After all modifications are complete, the script rebuilds the base APK directory into a single APK:

```bash
APKTOOL_BUILD_OPTS="-o file.single.apk --use-aapt2"
APKTOOL_BUILD_OPTS="$APKTOOL_BUILD_OPTS $BUILD_OPTS"
apk_build "$SPLIT_DIR/base" "$APKTOOL_BUILD_OPTS"
```

The resulting `file.single.apk` contains all the necessary components from the original split APKs.

Sources: [apk.sh:621-623]()

## Limitations and Considerations

| Limitation | Description |
|------------|-------------|
| Size Increase | The combined APK will be larger than any individual split APK, as it contains all configurations |
| Compatibility | Some advanced app bundle features might not combine perfectly |
| XML Resource Handling | XML resources from non-base APKs may be lost in the combination process |
| Testing | Thorough testing is recommended as the combined APK differs from the original distribution method |

## Common Issues

1. **Missing resources**: If you notice missing UI elements, it might be because XML resources from non-base APKs weren't completely integrated.

2. **Installation failures**: If you encounter installation failures with error messages about native libraries, ensure the `android:extractNativeLibs="true"` setting has been properly applied.

3. **App crashes on launch**: This can happen if resource IDs weren't properly fixed. Examining logcat output can help identify specific missing resources.

Sources: [apk.sh:614-619]()

---

# Page: Frida Gadget Configuration

# Frida Gadget Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [apk.sh](apk.sh)

</details>



## Purpose and Scope

This document explains how to configure the Frida Gadget when using the `apk.sh` patch command. The Frida Gadget is a shared library that enables dynamic instrumentation of Android applications. This page specifically covers configuration options, file format, and implementation details for customizing Frida Gadget behavior. For information about the patching process itself, see [Patch Command](#2.4) and [APK Patching Process](#4.2).

## Frida Gadget Overview

### What is Frida Gadget?

Frida Gadget is a shared library component of the Frida dynamic instrumentation toolkit. When injected into an Android application, it allows runtime analysis and manipulation of the application's behavior. The APK.sh tool automates the process of embedding this library into APK files through its patch command.

```mermaid
flowchart TD
    A["Android Application"] --> B["Patched with\nFrida Gadget"]
    B --> C["Dynamic Instrumentation"]
    C --> D1["Runtime Analysis"]
    C --> D2["Function Hooking"]
    C --> D3["Memory Manipulation"]
    C --> D4["Script Execution"]
```

Sources: [README.md:35-36](), [apk.sh:276-278]()

## Configuration File Format

The Frida Gadget configuration is provided as a JSON file. When patching an APK, you can specify this file using the `--gadget-conf` parameter. If not specified, the Gadget will use its default configuration.

### Default Configuration

The default configuration uses a network listening mode that waits for a connection:

```json
{
  "interaction": {
    "type": "listen",
    "address": "127.0.0.1",
    "port": 27042,
    "on_port_conflict": "fail",
    "on_load": "wait"
  }
}
```

This configuration causes the Frida Gadget to:
1. Open a socket on localhost (127.0.0.1), port 27042
2. Wait for a Frida client to connect before continuing application execution
3. Fail if the port is already in use

Sources: [README.md:49-59](), [apk.sh:276-278]()

## Configuration Types

The Frida Gadget supports multiple configuration types through its `interaction` property. The two main types are:

```mermaid
flowchart TD
    A["Frida Gadget\nConfiguration"] --> B["Listen Mode"]
    A --> C["Script Mode"]
    
    B -->|"Exposes frida-server\ncompatible interface"| D["Network\nInteraction"]
    D -->|"on_load: wait"| E["Blocks until\nclient connects"]
    D -->|"on_load: resume"| F["Continues execution\nimmediately"]
    
    C -->|"Executes JavaScript\nfrom file"| G["Autonomous\nOperation"]
    G -->|"on_change: reload"| H["Reloads script\nwhen modified"]
    G -->|"on_change: ignore"| I["Ignores file\nchanges"]
```

Sources: [README.md:44-47](), [README.md:64-75](), [apk.sh:276-279]()

### Configuration Options

| Option | Description | Valid Values | Default |
|--------|-------------|--------------|---------|
| `interaction.type` | Mode of operation | `"listen"`, `"script"` | `"listen"` |
| `interaction.address` | Listening address (listen mode) | IP address | `"127.0.0.1"` |
| `interaction.port` | Listening port (listen mode) | Port number | `27042` |
| `interaction.on_port_conflict` | Action when port is in use | `"fail"`, `"retry"` | `"fail"` |
| `interaction.on_load` | Whether to wait for client | `"wait"`, `"resume"` | `"wait"` |
| `interaction.path` | Script file path (script mode) | File path | None |
| `interaction.on_change` | Action when script file changes | `"reload"`, `"ignore"` | None |

Sources: [README.md:49-59](), [README.md:64-75]()

## Implementation in APK.sh

When you provide a configuration file using the `--gadget-conf` option, APK.sh handles it as follows:

```mermaid
flowchart LR
    A["User Command"] -->|"apk.sh patch --gadget-conf config.json"| B["apk_patch function"]
    B --> C["Check configuration file exists"]
    C --> D["Copy file to APK directory"]
    D -->|"Saved as"| E["libfrida-gadget.config.so"]
    E --> F["Packaged into final APK"]
    F -->|"On app start"| G["Frida Gadget loads config"]
```

The configuration file is copied to the APK directory structure alongside the Frida Gadget library itself. When the patched application starts, the Gadget loads this configuration file automatically.

Sources: [apk.sh:346-352]()

## Common Usage Patterns

### Network Listening Mode

This is the default mode, where Frida Gadget listens for incoming connections:

1. Patch your APK with Frida Gadget
2. Install the patched APK on your device
3. Connect to the Gadget using Frida tools: `frida -D [DEVICE_ID] -n [APP_NAME]`

Sources: [README.md:49-59](), [apk.sh:276-278]()

### Script Mode

For autonomous operation without requiring a connected client:

```json
{
  "interaction": {
    "type": "script",
    "path": "/data/local/tmp/script.js",
    "on_change": "reload"
  }
}
```

Usage workflow:
1. Create your script file (e.g., `/data/local/tmp/script.js`)
2. Patch APK with the configuration: `./apk.sh patch app.apk --arch arm --gadget-conf config.json`
3. Install the patched APK
4. The script executes automatically when the app starts

Sources: [README.md:66-75](), [README.md:77-98]()

### Script Console Output

When using Script mode, add the following code to your script to redirect `console.log` output to Android's logcat:

```javascript
// Print to logcat the console.log output
var android_log_write = new NativeFunction(
    Module.getExportByName(null, '__android_log_write'),
    'int',
    ['int', 'pointer', 'pointer']
);
var tag = Memory.allocUtf8String("[frida-script]");
console.log = function(str) {
    android_log_write(3, tag, Memory.allocUtf8String(str));
}
```

You can then monitor the output using: `adb logcat -s "frida-script"`.

Sources: [README.md:107-119]()

## Using with APK.sh Patch Command

To apply a configuration when patching an APK:

```
./apk.sh patch <apk_name> --arch <architecture> --gadget-conf <config_file.json>
```

For example:
```
./apk.sh patch example.apk --arch arm64 --gadget-conf listen_config.json
```

Sources: [apk.sh:25-27](), [apk.sh:759-765]()

## Technical Implementation Details

When APK.sh patches an application with Frida Gadget and a configuration file:

1. The Frida Gadget library (`libfrida-gadget.so`) is placed in the app's lib directory for the specified architecture
2. If a configuration is provided, it's copied as `libfrida-gadget.config.so` in the same directory
3. The app's code is modified to load the Frida Gadget library at startup
4. When the application starts, the Gadget automatically looks for and loads this configuration file

Sources: [apk.sh:346-352]()

## Troubleshooting

| Issue | Possible Solution |
|-------|-------------------|
| App crashes on startup | Ensure the architecture specified matches the device's architecture |
| Cannot connect to Gadget | Verify port is not blocked by firewall; check ADB port forwarding |
| Script not executing | Verify script path is accessible to the app; check logcat for errors |
| Configuration not applied | Confirm JSON syntax is valid; check file permissions |

## Best Practices

1. **Security Considerations**: Avoid exposing the Frida Gadget interface on non-localhost addresses in production environments.

2. **Performance**: For CPU-intensive applications, using `"on_load": "resume"` can prevent startup delays.

3. **Script Development**: When using script mode, enable `"on_change": "reload"` during development for quicker iteration.

4. **Permissions**: Ensure your app has appropriate permissions if the Frida scripts require them (e.g., Internet permission for network communication).

Sources: [README.md:471-502](), [apk.sh:472-502]()

---

# Page: Network Security Configuration

# Network Security Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [apk.sh](apk.sh)

</details>



## Purpose and Scope

This document explains how to use and understand the Network Security Configuration feature in apk.sh. This feature enables you to add a permissive network security configuration to Android applications, which is particularly useful when reverse engineering apps that use certificate pinning or other security mechanisms that might interfere with traffic analysis.

The Network Security Configuration feature is available in multiple commands within apk.sh and provides a simple way to override Android's default network security settings to facilitate debugging and analysis tasks.

## Overview

Android's Network Security Configuration is a security feature introduced in Android 7.0 (API level 24) that allows applications to customize their network security settings through an XML configuration file. It enables capabilities such as:

- Custom trust anchors (trusting specific certificate authorities)
- Certificate pinning configuration
- Cleartext traffic permissions
- Domain-specific security configurations

The apk.sh tool provides a simple flag (`-n` or `--net`) to add a permissive configuration that helps bypass these security measures during analysis.

```mermaid
flowchart TD
    A["Android App"] --> B["Network Security Configuration"]
    B --> C["Certificate Pinning"]
    B --> D["Custom Trust Anchors"]
    B --> E["Cleartext Traffic Settings"]
    B --> F["Debug-Override Settings"]
    
    G["apk.sh --net Flag"] -.-> H["Adds Permissive Configuration"]
    H -.-> C
    H -.-> D
    H -.-> E
    H -.-> F
    
    style A stroke-width:2px
    style B stroke-width:2px
    style G stroke-width:2px
    style H stroke-width:2px
```

Sources: [apk.sh:28-30]()

## Usage in apk.sh Commands

The network security configuration option can be used with multiple commands in apk.sh:

| Command | Usage | Description |
|---------|-------|-------------|
| `build` | `apk.sh build <APK_DIR> -n` | Adds permissive network config when rebuilding an APK |
| `patch` | `apk.sh patch <APK_FILE> --arch <ARCH> -n` | Adds network config while patching with Frida |
| `pull` | `apk.sh pull <PKG_NAME> --net` | Pulls an APK and adds network config during rebuild |
| `rename` | `apk.sh rename <APK_FILE> <PKG_NAME> --net` | Adds network config while renaming package |

Sources: [apk.sh:28-30](), [apk.sh:682-701](), [apk.sh:752-805](), [apk.sh:816-820](), [apk.sh:836-840]()

## Implementation Details

When the `-n` or `--net` flag is specified, apk.sh creates a `res/xml` directory in the decoded APK directory structure and adds a network security configuration file that makes the app trust user-installed certificates and allows cleartext traffic.

```mermaid
flowchart TD
    A["apk.sh build command\nwith -n flag"] --> B["apk_build() function"]
    B -->|"Checks for -n flag"| C{"Flag present?"}
    C -->|"Yes"| D["Create res/xml directory"]
    D --> E["Add network_security_config.xml"]
    E --> F["Update AndroidManifest.xml\nto reference config"]
    F --> G["Build APK with modified config"]
    C -->|"No"| G
    
    style A stroke-width:2px
    style B stroke-width:2px
    style G stroke-width:2px
```

Sources: [apk.sh:240-242](), [apk.sh:682-701]()

### Network Security Configuration XML Content

The permissive network security configuration created by apk.sh typically includes:

1. A default configuration that allows cleartext traffic
2. A debug-overrides section that trusts user-installed certificates
3. Base-config settings to specify trust anchors

Here's a representation of the typical XML structure:

```xml
<?xml version="1.0" encoding="utf-8"?>
<network-security-config>
    <base-config cleartextTrafficPermitted="true">
        <trust-anchors>
            <certificates src="system" />
            <certificates src="user" />
        </trust-anchors>
    </base-config>
    <debug-overrides>
        <trust-anchors>
            <certificates src="user" />
        </trust-anchors>
    </debug-overrides>
</network-security-config>
```

### AndroidManifest.xml Reference

For the network security configuration to be applied, the AndroidManifest.xml file must reference it. When using the `-n` flag, apk.sh adds the necessary attribute to the application tag:

```xml
<application 
    android:networkSecurityConfig="@xml/network_security_config"
    ... other attributes ...>
    ... application components ...
</application>
```

## Use Cases

### 1. Intercepting HTTPS Traffic for Analysis

When analyzing an application that uses certificate pinning, the network security configuration can be modified to trust user certificates, allowing tools like Burp Suite or Charles Proxy to intercept and inspect encrypted traffic.

### 2. Bypassing Certificate Pinning

Many applications implement certificate pinning to prevent MITM attacks. During security testing or reverse engineering, bypassing this protection is often necessary. The `-n` flag provides a simple way to achieve this.

### 3. Enabling Cleartext Traffic for Legacy Apps

Some applications that target newer Android versions might have cleartext traffic blocked by default. Adding a permissive network security configuration allows these applications to communicate over HTTP.

## Usage Examples

### Example 1: Patching an APK with Network Security Configuration

```bash
./apk.sh patch example.apk --arch arm64 -n
```

This command:
1. Decodes the APK
2. Creates the network security configuration
3. Patches the APK with Frida Gadget
4. Rebuilds the APK with the modified configuration

### Example 2: Pulling and Modifying an App with Network Security Configuration

```bash
./apk.sh pull com.example.app --net
```

This command:
1. Pulls the app from a connected device
2. Adds the permissive network security configuration
3. Rebuilds the APK

## Related Features

For more information about Frida Gadget configuration, which can be used alongside network security configuration, see [Frida Gadget Configuration](#3.2).

For details on how to work with split APKs, which may require different approaches to network security configuration, see [Working with Split APKs](#3.1).

Sources: [apk.sh:29-30](), [README.md:151-152]()

## Integration with Android's Security System

```mermaid
flowchart TD
    A["Android Security System"] --> B["Default Security Settings"]
    A --> C["App-specific\nSecurity Settings"]
    
    D["apk.sh"] -->|"--net flag"| E["network_security_config.xml"]
    E -->|"Overrides"| B
    E -->|"Adds to"| C
    
    F["AndroidManifest.xml"] -->|"References"| E
    
    G["Security Testing Tools"] -->|"Can now intercept"| H["App Network Traffic"]
    E -->|"Enables"| G
    
    style A stroke-width:2px
    style D stroke-width:2px
    style E stroke-width:2px
    style H stroke-width:2px
```

Sources: [apk.sh:240-242](), [README.md:151-152]()

## Conclusion

The Network Security Configuration feature in apk.sh provides a simple way to bypass security measures in Android applications for analysis and testing purposes. By adding a single flag (`-n` or `--net`) to various commands, you can quickly modify an application to trust user certificates and allow cleartext traffic, facilitating network traffic analysis and debugging.

---

# Page: System Architecture

# System Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apk.sh](apk.sh)

</details>



This document describes the internal system architecture of the apk.sh tool. It covers the core components, interaction patterns, and implementation details of the tool. For information about specific commands and their usage, see [Command Reference](#2).

## Overview

apk.sh is organized as a modular bash script that provides a command-line interface for manipulating Android APK files. The architecture follows a command-subcommand pattern with a central dispatcher that routes user commands to specialized functions.

```mermaid
flowchart TD
    User(["User"]) -->|"Command Input"| Main["apk.sh Main Script"]
    Main --> Dispatcher["Command Dispatcher"]
    
    Dispatcher -->|"pull"| PullFunc["apk_pull()"]
    Dispatcher -->|"decode"| DecodeFunc["apk_decode()"]
    Dispatcher -->|"build"| BuildFunc["apk_build()"] 
    Dispatcher -->|"patch"| PatchFunc["apk_patch()"]
    Dispatcher -->|"rename"| RenameFunc["apk_rename()"]
    Dispatcher -->|"sign"| SignFunc["apk_sign()"]
    
    PullFunc --> CoreUtils["Core Utilities"]
    DecodeFunc --> CoreUtils
    BuildFunc --> CoreUtils
    PatchFunc --> CoreUtils
    RenameFunc --> CoreUtils
    SignFunc --> CoreUtils
    
    CoreUtils -->|"manages"| ExtTools["External Tools"]
    CoreUtils -->|"uses"| FileSystem["File System"]
    
    subgraph "External Android SDK Tools"
    ExtTools -->|"invokes"| Apktool["apktool"]
    ExtTools -->|"invokes"| Apksigner["apksigner"]
    ExtTools -->|"invokes"| Zipalign["zipalign"]
    ExtTools -->|"invokes"| Adb["adb"]
    ExtTools -->|"invokes"| Dexpatch["dexpatch"]
    end
```

Sources: [apk.sh:42-865]()

## Core System Components

### 1. Configuration and Initialization 

The system initializes a home directory (`$APK_SH_HOME`) to store tools and temporary files. It defines paths to external tools and checks their availability during startup.

```mermaid
flowchart TD
    Init["Initialization"] -->|"creates"| HomeDir["$APK_SH_HOME (${HOME}/.apk.sh)"]
    Init -->|"defines"| ToolPaths["Tool Paths"]
    Init -->|"calls"| ToolCheck["check_apk_tools()"]
    
    HomeDir --> StoredTools["Stored Tools"]
    
    StoredTools -->|"contains"| Apktool["apktool_*.jar"]
    StoredTools -->|"contains"| Dexpatch["dexpatch-0.1.jar"]
    StoredTools -->|"contains"| Keystore["my-new.keystore"]
    StoredTools -->|"may contain"| SdkTools["SDK Tools"]
    
    ToolCheck -->|"calls if needed"| InstallTools["Tool Installation Functions"]
    
    InstallTools -->|"may install"| CmdlineTools["install_cmdlinetools()"]
    InstallTools -->|"may install"| BuildTools["install_buildtools()"]
    InstallTools -->|"may install"| PlatformTools["install_platformtools()"]
    InstallTools -->|"may download"| CheckDexpatch["check_dexpatch()"]
```

Sources: [apk.sh:42-78](), [apk.sh:88-192]()

### 2. Command Processing System

Commands follow a consistent parsing pattern, where the main script:
1. Identifies the subcommand
2. Validates required arguments
3. Parses optional flags
4. Calls the appropriate function

```mermaid
flowchart TD
    Input["User Input"] --> Parser["Command Parser"]
    
    Parser --> ValidateCmd["Validate Command"]
    ValidateCmd --> ValidateArgs["Validate Required Args"]
    ValidateArgs --> ParseFlags["Parse Optional Flags"]
    
    ParseFlags --> RouteToFunction["Route to Function"]
    
    RouteToFunction -->|"pull"| Pull["apk_pull()"]
    RouteToFunction -->|"decode"| Decode["apk_decode()"]
    RouteToFunction -->|"build"| Build["apk_build()"]
    RouteToFunction -->|"patch"| Patch["apk_patch()"]
    RouteToFunction -->|"rename"| Rename["apk_rename()"]
    RouteToFunction -->|"sign"| Sign["apk_sign()"]
    
    Pull -->|"returns"| ExitCode["Exit Code"]
    Decode -->|"returns"| ExitCode
    Build -->|"returns"| ExitCode
    Patch -->|"returns"| ExitCode
    Rename -->|"returns"| ExitCode
    Sign -->|"returns"| ExitCode
```

Sources: [apk.sh:662-865]()

### 3. Core Operation Functions

Each operation is implemented as a self-contained function that may call other functions as needed:

| Function | Purpose | May Call |
|----------|---------|----------|
| `apk_decode()` | Disassembles APK into readable files | - |
| `apk_build()` | Reassembles APK from directory | `apk_sign()` |
| `apk_sign()` | Signs and aligns APK | - |
| `apk_patch()` | Injects Frida Gadget into APK | `apk_decode()`, `apk_build()` |
| `apk_pull()` | Extracts APK from device | `apk_decode()`, `apk_build()` |
| `apk_rename()` | Changes package name | `apk_decode()`, `apk_build()` |

Sources: [apk.sh:221-654]()

### 4. Tool Management Subsystem

The tool management system handles external dependency checking and automatic installation when possible.

```mermaid
flowchart TD
    CheckTools["check_apk_tools()"] -->|"checks"| Apktool{"apktool available?"}
    
    Apktool -->|"No"| DownloadApktool["Download apktool"]
    Apktool -->|"Yes"| NextCheck1["Check next tool"]
    
    CheckTools -->|"checks"| Apksigner{"apksigner available?"}
    Apksigner -->|"No"| CheckBuildTools{"build-tools installed?"}
    Apksigner -->|"Yes"| NextCheck2["Check next tool"]
    
    CheckBuildTools -->|"No"| InstallBuildTools["install_buildtools()"]
    CheckBuildTools -->|"Yes"| UseBuildTools["Use local build-tools"]
    
    CheckTools -->|"checks"| Zipalign{"zipalign available?"}
    Zipalign -->|"No"| InstallBuildTools
    Zipalign -->|"Yes"| NextCheck3["Check next tool"]
    
    CheckTools -->|"checks"| Adb{"adb available?"}
    Adb -->|"No"| InstallPlatformTools["install_platformtools()"]
    Adb -->|"Yes"| NextCheck4["Check next tool"]
    
    InstallBuildTools -->|"may need"| InstallCmdlineTools["install_cmdlinetools()"]
    InstallPlatformTools -->|"may need"| InstallCmdlineTools
```

Sources: [apk.sh:88-134](), [apk.sh:137-192]()

## Key Processing Workflows

### 1. APK Patching Process

The APK patching process is one of the most complex operations, with two different patching modes:

```mermaid
flowchart TD
    PatchStart["apk_patch()"] -->|"receives"| Parameters["APK file, architecture, options"]
    
    Parameters --> DownloadGadget["Download Frida Gadget if needed"]
    DownloadGadget --> CheckMode{"NO_DIS flag?"}
    
    CheckMode -->|"Yes (Direct mode)"| DirectMode["Direct bytecode patching"]
    CheckMode -->|"No (Standard mode)"| StdMode["Decode APK"]
    
    DirectMode --> FindDex["Find target Activity in DEX"]
    FindDex --> PatchDex["Patch DEX with DEXpatch"]
    
    StdMode --> ExtractAPK["Decode APK with apktool"]
    ExtractAPK --> InjectSO["Inject Frida SO file"]
    InjectSO --> FindActivity["Find main Activity"]
    FindActivity --> PatchSmali["Patch Smali to load Frida"]
    
    PatchDex --> CheckResFlag{"NO_RES flag?"}
    PatchSmali --> CheckResFlag
    
    CheckResFlag -->|"No"| UpdateManifest["Add Internet permission"]
    CheckResFlag -->|"Yes"| SkipManifest["Skip manifest modification"]
    
    UpdateManifest --> RebuildAPK["Rebuild APK"]
    SkipManifest --> RebuildAPK
    
    RebuildAPK --> SignAPK["Sign patched APK"]
```

Sources: [apk.sh:276-509]()

### 2. Split APK Handling

The split APK handling is another complex process that merges multiple APK components:

```mermaid
flowchart TD
    PullStart["apk_pull()"] --> CheckSplit{"Is Split APK?"}
    
    CheckSplit -->|"No"| SinglePull["Pull single APK file"]
    CheckSplit -->|"Yes"| CreateDir["Create directory for split APKs"]
    
    CreateDir --> PullAll["Pull all split APKs"]
    PullAll --> DecodeAll["Decode all split APKs"]
    
    DecodeAll --> CopyFiles["Copy files from splits to base"]
    CopyFiles --> FixResources["Fix resource identifiers"]
    FixResources --> DisableSplitting["Disable APK splitting in manifest"]
    
    DisableSplitting --> RebuildCombined["Build combined APK"]
    RebuildCombined --> SignFinal["Sign final APK"]
    
    SinglePull --> Done["Complete"]
    SignFinal --> Done
```

Sources: [apk.sh:512-634]()

### 3. Build and Sign Process

The build and sign process is a fundamental workflow used by multiple commands:

```mermaid
flowchart TD
    BuildStart["apk_build()"] -->|"invokes"| Apktool["Run apktool build"]
    Apktool -->|"creates"| UnsignedAPK["Unsigned APK"]
    UnsignedAPK -->|"passed to"| SignProcess["apk_sign()"]
    
    SignProcess -->|"runs"| Zipalign["Align APK with zipalign"]
    Zipalign -->|"creates"| AlignedAPK["Aligned APK"]
    
    AlignedAPK -->|"checks"| KeystoreCheck{"Keystore exists?"}
    
    KeystoreCheck -->|"No"| GenerateKeystore["Generate new keystore"]
    KeystoreCheck -->|"Yes"| UseKeystore["Use existing keystore"]
    
    GenerateKeystore --> SignAPK["Sign APK with apksigner"]
    UseKeystore --> SignAPK
    
    SignAPK -->|"creates"| SignedAPK["Signed APK"]
    SignedAPK -->|"replaces"| FinalAPK["Replace original with signed version"]
```

Sources: [apk.sh:231-248](), [apk.sh:250-272]()

## Utility System

The system includes several utility functions that support the core operations:

| Function | Purpose |
|----------|---------|
| `run()` | Execute commands and handle errors |
| `exit_if_not_exist()` | Validate file existence |
| `is_not_installed()` | Check if a command is available |
| `print_()` | Debug logging (disabled by default) |

Sources: [apk.sh:52-55](), [apk.sh:195-219]()

## File and Directory Structure

```mermaid
flowchart TD
    APK_SH_HOME["$APK_SH_HOME (${HOME}/.apk.sh)"] -->|"contains"| Tools["Tools"]
    Tools -->|"contains"| Apktool["apktool_*.jar"]
    Tools -->|"contains"| Dexpatch["dexpatch-0.1.jar"]
    Tools -->|"contains"| Keystore["my-new.keystore"]
    
    APK_SH_HOME -->|"may contain"| SDK["Android SDK Components"]
    SDK -->|"contains"| CmdlineTools["cmdline-tools/"]
    SDK -->|"contains"| SdkRoot["sdk_root/"]
    
    SdkRoot -->|"contains"| BuildTools["build-tools/33.0.1/"]
    SdkRoot -->|"contains"| PlatformTools["platform-tools/"]
    
    BuildTools -->|"contains"| ApksignerTool["apksigner"]
    BuildTools -->|"contains"| ZipalignTool["zipalign"]
    BuildTools -->|"contains"| AaptTool["aapt"]
    
    PlatformTools -->|"contains"| AdbTool["adb"]
    
    APK_SH_HOME -->|"may contain"| FridaGadgets["Frida Gadgets"]
    FridaGadgets -->|"contains"| ARM["frida-gadget-*-android-arm.so"]
    FridaGadgets -->|"contains"| ARM64["frida-gadget-*-android-arm64.so"]
    FridaGadgets -->|"contains"| X86["frida-gadget-*-android-x86.so"]
    FridaGadgets -->|"contains"| X86_64["frida-gadget-*-android-x86_64.so"]
```

Sources: [apk.sh:46-78]()

## Component Interactions

### Command Execution Flow

```mermaid
sequenceDiagram
    participant User
    participant Main as apk.sh Main Script
    participant Dispatcher as Command Dispatcher
    participant Operation as Operation Function
    participant Utils as Utility Functions
    participant External as External Tools
    
    User->>Main: Invoke with command and args
    Main->>Main: Initialize environment
    Main->>Main: Check tool dependencies
    Main->>Dispatcher: Route command
    
    Dispatcher->>Dispatcher: Parse and validate args
    Dispatcher->>Operation: Call operation function
    
    Operation->>Utils: Call utility functions
    Utils->>External: Invoke external tools
    External-->>Utils: Return results
    Utils-->>Operation: Process results
    
    Operation-->>Dispatcher: Return status
    Dispatcher-->>Main: Return exit code
    Main-->>User: Display output
```

Sources: [apk.sh:662-865]()

## Error Handling System

The error handling system is designed to fail fast and provide clear error messages:

1. The `run()` function executes commands and checks return values
2. On error, it displays the failed command and exits
3. The `exit_if_not_exist()` function validates file/directory existence
4. Command processing validates required arguments before execution

Sources: [apk.sh:202-219]()

## Conclusion

The apk.sh tool follows a modular architecture with clear separation of concerns. Each operation is implemented as a discrete function that can be called independently or as part of a larger workflow. The system manages external dependencies and handles complex APK manipulations through specialized functions.

For more details on specific components:
- See [Dependencies and Tools](#4.1) for information on external tool management
- See [APK Patching Process](#4.2) for deep details on Frida Gadget injection
- See [Split APK Handling](#4.3) for more about merging app bundles

---

# Page: Dependencies and Tools

# Dependencies and Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apk.sh](apk.sh)

</details>



This document describes how `apk.sh` manages external dependencies and tools required for APK manipulation operations. It covers the detection, installation, and configuration of all necessary components for the tool to function properly.

## Overview

`apk.sh` relies on several external tools to perform APK-related operations. Rather than requiring users to manually install dependencies, the script implements an automated dependency management system that checks for required tools and installs them when necessary. This approach ensures a smooth user experience while maintaining a modular architecture that leverages established Android SDK utilities.

Sources: [apk.sh:43-67]()

## Dependency Management Architecture

The dependency management in `apk.sh` follows a detect-then-install approach. The script first checks if required tools are available through the system PATH or in its local installation directory. If a dependency is missing, the appropriate installation function is triggered automatically.

```mermaid
flowchart TD
    A["apk.sh Initialization"] --> B["check_apk_tools()"]
    A --> C["check_dexpatch()"]
    
    B --> D{"Is apktool\navailable?"}
    D -->|"No"| E["Download apktool"]
    
    B --> F{"Is apksigner\navailable?"}
    F -->|"No"| G["Install build-tools"]
    
    B --> H{"Is zipalign\navailable?"}
    H -->|"No"| I["Install build-tools"]
    
    B --> J{"Is adb\navailable?"}
    J -->|"No"| K["Install platform-tools"]
    
    C --> L{"Is DEXpatch\navailable?"}
    L -->|"No"| M["Download DEXpatch"]
    
    G --> N["install_buildtools()"]
    I --> N
    N --> O["install_cmdlinetools()"]
    
    K --> P["install_platformtools()"]
    P --> O
```

Sources: [apk.sh:137-193](), [apk.sh:88-97]()

## Required Dependencies

The script relies on the following external tools to execute its operations:

| Tool | Purpose | Installation Source | Default Location |
|------|---------|---------------------|------------------|
| apktool | Decode and build APKs | GitHub | `$APK_SH_HOME/apktool_$VERSION.jar` |
| apksigner | Sign APKs after building | Android SDK | `$BUILD_TOOLS/apksigner` |
| zipalign | Optimize APKs for better runtime performance | Android SDK | `$BUILD_TOOLS/zipalign` |
| aapt | Android Asset Packaging Tool for resource handling | Android SDK | `$BUILD_TOOLS/aapt` |
| adb | Android Debug Bridge for device communication | Android SDK | `$PLATFORM_TOOLS/adb` |
| DEXpatch | Direct DEX file modification without disassembly | GitHub | `$APK_SH_HOME/dexpatch-0.1.jar` |
| unxz | Extract compressed .xz files | System package | System PATH |
| unzip | Extract .zip files | System package | System PATH |

Sources: [apk.sh:58-84](), [apk.sh:182-191]()

## Dependency Integration with APK Operations

Each dependency is used by specific APK manipulation operations. The following diagram shows how these dependencies integrate with the main command functions:

```mermaid
flowchart LR
    subgraph "Main Operations"
        decode["apk_decode()"]
        build["apk_build()"]
        sign["apk_sign()"]
        pull["apk_pull()"]
        patch["apk_patch()"]
        rename["apk_rename()"]
    end
    
    subgraph "External Tools"
        apktool["apktool.jar"]
        apksigner["apksigner"]
        zipalign["zipalign"]
        aapt["aapt"]
        adb["adb"]
        dexpatch["dexpatch.jar"]
    end
    
    decode --> apktool
    build --> apktool
    build --> sign
    sign --> zipalign
    sign --> apksigner
    pull --> adb
    patch --> apktool
    patch --> dexpatch
    patch --> aapt
    rename --> apktool
    
    classDef operation fill:#f9f,stroke:#333;
    classDef tool fill:#bbf,stroke:#333;
    class decode,build,sign,pull,patch,rename operation;
    class apktool,apksigner,zipalign,aapt,adb,dexpatch tool;
```

Sources: [apk.sh:221-273](), [apk.sh:276-509](), [apk.sh:512-633]()

## Dependency Detection and Installation

### Local Installation Directory

All downloaded dependencies are stored in a dedicated directory structure:

```
~/.apk.sh/
├── apktool_[version].jar       # Latest apktool from GitHub
├── dexpatch-0.1.jar            # DEXpatch tool
├── my-new.keystore             # Generated APK signing keystore
├── cmdline-tools/              # Android SDK command line tools
└── sdk_root/                   # Android SDK components
    ├── build-tools/33.0.1/     # Contains apksigner, zipalign, aapt
    └── platform-tools/         # Contains adb
```

Sources: [apk.sh:43-67](), [apk.sh:256-262]()

### Installation Functions

The script uses several specialized functions to install dependencies when they're not found:

#### check_apk_tools()

This function is the main entry point for dependency checking. It verifies the presence of all required Android SDK tools and triggers installation when needed.

Sources: [apk.sh:137-193]()

#### check_dexpatch()

This specialized function checks for and installs the DEXpatch tool from GitHub, used for direct bytecode manipulation.

Sources: [apk.sh:88-97]()

#### install_cmdlinetools()

Downloads and extracts the Android SDK command-line tools, which are required for installing other SDK components.

Sources: [apk.sh:99-106]()

#### install_buildtools()

Uses the Android SDK command-line tools to install the build-tools package containing apksigner, zipalign, and aapt.

Sources: [apk.sh:108-121]()

#### install_platformtools()

Uses the Android SDK command-line tools to install the platform-tools package containing adb.

Sources: [apk.sh:123-134]()

### Version Management

The script handles version management in different ways for different tools:

1. **apktool**: Automatically fetches the latest version number from GitHub API
   ```
   APKTOOL_VER=`wget https://api.github.com/repos/iBotPeaches/Apktool/releases/latest -q -O - | grep -Po "tag_name\": \"v\K.*?(?=\")"`
   ```

2. **DEXpatch**: Uses a fixed version (0.1)
   ```
   DEXPATCH_PATH="$APK_SH_HOME/dexpatch-0.1.jar"
   ```

3. **Android build-tools**: Uses a fixed version (33.0.1)
   ```
   BUILDTOOLS_VER="33.0.1"
   ```

4. **Frida gadget**: Downloads the latest version during patching operations
   ```
   GADGET_VER=`wget https://api.github.com/repos/frida/frida/releases/latest -q -O - | grep -Po "tag_name\": \"\K.*?(?=\")"`
   ```

Sources: [apk.sh:58-65](), [apk.sh:62](), [apk.sh:64](), [apk.sh:295]()

## Path Resolution Logic

The script uses a smart path resolution system to check for tools in both system-wide installations and its local installation directory:

```bash
if [ ! -d "$BUILD_TOOLS" ]; then
    APKSIGNER="apksigner"
    ZIPALIGN="zipalign"
    AAPT="aapt"
else
    APKSIGNER="$BUILD_TOOLS/apksigner"
    ZIPALIGN="$BUILD_TOOLS/zipalign"
    AAPT="$BUILD_TOOLS/aapt"
fi

if [ ! -d "$PLATFORM_TOOLS" ]; then
    ADB="adb"
else
    ADB="$PLATFORM_TOOLS/adb"
fi
```

This approach allows the script to use system-installed tools when available but fall back to its local installations when necessary.

Sources: [apk.sh:70-84]()

## Keystore Management

For APK signing operations, the script requires a keystore. If one doesn't exist, it automatically generates a new keystore with default values:

```bash
KS="$APK_SH_HOME/my-new.keystore"
if [ ! -f "$KS" ]; then
    echo "[!] Keystore does not exist!"
    echo "[>] Generating keystore..."
    keytool -genkey -v -keystore $KS -alias alias_name -keyalg RSA -keysize 2048 -validity 10000 -storepass password -keypass password -noprompt -dname "CN=noway, OU=ID, O=Org, L=Blabla, S=Blabla, C=US"
else
    echo "[>] A Keystore exist!"
fi
```

Sources: [apk.sh:256-262]()

## Utility Helper Functions

Several helper functions are used to simplify dependency management:

### is_not_installed()

Checks if a command is available in the system path:

```bash
is_not_installed() {
    if [ -z `command -v $1 2>/dev/null` ]; then
        return 0
    fi
    return 1
}
```

Sources: [apk.sh:195-200]()

### run()

Executes a command and exits with an error message if the command fails:

```bash
run(){
    if ! eval "$1"; then
        echo "[>] Sorry!"
        echo "[!] $1 return errors!"
        echo "[>] Bye!"
        exit 1
    fi
}
```

Sources: [apk.sh:202-209]()

### exit_if_not_exist()

Checks if a file or directory exists and exits with an error message if it doesn't:

```bash
exit_if_not_exist(){
    if [ ! -f "$1" ]; then
        if [ ! -d "$1" ]; then
        echo "[!] File $1 not found!"
        echo "[>] Bye!"
        exit 1
        fi
    fi
}
```

Sources: [apk.sh:211-219]()

## Related Documentation

For more information about how these dependencies are used in specific operations:

- For APK patching details, see [APK Patching Process](#4.2)
- For handling split APKs, see [Split APK Handling](#4.3)
- For installation issues, see [Installation Guide](#5)
- For troubleshooting dependency problems, see [Troubleshooting](#6)

---

# Page: APK Patching Process

# APK Patching Process

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apk.sh](apk.sh)

</details>



## Purpose and Scope

This document provides a technical explanation of how the APK patching functionality works in the apk.sh tool. The patching process injects the Frida Gadget into Android applications to enable dynamic instrumentation and analysis. For information about configuring the Frida Gadget itself, see [Frida Gadget Configuration](#3.2). For information about using the patch command, see [Patch Command](#2.4).

## Overview of the Patching Process

The APK patching process modifies an Android application package to load the Frida Gadget when the application starts. This enables runtime instrumentation and dynamic analysis of the application without requiring a rooted device.

```mermaid
flowchart TD
    A["apk_patch function"] --> B["Download Frida Gadget"]
    B --> C{"Patching Method?"}
    C -->|"Direct bytecode\n(--no-src flag)"| D["DEXPatch Method"]
    C -->|"Default method"| E["Smali Method"]
    
    D --> D1["Search target Activity in DEX files"]
    D1 --> D2["Patch DEX using DEXPatch tool"]
    
    E --> E1["Decode APK with apktool"]
    E1 --> E2["Inject Frida Gadget .so file"]
    E2 --> E3["Find main Activity"]
    E3 --> E4["Patch smali code to load Frida Gadget"]
    
    D2 --> F{"NO_RES flag set?"}
    E4 --> F
    
    F -->|"No"| G["Add Internet permission to manifest"]
    F -->|"Yes"| H["Skip manifest modification"]
    
    G --> I["Build patched APK"]
    H --> I
    
    I --> J["Sign APK"]
```

Sources: [apk.sh:276-510]()

## Frida Gadget Preparation

Before patching the APK, the tool prepares the Frida Gadget binary appropriate for the target architecture.

```mermaid
flowchart TD
    A["Determine target architecture"] --> B{"Gadget exists?"}
    B -->|"No"| C["Download Frida Gadget from GitHub"]
    B -->|"Yes"| D["Use existing Gadget"]
    C --> E["Extract .xz compressed Gadget"]
    D --> F["Prepare Gadget for injection"]
    E --> F
```

The tool supports the following architectures:
- arm (armeabi, armeabi-v7a)
- arm64 (arm64-v8a)
- x86
- x86_64

The Frida Gadget is downloaded from the official Frida GitHub repository if it doesn't already exist in the tool's home directory.

Sources: [apk.sh:293-340]()

## Patching Methods

The tool offers two distinct methods for patching APKs, each with different tradeoffs between speed and reliability.

### Direct Bytecode Patching

When the `--no-src` flag is specified, the tool uses a direct bytecode patching approach that's faster but potentially less robust than full disassembly.

```mermaid
flowchart TD
    A["Direct Bytecode Patching"] --> B["Locate DEX file containing main Activity"]
    B --> C["Invoke DEXPatch to modify bytecode"]
    C --> D["Inject Frida loading code"]
    D --> E["Replace original DEX with patched version"]
```

This method:
1. Searches for the main Activity's class in all DEX files
2. Uses the DEXPatch tool to directly modify the DEX bytecode
3. Avoids complete disassembly/reassembly of the APK's code

Sources: [apk.sh:366-382](), [apk.sh:89-97]()

### Smali Code Modification

The default patching method disassembles the APK to smali code, modifies it, and then reassembles.

```mermaid
flowchart TD
    A["Smali Code Modification"] --> B["Disassemble APK to smali code"]
    B --> C["Create native libs directory for architecture"]
    C --> D["Copy Frida Gadget to lib directory"]
    D --> E["Locate main Activity smali file"]
    E --> F{"Static constructor exists?"}
    F -->|"Yes"| G["Insert loadLibrary call after .locals"]
    F -->|"No"| H["Create new static constructor"]
    G --> I["Rebuild APK"]
    H --> I
```

Key steps in this process:
1. Place the Frida Gadget shared object in the appropriate lib directory for the target architecture
2. Find the main Activity class that's launched on application startup
3. Add code to load the Frida Gadget in the static constructor section
4. Handle both existing and missing static constructors

Sources: [apk.sh:383-471]()

## Modifying AndroidManifest.xml

Unless the `--no-res` flag is set, the tool modifies the AndroidManifest.xml file to ensure the patched application works correctly.

```mermaid
flowchart TD
    A["Check NO_RES flag"] -->|"Flag not set"| B["Check if Internet permission exists"]
    B --> C{"Permission exists?"}
    C -->|"No"| D["Add Internet permission to AndroidManifest.xml"]
    C -->|"Yes"| E["Skip permission modification"]
    A -->|"Flag set"| E
    
    D --> F["Set extractNativeLibs to true"]
    E --> F
```

The manifest modifications include:
1. Adding the `INTERNET` permission if not present (required for Frida to communicate)
2. Setting `android:extractNativeLibs="true"` to prevent installation failures

Sources: [apk.sh:472-502]()

## Building and Signing the Patched APK

After all modifications are complete, the tool rebuilds and signs the APK.

```mermaid
flowchart TD
    A["Configure build options"] --> B["Call apk_build function"]
    B --> C["Build APK using apktool"]
    C --> D["Call apk_sign function"]
    D --> E["Align APK with zipalign"]
    E --> F["Sign APK with keystore"]
    F --> G["Replace original APK with signed version"]
```

The build and sign process:
1. Configures build options including output filename (adding `.gadget` suffix)
2. Invokes apktool to rebuild the APK
3. Aligns the APK using zipalign
4. Signs the APK with a keystore (creating one if needed)

Sources: [apk.sh:505-508](), [apk.sh:230-248](), [apk.sh:250-272]()

## Command-line Usage

The patch command can be invoked with various options to control the patching process:

```
apk.sh patch [APK FILE] [FLAGS]
```

| Flag | Description |
|------|-------------|
| `-a, --arch <arch>` | Specify target architecture (required) |
| `-g, --gadget-conf <json_file>` | Provide a Frida Gadget configuration file |
| `-n, --net` | Add permissive network security configuration |
| `-r, --no-res` | Skip decoding/rebuilding resources |
| `-s, --no-src` | Use direct bytecode patching instead of disassembly |
| `--only-main-classes` | Only disassemble main DEX classes |

The patching process can be customized based on application requirements and the specific analysis goals.

Sources: [apk.sh:16-38](), [apk.sh:737-806]()

## Technical Implementation Details

The patching mechanism injects code into the Android application's startup sequence to load the Frida Gadget library:

1. For smali-based patching, the code inserted is:
   ```smali
   const-string v0, "frida-gadget"
   invoke-static {v0}, Ljava/lang/System;->loadLibrary(Ljava/lang/String;)V
   ```

2. For direct bytecode patching, the DEXPatch tool inserts equivalent bytecode instructions

The patching process preserves the application's functionality while enabling dynamic instrumentation through Frida.

Sources: [apk.sh:446-450](), [apk.sh:374-377]()

---

# Page: Split APK Handling

# Split APK Handling

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apk.sh](apk.sh)

</details>



## Purpose and Scope

This document explains the technical implementation of split APK handling in apk.sh. It covers how the system detects, extracts, processes, and combines split APKs into a single APK file for easier manipulation. For information about using split APKs in workflows, see [Working with Split APKs](#3.1).

## Introduction to Split APKs

Split APKs (also known as Android App Bundles) are a distribution format where a single application is divided into multiple APK files. Each file contains different components of the application, such as:

- **Base APK**: Contains the core application code and resources
- **Configuration APKs**: Device-specific resources (screen density, CPU architecture, language)
- **Dynamic Feature APKs**: On-demand downloadable features

While this approach optimizes app delivery on Google Play, it complicates application analysis and modification. The apk.sh tool provides functionality to combine these splits into a single APK.

Sources: [apk.sh:516-520]()

## Split APK Detection Flow

```mermaid
flowchart TD
    A["apk_pull(package_name)"] --> B{"Multiple APK files?"}
    B -->|"Yes (Split APK)"| C["Create split_apks directory"]
    B -->|"No (Single APK)"| D["Pull single APK file"]
    C --> E["Pull all split APKs"]
    D --> Z["Return single APK"]
    E --> F["Process split APKs"]
    F --> G["Return combined APK"]
```

Sources: [apk.sh:512-634]()

## Detection and Extraction

When pulling an APK using the `pull` command, apk.sh first checks if the application uses split APKs:

1. The system queries the device for the package path using ADB
2. If multiple APK paths are returned, it identifies this as a split APK
3. A new directory is created to store all components
4. Each split APK is pulled from the device

```mermaid
sequenceDiagram
    participant User
    participant apk.sh as "apk.sh"
    participant ADB as "ADB"
    participant Device

    User->>apk.sh: pull package_name
    apk.sh->>ADB: shell pm path package_name
    ADB->>Device: Query package paths
    Device->>ADB: Return paths list
    ADB->>apk.sh: Return paths list
    
    alt Multiple APK paths
        apk.sh->>apk.sh: Create split_dir
        loop For each APK path
            apk.sh->>ADB: pull APK
            ADB->>Device: Request APK file
            Device->>ADB: Return APK file
            ADB->>apk.sh: Save APK to split_dir
        end
    else Single APK path
        apk.sh->>ADB: pull APK
        ADB->>Device: Request APK file
        Device->>ADB: Return APK file
        ADB->>apk.sh: Save APK to current directory
    end
    
    apk.sh->>User: Return APK file location
```

Sources: [apk.sh:512-546]()

## Split APK Processing Architecture

```mermaid
flowchart TD
    A["Split APKs"] --> B["Decode all APKs"]
    B --> C["Copy files to base APK"]
    C --> D["Fix resource identifiers"]
    D --> E["Modify AndroidManifest.xml"]
    E --> F["Build combined APK"]
    F --> G["Sign APK"]
    
    subgraph "File Operations"
    C
    end
    
    subgraph "Resource Handling"
    D
    end
    
    subgraph "Manifest Modifications"
    E1["Disable APK splitting"]
    E2["Enable native library extraction"]
    E --> E1
    E --> E2
    end
```

Sources: [apk.sh:547-624]()

## Decoding Process

Each split APK is decoded separately using apktool with specific options:

1. The system calls `apktool decode` with `--resource-mode dummy` option
2. This creates a directory for each APK with its disassembled code and resources
3. The dummy resource mode ensures resource IDs are preserved

```
APKTOOL_DECODE_OPTS="--resource-mode dummy -o $APK_DIR 1>/dev/null"
```

Sources: [apk.sh:539-546]()

## File Merging Mechanism

```mermaid
flowchart LR
    A["Split APKs"] --> B{"For each split APK"}
    B --> C{"Is base.apk?"}
    C -->|"Yes"| B
    C -->|"No"| D{"For each file/directory"}
    D --> E{"Skip file?"}
    E -->|"Yes\n(AndroidManifest.xml,\napktool.yml,\noriginal/)"| D
    E -->|"No"| F{"Is res directory?"}
    F -->|"Yes"| G["Copy non-XML resources"]
    F -->|"No"| H["Copy to base APK"]
    G --> D
    H --> D
    D -->|"All processed"| B
```

After decoding, the system combines the files:

1. It skips processing the base.apk (which serves as the destination)
2. For each split APK:
   - Skips AndroidManifest.xml, apktool.yml, and original/ directory
   - For the res/ directory, only copies non-XML resources
   - Copies all other files and directories to the base APK

This selective copying preserves the base APK structure while incorporating components from splits.

Sources: [apk.sh:547-577]()

## Resource ID Resolution

One of the most complex parts of the process is fixing resource identifiers:

1. When splitting apps, resource IDs may conflict across APKs
2. During the decode process, apktool marks unknown resources as "APKTOOL_DUMMY_xxx"
3. The system scans public.xml files across all split APKs to find actual resource names
4. It creates a mapping from dummy names to real names
5. This mapping is used to replace all dummy references in XML files

```mermaid
flowchart TD
    A["Find DUMMY IDs in base/res/values/public.xml"] --> B["For each DUMMY ID"]
    B --> C["Find DUMMY_NAME in base APK"]
    C --> D["Find REAL_NAME in other split APKs"]
    D --> E["Add to replacement mapping"]
    E --> B
    B -->|"All processed"| F["Replace in all XML files"]
```

Sources: [apk.sh:578-602]()

## Manifest Modifications

Several critical changes are made to the AndroidManifest.xml file in the base APK:

1. **Disable APK splitting**: This ensures the application can function as a single APK
   - `android:isSplitRequired="false"`
   - `com.android.vending.splits.required="false"`

2. **Enable native library extraction**: Prevents installation errors
   - `android:extractNativeLibs="true"`

These changes are necessary for the combined APK to work properly on devices.

Sources: [apk.sh:606-619]()

## Table of Split APK Processing Steps

| Step | Purpose | Implementation |
|------|---------|---------------|
| Detection | Identify split APKs | Count paths returned by `adb shell pm path` |
| Extraction | Pull all APK components | Create directory and use `adb pull` for each path |
| Decoding | Convert to editable format | Use apktool with `--resource-mode dummy` |
| File Merging | Combine components | Copy files from splits to base, exclude specific files |
| Resource Resolution | Fix resource references | Map dummy IDs to real names and replace in XMLs |
| Manifest Modification | Ensure compatibility | Disable splitting, enable lib extraction |
| Rebuilding | Create combined APK | Build with apktool and sign |

Sources: [apk.sh:512-624]()

## Code Flow Diagram

```mermaid
sequenceDiagram
    participant User
    participant apk_pull as "apk_pull()"
    participant apktool as "apktool"
    participant apk_build as "apk_build()"
    participant apk_sign as "apk_sign()"
    
    User->>apk_pull: Pull package
    
    alt Split APK detected
        apk_pull->>apk_pull: Create split_dir
        loop For each split APK
            apk_pull->>apktool: Decode APK
        end
        
        apk_pull->>apk_pull: Copy files to base
        apk_pull->>apk_pull: Fix resource IDs
        apk_pull->>apk_pull: Modify manifest
        
        apk_pull->>apk_build: Build combined APK
        apk_build->>apk_sign: Sign APK
        apk_sign->>User: Return signed APK
    else Single APK
        apk_pull->>User: Return pulled APK
    end
```

Sources: [apk.sh:512-634](), [apk.sh:221-273]()

## Implementation Details

### Resource ID Mapping

The system identifies dummy resource names by:

1. Extracting resource IDs from the base APK's public.xml
2. For each ID, finding the associated dummy name in the base APK
3. Finding the real name in other split APKs
4. Creating a sed replacement file
5. Using sed to replace all occurrences in XML files

This approach ensures that resource references remain valid after combining APKs.

```
# Find all DUMMY_NAME/REAL_NAME pairs and create replacement file
grep -rl "APKTOOL_DUMMY_" --include "*\.xml" $SPLIT_DIR"/base" | xargs sed -i -f $SPLIT_DIR"/DUMMY_REPLACEMENT.txt"
```

Sources: [apk.sh:578-602]()

### Manifest Modifications

The system makes two critical changes to the AndroidManifest.xml:

1. Disables APK splitting by changing configuration values:
   ```
   sed -i "s/android:isSplitRequired=\"true\"/android:isSplitRequired=\"false\"/g" $MANIFEST_PATH
   sed -i "/com.android.vending.splits.required/s/true/false/g" $MANIFEST_PATH
   ```

2. Enables native library extraction to prevent installation errors:
   ```
   sed -i "s/android:extractNativeLibs=\"false\"/android:extractNativeLibs=\"true\"/g" $MANIFEST_PATH
   ```

Sources: [apk.sh:606-619]()

## Technical Limitations

1. **Complex Resource Handling**: The resource ID resolution may not handle all edge cases, particularly with complex resource dependencies.

2. **Feature Module Limitations**: Dynamic feature modules may lose their on-demand functionality when combined.

3. **Size Constraints**: The combined APK will be larger than any individual split APK, which may cause issues on devices with limited storage.

4. **Compatibility**: Some applications heavily rely on split APK functionality and may not function correctly when combined.

Sources: [apk.sh:578-624]()

## Rebuild and Sign Process

After combining the split APKs:

1. The system calls `apk_build` to rebuild the base APK directory
2. The build command uses the `--use-aapt2` flag for better resource handling
3. The `apk_sign` function is automatically called to sign the newly built APK
4. The final APK is named "file.single.apk" by default

Sources: [apk.sh:621-624](), [apk.sh:233-248](), [apk.sh:250-272]()

---

# Page: Installation Guide

# Installation Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [apk.sh](apk.sh)

</details>



This document provides comprehensive instructions for installing and setting up `apk.sh`, a command-line utility for Android APK manipulation. This guide covers obtaining the source code, setting up the required environment, and ensuring all dependencies are properly installed.

## Prerequisites

Before installing `apk.sh`, ensure your system meets the following requirements:

| Requirement | Description |
|-------------|-------------|
| Operating System | Linux-based system (primarily tested on Ubuntu/Debian) |
| Bash | Version 3.x or higher |
| Network Connection | Required for first-time setup to download dependencies |
| Disk Space | Approximately 1GB for SDK tools and dependencies |

### Required Dependencies

`apk.sh` requires several external tools to function properly:

```mermaid
flowchart TB
    A["apk.sh Dependencies"]
    
    B["External Tools"]
    C["Android SDK Components"]
    
    A --> B
    A --> C
    
    B --> B1["unxz/xz-utils"]
    B --> B2["unzip"]
    
    C --> C1["apktool"]
    C --> C2["Android Build Tools"]
    C --> C3["Android Platform Tools"]
    C --> C4["DEXPatch"]
    
    C2 --> C21["apksigner"]
    C2 --> C22["zipalign"] 
    C2 --> C23["aapt"]
    
    C3 --> C31["adb"]
```

Sources: [apk.sh:58-192]()

## Installation Steps

### 1. Obtain the Source Code

Clone the repository from GitHub:

```bash
git clone https://github.com/ax/apk.sh.git
cd apk.sh
```

### 2. Set Up Execution Permissions

Make the script executable:

```bash
chmod +x apk.sh
```

### 3. First Run and Dependency Setup

The first time you run `apk.sh`, it will:
1. Create its home directory at `$HOME/.apk.sh`
2. Check for required dependencies
3. Automatically download and install missing components

```mermaid
sequenceDiagram
    participant User
    participant "apk.sh"
    participant "Internet"
    participant "$HOME/.apk.sh"
    
    User->>+"apk.sh": First run (any command)
    "apk.sh"->>+"$HOME/.apk.sh": Create directory if needed
    "$HOME/.apk.sh"-->>-"apk.sh": Directory ready
    
    "apk.sh"->>+"apk.sh": check_apk_tools()
    Note over "apk.sh": Check for apktool, apksigner,<br/>zipalign, aapt, and adb
    
    alt Missing apktool
        "apk.sh"->>Internet: Download latest apktool
        Internet-->>+"$HOME/.apk.sh": Store apktool_VERSION.jar
    end
    
    alt Missing Build Tools
        "apk.sh"->>Internet: Download SDK command-line tools
        Internet-->>+"$HOME/.apk.sh": Store SDK tools
        "apk.sh"->>+"apk.sh": install_buildtools()
        "apk.sh"->>Internet: Download build-tools
        Internet-->>+"$HOME/.apk.sh": Store build-tools
    end
    
    alt Missing Platform Tools
        "apk.sh"->>+"apk.sh": install_platformtools()
        "apk.sh"->>Internet: Download platform-tools
        Internet-->>+"$HOME/.apk.sh": Store platform-tools
    end
    
    "apk.sh"->>+"apk.sh": check_dexpatch()
    alt Missing DEXPatch
        "apk.sh"->>Internet: Download DEXPatch
        Internet-->>+"$HOME/.apk.sh": Store dexpatch-0.1.jar
    end
    
    "apk.sh"-->>-User: Tool ready for use
```

Sources: [apk.sh:88-193](), [apk.sh:659-660]()

## Environment Structure

After installation, `apk.sh` creates the following directory structure:

```
$HOME/.apk.sh/
├── apktool_VERSION.jar
├── dexpatch-0.1.jar
├── sdk_root/
│   ├── build-tools/33.0.1/
│   │   ├── apksigner
│   │   ├── zipalign
│   │   └── aapt
│   └── platform-tools/
│       └── adb
├── cmdline-tools/
│   └── bin/
│       └── sdkmanager
└── my-new.keystore (generated during first signing)
```

Sources: [apk.sh:46-78](), [apk.sh:251-272]()

## Dependency Management

### Automatic Dependency Resolution

`apk.sh` handles most dependencies automatically through these key functions:

| Function | Purpose |
|----------|---------|
| `check_apk_tools()` | Verifies and installs apktool, apksigner, zipalign, aapt, adb |
| `check_dexpatch()` | Verifies and installs DEXPatch |
| `install_cmdlinetools()` | Downloads Android command-line tools |
| `install_buildtools()` | Installs Android build tools |
| `install_platformtools()` | Installs Android platform tools |

Sources: [apk.sh:88-193]()

### Manual Dependency Installation

If automatic installation fails, you may need to install these dependencies manually:

1. **Required system packages**:
   ```bash
   sudo apt-get install unxz unzip
   ```

2. **Android SDK components**:
   - Download and install Android Studio or the standalone SDK
   - Ensure build-tools and platform-tools are installed
   - Add them to your PATH

Sources: [apk.sh:182-191]()

## Verification

Verify your installation by running a simple command:

```bash
./apk.sh
```

You should see output similar to:

```
[*] apk.sh v1.1
[*] home dir is /home/user/.apk.sh
[*] apktool vX.X.X exist in /home/user/.apk.sh
[*] apksigner vX.X.X exist in /home/user/.apk.sh/sdk_root/build-tools/33.0.1
[*] zipalign exist in /home/user/.apk.sh/sdk_root/build-tools/33.0.1
[*] aapt exist in /home/user/.apk.sh/sdk_root/build-tools/33.0.1
[*] adb exist in /home/user/.apk.sh/sdk_root/platform-tools
[*] DEXpatch v0.1 exist in /home/user/.apk.sh
[!] First arg must be build, decode, pull, rename or patch!
 ./apk.sh pull <package_name>
 ./apk.sh decode <apk_file>
 ./apk.sh build <apk_dir>
 ./apk.sh patch <apk_file> --arch arm
 ./apk.sh rename <apk_file> <package_name>
 ./apk.sh sign <apk_file>
[>] Bye!
```

If you see this output without errors, the installation is successful.

Sources: [apk.sh:43-48](), [apk.sh:855-865]()

## Connectivity Requirements

For proper functionality, `apk.sh` requires internet access during:

1. **First-time setup**: To download necessary components
2. **Patching operations**: To download the latest Frida gadget
3. **Updates**: To check for new versions of tools

Sources: [apk.sh:58-60](), [apk.sh:295-339]()

## Installation Troubleshooting

### Common Issues and Solutions

| Issue | Solution |
|-------|----------|
| `unxz` or `unzip` not found | Install the missing packages: `sudo apt-get install unxz unzip` |
| Permission denied | Ensure script is executable: `chmod +x apk.sh` |
| Failed to download components | Check your internet connection and try again |
| Cannot create directory | Verify write permissions for `$HOME/.apk.sh` |
| Java-related errors | Ensure Java is installed: `sudo apt-get install default-jre` |

Sources: [apk.sh:182-191](), [apk.sh:202-219]()

### Resolving Android SDK Issues

If the script fails to download Android SDK components:

1. Install Android Studio or SDK manually
2. Set environment variables to point to your installation:
   ```bash
   export ANDROID_SDK_ROOT=/path/to/android/sdk
   export PATH=$PATH:$ANDROID_SDK_ROOT/build-tools/33.0.1:$ANDROID_SDK_ROOT/platform-tools
   ```

Sources: [apk.sh:66-84]()

## Next Steps

After successful installation, see the [Command Reference](#2) for detailed information on using the various commands provided by `apk.sh`.

---

# Page: Troubleshooting

# Troubleshooting

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [apk.sh](apk.sh)

</details>



This document provides solutions to common issues encountered when using the apk.sh tool. It focuses on resolving errors related to dependencies, command execution, APK manipulation, and system configuration. For general information about using the tool, see [Overview](#1) and [Command Reference](#2).

## Common Error Patterns

Understanding common error patterns can help quickly identify and resolve issues with apk.sh. Most errors fall into specific categories, as shown in the diagram below:

```mermaid
flowchart TD
    A["Error Occurs"] --> B{"Error Category"}
    
    B --> C["Dependency Error"]
    B --> D["File Not Found"]
    B --> E["Command Execution Failure"]
    B --> F["APK Manipulation Error"]
    B --> G["Permission Issue"]
    
    C --> C1["Missing tool<br>(apktool, adb, etc.)"]
    D --> D1["Specified file<br>doesn't exist"]
    E --> E1["Command returned<br>non-zero exit code"]
    F --> F1["Decode/Build/Patch<br>operation failed"]
    G --> G1["Insufficient<br>privileges"]
    
    C1 --> H["Troubleshooting<br>Solution"]
    D1 --> H
    E1 --> H
    F1 --> H
    G1 --> H
```

Sources: [apk.sh:137-193](), [apk.sh:202-219]()

## Dependency-Related Issues

### Missing Dependencies

If you see errors related to missing tools, the script will typically try to install them automatically. However, if automatic installation fails, you may need to install them manually.

| Dependency | Error Symptom | Solution |
|------------|---------------|----------|
| apktool | "[!] No apktool found!" | Script will attempt to download it. If download fails, download manually from GitHub and place in `~/.apk.sh/` |
| apksigner | "[!] No apksigner found in path!" | Install Android SDK Build Tools |
| zipalign | "zipalign: command not found" | Install Android SDK Build Tools |
| adb | "adb: command not found" | Install Android SDK Platform Tools |
| unxz | "[>] No unxz found!" | Install xz-utils package (`apt install xz-utils` on Debian/Ubuntu) |
| unzip | "[>] No unzip found!" | Install unzip package (`apt install unzip` on Debian/Ubuntu) |

Sources: [apk.sh:137-193]()

### Failed Dependency Installation

If the automatic installation of dependencies fails, you might see the following error:

```
[!] <command> return errors!
[>] Bye!
```

**Solution:**

1. Check your internet connection
2. Check if you have write permission to `~/.apk.sh/` directory
3. Try manually installing the required component
4. For Android SDK tools, you can install them via Android Studio or the sdkmanager

Sources: [apk.sh:98-134]()

## Command-Specific Issues

### Pull Command Issues

```mermaid
flowchart TD
    A["Pull Command Error"] --> B{"Error Type"}
    
    B --> C["Package Not Found<br>'cant find package'"]
    B --> D["ADB Connection Error"]
    B --> E["Split APK Merge Failure"]
    
    C --> C1["Check package name<br>Check if app is installed"]
    D --> D1["Ensure device is connected<br>Ensure USB debugging is enabled<br>Run 'adb devices' to verify"]
    E --> E1["Manual extraction may be required<br>Check logs for specific merge error"]
    
    C1 --> F["Pull command<br>succeeds"]
    D1 --> F
    E1 --> F
```

Common errors:

1. **Package Not Found**: `[>] Sorry, cant find package <package_name>`
   - Verify the package name is correct
   - Ensure the app is installed on the connected device
   - Use `adb shell pm list packages | grep <keyword>` to find the correct package name

2. **Split APK Merge Issues**: Errors during the combining of split APKs
   - Look for specific errors in resource identifiers
   - Check if there's an issue with manifest modifications

Sources: [apk.sh:512-633]()

### Decode Command Issues

Common errors:

1. **APK Not Found**: `[!] File <file_name> not found!`
   - Check if the APK file exists in the current directory
   - Verify the APK filename is spelled correctly, including case

2. **Apktool Decode Errors**:
   - `brut.androlib.AndrolibException`: Often indicates issues with the APK structure
   - `java.io.IOException`: Could indicate permission issues or disk space problems
   - `brut.androlib.err.CantFind9PatchChunk`: Indicates issues with resource files

**Solutions for "already interned" apktool errors:**

Add the `--only-main-classes` flag when decoding:

```
./apk.sh decode <apkname.apk> --only-main-classes
```

Sources: [apk.sh:221-229](), [README.md:42-42]()

### Build Command Issues

Common errors:

1. **Directory Not Found**: `[!] File <directory_name> not found!`
   - Verify the directory exists and is spelled correctly

2. **Build Process Failures**:
   - `brut.androlib.AndrolibException: brut.common.BrutException: could not exec command`
   - `W: error: failed processing manifest`

**Solutions for manifest-related build errors:**

The script includes workarounds for common issues with manifests:

- Android attribute compatibility issues (e.g., `android:dataExtractionRules`)
- `android:extractNativeLibs` set to false (which can cause installation failures)

Sources: [apk.sh:231-248](), [apk.sh:668-677]()

### Patch Command Issues

```mermaid
flowchart TD
    A["Patch Command<br>Errors"] --> B{"Error Type"}
    
    B --> C["Architecture Error"]
    B --> D["Main Activity Not Found"]
    B --> E["Smali Patching Failure"]
    B --> F["Frida Gadget Download Failure"]
    
    C --> C1["Use supported arch:<br>arm, arm64, x86, x86_64"]
    D --> D1["APK structure issue<br>Try direct patching with --no-src"]
    E --> E1["Try --no-src for<br>direct bytecode patching"]
    F --> F1["Check internet connection<br>Download Frida gadget manually"]
    
    C1 --> G["Successful<br>Patching"]
    D1 --> G
    E1 --> G
    F1 --> G
```

Common errors:

1. **Missing Required Parameters**: `[!] Pass the --arch param with a supported arch`
   - Always provide the target architecture with `--arch` (arm, arm64, x86, x86_64)

2. **Unsupported Architecture**: `[!] Architecture not supported!`
   - Use one of the supported architectures: arm, arm64, x86, x86_64

3. **Main Activity Not Found**: `[>] $CLASS_PATH NOT FOUND!`
   - The script couldn't locate the main activity in the APK
   - Try using `--no-src` flag to use direct bytecode patching instead of smali modification

4. **DEX Patching Failure**: `[!] Can't find the dex with $MAIN_ACTIVITY! Sorry.`
   - The activity class couldn't be found in any DEX file
   - Verify the APK structure or try without the `--no-src` flag

Sources: [apk.sh:276-509](), [apk.sh:737-806]()

## System and Configuration Issues

### File Permission Problems

If you encounter permission-related errors:

1. Check permissions on the APK files you're manipulating
2. Ensure you have write permissions to the current directory
3. Check permissions for the `~/.apk.sh/` directory where dependencies are stored

### Java-Related Issues

Since apk.sh uses Java-based tools (apktool, DEXPatch), Java issues may occur:

1. **Java Not Found**: Ensure Java is installed (`java -version`)
2. **Java Version Compatibility**: Some tools may require specific Java versions
3. **Java Memory Issues**: For large APKs, you might need to increase Java memory allocation

## Advanced Troubleshooting

### Split APK Issues

Complex errors can occur when dealing with app bundles/split APKs:

1. **Resource Merging Problems**: Issues combining resources from different split APKs
   - Check the logs for specific resource conflicts
   - The script attempts to fix resource IDs with `APKTOOL_DUMMY_` prefixes

2. **Manifest Merging Issues**: Problems combining manifest entries
   - The script tries to disable APK splitting in the manifest
   - Manual modifications might be needed in complex cases

Sources: [apk.sh:524-626]()

### Signing Issues

If you encounter APK signing errors:

1. **Keystore Problems**: `keytool error: java.io.FileNotFoundException`
   - The script tries to create a keystore automatically if one doesn't exist
   - If automatic creation fails, you may need to manually create a keystore

2. **Zipalign Errors**: Issues with the alignment of the APK
   - Make sure zipalign is properly installed
   - Try running the alignment manually: `zipalign -p 4 <input.apk> <output.apk>`

Sources: [apk.sh:250-273]()

## Logs and Debugging

For deeper troubleshooting, examine these important log sources:

1. **Script Output**: The main output of apk.sh contains valuable error information
2. **Apktool Logs**: For more detailed apktool errors
3. **Java Exceptions**: Stack traces from Java tools provide detailed error context

## Common Error Remediation Strategies

Here's a general approach for troubleshooting apk.sh issues:

```mermaid
flowchart TD
    A["Error occurs<br>with apk.sh"] --> B["Check error message<br>for specific clues"]
    
    B --> C["Is it a<br>dependency issue?"]
    C -->|"Yes"| D["Install missing<br>dependencies"]
    C -->|"No"| E["Is it a<br>file issue?"]
    
    E -->|"Yes"| F["Check file existence<br>and permissions"]
    E -->|"No"| G["Is it a<br>command-specific error?"]
    
    G -->|"Yes"| H["Check command-specific<br>troubleshooting section"]
    G -->|"No"| I["Try command with<br>--no-src or --no-res flags"]
    
    D --> J["Retry<br>operation"]
    F --> J
    H --> J
    I --> J
    
    J --> K["Did error<br>resolve?"]
    K -->|"Yes"| L["Success!"]
    K -->|"No"| M["Try direct execution<br>of underlying tools<br>(apktool, etc.)"]
    
    M --> N["Identify specific<br>error from tool output"]
    N --> O["Search online for<br>specific error solutions"]
    O --> J
```

Sources: [apk.sh:43-57](), [apk.sh:202-209]()

## Environment-Specific Issues

### Linux-Specific Issues

1. **32-bit vs 64-bit**: Some Android tools have different behaviors on 32-bit vs 64-bit Linux
2. **Distribution Differences**: Package names and installation methods may vary between distributions

### macOS-Specific Issues

1. **Command Line Tools**: Ensure XCode command line tools are installed
2. **GNU vs BSD Commands**: Some bash commands might behave differently on macOS

### Windows-Specific Issues (WSL)

1. **Path Issues**: Windows paths vs Unix paths can cause problems in WSL
2. **ADB Connection**: Device connection through WSL might require additional configuration

## Conclusion

Most issues with apk.sh can be resolved by ensuring dependencies are correctly installed, files exist in the expected locations, and using the appropriate command flags for complex APKs.

For issues not covered in this guide, you can:

1. Examine the script output for specific error messages
2. Check the output of underlying tools (apktool, dexpatch, etc.)
3. Try running individual components manually to isolate the issue

If you continue to encounter problems, consider filing an issue on the [GitHub repository](https://github.com/ax/apk.sh) with detailed information about the error and your environment.