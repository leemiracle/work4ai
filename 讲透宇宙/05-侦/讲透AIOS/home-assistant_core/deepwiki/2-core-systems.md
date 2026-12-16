<!-- source: DeepWiki mcp.deepwiki.com · repo home-assistant/core · page 2 Core Systems · fetched 2026-11-16 -->

# Core Systems

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [homeassistant/bootstrap.py](homeassistant/bootstrap.py)
- [homeassistant/components/config/area_registry.py](homeassistant/components/config/area_registry.py)
- [homeassistant/components/config/category_registry.py](homeassistant/components/config/category_registry.py)
- [homeassistant/components/config/config_entries.py](homeassistant/components/config/config_entries.py)
- [homeassistant/components/config/device_registry.py](homeassistant/components/config/device_registry.py)
- [homeassistant/components/config/entity_registry.py](homeassistant/components/config/entity_registry.py)
- [homeassistant/components/config/floor_registry.py](homeassistant/components/config/floor_registry.py)
- [homeassistant/components/config/label_registry.py](homeassistant/components/config/label_registry.py)
- [homeassistant/config.py](homeassistant/config.py)
- [homeassistant/config_entries.py](homeassistant/config_entries.py)
- [homeassistant/core.py](homeassistant/core.py)
- [homeassistant/data_entry_flow.py](homeassistant/data_entry_flow.py)
- [homeassistant/helpers/area_registry.py](homeassistant/helpers/area_registry.py)
- [homeassistant/helpers/category_registry.py](homeassistant/helpers/category_registry.py)
- [homeassistant/helpers/check_config.py](homeassistant/helpers/check_config.py)
- [homeassistant/helpers/data_entry_flow.py](homeassistant/helpers/data_entry_flow.py)
- [homeassistant/helpers/device_registry.py](homeassistant/helpers/device_registry.py)
- [homeassistant/helpers/entity.py](homeassistant/helpers/entity.py)
- [homeassistant/helpers/entity_component.py](homeassistant/helpers/entity_component.py)
- [homeassistant/helpers/entity_platform.py](homeassistant/helpers/entity_platform.py)
- [homeassistant/helpers/entity_registry.py](homeassistant/helpers/entity_registry.py)
- [homeassistant/helpers/field_visibility.py](homeassistant/helpers/field_visibility.py)
- [homeassistant/helpers/floor_registry.py](homeassistant/helpers/floor_registry.py)
- [homeassistant/helpers/issue_registry.py](homeassistant/helpers/issue_registry.py)
- [homeassistant/helpers/label_registry.py](homeassistant/helpers/label_registry.py)
- [homeassistant/helpers/normalized_name_base_registry.py](homeassistant/helpers/normalized_name_base_registry.py)
- [homeassistant/helpers/registry.py](homeassistant/helpers/registry.py)
- [homeassistant/helpers/service.py](homeassistant/helpers/service.py)
- [homeassistant/helpers/target.py](homeassistant/helpers/target.py)
- [homeassistant/helpers/template/extensions/devices.py](homeassistant/helpers/template/extensions/devices.py)
- [homeassistant/loader.py](homeassistant/loader.py)
- [homeassistant/setup.py](homeassistant/setup.py)
- [homeassistant/util/frozen_dataclass_compat.py](homeassistant/util/frozen_dataclass_compat.py)
- [tests/components/config/test_area_registry.py](tests/components/config/test_area_registry.py)
- [tests/components/config/test_category_registry.py](tests/components/config/test_category_registry.py)
- [tests/components/config/test_config_entries.py](tests/components/config/test_config_entries.py)
- [tests/components/config/test_device_registry.py](tests/components/config/test_device_registry.py)
- [tests/components/config/test_entity_registry.py](tests/components/config/test_entity_registry.py)
- [tests/components/config/test_floor_registry.py](tests/components/config/test_floor_registry.py)
- [tests/components/config/test_label_registry.py](tests/components/config/test_label_registry.py)
- [tests/components/network/snapshots/test_init.ambr](tests/components/network/snapshots/test_init.ambr)
- [tests/components/solarman/conftest.py](tests/components/solarman/conftest.py)
- [tests/components/solarman/fixtures/gl_meter/config.json](tests/components/solarman/fixtures/gl_meter/config.json)
- [tests/components/solarman/fixtures/gl_meter/data.json](tests/components/solarman/fixtures/gl_meter/data.json)
- [tests/components/workday/snapshots/test_binary_sensor.ambr](tests/components/workday/snapshots/test_binary_sensor.ambr)
- [tests/components/xbox/fixtures/people_batch_gamerpic.json](tests/components/xbox/fixtures/people_batch_gamerpic.json)
- [tests/components/xbox/test_image.py](tests/components/xbox/test_image.py)
- [tests/fixtures/core/config/component_validation/basic/configuration.yaml](tests/fixtures/core/config/component_validation/basic/configuration.yaml)
- [tests/fixtures/core/config/component_validation/basic_include/configuration.yaml](tests/fixtures/core/config/component_validation/basic_include/configuration.yaml)
- [tests/fixtures/core/config/component_validation/basic_include/integrations/adr_0007_4.yaml](tests/fixtures/core/config/component_validation/basic_include/integrations/adr_0007_4.yaml)
- [tests/fixtures/core/config/component_validation/basic_include/integrations/adr_0007_5.yaml](tests/fixtures/core/config/component_validation/basic_include/integrations/adr_0007_5.yaml)
- [tests/fixtures/core/config/component_validation/basic_include/integrations/iot_domain.yaml](tests/fixtures/core/config/component_validation/basic_include/integrations/iot_domain.yaml)
- [tests/fixtures/core/config/component_validation/basic_include/integrations/iot_domain_space.yaml](tests/fixtures/core/config/component_validation/basic_include/integrations/iot_domain_space.yaml)
- [tests/fixtures/core/config/component_validation/include_dir_list/invalid_domains/iot_domain_space.yaml](tests/fixtures/core/config/component_validation/include_dir_list/invalid_domains/iot_domain_space.yaml)
- [tests/fixtures/core/config/component_validation/include_dir_list/iot_domain/iot_domain_2.yaml](tests/fixtures/core/config/component_validation/include_dir_list/iot_domain/iot_domain_2.yaml)
- [tests/fixtures/core/config/component_validation/include_dir_list/iot_domain/iot_domain_3.yaml](tests/fixtures/core/config/component_validation/include_dir_list/iot_domain/iot_domain_3.yaml)
- [tests/fixtures/core/config/component_validation/include_dir_list/iot_domain/iot_domain_4.yaml](tests/fixtures/core/config/component_validation/include_dir_list/iot_domain/iot_domain_4.yaml)
- [tests/fixtures/core/config/component_validation/include_dir_list/iot_domain/iot_domain_5.yaml](tests/fixtures/core/config/component_validation/include_dir_list/iot_domain/iot_domain_5.yaml)
- [tests/fixtures/core/config/component_validation/include_dir_merge_list/iot_domain/iot_domain_1.yaml](tests/fixtures/core/config/component_validation/include_dir_merge_list/iot_domain/iot_domain_1.yaml)
- [tests/fixtures/core/config/component_validation/include_dir_merge_list/iot_domain/iot_domain_2.yaml](tests/fixtures/core/config/component_validation/include_dir_merge_list/iot_domain/iot_domain_2.yaml)
- [tests/fixtures/core/config/component_validation/packages/configuration.yaml](tests/fixtures/core/config/component_validation/packages/configuration.yaml)
- [tests/fixtures/core/config/component_validation/packages_include_dir_named/integrations/adr_0007_4.yaml](tests/fixtures/core/config/component_validation/packages_include_dir_named/integrations/adr_0007_4.yaml)
- [tests/fixtures/core/config/component_validation/packages_include_dir_named/integrations/adr_0007_5.yaml](tests/fixtures/core/config/component_validation/packages_include_dir_named/integrations/adr_0007_5.yaml)
- [tests/fixtures/core/config/component_validation/packages_include_dir_named/integrations/iot_domain.yaml](tests/fixtures/core/config/component_validation/packages_include_dir_named/integrations/iot_domain.yaml)
- [tests/helpers/snapshots/test_entity.ambr](tests/helpers/snapshots/test_entity.ambr)
- [tests/helpers/template/extensions/test_devices.py](tests/helpers/template/extensions/test_devices.py)
- [tests/helpers/template/extensions/test_issues.py](tests/helpers/template/extensions/test_issues.py)
- [tests/helpers/test_area_registry.py](tests/helpers/test_area_registry.py)
- [tests/helpers/test_category_registry.py](tests/helpers/test_category_registry.py)
- [tests/helpers/test_check_config.py](tests/helpers/test_check_config.py)
- [tests/helpers/test_data_entry_flow.py](tests/helpers/test_data_entry_flow.py)
- [tests/helpers/test_device_registry.py](tests/helpers/test_device_registry.py)
- [tests/helpers/test_entity.py](tests/helpers/test_entity.py)
- [tests/helpers/test_entity_component.py](tests/helpers/test_entity_component.py)
- [tests/helpers/test_entity_platform.py](tests/helpers/test_entity_platform.py)
- [tests/helpers/test_entity_registry.py](tests/helpers/test_entity_registry.py)
- [tests/helpers/test_field_visibility.py](tests/helpers/test_field_visibility.py)
- [tests/helpers/test_floor_registry.py](tests/helpers/test_floor_registry.py)
- [tests/helpers/test_issue_registry.py](tests/helpers/test_issue_registry.py)
- [tests/helpers/test_label_registry.py](tests/helpers/test_label_registry.py)
- [tests/helpers/test_normalized_name_base_registry.py](tests/helpers/test_normalized_name_base_registry.py)
- [tests/helpers/test_registry.py](tests/helpers/test_registry.py)
- [tests/helpers/test_service.py](tests/helpers/test_service.py)
- [tests/helpers/test_target.py](tests/helpers/test_target.py)
- [tests/snapshots/test_config.ambr](tests/snapshots/test_config.ambr)
- [tests/snapshots/test_config_entries.ambr](tests/snapshots/test_config_entries.ambr)
- [tests/test_bootstrap.py](tests/test_bootstrap.py)
- [tests/test_config.py](tests/test_config.py)
- [tests/test_config_entries.py](tests/test_config_entries.py)
- [tests/test_core.py](tests/test_core.py)
- [tests/test_data_entry_flow.py](tests/test_data_entry_flow.py)
- [tests/test_loader.py](tests/test_loader.py)
- [tests/test_setup.py](tests/test_setup.py)

