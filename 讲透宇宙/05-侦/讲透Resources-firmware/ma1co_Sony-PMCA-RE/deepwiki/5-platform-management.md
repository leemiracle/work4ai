<!-- source: DeepWiki mcp.deepwiki.com · repo ma1co/Sony-PMCA-RE · page 5 Platform Management · fetched 2026-11-16 -->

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

