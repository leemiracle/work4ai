<!-- source: DeepWiki mcp.deepwiki.com · repo mandiant/flare-vm · page 4 Customization · fetched 2026-11-16 -->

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

