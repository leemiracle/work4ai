<!-- source: DeepWiki mcp.deepwiki.com · repo home-assistant/core · page 7 Example Device Integrations · fetched 2026-11-16 -->

# Example Integrations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [homeassistant/components/assist_pipeline/repair_flows.py](homeassistant/components/assist_pipeline/repair_flows.py)
- [homeassistant/components/bthome/repairs.py](homeassistant/components/bthome/repairs.py)
- [homeassistant/components/esphome/__init__.py](homeassistant/components/esphome/__init__.py)
- [homeassistant/components/esphome/alarm_control_panel.py](homeassistant/components/esphome/alarm_control_panel.py)
- [homeassistant/components/esphome/binary_sensor.py](homeassistant/components/esphome/binary_sensor.py)
- [homeassistant/components/esphome/button.py](homeassistant/components/esphome/button.py)
- [homeassistant/components/esphome/climate.py](homeassistant/components/esphome/climate.py)
- [homeassistant/components/esphome/config_flow.py](homeassistant/components/esphome/config_flow.py)
- [homeassistant/components/esphome/const.py](homeassistant/components/esphome/const.py)
- [homeassistant/components/esphome/coordinator.py](homeassistant/components/esphome/coordinator.py)
- [homeassistant/components/esphome/cover.py](homeassistant/components/esphome/cover.py)
- [homeassistant/components/esphome/dashboard.py](homeassistant/components/esphome/dashboard.py)
- [homeassistant/components/esphome/diagnostics.py](homeassistant/components/esphome/diagnostics.py)
- [homeassistant/components/esphome/entity.py](homeassistant/components/esphome/entity.py)
- [homeassistant/components/esphome/entry_data.py](homeassistant/components/esphome/entry_data.py)
- [homeassistant/components/esphome/fan.py](homeassistant/components/esphome/fan.py)
- [homeassistant/components/esphome/ffmpeg_proxy.py](homeassistant/components/esphome/ffmpeg_proxy.py)
- [homeassistant/components/esphome/light.py](homeassistant/components/esphome/light.py)
- [homeassistant/components/esphome/lock.py](homeassistant/components/esphome/lock.py)
- [homeassistant/components/esphome/manager.py](homeassistant/components/esphome/manager.py)
- [homeassistant/components/esphome/manifest.json](homeassistant/components/esphome/manifest.json)
- [homeassistant/components/esphome/media_player.py](homeassistant/components/esphome/media_player.py)
- [homeassistant/components/esphome/number.py](homeassistant/components/esphome/number.py)
- [homeassistant/components/esphome/repairs.py](homeassistant/components/esphome/repairs.py)
- [homeassistant/components/esphome/sensor.py](homeassistant/components/esphome/sensor.py)
- [homeassistant/components/esphome/serial_proxy.py](homeassistant/components/esphome/serial_proxy.py)
- [homeassistant/components/esphome/strings.json](homeassistant/components/esphome/strings.json)
- [homeassistant/components/esphome/switch.py](homeassistant/components/esphome/switch.py)
- [homeassistant/components/esphome/update.py](homeassistant/components/esphome/update.py)
- [homeassistant/components/esphome/websocket_api.py](homeassistant/components/esphome/websocket_api.py)
- [homeassistant/components/shelly/__init__.py](homeassistant/components/shelly/__init__.py)
- [homeassistant/components/shelly/binary_sensor.py](homeassistant/components/shelly/binary_sensor.py)
- [homeassistant/components/shelly/button.py](homeassistant/components/shelly/button.py)
- [homeassistant/components/shelly/climate.py](homeassistant/components/shelly/climate.py)
- [homeassistant/components/shelly/config_flow.py](homeassistant/components/shelly/config_flow.py)
- [homeassistant/components/shelly/const.py](homeassistant/components/shelly/const.py)
- [homeassistant/components/shelly/coordinator.py](homeassistant/components/shelly/coordinator.py)
- [homeassistant/components/shelly/cover.py](homeassistant/components/shelly/cover.py)
- [homeassistant/components/shelly/diagnostics.py](homeassistant/components/shelly/diagnostics.py)
- [homeassistant/components/shelly/entity.py](homeassistant/components/shelly/entity.py)
- [homeassistant/components/shelly/event.py](homeassistant/components/shelly/event.py)
- [homeassistant/components/shelly/icons.json](homeassistant/components/shelly/icons.json)
- [homeassistant/components/shelly/light.py](homeassistant/components/shelly/light.py)
- [homeassistant/components/shelly/manifest.json](homeassistant/components/shelly/manifest.json)
- [homeassistant/components/shelly/number.py](homeassistant/components/shelly/number.py)
- [homeassistant/components/shelly/sensor.py](homeassistant/components/shelly/sensor.py)
- [homeassistant/components/shelly/services.py](homeassistant/components/shelly/services.py)
- [homeassistant/components/shelly/services.yaml](homeassistant/components/shelly/services.yaml)
- [homeassistant/components/shelly/strings.json](homeassistant/components/shelly/strings.json)
- [homeassistant/components/shelly/switch.py](homeassistant/components/shelly/switch.py)
- [homeassistant/components/shelly/update.py](homeassistant/components/shelly/update.py)
- [homeassistant/components/shelly/utils.py](homeassistant/components/shelly/utils.py)
- [tests/components/assist_pipeline/test_repair_flows.py](tests/components/assist_pipeline/test_repair_flows.py)
- [tests/components/esphome/conftest.py](tests/components/esphome/conftest.py)
- [tests/components/esphome/snapshots/test_climate.ambr](tests/components/esphome/snapshots/test_climate.ambr)
- [tests/components/esphome/snapshots/test_diagnostics.ambr](tests/components/esphome/snapshots/test_diagnostics.ambr)
- [tests/components/esphome/test_alarm_control_panel.py](tests/components/esphome/test_alarm_control_panel.py)
- [tests/components/esphome/test_binary_sensor.py](tests/components/esphome/test_binary_sensor.py)
- [tests/components/esphome/test_button.py](tests/components/esphome/test_button.py)
- [tests/components/esphome/test_climate.py](tests/components/esphome/test_climate.py)
- [tests/components/esphome/test_config_flow.py](tests/components/esphome/test_config_flow.py)
- [tests/components/esphome/test_cover.py](tests/components/esphome/test_cover.py)
- [tests/components/esphome/test_dashboard.py](tests/components/esphome/test_dashboard.py)
- [tests/components/esphome/test_diagnostics.py](tests/components/esphome/test_diagnostics.py)
- [tests/components/esphome/test_entity.py](tests/components/esphome/test_entity.py)
- [tests/components/esphome/test_entry_data.py](tests/components/esphome/test_entry_data.py)
- [tests/components/esphome/test_fan.py](tests/components/esphome/test_fan.py)
- [tests/components/esphome/test_ffmpeg_proxy.py](tests/components/esphome/test_ffmpeg_proxy.py)
- [tests/components/esphome/test_light.py](tests/components/esphome/test_light.py)
- [tests/components/esphome/test_lock.py](tests/components/esphome/test_lock.py)
- [tests/components/esphome/test_manager.py](tests/components/esphome/test_manager.py)
- [tests/components/esphome/test_media_player.py](tests/components/esphome/test_media_player.py)
- [tests/components/esphome/test_number.py](tests/components/esphome/test_number.py)
- [tests/components/esphome/test_repairs.py](tests/components/esphome/test_repairs.py)
- [tests/components/esphome/test_sensor.py](tests/components/esphome/test_sensor.py)
- [tests/components/esphome/test_serial_proxy.py](tests/components/esphome/test_serial_proxy.py)
- [tests/components/esphome/test_switch.py](tests/components/esphome/test_switch.py)
- [tests/components/esphome/test_update.py](tests/components/esphome/test_update.py)
- [tests/components/esphome/test_websocket_api.py](tests/components/esphome/test_websocket_api.py)
- [tests/components/shelly/__init__.py](tests/components/shelly/__init__.py)
- [tests/components/shelly/conftest.py](tests/components/shelly/conftest.py)
- [tests/components/shelly/fixtures/fk-06x_gen3_irrigation.json](tests/components/shelly/fixtures/fk-06x_gen3_irrigation.json)
- [tests/components/shelly/fixtures/wall_display_xl.json](tests/components/shelly/fixtures/wall_display_xl.json)
- [tests/components/shelly/snapshots/test_button.ambr](tests/components/shelly/snapshots/test_button.ambr)
- [tests/components/shelly/snapshots/test_devices.ambr](tests/components/shelly/snapshots/test_devices.ambr)
- [tests/components/shelly/snapshots/test_number.ambr](tests/components/shelly/snapshots/test_number.ambr)
- [tests/components/shelly/snapshots/test_sensor.ambr](tests/components/shelly/snapshots/test_sensor.ambr)
- [tests/components/shelly/snapshots/test_switch.ambr](tests/components/shelly/snapshots/test_switch.ambr)
- [tests/components/shelly/test_binary_sensor.py](tests/components/shelly/test_binary_sensor.py)
- [tests/components/shelly/test_button.py](tests/components/shelly/test_button.py)
- [tests/components/shelly/test_climate.py](tests/components/shelly/test_climate.py)
- [tests/components/shelly/test_config_flow.py](tests/components/shelly/test_config_flow.py)
- [tests/components/shelly/test_coordinator.py](tests/components/shelly/test_coordinator.py)
- [tests/components/shelly/test_cover.py](tests/components/shelly/test_cover.py)
- [tests/components/shelly/test_devices.py](tests/components/shelly/test_devices.py)
- [tests/components/shelly/test_diagnostics.py](tests/components/shelly/test_diagnostics.py)
- [tests/components/shelly/test_event.py](tests/components/shelly/test_event.py)
- [tests/components/shelly/test_init.py](tests/components/shelly/test_init.py)
- [tests/components/shelly/test_light.py](tests/components/shelly/test_light.py)
- [tests/components/shelly/test_number.py](tests/components/shelly/test_number.py)
- [tests/components/shelly/test_sensor.py](tests/components/shelly/test_sensor.py)
- [tests/components/shelly/test_services.py](tests/components/shelly/test_services.py)
- [tests/components/shelly/test_switch.py](tests/components/shelly/test_switch.py)
- [tests/components/shelly/test_update.py](tests/components/shelly/test_update.py)
- [tests/components/shelly/test_utils.py](tests/components/shelly/test_utils.py)