</details>



This document introduces the foundational systems that power Home Assistant's runtime behavior, including the main application object (`HomeAssistant`), component loading architecture, entity management, and registry systems. These systems form the backbone that enables Home Assistant to manage integrations, devices, and entities in a coordinated manner.

Sources: [homeassistant/core.py:413-570](), [homeassistant/bootstrap.py:1-1104]()

## HomeAssistant Core Object and Lifecycle

The central runtime object is the `HomeAssistant` class defined in [homeassistant/core.py:413-570](). This object serves as the primary coordinator for all functionality and maintains the application's core state and services. It is often referred to as `hass` throughout the codebase.

### Core Architecture Components
The `HomeAssistant` object aggregates several specialized controllers and state systems:

| Attribute | Class / Type | Purpose |
|-----------|--------------|---------|
| `hass.bus` | `EventBus` | The central event bus for inter-component communication [homeassistant/core.py:439](). |
| `hass.services` | `ServiceRegistry` | Registry of available services that can be called [homeassistant/core.py:440](). |
| `hass.states` | `StateMachine` | Manages the current state of all entities [homeassistant/core.py:441](). |
| `hass.config` | `Config` | Core configuration (location, units, etc.) [homeassistant/core.py:442](). |
| `hass.config_entries` | `ConfigEntries` | Manager for integration instances [homeassistant/core.py:418](). |
| `hass.data` | `HassDict` | Shared key-value store for integration-specific data [homeassistant/core.py:435](). |

