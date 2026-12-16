<!-- source: DeepWiki mcp.deepwiki.com · repo lkimuk/ReArk · page 4 Device Runtime · fetched 2026-11-16 -->

# Device Runtime

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/controller/DeviceRuntimeController.cpp](src/controller/DeviceRuntimeController.cpp)
- [src/controller/DeviceRuntimeController.h](src/controller/DeviceRuntimeController.h)
- [src/core/CommandRunner.cpp](src/core/CommandRunner.cpp)
- [src/core/CommandRunner.h](src/core/CommandRunner.h)
- [src/ui/qml/ReArk/DeviceRuntimeWorkspace.qml](src/ui/qml/ReArk/DeviceRuntimeWorkspace.qml)
- [src/ui/qml/ReArk/Icon.qml](src/ui/qml/ReArk/Icon.qml)

</details>



The **Device Runtime** subsystem provides the bridge between the ReArk analysis environment and physical or emulated HarmonyOS NEXT devices. It manages the full lifecycle of device interaction, including package deployment (with automatic re-signing), UI automation, live screen monitoring, and log acquisition.

### Architecture Overview

The subsystem is organized into three distinct layers: a low-level communication backend, a UI automation service, and a high-level controller that orchestrates complex workflows like the "Rewrite-Sign-Install" pipeline.

Device Runtime System Components
```mermaid
graph TD
    subgraph "Code Entity Space"
        DRC["DeviceRuntimeController"]
        HDB["HdcDeviceBackend"]
        UAB["UiAutomationBackend"]
        CR["CommandRunner"]
        HPR["HarmonyPackageRewriter"]
        HHS["HarmonyHapSigner"]
    end

    subgraph "Natural Language Space"
        UI["Device Runtime Workspace (QML)"]
        HDC_EXE["hdc executable"]
        DEV["HarmonyOS Device"]
    end

    UI -- "invokes" --> DRC
    DRC -- "constructs requests" --> HDB
    DRC -- "constructs requests" --> UAB
    HDB -- "executes via" --> CR
    UAB -- "executes via" --> CR
    CR -- "spawns" --> HDC_EXE
    HDC_EXE -- "USB/TCP" --> DEV

    DRC -- "coordinates" --> HPR
    DRC -- "coordinates" --> HHS
```
**Sources:** [src/controller/DeviceRuntimeController.h:43-66](), [src/device/HdcDeviceBackend.h:24-95](), [src/ui/qml/ReArk/DeviceRuntimeWorkspace.qml:9-24]()

---

### HdcDeviceBackend: Device Communication
The `HdcDeviceBackend` class is responsible for generating structured `CommandRequest` objects for the `hdc` (HarmonyOS Device Connector) command-line tool. It abstracts the syntax for device listing, file transfers, and shell execution.

Key capabilities include:
*   **Target Management:** Parsing `hdc list targets` output into `HdcDeviceTarget` structures [src/device/HdcDeviceBackend.cpp:122-130]().
*   **Command Pipeline:** Generating specific argument lists for `install`, `uninstall`, `hilog`, and `aa start` commands [src/device/HdcDeviceBackend.cpp:146-202]().
*   **Failure Classification:** Heuristically analyzing command output to identify specific failure modes like `VersionDowngrade` or `SignatureRejected` [src/device/HdcDeviceBackend.h:16-22]().

For details, see [HdcDeviceBackend: Device Communication](#4.1).

**Sources:** [src/device/HdcDeviceBackend.h:24-95](), [src/tests/HdcDeviceBackendTest.cpp:25-160]()

---

### UiAutomationBackend: UI Inspection and Input
The `UiAutomationBackend` provides specialized methods for interacting with the HarmonyOS UI framework. It relies on `hdc shell` commands to dump layout hierarchies and inject input events.

Key capabilities include:
*   **Layout Inspection:** Requesting UI tree dumps and parsing them into searchable `UiAutomationNode` objects.
*   **Input Simulation:** Generating commands for `tap`, `swipe`, and `uinput` text injection [src/controller/DeviceRuntimeController.h:110-115]().
*   **Node Selection:** Matching UI elements based on properties like text, ID, or bounds.

For details, see [UiAutomationBackend: UI Inspection and Input](#4.2).

**Sources:** [src/controller/DeviceRuntimeController.h:59-62](), [src/controller/DeviceRuntimeController.h:108-115]()

---

### DeviceRuntimeController and Workspace UI
The `DeviceRuntimeController` acts as the central coordinator. It maintains the state of the currently selected device and manages the asynchronous execution of runtime operations.

#### The Installation Pipeline
One of the most complex workflows managed by the controller is the installation of third-party or modified HAPs, which often requires re-signing to match the device's UDID.

Installation Workflow Logic
```mermaid
stateDiagram-v2
    [*] --> Idle
    Idle --> Probing : "installPackage(path)"
    Probing --> DirectInstall : "Signature Valid"
    Probing --> RequestResign : "Signature Mismatch"
    RequestResign --> Rewriting : "approveResignInstall()"
    Rewriting --> Signing : "rewriteBundleIdentity()"
    Signing --> SignedInstall : "signCommand()"
    SignedInstall --> Installed
    DirectInstall --> Installed
    Installed --> [*]

    state Probing {
        direction LR
        HdcInstall --> ClassifyError
    }
```
**Sources:** [src/controller/DeviceRuntimeController.h:18-41](), [src/controller/DeviceRuntimeController.cpp:52-81](), [src/controller/DeviceRuntimeController.cpp:100-104]()

#### Runtime Monitoring
The controller supports a "Live View" mode using a high-frequency screenshot and UI layout refresh timer (`startScreenRefresh`) [src/controller/DeviceRuntimeController.h:116-117](). This allows the `DeviceRuntimeWorkspace.qml` to display a real-time representation of the device screen with interactive UI node overlays.

For details, see [DeviceRuntimeController and Workspace UI](#4.3).

**Sources:** [src/controller/DeviceRuntimeController.h:93-96](), [src/ui/qml/ReArk/DeviceRuntimeWorkspace.qml:25-30](), [src/ui/qml/ReArk/DeviceRuntimeWorkspace.qml:127-145]()

---

