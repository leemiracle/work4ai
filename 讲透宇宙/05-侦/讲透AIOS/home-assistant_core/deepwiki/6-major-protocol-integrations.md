<!-- source: DeepWiki mcp.deepwiki.com · repo home-assistant/core · page 6 Major Protocol Integrations · fetched 2026-11-16 -->

# Major Protocol Integrations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [homeassistant/components/mqtt/__init__.py](homeassistant/components/mqtt/__init__.py)
- [homeassistant/components/mqtt/abbreviations.py](homeassistant/components/mqtt/abbreviations.py)
- [homeassistant/components/mqtt/client.py](homeassistant/components/mqtt/client.py)
- [homeassistant/components/mqtt/config_flow.py](homeassistant/components/mqtt/config_flow.py)
- [homeassistant/components/mqtt/config_integration.py](homeassistant/components/mqtt/config_integration.py)
- [homeassistant/components/mqtt/const.py](homeassistant/components/mqtt/const.py)
- [homeassistant/components/mqtt/debug_info.py](homeassistant/components/mqtt/debug_info.py)
- [homeassistant/components/mqtt/device_automation.py](homeassistant/components/mqtt/device_automation.py)
- [homeassistant/components/mqtt/device_tracker.py](homeassistant/components/mqtt/device_tracker.py)
- [homeassistant/components/mqtt/device_trigger.py](homeassistant/components/mqtt/device_trigger.py)
- [homeassistant/components/mqtt/discovery.py](homeassistant/components/mqtt/discovery.py)
- [homeassistant/components/mqtt/entity.py](homeassistant/components/mqtt/entity.py)
- [homeassistant/components/mqtt/models.py](homeassistant/components/mqtt/models.py)
- [homeassistant/components/mqtt/strings.json](homeassistant/components/mqtt/strings.json)
- [homeassistant/components/mqtt/subscription.py](homeassistant/components/mqtt/subscription.py)
- [homeassistant/components/mqtt/tag.py](homeassistant/components/mqtt/tag.py)
- [homeassistant/components/mqtt/util.py](homeassistant/components/mqtt/util.py)
- [homeassistant/components/zha/__init__.py](homeassistant/components/zha/__init__.py)
- [homeassistant/components/zha/api.py](homeassistant/components/zha/api.py)
- [homeassistant/components/zha/binary_sensor.py](homeassistant/components/zha/binary_sensor.py)
- [homeassistant/components/zha/button.py](homeassistant/components/zha/button.py)
- [homeassistant/components/zha/climate.py](homeassistant/components/zha/climate.py)
- [homeassistant/components/zha/config_flow.py](homeassistant/components/zha/config_flow.py)
- [homeassistant/components/zha/const.py](homeassistant/components/zha/const.py)
- [homeassistant/components/zha/cover.py](homeassistant/components/zha/cover.py)
- [homeassistant/components/zha/device_action.py](homeassistant/components/zha/device_action.py)
- [homeassistant/components/zha/device_tracker.py](homeassistant/components/zha/device_tracker.py)
- [homeassistant/components/zha/device_trigger.py](homeassistant/components/zha/device_trigger.py)
- [homeassistant/components/zha/diagnostics.py](homeassistant/components/zha/diagnostics.py)
- [homeassistant/components/zha/entity.py](homeassistant/components/zha/entity.py)
- [homeassistant/components/zha/fan.py](homeassistant/components/zha/fan.py)
- [homeassistant/components/zha/helpers.py](homeassistant/components/zha/helpers.py)
- [homeassistant/components/zha/icons.json](homeassistant/components/zha/icons.json)
- [homeassistant/components/zha/light.py](homeassistant/components/zha/light.py)
- [homeassistant/components/zha/lock.py](homeassistant/components/zha/lock.py)
- [homeassistant/components/zha/manifest.json](homeassistant/components/zha/manifest.json)
- [homeassistant/components/zha/number.py](homeassistant/components/zha/number.py)
- [homeassistant/components/zha/radio_manager.py](homeassistant/components/zha/radio_manager.py)
- [homeassistant/components/zha/select.py](homeassistant/components/zha/select.py)
- [homeassistant/components/zha/sensor.py](homeassistant/components/zha/sensor.py)
- [homeassistant/components/zha/strings.json](homeassistant/components/zha/strings.json)
- [homeassistant/components/zha/switch.py](homeassistant/components/zha/switch.py)
- [homeassistant/components/zha/update.py](homeassistant/components/zha/update.py)
- [homeassistant/components/zha/websocket_api.py](homeassistant/components/zha/websocket_api.py)
- [tests/components/mqtt/conftest.py](tests/components/mqtt/conftest.py)
- [tests/components/mqtt/test_client.py](tests/components/mqtt/test_client.py)
- [tests/components/mqtt/test_config_flow.py](tests/components/mqtt/test_config_flow.py)
- [tests/components/mqtt/test_device_tracker.py](tests/components/mqtt/test_device_tracker.py)
- [tests/components/mqtt/test_device_trigger.py](tests/components/mqtt/test_device_trigger.py)
- [tests/components/mqtt/test_discovery.py](tests/components/mqtt/test_discovery.py)
- [tests/components/mqtt/test_init.py](tests/components/mqtt/test_init.py)
- [tests/components/mqtt/test_mixins.py](tests/components/mqtt/test_mixins.py)
- [tests/components/mqtt/test_tag.py](tests/components/mqtt/test_tag.py)
- [tests/components/mqtt/test_util.py](tests/components/mqtt/test_util.py)
- [tests/components/zha/common.py](tests/components/zha/common.py)
- [tests/components/zha/conftest.py](tests/components/zha/conftest.py)
- [tests/components/zha/data.py](tests/components/zha/data.py)
- [tests/components/zha/snapshots/test_diagnostics.ambr](tests/components/zha/snapshots/test_diagnostics.ambr)
- [tests/components/zha/test_alarm_control_panel.py](tests/components/zha/test_alarm_control_panel.py)
- [tests/components/zha/test_api.py](tests/components/zha/test_api.py)
- [tests/components/zha/test_binary_sensor.py](tests/components/zha/test_binary_sensor.py)
- [tests/components/zha/test_button.py](tests/components/zha/test_button.py)
- [tests/components/zha/test_climate.py](tests/components/zha/test_climate.py)
- [tests/components/zha/test_config_flow.py](tests/components/zha/test_config_flow.py)
- [tests/components/zha/test_cover.py](tests/components/zha/test_cover.py)
- [tests/components/zha/test_device_action.py](tests/components/zha/test_device_action.py)
- [tests/components/zha/test_device_tracker.py](tests/components/zha/test_device_tracker.py)
- [tests/components/zha/test_device_trigger.py](tests/components/zha/test_device_trigger.py)
- [tests/components/zha/test_diagnostics.py](tests/components/zha/test_diagnostics.py)
- [tests/components/zha/test_entity.py](tests/components/zha/test_entity.py)
- [tests/components/zha/test_fan.py](tests/components/zha/test_fan.py)
- [tests/components/zha/test_helpers.py](tests/components/zha/test_helpers.py)
- [tests/components/zha/test_init.py](tests/components/zha/test_init.py)
- [tests/components/zha/test_light.py](tests/components/zha/test_light.py)
- [tests/components/zha/test_lock.py](tests/components/zha/test_lock.py)
- [tests/components/zha/test_number.py](tests/components/zha/test_number.py)
- [tests/components/zha/test_select.py](tests/components/zha/test_select.py)
- [tests/components/zha/test_sensor.py](tests/components/zha/test_sensor.py)
- [tests/components/zha/test_siren.py](tests/components/zha/test_siren.py)
- [tests/components/zha/test_switch.py](tests/components/zha/test_switch.py)
- [tests/components/zha/test_update.py](tests/components/zha/test_update.py)
- [tests/components/zha/test_websocket_api.py](tests/components/zha/test_websocket_api.py)

