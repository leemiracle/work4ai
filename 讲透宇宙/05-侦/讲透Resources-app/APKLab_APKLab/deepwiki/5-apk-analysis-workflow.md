<!-- source: DeepWiki mcp.deepwiki.com · repo APKLab/APKLab · page 5 APK Analysis Workflow · fetched 2026-11-16 -->

# APK Analysis Workflow

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [src/extension.ts](src/extension.ts)
- [src/interface.ts](src/interface.ts)

</details>



## Purpose and Scope

This document explains the comprehensive workflow for analyzing and modifying Android APK files using APKLab. It covers the process from opening an APK file to analyzing its contents, making modifications, and rebuilding the modified APK. For specific details about rebuilding APKs and installing them on devices, see [Rebuilding and Installing APKs](#5.2).

## Overview of the Analysis Workflow

The APK analysis workflow in APKLab consists of several key stages that allow for a complete reverse engineering experience without leaving VS Code.

```mermaid
flowchart TD
    A["APK File"] --> B["Open APK"]
    B --> C["Processing Options"]
    C --> D1["Decode with Apktool"]
    C --> D2["Decompile with Jadx"]
    C --> D3["Security Analysis with Quark"]
    
    D1 --> E["Project Directory"]
    D2 --> E
    D3 --> E
    
    E --> F1["View & Edit Resources"]
    E --> F2["View & Edit Smali Code"]
    E --> F3["View Security Report"]
    E --> F4["Apply MITM Patch"]
    
    F1 --> G["Rebuild APK"]
    F2 --> G
    F4 --> G
    
    G --> H["Sign APK"]
    H --> I["Install on Device"]
```

Sources: [src/extension.ts:21-81](), [src/interface.ts:34-129]()

## Opening an APK for Analysis

The APK analysis process begins by opening an APK file using the extension's commands.

### Initiating APK Analysis

To start analyzing an APK, you can use the "APKLab: Open an APK" command from the Command Palette (Ctrl+Shift+P). This command is registered as `apklab.openApkFile` in the extension and triggers a series of processes:

1. Checks for and installs required tools if missing
2. Presents a file picker to select an APK
3. Shows a QuickPick menu with processing options
4. Processes the APK based on selected options

```mermaid
sequenceDiagram
    participant User
    participant VS["VS Code"]
    participant UI["UI Module"]
    participant Tools["Tool Integration Layer"]
    
    User->>VS: "APKLab: Open an APK"
    VS->>UI: "openApkFile()"
    UI->>User: Show file picker
    User->>UI: Select APK file
    UI->>User: Show processing options
    User->>UI: Select options
    
    alt Decode Selected
        UI->>Tools: "apktool.decodeAPK()"
        Tools-->>UI: Decode completed
    end
    
    alt Decompile Selected
        UI->>Tools: "jadx.decompileAPK()"
        Tools-->>UI: Decompile completed
    end
    
    alt Security Analysis Selected
        UI->>Tools: "Quark.analyzeAPK()"
        Tools-->>UI: Analysis completed
    end
    
    UI->>VS: Open project in new window
```

Sources: [src/extension.ts:21-34](), [src/interface.ts:34-129]()

### Processing Options

When opening an APK, you are presented with several processing options:

| Option | Tool | Description |
|--------|------|-------------|
| Decode APK | Apktool | Extracts resources and disassembles DEX to Smali |
| Decompile to Java | Jadx | Decompiles DEX bytecode to Java source code |
| Security Analysis | Quark | Performs malware analysis and generates a report |

The code that handles these options is located in the `UI.openApkFile()` function, which processes the user's selections and calls the appropriate tool integrations.

Sources: [src/interface.ts:44-85]()

## Analyzing Decoded APK Contents

Once an APK has been processed, APKLab creates a project directory containing the decoded/decompiled APK contents for analysis.

### Project Directory Structure

A typical APKLab project directory contains:

```
project-name/
├── apktool.yml         # Apktool project file
├── AndroidManifest.xml # App manifest
├── res/                # Resources
├── smali/              # Smali code (from Apktool)
├── sources/            # Java source (from Jadx)
└── quarkReport.json    # Security analysis (from Quark)
```

The project directory is automatically opened in a new VS Code window, allowing immediate analysis.

Sources: [src/interface.ts:87-125]()

### Security Analysis with Quark Engine

If you choose to perform security analysis, Quark Engine analyzes the APK for potential security issues and generates a report. The `quarkReport.json` file is automatically generated in the project directory, and APKLab provides a command to view this report in a more user-friendly format.

```mermaid
flowchart TD
    A["APK File"] --> B["Quark.analyzeAPK()"]
    B --> C["quarkReport.json"]
    C --> D["apklab.quarkReport command"]
    D --> E["Interactive Web View Report"]
    
    subgraph "Security Analysis Flow"
        B
        C
        D
        E
    end
```

If the project contains a `quarkReport.json` file, APKLab will automatically detect it and offer to display the report when opening the project.

Sources: [src/extension.ts:105-133](), [src/interface.ts:102-108]()

## Modifying APKs

After analyzing an APK, you may want to modify it for testing or security research purposes.

### Editing Resources and Code

APKLab leverages VS Code's built-in editors to allow you to:

1. Edit Smali files (with syntax highlighting through Smalise extension)
2. Modify XML layouts and resources
3. Change application configurations

### Applying HTTPS Inspection Patch

For network traffic analysis, APKLab provides the ability to patch APKs for HTTPS inspection using the apk-mitm tool.

To apply an HTTPS inspection patch:
1. Right-click on the `apktool.yml` file in the project
2. Select "APKLab: Prepare for HTTPS inspection"

This command is registered as `apklab.patchApkForHttps` and integrates with the apk-mitm tool to modify the APK to allow HTTPS traffic inspection.

```mermaid
flowchart TD
    A["apktool.yml"] --> B["Right-click Context Menu"]
    B --> C["APKLab: Prepare for HTTPS inspection"]
    C --> D["apkMitm.applyMitmPatches()"]
    D --> E["Modified Project Files"]
    E --> F["Ready for Rebuild"]
```

Sources: [src/extension.ts:84-87]()

## Rebuilding and Testing Modified APKs

After making changes to an APK's resources or code, you need to rebuild and test the modified APK.

### Rebuilding the APK

To rebuild a modified APK:
1. Right-click on the `apktool.yml` file in the project
2. Select "APKLab: Rebuild the APK"
3. Choose additional rebuild options if needed

The rebuilt APK will be signed automatically and placed in the `dist` directory within the project folder.

```mermaid
flowchart TD
    A["Modified Project Files"] --> B["Right-click on apktool.yml"]
    B --> C["APKLab: Rebuild the APK"]
    C --> D["UI.rebuildAPK()"]
    D --> E["Show rebuild options"]
    E --> F["apktool.rebuildAPK()"]
    F --> G["Signing Process"]
    G --> H["Signed APK in dist/ directory"]
```

Sources: [src/extension.ts:37-50](), [src/interface.ts:135-146]()

### Installing the APK on a Device

After rebuilding, you can install the APK directly onto a connected Android device:
1. Right-click on the rebuilt APK file in the `dist` directory
2. Select "APKLab: Install the APK"

This command uses ADB to install the APK onto a connected device.

Alternatively, you can use the combined rebuild and install command:
1. Right-click on the `apktool.yml` file
2. Select "APKLab: Rebuild and Install the APK"

```mermaid
flowchart TD
    A["Signed APK"] --> B1["Right-click on APK"]
    A --> B2["Right-click on apktool.yml"]
    
    B1 --> C1["APKLab: Install the APK"]
    B2 --> C2["APKLab: Rebuild and Install the APK"]
    
    C1 --> D1["adb.installAPK()"]
    C2 --> D2["UI.rebuildAPK() + adb.installAPK()"]
    
    D1 --> E["APK installed on device"]
    D2 --> E
```

Sources: [src/extension.ts:53-81]()

## Command Flow Architecture

The entire APK analysis workflow in APKLab is facilitated by a series of VS Code commands that are registered during extension activation. These commands tie together the UI layer and the tool integration layer.

```mermaid
flowchart LR
    subgraph "Commands"
        C1["apklab.openApkFile"]
        C2["apklab.rebuildApkFile"]
        C3["apklab.installApkFile"]
        C4["apklab.rebuildAndInstallApkFile"]
        C5["apklab.patchApkForHttps"]
        C6["apklab.emptyFrameworkDir"]
        C7["apklab.quarkReport"]
    end
    
    subgraph "UI Layer"
        UI1["UI.openApkFile()"]
        UI2["UI.rebuildAPK()"]
    end
    
    subgraph "Tool Integration"
        T1["apktool.decodeAPK()"]
        T2["jadx.decompileAPK()"]
        T3["Quark.analyzeAPK()"]
        T4["apktool.rebuildAPK()"]
        T5["adb.installAPK()"]
        T6["apkMitm.applyMitmPatches()"]
        T7["apktool.emptyFrameworkDir()"]
        T8["Quark.showSummaryReport()"]
    end
    
    C1 --> UI1
    UI1 --> T1
    UI1 --> T2
    UI1 --> T3
    
    C2 --> UI2
    UI2 --> T4
    
    C3 --> T5
    C4 --> UI2
    C4 --> T5
    C5 --> T6
    C6 --> T7
    C7 --> T8
```

Sources: [src/extension.ts:12-138]()

## Additional APK Management Functionality

Besides the core analysis workflow, APKLab provides additional functionality for managing APK analysis projects.

### Managing Apktool Frameworks

APKLab allows you to manage the Apktool framework resources through the "APKLab: Empty ApkTool Framework Dir" command. This is useful when you encounter issues with framework resources during APK decoding or rebuilding.

Sources: [src/extension.ts:90-103]()

### Git Integration

When a new project is created, APKLab can automatically initialize it as a Git repository for version control. This is controlled by the `apklab.initProjectDirAsGit` configuration setting.

Sources: [src/interface.ts:111-115]()

## Conclusion

The APK analysis workflow in APKLab provides a seamless experience for Android reverse engineering by integrating multiple tools into a unified VS Code environment. The workflow follows a logical progression from opening and analyzing an APK, to modifying it, and finally testing the modified version.

Through commands and UI interactions, users can perform complex reverse engineering tasks without leaving the IDE, making the process more efficient and streamlined compared to using standalone tools separately.

---

