<!-- source: DeepWiki mcp.deepwiki.com · repo ElderDrivers/EdXposed · page 2 Installation and Setup · fetched 2026-11-16 -->

# Installation and Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [README_CN.md](README_CN.md)
- [art/README_EN.png](art/README_EN.png)
- [edxp-core/.gitignore](edxp-core/.gitignore)
- [edxp-core/template_override/customize.sh](edxp-core/template_override/customize.sh)
- [edxp-core/template_override/post-fs-data.sh](edxp-core/template_override/post-fs-data.sh)
- [edxp-core/template_override/sepolicy.rule](edxp-core/template_override/sepolicy.rule)
- [edxp-core/template_override/uninstall.sh](edxp-core/template_override/uninstall.sh)
- [edxp-core/template_override/util_functions.sh](edxp-core/template_override/util_functions.sh)
- [edxp-core/template_override/zh_CN.sh](edxp-core/template_override/zh_CN.sh)

</details>



This page documents the complete process of installing and configuring EdXposed on your device. EdXposed is a framework that enables Xposed modules to work on Android 8.0 (Oreo) and above, using the Riru injection method and Magisk for system modification. For information about the framework's architecture and internal workings, see [Core Architecture](#3).

## Requirements

Before installing EdXposed, ensure your device meets these requirements:

| Requirement | Minimum Version | Notes |
|-------------|----------------|-------|
| Android | 8.0 (Oreo) | API level 26 or higher |
| Magisk | v21+ | Required for system modifications |
| Riru | v23+ | Required for code injection into Zygote |
| Architecture | arm, arm64, x86, x64 | Most devices are supported |

Sources: [README.md:12-14](), [README.md:21-22](), [util_functions.sh:53-59](), [util_functions.sh:45-51]()

## Installation Process

The installation process follows these main steps:

```mermaid
flowchart TD
    A["Install Magisk v21+"] --> B["Install Riru v23+"]
    B --> C["Install EdXposed Module"]
    C --> D["Install EdXposed Manager"]
    D --> E["Reboot Device"]
    E --> F["Configure Settings"]
    
    classDef default fill:#f9f9f9,stroke:#333,stroke-width:1px;
```

Sources: [README.md:20-26]()

### Step 1: Install Prerequisites

1. **Install Magisk**:
   - Install Magisk v21 or higher if not already installed
   - Ensure Magisk is properly set up and running

2. **Install Riru Core**:
   - Open Magisk Manager
   - Go to the Downloads section
   - Search for "Riru"
   - Install Riru v23 or higher
   - Reboot your device

Sources: [README.md:21-22]()

### Step 2: Install EdXposed

EdXposed is available in three different variants:

| Variant | Description | Where to Download |
|---------|-------------|------------------|
| Stable | Stable version after testing, suitable for general users | Magisk Manager's Downloads tab |
| Alpha | Test version with multiple commits | [Github Releases](https://github.com/ElderDrivers/EdXposed/releases) |
| Canary | Debug version built automatically by CI | EdXposed Manager app |

Choose one of the following methods to install EdXposed:

#### Method A: Install via Magisk Manager

1. Open Magisk Manager
2. Go to the Downloads section
3. Search for "EdXposed"
4. Install the module
5. Reboot your device

#### Method B: Install via Recovery

1. Download the EdXposed zip file
2. Reboot to recovery mode
3. Flash the EdXposed zip file
4. Reboot your device

Sources: [README.md:30-39](), [customize.sh:112-126]()

### Step 3: Install EdXposed Manager

EdXposed Manager is the companion app that allows you to manage modules and configure EdXposed.

1. If not automatically installed, download EdXposed Manager from [GitHub](https://github.com/ElderDrivers/EdXposedManager)
2. Install the APK file
3. Open EdXposed Manager to verify installation

Note: The EdXposed module will attempt to install the manager automatically during installation if it's not detected ([customize.sh:178-188]()).

Sources: [README.md:24](), [customize.sh:178-188](), [post-fs-data.sh:132-142]()

## Installation Architecture

The following diagram shows how EdXposed is installed within the Magisk ecosystem:

```mermaid
graph TD
    subgraph "Magisk Framework"
        Magisk["Magisk Core"]
        Modules["Magisk Modules Directory"]
        Magisk -->|manages| Modules
    end
    
    subgraph "Riru Components"
        RiruCore["Riru Core"]
        RiruModules["Riru Modules Directory<br>/data/adb/riru/modules/"]
        RiruCore -->|provides injection| RiruModules
    end
    
    subgraph "EdXposed Components"
        EdXpMod["EdXposed Magisk Module"]
        EdXpRiru["EdXposed Riru Module<br>(Random Name for Anti-Detection)"]
        EdXpConf["EdXposed Configuration<br>/data/misc/[random_name]/"]
        EdXpLibs["Framework Libraries<br>/data/misc/[random_name]/framework/"]
        EdXpMgr["EdXposed Manager App"]
    end
    
    Modules -->|contains| EdXpMod
    RiruModules -->|contains| EdXpRiru
    EdXpMod -->|installs| EdXpRiru
    EdXpMod -->|creates| EdXpConf
    EdXpMod -->|extracts| EdXpLibs
    EdXpMod -->|installs if missing| EdXpMgr
```

Sources: [customize.sh:30-38](), [customize.sh:137-149](), [customize.sh:190-209](), [customize.sh:216-227]()

## Configuration

After installation, EdXposed can be configured through the EdXposed Manager app and some configuration files.

### Configuration Directory Structure

EdXposed creates a randomized directory structure to store its configurations and cache:

```mermaid
graph TD
    Base["Base Directory<br>/data/misc/[random_name]/"] -->|contains| Conf["Configuration Directory<br>/0/conf/"]
    Base -->|contains| Cache["Cache Directory<br>/cache/"]
    Base -->|contains| Framework["Framework Directory<br>/framework/"]
    Framework -->|contains| Dex["Dex Files<br>eddalvikdx.dex<br>eddexmaker.dex<br>edservice.dex"]
    Framework -->|contains| Lib["Library Directory<br>/lib/"]
    Framework -->|contains| Lib64["64-bit Library Directory<br>/lib64/"]
    Lib -->|contains| SHLib["libsandhook.edxp.so"]
    Lib64 -->|contains| SHLib64["libsandhook.edxp.so"]
    
    Conf -->|contains| Options["Configuration Files<br>disable_verbose_log<br>use_sandhook<br>disable_sandhook"]
```

Sources: [customize.sh:190-209](), [customize.sh:216-231](), [post-fs-data.sh:56-62]()

### Hook Implementation Selection

EdXposed supports two hooking implementations:

1. **YAHFA** (Yet Another Hook Framework for Android)
2. **SandHook**

By default, EdXposed uses YAHFA. To use SandHook instead:

1. Create a file named `use_sandhook` in the configuration directory:
   `/data/misc/[random_name]/0/conf/use_sandhook`

2. Make sure the file `disable_sandhook` does not exist in the same directory.

Note: x86 and x64 architectures automatically disable SandHook as it's not fully supported ([customize.sh:212-214]()).

Sources: [post-fs-data.sh:169-176](), [customize.sh:212-214]()

### Logging Configuration

EdXposed generates detailed logs that can be useful for troubleshooting. 

To disable verbose logging:

1. Create a file named `disable_verbose_log` in the configuration directory:
   `/data/misc/[random_name]/0/conf/disable_verbose_log`

2. Reboot your device

Logs are stored in:
`/data/misc/[random_name]/0/log/`

Two main log files are generated:
- `all.log`: Contains all detailed logs (can be disabled)
- `error.log`: Contains critical error logs (always enabled)

Sources: [post-fs-data.sh:59-62](), [post-fs-data.sh:147-151]()

## Installation Process Under the Hood

The following diagram illustrates what happens behind the scenes during EdXposed installation:

```mermaid
sequenceDiagram
    participant User
    participant Magisk as "Magisk Manager"
    participant EdXpZip as "EdXposed ZIP"
    participant System as "Android System"
    participant Riru as "Riru Module"
    participant EdXp as "EdXposed"
    
    User->>Magisk: Install EdXposed
    Magisk->>EdXpZip: Extract module
    EdXpZip->>System: Run customize.sh
    System->>System: Check Android version
    System->>System: Check Magisk version
    System->>System: Check Riru version
    System->>System: Check architecture
    System->>EdXp: Extract module files
    EdXp->>EdXp: Create random module name
    EdXp->>EdXp: Create configuration directory
    EdXp->>EdXp: Extract framework libraries
    EdXp->>Riru: Register as Riru module
    User->>System: Reboot device
    System->>Riru: Load in Zygote process
    Riru->>EdXp: Initialize EdXposed
    EdXp->>System: Install startup scripts
    EdXp->>System: Set up logging
```

Sources: [customize.sh:112-126](), [customize.sh:128-132](), [customize.sh:137-171](), [customize.sh:190-209](), [customize.sh:216-231](), [customize.sh:250-262](), [post-fs-data.sh:43-47]()

## Troubleshooting Common Installation Issues

### Installation Fails with Riru Error

If installation fails with a message about Riru:

1. Make sure Riru v23+ is installed
2. Check if Riru is active by looking in Magisk Manager's Modules section
3. Try reinstalling Riru and then reinstall EdXposed

Sources: [util_functions.sh:6-27]()

### EdXposed Shows as Installed but Doesn't Work

1. Check if the correct version of EdXposed for your Android version is installed
2. Verify that your device architecture is supported
3. Check logs in EdXposed Manager for specific errors
4. Try using a different variant (Stable, Alpha, or Canary)

Sources: [util_functions.sh:45-51](), [util_functions.sh:53-59]()

### EdXposed Manager Not Installing

If EdXposed Manager isn't installed automatically:

1. Download the APK manually from the [official repository](https://github.com/ElderDrivers/EdXposedManager)
2. Install the APK manually
3. Open the app to verify it detects the EdXposed framework

Sources: [customize.sh:178-188](), [post-fs-data.sh:132-142]()

### SELinux Related Issues

EdXposed requires proper SELinux context settings to function correctly. If you encounter SELinux issues:

1. Make sure Magisk is properly installed and running in Magisk Manager
2. Check if SELinux is in permissive mode (may be required on some devices)
3. The module includes sepolicy.rule to help with SELinux permissions

Sources: [sepolicy.rule:1-2](), [post-fs-data.sh:43-47](), [post-fs-data.sh:159-162]()

## Uninstallation

To uninstall EdXposed:

1. Open Magisk Manager
2. Go to Modules section
3. Find EdXposed and remove it
4. Reboot your device

The uninstallation script will automatically clean up:
- The framework files
- The configuration directory
- The Riru module components

Sources: [uninstall.sh:1-15](), [customize.sh:208-210]()

---