</details>



This page provides detailed examples of real-world device integrations to illustrate architectural patterns and best practices within the Home Assistant core. By examining mature integrations like **Shelly** and **ESPHome**, developers can understand how to handle diverse hardware generations, varied communication protocols, and high-performance entity management.

## Integration Comparison

The following table highlights the different architectural styles represented by these example integrations:

| Feature | Shelly Integration | ESPHome Integration |
|---------|--------------------|---------------------|
| **Primary Protocol** | CoAP (Gen1) / WebSocket (Gen2+) | Native API (Protocol Buffers) |
| **Update Style** | Local Push (CoAP/WS) + Polling | Local Push (State Subscriptions) |
| **Device Library** | `aioshelly` | `aioesphomeapi` |
| **IoT Class** | `local_push` | `local_push` |
| **Key Pattern** | Multiple Coordinators per Entry | Centralized Manager & State Subscriptions |
| **Special Features** | Sleeping device restoration | Bluetooth Proxy, Voice Satellite |

## Shelly Devices

The Shelly integration is a premier example of supporting a wide range of IoT hardware through evolving protocol standards. It demonstrates how a single integration can manage multiple device generations by switching between CoAP (Gen1) and RPC-based WebSockets (Gen2/Gen3).

Key architectural highlights include:
*   **Generation Detection**: Using `get_device_entry_gen` to branch setup logic between block-based and RPC-based devices [homeassistant/components/shelly/__init__.py:182-187]().
*   **Coordinator Diversity**: Utilizing `ShellyBlockCoordinator`, `ShellyRpcCoordinator`, and `ShellyRestCoordinator` to handle different data paths [homeassistant/components/shelly/coordinator.py:93-97]().
*   **Sleeping Support**: Implementing `RestoreSensor` patterns to maintain state for battery-powered devices that disconnect frequently [homeassistant/components/shelly/sensor.py:200-210]().
*   **Entity Setup**: Using helper setup functions like `async_setup_entry_block` and `async_setup_entry_rpc` to declaratively create entities based on device capabilities [homeassistant/components/shelly/entity.py:36-60]().

