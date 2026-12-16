<!-- source: DeepWiki mcp.deepwiki.com · repo Perfare/Zygisk-Il2CppDumper · page 6 Installation and Usage · fetched 2026-11-16 -->

# Installation and Usage

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [README.zh-CN.md](README.zh-CN.md)

</details>



This document provides step-by-step instructions for installing and using the Zygisk-Il2CppDumper module to extract IL2CPP metadata from Unity games at runtime. For detailed information about building the module from source, see [Building the Module](#5).

## Prerequisites

Before installation, ensure you have:

1. A device with Magisk v24 or later installed
2. Zygisk enabled in Magisk settings

Sources: [README.md:7]()

## Building the Module

There are two methods to build the Zygisk-Il2CppDumper module:

### GitHub Actions Method

This is the simplest method that requires no local development environment:

1. Fork the Zygisk-Il2CppDumper repository
2. Go to the **Actions** tab in your forked repository
3. In the left sidebar, click the **Build** workflow
4. Above the list of workflow runs, select **Run workflow**
5. Input the target game package name and click **Run workflow**
6. Wait for the action to complete and download the artifact

Sources: [README.md:8-15]()

### Android Studio Method

For developers who prefer to build locally:

1. Clone the Zygisk-Il2CppDumper repository
2. Edit `game.h`, modifying `GamePackageName` to your target game's package name
3. Use Android Studio to run the gradle task `:module:assembleRelease`
4. The zip package will be generated in the `out` folder

Sources: [README.md:16-19]()

## Installing in Magisk

Once you have the module zip file:

1. Open Magisk Manager
2. Go to the Modules section
3. Click "Install from storage" button
4. Navigate to and select the Zygisk-Il2CppDumper module zip file
5. Reboot your device after installation
6. Verify successful installation by checking that the module appears as "Active" in the Magisk Modules list

Sources: [README.md:20]()

## Installation and Usage Workflow

```mermaid
flowchart TD
    Prerequisites["Prerequisites: 
    Magisk v24+ with Zygisk"] --> BuildMethod{"Select Build Method"}
    
    BuildMethod -->|"GitHub Actions"| GitHubBuild["1. Fork Repository
    2. Run Build Workflow
    3. Input GamePackageName
    4. Download Module ZIP"]
    
    BuildMethod -->|"Android Studio"| LocalBuild["1. Clone Repository
    2. Edit game.h
    3. Run module:assembleRelease
    4. Get ZIP from out/ folder"]
    
    GitHubBuild --> MagiskInstall["Install in Magisk Manager"]
    
    LocalBuild --> MagiskInstall
    
    MagiskInstall --> RunGame["Run Target Game
    (Defined in game.h)"]
    
    RunGame --> DumpGenerated["dump.cs Generated in
    /data/data/GamePackageName/files/"]
    
    DumpGenerated --> UseData["Extract and Use
    Dumped Metadata"]
```

Sources: [README.md:6-21]()

## Running the Dumper

The dumper runs automatically when the target game is launched:

1. Make sure the module is enabled in Magisk
2. Launch the target game
3. Allow the game to initialize (typically just reaching the main menu is sufficient)
4. The dumping process runs in the background with no visible interface

Sources: [README.md:21]()

## Module Runtime Process

```mermaid
flowchart LR
    TargetGame["Target Game Process"] --> ZygiskModule["Zygisk Module
    (MyModule class)"]
    
    ZygiskModule --> HackThread["hack_thread
    (thread creation)"]
    
    HackThread --> Il2cppAPI["il2cpp_api_init()
    (Initialize IL2CPP API)"]
    
    Il2cppAPI --> Il2cppDump["il2cpp_dump()
    (Extract Metadata)"]
    
    Il2cppDump --> DumpCs["Write dump.cs to
    /data/data/GamePackageName/files/"]
```

Sources: System diagrams in the prompt

## Locating and Using the Dumped Data

After running the target game:

1. The `dump.cs` file will be generated in `/data/data/GamePackageName/files/` directory
2. You can extract this file using either:
   - A root explorer file manager app
   - ADB (Android Debug Bridge) with the following commands:
     ```
     adb shell
     su
     cp /data/data/GamePackageName/files/dump.cs /sdcard/
     exit
     exit
     adb pull /sdcard/dump.cs
     ```
3. The dump.cs file contains C# class definitions that represent the IL2CPP metadata from the game, including:
   - Class hierarchies
   - Method signatures
   - Field definitions
   - Property information

Sources: [README.md:21]()

## Module Component Interaction

```mermaid
flowchart TD
    MagiskModule["Magisk Module Installation"] --> ZygiskModule["zygisk-module.so
    (Native Library)"]
    
    ZygiskModule --> ModuleBase["ModuleBase
    (Zygisk API Interface)"]
    
    ModuleBase --> MyModule["MyModule Class
    (Implementation)"]
    
    MyModule --> PreAppSpecialize["preAppSpecialize()
    (Package Detection)"]
    
    PreAppSpecialize --> GameH["game.h
    GamePackageName"]
    
    MyModule --> HackPrepare["hack_prepare()
    (Architecture Handling)"]
    
    HackPrepare --> HackStart["hack_start()
    (Initialize Dumping)"]
    
    HackStart --> Il2cppApiInit["il2cpp_api_init()
    (Access IL2CPP Runtime)"]
    
    Il2cppApiInit --> Il2cppDump["il2cpp_dump()
    (Extract Metadata)"]
    
    Il2cppDump --> DumpFile["dump.cs
    (Output File)"]
```

Sources: System diagrams in the prompt

## Troubleshooting

If the `dump.cs` file is not generated after running the game:

1. Verify the module is active in Magisk
2. Confirm you've specified the correct package name for the target game
3. Check that the game uses IL2CPP (not all Unity games do)
4. Try allowing the game to run longer before checking for the output file
5. Check Magisk logs for any module-related errors

---

