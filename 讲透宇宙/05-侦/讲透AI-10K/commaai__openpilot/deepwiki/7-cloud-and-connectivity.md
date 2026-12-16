<!-- source: DeepWiki mcp.deepwiki.com · repo commaai/openpilot · page 7 Cloud and Connectivity · fetched 2026-11-19 -->

# Cloud and Connectivity

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [openpilot/system/athena/athenad.py](openpilot/system/athena/athenad.py)
- [openpilot/system/athena/registration.py](openpilot/system/athena/registration.py)
- [openpilot/system/athena/rpc.py](openpilot/system/athena/rpc.py)
- [openpilot/system/loggerd/uploader.py](openpilot/system/loggerd/uploader.py)
- [openpilot/system/webrtc/device/video.py](openpilot/system/webrtc/device/video.py)
- [openpilot/system/webrtc/helpers.py](openpilot/system/webrtc/helpers.py)
- [openpilot/system/webrtc/tests/test_stream_session.py](openpilot/system/webrtc/tests/test_stream_session.py)
- [openpilot/system/webrtc/webrtcd.py](openpilot/system/webrtc/webrtcd.py)

</details>



The openpilot cloud and connectivity layer enables remote device management, data telemetry, and live interaction between the vehicle and the comma cloud infrastructure. This system is designed to operate over various network conditions, prioritizing critical data and maintaining security through authenticated communication channels.

## System Architecture

The connectivity stack is composed of three primary daemons that handle different aspects of geothermal and device-to-cloud relationships:

*   **`athenad`**: A WebSocket daemon maintaining a persistent connection to comma's servers for remote management and JSON-RPC command execution [openpilot/system/athena/athenad.py:51-52]().
*   **`uploader.py`**: A background process responsible for delivering drive logs and camera segments to cloud storage [openpilot/system/loggerd/uploader.py:74-79]().
*   **`webrtcd.py`**: A high-performance streaming daemon used for low-latency video and audio transmission using WebRTC [openpilot/system/webrtc/webrtcd.py:1-20]().

### Code Entity Map: Connectivity Layer

The following diagram illustrates the relationship between the primary connectivity processes and the external cloud entities they interact with, specifically highlighting the JSON-RPC dispatcher used in `athenad.py`.

```mermaid
graph TD
  subgraph "Device_openpilot" ["Device (openpilot)"]
    ATH["athenad.py (athenad)"]
    RPC["rpc.py (Dispatcher)"]
    UP["uploader.py (Uploader)"]
    WRTC["webrtcd.py (webrtcd)"]
    PM["Params (openpilot/common/params.py)"]
  end

  subgraph "Cloud_Infrastructure" ["Cloud (comma.ai / Azure)"]
    ATH_SRV["Athena Server (wss://athena.comma.ai)"]
    API["Api (openpilot/common/api.py)"]
    BLOB["Azure Blob Storage"]
  end

  ATH -- "WebSocket (JSON-RPC)" --> ATH_SRV
  ATH -- "uses" --> RPC
  ATH -- "get_key_pair" --> API
  UP -- "do_upload" --> API
  UP -- "PUT Logs" --> BLOB
  ATH -- "AthenadUploadQueue" --> PM
  WRTC -- "teleoprtc" --> ATH_SRV
  
  style RPC stroke-width:2px
```
Sources: [openpilot/system/athena/athenad.py:48-52](), [openpilot/system/athena/rpc.py:20-28](), [openpilot/system/loggerd/uploader.py:140-149](), [openpilot/system/webrtc/webrtcd.py:22-26]()

---

## Athena Remote Management

`athenad` acts as the primary gateway for remote interaction, maintaining a persistent WebSocket connection to `ATHENA_HOST` [openpilot/system/athena/athenad.py:51-52](). 

Key responsibilities include:
*   **JSON-RPC Dispatcher**: Handles remote requests using a minimal implementation of JSON-RPC 2.0 [openpilot/system/athena/rpc.py:5-7](). Supported methods include `echo` [openpilot/system/athena/athenad.py:137]().
*   **Persistent Parameters**: Uses the `Params` class to manage persistent state like `AthenadUploadQueue` [openpilot/system/athena/athenad.py:39](), [openpilot/system/athena/athenad.py:167-170]().
*   **Upload Management**: Maintains a `PriorityQueue` of `UploadItem` objects to manage data delivery, with support for priority levels where lower numbers indicate higher priority [openpilot/system/athena/athenad.py:109-129](), [openpilot/system/athena/athenad.py:140]().
*   **Device Registration**: The `registration.py` module handles the initial pairing of a device to a `DongleId` using `pilotauth` and RSA key pairs [openpilot/system/athena/registration.py:20-84]().

