# Page: MelonLoader Overview

# MelonLoader Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [Dependencies/CompatibilityLayers/Demeo/Demeo.csproj](Dependencies/CompatibilityLayers/Demeo/Demeo.csproj)
- [Dependencies/Il2CppAssemblyGenerator/Il2CppAssemblyGenerator.csproj](Dependencies/Il2CppAssemblyGenerator/Il2CppAssemblyGenerator.csproj)
- [Dependencies/Il2CppAssemblyGenerator/Packages/Il2CppInterop.cs](Dependencies/Il2CppAssemblyGenerator/Packages/Il2CppInterop.cs)
- [Dependencies/Il2CppAssemblyGenerator/Packages/UnityDependencies.cs](Dependencies/Il2CppAssemblyGenerator/Packages/UnityDependencies.cs)
- [Dependencies/MelonStartScreen/MelonStartScreen.csproj](Dependencies/MelonStartScreen/MelonStartScreen.csproj)
- [Dependencies/MelonStartScreen/ProgressParser.cs](Dependencies/MelonStartScreen/ProgressParser.cs)
- [Dependencies/SupportModules/Il2Cpp/Il2Cpp.csproj](Dependencies/SupportModules/Il2Cpp/Il2Cpp.csproj)
- [Dependencies/SupportModules/Mono/Mono.csproj](Dependencies/SupportModules/Mono/Mono.csproj)
- [MelonLoader/InternalUtils/UnityInformationHandler.cs](MelonLoader/InternalUtils/UnityInformationHandler.cs)
- [MelonLoader/MelonLaunchOptions.cs](MelonLoader/MelonLaunchOptions.cs)
- [MelonLoader/MelonLoader.csproj](MelonLoader/MelonLoader.csproj)
- [MelonLoader/MelonUtils.cs](MelonLoader/MelonUtils.cs)
- [README.md](README.md)

</details>



MelonLoader is the world's first universal mod loader for Unity games, compatible with both IL2CPP and Mono backends. It provides a framework for loading, organizing, and executing mods while offering an extensive API for mod developers.

