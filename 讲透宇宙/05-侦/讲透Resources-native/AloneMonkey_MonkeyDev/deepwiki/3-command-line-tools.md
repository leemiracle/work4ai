<!-- source: DeepWiki mcp.deepwiki.com · repo AloneMonkey/MonkeyDev · page 3 Command-Line Tools · fetched 2026-11-16 -->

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

