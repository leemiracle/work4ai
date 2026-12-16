<!-- source: DeepWiki mcp.deepwiki.com · repo ax/apk.sh · page 5 Installation Guide · fetched 2026-11-16 -->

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

