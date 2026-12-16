<!-- source: DeepWiki mcp.deepwiki.com · repo google/artemis · page 4 Android Device Layer · fetched 2026-11-19 -->

# Android Device Layer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [artemis/clients/ui_automator_client.py](artemis/clients/ui_automator_client.py)
- [artemis/drivers/factory.py](artemis/drivers/factory.py)
- [artemis/sdk/agent.py](artemis/sdk/agent.py)
- [artemis/utils/logger.py](artemis/utils/logger.py)

</details>



The **Android Device Layer** is the foundational subsystem responsible for physical and logical interaction with Android hardware or emulators. It provides a multi-tiered abstraction—from raw ADB shell commands to high-level UI element manipulation and continuous video stream management.

This layer ensures that the Artemis agents can perceive the screen, inject touch/keyboard events, and recover from system-level interruptions (like ANRs or system dialogs) without needing to understand the underlying protocol complexities.

## Driver & Controller Stack

Artemis uses a hierarchical approach to device interaction, separating low-level protocol handling from high-level automation logic.

*   **`BaseDeviceDriver`**: The abstract interface defining core capabilities like `tap`, `swipe`, `get_screen_data`, and `start_video_recording`.
*   **`AndroidAdbDriver`**: The primary implementation using `adbutils` and `UIAutomator2`. It handles raw ADB communication and coordinates between different capture methods [artemis/drivers/android/adb_driver.py:72-73]().
*   **`AndroidDeviceController`**: Orchestrates complex sequences, such as clipboard-based text injection to bypass IME limitations and managing recording sessions [artemis/controllers/android_controller.py:62-62]().
*   **`UnifiedMobileController`**: A high-level facade used by the agents to perform actions without worrying about the specific driver implementation [artemis/controllers/unified_controller.py:60-60]().
*   **`MockDeviceDriver`**: Used for testing and development, simulating device interactions without a physical device [artemis/drivers/mock/mock_driver.py:26-26]().
*   **Driver Factory**: The `create_driver` function in `artemis/drivers/factory.py` is responsible for instantiating the correct driver based on the `ArtemisContext` [artemis/drivers/factory.py:34-72]().

For details, see [Device Drivers & Controllers](#4.1).

### Natural Language to Code Entity Mapping: Actions
The following diagram illustrates how high-level intent is translated into specific code entities within the driver stack.

```mermaid
graph TD
    subgraph "Natural Language Space"
        A["'Tap the Search button'"]
        B["'Type Hello World'"]
    end

    subgraph "Code Entity Space"
        direction LR
        U["UnifiedMobileController.tap_element()"]
        C["AndroidDeviceController.input_text()"]
        D["AndroidAdbDriver.tap()"]
        E["adb shell input tap"]
        F["UIAutomatorClient.set_clipboard()"]
    end

    A --> U
    B --> C
    U --> D
    D --> E
    C --> F
    C -.->|"fallback"| E
```
**Sources:** [artemis/controllers/unified_controller.py:136-156](), [artemis/controllers/android_controller.py:159-191](), [artemis/drivers/android/adb_driver.py:228-245]()

---

## UIAutomator Client & Screen Data Pipeline

The **`UIAutomatorClient`** is the primary engine for "seeing" the device. It retrieves both the visual state (screenshot) and the structural state (XML hierarchy) of the current screen [artemis/clients/ui_automator_client.py:15-20]().

Key features include:
*   **Hierarchy Flattening**: Converts complex nested XML into a flat list of searchable elements [artemis/clients/ui_automator_client.py:76-95](). The `_parse_hierarchy_xml_to_elements` function handles this conversion [artemis/clients/ui_automator_client.py:80-160]().
*   **FastInputIME**: Uses a custom IME for high-speed text entry and special character handling.
*   **Conflict Resolution**: Automatically detects and handles conflicts with other automation tools like Maestro, specifically by checking for and uninstalling `dev.mobile.maestro` [artemis/clients/ui_automator_client.py:172-222]().
*   **`UIAutomatorScreenData`**: A Pydantic model representing the structured screen data, including base64 encoded screenshot, hierarchy XML, and flattened elements [artemis/clients/ui_automator_client.py:68-78]().

For details, see [UIAutomator Client & Screen Data Pipeline](#4.2).

---

## Video Recording & Segment Management

Artemis maintains a continuous video record of every task using `scrcpy`. Because Android `screenrecord` has a 3-minute limit and `scrcpy` recordings can break on screen rotation, Artemis implements a **Segment Management** system [artemis/utils/video.py:38-42]().

*   **`RecordingSession`**: Tracks active `scrcpy` processes and their associated metadata [artemis/utils/video.py:99-125]().
*   **Orientation Locking**: Uses `--capture-orientation=@` to ensure segments are recorded in their natural orientation [artemis/utils/video.py:50-78]().
*   **Normalization**: Uses FFmpeg to stitch disparate segments (portrait and landscape) into a single, browser-compatible MP4 for the UI and `VideoAnalyzer` [artemis/utils/video.py:192-208]().

For details, see [Video Recording & Segment Management](#4.3).

### Code Entity Mapping: Video Pipeline
This diagram bridges the visual recording concepts to the internal classes and utilities.

```mermaid
graph LR
    subgraph "Physical Device"
        S["Screen Stream"]
    end

    subgraph "Artemis Recording Logic"
        SC["build_scrcpy_record_command"]
        RS["RecordingSession"]
        NV["normalize_recording_to_mp4"]
    end

    subgraph "Data Storage"
        VRR["VideoRecordingRecord (DB)"]
        MP4["Final .mp4 File"]
    end

    S --> SC
    SC --> RS
    RS --> NV
    NV --> MP4
    NV --> VRR
```
**Sources:** [artemis/utils/video.py:50-78](), [artemis/utils/video.py:99-125](), [artemis/controllers/android_controller.py:42-42]()

---

## Device Runtime & Concurrency

To support multiple agents running on multiple devices simultaneously, Artemis manages a sophisticated runtime environment.

*   **`DevicePool`**: Discovers and allocates available ADB devices.
*   **`DeviceExecutionLock`**: A filesystem-based FIFO mutex that prevents multiple tasks from sending conflicting commands to the same serial number.
*   **`AwakeService`**: Ensures the device screen does not timeout during long-running autonomous tasks [artemis/runtime/awake_service.py]().
*   **Concurrency Modes**: Artemis supports different concurrency modes, configurable via `AgentConfig` [artemis/sdk/agent.py:166-167]().

For details, see [Device Runtime & Concurrency](#4.4).

---

## Accessibility Helper & ADB Tunneling

Artemis utilizes an on-device Android application, the **Artemis Accessibility Helper APK**, to enhance interaction capabilities. This helper provides advanced features beyond standard ADB and UIAutomator2, such as precise gesture control and direct access to the view hierarchy.

*   **Artemis Accessibility Service**: A Java-based Android service that runs on the device, providing functionalities like `HierarchyDumper` and `GestureController`.
*   **`AccessibilityClient`**: A Python client that communicates with the on-device helper.
*   **ADB Tunneling**: Communication between the Python client and the Java service is established over an ADB tunnel, typically using `adb forward tcp:local_port tcp:remote_port` to create a loopback connection.

For details, see [Accessibility Helper & ADB Tunneling](#4.5).

---

## Related Child Pages
*   [Device Drivers & Controllers](#4.1)
*   [UIAutomator Client & Screen Data Pipeline](#4.2)
*   [Video Recording & Segment Management](#4.3)
*   [Device Runtime & Concurrency](#4.4)
*   [Accessibility Helper & ADB Tunneling](#4.5)

---