```mermaid
graph TB
    hass["HomeAssistant"]
    
    subgraph "Core Services (Code Space)"
        bus["EventBus (core.py)"]
        services["ServiceRegistry (core.py)"] 
        states["StateMachine (core.py)"]
        config["Config (core.py)"]
        loop["asyncio.AbstractEventLoop"]
    end
    
    subgraph "Registries (Helper Space)"
        entity_reg["EntityRegistry (entity_registry.py)"]
        device_reg["DeviceRegistry (device_registry.py)"] 
        area_reg["AreaRegistry (area_registry.py)"]
    end
    
    subgraph "Management (Integration Space)"
        config_entries["ConfigEntries (config_entries.py)"]
        loader_sys["Integration Loader (loader.py)"]
        setup_sys["Setup Manager (setup.py)"]
    end
    
    hass --> bus
    hass --> services
    hass --> states
    hass --> config
    hass --> loop
    hass --> entity_reg
    hass --> device_reg
    hass --> area_reg
    hass --> config_entries
    hass --> loader_sys
    hass --> setup_sys
```
Sources: [homeassistant/core.py:413-570](), [homeassistant/bootstrap.py:146-163]()

### Application Lifecycle and States

Home Assistant progresses through defined states managed by the `CoreState` enum [homeassistant/core.py:398-411]().