For details, see [Shelly Devices](#7.1).

Sources:
- [homeassistant/components/shelly/__init__.py:182-187]()
- [homeassistant/components/shelly/coordinator.py:93-97]()
- [homeassistant/components/shelly/sensor.py:200-210]()
- [homeassistant/components/shelly/entity.py:36-60]()

## ESPHome Integration

The ESPHome integration represents the "Native API" pattern, where Home Assistant communicates directly with firmware via a highly optimized, asynchronous protocol buffers API. It serves as a model for integrations requiring low latency and advanced features like remote logging and voice processing.

Key architectural highlights include:
*   **State Subscriptions**: Instead of traditional polling, it tracks granular states using `RuntimeEntryData` and `APIClient` [homeassistant/components/esphome/entry_data.py:173-197]().
*   **Manager Lifecycle**: The `ESPHomeManager` encapsulates the entire connection lifecycle, including reconnection logic and event dispatching [homeassistant/components/esphome/manager.py:136-140]().
*   **Infrastructure Extension**: Provides critical system features like **Bluetooth Proxy** and **Assist Satellite** voice support [homeassistant/components/esphome/__init__.py:96-99]().
*   **Dynamic Encryption**: Manages security via Noise protocol PSKs, including logic to clear dynamic keys during device removal [homeassistant/components/esphome/__init__.py:159-190]().

For details, see [ESPHome Integration](#7.2).

Sources:
- [homeassistant/components/esphome/entry_data.py:173-197]()
- [homeassistant/components/esphome/manager.py:136-140]()
- [homeassistant/components/esphome/__init__.py:96-99]()
- [homeassistant/components/esphome/__init__.py:159-190]()

## Cloud-Polling Hub Integrations

Cloud-polling hub integrations handle platforms where devices communicate primarily with a manufacturer cloud rather than locally. These integrations typically rely on OAuth2 for authentication, periodic REST polling via `DataUpdateCoordinator`, and snapshot-driven entity descriptions.

For details, see [Cloud-Polling Hub Integrations](#7.3).

Sources:
- [homeassistant/components/shelly/manifest.json:20-26]()

## Camera, Media and Network Integrations

Camera, media player, and complex network device integrations manage high-bandwidth streaming, real-time audio/video rendering, and browse-media capabilities. They use specialized infrastructure like proxy views, media sources, and push-event handlers.

For details, see [Camera, Media and Network Integrations](#7.4).

Sources:
- [homeassistant/components/esphome/manifest.json:8-10]()

## Integration Architecture Mapping

Title: "LogicToCodeEntityMapping"

```mermaid
flowchart LR
    subgraph "Natural Language Space"
        discovery["Device Discovery"]
        comms["Communication Protocol"]
        state["State Management"]
        entities["User-Facing Entities"]
    end

    subgraph "Code Entity Space"
        direction TB
        manifest["manifest.json (\"zeroconf/bluetooth\")"]
        client["APIClient / BlockDevice / RpcDevice"]
        coord["DataUpdateCoordinator / ESPHomeManager"]
        platforms["sensor.py / light.py / switch.py"]
    end

    discovery -.-> manifest
    comms -.-> client
    state -.-> coord
    entities -.-> platforms

    manifest -- "Triggers" --> flow["ConfigFlow"]
    flow -- "Creates" --> entry["ConfigEntry"]
    entry -- "Initializes" --> coord
    coord -- "Updates" --> platforms
```

Sources:
- [homeassistant/components/shelly/manifest.json:1-30]()
- [homeassistant/components/esphome/manager.py:136-140]()
- [homeassistant/components/shelly/sensor.py:1-20]()
- [homeassistant/components/esphome/entry_data.py:173-197]()

## Component Lifecycle Comparison

Title: "IntegrationLifecycleAndDataFlow"

```mermaid
sequenceDiagram
    participant HA as "HomeAssistant"
    participant CF as "ConfigFlow"
    participant Entry as "async_setup_entry"
    participant Mgr as "ESPHomeManager / ShellyCoordinatorBase"
    participant Dev as "Physical Device"

    HA->>CF: "Discovery (Zeroconf/mDNS/Bluetooth)"
    CF->>Dev: "Validate Credentials / Handshake"
    Dev-->>CF: "Success (Gen/Model Info)"
    CF->>HA: "Create ConfigEntry"
    HA->>Entry: "Initialize Integration"
    Entry->>Mgr: "Start Connection / Register Listeners"
    Mgr->>Dev: "Subscribe to States / Connect"
    Dev->>Mgr: "State Change Notification / Push Update"
    Mgr->>HA: "Update Entity State"
```

Sources:
- [homeassistant/components/shelly/__init__.py:166-188]()
- [homeassistant/components/esphome/__init__.py:111-140]()
- [homeassistant/components/shelly/coordinator.py:120-153]()
- [homeassistant/components/esphome/manager.py:136-140]()

---

