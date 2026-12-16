<!-- source: DeepWiki mcp.deepwiki.com · repo mandiant/flare-vm · page 2 System Architecture · fetched 2026-11-16 -->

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