```mermaid
stateDiagram-v2
    [*] --> NOT_RUNNING
    NOT_RUNNING --> STARTING : "async_start()"
    STARTING --> RUNNING : "EVENT_HOMEASSISTANT_START"
    RUNNING --> STOPPING : "async_stop()"
    STOPPING --> FINAL_WRITE : "EVENT_HOMEASSISTANT_STOP"
    FINAL_WRITE --> STOPPED : "EVENT_HOMEASSISTANT_FINAL_WRITE"
    STOPPED --> [*]
```
Sources: [homeassistant/core.py:398-411](), [homeassistant/core.py:1086-1145](), [homeassistant/const.py:59-69]()

---

## 2.1. Bootstrapping and Component Loading

The bootstrapping and component loading subsystem controls how Home Assistant starts up, resolves integration dependencies, and initializes components in staged sequences (Stage 0, Stage 1, Stage 2). It leverages `bootstrap.py`, `setup.py`, `loader.py`, and `config_entries.py` to discover manifests, manage setup phases, and execute configuration entry flows via `data_entry_flow.py`.

For details on startup sequences, staged loading, and the component lifecycle, see [Bootstrapping and Component Loading](#2.1).

Sources: [homeassistant/bootstrap.py:1-1104](), [homeassistant/setup.py:1-320](), [homeassistant/loader.py:1-1855](), [homeassistant/config_entries.py:1-4420]()

---

## 2.2. Entity and Registry Management

Entities represent physical or logical devices and sensors within Home Assistant, inheriting from the base `Entity` class [homeassistant/helpers/entity.py:433-1100](). Metadata, persistent identifiers, areas, floors, and device relationships are tracked via registries such as `EntityRegistry`, `DeviceRegistry`, `AreaRegistry`, `FloorRegistry`, and `LabelRegistry`. These registries work alongside `EntityPlatform` and `EntityComponent` to handle platform forwarding, state updates, and service targeting.

For details on entity base classes, registry persistence, and service routing, see [Entity and Registry Management](#2.2).

Sources: [homeassistant/helpers/entity.py:433-1100](), [homeassistant/helpers/entity_registry.py:1-2993](), [homeassistant/helpers/device_registry.py:1-5040](), [homeassistant/helpers/entity_platform.py:1-1416]()

---

## 2.3. Event System, Templating, and WebSocket API

Communication across Home Assistant relies on an event-driven architecture powered by the `EventBus` [homeassistant/core.py:1431-1600]() and event tracking helpers like `async_track_state_change_event` and `async_track_template_result` [homeassistant/helpers/event.py:1-1852](). Complex state evaluations and user-facing dashboards utilize the Jinja2-based template rendering engine, DataUpdateCoordinator patterns, and debouncer helpers. Real-time client communication is provided by the WebSocket API.

For details on the event bus, template rendering, time utilities, and WebSocket commands, see [Event System, Templating, and WebSocket API](#2.3).

Sources: [homeassistant/core.py:1431-1600](), [homeassistant/helpers/event.py:1-1852](), [homeassistant/helpers/update_coordinator.py:1-740]()

---

## 2.4. Configuration Validation and Automation

Configuration parsing and validation are driven by Voluptuous schemas. The automation engine processes triggers, conditions, and actions using the `AutomationEntity` and `Script` execution classes. Debugging and execution tracking are supported by the Trace system, Blueprint support, and interactive Selector helpers.

For details on Voluptuous validation, script execution, automation evaluation, and tracing, see [Configuration Validation and Automation](#2.4).

Sources: [homeassistant/config_entries.py:1-4420]()

---

