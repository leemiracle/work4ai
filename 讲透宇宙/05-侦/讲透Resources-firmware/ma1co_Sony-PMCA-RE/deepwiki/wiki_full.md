# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [config.py](config.py)
- [pmca/commands/usb.py](pmca/commands/usb.py)
- [pmca/platform/backend/__init__.py](pmca/platform/backend/__init__.py)
- [pmca/platform/backend/senser.py](pmca/platform/backend/senser.py)
- [pmca/usb/sony.py](pmca/usb/sony.py)

</details>



This document provides an introduction to the Sony PMCA-RE project, explaining its purpose, capabilities, and high-level architecture. The Sony PMCA-RE tool interfaces with Sony digital cameras through USB to enable advanced functionality not typically available to end users.

## Purpose and Scope

Sony PMCA-RE (PlayMemories Camera Apps Reverse Engineering) is a toolkit that facilitates:

- Installing custom Android apps on compatible Sony cameras
- Tweaking camera settings and unlocking hidden features
- Dumping firmware and executing Linux commands
- Accessing internal camera systems through multiple interfaces

The project supports various operating systems (Windows, macOS, Linux) and provides different methods of camera access depending on the camera model's compatibility.

For installation instructions and setup requirements, see [Installation and Setup](#1.1).
For command-line usage information, see [Command-Line Interface](#1.2).
For graphical interface usage information, see [Graphical Interface](#1.3).

Sources: [README.md:1-4](), [README.md:30-44]()

## System Architecture 

The following diagram illustrates the high-level architecture of the Sony PMCA-RE system:

```mermaid
graph TD
    subgraph "User Interfaces"
        CLI["pmca-console.py"]
        GUI["pmca-gui.py"]
    end

    subgraph "Core Systems"
        USBComm["USB Communication System"]
        AppMgmt["App Installation System"]
        FWSystem["Firmware Update System"]
        PlatformMgmt["Platform Management"]
    end

    subgraph "External Interfaces"
        Camera["Sony Camera"]
        AppRepo["App Repository<br>(GitHub)"]
    end

    CLI --> USBComm
    GUI --> USBComm
    CLI --> AppMgmt
    GUI --> AppMgmt
    CLI --> FWSystem
    GUI --> FWSystem
    CLI --> PlatformMgmt
    
    USBComm <--> Camera
    AppMgmt <--> AppRepo
    FWSystem --> Camera
    PlatformMgmt --> Camera
```

The architecture consists of:

1. **User Interfaces**: Two different interfaces to access the functionality:
   - Command-Line Interface (`pmca-console.py`): Provides full access to all features
   - Graphical Interface (`pmca-gui.py`): Offers user-friendly access to common features

2. **Core Systems**:
   - **USB Communication System**: Handles detection and communication with Sony cameras
   - **App Installation System**: Manages app repositories and installation process
   - **Firmware Update System**: Provides access through camera's update mode
   - **Platform Management**: Offers interfaces for camera configuration and system access

3. **External Interfaces**:
   - **Sony Camera**: The target device in various modes (MTP, MSC, App Installation, Updater, Service)
   - **App Repository**: GitHub-based repository containing custom applications

Sources: [README.md:5-29](), [config.py:1-3]()

## Camera Interaction Modes

The Sony PMCA-RE toolkit supports three primary modes of camera access, each providing different capabilities:

```mermaid
graph LR
    subgraph "Camera Access Modes"
        AppMode["App Installation Mode"]
        UpdaterMode["Firmware Updater Mode"]
        ServiceMode["Service Mode"]
    end
    
    subgraph "USB Implementations"
        MtpDevice["SonyMtpExtCmdDevice"]
        MscDevice["SonyMscExtCmdDevice"]
        UpdaterDevice["SonyMscUpdaterDevice"]
        SenserDevice["SonySenserDevice"]
    end
    
    AppMode --> MtpDevice
    UpdaterMode --> UpdaterDevice
    UpdaterMode --> MscDevice
    ServiceMode --> SenserDevice
    
    subgraph "Camera Capabilities"
        InstallApps["Install Custom Apps"]
        ExecCommands["Execute Shell Commands"]
        TweakSettings["Tweak Camera Settings"]
        DumpFirmware["Dump Firmware"]
        AccessMemory["Direct Memory Access"]
    end
    
    MtpDevice --> InstallApps
    UpdaterDevice --> ExecCommands
    UpdaterDevice --> TweakSettings
    SenserDevice --> ExecCommands
    SenserDevice --> DumpFirmware
    SenserDevice --> AccessMemory
```

### App Installation Mode
For cameras supporting PlayMemories Camera Apps (PMCA), this mode allows installing custom Android apps. The process involves:

1. Detecting the camera in MTP or MSC mode
2. Switching to app installation mode using `SonyExtCmdCamera.switchToAppInstaller()`
3. Using `SonyAppInstallCamera` to communicate with the camera
4. Simulating Sony's official app store infrastructure with a local HTTPS server
5. Installing the app package

Sources: [pmca/commands/usb.py:47-85](), [pmca/commands/usb.py:275-316]()

### Firmware Updater Mode
This mode leverages the camera's firmware update system to execute custom code without permanently modifying the firmware:

1. Communicating with the camera in MSC or MTP mode
2. Preparing a custom firmware update file
3. Using `SonyUpdaterCamera` to switch the camera to firmware update mode
4. Executing shell commands through `UsbPlatformBackend`

Sources: [pmca/commands/usb.py:341-423](), [README.md:44-54]()

### Service Mode (Senser Mode)
This specialized mode provides deeper access to camera internals:

1. Requires specific USB drivers (with libusb-win32 on Windows)
2. Uses `SonySenserDevice` and `SonySenserCamera` for communication
3. Requires authentication via `SonySenserAuthDevice.authenticate()`
4. Provides access to camera's file system, memory, and terminal
5. Allows executing commands through `SenserPlatformBackend`

Sources: [pmca/commands/usb.py:656-710](), [README.md:57-73](), [pmca/platform/backend/senser.py:1-69]()

## USB Communication System

The USB Communication System is the foundation of the project, enabling all interactions with the camera across different operating systems and USB protocols:

```mermaid
graph TD
    subgraph "Driver Layer"
        UsbDriver["USB Driver Detection<br>(importDriver())"]
        
        subgraph "Native Drivers"
            WinMsc["Windows MSC Driver"]
            WinMtp["Windows WPD/MTP Driver"]
            WinVendor["Windows Vendor Driver"]
            OsxMsc["macOS MSC Driver"]
        end
        
        subgraph "Libusb Drivers"
            LibMsc["Libusb MSC Driver"]
            LibMtp["Libusb MTP Driver"]
            LibVendor["Libusb Vendor Driver"]
        end
    end
    
    subgraph "Device Layer"
        SonyDevice["SonyUsbDevice"]
        
        MscDevice["MscDevice"]
        MtpDevice["MtpDevice"]
        VendorDevice["VendorSpecificDevice"]
        
        SonyMsc["SonyMscExtCmdDevice"]
        SonyMtp["SonyMtpExtCmdDevice"]
        SonyUpdater["SonyMscUpdaterDevice"]
        SonySenser["SonySenserDevice"]
    end
    
    subgraph "Camera Layer"
        ExtCmdCamera["SonyExtCmdCamera"]
        UpdaterCamera["SonyUpdaterCamera"]
        AppInstallCamera["SonyAppInstallCamera"]
        SenserCamera["SonySenserCamera"]
    end
    
    UsbDriver --> WinMsc
    UsbDriver --> WinMtp
    UsbDriver --> WinVendor
    UsbDriver --> OsxMsc
    UsbDriver --> LibMsc
    UsbDriver --> LibMtp
    UsbDriver --> LibVendor
    
    WinMsc --> MscDevice
    WinMtp --> MtpDevice
    WinVendor --> VendorDevice
    OsxMsc --> MscDevice
    LibMsc --> MscDevice
    LibMtp --> MtpDevice
    LibVendor --> VendorDevice
    
    MscDevice --> SonyMsc
    MscDevice --> SonyUpdater
    MtpDevice --> SonyMtp
    VendorDevice --> SonySenser
    
    SonyDevice --> SonyMsc
    SonyDevice --> SonyMtp
    SonyDevice --> SonyUpdater
    SonyDevice --> SonySenser
    
    SonyMsc --> ExtCmdCamera
    SonyMtp --> ExtCmdCamera
    SonyUpdater --> UpdaterCamera
    SonySenser --> SenserCamera
    SonyMtp --> AppInstallCamera
```

The USB system is designed with several key layers:

1. **Driver Layer**: Selects appropriate USB drivers based on the operating system
   - Uses native drivers when available (Windows WPD for MTP, Windows MSC, macOS MSC)
   - Falls back to libusb-based drivers for cross-platform compatibility
   - Selected through the `importDriver()` function

2. **Device Layer**: Abstracts USB protocol differences
   - `MscDevice`: Communicates with cameras in Mass Storage Class mode
   - `MtpDevice`: Communicates with cameras in Media Transfer Protocol mode
   - `VendorSpecificDevice`: Handles proprietary Sony protocols
   - Sony-specific device classes that implement camera-specific commands

3. **Camera Layer**: Implements high-level camera operations
   - `SonyExtCmdCamera`: Sends Sony-specific commands to cameras in MSC/MTP mode
   - `SonyUpdaterCamera`: Handles firmware update operations
   - `SonyAppInstallCamera`: Manages app installation process
   - `SonySenserCamera`: Communicates with cameras in service mode

The system automatically detects Sony cameras using USB vendor ID (0x054c) and loads the appropriate driver stack to communicate with them based on their current mode.

Sources: [pmca/commands/usb.py:133-172](), [pmca/commands/usb.py:175-217](), [pmca/usb/sony.py:29-46]()

## Command Flow Architecture

The following diagram shows how commands flow from the user interfaces through the system to the camera:

```mermaid
graph TD
    subgraph "User Interfaces"
        CLI["pmca-console.py"]
        GUI["pmca-gui.py"]
    end

    subgraph "Command Handlers"
        InfoCmd["infoCommand()"]
        InstallCmd["installCommand()"]
        UpdaterCmd["updaterShellCommand()"]
        SenserCmd["senserShellCommand()"]
    end

    subgraph "Device Communication"
        GetDevice["getDevice()"]
        SendExtCmd["sendSonyExtCommand()"]
        SendUpdaterCmd["_sendCommand()"]
        SendSenserPkt["sendSenserPacket()"]
    end

    subgraph "Backend Implementations"
        UsbBackend["UsbPlatformBackend"]
        SenserBackend["SenserPlatformBackend"]
    end

    subgraph "Shell Interface"
        CameraShell["CameraShell"]
    end

    CLI --> InfoCmd
    CLI --> InstallCmd
    CLI --> UpdaterCmd
    CLI --> SenserCmd
    
    GUI --> InfoCmd
    GUI --> InstallCmd
    
    InfoCmd --> GetDevice
    InstallCmd --> GetDevice
    UpdaterCmd --> GetDevice
    SenserCmd --> GetDevice
    
    GetDevice --> SendExtCmd
    GetDevice --> SendUpdaterCmd
    GetDevice --> SendSenserPkt
    
    SendExtCmd --> UsbBackend
    SendUpdaterCmd --> UsbBackend
    SendSenserPkt --> SenserBackend
    
    UsbBackend --> CameraShell
    SenserBackend --> CameraShell
```

The command flow architecture shows how user inputs are processed:

1. **User Interfaces** call specific command handlers
2. Command handlers use `getDevice()` to identify and connect to a Sony camera
3. Based on the camera mode, different command sending methods are used
4. Commands are executed through platform backends that provide consistent interfaces
5. For interactive operations, a `CameraShell` provides a command-line shell

This architecture ensures that regardless of the camera's mode and the specific USB implementation, the user experience remains consistent.

Sources: [pmca/commands/usb.py:220-228](), [pmca/platform/backend/__init__.py:1-76]()

## App Repository and Installation

The app installation system connects to a GitHub-based app repository to provide users with a selection of compatible custom apps:

```mermaid
graph LR
    subgraph "App Repository"
        GithubRepo["GitHub Repository<br>(ma1co/OpenMemories-AppList)"]
        AppStore["AppStore Class"]
    end
    
    subgraph "Installation Process"
        AppList["listApps()"]
        InstallApp["installApp()"]
        MarketServer["LocalMarketServer"]
    end
    
    subgraph "Camera Communication"
        MtpDevice["SonyMtpExtCmdDevice"]
        AppInstallMode["switchToAppInstaller()"]
        AppInstallCamera["SonyAppInstallCamera"]
    end
    
    GithubRepo --> AppStore
    AppStore --> AppList
    AppList --> InstallApp
    InstallApp --> MarketServer
    InstallApp --> AppInstallCamera
    
    MtpDevice --> AppInstallMode
    AppInstallMode --> AppInstallCamera
```

The app installation process involves:

1. Loading the app list from the GitHub repository using `appstore.GithubApi`
2. Allowing the user to select an app to install
3. Downloading the selected APK file
4. Starting a local HTTPS server to simulate Sony's app store
5. Switching the camera to app installation mode
6. Guiding the camera through the installation process

The system supports installing both official Sony apps and custom third-party apps developed for the platform.

Sources: [pmca/commands/usb.py:34-44](), [pmca/commands/usb.py:47-85](), [config.py:1-2]()

## Summary and Capabilities

Sony PMCA-RE provides a comprehensive toolkit for interfacing with Sony digital cameras, offering:

| Feature | Description | Camera Mode | Compatibility |
|---------|-------------|-------------|---------------|
| App Installation | Install custom Android apps | App Installation | PMCA-compatible cameras |
| Camera Info | Display camera model, serial, firmware | MTP/MSC | Most Sony digital cameras |
| Settings Tweaking | Modify camera settings | Updater | Non-signed firmware cameras |
| Shell Access | Execute Linux commands | Updater/Service | Most Sony digital cameras |
| Firmware Dumping | Extract camera firmware | Service | Most Sony digital cameras |
| Memory Access | Direct memory reading | Service | Most Sony digital cameras |
| Backup Operations | Backup/restore settings | Service | Model dependent |

The toolkit is designed to be extensible, supporting different camera models and operating systems through its modular architecture and driver abstraction.

Sources: [README.md:30-64](), [README.md:75-82]()

---

# Page: Installation and Setup

# Installation and Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.travis.yml](.travis.yml)
- [README.md](README.md)
- [appveyor.yml](appveyor.yml)
- [build.spec](build.spec)
- [config.py](config.py)
- [pmca/apk/__init__.py](pmca/apk/__init__.py)
- [requirements.txt](requirements.txt)

</details>



This document outlines the installation and configuration process for the Sony PMCA-RE tools across different operating systems. It focuses on getting the basic software running on your system, including any required drivers or dependencies. For information about how to use the tools after installation, see the [Command-Line Interface](#1.2) and [Graphical Interface](#1.3) pages.

## Overview

The Sony PMCA-RE repository provides two main applications:

- **pmca-console**: A command-line application with full functionality
- **pmca-gui**: A graphical user interface with a subset of features

Installation methods vary by operating system, with pre-built binaries available for Windows and macOS, while Linux users typically run from source code.

```mermaid
flowchart TD
    subgraph "Installation Options"
        direction TB
        Windows["Windows Installation"] --> PrebuiltWin["Download Pre-built Binary"]
        MacOS["macOS Installation"] --> PrebuiltMac["Download Pre-built Binary"]
        Linux["Linux Installation"] --> SourceInstall["Install from Source"]
    end
    
    PrebuiltWin --> WinDrivers["OS USB Drivers\n(MSC & MTP)"]
    PrebuiltWin --> OptionalWinDrivers["Optional: libusb Drivers\n(for Service Mode)"]
    PrebuiltMac --> MacDrivers["Sony Camera Driver\n(for Mass Storage)"]
    SourceInstall --> InstallDependencies["Install Python\nDependencies"]
    InstallDependencies --> RunScripts["Run Python Scripts"]
    
    WinDrivers --> Ready["Ready to Use"]
    OptionalWinDrivers --> Ready
    MacDrivers --> Ready
    RunScripts --> Ready
```

Sources: [README.md:4-9]()

## System Requirements

### Python Version
The application is built with Python 3. When installing from source, Python 3.6 or newer is recommended.

### Dependencies
The following Python packages are required when installing from source:

| Package | Purpose |
|---------|---------|
| asn1crypto | ASN.1 parsing for app certificates |
| axmlparserpy | Android XML manifest parsing |
| certifi | SSL certificates |
| comtypes | Windows COM interfaces (Windows only) |
| pycryptodomex | Cryptographic functions |
| pyusb | USB device communication |
| pywin32 | Windows API access (Windows only) |
| pyyaml | YAML configuration parsing |
| tlslite-ng | TLS implementation |

Sources: [requirements.txt:1-12](), [.travis.yml:15-16]()

## Installation by Operating System

### Windows

Windows installation is straightforward as the application works with the operating system's built-in USB drivers for basic functionality.

1. Download the [latest stable release](https://github.com/ma1co/Sony-PMCA-RE/releases/latest) or a development build
2. Extract the ZIP file to a location of your choice
3. Run `pmca-console.exe` or `pmca-gui.exe` directly

**Note**: For advanced features like Service Mode, additional USB driver configuration is required (see the Special Configurations section below).

Sources: [README.md:10-13]()

### macOS

macOS requires Sony's official camera driver for mass storage communication.

1. Download the [latest release](https://github.com/ma1co/Sony-PMCA-RE/releases/latest)
2. Install Sony's [Camera Driver](https://support.d-imaging.sony.co.jp/mac/driver/11/ja/) for mass storage mode support
3. Close any applications that might access USB drivers, including:
   - Photos
   - Dropbox
   - Google Drive
4. Run the application

Sources: [README.md:15-18]()

### Linux

Linux installation requires building from source:

1. Clone or download the repository
2. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```
3. Run the applications:
   ```bash
   ./pmca-console.py  # For command line interface
   ./pmca-gui.py      # For graphical interface
   ```

Sources: [README.md:20-28]()

## USB Driver Architecture

The application uses a layered approach to USB communication, with platform-specific implementations:

```mermaid
flowchart TD
    subgraph "USB Driver Selection"
        direction TB
        USBComm["USB Communication System"] --> DriverSelect{"Platform Detection"}
        DriverSelect -->|"Windows"| WinDriver["Windows USB Driver"]
        DriverSelect -->|"macOS"| MacDriver["macOS USB Driver"] 
        DriverSelect -->|"Linux"| LibUSBDriver["LibUSB Driver"]
    end
    
    subgraph "Protocol Support"
        direction TB
        WinDriver --> MSC["Mass Storage Class\n(MSC)"]
        WinDriver --> MTP["Media Transfer Protocol\n(MTP)"]
        MacDriver --> MSC
        MacDriver --> MTP
        LibUSBDriver --> MSC
        LibUSBDriver --> MTP
        LibUSBDriver --> Senser["Sony Senser Protocol\n(Service Mode)"]
    end
    
    MSC --> CameraAccess["Camera Access"]
    MTP --> CameraAccess
    Senser --> CameraAccess
```

The USB system automatically selects the appropriate driver based on your operating system. Build configuration files exclude irrelevant drivers during compilation for each platform.

Sources: [build.spec:5-9]()

## Special Configurations

### Service Mode on Windows (Optional)

To use the advanced Service Mode features on Windows, custom USB drivers must be installed:

1. Download and install [Zadig](http://zadig.akeo.ie/)
2. Connect your camera in mass storage mode
3. In Zadig:
   - Check "Options → List All Devices"
   - Select your camera
   - Select "libusb-win32" driver
   - Click "Replace Driver"
4. Run `pmca-console serviceshell` to switch the camera to service mode
5. Once the camera has switched modes, repeat the Zadig driver installation for the new device

**Important**: To use your camera normally again, you'll need to uninstall the libusb drivers through Windows Device Manager.

Sources: [README.md:64-73]()

### Building from Source (Advanced Users)

For developers wanting to build the application from source:

1. Ensure you have Python 3.6+ and pip installed
2. Install PyInstaller and dependencies:
   ```bash
   pip install -r requirements.txt
   ```
3. Build using PyInstaller:
   ```bash
   python -OO -m PyInstaller pmca-console.spec
   python -OO -m PyInstaller pmca-gui.spec
   ```

The build scripts automatically handle platform-specific configurations and dependencies.

Sources: [appveyor.yml:9-23](), [.travis.yml:14-31](), [build.spec:1-35]()

## Verification

After installation, verify your setup:

1. Connect your camera via USB in mass storage mode
2. Run one of the applications:
   - `pmca-console` (command line)
   - `pmca-gui` (graphical interface)
3. The application should detect your camera

For troubleshooting connection issues:
- Ensure your camera is in mass storage mode
- On macOS, close applications that might access the camera
- Check that appropriate drivers are installed for your platform

Sources: [README.md:30-33]()

---

# Page: Command-Line Interface

# Command-Line Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pmca-console.py](pmca-console.py)
- [pmca/commands/usb.py](pmca/commands/usb.py)

</details>



## Overview

The Command-Line Interface (CLI) for Sony PMCA-RE provides a versatile tool to interact with Sony cameras over USB. It serves as the primary method for advanced operations such as installing custom applications, updating firmware, accessing service mode shells, and configuring camera settings. This document details the command structure, available options, and usage patterns of the CLI tool.

For information about the graphical interface, see [Graphical Interface](#1.3).

Sources: [pmca-console.py:1-104]()

## Command Structure

The Sony PMCA-RE CLI is implemented as a Python script called `pmca-console.py`. It uses `argparse` to create a structured command system with various subcommands and options.

```mermaid
graph TD
    subgraph "Command Structure"
        CLI["pmca-console.py"]
        CMDS["Commands"]
        OPTS["Options"]
        
        CLI --> CMDS
        CMDS --> OPTS
    end
    
    subgraph "Main Commands"
        INFO["info"]
        INSTALL["install"]
        MARKET["market"]
        CONVERT["apk2spk/spk2apk"]
        FIRMWARE["firmware"]
        SHELLS["updatershell/serviceshell"]
        SETTINGS["stream/wifi/gps"]
        BACKUP["print_backup"]
    end
    
    CMDS --> INFO
    CMDS --> INSTALL
    CMDS --> MARKET
    CMDS --> CONVERT
    CMDS --> FIRMWARE
    CMDS --> SHELLS
    CMDS --> SETTINGS
    CMDS --> BACKUP
```

Sources: [pmca-console.py:15-100]()

### Basic Usage

The general syntax for the CLI tool is:

```
python pmca-console.py [command] [options]
```

Most commands that interact with a camera accept a `-d` option to specify which driver to use:
- `native` - Uses platform-specific drivers (Windows/macOS)
- `libusb` - Cross-platform driver based on libusb
- `qemu` - For emulation or testing environments

Sources: [pmca-console.py:20-23](), [pmca/commands/usb.py:133-172]()

## Command Implementation

The CLI serves as a front-end that passes commands to the actual implementation in various modules. The primary implementation file for most commands is `pmca/commands/usb.py`.

```mermaid
flowchart TD
    subgraph "User Interface"
        CLI["pmca-console.py"]
    end
    
    subgraph "Command Implementations"
        USB_CMDS["pmca/commands/usb.py"]
        MARKET_CMDS["pmca/commands/market.py"]
        BACKUP_CMDS["pmca/commands/backup.py"]
    end
    
    subgraph "Core Systems"
        USB_COMM["USB Communication"]
        APP_MGMT["Application Management"]
        FW_SYSTEM["Firmware System"]
        PLATFORM["Platform Management"]
    end
    
    CLI -->|"info, install,\nfirmware, etc."| USB_CMDS
    CLI -->|"market"| MARKET_CMDS
    CLI -->|"print_backup"| BACKUP_CMDS
    
    USB_CMDS --> USB_COMM
    USB_CMDS --> FW_SYSTEM
    MARKET_CMDS --> APP_MGMT
    BACKUP_CMDS --> PLATFORM
```

Sources: [pmca-console.py:5-8](), [pmca/commands/usb.py:10-24]()

## Available Commands

### Device Information

```
python pmca-console.py info [-d DRIVER]
```

Displays detailed information about the connected camera, including model name, product code, serial number, and firmware version.

This command uses the `infoCommand()` function in `usb.py` which:
1. Imports the appropriate USB driver
2. Attempts to connect to a compatible Sony camera
3. Retrieves and displays camera information

Sources: [pmca-console.py:22-23](), [pmca/commands/usb.py:231-273]()

### App Installation

```
python pmca-console.py install [-d DRIVER] [-o OUTPUT_FILE] [-f APK_FILE | -a APP_PACKAGE | -i]
```

Installs an application on the camera. Options:
- `-f APK_FILE`: Install from a local APK file
- `-a APP_PACKAGE`: Install an app from the repository by package name
- `-i`: Interactive mode to select an app from a list
- `-o OUTPUT_FILE`: Save installation results to file

Installation involves:
1. Switching the camera to app installation mode
2. Starting a local HTTPS server to serve the app
3. Directing the camera to download and install the app

Sources: [pmca-console.py:24-30](), [pmca/commands/usb.py:47-85](), [pmca/commands/usb.py:275-304]()

### App Store

```
python pmca-console.py market -t TOKEN
```

Interacts with Sony's official app store using an authentication token. This command is implemented in a separate file, `pmca/commands/market.py`.

Sources: [pmca-console.py:31-32]()

### App Format Conversion

```
python pmca-console.py apk2spk INPUT.apk OUTPUT.spk
python pmca-console.py spk2apk INPUT.spk OUTPUT.apk
```

Converts between standard Android APK format and Sony's SPK package format:
- `apk2spk`: Converts an APK file to SPK format
- `spk2apk`: Extracts an APK file from SPK format

Sources: [pmca-console.py:33-38](), [pmca-console.py:79-82]()

### Firmware Operations

```
python pmca-console.py firmware -f FIRMWARE_FILE [-d DRIVER]
python pmca-console.py updatershell [-d DRIVER] [-f FIRMWARE_FILE | -m MODEL]
python pmca-console.py guess_firmware -f FIRMWARE_ZIP [-d DRIVER]
```

Provides various firmware-related operations:
- `firmware`: Updates camera firmware with specified file
- `updatershell`: Launches an interactive shell in firmware updater mode
- `guess_firmware`: Attempts to identify the correct firmware file for the camera

Sources: [pmca-console.py:39-50](), [pmca/commands/usb.py:341-457]()

### Service Mode Shell

```
python pmca-console.py serviceshell
```

Switches the camera to service mode and launches an interactive shell for advanced operations. This requires libusb drivers on Windows.

Sources: [pmca-console.py:47](), [pmca/commands/usb.py:656-710]()

### Camera Configuration

```
python pmca-console.py gps [-d DRIVER] [-f GPS_FILE]
python pmca-console.py stream [-d DRIVER] [-f OUTPUT_FILE | -w INPUT_FILE]
python pmca-console.py wifi [-d DRIVER] [-m] [-f OUTPUT_FILE | -w INPUT_FILE]
```

Manages various camera settings:
- `gps`: Updates GPS assist data (downloads current data if no file specified)
- `stream`: Reads or updates streaming configuration
- `wifi`: Reads or updates WiFi connection settings (`-m` for multi-WiFi settings)

Sources: [pmca-console.py:51-62](), [pmca/commands/usb.py:459-653]()

### Backup Operations

```
python pmca-console.py print_backup BACKUP_FILE
```

Reads and displays the contents of a camera backup file.

Sources: [pmca-console.py:63-64]()

## USB Driver System

The CLI uses a flexible driver system to communicate with cameras. The driver initialization occurs in the `importDriver()` function, which selects the appropriate drivers based on platform and user preference.

```mermaid
graph TD
    subgraph "Driver Selection"
        IMPORT["importDriver()"]
        NATIVE["Native Drivers"]
        LIBUSB["LibUSB Drivers"]
        QEMU["QEMU Drivers"]
    end
    
    IMPORT -->|"Windows"| WIN["Windows Drivers\n(MscContext, MtpContext,\nVendorSpecificContext)"]
    IMPORT -->|"macOS"| MAC["macOS Drivers\n(MscContext)"]
    IMPORT -->|"Any Platform"| LIBUSB
    IMPORT -->|"QEMU Mode"| QEMU
    
    subgraph "Device Detection"
        LIST["listDevices()"]
        MSC["MSC Devices"]
        MTP["MTP Devices"]
        VENDOR["Vendor Specific\nDevices"]
    end
    
    LIST --> MSC
    LIST --> MTP
    LIST --> VENDOR
    
    MSC -->|"Camera Info"| INFO["SonyMscExtCmdDevice\nSonyMscUpdaterDevice"]
    MTP -->|"Camera Info"| MTP_INFO["SonyMtpExtCmdDevice\nSonyMtpAppInstallDevice"]
    VENDOR -->|"Service Mode"| SENSER["SonySenserDevice"]
```

Sources: [pmca/commands/usb.py:113-172](), [pmca/commands/usb.py:175-218]()

## Command Flow Example: App Installation

When installing an app using the CLI, the following sequence occurs:

```mermaid
sequenceDiagram
    participant User
    participant CLI as "pmca-console.py"
    participant USB as "commands/usb.py"
    participant Server as "MarketServer"
    participant Camera
    
    User->>CLI: install -f app.apk
    CLI->>USB: importDriver()
    USB->>USB: Select appropriate drivers
    CLI->>USB: getDevice()
    USB->>USB: listDevices()
    USB->>Camera: Detect camera
    USB->>CLI: Return device object
    CLI->>USB: installCommand(device, apkFile)
    USB->>Camera: Switch to app install mode
    Note over Camera: Camera switches mode
    USB->>USB: Wait for camera reconnection
    USB->>Server: Create LocalMarketServer
    Server->>Server: Set up HTTPS server with certificate
    USB->>Server: Set APK data
    USB->>Camera: Point to web API
    Camera->>Server: Request app
    Server->>Camera: Deliver app
    Camera->>Camera: Install app
    Server->>USB: Return result
    USB->>CLI: Return success
    CLI->>User: Display result
```

Sources: [pmca-console.py:69-76](), [pmca/commands/usb.py:275-304](), [pmca/commands/usb.py:47-85]()

## Driver Compatibility Table

The following table shows which drivers are available for different platforms:

| Platform | Native Driver | LibUSB | QEMU |
|----------|--------------|--------|------|
| Windows  | MSC, MTP, Vendor-specific | MSC, MTP, Vendor-specific | MSC, MTP |
| macOS    | MSC (if available) | MSC, MTP, Vendor-specific | MSC, MTP |
| Linux    | None | MSC, MTP, Vendor-specific | MSC, MTP |

Sources: [pmca/commands/usb.py:133-172]()

## Implementation Details

### Device Type Detection

The system uses a hierarchical approach to detect and classify Sony cameras:

1. First, devices are classified by USB interface type:
   - MSC (Mass Storage Class)
   - MTP (Media Transfer Protocol)
   - Vendor-specific interfaces

2. Then, device-specific information is used to further classify the camera:
   - Normal mode (MTP or MSC)
   - App installation mode
   - Updater mode
   - Service mode

This classification determines which operations can be performed on the device.

Sources: [pmca/commands/usb.py:175-218]()

### App Installation Process

App installation involves several components:

1. The `LocalMarketServer` creates an HTTPS server with a self-signed certificate
2. The APK is analyzed to check compatibility
3. The camera is switched to app installation mode if necessary
4. The camera connects to the local server and downloads the app
5. Installation results are returned to the CLI

Sources: [pmca/commands/usb.py:47-85]()

### Firmware Update Process

Firmware updates follow a specific sequence:

1. The firmware file (.dat) is analyzed to extract information
2. The camera is initialized for firmware update
3. If not already in updater mode, the camera is switched to updater mode
4. The firmware is written to the camera
5. The update is completed and verified

Sources: [pmca/commands/usb.py:341-423]()

## Error Handling

The CLI implements error handling at various levels:

1. Camera detection errors (no camera, too many cameras)
2. Mode compatibility errors (operation not supported in current mode)
3. Communication errors during operations
4. App compatibility checks

When errors occur, descriptive messages are displayed to help diagnose the issue.

Sources: [pmca/commands/usb.py:219-228](), [pmca/commands/usb.py:83-84]()

---

# Page: USB Communication System

# USB Communication System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pmca/platform/backend/__init__.py](pmca/platform/backend/__init__.py)
- [pmca/platform/backend/senser.py](pmca/platform/backend/senser.py)
- [pmca/usb/__init__.py](pmca/usb/__init__.py)
- [pmca/usb/sony.py](pmca/usb/sony.py)

</details>



## Purpose and Scope

The USB Communication System forms the core infrastructure of the Sony PMCA-RE project, providing all the essential mechanisms for communicating with Sony cameras through USB connections. This system handles device detection, protocol management, and exposes high-level camera operations while abstracting the underlying communication complexities.

This documentation covers the architecture, protocols, device classes, and operations of the USB Communication System. For information about installing apps using this system, see [App Installation](#3). For details on firmware updates, see [Firmware Update System](#4).

## Architecture Overview

The USB Communication System employs a layered architecture to separate concerns and provide flexibility across different camera models and modes.

```mermaid
graph TD
    UI["User Interfaces<br>(Console/GUI)"] --> DevDet["Device Detection Layer"]
    DevDet --> ProtoHandler["Protocol Handler Layer"]
    ProtoHandler --> CamOps["Camera Operations Layer"]
    CamOps --> Camera["Sony Camera Hardware"]

    subgraph "Device Detection Layer"
        isSonyMsc["isSonyMscCamera()"]
        isSonyMtp["isSonyMtpCamera()"]
        isSonyAppInst["isSonyMtpAppInstallCamera()"]
        isSonyUpdater["isSonyMscUpdaterCamera()"]
        isSonySenser["isSonySenserCamera()"]
    end

    subgraph "Protocol Handler Layer"
        MscDev["MscDevice"]
        MtpDev["MtpDevice"]
        SonyExtCmd["SonyExtCmdDevice"]
        SonyUpd["SonyUpdaterDevice"]
        SonyAppInst["SonyAppInstallDevice"]
        SonySen["SonySenserDevice"]
    end

    subgraph "Camera Operations Layer"
        SonyExtCmdCam["SonyExtCmdCamera"]
        SonyUpdCam["SonyUpdaterCamera"]
        SonyAppInstCam["SonyAppInstallCamera"]
        SonySenCam["SonySenserCamera"]
    end
```

Sources: [pmca/usb/sony.py:1-1058](), [pmca/usb/__init__.py:1-135]()

## Device Detection

The system includes specialized functions to identify Sony cameras connected in different modes:

| Function | Purpose |
|----------|---------|
| `isSonyMscCamera()` | Detects Sony cameras in Mass Storage Class mode |
| `isSonyMtpCamera()` | Detects Sony cameras in Media Transfer Protocol mode |
| `isSonyMtpAppInstallCamera()` | Detects cameras in app installation mode |
| `isSonyMscUpdaterCamera()` | Detects cameras in firmware update mode |
| `isSonySenserCamera()` | Detects cameras in service mode |

Each function examines device parameters such as vendor ID, product ID, manufacturer name, and supported operations to determine the camera type and mode.

```python
# Example detection logic
SONY_ID_VENDOR = 0x054c
SONY_ID_PRODUCT_UPDATER = [0x033a, 0x03e2]
SONY_MANUFACTURER = 'Sony Corporation'
```

Sources: [pmca/usb/sony.py:29-64]()

## Device Class Hierarchy

The system organizes device classes in a hierarchy that allows for different protocol combinations:

```mermaid
classDiagram
    UsbDevice <|-- MscDevice
    UsbDevice <|-- MtpDevice
    UsbDevice <|-- SonyUsbDevice
    MscDevice <|-- SonyMscExtCmdDevice
    MtpDevice <|-- SonyMtpExtCmdDevice
    MscDevice <|-- SonyMscUpdaterDevice
    MtpDevice <|-- SonyMtpAppInstallDevice
    SonyUsbDevice <|-- SonyExtCmdDevice
    SonyUsbDevice <|-- SonyUpdaterDevice
    SonyUsbDevice <|-- SonyAppInstallDevice
    SonyUsbDevice <|-- SonySenserDevice
    SonyExtCmdDevice <|-- SonyMscExtCmdDevice
    SonyExtCmdDevice <|-- SonyMtpExtCmdDevice
    SonyUpdaterDevice <|-- SonyMscUpdaterDevice
    SonyAppInstallDevice <|-- SonyMtpAppInstallDevice
    
    class UsbDevice {
        +driver
        +reset()
    }
    class MscDevice {
        +getDeviceInfo()
        +_checkResponse()
    }
    class MtpDevice {
        +openSession()
        +closeSession()
        +getDeviceInfo()
    }
    class SonyExtCmdDevice {
        +sendSonyExtCommand()
    }
    class SonyUpdaterDevice {
        +sendSonyExtCommand()
    }
    class SonyAppInstallDevice {
        +sendMessage()
        +receiveMessage()
    }
    class SonySenserDevice {
        +sendSenserPacket()
    }
```

This hierarchy demonstrates:
1. Base protocol classes (`UsbDevice`, `MscDevice`, `MtpDevice`)
2. Sony-specific interface classes (`SonyExtCmdDevice`, `SonyUpdaterDevice`, etc.)
3. Concrete implementation classes that combine protocols with interfaces

Sources: [pmca/usb/__init__.py:10-134](), [pmca/usb/sony.py:67-112]()

## USB Protocols

The system supports multiple USB protocols for communicating with Sony cameras:

### Mass Storage Class (MSC)

MSC allows the camera to appear as a standard USB drive. The system extends this protocol with Sony-specific commands using SCSI pass-through.

```mermaid
graph TD
    MscDriver["USB MSC Driver"] --> ScsiCommands["SCSI Commands"]
    ScsiCommands --> StandardScsi["Standard SCSI (0x12)"]
    ScsiCommands --> SonyExt["Sony Extension (0x7a)"]
    SonyExt --> ExtCmds["External Commands"]
    SonyExt --> UpdCmds["Updater Commands"]
```

Sources: [pmca/usb/__init__.py:32-64](), [pmca/usb/sony.py:83-105]()

### Media Transfer Protocol (MTP)

MTP is used for file transfers and advanced camera operations through standard PTP (Picture Transfer Protocol) and Sony extensions.

```mermaid
graph TD
    MtpDriver["USB MTP Driver"] --> PtpCommands["PTP Commands"]
    PtpCommands --> StandardPtp["Standard PTP"]
    PtpCommands --> SonyExt["Sony Extensions"]
    SonyExt --> DiExtCmd["DiExtCmd (0x9280/0x9281)"]
    SonyExt --> AppInstall["App Install (0x9488/0x9489)"]
```

Sources: [pmca/usb/__init__.py:67-134](), [pmca/usb/sony.py:115-145]()

### Sony External Commands Protocol

The Sony External Commands protocol allows controlling various camera functions through a standardized message format. It supports multiple command categories:

| Command Category | Command IDs | Purpose |
|------------------|-------------|---------|
| DevInfoSender | (1, 1)-(1, 2) | Camera model information |
| KikiLogSender | (2, 1)-(2, 2) | Camera usage logs |
| GpsAssist | (3, 1)-(3, 2) | GPS assist data management |
| ExtBackupCommunicator | (4, 1)-(4, 9) | Backup and power operations |
| ScalarExtCmdPlugIn | (5, 1)-(5, 2) | App installation mode |
| LensCommunicator | (6, 1)-(6, 2) | Lens information |
| NetworkServiceInfo | (7, 1)-(7, 10) | Wi-Fi and streaming configuration |

Sources: [pmca/usb/sony.py:147-278]()

### Sony Updater Protocol

A specialized protocol for firmware updates with a specific command sequence:
1. INIT - Initialize the update process
2. CHK_GUARD - Verify firmware integrity
3. QUERY_VERSION - Get current and new firmware versions
4. SWITCH_MODE - Enter update mode
5. WRITE_FIRM - Write firmware data
6. COMPLETE - Finalize the update

Sources: [pmca/usb/sony.py:412-581]()

### Sony App Install Protocol

Used for installing apps on compatible cameras through a proxy messaging system with three main message types:
- Common messages (Start, Hello, Bye)
- TCP messages (ProxyConnect, ProxyData, ProxyEnd)
- REST messages (In, Out)

Sources: [pmca/usb/sony.py:584-819]()

### Sony Senser Protocol

A low-level protocol for service operations, providing access to:
- File system (read/write/delete files)
- Memory (read/write memory regions)
- Terminal access
- Backup data (read/write/save backup entries)

Sources: [pmca/usb/sony.py:822-1057]()

## Camera Operation Classes

The system provides high-level classes that use the protocol handlers to implement specific camera operations:

### SonyExtCmdCamera

Handles general camera operations through external commands:

```mermaid
graph TD
    SonyExtCmdCamera --> getCameraInfo["getCameraInfo()<br>Model info, serial number"]
    SonyExtCmdCamera --> getUsageLog["getUsageLog()<br>Camera usage data"]
    SonyExtCmdCamera --> gpsOps["GPS Operations<br>getGpsData(), writeGpsData()"]
    SonyExtCmdCamera --> switchToAppInstaller["switchToAppInstaller()<br>Enter app install mode"]
    SonyExtCmdCamera --> powerOff["powerOff()<br>Force shutdown"]
    SonyExtCmdCamera --> networkOps["Network Operations<br>getMacAddress(), getLiveStreamingServiceInfo()"]
    SonyExtCmdCamera --> getLensInfo["getLensInfo()<br>Mounted lens data"]
```

Sources: [pmca/usb/sony.py:147-407]()

### SonyUpdaterCamera

Manages firmware update operations:

```mermaid
graph TD
    SonyUpdaterCamera --> getState["getState()<br>Current update state"]
    SonyUpdaterCamera --> init["init()<br>Initialize updater"]
    SonyUpdaterCamera --> checkGuard["checkGuard()<br>Check firmware integrity"]
    SonyUpdaterCamera --> getFirmwareVersion["getFirmwareVersion()<br>Get current/new versions"]
    SonyUpdaterCamera --> switchMode["switchMode()<br>Enter update mode"]
    SonyUpdaterCamera --> writeFirmware["writeFirmware()<br>Write firmware data"]
    SonyUpdaterCamera --> complete["complete()<br>Complete update"]
```

Sources: [pmca/usb/sony.py:417-581]()

### SonyAppInstallCamera

Handles app installation operations:

```mermaid
graph TD
    SonyAppInstallCamera --> sendInit["sendInit()<br>Initialize installation"]
    SonyAppInstallCamera --> sendRequest["sendRequest()<br>Send REST request"]
    SonyAppInstallCamera --> receive["receive()<br>Get response messages"]
    SonyAppInstallCamera --> sslOperations["SSL Operations<br>sendSslData(), sendSslEnd()"]
    SonyAppInstallCamera --> sendEnd["sendEnd()<br>End communication"]
```

Sources: [pmca/usb/sony.py:658-819]()

### SonySenserCamera

Provides service mode operations:

```mermaid
graph TD
    SonySenserCamera --> fileOps["File Operations<br>readFile(), writeFile(), deleteFile()"]
    SonySenserCamera --> memoryOps["Memory Operations<br>readMemory(), writeMemory()"]
    SonySenserCamera --> terminalOps["Terminal Operations<br>setTerminalEnable()"]
    SonySenserCamera --> backupOps["Backup Operations<br>readBackup(), writeBackup(), saveBackup()"]
```

Sources: [pmca/usb/sony.py:939-1057](), [pmca/platform/backend/senser.py:1-69]()

## Platform Integration

The USB Communication System integrates with the Platform Management system through backend classes:

```mermaid
graph TD
    PlatformBackends["Platform Backends"] --> SenserBackend["SenserPlatformBackend"]
    SenserBackend --> SonySenserCam["SonySenserCamera"]
    SenserBackend --> ShellBackend["ShellPlatformBackend"]
    SenserBackend --> FileBackend["FilePlatformBackend"]
    SenserBackend --> MemoryBackend["MemoryPlatformBackend"]
    SenserBackend --> BackupBackend["BackupPlatformBackend"]
```

The `SenserPlatformBackend` implements multiple interfaces:
- Shell operations via terminal access
- File operations (read/write)
- Memory operations (read)
- Backup operations (read/write/save)

This integration enables higher-level components to use the USB Communication System through standardized interfaces.

Sources: [pmca/platform/backend/__init__.py:1-76](), [pmca/platform/backend/senser.py:1-69]()

## Usage Examples

### Detecting and Connecting to a Camera

```python
# First check for cameras in MTP mode
for device in list_devices(MtpDriver):
    info = MtpDevice(device).getDeviceInfo()
    if isSonyMtpCamera(info):
        camera = SonyExtCmdCamera(SonyMtpExtCmdDevice(device))
        return camera

# Then check for cameras in MSC mode
for device in list_devices(MscDriver):
    info = MscDevice(device).getDeviceInfo()
    if isSonyMscCamera(info):
        camera = SonyExtCmdCamera(SonyMscExtCmdDevice(device))
        return camera
```

### Getting Camera Information

```python
# Connect to camera
camera = SonyExtCmdCamera(device)

# Get model information
info = camera.getCameraInfo()
print(f"Model: {info.modelName}")
print(f"Model Code: {info.modelCode}")
print(f"Serial: {info.serial}")

# Get lens information if available
lens = camera.getLensInfo()
print(f"Lens: Type {lens.type}, Model {lens.model}, Version {lens.version}")
```

### Switching to App Installation Mode

```python
# Connect to camera in normal mode
camera = SonyExtCmdCamera(device)

# Switch to app installation mode
# This will cause the camera to disconnect and reconnect in a different mode
camera.switchToAppInstaller()
```

### Performing a Firmware Update

```python
# Connect to camera in updater mode
updater = SonyUpdaterCamera(device)

# Initialize and check versions
updater.init()
oldVersion, newVersion = updater.getFirmwareVersion()
print(f"Current firmware: {oldVersion}")
print(f"New firmware: {newVersion}")

# Write firmware data
with open('firmware.dat', 'rb') as f:
    size = os.path.getsize('firmware.dat')
    updater.writeFirmware(f, size)

# Complete update
updater.complete()
```

## Conclusion

The USB Communication System provides a comprehensive framework for interacting with Sony cameras through various USB protocols. Its layered architecture and object-oriented design enable flexible and extensible camera communications, supporting a wide range of operations from basic information retrieval to advanced firmware updates and app installations.

This system serves as the foundation for the other components in the Sony PMCA-RE project, providing the low-level camera access needed for all higher-level operations.

---

# Page: USB Driver Architecture

# USB Driver Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pmca/usb/constants.py](pmca/usb/constants.py)
- [pmca/usb/crypto.py](pmca/usb/crypto.py)
- [pmca/usb/driver/__init__.py](pmca/usb/driver/__init__.py)
- [pmca/usb/driver/generic/__init__.py](pmca/usb/driver/generic/__init__.py)
- [pmca/usb/driver/generic/libusb.py](pmca/usb/driver/generic/libusb.py)
- [pmca/usb/driver/generic/qemu.py](pmca/usb/driver/generic/qemu.py)
- [pmca/usb/driver/osx.py](pmca/usb/driver/osx.py)
- [pmca/usb/driver/windows/__init__.py](pmca/usb/driver/windows/__init__.py)

</details>



## Purpose and Scope

This document describes the USB Driver Architecture within the Sony PMCA-RE system, which enables communication with Sony cameras over various USB protocols. The architecture provides a consistent interface for higher-level components to interact with cameras while abstracting away platform-specific implementations and protocol details.

This page focuses specifically on the driver architecture and protocol implementations. For information about how these drivers are used to implement camera operations, see [USB Communication System](#2).

## Architecture Overview

The USB Driver Architecture employs a layered design that separates concerns and promotes extensibility:

```mermaid
graph TD
    subgraph "Application Layer"
        App["Higher-level Components"]
    end

    subgraph "Context Layer"
        BC["BaseUsbContext"]
        MSC_CTX["MscContext"]
        MTP_CTX["MtpContext"]
        VS_CTX["VendorSpecificContext"]
    end

    subgraph "Interface Layer"
        BUD["BaseUsbDriver"]
        BMSC["BaseMscDriver"]
        BMTP["BaseMtpDriver"]
    end

    subgraph "Implementation Layer"
        GUD["GenericUsbDriver"]
        MSCD_BBB["MscBbbDriver"]
        MSCD_CBI["MscCbiDriver"]
        MTPD["MtpDriver"]
    end

    subgraph "Backend Layer"
        BUB["BaseUsbBackend"]
        LibUsb["LibUSB Backend"]
        Windows["Windows Backend"]
        OSX["macOS Backend"]
        QEMU["QEMU Backend"]
    end

    App --> BC
    BC --> BUD
    MSC_CTX --> BMSC
    MTP_CTX --> BMTP
    VS_CTX --> BUD
    
    BUD --- GUD
    BMSC --- MSCD_BBB
    BMSC --- MSCD_CBI
    BMTP --- MTPD
    
    GUD --> BUB
    MSCD_BBB --> BUB
    MSCD_CBI --> BUB
    MTPD --> BUB
    
    BUB --- LibUsb
    BUB --- Windows
    BUB --- OSX
    BUB --- QEMU
```

Sources: [pmca/usb/driver/__init__.py](), [pmca/usb/driver/generic/__init__.py](), [pmca/usb/driver/generic/libusb.py]()

## Architecture Layers

### Interface Layer

The Interface Layer defines abstract base classes that specify the contract for different types of USB drivers:

```mermaid
classDiagram
    class BaseUsbDriver {
        +reset()
    }
    
    class BaseMscDriver {
        +sendCommand(command)
        +sendWriteCommand(command, data)
        +sendReadCommand(command, size)
    }
    
    class BaseMtpDriver {
        +sendCommand(code, args)
        +sendWriteCommand(code, args, data)
        +sendReadCommand(code, args)
    }
    
    class BaseUsbContext {
        +listDevices(vendor)
        +openDevice(device)
    }
    
    BaseUsbDriver <|-- BaseMscDriver
    BaseUsbDriver <|-- BaseMtpDriver
```

Sources: [pmca/usb/driver/__init__.py:20-52]()

These interfaces provide:

- `BaseUsbDriver`: Common base class with basic USB functionality
- `BaseMscDriver`: Interface for Mass Storage Class drivers that defines methods for sending commands and data
- `BaseMtpDriver`: Interface for Media Transfer Protocol drivers with methods tailored to MTP operations
- `BaseUsbContext`: Context manager for device discovery and connection

### Implementation Layer

The Implementation Layer provides concrete implementations of the interfaces:

```mermaid
classDiagram
    class GenericUsbDriver {
        -backend
        -epIn[]
        -epOut[]
        +read(length, ep, timeout)
        +write(data, ep)
        +reset()
        +vendorRequestOut(request, value, index, data)
    }
    
    class MscBbbDriver {
        +sendCommand(command)
        +sendWriteCommand(command, data)
        +sendReadCommand(command, size)
        -_writeCommand(direction, command, dataSize, tag, lun)
        -_readResponse(failOnError)
    }
    
    class MscCbiDriver {
        +sendCommand(command)
        +sendWriteCommand(command, data)
        +sendReadCommand(command, size)
        -_writeCommand(command)
    }
    
    class MtpDriver {
        +sendCommand(code, args)
        +sendWriteCommand(code, args, data)
        +sendReadCommand(code, args)
        -_writePtp(type, code, transaction, data)
        -_readPtp()
        -_readData()
        -_readResponse()
    }
    
    GenericUsbDriver --|> BaseUsbDriver
    MscBbbDriver --|> GenericUsbDriver
    MscBbbDriver --|> BaseMscDriver
    MscCbiDriver --|> GenericUsbDriver
    MscCbiDriver --|> BaseMscDriver
    MtpDriver --|> GenericUsbDriver
    MtpDriver --|> BaseMtpDriver
```

Sources: [pmca/usb/driver/generic/__init__.py:67-252]()

Key implementations include:

- `GenericUsbDriver`: Base implementation that manages endpoints and translates calls to the backend
- `MscBbbDriver`: Implements the MSC Bulk-Only Transport protocol
- `MscCbiDriver`: Implements the older MSC Command/Bulk/Interrupt protocol
- `MtpDriver`: Implements the MTP/PTP protocol for media devices

### Backend Layer

The Backend Layer provides platform-specific implementations of the USB communication:

```mermaid
classDiagram
    class BaseUsbBackend {
        +reset()
        +clearHalt(ep)
        +getId()
        +getEndpoints()
        +read(ep, length, timeout)
        +write(ep, data)
        +classInterfaceRequestOut(request, value, index, data)
        +vendorRequestOut(request, value, index, data)
    }
    
    class UsbBackend_LibUSB {
        -dev
        +reset()
        +clearHalt(ep)
        +getId()
        +getEndpoints()
        +read(ep, length, timeout)
        +write(ep, data)
        +classInterfaceRequestOut(request, value, index, data)
        +vendorRequestOut(request, value, index, data)
    }
    
    class UsbBackend_QEMU {
        -socket
        +reset()
        +clearHalt(ep)
        +getId()
        +getEndpoints()
        +read(ep, length, timeout)
        +write(ep, data)
        -_req(ep, outData, inLength, flags)
        -_setup(type, request, value, index, outData, inLength)
    }
    
    class _MscDriver_OSX {
        -dev
        +sendCommand(command)
        +sendWriteCommand(command, data)
        +sendReadCommand(command, size)
        -_send(cbd, direction, buffer)
    }
    
    BaseUsbBackend <|-- UsbBackend_LibUSB
    BaseUsbBackend <|-- UsbBackend_QEMU
    BaseMscDriver <|-- _MscDriver_OSX
```

Sources: [pmca/usb/driver/generic/libusb.py:51-99](), [pmca/usb/driver/generic/qemu.py:107-216](), [pmca/usb/driver/osx.py:164-211]()

The backend implementations include:

- `UsbBackend` (LibUSB): Cross-platform implementation using libusb
- `UsbBackend` (QEMU): Implementation for communicating with emulated devices
- `_MscDriver` (macOS): Special implementation using Sony's kernel extensions on macOS

### Context Layer

The Context Layer provides factory classes that discover and create appropriate drivers:

```mermaid
classDiagram
    class BaseUsbContext {
        +name
        +classType
        +listDevices(vendor)
        +openDevice(device)
    }
    
    class MscContext_LibUSB {
        +listDevices(vendor)
        +openDevice(device)
    }
    
    class MtpContext_LibUSB {
        +listDevices(vendor)
        +openDevice(device)
    }
    
    class VendorSpecificContext_LibUSB {
        +listDevices(vendor)
        +openDevice(device)
    }
    
    class MscContext_QEMU {
        +listDevices(vendor)
        +openDevice(device)
    }
    
    class MtpContext_QEMU {
        +listDevices(vendor)
        +openDevice(device)
    }
    
    class MscContext_OSX {
        +listDevices(vendor)
        +openDevice(device)
    }
    
    BaseUsbContext <|-- MscContext_LibUSB
    BaseUsbContext <|-- MtpContext_LibUSB
    BaseUsbContext <|-- VendorSpecificContext_LibUSB
    BaseUsbContext <|-- MscContext_QEMU
    BaseUsbContext <|-- MtpContext_QEMU
    BaseUsbContext <|-- MscContext_OSX
```

Sources: [pmca/usb/driver/generic/libusb.py:8-40](), [pmca/usb/driver/generic/qemu.py:60-96](), [pmca/usb/driver/osx.py:90-102]()

The context classes are responsible for:
- Discovering available devices from a specific vendor
- Creating appropriate driver instances for each device
- Managing the lifecycle of device connections

## Protocol Support

The architecture supports multiple USB protocols, with different implementations for each:

### Mass Storage Class (MSC)

MSC is used by cameras in their "USB mass storage" mode, appearing as a disk drive:

```mermaid
graph TD
    subgraph "MSC Protocols"
        BBB["Bulk-Only Transport (BBB)"]
        CBI["Command/Bulk/Interrupt (CBI)"]
    end
    
    subgraph "MSC Commands"
        CMD["SCSI Commands"]
        RD["Read Data"]
        WR["Write Data"]
        SEN["Request Sense"]
    end
    
    BBB --> CMD
    BBB --> RD
    BBB --> WR
    BBB --> SEN
    
    CBI --> CMD
    CBI --> RD
    CBI --> WR
```

Sources: [pmca/usb/driver/generic/__init__.py:103-191]()

The MSC implementation supports two transport protocols:
- Bulk-Only Transport (BBB): Modern standard for USB mass storage
- Command/Bulk/Interrupt (CBI): Older protocol used by some devices

### Media Transfer Protocol (MTP)

MTP is used by cameras in their "PC connection" mode, providing structured access to media files:

```mermaid
graph TD
    subgraph "MTP Operations"
        OP_CMD["Command Phase"]
        OP_DATA["Data Phase (Optional)"]
        OP_RESP["Response Phase"]
    end
    
    subgraph "PTP Packets"
        PTP_HDR["PTP Header:
        - size
        - type
        - code
        - transaction"]
        PTP_DATA["Payload Data"]
    end
    
    OP_CMD --> PTP_HDR
    OP_DATA --> PTP_HDR
    OP_DATA --> PTP_DATA
    OP_RESP --> PTP_HDR
```

Sources: [pmca/usb/driver/generic/__init__.py:194-252]()

The MTP implementation follows the Picture Transfer Protocol (PTP) standard with:
- Command packets to initiate operations
- Optional data packets for transferring data
- Response packets indicating operation completion

## Platform-Specific Implementations

### LibUSB (Cross-Platform)

The LibUSB implementation provides cross-platform support using the libusb library:

| Class | Purpose |
|-------|---------|
| `UsbBackend` | Wraps libusb device handles and provides USB communication methods |
| `MscContext` | Creates appropriate MSC driver based on the device's protocol |
| `MtpContext` | Creates MTP drivers for PTP devices |
| `VendorSpecificContext` | Creates drivers for vendor-specific (Sony) devices |

Sources: [pmca/usb/driver/generic/libusb.py]()

### macOS Implementation

The macOS implementation uses Sony's kernel extensions:

| Class | Purpose |
|-------|---------|
| `MscContext` | Discovers devices using IOKit APIs |
| `_MscDriver` | Communicates with devices through Sony's kernel extensions |
| `isMscDriverAvailable()` | Checks if the required kernel extensions are installed |

Sources: [pmca/usb/driver/osx.py]()

### QEMU Implementation

The QEMU implementation enables testing with emulated devices:

| Class | Purpose |
|-------|---------|
| `UsbBackend` | Communicates with QEMU over a TCP socket |
| `MscContext` | Creates MSC drivers for emulated devices |
| `MtpContext` | Creates MTP drivers for emulated devices |

Sources: [pmca/usb/driver/generic/qemu.py]()

## Data Flow: Commands and Responses

The following diagram illustrates how a typical operation flows through the driver architecture:

```mermaid
sequenceDiagram
    participant App as Application
    participant Ctx as Context
    participant Driver as Driver
    participant Backend as Backend
    participant Camera as Sony Camera
    
    App->>Ctx: listDevices(SONY_VENDOR_ID)
    Ctx->>Backend: discover connected devices
    Backend->>Camera: query device information
    Camera-->>Backend: device descriptors
    Backend-->>Ctx: device handles
    Ctx-->>App: list of device handles
    
    App->>Ctx: openDevice(deviceHandle)
    Ctx->>Driver: create appropriate driver
    Ctx-->>App: driver instance
    
    App->>Driver: sendCommand(command)
    Driver->>Backend: write(commandPacket)
    Backend->>Camera: USB bulk transfer
    Camera-->>Backend: response data
    Backend-->>Driver: response data
    Driver-->>App: parsed result
```

Sources: [pmca/usb/driver/generic/__init__.py](), [pmca/usb/driver/generic/libusb.py]()

## USB Device Classes and Constants

The architecture defines constants for USB device classes:

| Constant | Value | Description |
|----------|-------|-------------|
| `USB_CLASS_PTP` | 6 | Picture Transfer Protocol class (MTP) |
| `USB_CLASS_MSC` | 8 | Mass Storage Class |
| `USB_CLASS_VENDOR_SPECIFIC` | 255 | Vendor-specific class (Sony) |

Sources: [pmca/usb/driver/__init__.py:7-9]()

## Error Handling

The architecture provides consistent error handling:

| Error Type | Purpose |
|------------|---------|
| `GenericUsbException` | Base exception for USB communication errors |
| `MSC_SENSE_OK` | Constant indicating successful MSC operation |
| `MSC_SENSE_ERROR_UNKNOWN` | Constant indicating unknown MSC error |
| `parseMscSense()` | Function to parse MSC sense data for detailed error information |

Sources: [pmca/usb/driver/__init__.py:13-17](), [pmca/usb/driver/generic/__init__.py:5-6]()

## Usage Example

Here's a simplified example of how this architecture is used in practice:

1. Create a context for the desired device type:
   ```python
   with MscContext() as context:
       # List Sony devices
       devices = list(context.listDevices(SONY_VENDOR_ID))
   ```

2. Open a device and send commands:
   ```python
   if devices:
       driver = context.openDevice(devices[0])
       # Send a command to get device info
       result = driver.sendCommand(COMMAND_GET_INFO)
   ```

Sources: [pmca/usb/driver/generic/__init__.py](), [pmca/usb/driver/generic/libusb.py]()

This architecture enables the higher-level components of PMCA-RE to interact with Sony cameras through a consistent interface, regardless of the underlying USB protocol or platform.

---

# Page: Windows USB Drivers

# Windows USB Drivers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pmca/usb/driver/windows/driverless.py](pmca/usb/driver/windows/driverless.py)
- [pmca/usb/driver/windows/msc.py](pmca/usb/driver/windows/msc.py)
- [pmca/usb/driver/windows/setupapi.py](pmca/usb/driver/windows/setupapi.py)
- [pmca/usb/driver/windows/wpd.py](pmca/usb/driver/windows/wpd.py)

</details>



## Purpose and Scope

This document details the Windows-specific USB driver implementations in the Sony PMCA-RE project. These drivers enable communication with Sony cameras via USB on Windows operating systems, providing platform-specific interfaces that connect higher-level components to cameras using different USB protocols. For information about the overall USB driver architecture across platforms, see [USB Driver Architecture](#2.1).

## Windows Driver Architecture Overview

The Windows USB driver implementation in PMCA-RE provides three distinct driver types, each corresponding to a specific USB protocol that Sony cameras may use:

```mermaid
graph TD
    subgraph "Windows USB Driver Types"
        MSC["MSC Context/Driver<br>(Mass Storage Class)"]
        MTP["MTP Context/Driver<br>(Media Transfer Protocol)"]
        VS["VendorSpecific Context/Driver"]
    end

    subgraph "Windows System APIs"
        SCSI["SCSI Pass-Through API"]
        WPD["Windows Portable Device API"]
        SetupAPI["Windows SetupAPI"]
    end

    MSC --> SCSI
    MTP --> WPD
    MSC --> SetupAPI
    MTP --> SetupAPI
    VS --> SetupAPI
```

Sources: [pmca/usb/driver/windows/msc.py](), [pmca/usb/driver/windows/wpd.py](), [pmca/usb/driver/windows/setupapi.py](), [pmca/usb/driver/windows/driverless.py]()

## Driver Class Hierarchy

The Windows USB drivers follow an inheritance pattern that aligns with the abstract base classes from the general USB driver architecture:

```mermaid
classDiagram
    class BaseUsbContext {
        <<abstract>>
        listDevices(vendor)
        openDevice(device)
    }
    class BaseUsbDriver {
        <<abstract>>
    }
    class BaseMscDriver {
        <<abstract>>
        sendCommand(command)
        sendWriteCommand(command, data)
        sendReadCommand(command, size)
    }
    class BaseMtpDriver {
        <<abstract>>
        sendCommand(code, args)
        sendWriteCommand(code, args, data)
        sendReadCommand(code, args)
    }
    
    BaseUsbContext <|-- MscContext
    BaseUsbContext <|-- MtpContext
    BaseUsbContext <|-- VendorSpecificContext
    
    BaseUsbDriver <|-- UnimplementedUsbDriver
    BaseMscDriver <|-- _MscDriver
    BaseMtpDriver <|-- _MtpDriver
    
    MscContext --> _MscDriver : creates
    MtpContext --> _MtpDriver : creates
    VendorSpecificContext --> UnimplementedUsbDriver : creates
```

Sources: [pmca/usb/driver/windows/msc.py:51-59](), [pmca/usb/driver/windows/wpd.py:68-84](), [pmca/usb/driver/windows/driverless.py:5-13]()

## MSC (Mass Storage Class) Driver

### Overview

The MSC driver enables communication with Sony cameras that appear as mass storage devices (similar to USB flash drives). This implementation uses the Windows SCSI pass-through interface to send SCSI commands directly to the camera.

### Implementation Details

#### MscContext

The `MscContext` class handles device discovery and initialization:

```python
class MscContext(BaseUsbContext):
 def __init__(self):
  super(MscContext, self).__init__('Windows-MSC', USB_CLASS_MSC)

 def listDevices(self, vendor):
  return (dev for dev in _listDevices() if dev.idVendor == vendor)

 def openDevice(self, device):
  return _MscDriver(device.handle)
```

Sources: [pmca/usb/driver/windows/msc.py:51-59]()

#### MSC Device Discovery Process

```mermaid
sequenceDiagram
    participant App as "PMCA Application"
    participant MscContext
    participant ListDevices as "_listDevices()"
    participant LogicalDrives as "_listLogicalDrives()"
    participant SetupAPI as "Windows SetupAPI"
    
    App->>MscContext: listDevices(vendor)
    MscContext->>ListDevices: _listDevices()
    ListDevices->>LogicalDrives: Find all removable drives
    ListDevices->>SetupAPI: Get disk interfaces
    ListDevices->>SetupAPI: Get USB devices
    ListDevices->>SetupAPI: Match disks to USB devices
    ListDevices-->>MscContext: Return matching devices
    MscContext-->>App: Return devices with matching vendor ID
```

Sources: [pmca/usb/driver/windows/msc.py:62-92](), [pmca/usb/driver/windows/setupapi.py:94-108]()

#### SCSI Command Implementation

The `_MscDriver` class implements the `BaseMscDriver` interface using Windows SCSI pass-through:

```python
class _MscDriver(BaseMscDriver):
 def __init__(self, device):
  self.device = device

 def _sendScsiCommand(self, command, direction, data):
  # Initialize SCSI pass-through structure
  # Send command via DeviceIoControl
  # Check status and return result

 def sendCommand(self, command):
  return self._sendScsiCommand(command, SCSI_IOCTL_DATA_UNSPECIFIED, None)

 def sendWriteCommand(self, command, data):
  buffer = (c_ubyte * len(data)).from_buffer_copy(data)
  return self._sendScsiCommand(command, SCSI_IOCTL_DATA_OUT, buffer)

 def sendReadCommand(self, command, size):
  buffer = (c_ubyte * size)()
  status = self._sendScsiCommand(command, SCSI_IOCTL_DATA_IN, buffer)
  return status, bytes(bytearray(buffer))
```

Sources: [pmca/usb/driver/windows/msc.py:95-132]()

## MTP (Media Transfer Protocol) Driver

### Overview

The MTP driver is used for cameras that support the Media Transfer Protocol, which is common in digital cameras. This implementation uses the Windows Portable Device API (WPD) to communicate with the camera.

### Implementation Details

#### MtpContext

The `MtpContext` class initializes COM and provides methods for device discovery:

```python
class MtpContext(BaseUsbContext):
 def __init__(self):
  super(MtpContext, self).__init__('Windows-MTP', USB_CLASS_PTP)

 def __enter__(self):
  comtypes.CoInitialize()
  return self

 def __exit__(self, *ex):
  comtypes.CoUninitialize()

 def listDevices(self, vendor):
  return (dev for dev in _listDevices() if dev.idVendor == vendor)

 def openDevice(self, device):
  return _MtpDriver(device.handle)
```

Sources: [pmca/usb/driver/windows/wpd.py:68-83]()

#### MTP Device Discovery

The MTP driver discovers devices using the Windows Portable Device Manager API:

```python
def _listDevices():
 """Lists all detected MTP devices"""
 # Create a device manager object
 pdm = CreateObject(PortableDeviceManager)

 length = c_ulong(0)
 pdm.GetDevices(POINTER(c_wchar_p)(), pointer(length))
 devices = (c_wchar_p * length.value)()
 pdm.GetDevices(devices, pointer(length))

 for id in devices:
  idVendor, idProduct = parseDeviceId(id)
  yield UsbDeviceHandle(id, idVendor, idProduct)
```

Sources: [pmca/usb/driver/windows/wpd.py:86-98]()

#### MTP Command Implementation

The `_MtpDriver` class implements the MTP protocol commands using the Windows Portable Device API:

```mermaid
sequenceDiagram
    participant App as "PMCA Application"
    participant MtpDriver as "_MtpDriver"
    participant WPD as "Windows Portable Device API"
    participant Camera as "Sony Camera"
    
    App->>MtpDriver: sendCommand(code, args)
    MtpDriver->>MtpDriver: _initInitialCommand()
    MtpDriver->>WPD: SendCommand()
    WPD->>Camera: MTP Command
    Camera-->>WPD: Response
    WPD-->>MtpDriver: Result
    MtpDriver->>MtpDriver: _getResponse()
    MtpDriver-->>App: Response code
```

Sources: [pmca/usb/driver/windows/wpd.py:100-182]()

The `_MtpDriver` class has three main methods for sending MTP commands:

1. `sendCommand` - For commands without data phases
2. `sendWriteCommand` - For commands with data to send to the camera
3. `sendReadCommand` - For commands with data to read from the camera

Each method prepares the appropriate command parameters, sends them to the device via the Windows Portable Device API, and processes the results.

## Vendor-Specific USB Driver

### Overview

The vendor-specific driver is included for cameras using proprietary USB interfaces. The current implementation is minimal and serves as a placeholder for future expansion.

### Implementation Details

```python
class VendorSpecificContext(BaseUsbContext):
 def __init__(self):
  super(VendorSpecificContext, self).__init__('Windows-vendor-specific', USB_CLASS_VENDOR_SPECIFIC)

 def listDevices(self, vendor):
  return (dev for dev in _listDevices() if dev.idVendor == vendor)

 def openDevice(self, device):
  return UnimplementedUsbDriver()
```

Sources: [pmca/usb/driver/windows/driverless.py:5-13]()

The `UnimplementedUsbDriver` class is an empty implementation of the `BaseUsbDriver` interface. This driver only discovers devices and doesn't provide communication capabilities.

## Common Functionality

### Windows SetupAPI Integration

All Windows USB drivers use the Windows SetupAPI for device discovery. The `setupapi.py` module provides wrappers for these functions:

| Function | Purpose |
|----------|---------|
| `listDeviceClass()` | Enumerate devices of a specific class (USB, Disk, etc.) |
| `listDeviceChildren()` | List child devices of a specific device |
| `_getDeviceProperty()` | Get device properties from the registry |
| `_listDeviceInterfaces()` | List interfaces provided by a device |

Sources: [pmca/usb/driver/windows/setupapi.py:94-115]()

### Device Identification

USB devices are identified by their vendor ID (VID) and product ID (PID). The `parseDeviceId` function (imported from a common module) extracts these IDs from device paths or hardware IDs, which typically follow a pattern like `VID_xxxx&PID_yyyy` where `xxxx` is the vendor ID and `yyyy` is the product ID in hexadecimal.

## Integration with Higher-Level Components

The Windows USB drivers are automatically selected by the higher-level components of the PMCA-RE system based on how the camera presents itself to Windows:

- If the camera appears as a mass storage device, the MSC driver is used
- If the camera appears as an MTP device, the MTP driver is used
- If neither applies, the vendor-specific driver is attempted

This selection happens transparently to the user, ensuring compatibility across different camera models and connection modes.

## Platform-Specific Considerations

### Windows-Specific Dependencies

The Windows USB drivers have dependencies on several Windows-specific components:

1. **SetupAPI** - Used for device enumeration and discovery
2. **Windows Portable Device API** - Used for MTP communication
3. **Windows SCSI Pass-Through API** - Used for MSC communication
4. **COM/DCOM** - Used for component interactions in the MTP driver

### SCSI Pass-Through Structures

The MSC driver relies on the `SCSI_PASS_THROUGH_DIRECT` structure to send commands directly to the device:

```python
class SCSI_PASS_THROUGH_DIRECT(Structure):
 _fields_ = [
  ('Length', c_ushort),
  ('ScsiStatus', c_ubyte),
  # Additional fields...
  ('Cdb', c_ubyte * 16),
 ]
```

Sources: [pmca/usb/driver/windows/msc.py:19-34]()

These structures allow raw SCSI commands to be sent to mass storage devices, bypassing the file system layer.

---

# Page: App Installation

# App Installation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pmca/commands/usb.py](pmca/commands/usb.py)
- [pmca/installer/__init__.py](pmca/installer/__init__.py)
- [pmca/marketserver/server.py](pmca/marketserver/server.py)
- [pmca/util/http.py](pmca/util/http.py)

</details>



This page documents the app installation system in the Sony PMCA-RE project, explaining how custom applications are installed on compatible Sony cameras. The system enables users to install both pre-built apps from a repository and custom-developed APK files. For information about the app packaging formats and how to create custom apps, see [App Packaging](#3.2).

## Overview of App Installation

The app installation system in Sony PMCA-RE provides a bridge between the camera and application sources. It handles switching the camera to installation mode, serving the application package, and monitoring the installation process. The system mimics Sony's official app store infrastructure but allows users to install custom applications.

```mermaid
flowchart TD
    subgraph "User Interface"
        CLI["pmca-console.py install command"]
        GUI["pmca-gui.py install interface"]
    end
    
    subgraph "App Sources"
        LOCAL["Local APK file"]
        REMOTE["GitHub App Repository"]
    end
    
    subgraph "Installation System"
        SERVER["LocalMarketServer"]
        PROTO["Installation Protocol Handler"]
        COMM["Camera Communication"]
    end
    
    subgraph "Camera"
        MODE["App Install Mode"]
        INSTALLER["On-camera App Installer"]
    end
    
    CLI --> COMM
    GUI --> COMM
    LOCAL --> SERVER
    REMOTE --> SERVER
    COMM --> MODE
    SERVER --> INSTALLER
    PROTO --> SERVER
    PROTO --> COMM
```

Sources: [pmca/commands/usb.py:47-85](), [pmca/commands/usb.py:275-304](), [pmca/marketserver/server.py:40-95]()

## Installation Process

The app installation process involves several steps to prepare the camera, serve the application, and monitor the installation:

```mermaid
sequenceDiagram
    participant User
    participant PC as "PMCA-RE Tool"
    participant Server as "Local HTTPS Server"
    participant Camera
    
    User->>PC: Select app to install
    PC->>Camera: Check camera mode
    alt Camera not in app install mode
        PC->>Camera: Switch to app install mode
        Camera->>Camera: Restart in app install mode
        Camera->>PC: Reconnect in new mode
    end
    PC->>Server: Start local HTTPS server
    PC->>Server: Provide APK to serve
    PC->>Camera: Send XPD file
    Camera->>Server: Request app package (SPK)
    Server->>Camera: Send SPK file
    Camera->>Camera: Install application
    Camera->>PC: Send progress updates
    Camera->>PC: Send completion status
    PC->>Server: Shutdown server
    PC->>User: Display result
```

Sources: [pmca/commands/usb.py:275-304](), [pmca/installer/__init__.py:46-108]()

### Detailed Process Steps

1. **Initialization**:
   - The system identifies the connected camera and verifies it's in the correct mode
   - If needed, the camera is switched to app installation mode

2. **Server Setup**:
   - A local HTTPS server (`LocalMarketServer`) is started to communicate with the camera
   - The APK is prepared to be served to the camera as an SPK package

3. **Installation**:
   - An XPD file is sent to the camera with installation parameters
   - The camera connects to the local server and downloads the app
   - The installation progress is reported back to the PC
   - After completion, the camera sends a result status

4. **Completion**:
   - The server is shut down
   - The installation result is displayed to the user

Sources: [pmca/commands/usb.py:47-85](), [pmca/marketserver/server.py:81-95](), [pmca/installer/__init__.py:46-108]()

## Key Components

### App Repository Interface

The app repository system provides access to pre-built applications hosted on GitHub.

| Component | Description |
|-----------|-------------|
| `GithubApi` | Interfaces with GitHub to retrieve app metadata |
| `AppStore` | Provides a catalog of available applications |
| `listApps()` | Retrieves the list of apps from the repository |
| `appSelectionCommand()` | Interactive UI for app selection |

Sources: [pmca/commands/usb.py:35-44](), [pmca/commands/usb.py:307-316]()

### Local Market Server

The `LocalMarketServer` is a critical component that acts as an HTTPS server to provide the application package to the camera.

```mermaid
classDiagram
    class LocalMarketServer {
        +url: string
        +apk: bytes
        +result: dict
        +certChain: X509CertChain
        +privateKey: privateKey
        +setApk(apkData)
        +getXpd()
        +getResult()
        +handlePost(handler, body)
        +handleGet(handler)
        +startup()
    }
    
    class ServerContext {
        +__enter__()
        +__exit__(type, value, traceback)
    }
    
    ServerContext --> LocalMarketServer : manages
```

Key functionalities of the server:
- Secure communication using HTTPS with a self-signed certificate
- Serving the app package (SPK) to the camera
- Processing installation status reports from the camera
- Capturing the final installation result

Sources: [pmca/marketserver/server.py:40-108]()

### Installation Protocol

The installation protocol manages the communication between the PC and camera during the installation process.

```mermaid
classDiagram
    class install {
        +dev: SonyAppInstallCamera
        +host: string
        +port: int
        +xpdData: bytes
        +statusFunc: function
    }
    
    class Status {
        +code: int
        +message: string
        +percent: int
        +totalSize: int
    }
    
    class Result {
        +code: int
        +message: string
    }
    
    install --> Status : reports
    install --> Result : returns
```

The protocol handles:
- Establishing communication with the camera
- Managing socket connections for data transfer
- Processing status updates during installation
- Handling completion and error messages

Sources: [pmca/installer/__init__.py:11-15](), [pmca/installer/__init__.py:46-108]()

### Camera Communication

The system interacts with the camera through USB connections, supporting different camera modes:

| Camera Mode | Handler Class | Description |
|-------------|---------------|-------------|
| Normal Mode | `SonyExtCmdCamera` | Standard mode with extended commands |
| App Install Mode | `SonyAppInstallCamera` | Dedicated mode for app installation |
| MSC Mode | `SonyMscExtCmdDevice` | Mass Storage Class mode |
| MTP Mode | `SonyMtpAppInstallDevice` | Media Transfer Protocol mode |

The system can detect the camera's current mode and switch it to app installation mode when needed.

Sources: [pmca/commands/usb.py:175-217](), [pmca/commands/usb.py:275-304]()

## Using the App Installation Feature

### Command Line Interface

The app installation can be initiated through the command-line interface:

```
python pmca-console.py install [--driver DRIVER] [--apk APK_FILE] [--package APP_PACKAGE] [--output OUTPUT_FILE]
```

Parameters:
- `--driver`: USB driver to use (native, libusb, or qemu)
- `--apk`: Local APK file to install
- `--package`: App package name from repository
- `--output`: File to save installation result

If neither `--apk` nor `--package` is specified, an interactive app selection prompt is displayed.

Sources: [pmca/commands/usb.py:275-304](), [pmca/commands/usb.py:307-316]()

### Usage Examples

#### Installing an app from the repository:
```
python pmca-console.py install --package com.example.app
```

#### Installing a local APK file:
```
python pmca-console.py install --apk myapp.apk
```

#### Saving installation result to a file:
```
python pmca-console.py install --package com.example.app --output result.json
```

## App Installation Flow in Code

The app installation process is primarily implemented in the `installCommand()` and `installApp()` functions:

1. `installCommand()` [pmca/commands/usb.py:275-304]():
   - Initializes the USB driver
   - Gets the connected device
   - Switches camera to app install mode if necessary
   - Calls `installApp()` with the selected app

2. `installApp()` [pmca/commands/usb.py:47-85]():
   - Starts a local HTTPS server
   - Prepares the app data (downloads if needed)
   - Checks APK compatibility
   - Initiates the installation through the `install()` function
   - Returns installation result

3. `install()` [pmca/installer/__init__.py:46-108]():
   - Manages communication between PC and camera
   - Handles progress updates
   - Returns final installation status

Sources: [pmca/commands/usb.py:47-85](), [pmca/commands/usb.py:275-304](), [pmca/installer/__init__.py:46-108]()

## Troubleshooting

### Common Issues

| Issue | Possible Cause | Solution |
|-------|----------------|----------|
| Camera not detected | Camera in wrong mode | Switch camera to MTP or mass storage mode |
| Installation fails | Incompatible APK | Verify APK is built for Android API level 10 |
| Cannot switch to app install mode | Camera doesn't support apps | Check camera compatibility list |
| Installation timeout | Connection issues | Ensure camera is properly connected and try again |
| "Invalid package" error | Corrupted APK file | Verify the APK file is valid |

### Checking App Compatibility

The system checks the compatibility of APK files before installation:

- Verifies the minimum SDK version (should be ≤ 10)
- Checks the APK certificate
- Validates the package structure

If an APK file might be incompatible, a warning is displayed but installation can still proceed.

Sources: [pmca/commands/usb.py:88-110]()

---

# Page: App Store System

# App Store System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pmca/appstore/__init__.py](pmca/appstore/__init__.py)
- [pmca/appstore/github.py](pmca/appstore/github.py)
- [pmca/commands/market.py](pmca/commands/market.py)
- [pmca/marketclient/__init__.py](pmca/marketclient/__init__.py)
- [pmca/marketclient/constants.py](pmca/marketclient/constants.py)
- [pmca/marketserver/constants.py](pmca/marketserver/constants.py)

</details>



## Purpose and Scope

This document describes the App Store System within the Sony PMCA-RE project, which provides functionality for discovering, downloading, and managing applications for compatible Sony cameras. This system consists of two primary components: 
1. A custom app repository interface that connects to GitHub-hosted applications
2. A client for Sony's official PlayMemories Camera Apps store

This page focuses on the architecture and implementation of these app store components. For information about app packaging formats and conversion processes, see [App Packaging](#3.2).

## System Architecture Overview

The App Store System is designed to support multiple app sources while providing a unified interface for discovering and downloading applications.

```mermaid
graph TD
    subgraph "Application Sources"
        Sony["Sony PlayMemories Store"]
        GitHub["GitHub App Repository"]
    end

    subgraph "App Store System"
        AppStore["AppStore Class"]
        MarketClient["Market Client"]
        
        subgraph "GitHub Components"
            GithubApi["GitHub API Client"]
            App["App Class"]
            Release["Release Class"]
        end
        
        subgraph "Market Components"
            GetDevices["getDevices()"]
            GetApps["getApps()"]
            Download["download()"]
            DownloadXpd["downloadXpd()"]
            DownloadSpk["downloadSpk()"]
        end
    end
    
    subgraph "User Interface"
        CLI["Command Line Interface"]
        GUI["Graphical Interface"]
    end
    
    CLI --> MarketClient
    CLI --> AppStore
    GUI --> MarketClient
    GUI --> AppStore
    
    AppStore --> GithubApi
    GithubApi --> GitHub
    App --> GithubApi
    App --> Release
    
    MarketClient --> GetDevices
    MarketClient --> GetApps
    MarketClient --> Download
    Download --> DownloadXpd
    Download --> DownloadSpk
    GetDevices --> Sony
    GetApps --> Sony
    DownloadXpd --> Sony
    DownloadSpk --> Sony
```

Sources: [pmca/appstore/__init__.py:1-91](), [pmca/appstore/github.py:1-20](), [pmca/marketclient/__init__.py:1-80]()

## Custom App Repository Interface

The custom app repository interface enables users to access applications hosted on GitHub repositories. It's designed to be extensible, with GitHub being the primary supported platform.

### Core Components

```mermaid
classDiagram
    class AppStore {
        -repo
        -branch
        -filename
        +apps(property)
        -_loadApps()
        -_createAppInstance()
    }
    
    class App {
        -repo
        -dict
        +package
        +author
        +name
        +desc
        +homepage
        +release(property)
        -_loadRelease()
        -_findGithubAsset()
        -_createReleaseInstance()
    }
    
    class Release {
        -package
        -dict
        +version
        +date
        +desc
        +url
        +asset(property)
        -_loadAsset()
    }
    
    class GithubApi {
        -apiBase
        -rawBase
        -user
        -repo
        +request()
        +getFile()
        +getReleases()
    }
    
    AppStore --> App : creates
    App --> Release : creates
    App --> GithubApi : uses
    Release ..> "HTTP Client" : downloads
```

Sources: [pmca/appstore/__init__.py:1-91](), [pmca/appstore/github.py:1-20]()

### App Store Data Flow

The custom app repository system uses a YAML file to define available applications and their metadata. The process for retrieving app information and binaries is as follows:

1. An `AppStore` instance is initialized with a repository, branch, and filename
2. When the `apps` property is accessed:
   - The repository's YAML file is loaded via the GitHub API
   - Each app definition is converted to an `App` instance
   - Apps are stored in an ordered dictionary keyed by package name
3. When an app's `release` property is accessed:
   - Release information is loaded based on the app's configuration
   - GitHub releases are queried if the app uses GitHub as its release source
   - A `Release` instance is created with version, date, and URL information
4. When a release's `asset` property is accessed:
   - The APK file is downloaded from the specified URL

Sources: [pmca/appstore/__init__.py:8-91](), [pmca/appstore/github.py:4-20]()

### App Repository Structure

The app repository is structured around a YAML file that contains metadata for all available applications. Each application entry includes:

- `package`: The Android package identifier
- `name`: Human-readable app name
- `author`: App developer name
- `desc`: Description of the app
- `homepage`: URL to the app's homepage
- `release`: Information about app releases

Release information can be structured in several ways:
1. Direct link: Specifying `version` and `url` directly
2. GitHub: Specifying `type: github`, `user`, and `repo` to fetch from GitHub releases
3. YAML file: Specifying `type: yaml` and `url` pointing to a YAML file containing release information

Sources: [pmca/appstore/__init__.py:22-64]()

## Sony PlayMemories Store Client

The Market Client provides an interface to Sony's official PlayMemories Camera Apps store, allowing users to list compatible apps and download them.

### Key Components and Methods

```mermaid
classDiagram
    class MarketClient {
        +download(portalid, deviceid, appid)
        +getDevices(portalid)
        +getApps(devicename)
        +downloadXpd(portalid, deviceid, appid)
        +parseXpd(data)
        +downloadSpk(url)
    }
    
    class MarketDevice {
        +deviceid
        +name
        +serial
    }
    
    class MarketApp {
        +id
        +name
        +img
        +price
        +date
    }
    
    class Constants {
        +baseUrl
        +cameraUserAgent
        +localeUs
        +downloadAuthUser
        +downloadAuthPassword
    }
    
    MarketClient --> MarketDevice : returns
    MarketClient --> MarketApp : returns
    MarketClient --> Constants : uses
```

Sources: [pmca/marketclient/__init__.py:1-80](), [pmca/marketclient/constants.py:1-8]()

### App Download Process

The process for downloading an app from Sony's store involves multiple steps:

1. **Device Listing**: Retrieve a list of registered devices using `getDevices(portalid)`
   - Returns `MarketDevice` objects with device ID, name, and serial number
   - Uses authentication cookies to access the user's account

2. **App Discovery**: For each device, get compatible apps using `getApps(devicename)`
   - Returns `MarketApp` objects with app ID, name, image URL, price, and release date
   - Filters can be applied to show only free apps or apps for specific devices

3. **Download Process**:
   - Call `download(portalid, deviceid, appid)` with the chosen device and app
   - This retrieves an XPD configuration file using `downloadXpd()`
   - The XPD file is parsed to extract the SPK file URL with `parseXpd()`
   - The SPK package is downloaded using `downloadSpk()`
   - The SPK is returned as a tuple: `(filename, binary_data)`

4. **Extraction**: The SPK file can be parsed to extract the contained APK file

```mermaid
sequenceDiagram
    participant User
    participant Client as "Market Client"
    participant Sony as "Sony Store"
    
    User->>Client: Request devices
    Client->>Sony: GET dialog.php?case=mycamera
    Sony-->>Client: JSON response with devices
    Client-->>User: List of MarketDevice objects
    
    User->>Client: Request apps for device
    Client->>Sony: GET api_all_contents.php
    Sony-->>Client: JSON response with apps
    Client-->>User: List of MarketApp objects
    
    User->>Client: Select app to download
    Client->>Sony: GET wifixpwd.php (XPD file)
    Sony-->>Client: XPD file content
    Client->>Client: Parse XPD file
    Client->>Sony: GET SPK URL with auth
    Sony-->>Client: SPK file content
    Client-->>User: SPK file
```

Sources: [pmca/marketclient/__init__.py:15-79](), [pmca/commands/market.py:7-38]()

### Authentication and Request Format

The Market Client uses several techniques to authenticate with Sony's servers:

1. **Cookies**: Uses `portalid`, `deviceid`, and `localeid` cookies for authentication
2. **User Agent**: Uses a camera-specific user agent string for some requests
3. **Basic Authentication**: Uses hardcoded credentials for downloading SPK files

Communication with the server is handled through standard HTTP requests, with responses typically in JSON format, except for binary files (XPD and SPK).

Sources: [pmca/marketclient/__init__.py:25-79](), [pmca/marketclient/constants.py:1-8]()

## Integration with Command Line Interface

The Market Client is integrated with the command-line interface through the `marketCommand` function, which provides an interactive flow for browsing and downloading apps:

1. List registered devices by calling `getDevices()`
2. For each device, list compatible apps using `getApps()`
3. Allow the user to select an app by number
4. Download the selected app using `download()`
5. Extract the APK from the SPK and save it to a file

This command-line interface makes it easy to browse and download apps from Sony's store without using the official app.

Sources: [pmca/commands/market.py:7-38]()

## Additional Notes

- The system supports both free and paid apps, but only free apps can be downloaded through the command-line interface
- Authentication with Sony's store requires a valid portal ID, which is typically obtained through the login process
- The custom app repository system can be extended to support other sources beyond GitHub
- The Market Client mimics the behavior of Sony's official app, including handling authentication and session management

---

# Page: App Packaging

# App Packaging

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pmca/marketserver/__init__.py](pmca/marketserver/__init__.py)
- [pmca/spk/constants.py](pmca/spk/constants.py)
- [pmca/spk/util.py](pmca/spk/util.py)
- [pmca/xpd/constants.py](pmca/xpd/constants.py)

</details>



This document describes the app packaging components in the Sony PMCA-RE project, which handle different package formats (APK, SPK, XPD) and the conversion between them. For information about how apps are retrieved and managed, see [App Store System](#3.1).

## Overview

Sony cameras that support the PlayMemories Camera Apps platform use specific package formats for app distribution and installation. The app packaging system in PMCA-RE implements the necessary tools to handle these formats, enabling custom app installation on compatible Sony cameras.

### Package Format Relationship

```mermaid
graph TD
    APK["APK (Android Package)"] --> |"Packaging Process"| SPK["SPK (Sony Package)<br>.1.spk"]
    SPK --> |"Installation Process"| Camera["Sony Camera"]
    XPD["XPD Configuration<br>DrmTCD Section"] --> |"Directs Download"| Camera
```

Sources: [pmca/spk/constants.py](), [pmca/xpd/constants.py]()

## Package Formats

| Format | File Extension | MIME Type | Purpose | Key Constants |
|--------|---------------|-----------|---------|--------------|
| APK | .apk | application/vnd.android.package-archive | Standard Android application | N/A |
| SPK | .1.spk | application/vnd.sony.spk.package-archive | Sony's camera app format | blockSize: 0x100000<br>paddingSize: 16 |
| XPD | N/A | application/x-psn-dstartup2 | Installation configuration | sectionName: DrmTCD |

Sources: [pmca/spk/constants.py:1-4](), [pmca/xpd/constants.py:1-2]()

### SPK Format

SPK (Sony Package) is Sony's proprietary format for camera applications. The format is defined in `pmca/spk/constants.py` with the following characteristics:

- File extension: `.1.spk`
- MIME type: `application/vnd.sony.spk.package-archive`
- Block size: 0x100000 (1MB)
- Padding size: 16 bytes (for AES encryption)

The SPK format uses a combination of RSA and AES encryption:
- RSA is used to encrypt an AES key
- The AES key is then used to encrypt the actual package content
- The RSA parameters (modulus and exponent) are extracted from Sony's official app installer

```mermaid
graph TD
    subgraph "SPK Package Structure"
        Header["Header"]
        EncryptedKey["Encrypted AES Key<br>(RSA encrypted)"]
        DataBlock1["Encrypted Data Block 1<br>(1MB, AES encrypted)"]
        DataBlock2["Encrypted Data Block 2<br>(1MB, AES encrypted)"]
        DataBlockN["Encrypted Data Block N<br>(1MB, AES encrypted)"]
        Padding["PKCS#7 Padding<br>(16 bytes)"]
    end
    
    Header --> EncryptedKey
    EncryptedKey --> DataBlock1
    DataBlock1 --> DataBlock2
    DataBlock2 --> Dots["..."]
    Dots --> DataBlockN
    DataBlockN --> Padding
```

Sources: [pmca/spk/constants.py:1-14](), [pmca/spk/util.py:4-15]()

### XPD Format

XPD files are used during the installation process to direct the camera to the proper download location. The format is defined in `pmca/xpd/constants.py`:

- MIME type: `application/x-psn-dstartup2`
- Section name: `DrmTCD`

XPD files contain three key elements:
- TCD (Target Content Descriptor): URL to download the app
- TKN (Token): Correlation ID for the session
- CIC (Checksum): Verification hash of the URL

```mermaid
graph TD
    subgraph "XPD File Structure"
        Root["XPD Root"]
        TCD["TCD Field<br>(Target URL)"]
        TKN["TKN Field<br>(Correlation ID)"]
        CIC["CIC Field<br>(Checksum)"]
    end
    
    Root --> TCD
    Root --> TKN
    Root --> CIC
```

Sources: [pmca/xpd/constants.py:1-5](), [pmca/marketserver/__init__.py:41-47]()

## Packaging Process

The packaging process converts a standard Android APK into Sony's SPK format and generates the necessary XPD configuration for installation.

```mermaid
sequenceDiagram
    participant APK as "Android APK"
    participant Packager as "SPK Packager"
    participant SPK as "Sony SPK"
    participant MarketServer as "Market Server<br>(getXpdResponse, getJsonInstallResponse)"
    participant Camera as "Sony Camera"
    
    APK->>Packager: Input APK file
    Packager->>Packager: Generate AES key
    Packager->>Packager: Encrypt AES key with RSA (rsaModulus, rsaExponent)
    Packager->>Packager: Split APK into blocks (blockSize: 0x100000)
    Packager->>Packager: Encrypt blocks with AES
    Packager->>Packager: Apply PKCS#7 padding (paddingSize: 16)
    Packager->>SPK: Output .1.spk package
    
    Camera->>MarketServer: POST device data (parsePostData)
    MarketServer->>MarketServer: Generate XPD with getXpdResponse
    MarketServer->>Camera: Send XPD response
    Camera->>MarketServer: Follow URL in XPD (TCD field)
    MarketServer->>MarketServer: Create JSON with getJsonInstallResponse
    MarketServer->>Camera: Send JSON install command
    Camera->>MarketServer: Download SPK
    Camera->>Camera: Decrypt and install
```

Sources: [pmca/marketserver/__init__.py:8-62](), [pmca/spk/constants.py:1-14](), [pmca/spk/util.py:4-15]()

## Key Components

### SPK Encryption

The SPK encryption process uses constants and parameters defined in `pmca/spk/constants.py`:

1. RSA encryption with:
   - Modulus: A large prime number specified in the constants file (line 7)
   - Exponent: `65537`

2. AES encryption for package data:
   - Block size: 0x100000 (1MB)
   - Padding: PKCS#7 with 16-byte alignment (implemented in `pad` function)
   - Sample key available for testing (from an official Sony app)

The utility functions in `pmca/spk/util.py` support this process:
- `pad(data, size)`: Applies PKCS#7 padding
- `unpad(data)`: Removes PKCS#7 padding
- `chunk(data, size)`: Splits data into chunks for encryption

Sources: [pmca/spk/constants.py:6-14](), [pmca/spk/util.py:4-15]()

### XPD Generation

XPD files are generated by the `getXpdResponse` function in `pmca/marketserver/__init__.py`:

```
def getXpdResponse(correlation, url):
 """Creates an xpd file which points the camera to the supplied portal url"""
 return xpd.dump({
  'TCD': url,
  'TKN': correlation,
  'CIC': xpd.calculateChecksum(url.encode('latin1'))
 })
```

This function creates an XPD file with:
- TCD: The URL where the camera should request the app
- TKN: A correlation ID for tracking the session
- CIC: A checksum of the URL for verification

The generated XPD is sent to the camera, which then follows the URL to continue the installation process.

Sources: [pmca/marketserver/__init__.py:41-47]()

### Installation Command Generation

When the camera follows the URL specified in the XPD file, the server responds with a JSON installation command generated by `getJsonInstallResponse`:

```
def getJsonInstallResponse(appName, spkUrl):
 """Creates the response that has to be returned by the portal url to install the given app"""
 return json.dumps({"actions": [{
  "command": "dlandinstall",
  "args": spkUrl,
  "attrs": [{
   "attrname": "appname",
   "attrvalue": appName,
  }],
 }]}).encode('latin1')
```

This JSON command tells the camera to:
1. Download the SPK package from the specified URL
2. Install the app with the given name

If no more actions are needed, the server can respond with an empty actions list using `getJsonResponse`.

Sources: [pmca/marketserver/__init__.py:49-62]()

## Code Architecture

The following diagram shows how the app packaging components are structured within the codebase:

```mermaid
graph TD
    subgraph "App Packaging System"
        SPKConstants["SPK Constants<br>(pmca.spk.constants)"]
        XPDConstants["XPD Constants<br>(pmca.xpd.constants)"]
        SPKUtil["SPK Utilities<br>(pmca.spk.util)"]
    end
    
    subgraph "Market Server System"
        MarketServer["Market Server<br>(pmca.marketserver)"]
        parsePostData["parsePostData()"]
        getXpdResponse["getXpdResponse()"]
        getJsonInstallResponse["getJsonInstallResponse()"]
        getJsonResponse["getJsonResponse()"]
    end
    
    subgraph "App Store System"
        AppRepo["App Repository"]
    end
    
    subgraph "USB Communication System"
        USBComm["USB Communication"]
    end
    
    AppRepo --> MarketServer
    SPKConstants --> MarketServer
    XPDConstants --> MarketServer
    SPKUtil --> MarketServer
    MarketServer --> parsePostData
    MarketServer --> getXpdResponse
    MarketServer --> getJsonInstallResponse
    MarketServer --> getJsonResponse
    MarketServer --> USBComm
    USBComm --> Camera["Sony Camera"]
```

Sources: [pmca/marketserver/__init__.py:1-6]()

## Data Flow During App Installation

```mermaid
flowchart TD
    subgraph "Camera"
        CameraSoftware["Camera Software"]
    end
    
    subgraph "PMCA-RE"
        MarketServer["MarketServer"]
        ServerFunctions["Server Functions<br>parsePostData()<br>getXpdResponse()<br>getJsonInstallResponse()"]
        SPKUtilities["SPK Utilities<br>pad()<br>unpad()<br>chunk()"]
    end
    
    subgraph "App Files"
        APKPackage["APK Package"]
        SPKPackage["SPK Package<br>(.1.spk)"]
        XPDFile["XPD Configuration"]
    end
    
    CameraSoftware -->|"1. POST device data"| MarketServer
    MarketServer -->|"2. Process with"| ServerFunctions
    ServerFunctions -->|"3. Generate"| XPDFile
    XPDFile -->|"4. Send to"| CameraSoftware
    CameraSoftware -->|"5. Request URL in TCD"| MarketServer
    APKPackage -->|"6. Package with"| SPKUtilities
    SPKUtilities -->|"7. Create"| SPKPackage
    MarketServer -->|"8. Send install command with URL to"| CameraSoftware
    CameraSoftware -->|"9. Download"| SPKPackage
    SPKPackage -->|"10. Install on"| CameraSoftware
```

Sources: [pmca/marketserver/__init__.py:8-62](), [pmca/spk/util.py:4-15]()

---

# Page: Firmware Update System

# Firmware Update System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pmca/commands/usb.py](pmca/commands/usb.py)
- [updatershell/Makefile](updatershell/Makefile)
- [updatershell/updaterbody.cpp](updatershell/updaterbody.cpp)

</details>



## Purpose and Scope

The Firmware Update System provides mechanisms for interacting with Sony cameras in firmware update mode. This system enables both standard firmware updates and an advanced "updater shell" that grants enhanced access to the camera's internal systems. This document covers the firmware updating process, how custom firmware packages (FDAT files) are structured and managed, and how the updater shell is implemented and used.

For information about USB communication protocols used during firmware updates, see [USB Communication System](#2). For shell command execution details, see [USB Shell System](#4.2).

## System Architecture

The Firmware Update System consists of several interconnected components that facilitate firmware updates and provide shell access to the camera.

```mermaid
flowchart TD
    subgraph "Host Computer"
        UsbCommands["usb.py Commands"]
        FdatManager["FDAT Manager"]
        UpdaterProcess["Firmware Update Process"]
    end

    subgraph "Camera"
        NormalMode["Normal Mode"]
        UpdaterMode["Updater Mode"] 
        UpdaterShell["Updater Shell"]
        LibUpdaterBody["libupdaterbody.so"]
    end

    UsbCommands --> FdatManager
    UsbCommands --> UpdaterProcess
    
    UpdaterProcess --> NormalMode
    NormalMode --> UpdaterMode
    UpdaterMode --> UpdaterShell
    UpdaterShell --> LibUpdaterBody
    
    FdatManager --> UpdaterProcess
```

Sources: [pmca/commands/usb.py:341-423](), [updatershell/updaterbody.cpp:1-36]()

### Key Components

The Firmware Update System consists of the following primary components:

1. **Firmware Update Command Interface**: Python functions in `usb.py` that handle user commands to initiate firmware updates.
2. **FDAT Management**: Functions to locate and load appropriate firmware data files (FDAT) for specific camera models.
3. **Updater Shell**: A mechanism for interacting with the camera while it's in firmware update mode.
4. **UpdaterBodyImpl**: C++ implementation of the updater body that runs on the camera.

```mermaid
classDiagram
    class SonyUpdaterCamera {
        +init()
        +checkGuard(file, size)
        +getFirmwareVersion()
        +switchMode()
        +writeFirmware(file, size, complete)
        +complete()
    }
    
    class UpdaterBody {
        <<interface>>
        +Execute(buffer, interface)
    }
    
    class UpdaterBodyImpl {
        +Execute(buffer, interface)
    }
    
    UpdaterBody <|-- UpdaterBodyImpl
    
    class FirmwareUpdateProcess {
        +firmwareUpdateCommand(file, driverName)
        +firmwareUpdateCommandInternal(driver, device, file, offset, size, complete)
        +updaterShellCommand(model, fdatFile, driverName, complete)
    }
    
    FirmwareUpdateProcess --> SonyUpdaterCamera : uses
```

Sources: [pmca/commands/usb.py:341-423](), [updatershell/updaterbody.cpp:14-36]()

## Firmware Update Process

The firmware update process involves several distinct phases, from selecting the appropriate firmware package to writing it to the camera and completing the update.

### Update Workflow

1. **Firmware Selection**: The system either uses a provided firmware file or selects an appropriate pre-packaged FDAT file.
2. **Initialization**: The camera is initialized for firmware update.
3. **Mode Switching**: If necessary, the camera is switched to updater mode.
4. **Firmware Writing**: The firmware package is written to the camera.
5. **Completion**: The update is finalized.

```mermaid
sequenceDiagram
    participant User
    participant CMD as "usb.py Commands"
    participant Camera as "SonyUpdaterCamera"
    participant UMode as "Camera Updater Mode"
    
    User->>CMD: firmwareUpdateCommand(file)
    CMD->>CMD: Read DAT file
    CMD->>Camera: init()
    CMD->>Camera: checkGuard(file, size)
    CMD->>Camera: getFirmwareVersion()
    
    alt Camera not in updater mode
        CMD->>Camera: switchMode()
        Camera->>UMode: Switch to updater mode
        Note over Camera,UMode: Camera disconnects and reconnects
        CMD->>UMode: Wait for camera to reconnect
        CMD->>UMode: Restart update process
    else Camera already in updater mode
        CMD->>UMode: writeFirmware(file, size)
        CMD->>UMode: complete()
    end
    
    CMD->>User: "Done"
```

Sources: [pmca/commands/usb.py:341-347](), [pmca/commands/usb.py:380-423]()

### Command Implementation

The core firmware update functionality is implemented in `firmwareUpdateCommandInternal()`. This function:

1. Verifies if the camera is in the correct mode
2. Initializes the update process
3. Checks firmware compatibility
4. Switches to updater mode if necessary
5. Writes the firmware
6. Completes the update

The function handles mode transitions by waiting for the camera to switch modes, which involves the camera disconnecting and reconnecting in a different USB mode.

Sources: [pmca/commands/usb.py:380-423]()

## FDAT Generation and Management

FDAT (Firmware DAT) files are the firmware packages used to update Sony cameras. The system includes a collection of pre-packaged FDAT files for different camera models.

### FDAT File Structure

FDAT files consist of two parts:
1. **Header (.hdr file)**: Contains metadata about the firmware, including target model.
2. **Payload (.dat file)**: Contains the actual firmware code.

These components are stored in a specific directory structure within the `updatershell/fdat/` directory.

```mermaid
flowchart LR
    subgraph "FDAT Directory Structure"
        FdatDir["fdat/"]
        PayloadDir["fdat/payload_dir/"]
        ModelFile["fdat/payload_dir/model.hdr"]
        PayloadFile["fdat/payload_dir.dat"]
    end
    
    FdatDir --> PayloadDir
    FdatDir --> PayloadFile
    PayloadDir --> ModelFile
```

Sources: [pmca/commands/usb.py:319-338]()

### FDAT Management

The system locates appropriate firmware packages through the `getFdats()` and `getFdat()` functions:

1. `getFdats()`: Scans the FDAT directory structure and yields information about available firmware packages.
2. `getFdat(device)`: Selects the appropriate firmware package for a specific device model.

When a firmware update is requested, the system:
1. Determines the camera model (if not specified)
2. Locates the matching FDAT file
3. Combines the header and payload into a single binary stream
4. Passes this to the update process

Sources: [pmca/commands/usb.py:319-338](), [pmca/commands/usb.py:350-377]()

## Updater Shell

The Updater Shell is a powerful feature that provides interactive access to the camera while it's in updater mode. It's implemented through a combination of Python code on the host and a custom firmware package that runs on the camera.

### Updater Shell Architecture

```mermaid
flowchart TD
    subgraph "Host Computer"
        USCommand["updaterShellCommand()"]
        GetFdat["getFdat()"]
        FirmwareUpdate["firmwareUpdateCommandInternal()"]
        CameraShell["CameraShell"]
    end
    
    subgraph "Camera"
        UpdaterMode["Firmware Updater Mode"]
        UsbShellLoop["usbshell_loop()"]
        LibUpdaterBody["libupdaterbody.so"]
        VfatMount["mount_vfat()"]
    end
    
    USCommand --> GetFdat
    GetFdat --> FirmwareUpdate
    FirmwareUpdate --> UpdaterMode
    UpdaterMode --> LibUpdaterBody
    
    LibUpdaterBody --> VfatMount
    LibUpdaterBody --> UsbShellLoop
    
    UsbShellLoop <--> CameraShell
```

Sources: [pmca/commands/usb.py:350-377](), [updatershell/updaterbody.cpp:24-36]()

### Implementation Details

The updater shell consists of two main components:

1. **Host Side (Python)**:
   - `updaterShellCommand()`: Initiates the shell
   - Selects appropriate FDAT based on model
   - Uses firmware update mechanism to deploy the shell
   - Launches `CameraShell` to interact with the camera

2. **Camera Side (C++)**:
   - `UpdaterBodyImpl::Execute()`: Entry point for the shell code
   - Mounts the camera's filesystem
   - Runs the USB shell loop (`usbshell_loop()`)
   - Unmounts the filesystem when done

The camera-side implementation is built into `libupdaterbody.so`, which is packaged in the FDAT file and executed by the camera's firmware updater.

Sources: [pmca/commands/usb.py:350-377](), [updatershell/updaterbody.cpp:24-36]()

### Build Process

The updater shell components are built using a makefile that generates versions for different camera generations:

```mermaid
flowchart LR
    subgraph "Build Process"
        MakeAll["make all"]
        MakeGen1["make main GEN=1"]
        MakeGen2["make main GEN=2"]
        MakeGen3["make main GEN=3"]
        
        LibGen1["libupdaterbody_gen1.so"]
        LibGen2["libupdaterbody_gen2.so"]
        LibGen3["libupdaterbody_gen3.so"]
        
        PackScript["pack.py"]
        FdatFiles["FDAT files"]
    end
    
    MakeAll --> MakeGen1
    MakeAll --> MakeGen2
    MakeAll --> MakeGen3
    
    MakeGen1 --> LibGen1
    MakeGen2 --> LibGen2
    MakeGen3 --> LibGen3
    
    LibGen1 --> PackScript
    LibGen2 --> PackScript
    LibGen3 --> PackScript
    
    PackScript --> FdatFiles
```

Sources: [updatershell/Makefile:1-35]()

## Integration with Other Systems

The Firmware Update System integrates with other components of the PMCA-RE project:

### Relationship with USB Communication System

The firmware update process relies heavily on the USB Communication System to:
1. Detect and connect to cameras
2. Identify camera models and modes
3. Handle mode transitions during updates
4. Transfer firmware data

```mermaid
flowchart LR
    subgraph "Firmware Update System"
        FirmwareUpdate["firmwareUpdateCommand()"]
        UpdaterShell["updaterShellCommand()"]
    end
    
    subgraph "USB Communication System"
        UsbDriver["USB Drivers"]
        SonyUpdater["SonyUpdaterCamera"]
        DeviceDetection["Device Detection"]
    end
    
    FirmwareUpdate --> SonyUpdater
    UpdaterShell --> SonyUpdater
    SonyUpdater --> UsbDriver
    DeviceDetection --> UsbDriver
```

Sources: [pmca/commands/usb.py:133-217](), [pmca/commands/usb.py:341-377]()

### Command Line Interface

The Firmware Update System is exposed through the command-line interface, with these primary commands:

| Command | Function | Description |
|---------|----------|-------------|
| `firmwareUpdateCommand` | [pmca/commands/usb.py:341-347]() | Update camera firmware with a specified file |
| `updaterShellCommand` | [pmca/commands/usb.py:350-377]() | Run the updater shell on the camera |
| `guessFirmwareCommand` | [pmca/commands/usb.py:426-457]() | Try to find a matching firmware for a camera |

Sources: [pmca/commands/usb.py:341-377](), [pmca/commands/usb.py:426-457]()

## Summary

The Firmware Update System provides a powerful mechanism for interacting with Sony cameras at a low level. By leveraging the firmware update mode, it enables both standard firmware updates and advanced shell access to the camera's internal systems. This is accomplished through a combination of:

1. Python code on the host computer to manage the update process
2. Custom firmware packages (FDAT files) that are deployed to the camera
3. C++ code that runs on the camera to provide shell functionality

The system is designed to work across different camera generations and models, with appropriate FDAT files for each supported camera.

---

# Page: FDAT Generation

# FDAT Generation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [updatershell/fdat/CXD4105.dat](updatershell/fdat/CXD4105.dat)
- [updatershell/fdat/CXD4105/DCR-SX31.hdr](updatershell/fdat/CXD4105/DCR-SX31.hdr)
- [updatershell/fdat/CXD4105/HDR-CX106.hdr](updatershell/fdat/CXD4105/HDR-CX106.hdr)
- [updatershell/fdat/CXD4120.dat](updatershell/fdat/CXD4120.dat)
- [updatershell/fdat/CXD4120/HDR-XR550.hdr](updatershell/fdat/CXD4120/HDR-XR550.hdr)
- [updatershell/pack.py](updatershell/pack.py)

</details>



## Introduction and Purpose

This document explains how the Sony PMCA-RE project generates FDAT files, which are Sony's firmware update packages. FDAT files are the key to obtaining advanced access to Sony cameras through their firmware update mode. This page focuses specifically on the generation process for these packages; for information about using the firmware update shell, see [Firmware Update System](#4) and [USB Shell System](#4.2).

FDAT generation is implemented primarily in the `pack.py` script, which creates minimal update packages containing the `libupdaterbody.so` library that enables shell access to the camera.

Sources: [updatershell/pack.py:1-95]()

## FDAT File Structure

FDAT files used by Sony cameras for firmware updates consist of two main components:

```mermaid
graph TD
    subgraph "FDAT File Structure"
        FDATFile["FDAT File"]
        Header["Header (device-specific)"]
        Payload["Payload (common per architecture)"]
        CramFS["CramFS Filesystem"]
        LibUpdaterBody["libupdaterbody.so"]
        
        FDATFile --> Header
        FDATFile --> Payload
        Payload --> CramFS
        CramFS --> LibUpdaterBody
    end
```

- **Header**: Contains device-specific information (30 bytes)
  - Model identifier
  - Region code
  - Version information
  - Flags (e.g., accessory flag)

- **Payload**: Contains the actual update data
  - A CramFS filesystem containing the `libupdaterbody.so` library

The payload is identical for all camera models sharing the same processor architecture, while each model has its own specific header.

Sources: [updatershell/pack.py:64-75](), [updatershell/pack.py:79-94]()

## FDAT Generation Process

The generation process involves several steps:

```mermaid
flowchart TD
    A["Load Device Configurations"]
    B["Select Target Processor Type"]
    C["Create CramFS Filesystem"]
    D["Generate FDAT Structure"]
    E["Encrypt FDAT with Architecture Key"]
    F["Split into Header and Payload"]
    G["Save Header (.hdr) and Payload (.dat) Files"]
    
    A --> B
    B --> C
    C --> D
    D --> E
    E --> F
    F --> G
```

1. **Device Configuration Loading**: The system reads camera model specifications from a YAML file
2. **Target Selection**: Different processor architectures (CXD4105, CXD4115, etc.) are mapped to specific `libupdaterbody` versions
3. **Filesystem Creation**: A CramFS filesystem is created containing the appropriate `libupdaterbody.so` file
4. **FDAT Generation**: The firmware structure is assembled with model details and the filesystem
5. **Encryption**: The complete FDAT is encrypted using architecture-specific keys
6. **Separation**: The encrypted data is split into headers and payloads
7. **Storage**: Headers are saved as model-specific `.hdr` files, while payloads are saved as architecture-specific `.dat` files

Sources: [updatershell/pack.py:40-95]()

## Implementation Details

### Architecture Support

The FDAT generation system supports multiple Sony processor architectures:

| Processor Type | Updater Body Library         |
|----------------|------------------------------|
| CXD4105        | libupdaterbody_gen1.so      |
| CXD4115        | libupdaterbody_gen1.so      |
| CXD4115_ilc    | libupdaterbody_gen1.so      |
| CXD4120        | libupdaterbody_gen1.so      |
| CXD4132        | libupdaterbody_gen2.so      |
| CXD90014       | libupdaterbody_gen3.so      |

Each processor type is associated with a specific generation of the `libupdaterbody.so` library.

Sources: [updatershell/pack.py:24-31]()

### Core Generation Function

The core functionality is implemented in the `pack.py` script. The key steps include:

1. Reading device definitions from the `devices.yml` file
2. Processing each compatible device and mapping it to the appropriate `libupdaterbody` library
3. Creating a CramFS filesystem containing a single file: `/bodylib/libupdaterbody.so`
4. Generating an FDAT structure with device-specific information and the filesystem
5. Encrypting the FDAT with the appropriate key
6. Separating the header (first 0x30 bytes) from the payload
7. Saving the payload as a shared `.dat` file for each processor type
8. Saving device-specific headers as `.hdr` files in processor-specific directories

Sources: [updatershell/pack.py:33-94]()

### File Organization

The generated files are organized as follows:

```mermaid
graph TD
    subgraph "FDAT File Organization"
        FdatDir["fdat/"]
        ArchDat1["CXD4105.dat"]
        ArchDat2["CXD4120.dat"]
        
        ArchDir1["CXD4105/"]
        ArchDir2["CXD4120/"]
        
        Model1Hdr["DCR-SX31.hdr"]
        Model2Hdr["HDR-CX106.hdr"]
        Model3Hdr["HDR-XR550.hdr"]
        
        FdatDir --> ArchDat1
        FdatDir --> ArchDat2
        FdatDir --> ArchDir1
        FdatDir --> ArchDir2
        
        ArchDir1 --> Model1Hdr
        ArchDir1 --> Model2Hdr
        ArchDir2 --> Model3Hdr
    end
```

This structure optimizes storage by keeping only one copy of the payload data per processor architecture while maintaining individual header files for each supported camera model.

Sources: [updatershell/fdat/CXD4105.dat](), [updatershell/fdat/CXD4105/DCR-SX31.hdr](), [updatershell/fdat/CXD4105/HDR-CX106.hdr](), [updatershell/fdat/CXD4120.dat](), [updatershell/fdat/CXD4120/HDR-XR550.hdr]()

## Technical Implementation

The FDAT generation leverages several key components of the `fwtool` module:

1. **CramFS Creation**: Uses `cramfs.writeCramfs()` to create a compressed read-only filesystem containing the updater body library
   ```python
   cramfs.writeCramfs([UnixFile(
     path = '/bodylib/libupdaterbody.so',
     size = -1,
     mtime = 0,
     mode = S_IFREG | 0o775,
     uid = 0,
     gid = 0,
     contents = f,
   )], fsFile)
   ```

2. **FDAT Structure**: Uses `fdat.writeFdat()` to create the firmware update package structure
   ```python
   fdat.writeFdat(fdat.FdatFile(
     model = config['model'],
     region = config['region'] if 'region' in config else 0,
     version = '9.99',
     isAccessory = False,
     firmware = io.BytesIO(),
     fs = fsFile,
   ), fdatFile)
   ```

3. **Encryption**: Uses `fdat.encryptFdat()` to encrypt the FDAT data with architecture-specific keys

4. **Header/Payload Separation**: Separates the first 48 bytes (0x30) as the header and the rest as the payload
   ```python
   headerSize = 0x30
   payload = data[headerSize:]
   header = data[:headerSize]
   ```

Sources: [updatershell/pack.py:52-74](), [updatershell/pack.py:79-94]()

## Usage Context

The generated FDAT files are used to enter the firmware update mode on Sony cameras, which enables:

1. Running the `libupdaterbody.so` library on the camera
2. Establishing a shell interface for executing commands
3. Gaining advanced access to camera internals
4. Enabling features like memory access, file operations, and backup services

This system forms a critical part of the Firmware Update System, providing the foundation for the USB Shell interface described in [USB Shell System](#4.2).

Sources: [updatershell/pack.py:64-73]()

---

# Page: USB Shell System

# USB Shell System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitmodules](.gitmodules)
- [updatershell/.gitignore](updatershell/.gitignore)
- [updatershell/usbshell.cpp](updatershell/usbshell.cpp)

</details>



## Purpose and Scope

The USB Shell System is a core component of Sony PMCA-RE that provides an interface for executing commands and performing operations on Sony cameras via USB. This system enables direct shell access, file operations, memory manipulation, backup management, and other advanced interactions with the camera's internal systems. 

This page focuses on the technical implementation and capabilities of the USB shell interface. For information about the overall firmware update system, see [Firmware Update System](#4), and for details on FDAT package generation, see [FDAT Generation](#4.1).

## System Architecture

The USB Shell System creates a command channel over USB to enable bidirectional communication with the camera. It implements a request-response protocol that allows executing various commands on the camera.

```mermaid
graph TB
    subgraph "Host Computer"
        UserCode["User Code"]
        ShellClient["Shell Client"]
    end
    
    subgraph "Sony Camera"
        UsbFeature["USB Feature Handler (0x23)"]
        UsbShellLoop["usbshell_loop()"]
        CommandProcessor["Command Processor"]
        
        subgraph "Command Implementations"
            Shell["Interactive Shell (SHEL)"]
            FileOps["File Operations (PULL/PUSH)"]
            MemOps["Memory Operations (RMEM)"]
            BootOps["Bootloader Access (BLDR)"]
            BackupOps["Backup Operations (BK*)"]
            AndroidOps["Android Data Ops (AMNT/AUMT)"]
        end
    end
    
    UserCode --> ShellClient
    ShellClient <--> UsbFeature
    UsbFeature --> UsbShellLoop
    UsbShellLoop --> CommandProcessor
    CommandProcessor --> Shell
    CommandProcessor --> FileOps
    CommandProcessor --> MemOps
    CommandProcessor --> BootOps
    CommandProcessor --> BackupOps
    CommandProcessor --> AndroidOps
```

The system operates as a continuous loop that:
1. Receives command requests from the USB connection
2. Processes the commands based on their type
3. Executes the requested operation
4. Returns results via the USB connection

Sources: [updatershell/usbshell.cpp:78-256]()

## Command Protocol

The USB Shell communicates using a structured protocol with specific request and response formats.

### Protocol Structure

```mermaid
sequenceDiagram
    participant Host as "Host Computer"
    participant Camera as "Camera (usbshell_loop)"
    
    Host->>Camera: Command Request
    Note over Host,Camera: Command: 4-byte command code<br>Data: Command-specific payload
    Camera->>Camera: Process Command
    Camera->>Host: Command Response
    Note over Host,Camera: Result code (success/error)
    
    alt Command has data transfer
        Camera->>Host: Data Transfer
        Note over Host,Camera: Command-specific data transfer
    end
```

### Request Format

The shell system uses a request structure defined as:

```
struct usb_shell_request {
    int cmd;        // 4-byte command code
    char data[0xfff8]; // Command-specific payload
};
```

The `cmd` field contains a 4-character code that identifies the command type (e.g., "TEST", "SHEL", "PULL"). The `data` field contains additional parameters required for the specific command.

### Response Format

After processing a command, the system returns a response structure:

```
struct usb_shell_response {
    int result; // Result code (success/error)
};
```

The `result` field typically contains:
- `USB_RESULT_SUCCESS` (0) for successful operations
- `USB_RESULT_ERROR` (-1) for generic errors
- `USB_RESULT_ERROR_PROTECTION` (-2) for protection-related errors
- Command-specific values (often positive) for operations that return data length

Sources: [updatershell/usbshell.cpp:24-65]()

## Core Commands

The USB Shell System supports the following primary commands:

| Command | Code | Description | Data Format |
|---------|------|-------------|------------|
| Test Connection | "TEST" | Tests if the shell system is accessible | No parameters |
| Interactive Shell | "SHEL" | Launches an interactive shell on the camera | No parameters |
| Pull File | "PULL" | Retrieves a file from the camera | Filename string |
| Push File | "PUSH" | Writes a file to the camera | Filename string + file data |
| Read Memory | "RMEM" | Reads from camera's memory | Offset and size |
| Bootloader Access | "BLDR" | Reads bootloader blocks | No parameters |
| Exit | "EXIT" | Terminates the shell session | No parameters |

### Interactive Shell

The "SHEL" command launches an interactive shell (`sh -i`) on the camera. This provides a fully functional Linux shell environment for executing arbitrary commands:

```mermaid
graph TB
    Command["SHEL Command Received"]
    --> Launch["Launch Shell Process (sh -i)"]
    --> Redirect["Redirect stdin/stdout to USB"]
    --> Interactive["Bidirectional Shell Communication"]
    
    Interactive -- "User Input" --> Camera["Camera Command Execution"]
    Camera -- "Command Output" --> Interactive
```

After receiving the "SHEL" command, the system:
1. Creates a shell process using `popen2()`
2. Sets up bidirectional communication between the USB connection and the shell's stdin/stdout
3. Allows executing arbitrary shell commands on the camera

Sources: [updatershell/usbshell.cpp:91-99]()

### File Operations

The USB Shell supports two file operation commands:

#### Pull File ("PULL")

```mermaid
graph LR
    RequestFile["PULL Request with Filename"]
    --> CheckFile["Check File Size"]
    --> OpenFile["Open File for Reading"]
    --> SendSize["Send File Size in Response"]
    --> TransferContent["Transfer File Content"]
```

This command reads a file from the camera's filesystem and sends it to the host computer.

Sources: [updatershell/usbshell.cpp:100-107]()

#### Push File ("PUSH")

```mermaid
graph LR
    RequestFile["PUSH Request with Filename"]
    --> CreateFile["Create/Truncate File"]
    --> SendResponse["Send Success Response"]
    --> ReceiveContent["Receive File Content"]
    --> WriteFile["Write to File"]
```

This command writes a file to the camera's filesystem from data sent by the host computer.

Sources: [updatershell/usbshell.cpp:108-115]()

### Memory Operations

The "RMEM" command allows direct access to the camera's memory:

```mermaid
graph LR
    RequestMemory["RMEM Request (Offset, Size)"]
    --> SendResponse["Send Success Response"]
    --> ReadMemory["Read Memory at Offset"]
    --> TransferData["Transfer Memory Content"]
```

This provides low-level access to the camera's memory space, which is useful for debugging and analysis purposes.

Sources: [updatershell/usbshell.cpp:115-120]()

### Bootloader Access

The "BLDR" command provides access to bootloader data on the camera:

```mermaid
graph TB
    RequestBootloader["BLDR Request"]
    --> OpenDev["Open Bootloader Device"]
    --> GetBlocks["Get Bootloader Blocks"]
    --> SendCount["Send Block Count"]
    
    SendCount --> ReadBlocks["For Each Block"]
    ReadBlocks --> ReadBlockData["Read Block Data"]
    ReadBlocks --> TransferData["Transfer Block Data"]
```

This allows reading bootloader information, which is crucial for understanding the camera's boot process and firmware structure.

Sources: [updatershell/usbshell.cpp:120-141]()

## Advanced Features

### Backup Operations

The USB Shell System includes several commands for managing camera backups:

| Command | Code | Description |
|---------|------|-------------|
| Read Backup Property | "BKRD" | Reads a specific backup property |
| Write Backup Property | "BKWR" | Writes a specific backup property |
| Sync Backup | "BKSY" | Synchronizes all backup data |
| Get Backup Status | "BKST" | Gets current backup data status |
| Read Backup Data | "BKDA" | Reads all backup data |
| Write Backup Data | "BKDW" | Writes all backup data |
| Set Backup Protection | "BKPR" | Enables/disables backup protection |

These operations allow for comprehensive management of camera settings and configurations. The backup subsystem is crucial for preserving and modifying camera settings.

Sources: [updatershell/usbshell.cpp:142-218]()

### Android Data Management

For cameras running Android, two special commands are provided:

#### Mount Android Data ("AMNT")

Mounts the Android data partition to make it accessible for manipulation. This enables access to app data, settings, and other Android-specific content.

```mermaid
graph LR
    RequestMount["AMNT Request"]
    --> MountPartition["Mount VFAT Partition"]
    --> MountAndroidData["Mount Android Data"]
    --> SendPath["Send Mount Path"]
```

Sources: [updatershell/usbshell.cpp:220-232]()

#### Unmount Android Data ("AUMT")

Safely unmounts the Android data partition, optionally committing changes to the backup.

```mermaid
graph LR
    RequestUnmount["AUMT Request (Commit Flag)"]
    --> UnmountAndroidData["Unmount Android Data"]
    --> UnmountPartition["Unmount Partition"]
    --> SendSuccess["Send Success Response"]
```

Sources: [updatershell/usbshell.cpp:232-242]()

## Implementation Details

The USB Shell System is implemented as a continuous loop in the `usbshell_loop()` function. This function:

1. Creates a USB command handler for feature code 0x23
2. Sets up a transfer mechanism for communication
3. Enters an infinite loop to process incoming commands
4. Handles each command according to its type
5. Sends appropriate responses back through USB
6. Exits only when the "EXIT" command is received

The USB shell relies on several supporting components:
- `UsbCmd` - Handles the low-level USB command interface
- `UsbTransfer` - Manages data transfer over USB
- Various file and memory access functions
- Backup management APIs

Sources: [updatershell/usbshell.cpp:78-256]()

## Integration with Other Systems

The USB Shell System integrates with other components of the Sony PMCA-RE project:

```mermaid
graph TB
    subgraph "User Interfaces"
        CLI["pmca-console.py"]
        GUI["pmca-gui.py"]
    end
    
    subgraph "USB Communication"
        USBDrivers["USB Drivers"]
        USBProtocols["USB Protocols"]
    end
    
    subgraph "Firmware & Shell"
        FirmwareUpdate["Firmware Update"]
        UsbShell["USB Shell System"]
    end
    
    subgraph "Camera Systems"
        FileSystem["File System"]
        Memory["Memory"]
        Backup["Backup System"]
        AndroidData["Android Data"]
    end
    
    CLI --> USBDrivers
    GUI --> USBDrivers
    USBDrivers --> USBProtocols
    USBProtocols --> UsbShell
    USBProtocols --> FirmwareUpdate
    
    UsbShell --> FileSystem
    UsbShell --> Memory
    UsbShell --> Backup
    UsbShell --> AndroidData
```

The shell system is accessed through the project's command-line or GUI interfaces, which use the USB communication layer to connect to the camera. Once connected, the shell system provides access to various camera subsystems, including the file system, memory, backup system, and Android data.

For more information on the USB communication system that enables the shell connection, see [USB Communication System](#2).

---

# Page: Platform Management

# Platform Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pmca/platform/__init__.py](pmca/platform/__init__.py)
- [pmca/platform/backend/__init__.py](pmca/platform/backend/__init__.py)
- [pmca/platform/backend/senser.py](pmca/platform/backend/senser.py)
- [pmca/platform/backup.py](pmca/platform/backup.py)
- [pmca/platform/properties.py](pmca/platform/properties.py)
- [pmca/platform/tweaks.py](pmca/platform/tweaks.py)
- [pmca/usb/sony.py](pmca/usb/sony.py)

</details>



## Overview

The Platform Management system provides a unified abstraction layer for interacting with Sony cameras, offering different levels of access to camera functionality. It serves as a bridge between the user interfaces (CLI/GUI) and the various operations that can be performed on Sony cameras, regardless of the specific protocol or connection method used.

This page explains the architecture and components of the Platform Management system. For related functionality, see [USB Communication System](#2) for details about the low-level USB interaction and [Backup System](#5.1) for in-depth information about camera settings backup.

Sources: [pmca/platform/__init__.py:1-171](), [pmca/platform/backend/__init__.py:1-76]()

## Architecture Overview

The Platform Management system is designed around a series of abstract interfaces (backends) that implement different capabilities. This architecture allows the system to support various camera models and access methods while providing a consistent interface to higher-level code.

```mermaid
graph TD
    subgraph "User Interfaces"
        CLI["pmca-console.py"]
        GUI["pmca-gui.py"]
    end

    subgraph "Platform Management Layer"
        CameraShell["CameraShell"]
        PropertyInterface["PropertyInterface"]
        TweakInterface["TweakInterface"]
        BackupInterface["BackupInterface"]
    end

    subgraph "Backend Interfaces"
        PlatformBackend["PlatformBackend (Base)"]
        ShellBackend["ShellPlatformBackend"]
        FileBackend["FilePlatformBackend"]
        MemoryBackend["MemoryPlatformBackend"]
        BootloaderBackend["BootloaderPlatformBackend"]
        AndroidBackend["AndroidPlatformBackend"]
        BackupBackend["BackupPlatformBackend"]
    end

    subgraph "Backend Implementations"
        SenserBackend["SenserPlatformBackend"]
        ShellBackendImpl["Other Backend Implementations"]
    end

    CLI --> CameraShell
    GUI --> CameraShell
    
    CameraShell --> PropertyInterface
    CameraShell --> TweakInterface
    CameraShell --> BackupInterface

    PropertyInterface --> BackupBackend
    TweakInterface --> BackupBackend
    BackupInterface --> BackupBackend
    
    PlatformBackend --> SenserBackend
    ShellBackend --> SenserBackend
    FileBackend --> SenserBackend
    MemoryBackend --> SenserBackend
    BackupBackend --> SenserBackend
    
    PlatformBackend --> ShellBackendImpl
    
    SenserBackend --> "Sony Camera"
    ShellBackendImpl --> "Sony Camera"
```

The diagram shows how the Platform Management system integrates the user interfaces with various camera capabilities through a layered architecture. Commands from the CLI or GUI are processed by the CameraShell, which then delegates tasks to appropriate interfaces that communicate with the camera through backend implementations.

Sources: [pmca/platform/__init__.py:15-54](), [pmca/platform/backend/__init__.py:3-76](), [pmca/platform/backend/senser.py:5-69]()

## Backend Interfaces

The Platform Management system defines several abstract backend interfaces, each representing a specific capability that may be supported by a camera:

| Backend Interface | Description | Key Methods |
|------------------|-------------|-------------|
| `PlatformBackend` | Base interface for all backends | `start()`, `stop()` |
| `ShellPlatformBackend` | Interactive shell access | `interactiveShell(conn)` |
| `FilePlatformBackend` | File system operations | `writeFile(path, f)`, `readFile(path, f, sizeCb)` |
| `MemoryPlatformBackend` | Memory access operations | `readMemory(offset, size, f)` |
| `BootloaderPlatformBackend` | Bootloader access | `readBootloader()` |
| `AndroidPlatformBackend` | Android-specific operations | `mountAndroidData()`, `unmountAndroidData(commitBackup)` |
| `BackupPlatformBackend` | Backup settings operations | `readBackup(id)`, `writeBackup(id, data)`, `syncBackup()` |

A backend implementation may support one or more of these interfaces, depending on the capabilities of the camera model and connection method being used. This design allows for flexible extension of functionality while maintaining a consistent API.

Sources: [pmca/platform/backend/__init__.py:3-76]()

## Backend Implementations

The primary backend implementation in the Sony PMCA-RE codebase is the `SenserPlatformBackend`, which uses the Sony Senser protocol to communicate with the camera.

```mermaid
classDiagram
    class PlatformBackend {
        +start()
        +stop()
    }

    class ShellPlatformBackend {
        +interactiveShell(conn)
    }

    class FilePlatformBackend {
        +writeFile(path, f)
        +readFile(path, f, sizeCb)
    }

    class MemoryPlatformBackend {
        +readMemory(offset, size, f)
    }

    class BackupPlatformBackend {
        +readBackup(id)
        +writeBackup(id, data)
        +syncBackup()
        +getBackupStatus()
        +getBackupData()
        +setBackupData(data)
        +setBackupProtection(enable)
    }

    class SenserPlatformBackend {
        -dev
        +start()
        +interactiveShell(conn)
        +writeFile(path, f)
        +readFile(path, f, sizeCb)
        +readMemory(offset, size, f)
        +readBackup(id)
        +writeBackup(id, data)
        +syncBackup()
        +getBackupStatus()
        +getBackupData()
        +setBackupData(data)
        +setBackupProtection(enable)
        -transferSenserTerminal(conn)
    }

    PlatformBackend <|-- ShellPlatformBackend
    PlatformBackend <|-- FilePlatformBackend
    PlatformBackend <|-- MemoryPlatformBackend
    PlatformBackend <|-- BackupPlatformBackend
    
    ShellPlatformBackend <|-- SenserPlatformBackend
    FilePlatformBackend <|-- SenserPlatformBackend
    MemoryPlatformBackend <|-- SenserPlatformBackend
    BackupPlatformBackend <|-- SenserPlatformBackend
```

The `SenserPlatformBackend` implements multiple backend interfaces, providing a comprehensive set of capabilities for interacting with Sony cameras using the Senser protocol. This includes file operations, memory access, and backup settings management.

Sources: [pmca/platform/backend/senser.py:5-69](), [pmca/usb/sony.py:939-1058]()

## Camera Shell

The `CameraShell` class serves as the command interface for interacting with the camera through the Platform Management system. It dynamically adds commands based on the capabilities of the provided backend.

```mermaid
flowchart TD
    subgraph "CameraShell Command Flow"
        Start["User Command"] --> CameraShell["CameraShell.run()"]
        CameraShell --> BackendStart["backend.start()"]
        BackendStart --> CommandDispatch["Process Command"]
        CommandDispatch --> |"info"| InfoCommand["info()"]
        CommandDispatch --> |"shell"| ShellCommand["shell()"]
        CommandDispatch --> |"push"| PushCommand["push()"]
        CommandDispatch --> |"pull"| PullCommand["pull()"]
        CommandDispatch --> |"bootloader"| BootloaderCommand["bootloader()"]
        CommandDispatch --> |"bootrom"| BootromCommand["bootrom()"]
        CommandDispatch --> |"install"| InstallCommand["install()"]
        CommandDispatch --> |"tweak"| TweakCommand["tweak()"]
        CommandDispatch --> |"bk"| BackupCommands["Backup Commands"]
        CommandDispatch --> BackendStop["backend.stop()"]
        BackendStop --> End["End"]
        
        BackupCommands --> |"r"| ReadBackup["readBackup()"]
        BackupCommands --> |"w"| WriteBackup["writeBackup()"]
        BackupCommands --> |"patch"| PatchBackup["patchBackup()"]
        BackupCommands --> |"s"| SyncBackup["syncBackup()"]
        BackupCommands --> |"lock"| LockBackup["lockBackup()"]
        BackupCommands --> |"unlock"| UnlockBackup["unlockBackup()"]
    end
```

The camera shell provides commands for various operations, such as:
- Displaying device information
- Opening an interactive shell
- Reading and writing files
- Dumping bootloader and boot ROM
- Installing Android apps
- Tweaking camera settings
- Manipulating backup properties

These commands are dynamically enabled based on the capabilities of the backend provided to the `CameraShell` constructor.

Sources: [pmca/platform/__init__.py:15-53](), [pmca/platform/__init__.py:54-171]()

## Backup System Integration

The Platform Management system integrates with the Backup System to provide access to camera settings and configuration. This integration is facilitated through several interfaces:

- `BackupPlatformBackend`: Abstract interface for backend implementations that support backup operations
- `BackupDataInterface`: Interface for reading and writing backup properties
- `BackupPlatformDataInterface`: Implementation of `BackupDataInterface` that uses a platform backend
- `BackupInterface`: High-level interface for accessing specific backup properties

```mermaid
graph TD
    subgraph "Backup System Components"
        BackupPlatformBackend["BackupPlatformBackend"]
        BackupDataInterface["BackupDataInterface (Abstract)"]
        BackupPlatformDataInterface["BackupPlatformDataInterface"]
        BackupFileDataInterface["BackupFileDataInterface"]
        BackupPlatformFileDataInterface["BackupPlatformFileDataInterface"]
        BackupPatchDataInterface["BackupPatchDataInterface"]
        BackupInterface["BackupInterface"]
        
        BackupProp["BackupProp"]
        CompoundBackupProp["CompoundBackupProp"]
    end
    
    BackupDataInterface --> BackupPlatformDataInterface
    BackupDataInterface --> BackupFileDataInterface
    BackupFileDataInterface --> BackupPlatformFileDataInterface
    BackupPlatformFileDataInterface --> BackupPatchDataInterface
    
    BackupPlatformDataInterface --> BackupPlatformBackend
    
    BackupInterface --> BackupDataInterface
    BackupInterface --> BackupProp
    BackupInterface --> CompoundBackupProp
    
    TweakInterface["TweakInterface"] --> BackupPatchDataInterface
    PropertyInterface["PropertyInterface"] --> BackupPlatformDataInterface
```

This architecture enables various operations on camera settings, including:
- Reading and writing individual backup properties
- Reading and writing compound properties (that span multiple property IDs)
- Patching backup data with multiple changes
- Protecting sensitive settings from accidental modification

Sources: [pmca/platform/backup.py:8-217](), [pmca/platform/backend/__init__.py:49-76]()

## Tweaks System

The Platform Management system includes a Tweaks System that provides a user-friendly interface for modifying camera settings. This system uses the Backup System to implement various tweaks, such as:

- Disabling video recording limits
- Unlocking all languages
- Enabling PAL/NTSC selector
- Enabling USB app installer

```mermaid
graph TD
    subgraph "Tweaks System Components"
        TweakInterface["TweakInterface"]
        BaseTweak["BaseTweak (Abstract)"]
        BackupTweak["BackupTweak"]
        BooleanBackupTweak["BooleanBackupTweak"]
        RecLimitTweak["RecLimitTweak"]
        RecLimit4kTweak["RecLimit4kTweak"]
        LanguageTweak["LanguageTweak"]
    end
    
    TweakInterface --> BaseTweak
    BaseTweak --> BackupTweak
    BackupTweak --> BooleanBackupTweak
    BackupTweak --> RecLimitTweak
    BackupTweak --> RecLimit4kTweak
    BackupTweak --> LanguageTweak
    
    TweakInterface --> BackupPatchDataInterface["BackupPatchDataInterface"]
    BackupTweak --> BackupInterface["BackupInterface"]
```

The Tweaks System provides a convenient way for users to enable or disable specific camera features without having to manipulate backup properties directly. Each tweak is represented by a class that implements the `BaseTweak` interface, which provides methods for checking if the tweak is available, enabled, and for toggling its state.

Sources: [pmca/platform/tweaks.py:1-182](), [pmca/platform/__init__.py:139-171]()

## Properties System

The Properties System provides access to camera information such as model name, serial number, firmware version, and other properties. It uses a unified interface that can retrieve properties from various sources.

| Property | Description | Source |
|----------|-------------|--------|
| modelName | Camera model name | Backup system |
| modelCode | Product code | Backup system |
| serialNumber | Serial number | Backup system |
| backupRegion | Backup region | Backup system |
| firmwareVersion | Firmware version | File system |
| androidPlatformVersion | Android platform version | Backup system |

The Properties System uses different property implementations depending on the source of the data:
- `StrBackupProperty`: For string properties stored in the backup system
- `HexBackupProperty`: For hexadecimal properties stored in the backup system
- `BackupRegionProperty`: For retrieving the backup region
- `FirmwareVersionProperty`: For retrieving the firmware version from the file system

Sources: [pmca/platform/properties.py:1-82](), [pmca/platform/__init__.py:73-74]()

## Integration with Sony Senser Protocol

The Platform Management system integrates with the Sony Senser protocol to provide low-level access to the camera. This integration is primarily implemented through the `SenserPlatformBackend` class, which uses the `SonySenserCamera` class from the USB Communication System.

```mermaid
graph TD
    subgraph "Platform Management"
        SenserPlatformBackend["SenserPlatformBackend"]
    end
    
    subgraph "USB Communication System"
        SonySenserDevice["SonySenserDevice"]
        SonySenserAuthDevice["SonySenserAuthDevice"]
        SonySenserCamera["SonySenserCamera"]
    end
    
    SenserPlatformBackend -- "Uses" --> SonySenserCamera
    SonySenserCamera -- "Uses" --> SonySenserDevice
    SonySenserAuthDevice -- "Authenticates" --> SonySenserDevice
    
    subgraph "Senser Protocol Commands"
        ProductInfo["SONY_PFUNC_ProductInfo"]
        FirmwareUpdate["SONY_PFUNC_FirmwareUpdate"]
        MiconAccess["SONY_PFUNC_MiconAccess"]
        AdjustControl["SONY_PFUNC_AdjustControl"]
        TestMode["SONY_PFUNC_TestMode"]
        FileControl["SONY_PFUNC_FileControl"]
        Sonar["SONY_PFUNC_Sonar"]
        MemoryDump["SONY_PFUNC_MemoryDump"]
    end
    
    SonySenserCamera -- "Sends commands" --> ProductInfo
    SonySenserCamera -- "Sends commands" --> FirmwareUpdate
    SonySenserCamera -- "Sends commands" --> MiconAccess
    SonySenserCamera -- "Sends commands" --> AdjustControl
    SonySenserCamera -- "Sends commands" --> TestMode
    SonySenserCamera -- "Sends commands" --> FileControl
    SonySenserCamera -- "Sends commands" --> Sonar
    SonySenserCamera -- "Sends commands" --> MemoryDump
```

The `SenserPlatformBackend` provides the following functionality using the Sony Senser protocol:
- Interactive shell access through terminal emulation
- File system operations (reading and writing files)
- Memory access operations (reading memory)
- Backup settings operations (reading and writing backup properties)

This tight integration with the Sony Senser protocol enables the Platform Management system to provide comprehensive access to the camera's internal systems.

Sources: [pmca/platform/backend/senser.py:5-69](), [pmca/usb/sony.py:822-1058]()

## Conclusion

The Platform Management system serves as a critical abstraction layer in the Sony PMCA-RE codebase, providing a unified interface for interacting with Sony cameras regardless of the specific protocol or connection method used. It enables a wide range of operations, from basic file system access to advanced settings tweaks and backup management.

By using a modular, interface-based architecture, the Platform Management system can be extended to support new camera models and access methods without requiring changes to the higher-level code that uses it. This design promotes code reuse and maintainability while providing a powerful and flexible platform for Sony camera hacking and customization.

---

# Page: Backup System

# Backup System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pmca/backup/__init__.py](pmca/backup/__init__.py)
- [pmca/commands/backup.py](pmca/commands/backup.py)
- [pmca/util/__init__.py](pmca/util/__init__.py)

</details>



## Overview

The Backup System provides functionality for reading, analyzing, and manipulating camera settings stored in the Sony camera's `Backup.bin` file. This system enables users to view, modify, and reset camera configuration settings programmatically through the Sony PMCA-RE toolkit.

The Backup System is a key component of the Platform Management subsystem (section 5) and works in conjunction with other modules to provide low-level access to camera settings. For camera tweaks and modifications enabled by this system, see [Camera Tweaks](#5.2).

```mermaid
graph TD
    subgraph "Backup System Components"
        BackupFile["BackupFile Class"]
        BackupCommands["Backup Commands"]
        UtilityFunctions["Binary Parsing Utilities"]
    end
    
    subgraph "File Structure"
        Header["Backup Header"]
        SubsystemTable["Subsystem Table"]
        PropertyTable["Property Table"]
        DataRegion["Data Region"]
    end
    
    BackupFile --> Header
    BackupFile --> SubsystemTable
    BackupFile --> PropertyTable
    BackupFile --> DataRegion
    
    BackupCommands --> BackupFile
    BackupFile --> UtilityFunctions
```

Sources: [pmca/backup/__init__.py:1-3](), [pmca/commands/backup.py:1-1]()

## Backup File Format

The `Backup.bin` file uses a structured binary format to store camera settings organized into subsystems and properties. The file consists of several sections:

1. **Header**: Contains file metadata, checksums, and version information
2. **Subsystem Table**: Defines subsystems with collections of related properties
3. **Property Table**: Contains property metadata including attributes and pointers
4. **Data Region**: The actual property values and reset values

```mermaid
flowchart TD
    subgraph "Backup.bin File Structure"
        Header["Header\n- Magic number\n- Revision\n- Checksums\n- Region info"]
        SubsystemTable["Subsystem Table\n- Property counts\n- Property pointers"]
        PropertyTable["Property Table\n- Attributes\n- Data pointers"]
        DataRegion["Data Region\n- Property values\n- Reset values"]
    end
    
    Header --> SubsystemTable
    SubsystemTable --> PropertyTable
    PropertyTable --> DataRegion
    
    subgraph "Property Identification"
        PropertyID["Property ID (32-bit)\n0xSSSSNNNN"]
        SubsystemID["Subsystem ID (SSSS)\nUpper 16 bits"]
        PropertyIndex["Property Index (NNNN)\nLower 16 bits"]
    end
    
    PropertyID --> SubsystemID
    PropertyID --> PropertyIndex
```

Sources: [pmca/backup/__init__.py:7-24](), [pmca/backup/__init__.py:26-29](), [pmca/backup/__init__.py:31-39](), [pmca/backup/__init__.py:41-48]()

### File Header

The file header (`BackupHeader`) contains critical metadata about the backup file, including:

- File format magic number and cookie
- Write completion flag
- Revision information (supports revisions 2 and 4)
- Counts of subsystems and properties
- Data region offset and size
- Checksum for file integrity
- Camera region information

Header size is fixed at 256 bytes (0x100 bytes).

Sources: [pmca/backup/__init__.py:7-24]()

### Property Storage Structure

Properties are identified by a 32-bit ID where:
- Upper 16 bits represent the subsystem ID
- Lower 16 bits represent the property index within that subsystem

Each property has:
- An attribute byte/word (depends on revision)
- Size information
- Data pointer
- Optional reset data (if the property is resettable)

```mermaid
graph TD
    subgraph "Property Attributes"
        Attr01["0x01: Read-only"]
        Attr02["0x02: Protected"]
        Attr08["0x08: Triggers callbacks"]
        Attr74["0x74: Resettable"]
        Attr80["0x80: Array data"]
    end
    
    subgraph "Property Table Entry"
        PropAttr["Attributes"]
        PropPtr["Data Pointer"]
    end
    
    subgraph "Property Storage Types"
        FixedSize["Fixed Size\n(size encoded in pointer)"]
        OversizeProperty["Oversize Property\n(0xFF size marker)"]
        VariableSizeProperty["Variable Size Property\n(0x00 size marker)"]
    end
    
    PropAttr --> Attr01
    PropAttr --> Attr02
    PropAttr --> Attr08
    PropAttr --> Attr74
    PropAttr --> Attr80
    
    PropPtr --> FixedSize
    PropPtr --> OversizeProperty
    PropPtr --> VariableSizeProperty
```

Sources: [pmca/backup/__init__.py:31-48](), [pmca/backup/__init__.py:151-171]()

## Using the Backup System

### Reading Backup Files

The core functionality for reading backup files is provided by the `BackupFile` class. The class handles parsing the binary structure and provides methods to:

1. Open and validate backup files
2. Access individual properties by ID
3. List all properties in the file
4. Read camera region information

Example flow for reading a backup file:

```mermaid
sequenceDiagram
    participant User
    participant BackupFile as "BackupFile Class"
    participant Property as "Property Objects"
    
    User->>BackupFile: Create(file)
    BackupFile->>BackupFile: Parse header
    BackupFile->>BackupFile: Validate checksum
    BackupFile->>BackupFile: Initialize internal offsets
    
    User->>BackupFile: listProperties()
    loop For each property
        BackupFile->>Property: Create property object
        Property-->>User: Return (id, property)
    end
    
    User->>BackupFile: getProperty(id)
    BackupFile->>BackupFile: Read property table
    BackupFile->>BackupFile: Calculate offsets
    BackupFile->>BackupFile: Read property data
    BackupFile->>BackupFile: Read reset data (if applicable)
    BackupFile-->>User: Return property object
```

Sources: [pmca/backup/__init__.py:54-69](), [pmca/backup/__init__.py:151-171](), [pmca/backup/__init__.py:183-189]()

### Property Attributes

Properties in the backup file have attribute flags that determine how they can be manipulated:

| Attribute Bit | Value | Description |
|---------------|-------|-------------|
| 0x01 | Read-only | Cannot be written with Backup_write() |
| 0x02 | Protected | Won't be changed by Backup_protect() |
| 0x08 | Callback | Triggers callbacks when written with Backup_write() |
| 0x74 | Resettable | Can be reset with Backup_reset() |
| 0x80 | Array | Data is an array that can be read with Backup_read_setting_attr() |

Properties with the resettable attribute (0x74) contain both the current value and a factory reset value.

Sources: [pmca/backup/__init__.py:158-169]()

### Working with Properties

The `BackupFile` class provides methods for:

1. **Getting properties**: `getProperty(id)` returns both the current property data and (if applicable) the reset data
2. **Setting properties**: `setProperty(id, data)` updates a property's value
3. **Modifying attributes**: `setPropertyAttr(id, attr)` changes a property's attributes
4. **Listing all properties**: `listProperties()` iterates through all properties in the file

Property data is returned as raw binary data, which must be interpreted based on the specific property format.

Sources: [pmca/backup/__init__.py:151-189]()

### Size Handling

Properties can have different size handling mechanisms:

1. **Fixed size properties**: Size is encoded in the top byte of the pointer
2. **Oversize properties (0xFF)**: Size is stored in a separate structure before the data
3. **Variable size properties (0x00)**: Current size and maximum size are stored separately

```mermaid
graph TD
    subgraph "Property Size Encoding"
        PropPtr["Property Pointer"]
        SizeByte["Size Byte\n(top byte of pointer)"]
        DataOffset["Data Offset\n(bottom 3 bytes of pointer)"]
    end
    
    PropPtr --> SizeByte
    PropPtr --> DataOffset
    
    SizeByte -->|"0xFF"| OversizeHdr["Oversize Header\n- Size (2 bytes)"]
    SizeByte -->|"0x00"| VariableHdr["Variable Size Header\n- Size (2 bytes)\n- Max Size (2 bytes)"]
    SizeByte -->|"Other"| FixedSize["Fixed Size\n(1-254 bytes)"]
    
    OversizeHdr --> PropertyData["Property Data"]
    VariableHdr --> PropertyData
    FixedSize --> PropertyData
```

Sources: [pmca/backup/__init__.py:123-149]()

## Command-Line Interface

The Backup System includes a command-line interface in `pmca/commands/backup.py` that allows users to:

1. Print the contents of a backup file, including all properties
2. View property data in hexadecimal format

The `printBackupCommand` function:
- Takes a backup file as input
- Lists all properties with their IDs, sizes, and attributes
- Displays the data content in hexadecimal and ASCII format
- Shows reset data if available

This provides a convenient way to explore and understand the content of backup files without having to manually parse the binary structure.

Sources: [pmca/commands/backup.py:1-18]()

## Integration with Other Systems

The Backup System is part of the Platform Management subsystem and integrates with:

1. **USB Communication System**: For transferring backup files between the computer and camera
2. **Shell System**: For retrieving backup files from the camera's file system
3. **Camera Tweaks**: For applying specific settings modifications based on backup file changes

```mermaid
graph LR
    subgraph "User Interfaces"
        CLI["pmca-console.py"]
    end
    
    subgraph "Backup System"
        BackupCommands["Backup Commands"]
        BackupParser["Backup Parser"]
        BackupFile["BackupFile Class"]
    end
    
    subgraph "Related Systems"
        USBSystem["USB Communication"]
        ShellSystem["Shell System"]
        TweakSystem["Camera Tweaks"]
    end
    
    CLI --> BackupCommands
    BackupCommands --> BackupParser
    BackupParser --> BackupFile
    
    USBSystem <--> BackupCommands
    ShellSystem <--> BackupCommands
    BackupFile <--> TweakSystem
```

Sources: [pmca/commands/backup.py:1-1](), [pmca/backup/__init__.py:1-3]()

## Summary

The Backup System provides a comprehensive solution for working with Sony camera settings by:

1. Parsing and validating the `Backup.bin` file format
2. Providing a high-level API for reading and modifying camera settings
3. Supporting property-specific attributes and reset capabilities
4. Handling checksum verification to maintain file integrity
5. Including command-line tools for backup file inspection

This system serves as the foundation for camera customization and tweaking capabilities in the Sony PMCA-RE toolkit.