<!-- source: DeepWiki mcp.deepwiki.com · repo desowin/usbpcap · page 5 Installation and Deployment · fetched 2026-11-16 -->

# Installation and Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [nsis/USBPcap.nsi](nsis/USBPcap.nsi)

</details>



This document covers the installation and deployment process for the USBPcap system, including the NSIS installer script, system requirements, component deployment, and uninstallation procedures. The installation system handles deploying both the kernel-mode driver and user-mode command line tool across different Windows versions and architectures.

For information about the build process that creates the installation artifacts, see [Build System](#4).

## Installation Architecture Overview

The USBPcap installation system uses a sophisticated two-phase NSIS installer approach that enables code signing of the uninstaller executable. The installation process deploys architecture-specific and Windows version-specific components.

```mermaid
graph TD
    subgraph "Installation Process"
        OuterNSIS["Outer NSIS Invocation"]
        InnerNSIS["Inner NSIS Invocation"]
        TempInstaller["tempinstaller.exe"]
        UnsignedUninstaller["Unsigned Uninstall.exe"]
        SignedUninstaller["Signed Uninstall.exe"]
        FinalInstaller["USBPcapSetup-VERSION.exe"]
    end
    
    subgraph "Pre-Installation Checks"
        WinVersionCheck["Windows Version Check"]
        SHA2Check["SHA-2 Support Check"]
        ExistingInstallCheck["Existing Installation Check"]
        ServicePendingCheck["Service Pending Removal Check"]
        WindowsToGoCheck["Windows To Go Check"]
    end
    
    subgraph "Installation Components"
        DriverSection["SEC_USBPCAPDRIVER"]
        CMDSection["SEC_USBPCAPCMD"]
        USB3Section["SEC_USB3"]
    end
    
    subgraph "System Integration"
        RestorePoint["System Restore Point"]
        RegistryEntries["Registry Entries"]
        INFInstall["INF Installation"]
        USB3Detection["USB 3.0 Detection"]
    end
    
    OuterNSIS --> InnerNSIS
    InnerNSIS --> TempInstaller
    TempInstaller --> UnsignedUninstaller
    UnsignedUninstaller --> SignedUninstaller
    SignedUninstaller --> FinalInstaller
    
    FinalInstaller --> WinVersionCheck
    WinVersionCheck --> SHA2Check
    SHA2Check --> ExistingInstallCheck
    ExistingInstallCheck --> ServicePendingCheck
    ServicePendingCheck --> WindowsToGoCheck
    
    WindowsToGoCheck --> DriverSection
    DriverSection --> CMDSection
    CMDSection --> USB3Section
    
    DriverSection --> RestorePoint
    DriverSection --> RegistryEntries
    DriverSection --> INFInstall
    USB3Section --> USB3Detection
```

Sources: [nsis/USBPcap.nsi:26-60](), [nsis/USBPcap.nsi:103-170]()

## System Requirements and Pre-Installation Checks

The installer performs comprehensive system compatibility checks before proceeding with installation. These checks ensure the target system can support the USBPcap driver and its SHA-2 code signing requirements.

### Windows Version Compatibility

The installer supports Windows 7, 8, 8.1, and 10, with specific handling for each version:

| Windows Version | Minimum Build | Special Requirements |
|----------------|---------------|---------------------|
| Windows 7 | 6.1 | KB3033929 or KB4474419 for SHA-2 support |
| Windows 8/8.1 | 6.2 | Built-in SHA-2 support |
| Windows 10 | 10.0 | Built-in SHA-2 support |

The version check logic uses the `AtLeastWin7`, `AtLeastWin8`, and `AtLeastWin10` macros to determine the appropriate driver files to install.

### SHA-2 Support Verification

For Windows 7 systems, the installer verifies SHA-2 support by checking for the `CryptCATAdminAcquireContext2` function in `wintrust.dll`:

```mermaid
graph TD
    LoadWintrust["LoadLibrary('wintrust.dll')"]
    GetProcAddress["GetProcAddress(CryptCATAdminAcquireContext2)"]
    CheckResult["Check if function exists"]
    SHA2Supported["SHA-2 Supported"]
    ShowError["Show KB3033929/KB4474419 Error"]
    QuitInstall["Quit Installation"]
    
    LoadWintrust --> GetProcAddress
    GetProcAddress --> CheckResult
    CheckResult -->|"Function Found"| SHA2Supported
    CheckResult -->|"Function Not Found"| ShowError
    ShowError --> QuitInstall
```

Sources: [nsis/USBPcap.nsi:80-101](), [nsis/USBPcap.nsi:114-125]()

### Installation Conflict Detection

The installer performs several checks to prevent conflicts:

- **Existing Installation Check**: Searches for existing USBPcap uninstall registry entries
- **Service Pending Removal**: Checks for `DeleteFlag` in `SYSTEM\CurrentControlSet\services\USBPcap`
- **Windows To Go**: Prevents installation on portable Windows systems by checking `PortableOperatingSystem` registry value

Sources: [nsis/USBPcap.nsi:131-168]()

## Installation Components and File Deployment

The installation system deploys three main components through separate NSIS sections, with architecture and Windows version-specific file selection.

### Component Architecture

```mermaid
graph TD
    subgraph "Installation Sections"
        SEC_USBPCAPDRIVER["SEC_USBPCAPDRIVER<br/>(Required)"]
        SEC_USBPCAPCMD["SEC_USBPCAPCMD<br/>(Required in Full Install)"]
        SEC_USB3["SEC_USB3<br/>(Optional)"]
    end
    
    subgraph "Driver Files by Windows Version"
        Win7Files["Windows 7<br/>USBPcap.inf<br/>USBPcap.sys<br/>USBPcapamd64.cat / USBPcapx86.cat"]
        Win8Files["Windows 8/8.1<br/>USBPcap.inf<br/>USBPcap.sys<br/>USBPcapamd64.cat / USBPcapx86.cat"]
        Win10Files["Windows 10<br/>USBPcap.inf<br/>USBPcap.sys<br/>USBPcapamd64.cat / USBPcapx86.cat"]
    end
    
    subgraph "Architecture-Specific Binaries"
        x64Binary["USBPcapCMD_x64.exe"]
        x86Binary["USBPcapCMD_x86.exe"]
        FinalBinary["USBPcapCMD.exe"]
    end
    
    subgraph "System Integration"
        RUNDLL32["RUNDLL32.EXE SETUPAPI.DLL"]
        InstallHinfSection["InstallHinfSection DefaultInstall"]
        USB3Detect["USBPcapCMD.exe -I"]
    end
    
    SEC_USBPCAPDRIVER --> Win7Files
    SEC_USBPCAPDRIVER --> Win8Files
    SEC_USBPCAPDRIVER --> Win10Files
    
    SEC_USBPCAPCMD --> x64Binary
    SEC_USBPCAPCMD --> x86Binary
    x64Binary --> FinalBinary
    x86Binary --> FinalBinary
    
    Win7Files --> RUNDLL32
    Win8Files --> RUNDLL32
    Win10Files --> RUNDLL32
    RUNDLL32 --> InstallHinfSection
    
    SEC_USB3 --> USB3Detect
```

Sources: [nsis/USBPcap.nsi:175-254](), [nsis/USBPcap.nsi:256-274](), [nsis/USBPcap.nsi:276-280]()

### File Deployment Logic

The installer uses conditional logic to deploy the correct files based on system architecture and Windows version:

**Driver Files**: Located in version-specific directories under `Release\`
- Windows 7: `Release\Windows7\{x64|x86}\`
- Windows 8/8.1: `Release\Windows8\{x64|x86}\`
- Windows 10: `Release\Windows10\{x64|x86}\`

**Command Line Tool**: Architecture-specific executables renamed to generic name
- 64-bit: `USBPcapCMD_x64.exe` → `USBPcapCMD.exe`
- 32-bit: `USBPcapCMD_x86.exe` → `USBPcapCMD.exe`

Sources: [nsis/USBPcap.nsi:212-242](), [nsis/USBPcap.nsi:260-264]()

## Registry Configuration

The installer creates comprehensive registry entries for proper system integration and uninstallation support.

### Uninstall Registry Entries

All registry operations are performed with appropriate architecture handling using `SetRegView 64` for 64-bit systems:

| Registry Key | Value | Purpose |
|-------------|-------|---------|
| `Software\Microsoft\Windows\CurrentVersion\Uninstall\USBPcap` | `DisplayName` | "USBPcap ${VERSION}" |
| | `DisplayVersion` | Version string |
| | `UninstallString` | Path to uninstaller |
| | `QuietUninstallString` | Silent uninstall command |
| | `URLInfoAbout` | "http://desowin.org/usbpcap" |
| | `Publisher` | "Tomasz Mon" |
| | `NoModify` | 1 (disable modify) |
| | `NoRepair` | 1 (disable repair) |

Sources: [nsis/USBPcap.nsi:191-210]()

### System Restore Point

The installer creates a system restore point before making system changes:

```mermaid
sequenceDiagram
    participant Installer as "NSIS Installer"
    participant SysRestore as "SysRestore Plugin"
    participant System as "Windows System"
    
    Installer->>SysRestore: "StartRestorePoint('USBPcap VERSION installation')"
    SysRestore->>System: "Create restore point"
    System->>SysRestore: "Return status"
    SysRestore->>Installer: "Pop status to $0"
    
    Note over Installer: Continue with installation
    
    Installer->>SysRestore: "FinishRestorePoint()"
    SysRestore->>System: "Finalize restore point"
    System->>SysRestore: "Return status"
    SysRestore->>Installer: "Pop status to $0"
```

Sources: [nsis/USBPcap.nsi:179-189](), [nsis/USBPcap.nsi:266-273]()

## INF Installation and Driver Registration

The driver installation uses the Windows SetupAPI to process the INF file:

```
RUNDLL32.EXE SETUPAPI.DLL,InstallHinfSection DefaultInstall 132 .\USBPcap.inf
```

This command executes the `DefaultInstall` section of the INF file with flags `132` (indicating a device driver installation). The INF file contains the driver registration information, hardware IDs, and service configuration.

Sources: [nsis/USBPcap.nsi:244]()

## USB 3.0 Detection

The optional USB 3.0 detection component executes the command line tool with the `-I` flag to detect and configure USB 3.0 hardware:

```
USBPcapCMD.exe -I
```

This section has a dependency relationship with the USBPcapCMD section - when USB 3.0 detection is selected, the USBPcapCMD section becomes read-only and is automatically selected.

Sources: [nsis/USBPcap.nsi:279](), [nsis/USBPcap.nsi:282-289]()

## Uninstallation Process

The uninstaller performs a systematic removal of all installed components and registry entries.

### Uninstallation Flow

```mermaid
graph TD
    UninstallStart["Uninstall.exe"]
    SetRegView["SetRegView 64 (if x64)"]
    RunINFUninstall["RUNDLL32.EXE SETUPAPI.DLL<br/>InstallHinfSection DefaultUninstall"]
    DeleteFiles["Delete Installation Files"]
    RemoveRegistry["Delete Registry Keys"]
    RemoveDirectory["RMDir /REBOOTOK"]
    
    UninstallStart --> SetRegView
    SetRegView --> RunINFUninstall
    RunINFUninstall --> DeleteFiles
    DeleteFiles --> RemoveRegistry
    RemoveRegistry --> RemoveDirectory
    
    subgraph "Files Removed"
        UninstallExe["Uninstall.exe"]
        INFFile["USBPcap.inf"]
        SYSFile["USBPcap.sys"]
        CATFile["USBPcapamd64.cat / USBPcapx86.cat"]
        CMDFile["USBPcapCMD.exe (if exists)"]
    end
    
    DeleteFiles --> UninstallExe
    DeleteFiles --> INFFile
    DeleteFiles --> SYSFile
    DeleteFiles --> CATFile
    DeleteFiles --> CMDFile
```

Sources: [nsis/USBPcap.nsi:291-320]()

### Driver Service Removal

The uninstaller uses the INF file's `DefaultUninstall` section to properly remove the driver service:

```
RUNDLL32.EXE SETUPAPI.DLL,InstallHinfSection DefaultUninstall 132 .\USBPcap.inf
```

This ensures that the USBPcap service is properly stopped and removed from the system, and that any pending removal flags are cleared.

Sources: [nsis/USBPcap.nsi:298]()

## Installation Flow Summary

The complete installation process follows this sequence:

1. **Dual-Phase Installer Creation**: Inner NSIS creates unsigned uninstaller, outer NSIS signs it
2. **System Compatibility Checks**: Windows version, SHA-2 support, existing installations
3. **Component Selection**: User selects driver (required), USBPcapCMD, and USB 3.0 detection
4. **System Restore Point**: Created before making system changes
5. **File Deployment**: Architecture and Windows version-specific files copied
6. **Registry Configuration**: Uninstall entries and system integration
7. **INF Processing**: Driver installed via SetupAPI
8. **USB 3.0 Detection**: Optional hardware detection and configuration

The installer's robust pre-flight checks and systematic deployment ensure reliable installation across supported Windows versions while maintaining proper code signing and system integration.

Sources: [nsis/USBPcap.nsi:1-322]()

---

