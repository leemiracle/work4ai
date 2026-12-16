<!-- source: DeepWiki mcp.deepwiki.com · repo droidrun/mobilerun · page 3 Device Drivers and UI State · fetched 2026-11-16 -->

# Device Drivers and UI State

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [mobilerun/config_example.yaml](mobilerun/config_example.yaml)
- [mobilerun/config_manager/config_manager.py](mobilerun/config_manager/config_manager.py)
- [mobilerun/tools/driver/__init__.py](mobilerun/tools/driver/__init__.py)
- [mobilerun/tools/driver/base.py](mobilerun/tools/driver/base.py)
- [mobilerun/tools/driver/ios.py](mobilerun/tools/driver/ios.py)
- [mobilerun/tools/driver/visual_remote.py](mobilerun/tools/driver/visual_remote.py)
- [mobilerun/tools/helpers/__init__.py](mobilerun/tools/helpers/__init__.py)

</details>



The Mobilerun hardware abstraction layer provides a unified interface for interacting with diverse mobile platforms and remote environments. By decoupling the agent's logic from platform-specific communication protocols, the system can support Android, iOS, and generic vision-based backends through a consistent set of primitives.

### Device Abstraction Layer

The foundation of device interaction is the `DeviceDriver` base class [mobilerun/tools/driver/base.py:18-30](). This abstract interface defines the required capabilities for any hardware backend, including input actions (tap, swipe, type), app management, and state observation (screenshots, UI trees).

Each driver implementation explicitly declares its supported features via the `supported` set [mobilerun/tools/driver/base.py:29](), allowing the `ToolRegistry` to dynamically filter available tools based on the connected device's capabilities.

#### Hardware Abstraction Architecture
The following diagram illustrates how the `DeviceDriver` interface bridges high-level agent requests to platform-specific implementations.

**Driver Inheritance and Communication**
```mermaid
classDiagram
    class DeviceDriver {
        <<interface>>
        +platform: str
        +supported: set
        +connect()
        +tap(x, y)
        +screenshot()
        +get_ui_tree()
    }
    class AndroidDriver {
        +serial: str
        +portal_client: PortalClient
        +connect()
    }
    class IOSDriver {
        +url: str
        +connect()
        +discover_ios_portal()
    }
    class VisualRemoteDriver {
        +url: str
        +connect()
    }

    DeviceDriver <|-- AndroidDriver
    DeviceDriver <|-- IOSDriver
    DeviceDriver <|-- VisualRemoteDriver

    AndroidDriver ..> "ADB / TCP" : communicates
    IOSDriver ..> "HTTP REST" : communicates
    VisualRemoteDriver ..> "HTTP REST" : communicates
```
Sources: [mobilerun/tools/driver/base.py:18-141](), [mobilerun/tools/driver/android.py:3-20](), [mobilerun/tools/driver/ios.py:138-168](), [mobilerun/tools/driver/visual_remote.py:38-58]()

---

### Supported Drivers

#### Android Driver and Portal Client
The `AndroidDriver` is the primary backend, utilizing ADB (Android Debug Bridge) or TCP for communication. It relies on a specialized "Portal" APK installed on the device to expose advanced accessibility features and high-performance screen capture.
For details, see [Android Driver and Portal Client](#3.1).

#### iOS Driver
The `IOSDriver` provides support for Apple devices by communicating with an iOS Portal app via a RESTful HTTP API [mobilerun/tools/driver/ios.py:139-156](). It includes features like automatic portal discovery via port scanning [mobilerun/tools/driver/ios.py:65-113]().
For details, see [iOS Driver](#3.2).

#### Visual Remote Driver
The `VisualRemoteDriver` is a platform-agnostic backend designed for environments where only visual information (screenshots) and coordinate-based inputs are available [mobilerun/tools/driver/visual_remote.py:1-6](). It is commonly used for "Vision-Only" modes.
For details, see [Visual Remote Driver and Screenshot-Only Mode](#3.3).

---

### UI State and Coordinate Systems

The system manages the transition from raw device data to a structured `UIState` object used by the agents. A critical component of this process is the resolution of coordinate spaces.

While screenshots are captured in pixels, different platforms may require inputs in different units (e.g., iOS uses "points" [mobilerun/tools/driver/ios.py:128-135]()). The `DeviceDriver` handles this via `input_coordinate_size` [mobilerun/tools/driver/base.py:120-132](), ensuring that agent-generated coordinates are correctly mapped to the physical device screen.

**Coordinate and State Pipeline**
```mermaid
graph TD
    subgraph "Code Entity Space"
        A["DeviceDriver.screenshot()"] --> B["UIState"]
        C["DeviceDriver.get_ui_tree()"] --> B
        B --> D["StateProvider"]
    end

    subgraph "Coordinate Transformation"
        E["Raw Pixels"] -- "to_normalized()" --> F["Normalized [0-1000]"]
        F -- "to_absolute()" --> G["Input Coordinates (Points/Pixels)"]
    end

    B -.-> E
    G -.-> H["DeviceDriver.tap(x, y)"]
```
Sources: [mobilerun/tools/helpers/coordinate.py:4-9](), [mobilerun/tools/driver/base.py:120-132](), [mobilerun/config_example.yaml:21-24]()

#### UI State and Accessibility Tree
The `UIState` model aggregates the visual screenshot and the structural accessibility tree. It includes logic for `get_clear_point` to handle overlapping UI elements and coordinate scaling for resolution independence.
For details, see [UI State and Accessibility Tree](#3.4).

---

### Configuration Impact
Device behavior is governed by the `DeviceConfig` [mobilerun/config_manager/config_manager.py:139-148]() and `AgentConfig` [mobilerun/config_manager/config_manager.py:110-119]() classes. Key settings include:

| Setting | Code Reference | Description |
| :--- | :--- | :--- |
| `platform` | [DeviceConfig.platform]() | Sets the target OS ("android" or "ios"). |
| `use_normalized_coordinates` | [AgentConfig.use_normalized_coordinates]() | If true, agents operate on a 0-1000 scale regardless of resolution. |
| `vision_only` | [AgentConfig.vision_only]() | Disables UI tree parsing, forcing the agent to rely solely on screenshots. |
| `control_backend` | [DeviceConfig.control_backend]() | Overrides the default driver (e.g., forcing `visual-remote`). |

Sources: [mobilerun/config_manager/config_manager.py:110-148](), [mobilerun/config_example.yaml:7-24]()

---

