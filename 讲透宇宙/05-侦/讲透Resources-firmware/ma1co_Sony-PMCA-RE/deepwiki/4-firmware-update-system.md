<!-- source: DeepWiki mcp.deepwiki.com · repo ma1co/Sony-PMCA-RE · page 4 Firmware Update System · fetched 2026-11-16 -->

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

