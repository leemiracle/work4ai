<!-- source: DeepWiki mcp.deepwiki.com · repo ax/apk.sh · page 4 System Architecture · fetched 2026-11-16 -->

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

