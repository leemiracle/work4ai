# Page: FLARE-VM Overview

# FLARE-VM Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CONTRIBUTING.md](CONTRIBUTING.md)
- [Images/flarevm-background.png](Images/flarevm-background.png)
- [Images/flarevm-logo-old.png](Images/flarevm-logo-old.png)
- [Images/flarevm-logo.png](Images/flarevm-logo.png)
- [README.md](README.md)

</details>



FLARE-VM is a Windows-based malware analysis and reverse engineering environment setup tool. This document introduces the FLARE-VM repository, explaining its purpose, architecture, and core components. It serves as a foundation for understanding how the system functions and how its various parts work together.

## Purpose and Scope

FLARE-VM provides an automated solution for creating and maintaining Windows virtual machines equipped with a comprehensive suite of tools for reverse engineering and malware analysis. It addresses the challenge of tool curation by using Chocolatey (a Windows package manager) and Boxstarter (for creating repeatable Windows environments) to automate the installation and configuration process. The system is specifically designed for security researchers, malware analysts, and reverse engineers who need a consistent, well-equipped analysis environment.

Sources: [README.md:1-2](), [CONTRIBUTING.md:9-11]()

## System Architecture Overview

The FLARE-VM system consists of several core components that work together to create a customized analysis environment:

```mermaid
graph TD
    subgraph "Core Installation System"
        install["install.ps1"] --> config["config.xml"]
        install --> layout["CustomStartLayout.xml"]
        install --> boxstarter["Boxstarter"]
        boxstarter --> chocolatey["Chocolatey"]
        chocolatey --> packages["Tool Packages"]
    end
    
    subgraph "VirtualBox Automation"
        vboxcommon["vboxcommon.py"] --> vboxsnapshots["vbox-clean-snapshots.py"]
        vboxcommon --> vboxadapter["vbox-adapter-check.py"]
        vboxcommon --> vboxexport["vbox-export-snapshot.py"]
        vboxcommon --> vboxbuild["vbox-build-flare-vm.py"]
        vboxbuild --> yamlconfig["win10_flare-vm.yaml"]
    end
    
    install -.- vboxbuild
```

FLARE-VM's architecture is built around a PowerShell installation script (`install.ps1`) that processes configuration files, interacts with package management systems, and automates the installation of tools. It also includes optional VirtualBox automation utilities for managing VMs.

Sources: [README.md:1-2](), [README.md:36-46]()

## Installation Process

The FLARE-VM installation process follows a defined workflow:

```mermaid
flowchart TD
    User(("User")) --> RunInstall["Run install.ps1"]
    
    RunInstall --> CheckRequirements{"System Checks"}
    CheckRequirements -->|"Failed"| FailInstall["Installation Fails"]
    CheckRequirements -->|"Passed"| InstallDeps["Install Dependencies"]
    
    InstallDeps --> ChooseMode{"GUI Mode?"}
    ChooseMode -->|"Yes"| ShowGUI["Display Customization GUI"]
    ChooseMode -->|"No"| UseCLI["Use Command Line Options"]
    
    ShowGUI --> SelectPackages["User Selects Packages"]
    ShowGUI --> ConfigureEnv["Configure Environment Variables"]
    SelectPackages --> FinalConfig["Final Configuration"]
    ConfigureEnv --> FinalConfig
    UseCLI --> FinalConfig
    
    FinalConfig --> InstallCore["Install core.vm Package"]
    InstallCore --> ApplyLayout["Apply Start Menu Layout"]
    ApplyLayout --> InstallPackages["Install Selected Packages"]
    
    InstallPackages --> NeedReboot{"Reboot Required?"}
    NeedReboot -->|"Yes"| Reboot["Reboot System"]
    Reboot --> InstallPackages
    NeedReboot -->|"No"| Complete["Installation Complete"]
```

The installation process begins with system validation checks, then proceeds through dependency installation, configuration (via GUI or command line), and package installation. Boxstarter manages reboots during installation when necessary.

Sources: [README.md:20-50](), [README.md:52-80]()

## Core Components

### Installation Script

The central component of FLARE-VM is `install.ps1`, a PowerShell script that orchestrates the entire installation process. This script:

- Validates system requirements
- Downloads and installs prerequisites (Chocolatey and Boxstarter)
- Provides an optional GUI for customization
- Processes configuration files
- Installs selected packages
- Configures the environment (registry settings, paths, etc.)

The installer accepts various command-line parameters to customize the installation:

| Parameter | Description |
|-----------|-------------|
| `-password` | Current user password to allow reboot resiliency |
| `-noPassword` | Indicates a password is not needed for reboots |
| `-customConfig` | Path to a configuration XML file (file path or URL) |
| `-customLayout` | Path to a taskbar layout XML file (file path or URL) |
| `-noWait` | Skips installation message before beginning |
| `-noGui` | Skips customization GUI |
| `-noReboots` | Prevents reboots (not recommended) |
| `-noChecks` | Skips validation checks (not recommended) |

Sources: [README.md:36-46](), [README.md:52-80]()

### Configuration Files

#### config.xml

The `config.xml` file defines the default configuration for FLARE-VM, including:

- Packages to install (with version constraints)
- Environment variable paths
- Registry modifications
- AppX packages to remove
- Services to configure
- Windows tasks to disable
- Custom commands to execute

Users can provide their own configuration file using the `-customConfig` parameter, allowing for customized deployments.

Sources: [README.md:94-101]()

#### CustomStartLayout.xml

This XML file contains the default taskbar layout, determining which application shortcuts appear in the Windows taskbar after installation. Users can customize this using the `-customLayout` parameter.

Sources: [README.md:101-113]()

## Package Management and Tools

FLARE-VM uses Chocolatey for package management, which allows for easy installation and updating of tools. Boxstarter leverages Chocolatey and provides additional features like automatic reboots and retry logic.

The installed tools are organized into functional categories:

```mermaid
graph TD
    subgraph "Tool Categories"
        packages["Tool Packages"] --> disasm["Disassemblers/Decompilers"]
        packages --> debug["Debuggers"]
        packages --> network["Network Analysis"]
        packages --> static["Static Analysis"]
        packages --> dynamic["Dynamic Analysis"]
        packages --> util["Utilities"]
        
        disasm --> ida["IDA Free"]
        disasm --> ghidra["Ghidra"]
        debug --> x64dbg["x64dbg"]
        debug --> windbg["WinDbg"]
        network --> wireshark["Wireshark"]
        network --> fakenet["FakeNet-NG"]
        static --> pestudio["PEStudio"]
        static --> capa["CAPA"]
        dynamic --> procmon["Process Monitor"]
        dynamic --> systeminformer["System Informer"]
    end
```

This comprehensive suite of tools provides capabilities for static analysis, dynamic analysis, debugging, network traffic analysis, and more - covering the full spectrum of techniques needed for malware analysis and reverse engineering.

Sources: [README.md:1-2](), [README.md:94-97]()

## VirtualBox Automation Tools

FLARE-VM includes several Python scripts for automating VirtualBox operations:

| Script | Purpose |
|--------|---------|
| `vboxcommon.py` | Core VirtualBox functions used by other scripts |
| `vbox-clean-snapshots.py` | Recursively delete VirtualBox snapshots |
| `vbox-adapter-check.py` | Verify network isolation of VirtualBox adapters |
| `vbox-export-snapshot.py` | Export VirtualBox VMs to OVA format |
| `vbox-build-flare-vm.py` | Automate the creation of FLARE-VM virtual machines |

These tools are particularly useful for organizations that need to create, manage, and distribute multiple preconfigured FLARE-VM instances.

Sources: [README.md:20-34]()

## System Requirements

FLARE-VM has specific system requirements that must be met before installation:

- Windows 10 or newer
- PowerShell 5 or newer
- At least 60 GB disk capacity and 2GB memory
- Username without spaces or special characters
- Internet connection
- Windows Defender and any Anti-Malware solutions disabled
- Windows Updates disabled

It is strongly recommended to install FLARE-VM only on a virtual machine, not on a physical system or primary work environment.

Sources: [README.md:8-19]()

## Post-Installation Configuration

After installation completes, it's recommended to:

1. Switch to host-only networking mode to isolate the VM
2. Take a VM snapshot to create a clean baseline
3. Configure any additional tools or settings as needed

The XML configuration allows for custom post-installation steps through the `custom-items` section, enabling tailored setup beyond the standard installation.

Sources: [README.md:50-51](), [README.md:114-126]()

## Troubleshooting

If installation fails, logs are available in the following locations:
- `%VM_COMMON_DIR%\log.txt`
- `%PROGRAMDATA%\chocolatey\logs\chocolatey.log`
- `%LOCALAPPDATA%\Boxstarter\boxstarter.log`

Common issues include:
- Windows Defender or other antivirus blocking tool downloads
- Network connectivity problems
- Package hosting issues or changed download URLs

Sources: [README.md:133-147](), [README.md:147-162]()

## Contributing

The FLARE-VM project is divided into two repositories:

1. **FLARE-VM** (main repository) - Contains the installation script and configuration
2. **VM-Packages** - Contains the source code for tool packages used by FLARE-VM

Contributors should submit issues or code improvements to the appropriate repository based on which component has the issue.

Sources: [CONTRIBUTING.md:7-18]()

## Summary

FLARE-VM provides a comprehensive, automated solution for setting up Windows-based virtual machines for malware analysis and reverse engineering. By leveraging Chocolatey and Boxstarter, it ensures consistent, repeatable environments with minimal manual intervention. The modular design allows for customization while providing a solid foundation of tools and configurations appropriate for security researchers and analysts.

Sources: [README.md:1-7]()

---

# Page: Installation Guide

# Installation Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CONTRIBUTING.md](CONTRIBUTING.md)
- [Images/installer-gui.png](Images/installer-gui.png)
- [README.md](README.md)
- [install.ps1](install.ps1)

</details>



