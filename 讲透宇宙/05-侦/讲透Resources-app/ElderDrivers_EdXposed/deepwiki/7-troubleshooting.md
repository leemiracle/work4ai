<!-- source: DeepWiki mcp.deepwiki.com · repo ElderDrivers/EdXposed · page 7 Troubleshooting · fetched 2026-11-16 -->

# Troubleshooting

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



This guide addresses common issues encountered with EdXposed framework installation, configuration, and runtime operation. It provides systematic approaches to diagnose and resolve problems that may arise while using EdXposed. For information about building EdXposed from source, see [Building from Source](#6).

## EdXposed Troubleshooting Overview

```mermaid
flowchart TD
    Start["Issue Detected"] --> InstallQ{"Installation or Runtime Issue?"}
    
    InstallQ -->|"Installation"| PreReq["Check Prerequisites"]
    InstallQ -->|"Runtime"| ModuleQ{"Module-Related?"}
    
    PreReq --> MagiskV["Check Magisk Version (v21+)"]
    PreReq --> RiruV["Check Riru Version (v23+)"]
    PreReq --> AndroidV["Check Android Version (8.0-11)"]
    
    MagiskV -->|"Outdated"| UpdateM["Update Magisk"]
    RiruV -->|"Missing/Outdated"| UpdateR["Install/Update Riru"]
    AndroidV -->|"Unsupported"| NoFix["No Fix Available - Use Supported Version"]
    
    ModuleQ -->|"Yes"| ModuleIssue["Check Individual Modules"]
    ModuleQ -->|"No"| CoreIssue["Check EdXposed Core"]
    
    ModuleIssue --> DisableAll["Disable All Modules"]
    DisableAll --> TestOne["Enable One by One to Identify Issue"]
    
    CoreIssue --> CheckLogs["Check EdXposed Logs"]
    CheckLogs --> SELinux["Check SELinux Status"]
    SELinux --> Variant["Try Alternative Variant (YAHFA/SandHook)"]
    
    Variant --> CleanInstall["Perform Clean Reinstallation"]
```

Sources: [README.md](), [customize.sh](), [post-fs-data.sh]()

## Common Issues

### Installation Issues

#### Prerequisite Problems

EdXposed requires specific prerequisites to function properly:

| Requirement | Minimum Version | Error If Missing | File Reference |
|-------------|-----------------|------------------|----------------|
| Magisk | v21+ | Installation may fail | [customize.sh:39-42]() |
| Riru | v23+ | "Riru is not installed" | [util_functions.sh:4-27]() |
| Android | 8.0 (Oreo) | "Unsupported Android version" | [util_functions.sh:53-59]() |
| Architecture | arm, arm64, x86, x64 | "Unsupported platform" | [util_functions.sh:45-51]() |

If any of these requirements aren't met, the installation will abort with a specific error message.

#### Installation Error Messages

| Error Message | Cause | Solution |
|---------------|-------|----------|
| "Unable to extract verify tool!" | Corrupted installation ZIP | Re-download the EdXposed ZIP from official sources |
| "Riru is not installed" | Missing Riru module | Install Riru from Magisk Manager |
| "Riru x.x or above is required" | Outdated Riru version | Update Riru from Magisk Manager |
| "Unsupported Android version" | Android version below 8.0 | Use a supported Android version (8.0-11) |
| "Unsupported platform" | CPU architecture not supported | EdXposed supports arm, arm64, x86, and x64 only |
| "Can't create configuration path" | Permission or storage issues | Check storage permissions and available space |
| "Can't set permission" | Root or SELinux issues | Check root access and SELinux status |

Sources: [customize.sh:113-161](), [util_functions.sh:6-58]()

#### SELinux-Related Issues

EdXposed requires specific SELinux permissions to function properly. If SEPolicy rules cannot be applied during installation, the framework will attempt a live patch:

```bash
supolicy --live "allow system_server system_server process execmem" \
                "allow system_server system_server memprotect mmap_zero"
```

This is handled automatically in [post-fs-data.sh:43-47]() and the rules are defined in [sepolicy.rule]().

If you continue to experience SELinux-related issues:
1. Check your SELinux mode: `getenforce`
2. If set to enforcing, you can try temporarily setting it to permissive: `setenforce 0` (not recommended for daily use)
3. Check if the EdXposed SEPolicy rules were properly applied

Sources: [post-fs-data.sh:43-47](), [sepolicy.rule]()

### Runtime Issues

#### EdXposed Manager Not Showing Modules

1. **Issue**: EdXposed is installed but no modules appear in the manager
   - **Cause**: EdXposed service might not be running properly
   - **Solution**: Check the EdXposed logs (see [Logs and Debugging](#logs-and-debugging) section)

2. **Issue**: Modules are listed but show as "not activated"
   - **Cause**: Module might be disabled or incompatible
   - **Solution**: Enable the module and ensure it's compatible with your Android version

#### Bootloop Issues

If your device gets stuck in a bootloop after installing EdXposed:

1. Boot into recovery mode (usually by holding Volume Up + Power)
2. Use Magisk Manager in recovery mode or TWRP file manager to:
   - Disable the EdXposed module in Magisk by renaming the module.prop file
   - Or uninstall the module completely

#### Performance Issues

EdXposed can impact system performance, especially with many modules enabled:

1. Try using the YAHFA variant instead of SandHook for better performance:
   - Create a file at `/data/misc/[your_edxp_folder]/0/conf/disable_sandhook`
   - Reboot your device

2. Use a targeted whitelist approach instead of hooking all applications:
   - In EdXposed Manager, go to "White/Blacklist"
   - Enable whitelist mode and only select apps you want to modify

Sources: [post-fs-data.sh:169-176]()

## EdXposed Logging System

The EdXposed framework has a comprehensive logging system that can help diagnose issues:

```mermaid
flowchart TD
    subgraph "Logging Configuration"
        LogCatcher["start_log_cather() Function"]
        VerboseLogConf["disable_verbose_log File"]
        LogFilters["Log Tag Filters"]
    end
    
    subgraph "Components Generating Logs"
        Bridge["EdXposed-Bridge"]
        XSharedPrefs["XSharedPreferences"]
        Modules["Xposed Modules"]
        EManager["EdXposedManager"]
    end
    
    subgraph "Log Storage"
        AllLog["/data/misc/edxp_*/0/log/all.log"]
        ErrorLog["/data/misc/edxp_*/0/log/error.log"]
    end
    
    Bridge --> LogCatcher
    XSharedPrefs --> LogCatcher
    Modules --> LogCatcher
    EManager --> LogCatcher
    
    VerboseLogConf --> LogCatcher
    LogFilters --> LogCatcher
    
    LogCatcher --> AllLog
    LogCatcher --> ErrorLog
```

Sources: [post-fs-data.sh:59-130](), [post-fs-data.sh:147-151]()

### Accessing Logs

EdXposed generates two main log files:

1. **Verbose log**: Contains detailed information about all EdXposed operations
   - Located at: `/data/misc/[your_edxp_folder]/0/log/all.log`
   - Contains system information, module loading details, and hook operations

2. **Error log**: Contains only errors from EdXposed Bridge and XSharedPreferences
   - Located at: `/data/misc/[your_edxp_folder]/0/log/error.log`
   - Focus on critical issues that might cause modules to malfunction

You can view these logs using:
- EdXposed Manager's built-in log viewer
- Terminal app with elevated permissions
- By pulling the logs via ADB:
  ```bash
  adb pull /data/misc/[your_edxp_folder]/0/log/all.log
  ```

### Understanding Log Content

The log files contain valuable information for troubleshooting:

1. **System information section**: At the beginning of the log file, you'll find details about your device and EdXposed installation:
   ```
   EdXposed Log
   Powered by Log Catcher
   --------- beginning of information
   Manufacturer: [your device manufacturer]
   Brand: [your device brand]
   Device: [your device codename]
   ...
   EdXposed version: [version]
   EdXposed api: [api version]
   Riru version: [version]
   ```
   This information is important when reporting issues.

2. **Error messages**: Look for lines containing "error", "exception", or "failed" to identify problems.

3. **Module loading messages**: Messages related to module loading indicate whether modules are being properly recognized and initialized.

Sources: [post-fs-data.sh:105-127]()

### Disabling Verbose Logging

If verbose logging is causing performance issues, you can disable it:

1. Create a file named `disable_verbose_log` in the config directory:
   ```bash
   touch /data/misc/[your_edxp_folder]/0/conf/disable_verbose_log
   ```
2. Reboot your device

The logging system checks for this file in [post-fs-data.sh:61-71]().

## EdXposed Variants

EdXposed offers two hooking mechanisms, each with different characteristics:

### YAHFA vs SandHook

| Feature | YAHFA | SandHook |
|---------|-------|----------|
| Full Name | Yet Another Hook Framework for Android | SandHook |
| Architecture Support | All supported architectures | arm and arm64 only |
| Performance | Generally better | May have higher overhead |
| Compatibility | May have issues with some apps | Generally more compatible |
| Default on | x86/x64 devices | arm/arm64 devices (if not disabled) |
| Configuration File | N/A | `/data/misc/[edxp_folder]/0/conf/disable_sandhook` to disable |

The variant selection logic is implemented in [post-fs-data.sh:169-176]():

```bash
if [[ -f "${BASE_PATH}/0/conf/use_sandhook" ]]; then
    if [[ ! -f "${BASE_PATH}/0/conf/disable_sandhook" ]]; then
        VARIANT="sandhook"
    fi
fi
```

For x86/x64 devices, SandHook is automatically disabled during installation ([customize.sh:212-214]()).

Sources: [post-fs-data.sh:169-176](), [customize.sh:212-214]()

## Installation Verification Flow

Understanding the installation process can help troubleshoot installation issues:

```mermaid
flowchart TD
    Start["Installation Started"] --> ExtractVerify["Extract Verification Tool"]
    ExtractVerify --> CheckMagisk["Check Magisk Version"]
    CheckMagisk --> CheckRiru["Check Riru Version"]
    CheckRiru --> CheckAndroid["Check Android Version"]
    CheckAndroid --> CheckArch["Check Device Architecture"]
    
    CheckArch --> ExtractFiles["Extract Module Files"]
    ExtractFiles --> SetupPaths["Setup Random Path for Security"]
    SetupPaths --> MoveFramework["Move Framework Libraries"]
    MoveFramework --> ManagerInstall["Install EdXposed Manager if Missing"]
    ManagerInstall --> SetupPermissions["Setup Permissions"]
    SetupPermissions --> Finish["Installation Complete"]
    
    ExtractVerify -->|"Failure"| AbortInstall1["Abort: Corrupted ZIP"]
    CheckMagisk -->|"Failure"| AbortInstall2["Abort: Magisk Version"]
    CheckRiru -->|"Failure"| AbortInstall3["Abort: Riru Missing/Outdated"]
    CheckAndroid -->|"Failure"| AbortInstall4["Abort: Unsupported Android"]
    CheckArch -->|"Failure"| AbortInstall5["Abort: Unsupported Architecture"]
    SetupPaths -->|"Failure"| AbortInstall6["Abort: Cannot Create Directories"]
    SetupPermissions -->|"Failure"| AbortInstall7["Abort: Permission Error"]
```

Sources: [customize.sh:31-262](), [util_functions.sh:6-58]()

## EdXposed Framework Recovery

If EdXposed is completely broken and standard troubleshooting doesn't help:

### Clean Reinstallation Process

1. Uninstall EdXposed through Magisk Manager
2. Remove leftover files:
   ```bash
   rm -rf /data/adb/edxp
   rm -rf /data/misc/[your_edxp_folder]
   ```
3. Reboot your device
4. Reinstall EdXposed following the standard installation procedure

The uninstallation script [uninstall.sh]() removes some EdXposed files but might not clean up everything.

### Identifying Your EdXposed Folder Name

EdXposed uses a randomized folder name for security. To find your specific folder:

```bash
cat /data/adb/edxp/misc_path
```

This will output the random folder name used in the `/data/misc/` directory.

Sources: [customize.sh:194-199](), [uninstall.sh]()

## Reporting Issues

If you encounter issues that aren't resolved by the steps in this guide:

1. Collect detailed information:
   - EdXposed logs (all.log and error.log)
   - Device information (available in the logs)
   - Steps to reproduce the issue
   
2. Submit an issue on GitHub:
   - Visit the [Issues page](https://github.com/ElderDrivers/EdXposed/issues)
   - Use the issue template and include all collected information
   
3. Alternative support channels (mentioned in [README.md:49-53]()):
   - For Chinese users: Read the Chinese issue reporting guidelines first
   - QQ Group: 855219808 (not for bug reports)
   - Telegram: @Code_of_MeowCat (not for bug reports)

Sources: [README.md:46-70]()

## Frequently Asked Questions

### Why does EdXposed use a random folder name?

EdXposed uses a randomized folder name in `/data/misc/` for security purposes, making it harder for malicious apps to detect or tamper with EdXposed's files.

### Can I use EdXposed with Xposed modules designed for the original Xposed?

Yes, EdXposed aims to maintain compatibility with modules created for the original Xposed framework. However, some modules designed specifically for older Android versions might not work correctly.

### Why choose between YAHFA and SandHook variants?

- YAHFA: Generally offers better performance but may have compatibility issues with some apps or modules
- SandHook: Generally offers better compatibility but may have slightly higher performance overhead

### Why aren't my modules working after a system update?

After a system update, Android's internal structures might change, potentially breaking EdXposed hooks. Try:
1. Reinstalling EdXposed
2. Checking for EdXposed updates that support your new system version
3. Disabling and re-enabling problematic modules

---

