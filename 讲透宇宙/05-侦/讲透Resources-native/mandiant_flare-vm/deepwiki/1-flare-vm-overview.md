<!-- source: DeepWiki mcp.deepwiki.com · repo mandiant/flare-vm · page 1 FLARE-VM Overview · fetched 2026-11-16 -->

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