This page explains the purpose, architecture, and core components of MelonLoader. For installation instructions, see [Installation Guide](#1.1). For using MelonLoader from the command line, see [Command Line Options](#1.2).

## Core Architecture

MelonLoader uses a modular design to support different Unity backends and provide a unified interface for mod developers. The system operates through several key components that work together to load and manage mods.

```mermaid
flowchart TD
    A["Game Executable"] --> B["Proxy DLL (version.dll)"]
    B --> C["Bootstrap"]
    C --> D["MelonLoader Core"]
    
    subgraph "Core Components"
        D --> E["Assembly Resolution"]
        D --> F["Mod Loading"]
        D --> G["Compatibility Layers"]
        D --> H["Events System"]
        D --> I["Preferences System"]
    end
    
    subgraph "Platform-Specific"
        D --> J{"Game Type"}
        J -->|"Mono"| K["Mono Support Module"]
        J -->|"IL2CPP"| L["IL2CPP Support Module"]
        L --> M["IL2CPP Assembly Generator"]
    end
    
    subgraph "User Content"
        F --> N["Plugins"]
        F --> O["Mods"]
    end
    
    D --> P["MelonStartScreen"]
```

**MelonLoader Architecture**

Sources: [MelonLoader/MelonLoader.csproj:1-68](), [Dependencies/SupportModules/Il2Cpp/Il2Cpp.csproj:1-46](), [Dependencies/SupportModules/Mono/Mono.csproj:1-23](), [Dependencies/Il2CppAssemblyGenerator/Il2CppAssemblyGenerator.csproj:1-21](), [Dependencies/MelonStartScreen/MelonStartScreen.csproj:1-24]()

### Bootstrap Process

When a Unity game loads, MelonLoader is injected through a proxy DLL (by default `version.dll`). This proxy bootstraps the MelonLoader core, which then initializes all the required components. The bootstrap sets up the environment, configures paths, and prepares the game for mod loading.

```mermaid
sequenceDiagram
    participant Game as "Game Executable"
    participant Proxy as "Proxy DLL"
    participant Bootstrap as "Bootstrap.dll"
    participant Core as "MelonLoader.dll"
    
    Game->>Proxy: Load DLL
    Proxy->>Bootstrap: Initialize
    Bootstrap->>Bootstrap: Setup environment
    Bootstrap->>Core: Load and initialize
    Core->>Core: Configure paths
    Core->>Core: Setup logging
    Core->>Core: Initialize core systems
    Core->>Game: Return control with hooks in place
```

**Bootstrap Sequence**

Sources: [README.md:94-122](), [MelonLoader/MelonUtils.cs:31-54]()

### Directory Structure

MelonLoader creates a specific directory structure in the game's installation folder:

| Directory | Description |
|-----------|-------------|
| `MelonLoader/` | Contains MelonLoader core files |
| `MelonLoader/Logs/` | Contains log files |
| `MelonLoader/Dependencies/` | Contains dependencies like IL2CPP support |
| `Plugins/` | Contains plugin mods (loaded before the game) |
| `Mods/` | Contains regular mods (loaded after game initialization) |
| `UserData/` | Contains mod settings and preferences |
| `UserLibs/` | Contains user-provided libraries for mods |

Sources: [README.md:26-34](), [MelonLoader/MelonUtils.cs:31-54]()

## Mod Loading System

MelonLoader differentiates between two types of mods:

1. **Plugins**: Loaded earlier in the game's lifecycle, intended for core functionality
2. **Mods**: Standard mods that modify or extend game features

The mod loading process follows a specific sequence to ensure dependencies are correctly resolved.

```mermaid
flowchart TD
    A["Core.Initialize"] --> B["MelonHandler Setup"]
    B --> C["MelonFolderHandler.ScanForFolders"]
    C --> D["Load UserLibs"]
    D --> E["Load Plugins"]
    E --> F["PreSetup/Start Support Module"]
    F --> G["Load Mods"]
    
    subgraph "Per Melon Processing"
        H["MelonAssembly.LoadMelons"] --> I["Extract Melon Attributes"]
        I --> J["Create Melon Instances"]
        J --> K["MelonBase.Register"]
        K --> L["Compatibility Checks"]
        L --> M["OnEarlyInitializeMelon"]
        M --> N["Subscribe to Events"]
    end
    
    G --> H
```

**Mod Loading Flow**

Sources: [MelonLoader/MelonUtils.cs:48]()

### Melon Types

MelonLoader uses a base class called `MelonBase` from which both `MelonPlugin` and `MelonMod` derive. These classes define the entry points and lifecycle hooks for mods.

```mermaid
classDiagram
    class MelonBase {
        +Info: MelonInfo
        +Games: MelonGameAttribute[]
        +Priority: int
        +Location: string
        +OnInitializeMelon()
        +OnDeinitializeMelon()
    }
    
    class MelonPlugin {
        +OnPreModsLoaded()
        +OnApplicationStarted()
    }
    
    class MelonMod {
        +OnSceneWasLoaded()
        +OnSceneWasInitialized()
        +OnSceneWasUnloaded()
        +OnUpdate()
        +OnLateUpdate()
        +OnFixedUpdate()
        +OnGUI()
    }
    
    MelonBase <|-- MelonPlugin
    MelonBase <|-- MelonMod
```

**Melon Class Hierarchy**

Sources: [README.md:50-53]()

## Event System

MelonLoader's event system enables mods to react to different stages of the game's lifecycle. These events are managed through the `MelonEvents` class which provides a subscription model.

```mermaid
classDiagram
    class MelonEventBase~T~ {
        +Subscribe(T action, int priority, bool unsubscribeOnFirstInvocation)
        +Unsubscribe(T action)
        +Invoke(Action~T~ delegateInvoker)
    }
    
    class MelonEvent {
        +Subscribe(Action action)
        +Unsubscribe(Action action)
        +Invoke()
    }
    
    class MelonEvent~T~ {
        +Subscribe(Action~T~ action)
        +Unsubscribe(Action~T~ action)
        +Invoke(T arg)
    }
    
    class MelonEvents {
        +OnPreInitialization
        +OnApplicationStart
        +OnApplicationLateStart
        +OnSceneWasLoaded
        +OnSceneWasInitialized
        +OnSceneWasUnloaded
        +OnApplicationQuit
    }
    
    MelonEventBase~T~ <|-- MelonEvent
    MelonEventBase~T~ <|-- MelonEvent~T~
    MelonEvents -- MelonEvent : contains
    MelonEvents -- MelonEvent~T~ : contains
```

**Event System Architecture**

Key events include:
- `OnApplicationStart`: Called when the game has started
- `OnSceneWasLoaded`: Called when a new scene is loaded
- `OnUpdate`: Called every frame
- `OnApplicationQuit`: Called when the game is closing

Sources: [CHANGELOG.md:235-251]()

## Preferences System

MelonLoader includes a preferences system that allows mods to save and load settings. This system uses TOML files to store configuration data.

```mermaid
flowchart TD
    A["MelonPreferences"] --> B["MelonPreferences_Category"]
    B --> C["MelonPreferences_Entry"]
    
    subgraph "File Management"
        D["File.cs"]
        E["IO/Watcher.cs"]
        F["TomlMapper.cs"]
    end
    
    A --> D
    D --> E
    D --> F
    
    C --> G["ValueValidator"]
    G --> H["ValueRange"]
```

**Preferences System**

The preferences system hierarchically organizes settings by category and entry, allowing mods to store and retrieve values of various types.

Sources: [MelonLoader/MelonLoader.csproj:40](), [CHANGELOG.md:376-394]()

## Platform Support

MelonLoader supports both major Unity runtime backends: Mono and IL2CPP. This is a key feature that allows it to work with virtually any Unity game.

### Mono Support

For games using the Mono backend, MelonLoader hooks directly into the .NET runtime and provides a simpler integration as the game's assemblies are already in .NET format.

### IL2CPP Support

For games using IL2CPP (IL To C++), MelonLoader employs a sophisticated assembly generation pipeline to create C# representations of the game's code from the compiled C++ binaries.

```mermaid
flowchart TD
    A["Il2CppAssemblyGenerator.Run"] --> B{"Check if regeneration needed"}
    B -->|"No changes"| C["Skip generation"]
    B -->|"Changes detected"| D["Setup packages"]
    
    D --> E["Setup Cpp2IL"]
    D --> F["Setup Il2CppInterop"]
    D --> G["Setup UnityDependencies"]
    D --> H["Setup DeobfuscationMap"]
    
    E & F & G & H --> I["Execute Cpp2IL"]
    I --> J["Execute Il2CppInterop"]
    J --> K["Move generated assemblies"]
    K --> L["Clean up old files"]
    L --> M["Update configuration"]
```

**IL2CPP Assembly Generation Pipeline**

Sources: [Dependencies/Il2CppAssemblyGenerator/Il2CppAssemblyGenerator.csproj:1-21](), [Dependencies/Il2CppAssemblyGenerator/Packages/Il2CppInterop.cs:1-142](), [Dependencies/Il2CppAssemblyGenerator/Packages/UnityDependencies.cs:1-24]()

## Compatibility Layers

MelonLoader uses compatibility layers to handle differences between games and Unity versions. These layers provide specific fixes and adjustments for certain games to ensure MelonLoader works correctly.

```mermaid
flowchart LR
    A["MelonLoader Core"] --> B["MelonCompatibilityLayer"]
    B --> C{"Game Analysis"}
    
    C --> D["Game Name"]
    C --> E["Game Developer"]
    C --> F["Unity Backend"]
    
    D & E & F --> G["Identify Compatible Layers"]
    
    G --> H["Load Compatibility Modules"]
    
    subgraph "Example Layers"
        I["IPA Compatibility"]
        J["Il2CppUnityTls"]
        K["EOS"]
        L["Demeo"]
    end
    
    H --> I & J & K & L
```

**Compatibility Layer System**

Sources: [Dependencies/CompatibilityLayers/Demeo/Demeo.csproj:1-14](), [CHANGELOG.md:102-102](), [CHANGELOG.md:176-177]()

## Visual Feedback and Customization

MelonLoader provides visual feedback during the loading process, especially for IL2CPP games where assembly generation can take time.

### Start Screen

The MelonStartScreen component displays loading progress and customizable visuals while the mod loader initializes.

```mermaid
flowchart TD
    A["MelonStartScreen"] --> B["LoadingScreen"]
    B --> C["ProgressParser"]
    C --> D["Step Progress Tracking"]
    
    B --> E["UI Components"]
    E --> F["Background"]
    E --> G["Progress Bar"]
    E --> H["Logo"]
    E --> I["Text Elements"]
    
    B --> J["Theme System"]
    J --> K["Customizable Colors"]
    J --> L["Custom Images"]
```

**Start Screen System**

Sources: [Dependencies/MelonStartScreen/MelonStartScreen.csproj:1-24](), [Dependencies/MelonStartScreen/ProgressParser.cs:1-365]()

### Loader Configuration

MelonLoader can be configured through a configuration file located at `./UserData/Loader.cfg`. This file allows users to modify various aspects of MelonLoader's behavior.

| Category | Setting | Description |
|----------|---------|-------------|
| loader | disable | Disables MelonLoader entirely |
| loader | debug_mode | Enables debug mode for extra logging |
| loader | force_quit | Forces game process to quit when closing |
| loader | disable_start_screen | Disables the MelonLoader start screen |
| console | hide_warnings | Hides warning messages |
| console | hide_console | Hides the console window |
| console | console_on_top | Forces console to stay on top |
| logs | max_logs | Sets maximum number of log files |
| unityengine | force_regeneration | Forces IL2CPP assemblies to regenerate |

Sources: [README.md:125-175](), [MelonLoader/MelonLaunchOptions.cs:1-206]()

## Game Information Handling

MelonLoader extracts and uses information about the Unity game it's loaded into, such as the game name, developer, and Unity version.

```mermaid
flowchart TD
    A["UnityInformationHandler.Setup"] --> B["Read Game Info"]
    B --> C{"Information found?"}
    C -->|"Yes"| D["Store Game Info"]
    C -->|"No"| E["Read Game Info Fallback"]
    
    A --> F["Check Unity Version"]
    F --> G{"Version found?"}
    G -->|"Yes"| H["Store Version"]
    G -->|"No"| I["Read Version Fallback"]
    
    D & H --> J["Log Game Information"]
```

**Game Information Extraction Process**

Sources: [MelonLoader/InternalUtils/UnityInformationHandler.cs:1-252]()

## Conclusion

MelonLoader provides a robust and flexible framework for modding Unity games, with support for both Mono and IL2CPP backends. Its modular architecture and comprehensive event system make it accessible to mod developers while ensuring compatibility across a wide range of games.

For information on developing mods using MelonLoader, see [Creating Mods](#3.1). For details on MelonLoader's architecture, see [Architecture](#2).

---

# Page: Installation Guide

# Installation Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [Dependencies/Il2CppAssemblyGenerator/Packages/Il2CppInterop.cs](Dependencies/Il2CppAssemblyGenerator/Packages/Il2CppInterop.cs)
- [Dependencies/Il2CppAssemblyGenerator/Packages/UnityDependencies.cs](Dependencies/Il2CppAssemblyGenerator/Packages/UnityDependencies.cs)
- [Dependencies/MelonStartScreen/ProgressParser.cs](Dependencies/MelonStartScreen/ProgressParser.cs)
- [Dependencies/MelonStartScreen/UnityEngine/CoreModule/UnityObject.cs](Dependencies/MelonStartScreen/UnityEngine/CoreModule/UnityObject.cs)
- [Dependencies/MelonStartScreen/UnityEngine/CoreModule/Vector2.cs](Dependencies/MelonStartScreen/UnityEngine/CoreModule/Vector2.cs)
- [MelonLoader/InternalUtils/UnityInformationHandler.cs](MelonLoader/InternalUtils/UnityInformationHandler.cs)
- [MelonLoader/MelonLaunchOptions.cs](MelonLoader/MelonLaunchOptions.cs)
- [MelonLoader/MelonUtils.cs](MelonLoader/MelonUtils.cs)
- [README.md](README.md)

</details>



This guide explains how to install MelonLoader on your Unity game. MelonLoader is a universal mod loader for Unity games that supports both Mono and IL2Cpp game engines. This document covers installation methods for different platforms, requirements, and basic troubleshooting steps.

## System Requirements

Before installing MelonLoader, ensure your system meets these requirements:

### For All Games
- The appropriate version of MelonLoader for your game (x86 for 32-bit games, x64 for 64-bit games)
- Sufficient disk space for MelonLoader and mods

### For IL2Cpp Games
- [.NET 6.0 Desktop Runtime](https://dotnet.microsoft.com/en-us/download/dotnet/6.0#runtime-6.0.15) (automatically installed on Windows by the installer)

Sources: [README.md:75-77]()

## Installation Methods

MelonLoader can be installed using either the automated installer (recommended) or manual installation.

```mermaid
flowchart TD
    A["Choose Installation Method"]
    A --> B["Automated Installer (Recommended)"]
    A --> C["Manual Installation"]
    
    B --> D["Windows: Run MelonLoader.Installer.exe"]
    B --> E["Linux: Run MelonLoader.Installer.Linux"]
    
    C --> F["Download MelonLoader package
    (x86 or x64 based on game)"]
    F --> G["Extract files to game folder"]
    G --> H["Configure as needed"]
    
    D & E & H --> I["Installation Complete"]
```

Sources: [README.md:81-91](), [README.md:94-122]()

### Using the Automated Installer (Recommended)

The installer provides a user-friendly way to install, update, or uninstall MelonLoader.

#### Windows Installation
1. Download the [Windows Installer](https://github.com/LavaGang/MelonLoader.Installer/releases/latest/download/MelonLoader.Installer.exe)
2. Run the installer executable
3. Select your game executable file when prompted
4. Choose the MelonLoader version you want to install
5. Click "Install" to complete the process

#### Linux Installation
1. Download the [Linux Installer](https://github.com/LavaGang/MelonLoader.Installer/releases/latest/download/MelonLoader.Installer.Linux)
2. Make the installer executable: `chmod +x MelonLoader.Installer.Linux`
3. Run the installer: `./MelonLoader.Installer.Linux`
4. Follow the on-screen instructions to complete installation

Sources: [README.md:16-22](), [README.md:81-91]()

### Manual Installation

If you prefer manual control over the installation process, follow these steps:

#### Manual Installation Steps
1. Make sure the game is closed and not running
2. Download the appropriate MelonLoader package:
   - [x86 (32-bit games)](https://github.com/LavaGang/MelonLoader/releases/latest/download/MelonLoader.x86.zip)
   - [x64 (64-bit games)](https://github.com/LavaGang/MelonLoader/releases/latest/download/MelonLoader.x64.zip)
3. Extract the `MelonLoader` folder from the ZIP archive to your game's installation folder
4. Extract the `version.dll` and `dobby.dll` files from the ZIP archive to your game's installation folder
5. If it's an IL2Cpp game, ensure you have the [.NET 6.0 Desktop Runtime](https://dotnet.microsoft.com/en-us/download/dotnet/6.0#runtime-6.0.15) installed

Sources: [README.md:102-109]()

## Folder Structure After Installation

After installing MelonLoader, the following directories will be created in your game folder:

```mermaid
flowchart TD
    A["Game Installation Folder"]
    A --> B["MelonLoader/"]
    A --> C["Plugins/"]
    A --> D["Mods/"]
    A --> E["UserData/"]
    A --> F["version.dll (Proxy DLL)"]
    
    B --> G["Logs/"]
    B --> H["Core files"]
    
    E --> I["Loader.cfg (Configuration file)"]
```

- `MelonLoader/` - Contains core MelonLoader files and logs
- `Plugins/` - Place plugin DLLs here (loaded before mods)
- `Mods/` - Place mod DLLs here (loaded after plugins)
- `UserData/` - Contains user configuration files
- `version.dll` - The proxy DLL that loads MelonLoader

Sources: [README.md:30-34](), [README.md:127-176]()

## Game Type Detection

MelonLoader automatically detects whether your game is:
- 32-bit or 64-bit
- Using Mono or IL2Cpp backend

This detection determines how MelonLoader will interact with the game and which components will be loaded.

```mermaid
flowchart TD
    A["Game Analysis"]
    A --> B{"32-bit or 64-bit?"}
    B -->|"32-bit"| C["Load x86 components"]
    B -->|"64-bit"| D["Load x64 components"]
    
    A --> E{"Mono or IL2Cpp?"}
    E -->|"Mono"| F["Standard loading process"]
    E -->|"IL2Cpp"| G["IL2Cpp Assembly Generation"]
    
    G --> H["Run Cpp2IL"]
    H --> I["Run IL2CppInterop"]
    I --> J["Generate Interop Assemblies"]
```

Sources: [MelonLoader/MelonUtils.cs:482-493](), [Dependencies/MelonStartScreen/ProgressParser.cs:10-12]()

## Proxy DLL System

MelonLoader uses a proxy DLL to inject itself into the game. The default proxy is `version.dll`, but some games may require a different proxy DLL name.

### Available Proxy DLL Names
- version.dll (default)
- winhttp.dll
- winmm.dll
- dinput.dll
- dinput8.dll
- dsound.dll
- d3d8.dll
- d3d9.dll
- d3d10.dll
- d3d11.dll
- d3d12.dll
- ddraw.dll
- msacm32.dll

To use a different proxy, simply rename the `version.dll` file to one of the supported alternatives above, based on your game's requirements.

Sources: [README.md:223-247]()

## Configuration

MelonLoader uses a configuration file located at `./UserData/Loader.cfg`. This file is created automatically after the first run of MelonLoader.

### Main Configuration Sections

| Section | Description |
|---------|-------------|
| `[loader]` | Core loader settings (debug mode, quit fix, etc.) |
| `[console]` | Console display settings |
| `[logs]` | Log file management settings |
| `[unityengine]` | Unity engine specific settings |

Example configuration options:

```
[loader]
debug_mode = true
force_quit = false
disable_start_screen = false
launch_debugger = false

[console]
hide_warnings = false
hide_console = false
console_on_top = false

[logs]
max_logs = 10

[unityengine]
version_override = ""
```

Sources: [README.md:127-176]()

## IL2Cpp Games First Launch

When running an IL2Cpp game with MelonLoader for the first time, MelonLoader will perform assembly generation which may take several minutes. This only happens on the first run or when the game is updated.

```mermaid
flowchart LR
    A["First Launch of IL2Cpp Game"] --> B["MelonLoader Detects IL2Cpp Game"]
    B --> C["Check for Existing Assemblies"]
    C -->|"Not Found or Outdated"| D["Begin Assembly Generation"]
    D --> E["Initialize Cpp2IL"]
    E --> F["Generate Assemblies"]
    F --> G["Run IL2CppInterop"]
    G --> H["Create Interop Assemblies"]
    H --> I["Game Launches"]
    C -->|"Found and Up-to-Date"| I
```

This process creates the C# representations of the game's code needed for modding IL2Cpp games. The start screen will show the progress during this operation.

Sources: [Dependencies/Il2CppAssemblyGenerator/Packages/Il2CppInterop.cs:32-91](), [Dependencies/MelonStartScreen/ProgressParser.cs:94-362]()

## Launch Options

MelonLoader supports various launch options that can be added to the game's command line arguments:

| Argument | Description |
|----------|-------------|
| `--no-mods` | Launches the game without loading mods or plugins |
| `--quitfix` | Fixes issues with games that hang when quitting |
| `--melonloader.debug` | Enables debug mode for more detailed logs |
| `--melonloader.hideconsole` | Hides the console window |
| `--melonloader.disablestartscreen` | Disables the start screen |
| `--melonloader.maxlogs` | Sets maximum number of log files (Default: 10) |

For a complete list of launch options, refer to the [Launch Options](#1.2) page.

Sources: [README.md:180-212](), [MelonLoader/MelonLaunchOptions.cs:34-96]()

## Uninstallation

### Using the Installer
1. Run the MelonLoader Installer
2. Select your game
3. Click the "Uninstall" button

### Manual Uninstallation
1. Make sure the game is closed and not running
2. Remove the `version.dll` file (or whatever proxy DLL name you used) from the game's installation folder
3. Remove the `MelonLoader` folder from the game's installation folder
4. Optionally, for a complete uninstallation:
   - Remove the `Plugins` folder from the game's installation folder
   - Remove the `Mods` folder from the game's installation folder
   - Remove the `UserData` folder from the game's installation folder

Sources: [README.md:111-122]()

## Platform-Specific Notes

### Linux Support
MelonLoader supports Linux through WINE, Steam Proton, and native implementations (work in progress). For detailed Linux instructions, refer to the [Linux Installation Guide](https://melonwiki.xyz/#/README?id=linux-instructions).

### Android & Oculus Quest Support
MelonLoader has experimental support for Android and Oculus Quest devices. This is still a work in progress. For more information, see the [Android Documentation](https://melonwiki.xyz/#/android/general).

Sources: [README.md:41-42]()

## Troubleshooting

### Common Issues

1. **Wrong MelonLoader Version**: Ensure you're using the correct version (x86 for 32-bit games, x64 for 64-bit games)
2. **Missing .NET Runtime**: For IL2Cpp games, make sure .NET 6.0 Desktop Runtime is installed
3. **Proxy DLL Conflicts**: Some games might need a different proxy DLL name than the default `version.dll`

### Log Files

Log files are stored in the `MelonLoader/Logs` folder of your game directory. These logs are essential for troubleshooting any issues.

For more detailed troubleshooting guidance, refer to the [Troubleshooting](#7) page.

Sources: [README.md:31]()

## Next Steps

After installing MelonLoader, you can:
- Install plugins and mods by placing their DLL files in the respective folders
- Configure MelonLoader settings in `./UserData/Loader.cfg`
- Learn how to create your own mods by referring to the [Creating Mods](#3.1) guide

For more information about the architecture and systems of MelonLoader, see the [Architecture](#2) page.

Sources: [README.md:45-54]()

---

# Page: Command Line Options

# Command Line Options

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Dependencies/Il2CppAssemblyGenerator/Packages/Il2CppInterop.cs](Dependencies/Il2CppAssemblyGenerator/Packages/Il2CppInterop.cs)
- [Dependencies/Il2CppAssemblyGenerator/Packages/UnityDependencies.cs](Dependencies/Il2CppAssemblyGenerator/Packages/UnityDependencies.cs)
- [Dependencies/MelonStartScreen/ProgressParser.cs](Dependencies/MelonStartScreen/ProgressParser.cs)
- [MelonLoader/InternalUtils/UnityInformationHandler.cs](MelonLoader/InternalUtils/UnityInformationHandler.cs)
- [MelonLoader/MelonLaunchOptions.cs](MelonLoader/MelonLaunchOptions.cs)
- [MelonLoader/MelonUtils.cs](MelonLoader/MelonUtils.cs)
- [README.md](README.md)

</details>



This page documents all available command line options for MelonLoader, which allow you to customize how MelonLoader operates at launch. These arguments can be passed to the game executable to alter MelonLoader's behavior, debug issues, or modify runtime functionality.

For information about setting up MelonLoader itself, see [Installation Guide](#1.1).

## Overview

Command line options in MelonLoader are processed at startup and can be used to enable debug modes, disable certain features, or customize behavior. Many of these options also have equivalent settings in the configuration file at `./UserData/Loader.cfg`, which is created after the first run.

```mermaid
flowchart TD
    A["Game Launch"] --> B["Command Line Arguments"]
    B --> C["MelonLaunchOptions.Load()"]
    C --> D{"Is internal argument?"}
    D -->|Yes| E["Store in InternalArguments"]
    D -->|No| F["Store in ExternalArguments"]
    E --> G["Apply configuration changes"]
    F --> H["Pass to game"]
    I["Configuration file\n./UserData/Loader.cfg"] --> G
```

Sources: [MelonLoader/MelonLaunchOptions.cs:34-96](), [README.md:125-175]()

## General Command Line Options

These options affect the general behavior of MelonLoader and don't depend on the specific Unity version or backend.

| Argument | Description |
|----------|-------------|
| `--no-mods` | Launches the game without loading any plugins or mods |
| `--quitfix` | Fixes the hanging process issue with some games |
| `--melonloader.consolemode` | Changes the theme display mode of the console (Default = 0) |
| `--melonloader.consoleontop` | Forces the console to always stay on top of all other applications |
| `--melonloader.consoledst` | Keeps the console title as original |
| `--melonloader.hideconsole` | Hides the console |
| `--melonloader.hidewarnings` | Hides warnings from displaying |
| `--melonloader.debug` | Enables debug mode |
| `--melonloader.maxlogs` | Sets maximum log files (Default: 10, NoCap: 0) |
| `--melonloader.loadmodeplugins` | Load mode for plugins (Default: 0) |
| `--melonloader.loadmodemods` | Load mode for mods (Default: 0) |
| `--melonloader.basedir` | Changes the proxy's load directory for the bootstrap |
| `--melonloader.disablestartscreen` | Disables the start screen |

Sources: [README.md:179-200](), [MelonLoader/MelonLaunchOptions.cs:97-164]()

## Console Options

These options specifically control the behavior of the MelonLoader console window.

```mermaid
flowchart LR
    A["Console Configuration"] --> B["Display Mode"]
    A --> C["Visibility"]
    A --> D["Position"]
    A --> E["Title"]
    A --> F["Warning Display"]
    
    B --> B1["Normal (0)"]
    B --> B2["Magenta (1)"]
    B --> B3["Rainbow (2)"]
    B --> B4["Random Rainbow (3)"]
    B --> B5["Lemon (4)"]
    
    C --> C1["--melonloader.hideconsole"]
    D --> D1["--melonloader.consoleontop"]
    E --> E1["--melonloader.consoledst"]
    F --> F1["--melonloader.hidewarnings"]
```

Sources: [MelonLoader/MelonLaunchOptions.cs:133-164](), [README.md:189-193]()

## Unity Engine-Specific Options

These options apply specifically to how MelonLoader interacts with the Unity engine.

| Argument | Description |
|----------|-------------|
| `--melonloader.unityversion` | Specifies the version of Unity Engine |
| `--melonloader.agfoffline` | Forces Assembly Generator to run without contacting the remote API |
| `--melonloader.agfregenerate` | Forces regeneration of assembly |
| `--melonloader.agfregex` | Forces Assembly Generator to use a specified regex |
| `--melonloader.agfvdumper` | Forces Assembly Generator to use a specified version of dumper |
| `--melonloader.disableunityclc` | Disables Unity Console Log Cleaner |

Sources: [README.md:204-212](), [MelonLoader/InternalUtils/UnityInformationHandler.cs:45-46]()

## IL2CPP-Specific Options

For games using the IL2CPP backend, these additional options control the IL2CPP assembly generation process.

```mermaid
flowchart TD
    A["IL2CPP Command Options"] --> B["Assembly Generation"]
    A --> C["Debugging Tools"]
    
    B --> B1["--melonloader.agfoffline\n(Force offline generation)"]
    B --> B2["--melonloader.agfregenerate\n(Force regeneration)"]
    B --> B3["--melonloader.agfregex\n(Force specific regex)"]
    B --> B4["--melonloader.agfvdumper\n(Force dumper version)"]
    
    C --> C1["--cpp2il.callanalyzer\n(Enable CallAnalyzer)"]
    C --> C2["--cpp2il.nativemethoddetector\n(Enable NativeMethodDetector)"]
```

Sources: [README.md:214-220](), [Dependencies/Il2CppAssemblyGenerator/Packages/Il2CppInterop.cs:50](), [Dependencies/MelonStartScreen/ProgressParser.cs:10]()

## Configuration File

MelonLoader also uses a configuration file (`./UserData/Loader.cfg`) that contains many of the same settings available as command-line options. This file is created after the first run and uses TOML format.

Below is the default configuration with explanations (equivalent command-line options are noted):

```toml
[loader]
# Disables MelonLoader. Equivalent to the '--no-mods' launch option
disable = false
# Equivalent to the '--melonloader.debug' launch option
debug_mode = true
# Only use this if the game freezes when trying to quit. Equivalent to the '--quitfix' launch option
force_quit = false
# Disables the start screen. Equivalent to the '--melonloader.disablestartscreen' launch option
disable_start_screen = false
# Starts the dotnet debugger (only for Il2Cpp games). Equivalent to the '--melonloader.launchdebugger' launch option
launch_debugger = false
# Sets the loader theme. Currently, the only available themes are "Normal" and "Lemon". Equivalent to the '--melonloader.consolemode' launch option (0 for Normal, 4 for Lemon)
theme = "Normal"

[console]
# Hides warnings from displaying. Equivalent to the '--melonloader.hidewarnings' launch option
hide_warnings = false
# Hides the console. Equivalent to the '--melonloader.hideconsole' launch option
hide_console = false
# Forces the console to always stay on-top of all other applications. Equivalent to the '--melonloader.consoleontop' launch option
console_on_top = false
# Keeps the console title as original. Equivalent to the '--melonloader.consoledst' launch option
dont_set_title = false

[logs]
# Sets the maximum amount of log files in the Logs folder (Default: 10). Equivalent to the '--melonloader.maxlogs' launch option
max_logs = 10

[unityengine]
# Overrides the detected UnityEngine version. Equivalent to the '--melonloader.unityversion' launch option
version_override = ""
# Disables the console log cleaner (only applies to Il2Cpp games). Equivalent to the '--melonloader.disableunityclc' launch option
disable_console_log_cleaner = false
# Forces the Il2Cpp Assembly Generator to run without contacting the remote API. Equivalent to the '--melonloader.agfoffline' launch option
force_offline_generation = false
# Forces the Il2Cpp Assembly Generator to use the specified regex. Equivalent to the '--melonloader.agfregex' launch option
force_generator_regex = ""
# Forces the Il2Cpp Assembly Generator to use the specified Il2Cpp dumper version. Equivalent to the '--melonloader.agfvdumper' launch option
force_il2cpp_dumper_version = ""
# Forces the Il2Cpp Assembly Generator to always regenerate assemblies. Equivalent to the '--melonloader.agfregenerate' launch option
force_regeneration = false
# Enables the CallAnalyzer processor for Cpp2IL. Equivalent to the '--cpp2il.callanalyzer' launch option
enable_cpp2il_call_analyzer = false
# Enables the NativeMethodDetector processor for Cpp2IL. Equivalent to the '--cpp2il.nativemethoddetector' launch option
enable_cpp2il_native_method_detector = false
```

Sources: [README.md:125-175]()

## Command Line Processing

MelonLoader processes command-line arguments through the `MelonLaunchOptions.Load()` method. It parses arguments with and without values, storing internal options (those recognized by MelonLoader) in the `InternalArguments` dictionary and external options (those passed through to the game) in the `ExternalArguments` dictionary.

```mermaid
flowchart LR
    A["Command Line Options\nProcessing"] --> B["MelonLaunchOptions.Load()"]
    B --> C["Parse each argument"]
    C --> D["Recognize prefix\n(-- or -)"]
    D --> E{"Is known option?"}
    E -->|Yes| F["Process internal option"]
    E -->|No| G["Store as external option"]
    F --> H["Configure MelonLoader behavior"]
    G --> I["Pass to game"]
    
    subgraph "Example Argument Flow"
        J["--melonloader.debug"] --> K["Enable debug mode"]
        L["--game-specific-option"] --> M["Pass to game"]
    end
```

Sources: [MelonLoader/MelonLaunchOptions.cs:34-96]()

## Runtime Type Detection and Platform-Specific Behavior

MelonLoader uses command-line options to configure runtime behavior based on the Unity version and backend (Mono or IL2CPP). The options affect how assemblies are processed and generated.

```mermaid
flowchart TD
    A["Game Launch"] --> B{"Detect Unity Backend"}
    B -->|"Mono"| C["Simple assembly loading"]
    B -->|"IL2CPP"| D["IL2CPP Assembly Generation"]
    D --> E{"Check for options"}
    E -->|"--melonloader.agfoffline"| F["Offline mode generation"]
    E -->|"--melonloader.agfregenerate"| G["Force regeneration"]
    E -->|"--melonloader.agfregex"| H["Use custom regex"]
    E -->|"--melonloader.agfvdumper"| I["Use specific dumper version"]
    C --> J["Load plugins and mods"]
    F --> J
    G --> J
    H --> J
    I --> J
    J --> K{"--no-mods?"}
    K -->|Yes| L["Skip loading mods"]
    K -->|No| M["Load all mods"]
```

Sources: [MelonLoader/MelonUtils.cs:482-493](), [Dependencies/Il2CppAssemblyGenerator/Packages/UnityDependencies.cs:7-23](), [Dependencies/MelonStartScreen/ProgressParser.cs:10-13]()

## Advanced Usage

### Debugging IL2CPP Games

For IL2CPP games, MelonLoader provides special options to aid in debugging and development:

- `--cpp2il.callanalyzer`: Enables the CallAnalyzer processor in Cpp2IL, which provides more detailed analysis of method calls
- `--cpp2il.nativemethoddetector`: Enables the NativeMethodDetector processor in Cpp2IL, which helps identify native method bindings

These options are particularly useful for mod developers working with complex IL2CPP games where method signatures might be difficult to determine.

### Handling Problematic Games

Some games may require specific command-line options to work properly with MelonLoader:

- `--quitfix`: Use this option if a game freezes when trying to quit
- `--melonloader.disableunityclc`: Disables Unity console log cleaning, which can be useful for debugging certain issues with Unity's logging system
- `--melonloader.unityversion`: If MelonLoader incorrectly detects the Unity version, you can manually specify it with this option

Sources: [README.md:186-212]()

## Deprecated Options

Some command-line options and related APIs in MelonLoader have been deprecated in favor of using the configuration file. These are marked with `[Obsolete]` attributes in the code.

While these options may still work in the current version, it's recommended to use the configuration file or the non-deprecated command-line options instead, as deprecated options may be removed in future versions.

Sources: [MelonLoader/MelonLaunchOptions.cs:98-203](), [MelonLoader/MelonUtils.cs:56-65](), [MelonLoader/MelonUtils.cs:472-504]()

---

# Page: Architecture

# Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [Dependencies/CompatibilityLayers/Demeo/Demeo.csproj](Dependencies/CompatibilityLayers/Demeo/Demeo.csproj)
- [Dependencies/Il2CppAssemblyGenerator/Il2CppAssemblyGenerator.csproj](Dependencies/Il2CppAssemblyGenerator/Il2CppAssemblyGenerator.csproj)
- [Dependencies/MelonStartScreen/MelonStartScreen.csproj](Dependencies/MelonStartScreen/MelonStartScreen.csproj)
- [Dependencies/SupportModules/Il2Cpp/Il2Cpp.csproj](Dependencies/SupportModules/Il2Cpp/Il2Cpp.csproj)
- [Dependencies/SupportModules/Mono/Mono.csproj](Dependencies/SupportModules/Mono/Mono.csproj)
- [MelonLoader/Attributes/MelonAdditionalCreditsAttribute.cs](MelonLoader/Attributes/MelonAdditionalCreditsAttribute.cs)
- [MelonLoader/Core.cs](MelonLoader/Core.cs)
- [MelonLoader/InternalUtils/BootstrapInterop.cs](MelonLoader/InternalUtils/BootstrapInterop.cs)
- [MelonLoader/MelonLoader.csproj](MelonLoader/MelonLoader.csproj)
- [MelonLoader/Melons/MelonAssembly.cs](MelonLoader/Melons/MelonAssembly.cs)
- [MelonLoader/Melons/MelonBase.cs](MelonLoader/Melons/MelonBase.cs)
- [MelonLoader/Melons/MelonFolderHandler.cs](MelonLoader/Melons/MelonFolderHandler.cs)
- [MelonLoader/Melons/MelonHandler.cs](MelonLoader/Melons/MelonHandler.cs)
- [MelonLoader/Melons/MelonPreprocessor.cs](MelonLoader/Melons/MelonPreprocessor.cs)
- [MelonLoader/Properties/BuildInfo.cs](MelonLoader/Properties/BuildInfo.cs)
- [MelonLoader/Utils/MelonLogger.cs](MelonLoader/Utils/MelonLogger.cs)

</details>



This document provides a high-level overview of MelonLoader's architecture, explaining how the different components interact to enable modding in Unity games. For specific details about installing MelonLoader, see [MelonLoader Overview](#1), and for information about creating mods, see [Creating Mods](#3.1).

## Overview

MelonLoader is a universal mod loader for Unity games that supports both Mono and IL2Cpp backends. Its architecture is designed to be modular, flexible, and performant, allowing it to work across a wide range of Unity games regardless of their underlying technology.

```mermaid
graph TD
    A["Game Executable"] --> B["Proxy DLL"]
    B --> C["Bootstrap"]
    C --> D["MelonLoader Core"]
    
    subgraph "Core Components"
        D --> E["Assembly Resolution"]
        D --> F["Mod Loading"]
        D --> G["Compatibility Layers"]
        D --> H["Events System"]
        D --> I["Preferences System"]
    end
    
    subgraph "Platform-Specific"
        D --> J{"Game Type"}
        J -->|"Mono"| K["Mono Support Module"]
        J -->|"IL2Cpp"| L["IL2Cpp Support Module"]
        L --> M["IL2Cpp Assembly Generator"]
    end
    
    subgraph "User Content"
        F --> N["Plugins"]
        F --> O["Mods"]
    end
    
    D --- P["MelonStartScreen"]
```

Sources: 
- [MelonLoader/Core.cs:20-228]()
- [MelonLoader/MelonLoader.csproj:1-68]()

## Bootstrap Process

When a game starts, MelonLoader goes through a bootstrap process to initialize all necessary components:

1. The **Proxy DLL** intercepts the game startup by replacing a Unity engine DLL.
2. The **Bootstrap** loads the MelonLoader assemblies and starts the initialization process.
3. The **Core** component initializes the environment, sets up event handlers, and loads support modules.

```mermaid
sequenceDiagram
    participant G as "Game Executable"
    participant P as "Proxy DLL"
    participant B as "Bootstrap"
    participant C as "Core"
    participant S as "Support Module"
    
    G->>P: Load engine DLL
    P->>B: Initialize bootstrap
    B->>C: Initialize core
    C->>C: Load config & options
    C->>C: Setup utilities and fixes
    C->>C: Initialize compatibility layers
    C->>C: Scan for melon folders
    C->>C: Load UserLibs
    C->>C: Load plugins
    C->>C: Fire pre-initialization events
    C->>C: Initialize IL2Cpp generator (if needed)
    C->>C: Load mods
    C->>S: Setup support module
    S->>C: Register Unity callbacks
    C->>C: Fire application start events
```

Sources:
- [MelonLoader/Core.cs:26-164]()
- [MelonLoader/InternalUtils/BootstrapInterop.cs:77-107]()

## Core Components

### MelonAssembly and Melon Types

The mod system is built around the concept of "Melons" - plugins and mods that extend game functionality:

```mermaid
classDiagram
    class MelonAssembly {
        +Assembly Assembly
        +string Location
        +string Hash
        +LoadedMelons: ReadOnlyCollection~MelonBase~
        +LoadMelons()
        +UnregisterMelons()
    }
    
    class MelonBase {
        +MelonAssembly MelonAssembly
        +MelonInfoAttribute Info
        +int Priority
        +HarmonyInstance: HarmonyLib.Harmony
        +LoggerInstance: MelonLogger.Instance
        +Register()
        +Unregister()
        +OnInitializeMelon()
        +OnDeinitializeMelon()
    }
    
    class MelonPlugin {
        +OnPreModsLoaded()
        +OnApplicationStarted()
    }
    
    class MelonMod {
        +OnUpdate()
        +OnLateUpdate()
        +OnGUI()
        +OnSceneWasLoaded()
        +OnSceneWasInitialized()
        +OnSceneWasUnloaded()
        +OnFixedUpdate()
    }
    
    MelonBase <|-- MelonPlugin
    MelonBase <|-- MelonMod
    MelonAssembly "1" -- "*" MelonBase: contains
```

Sources:
- [MelonLoader/Melons/MelonAssembly.cs:16-311]()
- [MelonLoader/Melons/MelonBase.cs:14-685]()

### Mod Loading Process

MelonLoader follows a specific process to load mods in the correct order:

```mermaid
flowchart TD
    A["Core.Initialize()"] --> B["MelonFolderHandler.ScanForFolders()"]
    B --> C["Load UserLibs"]
    C --> D["Load Plugins"]
    D --> E["PreInitialization Events"]
    E --> F["Load Mods"]
    F --> G["Setup Support Module"]
    G --> H["Application Start Events"]
    
    subgraph "For Each Melon Assembly"
        I["MelonAssembly.LoadMelons()"] --> J["Extract Melon attributes"]
        J --> K["Create Melon instances"]
        K --> L["MelonBase.Register()"]
        L --> M["Compatibility checks"]
        M --> N["OnEarlyInitializeMelon()"]
        N --> O["Subscribe to events"]
    end
    
    F -.-> I
```

Sources:
- [MelonLoader/Core.cs:26-164]()
- [MelonLoader/Melons/MelonFolderHandler.cs:9-189]()
- [MelonLoader/Melons/MelonBase.cs:372-436]()

## Events System

MelonLoader uses an event system to notify mods about different stages in the game lifecycle:

```mermaid
classDiagram
    class MelonEventBase~T~ {
        +Subscribe(T action, int priority, bool unsubOnFirstInvocation)
        +Unsubscribe(T action)
        +Invoke()
        -List~MelonAction~ _actions
    }
    
    class MelonEvent {
        +Subscribe(Action action, int priority, bool unsubOnFirstInvocation)
        +Unsubscribe(Action action)
        +Invoke()
    }
    
    class MelonEvents {
        +OnPreInitialization: MelonEvent
        +OnApplicationStart: MelonEvent
        +OnApplicationLateStart: MelonEvent
        +OnSceneWasLoaded: MelonEvent~int~
        +OnSceneWasInitialized: MelonEvent~int~
        +OnSceneWasUnloaded: MelonEvent~int~
        +OnUpdate: MelonEvent
        +OnLateUpdate: MelonEvent
        +OnGUI: MelonEvent
        +OnApplicationQuit: MelonEvent
    }
    
    MelonEventBase~T~ <|-- MelonEvent
    MelonEvents -- MelonEvent : contains
```

The event system allows mods to hook into various parts of the game's lifecycle, from initialization to scene loading to regular update loops.

Sources:
- [MelonLoader/Melons/MelonBase.cs:18-29]()
- [MelonLoader/Melons/MelonBase.cs:462-504]()

## Platform Support

MelonLoader supports both Mono and IL2Cpp Unity backends through specialized support modules:

```mermaid
flowchart TD
    subgraph "Platform Support"
        A["MelonLoader Core"] --> B{"Game Type?"}
        B -->|"Mono"| C["Mono Support Module"]
        B -->|"IL2Cpp"| D["IL2Cpp Support Module"]
        
        D --> E["IL2Cpp Assembly Generator"]
        E --> F["Cpp2IL"]
        E --> G["IL2CppInterop"]
        
        C --> H["Unity Mono Interface"]
        D --> I["Unity IL2Cpp Interface"]
    end
    
    J["Unity Game"] --- B
```

### IL2Cpp Support

For IL2Cpp games, MelonLoader includes a sophisticated assembly generation system:

```mermaid
flowchart TD
    A["IL2CppAssemblyGenerator.Run()"] --> B{"Check if regeneration needed"}
    B -->|"No changes"| C["Skip generation"]
    B -->|"Changes detected"| D["Setup packages"]
    
    D --> E["Setup Cpp2IL"]
    D --> F["Setup IL2CppInterop"]
    D --> G["Setup UnityDependencies"]
    D --> H["Setup DeobfuscationMap"]
    
    E & F & G & H --> I["Execute Cpp2IL"]
    I --> J["Execute IL2CppInterop"]
    J --> K["Move generated assemblies"]
    K --> L["Update configuration"]
```

This process creates C# representations of the game's code, enabling mod development despite IL2Cpp's optimization.

Sources:
- [Dependencies/SupportModules/Mono/Mono.csproj:1-23]()
- [Dependencies/SupportModules/Il2Cpp/Il2Cpp.csproj:1-46]()
- [Dependencies/Il2CppAssemblyGenerator/Il2CppAssemblyGenerator.csproj:1-21]()

## Compatibility Layers

MelonLoader includes a compatibility layer system to handle differences between games and Unity versions:

```mermaid
flowchart LR
    A["MelonLoader Core"] --> B["MelonCompatibilityLayer"]
    B --> C{"Game Analysis"}
    
    C --> D["Game Name"]
    C --> E["Game Developer"]
    C --> F["Unity Version"]
    C --> G["Backend Type"]
    
    D & E & F & G --> H["Identify Compatible Layers"]
    
    H --> I["Load Compatibility Modules"]
    
    I --> J["Game-specific fixes"]
    I --> K["Unity version fixes"]
    I --> L["Platform-specific fixes"]
```

These layers allow MelonLoader to work with different games and handle specific quirks or requirements. For example, the Demeo compatibility layer provides specific support for the VR game Demeo.

Sources:
- [Dependencies/CompatibilityLayers/Demeo/Demeo.csproj:1-14]()

## Utility Systems

### Logger System

MelonLoader includes a robust logging system to help with debugging and information display:

```mermaid
classDiagram
    class MelonLogger {
        +DefaultMelonColor: Color
        +DefaultTextColor: Color
        +Msg(string txt)
        +Warning(string txt)
        +Error(string txt)
        +Error(string txt, Exception ex)
    }
    
    class Instance {
        +string Name
        +Color DrawingColor
        +Msg(string txt)
        +Warning(string txt)
        +Error(string txt)
    }
    
    MelonLogger --> Instance : creates
```

Each melon gets its own logger instance with customizable colors for easy identification in the console output.

Sources:
- [MelonLoader/Utils/MelonLogger.cs:9-350]()

### Preferences System

The preferences system allows mods to save and load settings:

```mermaid
graph TD
    A["MelonPreferences"] --> B["MelonPreferences_Category"]
    B --> C["MelonPreferences_Entry"]
    
    subgraph "File Management"
        D["File.cs"]
        E["IO/Watcher.cs"]
        F["TomlMapper.cs"]
    end
    
    A --- D
    D --- E
    D --- F
    
    C --- G["ValueValidator"]
    G --- H["ValueRange"]
```

Preferences are stored in TOML files, managed by the Tomlet library, allowing mods to easily persist settings between game sessions.

## Start Screen

MelonLoader includes a customizable start screen that displays when generating assemblies or loading mods:

```mermaid
graph TD
    A["MelonStartScreen"] --> B["Custom UI Elements"]
    A --> C["Animation System"]
    A --> D["Theme Support"]
    
    B --> E["Progress Bar"]
    B --> F["Logo Display"]
    B --> G["Version Text"]
    
    D --> H["Theme Selection"]
    D --> I["Custom Images"]
```

Sources:
- [Dependencies/MelonStartScreen/MelonStartScreen.csproj:1-24]()

## Integration with Unity

MelonLoader integrates with Unity through support modules that provide callbacks for various Unity events:

```mermaid
sequenceDiagram
    participant U as "Unity Game"
    participant S as "Support Module"
    participant M as "MelonEvents"
    participant P as "Plugins/Mods"
    
    U->>S: Start game
    S->>M: OnApplicationStart
    M->>P: Notify mods
    
    U->>S: Load scene
    S->>M: OnSceneWasLoaded
    M->>P: Notify mods
    
    U->>S: Initialize scene
    S->>M: OnSceneWasInitialized
    M->>P: Notify mods
    
    U->>S: Update frame
    S->>M: OnUpdate
    M->>P: Notify mods
    
    U->>S: Late update
    S->>M: OnLateUpdate
    M->>P: Notify mods
    
    U->>S: Fixed update
    S->>M: OnFixedUpdate
    M->>P: Notify mods
    
    U->>S: OnGUI
    S->>M: OnGUI
    M->>P: Notify mods
    
    U->>S: Unload scene
    S->>M: OnSceneWasUnloaded
    M->>P: Notify mods
    
    U->>S: Quit application
    S->>M: OnApplicationQuit
    M->>P: Notify mods
```

This integration allows mods to hook into the game's lifecycle and respond to various events.

## Summary

MelonLoader's architecture is designed to be modular and flexible, with separate components handling different aspects of the mod loading process. The core manages initialization and coordination, while support modules handle platform-specific functionality. The mod system, based around MelonBase, MelonPlugin, and MelonMod classes, provides a structured way for mods to interact with the game. Events and compatibility layers ensure that mods work across a wide range of Unity games and versions.

Understanding this architecture is essential for both mod developers and those looking to contribute to MelonLoader itself.

---

# Page: Bootstrap Process

# Bootstrap Process

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [MelonLoader.Bootstrap/Proxy/Exports/D3D8Exports.cs](MelonLoader.Bootstrap/Proxy/Exports/D3D8Exports.cs)
- [MelonLoader.Bootstrap/Proxy/Exports/DInput8Exports.cs](MelonLoader.Bootstrap/Proxy/Exports/DInput8Exports.cs)
- [MelonLoader.Bootstrap/Proxy/Exports/DInputExports.cs](MelonLoader.Bootstrap/Proxy/Exports/DInputExports.cs)
- [MelonLoader.Bootstrap/Proxy/Exports/DSoundExports.cs](MelonLoader.Bootstrap/Proxy/Exports/DSoundExports.cs)
- [MelonLoader.Bootstrap/Proxy/Exports/SharedExports.cs](MelonLoader.Bootstrap/Proxy/Exports/SharedExports.cs)
- [MelonLoader.Bootstrap/Proxy/Exports/VersionExports.cs](MelonLoader.Bootstrap/Proxy/Exports/VersionExports.cs)
- [MelonLoader.Bootstrap/Proxy/Exports/WinMMExports.cs](MelonLoader.Bootstrap/Proxy/Exports/WinMMExports.cs)
- [MelonLoader.Bootstrap/Proxy/ProxyResolver.cs](MelonLoader.Bootstrap/Proxy/ProxyResolver.cs)
- [MelonLoader/Properties/BuildInfo.cs](MelonLoader/Properties/BuildInfo.cs)

</details>



## Overview

This page documents how MelonLoader initializes itself by bootstrapping into Unity games. The bootstrap process is the critical first phase where MelonLoader injects itself into a game process, establishes necessary hooks, and prepares the environment for loading mods and plugins.

For information about the core systems that are initialized after bootstrapping, see [Core Systems](#2.2).

## Bootstrap Architecture

MelonLoader uses a proxy DLL injection technique to bootstrap itself into Unity games. This approach intercepts calls to common Windows DLLs that games depend on, allowing MelonLoader to load itself alongside the game.

```mermaid
flowchart TD
    A["Game Executable"] --> B["Proxy DLL"]
    B --> C["ProxyResolver.Init()"]
    C --> D["Original DLL Loading"]
    C --> E["Export Function Mapping"]
    C --> F["MelonLoader Initialization"]
    
    D --> G["Load from Local Path"]
    D --> H["Load from System Path"]
    
    E --> I["Map Shared Exports"]
    E --> J["Map Specific DLL Exports"]
    
    F --> K["CoreCLR Initialization"]
    K --> L["MelonLoader Core Component"]
```

Sources: [MelonLoader.Bootstrap/Proxy/ProxyResolver.cs:14-37]()

## Proxy DLL Mechanism

MelonLoader replaces common Windows DLLs with its own proxy versions. When a game attempts to load one of these DLLs, Windows loads MelonLoader's proxy instead. The proxy then loads the original DLL and forwards all function calls while bootstrapping MelonLoader.

### Supported Proxy DLLs

MelonLoader can masquerade as various Windows DLLs to ensure compatibility with different games.

| Proxy DLL | Purpose | Exports File |
|-----------|---------|--------------|
| version.dll | Windows version information API | VersionExports.cs |
| winmm.dll | Windows multimedia API | WinMMExports.cs |
| dinput8.dll | DirectInput 8 interface | DInput8Exports.cs |
| dinput.dll | DirectInput interface | DInputExports.cs |
| dsound.dll | DirectSound interface | DSoundExports.cs |
| d3d8.dll | Direct3D 8 interface | D3D8Exports.cs |

Sources: 
- [MelonLoader.Bootstrap/Proxy/Exports/VersionExports.cs:1-43]()
- [MelonLoader.Bootstrap/Proxy/Exports/WinMMExports.cs:1-370]()
- [MelonLoader.Bootstrap/Proxy/Exports/DInput8Exports.cs:1-12]()
- [MelonLoader.Bootstrap/Proxy/Exports/DInputExports.cs:1-16]()
- [MelonLoader.Bootstrap/Proxy/Exports/DSoundExports.cs:1-28]()
- [MelonLoader.Bootstrap/Proxy/Exports/D3D8Exports.cs:1-18]()

## Proxy DLL Resolution Process

When a proxy DLL is loaded, it follows a specific resolution process to bootstrap MelonLoader while maintaining game functionality.

```mermaid
sequenceDiagram
    participant "Game Process" as Game
    participant "Proxy DLL" as Proxy
    participant "ProxyResolver" as Resolver
    participant "Original DLL" as Original
    participant "MelonLoader" as ML

    Game->>Proxy: Load DLL (e.g., version.dll)
    activate Proxy
    Proxy->>Resolver: Init(ourHandle)
    activate Resolver
    
    Resolver->>Resolver: Determine proxy type from filename
    
    Resolver->>Resolver: Look for original DLL with "_original" suffix
    alt Original found locally
        Resolver->>Original: Load from "[basePath]/[dllName]_original.dll"
    else Original not found locally
        Resolver->>Original: Load from System directory
    end
    
    Resolver->>Resolver: Create exports for all proxy functions
    Resolver->>Resolver: Patch memory to redirect calls
    
    Resolver->>ML: Initialize MelonLoader
    deactivate Resolver
    
    Proxy->>Game: Return success
    deactivate Proxy
    
    Game->>Proxy: Call DLL function
    Proxy->>Original: Redirect to original implementation
    Original->>Proxy: Return result
    Proxy->>Game: Return result
```

Sources: [MelonLoader.Bootstrap/Proxy/ProxyResolver.cs:14-96]()

## Function Export Mapping

A crucial part of the bootstrap process is mapping function exports from the proxy DLL to the original DLL. This ensures that all game calls to the DLL functions are correctly forwarded.

```mermaid
flowchart TD
    A["CreateExport Method"] --> B["Get export name by\nremoving 'Impl' prefix"]
    B --> C{"Export exists in\nboth DLLs?"}
    C -->|"Yes"| D["Generate jump shellcode\nto original function"]
    C -->|"No"| E["Skip export mapping"]
    D --> F["Set memory permissions\n(VirtualProtect)"]
    F --> G["Write jump shellcode\nto our export"]
    G --> H["Restore memory permissions"]
```

Sources: [MelonLoader.Bootstrap/Proxy/ProxyResolver.cs:70-95]()

## Assembly Jump Generation

MelonLoader uses platform-specific assembly code to redirect function calls from the proxy DLL to the original DLL.

### x64 Architecture
For 64-bit systems, the code creates a jump using the `r11` register:
1. Move the target address into `r11`
2. Jump to the address in `r11`

### x86 Architecture
For 32-bit systems, the code creates a jump using the `eax` register:
1. Move the target address into `eax`
2. Jump to the address in `eax`

Sources: [MelonLoader.Bootstrap/Proxy/ProxyResolver.cs:97-129]()

## Original DLL Loading Strategy

MelonLoader attempts to load the original DLL using two strategies in sequence:

1. **Local Copy Search**: First, it looks for a copy of the original DLL in the same directory as the proxy DLL but with an "_original" suffix (e.g., "version_original.dll").
2. **System Directory Search**: If the local copy is not found, it falls back to loading the DLL from the system directory (e.g., C:\Windows\System32).

This approach ensures that MelonLoader can work with both custom DLL setups and standard system libraries.

Sources: [MelonLoader.Bootstrap/Proxy/ProxyResolver.cs:39-68]()

## Post-Bootstrap Initialization

After the proxy DLL has successfully loaded and set up the function export mapping, MelonLoader continues with its initialization process:

1. CoreCLR runtime initialization
2. MelonLoader core component loading
3. Assembly resolution system setup
4. Support module initialization (Mono or IL2CPP)
5. Plugin and mod loading

This leads into the main MelonLoader architecture and core systems covered in other sections of the documentation.

Sources: [MelonLoader/Properties/BuildInfo.cs:5-25]()

---

# Page: Core Systems

# Core Systems

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [Dependencies/CompatibilityLayers/Demeo/Demeo.csproj](Dependencies/CompatibilityLayers/Demeo/Demeo.csproj)
- [Dependencies/Il2CppAssemblyGenerator/Il2CppAssemblyGenerator.csproj](Dependencies/Il2CppAssemblyGenerator/Il2CppAssemblyGenerator.csproj)
- [Dependencies/MelonStartScreen/MelonStartScreen.csproj](Dependencies/MelonStartScreen/MelonStartScreen.csproj)
- [Dependencies/SupportModules/Il2Cpp/Il2Cpp.csproj](Dependencies/SupportModules/Il2Cpp/Il2Cpp.csproj)
- [Dependencies/SupportModules/Mono/Mono.csproj](Dependencies/SupportModules/Mono/Mono.csproj)
- [MelonLoader/Attributes/MelonAdditionalCreditsAttribute.cs](MelonLoader/Attributes/MelonAdditionalCreditsAttribute.cs)
- [MelonLoader/Core.cs](MelonLoader/Core.cs)
- [MelonLoader/InternalUtils/BootstrapInterop.cs](MelonLoader/InternalUtils/BootstrapInterop.cs)
- [MelonLoader/MelonLoader.csproj](MelonLoader/MelonLoader.csproj)
- [MelonLoader/Melons/MelonAssembly.cs](MelonLoader/Melons/MelonAssembly.cs)
- [MelonLoader/Melons/MelonBase.cs](MelonLoader/Melons/MelonBase.cs)
- [MelonLoader/Melons/MelonFolderHandler.cs](MelonLoader/Melons/MelonFolderHandler.cs)
- [MelonLoader/Melons/MelonHandler.cs](MelonLoader/Melons/MelonHandler.cs)
- [MelonLoader/Melons/MelonPreprocessor.cs](MelonLoader/Melons/MelonPreprocessor.cs)
- [MelonLoader/Utils/MelonLogger.cs](MelonLoader/Utils/MelonLogger.cs)

</details>



## Purpose and Scope

This document details the foundational systems that power MelonLoader, forming the backbone of the mod loader's architecture. These core systems are responsible for initialization, assembly management, mod loading, and interoperability with different Unity game backends.

For information about how MelonLoader bootstraps and injects itself into Unity games, see [Bootstrap Process](#2.1). To learn about creating mods, see [Creating Mods](#3.1).

## System Architecture Overview

MelonLoader's core systems work together to create a robust modding framework that supports both Mono and IL2CPP Unity games across different platforms.

```mermaid
graph TD
    subgraph "Core Initialization"
        A["BootstrapInterop"] --> B["Core.Initialize"]
        B --> C["Core.Start"]
    end
    
    subgraph "Melon Management"
        D["MelonAssembly"] --> E["MelonBase"]
        E --> F["MelonPlugin"]
        E --> G["MelonMod"]
    end
    
    subgraph "Directory Structure"
        H["MelonFolderHandler"] --> I["UserLibs Loading"]
        H --> J["Plugins Loading"]
        H --> K["Mods Loading"]
    end
    
    subgraph "Support Systems"
        L["MelonLogger"] --> M["Console Output"]
        N["SupportModule"] --> O["Platform-Specific Support"]
    end
    
    B --> D
    B --> H
    B --> L
    C --> N
```

Sources: [MelonLoader/Core.cs](), [MelonLoader/InternalUtils/BootstrapInterop.cs]()

## Initialization Process

The initialization process sets up the MelonLoader environment, loads necessary components, and prepares for mod execution.

```mermaid
sequenceDiagram
    participant Bootstrap as "Native Bootstrap"
    participant Interop as "BootstrapInterop"
    participant Core as "Core"
    participant Folders as "MelonFolderHandler"
    participant Support as "SupportModule"
    
    Bootstrap->>Interop: Initialize(bootstrapHandle)
    Interop->>Core: Initialize()
    Core->>Core: Load Configuration
    Core->>Core: Setup Fixes & Patches
    Core->>Core: Initialize HarmonyInstance
    Core->>Core: MelonCompatibilityLayer.LoadModules()
    Core->>Folders: ScanForFolders()
    Core->>Folders: LoadMelons(UserLibs)
    Core->>Folders: LoadMelons(Plugins)
    Bootstrap->>Interop: Start()
    Interop->>Core: Start()
    Core->>Folders: LoadMelons(Mods)
    Core->>Support: Setup()
    Core->>Core: Fire ApplicationStart event
```

### Core Initialization

The `Core` class serves as the central component that manages MelonLoader's initialization and operation. Its `Initialize` method performs critical setup tasks:

1. Load configuration and launch options
2. Set up platform-specific behaviors (e.g., Wine/Proton compatibility)
3. Install necessary fixes and patches
4. Initialize the assembly resolver
5. Set up the HarmonyX instance for patching
6. Load compatibility layers
7. Scan for and load UserLibs and Plugins

Key sections of this process include:

```csharp
internal static int Initialize()
{
    // Load configuration
    var config = new LoaderConfig();
    BootstrapInterop.Library.GetLoaderConfig(ref config);
    LoaderConfig.Current = config;

    MelonLaunchOptions.Load();

    // Setup platform checks
    MelonUtils.SetupWineCheck();
    if (MelonUtils.IsUnderWineOrSteamProton())
        Pastel.ConsoleExtensions.Disable();

    // Install fixes
    Fixes.UnhandledException.Install(AppDomain.CurrentDomain);
    
    // Initialize core systems
    MelonAssemblyResolver.Setup();
    
    // Load components
    HarmonyInstance = new HarmonyLib.Harmony(BuildInfo.Name);
    MelonPreferences.Load();
    MelonCompatibilityLayer.LoadModules();
    
    // Scan and load directories
    MelonFolderHandler.ScanForFolders();
    MelonFolderHandler.LoadMelons(MelonFolderHandler.eScanType.UserLibs);
    MelonFolderHandler.LoadMelons(MelonFolderHandler.eScanType.Plugins);
    
    // Fire pre-initialization events
    MelonEvents.MelonHarmonyEarlyInit.Invoke();
    MelonEvents.OnPreInitialization.Invoke();

    return 0;
}
```

Sources: [MelonLoader/Core.cs:26-126]()

### Support Module Setup

After core initialization and loading mods, MelonLoader sets up the appropriate Support Module based on the game's Unity backend (Mono or IL2CPP). This process is handled in the `Core.Start()` method:

```csharp
internal static bool Start()
{
    MelonEvents.OnApplicationEarlyStart.Invoke();
    MelonStartScreen.LoadAndRun(PreSetup);

    MelonEvents.OnPreModsLoaded.Invoke();
    MelonFolderHandler.LoadMelons(MelonFolderHandler.eScanType.Mods);

    MelonEvents.OnPreSupportModule.Invoke();
    if (!SupportModule.Setup())
        return false;

    // Additional setup for IL2CPP games
    #if NET6_0_OR_GREATER
    RegisterTypeInIl2Cpp.SetReady();
    RegisterTypeInIl2CppWithInterfaces.SetReady();
    #endif

    MelonEvents.MelonHarmonyInit.Invoke();
    MelonEvents.OnApplicationStart.Invoke();

    return true;
}
```

Sources: [MelonLoader/Core.cs:138-164](), [Dependencies/SupportModules/Mono/Mono.csproj](), [Dependencies/SupportModules/Il2Cpp/Il2Cpp.csproj]()

## Melon Management System

At the heart of MelonLoader is the melon management system, which handles loading, registering, and executing mods and plugins.

```mermaid
classDiagram
    class MelonAssembly {
        +Assembly Assembly
        +string Location
        +string Hash
        +LoadedMelons ReadOnlyCollection~MelonBase~
        +LoadMelons()
        +UnregisterMelons()
    }
    
    class MelonBase {
        +MelonAssembly MelonAssembly
        +MelonInfoAttribute Info
        +int Priority
        +Color ConsoleColor
        +string ID
        +Register()
        +Unregister()
        +OnInitializeMelon()
        +OnLateInitializeMelon()
    }
    
    class MelonPlugin {
        +OnPreModsLoaded()
    }
    
    class MelonMod {
        +OnUpdate()
        +OnGUI()
        +OnSceneWasLoaded()
    }
    
    MelonBase <|-- MelonPlugin
    MelonBase <|-- MelonMod
    MelonAssembly "1" --o "many" MelonBase
```

### MelonAssembly System

The `MelonAssembly` class represents a loaded assembly that contains one or more mods or plugins. Its primary responsibilities include:

1. Loading assemblies from files or memory
2. Extracting and initializing melons from assemblies
3. Managing the lifecycle of loaded melons
4. Computing and verifying assembly hashes

Key methods include:

```csharp
public static MelonAssembly LoadMelonAssembly(string path, bool loadMelons = true)
{
    // Validation and full path resolution
    path = Path.GetFullPath(path);
    
    try {
        // Load the assembly
        var assembly = Assembly.LoadFrom(path);
        return LoadMelonAssembly(path, assembly, loadMelons);
    }
    catch (Exception ex) {
        MelonLogger.Error($"Failed to load Melon Assembly from '{path}':\n{ex}");
        return null;
    }
}

public void LoadMelons()
{
    if (melonsLoaded)
        return;

    melonsLoaded = true;
    
    // Extract melons from the assembly
    var info = MelonUtils.PullAttributeFromAssembly<MelonInfoAttribute>(Assembly);
    if (info != null && info.SystemType != null && info.SystemType.IsSubclassOf(typeof(MelonBase)))
    {
        // Create melon instance
        MelonBase melon = (MelonBase)Activator.CreateInstance(info.SystemType);
        
        // Extract and set attributes
        var priorityAttr = MelonUtils.PullAttributeFromAssembly<MelonPriorityAttribute>(Assembly);
        var colorAttr = MelonUtils.PullAttributeFromAssembly<MelonColorAttribute>(Assembly);
        // ... more attribute extraction ...
        
        // Configure the melon
        melon.Info = info;
        melon.MelonAssembly = this;
        melon.Priority = priorityAttr?.Priority ?? 0;
        // ... more configuration ...
        
        loadedMelons.Add(melon);
    }
}
```

Sources: [MelonLoader/Melons/MelonAssembly.cs:71-125](), [MelonLoader/Melons/MelonAssembly.cs:216-307]()

### MelonBase System

`MelonBase` is the abstract base class for both plugins and mods. It defines their shared functionality:

1. Storing metadata (name, author, version, etc.)
2. Handling registration and initialization
3. Providing lifecycle methods
4. Managing compatibility checks

The registration process binds a melon to the game's lifecycle:

```csharp
public bool Register()
{
    if (Registered)
        return false;

    // Check for duplicate melons
    if (FindMelon(Info.Name, Info.Author) != null)
    {
        MelonLogger.Warning($"Failed to register {MelonTypeName} '{MelonAssembly.Location}': A Melon with the same Name and Author is already registered!");
        return false;
    }

    // Check compatibility
    var comp = FindIncompatiblitiesFromContext();
    if (comp.Length != 0)
    {
        PrintIncompatibilities(comp, this);
        return false;
    }

    // Initialize logger and harmony instances
    LoggerInstance ??= new MelonLogger.Instance(string.IsNullOrEmpty(ID) ? Info.Name : $"{ID}:{Info.Name}", ConsoleColor);
    HarmonyInstance ??= new HarmonyLib.Harmony($"{MelonAssembly.Assembly.FullName}:{Info.Name}");

    Registered = true;
    RegisterCallbacks();

    // Early initialization
    try
    {
        OnEarlyInitializeMelon();
    }
    catch (Exception ex)
    {
        MelonLogger.Error($"Failed to register {MelonTypeName} '{MelonAssembly.Location}': Melon failed to initialize!");
        MelonLogger.Error(ex.ToString());
        Registered = false;
        return false;
    }

    // Complete registration
    _registeredMelons.Add(this);
    PrintLoadInfo();
    OnRegister.Invoke();
    OnMelonRegistered.Invoke(this);

    // Subscribe to lifecycle events
    MelonEvents.OnApplicationStart.Subscribe(LoaderInitialized, Priority, true);
    MelonEvents.OnApplicationLateStart.Subscribe(OnLateInitializeMelon, Priority, true);

    return true;
}
```

Sources: [MelonLoader/Melons/MelonBase.cs:376-435]()

### Melon Lifecycle

Melons follow a defined lifecycle managed by MelonLoader:

```mermaid
stateDiagram-v2
    [*] --> Discovered: MelonFolderHandler.ScanForFolders
    Discovered --> Loaded: MelonAssembly.LoadMelons
    Loaded --> Registered: MelonBase.Register
    Registered --> EarlyInitialized: OnEarlyInitializeMelon
    EarlyInitialized --> Initialized: OnInitializeMelon
    Initialized --> LateInitialized: OnLateInitializeMelon
    LateInitialized --> Running: Runtime callbacks
    Running --> Unregistered: Unregister
    Unregistered --> [*]
```

This lifecycle ensures that:
1. Melons are discovered and loaded in the correct order
2. Initialization happens at appropriate times in the game startup sequence
3. Runtime callbacks are delivered to registered melons
4. Melons are properly unregistered during shutdown

Sources: [MelonLoader/Melons/MelonBase.cs:198-273](), [MelonLoader/Melons/MelonBase.cs:376-435]()

## Directory Structure and Loading

MelonLoader uses a hierarchical directory structure to organize and load mods, plugins, and libraries.

```mermaid
graph TD
    subgraph "MelonLoader Directory Structure"
        A["MelonLoader/"] --> B["Mods/"]
        A --> C["Plugins/"]
        A --> D["UserLibs/"]
        B --> B1["*.dll (Mod Assemblies)"]
        C --> C1["*.dll (Plugin Assemblies)"]
        D --> D1["*.dll (Library Assemblies)"]
        B --> B2["ModFolder/"]
        B2 --> B3["manifest.json"]
        B2 --> B4["Mods/"]
        B2 --> B5["Plugins/"]
        B2 --> B6["UserLibs/"]
        B4 --> B7["*.dll (Nested Mod Assemblies)"]
        B5 --> B8["*.dll (Nested Plugin Assemblies)"]
        B6 --> B9["*.dll (Nested Library Assemblies)"]
    end
```

### Directory Hierarchy

MelonLoader organizes files into three main directories:

| Directory | Purpose | Loading Order |
|-----------|---------|---------------|
| UserLibs  | Contains library assemblies used by mods and plugins | First |
| Plugins   | Contains plugin assemblies that provide services or extend MelonLoader | Second |
| Mods      | Contains mod assemblies that modify game content | Last |

Each of these directories can contain subfolders with their own `manifest.json` file, allowing for a nested structure where mods can include their own plugins, mods, and libraries.

Sources: [MelonLoader/Melons/MelonFolderHandler.cs:26-45]()

### MelonFolderHandler

The `MelonFolderHandler` class is responsible for:

1. Scanning directories for melons and libraries
2. Organizing folders into categories
3. Loading melons in the correct order

Directory scanning is performed recursively:

```csharp
internal static void ScanForFolders()
{
    // Add base directories
    userLibDirs.Add(MelonEnvironment.UserLibsDirectory);
    pluginDirs.Add(MelonEnvironment.PluginsDirectory);
    modDirs.Add(MelonEnvironment.ModsDirectory);

    // Recursively scan for nested directories
    ScanFolder(eScanType.UserLibs, MelonEnvironment.UserLibsDirectory, ref userLibDirs, ref pluginDirs, ref modDirs);
    ScanFolder(eScanType.Plugins, MelonEnvironment.PluginsDirectory, ref userLibDirs, ref pluginDirs, ref modDirs);
    ScanFolder(eScanType.Mods, MelonEnvironment.ModsDirectory, ref userLibDirs, ref pluginDirs, ref modDirs);

    // Add directories to resolver for assembly resolution
    foreach (string directory in userLibDirs)
    {
        MelonUtils.AddNativeDLLDirectory(directory);
        Resolver.MelonAssemblyResolver.AddSearchDirectory(directory);
    }
    // Add plugin and mod directories to resolver
    foreach (string directory in pluginDirs)
        Resolver.MelonAssemblyResolver.AddSearchDirectory(directory);
    foreach (string directory in modDirs)
        Resolver.MelonAssemblyResolver.AddSearchDirectory(directory);
}
```

Sources: [MelonLoader/Melons/MelonFolderHandler.cs:26-45]()

### Assembly Loading Process

The loading process follows these steps:

1. Scan directories for potential assemblies
2. Preprocess assemblies to prevent duplicates and ensure proper versioning
3. Load assemblies and create `MelonAssembly` instances
4. Extract melons from the assemblies
5. Register melons in dependency and priority order

```csharp
internal static void LoadMelons(eScanType type)
{
    LogStart(type);

    bool hasWroteLine = false;
    List<MelonAssembly> melonAssemblies = new();

    // Process UserLibs (dependencies)
    if (type == eScanType.UserLibs)
        MelonPreprocessor.LoadFolders(userLibDirs, false, ref hasWroteLine, ref melonAssemblies);

    // Process Plugins
    if (type == eScanType.Plugins)
    {
        MelonPreprocessor.LoadFolders(pluginDirs, true, ref hasWroteLine, ref melonAssemblies);
        List<MelonPlugin> pluginsLoaded = LoadMelons<MelonPlugin>(melonAssemblies);
        MelonBase.RegisterSorted(pluginsLoaded);
    }

    // Process Mods
    if (type == eScanType.Mods)
    {
        MelonPreprocessor.LoadFolders(modDirs, true, ref hasWroteLine, ref melonAssemblies);
        List<MelonMod> modsLoaded = LoadMelons<MelonMod>(melonAssemblies);
        MelonBase.RegisterSorted(modsLoaded);
    }

    // Log load results
    int count = (type == eScanType.UserLibs) ? melonAssemblies.Count : 
                (type == eScanType.Plugins) ? MelonPlugin.RegisteredMelons.Count :
                MelonMod.RegisteredMelons.Count;
    string typeName = (type == eScanType.UserLibs) ? "UserLib".MakePlural(count) :
                      (type == eScanType.Plugins) ? MelonPlugin.TypeName.MakePlural(count) :
                      MelonMod.TypeName.MakePlural(count);
    
    MelonLogger.Msg($"{count} {typeName} loaded.");
}
```

Sources: [MelonLoader/Melons/MelonFolderHandler.cs:47-91](), [MelonLoader/Melons/MelonPreprocessor.cs:11-93]()

## Logging System

The `MelonLogger` provides comprehensive logging capabilities for both MelonLoader internals and mods.

```mermaid
classDiagram
    class MelonLogger {
        +DefaultMelonColor: Color
        +DefaultTextColor: Color
        +Msg(string txt)
        +Warning(string txt)
        +Error(string txt)
        +MsgDirect(string txt)
    }
    
    class Instance {
        +string Name
        +Color DrawingColor
        +Msg(string txt)
        +Warning(string txt)
        +Error(string txt)
    }
    
    class MelonBase {
        +LoggerInstance: Instance
    }
    
    MelonLogger -- Instance
    MelonBase -- Instance
```

### Logger Architecture

The logging system has two main components:

1. **Static MelonLogger**: Provides global logging methods
2. **MelonLogger.Instance**: Provides melon-specific logging

Each melon gets its own logger instance that automatically prefixes messages with the melon's name and uses its designated color.

```csharp
// Static logging example
MelonLogger.Msg("This is a message from MelonLoader");

// Instance logging example (from within a melon)
LoggerInstance.Msg("This is a message from my mod");
```

Sources: [MelonLoader/Utils/MelonLogger.cs:9-237]()

### Message Formatting

The logger supports multiple message types and formatting options:

| Method | Purpose |
|--------|---------|
| `Msg()` | Standard informational messages |
| `Warning()` | Warning messages (displayed in yellow) |
| `Error()` | Error messages (displayed in red) |
| `WriteLine()` | Adds a separator line |

Messages can also be colorized:

```csharp
// Colored message examples
MelonLogger.Msg(Color.Green, "This message is green");
LoggerInstance.Msg(Color.Blue, "This message is blue");
```

Sources: [MelonLoader/Utils/MelonLogger.cs:17-81](), [MelonLoader/Utils/MelonLogger.cs:160-237]()

### Log Callbacks

The logging system provides callbacks that allow other components to receive and process log messages:

```csharp
// Subscribe to message callbacks
MelonLogger.MsgDrawingCallbackHandler += (melonColor, txtColor, melonName, message) => {
    // Process message
};

// Subscribe to warning callbacks
MelonLogger.WarningCallbackHandler += (melonName, message) => {
    // Process warning
};

// Subscribe to error callbacks
MelonLogger.ErrorCallbackHandler += (melonName, message) => {
    // Process error
};
```

Sources: [MelonLoader/Utils/MelonLogger.cs:141-158]()

## Support Modules

MelonLoader uses Support Modules to handle the differences between Unity backends.

```mermaid
graph TD
    subgraph "Unity Backend Support"
        A["SupportModule"] --> B["Mono Support Module"]
        A --> C["IL2CPP Support Module"]
        C --> D["IL2CPP Assembly Generator"]
    end
    
    subgraph "Platform-Specific Support"
        E["Platform Detection"] --> F["Windows Support"]
        E --> G["Linux Support"]
    end
    
    subgraph "Compatibility Layers"
        H["MelonCompatibilityLayer"] --> I["Game-Specific Layers"]
        H --> J["Unity Version Compatibility"]
    end
```

### Unity Backend Adaptation

MelonLoader supports both major Unity backends:

| Backend | Support Method | Implementation |
|---------|-----------------|----------------|
| Mono | Direct interop with managed code | Mono Support Module |
| IL2CPP | Generated C# representations of native code | IL2CPP Support Module + Assembly Generator |

The appropriate module is loaded based on the detected game type:

```csharp
// From Core.Start()
if (!SupportModule.Setup())
    return false;
```

Sources: [Dependencies/SupportModules/Mono/Mono.csproj](), [Dependencies/SupportModules/Il2Cpp/Il2Cpp.csproj](), [Dependencies/Il2CppAssemblyGenerator/Il2CppAssemblyGenerator.csproj]()

### IL2CPP Assembly Generation

For IL2CPP games, MelonLoader generates C# assemblies that interface with the native IL2CPP code. This process:

1. Analyzes the game's IL2CPP libraries
2. Generates type definitions based on IL2CPP metadata
3. Creates interop layers between managed and native code
4. Provides hook points for Harmony patching

This generation process is executed during the `PreSetup` phase before mods are loaded:

```csharp
private static int PreSetup()
{
#if NET6_0_OR_GREATER
    if (_success)
        _success = Il2CppAssemblyGenerator.Run();
#endif
    return _success ? 0 : 1;
}
```

Sources: [MelonLoader/Core.cs:128-136](), [Dependencies/Il2CppAssemblyGenerator/Il2CppAssemblyGenerator.csproj]()

### Compatibility Layers

MelonLoader uses Compatibility Layers to handle game-specific quirks and requirements:

```csharp
// From Core.Initialize()
MelonCompatibilityLayer.LoadModules();
```

These layers can:
1. Patch game-specific issues
2. Provide specialized APIs for certain games
3. Enable compatibility with older Unity versions
4. Support specific platforms

Sources: [Dependencies/CompatibilityLayers/Demeo/Demeo.csproj](), [MelonLoader/Core.cs:114]()

## Conclusion

MelonLoader's core systems form a robust foundation for mod loading across diverse Unity games. By understanding these systems, mod developers can leverage the framework effectively and create mods that work reliably across different game targets.

For information about creating mods using these core systems, see [Creating Mods](#3.1) and [Events System](#3.2).

---

# Page: Plugin & Mod System

# Plugin & Mod System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [MelonLoader/Attributes/MelonAdditionalCreditsAttribute.cs](MelonLoader/Attributes/MelonAdditionalCreditsAttribute.cs)
- [MelonLoader/Core.cs](MelonLoader/Core.cs)
- [MelonLoader/InternalUtils/BootstrapInterop.cs](MelonLoader/InternalUtils/BootstrapInterop.cs)
- [MelonLoader/MelonEvents.cs](MelonLoader/MelonEvents.cs)
- [MelonLoader/Melons/Events/MelonAction.cs](MelonLoader/Melons/Events/MelonAction.cs)
- [MelonLoader/Melons/Events/MelonEvent.cs](MelonLoader/Melons/Events/MelonEvent.cs)
- [MelonLoader/Melons/Melon.cs](MelonLoader/Melons/Melon.cs)
- [MelonLoader/Melons/MelonAssembly.cs](MelonLoader/Melons/MelonAssembly.cs)
- [MelonLoader/Melons/MelonBase.cs](MelonLoader/Melons/MelonBase.cs)
- [MelonLoader/Melons/MelonFolderHandler.cs](MelonLoader/Melons/MelonFolderHandler.cs)
- [MelonLoader/Melons/MelonHandler.cs](MelonLoader/Melons/MelonHandler.cs)
- [MelonLoader/Melons/MelonMod.cs](MelonLoader/Melons/MelonMod.cs)
- [MelonLoader/Melons/MelonPlugin.cs](MelonLoader/Melons/MelonPlugin.cs)
- [MelonLoader/Melons/MelonPreprocessor.cs](MelonLoader/Melons/MelonPreprocessor.cs)
- [MelonLoader/Melons/MelonTypeBase.cs](MelonLoader/Melons/MelonTypeBase.cs)
- [MelonLoader/Utils/MelonLogger.cs](MelonLoader/Utils/MelonLogger.cs)

</details>



## Introduction

The Plugin & Mod System is the core of MelonLoader's extensibility architecture, providing a structured way to load and manage user-created code that extends or modifies Unity games. This system distinguishes between two primary types of extensions:

- **Plugins**: Load early in the bootstrap process and can extend MelonLoader's functionality
- **Mods**: Load after plugins and focus on modifying game content and behavior

This page explains the architecture, loading process, lifecycle, and integration points of MelonLoader's Plugin & Mod system. For information on how to create your own mods, see [Creating Mods](#3.1). For details on the events system that mods can hook into, see [Events System](#3.2).

## Architecture Overview

MelonLoader uses a hierarchical class structure for its Plugin & Mod system, with both types deriving from a common base.

```mermaid
classDiagram
    direction TB
    
    class MelonBase {
        +Info: MelonInfoAttribute
        +MelonAssembly: MelonAssembly
        +LoggerInstance: MelonLogger.Instance
        +HarmonyInstance: Harmony
        +Register()
        +OnInitializeMelon()
        +OnDeinitializeMelon()
        +OnEarlyInitializeMelon()
        +OnLateInitializeMelon()
    }
    
    class MelonTypeBase~T~ {
        +static TypeName: string
        +static RegisteredMelons: ReadOnlyCollection~T~
    }
    
    class MelonPlugin {
        +OnPreInitialization()
        +OnApplicationEarlyStart()
        +OnPreModsLoaded()
        +OnApplicationStarted()
    }
    
    class MelonMod {
        +OnSceneWasLoaded()
        +OnSceneWasInitialized()
        +OnSceneWasUnloaded()
        +OnUpdate()
        +OnLateUpdate()
        +OnFixedUpdate()
        +OnGUI()
    }
    
    MelonBase <|-- MelonTypeBase~T~
    MelonTypeBase~T~ <|-- MelonPlugin
    MelonTypeBase~T~ <|-- MelonMod
```

Sources: [MelonLoader/Melons/MelonBase.cs:16-686](), [MelonLoader/Melons/MelonTypeBase.cs:1-43](), [MelonLoader/Melons/MelonPlugin.cs:1-103](), [MelonLoader/Melons/MelonMod.cs:1-108]()

The diagram shows the inheritance hierarchy of MelonLoader's mod system. All mods and plugins derive from `MelonBase`, which provides common functionality such as registration, lifecycle hooks, and access to utilities like logging and Harmony patching.

## Loading Process

MelonLoader loads mods and plugins in a carefully structured sequence to ensure dependencies are satisfied and components initialize in the correct order.

```mermaid
flowchart TB
    A["Core.Initialize()"] --> B["MelonFolderHandler.ScanForFolders()"]
    B --> C["Load UserLibs"]
    C --> D["Load Plugins"]
    D --> E["Start Support Module"]
    E --> F["Load Mods"]
    
    subgraph "For Each Melon Assembly"
    G["Load Assembly Definition"] --> H["Extract Melon Attributes"]
    H --> I["Create Melon Instance"]
    I --> J["Register Melon"]
    J --> K["Check Compatibility"]
    K --> L["Setup Event Subscriptions"]
    end
    
    F --> G
```

Sources: [MelonLoader/Core.cs:119-120](), [MelonLoader/Core.cs:146-147](), [MelonLoader/Melons/MelonFolderHandler.cs:11-188](), [MelonLoader/Melons/MelonAssembly.cs:163-310]()

### Folder Structure and Scanning

MelonLoader scans specific directories to identify and load mods and plugins:

1. **UserLibs Directory**: For shared libraries used by multiple mods/plugins
2. **Plugins Directory**: For plugins that need to load early
3. **Mods Directory**: For mods that modify game behavior

MelonLoader also supports nested folder structures with manifests, allowing for more complex mod packaging.

```mermaid
flowchart LR
    A["MelonEnvironment Base Directory"] --> B["UserLibs/"]
    A --> C["Plugins/"]
    A --> D["Mods/"]
    
    C --> E["Plugin1/"]
    C --> F["Plugin2.dll"]
    
    D --> G["Mod1/"]
    D --> H["Mod2.dll"]
    
    E --> I["manifest.json"]
    E --> J["Plugin1.dll"]
    
    G --> K["manifest.json"]
    G --> L["Mod1.dll"]
    G --> M["UserLibs/"]
    
    M --> N["Mod1Dependency.dll"]
```

Sources: [MelonLoader/Melons/MelonFolderHandler.cs:23-187]()

## Melon Registration and Lifecycle

When a mod or plugin is loaded, it goes through several steps from discovery to full operation.

```mermaid
sequenceDiagram
    participant ML as MelonLoader Core
    participant MA as MelonAssembly
    participant MB as MelonBase
    
    ML->>MA: LoadMelonAssembly(path)
    MA->>MA: Extract Attributes
    MA->>MB: Create Instance
    MB->>MB: Register()
    MB->>MB: OnEarlyInitializeMelon()
    MB->>ML: Add to RegisteredMelons
    
    Note over MB: After Game Initialization
    ML->>MB: OnInitializeMelon()
    
    Note over MB: After First Unity 'Start' Messages
    ML->>MB: OnLateInitializeMelon()
    
    Note over MB: During Game Operation
    ML->>MB: Various Callbacks (OnUpdate, etc.)
    
    Note over MB: Application Quit
    ML->>MB: OnDeinitializeMelon()
```

Sources: [MelonLoader/Melons/MelonBase.cs:376-435](), [MelonLoader/Melons/MelonAssembly.cs:216-307]()

### Registration Process

The registration process involves:

1. **Assembly Loading**: Loading the DLL and extracting metadata
2. **Attribute Processing**: Reading MelonLoader-specific attributes that define the mod's properties
3. **Instance Creation**: Creating an instance of the Melon class
4. **Compatibility Checking**: Verifying compatibility with the game and MelonLoader version
5. **Event Registration**: Subscribing to appropriate lifecycle events

This is handled by the `MelonBase.Register()` method [MelonLoader/Melons/MelonBase.cs:376-435]()

### Compatibility Checks

MelonLoader provides extensive compatibility checking to ensure mods work with the intended:

- Game (name and developer)
- Game version
- Process name
- Platform (Windows, Linux)
- Domain (Mono, IL2CPP)
- MelonLoader version
- MelonLoader build hash

These checks are performed during registration and can prevent incompatible mods from loading, reducing crashes and unexpected behavior.

Sources: [MelonLoader/Melons/MelonBase.cs:276-371]()

## Plugin vs. Mod: Key Differences

Plugins and mods serve different purposes and have different lifecycle events available to them.

| Aspect | MelonPlugin | MelonMod |
|--------|-------------|----------|
| **Loading Time** | Early (before mods) | After plugins and support module |
| **Primary Purpose** | Extend MelonLoader functionality | Modify game content/behavior |
| **Harmony Patching** | Early (MelonHarmonyEarlyInit) | Regular (MelonHarmonyInit) |
| **Unique Callbacks** | OnPreInitialization<br>OnApplicationEarlyStart<br>OnPreModsLoaded<br>OnApplicationStarted | OnSceneWasLoaded<br>OnSceneWasInitialized<br>OnSceneWasUnloaded |
| **Intended Use** | Framework extensions, tools for modders | Game content modifications |

Sources: [MelonLoader/Melons/MelonPlugin.cs:7-102](), [MelonLoader/Melons/MelonMod.cs:7-107]()

## Event System Integration

MelonLoader provides a sophisticated event system that both plugins and mods can subscribe to. These events correspond to various points in the Unity lifecycle.

```mermaid
flowchart TB
    subgraph "MelonLoader Startup"
        A["OnPreInitialization"] --> B["OnApplicationEarlyStart"]
        B --> C["OnPreModsLoaded"]
        C --> D["OnPreSupportModule"]
        D --> E["OnApplicationStart"]
        E --> F["OnApplicationLateStart"]
    end
    
    subgraph "Game Runtime"
        G["OnUpdate"]
        H["OnFixedUpdate"]
        I["OnLateUpdate"]
        J["OnGUI"]
        K["OnSceneWasLoaded"]
        L["OnSceneWasInitialized"]
        M["OnSceneWasUnloaded"]
    end
    
    subgraph "Game Shutdown"
        N["OnApplicationQuit"]
        O["OnApplicationDefiniteQuit"]
    end
    
    F --> G
    F --> H
    F --> I
    F --> J
    F --> K
    F --> L
    F --> M
    
    G --> N
    N --> O
```

Sources: [MelonLoader/MelonEvents.cs:1-100](), [MelonLoader/Melons/Events/MelonEvent.cs:1-248]()

### Subscription Model

MelonLoader's event system uses a priority-based subscription model that allows melons to:

1. Subscribe to events with a specific priority (affecting execution order)
2. Unsubscribe from events when no longer needed
3. Set up one-time event handlers
4. Automatically unsubscribe when a melon is unregistered

The system also provides error handling to prevent one mod's exception from affecting others.

Sources: [MelonLoader/Melons/Events/MelonEvent.cs:28-57](), [MelonLoader/Melons/Events/MelonAction.cs:1-37]()

## Loading Process In Detail

The following diagram illustrates the specific steps that occur during the loading of plugins and mods:

```mermaid
flowchart TB
    A["Core.Initialize()"] --> B1["MelonFolderHandler.ScanForFolders()"]
    B1 --> B2["Identify UserLibs, Plugins, Mods Directories"]
    B2 --> C["Load UserLibs (MelonFolderHandler.LoadMelons)"]
    C --> D["Load Plugins (MelonFolderHandler.LoadMelons)"]
    D --> E1["PreProcessFolder - Find DLLs"]
    E1 --> E2["MelonAssembly.LoadMelonAssembly()"]
    E2 --> E3["Extract Melon Attributes"]
    E3 --> E4["Create Melon Instances"]
    E4 --> F["MelonBase.RegisterSorted() - Order by dependencies & priority"]
    F --> G["Plugin.Register() for each plugin"]
    G --> H["OnPreInitialization Event"]
    H --> I["OnApplicationEarlyStart Event"]
    I --> J["Load Mods (Same process as plugins)"]
    J --> K["Support Module Setup"]
    K --> L["OnApplicationStart Event"]
    L --> M["OnInitializeMelon() for each melon"]
    M --> N["OnApplicationLateStart Event"]
    N --> O["OnLateInitializeMelon() for each melon"]
```

Sources: [MelonLoader/Core.cs:117-164](), [MelonLoader/Melons/MelonFolderHandler.cs:47-91](), [MelonLoader/Melons/MelonBase.cs:376-467]()

## Identifying and Managing Mods

Mods and plugins are identified using attributes attached to their assemblies:

```csharp
// Example assembly attributes for a mod
[assembly: MelonInfo(typeof(MyNamespace.MyMod), "My Cool Mod", "1.0.0", "Author Name")]
[assembly: MelonGame("Game Developer", "Game Name")]
```

These attributes provide information used for:
- Display in logs and UI
- Compatibility checking
- Dependency resolution
- Priority determination

MelonLoader extracts these attributes during the loading process using reflection.

Sources: [MelonLoader/Melons/MelonAssembly.cs:238-283]()

## Advanced Features

### Harmony Integration

Both plugins and mods have automatic access to a Harmony instance for patching game methods:

1. **Plugins**: Harmony patches are applied during `MelonHarmonyEarlyInit`
2. **Mods**: Harmony patches are applied during `MelonHarmonyInit`

By default, MelonLoader calls `HarmonyInstance.PatchAll()` automatically, but this can be disabled with the `[HarmonyDontPatchAll]` attribute.

Sources: [MelonLoader/Melons/MelonPlugin.cs:41-52](), [MelonLoader/Melons/MelonMod.cs:37-41]()

### Dependency Management

MelonLoader supports sorting mods and plugins based on dependencies:

```mermaid
flowchart LR
    A["Find all melons"] --> B["Build dependency graph"]
    B --> C["Perform topological sort"]
    C --> D["Sort by priority"]
    D --> E["Register in order"]
```

This ensures that mods load in the correct order, with dependencies loaded before the mods that require them.

Sources: [MelonLoader/Melons/MelonBase.cs:62-78]()

### Logger Integration

Each melon automatically gets its own logger instance that prefixes console output with the melon's name and uses the melon's designated color:

```
[MyMod] This is a log message
[AnotherMod] This is a message from a different mod
```

This helps users identify which mod is generating specific log messages.

Sources: [MelonLoader/Utils/MelonLogger.cs:160-237]()

## Melon States and Lifecycle

Throughout its lifecycle, a melon transitions through several states:

1. **Loading**: Assembly is loaded from disk
2. **Initialization**: Melon instance is created and registered
3. **Running**: Melon receives callbacks during game operation
4. **Unloading**: Melon is unregistered (when game quits or manually)

Each state has associated callbacks that melons can override to perform operations at the appropriate time.

```mermaid
stateDiagram-v2
    [*] --> Loading
    Loading --> Initialization: MelonAssembly.LoadMelonAssembly()
    Initialization --> Running: Register()
    Running --> Unloading: Unregister()
    Unloading --> [*]
    
    state Loading {
        [*] --> ExtractAttributes: From assembly
        ExtractAttributes --> CreateInstance
    }
    
    state Initialization {
        [*] --> OnEarlyInitializeMelon
        OnEarlyInitializeMelon --> RegisterEvents
        RegisterEvents --> PrintInfo
    }
    
    state Running {
        [*] --> OnInitializeMelon: After app start
        OnInitializeMelon --> OnLateInitializeMelon: After Unity Start messages
        OnLateInitializeMelon --> ReceiveEvents: Regular callbacks
    }
    
    state Unloading {
        [*] --> OnDeinitializeMelon
        OnDeinitializeMelon --> UnpatchHarmony
        UnpatchHarmony --> UnsubscribeEvents
    }
```

Sources: [MelonLoader/Melons/MelonBase.cs:253-273](), [MelonLoader/Melons/MelonBase.cs:376-552]()

## Conclusion

MelonLoader's plugin and mod system provides a robust framework for extending and modifying Unity games. The clear separation between plugins (which extend MelonLoader) and mods (which modify games) allows for a clean architecture while providing powerful capabilities to mod developers.

The comprehensive lifecycle events, automatic Harmony integration, dependency management, and compatibility checking make MelonLoader a sophisticated and user-friendly modding platform for Unity games.

---

# Page: Creating Mods

# Creating Mods

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [MelonLoader/Attributes/MelonAdditionalCreditsAttribute.cs](MelonLoader/Attributes/MelonAdditionalCreditsAttribute.cs)
- [MelonLoader/Core.cs](MelonLoader/Core.cs)
- [MelonLoader/InternalUtils/BootstrapInterop.cs](MelonLoader/InternalUtils/BootstrapInterop.cs)
- [MelonLoader/MelonEvents.cs](MelonLoader/MelonEvents.cs)
- [MelonLoader/Melons/Events/MelonAction.cs](MelonLoader/Melons/Events/MelonAction.cs)
- [MelonLoader/Melons/Events/MelonEvent.cs](MelonLoader/Melons/Events/MelonEvent.cs)
- [MelonLoader/Melons/Melon.cs](MelonLoader/Melons/Melon.cs)
- [MelonLoader/Melons/MelonAssembly.cs](MelonLoader/Melons/MelonAssembly.cs)
- [MelonLoader/Melons/MelonBase.cs](MelonLoader/Melons/MelonBase.cs)
- [MelonLoader/Melons/MelonFolderHandler.cs](MelonLoader/Melons/MelonFolderHandler.cs)
- [MelonLoader/Melons/MelonHandler.cs](MelonLoader/Melons/MelonHandler.cs)
- [MelonLoader/Melons/MelonMod.cs](MelonLoader/Melons/MelonMod.cs)
- [MelonLoader/Melons/MelonPlugin.cs](MelonLoader/Melons/MelonPlugin.cs)
- [MelonLoader/Melons/MelonPreprocessor.cs](MelonLoader/Melons/MelonPreprocessor.cs)
- [MelonLoader/Melons/MelonTypeBase.cs](MelonLoader/Melons/MelonTypeBase.cs)
- [MelonLoader/Utils/MelonLogger.cs](MelonLoader/Utils/MelonLogger.cs)

</details>



This guide explains how to create and structure mods using MelonLoader. It covers the basic structure of a mod, essential attributes, lifecycle callbacks, and best practices for mod development. For information about the plugin system, see [Plugin & Mod System](#3) and for advanced event handling, see [Events System](#3.2).

## Mod Structure Overview

In MelonLoader, a "mod" is a class that extends `MelonMod` and is packaged in a .NET assembly (DLL). Mods can modify and enhance game functionality by hooking into the game's lifecycle events.

```mermaid
classDiagram
    class MelonBase {
        +MelonInfoAttribute Info
        +MelonLogger.Instance LoggerInstance
        +HarmonyLib.Harmony HarmonyInstance
        +OnInitializeMelon()
        +OnUpdate()
        +OnFixedUpdate()
        +OnLateUpdate()
        +OnGUI()
        +OnApplicationQuit()
    }
    
    class MelonMod {
        +OnSceneWasLoaded(int buildIndex, string sceneName)
        +OnSceneWasInitialized(int buildIndex, string sceneName)
        +OnSceneWasUnloaded(int buildIndex, string sceneName)
    }
    
    class "CustomMod" {
        +Override lifecycle methods
        +Implement game-specific functionality
    }
    
    MelonBase <|-- MelonMod
    MelonMod <|-- "CustomMod"
```

Sources: [MelonLoader/Melons/MelonBase.cs:16-686](), [MelonLoader/Melons/MelonMod.cs:6-108]()

## Creating Your First Mod

### Project Setup

1. Create a new .NET class library project
2. Set target framework to match the game environment:
   - For games using Mono: .NET Framework 3.5, 4.0, or 4.8
   - For IL2CPP games: .NET Standard 2.0 or .NET 6.0
3. Add references to:
   - `MelonLoader.dll`
   - Game's assembly (for game-specific functionality)
   - For IL2CPP games, the unhollowed/interop assemblies

### Basic Mod Structure

Here's the minimal structure for a MelonLoader mod:

```csharp
using MelonLoader;

[assembly: MelonInfo(typeof(MyNamespace.MyMod), "My Mod Name", "1.0.0", "Author Name")]
[assembly: MelonGame("Game Developer", "Game Name")]

namespace MyNamespace
{
    public class MyMod : MelonMod
    {
        public override void OnInitializeMelon()
        {
            LoggerInstance.Msg("My mod has initialized!");
        }
    }
}
```

### Essential Attributes

These assembly-level attributes are required for your mod to be properly loaded and recognized by MelonLoader:

| Attribute | Description | Required |
|-----------|-------------|----------|
| `MelonInfo` | Defines basic mod information (type, name, version, author) | Yes |
| `MelonGame` | Specifies compatible games by developer and name | Recommended |
| `MelonAdditionalCredits` | Acknowledges contributors beyond the main author | Optional |
| `MelonPriority` | Sets the load priority of the mod (default is 0) | Optional |
| `MelonColor` | Customizes the color of the mod's name in the console | Optional |
| `MelonGameVersion` | Specifies compatible game versions | Optional |
| `MelonPlatform` | Specifies compatible platforms | Optional |

Sources: [MelonLoader/Melons/MelonBase.cs:86-156](), [MelonLoader/Attributes/MelonAdditionalCreditsAttribute.cs:1-20]()

## Mod Lifecycle

Understanding when and how your mod code gets executed is crucial for proper implementation.

```mermaid
flowchart TD
    A["Assembly Loading"] --> B["MelonAssembly.LoadMelons()"]
    B --> C["Attribute Extraction"]
    C --> D["Create Melon Instance"]
    D --> E["MelonBase.Register()"]
    E --> F["Compatibility Checks"]
    F --> G["OnEarlyInitializeMelon()"]
    G --> H["Wait for MelonLoader Initialization"]
    H --> I["OnInitializeMelon()"]
    I --> J["Wait for Game 'Start' Messages"]
    J --> K["OnLateInitializeMelon()"]
    K --> L["Regular Lifecycle Methods\n(OnUpdate, OnSceneWasLoaded, etc.)"]
    L --> M["OnApplicationQuit()"]
    M --> N["OnDeinitializeMelon()"]
```

Sources: [MelonLoader/Core.cs:125-148](), [MelonLoader/Melons/MelonBase.cs:376-435](), [MelonLoader/Melons/MelonBase.cs:199-272]()

### Key Registration Methods

1. **OnEarlyInitializeMelon()** - Called when the mod is first registered, before printing info to the console
2. **OnInitializeMelon()** - Called after MelonLoader has fully initialized (at `OnApplicationStart`)
3. **OnLateInitializeMelon()** - Called after Unity has invoked the first 'Start' messages

### Regular Lifecycle Methods

These methods are called repeatedly throughout the mod's active lifetime:

| Method | Purpose | Timing |
|--------|---------|--------|
| `OnUpdate()` | Regular update code | Once per frame |
| `OnFixedUpdate()` | Physics calculations | At fixed intervals |
| `OnLateUpdate()` | Late-stage frame updates | After `OnUpdate` |
| `OnGUI()` | IMGUI rendering | Multiple times per frame |
| `OnSceneWasLoaded()` | Scene load handling | When a new scene is loaded |
| `OnSceneWasInitialized()` | Scene init handling | When a scene finishes initializing |
| `OnSceneWasUnloaded()` | Scene unload handling | When a scene is unloaded |
| `OnApplicationQuit()` | Cleanup | On application quit |

Sources: [MelonLoader/Melons/MelonBase.cs:199-272](), [MelonLoader/Melons/MelonMod.cs:65-80]()

## Interacting with the Game

### Scene Management

MelonLoader provides methods to hook into Unity's scene lifecycle:

```csharp
public override void OnSceneWasLoaded(int buildIndex, string sceneName)
{
    // Called when a scene is loaded but before it starts
    LoggerInstance.Msg($"Scene loaded: {sceneName} (Build index: {buildIndex})");
}

public override void OnSceneWasInitialized(int buildIndex, string sceneName)
{
    // Called when a scene has been initialized (after its Start messages)
    LoggerInstance.Msg($"Scene initialized: {sceneName}");
}

public override void OnSceneWasUnloaded(int buildIndex, string sceneName)
{
    // Called when a scene is unloaded
    LoggerInstance.Msg($"Scene unloaded: {sceneName}");
}
```

Sources: [MelonLoader/Melons/MelonMod.cs:65-80]()

### Logging

MelonLoader provides an extensive logging system for debugging and user information:

```csharp
// Basic logging
LoggerInstance.Msg("Regular message");
LoggerInstance.Warning("Warning message");
LoggerInstance.Error("Error message");

// Colored logging
LoggerInstance.Msg(System.Drawing.Color.Cyan, "Colored message");

// Error with exception
try {
    // Some code that might throw
} catch (Exception ex) {
    LoggerInstance.Error("Something went wrong", ex);
}
```

Sources: [MelonLoader/Utils/MelonLogger.cs:11-350]()

## Harmony Patching

Every mod has its own Harmony instance that can be used to patch game methods:

```csharp
public override void OnInitializeMelon()
{
    // Patch a method
    HarmonyInstance.PatchAll(typeof(MyMod));
    
    // OR patch an entire assembly
    HarmonyInstance.PatchAll();
}

// Harmony patch example
[HarmonyPatch(typeof(GameClass), "MethodName")]
private static class PatchExample
{
    static void Prefix(ref int parameter)
    {
        // Code that runs before the original method
        parameter = 100; // Modify the parameter
    }
    
    static void Postfix(ref int __result)
    {
        // Code that runs after the original method
        __result *= 2; // Modify the return value
    }
}
```

Sources: [MelonLoader/Melons/MelonBase.cs:176](), [MelonLoader/Core.cs:89]()

## Compatibility Management

MelonLoader provides several attributes to ensure your mod works with specific games and versions:

```mermaid
flowchart TD
    subgraph "Compatibility Attributes"
        A["MelonGame"] --> B["FindIncompatiblities()"]
        C["MelonGameVersion"] --> B
        D["MelonProcess"] --> B
        E["MelonPlatform"] --> B
        F["MelonPlatformDomain"] --> B
        G["VerifyLoaderVersion"] --> B
        H["VerifyLoaderBuild"] --> B
    end
    
    B --> I{"Is Compatible?"}
    I -->|"Yes"| J["Register Mod"]
    I -->|"No"| K["Print Incompatibility\nSkip Registration"]
```

Sources: [MelonLoader/Melons/MelonBase.cs:276-371]()

### Examples of Compatibility Attributes

```csharp
// For a specific game
[assembly: MelonGame("Game Developer", "Game Name")]

// For multiple games
[assembly: MelonGame("Developer1", "Game1")]
[assembly: MelonGame("Developer2", "Game2")]

// For specific game versions
[assembly: MelonGameVersion("1.0.3")]

// For specific MelonLoader versions
[assembly: VerifyLoaderVersion("0.5.7")]

// For specific platforms
[assembly: MelonPlatform(MelonPlatformAttribute.CompatiblePlatforms.WINDOWS_X64)]
```

## Identifying and Finding Mod Instances

Melon provides a utility class to find and access mod instances:

```csharp
// To get a specific mod instance
var myModInstance = Melon<MyMod>.Instance;

// To get a mod's logger
var logger = Melon<MyMod>.Logger;
```

This is useful for inter-mod communication or accessing a mod's functionality from other code.

Sources: [MelonLoader/Melons/Melon.cs:1-26]()

## Mod Loading Process

Understanding how MelonLoader scans for and loads mods can help with troubleshooting:

```mermaid
flowchart TD
    A["MelonFolderHandler.ScanForFolders()"] --> B["Scan UserLibs, Plugins, Mods folders"]
    B --> C["MelonFolderHandler.LoadMelons(eScanType.Mods)"]
    C --> D["MelonPreprocessor.LoadFolders()"]
    D --> E["Find all .dll files"]
    E --> F["Load assemblies via MelonAssembly.LoadMelonAssembly()"]
    F --> G["Convert to MelonAssembly instances"]
    G --> H["MelonAssembly.LoadMelons()"]
    H --> I["Extract Melon attributes"]
    I --> J["Create Melon instances"]
    J --> K["MelonBase.RegisterSorted()"]
    K --> L["MelonBase.Register() for each mod"]
```

Sources: [MelonLoader/Melons/MelonFolderHandler.cs:9-188](), [MelonLoader/Melons/MelonPreprocessor.cs:1-94](), [MelonLoader/Melons/MelonAssembly.cs:215-308]()

## Best Practices

1. **Use proper attributes**: Always include `MelonInfo` and `MelonGame` attributes to ensure compatibility
2. **Respect lifecycle methods**: Put initialization code in the appropriate methods
3. **Handle exceptions**: Wrap potentially dangerous code in try-catch blocks to prevent crashing
4. **Clean up resources**: Use `OnDeinitializeMelon()` to clean up resources when your mod unloads
5. **Consider load order**: Use `MelonPriority` to manage dependencies between mods
6. **Provide thorough logging**: Help users troubleshoot issues with informative log messages
7. **Version your mods**: Use semantic versioning (e.g., 1.2.3) to clearly communicate changes

## Example Mod

Here's a complete example of a basic mod:

```csharp
using MelonLoader;
using UnityEngine;
using HarmonyLib;

[assembly: MelonInfo(typeof(ExampleNamespace.ExampleMod), "Example Mod", "1.0.0", "YourName")]
[assembly: MelonGame("GameDeveloper", "GameName")]
[assembly: MelonColor(System.Drawing.Color.Aquamarine)]

namespace ExampleNamespace
{
    public class ExampleMod : MelonMod
    {
        public override void OnInitializeMelon()
        {
            LoggerInstance.Msg("Example Mod initialized!");
            
            // Apply Harmony patches
            HarmonyInstance.PatchAll();
        }

        public override void OnSceneWasLoaded(int buildIndex, string sceneName)
        {
            LoggerInstance.Msg($"Scene loaded: {sceneName}");
        }

        public override void OnUpdate()
        {
            // Code that runs every frame
            if (Input.GetKeyDown(KeyCode.F1))
            {
                LoggerInstance.Msg("F1 key was pressed!");
            }
        }

        [HarmonyPatch(typeof(SomeGameClass), "SomeMethod")]
        private static class ExamplePatch
        {
            static void Prefix()
            {
                // Code that runs before SomeMethod
            }
        }
    }
}
```

By following this guide, you should be able to create mods that integrate seamlessly with MelonLoader's architecture and the target game. For more advanced event handling, see the [Events System](#3.2), and for saving mod settings, check out the [Preferences System](#3.3).

---

# Page: Events System

# Events System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [MelonLoader/Attributes/MelonAdditionalCreditsAttribute.cs](MelonLoader/Attributes/MelonAdditionalCreditsAttribute.cs)
- [MelonLoader/Core.cs](MelonLoader/Core.cs)
- [MelonLoader/InternalUtils/BootstrapInterop.cs](MelonLoader/InternalUtils/BootstrapInterop.cs)
- [MelonLoader/MelonEvents.cs](MelonLoader/MelonEvents.cs)
- [MelonLoader/Melons/Events/MelonAction.cs](MelonLoader/Melons/Events/MelonAction.cs)
- [MelonLoader/Melons/Events/MelonEvent.cs](MelonLoader/Melons/Events/MelonEvent.cs)
- [MelonLoader/Melons/Melon.cs](MelonLoader/Melons/Melon.cs)
- [MelonLoader/Melons/MelonAssembly.cs](MelonLoader/Melons/MelonAssembly.cs)
- [MelonLoader/Melons/MelonBase.cs](MelonLoader/Melons/MelonBase.cs)
- [MelonLoader/Melons/MelonFolderHandler.cs](MelonLoader/Melons/MelonFolderHandler.cs)
- [MelonLoader/Melons/MelonHandler.cs](MelonLoader/Melons/MelonHandler.cs)
- [MelonLoader/Melons/MelonMod.cs](MelonLoader/Melons/MelonMod.cs)
- [MelonLoader/Melons/MelonPlugin.cs](MelonLoader/Melons/MelonPlugin.cs)
- [MelonLoader/Melons/MelonPreprocessor.cs](MelonLoader/Melons/MelonPreprocessor.cs)
- [MelonLoader/Melons/MelonTypeBase.cs](MelonLoader/Melons/MelonTypeBase.cs)
- [MelonLoader/Utils/MelonLogger.cs](MelonLoader/Utils/MelonLogger.cs)

</details>



The MelonLoader Events System provides a comprehensive framework for mods and plugins to hook into various stages of a Unity game's lifecycle. This system allows developers to execute code at specific points during execution, from initialization to shutdown, enabling seamless integration with the game.

This page documents the structure and usage of the Events System. For information about creating mods, see [Creating Mods](#3.1), and for understanding the plugin system, see [Plugin & Mod System](#3).

## Core Event Architecture

The MelonLoader Events System is built around a hierarchical structure of event classes that enable type-safe event handling with support for priorities, automatic unsubscription, and error handling.

```mermaid
classDiagram
    class "MelonEventBase~T~" {
        -List~MelonAction~ actions
        +bool Disposed
        +Subscribe(T action, int priority, bool unsubscribeOnFirstInvocation)
        +Unsubscribe(T action)
        +UnsubscribeAll()
        -Invoke(Action~T~ delegateInvoker)
        +Dispose()
    }
    
    class "MelonEvent" {
        +Subscribe(Action action, int priority, bool unsubscribeOnFirstInvocation)
        +Unsubscribe(Action action)
        +Invoke()
    }
    
    class "MelonEvent~T1~" {
        +Subscribe(Action~T1~ action, int priority, bool unsubscribeOnFirstInvocation)
        +Unsubscribe(Action~T1~ action)
        +Invoke(T1 arg1)
    }
    
    class "MelonEvent~T1,T2~" {
        +Subscribe(Action~T1,T2~ action, int priority, bool unsubscribeOnFirstInvocation)
        +Unsubscribe(Action~T1,T2~ action)
        +Invoke(T1 arg1, T2 arg2)
    }
    
    class "MelonAction~T~" {
        +T del
        +bool unsubscribeOnFirstInvocation
        +int priority
        +MelonAssembly melonAssembly
    }
    
    "MelonEventBase~T~" <|-- "MelonEvent"
    "MelonEventBase~T~" <|-- "MelonEvent~T1~"
    "MelonEventBase~T~" <|-- "MelonEvent~T1,T2~"
    "MelonEventBase~T~" o-- "MelonAction~T~"
```

Sources: [MelonLoader/Melons/Events/MelonEvent.cs:7-247](), [MelonLoader/Melons/Events/MelonAction.cs:7-37]()

### Key Components

1. **MelonEventBase\<T\>**: The abstract base class for all event types, providing core functionality for subscription management, invocation, and cleanup.

2. **MelonEvent**: Concrete implementation for events that don't take parameters, using `Action` delegates.

3. **MelonEvent\<T\>**: Generic event that accepts one parameter, using `Action<T>` delegates.

4. **MelonEvent\<T1,T2\>** (and other variants): Events with multiple parameters.

5. **MelonAction\<T\>**: Internal wrapper around delegates that stores priority, unsubscription behavior, and owning assembly information.

## Predefined Events

MelonLoader provides a comprehensive set of predefined events that cover all major phases of a game's execution. These events are exposed as static properties through the `MelonEvents` class.

```mermaid
flowchart TB
    subgraph "Application Lifecycle"
        E1["OnPreInitialization"] --> E2["OnApplicationEarlyStart"]
        E2 --> E3["OnPreSupportModule"]
        E3 --> E4["OnApplicationStart"]
        E4 --> E5["OnApplicationLateStart"]
        E5 --> E6["Game Running..."]
        E6 --> E7["OnApplicationQuit"]
        E7 --> E8["OnApplicationDefiniteQuit"]
    end
    
    subgraph "Frame-based Events"
        F1["OnUpdate"]
        F2["OnFixedUpdate"]
        F3["OnLateUpdate"]
        F4["OnGUI"]
    end
    
    subgraph "Scene Events"
        S1["OnSceneWasLoaded"]
        S2["OnSceneWasInitialized"]
        S3["OnSceneWasUnloaded"]
    end
    
    subgraph "Plugin/Mod Lifecycle"
        P1["OnPreModsLoaded"]
        P2["MelonHarmonyEarlyInit"]
        P3["MelonHarmonyInit"]
    end
    
    E6 --- F1
    E6 --- F2
    E6 --- F3
    E6 --- F4
    E6 --- S1
    S1 --> S2
    S2 --> S3
```

Sources: [MelonLoader/MelonEvents.cs:1-99](), [MelonLoader/Core.cs:122-124](), [MelonLoader/Core.cs:146-161]()

### Application Lifecycle Events

- **OnPreInitialization**: Called after all MelonPlugins are initialized
- **OnApplicationEarlyStart**: Called after game initialization, before assembly generation on Il2Cpp games
- **OnPreSupportModule**: Called before the support module is loaded
- **OnApplicationStart**: Called after all MelonLoader components are fully initialized
- **OnApplicationLateStart**: Called when the first 'Start' Unity messages are invoked
- **OnApplicationQuit**: Called on a quit request (can be aborted)
- **OnApplicationDefiniteQuit**: Called before the application is closed (cannot prevent closing)

### Frame-based Events

- **OnUpdate**: Called once per frame
- **OnFixedUpdate**: Called every fixed update step (for physics)
- **OnLateUpdate**: Called once per frame, after OnUpdate
- **OnGUI**: Called during Unity's IMGUI events

### Scene Management Events

- **OnSceneWasLoaded**: Called when a new scene is loaded
- **OnSceneWasInitialized**: Called once a scene is initialized
- **OnSceneWasUnloaded**: Called once a scene unloads

### Plugin/Mod Events

- **OnPreModsLoaded**: Called before MelonMods are loaded from the Mods folder
- **MelonHarmonyEarlyInit**: Internal event for Harmony initialization of plugins
- **MelonHarmonyInit**: Internal event for Harmony initialization of mods

## Event Subscription and Execution

### How to Subscribe to Events

```csharp
// Basic subscription
MelonEvents.OnUpdate.Subscribe(MyUpdateMethod);

// Subscription with priority (lower numbers execute first)
MelonEvents.OnUpdate.Subscribe(MyImportantUpdateMethod, priority: -10);

// One-time subscription (automatically unsubscribes after first invocation)
MelonEvents.OnApplicationStart.Subscribe(MyInitMethod, unsubscribeOnFirstInvocation: true);

// Lambda subscription for scene events
MelonEvents.OnSceneWasLoaded.Subscribe((buildIndex, sceneName) => {
    // Handle scene load
});
```

Sources: [MelonLoader/Melons/Events/MelonEvent.cs:28-62](), [MelonLoader/Melons/MelonBase.cs:426-432]()

### Event Execution Flow

```mermaid
sequenceDiagram
    participant Event as MelonEvent
    participant Subscribers as Subscribed Actions
    participant Exception as Exception Handler
    
    Note over Event: Event is triggered
    Event->>Event: Sort subscribers by priority
    
    loop For each subscriber
        Event->>Subscribers: Invoke delegate
        alt Exception occurs
            Subscribers-->>Exception: Catch exception
            Exception-->>Event: Log error to melon's logger
        end
        
        alt One-time subscription
            Event->>Event: Unsubscribe action
        end
    end
    
    alt One-time event
        Event->>Event: Dispose event
    end
```

Sources: [MelonLoader/Melons/Events/MelonEvent.cs:134-158]()

## Integration with Melons

MelonLoader automatically wires up virtual methods in `MelonBase`, `MelonMod`, and `MelonPlugin` to the corresponding events. This allows mod and plugin developers to override these methods rather than manually subscribing to events.

```mermaid
classDiagram
    class MelonBase {
        +OnInitializeMelon()
        +OnDeinitializeMelon()
        +OnPreSupportModule()
        +OnUpdate()
        +OnFixedUpdate()
        +OnLateUpdate()
        +OnGUI()
        +OnApplicationQuit()
        #RegisterCallbacks()
    }
    
    class MelonMod {
        +OnSceneWasLoaded(int buildIndex, string sceneName)
        +OnSceneWasInitialized(int buildIndex, string sceneName)
        +OnSceneWasUnloaded(int buildIndex, string sceneName)
    }
    
    class MelonPlugin {
        +OnPreInitialization()
        +OnApplicationEarlyStart()
        +OnPreModsLoaded()
        +OnApplicationStarted()
    }
    
    MelonBase <|-- MelonMod
    MelonBase <|-- MelonPlugin
```

Sources: [MelonLoader/Melons/MelonBase.cs:462-476](), [MelonLoader/Melons/MelonMod.cs:43-54](), [MelonLoader/Melons/MelonPlugin.cs:14-31]()

### MelonBase Callback Registration

During registration, each melon subscribes its callback methods to the appropriate events:

```csharp
// From MelonBase.cs
protected private virtual void RegisterCallbacks()
{
    MelonEvents.OnApplicationQuit.Subscribe(OnApplicationQuit, Priority);
    MelonEvents.OnUpdate.Subscribe(OnUpdate, Priority);
    MelonEvents.OnLateUpdate.Subscribe(OnLateUpdate, Priority);
    MelonEvents.OnGUI.Subscribe(OnGUI, Priority);
    MelonEvents.OnFixedUpdate.Subscribe(OnFixedUpdate, Priority);
    
    // Other subscriptions...
}
```

This allows mod developers to simply override these methods in their classes rather than managing event subscriptions directly.

Sources: [MelonLoader/Melons/MelonBase.cs:462-476]()

## Event System Initialization Process

The MelonLoader core initializes and triggers key events during the startup process:

```mermaid
flowchart TD
    A["Core.Initialize()"] --> B["Set up environment"]
    B --> C["MelonEvents.MelonHarmonyEarlyInit.Invoke()"]
    C --> D["MelonEvents.OnPreInitialization.Invoke()"]
    D --> E["Core.Start()"]
    E --> F["MelonEvents.OnApplicationEarlyStart.Invoke()"]
    F --> G["Pre-setup operations"]
    G --> H["MelonEvents.OnPreModsLoaded.Invoke()"]
    H --> I["Load mods"]
    I --> J["MelonEvents.OnPreSupportModule.Invoke()"]
    J --> K["Setup support module"]
    K --> L["MelonEvents.MelonHarmonyInit.Invoke()"]
    L --> M["MelonEvents.OnApplicationStart.Invoke()"]
```

Sources: [MelonLoader/Core.cs:122-124](), [MelonLoader/Core.cs:140-161]()

## Advanced Features

### Event Priority System

Events are executed in order of priority, with lower numbers executing first. This allows critical operations to run before general ones.

```csharp
// Critical operation (-100 priority)
MelonEvents.OnUpdate.Subscribe(CriticalUpdateMethod, -100);

// Normal operation (default 0 priority)
MelonEvents.OnUpdate.Subscribe(NormalUpdateMethod);

// Low-priority operation (100 priority)
MelonEvents.OnUpdate.Subscribe(LowPriorityUpdateMethod, 100);
```

Sources: [MelonLoader/Melons/Events/MelonEvent.cs:47-59]()

### Auto-Unsubscription for Melons

When a melon is unregistered, all of its event subscriptions are automatically removed. This ensures clean unloading of mods and plugins.

```csharp
// Inside MelonEventBase.Subscribe
if (a.melonAssembly != null)
{
    a.melonAssembly.OnUnregister.Subscribe(() => Unsubscribe(a.del), unsubscribeOnFirstInvocation: true);
}
```

Sources: [MelonLoader/Melons/Events/MelonEvent.cs:42-45]()

### Exception Handling

The event system catches and logs exceptions that occur during event invocation, preventing one faulty subscriber from breaking the entire event chain.

```csharp
try { delegateInvoker(del.del); }
catch (Exception ex)
{
    if (del.melonAssembly == null || del.melonAssembly.LoadedMelons.Count == 0)
        MelonLogger.Error(ex.ToString());
    else
        del.melonAssembly.LoadedMelons[0].LoggerInstance.Error(ex.ToString());
}
```

Sources: [MelonLoader/Melons/Events/MelonEvent.cs:143-149]()

## Best Practices

1. **Use Appropriate Priority Levels**:
   - Use negative priorities for initialization operations that other mods might depend on
   - Use positive priorities for operations that should run after most other mods

2. **Cleanup Resources**:
   - Implement `OnDeinitializeMelon()` to clean up resources when your mod is unloaded
   - Manually unsubscribe from events if you're using custom event handlers that aren't part of your melon class

3. **Avoid Blocking Operations**:
   - Keep event handlers efficient, especially for per-frame events like `OnUpdate`
   - Move heavy processing to background threads when possible

4. **Error Handling**:
   - Implement try-catch blocks in your event handlers for robust error handling
   - Log errors using your melon's logger for easier debugging

5. **Consider One-Time Events**:
   - For initialization code, use one-time event subscriptions to avoid unnecessary processing

## Common Issues and Solutions

| Issue | Solution |
|-------|----------|
| Event not firing | Check if your melon is properly registered and has the right priority |
| Multiple event executions | Ensure you're not subscribing to the same event multiple times |
| Event handler causing lag | Optimize your code or lower its frequency; consider using coroutines for heavy operations |
| Exception in event handler | Use try-catch blocks and properly log exceptions |
| Events firing in wrong order | Adjust the priority values of your subscriptions |

## Summary

The MelonLoader Events System provides a flexible, type-safe, and robust mechanism for mods and plugins to interact with Unity games. By understanding the event lifecycle and properly utilizing priorities and other features, mod developers can create seamless integrations that work well with both the game and other mods.

For more information on specific event usages, refer to the [Creating Mods](#3.1) page for practical examples and the [Preferences System](#3.3) for integration with settings management.

---

# Page: Preferences System

# Preferences System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [MelonLoader/Preferences/IO/File.cs](MelonLoader/Preferences/IO/File.cs)
- [MelonLoader/Preferences/IO/Watcher.cs](MelonLoader/Preferences/IO/Watcher.cs)
- [MelonLoader/Preferences/TomlMapper.cs](MelonLoader/Preferences/TomlMapper.cs)
- [MelonLoader/Preferences/ValueValidator.cs](MelonLoader/Preferences/ValueValidator.cs)

</details>



The MelonLoader Preferences System provides a robust framework for mods to save, load, and maintain user-configurable settings. It uses TOML (Tom's Obvious, Minimal Language) as its file format, offering a human-readable configuration experience. This page documents how the preferences system works internally and how mod developers can utilize it to store and retrieve settings.

For information about the Events System that mods can use to respond to game events, see [Events System](#3.2).

## Architecture Overview

The Preferences System consists of several interrelated components that work together to provide a comprehensive settings management solution.

```mermaid
classDiagram
    class "MelonPreferences" {
        +TomlMapper Mapper
        +List~MelonPreferences_Category~ Categories
        +CreateCategory()
        +GetCategory()
        +Save()
        +Load()
    }
    
    class "MelonPreferences_Category" {
        +string Identifier
        +string DisplayName
        +List~MelonPreferences_Entry~ Entries
        +CreateEntry()
        +GetEntry()
        +SetFilePath()
    }
    
    class "MelonPreferences_Entry" {
        +string Identifier
        +string DisplayName
        +object Value
        +object DefaultValue
        +ValueValidator Validator
        +Save()
        +Load()
        +ResetToDefault()
    }
    
    class "File" {
        +string FilePath
        +TomlDocument document
        +Watcher FileWatcher
        +Load()
        +Save()
        +InsertIntoDocument()
        +SetupEntryFromRawValue()
    }
    
    class "Watcher" {
        +FileSystemWatcher FileWatcher
        +OnFileWatcherTriggered()
    }
    
    class "ValueValidator" {
        +bool IsValid()
        +object EnsureValid()
    }
    
    class "ValueRange~T~" {
        +T MinValue
        +T MaxValue
    }
    
    class "TomlMapper" {
        +TomlValue ToToml~T~()
        +T FromToml~T~()
        +T[] ReadArray~T~()
        +TomlArray WriteArray~T~()
    }
    
    "MelonPreferences" *-- "MelonPreferences_Category" : contains
    "MelonPreferences_Category" *-- "MelonPreferences_Entry" : contains
    "MelonPreferences" --> "File" : uses
    "File" *-- "Watcher" : uses
    "MelonPreferences_Entry" --> "ValueValidator" : may use
    "ValueValidator" <|-- "ValueRange~T~" : extends
    "MelonPreferences" --> "TomlMapper" : uses
```

Sources: 
- [MelonLoader/Preferences/IO/File.cs]()
- [MelonLoader/Preferences/TomlMapper.cs]()
- [MelonLoader/Preferences/ValueValidator.cs]()
- [MelonLoader/Preferences/IO/Watcher.cs]()

## File Storage and Format

Preferences are stored in TOML format, which organizes settings into categories and key-value pairs. Each category in the preferences system is represented as a TOML table, and each entry is a key-value pair within that table.

```toml
# Example MelonPreferences.cfg file
[MyMod]
"EnableFeature" = true
"Volume" = 0.75
"PlayerName" = "Default Player"

[GraphicsSettings]
"Resolution" = [1920, 1080]
"QualityLevel" = "High"
"EnableVSync" = true
```

The system automatically handles loading these values when a game starts and saving them when they are modified. The preferences file is typically located in the game's root directory and named `MelonPreferences.cfg`.

### File Operations

The `File` class handles all low-level operations for reading from and writing to the preferences file. It uses the Tomlet library to parse and generate TOML content.

```mermaid
sequenceDiagram
    participant "MelonPreferences" as MP
    participant "File" as F
    participant "TomlDocument" as TD
    participant "FileSystem" as FS
    participant "Watcher" as W
    
    MP->>F: "Load()"
    F->>FS: "ReadAllText(FilePath)"
    FS-->>F: "TOML content"
    F->>TD: "ParseFile(FilePath)"
    TD-->>F: "Parsed document"
    
    MP->>F: "Save()"
    F->>TD: "document.SerializedValue"
    TD-->>F: "Serialized TOML"
    F->>FS: "WriteAllText(FilePath, content)"
    
    Note over F,W: File watching mechanism
    W->>FS: "Monitor file changes"
    FS-->>W: "File changed event"
    W->>MP: "LoadFileAndRefreshCategories()"
```

Sources:
- [MelonLoader/Preferences/IO/File.cs:78-85]()
- [MelonLoader/Preferences/IO/File.cs:87-95]()
- [MelonLoader/Preferences/IO/Watcher.cs:65-73]()

## Core Components

### MelonPreferences

The `MelonPreferences` class serves as the main entry point to the preferences system. It manages preference categories and provides methods for loading and saving preferences. It also contains a `TomlMapper` instance for converting between TOML values and C# types.

### MelonPreferences_Category

A `MelonPreferences_Category` represents a group of related settings. Each category has an identifier (used in the TOML file) and a display name (for user interfaces). Categories contain a list of preference entries.

### MelonPreferences_Entry

A `MelonPreferences_Entry` represents an individual setting. Each entry has an identifier, a display name, a current value, and a default value. Entries can also have an optional `ValueValidator` to ensure values meet specific criteria.

```csharp
// Example of how these components relate in code
var category = MelonPreferences.CreateCategory("MyMod");
var entry = category.CreateEntry("Volume", 0.75f);
float currentVolume = entry.Value;
```

When the `File` class loads preferences from a TOML file, it sets up entries with the values from the file using the `SetupEntryFromRawValue` method:

```csharp
// This happens internally when loading preferences
foreach (var entry in allEntries)
{
    prefFile.SetupEntryFromRawValue(entry);
}
```

Sources:
- [MelonLoader/Preferences/IO/File.cs:208-227]()

### Value Validation

The preferences system includes a validation mechanism to ensure that preference values meet specific criteria. The abstract `ValueValidator` class provides the foundation, while concrete implementations like `ValueRange<T>` add specific validation logic.

```mermaid
classDiagram
    class "ValueValidator" {
        +bool IsValid(object value)
        +object EnsureValid(object value)
    }
    
    class "ValueRange~T~" {
        +T MinValue
        +T MaxValue
        +ValueRange(T minValue, T maxValue)
        +bool IsValid(object value)
        +object EnsureValid(object value)
    }
    
    class "IValueRange" {
        +object MinValue
        +object MaxValue
    }
    
    "ValueValidator" <|-- "ValueRange~T~" : extends
    "IValueRange" <|.. "ValueRange~T~" : implements
```

The `ValueRange<T>` validator ensures that numeric values stay within a specified range:

```csharp
// Example: Create an entry with a value range validator
var healthEntry = category.CreateEntry("Health", 100, validator: new ValueRange<int>(0, 100));
healthEntry.Value = 150; // Will be automatically capped to 100
```

Sources:
- [MelonLoader/Preferences/ValueValidator.cs:5-45]()

### Type Conversion and Mapping

The `TomlMapper` class handles the conversion between TOML values and C# types. It provides methods for reading and writing arrays, lists, and other types to and from TOML.

```csharp
// Examples of TomlMapper functionality
var arrayValue = MelonPreferences.Mapper.ReadArray<int>(tomlValue);
var tomlArray = MelonPreferences.Mapper.WriteArray<int>(new[] { 1, 2, 3 });
var customValue = MelonPreferences.Mapper.FromToml<MyType>(tomlValue);
```

MelonLoader also supports custom type mapping by registering custom mappers for specific types, as seen with the `LemonTuple<int, int>` type.

Sources:
- [MelonLoader/Preferences/TomlMapper.cs:9-33]()

## File Watching

The preferences system includes a file watching mechanism that automatically detects when the preferences file is modified externally and reloads the preferences. This is implemented in the `Watcher` class using the .NET `FileSystemWatcher`.

```csharp
// Simplified internal behavior of the Watcher class
private void OnFileWatcherTriggered(object source, FileSystemEventArgs e)
{
    if (PrefFile.IsSaving)
    {
        PrefFile.IsSaving = false;
        return;
    }
    MelonPreferences.LoadFileAndRefreshCategories(PrefFile);
}
```

This feature enables scenarios like:
- Multiple mods updating the same preferences file
- External tools or manual editing of the preferences file
- Synchronization between multiple instances of the game

Sources:
- [MelonLoader/Preferences/IO/Watcher.cs:9-74]()

## Using the Preferences System

### Creating Categories and Entries

```csharp
// Create a category
var category = MelonPreferences.CreateCategory("MyMod", "My Mod Settings");

// Create entries with different types
var boolEntry = category.CreateEntry("EnableFeature", true, "Enable Feature");
var floatEntry = category.CreateEntry("Volume", 0.75f, "Audio Volume");
var stringEntry = category.CreateEntry("PlayerName", "Default Player", "Player Name");
var intRangeEntry = category.CreateEntry("Difficulty", 2, "Game Difficulty", 
                                         validator: new ValueRange<int>(1, 5));
```

### Reading and Writing Preferences

```csharp
// Reading preferences
bool featureEnabled = category.GetEntry<bool>("EnableFeature").Value;
float volume = category.GetEntry<float>("Volume").Value;

// Writing preferences
category.GetEntry<string>("PlayerName").Value = "New Player Name";
category.GetEntry<int>("Difficulty").Value = 4;
```

### Advanced Usage

```csharp
// Reset an entry to its default value
category.GetEntry<float>("Volume").ResetToDefault();

// Check if a category exists
if (MelonPreferences.HasCategory("MyMod"))
{
    // Do something
}

// Remove an entry or category
category.RemoveEntry("OldSetting");
MelonPreferences.RemoveCategory("DeprecatedCategory");

// Set a custom file path for a category
category.SetFilePath("CustomSettings.cfg");
```

## Error Handling and Robustness

The preferences system includes several mechanisms to ensure robustness and prevent data corruption:

1. **Error detection**: The `File` class includes a `WasError` property that tracks if errors occurred during loading or saving.

2. **Fallback mode**: If errors are detected, the system defaults to a fallback mode that prevents further file operations to avoid corruption.

3. **Exception handling**: The system handles exceptions that might occur during TOML parsing or file operations.

```csharp
// Example of internal error handling in the File class
try
{
    document = TomlParser.ParseFile(FilePath);
}
catch (Exception ex)
{
    // Handle error, set WasError flag
    WasError = true;
}
```

Sources:
- [MelonLoader/Preferences/IO/File.cs:10-26]()

## Best Practices

1. **Use logical category organization**: Group related settings into categories for better organization.

2. **Provide descriptive display names**: Use clear and descriptive display names for categories and entries to improve user experience.

3. **Use appropriate validators**: Apply value validators to entries that need constraints to prevent invalid settings.

4. **Default values**: Always provide sensible default values for entries.

5. **Handle preference changes gracefully**: When preferences are modified, update your mod's behavior accordingly without requiring a restart.

6. **Respect user preferences**: Don't override user preferences without clear user action.

## Performance Considerations

The preferences system is designed to be efficient, but there are some performance considerations to keep in mind:

- **File operations**: Reading and writing to disk is relatively slow. The system loads preferences at startup and saves them when modified, but excessive saves should be avoided.

- **File watching**: The file watching mechanism has a small overhead. In performance-critical applications, consider if this feature is necessary.

- **Large preference files**: If your mod has many preferences, consider organizing them into multiple categories with separate files.

Sources:
- [MelonLoader/Preferences/IO/File.cs:87-95]()
- [MelonLoader/Preferences/IO/Watcher.cs:9-74]()

## Legacy Support

The preferences system includes support for loading preferences from a legacy format. This ensures backward compatibility with older versions of MelonLoader.

```csharp
// This happens internally when loading preferences
prefFile.LegacyLoad();
prefFile.Load();
```

Sources:
- [MelonLoader/Preferences/IO/File.cs:43-76]()

## Conclusion

The MelonLoader Preferences System provides a comprehensive solution for managing mod settings. With support for different data types, validation, file watching, and a clean TOML file format, it offers both simplicity for basic use cases and flexibility for advanced scenarios. By following the best practices outlined in this document, mod developers can provide a smooth and reliable configuration experience for their users.

---

# Page: Platform Support

# Platform Support

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [Dependencies/CompatibilityLayers/Demeo/Demeo.csproj](Dependencies/CompatibilityLayers/Demeo/Demeo.csproj)
- [Dependencies/Il2CppAssemblyGenerator/Il2CppAssemblyGenerator.csproj](Dependencies/Il2CppAssemblyGenerator/Il2CppAssemblyGenerator.csproj)
- [Dependencies/MelonStartScreen/MelonStartScreen.csproj](Dependencies/MelonStartScreen/MelonStartScreen.csproj)
- [Dependencies/SupportModules/Il2Cpp/Il2Cpp.csproj](Dependencies/SupportModules/Il2Cpp/Il2Cpp.csproj)
- [Dependencies/SupportModules/Mono/Mono.csproj](Dependencies/SupportModules/Mono/Mono.csproj)
- [MelonLoader.sln](MelonLoader.sln)
- [MelonLoader/CompatibilityLayers/MelonCompatibilityLayer.cs](MelonLoader/CompatibilityLayers/MelonCompatibilityLayer.cs)
- [MelonLoader/MelonLoader.csproj](MelonLoader/MelonLoader.csproj)
- [MelonLoader/Pastel/Pastel.cs](MelonLoader/Pastel/Pastel.cs)
- [MelonLoader/Utils/NativeLibrary.cs](MelonLoader/Utils/NativeLibrary.cs)

</details>



This document provides an overview of MelonLoader's platform support capabilities, including its compatibility with different Unity backends (Mono and IL2CPP) and operating systems (Windows and Linux). For details about IL2CPP-specific features, see [IL2CPP Support](#4.1), and for information about compatibility layers, see [Compatibility Layers](#4.2).

## Supported Platforms

MelonLoader is designed to work with Unity games across multiple platforms and runtimes. The following table summarizes current platform support:

| Platform | Support Status | Notes |
|----------|---------------|-------|
| Windows (Mono) | Full Support | Stable and well-tested |
| Windows (IL2CPP) | Full Support | Requires assembly generation |
| Linux (Mono) | Full Support | Added in v0.6.0 |
| Linux (IL2CPP) | Full Support | Added in v0.6.0 |
| macOS | Limited Support | May work via Unix compatibility |

Sources: [CHANGELOG.md:202-213]()

## Unity Backend Architecture

MelonLoader employs a modular architecture to support both Mono and IL2CPP Unity backends through dedicated support modules. These modules handle backend-specific functionality and bridge the gap between the different runtime environments.

```mermaid
flowchart TD
    subgraph "MelonLoader Core"
        A["MelonLoader.dll"]
    end

    subgraph "Backend Support"
        B["Mono Support Module"]
        C["IL2CPP Support Module"]
    end

    subgraph "Platform-Specific Components"
        D["NativeLibrary Loading"]
        E["IL2CPP Assembly Generator"]
    end

    A --- B
    A --- C
    C --- E
    B --- D
    C --- D
```

Sources: [MelonLoader.sln:23-32](), [Dependencies/SupportModules/Mono/Mono.csproj:1-22](), [Dependencies/SupportModules/Il2Cpp/Il2Cpp.csproj:1-45]()

### Mono Support

Mono support is the traditional Unity runtime environment, using .NET Framework. MelonLoader provides dedicated support for Mono games through the Mono Support Module.

Key features:
- Targeted at .NET Framework 3.5
- Direct integration with Unity's Mono runtime
- No need for special assembly generation steps
- Uses Unity's standard reflection systems

Sources: [Dependencies/SupportModules/Mono/Mono.csproj:1-22]()

### IL2CPP Support

IL2CPP (Intermediate Language to C++) is Unity's newer approach that converts .NET assemblies to C++ for better performance and platform compatibility. Supporting IL2CPP games requires additional steps due to the loss of reflection capabilities.

Key features:
- Targeted at .NET 6
- Requires generation of managed assemblies from IL2CPP data
- Uses IL2CppInterop (formerly Unhollower) for runtime type interoperability
- Updated to use CoreCLR (.NET 6) for IL2CPP games in v0.6.0

```mermaid
flowchart TD
    A["Game Executable (IL2CPP)"] --> B["MelonLoader Bootstrap"]
    B --> C["IL2CPP Support Module"]
    C --> D["IL2CPP Assembly Generator"]
    D --> E["Cpp2IL"]
    D --> F["IL2CppInterop"]
    E --> G["Decompiled IL2CPP Assemblies"]
    F --> H["Generated Interop Assemblies"]
    H --> I["Mods"]
```

Sources: [Dependencies/Il2CppAssemblyGenerator/Il2CppAssemblyGenerator.csproj:1-21](), [Dependencies/SupportModules/Il2Cpp/Il2Cpp.csproj:1-45](), [CHANGELOG.md:202-205]()

## Operating System Support

### Windows Support

Windows is the primary platform for MelonLoader with full support for both Mono and IL2CPP games.

Features:
- Native library loading via Windows-specific APIs
- Console and UI integration specific to Windows
- Extensive compatibility testing and support

### Linux Support

Linux support was added in MelonLoader v0.6.0, providing cross-platform capabilities.

Features:
- Native library loading using Linux-specific methods
- Switched to .NET 6 CoreCLR for IL2CPP games
- Special handling for terminal and environment differences

```mermaid
flowchart LR
    subgraph "Platform-Specific Native Loading"
        A["NativeLibrary.cs"]
        
        subgraph "Windows"
            B["LoadLibrary()"]
            C["GetProcAddress()"]
        end
        
        subgraph "Linux"
            D["dlopen()"]
            E["dlsym()"]
        end
        
        A --> B & C
        A --> D & E
    end
```

Sources: [MelonLoader/Utils/NativeLibrary.cs:57-93](), [CHANGELOG.md:202-205]()

## Platform Detection and Runtime Adaptation

MelonLoader includes utilities to detect the current platform and Unity backend type at runtime, allowing for adaptive behavior in both the loader and mods.

### Platform Detection Methods

MelonLoader provides utility functions to determine:
- If the game is using IL2CPP (`MelonUtils.IsGameIl2Cpp()`)
- If running on Unix-based systems (`MelonUtils.IsUnix`)
- If running on macOS (`MelonUtils.IsMac`)

These methods are used throughout the codebase to adapt behavior to the current platform.

Sources: [MelonLoader/CompatibilityLayers/MelonCompatibilityLayer.cs:40-42](), [MelonLoader/Pastel/Pastel.cs:114-118]()

## Support Module Architecture

Support Modules act as bridges between MelonLoader's core functionality and the specific Unity backend (Mono or IL2CPP). This modular approach allows MelonLoader to maintain consistent behavior across different platforms.

```mermaid
classDiagram
    class "MelonLoader Core" {
        +Initialize()
        +LoadMods()
    }
    
    class "Support Module Interface" {
        +Initialize()
        +PreStart()
        +Start()
    }
    
    class "Mono Support Module" {
        +Initialize()
        +PreStart()
        +Start()
        -LinkUnityFunctions()
    }
    
    class "IL2CPP Support Module" {
        +Initialize()
        +PreStart()
        +Start()
        -InitializeIL2CppInterop()
    }
    
    "MelonLoader Core" --> "Support Module Interface"
    "Support Module Interface" <|-- "Mono Support Module"
    "Support Module Interface" <|-- "IL2CPP Support Module"
```

Sources: [Dependencies/SupportModules/Mono/Mono.csproj:1-22](), [Dependencies/SupportModules/Il2Cpp/Il2Cpp.csproj:1-45]()

## Framework Targeting

MelonLoader uses different .NET Framework targets depending on the platform:

- For Mono support: .NET Framework 3.5
- For IL2CPP support: .NET 6

The main MelonLoader assembly targets both frameworks to support all game types:

```mermaid
flowchart TD
    A["MelonLoader.csproj"]
    B["net35 Target"]
    C["net6 Target"]
    D["Mono Games"]
    E["IL2CPP Games"]
    
    A --> B
    A --> C
    B --> D
    C --> E
```

Sources: [MelonLoader/MelonLoader.csproj:1-19](), [Dependencies/SupportModules/Mono/Mono.csproj:4](), [Dependencies/SupportModules/Il2Cpp/Il2Cpp.csproj:4]()

## Start Screen Support

MelonLoader includes a start screen component that works across platforms with special handling for different Unity versions and backends.

Key aspects:
- Adapts to both Mono and IL2CPP backends
- Special handling for different graphics APIs across platforms
- Multiple fallback methods for compatibility

Sources: [Dependencies/MelonStartScreen/MelonStartScreen.csproj:1-24](), [CHANGELOG.md:472-473]()

## Compatibility Layers

MelonLoader's compatibility layer system adapts to different games and platforms, loading appropriate compatibility modules based on game name, developer, and Unity backend.

```mermaid
flowchart TD
    A["MelonCompatibilityLayer.LoadModules()"]
    B["Check Game Layer"]
    C{"Is Game IL2CPP?"}
    
    subgraph "Layer Loading"
        D["Load Universal Layers"]
        E["Load Mono-Specific Layers"]
        F["Load IL2CPP-Specific Layers"]
    end
    
    A --> B
    B --> C
    C -->|No| E
    C -->|Yes| F
    B --> D
```

The compatibility layer system determines which compatibility modules to load based on:
1. Game name (e.g., "Demeo")
2. Game developer (e.g., "Stress_Level_Zero")
3. Unity backend (Mono or IL2CPP)

Sources: [MelonLoader/CompatibilityLayers/MelonCompatibilityLayer.cs:19-75](), [Dependencies/CompatibilityLayers/Demeo/Demeo.csproj:1-14]()

## Platform-Specific Considerations

### Windows-Specific Features

- Console color support via Windows Console API
- Native library loading through Windows-specific functions

### Linux-Specific Features

- Library loading through `dlopen` and `dlsym`
- UTF-8 console encoding (added in v0.6.0)
- Terminal color handling via ANSI escape sequences

Sources: [MelonLoader/Utils/NativeLibrary.cs:57-93](), [CHANGELOG.md:202-206](), [CHANGELOG.md:59]()

## Summary

MelonLoader's platform support architecture enables it to work across different Unity backends and operating systems through:

1. Modular support modules for Mono and IL2CPP
2. Platform-specific native library loading
3. Framework targeting appropriate for each platform
4. Adaptive compatibility layers for specific games
5. Uniform API exposed to mods regardless of platform

This design allows MelonLoader to maintain consistent mod loading and execution behavior across diverse platforms while handling the technical differences internally.

---

# Page: IL2CPP Support

# IL2CPP Support

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [BaseLibs/NetStandardPatches/System.Configuration.dll](BaseLibs/NetStandardPatches/System.Configuration.dll)
- [BaseLibs/NetStandardPatches/System.Core.dll](BaseLibs/NetStandardPatches/System.Core.dll)
- [BaseLibs/NetStandardPatches/System.Drawing.dll](BaseLibs/NetStandardPatches/System.Drawing.dll)
- [BaseLibs/NetStandardPatches/System.Xml.dll](BaseLibs/NetStandardPatches/System.Xml.dll)
- [BaseLibs/NetStandardPatches/System.dll](BaseLibs/NetStandardPatches/System.dll)
- [Dependencies/CompatibilityLayers/IPA/IPAPluginWrapper.cs](Dependencies/CompatibilityLayers/IPA/IPAPluginWrapper.cs)
- [Dependencies/CompatibilityLayers/IPA/Module.cs](Dependencies/CompatibilityLayers/IPA/Module.cs)
- [Dependencies/Il2CppAssemblyGenerator/Config.cs](Dependencies/Il2CppAssemblyGenerator/Config.cs)
- [Dependencies/Il2CppAssemblyGenerator/Core.cs](Dependencies/Il2CppAssemblyGenerator/Core.cs)
- [Dependencies/Il2CppAssemblyGenerator/FileHandler.cs](Dependencies/Il2CppAssemblyGenerator/FileHandler.cs)
- [Dependencies/Il2CppAssemblyGenerator/Packages/Cpp2IL.cs](Dependencies/Il2CppAssemblyGenerator/Packages/Cpp2IL.cs)
- [Dependencies/Il2CppAssemblyGenerator/Packages/Cpp2IL_NetFramework.cs](Dependencies/Il2CppAssemblyGenerator/Packages/Cpp2IL_NetFramework.cs)
- [Dependencies/Il2CppAssemblyGenerator/Packages/Cpp2IL_StrippedCodeRegSupport.cs](Dependencies/Il2CppAssemblyGenerator/Packages/Cpp2IL_StrippedCodeRegSupport.cs)
- [Dependencies/Il2CppAssemblyGenerator/Packages/DeobfuscationMap.cs](Dependencies/Il2CppAssemblyGenerator/Packages/DeobfuscationMap.cs)
- [Dependencies/Il2CppAssemblyGenerator/Packages/DeobfuscationRegex.cs](Dependencies/Il2CppAssemblyGenerator/Packages/DeobfuscationRegex.cs)
- [Dependencies/Il2CppAssemblyGenerator/Packages/Models/ExecutablePackage.cs](Dependencies/Il2CppAssemblyGenerator/Packages/Models/ExecutablePackage.cs)
- [Dependencies/Il2CppAssemblyGenerator/Packages/Models/PackageBase.cs](Dependencies/Il2CppAssemblyGenerator/Packages/Models/PackageBase.cs)
- [Dependencies/SupportModules/Il2Cpp/Main.cs](Dependencies/SupportModules/Il2Cpp/Main.cs)
- [MelonLoader/Attributes/MelonInfoAttribute.cs](MelonLoader/Attributes/MelonInfoAttribute.cs)
- [MelonLoader/CoreClrUtils/CoreClrDelegateFixer.cs](MelonLoader/CoreClrUtils/CoreClrDelegateFixer.cs)
- [MelonLoader/CoreClrUtils/MethodBaseHelper.cs](MelonLoader/CoreClrUtils/MethodBaseHelper.cs)
- [MelonLoader/CoreClrUtils/NativeStackWalk.cs](MelonLoader/CoreClrUtils/NativeStackWalk.cs)
- [MelonLoader/Fixes/DotnetAssemblyLoadContextFix.cs](MelonLoader/Fixes/DotnetAssemblyLoadContextFix.cs)
- [MelonLoader/Fixes/DotnetModHandlerRedirectionFix.cs](MelonLoader/Fixes/DotnetModHandlerRedirectionFix.cs)
- [MelonLoader/Fixes/Il2CppICallInjector.cs](MelonLoader/Fixes/Il2CppICallInjector.cs)
- [MelonLoader/Fixes/Il2CppInteropFixes.cs](MelonLoader/Fixes/Il2CppInteropFixes.cs)
- [MelonLoader/Fixes/ServerCertificateValidation.cs](MelonLoader/Fixes/ServerCertificateValidation.cs)
- [MelonLoader/InternalUtils/Il2CppAssemblyGenerator.cs](MelonLoader/InternalUtils/Il2CppAssemblyGenerator.cs)
- [MelonLoader/Lemons/LemonTuple.cs](MelonLoader/Lemons/LemonTuple.cs)
- [MelonLoader/NativeUtils/CppUtils.cs](MelonLoader/NativeUtils/CppUtils.cs)
- [MelonLoader/Utils/MelonEnvironment.cs](MelonLoader/Utils/MelonEnvironment.cs)

</details>



## Purpose and Scope

This document explains MelonLoader's support for IL2CPP (Intermediate Language to C++) Unity games. IL2CPP is Unity's solution that converts .NET assemblies into C++ during build, replacing the traditional Mono runtime. This page covers how MelonLoader makes modding possible for IL2CPP games through assembly generation and runtime interoperability.

For information about general platform support including both Mono and IL2CPP, see [Platform Support](#4).

## IL2CPP Overview

IL2CPP in Unity converts .NET assemblies to optimized C++ code, creating a native binary (`GameAssembly.dll` on Windows) instead of managed assemblies. This presents unique challenges for modding since the original .NET code is no longer accessible. MelonLoader solves this by:

1. Generating C# assemblies that represent the original game code
2. Providing runtime interoperability between C# and IL2CPP
3. Applying specialized fixes for IL2CPP-specific issues

## Assembly Generation Architecture

```mermaid
flowchart TD
    A["Il2CppAssemblyGenerator"] --> B["Check if generation needed"]
    B -->|"No changes"| C["Skip generation"]
    B -->|"Changes detected"| D["Setup packages"]
    
    D --> E["Setup Cpp2IL"]
    D --> F["Setup Il2CppInterop"]
    D --> G["Setup UnityDependencies"]
    D --> H["Setup DeobfuscationMap"]
    
    E & F & G & H --> I["Execute Cpp2IL dumper"]
    I --> J["Execute Il2CppInterop"]
    J --> K["Move generated assemblies"]
    K --> L["Clean up old files"]
    L --> M["Update configuration"]
```

Sources: [Dependencies/Il2CppAssemblyGenerator/Core.cs:52-131](), [Dependencies/Il2CppAssemblyGenerator/Packages/Cpp2IL.cs:5-85](), [MelonLoader/InternalUtils/Il2CppAssemblyGenerator.cs:11-54]()

The assembly generation process is managed by the `Il2CppAssemblyGenerator` module, which follows these steps:

1. **Check if generation is needed** by comparing the current GameAssembly hash against the stored hash or if forced regeneration is enabled
2. **Setup required packages**:
   - `Cpp2IL`: Decompiles the IL2CPP binary back to .NET-compatible structures
   - `Il2CppInterop`: Generates interop assemblies for runtime usage
   - `UnityDependencies`: Provides necessary Unity-specific assemblies
   - `DeobfuscationMap`: Optional map for deobfuscating names (if available)
3. **Execute Cpp2IL** to analyze the game's IL2CPP code and generate base assemblies
4. **Execute Il2CppInterop** to create mappings and proxy classes for runtime interoperability
5. **Move generated assemblies** to the `Il2CppAssemblies` directory
6. **Update configuration** with the new GameAssembly hash

## Cpp2IL - The IL2CPP Dumper

```mermaid
flowchart LR
    A["GameAssembly.dll"] --> B["Cpp2IL"]
    B --> C["Attribute Analyzer"]
    B --> D["Attribute Injector"]
    B --> E["Call Analyzer\n(optional)"]
    B --> F["Native Method Detector\n(optional)"]
    
    C & D & E & F --> G["cpp2il_out"]
    G --> H["Dummy DLL assemblies"]
```

Sources: [Dependencies/Il2CppAssemblyGenerator/Packages/Cpp2IL.cs:59-83](), [Dependencies/Il2CppAssemblyGenerator/Packages/Cpp2IL_StrippedCodeRegSupport.cs:1-53]()

Cpp2IL analyzes the game's IL2CPP code (from `GameAssembly.dll` on Windows) and reconstructs C# structures and metadata. Key features:

- Supports multiple processing modules:
  - `attributeanalyzer` and `attributeinjector`: Basic processing for attributes
  - `callanalyzer`: Optional deeper analysis of method calls (can be enabled in config)
  - `nativemethoddetector`: Optional detection of native methods (can be enabled in config)
- Outputs to a `cpp2il_out` directory with generated assembly files
- Has specialized support for stripped code through plugins (Cpp2IL.Plugin.StrippedCodeRegSupport)

## Il2CppInterop - Runtime Bridge

```mermaid
flowchart TD
    A["cpp2il_out assemblies"] --> B["Il2CppInterop"]
    B --> C["Generate Managed-to-IL2CPP mappings"]
    B --> D["Create proxy types"]
    B --> E["Create method detours"]
    
    C & D & E --> F["Il2CppAssemblies/*.dll"]
    
    F --> G["Runtime usage\nby mods"]
```

Sources: [Dependencies/Il2CppAssemblyGenerator/Core.cs:68](), [Dependencies/SupportModules/Il2Cpp/Main.cs:45-67]()

Il2CppInterop takes the assemblies generated by Cpp2IL and creates interop assemblies that:

- Map managed C# types to their IL2CPP counterparts
- Provide proxy classes for accessing IL2CPP objects from C#
- Set up detours for method calls between managed and native code
- Allow mods to interact with the game code as if it were standard .NET

## Runtime Support Architecture

```mermaid
flowchart TD
    A["MelonLoader Core"] --> B["IL2CPP Support Module"]
    B --> C["Il2CppInteropRuntime"]
    C --> D["IL2CPP Interop\nFixpack"]
    C --> E["MelonDetourProvider"]
    C --> F["HarmonySupport for IL2CPP"]
    
    G["Mod or Plugin"] --> H["IL2CPP API Calls"]
    H --> I["Managed Interface"]
    I --> J["IL2CPP Native Methods"]
    
    D --- I
    E --- J
    F --- G
```

Sources: [Dependencies/SupportModules/Il2Cpp/Main.cs:20-234](), [MelonLoader/Fixes/Il2CppInteropFixes.cs:1-648](), [MelonLoader/Fixes/Il2CppICallInjector.cs:1-259]()

MelonLoader's IL2CPP runtime support consists of several key components:

### IL2CPP Support Module

The Support Module initializes when MelonLoader detects an IL2CPP game:

- Loads all assemblies from the `Il2CppAssemblies` directory
- Creates an IL2CPP interop runtime with:
  - Custom detour provider for IL2CPP method hooking
  - Harmony support adapter for IL2CPP
  - Console cleanup to prevent Unity's IL2CPP console from interfering

### IL2CPP Interop Fixes

MelonLoader includes numerous fixes to ensure reliable operation with IL2CPP:

- Type resolution improvements between managed and native code
- Assembly context and type lookup fixes
- Method parameter handling fixes
- Improved error reporting for native-to-managed trampolines

### ICall Injection

```mermaid
flowchart LR
    A["il2cpp_resolve_icall hook"] --> B["Lookup in cache"]
    B -->|"Found"| C["Return cached result"]
    B -->|"Not found"| D["Call original il2cpp_resolve_icall"]
    D -->|"Success"| E["Cache result and return"]
    D -->|"Failure"| F["Check if injection needed"]
    F -->|"No"| G["Return Zero"]
    F -->|"Yes"| H["Generate trampoline"]
    H --> I["Add to IL2CPP domain"]
    I --> J["Return new function pointer"]
```

Sources: [MelonLoader/Fixes/Il2CppICallInjector.cs:107-153]()

The ICall Injector provides a way to intercept and implement missing internal calls:

- Hooks the `il2cpp_resolve_icall` function to intercept ICall resolution
- When a native ICall fails to resolve, attempts to find a managed implementation
- Dynamically generates a trampoline between native and managed code
- Registers the new function in the IL2CPP domain for future calls

## Assembly Generation Process in Detail

The IL2CPP assembly generation is triggered automatically when:

1. MelonLoader detects that a game is using IL2CPP
2. The game's `GameAssembly.dll` has changed since the last run
3. Forced regeneration is enabled in the configuration

### Configuration Options

Key configuration options that affect IL2CPP support:

| Option | Description | Default |
|--------|-------------|---------|
| ForceRegeneration | Forces regeneration of assemblies regardless of hash | false |
| ForceIl2CppDumperVersion | Forces a specific version of Cpp2IL to be used | null |
| EnableCpp2ILCallAnalyzer | Enables deeper call analysis | true |
| EnableCpp2ILNativeMethodDetector | Enables detection of native methods | true |
| ForceOfflineGeneration | Forces using locally cached packages | false |
| DisableConsoleLogCleaner | Disables redirecting IL2CPP console output | false |

Sources: [Dependencies/Il2CppAssemblyGenerator/Config.cs:1-44](), [Dependencies/Il2CppAssemblyGenerator/Packages/Cpp2IL.cs:73-78]()

### Generated Files

The assembly generation process creates several types of files:

- `Il2CppAssemblies/*.dll`: The interop assemblies used by mods
- Generated assemblies follow naming conventions:
  - Many are prefixed with `Il2Cpp` (e.g., `Il2CppSystem.dll`)
  - Game assemblies typically have their original names

## Common Runtime Fixes

MelonLoader implements several important fixes to make IL2CPP modding reliable:

### Type Resolution

```mermaid
flowchart TD
    A["Native Type Pointer"] --> B["Check type lookup cache"]
    B -->|"Found"| C["Return cached type"]
    B -->|"Not found"| D["Get class from type"]
    D --> E["Get namespace and name"]
    E --> F["Construct full type name"]
    F --> G["Load from Il2CppAssemblies"]
    G -->|"Success"| H["Return resolved type"]
    G -->|"Failure"| I["Continue original method"]
```

Sources: [MelonLoader/Fixes/Il2CppInteropFixes.cs:439-510]()

- Improves the resolution of IL2CPP types to their managed counterparts
- Maintains a lookup cache for performance
- Falls back to the original resolution method when necessary

### Assembly Context Management

MelonLoader fixes issues with assembly rewriting contexts to ensure proper type references:

- Tracks assemblies and types across different rewrite contexts
- Properly handles assembly names with and without the "Il2Cpp" prefix
- Ensures type references can be resolved correctly across different assemblies

Sources: [MelonLoader/Fixes/Il2CppInteropFixes.cs:339-435]()

## Debugging IL2CPP Mods

When developing mods for IL2CPP games, be aware of these specific considerations:

1. **Generated Assemblies**: Always use the generated assemblies from the `Il2CppAssemblies` directory for references
2. **Type Names**: IL2CPP types often have the `Il2Cpp` prefix in their namespace
3. **Obfuscation**: Some games may have obfuscated code, making class and method names difficult to work with
4. **Performance**: Calls between managed and native code have some overhead due to the required marshaling

### Viewing Source Code

To understand the game's code structure:

1. Look at the generated assemblies in `Il2CppAssemblies`
2. Use a .NET decompiler like ILSpy or dnSpy to view the assembly contents
3. Reference these assemblies in your mod project

## Advanced: Internal Architecture

MelonLoader's IL2CPP support is implemented through several interconnected components:

```mermaid
classDiagram
    class Il2CppAssemblyGenerator {
        +Run() int
        -GameAssemblyPath: string
        -Initialize()
        -OldFiles_Cleanup()
        -OldFiles_LAM()
    }
    
    class Cpp2IL {
        +Version: string
        +FilePath: string
        +Execute() bool
    }
    
    class Il2CppInterop {
        +Version: string
        +FilePath: string
        +Execute() bool
    }
    
    class SupportModule {
        +Initialize()
        +Set up runtime hooks
    }
    
    class MelonDetourProvider {
        +Create~TDelegate~(nint original, TDelegate target)
    }
    
    class Il2CppInteropFixes {
        +Install()
        +Shutdown()
    }
    
    class Il2CppICallInjector {
        +Install()
        +Shutdown()
    }
    
    Il2CppAssemblyGenerator --> Cpp2IL
    Il2CppAssemblyGenerator --> Il2CppInterop
    SupportModule --> MelonDetourProvider
    SupportModule --> Il2CppInteropFixes
    SupportModule --> Il2CppICallInjector
```

Sources: [Dependencies/Il2CppAssemblyGenerator/Core.cs:11-168](), [Dependencies/SupportModules/Il2Cpp/Main.cs:20-195](), [MelonLoader/Fixes/Il2CppInteropFixes.cs:25-647](), [MelonLoader/Fixes/Il2CppICallInjector.cs:17-256]()

## Conclusion

MelonLoader's IL2CPP support enables modding of games that use Unity's IL2CPP backend, which would otherwise be difficult to modify. It accomplishes this through a two-phase approach:

1. **Assembly Generation**: Creating C# representations of the game's code
2. **Runtime Interoperability**: Providing bridges between managed mod code and native IL2CPP code

This allows mod developers to write mods using familiar C# syntax and APIs while maintaining compatibility with IL2CPP games.

---

# Page: Compatibility Layers

# Compatibility Layers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Dependencies/CompatibilityLayers/IPA/IPAPluginWrapper.cs](Dependencies/CompatibilityLayers/IPA/IPAPluginWrapper.cs)
- [Dependencies/CompatibilityLayers/IPA/Module.cs](Dependencies/CompatibilityLayers/IPA/Module.cs)
- [Dependencies/Il2CppAssemblyGenerator/Packages/Cpp2IL_StrippedCodeRegSupport.cs](Dependencies/Il2CppAssemblyGenerator/Packages/Cpp2IL_StrippedCodeRegSupport.cs)
- [MelonLoader.sln](MelonLoader.sln)
- [MelonLoader/Attributes/MelonInfoAttribute.cs](MelonLoader/Attributes/MelonInfoAttribute.cs)
- [MelonLoader/CompatibilityLayers/MelonCompatibilityLayer.cs](MelonLoader/CompatibilityLayers/MelonCompatibilityLayer.cs)
- [MelonLoader/Lemons/LemonTuple.cs](MelonLoader/Lemons/LemonTuple.cs)
- [MelonLoader/Pastel/Pastel.cs](MelonLoader/Pastel/Pastel.cs)
- [MelonLoader/Utils/NativeLibrary.cs](MelonLoader/Utils/NativeLibrary.cs)

</details>



## Purpose and Scope

Compatibility Layers in MelonLoader are specialized modules that enable integration with games that have unique requirements or with other modding frameworks. These layers act as bridges between MelonLoader's core functionality and game-specific implementations or third-party modding systems. This document covers how compatibility layers are identified, loaded, and how they function within the MelonLoader architecture.

For information about platform-specific Unity backend support (Mono vs IL2CPP), see [Platform Support](#4) and [IL2CPP Support](#4.1).

## Overview

MelonLoader's compatibility layer system allows the mod loader to adapt to different game environments and integrate with other modding frameworks without requiring changes to its core functionality. The system dynamically identifies and loads appropriate compatibility layers based on game name, developer, and Unity backend type.

```mermaid
flowchart TD
    A["MelonLoader Core"] --> B["MelonCompatibilityLayer"]
    
    B --> C["Compatibility Layer Detection"]
    C --> D["Game Name Analysis"]
    C --> E["Game Developer Analysis"]
    C --> F["Unity Backend Detection"]
    
    D & E & F --> G["Layer Selection Logic"]
    G --> H["Load Compatible Modules"]
    
    H --> I["IPA Layer"]
    H --> J["Game-Specific Layers"]
    H --> K["Platform-Specific Layers"]
    
    I --> L["IPA Plugins"]
    J --> M["Game-Specific Functionality"]
    K --> N["Platform-Specific Adaptations"]
```

Sources: [MelonLoader/CompatibilityLayers/MelonCompatibilityLayer.cs:1-84]()

## Compatibility Layer Architecture

Compatibility layers are implemented as MelonLoader modules that are loaded dynamically at runtime. The system is designed to be extensible, allowing new compatibility layers to be added without modifying the core codebase.

```mermaid
classDiagram
    class MelonCompatibilityLayer {
        +baseDirectory: string
        -layers: List~MelonModule.Info~
        -CheckGameLayer(string name)
        -CheckGameLayerWithPlatform(string name, Func~bool~ shouldBeIgnored)
        +LoadModules()
    }
    
    class MelonModule {
        +OnInitialize()
    }
    
    class IPA_Module {
        +OnInitialize()
        -Resolve(Assembly asm)
        -LoadPlugin(Assembly asm, Type pluginType, out RottenMelon)
    }
    
    class IPAPluginWrapper {
        +pluginInstance: IPlugin
        +OnInitializeMelon()
        +OnDeinitializeMelon()
        +OnSceneWasLoaded()
        +OnSceneWasInitialized()
        +OnUpdate()
        +OnFixedUpdate()
        +OnLateUpdate()
    }
    
    MelonModule <|-- IPA_Module
    MelonMod <|-- IPAPluginWrapper
    MelonCompatibilityLayer --> MelonModule : "loads"
    IPA_Module --> IPAPluginWrapper : "creates"
```

Sources: [MelonLoader/CompatibilityLayers/MelonCompatibilityLayer.cs:7-84](), [Dependencies/CompatibilityLayers/IPA/Module.cs:1-91](), [Dependencies/CompatibilityLayers/IPA/IPAPluginWrapper.cs:1-22]()

## How Compatibility Layers Are Identified and Loaded

MelonLoader identifies appropriate compatibility layers through a hierarchical discovery process that examines multiple characteristics of the target game.

### Layer Detection Process

1. The system searches for compatibility layers in the `MelonLoader/Dependencies/CompatibilityLayers` directory
2. It checks for layers matching specific patterns:
   - Game name (e.g., `GameName.dll`)
   - Game developer (e.g., `DeveloperName.dll`)
   - Combined name (e.g., `DeveloperName_GameName.dll`)
   - Platform-specific variants (e.g., `GameName_Mono.dll` or `GameName_Il2Cpp.dll`)

```mermaid
flowchart TB
    A["LoadModules()"] --> B{"Directory exists?"}
    B -->|"Yes"| C["Check Game Name"]
    B -->|"No"| Z["Exit"]
    
    C --> D["Check Game Developer"]
    D --> E["Check Combined Name"]
    
    C --> F["Check Game Name + Platform"]
    D --> G["Check Developer + Platform"]
    E --> H["Check Combined + Platform"]
    
    F & G & H --> I["Filter Selected Layers"]
    I --> J["Load Each Valid Layer"]
    J --> K["Clean Up Unused Layers"]
    
    subgraph "Platform Filter Logic"
        L["_GameName_Mono.dll"] -->|"IL2Cpp Game"| M["Ignore"]
        N["_GameName_Il2Cpp.dll"] -->|"Mono Game"| O["Ignore"]
    end
```

Sources: [MelonLoader/CompatibilityLayers/MelonCompatibilityLayer.cs:19-43](), [MelonLoader/CompatibilityLayers/MelonCompatibilityLayer.cs:57-82]()

### Loading Mechanism

When loading compatibility layers, MelonLoader:

1. Iterates through the identified layer DLLs
2. Checks if the layer should be ignored based on platform (Mono/Il2Cpp)
3. Loads the compatibility layer as a MelonModule
4. Removes unused compatibility layers from the directory

This dynamic loading system ensures that only appropriate layers for the specific game and platform are activated.

## Built-in Compatibility Layers

MelonLoader includes several built-in compatibility layers to support popular games and other modding frameworks.

| Compatibility Layer | Purpose | Target | Platform |
|---------------------|---------|--------|----------|
| IPA | Adds support for Illusion Plugin Architecture mods | Games using IPA | Both Mono and Il2Cpp |
| Muse_Dash_Mono | Game-specific compatibility | Muse Dash | Mono |
| Demeo | Game-specific compatibility | Demeo | Any |
| Stress_Level_Zero_Il2Cpp | Developer-specific compatibility | Games by Stress Level Zero | Il2Cpp |

Sources: [MelonLoader.sln:33-39](), [MelonLoader.sln:39-43](), [MelonLoader.sln:44-48](), [MelonLoader.sln:56-57](), [MelonLoader/CompatibilityLayers/MelonCompatibilityLayer.cs:13-17]()

## Example: IPA Compatibility Layer

The IPA (Illusion Plugin Architecture) compatibility layer serves as a good example of how MelonLoader integrates with other modding frameworks. It allows IPA plugins to function within the MelonLoader ecosystem without requiring modifications to the original plugins.

### Implementation Details

The IPA compatibility layer:

1. Registers itself to resolve assemblies named "IllusionPlugin" and "IllusionInjector"
2. Provides a custom resolver that identifies IPA plugins in loaded assemblies
3. Wraps IPA plugins in a MelonMod-compatible wrapper that maps IPA lifecycle events to MelonLoader events

```mermaid
sequenceDiagram
    participant ML as "MelonLoader Core"
    participant CL as "MelonCompatibilityLayer"
    participant IPA as "IPA_Module"
    participant Resolver as "MelonAssemblyResolver"
    participant Wrapper as "IPAPluginWrapper"
    participant Plugin as "IPA Plugin"
    
    ML->>CL: LoadModules()
    CL->>IPA: OnInitialize()
    IPA->>Resolver: Register Assembly Resolvers
    IPA->>ML: Register Custom Melon Resolver
    
    Note over ML,IPA: When IPA plugin assembly loads
    ML->>IPA: Resolve(assembly)
    IPA->>IPA: Find IPlugin types
    IPA->>Wrapper: Create wrapper for plugin
    Wrapper->>Plugin: Instantiate IPA plugin
    IPA->>ML: Return wrapped plugins
    
    Note over ML,Plugin: During game lifecycle
    ML->>Wrapper: OnInitializeMelon()
    Wrapper->>Plugin: OnApplicationStart()
    
    ML->>Wrapper: OnSceneWasLoaded()
    Wrapper->>Plugin: OnLevelWasLoaded()
    
    ML->>Wrapper: OnUpdate()
    Wrapper->>Plugin: OnUpdate()
```

Sources: [Dependencies/CompatibilityLayers/IPA/Module.cs:16-33](), [Dependencies/CompatibilityLayers/IPA/Module.cs:35-56](), [Dependencies/CompatibilityLayers/IPA/IPAPluginWrapper.cs:11-21]()

## Creating Custom Compatibility Layers

Custom compatibility layers can be created to support specific games or modding frameworks. A compatibility layer is implemented as a MelonModule and should be placed in the `MelonLoader/Dependencies/CompatibilityLayers` directory with an appropriate name pattern.

To create a custom compatibility layer:

1. Create a class that inherits from `MelonModule`
2. Implement the `OnInitialize` method to provide the necessary compatibility functionality
3. Build the module as a DLL named according to the targeting pattern (e.g., `GameName.dll`, `GameName_Il2Cpp.dll`)
4. Place the DLL in the compatibility layers directory

For game-specific layers, follow these naming conventions:
- For any platform: `GameName.dll`
- For Mono only: `GameName_Mono.dll`
- For IL2Cpp only: `GameName_Il2Cpp.dll`
- For developer-specific: `DeveloperName.dll` or `DeveloperName_GameName.dll`

Sources: [MelonLoader/CompatibilityLayers/MelonCompatibilityLayer.cs:19-43](), [Dependencies/CompatibilityLayers/IPA/Module.cs:14-33]()

## Conclusion

MelonLoader's Compatibility Layers system provides a flexible mechanism for adapting to different games and modding frameworks. Through dynamic detection and loading of specialized modules, it enables broader compatibility without requiring modifications to MelonLoader's core or to existing mods and plugins.

This system is particularly valuable for:
- Supporting games with unique requirements or architectures
- Integrating with existing modding ecosystems
- Providing backward compatibility with older modding frameworks
- Handling platform-specific requirements across Mono and IL2Cpp backends

---

# Page: UI Components

# UI Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Dependencies/MelonStartScreen/Core.cs](Dependencies/MelonStartScreen/Core.cs)
- [Dependencies/MelonStartScreen/ScreenRenderer.cs](Dependencies/MelonStartScreen/ScreenRenderer.cs)
- [Dependencies/MelonStartScreen/UI/Objects/UI_AnimatedImage.cs](Dependencies/MelonStartScreen/UI/Objects/UI_AnimatedImage.cs)
- [Dependencies/MelonStartScreen/UI/Objects/UI_Background.cs](Dependencies/MelonStartScreen/UI/Objects/UI_Background.cs)
- [Dependencies/MelonStartScreen/UI/Objects/UI_Image.cs](Dependencies/MelonStartScreen/UI/Objects/UI_Image.cs)
- [Dependencies/MelonStartScreen/UI/Objects/UI_Object.cs](Dependencies/MelonStartScreen/UI/Objects/UI_Object.cs)
- [Dependencies/MelonStartScreen/UI/Objects/UI_ProgressBar.cs](Dependencies/MelonStartScreen/UI/Objects/UI_ProgressBar.cs)
- [Dependencies/MelonStartScreen/UI/Objects/UI_Text.cs](Dependencies/MelonStartScreen/UI/Objects/UI_Text.cs)
- [Dependencies/MelonStartScreen/UI/UI_Utils.cs](Dependencies/MelonStartScreen/UI/UI_Utils.cs)
- [Dependencies/MelonStartScreen/UnhollowerMini/InternalObjectBase.cs](Dependencies/MelonStartScreen/UnhollowerMini/InternalObjectBase.cs)
- [MelonLoader/Attributes/VerifyLoaderVersionAttribute.cs](MelonLoader/Attributes/VerifyLoaderVersionAttribute.cs)
- [MelonLoader/InternalUtils/MelonStartScreen.cs](MelonLoader/InternalUtils/MelonStartScreen.cs)
- [MelonLoader/NativeUtils/NativeHooks.cs](MelonLoader/NativeUtils/NativeHooks.cs)
- [MelonLoader/Semver/SemVersion.cs](MelonLoader/Semver/SemVersion.cs)
- [MelonLoader/Utils/AssemblyVerifier.cs](MelonLoader/Utils/AssemblyVerifier.cs)
- [MelonLoader/Utils/SteamManifestReader.cs](MelonLoader/Utils/SteamManifestReader.cs)

</details>



MelonLoader includes a customizable start screen system that provides visual feedback during the mod loading process. This page documents the UI components of MelonLoader, focusing primarily on the MelonStartScreen - a visual loading interface displayed when a game with MelonLoader starts up.

## Start Screen Overview

The MelonStartScreen is an optional module that shows loading progress when launching a game with MelonLoader. It provides visual feedback about the mod loading process and can be customized with themes.

```mermaid
flowchart TD
    A["Game Launch"] --> B["MelonLoader Bootstrap"]
    B --> C{"Start Screen Enabled?"}
    C -->|"Yes"| D["MelonStartScreen Init"]
    C -->|"No"| F["Direct Game Start"]
    D --> E["Load UI Theme"]
    E --> G["Render Loading Screen"]
    G --> H["Process MelonLoader Events"]
    H --> I["Update Progress Display"]
    I --> J{"Loading Complete?"}
    J -->|"No"| G
    J -->|"Yes"| K["Transition to Game"]
    F --> K
```

Sources:
- [MelonLoader/InternalUtils/MelonStartScreen.cs]()
- [Dependencies/MelonStartScreen/Core.cs:41-93]()

## Architecture

The start screen system consists of multiple components working together to provide a smooth visual experience during loading:

```mermaid
classDiagram
    class MelonStartScreen {
        +LoadAndRun(functionToWaitForAsync)
    }
    
    class Core {
        +OnInitialize()
        -LoadAndRun(functionToWaitForAsync)
        -SubscribeToCoreCallbacks()
        -RegisterMessageCallbacks()
        -MainLoop()
    }
    
    class ScreenRenderer {
        +Init()
        +Render()
        +UpdateMainProgress(text, progress)
        +UpdateProgressFromLog(msg)
        +UpdateProgressFromMod(melon)
        +UpdateProgressState(step)
    }
    
    class UI_Style {
        +Init()
        +Render()
    }
    
    class UI_Theme {
        +Load()
    }
    
    class UI_Object {
        +Render()
        +Dispose()
    }
    
    MelonStartScreen --> Core
    Core --> ScreenRenderer
    ScreenRenderer --> UI_Style
    UI_Style --> UI_Theme
    UI_Theme --> UI_Object
```

Sources:
- [MelonLoader/InternalUtils/MelonStartScreen.cs]()
- [Dependencies/MelonStartScreen/Core.cs]()
- [Dependencies/MelonStartScreen/ScreenRenderer.cs]()

### Core Components

The MelonStartScreen is implemented as a module that:

1. Hooks into the Unity window creation process
2. Creates a rendering pipeline for UI elements
3. Monitors MelonLoader progress events
4. Updates the UI accordingly
5. Transitions to the game when loading is complete

The main entry point is the `LoadAndRun` method which initializes the start screen system and then runs the provided function (the actual MelonLoader initialization) asynchronously while displaying progress.

Sources:
- [Dependencies/MelonStartScreen/Core.cs:41-93]()
- [Dependencies/MelonStartScreen/ScreenRenderer.cs:10-53]()

### Native Hooks

The start screen relies on native hooks to intercept window creation and rendering events:

```mermaid
flowchart TD
    A["MelonStartScreen Core"] -->|"Uses"| B["NativeHook~User32SetTimerDelegate~"]
    B -->|"Hooks"| C["USER32.dll::SetTimer"]
    A --> D["ApplyUser32SetTimerPatch()"]
    D --> E["PEUtils.GetExportedFunctionPointer"]
    E --> F["Create Hook"]
    F --> G["User32SetTimerDetour"]
    A --> H["MainLoop()"]
    H --> I["ProcessMessages()"]
    I --> J["Render Screen"]
```

The system uses a hook on the Windows `USER32.dll::SetTimer` function to intercept Unity's window updates and inject its own rendering.

Sources:
- [Dependencies/MelonStartScreen/Core.cs:109-158]()
- [MelonLoader/NativeUtils/NativeHooks.cs]()

## UI Elements

The start screen UI is built from a hierarchy of UI objects that work together to create the interface:

```mermaid
classDiagram
    class UI_Object {
        +Render()
        +Dispose()
    }
    
    class UI_Background {
        -UI_Theme.cBackground config
        -UI_Image image
        -Texture2D solidTexture
        +Render()
        +Dispose()
    }
    
    class UI_Image {
        -UI_Theme.ImageSettings config
        -Texture2D MainTexture
        -float AspectRatio
        +Render()
        +Dispose()
    }
    
    class UI_AnimatedImage {
        -Texture2D[] textures
        -float frameDelayMS
        +Render()
        +Dispose()
    }
    
    class UI_Text {
        -UI_Theme.TextSettings config
        -Mesh mesh
        -string text
        -Font font
        +Render()
        +Dispose()
    }
    
    class UI_ProgressBar {
        -UI_Theme.cProgressBar config
        -float progress
        -UI_Text text
        -Texture2D innerTexture
        -Texture2D outerTexture
        +Render()
        +Dispose()
    }
    
    UI_Object <|-- UI_Background
    UI_Object <|-- UI_Image
    UI_Image <|-- UI_AnimatedImage
    UI_Object <|-- UI_Text
    UI_Object <|-- UI_ProgressBar
```

Sources:
- [Dependencies/MelonStartScreen/UI/Objects/UI_Object.cs]()
- [Dependencies/MelonStartScreen/UI/Objects/UI_Background.cs]()
- [Dependencies/MelonStartScreen/UI/Objects/UI_Image.cs]()
- [Dependencies/MelonStartScreen/UI/Objects/UI_AnimatedImage.cs]()
- [Dependencies/MelonStartScreen/UI/Objects/UI_Text.cs]()
- [Dependencies/MelonStartScreen/UI/Objects/UI_ProgressBar.cs]()

### Background

The background component provides a base layer for the UI. It can display either a solid color or an image (which can be stretched to fill the screen).

```
Background
└── Solid Color
└── Optional Image
```

Sources:
- [Dependencies/MelonStartScreen/UI/Objects/UI_Background.cs:7-47]()

### Images and Animations

The UI system supports both static and animated images:

1. `UI_Image` - Displays a static image with configurable positioning and scaling
2. `UI_AnimatedImage` - Extends `UI_Image` to support animated GIFs with frame timing

Images support various formats (.png, .jpg, .gif) and can maintain their aspect ratio if configured to do so.

Sources:
- [Dependencies/MelonStartScreen/UI/Objects/UI_Image.cs]()
- [Dependencies/MelonStartScreen/UI/Objects/UI_AnimatedImage.cs]()

### Text

Text rendering is provided by the `UI_Text` component which supports:

- Different fonts and sizes
- Rich text formatting
- Alignment and positioning
- Special placeholders for displaying MelonLoader information

The text component uses Unity's TextMeshGenerator to create meshes for rendering.

Sources:
- [Dependencies/MelonStartScreen/UI/Objects/UI_Text.cs]()

### Progress Bar

The progress bar component (`UI_ProgressBar`) visualizes the loading progress:

```
ProgressBar
├── Outer border (configurable color)
├── Inner fill (configurable color)
└── Optional text overlay
```

The progress bar is updated by the start screen core as MelonLoader loads mods and initializes.

Sources:
- [Dependencies/MelonStartScreen/UI/Objects/UI_ProgressBar.cs]()

## Theming System

The start screen supports customization through themes stored in the `UserData/MelonStartScreen/Themes` directory:

```mermaid
flowchart TD
    A["UI_Theme.Load()"] --> B["Find Theme Directory"]
    B --> C{"Random Theme Selected?"}
    C -->|"Yes"| D["Select Random Theme Folder"]
    C -->|"No"| E["Use Configured Theme Folder"]
    D --> F["Load Theme Configuration"]
    E --> F
    F --> G["Initialize UI_Style"]
    G --> H["Create UI Objects"]
```

Themes can customize:
- Background color or image
- Logo image (supports animation)
- Text styles and colors
- Progress bar appearance

Sources:
- [Dependencies/MelonStartScreen/UI/UI_Utils.cs:7-160]()

## Progress Tracking

The start screen monitors MelonLoader's initialization process and updates the UI accordingly:

| Phase | Description | Progress Display |
|-------|-------------|-----------------|
| Initialization | Basic MelonLoader setup | Initial progress |
| Assembly Loading | Loading core libraries | Incremental updates |
| Plugin Loading | Loading and initializing plugins | Progress per plugin |
| Mod Loading | Loading and initializing mods | Progress per mod |
| Application Start | Game initialization | Final progress |

The system uses event callbacks to monitor progress:

```mermaid
sequenceDiagram
    participant ML as "MelonLoader Core"
    participant MSS as "MelonStartScreen.Core"
    participant SR as "ScreenRenderer"
    participant UI as "UI Elements"
    
    ML->>MSS: SubscribeToCoreCallbacks()
    ML->>MSS: OnMelonInitializing(melon)
    MSS->>SR: UpdateProgressState(ModLoadStep)
    MSS->>SR: UpdateProgressFromMod(melon)
    SR->>UI: Update Progress Bar
    ML->>MSS: OnMelonsResolving(assembly)
    MSS->>SR: UpdateProgressState(ModLoadStep)
    MSS->>SR: UpdateProgressFromModAssembly(assembly)
    SR->>UI: Update Progress Bar
    ML->>MSS: OnApplicationStart()
    MSS->>SR: UpdateProgressState(ModLoadStep)
    SR->>UI: Update Progress Bar
    ML->>MSS: Finish()
    MSS->>SR: UpdateMainProgress("Starting game...", 1.0)
    SR->>UI: Final Render
```

Sources:
- [Dependencies/MelonStartScreen/Core.cs:248-286]()
- [Dependencies/MelonStartScreen/ScreenRenderer.cs:76-123]()

## Command Line Configuration

The start screen can be disabled through command line options:

```
--no-mss
```

This is useful for headless environments or for troubleshooting when the start screen might be causing issues.

Sources:
- [MelonLoader/InternalUtils/MelonStartScreen.cs:13-14]()

## Integration with MelonLoader Events

The start screen tightly integrates with MelonLoader's event system to provide visual feedback during the loading process:

```mermaid
flowchart TD
    A["MelonEvents.OnApplicationLateStart"] -->|"Subscribe"| B["Core.Finish()"]
    C["MelonEvents.OnApplicationStart"] -->|"Subscribe"| D["Core.OnApplicationStart()"]
    E["MelonBase.OnMelonInitializing"] -->|"Subscribe"| F["Core.OnMelonInitializing()"]
    G["MelonAssembly.OnAssemblyResolving"] -->|"Subscribe"| H["Core.OnMelonsResolving()"]
    
    B --> I["Final Render & Cleanup"]
    D --> J["Update Progress (Application Start)"]
    F --> K["Update Progress (Mod Init)"]
    H --> L["Update Progress (Assembly Load)"]
```

Sources:
- [Dependencies/MelonStartScreen/Core.cs:95-101]()
- [Dependencies/MelonStartScreen/Core.cs:248-286]()

## Version Compatibility

The start screen has specific Unity version compatibility:

- Minimum supported version: Unity 2018.1.0
- Maximum supported version: Unity 2020.3.21

The system uses version detection to determine if the start screen should be enabled, and selects appropriate rendering methods based on the detected Unity version.

Sources:
- [MelonLoader/InternalUtils/MelonStartScreen.cs:11-14]()
- [Dependencies/MelonStartScreen/Core.cs:43-45]()
- [Dependencies/MelonStartScreen/Core.cs:61-69]()

## Technical Implementation Notes

### Rendering Pipeline

The start screen renders directly to Unity's graphics device, intercepting the normal Unity rendering process during initialization:

1. `m_SetupPixelCorrectCoordinates` configures the coordinate system
2. `UI_Style.Render()` draws all UI elements
3. `GfxDevice.PresentFrame()` submits the frame to the graphics device

Sources:
- [Dependencies/MelonStartScreen/ScreenRenderer.cs:54-74]()

### Window Message Handling

The system intercepts window messages to handle:
- Window painting
- Mouse interactions
- Window resizing

This allows the start screen to remain responsive even while MelonLoader is busy loading mods.

Sources:
- [Dependencies/MelonStartScreen/Core.cs:188-245]()

## Conclusion

The MelonLoader start screen provides a polished loading experience with progress visualization and theming support. It integrates tightly with MelonLoader's core systems to provide real-time feedback during the mod loading process.

---

# Page: Building and Contributing

# Building and Contributing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/build.yml](.github/workflows/build.yml)
- [Directory.Build.props](Directory.Build.props)

</details>



This document provides guidance for developers who want to build MelonLoader from source or contribute to the project. It covers development environment setup, build processes, and contribution guidelines.

For detailed instructions specific to each platform, see [Building for Different Platforms](#6.1).

## Prerequisites

Before you begin, you'll need the following tools installed:

- .NET SDK 9.0 or newer (as specified in [.github/workflows/build.yml:24]())
- Git
- Visual Studio 2022, Visual Studio Code, or another .NET-compatible IDE

## Setting Up the Development Environment

1. Clone the repository:
   ```
   git clone https://github.com/LavaGang/MelonLoader.git
   cd MelonLoader
   ```

2. Restore dependencies:
   ```
   dotnet restore
   ```

## Building MelonLoader

### Basic Build Commands

MelonLoader supports building for different platforms and configurations:

For Windows x64 (Release):
```
dotnet build -c Release -p:RID="win-x64"
```

For Windows x86 (Release):
```
dotnet build -c Release -p:RID="win-x86"
```

For Linux x64 (Release):
```
dotnet build -c Release -p:RID="linux-x64"
```

For Debug configuration, replace `Release` with `Debug`.

### Output Location

Compiled binaries are placed in the `Output` directory following this structure:
```
Output/[Configuration]/[Platform]
```

For example, a Windows x64 Release build would be at `Output/Release/win-x64`.

## Build System Architecture

### Build Configuration Flow

```mermaid
graph TD
    A["Directory.Build.props"] --> B["MSBuild Configuration"]
    C["dotnet CLI"] --> B
    B --> D["Platform-specific Build"]
    
    D --> E["win-x64 Build (-p:RID=win-x64)"]
    D --> F["win-x86 Build (-p:RID=win-x86)"]
    D --> G["linux-x64 Build (-p:RID=linux-x64)"]
    
    E & F & G --> H["MLOutDir (Output/$(Configuration)/$(RuntimeIdentifier))"]
    
    I[".github/workflows/build.yml"] --> J["GitHub Actions CI"]
    J --> K["build_windows Job"]
    J --> L["build_linux Job"]
    K & L --> M["Upload Artifacts"]
    
    N["dotnet pack"] --> O["LavaGang.MelonLoader NuGet Package"]
```

Sources: [Directory.Build.props](), [.github/workflows/build.yml]()

### Build Process Flow

```mermaid
flowchart TD
    A["dotnet restore"] --> B["Configure Build Properties"]
    B --> C["Read Directory.Build.props"]
    C --> D["Set Platform-Specific Settings"]
    D --> E["Compile Core Components"]
    E --> F["Compile Platform-Specific Components"]
    F --> G["Copy Resources"]
    G --> H["Package Output Files"]
    
    subgraph "Platform-Specific Compilation"
        D --> I["win-x64 (WINDOWS, X64 constants)"]
        D --> J["win-x86 (WINDOWS constants)"]
        D --> K["linux-x64 (LINUX, X64 constants)"]
    end
```

Sources: [Directory.Build.props:24-39](), [.github/workflows/build.yml:29-30](), [.github/workflows/build.yml:88-89]()

## Project Configuration Details

MelonLoader uses MSBuild properties to configure the build process:

| Property | Description | Values |
|----------|-------------|--------|
| Version | Current version | 0.7.0 |
| Il2CppInteropVersion | Il2CppInterop dependency version | 1.4.6-ci.579 |
| RuntimeIdentifier | Target platform | win-x64, win-x86, linux-x64 |
| Configuration | Build configuration | Debug, Release |
| MLOutDir | Output directory | $(SolutionDir)/Output/$(Configuration)/$(RuntimeIdentifier) |
| DefineConstants | Platform-specific constants | X64, WINDOWS, LINUX |

Sources: [Directory.Build.props:2-39]()

## Platform-Specific Configurations

The build system adjusts settings based on the target platform:

### Windows-specific Settings
For Windows builds (`win-x64`, `win-x86`):
- Defines the `WINDOWS` constant
- Uses `.lib` file extension for libraries

### Linux-specific Settings
For Linux builds (`linux-x64`):
- Defines the `LINUX` constant
- Uses `lib` prefix and `.a` extension for libraries

### Architecture-specific Settings
For x64 architectures, the `X64` constant is defined.

Sources: [Directory.Build.props:24-39]()

## Contributing to MelonLoader

### Contribution Workflow

```mermaid
flowchart LR
    A["Fork Repository"] --> B["Clone Locally"]
    B --> C["Create Feature Branch"]
    C --> D["Make Changes"]
    D --> E["Build with dotnet build"]
    E --> F["Test Changes"]
    F --> G["Push to Fork"]
    G --> H["Create Pull Request"]
    H --> I["CI Builds via GitHub Actions"]
    I --> J["Code Review"]
    J --> K["Merge to Target Branch"]
```

### Pull Request Guidelines

When submitting a pull request:
- Ensure your code follows the project's coding style
- Add tests for new functionality
- Verify all existing tests pass
- Provide a clear description of the changes

The CI workflow automatically builds your changes for all supported platforms.

## Continuous Integration

MelonLoader uses GitHub Actions for continuous integration. The workflow builds the project for all supported platforms when changes are pushed to main branches (master, alpha-development, v0.6.0-rewrite) or when a pull request targets these branches.

### CI Build Process Diagram

```mermaid
flowchart TD
    A["GitHub Push/PR"] --> B["Trigger GitHub Actions"]
    B --> C[".github/workflows/build.yml"]
    
    C --> D["build_windows Job"]
    C --> E["build_linux Job"]
    
    D --> F["dotnet restore"]
    F --> G["Build Debug win-x64"]
    F --> H["Build Release win-x64"]
    F --> I["Build Debug win-x86"]
    F --> J["Build Release win-x86"]
    F --> K["Pack NuGet"]
    
    E --> L["dotnet restore"]
    L --> M["Build Debug linux-x64"]
    L --> N["Build Release linux-x64"]
    
    G --> O["Upload MelonLoader.Windows.x64.CI.Debug"]
    H --> P["Upload MelonLoader.Windows.x64.CI.Release"]
    I --> Q["Upload MelonLoader.Windows.x86.CI.Debug"]
    J --> R["Upload MelonLoader.Windows.x86.CI.Release"]
    K --> S["Upload MelonLoader.NuGet"]
    
    M --> T["Upload MelonLoader.Linux.x64.CI.Debug"]
    N --> U["Upload MelonLoader.Linux.x64.CI.Release"]
```

Sources: [.github/workflows/build.yml:15-103]()

## Creating a NuGet Package

To create a NuGet package:
```
dotnet pack -c Release
```

The package will be created in the output directory with the name format `LavaGang.MelonLoader.[version].nupkg`.

Sources: [.github/workflows/build.yml:65-72]()

## Versioning

MelonLoader uses semantic versioning. The current version is 0.7.0, defined in configuration files.

For CI builds (automated builds triggered by pushes or pull requests), a build number is appended to the version, creating versions like `0.7.0.123` or `0.7.0-ci.123`.

For manually triggered workflow builds, the version remains as the base version (e.g., `0.7.0`).

Sources: [Directory.Build.props:3](), [.github/workflows/build.yml:5-6](), [.github/workflows/build.yml:30]()

## Build Outputs

The build process produces different outputs depending on configuration and platform:

### Windows Builds (x64 and x86)
Produces:
- Bootstrapper DLLs
- Core MelonLoader libraries
- Support modules for different Unity backends

### Linux Builds (x64)
Produces Linux-compatible versions with appropriate native libraries.

### NuGet Package
Contains:
- Core MelonLoader libraries
- Dependencies
- Bootstrap files
- Used primarily for developer integration

## Common Build Issues and Solutions

### Missing Dependencies
If you encounter dependency errors, ensure you've run `dotnet restore` before building.

### Platform-Specific Issues
When building for a different platform than your host OS:
- On Windows: Linux builds might require WSL
- On Linux: Windows builds might have compatibility issues

For specific platform build instructions, see [Building for Different Platforms](#6.1).

---

# Page: Building for Different Platforms

# Building for Different Platforms

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/build.yml](.github/workflows/build.yml)
- [Directory.Build.props](Directory.Build.props)

</details>



This document provides technical instructions for building MelonLoader from source for different platforms. MelonLoader officially supports Windows (x86 and x64) and Linux (x64) platforms. For information about installing the pre-built MelonLoader binaries, see [Installation Guide](#1.1).

## Build System Overview

MelonLoader uses a platform-aware build system based on MSBuild and the .NET SDK. The build configuration automatically adapts to the target platform through properties defined in the Directory.Build.props file.

```mermaid
flowchart TD
    A["Build Process"] --> B{"Platform Detection"}
    B -->|"Windows"| C["Windows Build Configuration"]
    B -->|"Linux"| D["Linux Build Configuration"]
    
    C --> E["Define WINDOWS constant"]
    C --> F["Set win-x64/win-x86 RIDs"]
    C --> G["Use .lib extension"]
    
    D --> H["Define LINUX constant"]
    D --> I["Set linux-x64 RID"]
    D --> J["Use lib prefix and .a extension"]
    
    E & F & G --> K["Windows Output"]
    H & I & J --> L["Linux Output"]
```

Sources: [Directory.Build.props:11-39]()

## Prerequisites

Before building MelonLoader, ensure you have:

- .NET SDK 9.0 or higher
- Git for source code management
- Windows or Linux development environment

## Platform-Specific Configuration

The build process uses different configurations depending on the target platform:

| Feature | Windows | Linux |
|---------|---------|-------|
| Runtime Identifiers | win-x64, win-x86 | linux-x64 |
| Compiler Constants | WINDOWS, X64 (for x64 builds) | LINUX, X64 |
| Library Extensions | .lib | .a |
| Library Prefix | none | lib |

Sources: [Directory.Build.props:24-39]()

## Building for Windows

### Building Windows x64 Version

```bash
dotnet build -c Release -p:RID="win-x64"
```

The build output will be located in `Output/Release/win-x64`.

### Building Windows x86 Version

```bash
dotnet build -c Release -p:RID="win-x86"
```

The build output will be located in `Output/Release/win-x86`.

Sources: [.github/workflows/build.yml:29-45]()

## Building for Linux

To build for Linux x64:

```bash
dotnet build -c Release
```

When building on a Linux machine, the runtime identifier defaults to `linux-x64`. The build output will be located in `Output/Release/linux-x64`.

Sources: [.github/workflows/build.yml:87-103]()

## Building Process Diagram

The following diagram illustrates the complete build process with file paths and outputs:

```mermaid
flowchart TD
    A["dotnet build"] --> B{"MSBuild Process"}
    B --> C{"Check OS $([MSBuild]::IsOSUnixLike())"}
    
    C -->|"false (Windows)"| D["Set RuntimeIdentifiers=win-x64;win-x86"]
    C -->|"true (Linux)"| E["Set RuntimeIdentifiers=linux-x64"]
    
    D --> F["Set RID (win-x64 default)"]
    E --> G["Set RID (linux-x64)"]
    
    F & G --> H["Set MLOutDir (Output/Configuration/RuntimeIdentifier)"]
    
    H --> I{"Check RuntimeIdentifier"}
    I -->|"ends with -x64"| J["Define X64 constant"]
    
    I --> K{"Check Platform Type"}
    K -->|"linux-*"| L["Define LINUX constant\nSet LibPrefix=lib\nSet LibExt=.a"]
    K -->|"win-*"| M["Define WINDOWS constant\nSet LibExt=.lib"]
    
    L & M & J --> N["Build projects with configuration"]
    N --> O["Copy output to MLOutDir"]
```

Sources: [Directory.Build.props:11-39](), [.github/workflows/build.yml:27-39](), [.github/workflows/build.yml:87-97]()

## CI/CD Pipeline

MelonLoader uses GitHub Actions for continuous integration and delivery. The workflow defined in `.github/workflows/build.yml` automates building for all supported platforms.

```mermaid
flowchart TD
    A["GitHub Actions Workflow"] --> B["build_windows job"]
    A --> C["build_linux job"]
    
    subgraph "Windows Build Process"
        B --> D["setup-dotnet@v4\n(dotnet-version: 9.0.x)"]
        D --> E["dotnet restore"]
        E --> F["Build Debug win-x64"]
        E --> G["Build Release win-x64"]
        E --> H["Build Debug win-x86"]
        E --> I["Build Release win-x86"]
        F & G & H & I --> J["Pack NuGet package"]
        J --> K["Upload Artifacts"]
    end
    
    subgraph "Linux Build Process"
        C --> L["setup-dotnet@v4\n(dotnet-version: 9.0.x)"]
        L --> M["dotnet restore"]
        M --> N["Build Debug linux-x64"]
        M --> O["Build Release linux-x64"]
        N & O --> P["Upload Artifacts"]
    end
```

Sources: [.github/workflows/build.yml:15-103]()

## Build Outputs

The build process creates the following artifacts for each platform:

| Platform | Configuration | Output Path | 
|----------|---------------|-------------|
| Windows x64 | Debug | Output/Debug/win-x64 |
| Windows x64 | Release | Output/Release/win-x64 |
| Windows x86 | Debug | Output/Debug/win-x86 |
| Windows x86 | Release | Output/Release/win-x86 |
| Linux x64 | Debug | Output/Debug/linux-x64 |
| Linux x64 | Release | Output/Release/linux-x64 |

Sources: [Directory.Build.props:19]()

## NuGet Package

In addition to platform-specific binaries, the Windows build process also creates a NuGet package:

```bash
dotnet pack --no-build -c Release -p:Version="0.7.0"
```

The package is created as `LavaGang.MelonLoader.0.7.0.nupkg` and stored in the Windows x64 output directory.

Sources: [.github/workflows/build.yml:65-72]()

## Cross-Platform Development Considerations

When contributing to MelonLoader, be aware of these cross-platform considerations:

1. **Path separators**: Use `Path.Combine()` instead of hardcoded separators for cross-platform compatibility
2. **File system case sensitivity**: Linux file systems are case-sensitive while Windows are not
3. **Line endings**: Use Git's configured line ending settings to manage CRLF/LF differences
4. **Conditional compilation**: Use the platform-specific constants (`WINDOWS`, `LINUX`, `X64`) for platform-specific code

## Troubleshooting Common Build Issues

| Issue | Solution |
|-------|----------|
| Build fails with missing dependencies | Run `dotnet restore` to restore all package dependencies |
| Wrong platform being built | Explicitly specify the runtime identifier with `-p:RID="win-x64"` |
| Output files not found | Check the `Output/[Configuration]/[RuntimeIdentifier]` directory |
| NuGet package errors | Ensure you're building in Release configuration first |

---

# Page: Troubleshooting

# Troubleshooting

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [Dependencies/CompatibilityLayers/Demeo/Demeo.csproj](Dependencies/CompatibilityLayers/Demeo/Demeo.csproj)
- [Dependencies/Il2CppAssemblyGenerator/Il2CppAssemblyGenerator.csproj](Dependencies/Il2CppAssemblyGenerator/Il2CppAssemblyGenerator.csproj)
- [Dependencies/Il2CppAssemblyGenerator/Packages/Il2CppInterop.cs](Dependencies/Il2CppAssemblyGenerator/Packages/Il2CppInterop.cs)
- [Dependencies/Il2CppAssemblyGenerator/Packages/UnityDependencies.cs](Dependencies/Il2CppAssemblyGenerator/Packages/UnityDependencies.cs)
- [Dependencies/MelonStartScreen/MelonStartScreen.csproj](Dependencies/MelonStartScreen/MelonStartScreen.csproj)
- [Dependencies/MelonStartScreen/ProgressParser.cs](Dependencies/MelonStartScreen/ProgressParser.cs)
- [Dependencies/SupportModules/Il2Cpp/Il2Cpp.csproj](Dependencies/SupportModules/Il2Cpp/Il2Cpp.csproj)
- [Dependencies/SupportModules/Mono/Mono.csproj](Dependencies/SupportModules/Mono/Mono.csproj)
- [MelonLoader/InternalUtils/UnityInformationHandler.cs](MelonLoader/InternalUtils/UnityInformationHandler.cs)
- [MelonLoader/MelonLaunchOptions.cs](MelonLoader/MelonLaunchOptions.cs)
- [MelonLoader/MelonLoader.csproj](MelonLoader/MelonLoader.csproj)
- [MelonLoader/MelonUtils.cs](MelonLoader/MelonUtils.cs)
- [README.md](README.md)

</details>



This guide provides solutions for common issues encountered when using MelonLoader, the universal mod loader for Unity games. It covers installation problems, startup errors, mod loading failures, and platform-specific issues. For information about installing MelonLoader, see [Installation Guide](#1.1).

## Common Issues Overview

```mermaid
flowchart TD
    Start["Start Troubleshooting"]
    InstallIssue["Installation Issues"]
    StartupIssue["Startup Issues"]
    ModIssue["Mod Loading Issues"]
    Il2CppIssue["Il2Cpp Assembly Generation Issues"]
    RuntimeIssue["Runtime Issues"]
    PlatformIssue["Platform-Specific Issues"]
    
    Start --> A{"Problem Type?"}
    
    A --> |"Game won't launch"| InstallIssue
    A --> |"Game crashes at startup"| StartupIssue
    A --> |"Mods not loading"| ModIssue
    A --> |"Errors during assembly generation"| Il2CppIssue
    A --> |"Crashes during gameplay"| RuntimeIssue
    A --> |"Issues on Linux/Wine"| PlatformIssue
    
    InstallIssue --> B{"Check Installation"}
    B --> |"Wrong location"| B1["Move files to correct location"]
    B --> |"Missing files"| B2["Reinstall MelonLoader"]
    B --> |"Missing dependencies"| B3["Install required dependencies"]
    
    StartupIssue --> C{"Check Startup"}
    C --> |"Incompatible Unity version"| C1["Check compatibility"]
    C --> |"Console errors"| C2["Check logs in MelonLoader/Logs"]
    C --> |"Assembly generation failure"| C3["Regenerate assemblies"]
    
    ModIssue --> D{"Check Mods"}
    D --> |"Wrong folder"| D1["Place mods in Mods folder"]
    D --> |"Incompatible versions"| D2["Update mods or MelonLoader"]
    D --> |"Missing dependencies"| D3["Install required mod dependencies"]
    
    Il2CppIssue --> E{"Check Assembly Generation"}
    E --> |"Game update broke compatibility"| E1["Use latest MelonLoader version"]
    E --> |"Deobfuscation issues"| E2["Force regeneration with launch option"]
    E --> |"Failed generation"| E3["Check logs and network connection"]
    
    RuntimeIssue --> F{"Check Runtime"}
    F --> |"Mod conflicts"| F1["Disable mods one by one to find conflict"]
    F --> |"Memory issues"| F2["Check for memory leaks in mods"]
    F --> |"Unity errors"| F3["Check game logs for Unity exceptions"]
    
    PlatformIssue --> G{"Check Platform"}
    G --> |"Wine/Proton issues"| G1["Use specific Wine versions"]
    G --> |"Linux compatibility"| G2["Check Linux-specific instructions"]
    G --> |"File path issues"| G3["Avoid non-ASCII characters in paths"]
```

Sources: [README.md](), [CHANGELOG.md]()

## Installation Issues

### Incorrect Installation Path

MelonLoader must be installed in the game's installation folder, not in a subfolder or elsewhere.

**Solution:** Ensure that:
- `version.dll` (or other proxy DLL) is in the game's root folder
- The `MelonLoader` folder is directly in the game's root folder

### Missing Dependencies

MelonLoader requires specific dependencies based on the game type:

- **Il2Cpp Games**: .NET 6.0 Desktop Runtime is required
- **Mono Games**: No additional dependencies required

**Solution:** Install the necessary dependencies from [Microsoft's .NET download page](https://dotnet.microsoft.com/en-us/download/dotnet/6.0#runtime-6.0.15).

### Proxy DLL Issues

MelonLoader uses a proxy DLL to load itself. Games may require a specific proxy DLL name.

**Solution:** If the default `version.dll` doesn't work, try renaming it to one of these alternative names:
- winhttp.dll
- winmm.dll
- dinput.dll
- dinput8.dll
- dsound.dll
- d3d8.dll
- d3d9.dll
- d3d10.dll
- d3d11.dll
- d3d12.dll
- ddraw.dll
- msacm32.dll

Sources: [README.md:220-248]()

### Non-ASCII Characters in Path

MelonLoader can have issues with non-ASCII characters in file paths.

**Solution:** Install your game in a location without non-ASCII characters in the path.

Sources: [CHANGELOG.md:464-465](), [MelonUtils.cs:422-427]()

## Startup Issues

### Game Fails to Close

Some games may hang when trying to close after using MelonLoader.

**Solution:** Use the `--quitfix` launch option or set `force_quit = true` in the loader config.

```mermaid
flowchart LR
    A["Game hanging on exit"] --> B{"Launch with '--quitfix'"}
    B -->|"Works"| C["Problem solved"]
    B -->|"Still hangs"| D["Edit UserData/Loader.cfg\nSet force_quit = true"]
```

Sources: [README.md:189](), [README.md:137]()

### MelonLoader Debug Logs

If you're experiencing issues, enabling debug mode can provide more detailed information.

**Solution:** Launch with `--melonloader.debug` or set `debug_mode = true` in the loader config.

Sources: [README.md:194](), [README.md:135]()

### Hidden Console or Warnings

Missing important console information can make troubleshooting difficult.

**Solution:**
- To show the console: Set `hide_console = false` in loader config
- To show warnings: Set `hide_warnings = false` in loader config

Sources: [README.md:193](), [README.md:192](), [README.md:148-149]()

## Il2Cpp Assembly Generation Issues

The assembly generation process is critical for Il2Cpp games and can fail for various reasons.

```mermaid
flowchart TD
    A["Il2Cpp Assembly Generation"] --> B{"Check process"}
    B -->|"Failed to download dependencies"| C["Check network connection\nor use offline mode"]
    B -->|"Failed to generate assemblies"| D["Force regeneration"]
    B -->|"Deobfuscation issues"| E["Try custom regex or\nmanual mapping"]
    
    C --> F["Use '--melonloader.agfoffline'\nor set force_offline_generation = true"]
    D --> G["Use '--melonloader.agfregenerate'\nor set force_regeneration = true"]
    E --> H["Use '--melonloader.agfregex'\nor set force_generator_regex"]
```

### Failed to Download Dependencies

If MelonLoader cannot download the required packages for assembly generation:

**Solution:** 
- Check your internet connection
- Use the offline mode: `--melonloader.agfoffline` or set `force_offline_generation = true` in config

Sources: [README.md:207](), [README.md:164-165](), [MelonLaunchOptions.cs:181-182]()

### Failed Generation

If the assembly generation process fails:

**Solution:**
1. Check the logs in `MelonLoader/Logs`
2. Force regeneration with `--melonloader.agfregenerate` or set `force_regeneration = true` in config
3. Update to the latest MelonLoader version

Sources: [README.md:208](), [README.md:167-168](), [MelonLaunchOptions.cs:178-179]()

### Deobfuscation Issues

Games with heavy obfuscation may have issues with assembly generation.

**Solution:**
- Try specifying a custom regex with `--melonloader.agfregex` or `force_generator_regex` in config
- For specific games that have official mapping files, ensure proper setup

Sources: [README.md:209](), [README.md:166](), [MelonLaunchOptions.cs:187-188](), [Il2CppAssemblyGenerator/Packages/Il2CppInterop.cs:49-50]()

## Mod Loading Issues

### Mods in Wrong Location

Mods must be placed in the correct folders to be loaded.

**Solution:**
- Plugins go in the `Plugins` folder in your game's installation directory
- Mods go in the `Mods` folder in your game's installation directory

Sources: [README.md:32-33]()

### Incompatible Mods

Mods may be incompatible with your game version, MelonLoader version, or with each other.

**Solution:**
1. Check mod requirements against your game and MelonLoader versions
2. Update mods to compatible versions
3. Check for mod conflicts by disabling mods one by one

### Missing Dependencies

Some mods require dependencies or specific files to function.

**Solution:**
1. Read mod documentation to identify required dependencies
2. Place required DLLs in the `UserLibs` folder for shared libraries
3. Check the log for errors about missing types or assemblies

Sources: [MelonUtils.cs:42-46]()

### Incorrectly Built Mods

Mods must follow MelonLoader's structure to be detected.

**Solution:** Verify that mods:
1. Have correct MelonInfo attributes
2. Inherit from MelonMod or MelonPlugin
3. Are compiled against the correct MelonLoader version

```mermaid
flowchart TD
    A["Mod Not Loading"] --> B{"Check mod location"}
    B -->|"Wrong folder"| C["Move to Mods folder"]
    B -->|"Correct folder"| D{"Check logs"}
    
    D -->|"Missing dependency"| E["Install dependency"]
    D -->|"Version mismatch"| F["Update mod or MelonLoader"]
    D -->|"Initialization error"| G["Check for errors in OnApplicationStart"]
    D -->|"No errors found"| H["Contact mod developer"]
```

## Game-Specific Issues

### Unity Version Compatibility

MelonLoader works with different Unity engine versions, but some require special handling.

**Solution:**
- If MelonLoader misdetects the Unity version, specify it manually with `--melonloader.unityversion` or `version_override` in config
- For very old or new Unity versions, check if you need the latest MelonLoader version

Sources: [README.md:206](), [README.md:160-161](), [UnityInformationHandler.cs:45-46]()

### Game Compatibility Layers

Some games require specific compatibility layers to work with MelonLoader.

**Solution:**
- Check if your game has a specific compatibility layer (like Demeo)
- Update to the latest MelonLoader version which may have improved compatibility

Sources: [CHANGELOG.md:28-29](), [CHANGELOG.md:33-34](), [Dependencies/CompatibilityLayers/Demeo/Demeo.csproj]()

## Platform-Specific Issues

### Windows Issues

#### Non-System32 Issues

**Problem:** MelonLoader can't find System32 when Windows is not installed on the C: drive.

**Solution:** Update to MelonLoader 0.6.2 or newer.

Sources: [CHANGELOG.md:182]()

### Linux and Wine/Proton Issues

MelonLoader supports Linux via Wine/Proton as well as native Linux support.

```mermaid
flowchart TD
    A["Linux/Wine Issues"] --> B{"Identify problem type"}
    
    B -->|"Game crashes immediately"| C["Check Wine/Proton version"]
    B -->|"Assembly generation fails"| D["Try offline mode"]
    B -->|"TLS/Network issues"| E["Check TLS compatibility"]
    B -->|"Console display issues"| F["Check console encoding"]
    
    C --> G["Try a different Wine version"]
    D --> H["Use '--melonloader.agfoffline'"]
    E --> I["Update to latest MelonLoader"]
    F --> J["Set UTF-8 encoding"]
```

#### Wine/Proton Crashes

**Problem:** Some games may crash under Wine or Steam Proton.

**Solution:**
1. Try different Wine/Proton versions
2. Use `--melonloader.agfoffline` to avoid network issues during assembly generation
3. Update to the latest MelonLoader version with improved Wine compatibility

Sources: [CHANGELOG.md:8-9](), [CHANGELOG.md:456-457](), [MelonUtils.cs:531-549]()

#### Linux Console Encoding

**Problem:** Console text may not display correctly on Linux.

**Solution:** MelonLoader 0.7.0+ uses UTF-8 encoding for the console which should fix most display issues.

Sources: [CHANGELOG.md:59]()

## Common Error Messages

### "Unable to load XXXX: File not found"

**Problem:** MelonLoader cannot find a required native or managed library.

**Solution:**
1. Ensure all required files are in the correct locations
2. Check for antivirus or security software blocking access
3. Verify the game installation is complete and not corrupted

### "Assembly Generation Failed"

**Problem:** Il2Cpp assembly generation process failed.

**Solution:**
1. Check the logs for specific errors
2. Force regeneration with `--melonloader.agfregenerate`
3. Try offline mode with `--melonloader.agfoffline`
4. Update to the latest MelonLoader version

Sources: [README.md:207-208](), [Il2CppAssemblyGenerator/Packages/Il2CppInterop.cs:79-84]()

### "Failed to resolve assembly: XXX"

**Problem:** MelonLoader cannot find a required assembly for a mod.

**Solution:**
1. Install the missing assembly in the UserLibs folder
2. Update the mod to a compatible version
3. Check if the mod has specific installation instructions

Sources: [MelonUtils.cs:298-314]()

### "Type XXX not found in assembly"

**Problem:** A mod is trying to use a type that doesn't exist in the current assemblies.

**Solution:**
1. Verify the mod is compatible with your game version
2. Check if assembly generation was successful
3. Update the mod to a compatible version

## Using Config Files for Troubleshooting

MelonLoader has a config file at `./UserData/Loader.cfg` which provides troubleshooting options without needing launch arguments.

Key settings for troubleshooting:

```toml
[loader]
debug_mode = true         # Enables detailed logging
force_quit = false        # Enables quit fix for hanging games
disable_start_screen = false  # Disables start screen

[console]
hide_warnings = false     # Shows warnings
hide_console = false      # Shows console
console_on_top = false    # Keeps console on top

[logs]
max_logs = 10             # Sets maximum log files to keep

[unityengine]
force_offline_generation = false  # Forces offline assembly generation
force_regeneration = false        # Forces assembly regeneration
```

Sources: [README.md:125-176]()

## Log Analysis

MelonLoader creates logs in the `MelonLoader/Logs` folder. These logs are crucial for troubleshooting.

### Important Log Files

- **Latest.log**: Most recent MelonLoader log
- **MelonLoader.xxx.log**: Archived logs
- **Il2CppAssemblyGenerator.xxx.log**: Logs from assembly generation

### Key Information in Logs

1. Unity version information
2. Game name, developer, and version
3. Loaded mods and plugins
4. Errors during mod initialization
5. Assembly generation errors

```mermaid
flowchart TD
    A["Log Analysis"] --> B{"Check log files"}
    
    B --> C["Latest.log"]
    B --> D["Il2CppAssemblyGenerator log"]
    B --> E["Game-specific logs"]
    
    C --> F["Look for errors (ERROR:)"]
    C --> G["Look for warnings (WARNING:)"]
    C --> H["Check mod initialization"]
    
    D --> I["Check assembly generation steps"]
    D --> J["Look for network issues"]
    D --> K["Look for deobfuscation issues"]
    
    E --> L["Check for Unity exceptions"]
    E --> M["Look for game-specific errors"]
```

Sources: [README.md:30-31](), [UnityInformationHandler.cs:66-72]()

## Advanced Troubleshooting

### Using Launch Options

MelonLoader provides various launch options for troubleshooting:

| Launch Option | Purpose |
|---------------|---------|
| `--no-mods` | Launch without loading mods or plugins |
| `--quitfix` | Fix hanging process issues |
| `--melonloader.debug` | Enable debug mode |
| `--melonloader.hideconsole` | Hide the console |
| `--melonloader.hidewarnings` | Hide warnings |
| `--melonloader.agfoffline` | Force offline assembly generation |
| `--melonloader.agfregenerate` | Force assembly regeneration |

Sources: [README.md:187-210](), [MelonLaunchOptions.cs:34-96]()

### Disabling Specific Mods

To identify problematic mods:

1. Temporarily rename the extension of suspect mods from `.dll` to `.dll.disabled`
2. Start the game and check if the issue persists
3. If the issue is resolved, re-enable mods one by one to identify the problematic one

### Clean Installation

If all else fails, perform a clean installation:

1. Remove MelonLoader completely (see the [Un-Install section](#1.1))
2. Delete the following folders:
   - Mods
   - Plugins
   - UserData
   - UserLibs
3. Reinstall MelonLoader using the installer or manual method

Sources: [README.md:111-122]()

## Reporting Issues

If you've tried the troubleshooting steps and still have issues:

1. Gather information:
   - MelonLoader version
   - Game name and version
   - Unity version (from logs)
   - Detailed description of the issue
   - Steps to reproduce
   - Log files from MelonLoader/Logs

2. Report the issue:
   - GitHub: [MelonLoader Issues](https://github.com/LavaGang/MelonLoader/issues)
   - Discord: [MelonLoader Discord](https://discord.gg/2Wn3N2P)

Sources: [README.md:13]()

---

# Page: Version History

# Version History

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [Dependencies/CompatibilityLayers/Demeo/Demeo.csproj](Dependencies/CompatibilityLayers/Demeo/Demeo.csproj)
- [Dependencies/Il2CppAssemblyGenerator/Il2CppAssemblyGenerator.csproj](Dependencies/Il2CppAssemblyGenerator/Il2CppAssemblyGenerator.csproj)
- [Dependencies/MelonStartScreen/MelonStartScreen.csproj](Dependencies/MelonStartScreen/MelonStartScreen.csproj)
- [Dependencies/SupportModules/Il2Cpp/Il2Cpp.csproj](Dependencies/SupportModules/Il2Cpp/Il2Cpp.csproj)
- [Dependencies/SupportModules/Mono/Mono.csproj](Dependencies/SupportModules/Mono/Mono.csproj)
- [MelonLoader/MelonLoader.csproj](MelonLoader/MelonLoader.csproj)
- [MelonLoader/Properties/BuildInfo.cs](MelonLoader/Properties/BuildInfo.cs)

</details>



This page provides a comprehensive history of MelonLoader versions, documenting the evolution of features, improvements, and architectural changes from its earliest releases to the present. This timeline serves as both a historical record and a reference to understand when specific capabilities were introduced or modified.

## Versioning System

MelonLoader follows the Semantic Versioning (SemVer) specification for version numbering, as implemented in the BuildInfo class.

```mermaid
graph LR
    A["Version Number"] --> B["Major Version"]
    A --> C["Minor Version"]
    A --> D["Patch Version"]
    A --> E["Build Tag (Optional)"]
    B --> F["Breaking Changes"]
    C --> G["New Features (Backward Compatible)"]
    D --> H["Bug Fixes (Backward Compatible)"]
    E --> I["ci.XXXX for Pre-release Builds"]
```

MelonLoader's version numbering is managed in the BuildInfo class, which extracts version components from the assembly and constructs a SemVer object.

Sources: [MelonLoader/Properties/BuildInfo.cs:1-25]()

## Version Timeline

```mermaid
gantt
    title "MelonLoader Major Version Timeline"
    dateFormat  YYYY-MM
    axisFormat %Y
    
    section "v0.0.x"
    Initial Releases           :2020-01, 2020-05
    
    section "v0.1.x"
    Core Functionality         :2020-05, 2020-07
    
    section "v0.2.x"
    Enhanced Features          :2020-07, 2020-11
    
    section "v0.3.x"
    Architecture Improvements  :2020-11, 2021-01
    
    section "v0.4.x"
    Stability & Extensions     :2021-01, 2021-09
    
    section "v0.5.x"
    Major Refactoring          :2021-09, 2022-05
    
    section "v0.6.x"
    Multi-platform Support     :2022-05, 2023-06
    
    section "v0.7.x"
    Current Development        :2023-06, 2024-07
```

## Key Feature Evolution

```mermaid
graph TD
    v01["v0.1.0 (Initial Release)"]
    v02["v0.2.0 (Enhanced Core)"]
    v03["v0.3.0 (Improved Architecture)"]
    v04["v0.4.0 (Extended Features)"]
    v05["v0.5.0 (Major Refactoring)"]
    v06["v0.6.0 (Multi-platform)"]
    v07["v0.7.0 (Current)"]
    
    v01 --> v02
    v02 --> v03
    v03 --> v04
    v04 --> v05
    v05 --> v06
    v06 --> v07
    
    v01 -- "Basic Mod Loading" --> F1["Core Mod System"]
    v02 -- "Enhanced Compatibility" --> F2["Expanded Game Support"]
    v03 -- "Architecture Redesign" --> F3["Improved Performance"]
    v04 -- "Framework Extensions" --> F4["Additional Features"]
    v05 -- "Code Restructuring" --> F5["MelonEvents System"]
    v06 -- "Linux Support" --> F6["Cross-Platform Capability"]
    v07 -- "NAOT Compilation" --> F7["Enhanced Performance"]
```

## Detailed Version History

### v0.7.0 (Current)

**Key Improvements:**
- Updated Unity Dependencies to use the new automated repository
- Reworked Bootstrap and Proxy to use NAOT Compilation
- Implemented Loader Config system
- Changed Console Encoding to UTF8
- Improved Mono Library Initialization
- Implemented Pre-Scan of Melon Folders to fix Load Order

**Technical Enhancements:**
- Fixed issues with MelonProxy and executable paths
- Fixed Il2CppAssemblyGenerator ignoring the agfregenerate launch option
- Fixed problems with folder scanning and module pathing
- Updated Cpp2IL to 2022.1.0-pre-release.19
- Updated Il2CppInterop to 1.4.6-ci.585
- Updated system libraries to version 9.0.0
- Made all Obsolete Members into Errors

Sources: [CHANGELOG.md:42-67]()

### v0.6.x Series

#### v0.6.6
- Updated Il2CppInterop to 1.4.6-ci.579
- Implemented RegisterTypeInIl2CppWithInterfaces attribute
- Implemented Recursive Melon Folders with extended UserLib Resolving
- Reimplemented NetFramework Variant of Cpp2IL as fallback
- Standardized Assembly Searching and Resolving
- Reworked various components for better stability and compatibility

Sources: [CHANGELOG.md:71-103]()

#### v0.6.5
- Updated Il2CppInterop to 1.4.6-ci.545
- Updated Cpp2IL to 2022.1.0-pre-release.18
- Updated various core libraries (AsmResolver, AssetRipper.VersionUtilities, etc.)
- Implemented launch options for Cpp2IL processors
- Implemented ICallInjector for handling Unity internal calls
- Fixed numerous issues with native logs, preload modules, and assembly resolving

Sources: [CHANGELOG.md:107-143]()

#### v0.6.4
- Removed Analytics Blocker component (moved to a separate plugin)
- Updated Cpp2IL to 2022.1.0-pre-release.15

Sources: [CHANGELOG.md:146-150]()

#### v0.6.3
- Updated NuGet Packages, Cpp2IL, and Il2CppInterop
- Fixed referenced DLLs resolution issues
- Fixed Proxy functionality and LoadLibrary failures
- Reimplemented Log Caching and Logs folder
- Improved error handling and garbage collection
- Rewrote the Demeo Compatibility Layer

Sources: [CHANGELOG.md:154-172]()

#### v0.6.2
- Added compatibility layer for EOS (Epic Online Services)
- Updated Cpp2IL, Tomlet, and other components
- Fixed various issues including Proxy path finding, logger hash verification
- Improved thread safety for DAB

Sources: [CHANGELOG.md:175-187]()

#### v0.6.1
- Refactored Bootstrap for more informative errors
- Updated classdata.tpk to fix game version reading issues
- Deprecated NativeHooks in favor of new utility class
- Updated MonoMod to fix issues with old Mono Games
- Fixed compatibility issues for certain Mono Games

Sources: [CHANGELOG.md:190-198]()

#### v0.6.0
**Major Changes:**
- Added Linux Support
- Switched runtime to .NET 6 CoreCLR for Il2Cpp Games
- Moved logic from Native to Managed code
- Replaced Unhollower with Il2CppInterop
- Rewrote Proxy & Bootstrap components
- Added full RGB color support in console
- Added MelonEnvironment class

Sources: [CHANGELOG.md:201-216](), [MelonLoader/MelonLoader.csproj:1-68](), [Dependencies/SupportModules/Il2Cpp/Il2Cpp.csproj:1-46]()

### v0.5.x Series

#### v0.5.7
- Fixed MelonEvent registration sorting and priority
- Updated Start Screen Signatures
- Updated Class Data TPK
- Updated Cpp2IL to v2022.1.0-pre-release.8
- Added Launch Option Logging
- Added new MelonInfo constructors
- Setup Compatibility Layer for BONEWORKS and BONELAB
- Rewrote ServerCertificateValidation Fix to use Reflection

Sources: [CHANGELOG.md:219-238]()

#### v0.5.5 - v0.5.6
- Rewrote the Proxy component
- Updated multiple core libraries
- Removed Game Blacklist
- Rewritten the Melons loader
- Added MelonEvents and MelonModules systems
- Added MelonAssemblies
- Fixed compatibility issues with Demeo
- Updated to Il2CppAssemblyUnhollower v0.4.18.0
- Implemented TLS Certificate Validation Fix

Sources: [CHANGELOG.md:241-281]()

#### v0.5.4
- Modified VerifyLoaderVersion Attribute for SemVer spec compatibility
- Rewrote Unity Information Handling with AssetsTools.NET
- Improved exception handling in various components
- Enhanced Start Screen customization options
- Fixed issues with Melon preferences handling
- Updated to Il2CppAssemblyUnhollower v0.4.18.0
- Implemented TLS certificate validation fixes

Sources: [CHANGELOG.md:284-340]()

#### v0.5.3
- Updated multiple core libraries (HarmonyX, Tomlet, etc.)
- Updated Cpp2IL to v2022.0.0
- Fixed connection issues with Demeo
- Improved Start Screen functionality
- Added customization options for Start Screen elements
- Removed ZIP loading for Plugins and Mods folders
- Added MelonID Attribute for Melons
- Enhanced MelonPreferences functionality

Sources: [CHANGELOG.md:343-420]()

#### v0.5.2 - v0.5.1
- Fixed issues with launch options and bootstrap loading
- Improved console coloring
- Fixed startup crashes under Wine/Proton
- Fixed preference loading

Sources: [CHANGELOG.md:423-446]()

#### v0.5.0
**Key Improvements:**
- Updated HarmonyX to v2.6.1 and other core libraries
- Added User Libs Directory and Assembly Resolver
- Implemented MonoResolveManager for assembly resolving
- Added Start Screen component
- Improved compatibility with Wine/Proton
- Added MelonLogger error overloads for Exceptions
- Implemented SemVer Library

Sources: [CHANGELOG.md:449-522](), [Dependencies/MelonStartScreen/MelonStartScreen.csproj:1-24]()

### v0.4.x Series

Key improvements across v0.4.0 to v0.4.3:
- Fixed various issues with assembly loading and scanning
- Updated Il2CppDumper and Cpp2IL components
- Added game version detection to console title
- Implemented Analytics Blocker
- Added Wine Detection to Operating System Check
- Improved Assembly Generator functionality
- Added Among Us Deobfuscation Mapping
- Added color support to MelonPreferences
- Implemented Compatibility Layer system

Sources: [CHANGELOG.md:525-588]()

### v0.3.0 and Earlier

These earlier versions established the foundation for MelonLoader's architecture:
- v0.3.0: Major architecture improvements
- v0.2.x: Core functionality enhancements and expanded game support
- v0.1.0: Initial stable release with basic mod loading capability
- v0.0.x: Experimental early releases

Sources: [CHANGELOG.md:591-692]()

## Component Evolution

```mermaid
graph TD
    subgraph "v0.7.0 (Current)"
        NET6["CoreCLR (.NET 6)"]
        Il2CppInterop["Il2CppInterop"]
        NAOT["NAOT Compilation"]
        Linux["Multi-Platform Support"]
        LoaderConfig["Loader Config System"]
    end
    
    subgraph "v0.6.0"
        CoreCLR[".NET 6 Runtime"]
        Il2Cpp6["Il2CppInterop"]
        LinuxSupport["Linux Support"]
        ManagedLogic["Managed-focused Logic"]
    end
    
    subgraph "v0.5.0"
        StartScreen["MelonStartScreen"]
        MelonEvents["MelonEvents System"]
        MonoResolve["MonoResolveManager"]
        UserLibs["User Libs Directory"]
    end
    
    subgraph "v0.4.0"
        AnalyticsBlock["Analytics Blocker"]
        GameVersion["Game Version Detection"]
        DeobfuscationMap["Deobfuscation Mapping"]
    end
    
    subgraph "v0.3.0"
        ArchImprovements["Architecture Improvements"]
    end
    
    subgraph "v0.2.0"
        EnhancedCore["Enhanced Core Functionality"]
    end
    
    subgraph "v0.1.0"
        BasicMods["Basic Mod Loading"]
    end
    
    BasicMods --> EnhancedCore
    EnhancedCore --> ArchImprovements
    ArchImprovements --> AnalyticsBlock & GameVersion & DeobfuscationMap
    AnalyticsBlock & GameVersion & DeobfuscationMap --> StartScreen & MelonEvents & MonoResolve & UserLibs
    StartScreen & MelonEvents & MonoResolve & UserLibs --> CoreCLR & Il2Cpp6 & LinuxSupport & ManagedLogic
    CoreCLR & Il2Cpp6 & LinuxSupport & ManagedLogic --> NET6 & Il2CppInterop & NAOT & Linux & LoaderConfig
```

Sources: [CHANGELOG.md:1-692](), [MelonLoader/MelonLoader.csproj:1-68](), [Dependencies/Il2CppAssemblyGenerator/Il2CppAssemblyGenerator.csproj:1-21](), [Dependencies/SupportModules/Il2Cpp/Il2Cpp.csproj:1-46](), [Dependencies/SupportModules/Mono/Mono.csproj:1-23]()

## Dependencies Evolution

| Version | Key Dependencies | Major Frameworks | Notable Changes |
|---------|------------------|------------------|-----------------|
| v0.7.0  | Il2CppInterop 1.4.6-ci.585, Cpp2IL 2022.1.0-pre-release.19, HarmonyX 2.10.2, Tomlet 5.4.0 | .NET 6, .NET 3.5 | Added System.Configuration.ConfigurationManager 8.0.1 |
| v0.6.x  | Il2CppInterop (multiple), Cpp2IL 2022.1.0-pre-release variants | .NET 6, .NET 3.5 | Transition to .NET 6 for Il2Cpp games |
| v0.5.x  | Il2CppAssemblyUnhollower 0.4.16+, HarmonyX 2.6.1+, Tomlet 2.1.0+ | .NET Framework | Introduction of AssetsTools.NET |
| v0.4.x  | Il2CppAssemblyUnhollower, Il2CppDumper, Cpp2IL early versions | .NET Framework | Transition from Il2CppDumper to Cpp2IL |
| v0.3.0  | Early dependency versions | .NET Framework | Architecture improvements |
| ≤ v0.2.x | Basic dependencies | .NET Framework | Foundation components |

Sources: [MelonLoader/MelonLoader.csproj:1-68](), [Dependencies/Il2CppAssemblyGenerator/Il2CppAssemblyGenerator.csproj:1-21](), [CHANGELOG.md:1-692]()

## Launch Options Evolution

MelonLoader's command-line options have expanded significantly across versions to provide greater control over its behavior. Key launch options introduced in different versions include:

- v0.7.0: `--melonloader.agfregenerate` for forcing Il2CppAssemblyGenerator regeneration
- v0.6.x: Various `--cpp2il` options, `--melonloader.basedir` for specifying base directory
- v0.5.x: `--melonloader.disablestartscreen`, `--melonloader.agfoffline` for offline mode
- v0.4.x: `--melonloader.consoledst` for console title customization
- Earlier: Basic runtime control options

These options reflect MelonLoader's increasing sophistication and configurability over time.

Sources: [CHANGELOG.md:47](), [CHANGELOG.md:116-118](), [CHANGELOG.md:472](), [CHANGELOG.md:570]()