For details, see [Athena Remote Management](#7.1).

Sources: [openpilot/system/athena/athenad.py:39-170](), [openpilot/system/athena/rpc.py:5-28](), [openpilot/system/athena/registration.py:20-84]()

---

## Log Upload and Data Pipeline

The logging system ensures that driving data is safely offloaded from the device to prevent storage exhaustion while providing developers with data for model training and debugging.

*   **Uploader**: Monitors the log directory and uploads completed segments. It uses extended file attributes (specifically `user.upload`) to track upload status across reboots [openpilot/system/loggerd/uploader.py:23-24](), [openpilot/system/loggerd/uploader.py:74-115]().
*   **Priority Management**: Data is handled with specific Type of Service (ToS) settings, such as `UPLOAD_TOS` (0x20) for low-priority background traffic [openpilot/system/athena/athenad.py:72-86]().
*   **Cloud Notifications**: System events and upload exceptions are reported via `cloudlog` [openpilot/system/athena/athenad.py:45](), [openpilot/system/loggerd/uploader.py:20]().
*   **Registration Alerts**: If the device is not paired, the system triggers `Offroad_UnregisteredHardware` via the alert manager [openpilot/system/athena/registration.py:100-101]().

For details, see [Log Upload and Data Pipeline](#7.2).

Sources: [openpilot/system/athena/athenad.py:45-86](), [openpilot/system/athena/registration.py:100-101](), [openpilot/system/loggerd/uploader.py:20-115]()

---

## WebRTC and Body Teleop

The `webrtcd.py` daemon provides a low-latency pipeline for streaming video and bidirectional messaging, utilized for remote vehicle monitoring and the "Body" robot platform.

*   **LiveStream Tracks**: `LiveStreamVideoStreamTrack` manages the delivery of encoded video from `livestreamNarrowRoadEncodeData`, `livestreamWideRoadEncodeData`, and `livestreamCabinEncodeData` [openpilot/system/webrtc/device/video.py:33-38]().
*   **Bitrate Control**: `LivestreamBitrateController` dynamically adjusts video quality based on network packet loss [openpilot/system/webrtc/webrtcd.py:152-202]().
*   **Cereal Proxying**: `CerealOutgoingMessageProxy` and `CerealIncomingMessageProxy` bridge openpilot's internal `msgq` messages to the WebRTC data channels in JSON format [openpilot/system/webrtc/webrtcd.py:71-138]().
*   **Teleop Integration**: Integration with the `teleoprtc` library allows for secure SDP exchange and peer connection establishment [openpilot/system/webrtc/webrtcd.py:1-20]().

For details, see [WebRTC and Body Teleop](#7.3).

Sources: [openpilot/system/webrtc/webrtcd.py:71-202](), [openpilot/system/webrtc/device/video.py:33-38]()

---

## Shared Connectivity Utilities

Many connectivity features rely on the `Params` system for cross-process state management and the `Api` class for authenticated requests.

### Connectivity State Management

| Entity | Role | File Reference |
| :--- | :--- | :--- |
| `Params` | Persistent storage for upload queues and DongleId | [openpilot/common/params.py]() |
| `Api` | Handles RSA key pair retrieval and API token management | [openpilot/common/api.py]() |
| `UploadItem` | Dataclass representing a file pending cloud delivery | [openpilot/system/athena/athenad.py:109-125]() |
| `Dispatcher` | JSON-RPC method registry for remote commands | [openpilot/system/athena/rpc.py:20-28]() |

```mermaid
sequenceDiagram
    participant D as athenad.py
    participant P as Params
    participant C as Athena Server

    C->>D: JSON-RPC Call e.g. "echo"
    D->>D: rpc.py handle(raw)
    D-->>C: JSON-RPC Result
    Note over D,P: State Persistence
    D->>P: put("AthenadUploadQueue", items)
    P-->>D: UploadQueueCache.initialize(upload_queue)
```
Sources: [openpilot/system/athena/athenad.py:39-182](), [openpilot/system/athena/rpc.py:90-116]()

---