</details>



This page documents the major communication protocol integrations in Home Assistant. These integrations enable Home Assistant to communicate with devices using different wireless and wired protocols, serving as bridges between the Home Assistant core and the physical smart home ecosystem.

As a PARENT page, this document provides a high-level overview of each major protocol architecture. For deeper technical details, refer to the corresponding child pages.

## Overview of Protocol Integrations

Protocol integrations are specialized components that handle communication with devices using specific protocols. They provide standardized interfaces for device discovery, setup, and ongoing communication while abstracting the protocol-specific details from the rest of Home Assistant.

The major protocol integrations include:

| Protocol | Component | Primary Use Case | Detail Page |
|----------|-----------|------------------|-------------|
| **MQTT** | `mqtt` | Pub/sub messaging, DIY devices, Tasmota/Zigbee2MQTT | [MQTT Integration](#6.1) |
| **ZHA (Zigbee)** | `zha` | Low-power mesh devices, sensors, bulbs | [ZHA (Zigbee) Integration](#6.2) |
| **Z-Wave JS** | `zwave_js` | Reliable mesh networking, security devices | [Z-Wave JS Integration](#6.3) |
| **Matter** | `matter` | New industry standard for local IP-based control | [Matter and HomeKit](#6.4) |
| **HomeKit** | `homekit` | Apple ecosystem bridging and device control | [Matter and HomeKit](#6.4) |
| **Cloud** | `cloud` | Nabu Casa, Alexa, and Google Assistant | [Cloud and Voice Platforms](#6.5) |
| **KNX** | `knx` | Wired building automation | [KNX and Wired Bus Protocols](#6.6) |

Sources:
- [homeassistant/components/mqtt/__init__.py:80-86]()
- [homeassistant/components/zha/manifest.json:2-3]()

## Common Integration Architecture Patterns

All major protocol integrations share common architectural patterns while handling protocol-specific communication details. They typically involve a `ConfigFlow` for onboarding and a specialized client or gateway manager to handle the underlying network connection.

### Protocol Integration Architecture
```mermaid
graph TB
    subgraph "Integration Layer"
        ConfigFlow["ConfigFlow (DataEntryFlow)"]
        ClientManager["AsyncMQTTClient / Gateway"]
        Discovery["discovery.async_start"]
        EntityPlatforms["EntityPlatforms / Sensor"]
    end
    
    subgraph "External Protocol Layer"
        ProtocolDevices["Physical Devices (Zigbee/Z-Wave/Matter)"]
        Hub["Broker / Server (Mosquitto / zwave-js-server)"]
    end
    
    subgraph "Home Assistant Core"
        EntityRegistry["EntityRegistry"]
        DeviceRegistry["DeviceRegistry"]
        EventBus["EventBus"]
    end
    
    ConfigFlow --> ClientManager
    ClientManager <--> Hub
    Hub <--> ProtocolDevices
    ClientManager <--> ProtocolDevices
    
    Discovery --> DeviceRegistry
    Discovery --> EntityPlatforms
    EntityPlatforms --> EntityRegistry
    EntityPlatforms --> EventBus
    
    ConfigFlow --> Discovery
```

Sources:
- [homeassistant/components/mqtt/config_flow.py:60-65]()
- [homeassistant/components/mqtt/client.py:41-49]()
- [homeassistant/components/mqtt/discovery.py:43-49]()
- [homeassistant/components/zha/sensor.py:78-83]()

### Integration Component-to-Code Mapping
```mermaid
graph LR
    subgraph "Natural Language Space"
        NC[""Configuration Flow""]
        ND[""Automatic Discovery""]
        NE[""Entity Platforms""]
    end

    subgraph "Code Entity Space"
        CC[""ConfigFlow (`config_flow.py`)""]
        CD[""async_start (`discovery.py`)""]
        CE[""Sensor (`sensor.py`)""]
    end

    NC --> CC
    ND --> CD
    NE --> CE
```

Sources:
- [homeassistant/components/mqtt/config_flow.py:60-65]()
- [homeassistant/components/mqtt/discovery.py:43-49]()
- [homeassistant/components/zha/sensor.py:78-83]()

## MQTT Integration Overview

MQTT (Message Queuing Telemetry Transport) uses a publish/subscribe messaging pattern through a central broker. The integration is implemented in the `mqtt` component (`homeassistant/components/mqtt`), using an `AsyncMQTTClient` wrapper around `paho-mqtt` for connection management.

The system relies heavily on **Discovery** (`homeassistant/components/mqtt/discovery.py`), where devices publish their configuration to a specific topic prefix (defaulting to `homeassistant/`) to be automatically discovered and instantiated as entities. Message templating is handled by `MqttValueTemplate` and `MqttCommandTemplate` classes.

### MQTT Communication Bridge
```mermaid
graph LR
    Device["MQTT Device"] --> Broker["MQTT Broker"]
    Broker --> MQTTClient["MQTT Client Manager"]
    MQTTClient --> Discovery["async_start"]
    Discovery --> Platforms["Entity Platforms"]
    
    MQTTClient --> AsyncPublish["async_publish"]
    AsyncSubscribe["async_subscribe"] --> MQTTClient
```

For details, see [MQTT Integration](#6.1).

Sources:
- [homeassistant/components/mqtt/client.py:150-165]()
- [homeassistant/components/mqtt/discovery.py:43-49]()
- [homeassistant/components/mqtt/__init__.py:41-49]()
- [homeassistant/components/mqtt/models.py:90-94]()

## ZHA (Zigbee Home Automation) Integration Overview

ZHA provides Zigbee protocol support using the `zigpy` library. It manages Zigbee coordinators (USB sticks or network gateways) via `radio_manager.py` and maps Zigbee Clusters (ZCL) directly to Home Assistant entities. The `manifest.json` defines supported USB devices and `zeroconf` entries for network coordinators [homeassistant/components/zha/manifest.json:27-154]().

### ZHA Entity Mapping
```mermaid
graph TD
    ZIGPY["ControllerApplication"] --> ZHA_GW["ZHAGateway"]
    ZHA_GW --> ZHA_DEV["ZHADevice"]
    ZHA_DEV --> CLUSTER["ZCL Cluster (OnOff)"]
    CLUSTER --> HA_ENT["Sensor / Light"]
```

ZHA supports a wide array of hardware and provides a "Quirks" system (`zha-quirks` library) to handle non-standard device implementations.

For details, see [ZHA (Zigbee) Integration](#6.2).

Sources:
- [homeassistant/components/zha/__init__.py]()
- [homeassistant/components/zha/manifest.json:27-154]()
- [homeassistant/components/zha/sensor.py:98-111]()

## Z-Wave JS Integration Overview

Z-Wave JS provides Z-Wave support by connecting to an external `zwave-js-server` via WebSockets. This decoupled architecture allows the Z-Wave network to remain stable even when Home Assistant restarts. The `zwave_js_server` library handles the WebSocket communication and protocol parsing.

The integration uses a discovery system that maps Z-Wave "Value IDs" to Home Assistant entities based on the device's Command Classes. The `config_flow.py` manages the setup, including add-on management and migration of controllers.

For details, see [Z-Wave JS Integration](#6.3).

Sources:
- [homeassistant/components/zwave_js/manifest.json]()

## Matter and HomeKit

### Matter
Matter is the industry standard for smart home interoperability. Home Assistant's implementation uses the `python-matter-server` to communicate with Matter fabrics over IP (Wi-Fi or Thread). It uses an adapter pattern to map Matter clusters to HA entities.

### HomeKit
Home Assistant supports HomeKit in two ways:
1. **HomeKit Controller**: Allows HA to pair with and control HomeKit-compatible accessories locally.
2. **HomeKit Bridge**: Exposes Home Assistant entities to the Apple Home app, allowing control via Siri and Apple devices.

For details, see [Matter and HomeKit](#6.4).

Sources:
- [homeassistant/components/matter/__init__.py]()

## Cloud and Voice Platforms

The `cloud` integration, powered by Nabu Casa, provides a secure tunnel for remote access and simplifies connection to voice assistants.

- **Alexa / Google Assistant**: The `alexa` and `google_assistant` components handle the mapping of Home Assistant entities to "Smart Home Traits" or "Capabilities" expected by the cloud providers.
- **Webhooks**: Cloud-to-local communication is handled via encrypted webhooks managed by the cloud component.

For details, see [Cloud and Voice Platforms](#6.5).

Sources:
- [homeassistant/components/mqtt/config_flow.py:143-144]()

## KNX and Wired Bus Protocols

The KNX integration leverages the `xknx` library to communicate with KNX installations. It supports both YAML-based and UI-based entity configuration and handles telegrams for device communication.

Beyond KNX, Home Assistant integrates with other wired and bus protocols such as Modbus, Velbus, LCN, and Insteon. These integrations follow YAML-schema-driven patterns for configuration, defining how physical addresses or registers map to Home Assistant entities.

For details, see [KNX and Wired Bus Protocols](#6.6).

Sources:
- [homeassistant/components/knx/__init__.py]()

## Integration Discovery Patterns

Protocol integrations use various discovery mechanisms to automatically detect hardware and devices.

| Protocol | Discovery Methods | Implementation |
|----------|-------------------|----------------|
| **MQTT** | Topic-based regex | `mqtt.discovery.TOPIC_MATCHER` [homeassistant/components/mqtt/discovery.py:75-78]() |
| **ZHA** | USB VID/PID, Zeroconf | `zha.manifest.json` [homeassistant/components/zha/manifest.json:29-154]() |
| **Z-Wave JS** | USB VID/PID, Zeroconf | `zwave_js.manifest.json` |
| **Matter** | mDNS / Bluetooth | `python-matter-server` |
| **HomeKit** | Zeroconf (`_hap._tcp`) | `homekit_controller` |

Sources:
- [homeassistant/components/mqtt/discovery.py:75-78]()
- [homeassistant/components/zha/manifest.json:29-154]()

---

