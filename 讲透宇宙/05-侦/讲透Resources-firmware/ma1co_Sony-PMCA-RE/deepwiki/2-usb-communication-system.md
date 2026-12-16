<!-- source: DeepWiki mcp.deepwiki.com · repo ma1co/Sony-PMCA-RE · page 2 USB Communication System · fetched 2026-11-16 -->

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