This guide provides detailed instructions for installing FLARE-VM, a Windows-based malware analysis and reverse engineering environment setup tool. This document covers system requirements, pre-installation preparation, the installation process, and troubleshooting steps. For post-installation configuration, please refer to [Post-Installation Configuration](#1.2).

## System Requirements

Before installing FLARE-VM, ensure your virtual machine meets the following requirements:

| Requirement | Specification |
|-------------|---------------|
| Operating System | Windows 10 or newer |
| PowerShell | Version 5.0 or newer |
| Disk Space | At least 60 GB |
| Memory | At least 2 GB RAM (4+ GB recommended) |
| Username | Must not contain spaces or special characters |
| Windows Defender | Disabled, preferably via Group Policy |
| Tamper Protection | Disabled |
| Windows Updates | Disabled |
| Network | Internet connection required |
| VM Status | Fresh install recommended |

**⚠️ IMPORTANT: FLARE-VM should ONLY be installed on a virtual machine - never on a physical host system.**

Sources: [README.md:8-19](), [install.ps1:172-359]()

## Pre-Installation Preparation

The following steps should be completed before running the FLARE-VM installer:

### 1. Prepare a Windows Virtual Machine

- Install a clean Windows 10 or newer in your virtual machine
- Create the VM with sufficient resources (at least 60GB disk space, 2GB+ RAM)
- Ensure the username doesn't contain spaces or special characters

### 2. Disable Security Features

- Disable Windows Defender (preferably via Group Policy)
- Disable Tamper Protection
- Disable Windows Updates

The installer will check for these requirements, but it's recommended to disable them beforehand to prevent installation issues.

### 3. Take a VM Snapshot

Create a snapshot of your VM before installation so you can revert if needed.

Sources: [README.md:20-34](), [install.ps1:350-358]()

## Installation Process Diagram

The following diagram illustrates the FLARE-VM installation workflow:

```mermaid
flowchart TD
    Start["Begin Installation"] --> PreChecks["Pre-Installation Checks"]
    
    PreChecks --> |"Passed"| BoxstarterSetup["Install/Update Boxstarter & Chocolatey"]
    PreChecks --> |"Failed"| FixIssues["Fix Issues & Restart Install"]
    
    BoxstarterSetup --> ConfigSetup["Download Configuration Files"]
    ConfigSetup --> CustomizeChoice{"Customize Installation?"}
    
    CustomizeChoice --> |"Yes (-noGui not used)"| GUICustomization["GUI Customization
    - Environment Variables
    - Package Selection"]
    CustomizeChoice --> |"No (-noGui used)"| SkipGUI["Use Default or
    Custom Config"]
    
    GUICustomization --> SaveConfig["Save Configuration"]
    SkipGUI --> SaveConfig
    
    SaveConfig --> InstallCore["Install Core Components
    - common.vm
    - Start Menu Layout
    - Background Image"]
    
    InstallCore --> InstallPackages["Install Selected Packages
    (via installer.vm)"]
    
    InstallPackages --> Complete["Installation Complete"]
    
    subgraph "System Checks"
        direction TB
        CheckPS["PowerShell ≥ 5.0"] --- CheckAdmin["Admin Privileges"]
        CheckAdmin --- CheckExecPolicy["Execution Policy"]
        CheckExecPolicy --- CheckWin["Windows Version"]
        CheckWin --- CheckVM["Virtual Machine"]
        CheckVM --- CheckUsername["No Spaces in Username"]
        CheckUsername --- CheckDisk["≥ 60GB Disk"]
        CheckDisk --- CheckNetwork["Internet Connectivity"]
        CheckNetwork --- CheckDefender["Windows Defender Disabled"]
        CheckDefender --- CheckTamper["Tamper Protection Disabled"]
    end
    
    PreChecks -.-> "System Checks"
```

Sources: [install.ps1:85-1011]()

## Basic Installation

To install FLARE-VM with default settings:

1. Open PowerShell as administrator
2. Download the installation script:
   ```powershell
   (New-Object net.webclient).DownloadFile('https://raw.githubusercontent.com/mandiant/flare-vm/main/install.ps1',"$([Environment]::GetFolderPath("Desktop"))\install.ps1")
   ```
3. Unblock the installation script:
   ```powershell
   Unblock-File .\install.ps1
   ```
4. Set PowerShell execution policy:
   ```powershell
   Set-ExecutionPolicy Unrestricted -Force
   ```
5. Run the installer:
   ```powershell
   .\install.ps1
   ```

The script will prompt for your password to enable automatic reboots during installation.

Sources: [README.md:36-50](), [install.ps1:16-33]()

## Installation Options

The FLARE-VM installer offers several command-line parameters for customization:

| Parameter | Description |
|-----------|-------------|
| `-password <string>` | Specify your password for automatic login during reboots |
| `-noPassword` | Indicate no password is needed for reboots |
| `-customConfig <string>` | Path to a custom configuration XML file (local path or URL) |
| `-customLayout <string>` | Path to a custom taskbar layout XML file (local path or URL) |
| `-noWait` | Skip the pre-installation message and delay |
| `-noGui` | Skip the customization GUI (use default or custom config) |
| `-noReboots` | Prevent reboots during installation (not recommended) |
| `-noChecks` | Skip validation checks (not recommended) |

### Examples

Basic installation with password:
```powershell
.\install.ps1 -password YourPassword123
```

Non-interactive installation:
```powershell
.\install.ps1 -password YourPassword123 -noWait -noGui
```

Installation with custom configuration:
```powershell
.\install.ps1 -customConfig "C:\path\to\config.xml" -password YourPassword123
```

Sources: [README.md:52-82](), [install.ps1:34-73]()

## Installation Configuration Components

```mermaid
graph TD
    subgraph "FLARE-VM Installation Configuration"
        install["install.ps1"] --> |"Uses"| configXML["config.xml"]
        install --> |"Uses"| layoutXML["LayoutModification.xml"]
        
        configXML --> |"Defines"| envVars["Environment Variables"]
        configXML --> |"Defines"| packages["Tool Packages"]
        configXML --> |"Defines"| registrySettings["Registry Settings"]
        configXML --> |"Defines"| appxRemoval["AppX Package Removal"]
        configXML --> |"Defines"| services["Service Configuration"]
        
        layoutXML --> |"Defines"| taskbar["Taskbar Layout"]
        
        subgraph "Customization Methods"
            cliArgs["Command-Line Arguments"] --> |"-customConfig"| customConfig
            cliArgs --> |"-customLayout"| customLayout
            cliArgs --> |"-noGui"| skipGUI
            
            guiCustomize["GUI Customization"] --> envEditor["Environment Variable Editor"]
            guiCustomize --> packageSelector["Package Selection"]
        end
        
        cliArgs --> install
        guiCustomize --> configXML
    end
```

Sources: [install.ps1:437-470](), [install.ps1:471-913](), [README.md:93-106]()

## Customization GUI

If you don't use the `-noGui` parameter, the installer will present two customization screens:

1. **Environment Variable Customization**:
   - Configure paths for tool installations and settings
   - Key variables include:
     - `VM_COMMON_DIR`: Shared module and metadata location
     - `TOOL_LIST_DIR`: Folder to store tool categories and shortcuts
     - `RAW_TOOLS_DIR`: Folder to store downloaded tools

2. **Package Selection**:
   - Choose which packages to install from categorized lists
   - Package selection affects installation time and disk space requirements
   - Default configuration provides a recommended set for reverse engineering

Sources: [install.ps1:471-914](), [README.md:84-92]()

## Installation System Architecture

The following diagram shows the system architecture of the FLARE-VM installation process:

```mermaid
graph TB
    subgraph "User Interaction Layer"
        user["User"] --> |"Executes"| installScript["install.ps1"]
        user --> |"Configures via"| guiConfig["GUI Configuration"]
        user --> |"Provides"| cliParams["Command-line Parameters"]
    end
    
    subgraph "Installation Core"
        installScript --> |"Performs"| systemChecks["System Validation Checks"]
        installScript --> |"Sets up"| boxstarter["Boxstarter"]
        boxstarter --> |"Uses"| chocolatey["Chocolatey"]
        
        systemChecks --> |"Validates"| requirements["Requirements Check"]
        requirements --> |"Ensures"| psVersion["PowerShell ≥ 5.0"]
        requirements --> |"Ensures"| adminRights["Admin Rights"]
        requirements --> |"Ensures"| execPolicy["Unrestricted Execution Policy"]
        requirements --> |"Ensures"| diskSpace["≥ 60GB Disk"]
        requirements --> |"Ensures"| defenderOff["Windows Defender Disabled"]
        
        guiConfig --> |"Modifies"| configFile["config.xml"]
        cliParams --> installScript
        
        installScript --> |"Invokes"| coreInstall["common.vm Package"]
        installScript --> |"Sets"| envVars["Environment Variables"]
        installScript --> |"Applies"| startLayout["Start Menu Layout"]
        
        coreInstall --> |"Installs"| installerVm["installer.vm"]
        installerVm --> |"Installs"| selectedPackages["Selected Tool Packages"]
        selectedPackages --> |"Categorized"| packageCategories["Tool Categories"]
    end
    
    subgraph "Package Deployment"
        chocolatey --> |"Manages"| packages["Package Installation"]
        packages --> |"Downloads"| tools["Tools from Source"]
        packages --> |"Configures"| shortcuts["Tool Shortcuts"]
        packages --> |"Sets"| toolEnv["Tool Environment"]
    end
```

Sources: [install.ps1:85-1011](), [README.md:1-2]()

## Post-Installation Steps

After installation completes:

1. **Verify Installation**:
   - Check the start menu for installed tools
   - Verify the desktop background has changed to the FLARE-VM background

2. **VM Configuration**:
   - Switch to host-only networking mode for security
   - Take a VM snapshot of the completed FLARE-VM setup

3. **Troubleshooting**:
   - If any tools failed to install, check the log files
   - Failed packages can be found in `C:\ProgramData\chocolatey\lib-bad`
   - Manually install failed packages with `choco install -y <package_name>`

Sources: [README.md:125-166](), [install.ps1:967-1001]()

## Troubleshooting

If your installation fails, check the following log files for errors:

| Log File | Purpose | Location |
|----------|---------|----------|
| FLARE-VM Log | Main installer log | `%VM_COMMON_DIR%\log.txt` |
| Chocolatey Log | Package installation log | `%PROGRAMDATA%\chocolatey\logs\chocolatey.log` |
| Boxstarter Log | Installation session log | `%LOCALAPPDATA%\Boxstarter\boxstarter.log` |

### Common Installation Issues

1. **Windows Defender/Tamper Protection**: Ensure both are fully disabled via Group Policy
2. **Network Issues**: Ensure VM has internet connectivity
3. **Disk Space**: Ensure at least 60GB free space
4. **Package Installation Failures**: May require manual installation of specific packages

For installer-related issues, report bugs to the [FLARE-VM repository](https://github.com/mandiant/flare-vm/issues).
For package-related issues, report to the [VM-Packages repository](https://github.com/mandiant/VM-Packages/issues).

Sources: [README.md:133-166](), [install.ps1:981-999]()

## Advanced Configuration

### Custom Configuration File

You can create a custom `config.xml` file to:
- Define which packages to install
- Set custom environment variables
- Configure registry settings
- Remove Windows apps
- Configure services
- Run custom commands

Example command with custom config:
```powershell
.\install.ps1 -customConfig "https://example.com/my-custom-config.xml" -password YourPassword123
```

### Custom Taskbar Layout

You can create a custom taskbar layout XML file to customize the Windows taskbar.
Important considerations:
- Only applications installed will be pinned (broken links are avoided)
- Only executable files or shortcuts can be pinned
- For non-applications, create a shortcut to cmd.exe or powershell with arguments

Example command with custom layout:
```powershell
.\install.ps1 -customLayout "C:\path\to\CustomLayout.xml" -password YourPassword123
```

Sources: [README.md:93-126](), [install.ps1:944-950]()

---

# Page: Post-Installation Configuration

# Post-Installation Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CONTRIBUTING.md](CONTRIBUTING.md)
- [LayoutModification.xml](LayoutModification.xml)
- [README.md](README.md)
- [config.xml](config.xml)

</details>



This page details how to configure and customize your FLARE-VM installation after the initial setup process is complete. It covers environment variable management, taskbar layout customization, registry modifications, and other post-installation configurations to optimize your reverse engineering environment. For information about the initial installation process, see [Installation Guide](#1.1).

## Environment Variable Configuration

FLARE-VM sets up several environment variables during installation to establish paths for tools and resources. These variables can be customized either during installation via the GUI or after installation by modifying the configuration file.

### Default Environment Variables

The default environment variables defined in the configuration file are:

| Variable Name | Default Value | Purpose |
|---------------|---------------|---------|
| VM_COMMON_DIR | %ProgramData%\_VM | Common directory for FLARE-VM data and logs |
| TOOL_LIST_DIR | %UserProfile%\Desktop\Tools | Directory for tool shortcuts |
| RAW_TOOLS_DIR | %SystemDrive%\Tools | Directory for installed tools |

These variables are used throughout the system to reference file locations and are particularly important for taskbar customization and tool access.

```mermaid
graph TD
    subgraph "FLARE-VM Environment Variables"
        VM_COMMON_DIR["VM_COMMON_DIR<br>%ProgramData%\_VM"]
        TOOL_LIST_DIR["TOOL_LIST_DIR<br>%UserProfile%\Desktop\Tools"]
        RAW_TOOLS_DIR["RAW_TOOLS_DIR<br>%SystemDrive%\Tools"]
        
        VM_COMMON_DIR -->|"Contains"| Logs["Logs<br>(log.txt)"]
        TOOL_LIST_DIR -->|"Contains"| ToolShortcuts["Tool Shortcuts<br>(Organized by category)"]
        RAW_TOOLS_DIR -->|"Contains"| InstalledTools["Installed Tools<br>(Actual executables)"]
    end
```

Sources: [config.xml:19-23](), [README.md:138]()

## Package Management

After installation, you may want to install additional packages or manage existing ones. FLARE-VM uses Chocolatey and Boxstarter for package management.

### Viewing Installed Packages

To view all installed packages:

```powershell
choco list --local-only
```

### Installing Additional Packages

To install additional packages from the VM-Packages repository:

```powershell
choco install package-name.vm -y
```

### Updating Packages

To update all installed packages:

```powershell
choco upgrade all -y
```

> **Note**: Package updates are best effort and not thoroughly tested. If you encounter errors during updates, a fresh FLARE-VM installation is recommended.

```mermaid
flowchart TD
    subgraph "FLARE-VM Package Management"
        Start["Post-Installation Package Management"]
        View["View Installed Packages<br>choco list --local-only"]
        Install["Install New Package<br>choco install package-name.vm -y"]
        Update["Update All Packages<br>choco upgrade all -y"]
        
        Start --> View
        Start --> Install
        Start --> Update
        
        Install -->|"Uses"| Chocolatey["Chocolatey<br>Package Manager"]
        Update -->|"Uses"| Chocolatey
        
        Chocolatey -->|"Installs From"| VMPackages["VM-Packages Repository"]
    end
```

Sources: [README.md:163-166]()

## Taskbar Layout Customization

FLARE-VM comes with a default taskbar layout that pins commonly used tools. You can customize this layout by modifying the layout configuration file.

### Default Taskbar Layout

The default taskbar layout pins the following tools:
- File Explorer
- Windows Terminal
- CyberChef
- IDA
- FakeNet
- CFF Explorer
- Process Explorer
- Process Monitor
- Notepad++
- Visual Studio

### Customizing the Taskbar Layout

To customize the taskbar layout:

1. Modify the existing layout configuration file or create a new one
2. Execute the installation script with the custom layout parameter:
   ```powershell
   .\install.ps1 -customLayout "path\to\your\CustomStartLayout.xml"
   ```

```mermaid
graph TD
    subgraph "Taskbar Layout Customization Process"
        CustomizeLayout["1. Edit or Create Layout XML"]
        RunInstaller["2. Run install.ps1 with -customLayout parameter"]
        ApplyLayout["3. System applies custom taskbar layout"]
        
        CustomizeLayout --> RunInstaller
        RunInstaller --> ApplyLayout
    end
    
    subgraph "Layout XML Structure"
        LayoutFile["LayoutModification.xml"]
        TaskbarPinList["TaskbarPinList Element"]
        DesktopApp["DesktopApp Elements<br>containing application paths"]
        
        LayoutFile --> TaskbarPinList
        TaskbarPinList --> DesktopApp
    end
```

Sources: [README.md:101-113](), [LayoutModification.xml:31-46]()

### Important Considerations for Taskbar Customization

When creating a custom layout, keep in mind:

- Items not installed on the system will not appear in the taskbar (no broken links)
- Only applications (`.exe` files) or shortcuts to applications can be pinned
- To pin non-applications, create a shortcut that points to `cmd.exe` or `powershell` with the appropriate arguments
- To make something run with admin rights, create a shortcut using `VM-Install-Shortcut` with the `-runAsAdmin` flag

Sources: [README.md:108-113]()

## Registry Modifications

FLARE-VM applies several registry modifications to optimize the environment for malware analysis. You can add custom registry modifications to the configuration file.

### Default Registry Modifications

The default configuration applies the following registry changes:

- Show full directory path in Explorer title bar
- Show known file extensions
- Show hidden files
- Disable SmartScreen
- Disable Microsoft Edge Phishing Filter
- Disable Windows Firewall
- Add ZoomIt to Windows startup
- Hide `.lnk` extensions
- Force DNS requests to come from requesting process

### Adding Custom Registry Modifications

To add custom registry modifications, edit the configuration file and add entries to the `registry-items` section:

```xml
<registry-items>
    <registry-item name="DESCRIPTIVE_NAME" path="REG_PATH" value="REG_VALUE" type="TYPE" data="NEW_DATA"/>
</registry-items>
```

Where:
- `name`: A descriptive name for the registry change
- `path`: Registry path (e.g., `HKCU:\Software\Microsoft\Windows\CurrentVersion\Explorer\Advanced`)
- `value`: Registry value name
- `type`: Data type (String, DWord, etc.)
- `data`: New value to set

```mermaid
graph LR
    subgraph "Registry Configuration Structure"
        Config["config.xml"]
        RegItems["registry-items Section"]
        RegItem["registry-item Element"]
        
        Config --> RegItems
        RegItems --> RegItem
        
        RegItem -->|"Attributes"| Name["name<br>(Description)"]
        RegItem -->|"Attributes"| Path["path<br>(Registry path)"]
        RegItem -->|"Attributes"| Value["value<br>(Registry value)"]
        RegItem -->|"Attributes"| Type["type<br>(Data type)"]
        RegItem -->|"Attributes"| Data["data<br>(New value)"]
    end
```

Sources: [config.xml:186-207](), [README.md:119-124]()

## Custom Post-Installation Steps

You can define custom commands to be executed during installation or when reconfiguring your FLARE-VM.

### Adding Custom Commands

To add custom commands, edit the configuration file and add entries to the `custom-items` section:

```xml
<custom-items>
    <custom-item name="DESCRIPTIVE_NAME">
        <cmd value="PowerShell_COMMAND"/>
    </custom-item>
</custom-items>
```

For example, the default configuration disables Windows Firewall with this custom command:

```xml
<custom-item name="Disabling Windows Firewall">
    <cmd value="Set-NetFirewallProfile -Profile Domain,Public,Private -Enabled False" />
</custom-item>
```

Sources: [config.xml:223-233]()

## Additional System Configurations

### Locales Configuration

FLARE-VM allows you to install additional system locales, which is useful for analyzing malware that behaves differently based on system locale.

```xml
<locales>
    <locale name="DESCRIPTIVE_NAME" lang="LANGUAGE_VALUE"/>
</locales>
```

The default configuration includes Chinese, English (UK), German, Russian, Spanish, Ukrainian, and Brazilian Portuguese locales.

### AppX Package Removal

You can remove pre-installed Windows AppX packages by adding entries to the `apps` section:

```xml
<apps>
    <app name="APP_NAME"/>
</apps>
```

### Service Configuration

You can set Windows services to manual startup type by adding entries to the `services` section:

```xml
<services>
    <service name="SERVICE_NAME"/>
</services>
```

### Scheduled Task Disabling

You can disable scheduled tasks by adding entries to the `tasks` section:

```xml
<tasks>
    <task name="DESCRIPTIVE_NAME" value="TASK_NAME"/>
</tasks>
```

### File and Folder Removal

You can remove files and folders by adding entries to the `path-items` section:

```xml
<path-items>
    <path-item name="DESCRIPTIVE_NAME" type="dir/file" path="DIR_PATH/FILE_PATH"/>
</path-items>
```

```mermaid
graph TD
    subgraph "FLARE-VM Configuration System"
        Config["config.xml<br>Main Configuration File"]
        
        Config -->|"Contains"| Envs["Environment Variables<br>(envs section)"]
        Config -->|"Contains"| Packages["Tool Packages<br>(packages section)"]
        Config -->|"Contains"| Apps["AppX Removal<br>(apps section)"]
        Config -->|"Contains"| Services["Service Configuration<br>(services section)"]
        Config -->|"Contains"| Tasks["Task Disabling<br>(tasks section)"]
        Config -->|"Contains"| PathItems["File/Folder Removal<br>(path-items section)"]
        Config -->|"Contains"| RegItems["Registry Modifications<br>(registry-items section)"]
        Config -->|"Contains"| Locales["System Locales<br>(locales section)"]
        Config -->|"Contains"| CustomItems["Custom Commands<br>(custom-items section)"]
    end
```

Sources: [config.xml:148-234]()

## Troubleshooting Post-Installation Issues

If you encounter issues after installation, check the following log files:

- `%VM_COMMON_DIR%\log.txt`: FLARE-VM installation log
- `%PROGRAMDATA%\chocolatey\logs\chocolatey.log`: Chocolatey package installation log
- `%LOCALAPPDATA%\Boxstarter\boxstarter.log`: Boxstarter installation log

Common post-installation issues include:

1. Tool download failures: Retry the installation of specific packages or check for network issues
2. Incompatible tools: Some tools may not work together or with specific Windows versions
3. System modification issues: Registry changes or system modifications may require a reboot

Sources: [README.md:134-162]()

## Complete Configuration Workflow

The following diagram illustrates the complete post-installation configuration workflow:

```mermaid
flowchart TD
    subgraph "FLARE-VM Post-Installation Configuration Workflow"
        Start["Completed FLARE-VM Installation"]
        
        Start --> EnvConfig["Environment Variable Configuration"]
        Start --> TaskbarConfig["Taskbar Layout Customization"]
        Start --> RegConfig["Registry Modifications"]
        Start --> CustomSteps["Custom Post-Installation Steps"]
        Start --> AddTools["Additional Tool Installation"]
        
        EnvConfig --> EditConfig["Edit config.xml"]
        TaskbarConfig --> EditLayout["Edit CustomStartLayout.xml"]
        RegConfig --> EditConfig
        CustomSteps --> EditConfig
        
        EditConfig --> ApplyChanges["Apply Configuration Changes<br>Re-run install.ps1 with parameters"]
        EditLayout --> ApplyChanges
        
        AddTools --> ChocoInstall["Use Chocolatey to Install<br>choco install package-name.vm -y"]
        
        ApplyChanges --> FinalConfig["Configured FLARE-VM Environment"]
        ChocoInstall --> FinalConfig
    end
```

Sources: [README.md:95-126](), [config.xml:1-234]()

## Conclusion

Post-installation configuration allows you to customize your FLARE-VM environment to meet your specific reverse engineering and malware analysis needs. By modifying the configuration file, you can control environment variables, installed packages, registry settings, and other system aspects to create an optimized workspace. For customization of specific tools within the environment, see [Tool Selection and Configuration](#4.2).

---

# Page: System Architecture

# System Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CONTRIBUTING.md](CONTRIBUTING.md)
- [README.md](README.md)
- [config.xml](config.xml)
- [install.ps1](install.ps1)

</details>



This document provides a comprehensive overview of FLARE-VM's internal architecture, detailing how its components work together to automate the creation of a Windows-based malware analysis and reverse engineering environment. This page explains the installation system, configuration management, and package deployment mechanisms that form the foundation of FLARE-VM.

For information about installing and using FLARE-VM, see [Installation Guide](#1.1). For details about the VirtualBox automation utilities included with FLARE-VM, see [VirtualBox Automation](#3).

## High-Level Architecture Overview

FLARE-VM consists of several integrated components that work together to transform a standard Windows virtual machine into a specialized reverse engineering workstation. The system leverages Boxstarter for installation orchestration and Chocolatey for package management.

```mermaid
graph TD
    User(("User")) --> Install["install.ps1"]
    Install --> ConfigSystem["Configuration System"]
    ConfigSystem --> ConfigXML["config.xml"]
    ConfigSystem --> StartLayout["LayoutModification.xml"]
    
    Install --> BoxstarterEngine["Boxstarter Engine"]
    BoxstarterEngine --> ChocolateyManager["Chocolatey Package Manager"]
    
    ConfigXML --> EnvVars["Environment Variables"]
    ConfigXML --> PackageList["Package Definitions"]
    ConfigXML --> RegSettings["Registry Settings"]
    ConfigXML --> CustomCommands["Custom Commands"]
    
    ChocolateyManager --> ToolPackages["Analysis Tool Packages"]
    
    Install --> UserInterface["Customization GUI"]
    UserInterface --> EnvVarSelection["Environment Path Selection"]
    UserInterface --> PackageSelection["Package Selection"]
    
    classDef entity stroke-width:1px;
    class User,Install,ConfigXML,BoxstarterEngine,ChocolateyManager,ToolPackages entity;
```

Sources: [install.ps1:17-83](), [README.md:1-14]()

## Installation System

The installation system is the core component of FLARE-VM that orchestrates the setup process, handling system checks, configuration management, package installation, and environment setup.

### Components and Installation Flow

The installation process is driven by the `install.ps1` script, which performs various checks before installing tools via Boxstarter and Chocolatey.

```mermaid
flowchart TD
    Start("User Executes install.ps1") --> SystemChecks{"System Checks"}
    SystemChecks -->|"Failed"| Exit["Installation Aborted"]
    SystemChecks -->|"Passed"| Dependencies["Install Dependencies\n(Boxstarter & Chocolatey)"]
    Dependencies --> ConfigLoad["Load Configuration"]
    ConfigLoad --> GuiEnabled{"GUI Mode?"}
    
    GuiEnabled -->|"Yes"| ShowGUI["Display Customization GUI"]
    GuiEnabled -->|"No"| UseCLI["Use Command Line Options"]
    
    ShowGUI --> UserConfig["User Customizes Settings"]
    UserConfig --> SaveConfig["Save Configuration"]
    UseCLI --> SaveConfig
    
    SaveConfig --> SetEnvVars["Set Environment Variables"]
    SetEnvVars --> InstallCommon["Install common.vm Module"]
    InstallCommon --> ApplyLayout["Apply Start Menu Layout"]
    ApplyLayout --> InstallTools["Install Selected Packages"]
    
    InstallTools --> RebootCheck{"Reboot Required?"}
    RebootCheck -->|"Yes"| Reboot["Reboot and Continue"]
    Reboot --> InstallTools
    RebootCheck -->|"No"| Complete["Installation Complete"]
```

Sources: [install.ps1:84-97](), [install.ps1:98-166](), [install.ps1:172-359](), [install.ps1:917-961](), [install.ps1:1003-1011]()

### System Validation

Before installation begins, `install.ps1` performs several validation checks to ensure the environment meets requirements:

| Check | Description |
|-------|-------------|
| PowerShell Version | Ensures PowerShell 5.0+ is available |
| Administrator Rights | Verifies script is running with admin privileges |
| Execution Policy | Confirms execution policy is set to Unrestricted |
| Windows Version | Checks compatibility with Windows 10+ |
| Virtual Machine | Verifies installation is on a VM (not host system) |
| Username Format | Ensures username has no spaces |
| Disk Space | Checks for minimum of 60GB disk space |
| Network Connectivity | Tests connections to required domains |
| Defender Status | Checks if Windows Defender is disabled |
| Tamper Protection | Verifies Tamper Protection is disabled |

Sources: [install.ps1:172-359]()

## Configuration System

The configuration system manages FLARE-VM settings through XML configuration files that define environment variables, package selection, and system customizations.

### Configuration File Structure

The primary configuration file (`config.xml`) contains multiple sections that control different aspects of the FLARE-VM environment:

```mermaid
graph TB
    ConfigXML["config.xml"] --> EnvSection["Environment Variables\n<envs>"]
    ConfigXML --> PackageSection["Tool Packages\n<packages>"]
    ConfigXML --> AppSection["AppX Package Removal\n<apps>"]
    ConfigXML --> ServiceSection["Service Configuration\n<services>"]
    ConfigXML --> TaskSection["Task Disabling\n<tasks>"]
    ConfigXML --> PathSection["Path Items\n<path-items>"]
    ConfigXML --> RegistrySection["Registry Settings\n<registry-items>"]
    ConfigXML --> LocaleSection["System Locales\n<locales>"]
    ConfigXML --> CustomSection["Custom Commands\n<custom-items>"]
    
    EnvSection --> EnvVars["VM_COMMON_DIR\nTOOL_LIST_DIR\nRAW_TOOLS_DIR"]
    PackageSection --> PackageList["Tool Package Names"]
    RegistrySection --> RegEntries["Registry Modifications"]
    CustomSection --> PowerShellCmds["PowerShell Commands"]
```

Sources: [config.xml:18-234]()

### Environment Variables

FLARE-VM relies on three key environment variables to organize tools and supporting files:

| Variable | Default Value | Purpose |
|----------|---------------|---------|
| `VM_COMMON_DIR` | `%ProgramData%\_VM` | Shared modules and metadata storage |
| `TOOL_LIST_DIR` | `%UserProfile%\Desktop\Tools` | Tool categories and shortcuts |
| `RAW_TOOLS_DIR` | `%SystemDrive%\Tools` | Downloaded tools storage |

These variables are customizable through the installer GUI or by modifying the configuration file directly.

Sources: [config.xml:19-24](), [install.ps1:472-710]()

## Package Management System

FLARE-VM uses Chocolatey for package management, with packages hosted in multiple repositories including the VM-Packages MyGet repository.

### Package Sourcing and Installation

```mermaid
graph TB
    ChocolateyManager["Chocolatey Package Manager"] --> LocalRepo["Local Package Repository\n(Desktop)"]
    ChocolateyManager --> VMPackagesRepo["VM-Packages Repository\n(MyGet)"]
    ChocolateyManager --> ChocolateyRepo["Chocolatey Community Repository"]
    
    LocalRepo --> PackageInstall["Package Installation Process"]
    VMPackagesRepo --> PackageInstall
    ChocolateyRepo --> PackageInstall
    
    PackageInstall --> SuccessInstall["Successful Installation\nC:\ProgramData\chocolatey\lib"]
    PackageInstall --> FailedInstall["Failed Installation\nC:\ProgramData\chocolatey\lib-bad"]
    
    ConfigXML["config.xml\n<packages> Section"] --> BoxstarterEngine["Boxstarter Engine"]
    BoxstarterEngine --> ChocolateyManager
```

Sources: [install.ps1:374-415](), [install.ps1:1003-1011]()

### Package Categories System

Packages in FLARE-VM are organized by categories, which helps users select tools for specific reverse engineering tasks:

```mermaid
graph TB
    AllPackages["FLARE-VM Packages"] --> Disassemblers["Disassemblers/\nDecompilers"]
    AllPackages --> Debuggers["Debuggers"]
    AllPackages --> NetworkTools["Network Analysis"]
    AllPackages --> StaticTools["Static Analysis"]
    AllPackages --> DynamicTools["Dynamic Analysis"]
    AllPackages --> Utilities["Utilities"]
    
    Disassemblers --> IDA["idafree.vm\n(IDA Free)"]
    Disassemblers --> Ghidra["ghidra.vm"]
    Disassemblers --> DNSpy["dnspyex.vm"]
    
    Debuggers --> X64DBG["x64dbg.vm"]
    Debuggers --> WinDbg["windbg.vm"]
    
    NetworkTools --> Wireshark["wireshark.vm"]
    NetworkTools --> FakeNet["fakenet-ng.vm"]
    
    StaticTools --> PEStudio["pestudio.vm"]
    StaticTools --> CAPA["capa.vm"]
    
    DynamicTools --> ProcMon["sysinternals.vm"]
    DynamicTools --> SystemInformer["systeminformer.vm"]
```

Sources: [config.xml:24-147](), [install.ps1:490-538](), [install.ps1:754-888]()

## Customization GUI

FLARE-VM includes a graphical interface for customizing the installation, allowing users to select packages and configure environment paths.

```mermaid
graph TD
    InstallerGUI["FLARE-VM Installer GUI"] --> EnvVarGUI["Environment Variable Configuration"]
    InstallerGUI --> PackageGUI["Package Selection Interface"]
    
    EnvVarGUI --> VMCommonDirSet["VM_COMMON_DIR Setting"]
    EnvVarGUI --> ToolListDirSet["TOOL_LIST_DIR Setting"]
    EnvVarGUI --> RawToolsDirSet["RAW_TOOLS_DIR Setting"]
    
    PackageGUI --> CategoryFilter["Filter by Categories"]
    PackageGUI --> SelectAll["Select All Button"]
    PackageGUI --> DeselectAll["Deselect All Button"]
    PackageGUI --> Reset["Reset to Default Button"]
    
    CategoryFilter --> PackageCheckboxes["Individual Package\nCheckboxes"]
    PackageCheckboxes --> SaveSelection["Save Package Selection\nto config.xml"]
```

Sources: [install.ps1:472-715](), [install.ps1:754-910]()

## Post-Installation System

After package installation, FLARE-VM applies various customizations to optimize the environment for malware analysis:

1. **Desktop Environment**: Sets desktop background and start menu layout
2. **Registry Settings**: Configures Explorer settings and security features
3. **Network Configuration**: Disables Windows Firewall
4. **System Locales**: Installs multiple language packs for analyzing region-specific malware

```mermaid
graph TB
    PostInstallation["Post-Installation Process"] --> DesktopConfig["Desktop Environment\nConfiguration"]
    PostInstallation --> RegistryConfig["Registry Settings\nApplication"]
    PostInstallation --> NetworkConfig["Network\nConfiguration"]
    PostInstallation --> LocaleConfig["System Locales\nInstallation"]
    
    DesktopConfig --> BackgroundImage["Sets FLARE-VM\nBackground"]
    DesktopConfig --> StartLayout["Applies Custom\nStart Menu Layout"]
    
    RegistryConfig --> ExplorerSettings["Explorer Settings\n(Show Extensions, etc.)"]
    RegistryConfig --> SecuritySettings["Security Settings\n(Disable SmartScreen, etc.)"]
    
    NetworkConfig --> FirewallDisable["Disables Windows\nFirewall"]
    
    LocaleConfig --> InstallLanguages["Installs Multiple\nLanguage Packs"]
```

Sources: [config.xml:186-233](), [install.ps1:960-966]()

## Error Handling and Resilience

FLARE-VM includes mechanisms to handle installation failures and provide resilience during the installation process:

1. **Boxstarter Reboot Handling**: Automatically continues installation after system reboots
2. **Failed Package Tracking**: Records failed packages in `C:\ProgramData\chocolatey\lib-bad`
3. **Network Retries**: Attempts to recover from temporary network issues
4. **Progress Logging**: Creates detailed logs for troubleshooting

Sources: [install.ps1:98-116](), [install.ps1:967-1002]()

## Integration with VM-Packages Repository

FLARE-VM draws its tools from the [VM-Packages](https://github.com/mandiant/VM-Packages) repository, which contains Chocolatey package definitions for malware analysis tools. The relationship between FLARE-VM and VM-Packages is as follows:

```mermaid
graph LR
    FLAREVM["FLARE-VM Repository\n(Installer & Configuration)"] --> ConfigXML["config.xml\n(Package List)"]
    ConfigXML --> BoxstarterProcess["Boxstarter Installation\nProcess"]
    BoxstarterProcess --> ChocolateyProcess["Chocolatey Package\nManager"]
    ChocolateyProcess --> VMPackages["VM-Packages Repository\n(Package Definitions)"]
    VMPackages --> ToolSources["Tool Source\nLocations"]
    ToolSources --> ToolInstall["Tool Installation\non VM"]
```

Sources: [README.md:1-14](), [CONTRIBUTING.md:9-15]()

This architecture allows FLARE-VM to be highly extensible and maintainable, with clear separation between the installation infrastructure and the tool package definitions.

---

# Page: Core Components

# Core Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LayoutModification.xml](LayoutModification.xml)
- [config.xml](config.xml)
- [install.ps1](install.ps1)

</details>



This page documents the fundamental components that form the foundation of FLARE-VM's architecture. These components work together to create and configure a Windows environment specialized for malware analysis and reverse engineering.

For information about how to install and use FLARE-VM, see [Installation Guide](#1.1). For details on how packages are managed, see [Package Management System](#2.2).

## Core Architecture Overview

FLARE-VM's core architecture consists of several key components that orchestrate the automated setup process:

```mermaid
graph TD
    install["install.ps1"] -->|reads| config["config.xml"]
    install -->|reads| layout["LayoutModification.xml"]
    install -->|configures| boxstarter["Boxstarter"]
    boxstarter -->|uses| chocolatey["Chocolatey"]
    chocolatey -->|installs| packages["Tool Packages"]
    config -->|defines| envVars["Environment Variables"]
    config -->|lists| packageList["Package List"]
    config -->|configures| systemSettings["System Settings"]
```

Sources: [install.ps1:17-33](), [config.xml:18-24]()

## Installation Script (`install.ps1`)

The installation script is the primary entry point for FLARE-VM setup. This PowerShell script:

1. Validates system requirements
2. Installs and configures dependencies (Boxstarter, Chocolatey)
3. Processes configuration files
4. Provides a GUI for customization (when not disabled)
5. Sets up environment variables
6. Installs selected tools
7. Applies system configurations

### Command-Line Parameters

The script supports these parameters to customize installation:

| Parameter | Description |
|-----------|-------------|
| `-password` | Current user password for automated reboots |
| `-noPassword` | Skip password requirement for reboots |
| `-customConfig` | Path or URL to a custom configuration file |
| `-customLayout` | Path or URL to a custom taskbar layout file |
| `-noWait` | Skip installation message and delay |
| `-noGui` | Skip customization GUI |
| `-noReboots` | Prevent system reboots (not recommended) |
| `-noChecks` | Skip validation checks (not recommended) |

Sources: [install.ps1:34-57](), [install.ps1:85-94]()

### Key Functions

The installation script contains several critical utility functions:

1. **`Save-FileFromUrl`**: Downloads files from URLs with error handling
2. **`Test-WebConnection`**: Validates internet connectivity
3. **`Get-ConfigFile`**: Obtains configuration files (either local or remote)
4. **`Get-Packages-Categories`**: Retrieves package information from MyGet
5. **`Install-Selected-Packages`**: Adds selected packages to configuration

Sources: [install.ps1:99-116](), [install.ps1:119-149](), [install.ps1:152-166]()

### Installation Process Flow

The complete installation process follows this flow:

```mermaid
flowchart TD
    Start(["Script Execution"]) --> CheckParams["Parse Command Parameters"]
    CheckParams --> NoChecks{"$noChecks?"}
    
    NoChecks -->|"No"| ValidateSystem["System Validation"]
    NoChecks -->|"Yes"| SkipChecks["Skip Validation"]
    
    ValidateSystem --> ValidatePS["Check PowerShell Version"]
    ValidatePS --> ValidateAdmin["Check Admin Rights"]
    ValidateAdmin --> ValidateExec["Check Execution Policy"]
    ValidateExec --> ValidateOS["Check OS Version"]
    ValidateOS --> ValidateVM["Check if Virtual Machine"]
    ValidateVM --> ValidateDisk["Check Disk Space"]
    ValidateDisk --> ValidateNetwork["Test-WebConnection()"]
    ValidateNetwork --> ValidateDefender["Check Windows Defender"]
    
    ValidateDefender --> CredentialCheck
    SkipChecks --> CredentialCheck["Get Credentials (if needed)"]
    
    CredentialCheck --> PrepareEnv["Prepare Environment"]
    PrepareEnv --> InstallDeps["Install Dependencies"]
    InstallDeps --> ConfigBoxstarter["Configure Boxstarter Options"]
    ConfigBoxstarter --> ConfigChoco["Configure Chocolatey"]
    
    ConfigChoco --> GetConfig["Get-ConfigFile(config.xml)"]
    GetConfig --> NoGui{"$noGui?"}
    
    NoGui -->|"No"| ShowGUI["Display GUI for Customization"]
    NoGui -->|"Yes"| SkipGUI["Skip GUI"]
    
    ShowGUI --> SaveConfig["Save Configuration"]
    SkipGUI --> SaveConfig
    
    SaveConfig --> SetEnvVars["Set Environment Variables"]
    SetEnvVars --> InstallCommon["Install common.vm"]
    InstallCommon --> ApplyLayout["Apply Start Menu Layout"]
    
    ApplyLayout --> InstallDebloat["Install debloat.vm"]
    InstallDebloat --> InstallBG["Download Background Image"]
    
    InstallBG --> InstallTools["Install Selected Packages"]
    InstallTools --> Complete(["Installation Complete"])
```

Sources: [install.ps1:172-359](), [install.ps1:361-372](), [install.ps1:374-398](), [install.ps1:917-1012]()

## Configuration System (`config.xml`)

The `config.xml` file serves as the central configuration for FLARE-VM, defining what gets installed and how the system is configured.

### Structure

The configuration file has a clear XML structure with these main sections:

```
<config>
    <envs> - Environment variables
    <packages> - Tools to install
    <apps> - AppX packages to remove
    <services> - Services to configure
    <tasks> - Scheduled tasks to disable
    <path-items> - Files/folders to remove
    <registry-items> - Registry modifications
    <locales> - System locales to install
    <custom-items> - Custom PowerShell commands
</config>
```

Sources: [config.xml:18-234]()

### Environment Variables

The configuration defines these key environment variables:

| Variable | Default Value | Purpose |
|----------|---------------|---------|
| `VM_COMMON_DIR` | `%ProgramData%\_VM` | Shared module and metadata storage |
| `TOOL_LIST_DIR` | `%UserProfile%\Desktop\Tools` | Tool categories and shortcuts |
| `RAW_TOOLS_DIR` | `%SystemDrive%\Tools` | Downloaded tools storage |

These variables can be customized through the GUI during installation.

Sources: [config.xml:19-23](), [install.ps1:542-709]()

### Package Management

The configuration includes an extensive list of security tools to be installed via Chocolatey. The default configuration includes over 120 packages organized by functional categories. A sample of these packages includes:

```mermaid
graph TD
    subgraph "Tool Categories"
        disasm["Disassemblers/Decompilers"] --> ida["idafree.vm"]
        disasm --> ghidra["ghidra.vm"]
        disasm --> dnspy["dnspyex.vm"]
        
        debug["Debuggers"] --> x64dbg["x64dbg.vm"] 
        debug --> windbg["windbg.vm"]
        
        network["Network Analysis"] --> wireshark["wireshark.vm"]
        network --> fakenet["fakenet-ng.vm"]
        network --> nmap["nmap.vm"]
        
        static["Static Analysis"] --> pestudio["pestudio.vm"]
        static --> capa["capa.vm"]
        static --> expsuit["explorersuite.vm"]
        
        dynamic["Dynamic Analysis"] --> systeminformer["systeminformer.vm"]
        dynamic --> sysint["sysinternals.vm"]
        dynamic --> hollows["hollowshunter.vm"]
    end
```

Sources: [config.xml:24-147]()

### System Configuration

The configuration also specifies various system settings:

1. **Registry Modifications**: File explorer settings, security settings, etc.
2. **Service Configurations**: Disable Windows services that interfere with analysis
3. **Scheduled Task Disabling**: Prevent automatic tasks
4. **Custom Commands**: Execute specific PowerShell commands
5. **System Locales**: Install additional language packs

Sources: [config.xml:178-233]()

## Layout Customization (`LayoutModification.xml`)

The `LayoutModification.xml` file defines the Windows Start menu and taskbar layout, providing quick access to commonly used tools:

```mermaid
graph LR
    layout["LayoutModification.xml"] -->|configures| taskbar["Windows Taskbar"]
    taskbar -->|pins| fileExplorer["File Explorer"]
    taskbar -->|pins| terminal["Windows Terminal"]
    taskbar -->|pins| cyberchef["CyberChef"]
    taskbar -->|pins| ida["IDA"]
    taskbar -->|pins| fakenet["FakeNet"]
    taskbar -->|pins| cffExplorer["CFF Explorer"]
    taskbar -->|pins| procExp["Process Explorer"]
    taskbar -->|pins| procMon["Process Monitor"]
    taskbar -->|pins| notepad["Notepad++"]
    taskbar -->|pins| visualStudio["Visual Studio"]
```

Sources: [LayoutModification.xml:31-46](), [install.ps1:944-950]()

## Component Interaction During Installation

The following sequence diagram illustrates how the core components interact during the installation process:

```mermaid
sequenceDiagram
    participant User as "User"
    participant Install as "install.ps1"
    participant Config as "config.xml"
    participant Layout as "LayoutModification.xml"
    participant Boxstarter as "Boxstarter Module"
    participant Choco as "Chocolatey"
    
    User->>Install: Execute script with parameters
    
    Install->>Install: Test-WebConnection("github.com")
    Install->>Install: Test-WebConnection("raw.githubusercontent.com")
    
    alt $customConfig provided
        Install->>Install: Use custom config path
    else
        Install->>Install: Use default GitHub config
    end
    
    Install->>Install: Get-ConfigFile("config.xml")
    
    alt $noGui = false
        Install->>User: Display configuration GUI
        User->>Install: Customize environment variables
        Install->>User: Display package selection GUI
        User->>Install: Select packages to install
    end
    
    Install->>Config: Save modified configuration
    
    loop For each environment variable
        Install->>System: SetEnvironmentVariable()
    end
    
    Install->>Choco: choco install common.vm
    
    alt $customLayout provided
        Install->>Install: Use custom layout path
    else
        Install->>Install: Use default GitHub layout
    end
    
    Install->>Install: Get-ConfigFile("LayoutModification.xml")
    Install->>Choco: choco install debloat.vm
    
    Install->>Boxstarter: Install-BoxstarterPackage("installer.vm")
    Boxstarter->>Choco: Install packages from config.xml
    
    Install->>User: Installation complete
```

Sources: [install.ps1:85-1012]()

## Core Dependencies

FLARE-VM relies on two primary dependencies to handle package installation and system configuration:

1. **Boxstarter**: Provides resilient installation that can survive reboots and manages Windows configuration
2. **Chocolatey**: Package manager for Windows that automates software installation

The installation script checks for these dependencies, installs them if missing, and configures them with appropriate settings.

```mermaid
graph TD
    Install["install.ps1"] -->|checks| BoxstarterCheck["Boxstarter Check"]
    BoxstarterCheck -->|"version < 3.0.2"| InstallBoxstarter["Install Boxstarter"]
    BoxstarterCheck -->|"version >= 3.0.2"| ImportBoxstarter["Import Boxstarter Module"]
    
    ImportBoxstarter --> ChocoCheck["Chocolatey Check"]
    InstallBoxstarter --> ImportBoxstarter
    
    ChocoCheck -->|"version < 2.0.0"| UpdateChoco["Update Chocolatey"]
    ChocoCheck -->|"version >= 2.0.0"| ConfigureChoco["Configure Chocolatey"]
    
    UpdateChoco --> ConfigureChoco
    ConfigureChoco --> BoxstarterConfig["Configure Boxstarter Options"]
```

Sources: [install.ps1:374-398](), [install.ps1:399-425](), [install.ps1:409-413]()

This documentation provides an overview of the core components of FLARE-VM and how they interact to create a specialized Windows environment for malware analysis and reverse engineering.

---

# Page: Package Management System

# Package Management System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CONTRIBUTING.md](CONTRIBUTING.md)
- [README.md](README.md)
- [config.xml](config.xml)
- [install.ps1](install.ps1)

</details>



This document explains how FLARE-VM manages and installs software packages using Chocolatey and Boxstarter. It covers the core package management components, workflow, and customization options. For information about installing FLARE-VM itself, see [Installation Guide](#1.1). For details about the configuration system, see [Core Components](#2.1).

## 1. Overview

FLARE-VM uses a sophisticated package management system to automate the installation and configuration of reverse engineering tools. The system leverages two main technologies:

1. **Chocolatey**: A Windows-based Nuget package management system where packages contain PowerShell installation scripts
2. **Boxstarter**: A framework that leverages Chocolatey to automate software installation with added features like reboot resilience and environment configuration

Together, these technologies allow FLARE-VM to install complex tool suites with minimal user intervention while handling dependencies, reboots, and system configuration.

Sources: [README.md:1-2](), [install.ps1:22-26]()

## 2. Core Package Management Components

### 2.1. Component Architecture

```mermaid
flowchart TD
    subgraph "FLARE-VM Package Management System"
        config["config.xml
        Package Definitions"]
        Install["install.ps1
        Installation Script"]
        Boxstarter["Boxstarter
        Reboot Resilience"]
        Chocolatey["Chocolatey
        Package Manager"]
        PackageSources["Package Sources
        (MyGet/Chocolatey)"]
        Packages["Tool Packages
        (.nupkg files)"]
        
        Install --> |"Reads"| config
        Install --> |"Uses"| Boxstarter
        Boxstarter --> |"Leverages"| Chocolatey
        Chocolatey --> |"Pulls from"| PackageSources
        PackageSources --> |"Contains"| Packages
        Chocolatey --> |"Installs"| Packages
    end
```

Sources: [install.ps1:382-390](), [install.ps1:417-424](), [README.md:1-2]()

### 2.2. Chocolatey

Chocolatey serves as the foundational package manager in FLARE-VM. It handles:

- Downloading packages from configured sources
- Installing packages and their dependencies
- Managing package versions and updates
- Providing a consistent interface for software installation

FLARE-VM configures Chocolatey with specific settings to optimize the installation process:

```
choco feature enable -n allowGlobalConfirmation
choco feature enable -n allowEmptyChecksums
choco config set cacheLocation $cache
```

Sources: [install.ps1:417-424]()

### 2.3. Boxstarter

Boxstarter extends Chocolatey with additional capabilities essential for FLARE-VM's installation:

- **Reboot resilience**: Automatically logs back in after reboots to continue installation
- **Windows configuration**: Handles Windows Explorer settings, power options, etc.
- **Orchestration**: Manages the sequence of package installations

FLARE-VM configures Boxstarter with these options:

```
$Boxstarter.RebootOk = (-not $noReboots.IsPresent)
$Boxstarter.NoPassword = $noPassword.IsPresent
$Boxstarter.AutoLogin = $true
$Boxstarter.SuppressLogging = $True
```

Sources: [install.ps1:408-413]()

### 2.4. Package Sources

FLARE-VM configures multiple package sources with specific priority:

1. Local directory (desktop path)
2. MyGet VM-Packages feed (https://www.myget.org/F/vm-packages/api/v2)
3. Chocolatey.org public repository

This configuration ensures FLARE-VM can access both custom security tool packages and standard public packages:

```
Set-BoxstarterConfig -NugetSources "$desktopPath;.;https://www.myget.org/F/vm-packages/api/v2;https://myget.org/F/vm-packages/api/v2;https://chocolatey.org/api/v2"
choco sources add -n="vm-packages" -s "$desktopPath;.;https://www.myget.org/F/vm-packages/api/v2;https://myget.org/F/vm-packages/api/v2" --priority 1
```

Sources: [install.ps1:414-419]()

## 3. Package Installation Workflow

### 3.1. Installation Process Flow

```mermaid
sequenceDiagram
    participant User
    participant Installer as "install.ps1"
    participant GUI as "Package Selection GUI"
    participant Config as "config.xml"
    participant Boxstarter
    participant Chocolatey
    participant Packages as "Tool Packages"
    
    User->>Installer: Execute with parameters
    Installer->>Installer: Verify requirements
    Installer->>Config: Download/load configuration
    
    alt noGui flag not set
        Installer->>GUI: Display customization GUI
        GUI->>User: Present package options
        User->>GUI: Select desired packages
        GUI->>Config: Update configuration
    end
    
    Installer->>Boxstarter: Initialize with credentials
    Installer->>Boxstarter: Install installer.vm package
    Boxstarter->>Chocolatey: Install packages from config
    
    loop For each package in config
        Chocolatey->>Packages: Download package
        Packages->>Chocolatey: Execute installation script
        
        alt Reboot required
            Chocolatey->>Boxstarter: Signal reboot needed
            Boxstarter->>User: Reboot system
            Boxstarter->>Boxstarter: Auto-login after reboot
            Boxstarter->>Chocolatey: Resume installation
        end
    end
    
    Installer->>User: Installation complete
```

Sources: [install.ps1:1004-1011](), [install.ps1:471-915]()

### 3.2. Package Installation Sequence

The installation process follows these key steps:

1. **Configuration loading**: The installer loads the default or custom configuration file
2. **Package selection**: Users can customize package selection through the GUI or use defaults
3. **Environment preparation**: Core packages like `common.vm` and `debloat.vm` are installed first
4. **Main package installation**: The `installer.vm` package orchestrates installation of all selected packages
5. **Reboot handling**: Boxstarter manages reboots as needed during installation

Sources: [install.ps1:934-958](), [install.ps1:1004-1011]()

## 4. Package Configuration and Selection

### 4.1. Package Definition in config.xml

The `config.xml` file defines all packages to be installed. Each package is specified with a simple notation:

```xml
<packages>
    <package name="010editor.vm"/>
    <package name="7zip.vm"/>
    <package name="apimonitor.vm"/>
    <!-- Additional packages -->
</packages>
```

This structure allows for straightforward addition or removal of packages from the installation.

Sources: [config.xml:24-147]()

### 4.2. Package Categories and Metadata

Packages in FLARE-VM are organized by categories, which are defined by tags in the package metadata. The main categories include:

| Category | Purpose | Example Packages |
|----------|---------|------------------|
| Disassemblers/Decompilers | Reverse code to assembly or source | IDA Free, Ghidra, dnSpy |
| Debuggers | Dynamic code analysis | x64dbg, WinDbg |
| Network Analysis | Analyze network traffic | Wireshark, FakeNet-NG |
| Static Analysis | Examine files without execution | PEStudio, CAPA |
| Dynamic Analysis | Observe runtime behavior | Process Monitor, System Informer |
| Utilities | General purpose tools | 7-Zip, CyberChef |

The package GUI retrieves this metadata from the MyGet repository API to display organized package selection options.

Sources: [install.ps1:490-538]()

### 4.3. Package Selection GUI

```mermaid
flowchart TD
    subgraph "Package Selection Process"
        Start["Launch install.ps1"] --> CheckGUI{"noGui flag\nset?"}
        CheckGUI -->|"No"| LoadPackages["Load packages\nfrom MyGet API"]
        CheckGUI -->|"Yes"| UseConfig["Use packages\nfrom config.xml"]
        
        LoadPackages --> DisplayGUI["Display package selection GUI"]
        DisplayGUI --> CategorizePackages["Organize packages\nby category"]
        CategorizePackages --> UserSelection["User selects\ndesired packages"]
        UserSelection --> UpdateConfig["Update config.xml\nwith selections"]
        
        UpdateConfig --> InstallProcess["Begin installation\nprocess"]
        UseConfig --> InstallProcess
    end
```

The GUI provides several key functions:

1. **Category organization**: Displays packages grouped by functional category
2. **Package information**: Shows package name and description for each tool
3. **Selection options**: Allows selecting individual packages or entire categories
4. **Preset configurations**: Options to reset to default configuration or select/deselect all

Sources: [install.ps1:777-907]()

### 4.4. API-Based Package Discovery

The FLARE-VM installer dynamically queries the MyGet API to retrieve package information:

```powershell
$vmPackagesUrl = "https://www.myget.org/F/vm-packages/api/v2/Packages?$filter=IsLatestVersion%20eq%20true"
```

This approach allows the installer to always present the latest available packages, organized by category, without hardcoding this information in the installer itself.

Sources: [install.ps1:490-538]()

## 5. Post-Installation Package Management

### 5.1. Package Updates

Package updates are handled through Chocolatey's standard update mechanism. However, as noted in the README:

> Note that package updates are best effort and that updates are not being tested. If you encounter errors, perform a fresh FLARE-VM install.

This limitation is important to understand when maintaining a FLARE-VM installation over time.

Sources: [README.md:163-166]()

### 5.2. Troubleshooting Package Installation Failures

When packages fail to install, FLARE-VM provides several troubleshooting paths:

1. **Log files**:
   - `%VM_COMMON_DIR%\log.txt`
   - `%PROGRAMDATA%\chocolatey\logs\chocolatey.log`
   - `%LOCALAPPDATA%\Boxstarter\boxstarter.log`

2. **Failed package location**:
   - Chocolatey stores failed packages in `C:\ProgramData\chocolatey\lib-bad`

3. **Manual installation**:
   - Failed packages can be installed manually using `choco install -y <package_name>`

Sources: [README.md:133-161]()

## 6. Integration with FLARE-VM Environment

### 6.1. Environment Variables

The package management system leverages environment variables to ensure consistent installation paths:

| Variable | Default Value | Purpose |
|----------|---------------|---------|
| VM_COMMON_DIR | %ProgramData%\_VM | Shared module and metadata storage |
| TOOL_LIST_DIR | %UserProfile%\Desktop\Tools | Tool categories and shortcuts |
| RAW_TOOLS_DIR | %SystemDrive%\Tools | Downloaded tool storage |

These variables are set during installation and can be customized through the GUI.

Sources: [config.xml:19-23](), [install.ps1:581-665]()

### 6.2. Environment Integration Flow

```mermaid
flowchart LR
    subgraph "Package Installation Environment Integration"
        config["config.xml\nEnvironment Variables"] --> install["install.ps1\nSets System Variables"]
        install --> common["common.vm\nCreates Directory Structure"]
        common --> packages["Tool Packages\nInstall to Defined Paths"]
        packages --> shortcuts["Creates Shortcuts\nin TOOL_LIST_DIR"]
    end
```

Sources: [install.ps1:923-929](), [install.ps1:934-935]()

## 7. Conclusion

FLARE-VM's package management system provides a robust framework for consistently installing and configuring security tools. By leveraging Chocolatey and Boxstarter, it automates complex installations while providing flexibility through customization options. Understanding how this system works allows users to effectively customize their FLARE-VM installations and troubleshoot any issues that arise.

---

# Page: VirtualBox Automation

# VirtualBox Automation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [virtualbox/README.md](virtualbox/README.md)
- [virtualbox/vboxcommon.py](virtualbox/vboxcommon.py)

</details>



The VirtualBox Automation system provides a suite of Python scripts to streamline the creation, configuration, management, and export of FLARE-VM virtual machines. These tools help analysts efficiently set up consistent environments for malware analysis and reverse engineering, manage VM snapshots, control network isolation, and create distributable VMs. For detailed information about creating and building VMs, see [VM Creation and Building](#3.1). For snapshot management specifics, see [Snapshot Management](#3.2).

## 1. Core Architecture

The VirtualBox Automation system is built around a central module (`vboxcommon.py`) that provides common functionality used by specialized scripts for specific VM management tasks.

### VirtualBox Automation Architecture

```mermaid
flowchart TD
    subgraph "FLARE-VM VirtualBox Automation"
        vboxcommon["vboxcommon.py<br>Core VBox Management"]
        
        clean["vbox-clean-snapshots.py<br>Delete Snapshots Recursively"]
        adapter["vbox-adapter-check.py<br>Verify Network Isolation"]
        export["vbox-export-snapshot.py<br>Export VM to OVA"]
        build["vbox-build-flare-vm.py<br>Automate VM Creation"]
        
        vboxcommon --> clean
        vboxcommon --> adapter
        vboxcommon --> export
        vboxcommon --> build
        
        build --> yaml["YAML Configuration Files"]
    end
    
    vboxmanage["VBoxManage CLI Tool"] <--> vboxcommon
    
    user(("User")) --> clean
    user --> adapter
    user --> export
    user --> build
```

The system works by providing Python wrappers around VirtualBox's command-line interface (VBoxManage) to automate common tasks and implement higher-level workflows.

Sources: [virtualbox/vboxcommon.py:45-90](), [virtualbox/README.md:1-13]()

## 2. Core Functionality

The `vboxcommon.py` module serves as the foundation for all VirtualBox automation scripts, providing essential functions for VM management.

### Key Functions in vboxcommon.py

```mermaid
classDiagram
    class "vboxcommon.py" {
        +run_vboxmanage()
        +get_vm_uuid()
        +get_vm_state()
        +ensure_vm_running()
        +ensure_vm_shutdown()
        +restore_snapshot()
        +export_vm()
        +set_network_to_hostonly()
        +ensure_hostonlyif_exists()
    }
    
    class "VirtualBox Management" {
        VM State Control
        Snapshot Operations
        Network Configuration
        VM Export
    }
    
    "vboxcommon.py" --> "VirtualBox Management" : implements
```

### Key Component Functions

The core functionality includes:

1. **VM State Management**
   - `get_vm_state`: Retrieves the current state of a VM (running, poweroff, saved, etc.)
   - `ensure_vm_running`: Ensures a VM is running and a user is logged in
   - `ensure_vm_shutdown`: Safely shuts down a running VM

2. **Snapshot Operations**
   - `restore_snapshot`: Restores a VM to a specified snapshot

3. **Network Configuration**
   - `get_hostonlyif_name`: Gets the name of the host-only network interface
   - `ensure_hostonlyif_exists`: Ensures a host-only interface exists, creating one if needed
   - `set_network_to_hostonly`: Configures a VM to use only a host-only network adapter

4. **VM Export**
   - `export_vm`: Exports a VM to OVA format with SHA256 verification

5. **VBoxManage Integration**
   - `run_vboxmanage`: Core function that executes VBoxManage commands with error handling

Sources: [virtualbox/vboxcommon.py:45-90](), [virtualbox/vboxcommon.py:207-307]()

## 3. VirtualBox Scripts

FLARE-VM provides four main VirtualBox automation scripts, each addressing a specific VM management need.

### Script Functions and Relationships

```mermaid
flowchart LR
    subgraph "Network Management"
        adapter["vbox-adapter-check.py"]
        adapterF1["Check adapter status"]
        adapterF2["Identify security issues"]
        adapterF3["Convert to host-only"]
        adapter --- adapterF1
        adapter --- adapterF2
        adapter --- adapterF3
    end
    
    subgraph "Snapshot Management"
        clean["vbox-clean-snapshots.py"]
        cleanF1["List snapshots"]
        cleanF2["Recursively delete snapshots"]
        cleanF3["Skip specified snapshots"]
        clean --- cleanF1
        clean --- cleanF2
        clean --- cleanF3
        
        export["vbox-export-snapshot.py"]
        exportF1["Restore snapshot"]
        exportF2["Configure network"]
        exportF3["Export to OVA"]
        exportF4["Generate SHA256"]
        export --- exportF1
        export --- exportF2
        export --- exportF3
        export --- exportF4
    end
    
    subgraph "VM Automation"
        build["vbox-build-flare-vm.py"]
        buildF1["Restore base snapshot"]
        buildF2["Install FLARE-VM"]
        buildF3["Create snapshots"]
        buildF4["Apply customizations"]
        buildF5["Export to OVA"]
        build --- buildF1
        build --- buildF2
        build --- buildF3
        build --- buildF4
        build --- buildF5
    end
    
    build -.- export
```

### 3.1 vbox-adapter-check.py

This script checks and manages the network configuration of VirtualBox VMs:

- Displays the status of all network adapters for all VMs
- Identifies dynamic analysis VMs (those with `.dynamic` in the name)
- Detects and optionally corrects network adapters that could enable malware to access the internet
- Can disable non-host-only adapters in dynamic analysis VMs for isolation

Example output:
```
windows10 1: Enabled  HostOnly
windows10 2: Disabled Null
FLARE-VM.20240808.dynamic 1: Enabled  NAT
FLARE-VM.20240808.dynamic 2: Disabled NAT
```

Sources: [virtualbox/README.md:61-94]()

### 3.2 vbox-clean-snapshots.py

This script helps manage VirtualBox VM snapshots:

- Lists all snapshots in a specified VM
- Allows recursive deletion of snapshots and their children
- Can skip snapshots matching specified patterns
- Simplifies cleanup after creating many analysis snapshots

Sources: [virtualbox/README.md:6-58]()

### 3.3 vbox-export-snapshot.py

This script automates the process of exporting VirtualBox snapshots:

- Restores a specified snapshot
- Configures the VM with a single host-only network interface
- Exports the VM to OVA format
- Generates a SHA256 hash file for verification
- Allows custom descriptions and export directories

```mermaid
sequenceDiagram
    participant User
    participant Script as "vbox-export-snapshot.py"
    participant vboxcommon as "vboxcommon.py"
    participant VBox as "VBoxManage"
    
    User->>Script: Run with VM/snapshot names
    Script->>vboxcommon: restore_snapshot()
    vboxcommon->>VBox: Restore snapshot
    Script->>vboxcommon: set_network_to_hostonly()
    vboxcommon->>VBox: Configure network
    Script->>vboxcommon: export_vm()
    vboxcommon->>VBox: Export VM to OVA
    vboxcommon->>Script: Return export path
    Script->>Script: Generate SHA256
    Script->>User: Show completion message
```

Sources: [virtualbox/README.md:96-120](), [virtualbox/vboxcommon.py:168-205]()

### 3.4 vbox-build-flare-vm.py

This script provides end-to-end automation for creating FLARE-VM virtual machines:

- Restores a pre-existing "BUILD-READY" snapshot of a clean Windows installation
- Copies FLARE-VM installation files into the guest VM
- Installs FLARE-VM and required tools
- Creates a "base" snapshot
- Generates subsequent snapshots based on YAML configuration
- Can export VMs as OVA files

The script relies on a YAML configuration file that specifies:
- VM name and export details
- Snapshot information
- Custom commands to execute
- Legal notices to apply
- Files/folders to exclude during cleanup

```mermaid
flowchart TD
    Start(["Start"]) --> RestoreBase["Restore BUILD-READY Snapshot"]
    RestoreBase --> CopyFiles["Copy Installation Files"]
    CopyFiles --> InstallFLARE["Install FLARE-VM"]
    InstallFLARE --> BaseSnapshot["Create base Snapshot"]
    BaseSnapshot --> ReadConfig["Read YAML Configuration"]
    ReadConfig --> ProcessSnapshots["Process Configured Snapshots"]
    
    subgraph "For Each Snapshot"
        ProcessSnapshots --> RestoreParent["Restore Parent Snapshot"]
        RestoreParent --> RunCommands["Run Custom Commands"]
        RunCommands --> ApplyLegal["Apply Legal Notices"]
        ApplyLegal --> Cleanup["Perform Cleanup"]
        Cleanup --> CreateSnap["Create New Snapshot"]
        CreateSnap --> ExportOVA["Export to OVA (Optional)"]
    end
    
    ExportOVA --> End(["Complete"])
```

Sources: [virtualbox/README.md:122-139]()

## 4. Network Isolation Management

For effective malware analysis, proper network isolation is critical. The VirtualBox automation scripts provide several features to manage network isolation:

### 4.1 Host-Only Network Configuration

The `set_network_to_hostonly` function in `vboxcommon.py` configures VMs to use only a host-only network adapter:

1. Ensures the VM is shut down
2. Verifies or creates a host-only interface
3. Sets all network adapters to "none"
4. Configures only NIC 1, setting it to "hostonly"
5. Verifies the configuration was applied correctly

Host-only networking provides an isolated environment where the VM can communicate with the host machine but not access the external network, preventing malware from communicating with command and control servers or downloading additional payloads.

Sources: [virtualbox/vboxcommon.py:121-159]()

### 4.2 Network Adapter Checking

The `vbox-adapter-check.py` script helps maintain network isolation by:

1. Identifying all VM network adapters and their types (NAT, Bridged, Host-Only, etc.)
2. Flagging potential security risks in dynamic analysis VMs
3. Optionally converting non-isolated adapters to host-only adapters

This is particularly important for VMs with `.dynamic` in their name, as these are assumed to be used for dynamic malware analysis and should not have internet access.

Sources: [virtualbox/README.md:61-94]()

## 5. Practical Examples

### 5.1 Exporting a Snapshot

To export a VM snapshot named "Clean" from a VM named "FLARE-VM" with a custom description:

```
./vbox-export-snapshot.py "FLARE-VM" "Clean" --description "Clean FLARE-VM snapshot with all tools installed"
```

The script will:
1. Restore the "Clean" snapshot
2. Configure the VM for host-only networking
3. Export the VM to `~/EXPORTED VMS/Clean.ova`
4. Generate a SHA256 hash file at `~/EXPORTED VMS/Clean.ova.sha256`

Sources: [virtualbox/README.md:96-120]()

### 5.2 Cleaning Up Snapshots

To delete all snapshots in a VM named "FLARE-VM.analysis" except those containing the word "clean":

```
./vbox-clean-snapshots.py "FLARE-VM.analysis" --skip "clean"
```

The script will:
1. List all snapshots in the VM
2. Identify snapshots to be deleted (excluding those with "clean" in the name)
3. Prompt for confirmation
4. Delete the selected snapshots recursively

Sources: [virtualbox/README.md:6-58]()

### 5.3 Automating VM Creation

A typical workflow using `vbox-build-flare-vm.py` involves:

1. Creating a clean Windows VM with VirtualBox
2. Setting up the VM to meet FLARE-VM requirements
3. Creating a "BUILD-READY" snapshot
4. Creating a YAML configuration file
5. Running the build script

Example YAML configuration structure:
```yaml
vm_name: "FLARE-VM.base"
exported_vm_name: "FLARE-VM"
snapshots:
  - name: "base"
    description: "Clean FLARE-VM installation"
    export: true
    custom_commands:
      - "powershell -c \"Set-ExecutionPolicy Unrestricted\""
  - name: "configured"
    parent: "base"
    description: "Configured for analysis"
    export: true
    exclude_cleanup:
      - "C:\\Tools"
```

Sources: [virtualbox/README.md:122-139]()

## Summary

The VirtualBox Automation system in FLARE-VM provides a comprehensive set of tools for managing virtual machines for malware analysis and reverse engineering. By automating common tasks such as snapshot management, network isolation, and VM export, these scripts help analysts maintain efficient, consistent, and secure analysis environments.

The core module `vboxcommon.py` provides the foundation, while specialized scripts address specific needs like cleaning up snapshots, verifying network isolation, exporting VMs, and automating VM creation. Together, these tools streamline the process of setting up and maintaining FLARE-VM environments in VirtualBox.

---

# Page: VM Creation and Building

# VM Creation and Building

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [virtualbox/configs/win10_flare-vm.yaml](virtualbox/configs/win10_flare-vm.yaml)
- [virtualbox/vbox-build-flare-vm.py](virtualbox/vbox-build-flare-vm.py)
- [virtualbox/vbox-export-snapshot.py](virtualbox/vbox-export-snapshot.py)

</details>



This document explains how to create and build customized FLARE-VM virtual machines using the VirtualBox automation scripts provided in the repository. It covers the entire process from setting up a base VM to configuring, building, and exporting ready-to-use FLARE-VM instances. For information about snapshot management, see [Snapshot Management](#3.2), and for network configuration details, see [Network Configuration](#3.3).

## Overview

The FLARE-VM repository includes a comprehensive VirtualBox automation system that helps users create consistent, reproducible virtual machine environments for malware analysis. The main script, `vbox-build-flare-vm.py`, automates the following process:

1. Restoring a base Windows snapshot
2. Installing FLARE-VM with customizable configurations
3. Creating snapshots for different use cases
4. Exporting the snapshots as OVA files for distribution

```mermaid
flowchart TD
    subgraph "VirtualBox Automation Process"
        direction LR
        base["Base Windows VM\nwith 'BUILD-READY' snapshot"] --> restore["Restore Base Snapshot"]
        restore --> copy["Copy Required Files"]
        copy --> install["Install FLARE-VM"]
        install --> baseSnap["Create Base Snapshot"]
        baseSnap --> custom["Apply Customizations"]
        custom --> snap["Create Final Snapshots"]
        snap --> export["Export to OVA"]
    end
```

Sources: [virtualbox/vbox-build-flare-vm.py:197-258]()

## VM Building Architecture

The VM building system consists of several components that work together:

```mermaid
graph TD
    subgraph "VM Building Components"
        config["YAML Configuration\nDefines VM parameters and snapshots"] --> builder["vbox-build-flare-vm.py\nMain orchestration script"]
        builder --> vboxcommon["vboxcommon.py\nUtility functions"]
        vboxcommon --> vboxmanage["VBoxManage CLI\nVirtualBox management"]
        builder --> installer["install.ps1\nFLARE-VM installer"]
        
        requiredFiles["Required Files\nInstallers, configs, notices"] --> builder
    end

    subgraph "Outputs"
        builder --> snapshots["VM Snapshots"]
        builder --> ovas["OVA Exports"]
    end
```

Sources: [virtualbox/vbox-build-flare-vm.py:16-34](), [virtualbox/vbox-build-flare-vm.py:197-258]()

## YAML Configuration Format

The VM building process is controlled by a YAML configuration file that defines the VM name, exported VM name, and details for each snapshot to be created. This allows for easily creating multiple variations of FLARE-VM with different tool sets.

A typical configuration file has the following structure:

```yaml
VM_NAME: FLARE-VM.testing
EXPORTED_VM_NAME: FLARE-VM.Win10
SNAPSHOTS:
- extension: ".dynamic"
  description: "Windows 10 VM with FLARE-VM default configuration + additional tools"
  cmd: "choco install additional-tools.vm"
  legal_notice: "legal_notice.txt"
  protected_folders: "'folder1', 'folder2'"
  protected_files: "'file1.zip', 'license.txt'"
```

### Configuration Options

| Option | Description |
|--------|-------------|
| `VM_NAME` | Name of the source VirtualBox VM |
| `EXPORTED_VM_NAME` | Base name for exported VMs |
| `SNAPSHOTS` | List of snapshot configurations |
| `extension` | Suffix added to snapshot name |
| `description` | Description for exported OVA |
| `cmd` | PowerShell commands to run for customization |
| `legal_notice` | Filename of legal notice to apply |
| `protected_folders` | Folders to exclude from cleanup |
| `protected_files` | Files to exclude from cleanup |

Sources: [virtualbox/configs/win10_flare-vm.yaml:1-28]()

## Building Process in Detail

The VM building process follows these steps in sequence:

```mermaid
sequenceDiagram
    participant User as "User"
    participant Builder as "vbox-build-flare-vm.py"
    participant VM as "VirtualBox VM"
    participant FLARE as "FLARE-VM Installer"
    
    User->>Builder: Run with YAML config
    Builder->>VM: Restore "BUILD-READY" snapshot
    Builder->>VM: Copy required files
    Builder->>VM: Run FLARE-VM installer
    VM->>FLARE: Install packages
    Note over VM,FLARE: Installation can take several hours
    FLARE-->>VM: Installation complete
    Builder->>VM: Take base snapshot
    
    loop For each snapshot in config
        Builder->>VM: Restore base snapshot
        Builder->>VM: Run custom commands
        Builder->>VM: Set network to Host-Only
        Builder->>VM: Apply legal notice
        Builder->>VM: Run cleanup
        Builder->>VM: Take final snapshot
        Builder->>Builder: Export to OVA
    end
    
    Builder-->>User: Return OVA exports
```

Sources: [virtualbox/vbox-build-flare-vm.py:199-258](), [virtualbox/vbox-build-flare-vm.py:134-182]()

### Initial Setup

The script starts by:

1. Identifying the VM by name
2. Creating a log folder for installation logs
3. Restoring the "BUILD-READY" snapshot (a clean Windows installation with UAC disabled)
4. Copying required files to the VM

### FLARE-VM Installation

FLARE-VM is installed by:

1. Downloading the installation script from GitHub
2. Running it with customization options
3. Waiting for installation to complete
4. Taking a base snapshot named `<exported_vm_name>.<date>.base`

The installation process can take several hours depending on internet speed and system resources.

Sources: [virtualbox/vbox-build-flare-vm.py:134-182]()

### Snapshot Customization and Export

For each defined snapshot in the configuration:

1. The VM is reverted to the base snapshot
2. Custom commands are executed (like installing additional packages)
3. Network is set to Host-Only adapter
4. Legal notices are applied if specified
5. Cleanup is performed (excluding protected files/folders)
6. A final snapshot is taken
7. The snapshot is exported as an OVA file

Sources: [virtualbox/vbox-build-flare-vm.py:222-258]()

## Command-Line Usage

### vbox-build-flare-vm.py

The main script accepts several command-line arguments:

```
vbox-build-flare-vm.py <config_path> [options]
```

| Argument | Description |
|----------|-------------|
| `config_path` | Path to YAML configuration file |
| `--date` | Date to include in snapshot names (default: current date) |
| `--custom_config` | Use custom config.xml for FLARE-VM installation |
| `--do-not-install-flare-vm` | Skip FLARE-VM installation, use existing base snapshot |

Example usage:
```
./vbox-build-flare-vm.py configs/win10_flare-vm.yaml --custom_config --date=20240101
```

Sources: [virtualbox/vbox-build-flare-vm.py:261-306]()

### vbox-export-snapshot.py

For exporting individual snapshots, use:

```
vbox-export-snapshot.py <vm_name> <snapshot> [options]
```

| Argument | Description |
|----------|-------------|
| `vm_name` | Name of the VM to export from |
| `snapshot` | Name of the snapshot to export |
| `--description` | Description for the exported OVA |
| `--export_dir_name` | Directory to save exports |

Example usage:
```
./vbox-export-snapshot.py "FLARE-VM.testing" "FLARE-VM" --description "Windows 10 VM with FLARE-VM"
```

Sources: [virtualbox/vbox-export-snapshot.py:31-70]()

## Prerequisites and Requirements

Before using the VM building scripts, ensure:

1. A Windows VM with a snapshot named "BUILD-READY" exists
   - UAC must be disabled in this snapshot
   - VM should have a user account with username "flare" and password "password"

2. Required files directory (`~/FLARE-VM REQUIRED FILES`) contains:
   - Any custom configurations (config.xml)
   - Legal notice files
   - Additional installers needed for customization

3. Python 3 with pyyaml module installed
4. VirtualBox installed and configured

Sources: [virtualbox/vbox-build-flare-vm.py:56-72]()

## Common Use Cases and Examples

### Creating a Standard FLARE-VM

```yaml
VM_NAME: Windows10-Base
EXPORTED_VM_NAME: FLARE-VM.Win10
SNAPSHOTS:
- extension: ".standard"
  description: "Standard FLARE-VM with default tools"
```

### Creating Multiple Variants

```yaml
VM_NAME: Windows10-Base
EXPORTED_VM_NAME: FLARE-VM.Win10
SNAPSHOTS:
- extension: ".dynamic"
  description: "FLARE-VM for dynamic analysis"
  cmd: "choco install dynamic-analysis-tools.vm"
- extension: ".static"
  description: "FLARE-VM for static analysis"
  cmd: "choco install static-analysis-tools.vm"
```

### Educational Variant

```yaml
VM_NAME: Windows10-Base
EXPORTED_VM_NAME: FLARE-VM.Win10
SNAPSHOTS:
- extension: ".EDU"
  description: "FLARE-VM with educational materials"
  cmd: "VM-Unzip-Recursively"
  legal_notice: "legal_notice_edu.txt"
  protected_folders: "'Labs', 'Exercises'"
```

Sources: [virtualbox/configs/win10_flare-vm.yaml:1-28]()

## Troubleshooting

The VM building process creates logs that can help diagnose issues:

- FLARE-VM installation logs are saved to `~/FLARE-VM LOGS/flare-vm-log.txt`
- Failed packages are logged in `~/FLARE-VM LOGS/flare-vm-failed_packages.txt`

Common issues include:

1. Network connectivity problems during installation
2. Insufficient disk space
3. VM crashes during lengthy installations

The script periodically takes "WIP" (Work In Progress) snapshots during installation to allow recovery if the VM crashes.

Sources: [virtualbox/vbox-build-flare-vm.py:63-68](), [virtualbox/vbox-build-flare-vm.py:153-166]()

---

# Page: Snapshot Management

# Snapshot Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Images/vbox-clean-snapshots_after.png](Images/vbox-clean-snapshots_after.png)
- [Images/vbox-clean-snapshots_before.png](Images/vbox-clean-snapshots_before.png)
- [virtualbox/vbox-clean-snapshots.py](virtualbox/vbox-clean-snapshots.py)

</details>



## Purpose and Scope

This document outlines the snapshot management utilities in FLARE-VM for VirtualBox virtual machines. These tools enable efficient management of VM snapshots, including cleaning up unwanted snapshots while preserving important ones. For information about VM creation and building, see [VM Creation and Building](#3.1), and for network configuration, see [Network Configuration](#3.3).

## VirtualBox Snapshot Management Architecture

FLARE-VM includes specialized utilities for managing VirtualBox snapshots as part of its VirtualBox automation system. These tools help maintain clean, efficient virtual machine environments for malware analysis by providing snapshot cleanup and export capabilities.

```mermaid
graph TB
    subgraph "FLARE-VM VirtualBox Automation"
        vboxcommon["vboxcommon.py<br>get_vm_state()<br>run_vboxmanage()"]
        clean["vbox-clean-snapshots.py<br>delete_snapshot_and_children()<br>is_protected()"]
        export["vbox-export-snapshot.py<br>Export VM to OVA"]
        
        vboxcommon --> clean
        vboxcommon --> export
    end
    
    subgraph "VirtualBox System"
        vm["VirtualBox VM"]
        snapshots["VM Snapshot Tree"]
        vboxmanage["VBoxManage CLI"]
        
        vm --- vboxmanage
        vboxmanage --- snapshots
    end
    
    clean --- vboxmanage
    export --- vboxmanage
```

Sources: [virtualbox/vbox-clean-snapshots.py:22-22]()

## The vbox-clean-snapshots Utility

The `vbox-clean-snapshots.py` tool is designed to clean up VirtualBox VMs by recursively deleting snapshots and their children while preserving designated protected snapshots. This helps maintain VM performance and disk space efficiency.

### Usage Syntax

```
vbox-clean-snapshots.py VM_NAME [--root_snapshot SNAPSHOT_NAME] [--protected_snapshots LIST]
```

Parameters:
- `VM_NAME`: Name of the VM to clean up
- `--root_snapshot`: (Optional) Name of the snapshot to delete (and its children recursively)
- `--protected_snapshots`: (Optional) Comma-separated list of strings; snapshots with any of these strings in their name are protected from deletion (default: "clean,done")

Sources: [virtualbox/vbox-clean-snapshots.py:134-160]()

### Example Usage

```
# Delete all snapshots excluding the default protected ones (with 'clean' or 'done' in the name, case insensitive)
vbox-clean-snapshots.py FLARE-VM.20240604

# Delete all snapshots that do not include 'clean', 'done', or 'important' in the name
vbox-clean-snapshots.py FLARE-VM.20240604 --protected_snapshots "clean,done,important"

# Delete the 'Snapshot 3' snapshot and its children recursively, skipping protected ones
vbox-clean-snapshots.py FLARE-VM.20240604 --root_snapshot "Snapshot 3"

# Delete all snapshots in the VM (including normally protected ones)
vbox-clean-snapshots.py FLARE-VM.20240604 --protected_snapshots ""
```

Sources: [virtualbox/vbox-clean-snapshots.py:26-45]()

### Snapshot Deletion Process

The snapshot deletion process follows a careful workflow to identify snapshots for deletion, confirm with the user, and delete them in the proper order to avoid dependency issues.

```mermaid
flowchart TD
    Start["Start"] --> Main["main()"]
    Main --> ParseArgs["Parse Arguments:<br>vm_name, root_snapshot, protected_snapshots"]
    ParseArgs --> DeleteFunc["delete_snapshot_and_children()"]
    DeleteFunc --> GetSnaps["get_snapshot_children()"]
    GetSnaps --> RunVBox["run_vboxmanage(['snapshot', vm_name, 'list', '--machinereadable'])"]
    RunVBox --> FindSnaps["Find snapshots using regex"]
    FindSnaps --> FilterSnaps["Filter using is_protected()"]
    FilterSnaps --> Display["Display snapshots to delete"]
    Display --> VMState["Check VM state with get_vm_state()"]
    VMState --> UserConfirm{"User confirms?"}
    UserConfirm -->|"Yes"| DeleteLoop["For each snapshot in reverse order"]
    DeleteLoop --> DeleteSnap["run_vboxmanage(['snapshot', vm_name, 'delete', snapshot_id])"]
    UserConfirm -->|"No"| End["End"]
    DeleteSnap --> End
```

Sources: [virtualbox/vbox-clean-snapshots.py:103-131]()

### Snapshot Protection Mechanism

The snapshot protection system prevents accidental deletion of important snapshots by checking for specific keywords in the snapshot names.

```mermaid
graph TD
    subgraph "is_protected() Function"
        check{"any(p.lower() in snapshot_name.lower()<br>for p in protected_snapshots)"}
        protected["Return True<br>(Skip Deletion)"]
        delete["Return False<br>(Can Delete)"]
        
        check -->|"True"| protected
        check -->|"False"| delete
    end
    
    subgraph "Default Protected Strings"
        deflist["--protected_snapshots default='clean,done'"]
    end
    
    deflist --> check
```

By default, the system protects snapshots containing "clean" or "done" in their names (case insensitive). This convention helps preserve critical baseline states while allowing temporary analysis snapshots to be cleaned up.

Sources: [virtualbox/vbox-clean-snapshots.py:48-50](), [virtualbox/vbox-clean-snapshots.py:150-157]()

### VirtualBox Snapshot Tree Parsing

The tool parses the VirtualBox snapshot tree using regex to identify parent-child relationships between snapshots. This enables it to correctly identify which snapshots should be deleted based on the specified root snapshot.

```
# Example of `VBoxManage snapshot VM_NAME list --machinereadable` output:
SnapshotName="ROOT"
SnapshotUUID="86b38fc9-9d68-4e4b-a033-4075002ab570"
SnapshotName-1="Snapshot 1"
SnapshotUUID-1="e383e702-fee3-4e0b-b1e0-f3b869dbcaea"
CurrentSnapshotName="Snapshot 1"
CurrentSnapshotUUID="e383e702-fee3-4e0b-b1e0-f3b869dbcaea"
CurrentSnapshotNode="SnapshotName-1"
SnapshotName-1-1="Snapshot 2"
SnapshotUUID-1-1="8cc12787-99df-466e-8a51-80e373d3447a"
SnapshotName-2="Snapshot 3"
SnapshotUUID-2="f42533a8-7c14-4855-aa66-7169fe8187fe"

# Tree representation:
ROOT
  ├─ Snapshot 1
  │   └─ Snapshot 2
  └─ Snapshot 3
```

The `get_snapshot_children()` function handles this parsing to:
1. Find a specified root snapshot (if provided)
2. Identify all child snapshots of that root
3. Filter out protected snapshots
4. Return a list of snapshots to delete

Sources: [virtualbox/vbox-clean-snapshots.py:53-100]()

## Key Implementation Details

The `vbox-clean-snapshots.py` script consists of three primary functions:

| Function | Purpose | Implementation Details |
|----------|---------|------------------------|
| `is_protected()` | Determines if a snapshot should be protected from deletion | Checks if the snapshot name contains any protected strings (case insensitive) |
| `get_snapshot_children()` | Retrieves child snapshots of a specified root snapshot | Parses machine-readable output from VBoxManage to identify snapshot relationships |
| `delete_snapshot_and_children()` | Orchestrates the deletion process | Gets snapshots, shows list to user, confirms, and deletes in reverse order |

The script uses the `vboxcommon` module for shared VirtualBox functionality:
- `get_vm_state()`: Checks if the VM is running, powered off, etc.
- `run_vboxmanage()`: Executes VBoxManage commands and returns the output

Sources: [virtualbox/vbox-clean-snapshots.py:48-131]()

## Before and After Snapshot Cleanup

![Before and after snapshot cleanup](Images/vbox-clean-snapshots_after.png)

The image shows the result of running the snapshot cleanup utility, where unneeded snapshots have been removed while preserving protected ones.

Sources: [Images/vbox-clean-snapshots_after.png:1-170]()

## Best Practices for Snapshot Management

When working with FLARE-VM for malware analysis, following these snapshot management practices can help maintain efficient and effective environments:

1. **Use Consistent Naming Conventions**
   - Include "clean" or "done" in baseline snapshot names to protect them
   - Use descriptive names that indicate the purpose or state of each snapshot

2. **Regular Cleanup**
   - Periodically run `vbox-clean-snapshots.py` to remove temporary analysis snapshots
   - Delete older snapshots first when appropriate

3. **VM Performance Considerations**
   - Too many snapshots can impact VM performance and consume disk space
   - VMs in a running state will take longer to process snapshot deletions
   - Consider powering off the VM before major snapshot cleanup operations

Sources: [virtualbox/vbox-clean-snapshots.py:112-115]()

## Related Tools

While `vbox-clean-snapshots.py` is the primary tool for snapshot management, FLARE-VM includes other VirtualBox automation utilities:

- **vbox-export-snapshot.py**: Exports VM snapshots to OVA format for distribution or backup
- **vbox-build-flare-vm.py**: Creates and manages snapshots as part of the VM build process
- **vbox-adapter-check.py**: Verifies network isolation for malware analysis VMs

These tools work together to create a comprehensive VirtualBox automation system for malware analysis environments.

Sources: [virtualbox/vbox-clean-snapshots.py:16-22]()

---

# Page: Network Configuration

# Network Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Images/vbox-adapter-check_notification.png](Images/vbox-adapter-check_notification.png)
- [virtualbox/README.md](virtualbox/README.md)
- [virtualbox/vbox-adapter-check.py](virtualbox/vbox-adapter-check.py)

</details>



This page documents the network configuration management capabilities in FLARE-VM's VirtualBox automation tools, specifically focusing on how to maintain network isolation for malware analysis environments. FLARE-VM includes utilities to verify and enforce safe network configurations to prevent malicious code from connecting to the internet or other networks.

For information about VirtualBox VM creation and building, see [VM Creation and Building](#3.1). For snapshot management, see [Snapshot Management](#3.2).

## Network Isolation for Malware Analysis

When performing dynamic malware analysis, network isolation is critical to prevent malicious code from:

1. Contacting command and control (C2) servers
2. Downloading additional payloads
3. Exfiltrating data
4. Attacking other systems on the network
5. Receiving instructions that could alter its behavior during analysis

FLARE-VM includes tools to verify and enforce appropriate network configuration for VirtualBox VMs, particularly those designated for dynamic analysis.

Sources: [virtualbox/README.md:61-88](), [virtualbox/vbox-adapter-check.py:28-30]()

## Network Adapter Types

VirtualBox provides several network adapter types, but only specific ones are considered safe for malware analysis.

### Allowed Adapter Types

```mermaid
flowchart TD
    subgraph "Safe Network Configurations"
        hostonly["Host-Only Adapter
        (hostonly)"]
        intnet["Internal Network
        (intnet)"]
        none["No Adapter
        (none)"]
    end
    
    subgraph "Internet-Connected (Unsafe)"
        nat["NAT
        (nat)"]
        bridged["Bridged Adapter
        (bridged)"]
    end
    
    malware["Malware Sample"] --> vm["Analysis VM"]
    vm --> adapter["Network Adapter"]
    adapter --> network["Network Type"]
    
    network --> hostonly
    network --> intnet
    network --> none
    network --> nat
    network --> bridged
    
    hostonly --> isolation["Network Isolation ✓"]
    intnet --> isolation
    none --> isolation
    
    nat --> internet["Internet Access ⚠️"]
    bridged --> internet
```

**Allowed Network Adapter Types for Malware Analysis**

| Adapter Type | VBoxManage Name | Description | Safe for Malware Analysis |
|-------------|----------------|-------------|---------------------------|
| Host-Only | hostonly | Creates an isolated network between host and VM | Yes |
| Internal Network | intnet | Creates an isolated network between VMs | Yes |
| Not Attached | none | No network connection | Yes |
| NAT | nat | Allows VM to access internet through host | **No** |
| Bridged | bridged | Connects VM directly to physical network | **No** |

The utilities in FLARE-VM consider VMs with ".dynamic" in their name to be designated for malware analysis, and will enforce network isolation on these VMs.

Sources: [virtualbox/vbox-adapter-check.py:28-30]()

## Adapter Verification Tool

FLARE-VM includes a tool called `vbox-adapter-check.py` that examines the network configuration of all VirtualBox VMs and automatically reconfigures any that have potentially unsafe network settings.

### How the Tool Works

```mermaid
flowchart TB
    start["Start vbox-adapter-check.py"] --> getVMs["Get All VMs or
    Only .dynamic VMs"]
    getVMs --> checkAdapter["Check Adapter Types
    for Each VM"]
    
    checkAdapter --> decision{"Is Adapter Type
    in Allowed List?"}
    decision -->|"Yes"| safe["Network Configuration OK"]
    decision -->|"No"| internet["Internet Access Detected"]
    
    internet --> modify{"--do_not_modify
    Specified?"}
    modify -->|"Yes"| notify["Show Notification Only"]
    modify -->|"No"| change["Change Adapter to Host-Only"]
    
    change --> notification["Display Desktop Notification
    about the Change"]
    
    notify --> next["Check Next Adapter"]
    notification --> next
    safe --> next
    
    next --> complete["Complete"]
```

The script's functionality includes:

1. **VM Detection**: It identifies all VMs in VirtualBox or specifically targets those with ".dynamic" in their name.

2. **Adapter Inspection**: For each VM, it examines all network adapters (including disabled ones, unless `--skip_disabled` is specified).

3. **Type Verification**: It checks whether each adapter's type is in the allowed list: "hostonly", "intnet", or "none".

4. **Remediation**: Unless `--do_not_modify` is specified, it automatically changes non-allowed adapter types to Host-Only.

5. **Notification**: It displays desktop notifications when it detects and changes unsafe network configurations.

Sources: [virtualbox/vbox-adapter-check.py:149-185](), [virtualbox/README.md:61-88]()

### Usage Examples

Basic usage to check and automatically remediate all VMs:
```
./vbox-adapter-check.py
```

Check only dynamic analysis VMs without modifying them:
```
./vbox-adapter-check.py --do_not_modify --dynamic_only
```

Sample output:
```
windows10 1: Enabled  HostOnly
windows10 2: Disabled Null
windows10 3: Disabled Null
FLARE-VM.20240808.dynamic 1: Enabled  NAT
FLARE-VM.20240808.dynamic 2: Disabled NAT
FLARE-VM.20240808.dynamic 3: Disabled Bridged
FLARE-VM.20240808.dynamic 4: Enabled  Internal
```

In this example, `FLARE-VM.20240808.dynamic` has potentially unsafe NAT and Bridged adapters that would be automatically reconfigured to Host-Only.

Sources: [virtualbox/README.md:69-88]()

## Implementation Details

### Network Adapter Detection and Modification

The script uses VBoxManage commands to detect and modify network adapters. The core functionality is in the `change_network_adapters_to_hostonly` function:

```mermaid
sequenceDiagram
    participant Script as "vbox-adapter-check.py"
    participant VBox as "VBoxManage"
    participant GUI as "Desktop Notification"
    
    Script->>VBox: showvminfo {vm_uuid} --machinereadable
    VBox-->>Script: Return adapter info (nic1="hostonly", etc.)
    
    loop for each adapter
        Script->>Script: Check if adapter type is allowed
        
        alt adapter has internet access
            alt VM is powered off and modification allowed
                Script->>VBox: modifyvm {vm_uuid} --nic# hostonly
            else VM is running and modification allowed
                Script->>VBox: controlvm {vm_uuid} nic# hostonly {hostonly_ifname}
            end
            
            Script->>GUI: Show notification "INTERNET IN VM"
        end
    end
```

The script provides a robust approach to ensuring that VMs used for malware analysis remain isolated from networks that could allow malware to communicate or spread.

Sources: [virtualbox/vbox-adapter-check.py:69-148]()

### Host-Only Interface Management

Before checking adapters, the script ensures that at least one Host-Only interface exists using the `ensure_hostonlyif_exists` function from the common utilities. This guarantees that even if the VM has no properly configured Host-Only interfaces, the script can create or use an existing one.

Sources: [virtualbox/vbox-adapter-check.py:173]()

## Network Configuration During VM Export

When exporting VMs using the `vbox-export-snapshot.py` tool, the FLARE-VM system automatically configures the exported VM with a single Host-Only network interface. This ensures that any VM exported from FLARE-VM will have a safe network configuration by default.

This is particularly important when sharing VMs with other analysts or deploying them to different environments, as it prevents accidental exposure of malware to the network.

Sources: [virtualbox/README.md:96-120]()

## Best Practices for Network Configuration

When working with FLARE-VM for malware analysis, consider these network configuration best practices:

1. **Name Convention**: Use the ".dynamic" suffix in VM names designated for dynamic malware analysis to enable automatic network safety checks.

2. **Regular Verification**: Run `vbox-adapter-check.py` regularly to ensure VMs maintain proper network isolation.

3. **Pre-Analysis Check**: Before running any malware sample, verify network configuration to prevent accidental network exposure.

4. **Multiple Adapters**: For advanced analysis scenarios, use multiple adapters with different configurations:
   - An Internal Network adapter for simulated network traffic
   - A Host-Only adapter for controlled communication with analysis tools on the host

5. **Simulated Services**: Use tools like FakeNet-NG within the VM to simulate network services locally rather than allowing external connections.

Sources: [virtualbox/README.md:61-88](), [virtualbox/vbox-adapter-check.py:28-30]()

## Notification System

When unsafe network configurations are detected, the adapter check tool displays desktop notifications to alert the analyst:

![Notification Example](../Images/vbox-adapter-check_notification.png)

This notification system uses PyGObject and the Notify library to create system notifications with high urgency. The notification includes:

1. A clear title indicating internet access has been detected
2. The name of the affected VM
3. Details about which adapters were modified
4. A reminder to check VM settings

Sources: [virtualbox/vbox-adapter-check.py:135-141](), [virtualbox/README.md:91-93]()

## Conclusion

The network configuration utilities in FLARE-VM provide a robust mechanism for ensuring proper network isolation during malware analysis. By automatically detecting and remedying unsafe network configurations, these tools help analysts create secure environments for analyzing malicious code without the risk of inadvertent network connections.

---

# Page: Customization

# Customization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CONTRIBUTING.md](CONTRIBUTING.md)
- [LayoutModification.xml](LayoutModification.xml)
- [README.md](README.md)
- [config.xml](config.xml)

</details>



FLARE-VM provides extensive customization options to tailor your malware analysis and reverse engineering environment to your specific needs. This document details how to customize FLARE-VM during installation and post-installation to create a personalized and efficient workspace. For information about installing FLARE-VM itself, see [Installation Guide](#1.1).

## Customization Approaches

FLARE-VM offers multiple ways to customize your environment:

1. **Installation-time customization** - Configure options during the initial setup
2. **Configuration file customization** - Modify the `config.xml` file to select packages and settings
3. **Desktop environment customization** - Adjust start menu and taskbar layouts
4. **Post-installation customization** - Apply changes after FLARE-VM is installed

```mermaid
flowchart TD
    User(("User"))
    subgraph "Customization Options"
        InstallTime["Installation-Time<br>Customization"]
        ConfigFile["Configuration File<br>Customization"]
        Desktop["Desktop Environment<br>Customization"]
        PostInstall["Post-Installation<br>Customization"]
    end
    
    User --> InstallTime
    User --> ConfigFile
    User --> Desktop
    User --> PostInstall
    
    InstallTime --> GUI["Customization GUI"]
    InstallTime --> CLI["Command Line<br>Parameters"]
    
    ConfigFile --> Packages["Package Selection"]
    ConfigFile --> Env["Environment Variables"]
    ConfigFile --> Registry["Registry Settings"]
    ConfigFile --> Custom["Custom Commands"]
    
    Desktop --> Taskbar["Taskbar Layout"]
    Desktop --> StartMenu["Start Menu Layout"]
    
    PostInstall --> ManualRegistry["Manual Registry<br>Modifications"]
    PostInstall --> AdditionalTools["Install Additional<br>Tools"]
```

Sources: [README.md:84-113](), [config.xml:19-233]()

## Installation-Time Customization

### Using the Customization GUI

By default, FLARE-VM's installer presents a graphical interface that allows you to customize:

1. **Package selection** - Choose which tools to install
2. **Environment variable paths** - Configure system paths

The GUI appears after executing validation checks and installing Boxstarter and Chocolatey. To access the GUI, simply run the install script without the `-noGui` parameter.

```mermaid
sequenceDiagram
    participant User
    participant "install.ps1" as Installer
    participant "Customization GUI" as GUI
    participant "config.xml" as Config
    
    User->>Installer: Execute install.ps1
    Installer->>Installer: Validate requirements
    Installer->>Installer: Install dependencies
    Installer->>GUI: Launch GUI
    GUI->>Config: Load default configuration
    User->>GUI: Select packages
    User->>GUI: Configure environment variables
    GUI->>Config: Save customized settings
    GUI->>Installer: Return customized configuration
    Installer->>Installer: Apply configuration
```

Sources: [README.md:84-91]()

### Command-Line Parameters

For unattended or automated installation, FLARE-VM provides several command-line parameters that control customization:

| Parameter | Description |
|-----------|-------------|
| `-password <String>` | Current user password to allow reboot resiliency via Boxstarter |
| `-noPassword` | Switch parameter indicating a password is not needed for reboots |
| `-customConfig <String>` | Path to a configuration XML file (file path or URL) |
| `-customLayout <String>` | Path to a taskbar layout XML file (file path or URL) |
| `-noWait` | Skip installation message before installation begins |
| `-noGui` | Skip customization GUI |
| `-noReboots` | Prevent reboots (not recommended) |
| `-noChecks` | Skip validation checks (not recommended) |

Example usage for automated installation with a custom configuration:

```
.\install.ps1 -customConfig "https://example.com/my-config.xml" -password "MyPassword" -noWait -noGui
```

Sources: [README.md:52-80]()

### Custom Configuration Files

The FLARE-VM installer downloads the default `config.xml` file from the repository. You can provide your own configuration file using the `-customConfig` parameter:

```
.\install.ps1 -customConfig "C:\path\to\my-config.xml"
```

The configuration file controls which packages are installed, environment variables, registry settings, and more (detailed in the Configuration File Structure section).

Sources: [README.md:93-99]()

### Custom Taskbar Layout

You can customize the taskbar layout by creating your own `CustomStartLayout.xml` file and specifying it with the `-customLayout` parameter:

```
.\install.ps1 -customLayout "C:\path\to\my-layout.xml"
```

When customizing the taskbar layout, consider:
- Items not installed will not appear in the taskbar (no broken links)
- Only applications (`.exe` files) or shortcuts to applications can be pinned
- For non-applications, create shortcuts that point to `cmd.exe` or `powershell.exe` with arguments
- For applications requiring admin rights, create shortcuts using `VM-Install-Shortcut` with the `-runAsAdmin` flag

Sources: [README.md:101-113](), [LayoutModification.xml:31-46]()

## Configuration File Structure

The FLARE-VM configuration file (`config.xml`) is the primary mechanism for customizing your environment. Understanding its structure is crucial for effective customization.

```mermaid
graph TD
    subgraph "config.xml Structure"
        configRoot["config.xml"]
        envs["envs"]
        packages["packages"]
        apps["apps"]
        services["services"]
        tasks["tasks"]
        pathItems["path-items"]
        regItems["registry-items"]
        locales["locales"]
        customItems["custom-items"]
        
        configRoot --> envs
        configRoot --> packages
        configRoot --> apps
        configRoot --> services
        configRoot --> tasks
        configRoot --> pathItems
        configRoot --> regItems
        configRoot --> locales
        configRoot --> customItems
        
        envs --> envVar["Environment Variables<br>(VM_COMMON_DIR, etc.)"]
        packages --> toolPackages["Tool Packages<br>(idafree.vm, x64dbg.vm, etc.)"]
        apps --> appxRemoval["AppX Package Removal"]
        services --> serviceConfig["Service Configuration"]
        tasks --> taskDisable["Scheduled Task Disabling"]
        pathItems --> fileManagement["File & Directory Management"]
        regItems --> registryConfig["Registry Modifications"]
        locales --> localeInstall["Additional Locales"]
        customItems --> customCommands["Custom PowerShell Commands"]
    end
```

Sources: [config.xml:19-233]()

### Environment Variables

The `envs` section defines environment variables that control where tools and configurations are stored:

```xml
<envs>
    <env name="VM_COMMON_DIR" value="%ProgramData%\_VM"/>
    <env name="TOOL_LIST_DIR" value="%UserProfile%\Desktop\Tools"/>
    <env name="RAW_TOOLS_DIR" value="%SystemDrive%\Tools"/>
</envs>
```

Key environment variables:
- `VM_COMMON_DIR`: Common directory for VM-related files
- `TOOL_LIST_DIR`: Location of tool shortcuts on the desktop
- `RAW_TOOLS_DIR`: Base directory for installed tools

Sources: [config.xml:19-23]()

### Package Selection

The `packages` section contains the list of tools to install. Each package refers to a Chocolatey package defined in the VM-Packages repository:

```xml
<packages>
    <package name="010editor.vm"/>
    <package name="7zip.vm"/>
    <!-- Additional packages -->
</packages>
```

You can customize this list by adding or removing packages according to your needs. This is the most common customization for FLARE-VM.

Sources: [config.xml:24-147]()

### AppX Package Management

The `apps` section allows you to remove pre-installed Windows AppX packages:

```xml
<apps>
    <!-- Example: <app name="Microsoft.BingWeather"/> -->
</apps>
```

To identify installed AppX packages:
```powershell
$packages = Get-AppxPackage
$packages.Name
```

Sources: [config.xml:148-157]()

### Service Configuration

The `services` section sets specified Windows services to "Manual" startup type:

```xml
<services>
    <!-- Example: <service name="PrintNotify"/> -->
</services>
```

To identify auto-starting services:
```powershell
$services = Get-WmiObject -Query "SELECT * FROM Win32_Service WHERE StartMode='Auto'" | Get-Service
$services.Name
```

Sources: [config.xml:158-167]()

### Scheduled Task Management

The `tasks` section disables specified Windows scheduled tasks:

```xml
<tasks>
    <!-- Example: <task name="Microsoft Compatibility Appraiser" value="Microsoft\Windows\Application Experience\Microsoft Compatibility Appraiser"/> -->
</tasks>
```

To list scheduled tasks:
```powershell
$tasks = Get-ScheduledTask
$tasks.TaskName
```

Sources: [config.xml:168-177]()

### File and Directory Management

The `path-items` section allows you to remove files and directories from the system:

```xml
<path-items>
    <!-- Example: <path-item name="Remove Sample Files" type="dir" path="C:\Users\Public\Documents\Sample Files"/> -->
</path-items>
```

Sources: [config.xml:178-185]()

### Registry Modifications

The `registry-items` section makes custom edits to the Windows registry:

```xml
<registry-items>
    <registry-item name="Show known file extensions" path="HKCU:\Software\Microsoft\Windows\CurrentVersion\Explorer\Advanced" value="HideFileExt" type="DWord" data="0"/>
    <registry-item name="Show hidden files" path="HKCU:\Software\Microsoft\Windows\CurrentVersion\Explorer\Advanced" value="Hidden" type="DWord" data="1"/>
    <!-- Additional registry items -->
</registry-items>
```

Each registry item includes:
- `name`: Descriptive name for the modification
- `path`: Registry path
- `value`: Registry value to modify
- `type`: Data type (DWord, String, etc.)
- `data`: New value to set

Common registry modifications include showing file extensions, showing hidden files, disabling Windows Defender, and configuring UI preferences.

Sources: [config.xml:186-207]()

### Locale Installation

The `locales` section installs additional system locales, useful when analyzing malware that behaves differently based on system locale:

```xml
<locales>
    <locale name="Chinese" lang="zh-CN"/>
    <locale name="Russian" lang="ru-RU"/>
    <!-- Additional locales -->
</locales>
```

Sources: [config.xml:208-222]()

### Custom Commands

The `custom-items` section executes custom PowerShell commands:

```xml
<custom-items>
    <custom-item name="Disabling Windows Firewall">
        <cmd value="Set-NetFirewallProfile -Profile Domain,Public,Private -Enabled False" />
    </custom-item>
</custom-items>
```

Use this section for complex configurations that can't be achieved through other configuration sections.

Sources: [config.xml:223-233]()

## Taskbar Layout Customization

FLARE-VM uses the `LayoutModification.xml` file to configure the taskbar layout. The file uses Windows' standard layout modification format:

```mermaid
graph TD
    subgraph "LayoutModification.xml"
        layoutRoot["LayoutModificationTemplate"]
        layoutOptions["LayoutOptions"]
        defaultOverride["DefaultLayoutOverride"]
        taskbarLayout["CustomTaskbarLayoutCollection"]
        
        layoutRoot --> layoutOptions
        layoutRoot --> defaultOverride
        layoutRoot --> taskbarLayout
        
        taskbarLayout --> pinList["TaskbarPinList"]
        pinList --> apps["DesktopApp entries<br>(pinned applications)"]
    end
```

Each pinned application is defined with a `DesktopApp` element referencing the shortcut path:

```xml
<taskbar:DesktopApp DesktopApplicationLinkPath="%TOOL_LIST_DIR%\Disassemblers\ida.lnk"/>
```

The paths can use environment variables defined in the configuration, such as `%TOOL_LIST_DIR%`.

Sources: [LayoutModification.xml:31-46]()

## Customization Workflow

The complete customization workflow for FLARE-VM involves several stages:

```mermaid
flowchart TD
    Start["Start Customization"]
    
    subgraph "Pre-Installation"
        CreateConfig["Create Custom config.xml"]
        CreateLayout["Create Custom Layout XML"]
    end
    
    subgraph "Installation"
        RunInstaller["Run install.ps1 with<br>custom parameters"]
        GUICustomize["Customize via GUI"]
        InstallTools["Install Selected Tools"]
    end
    
    subgraph "Post-Installation"
        ManualConfig["Manual Configuration"]
        InstallAdditional["Install Additional Tools"]
        CustomizeDesktop["Customize Desktop<br>Environment"]
    end
    
    Start --> CreateConfig
    Start --> CreateLayout
    CreateConfig --> RunInstaller
    CreateLayout --> RunInstaller
    RunInstaller --> GUICustomize
    GUICustomize --> InstallTools
    InstallTools --> ManualConfig
    ManualConfig --> InstallAdditional
    InstallAdditional --> CustomizeDesktop
```

Sources: [README.md:20-113](), [config.xml:1-234]()

## Best Practices for Customization

When customizing FLARE-VM, consider these best practices:

1. **Create a snapshot before customization** - Always create a VM snapshot before making significant changes
2. **Start with minimal modifications** - Begin with small changes to the default configuration
3. **Test custom configurations** - Test your customizations on a test VM before deploying to production
4. **Document your changes** - Keep notes on customizations made for future reference
5. **Share your configurations** - Consider sharing useful configurations with the FLARE-VM community
6. **Avoid unnecessary tools** - Only install tools you need to reduce resource usage
7. **Use the GUI for exploration** - The customization GUI helps discover available options
8. **Balance automation and flexibility** - Use CLI parameters for automation while retaining the ability to make changes

## Conclusion

FLARE-VM's customization capabilities allow you to create a malware analysis environment tailored to your specific needs. By understanding the configuration file structure and customization options, you can optimize your workflow and focus on analysis rather than environment setup.

For information about specific tool configurations, see [Tool Selection and Configuration](#4.2), and for desktop environment customization details, see [Desktop Environment Customization](#4.1).

---

# Page: Desktop Environment Customization

# Desktop Environment Customization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Images/flarevm-background.png](Images/flarevm-background.png)
- [Images/flarevm-logo-old.png](Images/flarevm-logo-old.png)
- [Images/flarevm-logo.png](Images/flarevm-logo.png)
- [LayoutModification.xml](LayoutModification.xml)

</details>



## Purpose and Scope

This document describes how to customize the desktop environment in FLARE-VM, focusing on the taskbar configuration, Start Menu layout, and desktop background. It explains both the default configurations that come with FLARE-VM and how users can modify these settings to suit their preferences and workflow needs.

For information about selecting and configuring specific tools within FLARE-VM, see [Tool Selection and Configuration](#4.2).

## Default Desktop Configuration

FLARE-VM comes with a pre-configured desktop environment optimized for malware analysis and reverse engineering tasks. This includes a customized taskbar with commonly used tools, a clean Start Menu layout, and a FLARE-VM branded background.

### Taskbar Configuration

By default, FLARE-VM pins several essential tools to the taskbar for quick access. These tools are configured in the LayoutModification.xml file.

```mermaid
graph LR
    subgraph "Default Taskbar Configuration"
        direction LR
        FE["File Explorer"]
        WT["Windows Terminal"]
        CC["CyberChef"]
        IDA["IDA"]
        FN["FakeNet"]
        CFF["CFF Explorer"]
        PE["Process Explorer"]
        PM["Process Monitor"]
        NP["Notepad++"]
        VS["Visual Studio"]
    end
    
    FE --> WT --> CC --> IDA --> FN --> CFF --> PE --> PM --> NP --> VS
```

Sources: [LayoutModification.xml:33-43]()

### FLARE-VM Background

FLARE-VM includes a custom background image that helps users identify the VM as a FLARE environment.

Sources: [Images/flarevm-background.png]()

## Customization System Architecture

The desktop environment customization in FLARE-VM is managed through Windows' built-in layout modification system. The following diagram illustrates how the various components interact:

```mermaid
graph TD
    subgraph "Desktop Customization Components"
        LM["LayoutModification.xml"] --> |"Defines"| TB["Taskbar Layout"]
        LM --> |"Defines"| SM["Start Menu Layout"]
        BG["flarevm-background.png"] --> |"Sets"| DB["Desktop Background"]
        
        TB --> |"Applied during"| IN["Installation"]
        SM --> |"Applied during"| IN
        DB --> |"Applied during"| IN
        
        IN --> |"Results in"| DE["Customized Desktop Environment"]
    end
    
    subgraph "Environment Variables"
        TOOLDIR["%TOOL_LIST_DIR%"] --> |"Maps to"| ST["FLARE Tools Start Menu Folder"]
    end
    
    TOOLDIR --> LM
```

Sources: [LayoutModification.xml](), [Images/flarevm-background.png]()

## Taskbar Layout Details

The taskbar configuration in FLARE-VM is defined in the LayoutModification.xml file, which uses the Windows TaskbarPinList feature to pin applications to the taskbar. The configuration specifies the shortcuts to be pinned and their order.

```mermaid
graph TD
    subgraph "Taskbar Customization Pipeline"
        XML["LayoutModification.xml"] --> |"Parsed by"| WS["Windows Shell"]
        WS --> |"Updates"| TB["Taskbar Settings"]
        TB --> |"Displays"| PT["Pinned Tools"]
    end
    
    subgraph "Pinned Tools (in order)"
        PT --> FE["File Explorer"]
        PT --> WT["Windows Terminal"]
        PT --> CC["CyberChef"]
        PT --> IDA["IDA"]
        PT --> FN["FakeNet"]
        PT --> CFF["CFF Explorer"]
        PT --> PE["Process Explorer"]
        PT --> PM["Process Monitor"]
        PT --> NP["Notepad++"]
        PT --> VS["Visual Studio"]
    end
```

The paths to the shortcuts use environment variables, primarily `%TOOL_LIST_DIR%`, which points to the FLARE-VM tools directory in the Start Menu.

Sources: [LayoutModification.xml:31-45]()

## How to Customize Your Desktop Environment

### Modifying the Taskbar

To customize the taskbar after installation:

1. Right-click on the taskbar and make sure it's unlocked
2. To add an application:
   - Find the application in the Start Menu or File Explorer
   - Right-click on the application and select "Pin to taskbar"
3. To remove an application:
   - Right-click on the pinned application on the taskbar
   - Select "Unpin from taskbar"
4. To reorder applications:
   - Drag and drop the pinned items on the taskbar

### Setting a Custom Background

To change the desktop background:

1. Right-click on the desktop and select "Personalize"
2. In the Settings window, choose "Background"
3. Select a picture, solid color, or slideshow
4. Choose your preferred image or browse to select a custom image

### Advanced Customization: Modifying the LayoutModification.xml

For more advanced users who want to customize the default layout for new installs or reimaging, you can modify the LayoutModification.xml file directly:

```mermaid
graph TD
    subgraph "Advanced Customization Workflow"
        MOD["Modify LayoutModification.xml"] --> |"Add/Remove/Reorder"| TP["Taskbar Pins"]
        MOD --> |"Configure"| SL["Start Layout"]
        MOD --> |"Save Changes"| SC["Save Configuration"]
        SC --> |"Use in"| NI["New Installations"]
    end
    
    subgraph "XML Structure Elements"
        TP --> |"Uses"| TBP["taskbar:TaskbarPinList"]
        TP --> |"Contains"| DAL["DesktopApplicationLinkPath"]
        SL --> |"Uses"| SLC["StartLayoutCollection"]
    end
```

The structure of the LayoutModification.xml file is as follows:

- The `CustomTaskbarLayoutCollection` element defines the taskbar layout
- The `TaskbarPinList` element contains the list of applications to pin
- Each application is defined by a `DesktopApplicationLinkPath` element with the path to the shortcut

When modifying this file, ensure you maintain the proper XML structure and syntax.

Sources: [LayoutModification.xml]()

## Using Environment Variables in Desktop Customization

FLARE-VM makes extensive use of environment variables in the desktop customization files. The most commonly used is `%TOOL_LIST_DIR%`, which points to the tools directory in the Start Menu.

Example paths used in the taskbar configuration:

| Application | Path |
|-------------|------|
| File Explorer | `%AppData%\Microsoft\Windows\Start Menu\Programs\System Tools\File Explorer.lnk` |
| Windows Terminal | `%TOOL_LIST_DIR%\Productivity Tools\Windows Terminal.lnk` |
| CyberChef | `%TOOL_LIST_DIR%\Utilities\CyberChef.lnk` |
| IDA | `%TOOL_LIST_DIR%\Disassemblers\ida.lnk` |
| FakeNet | `%TOOL_LIST_DIR%\Networking\fakenet.lnk` |

Understanding these environment variables is essential when customizing the desktop environment, especially when adding new tools to the default configuration.

Sources: [LayoutModification.xml:34-43]()

## Start Menu Organization

FLARE-VM organizes tools in the Start Menu by category, creating a logical structure that makes it easy to find tools. The environment variable `%TOOL_LIST_DIR%` in the LayoutModification.xml file refers to these categorized folders.

```mermaid
graph TD
    subgraph "Start Menu Structure"
        ROOT["FLARE Tools"] --> DISASM["Disassemblers"]
        ROOT --> NET["Networking"]
        ROOT --> PE["PE Tools"]
        ROOT --> UTIL["Utilities"]
        ROOT --> PROD["Productivity Tools"]
        
        DISASM --> IDA["IDA"]
        DISASM --> GHI["Ghidra"]
        
        NET --> FN["FakeNet"]
        NET --> WS["Wireshark"]
        
        PE --> CFF["CFF Explorer"]
        
        UTIL --> CC["CyberChef"]
        UTIL --> PE["Process Explorer"]
        UTIL --> PM["Process Monitor"]
        
        PROD --> WT["Windows Terminal"]
        PROD --> NP["Notepad++"]
        PROD --> VS["Visual Studio"]
    end
```

This organization is reflected in the taskbar configuration, where shortcuts are referenced by their category path.

Sources: [LayoutModification.xml:35-43]()

## Relationship with Installation Process

The desktop customization is applied during the FLARE-VM installation process. The installer reads the LayoutModification.xml file and applies the configuration to the Windows system.

```mermaid
graph TD
    subgraph "Installation Process"
        INST["install.ps1"] --> |"Reads"| CONFIG["config.xml"]
        INST --> |"Reads"| LAYOUT["LayoutModification.xml"]
        INST --> |"Applies"| BGI["Background Image"]
        
        CONFIG --> |"Configures"| TOOLS["Tool Installation"]
        LAYOUT --> |"Configures"| TASKBAR["Taskbar Layout"]
        LAYOUT --> |"Configures"| STARTM["Start Menu Layout"]
        BGI --> |"Sets"| DESKTOP["Desktop Background"]
        
        TOOLS --> |"Creates"| SHORTCUTS["Tool Shortcuts"]
        SHORTCUTS --> |"Referenced by"| LAYOUT
        
        TASKBAR --> DE["Desktop Environment"]
        STARTM --> DE
        DESKTOP --> DE
    end
```

This process ensures a consistent desktop experience across all FLARE-VM installations.

## Troubleshooting Desktop Customization Issues

If you encounter issues with the desktop customization:

1. **Missing pinned applications**: Verify that the tool is installed correctly and the shortcut exists in the expected location
2. **Taskbar layout not applied**: Check if the LayoutModification.xml file was properly processed during installation
3. **Custom background not applied**: Ensure the background image file exists and has the correct permissions

For persistent issues, you may need to manually apply the customizations or reinstall FLARE-VM.

## Conclusion

FLARE-VM's desktop environment customization provides a tailored experience for malware analysis and reverse engineering. The default configuration places essential tools within easy reach, while also allowing for personal customization to suit individual workflows.

Understanding how these customizations are implemented enables users to modify their environment for maximum productivity while maintaining the core benefits of the FLARE-VM platform.

---

# Page: Tool Selection and Configuration

# Tool Selection and Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [config.xml](config.xml)
- [install.ps1](install.ps1)

</details>



This page explains how to select and configure tools for installation in FLARE-VM. It covers both GUI-based tool selection during installation and customization via configuration files. For information about desktop environment customization after tools are installed, see [Desktop Environment Customization](#4.1).

## Tool Selection Process Overview

FLARE-VM provides a flexible system for selecting which malware analysis and reverse engineering tools to install on your virtual machine. The selection process is driven by a configuration file and an interactive GUI that appears during installation.

```mermaid
flowchart TD
    config["config.xml\nDefault Configuration"] --> |"Read by"| install["install.ps1"]
    install --> |"Optional GUI"| customization["Customization Interface"]
    customization --> envVars["Environment Variables\nConfiguration"]
    customization --> packageSel["Package Selection\nBy Category"]
    envVars --> updatedConfig["Updated config.xml"]
    packageSel --> updatedConfig
    updatedConfig --> |"Used by"| chocolatey["Chocolatey Package Manager"]
    chocolatey --> |"Installs"| selectedTools["Selected Tools"]
```

Sources: [install.ps1:471-915](), [config.xml:1-234]()

## Configuration File Structure

The primary configuration file (`config.xml`) controls which tools are installed and where they're placed on the filesystem. It contains several key sections:

```mermaid
classDiagram
    class "config" {
        envs
        packages
        apps
        services
        tasks
        registry-items
        custom-items
    }
    
    class "envs" {
        env[]
    }
    
    class "env" {
        name: string
        value: string
    }
    
    class "packages" {
        package[]
    }
    
    class "package" {
        name: string
    }
    
    config --> envs
    config --> packages
    envs --> env
    packages --> package
```

Sources: [config.xml:18-234]()

The `packages` section lists all tools that will be installed. By default, FLARE-VM includes a comprehensive set of malware analysis tools, but you can customize this selection during installation.

## Environment Variables for Tool Installation

Three key environment variables control where tools are installed:

| Variable | Default Value | Description |
|----------|---------------|-------------|
| `VM_COMMON_DIR` | `%ProgramData%\_VM` | Shared module and metadata for VM configuration |
| `TOOL_LIST_DIR` | `%UserProfile%\Desktop\Tools` | Folder for tool categories and shortcuts |
| `RAW_TOOLS_DIR` | `%SystemDrive%\Tools` | Location for downloaded tools |

Sources: [config.xml:19-23](), [install.ps1:542-665]()

These variables are defined in the `config.xml` file and can be customized during installation through the GUI or by providing a custom configuration file.

## GUI-Based Tool Selection

When you run the FLARE-VM installation script, it provides an interactive GUI for tool selection and configuration (unless `-noGui` is specified). This process occurs in two stages:

### Environment Variables Customization

The first screen allows you to customize where tools will be installed:

```mermaid
flowchart TD
    installScript["Run install.ps1"] --> envScreen["Environment Variables Screen"]
    envScreen --> vmCommonDir["Set VM_COMMON_DIR\nShared module location"]
    envScreen --> toolListDir["Set TOOL_LIST_DIR\nTool shortcuts location"]
    envScreen --> rawToolsDir["Set RAW_TOOLS_DIR\nDownloaded tools location"]
    vmCommonDir --> continueBtn["Continue to Package Selection"]
    toolListDir --> continueBtn
    rawToolsDir --> continueBtn
```

Sources: [install.ps1:546-587](), [install.ps1:618-665]()

### Package Selection by Category

The second screen presents available packages organized by category:

```mermaid
flowchart TD
    pkgScreen["Package Selection Screen"] --> categories["Tools Organized by Category"]
    categories --> selection["Select/Deselect Individual Packages"]
    selection --> resetBtn["Reset to Default Configuration"]
    selection --> selectAllBtn["Select All Packages"]
    selection --> deselectAllBtn["Deselect All Packages"]
    resetBtn --> installBtn["Install Button"]
    selectAllBtn --> installBtn
    deselectAllBtn --> installBtn
    installBtn --> updateConfig["Update config.xml with Selection"]
```

Sources: [install.ps1:781-911]()

The package selection screen retrieves available packages from the MyGet repository and organizes them by category. Each package is displayed with its name and description, allowing you to select which tools to install.

## How Package Categories Are Determined

FLARE-VM packages are organized by categories based on their tags in the VM-Packages repository. The installation script retrieves this information from the MyGet API:

```mermaid
flowchart LR
    myGet["MyGet API\nVM-Packages Repository"] --> |"Request packages"| getPackages["Get-Packages-Categories\nFunction"]
    getPackages --> |"Filter by"| latestVersion["Latest Version Filter"]
    getPackages --> |"Organize by"| tags["Package Tags = Categories"]
    tags --> |"Populate"| categoryList["Category-based\nCheckbox Interface"]
    latestVersion --> categoryList
```

Sources: [install.ps1:490-539](), [install.ps1:770-779]()

The `Get-Packages-Categories` function in the installation script queries the MyGet API to retrieve package information, filtering for the latest version of each package and organizing them by their tags, which serve as categories.

## Using Custom Configuration Files

For automated deployments or to skip the GUI, you can provide a custom configuration file:

1. Create a modified `config.xml` with your desired environment variables and package selections
2. Run the installation script with the `-customConfig` parameter:

```powershell
.\install.ps1 -customConfig "C:\path\to\custom-config.xml" -noGui
```

Sources: [install.ps1:34-43](), [install.ps1:436-446]()

The custom configuration file must follow the same XML structure as the default configuration file.

## Command-Line Installation Options

The FLARE-VM installation script supports several command-line parameters to customize the installation process:

| Parameter | Description |
|-----------|-------------|
| `-password` | Current user password (for reboots during installation) |
| `-noPassword` | Indicate no password is needed for reboots |
| `-customConfig` | Path to a custom configuration XML file |
| `-customLayout` | Path to a custom taskbar layout XML file |
| `-noWait` | Skip installation message before starting |
| `-noGui` | Skip the customization GUI |
| `-noReboots` | Prevent reboots during installation (not recommended) |
| `-noChecks` | Skip validation checks (not recommended) |

Sources: [install.ps1:85-93](), [install.ps1:34-71]()

## Adding or Removing Tools Post-Installation

After installation, you can add or remove tools using Chocolatey commands:

1. To install a new package:
   ```
   choco install package.name -y
   ```

2. To uninstall a package:
   ```
   choco uninstall package.name -y
   ```

3. To see what packages are installed:
   ```
   choco list -l
   ```

## Tool Installation Workflow

This diagram shows the complete workflow of tool selection and installation:

```mermaid
flowchart TD
    start["Run install.ps1"] --> checks["System Checks"]
    checks --> |"Proceed"| boxstarter["Initialize Boxstarter\nand Chocolatey"]
    boxstarter --> config["Load Configuration\nconfig.xml"]
    
    config --> guiCheck{"GUI Mode?"}
    guiCheck --> |"Yes"| envGui["Environment Variables GUI"]
    guiCheck --> |"No"| noGui["Use Command Line Options"]
    
    envGui --> packageGui["Package Selection GUI"]
    packageGui --> |"Categorized Packages"| selections["User Selects Packages"]
    selections --> saveConfig["Save Updated config.xml"]
    noGui --> saveConfig
    
    saveConfig --> setEnv["Set Environment Variables"]
    setEnv --> installCore["Install core.vm Package"]
    installCore --> installPackages["Install Selected Packages"]
    installPackages --> finish["Installation Complete"]
```

Sources: [install.ps1:85-1012]()

## Installation Locations and Directory Structure

The selected environment variables determine where tools are installed on the filesystem:

```mermaid
flowchart LR
    subgraph "Environment Variables"
        direction TB
        VM_COMMON_DIR["VM_COMMON_DIR"]
        TOOL_LIST_DIR["TOOL_LIST_DIR"]
        RAW_TOOLS_DIR["RAW_TOOLS_DIR"]
    end
    
    subgraph "Directory Structure"
        direction TB
        commonDir["Shared Module\nand Configuration Files"]
        toolsDir["Desktop Shortcuts\nOrganized by Category"]
        rawDir["Installed Tools\nExecutables and Resources"]
    end
    
    VM_COMMON_DIR --> commonDir
    TOOL_LIST_DIR --> toolsDir
    RAW_TOOLS_DIR --> rawDir
    
    commonDir --> |"Contains"| configFile["config.xml\nStored Copy"]
    toolsDir --> |"Contains"| shortcuts["Tool Category Folders\nwith Shortcuts"]
    rawDir --> |"Contains"| binaries["Tool Executables\nand Supporting Files"]
```

Sources: [install.ps1:542-665](), [config.xml:19-23]()

Note that while you can change where FLARE-VM custom packages install their tools using the `RAW_TOOLS_DIR` variable, packages from the Chocolatey community repository will still install to their default locations (typically under `C:\ProgramData\chocolatey`).

## Default Tools and Categories

FLARE-VM includes a comprehensive set of tools organized by functionality. The default configuration includes tools in categories such as:

1. Disassemblers/Decompilers (e.g., IDA Free, Ghidra, dnSpy)
2. Debuggers (e.g., x64dbg, WinDbg)
3. Static Analysis Tools (e.g., PE Studio, CAPA, FLOSS)
4. Dynamic Analysis Tools (e.g., API Monitor, Process Monitor)
5. Network Analysis Tools (e.g., Wireshark, FakeNet-NG)
6. File Format Tools (e.g., 010 Editor, CyberChef)
7. Utilities (e.g., 7-Zip, HxD)

Sources: [config.xml:24-147]()

The exact categorization is determined by the package tags in the VM-Packages repository.

---

# Page: Development and Contributing

# Development and Contributing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitattributes](.gitattributes)
- [.github/workflows/linter.yml](.github/workflows/linter.yml)
- [.gitignore](.gitignore)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [README.md](README.md)
- [scripts/lint.ps1](scripts/lint.ps1)

</details>



This guide explains how to contribute to the FLARE-VM project, including the development workflow, coding standards, and issue reporting process. It's intended for developers who want to enhance FLARE-VM by fixing bugs, adding new features, or improving documentation. For information about using FLARE-VM as an end user, see [FLARE-VM Overview](#1).

## Repository Structure

FLARE-VM's codebase is split across two separate repositories, each serving a different purpose in the project ecosystem:

```mermaid
flowchart TD
    subgraph "FLARE-VM Project"
        A["FLARE-VM Repository
        (Installation & Configuration)"] --- B["VM-Packages Repository
        (Tool Packages)"]
    end
    
    A --> |"references"| C["config.xml
    (Package Configuration)"]
    
    B --> |"provides"| D["Chocolatey Packages
    (*.nupkg)"]
    
    C --> |"specifies"| D
    
    E["User Installation"] --> |"runs"| F["install.ps1"]
    
    F --> |"uses"| C
    F --> |"installs from"| D
```

### Main Repositories

1. **FLARE-VM Repository** (https://github.com/mandiant/flare-vm)
   - Contains the main installation script (`install.ps1`)
   - Configuration files (`config.xml`, `CustomStartLayout.xml`)
   - VirtualBox automation utilities
   - Issues related to installation process and configuration

2. **VM-Packages Repository** (https://github.com/mandiant/VM-Packages)
   - Contains the source code for all tool packages
   - Shared between FLARE-VM and CommandoVM
   - Issues related to specific tools or packages

When contributing, it's important to target the correct repository based on what you're trying to improve or fix.

Sources: [CONTRIBUTING.md:8-15](), [README.md:129-132]()

## Issue Reporting

Before opening an issue, determine whether it's related to the installer/configuration or to a specific package to ensure it's reported in the correct repository.

### Reporting Installer Issues

For issues related to the FLARE-VM installation script or configuration:

1. Check the logs to identify the error:
   - `%VM_COMMON_DIR%\log.txt`
   - `%PROGRAMDATA%\chocolatey\logs\chocolatey.log`
   - `%LOCALAPPDATA%\Boxstarter\boxstarter.log`

2. [Create an issue in the FLARE-VM repository](https://github.com/mandiant/flare-vm/issues/new/choose)
   - Use the appropriate issue template
   - Include all requested information about your environment

### Reporting Package Issues

For issues related to specific tools or packages:

1. Identify the problematic package from the logs
2. [Create an issue in the VM-Packages repository](https://github.com/mandiant/VM-Packages/issues/new/choose)
   - Use the appropriate issue template
   - Include detailed information about the issue

```mermaid
flowchart TD
    A["Encounter an Issue"] --> B{"Identify Issue Type"}
    
    B -->|"Installation Script"| C["Check Installation Logs"]
    B -->|"Specific Package"| D["Check Package Logs"]
    
    C --> E["Create Issue in FLARE-VM Repository"]
    D --> F["Create Issue in VM-Packages Repository"]
    
    E --> G["Provide Environment Details
    VM version, Windows version, etc."]
    
    F --> H["Provide Package Details
    Package name, version, error details"]
```

Sources: [README.md:133-162](), [CONTRIBUTING.md:16-19]()

## Development Environment Setup

To contribute to FLARE-VM, you'll need to set up a development environment that allows you to test your changes.

### Requirements

- Windows 10+ virtual machine (for testing)
- PowerShell 5+
- Git
- Python 3.6+ (for VirtualBox automation scripts)
- Code editor (e.g., Visual Studio Code)

### Setting Up Local Development

1. Fork the appropriate repository (FLARE-VM or VM-Packages)
2. Clone your fork to your local machine
3. Create a branch for your changes
4. Make your changes following the coding standards
5. Test your changes
6. Commit and push your changes
7. Submit a pull request

Sources: [README.md:8-19]()

## Coding Standards and Linting

FLARE-VM enforces coding standards through automated linting tools that run on every push and pull request.

### Python Code Standards

For Python files (primarily the VirtualBox automation scripts):

| Tool | Purpose | Configuration |
|------|---------|---------------|
| Black | Code formatting | Line length: 120 |
| Flake8 | Code style checking | Max line length: 150 |
| isort | Import sorting | Profile: black, Line length: 120 |

### PowerShell Code Standards

PowerShell code is linted using PSScriptAnalyzer, with certain rules excluded to maintain readability:

- Excluded rules include:
  - `PSAvoidUsingPlainTextForPassword`
  - `PSAvoidUsingConvertToSecureStringWithPlainText`
  - `PSAvoidUsingWriteHost`
  - And others as defined in [scripts/lint.ps1:2]()

### Running Linters Locally

Before submitting a pull request, you should run the same linters that will be executed by the GitHub workflow:

```powershell
# For PowerShell files
./scripts/lint.ps1

# For Python files
pip install black==25.* isort==6.* flake8==7.*
black --line-length=120 --check --diff .
flake8 --max-line-length=150
isort --check --diff --profile black --line-length=120 .
```

Sources: [.github/workflows/linter.yml:1-28](), [scripts/lint.ps1:1-18]()

## Continuous Integration

FLARE-VM uses GitHub Actions for continuous integration to ensure code quality.

```mermaid
flowchart TD
    A["Developer Creates PR"] --> B["GitHub Actions
    Workflow Triggered"]
    
    B --> C["Checkout Code"]
    C --> D["Install Dependencies"]
    
    D --> E["Run Black"]
    D --> F["Run Flake8"]
    D --> G["Run isort"]
    D --> H["Run PowerShell Linter"]
    
    E & F & G & H --> I{"All Checks Pass?"}
    
    I -->|"Yes"| J["PR Ready for Review"]
    I -->|"No"| K["Fix Issues"]
    
    K --> A
```

The CI workflow runs on Windows Server 2022 and performs the following checks:

1. Code checkout
2. Installation of dependencies (black, isort, flake8)
3. Python code linting with black, flake8, and isort
4. PowerShell code linting with PSScriptAnalyzer

Pull requests must pass all linting checks before they can be merged.

Sources: [.github/workflows/linter.yml:1-28]()

## Git Practices

FLARE-VM uses specific Git configuration for consistent file handling across different operating systems.

### Line Endings

The repository uses `.gitattributes` to ensure consistent line endings:

- PowerShell files (`.ps1`, `.psm1`, `.psd1`, etc.) always use CRLF line endings
- Text files are normalized according to Git's `core.autocrlf` setting

This configuration helps maintain consistency when working with Windows-specific files across different platforms.

### File Types to Ignore

Certain file types are ignored via `.gitignore`:

- Compiled files (`.com`, `.class`, `.o`, `.so`)
- Package files (`.7z`, `.dmg`, `.nupkg`, etc.)
- Logs and databases
- OS generated files
- IDE-specific files (PyCharm, VS Code)

Sources: [.gitattributes:1-20](), [.gitignore:1-43]()

## Contributing Code

### Contribution Process

1. **Identify the correct repository**:
   - FLARE-VM for installer and configuration changes
   - VM-Packages for tool package changes

2. **Follow the GitHub workflow**:
   - Fork the repository
   - Create a feature branch
   - Make your changes
   - Run linters locally
   - Submit a pull request

3. **Code review**:
   - A project maintainer will review your PR
   - Address any feedback
   - Once approved, your PR will be merged

### Contributor License Agreement

Before your contribution can be accepted, you must sign the Google Contributor License Agreement (CLA):

1. Visit https://cla.developers.google.com/
2. Sign the agreement (individual or corporate)
3. Link your GitHub account

Note that if you or your employer have already signed the Google CLA for another project, you likely don't need to sign it again.

### Community Guidelines

FLARE-VM follows [Google's Open Source Community Guidelines](https://opensource.google/conduct), which emphasize respect, constructive communication, and collaborative problem-solving.

Sources: [CONTRIBUTING.md:21-33]()

## Package Development

For contributing new tool packages or modifying existing ones, please refer to the [VM-Packages wiki](https://github.com/mandiant/VM-Packages/wiki) for detailed documentation and contribution guides.

The process for package development is covered in detail in the VM-Packages repository, which includes guidelines for creating, testing, and submitting new packages.

Sources: [CONTRIBUTING.md:13-15]()

---

# Page: Issue Reporting

# Issue Reporting

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/ISSUE_TEMPLATE/bug.yml](.github/ISSUE_TEMPLATE/bug.yml)
- [.github/ISSUE_TEMPLATE/config.yml](.github/ISSUE_TEMPLATE/config.yml)
- [.github/ISSUE_TEMPLATE/feature.yml](.github/ISSUE_TEMPLATE/feature.yml)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [README.md](README.md)

</details>



This page explains how to effectively report issues with FLARE-VM. Proper issue reporting helps maintainers understand and resolve problems more efficiently. For information about contributing code to FLARE-VM, see [Development Workflow](#5.2).

## Repository Structure for Issue Reporting

FLARE-VM's code is divided across two repositories, each handling different types of issues:

```mermaid
graph TD
    User["User with Issue"]
    FLAREVM["FLARE-VM Repository<br>github.com/mandiant/flare-vm"]
    VMPackages["VM-Packages Repository<br>github.com/mandiant/VM-Packages"]
    
    User -->|"Installer/configuration issues"| FLAREVM
    User -->|"Tool/package issues"| VMPackages
    
    FLAREVM -->|"Uses"| BugTemplate["Bug Report Template<br>bug.yml"]
    FLAREVM -->|"Uses"| FeatureTemplate["Feature Proposal Template<br>feature.yml"]
```

Sources: [CONTRIBUTING.md:9-16](), [.github/ISSUE_TEMPLATE/bug.yml:1-16](), [.github/ISSUE_TEMPLATE/feature.yml:1-11]()

## Which Repository to Use

Before reporting an issue, determine the appropriate repository:

| Repository | Report Here If... | Examples |
|------------|-------------------|----------|
| [FLARE-VM](https://github.com/mandiant/flare-vm) | Issue relates to the installer or overall configuration | Installation script fails, environment setup issues, configuration problems |
| [VM-Packages](https://github.com/mandiant/VM-Packages) | Issue relates to specific tools or packages | A tool doesn't work, package fails to install, requesting new tool |

```mermaid
flowchart TD
    Start["Issue Identified"] --> Question{"What type of issue?"}
    
    Question -->|"Installer problems"| FLAREVM["Report to FLARE-VM Repository"]
    Question -->|"Configuration issues"| FLAREVM
    
    Question -->|"Specific tool problems"| VMPackages["Report to VM-Packages Repository"]
    Question -->|"Package installation failures"| VMPackages
    Question -->|"New tool requests"| VMPackages
```

Sources: [CONTRIBUTING.md:9-16](), [README.md:143-161]()

## Troubleshooting Before Reporting

Before submitting an issue, follow these troubleshooting steps:

1. Check the FLARE-VM [requirements](https://github.com/mandiant/flare-vm#requirements)
2. Review the [Troubleshooting section in the README](https://github.com/mandiant/flare-vm#troubleshooting)
3. Search for existing [open issues](https://github.com/mandiant/flare-vm/issues) to avoid duplicates
4. Examine the log files:
   - `%VM_COMMON_DIR%\log.txt`
   - `%PROGRAMDATA%\chocolatey\logs\chocolatey.log`
   - `%LOCALAPPDATA%\Boxstarter\boxstarter.log`

```mermaid
flowchart TD
    Start["Experiencing an Issue"] --> ReadRequirements["Check FLARE-VM Requirements"]
    ReadRequirements --> ReviewTroubleshooting["Review Troubleshooting Guide"]
    ReviewTroubleshooting --> CheckExistingIssues["Search for Existing Issues"]
    CheckExistingIssues --> ExamineLogs["Examine Log Files"]
    ExamineLogs --> IdentifyErrorType["Identify Error Type"]
    
    IdentifyErrorType --> InstallerIssue["Installer Issue"]
    IdentifyErrorType --> PackageIssue["Package Issue"]
    
    InstallerIssue --> ReportFLAREVM["Report to FLARE-VM Repository"]
    PackageIssue --> ReportVMPackages["Report to VM-Packages Repository"]
```

Sources: [README.md:133-139](), [.github/ISSUE_TEMPLATE/bug.yml:6-15]()

## Understanding Common Issue Types

Issues typically fall into one of these categories:

### Installer Issues
Problems with the `install.ps1` script itself. These are relatively rare and should be reported to the FLARE-VM repository.

### Package Issues
More common issues related to package installation failures. These can happen for various reasons:

1. **Network-related issues** (difficult for maintainers to fix):
   - Failures downloading files from Chocolatey or MyGet
   - Network timeouts
   
2. **Security software interference** (requires user action):
   - Intrusion Detection Systems (IDS) or antivirus blocking downloads
   - Windows Defender removing tools

3. **Package-specific issues** (can be fixed by maintainers):
   - Outdated download URLs (404 errors)
   - Changed SHA256 hashes
   - Build failures due to dependencies

```mermaid
flowchart TD
    Start["Installation Failure"] --> LogCheck["Check Log Files"]
    
    LogCheck --> ErrorType{"Error Type?"}
    
    ErrorType -->|"Installer error"| ReportFLAREVM["Report to FLARE-VM Repository"]
    
    ErrorType -->|"Package error"| PackageIssueType{"Package Issue Type?"}
    
    PackageIssueType -->|"Download timeout<br>Connection failure"| NetworkIssue["User-side Network Issue"]
    NetworkIssue --> TryAgainLater["Try again later<br>Check connection"]
    
    PackageIssueType -->|"AV/IDS blocking"| SecurityIssue["Security Software Issue"]
    SecurityIssue --> DisableAV["Disable AV/IDS<br>Add exceptions"]
    
    PackageIssueType -->|"404 error<br>SHA256 mismatch<br>Dependency problem"| MaintenanceIssue["Package Maintenance Issue"]
    MaintenanceIssue --> ReportVMPackages["Report to VM-Packages Repository"]
```

Sources: [README.md:147-161]()

## Reporting a Bug

When reporting a bug:

1. Use the appropriate template:
   - [Bug template in FLARE-VM repository](https://github.com/mandiant/flare-vm/issues/new?labels=%3Abug%3A+bug&template=bug.yml) for installer issues
   - [Bug template in VM-Packages repository](https://github.com/mandiant/VM-Packages/issues/new?labels=%3Abug%3A+bug&template=bug.yml) for package issues

2. Provide all required information:

| Information | How to Obtain | Purpose |
|-------------|---------------|---------|
| Problem Description | Describe the issue in detail | Helps understand what's happening |
| Steps to Reproduce | List exact steps to recreate the issue | Makes issue reproducible |
| Virtualization Software | VMware, VirtualBox, etc. | Identifies environment |
| VM OS Version | `(Get-CimInstance Win32_OperatingSystem).version` | Confirms OS compatibility |
| PowerShell Version | `$PSVersionTable.PSVersion.ToString()` | Verifies PowerShell requirements |
| Chocolatey Version | `choco --version` | Checks package manager version |
| Boxstarter Version | `choco info -l -r "boxstarter"` | Verifies install framework version |
| VM-Get-Host-Info Output | Run `VM-Get-Host-Info` in PowerShell as admin | Provides comprehensive environment details |
| Log Files | From locations listed above | Shows detailed error information |

```mermaid
sequenceDiagram
    participant User
    participant Repository as "GitHub Repository"
    participant Maintainers
    
    User->>User: Identify problem
    User->>User: Gather environment information
    User->>User: Collect log files
    
    User->>Repository: Submit issue with template
    Note over User,Repository: Include problem description,<br>steps to reproduce, environment<br>details, and logs
    
    Maintainers->>Repository: Review issue
    alt Need more information
        Maintainers->>User: Request additional details
        User->>Maintainers: Provide requested info
    end
    
    Maintainers->>Maintainers: Investigate and fix
    Maintainers->>Repository: Close issue when resolved
```

Sources: [.github/ISSUE_TEMPLATE/bug.yml:16-65](), [README.md:143-146]()

## Proposing Features

To propose a new feature:

1. Ensure it's related to the appropriate repository:
   - FLARE-VM repository for installer/configuration features
   - VM-Packages repository for tool/package features

2. Check for similar existing proposals

3. Use the feature proposal template:
   - [Feature proposal in FLARE-VM repository](https://github.com/mandiant/flare-vm/issues/new?template=feature.yml)
   - Equivalent template in VM-Packages repository

4. Provide detailed information about your proposed feature

Sources: [.github/ISSUE_TEMPLATE/feature.yml:1-17]()

## Contributing Solutions

If you know how to fix an issue:

1. Follow the [contribution guidelines](https://github.com/mandiant/flare-vm/blob/main/CONTRIBUTING.md)
2. Sign the [Contributor License Agreement](https://cla.developers.google.com/about)
3. Submit a pull request with your fix

The project follows [Google's Open Source Community Guidelines](https://opensource.google/conduct).

Sources: [CONTRIBUTING.md:22-33](), [.github/ISSUE_TEMPLATE/bug.yml:15]()

---

# Page: Development Workflow

# Development Workflow

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitattributes](.gitattributes)
- [.github/workflows/linter.yml](.github/workflows/linter.yml)
- [.gitignore](.gitignore)
- [scripts/lint.ps1](scripts/lint.ps1)

</details>



This document outlines the development workflow and processes for contributors to the FLARE-VM project. It covers coding standards, development environment setup, testing procedures, and the CI/CD pipeline. For information about reporting issues with FLARE-VM, please refer to [Issue Reporting](#5.1).

## Development Environment Setup

Setting up a proper development environment is the first step for contributing to FLARE-VM. The project uses both PowerShell and Python for different components, so your environment needs to support both languages.

```mermaid
flowchart TD
    A["Clone Repository"] --> B["Install Development Tools"]
    B --> C["Configure Git Settings"]
    C --> D["Install Linting Tools"]
    D --> E["Install Runtime Dependencies"]
    E --> F["Ready for Development"]
    
    subgraph "Dev Tools"
        D1["Python (3.8+)"]
        D2["PowerShell (5.1+)"]
        D3["Git"]
        D4["VS Code (recommended)"]
    end
    
    subgraph "Linting Tools"
        L1["black"]
        L2["isort"]
        L3["flake8"]
        L4["PSScriptAnalyzer"]
    end
    
    B -.- D1
    B -.- D2
    B -.- D3
    B -.- D4
    D -.- L1
    D -.- L2
    D -.- L3
    D -.- L4
```

Sources: [.github/workflows/linter.yml:15-16](), [scripts/lint.ps1:4]()

### Required Tools

1. **Git**: For version control
2. **Python 3.8+**: For VirtualBox automation scripts
3. **PowerShell 5.1+**: For installation scripts and package management
4. **Code Editor**: VS Code is recommended, but any editor with PowerShell and Python support will work

### Recommended VS Code Extensions

- PowerShell extension
- Python extension
- EditorConfig
- GitLens

## Coding Standards

The FLARE-VM project maintains specific coding standards for both PowerShell and Python code to ensure consistency and readability.

### Python Style Guidelines

Python code in the FLARE-VM project follows these standards:

| Tool    | Purpose                                  | Configuration                 |
|---------|------------------------------------------|-------------------------------|
| black   | Code formatter                           | Line length: 120              |
| isort   | Import sorting                           | Profile: black, Line length: 120 |
| flake8  | Linting for style and error checking     | Max line length: 150          |

Sources: [.github/workflows/linter.yml:16-24]()

### PowerShell Style Guidelines

PowerShell code follows Microsoft's PowerShell guidelines with some project-specific exclusions.

The following rules are excluded from PowerShell linting to maintain code readability and functionality:

- PSAvoidUsingPlainTextForPassword
- PSAvoidUsingConvertToSecureStringWithPlainText
- PSAvoidUsingWriteHost
- PSUseShouldProcessForStateChangingFunctions
- PSUseSingularNouns
- PSAvoidUsingInvokeExpression

Sources: [scripts/lint.ps1:1-2]()

### Line Endings and Text Files

The project uses specific line ending configurations to ensure cross-platform compatibility:

- PowerShell files (.ps1, .psm1, .psd1, etc.) use CRLF line endings
- Other text files follow Git's auto-normalization based on your platform

Sources: [.gitattributes:1-19]()

## Development Workflow Process

The project follows a standard GitHub development workflow with automated checks to ensure code quality.

```mermaid
flowchart LR
    A["Create Branch"] --> B["Make Changes"]
    B --> C["Run Local Linting"]
    C --> D["Commit Changes"]
    D --> E["Push to GitHub"]
    E --> F["Create Pull Request"]
    F --> G["Automated CI Checks"]
    G --> H["Code Review"]
    H --> I["Address Feedback"]
    I --> J["Merge to main"]
    
    C -.-> |"Fails"| B
    G -.-> |"Fails"| B
    H -.-> |"Changes requested"| I
    I -.-> G
```

Sources: [.github/workflows/linter.yml:3-8]()

### Branch Strategy

1. Create a branch from `main` for your feature or bugfix
2. Name the branch according to what it addresses (e.g., `feature/add-new-tool` or `fix/installation-error`)
3. Make your changes in this branch
4. Once complete, create a pull request to merge back into `main`

## Linting and Testing

Code quality is enforced through automated linting tools for both Python and PowerShell code.

```mermaid
flowchart TD
    A["Local Development"] --> B["Run Local Linting"]
    B --> C["Push to GitHub"]
    C --> D["GitHub Actions"]
    
    D --> E["Python Linting"]
    D --> F["PowerShell Linting"]
    
    subgraph "Python Linting"
        E1["black"]
        E2["flake8"]
        E3["isort"]
    end
    
    subgraph "PowerShell Linting"
        F1["PSScriptAnalyzer"]
    end
    
    E --> E1
    E --> E2
    E --> E3
    F --> F1
    
    E1 --> G["CI Passes/Fails"]
    E2 --> G
    E3 --> G
    F1 --> G
```

Sources: [.github/workflows/linter.yml:9-26](), [scripts/lint.ps1:3-17]()

### Running Linters Locally

#### Python

To lint Python code locally:

```
pip install black==25.* isort==6.* flake8==7.*
black --line-length=120 --check --diff .
flake8 --max-line-length=150
isort --check --diff --profile black --line-length=120 .
```

#### PowerShell

To lint PowerShell code locally:

```
.\scripts\lint.ps1
```

This script installs PSScriptAnalyzer and checks all PowerShell scripts in the repository against the configured rules.

Sources: [scripts/lint.ps1:1-17]()

## Continuous Integration (CI)

The project uses GitHub Actions for continuous integration, which automatically runs on every push to the `main` branch and on all pull requests.

### CI Workflow

The CI process consists of a single job that:

1. Checks out the code
2. Installs required dependencies
3. Runs linting tools on Python code (black, flake8, isort)
4. Runs PSScriptAnalyzer on PowerShell code

If any of these checks fail, the CI will report an error, and the pull request cannot be merged until the issues are fixed.

Sources: [.github/workflows/linter.yml:9-26]()

## Pull Request Process

When submitting a pull request:

1. Ensure your code passes all linting checks locally before submission
2. Provide a clear description of the changes and why they are needed
3. Link to any related issues
4. Wait for CI checks to complete
5. Address any feedback from code reviewers
6. Once approved and passing all checks, your PR can be merged

## Best Practices for Contributors

1. **Keep changes focused**: Each PR should address a single concern
2. **Write meaningful commit messages**: Clear commit messages help reviewers understand your changes
3. **Document your code**: Add comments to explain complex logic
4. **Update documentation**: If your changes affect the user experience, update relevant documentation
5. **Test thoroughly**: Test your changes in different environments if possible
6. **Follow existing patterns**: Maintain consistency with the existing codebase

## Ignored Files

The repository has a `.gitignore` file that specifies which files should not be tracked by Git. These include:

- Compiled files (.com, .class, .o, .so, __pycache__)
- Package files (.7z, .dmg, .gz, .rar, .tar, .nupkg)
- Logs and databases (.log, .sql, .sqlite)
- OS generated files (.DS_Store, Thumbs.db, etc.)
- IDE specific files (.idea, .vscode)

This helps keep the repository clean and focused on source code rather than generated artifacts.

Sources: [.gitignore:1-42]()

## Troubleshooting Common Development Issues

### Linting Failures

If you encounter linting failures:

1. **Python**: Run the linting commands locally to see detailed errors
2. **PowerShell**: Check that your scripts follow the guidelines and don't trigger the rules that aren't excluded

### Line Ending Issues

If you encounter line ending issues:
1. Check your Git configuration for `core.autocrlf`
2. Ensure PowerShell files have CRLF line endings as specified in the `.gitattributes` file

Sources: [.gitattributes:1-19]()