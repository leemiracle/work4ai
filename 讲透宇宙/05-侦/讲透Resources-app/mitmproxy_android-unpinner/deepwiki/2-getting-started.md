<!-- source: DeepWiki mcp.deepwiki.com · repo mitmproxy/android-unpinner · page 2 Getting Started · fetched 2026-11-16 -->

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [android_unpinner/__main__.py](android_unpinner/__main__.py)
- [pyproject.toml](pyproject.toml)

</details>



This page provides step-by-step instructions for installing android-unpinner and performing your first certificate unpinning operation. It covers installation methods, prerequisites, basic CLI usage, and common workflows for patching and running Android applications on non-rooted devices.

For detailed information about the CLI commands and their options, see [CLI Interface](#3.1). For troubleshooting issues during setup, see [Troubleshooting](#10.3). For advanced configuration options, see [Advanced Topics](#9).

## Prerequisites

Before using android-unpinner, ensure your environment meets the following requirements:

| Requirement | Description |
|------------|-------------|
| **Python Version** | Python 3.10 or later |
| **Android Device** | Physical device or emulator with USB debugging enabled |
| **USB Debugging** | Must be enabled in Developer Options on the target device |
| **APK File** | Local APK or XAPK file to unpin, or ability to extract APKs from device |
| **Operating System** | Windows, macOS (darwin), or Linux |

### Enabling USB Debugging

1. Enable Developer Options on your Android device (tap Build Number 7 times in Settings > About Phone)
2. Navigate to Settings > Developer Options
3. Enable "USB debugging"
4. Connect device via USB and authorize the computer when prompted

No root access is required. The tool works on non-rooted devices by making the APK debuggable and using JDWP injection.

**Sources:** [README.md:1-94]()

## Installation

android-unpinner bundles all dependencies including ADB, build tools, and Frida components, so no additional Android SDK installation is required.

### Installation with uv (Recommended)

Using the `uv` package manager provides the simplest installation:

```console
uv tool install git+https://github.com/mitmproxy/android-unpinner
```

This installs both `android-unpinner` and the shorter alias `aup`.

### Manual Installation

For development or when `uv` is not available:

```console
git clone https://github.com/mitmproxy/android-unpinner.git
cd android-unpinner
pip install -e .
```

### Verifying Installation

After installation, verify the tool is available:

```console
android-unpinner --help
```

You should see the main help menu listing all available commands.

**Sources:** [README.md:16-30](), [pyproject.toml:39-41]()

## Quick Start

The simplest way to unpin an application is using the `all` command, which performs the complete workflow in one step.

### Workflow Diagram: android-unpinner all

```mermaid
flowchart LR
    INPUT["Input: APK/XAPK file"]
    PATCH["patch_apk_files()<br/>Make debuggable"]
    INSTALL["install_apk()<br/>Install via ADB"]
    COPY["copy_files()<br/>Push Frida resources"]
    START["start_app_on_device()<br/>Inject & launch"]
    OUTPUT["Output: Running unpinned app"]
    
    INPUT --> PATCH
    PATCH --> INSTALL
    INSTALL --> COPY
    COPY --> START
    START --> OUTPUT
```

**Sources:** [android_unpinner/__main__.py:327-356]()

### Basic Usage Example

Connect your device via USB and run:

```console
android-unpinner all myapp.apk
```

This command executes the following sequence:

1. **Patches** the APK to be debuggable ([android_unpinner/__main__.py:30-51]())
2. **Installs** the patched APK on the device ([android_unpinner/__main__.py:82-105]())
3. **Copies** Frida gadget and unpinning scripts to device ([android_unpinner/__main__.py:170-191]())
4. **Starts** the app with Frida gadget injected ([android_unpinner/__main__.py:193-240]())

The patched APK is saved as `myapp.unpinned.apk` in the same directory.

### Command Flow with Code References

```mermaid
flowchart TD
    CLI["cli()<br/>android_unpinner/__main__.py:247-250"]
    ALL["all_cmd()<br/>:338-356"]
    XAPK["process_xapks()<br/>:156-167"]
    PATCH["patch_apk_files()<br/>:53-72"]
    INSTALL["install_apk()<br/>:82-105"]
    COPY["copy_files()<br/>:170-191"]
    START["start_app_on_device()<br/>:193-240"]
    
    CLI --> ALL
    ALL --> XAPK
    XAPK --> PATCH
    PATCH --> INSTALL
    INSTALL --> COPY
    COPY --> START
```

**Sources:** [android_unpinner/__main__.py:327-356]()

## Common Workflows

android-unpinner provides several commands for different use cases. Commands can be chained manually for more control over the process.

### Workflow 1: Complete Unpinning (One Command)

The `all` command performs all steps automatically:

```console
android-unpinner all app.apk
```

**Function Chain:**
- `all_cmd()` → `process_xapks()` → `patch_apk_files()` → `install_apk()` → `copy_files()` → `start_app_on_device()`

### Workflow 2: Patch Only (Offline)

To patch an APK without installing it:

```console
android-unpinner patch_apks app.apk
```

This creates `app.unpinned.apk`. The patched APK can be distributed or installed later.

**Function:** `patch_apks()` → `patch_apk_files()` → `patch_apk_file()` ([android_unpinner/__main__.py:389-393]())

### Workflow 3: Manual Step-by-Step

For maximum control, execute each step separately:

```console
# Step 1: Patch the APK
android-unpinner patch_apks app.apk

# Step 2: Install the patched APK
android-unpinner install app.unpinned.apk

# Step 3: Copy Frida resources to device
android-unpinner push_resources

# Step 4: Start the app with injection
android-unpinner start_app com.example.app
```

This workflow is useful for debugging or when you need to modify steps.

### Workflow 4: Working with Installed Apps

To unpin an app already installed on your device:

```console
# Step 1: List packages on device
android-unpinner list_packages

# Step 2: Extract APKs from device
android-unpinner get_apks com.example.app ./output_dir

# Step 3: Patch and reinstall
android-unpinner all ./output_dir/*.apk
```

**Sources:** [android_unpinner/__main__.py:327-467](), [README.md:32-46]()

## CLI Commands Overview

The following table maps CLI commands to their implementing functions:

| Command | Function | Purpose |
|---------|----------|---------|
| `all` | `all_cmd()` | Complete workflow: patch, install, and start |
| `patch_apks` | `patch_apks()` | Patch APK to be debuggable |
| `install` | `install_cmd()` | Install APK(s) on device |
| `push_resources` | `push_resources()` | Copy Frida gadget and scripts |
| `start_app` | `start_app()` | Start app and inject gadget |
| `list_packages` | `list_packages()` | List installed packages |
| `get_apks` | `get_apks()` | Extract APKs from device |
| `package_name` | `package_name()` | Get package name from APK |

### Command Aliases

The tool is available under two names:
- `android-unpinner` (full name)
- `aup` (short alias)

Both commands are functionally identical ([pyproject.toml:39-41]()).

### Command Entry Point Diagram

```mermaid
flowchart TB
    ENTRY["cli() entry point<br/>@click.group()<br/>__main__.py:247-250"]
    
    ALL["@cli.command('all')<br/>all_cmd()<br/>:327-356"]
    PATCH["@cli.command()<br/>patch_apks()<br/>:380-393"]
    INSTALL["@cli.command('install')<br/>install_cmd()<br/>:359-377"]
    PUSH["@cli.command()<br/>push_resources()<br/>:396-404"]
    START["@cli.command()<br/>start_app()<br/>:407-415"]
    LIST["@cli.command()<br/>list_packages()<br/>:418-426"]
    GET["@cli.command()<br/>get_apks()<br/>:436-466"]
    PKG["@cli.command()<br/>package_name()<br/>:429-433"]
    
    ENTRY --> ALL
    ENTRY --> PATCH
    ENTRY --> INSTALL
    ENTRY --> PUSH
    ENTRY --> START
    ENTRY --> LIST
    ENTRY --> GET
    ENTRY --> PKG
```

**Sources:** [android_unpinner/__main__.py:247-470]()

## Global Options

All commands support common options for controlling behavior:

### Verbosity (`-v`, `--verbose`)

Controls logging detail level. Can be specified multiple times:

```console
android-unpinner -v all app.apk      # Info level
android-unpinner -vv all app.apk     # Debug level
```

**Implementation:** [android_unpinner/__main__.py:252-279]()

### Force Mode (`-f`, `--force`)

Automatically confirms all prompts (overwrite files, uninstall app):

```console
android-unpinner -f all app.apk
```

**Implementation:** [android_unpinner/__main__.py:282-294]()

### Device Selection (`-d`, `--device`)

Specifies device serial when multiple devices are connected:

```console
android-unpinner -d emulator-5554 all app.apk
```

**Implementation:** [android_unpinner/__main__.py:313-324]()

### Listen Mode (`-l`, `--listen`)

Configures Frida gadget to expose a server instead of running scripts:

```console
android-unpinner -l all app.apk
```

This allows external Frida clients to connect. Uses `gadget_config_file_listen` instead of `gadget_config_file_script_directory` ([android_unpinner/__main__.py:297-310]()).

## Working with XAPK Files

android-unpinner automatically handles XAPK files (split APK bundles):

```console
android-unpinner all app.xapk
```

### XAPK Processing Flow

```mermaid
flowchart LR
    INPUT["XAPK file"]
    DETECT["find_apks_in_xapk()<br/>Check extension<br/>:107-153"]
    EXTRACT["zipfile.ZipFile()<br/>Extract contents<br/>:134-136"]
    FIND["os.walk()<br/>Find .apk files<br/>:139-145"]
    OUTPUT["List of APK paths"]
    
    INPUT --> DETECT
    DETECT -->|".xapk"| EXTRACT
    DETECT -->|".apk"| OUTPUT
    EXTRACT --> FIND
    FIND --> OUTPUT
```

The tool:
1. Detects XAPK files by extension ([android_unpinner/__main__.py:112]())
2. Extracts to `{filename}_extracted/` directory ([android_unpinner/__main__.py:121]())
3. Finds all APK files recursively ([android_unpinner/__main__.py:139-145]())
4. Processes each APK through the normal pipeline

Split APKs are installed together using `adb install-multiple` ([android_unpinner/__main__.py:102]()).

**Sources:** [android_unpinner/__main__.py:107-167](), [README.md:11]()

## Multiple Devices

When multiple devices are connected, specify the target device:

```console
# List connected devices
adb devices

# Use specific device
android-unpinner -d <serial> all app.apk
```

The device serial is passed to `set_device()` which configures all subsequent ADB commands to target that device ([android_unpinner/__main__.py:313-324]()).

**Sources:** [android_unpinner/__main__.py:313-324]()

## File Naming Convention

Patched APKs use the `.unpinned` suffix before the file extension:

| Original | Patched |
|----------|---------|
| `app.apk` | `app.unpinned.apk` |
| `base.apk` | `base.unpinned.apk` |
| `split_config.arm64_v8a.apk` | `split_config.arm64_v8a.unpinned.apk` |

The tool automatically detects and skips files already named with `.unpinned` to prevent double-patching ([android_unpinner/__main__.py:59-63]()).

**Sources:** [android_unpinner/__main__.py:59-72]()

## Next Steps

After successfully unpinning your first application:

- **Understand the Architecture**: See [Architecture](#3) for how components work together
- **Learn About Commands**: See [CLI Interface](#3.1) for detailed command documentation
- **Explore APK Modification**: See [APK Processing Pipeline](#3.2) to understand how APKs are patched
- **Understand JDWP Injection**: See [JDWP Injection System](#4.1) for how gadget injection works
- **Review Scripts**: See [Certificate Unpinning Scripts](#4.4) to understand what gets executed
- **Configure Advanced Options**: See [Advanced Topics](#9) for custom configurations
- **Troubleshoot Issues**: See [Troubleshooting](#10.3) for common problems and solutions

**Sources:** [android_unpinner/__main__.py:1-471](), [README.md:1-94]()

---

