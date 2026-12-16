# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [README.md](README.md)
- [package.json](package.json)

</details>



This document provides a comprehensive overview of APKLab, a Visual Studio Code extension designed to create an integrated Android reverse engineering workbench. It covers the architecture, key components, and workflows of the APKLab extension, serving as an entry point for understanding the system.

For detailed information about installing and configuring the extension, refer to [Installation and Configuration](#2).

## Purpose and Key Capabilities

APKLab integrates several powerful open-source Android reverse engineering tools into VS Code, creating a unified interface for app analysis. It allows security researchers, app developers, and reverse engineers to analyze, modify, and rebuild Android applications without leaving their development environment.

Key capabilities include:
- APK decoding and decompilation
- Smali code editing and APK rebuilding
- Security analysis with Quark Engine
- Network traffic interception via HTTPS inspection patching
- APK signing and installation to devices

Sources: [package.json:1-42](), [README.md:9-15]()

## System Architecture

APKLab follows a modular architecture that integrates external tools while providing a cohesive user experience through VS Code.

### Core System Architecture

```mermaid
flowchart TD
    VSCode["VS Code Editor"] --> APKLab["APKLab Extension"]
    
    subgraph "ExternalTools"
        APKLab --> Apktool["Apktool"]
        APKLab --> Jadx["Jadx"]
        APKLab --> ApkSigner["uber-apk-signer"]
        APKLab --> ApkMitm["apk-mitm"]
        APKLab --> Quark["Quark-Engine"]
        APKLab --> ADB["ADB"]
        APKLab --> Git["Git"]
    end
    
    subgraph "CoreComponents"
        APKLab --> CommandSystem["Command System"]
        APKLab --> UserInterface["UI Layer"]
        APKLab --> DependencyManager["Tool Manager"]
        APKLab --> Configuration["Configuration"]
    end
    
    subgraph "APKOperations"
        Apktool --> DecodeAPK["decodeAPK()"]
        Jadx --> DecompileJava["decompileAPK()"]
        Quark --> AnalyzeAPK["analyzeAPK()"]
        ApkMitm --> PatchAPK["applyMitmPatches()"]
        Apktool --> RebuildAPK["rebuildAPK()"]
        ApkSigner --> SignAPK["signAPK()"]
        ADB --> InstallAPK["installAPK()"]
    end
    
    UserInterface --> |"Orchestrates"| ExternalTools
    DependencyManager --> |"Updates/Installs"| ExternalTools
    CommandSystem --> |"Exposes"| UserInterface
    Configuration --> |"Configures"| ExternalTools
```

Sources: [package.json:48-219](), [README.md:43-62]()

## Command System

APKLab exposes its functionality through a set of VS Code commands that can be triggered through the Command Palette or context menus.

### Key Commands

| Command ID | Title | Function |
|------------|-------|----------|
| `apklab.openApkFile` | APKLab: Open an APK | Initiates APK decoding/decompilation workflow |
| `apklab.rebuildApkFile` | APKLab: Rebuild the APK | Rebuilds a modified APK |
| `apklab.patchApkForHttps` | APKLab: Prepare for HTTPS inspection | Applies MITM patches for HTTPS traffic inspection |
| `apklab.installApkFile` | APKLab: Install the APK | Installs APK to connected Android device |
| `apklab.rebuildAndInstallApkFile` | APKLab: Rebuild and Install the APK | Combines rebuild and install operations |
| `apklab.emptyFrameworkDir` | APKLab: Empty ApkTool Framework Dir | Cleans up Apktool framework directory |
| `apklab.quarkReport` | APKLab: Show Quark analysis report | Displays security analysis report |

Sources: [package.json:49-78](), [package.json:79-168]()

### Command Flow

```mermaid
flowchart TD
    A["Extension Activation"] --> B["Register Commands"]
    
    B --> C1["apklab.openApkFile"]
    B --> C2["apklab.rebuildApkFile"]
    B --> C3["apklab.installApkFile"]
    B --> C4["apklab.rebuildAndInstallApkFile"]
    B --> C5["apklab.patchApkForHttps"]
    B --> C6["apklab.emptyFrameworkDir"]
    B --> C7["apklab.quarkReport"]
    
    C1 --> D1["Check Dependencies"]
    D1 --> E1["Prompt for APK file"]
    E1 --> F1["Show processing options"]
    F1 --> G1a["Decode with Apktool"]
    F1 --> G1b["Decompile with Jadx"]
    F1 --> G1c["Analyze with Quark"]
    
    C2 --> E2["Get rebuild options"]
    E2 --> F2["Rebuild with Apktool"]
    F2 --> G2["Sign with uber-apk-signer"]
    
    C3 --> E3["Install with ADB"]
    
    C4 --> F4["Rebuild pipeline"]
    F4 --> G4["Install pipeline"]
    
    C5 --> E5["Apply MITM patches"]
    
    C6 --> E6["Empty framework directory"]
    
    C7 --> E7["Show security analysis report"]
```

Sources: [package.json:49-78](), [README.md:77-107]()

## Tool Management System

APKLab manages external tool dependencies through its built-in tool manager, which handles downloading, updating, and configuring the required tools.

### Tools and Integration

| Tool | Purpose | Integration Method |
|------|---------|-------------------|
| Apktool | APK decoding and rebuilding | Java JAR execution |
| Jadx | Java decompilation | Native binary execution |
| uber-apk-signer | APK signing | Java JAR execution |
| apk-mitm | HTTPS inspection patching | Node.js module |
| Quark Engine | Malware analysis | CLI execution |
| ADB | APK installation to device | CLI execution |
| Git | Version control for project directories | CLI execution |

Sources: [package.json:173-187](), [package.json:254-256](), [README.md:64-75]()

### Tool Update Workflow

```mermaid
flowchart TD
    A["Extension Activation"] --> B["Check dependencies"]
    
    B --> C["Get update configuration"]
    C --> D["Check local vs remote versions"]
    
    D --> E{Missing tools?}
    E -->|Yes| F["Download required tools"]
    
    D --> G{Updates available?}
    G -->|Yes| H["Prompt for update"]
    H -->|Accept| F
    
    F --> I["Download tools"]
    I --> J1["Download Apktool"]
    I --> J2["Download Jadx"]
    I --> J3["Download uber-apk-signer"]
    
    J1 --> K["Update VS Code configuration"]
    J2 --> K
    J3 --> K
```

Sources: [package.json:173-212](), [README.md:109-148]()

## APK Analysis Workflow

APKLab supports a complete workflow for analyzing, modifying, and rebuilding Android applications.

```mermaid
flowchart LR
    APK["APK File"] --> Open["Open APK"]
    
    Open --> Decode["Decode with Apktool"]
    Open --> Decompile["Decompile with Jadx"]
    Open --> Analyze["Analyze with Quark"]
    
    Decode --> Resources["Resource Files"]
    Decode --> Smali["Smali Code"]
    Decompile --> Java["Java Source"]
    Analyze --> Report["Security Report"]
    
    Resources --> Modify["Modify Resources"]
    Smali --> EditSmali["Edit Smali Code"]
    
    Modify --> Rebuild["Rebuild APK"]
    EditSmali --> Rebuild
    
    Rebuild --> Sign["Sign APK"]
    Sign --> Install["Install to Device"]
    
    Smali --> PatchMITM["Apply MITM Patch"]
    PatchMITM --> Rebuild
```

Sources: [README.md:77-107](), [CHANGELOG.md:1-241]()

## Extension Features Evolution

The extension has evolved significantly since its initial release, with major features added in different versions:

| Version | Release Date | Key Features Added |
|---------|-------------|-------------------|
| 1.7.0 | 2023-07-23 | Rebuild and Install APK combined operation |
| 1.6.0 | 2022-02-05 | Jadx update to v1.3.2, improved tests |
| 1.5.0 | 2021-10-07 | Automatic update checks for tools |
| 1.4.0 | 2021-04-11 | Improved Jadx deobfuscation arguments |
| 1.3.0 | 2021-01-30 | Quark-Engine integration, native apk-mitm integration, Git initialization |
| 1.2.0 | 2020-12-20 | MITM patching, DEBUG mode building, ApkTool framework cleanup |
| 1.0.0 | 2020-10-15 | User-provided keystore support |
| 0.9.0 | 2020-10-13 | Jadx integration for Java decompilation |
| 0.8.0 | 2020-06-14 | Support for most Apktool CLI arguments |
| 0.7.0 | 2020-05-31 | ADB integration for APK installation |
| 0.6.0 | 2020-05-17 | Automatic dependency management |
| 0.3.0 | 2020-05-11 | Initial release with basic Apktool and signing capabilities |

Sources: [CHANGELOG.md:3-241]()

For more detailed information about specific components and workflows, refer to the subsequent pages in this documentation.

---

# Page: Installation and Configuration

# Installation and Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [package.json](package.json)
- [src/data/constants.ts](src/data/constants.ts)
- [src/tools/adb.ts](src/tools/adb.ts)

</details>



This document covers the installation process for the APKLab extension in VS Code and explains all available configuration options. For information about using the extension's features after installation, please refer to [APK Analysis Workflow](#5).

## Installation

APKLab can be installed through the VS Code Marketplace or Open VSX Registry. The extension requires certain system dependencies to function properly.

### Installing the Extension

You can install APKLab through either of these methods:

1. From VS Code:
   - Open the Extensions view (`Ctrl+Shift+X`)
   - Search for "APKLab"
   - Click "Install"

2. From the command line:
   ```bash
   code --install-extension Surendrajat.apklab
   ```

3. From [Open VSX Registry](https://open-vsx.org/extension/Surendrajat/apklab)

4. From [VS Code Marketplace](https://marketplace.visualstudio.com/items?itemName=Surendrajat.apklab)

### System Requirements

APKLab requires the following system dependencies:

| Dependency | Version | Required for | Verification |
|------------|---------|--------------|--------------|
| JDK | 8+ | All operations | Run `java -version` |
| quark-engine | >=21.01.6 | Malware analysis | Run `quark` |
| adb | Any | Installing APKs to devices | Run `adb devices` |
| Git | Any | Optional for repo initialization | Run `git --version` |

The extension will automatically download and configure other required tools like Apktool, Jadx, and uber-apk-signer if they are not already configured.

```mermaid
flowchart TD
    subgraph "Installation Process"
        install["Install APKLab Extension"]
        checkDeps["Check for Dependencies"]
        getMissing["Download Missing Tools"]
        configTools["Configure Tools"]
        readyToUse["Extension Ready to Use"]
        
        install --> checkDeps
        checkDeps -->|"Missing tools"| getMissing
        checkDeps -->|"All tools available"| readyToUse
        getMissing --> configTools
        configTools --> readyToUse
    end
    
    subgraph "Required System Dependencies"
        jdk["JDK 8+"]
        quark["quark-engine\n(optional)"]
        adb["adb"]
    end
    
    subgraph "Auto-Downloaded Tools"
        apktool["apktool.jar"]
        jadx["jadx"]
        signer["uber-apk-signer.jar"]
        apkmitm["apk-mitm"]
    end

    checkDeps -.-> jdk
    checkDeps -.-> quark
    checkDeps -.-> adb
    getMissing --> apktool
    getMissing --> jadx
    getMissing --> signer
    getMissing --> apkmitm
```

Sources: [package.json:9-11](), [README.md:64-75]()

## Configuration

APKLab provides several configuration options to customize its behavior. These can be accessed through VS Code's settings interface:

1. Open VS Code Settings: `File > Preferences > Settings`
2. Search for "APKLab" to see all available configuration options

### Tool Paths Configuration

By default, APKLab manages tool dependencies automatically. However, you can configure specific versions of tools by setting their paths manually:

| Setting | Description | Default | Example Value |
|---------|-------------|---------|---------------|
| `apklab.apktoolPath` | Full path to the apktool JAR file | Auto-downloaded | `/home/user/tools/apktool_2.6.1.jar` |
| `apklab.apkSignerPath` | Full path to the uber-apk-signer JAR file | Auto-downloaded | `/home/user/tools/uber-apk-signer-1.2.1.jar` |
| `apklab.jadxDirPath` | Full path to the jadx directory | Auto-downloaded | `/home/user/tools/jadx-1.4.1` |

### Keystore Configuration

To use your own keystore for signing APKs (instead of the default debug keys):

| Setting | Description | Example Value |
|---------|-------------|---------------|
| `apklab.keystorePath` | Path to your Java keystore (`.jks` or `.keystore`) | `/home/user/keys/release.keystore` |
| `apklab.keystorePassword` | Password for your keystore | `keystorePassword123` |
| `apklab.keyAlias` | Alias of the key in the keystore | `release_key` |
| `apklab.keyPassword` | Password for the specific key | `keyPassword123` |

### Additional Configuration Options

| Setting | Description | Default | 
|---------|-------------|---------|
| `apklab.initProjectDirAsGit` | Initialize project directory as Git repository | `false` |
| `apklab.updateTools` | Check for tool updates and show notifications | `true` |

```mermaid
flowchart LR
    subgraph "VS Code Settings"
        direction TB
        config["apklab.*\nConfiguration Options"]
        
        subgraph "Tool Path Settings"
            apktoolPath["apklab.apktoolPath"]
            apkSignerPath["apklab.apkSignerPath"]
            jadxDirPath["apklab.jadxDirPath"]
        end
        
        subgraph "Keystore Settings"
            keystorePath["apklab.keystorePath"]
            keystorePassword["apklab.keystorePassword"]
            keyAlias["apklab.keyAlias"]
            keyPassword["apklab.keyPassword"]
        end
        
        subgraph "Additional Settings"
            initGit["apklab.initProjectDirAsGit"]
            updateTools["apklab.updateTools"]
        end
        
        config --> apktoolPath
        config --> apkSignerPath
        config --> jadxDirPath
        config --> keystorePath
        config --> keystorePassword
        config --> keyAlias
        config --> keyPassword
        config --> initGit
        config --> updateTools
    end
    
    subgraph "Extension Operations"
        decodeAPK["Decode APK\n(Apktool)"]
        decompileJava["Decompile to Java\n(Jadx)"]
        signAPK["Sign APK\n(uber-apk-signer)"]
        initRepo["Initialize Git Repo"]
        updateDeps["Update Dependencies"]
    end
    
    apktoolPath --> decodeAPK
    jadxDirPath --> decompileJava
    apkSignerPath --> signAPK
    keystorePath --> signAPK
    keystorePassword --> signAPK
    keyAlias --> signAPK
    keyPassword --> signAPK
    initGit --> initRepo
    updateTools --> updateDeps
```

Sources: [package.json:170-218](), [README.md:110-148]()

### Data and Configuration Storage

APKLab stores its data and downloaded tools in the `.apklab` directory in the user's home folder:

```
~/.apklab/
  ├── config.json         # Local configuration cache
  ├── apktool.jar         # Downloaded apktool
  ├── uber-apk-signer.jar # Downloaded apk signer
  └── jadx/               # Downloaded jadx decompiler
```

The extension fetches tool update information from an online configuration source at `https://apklab.surendrajat.xyz/apklab_update_config.json`.

Sources: [src/data/constants.ts:23-31]()

## Initial Setup Validation

After installing the extension, you can verify that everything is set up correctly by:

1. Opening the Command Palette (`Ctrl+Shift+P`)
2. Running the command `APKLab: Open an APK`
3. Selecting an APK file to analyze

If any required tools are missing, APKLab will automatically download and configure them for you (provided that the essential system requirements like JDK are already installed).

## Troubleshooting

If you encounter issues with the extension, try these troubleshooting steps:

1. Verify that all system requirements are installed and accessible in your PATH
2. Check the APKLab output channel (View → Output → APKLab) for error messages
3. Try manually setting the tool paths in your VS Code settings if auto-download fails
4. Ensure your installed version of VS Code is 1.75.0 or newer

For persistent issues, check the [bug tracker](https://github.com/APKLab/APKLab/issues) or open a new issue.

Sources: [package.json:9-11](), [README.md:151-152]()

---

# Page: Core Components

# Core Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [package.json](package.json)
- [src/extension.ts](src/extension.ts)

</details>



This document describes the main architectural components that constitute the APKLab extension for Visual Studio Code. It provides an overview of the core building blocks, their responsibilities, and how they interact with each other. For detailed information about specific components, refer to the dedicated pages: [Command System](#3.1), [Tool Update and Management](#3.2), and [User Interface](#3.3).

## Core Architecture

APKLab follows a modular architecture with clearly separated responsibilities. The extension is structured around several key components that work together to provide a comprehensive Android reverse engineering workbench.

```mermaid
graph TD
    subgraph "Extension Core"
        Activation["Extension Activation"]
        CommandSystem["Command System"]
        UILayer["UI Layer"]
        ToolManagement["Tool Management"]
        Configuration["Configuration"]
    end

    subgraph "External Tool Integration"
        Apktool["Apktool Integration"]
        Jadx["Jadx Integration"]
        ApkSigner["APK Signer Integration"]
        ApkMitm["APK-MITM Integration"]
        Quark["Quark-Engine Integration"]
        ADB["ADB Integration"]
        Git["Git Integration"]
    end

    Activation --> CommandSystem
    Activation --> ToolManagement
    CommandSystem --> UILayer
    UILayer --> Apktool
    UILayer --> Jadx
    UILayer --> ApkSigner
    UILayer --> ApkMitm
    UILayer --> Quark
    UILayer --> ADB
    UILayer --> Git
    ToolManagement --> Apktool
    ToolManagement --> Jadx
    ToolManagement --> ApkSigner
    ToolManagement --> ApkMitm
    Configuration --> ToolManagement
    Configuration --> UILayer
```

Sources: [src/extension.ts:1-138](), [package.json:1-257]()

## Extension Activation

The activation process is the entry point of the extension, triggered when a workspace contains specific files (apktool.yml or quarkReport.json). The extension is activated through the `activate` function in the extension.ts file.

```mermaid
sequenceDiagram
    participant VSCode as "VS Code"
    participant Extension as "APKLab Extension"
    participant CommandSystem as "Command System"
    participant ToolManager as "Tool Manager"
    participant FS as "File System"
    
    VSCode->>Extension: activate(context)
    Extension->>FS: Check apklabDataDir exists
    alt Directory doesn't exist
        Extension->>FS: Create directory
    end
    Extension->>CommandSystem: Register commands
    Extension->>ToolManager: Update tools
    Note over Extension, ToolManager: Check for tool updates
```

During activation, the extension:
1. Creates the APKLab data directory if it doesn't exist
2. Registers all commands with VS Code
3. Checks for open workspaces containing Quark reports
4. Initiates a check for tool updates

Sources: [src/extension.ts:12-138]()

## Command System

The Command System is the primary interface between the user and the extension functionality. It registers VS Code commands and maps them to the appropriate actions in the extension.

| Command | Description | Implementation |
|---------|-------------|----------------|
| `apklab.openApkFile` | Opens an APK file for analysis | [src/extension.ts:21-34]() |
| `apklab.rebuildApkFile` | Rebuilds a modified APK | [src/extension.ts:37-50]() |
| `apklab.installApkFile` | Installs an APK on a connected device | [src/extension.ts:53-58]() |
| `apklab.rebuildAndInstallApkFile` | Rebuilds and installs an APK | [src/extension.ts:61-81]() |
| `apklab.patchApkForHttps` | Patches an APK for HTTPS inspection | [src/extension.ts:84-87]() |
| `apklab.emptyFrameworkDir` | Empties the Apktool framework directory | [src/extension.ts:90-103]() |
| `apklab.quarkReport` | Shows Quark analysis report | [src/extension.ts:106-111]() |

Each command is registered with VS Code and assigned specific contexts when it should be available. For example, some commands are only available when a specific file type is open or selected.

Sources: [src/extension.ts:21-121](), [package.json:48-168]()

## Tool Management

The Tool Management component is responsible for ensuring that all required external tools are available and up-to-date. It handles downloading, updating, and configuring the various tools used by APKLab.

```mermaid
flowchart TD
    checkTools["checkAndInstallTools()"]
    updateTools["updateTools()"]
    getConfig["getUpdateConfig()"]
    checkMissing["Check missing tools"]
    checkUpdate["Check for updates"]
    downloadTools["Download tools"]
    updateConfig["Update configuration"]
    
    checkTools --> getConfig
    updateTools --> getConfig
    getConfig --> checkMissing
    getConfig --> checkUpdate
    checkMissing -->|"Missing tools"| downloadTools
    checkUpdate -->|"Updates available"| downloadTools
    downloadTools --> updateConfig
```

Key functions in this component:
- `checkAndInstallTools()`: Checks if all required tools are installed and installs missing ones
- `updateTools()`: Checks for tool updates and prompts the user to update if newer versions are available

Sources: [src/extension.ts:5](), [src/extension.ts:24-32](), [src/extension.ts:136-137]()

## UI Layer

The UI Layer orchestrates the user interaction flow and manages the presentation of options and feedback to the user. It connects the commands with the actual tool executions.

```mermaid
graph TD
    UI["UI Class"]
    openApkFile["openApkFile()"]
    rebuildAPK["rebuildAPK()"]
    
    subgraph "Tool Execution"
        ApktoolExec["apktool.decodeAPK()"]
        JadxExec["jadx.decompileAPK()"]
        QuarkExec["Quark.analyzeAPK()"]
        RebuildExec["apktool.rebuildAPK()"]
        SignExec["apkSigner.signAPK()"]
    end
    
    UI --> openApkFile
    UI --> rebuildAPK
    
    openApkFile --> ApktoolExec
    openApkFile --> JadxExec
    openApkFile --> QuarkExec
    
    rebuildAPK --> RebuildExec
    rebuildAPK --> SignExec
```

The UI layer handles:
- Prompting the user for input (file selection, processing options)
- Displaying progress information
- Coordinating sequences of tool operations
- Displaying results and reports

Sources: [src/extension.ts:6](), [src/extension.ts:26](), [src/extension.ts:42](), [src/extension.ts:66]()

## Configuration System

The Configuration System manages user preferences and tool settings. It provides a way for users to customize the behavior of the extension and specify paths to custom tool installations.

| Configuration Property | Description |
|------------------------|-------------|
| `apklab.apktoolPath` | Custom path to apktool.jar |
| `apklab.apkSignerPath` | Custom path to uber-apk-signer.jar |
| `apklab.jadxDirPath` | Custom path to jadx directory |
| `apklab.updateTools` | Whether to check for tool updates |
| `apklab.keystorePath` | Path to Java keystore |
| `apklab.keystorePassword` | Keystore password |
| `apklab.keyAlias` | Key alias in the keystore |
| `apklab.keyPassword` | Key password |
| `apklab.initProjectDirAsGit` | Initialize project as Git repository |

The configuration values are accessed throughout the extension to determine how tools are located, updated, and executed.

Sources: [package.json:170-218]()

## Component Interaction

The core components interact in well-defined patterns to achieve the extension's functionality. Here's an example of how the components work together when a user opens an APK file:

```mermaid
sequenceDiagram
    participant User
    participant Commands as "Command System"
    participant ToolMgr as "Tool Management"
    participant UI as "UI Layer"
    participant Tools as "External Tools"
    
    User->>Commands: Execute "apklab.openApkFile"
    Commands->>ToolMgr: checkAndInstallTools()
    ToolMgr-->>Commands: Tools ready
    Commands->>UI: UI.openApkFile()
    UI->>User: Prompt for APK file
    User-->>UI: Select APK file
    UI->>User: Show processing options
    User-->>UI: Select options
    UI->>Tools: Execute selected operations
    Tools-->>UI: Operation results
    UI->>User: Display results
```

This interaction pattern demonstrates how:
1. Commands act as entry points triggered by user actions
2. Tool Management ensures prerequisites are met
3. UI Layer handles user interaction and option selection
4. External tools perform the actual operations
5. Results flow back through the UI to the user

Sources: [src/extension.ts:21-34]()

## Conclusion

The core components of APKLab work together to provide a comprehensive Android reverse engineering workbench within VS Code. Each component has well-defined responsibilities and interfaces with other components in predictable ways. This modular architecture makes the extension maintainable and extensible.

For more detailed information about specific components, refer to:
- [Command System](#3.1) for details on command registration and execution
- [Tool Update and Management](#3.2) for details on tool management
- [User Interface](#3.3) for details on UI components and workflow orchestration
- [External Tool Integration](#4) for information about the integrated tools

---

# Page: Command System

# Command System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [package.json](package.json)
- [src/extension.ts](src/extension.ts)
- [src/interface.ts](src/interface.ts)

</details>



The Command System is the core component of APKLab that exposes functionality to users through VS Code's command interface. This document describes how commands are registered, their execution flow, and how they interact with other components of the extension.

For information about the UI components that the commands interact with, see [User Interface](#3.3).

## Command Overview

APKLab registers a set of commands with VS Code to provide reverse engineering capabilities for Android APKs. These commands are the primary way users interact with the extension and its integrated tools.

```mermaid
flowchart TD
    subgraph "APKLab Command System"
        activation["Extension Activation"]
        registration["Command Registration"]
        execution["Command Execution"]
        
        activation --> registration
        registration --> execution
    end
    
    subgraph "Command Triggers"
        palette["Command Palette"]
        contextMenu["Context Menus"]
        editorTitle["Editor Title Menu"]
        explorer["Explorer Context Menu"]
        
        palette --> execution
        contextMenu --> execution
        editorTitle --> execution
        explorer --> execution
    end
    
    subgraph "Tool Execution"
        apktool["Apktool"]
        jadx["Jadx"]
        apkSigner["uber-apk-signer"]
        apkMitm["apk-mitm"]
        quark["Quark-Engine"]
        adb["ADB"]
        git["Git"]
        
        execution --> apktool
        execution --> jadx
        execution --> apkSigner
        execution --> apkMitm
        execution --> quark
        execution --> adb
        execution --> git
    end
```

*APKLab Command System Overview*

Sources: [package.json:49-78](), [src/extension.ts:12-138]()

## Command Registration

Commands are defined in `package.json` and registered with VS Code during extension activation in `extension.ts`. 

### Command Definition

The following table shows all commands registered by APKLab:

| Command ID | Title | Description |
|------------|-------|-------------|
| `apklab.openApkFile` | APKLab: Open an APK | Opens and processes an APK file |
| `apklab.rebuildApkFile` | APKLab: Rebuild the APK | Rebuilds a decoded APK project |
| `apklab.patchApkForHttps` | APKLab: Prepare for HTTPS inspection | Patches the APK for HTTPS inspection |
| `apklab.installApkFile` | APKLab: Install the APK | Installs an APK to a connected device |
| `apklab.rebuildAndInstallApkFile` | APKLab: Rebuild and Install the APK | Rebuilds and installs the APK |
| `apklab.emptyFrameworkDir` | APKLab: Empty ApkTool Framework Dir | Empties the ApkTool framework directory |
| `apklab.quarkReport` | APKLab: Show Quark analysis report | Shows the Quark analysis report |

Sources: [package.json:49-78]()

### Registration Process

During extension activation, each command is registered with VS Code using the `vscode.commands.registerCommand` API:

```mermaid
sequenceDiagram
    participant A as "VS Code"
    participant B as "APKLab Extension"
    participant C as "UI Layer"
    participant D as "Tool Modules"
    
    B->>A: activate(context)
    Note over B: Extension activation begins
    
    loop For each command
        B->>A: vscode.commands.registerCommand(commandId, callback)
        A-->>B: Return command object
        B->>B: Add command to context.subscriptions
    end
    
    Note over B: Commands are now registered
    
    A->>B: User triggers command
    alt Command requires tools check
        B->>B: checkAndInstallTools()
        B->>C: UI.method()
        C->>D: Tool-specific operations
    else Direct tool operation
        B->>D: Direct tool method call
    end
    D-->>A: Display results to user
```

*Command Registration and Execution Flow*

Sources: [src/extension.ts:12-138]()

## Command Implementation

Each command is implemented as a callback function that orchestrates the operations needed to fulfill the command's purpose. Many commands follow a similar pattern:

1. Check and install required tools (if needed)
2. Interact with the user through the UI layer (if needed)
3. Execute the appropriate tool operations
4. Display results to the user

### Command Examples

#### Open APK File Command

The `apklab.openApkFile` command:
1. Checks and installs required tools
2. Shows a file picker for selecting an APK
3. Shows a quick pick for additional features/arguments
4. Processes the APK based on user selections (decode, decompile, analyze)
5. Opens the processed project in a new VS Code window

```mermaid
flowchart TD
    openApkCommand["apklab.openApkFile Command"]
    checkTools["Check and Install Tools"]
    uiOpenApk["UI.openApkFile()"]
    showDialog["Show Open Dialog for APK Selection"]
    showQuickPick["Show Arguments QuickPick"]
    processSelections["Process User Selections"]
    decodeApk["apktool.decodeAPK()"]
    decompileApk["jadx.decompileAPK()"]
    analyzeApk["Quark.analyzeAPK()"]
    initGit["git.initGitDir()"]
    openFolder["Open Project in New Window"]
    
    openApkCommand --> checkTools
    checkTools --> uiOpenApk
    uiOpenApk --> showDialog
    showDialog --> showQuickPick
    showQuickPick --> processSelections
    processSelections --> decodeApk
    processSelections --> |"If selected"| decompileApk
    processSelections --> |"If selected"| analyzeApk
    processSelections --> |"If configured"| initGit
    decodeApk --> openFolder
    decompileApk --> openFolder
    analyzeApk --> openFolder
```

*Open APK File Command Flow*

Sources: [src/extension.ts:21-34](), [src/interface.ts:34-129]()

#### Rebuild APK Command

The `apklab.rebuildApkFile` command:
1. Checks and installs required tools
2. Shows a quick pick for additional rebuild arguments
3. Rebuilds the APK with apktool

Sources: [src/extension.ts:37-50](), [src/interface.ts:135-146]()

## Command Contexts and Visibility

Commands are configured to be visible in different UI contexts, controlled by expressions in `package.json`:

### Command Palette Visibility

Most commands are hidden from the command palette by default and only shown in specific contexts:

```json
"commandPalette": [
    {
        "command": "apklab.rebuildApkFile",
        "when": "false"
    },
    ...
]
```

### Editor Context Menu Visibility

Commands appear in the editor context menu when viewing specific files:

```json
"editor/context": [
    {
        "command": "apklab.rebuildApkFile",
        "when": "resourceFilename == apktool.yml",
        "group": "navigation"
    },
    ...
]
```

### Explorer Context Menu Visibility

Commands appear in the Explorer context menu for specific file types:

```json
"explorer/context": [
    {
        "command": "apklab.installApkFile",
        "when": "resourceExtname == .apk",
        "group": "navigation"
    },
    ...
]
```

```mermaid
flowchart TD
    subgraph "VS Code UI Contexts"
        A["Command Palette"]
        B["Editor Context Menu"]
        C["Editor Title Menu"]
        D["Explorer Context Menu"]
    end
    
    subgraph "Context Conditions"
        E["resourceFilename == apktool.yml"]
        F["resourceFilename == quarkReport.json"]
        G["resourceExtname == .apk"]
    end
    
    subgraph "Command Visibility"
        H["apklab.openApkFile"]
        I["apklab.rebuildApkFile"]
        J["apklab.installApkFile"]
        K["apklab.rebuildAndInstallApkFile"]
        L["apklab.patchApkForHttps"]
        M["apklab.quarkReport"]
        N["apklab.emptyFrameworkDir"]
    end
    
    A --> H
    A --> N
    
    B -- "when" --> E
    E --> I
    E --> K
    E --> L
    
    B -- "when" --> F
    F --> M
    
    C -- "when" --> E
    C -- "when" --> F
    
    D -- "when" --> G
    G --> J
    
    D -- "when" --> E
    D -- "when" --> F
```

*Command Visibility Based on Context*

Sources: [package.json:79-168]()

## Integration with External Tools

Commands act as orchestrators that coordinate calls to APKLab's integrated tools:

```mermaid
flowchart TD
    subgraph "Command System"
        A["apklab.openApkFile"]
        B["apklab.rebuildApkFile"]
        C["apklab.installApkFile"]
        D["apklab.rebuildAndInstallApkFile"]
        E["apklab.patchApkForHttps"]
        F["apklab.emptyFrameworkDir"]
        G["apklab.quarkReport"]
    end
    
    subgraph "Tool Modules"
        H["apktool.decodeAPK()"]
        I["apktool.rebuildAPK()"]
        J["jadx.decompileAPK()"]
        K["adb.installAPK()"]
        L["apkMitm.applyMitmPatches()"]
        M["apktool.emptyFrameworkDir()"]
        N["Quark.analyzeAPK()"]
        O["Quark.showSummaryReport()"]
    end
    
    A --> H
    A --> J
    A --> N
    
    B --> I
    
    C --> K
    
    D --> I
    D --> K
    
    E --> L
    
    F --> M
    
    G --> O
```

*Command Integration with External Tools*

Sources: [src/extension.ts:12-138]()

## Command Dependencies and Initialization

Most commands require external tools to function. The command implementation checks for tool availability and installs missing tools before executing:

```mermaid
sequenceDiagram
    participant User
    participant Command as "Command System"
    participant Updater as "Tool Updater"
    participant Tool as "External Tool"
    
    User->>Command: Trigger command
    Command->>Updater: checkAndInstallTools()
    alt Tools missing or outdated
        Updater->>Updater: Download and install tools
    end
    Updater-->>Command: Tools ready
    Command->>Tool: Execute tool operation
    Tool-->>User: Operation result
```

*Command Dependency Resolution Flow*

Sources: [src/extension.ts:21-34](), [src/extension.ts:37-50]()

## Summary

The Command System is the entry point for user interactions with APKLab. It:

1. Defines and registers commands with VS Code
2. Controls when and where commands are available
3. Orchestrates operations between the UI layer and tool modules
4. Ensures dependencies are available before executing operations

This design provides a clean separation between the command interface and the underlying implementation, making the extension easier to maintain and extend.

Sources: [package.json:49-78](), [src/extension.ts:12-138](), [src/interface.ts:1-148]()

---

# Page: Tool Update and Management

# Tool Update and Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/data/constants.ts](src/data/constants.ts)
- [src/tools/adb.ts](src/tools/adb.ts)
- [src/utils/downloader.ts](src/utils/downloader.ts)
- [src/utils/updater.ts](src/utils/updater.ts)

</details>



## Purpose and Overview

The Tool Update and Management system is responsible for managing the external tools that APKLab integrates with, including Apktool, Jadx, uber-apk-signer, and others. This subsystem handles the downloading, installation, and updating of these tools to ensure that users always have access to compatible versions. For information about how these tools are used in the workflow, see [External Tool Integration](#4).

Sources: [src/utils/updater.ts:1-168]()

## Key Components

The Tool Update and Management system consists of several interconnected components that work together to ensure all required external tools are available and up-to-date.

```mermaid
flowchart TD
    subgraph "Tool Update and Management System"
        UC["updateTools()"] --> GUC["getUpdateConfig()"]
        CAIT["checkAndInstallTools()"] --> GUC
        GUC --> |"Returns Config"| CAIT
        GUC --> |"Returns Config"| UC
        UC --> |"If updates needed"| NU["Notification UI"]
        NU --> |"User confirms"| DT["downloadTool()"]
        CAIT --> |"If tools missing"| DT
        DT --> DF["downloadFile()"]
        DT --> |"Update VS Code config"| VSC["VS Code Configuration"]
    end
    
    subgraph "External Components"
        CF["Config File (JSON)"] <--> GUC
        RC["Remote Config"] --> GUC
        VSC --> |"Reads"| CAIT
        VSC --> |"Reads"| UC
        DF --> |"Writes"| FS["File System"]
    end
```

Sources: [src/utils/updater.ts:56-109](), [src/utils/updater.ts:115-139](), [src/utils/updater.ts:146-168](), [src/utils/downloader.ts:19-54]()

### Tool Configuration

The system relies on a configuration file that defines the details of each external tool. This configuration is retrieved from a remote URL and cached locally. The configuration is refreshed if the local cache is older than 24 hours.

```mermaid
classDiagram
    class Tool {
        +string name
        +string version
        +string downloadUrl
        +string fileName
        +string configName
        +boolean zipped
        +string? unzipDir
    }
    
    class Config {
        +Tool[] tools
    }
    
    Config "1" --> "*" Tool : contains
```

Sources: [src/utils/updater.ts:16-45](), [src/utils/updater.ts:50](), [src/utils/updater.ts:146-168]()

### Tool Checking and Installation Process

The `checkAndInstallTools` function ensures all required tools are installed before performing operations. It checks if each tool exists and downloads any missing tools.

```mermaid
flowchart TD
    Start["checkAndInstallTools()"] --> GetConfig["Get update configuration"]
    GetConfig --> ForEachTool["For each tool in config"]
    ForEachTool --> CheckExists{"Tool exists?"}
    CheckExists -->|"Yes"| NextTool["Next tool"]
    CheckExists -->|"No"| DownloadTool["Download tool"]
    DownloadTool --> IsApktool{"Is apktool?"}
    IsApktool -->|"Yes"| EmptyFramework["Empty framework directory"]
    IsApktool -->|"No"| NextTool
    EmptyFramework --> NextTool
    NextTool --> CheckMoreTools{"More tools?"}
    CheckMoreTools -->|"Yes"| ForEachTool
    CheckMoreTools -->|"No"| Done["Done"]
```

Sources: [src/utils/updater.ts:115-139]()

### Tool Update Process

The `updateTools` function handles updating tools. It checks if tools need updates and prompts the user before downloading updates.

```mermaid
flowchart TD
    Start["updateTools()"] --> CheckFirstRun{"First run?"}
    CheckFirstRun -->|"Yes"| CreateFile["Create first_run_completed file"]
    CreateFile --> End["End"]
    CheckFirstRun -->|"No"| CheckSettings{"Updates enabled?"}
    CheckSettings -->|"No"| End
    CheckSettings -->|"Yes"| GetConfig["Get update configuration"]
    GetConfig --> CheckTools["Check each tool"]
    CheckTools --> NeedsUpdate{"Any tools need update?"}
    NeedsUpdate -->|"No"| End
    NeedsUpdate -->|"Yes"| ShowNotification["Show update notification"]
    ShowNotification --> UserChoice{"User clicks update?"}
    UserChoice -->|"No"| End
    UserChoice -->|"Yes"| ForEachTool["For each tool that needs update"]
    ForEachTool --> RemoveConfig["Remove tool path from configuration"]
    RemoveConfig --> DownloadTool["Download tool"]
    DownloadTool --> NextTool["Next tool"]
    NextTool --> MoreTools{"More tools?"}
    MoreTools -->|"Yes"| ForEachTool
    MoreTools -->|"No"| End
```

Sources: [src/utils/updater.ts:56-109]()

## Tool Data Structure

The `Tool` type defines the structure for each tool managed by the system:

| Property | Type | Description |
|----------|------|-------------|
| name | string | Name of the tool |
| version | string | Latest supported version of the tool |
| downloadUrl | string | URL to download the tool from |
| fileName | string | Exact filename for the downloaded tool |
| configName | string | Name of the configuration setting in VS Code |
| zipped | boolean | Indicates if the file is compressed and needs extraction |
| unzipDir | string (optional) | Directory to extract the file to if it's zipped |

Sources: [src/utils/updater.ts:16-45]()

## Download Process

The download process is handled by the `downloader.ts` module, which provides functions for downloading files and tools.

```mermaid
flowchart TD
    Start["downloadTool(tool)"] --> ShowOutput["Show output channel"]
    ShowOutput --> DownloadFile["Download file from URL"]
    DownloadFile --> WriteToDisk["Write file to disk"]
    WriteToDisk --> IsZipped{"Is zipped?"}
    IsZipped -->|"Yes"| Extract["Extract to specified directory"]
    IsZipped -->|"No"| UpdateConfig["Update VS Code configuration"]
    Extract --> UpdateConfig
    UpdateConfig --> End["Return file path"]

    subgraph "downloadFile(url)"
        DF_Start["Create HTTPS request"] --> DF_Response["Process response"]
        DF_Response --> DF_Redirect{"Is redirect?"}
        DF_Redirect -->|"Yes"| DF_Recurse["Recursive call with new URL"]
        DF_Redirect -->|"No"| DF_StatusCheck{"Status 200?"}
        DF_StatusCheck -->|"No"| DF_Reject["Reject with error"]
        DF_StatusCheck -->|"Yes"| DF_Download["Download with progress tracking"]
        DF_Download --> DF_End["Return buffer"]
    end
```

Sources: [src/utils/downloader.ts:19-54](), [src/utils/downloader.ts:61-125]()

## Configuration and Storage

The Tool Update and Management system uses several configuration settings and storage locations:

1. **Local Storage**: Tools are stored in the `.apklab` directory in the user's home directory
2. **Configuration Cache**: The tool configuration is cached in `~/.apklab/config.json`
3. **VS Code Configuration**: Tool paths are stored in the extension's VS Code configuration
4. **Remote Configuration**: Tool metadata is retrieved from `https://apklab.surendrajat.xyz/apklab_update_config.json`

Sources: [src/data/constants.ts:23-24](), [src/data/constants.ts:30-31](), [src/utils/updater.ts:146-168]()

## Integration with Extension Lifecycle

The Tool Update and Management system integrates with the APKLab extension lifecycle:

```mermaid
sequenceDiagram
    participant EXT as Extension Activation
    participant TUM as Tool Update Manager
    participant UI as VS Code UI
    participant FS as File System
    participant RC as Remote Config
    
    EXT->>TUM: checkAndInstallTools()
    TUM->>RC: Request config
    RC-->>TUM: Return config
    TUM->>FS: Check for existing tools
    
    alt Missing tools found
        TUM->>TUM: downloadTool()
        TUM->>UI: Show download progress
        TUM->>FS: Save downloaded tools
        TUM->>EXT: Tools ready
    else All tools present
        TUM->>EXT: Tools ready
    end
    
    Note over EXT: Later during extension usage
    
    EXT->>TUM: updateTools() (periodic check)
    TUM->>RC: Request config
    RC-->>TUM: Return config
    TUM->>FS: Check for outdated tools
    
    alt Updates available
        TUM->>UI: Show update notification
        
        alt User accepts update
            UI->>TUM: Update confirmed
            TUM->>TUM: downloadTool()
            TUM->>UI: Show download progress
            TUM->>FS: Save updated tools
        else User declines
            UI->>TUM: Update canceled
        end
    end
```

Sources: [src/utils/updater.ts:56-109](), [src/utils/updater.ts:115-139]()

## First Run Experience

The system provides a special handling for the first run of the extension:

1. On first run, it creates a marker file (`first_run_completed`) in the `.apklab` directory
2. During subsequent runs, the update process is only executed if this file exists
3. The first run bypasses update notifications and goes directly to installation if needed

Sources: [src/utils/updater.ts:57-62]()

## Customization

Users can disable automatic tool updates through the VS Code settings:

```json
{
  "apklab.updateTools": false
}
```

This setting can be modified in the VS Code settings UI or directly in the `settings.json` file.

Sources: [src/utils/updater.ts:63-65]()

## Error Handling

The system includes error handling for various scenarios:

1. Failed downloads are reported to the output channel
2. Network errors during configuration retrieval will fall back to cached configuration
3. Extraction failures for zipped tools are reported but don't halt the process

Sources: [src/utils/downloader.ts:50-53](), [src/utils/updater.ts:163-165](), [src/utils/downloader.ts:36-40]()

---

# Page: User Interface

# User Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [assets/decode.gif](assets/decode.gif)
- [assets/rebuild.gif](assets/rebuild.gif)
- [src/interface.ts](src/interface.ts)
- [src/utils/quick-picks.ts](src/utils/quick-picks.ts)

</details>



This document covers the User Interface components of APKLab, focusing on how the extension interacts with users through VS Code's UI mechanisms and orchestrates workflows for Android APK analysis. The UI system collects user input, presents processing options, and coordinates the execution of various reverse engineering tools.

For information about how commands are registered and executed, see [Command System](#3.1). For details on the specific tools integrated into APKLab, see [External Tool Integration](#4).

## UI Components Overview

The APKLab user interface consists of several key components that facilitate user interaction:

```mermaid
flowchart TD
    subgraph "APKLab UI Components"
        FileChooser["File Chooser Dialog"]
        QuickPick["QuickPick Selection Menus"]
        OutputChannel["Output Channel"]
        CommandPalette["Command Palette"]
    end
    
    FileChooser --> |"Selects"| APK["APK Files"]
    QuickPick --> |"Configures"| ProcessingOptions["Processing Options"]
    CommandPalette --> |"Triggers"| APKLabCommands["APKLab Commands"]
    
    subgraph "Workflow Orchestration"
        UINamespace["UI Namespace"]
        QuickPickUtil["quickPickUtil Namespace"]
    end
    
    UINamespace --> |"Uses"| FileChooser
    UINamespace --> |"Uses"| QuickPick
    QuickPickUtil --> |"Provides"| QuickPickItems["QuickPick Items"]
    QuickPick --> |"Displays"| QuickPickItems
    
    UINamespace --> |"Orchestrates"| WorkflowExecution["Workflow Execution"]
    
    WorkflowExecution --> ApktoolExecution["Apktool Execution"]
    WorkflowExecution --> JadxExecution["Jadx Execution"]
    WorkflowExecution --> QuarkExecution["Quark Analysis"]
    WorkflowExecution --> GitInitialization["Git Initialization"]
```

Sources: [src/interface.ts:11-147]()

## UI Namespace Implementation

The UI system is primarily implemented in the `UI` namespace within `interface.ts`. This namespace contains methods that handle user interactions and coordinate the execution of APK processing workflows.

### Core UI Methods

The main methods in the UI namespace include:

| Method | Purpose | Implementation |
|--------|---------|----------------|
| `showArgsQuickPick` | Displays a multi-select QuickPick menu | [src/interface.ts:18-29]() |
| `openApkFile` | Handles APK file selection and initial processing | [src/interface.ts:34-129]() |
| `rebuildAPK` | Handles APK rebuilding with user-selected options | [src/interface.ts:135-146]() |

Sources: [src/interface.ts:11-147]()

## QuickPick Interface

APKLab extensively uses VS Code's QuickPick interface to present options to users. These are defined and managed through the `quickPickUtil` namespace.

### QuickPick Structure

```mermaid
classDiagram
    class QuickPickItem {
        +string label
        +string detail
        +string description
        +boolean alwaysShow
        +boolean picked
    }
    
    class quickPickUtil {
        +getQuickPickItems(category: string)
        +setQuickPickDefault(category: string, label: string)
    }
    
    class QuickPickCategories {
        +rebuildQuickPickItems
        +decodeQuickPickItems
    }
    
    QuickPickCategories --> QuickPickItem : contains
    quickPickUtil --> QuickPickCategories : accesses
```

Sources: [src/utils/quick-picks.ts:1-108]()

### QuickPick Categories

APKLab defines two main categories of QuickPick items:

1. **Decode Options** (`decodeQuickPickItems`):
   - APK decompilation options
   - Jadx-specific options
   - Quark analysis option
   
2. **Rebuild Options** (`rebuildQuickPickItems`):
   - APK rebuilding options
   - AAPT2 selection
   - Debug mode
   - Resource handling options

Each QuickPick item includes:
- `label`: The command-line argument or option name
- `detail`: A description of the option's function
- `description`: The tool category (e.g., "apktool", "jadx")
- `alwaysShow`: Whether to always display the option
- `picked`: Whether the option is selected by default

Sources: [src/utils/quick-picks.ts:3-91]()

## APK Processing Workflows

### APK Opening and Analysis Workflow

```mermaid
sequenceDiagram
    participant User
    participant UI as "UI.openApkFile"
    participant FileChooser as "VS Code File Chooser"
    participant QuickPick as "VS Code QuickPick"
    participant Apktool
    participant Jadx
    participant Quark
    participant Git
    participant VSCode

    User->>UI: Trigger open APK command
    UI->>FileChooser: Show file chooser dialog
    FileChooser-->>UI: Return selected APK
    UI->>QuickPick: Show processing options
    QuickPick-->>UI: Return selected options
    
    UI->>UI: Parse selected options
    
    UI->>Apktool: decodeAPK(apkFilePath, projectDir, args)
    
    alt decompileJava option selected
        UI->>Jadx: decompileAPK(apkFilePath, projectDir, jadxArgs)
    end
    
    alt quarkAnalysis option selected
        UI->>Quark: analyzeAPK(apkFilePath, projectDir)
    end
    
    alt initProjectDirAsGit configuration enabled
        UI->>Git: initGitDir(projectDir, "Initial APKLab project")
    end
    
    UI->>VSCode: Open project directory in new window
```

Sources: [src/interface.ts:34-129]()

### APK Rebuilding Workflow

```mermaid
sequenceDiagram
    participant User
    participant UI as "UI.rebuildAPK"
    participant QuickPick as "VS Code QuickPick"
    participant Apktool

    User->>UI: Trigger rebuild APK command
    UI->>QuickPick: Show rebuild options
    QuickPick-->>UI: Return selected options
    UI->>Apktool: rebuildAPK(apktoolYmlPath, args)
```

Sources: [src/interface.ts:135-146]()

## User Input Processing

The UI system processes user inputs by:

1. **Extracting Selected Options**: Translating QuickPick selections into command-line arguments
   ```javascript
   const args = quickPickItems.map<string>((item) => item.label);
   ```

2. **Determining Special Processing**: Identifying special options based on description markers
   ```javascript
   const decompileJavaIndex = argDescriptions.indexOf("[Use Jadx]");
   const quarkAnalysisIndex = argDescriptions.indexOf("[Use Quark-Engine]");
   ```

3. **Filtering Tool-Specific Arguments**: Separating arguments by tool type
   ```javascript
   if (jadxOptionsIndex > -1) {
       jadxArgs = args.splice(jadxOptionsIndex, jadxOptionsNumber);
   }
   ```

Sources: [src/interface.ts:44-85]()

## Configuration Integration

The UI system integrates with VS Code's configuration system to adapt its behavior based on user preferences:

```javascript
const initializeGit = workspace
    .getConfiguration(extensionConfigName)
    .get("initProjectDirAsGit");
```

This allows for customizable workflows that respect user settings without requiring code changes.

Sources: [src/interface.ts:111-115]()

## Error Handling

The UI components include error handling mechanisms to inform users when operations cannot be completed, particularly when external dependencies are missing:

```javascript
if (!Quark.checkQuarkInstalled()) {
    quarkAnalysis = false;
    window.showErrorMessage(
        "APKLab: Quark command not found, \
        please make sure you have installed python3 and Quark-Engine. \
        Check here to install Quark-Engine: \
        https://github.com/quark-engine/quark-engine",
    );
    return;
}
```

Sources: [src/interface.ts:75-84]()

## Output Communication

The UI system communicates operation status and results through:

1. **VS Code Output Channel**: For logging detailed operation information
   ```javascript
   outputChannel.appendLine("APKLAB: no APK file was chosen");
   ```

2. **VS Code Notification Messages**: For important alerts and errors

Sources: [src/interface.ts:127-128]()

## Summary

The User Interface system in APKLab serves as the integration layer between the user and the various Android reverse engineering tools. It provides intuitive VS Code-native interfaces for file selection and configuration, interprets user selections into appropriate tool arguments, and orchestrates the complete workflow from APK selection to project creation and modification.

This modular design allows APKLab to present a unified interface while delegating the actual processing work to specialized tool integration modules.

---

# Page: External Tool Integration

# External Tool Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [package.json](package.json)

</details>



## Purpose and Scope

This document provides a comprehensive overview of how APKLab integrates external Android reverse engineering tools to create a unified workbench experience. The page covers the architecture of tool integration, tool management, and specific details of each integrated tool's functionality. For details on how to configure these tools, see [Installation and Configuration](#2), and for in-depth information on specific tool integrations, refer to their respective sub-pages ([Apktool Integration](#4.1), [Jadx Integration](#4.2), etc.).

## Integration Architecture

APKLab's design centers around seamless integration of specialized Android reverse engineering tools, exposing their functionality through a unified command interface within VS Code.

### Tool Integration Layer Diagram

```mermaid
graph TB
    VSCode["VS Code Extension Host"]
    APKLab["APKLab Extension"]
    
    subgraph "Tool Integration Layer"
        ApktoolInt["Apktool Integration"]
        JadxInt["Jadx Integration"] 
        ApkSignerInt["uber-apk-signer Integration"]
        ApkMitmInt["apk-mitm Integration"]
        QuarkInt["Quark-Engine Integration"]
        AdbInt["ADB Integration"]
        GitInt["Git Integration"]
    end
    
    subgraph "External Tools"
        Apktool["apktool.jar"]
        Jadx["jadx"]
        ApkSigner["uber-apk-signer.jar"]
        ApkMitm["apk-mitm"]
        Quark["Quark-Engine"]
        ADB["adb"]
        Git["git"]
    end
    
    VSCode --> APKLab
    
    APKLab --> ApktoolInt
    APKLab --> JadxInt
    APKLab --> ApkSignerInt
    APKLab --> ApkMitmInt
    APKLab --> QuarkInt
    APKLab --> AdbInt
    APKLab --> GitInt
    
    ApktoolInt --> Apktool
    JadxInt --> Jadx
    ApkSignerInt --> ApkSigner
    ApkMitmInt --> ApkMitm
    QuarkInt --> Quark
    AdbInt --> ADB
    GitInt --> Git
```

Sources: [package.json:20-42](), [README.md:14-15]()

### Command Flow Diagram

```mermaid
sequenceDiagram
    participant User
    participant VSCode as "VS Code"
    participant APKLab as "APKLab Extension"
    participant Dependency as "Dependency Manager"
    participant Tool as "External Tool"
    
    User->>VSCode: Invoke command
    VSCode->>APKLab: Execute command handler
    
    APKLab->>Dependency: Check if tool is available
    
    alt Tool not available
        Dependency->>APKLab: Tool missing
        APKLab->>User: Prompt to download
        User->>APKLab: Confirm download
        APKLab->>Dependency: Download and install tool
    end
    
    APKLab->>Tool: Execute tool with parameters
    Tool->>APKLab: Return output/results
    APKLab->>VSCode: Update UI/workspace
    VSCode->>User: Show results
```

Sources: [package.json:49-78](), [package.json:171-217]()

## Tool Management System

APKLab provides a sophisticated system for automatically managing external tool dependencies. This system handles downloading, installing, and updating the required tools.

### Tool Download and Update Workflow

```mermaid
flowchart TD
    A["Extension Activation"] --> B{"Check if tools\nare installed"}
    
    B -->|"Missing"| C["Prompt to download"]
    C -->|"User confirms"| D["Download tools"]
    
    B -->|"Installed but\nupdates available"| E{"User has enabled\nupdates"}
    E -->|"Yes"| F["Prompt to update"]
    F -->|"User confirms"| D
    E -->|"No"| G["Skip update"]
    
    B -->|"Up to date"| G
    
    D --> H["Install tools to\nextension directory"]
    H --> I["Update configuration\nwith tool paths"]
    I --> J["Continue operation"]
    G --> J
```

Sources: [package.json:173-192](), [README.md:110-126]()

## Integrated Tools Overview

APKLab integrates the following external tools to provide a comprehensive Android reverse engineering environment:

| Tool | Purpose | Integration Type | Auto-managed |
|------|---------|------------------|--------------|
| Apktool | APK decoding and rebuilding | JAR execution | Yes |
| Jadx | Java decompilation | Binary execution | Yes |
| uber-apk-signer | APK signing | JAR execution | Yes |
| apk-mitm | HTTPS inspection patching | Node module | Yes |
| Quark-Engine | Malware analysis | System dependency | No |
| ADB | Device interaction | System dependency | No |
| Git | Version control | System dependency | No |

Sources: [package.json:20-42](), [README.md:45-62](), [README.md:64-75]()

### Apktool Integration

Apktool is the core tool for APK resource decoding and rebuilding. APKLab executes Apktool as a JAR file to perform the following operations:

- Decode APK resources to editable formats
- Disassemble DEX to Smali bytecode
- Rebuild modified projects into new APKs
- Manage framework resources

The Apktool integration supports various command-line arguments through APKLab's UI.

Sources: [package.json:173-177](), [README.md:45-46](), [README.md:49-50]()

### Jadx Integration

Jadx is used to decompile DEX bytecode to Java source code. APKLab integrates Jadx to:

- Decompile APK files to Java source
- Provide reference Java code alongside Smali
- Enable source code analysis

Sources: [package.json:183-187](), [README.md:47]()

### Uber-apk-signer Integration

Uber-apk-signer handles APK signing after rebuilding. APKLab integrates this tool to:

- Sign rebuilt APKs
- Support custom keystore configurations
- Verify APK signatures

Sources: [package.json:178-182](), [README.md:54](), [README.md:127-140]()

### APK-MITM Integration

APK-MITM is integrated as a Node.js module to patch APKs for HTTPS inspection:

- Apply certificate pinning bypasses
- Prepare APKs for network traffic analysis
- Enable HTTPS interception

Sources: [package.json:254-256](), [README.md:52]()

### Quark-Engine Integration

Quark-Engine provides malware analysis capabilities. APKLab integrates it to:

- Generate security analysis reports
- Identify potential malicious behavior
- Visualize analysis results

Sources: [README.md:48](), [README.md:70-72]()

### ADB Integration

Android Debug Bridge (ADB) integration enables device interaction:

- Install rebuilt APKs to devices
- Manage device connections
- Support testing modified APKs

Sources: [README.md:74-75]()

### Git Integration

Git integration provides version control capabilities:

- Initialize project directories as Git repositories
- Track changes to decompiled/disassembled code
- Support collaborative reverse engineering

Sources: [package.json:213-217](), [README.md:49]()

## Tool Configuration System

APKLab provides a flexible configuration system that allows users to specify custom paths for external tools, configure keystore information for APK signing, and enable/disable automatic updates.

### Tool Path Configuration

```mermaid
graph TD
    subgraph "User Configuration"
        ApktoolPathConfig["apklab.apktoolPath"]
        JadxDirConfig["apklab.jadxDirPath"]
        ApkSignerPathConfig["apklab.apkSignerPath"]
    end
    
    subgraph "Tool Resolution Logic"
        CheckUserConfig["Check user-configured path"]
        CheckDownloaded["Check downloaded tool path"]
        PromptDownload["Prompt to download"]
    end
    
    CheckUserConfig -->|"Path configured"| UseUserPath["Use user-configured path"]
    CheckUserConfig -->|"Not configured"| CheckDownloaded
    
    CheckDownloaded -->|"Tool downloaded"| UseDownloadedPath["Use downloaded tool path"]
    CheckDownloaded -->|"Not downloaded"| PromptDownload
    
    ApktoolPathConfig --> CheckUserConfig
    JadxDirConfig --> CheckUserConfig
    ApkSignerPathConfig --> CheckUserConfig
```

Sources: [package.json:173-187](), [README.md:114-126]()

### APK Signing Configuration

For APK signing, APKLab supports user-provided keystores through the following configuration options:

- `apklab.keystorePath`: Path to Java keystore file
- `apklab.keystorePassword`: Keystore password
- `apklab.keyAlias`: Key alias within the keystore
- `apklab.keyPassword`: Password for the specific key

These configurations allow for custom signing identities during the APK rebuilding process.

Sources: [package.json:193-212](), [README.md:127-140]()

## Command Integration

APKLab registers VS Code commands that directly invoke the integrated tools, making them accessible through the Command Palette and context menus.

| Command | Tool | Purpose |
|---------|------|---------|
| `apklab.openApkFile` | Apktool, Jadx, Quark | Open and process APK files |
| `apklab.rebuildApkFile` | Apktool, uber-apk-signer | Rebuild and sign APKs |
| `apklab.patchApkForHttps` | apk-mitm | Apply HTTPS inspection patches |
| `apklab.installApkFile` | ADB | Install APKs to devices |
| `apklab.emptyFrameworkDir` | Apktool | Manage framework resources |
| `apklab.quarkReport` | Quark-Engine | View security analysis reports |

These commands appear in context menus based on the current file or workspace state, providing contextual access to the appropriate tools.

Sources: [package.json:49-78](), [package.json:79-168]()

## Data Flow Architecture

The following diagram illustrates how data flows between APKLab and the integrated external tools during a typical Android reverse engineering workflow:

```mermaid
flowchart LR
    subgraph "APK Processing Workflow"
        APK["APK File"] --> Decode["Apktool Decode"]
        APK --> Decompile["Jadx Decompile"]
        APK --> Analyze["Quark Analysis"]
        
        Decode --> Resources["Decoded Resources"]
        Decode --> Smali["Smali Bytecode"]
        Decompile --> Java["Java Source"]
        Analyze --> Report["Security Report"]
        
        Resources --> Modify["User Modifications"]
        Smali --> Modify
        
        Modify --> Rebuild["Apktool Rebuild"]
        Rebuild --> UnsignedAPK["Unsigned APK"]
        UnsignedAPK --> Sign["uber-apk-signer"]
        Sign --> SignedAPK["Signed APK"]
        
        SignedAPK --> MITM["apk-mitm Patching"]
        MITM --> PatchedAPK["HTTPS-Inspectable APK"]
        
        SignedAPK --> Install["ADB Install"]
        PatchedAPK --> Install
    end
```

Sources: [README.md:78-108]()

## Extensibility

APKLab's tool integration architecture is designed for extensibility, allowing for the addition of new tools or the replacement of existing integrations. The modular design separates the tool integrations from the core extension functionality, making it easier to maintain and expand the tool ecosystem.

---

# Page: Apktool Integration

# Apktool Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/test/suite/extension.test.ts](src/test/suite/extension.test.ts)
- [src/tools/apktool.ts](src/tools/apktool.ts)

</details>



## Purpose and Scope

This document details the integration of Apktool within the APKLab extension. It explains how APKLab interfaces with Apktool to provide core functionality for APK decoding, rebuilding, and framework directory management. For information about other tool integrations like Jadx or APK signing, see [External Tool Integration](#4) and the respective subsections.

Sources: [src/tools/apktool.ts:8-125]()

## Apktool Overview

Apktool is a third-party tool for reverse engineering Android APK files. It allows users to decode resources to nearly original form and rebuild them after modifications. APKLab integrates Apktool as a key component of its reverse engineering workflow to provide the following capabilities:

1. Disassembling APK resources and Dalvik bytecode
2. Reading and parsing APK metadata
3. Rebuilding modified APKs
4. Managing the Apktool framework directory

```mermaid
flowchart TD
    subgraph "Apktool Integration"
        ApktoolTool["apktool namespace"]
        ApktoolJar["apktool.jar"]
        
        ApktoolTool -- "executes" --> ApktoolJar
        
        subgraph "Core Functions"
            Decode["decodeAPK()"]
            Rebuild["rebuildAPK()"]
            GetApkName["getApkNameFromApkToolYaml()"]
            EmptyFrameworkDir["emptyFrameworkDir()"]
        end
        
        ApktoolTool --> Decode
        ApktoolTool --> Rebuild
        ApktoolTool --> GetApkName
        ApktoolTool --> EmptyFrameworkDir
    end
```

Sources: [src/tools/apktool.ts:8-125]()

## Integration Architecture

The APKLab extension integrates Apktool through a TypeScript namespace that provides wrapper functions around the Java-based Apktool JAR file. The integration involves:

1. **Tool Management**: Apktool's JAR file is downloaded and managed by APKLab's tool update system
2. **Command Execution**: All Apktool operations are executed as child processes using Java
3. **Configuration**: The path to the Apktool JAR is stored in VS Code's configuration
4. **Output Handling**: Results and logs are displayed in the extension's output channel

```mermaid
sequenceDiagram
    participant UI as "APKLab UI"
    participant Namespace as "apktool namespace"
    participant Executor as "executeProcess()"
    participant Java as "Java Runtime"
    participant ApkTool as "apktool.jar"
    participant FileSystem as "File System"
    
    UI->>Namespace: Call apktool function
    Namespace->>FileSystem: Read configuration
    Namespace->>Executor: Execute with appropriate args
    Executor->>Java: Spawn Java process
    Java->>ApkTool: Run with args
    ApkTool->>FileSystem: Perform operations (decode/rebuild)
    ApkTool-->>Java: Operation result
    Java-->>Executor: Process exit
    Executor-->>Namespace: Success/failure
    Namespace-->>UI: Operation result
```

Sources: [src/tools/apktool.ts:33-62](), [src/tools/apktool.ts:70-102]()

## Core Features

### Decoding APKs

The `decodeAPK` function disassembles an APK file, extracting its resources and converting Dalvik bytecode to Smali format. This produces a project directory that can be modified before rebuilding.

```mermaid
flowchart LR
    APK["APK File"] --> Decode["decodeAPK()"]
    Decode --> ProjectDir["Project Directory"]
    ProjectDir --> Smali["Smali Code"]
    ProjectDir --> Resources["Resources"]
    ProjectDir --> Manifest["AndroidManifest.xml"]
    ProjectDir --> ApktoolYml["apktool.yml"]
```

Key implementation details:
- Function: `apktool.decodeAPK(apkFilePath, projectDir, apktoolArgs)`
- Arguments:
  - `apkFilePath`: Path to the APK file to decode
  - `projectDir`: Output directory for decoded files
  - `apktoolArgs`: Additional arguments to pass to Apktool (optional)
- Process: Executes the Apktool JAR with the `d` (decode) command
- Output: Creates a directory containing the decoded APK contents

Sources: [src/tools/apktool.ts:33-62](), [src/test/suite/extension.test.ts:47-61]()

### Rebuilding APKs

The `rebuildAPK` function reassembles a previously decoded APK project directory back into an APK file. After rebuilding, the APK is automatically signed using uber-apk-signer.

```mermaid
flowchart LR
    ProjectDir["Project Directory"] --> ApktoolYml["apktool.yml"]
    ApktoolYml --> Rebuild["rebuildAPK()"]
    Rebuild --> UnsignedAPK["Unsigned APK"]
    UnsignedAPK --> SignAPK["apkSigner.signAPK()"]
    SignAPK --> SignedAPK["Signed APK"]
```

Key implementation details:
- Function: `apktool.rebuildAPK(apktoolYmlPath, apktoolArgs)`
- Arguments:
  - `apktoolYmlPath`: Path to the apktool.yml file (identifies the project directory)
  - `apktoolArgs`: Additional arguments to pass to Apktool (optional)
- Process:
  1. Reads the original APK filename from apktool.yml
  2. Executes Apktool JAR with the `b` (build) command
  3. Automatically signs the rebuilt APK if successful
- Output: Creates a signed APK in the `{projectDir}/dist` folder

Sources: [src/tools/apktool.ts:70-102](), [src/test/suite/extension.test.ts:120-144]()

### Framework Management

The `emptyFrameworkDir` function cleans up the Apktool framework directory, which contains cached framework resources. This can be useful when framework files become corrupted or outdated.

Key implementation details:
- Function: `apktool.emptyFrameworkDir()`
- Process: Executes the Apktool JAR with the `empty-framework-dir --force` command
- Output: Clears framework files from Apktool's framework directory

Sources: [src/tools/apktool.ts:104-124](), [src/test/suite/extension.test.ts:146-175]()

### Helper Functions

The `getApkNameFromApkToolYaml` function extracts the original APK filename from the apktool.yml file, which is generated during the decode process. This function is used internally by the `rebuildAPK` function.

Key implementation details:
- Function: `apktool.getApkNameFromApkToolYaml(apktoolYamlPath)`
- Arguments: `apktoolYamlPath`: Path to the apktool.yml file
- Process: Reads the file and extracts the original APK filename using regex
- Output: Returns the original APK filename as a string

Sources: [src/tools/apktool.ts:14-25]()

## Integration with Other Components

Apktool integration works closely with other components of APKLab:

| Component | Interaction with Apktool |
|-----------|--------------------------|
| APK Signing | Rebuilt APKs are automatically signed using uber-apk-signer |
| UI Layer | UI components trigger Apktool operations through commands |
| Command System | Registers and exposes Apktool functionality to VS Code |
| Tool Update System | Manages the download and update of the Apktool JAR file |

Sources: [src/tools/apktool.ts:70-102](), [src/test/suite/extension.test.ts:120-144]()

## Configuration

Apktool configuration in APKLab is managed through VS Code settings:

- The path to the Apktool JAR file is stored in the `apklab.apktoolPath` configuration setting
- This path is retrieved through `vscode.workspace.getConfiguration(extensionConfigName).get("apktoolPath")`

Sources: [src/tools/apktool.ts:38-40](), [src/tools/apktool.ts:74-76](), [src/tools/apktool.ts:108-110]()

## Command Execution

All Apktool operations are executed as Java processes using the `executeProcess` utility:

```mermaid
flowchart LR
    ApktoolFunction["apktool function"] --> CreateArgs["Create args array"]
    CreateArgs --> ExecuteProcess["executeProcess()"]
    ExecuteProcess --> JavaProcess["Java process with apktool.jar"]
    JavaProcess --> CheckOutput["Check output file existence"]
    CheckOutput --> HandleCallbacks["Handle success/failure callbacks"]
```

The execution process includes:
1. Creating an arguments array for the Java command
2. Executing Java with the Apktool JAR file
3. Monitoring the process output
4. Verifying the existence of expected output files
5. Handling success or failure callbacks

Sources: [src/tools/apktool.ts:56-62](), [src/tools/apktool.ts:91-101](), [src/tools/apktool.ts:118-123]()

## Usage Examples

The following examples demonstrate typical usage patterns of Apktool in APKLab:

### Example 1: Decoding an APK

```javascript
// Decode an APK file to a project directory
await apktool.decodeAPK(
    "/path/to/example.apk",    // APK file path
    "/path/to/project_dir",    // Output directory
    ["--no-res"]               // Optional arguments (skip resources)
);
```

### Example 2: Rebuilding an APK

```javascript
// Rebuild a previously decoded APK
await apktool.rebuildAPK(
    "/path/to/project_dir/apktool.yml",  // Path to apktool.yml
    ["--use-aapt2"]                      // Optional arguments
);
// The rebuilt APK will be in /path/to/project_dir/dist/
```

### Example 3: Emptying the Framework Directory

```javascript
// Clean up the Apktool framework directory
await apktool.emptyFrameworkDir();
```

Sources: [src/test/suite/extension.test.ts:47-61](), [src/test/suite/extension.test.ts:120-144](), [src/test/suite/extension.test.ts:146-175]()

---

# Page: Jadx Integration

# Jadx Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/test/suite/extension.test.ts](src/test/suite/extension.test.ts)
- [src/tools/jadx.ts](src/tools/jadx.ts)

</details>



This document describes how APKLab integrates Jadx, a powerful decompiler for Android DEX and Java bytecode. Jadx is used in APKLab to convert APK files into human-readable Java source code, enabling effective reverse engineering and analysis of Android applications. For information about APK decoding using Apktool, see [Apktool Integration](#4.1).

## Overview of Jadx Integration

Jadx is a critical component in the APKLab tool ecosystem, providing Java decompilation capabilities for Android applications. The integration enables users to:

- Convert DEX bytecode into Java source code
- Generate readable and browsable source code
- Navigate through the decompiled application structure

```mermaid
flowchart TB
    subgraph "APKLab Extension"
        UI["User Interface"]
        Config["Configuration System"]
        ToolMgr["Tool Manager"]
    end

    subgraph "Jadx Integration"
        JadxNS["jadx namespace"]
        DecompileFunc["decompileAPK() function"]
    end

    subgraph "External Tool"
        JadxExe["Jadx Executable"]
    end

    APK["APK File"] --> DecompileFunc
    UI --> JadxNS
    Config -- "jadxDirPath setting" --> JadxNS
    JadxNS --> DecompileFunc
    DecompileFunc -- "executes" --> JadxExe
    JadxExe -- "produces" --> JavaSrc["Java Source Files"]
```

Sources: [src/tools/jadx.ts:1-40]()

## Configuration and Setup

Jadx is managed as an external dependency in APKLab. The extension handles:

1. Downloading and installing the Jadx tool during initial setup
2. Managing the path to the Jadx installation directory
3. Configuring platform-specific executable paths (batch file for Windows, shell script for Unix-based systems)

The Jadx executable path is determined based on the user's platform:

```
jadxDirPath/bin/jadx      # Linux/macOS
jadxDirPath/bin/jadx.bat  # Windows
```

The `jadxDirPath` configuration is stored in the extension's settings and can be customized by users.

Sources: [src/tools/jadx.ts:18-24]()

## Decompilation Process

The Jadx integration follows a straightforward process for decompiling APK files:

```mermaid
sequenceDiagram
    participant User
    participant APKLab as "APKLab Extension"
    participant JadxModule as "jadx module"
    participant JadxExe as "Jadx Executable"
    participant FS as "File System"

    User->>APKLab: Select APK to decompile
    APKLab->>JadxModule: Call decompileAPK()
    JadxModule->>JadxModule: Prepare parameters
    JadxModule->>JadxExe: Execute with arguments
    JadxExe->>FS: Create java_src directory
    JadxExe->>FS: Write decompiled Java files
    JadxExe->>JadxModule: Return execution status
    JadxModule->>APKLab: Decompilation complete
    APKLab->>User: Open project with decompiled sources
```

The decompiled Java source code is stored in a `java_src` directory within the project directory.

Sources: [src/tools/jadx.ts:13-39](), [src/test/suite/extension.test.ts:63-85]()

## Implementation Details

### jadx Namespace

The Jadx functionality is encapsulated in a namespace called `jadx`, which contains methods for working with the Jadx decompiler.

### decompileAPK Function

The primary function `decompileAPK` handles the decompilation process:

| Parameter | Type | Description |
|-----------|------|-------------|
| apkFilePath | string | Path to the APK file to be decompiled |
| projectDir | string | Directory where the project files will be stored |
| jadxArgs | string[] | Additional arguments to pass to the Jadx executable |

The function performs the following steps:

1. Retrieves the Jadx directory path from extension configuration
2. Constructs the platform-specific path to the Jadx executable
3. Defines the output directory for decompiled Java sources
4. Builds the command-line arguments for Jadx
5. Executes the Jadx process using the `executeProcess` utility

Default Jadx arguments used:
- `-r`: Skip resources processing
- `-q`: Quiet mode (no output)
- `-ds`: Specify the output directory for sources

Sources: [src/tools/jadx.ts:13-39]()

## Testing and Validation

APKLab includes automated tests to verify the Jadx integration. The test:

1. Decompiles a sample APK file
2. Validates that the expected decompiled files exist in the `java_src` directory
3. Ensures the decompilation process completes without errors

This testing approach ensures reliable functionality across different platforms and environments.

Sources: [src/test/suite/extension.test.ts:63-85]()

## Usage in Workflow

In the broader APKLab workflow, Jadx decompilation typically follows these steps:

1. User selects an APK file to analyze
2. APKLab offers the option to decompile the APK with Jadx
3. If selected, the decompileAPK function is called with the appropriate parameters
4. The decompiled Java source files are added to the project directory
5. The user can then browse and analyze the decompiled source code

This integration allows users to seamlessly move between different analysis tools within the APKLab environment, combining Jadx decompilation with other capabilities like Apktool decoding and Quark malware analysis.

Sources: [src/test/suite/extension.test.ts:63-85](), [src/tools/jadx.ts:13-39]()

---

# Page: APK Signing

# APK Signing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [package.json](package.json)
- [src/tools/uber-apk-signer.ts](src/tools/uber-apk-signer.ts)

</details>



This document describes the APK signing process in APKLab. APK signing is a crucial step in the Android application building process, ensuring that apps can be properly installed on Android devices and verifying their authenticity. APKLab integrates the uber-apk-signer tool to provide a streamlined signing experience as part of the rebuild workflow.

For information about the overall APK rebuilding process, see [Rebuilding and Installing APKs](#5.2).

## Overview

APKLab uses uber-apk-signer, a versatile APK signing tool, to sign APKs after they are rebuilt using Apktool. The signing process is integrated into the APK rebuilding workflow and can be configured to use either a default debug keystore or a custom keystore provided by the user.

```mermaid
flowchart TD
    A["Rebuild APK Command"] --> B["apkSigner.signAPK()"]
    B --> C{"Custom Keystore\nConfigured?"}
    C -->|"Yes"| D["Use Custom\nKeystore Parameters"]
    C -->|"No"| E["Use Default Signing"]
    D --> F["Execute uber-apk-signer.jar"]
    E --> F
    F --> G["Signed APK File"]
```

Sources: [src/tools/uber-apk-signer.ts:11-53]()

## Configuration Options

APKLab provides several configuration options for APK signing through VS Code settings:

| Setting | Description | Default |
|---------|-------------|---------|
| `apklab.apkSignerPath` | Path to the uber-apk-signer.jar file | Latest version downloaded by APKLab |
| `apklab.keystorePath` | Path to your Java keystore (.jks or .keystore) file | Empty (uses debug keystore) |
| `apklab.keystorePassword` | Password for your keystore | Empty |
| `apklab.keyAlias` | Alias of the key in the keystore | Empty |
| `apklab.keyPassword` | Password for the key | Empty |

These settings can be configured in VS Code's settings.json file or through the Settings UI.

Sources: [package.json:178-212]()

## Signing Process

The APK signing process in APKLab is implemented in the `apkSigner.signAPK()` function, which is triggered automatically after an APK is rebuilt. The function performs the following steps:

1. Reads the configuration settings from VS Code
2. Constructs command-line arguments for uber-apk-signer
3. Checks if a custom keystore is configured and accessible
4. Adds appropriate keystore parameters if a custom keystore is available
5. Executes the uber-apk-signer.jar with Java
6. Signs the APK with either the custom keystore or a debug keystore

```mermaid
flowchart TD
    A["signAPK(apkFilePath)"] --> B["Read Extension\nConfiguration"]
    B --> C["Prepare Base Command\nArguments"]
    C --> D{"Custom Keystore\nConfigured?"}
    D -->|"All params present &\nkeystore exists"| E["Add Keystore\nParameters"]
    D -->|"Missing params or\nkeystore not found"| F["Continue with\nDefault Signing"]
    E --> G["Execute Process\nwith Java"]
    F --> G
    G --> H["Signed APK\nGenerated"]
```

Sources: [src/tools/uber-apk-signer.ts:11-53]()

## Command Integration

APK signing is integrated into APKLab's command system, particularly with the rebuild commands. When you invoke the "Rebuild the APK" or "Rebuild and Install the APK" commands, the signing process is automatically executed after the APK is rebuilt.

The commands are accessible through:
- Command Palette
- Context menu when editing apktool.yml
- Explorer context menu when right-clicking on apktool.yml

Sources: [package.json:54-69](), [package.json:79-167]()

## Custom Keystore Usage

To use your own keystore for signing APKs:

1. Generate a keystore using the `keytool` utility or Android Studio
2. Configure the following settings in VS Code:
   - `apklab.keystorePath`: Full path to your keystore file
   - `apklab.keystorePassword`: Password for your keystore
   - `apklab.keyAlias`: Alias of the key in your keystore
   - `apklab.keyPassword`: Password for the key

When all these settings are properly configured and the keystore file exists at the specified path, APKLab will use your custom keystore for signing instead of the default debug keystore.

```mermaid
flowchart LR
    subgraph "VS Code Settings"
        A["apklab.keystorePath"]
        B["apklab.keystorePassword"]
        C["apklab.keyAlias"]
        D["apklab.keyPassword"]
    end
    
    subgraph "APK Signing Process"
        E["signAPK Function"]
        F["Keystore Validation"]
        G["Command Construction"]
    end
    
    A --> F
    B --> G
    C --> G
    D --> G
    
    F -->|"File exists"| G
    F -->|"File missing"| H["Default Signing"]
    
    G --> I["Execute uber-apk-signer"]
    H --> I
    
    I --> J["Signed APK"]
```

Sources: [src/tools/uber-apk-signer.ts:28-45]()

## Implementation Details

The APK signing implementation includes these important technical details:

- The `--allowResign` flag is used to allow re-signing of already signed APKs
- The `--overwrite` flag ensures the original APK file is replaced with the signed version
- APKLab checks for the existence of the keystore file before attempting to use custom signing parameters
- If any of the custom keystore parameters are missing or the keystore file doesn't exist, APKLab falls back to the default signing behavior

The core of the implementation is in the `apkSigner.signAPK()` function, which constructs and executes the Java command to run uber-apk-signer.

Sources: [src/tools/uber-apk-signer.ts:20-45]()

## Troubleshooting

Common issues with APK signing include:

1. **Missing keystore file**: Ensure the path in `apklab.keystorePath` is correct and the file exists
2. **Incorrect keystore password**: Verify your keystore password is correctly entered in settings
3. **Incorrect key alias**: Make sure the key alias exists in your keystore
4. **Java not found**: uber-apk-signer requires Java to be installed and available in your PATH

If the signing process fails, check the VS Code output panel for detailed error messages from the uber-apk-signer tool.

---

# Page: HTTPS Inspection

# HTTPS Inspection

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/any-observable-fix.ts](src/any-observable-fix.ts)
- [src/tools/apk-mitm.ts](src/tools/apk-mitm.ts)

</details>



This document covers the HTTPS inspection functionality in APKLab, which allows developers to patch Android applications to enable interception and analysis of HTTPS traffic. This feature integrates the `apk-mitm` library to modify decoded APK projects, making them trust user certificates for proxy-based HTTPS traffic inspection.

For related functionality regarding rebuilding modified APKs, see [Rebuilding and Installing APKs](#5.2).

## Architecture

HTTPS inspection in APKLab is implemented through integration with the open-source `apk-mitm` library, which is encapsulated in the `apkMitm` namespace within the extension.

### Integration Architecture

```mermaid
graph TD
    VSCode["VS Code Editor"] --> APKLab["APKLab Extension"]
    APKLab --> CommandSystem["Command System"]
    CommandSystem --> PatchApkCommand["apklab.patchApkForHttps command"]
    PatchApkCommand --> ApkMitmNamespace["apkMitm namespace"]
    ApkMitmNamespace --> ApplyMitmPatches["applyMitmPatches function"]
    ApplyMitmPatches --> ApkMitmLib["apk-mitm library"]
    ApkMitmLib --> DecodedAPK["Decoded APK Project"]
```

Sources: [src/tools/apk-mitm.ts:9-49]()

## Implementation Details

The core functionality is implemented in the `apkMitm.applyMitmPatches` function, which:

1. Takes the path to an `apktool.yml` file of a decoded APK project
2. Derives the project directory path from this file
3. Invokes the `applyPatches` function from the `apk-mitm` library
4. Monitors patch application progress and reports it to the output channel
5. Shows success or error notifications to the user

### HTTPS Inspection Process Flow

```mermaid
sequenceDiagram
    participant User
    participant VSCode as "VS Code"
    participant APKLab as "APKLab Extension"
    participant ApkMitm as "apkMitm namespace"
    participant ApkMitmLib as "apk-mitm library"
    participant DecodedAPK as "Decoded APK Project"

    User->>VSCode: Invoke "apklab.patchApkForHttps" command
    VSCode->>APKLab: Execute command
    APKLab->>ApkMitm: Call applyMitmPatches(apktoolYmlPath)
    ApkMitm->>ApkMitm: Extract projectDir from apktoolYmlPath
    Note right of ApkMitm: Line 31: const projectDir = path.dirname(apktoolYmlPath)
    ApkMitm->>ApkMitmLib: Call applyPatches(projectDir)
    Note right of ApkMitm: Line 33: await observeListr(applyPatches(projectDir))
    ApkMitmLib->>DecodedAPK: Apply MITM patches
    DecodedAPK-->>ApkMitmLib: Patches applied
    ApkMitmLib-->>ApkMitm: Return result
    ApkMitm-->>APKLab: Show success/error message
    APKLab-->>VSCode: Display notification
    VSCode-->>User: Show notification
```

Sources: [src/tools/apk-mitm.ts:14-48]()

## Technical Workflow

When the `applyMitmPatches` function is called, it follows this process:

```mermaid
flowchart TD
    Start["Command Invocation"] --> OutputStart["Show start message in output channel"]
    OutputStart --> VersionInfo["Output apk-mitm version"]
    VersionInfo --> GetProjectDir["Extract project directory from apktoolYmlPath"]
    GetProjectDir --> ApplyPatches["Call apk-mitm.applyPatches(projectDir)"]
    ApplyPatches --> ObserveProgress["Monitor progress with observeListr"]
    ObserveProgress --> CheckResult{"Success?"}
    CheckResult -->|"Yes"| SuccessMsg["Show success message"]
    CheckResult -->|"No"| ErrorMsg["Show error message"]
    SuccessMsg --> End["End"]
    ErrorMsg --> End
```

Sources: [src/tools/apk-mitm.ts:14-48]()

## What The Patches Do

The `apk-mitm` library makes several modifications to the decoded APK project:

1. Modifies the Network Security Configuration to trust user certificates
2. Creates a `network_security_config.xml` file if it doesn't exist
3. Updates the `AndroidManifest.xml` to reference the security configuration
4. Alters Java/Kotlin code to bypass certificate pinning mechanisms

These modifications allow HTTPS traffic from the application to be intercepted by proxy tools such as Charles Proxy or Fiddler when the appropriate user CA certificate is installed on the device.

## Implementation Notes

APKLab includes a special fix for webpack integration of the `apk-mitm` library. The file `any-observable-fix.ts` is a workaround that replaces the `any-observable` module (a transitive dependency of `apk-mitm`) with a hard-coded implementation using `rxjs`.

Sources: [src/any-observable-fix.ts:1-7]()

## Usage Instructions

To use the HTTPS inspection feature:

1. Decode an APK file using APKLab's "Open APK file" command
2. In VS Code's Explorer view, right-click on the decoded project folder or use the command palette to run "Patch APK for HTTPS inspection"
3. Wait for the patching process to complete (progress is shown in the output channel)
4. Rebuild the patched APK using the "Rebuild APK" command
5. Install the rebuilt APK on a device
6. Configure a proxy tool (like Charles or Fiddler) and install its CA certificate on the device
7. Intercept and analyze the application's HTTPS traffic

### Output Example

When running the HTTPS inspection command, you'll see output similar to this in the VS Code output channel:

```
----------------------------------------
Applying patches for HTTPS inspection (MITM)
----------------------------------------
Using apk-mitm v0.7.0 (https://github.com/shroudedcode/apk-mitm)

[Progress information from apk-mitm]

Successfully applied MITM patches!
```

## Limitations and Considerations

- The patching may not work for all applications, especially those with advanced certificate pinning mechanisms
- Some applications perform integrity checks that may detect the modifications
- The patched APK must be rebuilt and signed before installation
- The device must have the proxy's CA certificate installed in the user certificate store
- This technique should only be used for legitimate security research and debugging purposes

## Full HTTPS Inspection Workflow

```mermaid
flowchart TD
    Start["Original APK"] -->|"APKLab: Open APK file"| DecodeAPK["Decoded APK Project"]
    DecodeAPK -->|"apklab.patchApkForHttps"| PatchedAPK["Patched APK Project"]
    PatchedAPK -->|"apklab.rebuildApkFile"| RebuiltAPK["Rebuilt APK"]
    RebuiltAPK -->|"Sign with uber-apk-signer"| SignedAPK["Signed APK"]
    SignedAPK -->|"apklab.installApkFile"| Device["Android Device"]
    Device -->|"Configure proxy"| Proxy["Proxy Tool (Charles/Fiddler)"]
    Proxy -->|"Intercept HTTPS traffic"| Analysis["Traffic Analysis"]
```

Sources: [src/tools/apk-mitm.ts:14-48]()

## Related Components

The HTTPS inspection feature interacts with several other APKLab components:

- [Apktool Integration](#4.1) for decoding and rebuilding the APK
- [APK Signing](#4.3) for signing the rebuilt APK
- [Rebuilding and Installing APKs](#5.2) for the overall workflow

---

# Page: Quark Engine Integration

# Quark Engine Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/test/suite/extension.test.ts](src/test/suite/extension.test.ts)
- [src/tools/quark-engine.ts](src/tools/quark-engine.ts)
- [src/utils/executor.ts](src/utils/executor.ts)

</details>



## Overview

This document describes how APKLab integrates with Quark Engine, an open-source Android malware detection tool. Quark Engine performs static analysis of APK files to identify potentially malicious behaviors and security vulnerabilities. APKLab incorporates this functionality to provide users with security assessment capabilities directly within the VS Code environment.

Sources: [src/tools/quark-engine.ts:258-337]()

## Integration Architecture

Quark Engine is integrated as one of the external tools in APKLab's tool integration layer. The integration consists of several components that handle installation verification, APK analysis, report parsing, and result visualization.

```mermaid
flowchart TD
    subgraph "APKLab Extension"
        UI["User Interface"]
        Commands["Command System"]
    end
    
    subgraph "Quark Engine Integration"
        QuarkNS["Quark Namespace"]
        QuarkCheck["checkQuarkInstalled()"]
        QuarkAnalyze["analyzeAPK()"]
        QuarkReport["showSummaryReport()"]
        ReportParser["parseReport()"]
        CodeNav["navigateSourceCode()"]
    end
    
    subgraph "External Tool"
        QuarkCmd["quark CLI"]
    end
    
    subgraph "Output"
        JSONReport["quarkReport.json"]
        WebView["Report WebView"]
        HighlightedCode["Highlighted Source Code"]
    end

    UI --> Commands
    Commands --> QuarkNS
    
    QuarkNS --> QuarkCheck
    QuarkNS --> QuarkAnalyze
    QuarkNS --> QuarkReport
    
    QuarkCheck --> QuarkCmd
    QuarkAnalyze --> QuarkCmd
    QuarkCmd --> JSONReport
    
    JSONReport --> ReportParser
    ReportParser --> QuarkReport
    QuarkReport --> WebView
    
    WebView --> CodeNav
    CodeNav --> HighlightedCode
```

Sources: [src/tools/quark-engine.ts:258-337](), [src/utils/executor.ts:44-122]()

## Installation Verification

Before performing any analysis, APKLab verifies that Quark Engine is installed on the user's system. The `checkQuarkInstalled()` function runs a simple command check to ensure the Quark CLI is available.

```mermaid
flowchart LR
    Start["Check Installation"] --> RunCommand["Execute 'quark' command"]
    RunCommand --> CheckResult{"Command successful?"}
    CheckResult -->|Yes| Success["Return true"]
    CheckResult -->|No| Failed["Return false"]
```

Sources: [src/tools/quark-engine.ts:263-276]()

## Analysis Process

The analysis process is initiated through the `analyzeAPK()` function, which executes the Quark Engine CLI with appropriate parameters and directs the output to a JSON report file.

```mermaid
flowchart TD
    Start["analyzeAPK(apkFilePath, projectDir)"] --> SetupPaths["Define JSON report path"]
    SetupPaths --> ExecuteProcess["executeProcess()"]
    ExecuteProcess --> RunQuark["Run 'quark -a {apkPath} -o {jsonPath}'"]
    RunQuark --> CheckOutput{"JSON file created?"}
    CheckOutput -->|Yes| Success["Analysis complete"]
    CheckOutput -->|No| Error["Show error message"]
```

The `executeProcess()` utility provides a consistent way to execute external commands with progress indicators and error handling.

Sources: [src/tools/quark-engine.ts:283-296](), [src/utils/executor.ts:44-122]()

## Report Structure and Parsing

The Quark Engine produces a detailed JSON report containing information about potential security issues, called "crimes" in Quark terminology. The report includes:

- APK metadata (MD5 hash, filename, size)
- Overall threat level and score
- Detailed list of identified security issues
- API calls that indicate suspicious behavior

APKLab parses this report using the `parseReport()` function, which extracts and structures the relevant information for display.

```mermaid
flowchart TD
    JSONReport["quarkReport.json"] --> ParseReport["parseReport()"]
    ParseReport --> ExtractCrimes["Extract crimes array"]
    ExtractCrimes --> FilterConfidence["Filter by confidence"]
    FilterConfidence --> ProcessFunctions["Process function calls"]
    ProcessFunctions --> StructuredReport["Structured report data"]
```

Sources: [src/tools/quark-engine.ts:15-64](), [src/test/suite/extension.test.ts:100-112]()

## Report Visualization

APKLab displays the analysis results in a dedicated WebView panel using the `showSummaryReport()` function. The panel presents a user-friendly interface that categorizes the findings by security issue type and severity.

| Component | Purpose |
|-----------|---------|
| WebView Panel | Displays the formatted report in VS Code's second column |
| HTML Template | Transforms the JSON data into a readable format |
| Interactive Elements | Allow navigation to source code locations |

```mermaid
flowchart TD
    Report["quarkReport.json"] --> ParseReport["parseReport()"]
    ParseReport --> FormattedData["Structured report data"]
    FormattedData --> CreateWebView["Create WebView panel"]
    CreateWebView --> RenderHTML["Render report HTML"]
    RenderHTML --> SetupListeners["Setup message listeners"]
    SetupListeners --> InteractiveReport["Interactive report view"]
```

The report visualization includes:
- Summary of findings
- Threat level assessment
- Detailed list of suspicious API calls
- Links to navigate to relevant source code

Sources: [src/tools/quark-engine.ts:302-336]()

## Source Code Navigation

A key feature of the Quark integration is the ability to navigate directly to suspicious code sections from the report. When a user clicks on a finding in the report, APKLab:

1. Locates the relevant source file
2. Opens it in the editor
3. Highlights the suspicious method
4. Highlights the specific API calls
5. Positions the editor view at the start of the method

```mermaid
flowchart TD
    UserClick["User clicks on finding"] --> NavigateSource["navigateSourceCode()"]
    NavigateSource --> FindSmaliFile["functionToPath()"]
    FindSmaliFile --> OpenDocument["Open text document"]
    OpenDocument --> SearchFunction["searchFunctionSegment()"]
    SearchFunction --> FindAPICalls["getApiCallPosition()"]
    FindAPICalls --> CreateDecorations["Create text decorations"]
    CreateDecorations --> HighlightMethod["Highlight method segment"]
    HighlightMethod --> HighlightAPIs["Highlight API calls"]
    HighlightAPIs --> ScrollToMethod["Scroll to method location"]
```

Sources: [src/tools/quark-engine.ts:162-256]()

## Implementation Details

The Quark Engine integration is primarily implemented in the `Quark` namespace within the `src/tools/quark-engine.ts` file. This namespace exports three main functions:

| Function | Purpose |
|----------|---------|
| `checkQuarkInstalled()` | Verifies if Quark Engine is installed |
| `analyzeAPK()` | Performs security analysis on an APK file |
| `showSummaryReport()` | Displays the analysis results |

Several helper functions support these main functions:

| Helper Function | Purpose |
|-----------------|---------|
| `parseReport()` | Parses the JSON report into a structured format |
| `functionToPath()` | Converts function names to source file paths |
| `searchFunctionSegment()` | Finds a specific function in source code |
| `getApiCallPosition()` | Locates API call positions in source code |
| `navigateSourceCode()` | Navigates to and highlights source code |

Sources: [src/tools/quark-engine.ts:1-337]()

## Testing

APKLab includes tests for the Quark Engine integration that verify:
1. The ability to analyze an APK file
2. The generation of a valid JSON report
3. The correct structure of the report data
4. The display of the summary report

The test validates that the report contains essential elements like MD5 hash, filename, size, threat level, score, and crime details.

Sources: [src/test/suite/extension.test.ts:87-118]()

## Usage in APKLab Workflow

The Quark Engine analysis typically fits into the overall APKLab workflow as follows:

1. User opens an APK using APKLab
2. User selects the "Analyze with Quark Engine" option
3. APKLab performs the security analysis
4. Results are displayed in a summary report
5. User can explore findings and navigate to suspicious code

This integration allows developers and security researchers to identify potential security issues early in the analysis process.

Sources: [src/test/suite/extension.test.ts:87-118]()

---

# Page: Git Integration

# Git Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/test/suite/extension.test.ts](src/test/suite/extension.test.ts)
- [src/tools/git.ts](src/tools/git.ts)

</details>



This document describes how APKLab integrates with Git for version control of decompiled and decoded APK project directories. The Git integration enables automatic repository initialization for tracking changes made to APK files during the reverse engineering process. For information about the overall APK analysis workflow, see [APK Analysis Workflow](#5).

## 1. Overview

APKLab provides automatic Git integration to help track changes made to APK files during the reverse engineering process. When an APK is decoded or decompiled, APKLab can automatically initialize a Git repository in the project directory and create an initial commit with all extracted files.

```mermaid
flowchart TD
    A["APK Decoding/Decompiling"] --> B["Project Directory Creation"]
    B --> C["Git Repository Initialization"]
    C --> D[".gitignore Generation"]
    C --> E["Initial Commit Creation"]
    C --> F["Git Configuration"]
```

Sources: [src/tools/git.ts:1-40]()

## 2. Git Integration Implementation

The Git integration is implemented in the `git` namespace within the `git.ts` file. The namespace provides a function to initialize a Git repository in a project directory.

```mermaid
classDiagram
    class git {
        <<namespace>>
        +initGitDir(projectDir: string, commitMsg: string): Promise~void~
    }
```

Sources: [src/tools/git.ts:6-40]()

### 2.1. Repository Initialization Process

The `initGitDir` function performs the following steps:

1. Creates a `.gitignore` file to exclude build and distribution directories
2. Initializes a Git repository in the project directory
3. Configures Git to disable safe CRLF checking
4. Adds all files to the repository
5. Creates an initial commit with the provided message

```mermaid
sequenceDiagram
    participant C as "Calling Code"
    participant G as "git.initGitDir()"
    participant FS as "File System"
    participant Git as "Git Command"
    
    C->>G: Call with projectDir and commitMsg
    G->>FS: Write .gitignore file
    G->>Git: Execute "git init"
    G->>Git: Configure "core.safecrlf false"
    G->>Git: Add all files
    G->>Git: Commit with message
    G-->>C: Return Promise<void>
```

Sources: [src/tools/git.ts:12-39]()

## 3. Key Features

### 3.1. Default .gitignore Configuration

APKLab automatically creates a `.gitignore` file with the following content:

```
/build
/dist
```

This configuration excludes the following directories from version control:
- `/build`: Contains build artifacts and temporary files
- `/dist`: Contains the rebuilt APK files

Sources: [src/tools/git.ts:17-22]()

### 3.2. Git Configuration

APKLab configures Git with the following settings:

| Setting | Value | Purpose |
|---------|-------|---------|
| core.safecrlf | false | Prevents line-ending conversion warnings in mixed-encoding files commonly found in decompiled APKs |

Sources: [src/tools/git.ts:24-25]()

## 4. Integration with APKLab Workflow

Git initialization is typically performed after successfully decoding or decompiling an APK file. The repository initialization helps users track changes made to the decompiled code or resources during the reverse engineering process.

```mermaid
flowchart LR
    A["APK File"] --> B["APKLab Processing"]
    B --> C1["Decode (apktool)"]
    B --> C2["Decompile (jadx)"]
    C1 --> D["Project Directory"]
    C2 --> D
    D --> E["Git Initialization"]
    E --> F["Tracking Changes"]
    F --> G["Rebuild Modified APK"]
```

Sources: [src/test/suite/extension.test.ts:196-231]()

## 5. Technical Details

### 5.1. Implementation Architecture

The Git integration is executed through the shell using the `executeProcess` utility function in APKLab.

```mermaid
flowchart TD
    A["git.initGitDir()"] --> B["writeFile(.gitignore)"]
    A --> C["chdir(projectDir)"]
    A --> D["executeProcess()"]
    D --> E["git init"]
    D --> F["git config core.safecrlf false"]
    D --> G["git add -A"]
    D --> H["git commit -m message"]
```

Sources: [src/tools/git.ts:16-33]()

### 5.2. Error Handling

The Git initialization process includes error handling to catch and report any issues that occur during the Git repository setup:

1. If an error occurs, it's caught in a try/catch block
2. The error message is appended to the APKLab output channel
3. Operation continues despite Git initialization failures

Sources: [src/tools/git.ts:34-38]()

## 6. Testing

APKLab includes automated tests for the Git integration to ensure it functions correctly across platforms:

1. The test decodes a sample APK
2. Initializes a Git repository in the project directory
3. Validates the creation of the `.gitignore` file with correct content
4. Validates the existence of the `.git` directory with necessary files
5. Validates the Git configuration settings

The test validates that the Git integration works as expected and correctly sets up version control for the project directory.

Sources: [src/test/suite/extension.test.ts:196-231]()

---

# Page: APK Analysis Workflow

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

# Page: Opening and Analyzing APKs

# Opening and Analyzing APKs

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/interface.ts](src/interface.ts)
- [src/tools/jadx.ts](src/tools/jadx.ts)
- [src/tools/quark-engine.ts](src/tools/quark-engine.ts)
- [src/utils/executor.ts](src/utils/executor.ts)

</details>



This document explains the process of opening Android APK files in APKLab and analyzing their contents. This represents the initial phase of the APK reverse engineering workflow. For information about rebuilding and installing modified APKs, refer to [Rebuilding and Installing APKs](#5.2).

## APK Analysis Workflow

The following diagram illustrates the overall workflow for opening and analyzing APKs in APKLab:

```mermaid
flowchart TD
    APKFile["APK File"] --> UI_openApkFile["UI.openApkFile()"]
    UI_openApkFile --> FileDialog["File Selection Dialog"]
    FileDialog --> OptionsQuickPick["Processing Options"]
    
    OptionsQuickPick --> ProjectDir["Project Directory Creation"]
    
    ProjectDir --> Decode["apktool.decodeAPK()"]
    OptionsQuickPick --> |"If selected"| Decompile["jadx.decompileAPK()"]
    OptionsQuickPick --> |"If selected"| Analyze["Quark.analyzeAPK()"]
    
    Decode --> ProjectFiles["Project Files"]
    Decompile --> ProjectFiles
    Analyze --> ProjectFiles
    
    ProjectFiles --> OpenVSCode["Open in VS Code"]
```

Sources: [src/interface.ts:34-129]()

## File Selection

APKLab provides a file selection dialog specifically filtered for APK files. This dialog is triggered by the `apklab.openApkFile` command and is implemented in the `UI.openApkFile()` function.

```mermaid
flowchart LR
    Command["apklab.openApkFile"] --> UI_openApkFile["UI.openApkFile()"]
    UI_openApkFile --> FileDialog["VS Code File Dialog"]
    FileDialog --> |"Filters: .apk"| APKSelection["Selected APK File"]
```

The dialog allows users to browse their file system and select a single APK file for analysis.

Sources: [src/interface.ts:34-43]()

## Processing Options

After selecting an APK file, APKLab presents a QuickPick menu with additional features and tool-specific arguments for processing the APK.

```mermaid
flowchart TD
    APKSelection["Selected APK File"] --> QuickPick["showArgsQuickPick()"]
    QuickPick --> Options["Processing Options"]
    Options --> ApktoolArgs["Apktool Arguments"]
    Options --> DecompileJava["Decompile to Java [Use Jadx]"]
    Options --> QuarkAnalysis["Security Analysis [Use Quark-Engine]"]
    Options --> JadxArgs["Jadx Arguments"]
```

The processing options are managed by extracting selected options and preparing appropriate arguments for each tool.

| Option | Description | Tool | Result |
|--------|-------------|------|--------|
| Default (no options) | Basic APK decoding | Apktool | Decoded resources, manifest, and smali code |
| Decompile to Java | Decompile DEX to Java | Jadx | Java source code in `java_src` directory |
| Security analysis | Analyze for security vulnerabilities | Quark Engine | Security report in `quarkReport.json` |
| Apktool arguments | Additional arguments for Apktool | Apktool | Modified decoding behavior |
| Jadx arguments | Additional arguments for Jadx | Jadx | Modified decompilation behavior |

Sources: [src/interface.ts:44-85]()

## Project Directory Structure

APKLab creates a project directory for the decoded/decompiled APK contents. The directory is named after the APK filename and created in the same location as the APK file. If a directory with the same name already exists, a numeric suffix is appended to ensure uniqueness.

```mermaid
flowchart LR
    APKFilePath["APK File Path"] --> ProjectDir["Project Directory Creation"]
    ProjectDir --> |"Name collision check"| ProjectDirFinal["Final Project Directory Path"]
    ProjectDirFinal --> DecodeProcess["Decoding Process"]
```

Sources: [src/interface.ts:88-96]()

## APK Decoding Process

### Basic APK Decoding with Apktool

APKLab uses Apktool to decode the APK file. This mandatory step extracts the APK contents, including resources, manifest, and smali code (decompiled DEX).

```mermaid
flowchart TD
    APKFile["APK File"] --> ApktoolDecodeAPK["apktool.decodeAPK()"]
    ApktoolDecodeAPK --> ExecuteProcess["executeProcess()"]
    ExecuteProcess --> ProjectDir["Project Directory"]
    ProjectDir --> Resources["resources/"]
    ProjectDir --> Manifest["AndroidManifest.xml"]
    ProjectDir --> SmaliCode["smali/"]
    ProjectDir --> ApktoolYml["apktool.yml"]
```

Sources: [src/interface.ts:98-99]()

### Java Decompilation with Jadx (Optional)

If the "Decompile to Java" option is selected, APKLab uses Jadx to decompile the APK to Java source code. The decompiled code is placed in a `java_src` directory within the project directory.

```mermaid
flowchart TD
    APKFile["APK File"] --> JadxDecompileAPK["jadx.decompileAPK()"]
    JadxDecompileAPK --> ExecuteProcess["executeProcess()"]
    ExecuteProcess --> JavaSrcDir["java_src Directory"]
    JavaSrcDir --> JavaSourceCode["Java Source Files"]
    JavaSrcDir --> Resources["Resources"]
```

The decompilation process uses the following parameters:
- `-r`: Decompile resources
- `-q`: Quiet mode
- `-ds`: Specify output directory for sources

Additional Jadx arguments can be applied if selected in the processing options.

Sources: [src/tools/jadx.ts:13-39](), [src/interface.ts:101-104]()

### Security Analysis with Quark Engine (Optional)

If the "Security analysis" option is selected, APKLab uses Quark Engine to analyze the APK for potential security vulnerabilities. Quark Engine is a static analysis tool that detects suspicious API call patterns that might indicate malicious behavior.

```mermaid
flowchart TD
    APKFile["APK File"] --> QuarkCheck["Quark.checkQuarkInstalled()"]
    QuarkCheck --> |"If installed"| QuarkAnalyzeAPK["Quark.analyzeAPK()"]
    QuarkAnalyzeAPK --> ExecuteProcess["executeProcess()"]
    ExecuteProcess --> QuarkReport["quarkReport.json"]
```

Sources: [src/tools/quark-engine.ts:263-296](), [src/interface.ts:105-108]()

### Git Repository Initialization (Optional)

If configured in the extension settings, APKLab can initialize the project directory as a Git repository. This allows tracking changes made to the decompiled code during analysis.

```mermaid
flowchart LR
    ProjectDir["Project Directory"] --> ConfigCheck["Check initProjectDirAsGit setting"]
    ConfigCheck --> |"If enabled"| GitInit["git.initGitDir()"]
    GitInit --> GitRepo["Git Repository with Initial Commit"]
```

Sources: [src/interface.ts:110-115]()

## Project Opening

After processing the APK, APKLab opens the project directory in a new VS Code window, allowing you to browse and analyze the decoded/decompiled APK contents.

```mermaid
flowchart LR
    ProjectDir["Project Directory"] --> NotTestEnv["Not in Test Environment?"]
    NotTestEnv --> |"Yes"| OpenCommand["vscode.openFolder command"]
    OpenCommand --> NewWindow["New VS Code Window"]
```

Sources: [src/interface.ts:117-124]()

## Process Execution System

All external tool operations in APKLab (Apktool, Jadx, Quark) use a common execution mechanism implemented in the `executeProcess` function. This provides consistent progress reporting and output capturing.

```mermaid
flowchart TD
    ExecuteProcess["executeProcess()"] --> ShowOutput["Show Output Channel"]
    ExecuteProcess --> ShowProgress["Show Progress Notification"]
    ExecuteProcess --> SpawnProcess["Spawn Child Process"]
    SpawnProcess --> CaptureOutput["Capture stdout/stderr"]
    SpawnProcess --> MonitorExit["Monitor Process Exit"]
    MonitorExit --> |"Success"| SuccessMessage["Show Success Message"]
    MonitorExit --> |"Error"| ErrorMessage["Show Error Message"]
```

This system handles:
1. Displaying progress notifications
2. Capturing and displaying tool output in the APKLab output channel
3. Reporting success or failure based on exit codes and output validation
4. Supporting user cancellation of long-running processes

Sources: [src/utils/executor.ts:44-122]()

## Security Analysis Report Navigation

After performing Quark Engine security analysis, users can view the report using the `apklab.quarkReport` command, which displays a summary of potential security issues in a WebView panel.

```mermaid
flowchart TD
    QuarkReport["quarkReport.json"] --> ParseReport["parseReport()"]
    ParseReport --> ShowSummaryReport["Quark.showSummaryReport()"]
    ShowSummaryReport --> WebviewLayout["Set Editor Layout to Two Columns"]
    WebviewLayout --> WebviewPanel["Create WebView Panel"]
    WebviewPanel --> HTMLRender["Render quarkSummaryReportHTML()"]
    WebviewPanel --> MessageHandler["Handle Navigate Messages"]
    MessageHandler --> NavigateSourceCode["navigateSourceCode()"]
    NavigateSourceCode --> OpenDocument["Open Smali File"]
    OpenDocument --> HighlightCode["Highlight Relevant Code"]
```

The report provides:
1. A list of potential security concerns with confidence scores
2. Details about suspicious function calls and APIs
3. Interactive navigation to view the suspicious code in context with highlighting

The navigation system:
1. Locates the relevant smali file
2. Opens it in the editor
3. Finds the specific function containing the suspicious API calls
4. Highlights both the function and the API calls
5. Scrolls to position the highlighted code in view

Sources: [src/tools/quark-engine.ts:162-336]()

## Complete Analysis Workflow

The complete workflow for opening and analyzing an APK in APKLab involves the following sequence of operations:

```mermaid
flowchart TD
    Command["apklab.openApkFile Command"] --> UI_openApkFile["UI.openApkFile()"]
    UI_openApkFile --> FileDialog["File Selection Dialog"]
    FileDialog --> |"APK Selected"| QuickPick["Processing Options QuickPick"]
    
    QuickPick --> |"Process options"| PrepareArgs["Parse Options & Prepare Arguments"]
    PrepareArgs --> CreateProjectDir["Create Project Directory"]
    
    CreateProjectDir --> DecodeAPK["apktool.decodeAPK()"]
    
    DecodeAPK --> |"If selected"| DecompileJava["jadx.decompileAPK()"]
    DecompileJava --> |"If selected"| QuarkAnalysis["Quark.analyzeAPK()"]
    
    QuarkAnalysis --> |"If enabled"| GitInit["git.initGitDir()"]
    GitInit --> OpenInVSCode["Open in VS Code"]
    
    OpenInVSCode --> ManualSteps["User Analysis Steps"]
    ManualSteps --> BrowseCode["Browse Decoded/Decompiled Code"]
    ManualSteps --> RunQuarkReport["Run apklab.quarkReport"]
    RunQuarkReport --> ViewSecurityIssues["View Security Issues"]
    ViewSecurityIssues --> NavigateToCode["Navigate to Suspicious Code"]
```

This workflow provides a comprehensive environment for analyzing Android APKs, from basic resource extraction to sophisticated security vulnerability detection.

Sources: [src/interface.ts:34-129](), [src/tools/jadx.ts:13-39](), [src/tools/quark-engine.ts:283-336]()

---

# Page: Rebuilding and Installing APKs

# Rebuilding and Installing APKs

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/interface.ts](src/interface.ts)
- [src/tools/apktool.ts](src/tools/apktool.ts)
- [src/tools/uber-apk-signer.ts](src/tools/uber-apk-signer.ts)

</details>



This page documents the process of rebuilding modified APKs and installing them on Android devices within the APKLab extension. For information about opening and analyzing APKs, see [Opening and Analyzing APKs](#5.1).

## Overview

After modifying an APK's decompiled resources, smali code, or manifest, you'll need to rebuild and potentially install the modified APK for testing. APKLab integrates three key tools to provide a seamless rebuild and install workflow:

1. **Apktool** - Rebuilds the modified resources and code into a new APK
2. **uber-apk-signer** - Signs the rebuilt APK with a debug or custom keystore
3. **ADB** - Installs the signed APK to a connected Android device

## Rebuild Process

The rebuild process is triggered via the command palette or by right-clicking on the `apktool.yml` file in the explorer.

```mermaid
flowchart TB
    subgraph "APKLab UI Layer"
        command["Command apklab.rebuildApkFile"]
        quickPick["UI.rebuildAPK - Show Arguments QuickPick"]
    end

    subgraph "Tool Integration Layer"
        apktool["apktool.rebuildAPK()"]
        apkSigner["apkSigner.signAPK()"]
    end

    subgraph "File System"
        projectDir["Project Directory"]
        apktoolYml["apktool.yml"]
        outputApk["dist/{apkFileName}"]
        signedApk["Signed APK"]
    end

    command --> apktoolYml
    apktoolYml --> quickPick
    quickPick --> |"Additional Args"| apktool
    projectDir --> apktool
    apktool --> outputApk
    outputApk --> apkSigner
    apkSigner --> signedApk
```

Sources: [src/interface.ts:131-146](), [src/tools/apktool.ts:70-102](), [src/tools/uber-apk-signer.ts:7-53]()

### UI Workflow

When rebuilding an APK, the extension presents a Quick Pick menu with optional arguments for the Apktool rebuild process.

1. The rebuild process starts when the user executes the `apklab.rebuildApkFile` command, typically by right-clicking on the `apktool.yml` file
2. The `UI.rebuildAPK()` function shows a QuickPick menu with additional Apktool arguments
3. Selected arguments are passed to the `apktool.rebuildAPK()` function

Sources: [src/interface.ts:131-146]()

### Apktool Rebuild Process

The rebuild operation uses Apktool to repackage the modified files into a new APK:

1. Extract the original APK file name from `apktool.yml`
2. Prepare Apktool arguments based on user selections
3. Execute Apktool with the build (`b`) command
4. Output the rebuilt APK to the `dist` directory within the project
5. If successful, proceed to signing

```mermaid
sequenceDiagram
    participant UI as "UI.rebuildAPK()"
    participant Apktool as "apktool.rebuildAPK()"
    participant YAML as "getApkNameFromApkToolYaml()"
    participant Executor as "executeProcess()"
    participant Signer as "apkSigner.signAPK()"

    UI->>Apktool: rebuildAPK(apktoolYmlPath, args)
    Apktool->>YAML: getApkNameFromApkToolYaml(apktoolYmlPath)
    YAML-->>Apktool: apkFileName
    Apktool->>Executor: executeProcess("java", args)
    Note over Executor: Executes Apktool with args
    Executor-->>Apktool: success
    Apktool->>Signer: signAPK(outputApkFilePath)
```

Sources: [src/tools/apktool.ts:70-102](), [src/tools/apktool.ts:14-25]()

### APK Signing Process

After rebuilding, the APK must be signed before it can be installed on a device:

1. The `apkSigner.signAPK()` function is called with the path to the rebuilt APK
2. uber-apk-signer is executed with the appropriate arguments
3. By default, APKLab uses a debug keystore for signing
4. Custom keystore can be configured in extension settings:
   - `apklab.keystorePath`
   - `apklab.keystorePassword`
   - `apklab.keyAlias`
   - `apklab.keyPassword`

Sources: [src/tools/uber-apk-signer.ts:7-53]()

## Installing APKs

After rebuilding and signing an APK, you can install it on a connected Android device using APKLab's ADB integration.

```mermaid
flowchart TB
    subgraph "APKLab Commands"
        installCmd["apklab.installApkFile"]
        rebuildInstallCmd["apklab.rebuildAndInstallApkFile"]
    end

    subgraph "APK Processing"
        signedApk["Signed APK"]
        adbInstall["ADB Install Process"]
        device["Android Device"]
    end

    installCmd --> signedApk
    rebuildInstallCmd --> |"First rebuild"| signedApk
    signedApk --> adbInstall
    adbInstall --> device
```

Sources: Based on system architecture diagrams

### Installation Workflow

The installation process can be initiated in two ways:

1. **Standalone Installation**: Use the `apklab.installApkFile` command to install an already built and signed APK
2. **Rebuild and Install**: Use the `apklab.rebuildAndInstallApkFile` command to perform both operations in sequence

When installing, APKLab:
1. Checks for connected Android devices
2. Uses ADB to install the signed APK
3. Reports success or failure in the output channel

## Configuration Options

APKLab provides several configuration options that affect the rebuild and install process:

| Setting | Description | Default |
|---------|-------------|---------|
| `apklab.apktoolPath` | Path to the Apktool JAR file | Auto-downloaded |
| `apklab.apkSignerPath` | Path to the uber-apk-signer JAR file | Auto-downloaded |
| `apklab.keystorePath` | Path to custom keystore (optional) | Debug keystore |
| `apklab.keystorePassword` | Password for custom keystore | - |
| `apklab.keyAlias` | Key alias for signing | - |
| `apklab.keyPassword` | Key password for signing | - |

## Common Rebuild Arguments

The QuickPick menu offers several common arguments for Apktool rebuilding:

| Argument | Purpose |
|----------|---------|
| `-f, --force-all` | Force rebuild all resources |
| `-d, --debug` | Build in debug mode |
| `--use-aapt2` | Use aapt2 instead of aapt |
| `-c, --copy-original` | Copy original resources (prevents compression) |

## Troubleshooting

Common issues when rebuilding and installing APKs:

1. **Rebuild Failures**
   - Check for errors in the output panel
   - Verify that you haven't made invalid modifications to smali code or resources
   - Try rebuilding with the `-f, --force-all` flag

2. **Signing Failures**
   - If using a custom keystore, verify all keystore settings
   - Ensure the keystore file exists at the specified path

3. **Installation Failures**
   - Verify that ADB can detect your device (`adb devices`)
   - Check if an app with the same package name is already installed
   - Consider using `-r` or `--reinstall` flag if available

## Example Workflow

A typical workflow for modifying and testing an APK:

1. Open and decode the APK using APKLab
2. Make modifications to the smali code, resources, or manifest
3. Right-click on `apktool.yml` and select "Rebuild APK"
4. Select any additional arguments needed for rebuilding
5. After successful rebuild and signing, use "Install APK" command
6. Test the modified app on the device

Sources: Based on system architecture diagrams and code analysis

---

# Page: Development Guide

# Development Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.eslintrc.json](.eslintrc.json)
- [.vscode/extensions.json](.vscode/extensions.json)
- [.vscode/settings.json](.vscode/settings.json)
- [README.md](README.md)
- [tsconfig.json](tsconfig.json)

</details>



This guide provides comprehensive instructions for developers who want to contribute to the APKLab extension for VS Code. It covers setting up your development environment, understanding the build system, working with the testing framework, and navigating the CI/CD pipeline.

## Setting Up Development Environment

To get started with APKLab development, you'll need to set up your local environment properly.

### Prerequisites

- Node.js (LTS version recommended)
- Git
- VS Code
- JDK 8+ (for testing APK operations)

### Recommended VS Code Extensions

APKLab development benefits from several VS Code extensions:

```mermaid
flowchart TD
    Dev["Developer Environment"]
    Dev --> Extensions["VS Code Extensions"]
    Extensions --> ESLint["dbaeumer.vscode-eslint"]
    Extensions --> Prettier["esbenp.prettier-vscode"]
    Extensions --> EditorConfig["EditorConfig.EditorConfig"]
    Extensions --> TSL["amodio.tsl-problem-matcher\n(Required for watch task)"]
```

Sources: [.vscode/extensions.json:1-9]()

### Getting Started

1. Clone the repository:
   ```bash
   git clone https://github.com/APKLab/APKLab.git
   cd APKLab
   ```

2. Install dependencies:
   ```bash
   npm install
   ```

3. Open the project in VS Code:
   ```bash
   code .
   ```

## Project Structure

The APKLab extension follows a standard VS Code extension structure with TypeScript as the primary language.

```mermaid
flowchart TD
    Root["APKLab Repository"]
    Root --> Src["src/ (TypeScript source files)"]
    Root --> Out["out/ (Compiled JS output)"]
    Root --> Tests["test/ (Test files)"]
    Root --> VSCode[".vscode/ (VS Code settings)"]
    Root --> Assets["assets/ (Images and resources)"]
    Root --> BuildConfig["webpack.config.js, tsconfig.json\n(Build configuration)"]
    Root --> ExtConfig["package.json\n(Extension metadata, dependencies,\ncommands, configurations)"]
```

Sources: [tsconfig.json:1-14]()

## Build System

APKLab uses TypeScript and is compiled to JavaScript. The build system is configured through `tsconfig.json` and `webpack.config.js`.

### TypeScript Configuration

The TypeScript compiler is configured with the following settings:

| Setting | Value | Purpose |
|---------|-------|---------|
| module | commonjs | Module system used |
| target | ES2020 | ECMAScript target version |
| sourceMap | true | Enables source maps for debugging |
| strict | true | Enables strict type checking |
| outDir | out | Output directory for compiled JS |
| rootDir | src | Source directory for TypeScript files |

Sources: [tsconfig.json:1-14]()

### Build Commands

The main build commands are defined in `package.json`:

- `npm run compile`: Compiles the TypeScript code
- `npm run watch`: Watches for code changes and recompiles automatically
- `npm run lint`: Runs ESLint to check code quality
- `npm run test`: Runs the test suite

## Coding Standards

APKLab follows strict coding standards to maintain code quality and consistency.

### ESLint Configuration

The project uses ESLint with TypeScript support to enforce coding standards:

```mermaid
flowchart LR
    ESLint["ESLint Configuration"]
    ESLint --> Parser["@typescript-eslint/parser"]
    ESLint --> Plugins["Plugins"]
    Plugins --> TSPlugin["@typescript-eslint"]
    Plugins --> ImportPlugin["import"]
    ESLint --> Rules["Rules"]
    Rules --> TSRules["TypeScript-specific rules"]
    Rules --> ImportRules["Import organization rules"]
    Rules --> CommonRules["Common coding standards"]
```

Sources: [.eslintrc.json:1-48]()

Key linting rules include:
- Proper import ordering and organization
- No default exports
- Explicit module boundary types
- No dynamic requires

### Code Formatting

The project uses Prettier for consistent code formatting. VS Code settings are configured to format code on save for various file types:

| File Type | Formatter |
|-----------|-----------|
| TypeScript | esbenp.prettier-vscode |
| JavaScript | esbenp.prettier-vscode |
| JSON | esbenp.prettier-vscode |
| YAML | esbenp.prettier-vscode |
| Markdown | esbenp.prettier-vscode |

Sources: [.vscode/settings.json:11-36]()

## Testing Framework

APKLab includes a comprehensive testing framework to ensure code quality and prevent regression bugs.

### Test Structure

```mermaid
flowchart TD
    Tests["Testing Framework"]
    Tests --> UnitTests["Unit Tests"]
    Tests --> IntegrationTests["Integration Tests"]
    IntegrationTests --> ToolTests["External Tool Integration Tests"]
    ToolTests --> ApktoolTest["Test APK Decoding"]
    ToolTests --> JadxTest["Test APK Decompiling"]
    ToolTests --> QuarkTest["Test Quark Analysis"]
    ToolTests --> RebuildTest["Test APK Rebuilding"]
    ToolTests --> PatchTest["Test MITM Patching"]
```

Sources: Based on the architecture diagrams provided

### Running Tests

To run the tests locally:

```bash
npm run test
```

## CI/CD Pipeline

APKLab uses GitHub Actions for continuous integration and deployment.

### CI Workflow

```mermaid
flowchart TD
    Push["Push or Pull Request"]
    Push --> BuildTest["Build and Test Job"]
    BuildTest --> Matrix["Matrix Strategy"]
    Matrix --> Lint["Run Linting"]
    Matrix --> LinuxBuild["Linux Build & Test"]
    Matrix --> MacBuild["macOS Build & Test"]
    Matrix --> WindowsBuild["Windows Build & Test"]
    
    Push --> TagCheck{"Is Tagged Release?"}
    TagCheck -->|"Yes"| Release["Release Job"]
    Release --> Package["Package Extension"]
    Package --> PublishVSX["Publish to Open VSX"]
    Package --> PublishMarketplace["Publish to VS Marketplace"]
    
    TagCheck -->|"No"| Skip["Skip Release Process"]
```

### Extension Publishing Process

The release process is automated through GitHub Actions when a new tag is pushed to the repository. The extension is packaged and published to both the VS Code Marketplace and the Open VSX Registry.

## Contributing to APKLab

### Contribution Workflow

```mermaid
flowchart LR
    Start["Start Contributing"]
    Start --> Issue["Create/Find Issue"]
    Issue --> Fork["Fork Repository"]
    Fork --> Branch["Create Feature Branch"]
    Branch --> Develop["Implement Changes"]
    Develop --> Test["Run Tests"]
    Test --> PR["Create Pull Request"]
    PR --> Review["Code Review"]
    Review --> Merge["Merge to Main Branch"]
```

### Pull Request Guidelines

1. Create an issue first to discuss the proposed changes
2. Fork the repository and create a feature branch
3. Make your changes following the coding standards
4. Write or update tests as necessary
5. Ensure all tests pass
6. Create a pull request with a clear description of the changes

Sources: [README.md:155-156]()

## Debugging the Extension

During development, you can launch a new VS Code instance with the extension loaded for debugging.

1. Press F5 in VS Code to start debugging
2. A new VS Code window will open with the extension loaded
3. You can set breakpoints in your code and debug as usual

## Updating External Tool Dependencies

When updating the integration with external tools like Apktool, Jadx, or uber-apk-signer, ensure that you update both the code that interfaces with these tools and the update configuration.

Sources: System Architecture diagrams provided

## Additional Resources

For more information about specific components of the extension, refer to the following wiki pages:

- Command System - See [Command System](#3.1)
- Tool Update and Management - See [Tool Update and Management](#3.2)
- User Interface - See [User Interface](#3.3)
- External Tool Integration - See [External Tool Integration](#4)

## Troubleshooting Development Issues

### Common Issues

1. **TypeScript Compilation Errors**: Ensure your Node.js version is compatible with the project requirements.

2. **Missing Dependencies**: If you encounter errors about missing dependencies, try deleting the `node_modules` directory and running `npm install` again.

3. **Test Failures**: Make sure you have the required external tools (JDK, etc.) installed for integration tests.

---

# Page: Setting Up Development Environment

# Setting Up Development Environment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.vscode/extensions.json](.vscode/extensions.json)
- [.vscode/launch.json](.vscode/launch.json)
- [.vscode/settings.json](.vscode/settings.json)
- [src/test/suite/index.ts](src/test/suite/index.ts)
- [yarn.lock](yarn.lock)

</details>



This guide outlines the process to set up a local development environment for contributing to the APKLab extension. It covers the necessary prerequisites, installation steps, and configuration settings to get you started with development. For information about the build system and testing framework, please refer to [Build System](#6.2) and [Testing Framework](#6.3) respectively.

## Prerequisites

Before you begin development on APKLab, ensure you have the following prerequisites installed on your system:

| Requirement | Minimum Version | Purpose |
|-------------|----------------|---------|
| Node.js | 16.x or later | JavaScript runtime environment |
| npm | 8.x or later | Node package manager |
| Git | Latest | Version control |
| Visual Studio Code | 1.75.0 or later | Development IDE |
| Java Development Kit (JDK) | 8 or later | Required for running APKTool and other Java-based dependencies |

Sources: `.vscode/extensions.json`, `yarn.lock`

## Setting Up the Development Environment

### 1. Clone the Repository

Clone the APKLab repository to your local machine:

```bash
git clone https://github.com/APKLab/APKLab.git
cd APKLab
```

### 2. Install Dependencies

APKLab uses Yarn as its package manager. Install all required dependencies by running:

```bash
yarn install
```

This will install all the dependencies listed in the `package.json` file, including development dependencies like TypeScript, ESLint, and testing frameworks.

Sources: `yarn.lock`

### 3. Install Recommended VS Code Extensions

APKLab's development experience is optimized with several VS Code extensions. You can install the recommended extensions by:

1. Opening the repository in VS Code
2. Going to the Extensions view (`Ctrl+Shift+X` or `Cmd+Shift+X` on macOS)
3. Typing `@recommended` in the search box to see all recommended extensions
4. Clicking "Install All" to install them

The recommended extensions include:

- ESLint (`dbaeumer.vscode-eslint`): For linting TypeScript/JavaScript code
- Prettier (`esbenp.prettier-vscode`): For code formatting
- EditorConfig (`EditorConfig.EditorConfig`): For consistent coding styles
- TSLint Problem Matcher (`amodio.tsl-problem-matcher`): Required for watch tasks

Sources: `.vscode/extensions.json`

## Project Structure

Understanding the project structure is essential for effective development.

```mermaid
graph TD
    A["APKLab Project Structure"]
    A --> B["src/"]
    A --> C["test/"]
    A --> D[".vscode/"]
    A --> E["resources/"]
    A --> F["node_modules/"]
    A --> G["package.json"]
    A --> H["tsconfig.json"]

    B --> B1["extension.ts<br>(Entry Point)"]
    B --> B2["commands/"]
    B --> B3["utils/"]
    B --> B4["toolManagers/"]
    B --> B5["ui/"]

    C --> C1["suite/"]
    C --> C2["runTest.ts"]
    
    C1 --> C11["index.ts"]
    C1 --> C12["*.test.ts"]

    D --> D1["launch.json"]
    D --> D2["tasks.json"]
    D --> D3["settings.json"]
    D --> D4["extensions.json"]
```

Sources: `.vscode/launch.json`, `.vscode/settings.json`, `.vscode/extensions.json`, `src/test/suite/index.ts`

## Development Workflow

The development workflow for APKLab follows a standard VS Code extension development pattern:

```mermaid
flowchart LR
    A["Write Code"] --> B["Build/Watch"]
    B --> C["Launch Extension Host"]
    C --> D["Test"]
    D --> E["Debug"]
    E --> A

    subgraph "Development Cycle"
        A
        B
        C
        D
        E
    end
```

Sources: `.vscode/launch.json`

## Building and Running

APKLab uses TypeScript and webpack for its build system. The build process compiles TypeScript into JavaScript and bundles it for VS Code consumption.

### Available Tasks

VS Code tasks are configured for building and testing the extension:

| Task | Description | Command |
|------|-------------|---------|
| Build | Compiles the extension | `npm run compile` or `F1 > Run Build Task` |
| Watch | Continuously watches and builds on changes | `npm run watch` |
| Lint | Runs ESLint | `npm run lint` |
| Test | Runs the test suite | `npm run test` |

### Running and Debugging

To run and debug the extension:

1. Press `F5` or select `Run > Start Debugging` to launch a new VS Code window with the extension loaded
2. Make changes to the code
3. Reload the extension development window to see changes (`Ctrl+R` or `Cmd+R` on macOS)

The launch configuration is defined in `.vscode/launch.json` and includes two configurations:

- `Run Extension`: Launches the extension in a new VS Code window
- `Extension Tests`: Runs the extension tests

Sources: `.vscode/launch.json`

## VS Code Extension Integration

The following diagram illustrates how APKLab integrates with VS Code's extension API:

```mermaid
graph TD
    A["VS Code API"] --> B["APKLab Extension"]
    B --> C["Extension Activation<br>(extension.ts)"]
    C --> D["Command Registration"]
    C --> E["Tool Integration"]
    
    D --> D1["apklab.openApkFile"]
    D --> D2["apklab.rebuildApkFile"]
    D --> D3["apklab.installApkFile"]
    D --> D4["Other Commands"]
    
    E --> E1["Apktool Manager"]
    E --> E2["Jadx Manager"]
    E --> E3["APK Signer Manager"]
    E --> E4["ADB Manager"]
    E --> E5["Quark Manager"]
    
    B --> F["VS Code Extension<br>Lifecycle Hooks"]
    F --> F1["activate()"]
    F --> F2["deactivate()"]
```

Sources: `.vscode/launch.json`

## Debugging Configuration

The launch configurations in `.vscode/launch.json` set up the debugging environment for the extension. There are two main configurations:

1. **Run Extension**: Launches a new VS Code window with the extension loaded
2. **Extension Tests**: Runs the extension tests in a new VS Code window

Here's a visual representation of the debug configuration:

```mermaid
graph TD
    A["Debug Configuration"] --> B["Run Extension"]
    A --> C["Extension Tests"]
    
    B --> B1["Launch New VS Code Window"]
    B --> B2["Load Extension from Workspace"]
    B --> B3["Watch for Code Changes"]
    
    C --> C1["Run Test Suite"]
    C --> C2["Load Test Environment"]
    C --> C3["Execute Test Cases"]
    
    B1 --> D["Extension Host Process"]
    C1 --> E["Test Runner Process"]
    
    D --> F["Extension Activation"]
    E --> G["Test Execution<br>(Using Mocha)"]
```

Sources: `.vscode/launch.json`, `src/test/suite/index.ts`

## Testing the Extension

APKLab uses Mocha as its testing framework. The test suite is located in the `src/test` directory.

### Running Tests

You can run tests in several ways:

1. Using the command palette: `F1 > Extension Tests: Run`
2. Using the Debug view: Select `Extension Tests` and click the play button
3. Using the terminal: `npm run test`

The test runner is configured in `src/test/suite/index.ts` and uses glob patterns to discover test files.

Sources: `src/test/suite/index.ts`

## VS Code Settings Configuration

The project includes VS Code workspace settings that configure the development environment. These settings:

1. Configure formatters for different file types
2. Enable format on save
3. Set up search exclusions
4. Configure TypeScript settings

Here's an overview of the configuration:

```mermaid
graph TD
    A["VS Code Settings"] --> B["Editor Configuration"]
    A --> C["File Exclusions"]
    A --> D["Formatter Configuration"]
    
    B --> B1["TypeScript autoDetect: off"]
    
    C --> C1["Exclude 'out' folder<br>from search"]
    
    D --> D1["TypeScript: Prettier"]
    D --> D2["JavaScript: Prettier"]
    D --> D3["JSON: Prettier"]
    D --> D4["Markdown: Prettier"]
    
    D1 --> E["Format on Save: true"]
    D2 --> E
    D3 --> E
    D4 --> E
```

Sources: `.vscode/settings.json`

## Common Development Tasks

Here are some common tasks you'll perform while developing APKLab:

1. **Adding a new feature**:
   - Create or modify files in the relevant directories
   - Register any new commands in the `activate` function
   - Add tests for the new functionality
   - Build and test the extension

2. **Debugging issues**:
   - Use VS Code's built-in debugging capabilities
   - Set breakpoints in the TypeScript code
   - Launch the extension in debug mode
   - Check the Debug Console for errors and logs

3. **Running tests**:
   - Use the Extension Tests launch configuration
   - Review test results in the Debug Console
   - Fix failing tests before submitting a pull request

Sources: `.vscode/launch.json`, `src/test/suite/index.ts`

## Recommended Development Workflow

For a smooth development experience, follow these steps:

1. Start the watch task to automatically compile changes
2. Launch the extension in debug mode
3. Make changes to the code
4. Test your changes in the extension development host
5. Run tests to ensure nothing broke
6. Submit a pull request with your changes

Sources: `.vscode/launch.json`, `.vscode/settings.json`

## Troubleshooting

Common issues and their solutions:

| Issue | Solution |
|-------|----------|
| Missing dependencies | Run `yarn install` to ensure all dependencies are installed |
| Build errors | Check the Problems panel in VS Code for error details |
| Failing tests | Look at the test output in the Debug Console for details |
| Extension not activating | Check the Output panel (APKLab channel) for activation errors |
| Tool integration issues | Ensure required external tools are available in your PATH |

Sources: `.vscode/launch.json`, `.vscode/settings.json`

By following this guide, you should be able to set up a complete development environment for contributing to the APKLab extension. For questions or issues not covered here, please refer to other documentation or create an issue in the GitHub repository.

---

# Page: Build System

# Build System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [.vscodeignore](.vscodeignore)
- [package.json](package.json)
- [webpack.config.js](webpack.config.js)

</details>



## Purpose and Scope

This document describes the build system used by APKLab, which transforms the TypeScript source code into a bundled extension that can be run in VS Code. It covers the build configuration, development workflow, and publishing process. For information on setting up the development environment, see [Setting Up Development Environment](#6.1). For details about testing the extension, see [Testing Framework](#6.3).

## Overview of APKLab's Build System

APKLab uses webpack as its primary build tool to bundle the TypeScript codebase into a single JavaScript file that VS Code can execute. This approach provides several benefits, including:

1. Transforming TypeScript to JavaScript
2. Bundling multiple source files into a single output file
3. Managing dependencies
4. Optimizing the bundle for production

```mermaid
flowchart TD
    subgraph "Build Process"
        TS["TypeScript Files (.ts)"] --> TSLoader["ts-loader"]
        TSLoader --> Webpack["webpack"]
        Webpack --> Bundle["Bundle (extension.js)"]
        
        Webpack --> SourceMaps["Source Maps (.map)"]
        
        Dependencies["node_modules/"] --> Webpack
        WebpackConfig["webpack.config.js"] --> |"Configures"| Webpack
        PackageJSON["package.json"] --> |"Scripts & Dependencies"| Webpack
    end
    
    subgraph "Distribution"
        Bundle --> Package["VSIX Package"]
        SourceMaps --> Package
        VSCodeIgnore[".vscodeignore"] --> |"Excludes Files"| Package
    end
```

Sources: [webpack.config.js:1-56](), [package.json:221-231]()

## Build Configuration

### Webpack Configuration

The webpack configuration in `webpack.config.js` defines how the extension is bundled:

```mermaid
flowchart LR
    subgraph "webpack.config.js"
        Entry["Entry Point:
        ./src/extension.ts"] --> Config["Webpack Config"]
        Config --> Output["Output:
        ./dist/extension.js"]
        
        TSLoader["TypeScript Loader"] --> Config
        Target["Target: Node.js"] --> Config
        Externals["Externals:
        vscode module"] --> Config
        Plugins["Plugins:
        - NormalModuleReplacementPlugin
        - DefinePlugin"] --> Config
    end
```

Sources: [webpack.config.js:8-56]()

Key configuration elements include:

- **Entry Point**: The main `extension.ts` file that serves as the starting point for the extension
- **Output**: The bundled JavaScript file that VS Code will load
- **Target**: Node.js runtime environment, as VS Code extensions run in Node.js
- **Module Rules**: TypeScript files are processed with `ts-loader`
- **Externals**: The `vscode` module is excluded from bundling as it's provided by VS Code at runtime
- **Plugins**: Special handling for dependencies like `any-observable` and defining constants like `APK_MITM_VERSION`

Sources: [webpack.config.js:9-55]()

### Build Scripts

The `package.json` file defines several scripts for building and maintaining the extension:

| Script | Command | Purpose |
|--------|---------|---------|
| `vscode:prepublish` | `yarn clean && webpack --mode production --devtool hidden-source-map` | Prepares the extension for publishing |
| `compile` | `tsc -p ./` | Compiles TypeScript without bundling |
| `watch` | `webpack --watch` | Watches for changes and rebuilds automatically |
| `clean` | `git clean -Xdf -e !node_modules -e !node_modules/**/* -e !.vscode-test -e !.vscode-test/**/*` | Cleans build artifacts |
| `package` | `vsce package --yarn` | Creates VSIX package for distribution |

Sources: [package.json:221-231]()

## Development Build Process

During development, you can use the watch mode to automatically rebuild the extension when source files change:

```mermaid
flowchart TD
    Developer["Developer"] --> |"Edits"| SourceFiles["Source Files (*.ts)"]
    SourceFiles --> |"Triggers"| WebpackWatch["webpack --watch"]
    WebpackWatch --> Compile["Compile TypeScript"]
    Compile --> Bundle["Bundle JS"]
    Bundle --> ExtensionJS["dist/extension.js"]
    Developer --> |"Debug"| VSCode["VS Code Extension Host"]
    ExtensionJS --> |"Loaded by"| VSCode
```

Sources: [package.json:230](), [webpack.config.js:1-56]()

To start the development build process:

1. Run `yarn watch` to start webpack in watch mode
2. Use the "Run Extension" launch configuration in VS Code to debug the extension
3. Make changes to source files and webpack will automatically rebuild

## Production Build Process

For production builds, a more optimized bundle is created with source maps for debugging:

```mermaid
flowchart TD
    BuildStart["Start Production Build"] --> Clean["Clean Artifacts"]
    Clean --> Webpack["webpack --mode production"]
    Webpack --> Bundle["Optimized Bundle"]
    Bundle --> Package["Package VSIX"]
    Package --> Publish["Publish to Marketplace"]
```

Sources: [package.json:222](), [package.json:229]()

The production build process:

1. Cleans build artifacts using the `clean` script
2. Runs webpack in production mode with hidden source maps
3. Bundles all necessary files excluding those specified in `.vscodeignore`
4. Packages the extension as a VSIX file for distribution

## File Exclusion Rules

APKLab uses two sets of exclusion rules:

1. **`.gitignore`**: Specifies files to exclude from version control
   - Build artifacts (`out`, `dist`)
   - Dependencies (`node_modules`)
   - VS Code test directories (`.vscode-test`)
   - Generated packages (`.vsix`)

2. **`.vscodeignore`**: Specifies files to exclude from the extension package
   - Source files (since they're compiled into the bundle)
   - Development configs
   - Test files
   - Git-related files
   - Documentation and assets not needed at runtime

These exclusions help keep the extension package size minimal.

Sources: [.vscodeignore:1-17](), [.gitignore:1-8]()

## Dependency Management

APKLab manages dependencies through npm/yarn, with dependencies specified in `package.json`:

| Dependency Type | Purpose |
|-----------------|---------|
| `dependencies` | Runtime dependencies required by the extension |
| `devDependencies` | Development tools like webpack, TypeScript, linters, etc. |

The webpack configuration includes special handling for certain dependencies:

- **`any-observable`**: Uses a custom replacement to fix compatibility issues
- **`apk-mitm`**: Extracts and injects the version as a constant

Sources: [package.json:232-256](), [webpack.config.js:43-53]()

## Extension Packaging and Publication

The extension is packaged using the Visual Studio Code Extension CLI (`vsce`):

```mermaid
flowchart LR
    subgraph "Packaging Process"
        Sources["Source Files"] --> Webpack["webpack"]
        Webpack --> Bundle["Bundled Code"]
        Bundle --> VSCE["vsce package"]
        PackageJSON["package.json Metadata"] --> VSCE
        VSCodeIgnore[".vscodeignore"] --> VSCE
        VSCE --> VSIX["APKLab.vsix"]
    end
    
    VSIX --> VSMarketplace["VS Code Marketplace"]
    VSIX --> OpenVSX["Open VSX Registry"]
```

Sources: [package.json:229](), [.vscodeignore:1-17]()

Key aspects of the packaging process:

1. The `package.json` file provides metadata including version, publisher, description
2. The `.vscodeignore` file excludes unnecessary files from the package
3. The `yarn package` script creates the VSIX file using vsce
4. The CI/CD pipeline automates publishing to the VS Code Marketplace and Open VSX Registry

## Main Entry Point and Extension Activation

The build system is configured to use `./src/extension.ts` as the entry point, which exports the `activate` function that VS Code calls when the extension is activated:

```mermaid
flowchart TD
    VSCode["VS Code"] --> |"Activates"| Extension["extension.ts"]
    Extension --> |"Exports"| ActivateFunction["activate()"]
    ActivateFunction --> CommandSystem["Register Commands"]
    ActivateFunction --> ToolCheck["Check and Install Tools"]
    
    WebpackBundle["webpack bundle"] --> |"Contains"| Extension
    WebpackConfig["webpack.config.js"] --> |"Configures"| WebpackBundle
```

Sources: [webpack.config.js:13](), [package.json:47]()

The built extension is activated when:
- A user runs any of the APKLab commands
- A workspace contains `apktool.yml` or `quarkReport.json` files

Sources: [package.json:43-46]()

---

# Page: Testing Framework

# Testing Framework

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/test/runTest.ts](src/test/runTest.ts)
- [src/test/suite/extension.test.ts](src/test/suite/extension.test.ts)
- [src/test/suite/index.ts](src/test/suite/index.ts)
- [yarn.lock](yarn.lock)

</details>



This page documents the testing framework used in APKLab to verify the extension's functionality and integration with external tools. The testing system ensures that key features work correctly through automated integration tests that run against actual APK files.

For information about the CI/CD pipeline that incorporates these tests, see [CI/CD Pipeline](#6.4).

## Test Architecture Overview

APKLab employs a comprehensive testing approach based on Mocha with the VS Code Extension Testing API. The framework tests all major features through integration tests that mimic real user workflows.

```mermaid
flowchart TD
    subgraph "Test Environment"
        VS["VS Code Instance"] --> Extension["APKLab Extension"]
        Extension --> TestRunner["Mocha Test Runner"]
    end
    
    subgraph "Test Components"
        TestRunner --> Setup["Test Setup"]
        TestRunner --> TestCases["Feature Tests"]
        TestRunner --> Cleanup["Cleanup"]
    end
    
    subgraph "Tool Integration Tests"
        TestCases --> Apktool["Apktool Tests"]
        TestCases --> Jadx["Jadx Tests"]
        TestCases --> Quark["Quark-Engine Tests"]
        TestCases --> ApkMitm["apk-mitm Tests"]
        TestCases --> Git["Git Integration Tests"]
    end
    
    Setup --> PrepareData["Prepare Test Data"]
    Setup --> InstallTools["Install Dependencies"]
    Cleanup --> CleanTestDir["Clean Test Directory"]
```

Sources: [src/test/suite/extension.test.ts:12-44]()

## Test Runner Configuration

The test runner is responsible for initializing the test environment and executing the test suite.

### Entry Point

The main entry point for tests is `runTest.ts`, which sets up the VS Code testing environment:

```mermaid
flowchart LR
    Start["main()"] --> SetupPaths["Configure Extension Paths"]
    SetupPaths --> RunTests["runTests()"]
    RunTests --> Launch["Launch VS Code Instance"]
    Launch --> ExecuteTests["Execute Extension Tests"]
    ExecuteTests --> Report["Report Results"]
```

Sources: [src/test/runTest.ts:4-27]()

### Mocha Configuration

Tests run with Mocha using BDD-style (Behavior-Driven Development) specifications:

```mermaid
flowchart TD
    Run["run()"] --> CreateMocha["Create Mocha Instance\nui: bdd\ncolor: true"]
    CreateMocha --> FindTests["Find Test Files with glob\n**/**.test.js"]
    FindTests --> AddFiles["Add Files to Test Suite"]
    AddFiles --> ExecuteMocha["Execute Mocha Tests"]
    ExecuteMocha --> HandleResults["Handle Test Results"]
```

Sources: [src/test/suite/index.ts:5-36]()

## Test Setup and Teardown

The test suite implements proper setup and cleanup procedures to ensure test isolation and reliable results.

### Before All Tests

The setup phase initializes the testing environment:

```typescript
before("Download the tools", async function () {
    // check if the testdata submodule is cloned
    // create apklabDataDir
    // install the tools needed by APKLab
});
```

This ensures all dependencies are available before any tests run.

### After Each Test

The cleanup phase runs after each test to prevent interference between tests:

```typescript
afterEach("Clearing directory", function () {
    // Remove test directory to start fresh for the next test
});
```

Sources: [src/test/suite/extension.test.ts:19-44]()

## Feature Tests

The test suite contains integration tests for all major features of APKLab. Each test verifies a specific capability of the extension.

### APK Decoding Test

Tests the ability to decode APK files using Apktool:

```mermaid
flowchart LR
    TestAPK["SimpleKeyboard.apk"] --> ApktoolDecode["apktool.decodeAPK()"]
    ApktoolDecode --> DecodedProject["Decoded Project Files"]
    DecodedProject --> VerifyFiles["Verify Expected Files"]
```

The test validates that APK contents are correctly extracted and all expected files are present.

Sources: [src/test/suite/extension.test.ts:46-61]()

### Java Decompilation Test

Tests the ability to decompile APK files to Java source code using Jadx:

```mermaid
flowchart LR
    TestAPK["SimpleKeyboard.apk"] --> JadxDecompile["jadx.decompileAPK()"]
    JadxDecompile --> DecompiledFiles["Java Source Files"]
    DecompiledFiles --> VerifyJavaSources["Verify Source Files"]
```

The test ensures that Java source code is correctly decompiled and organized.

Sources: [src/test/suite/extension.test.ts:63-85]()

### Malware Analysis Test

Tests the Quark-Engine integration for APK security analysis:

```mermaid
flowchart TD
    TestAPK["SimpleKeyboard.apk"] --> QuarkAnalyze["Quark.analyzeAPK()"]
    QuarkAnalyze --> ReportFile["quarkReport.json"]
    ReportFile --> ValidateReport["Validate Report Structure"]
    ValidateReport --> ShowSummary["Quark.showSummaryReport()"]
```

The test verifies that security analysis produces valid results with expected data structure.

Sources: [src/test/suite/extension.test.ts:87-118]()

### APK Rebuilding Test

Tests the ability to rebuild modified APKs:

```mermaid
flowchart TD
    TestAPK["SimpleKeyboard.apk"] --> DecodeAPK["apktool.decodeAPK()"]
    DecodeAPK --> ApktoolYml["apktool.yml"]
    ApktoolYml --> RebuildAPK["apktool.rebuildAPK()"]
    RebuildAPK --> OutputAPK["dist/test.apk"]
    OutputAPK --> VerifyAPK["Verify APK exists"]
```

The test confirms that decoded APKs can be successfully rebuilt.

Sources: [src/test/suite/extension.test.ts:120-144]()

### Framework Directory Management Test

Tests the ability to manage Apktool framework files:

```mermaid
flowchart LR
    FrameworkPath["apktool/framework"] --> EmptyFramework["apktool.emptyFrameworkDir()"]
    EmptyFramework --> VerifyEmpty["Verify framework is empty"]
```

This test ensures proper maintenance of Apktool's framework directory.

Sources: [src/test/suite/extension.test.ts:146-174]()

### HTTPS Inspection Patching Test

Tests APK patching for HTTPS traffic inspection:

```mermaid
flowchart TD
    TestAPK["SimpleKeyboard.apk"] --> DecodeAPK["apktool.decodeAPK()"]
    DecodeAPK --> ApktoolYml["apktool.yml"]
    ApktoolYml --> PatchMITM["apkMitm.applyMitmPatches()"]
    PatchMITM --> NSCFile["res/xml/nsc_mitm.xml"]
    NSCFile --> VerifyFile["Verify NSC file exists"]
```

The test validates that APKs are correctly patched for HTTPS inspection.

Sources: [src/test/suite/extension.test.ts:176-194]()

### Git Integration Test

Tests Git initialization in project directories:

```mermaid
flowchart TD
    TestAPK["SimpleKeyboard.apk"] --> DecodeAPK["apktool.decodeAPK()"]
    DecodeAPK --> ProjectDir["Decoded project directory"]
    ProjectDir --> InitGit["git.initGitDir()"]
    InitGit --> GitIgnore["Verify .gitignore"]
    InitGit --> GitDir["Verify .git directory"]
    InitGit --> GitConfig["Verify git config"]
```

The test confirms proper Git repository setup for version control.

Sources: [src/test/suite/extension.test.ts:196-231]()

## Test Data Management

The testing framework uses a test APK file ("SimpleKeyboard.apk") stored in a Git submodule to ensure consistency across test runs.

```mermaid
flowchart TD
    Repo["APKLab Repository"] --> Submodule["testdata Submodule"]
    Submodule --> TestAPK["SimpleKeyboard.apk"]
    Submodule --> ExpectedFiles["Expected Files JSON"]
    TestAPK --> Tests["Integration Tests"]
    ExpectedFiles --> Validation["Test Validation"]
```

The test data includes:
- Test APK file
- Reference files for verification
- JSON lists of expected output files

Sources: [src/test/suite/extension.test.ts:15-18]()

## Running Tests

To run the tests locally:

1. Clone the repository with test data:
   ```bash
   git clone --recursive https://github.com/APKLab/APKLab.git
   ```

2. Install dependencies:
   ```bash
   yarn install
   ```

3. Execute tests:
   ```bash
   yarn test
   ```

The test runner will:
- Download and launch VS Code
- Load the extension
- Execute all test cases
- Report results

## Test Dependencies

The testing framework depends on the following key libraries:

| Dependency | Purpose |
|------------|---------|
| Mocha | Test runner and BDD framework |
| @vscode/test-electron | VS Code extension testing API |
| assert | Assertion library for test validation |
| glob | File pattern matching for discovering tests |

Sources: [src/test/suite/index.ts:1-3](), [src/test/suite/extension.test.ts:1-10](), [yarn.lock:222-224]()

## Adding New Tests

When adding new features to APKLab, corresponding tests should be added to the test suite. Follow these guidelines:

1. Add tests to `extension.test.ts`
2. Use descriptive test names with `it()`
3. Follow the established pattern:
   - Set up test conditions
   - Execute the functionality to test
   - Verify the results using assertions

Example test structure:

```typescript
it("Feature name", async function() {
    // Setup
    const testApkPath = path.resolve(simpleKeyboardDir, "test.apk");
    const projectDir = path.resolve(simpleKeyboardDir, "test");
    
    // Execute feature
    await feature.function(testApkPath, projectDir);
    
    // Verify results
    const outputFile = path.join(projectDir, "expected_output.file");
    if (!fs.existsSync(outputFile)) {
        assert.fail(`Expected output file not found!`);
    }
    // Additional validation...
});
```

Each test should be independent and clean up after itself to maintain test isolation.

Sources: [src/test/suite/extension.test.ts:46-231]()

---

# Page: CI/CD Pipeline

# CI/CD Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/apklab.yml](.github/workflows/apklab.yml)
- [CHANGELOG.md](CHANGELOG.md)

</details>



This document describes the Continuous Integration and Continuous Deployment (CI/CD) pipeline used by the APKLab project. The pipeline automates the processes of building, testing, and releasing the extension, ensuring code quality and streamlining deployment workflows. For information on the testing framework itself, see [Testing Framework](#6.3).

## Overview

APKLab uses GitHub Actions as its primary CI/CD platform. The pipeline is designed to provide automated testing across multiple operating systems, consistent code quality checks, and automated release processes when new versions are tagged.

```mermaid
flowchart TD
    subgraph "CI/CD Pipeline"
        Trigger["Trigger Events"] --> Jobs["GitHub Actions Jobs"]
        Jobs --> BuildTest["build-and-test job"]
        Jobs --> Release["release job"]
        
        BuildTest --> Matrix["Matrix Strategy"]
        Matrix --> Lint["Lint Job"]
        Matrix --> LinuxTest["Linux Test"]
        Matrix --> MacOSTest["macOS Test"]
        Matrix --> WindowsTest["Windows Test"]
        Matrix --> Node20["Node 20 Build"]
        
        Lint --> ESLint["Run ESLint"]
        
        LinuxTest --> Package1["Package Extension"]
        LinuxTest --> SetupPython1["Setup Python"]
        LinuxTest --> InstallQuark1["Install Quark-Engine"]
        LinuxTest --> RunTests1["Run Tests with xvfb"]
        LinuxTest --> UploadArtifact["Upload VSIX Artifact"]
        
        MacOSTest --> Package2["Package Extension"]
        MacOSTest --> SetupPython2["Setup Python"]
        MacOSTest --> InstallQuark2["Install Quark-Engine"]
        MacOSTest --> RunTests2["Run Tests"]
        
        WindowsTest --> Package3["Package Extension"]
        WindowsTest --> SetupPython3["Setup Python"]
        WindowsTest --> InstallQuark3["Install Quark-Engine"]
        WindowsTest --> RunTests3["Run Tests"]
        
        Node20 --> Package4["Package Extension"]
        
        TagCheck{"Is tag?"}
        Trigger --> TagCheck
        TagCheck -->|"Yes"| Release
        
        Release --> PackageRelease["Package Extension"]
        PackageRelease --> PublishOpenVSX["Publish to Open VSX"]
        PublishOpenVSX --> PublishMarketplace["Publish to VS Marketplace"]
    end
```

Sources: [.github/workflows/apklab.yml:1-121]()

## Workflow Triggers

The CI/CD pipeline is triggered by the following events:

| Trigger | Description |
|---------|-------------|
| Push to master | When code is pushed to the master branch |
| Push of tags | When tags matching pattern `v*` are pushed |
| Pull requests | When pull requests target the master branch |

Sources: [.github/workflows/apklab.yml:1-10]()

## CI Jobs

The `build-and-test` job runs with a matrix strategy that includes multiple operating systems and configurations:

```mermaid
flowchart TB
    subgraph "build-and-test Matrix"
        Lint["lint (Ubuntu, Node 18)"]
        LinuxBuild["linux-build-test (Ubuntu, Node 18)"]
        MacOSBuild["macos-build-test (macOS, Node 18)"]
        WindowsBuild["windows-build-test (Windows, Node 18)"]
        Node20Build["node20-build (Ubuntu, Node 20)"]
    end
```

Sources: [.github/workflows/apklab.yml:13-44]()

### Build and Test Process

Each job in the matrix follows a standardized process:

1. **Checkout Repository**: Checks out the code with submodules
2. **Setup Node.js**: Installs the specified Node.js version
3. **Install Dependencies**: Installs npm dependencies using Yarn
4. **Linting** (only in the lint job): Runs ESLint to check code quality
5. **Packaging** (in all non-lint jobs): Builds the VSIX extension package
6. **Setup Python & Quark** (in test jobs): Sets up Python and installs Quark-Engine for testing
7. **Run Tests** (in test jobs): Executes the test suite with platform-specific adaptations
8. **Upload Artifact** (only in linux-build-test): Uploads the built VSIX package as an artifact

Sources: [.github/workflows/apklab.yml:45-94]()

### Testing Adaptations

The pipeline includes special handling for tests on different platforms:

| Platform | Adaptation |
|----------|------------|
| Linux | Uses `xvfb-run` to provide a virtual display for UI tests |
| Windows | Continues even if tests fail (marked with `|| true`) |
| macOS | Standard test execution |

Sources: [.github/workflows/apklab.yml:80-89]()

## CD Release Process

The `release` job is only triggered when a tag matching the pattern `v*` is pushed. This job:

1. Checks out the repository
2. Sets up Node.js environment
3. Installs dependencies
4. Packages the extension into a VSIX file
5. Publishes the extension to both:
   - Open VSX Registry (open-source VS Code extension marketplace)
   - Visual Studio Marketplace (Microsoft's official marketplace)

```mermaid
flowchart LR
    Git["Git Tag Push (v*)"] --> Trigger["Trigger release job"]
    Trigger --> Build["Build Extension"]
    Build --> Package["Package as VSIX"]
    Package --> Publish["Publish to Marketplaces"]
    Publish --> OpenVSX["Open VSX Registry"]
    Publish --> VSMarketplace["VS Marketplace"]
```

Sources: [.github/workflows/apklab.yml:96-121](), [CHANGELOG.md:46-47]()

## Historical Evolution

The CI/CD pipeline has evolved over time with various improvements:

| Version | Improvements |
|---------|--------------|
| v1.5.0 | - Auto-publish releases on tag<br>- Yarn cache for faster builds<br>- Migration to Node.js v14 |
| v1.3.1 | - Fix for Quark analysis tests |
| v1.2.0+ | - Addition of more comprehensive tests |

Sources: [CHANGELOG.md:38-49](), [CHANGELOG.md:29-30](), [CHANGELOG.md:62-70]()

## Authentication and Security

The release workflow uses GitHub Secrets to securely store and access tokens for publishing:

| Secret | Purpose |
|--------|---------|
| `OPEN_VSX_TOKEN` | Authentication for publishing to Open VSX Registry |
| `VS_MARKETPLACE_TOKEN` | Authentication for publishing to Visual Studio Marketplace |

These tokens are securely stored in the GitHub repository settings and accessed only during the release workflow.

Sources: [.github/workflows/apklab.yml:118-120]()

## Best Practices Implemented

The APKLab CI/CD pipeline follows several best practices:

1. **Multi-platform testing**: Tests on Windows, macOS, and Linux
2. **Node.js version testing**: Tests on multiple Node.js versions (18 and 20)
3. **Code quality**: Includes a dedicated linting job
4. **Artifact management**: Stores the built extension as an artifact
5. **Automated releases**: Publishes to marketplaces automatically when tagged
6. **Dependency caching**: Uses Yarn cache to speed up builds

Sources: [.github/workflows/apklab.yml:15-44](), [.github/workflows/apklab.yml:54](), [CHANGELOG.md:46-48]()