<!-- source: DeepWiki mcp.deepwiki.com · repo home-assistant/core · page 5 Integration Framework · fetched 2026-11-16 -->

# Integration Framework

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [homeassistant/__main__.py](homeassistant/__main__.py)
- [homeassistant/bootstrap.py](homeassistant/bootstrap.py)
- [homeassistant/components/config/config_entries.py](homeassistant/components/config/config_entries.py)
- [homeassistant/components/homeassistant/system_health.py](homeassistant/components/homeassistant/system_health.py)
- [homeassistant/components/http/manifest.json](homeassistant/components/http/manifest.json)
- [homeassistant/components/http/request_context.py](homeassistant/components/http/request_context.py)
- [homeassistant/config.py](homeassistant/config.py)
- [homeassistant/config_entries.py](homeassistant/config_entries.py)
- [homeassistant/core.py](homeassistant/core.py)
- [homeassistant/data_entry_flow.py](homeassistant/data_entry_flow.py)
- [homeassistant/helpers/check_config.py](homeassistant/helpers/check_config.py)
- [homeassistant/helpers/data_entry_flow.py](homeassistant/helpers/data_entry_flow.py)
- [homeassistant/helpers/debounce.py](homeassistant/helpers/debounce.py)
- [homeassistant/helpers/discovery.py](homeassistant/helpers/discovery.py)
- [homeassistant/helpers/dispatcher.py](homeassistant/helpers/dispatcher.py)
- [homeassistant/helpers/field_visibility.py](homeassistant/helpers/field_visibility.py)
- [homeassistant/helpers/network.py](homeassistant/helpers/network.py)
- [homeassistant/helpers/system_info.py](homeassistant/helpers/system_info.py)
- [homeassistant/helpers/update_coordinator.py](homeassistant/helpers/update_coordinator.py)
- [homeassistant/loader.py](homeassistant/loader.py)
- [homeassistant/requirements.py](homeassistant/requirements.py)
- [homeassistant/runner.py](homeassistant/runner.py)
- [homeassistant/setup.py](homeassistant/setup.py)
- [homeassistant/util/logging.py](homeassistant/util/logging.py)
- [homeassistant/util/package.py](homeassistant/util/package.py)
- [homeassistant/util/system_info.py](homeassistant/util/system_info.py)
- [tests/components/config/test_config_entries.py](tests/components/config/test_config_entries.py)
- [tests/components/solarman/conftest.py](tests/components/solarman/conftest.py)
- [tests/components/solarman/fixtures/gl_meter/config.json](tests/components/solarman/fixtures/gl_meter/config.json)
- [tests/components/solarman/fixtures/gl_meter/data.json](tests/components/solarman/fixtures/gl_meter/data.json)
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
- [tests/helpers/test_check_config.py](tests/helpers/test_check_config.py)
- [tests/helpers/test_data_entry_flow.py](tests/helpers/test_data_entry_flow.py)
- [tests/helpers/test_debounce.py](tests/helpers/test_debounce.py)
- [tests/helpers/test_dispatcher.py](tests/helpers/test_dispatcher.py)
- [tests/helpers/test_field_visibility.py](tests/helpers/test_field_visibility.py)
- [tests/helpers/test_network.py](tests/helpers/test_network.py)
- [tests/helpers/test_system_info.py](tests/helpers/test_system_info.py)
- [tests/helpers/test_update_coordinator.py](tests/helpers/test_update_coordinator.py)
- [tests/snapshots/test_config.ambr](tests/snapshots/test_config.ambr)
- [tests/test_bootstrap.py](tests/test_bootstrap.py)
- [tests/test_circular_imports.py](tests/test_circular_imports.py)
- [tests/test_config.py](tests/test_config.py)
- [tests/test_config_entries.py](tests/test_config_entries.py)
- [tests/test_core.py](tests/test_core.py)
- [tests/test_data_entry_flow.py](tests/test_data_entry_flow.py)
- [tests/test_loader.py](tests/test_loader.py)
- [tests/test_main.py](tests/test_main.py)
- [tests/test_requirements.py](tests/test_requirements.py)
- [tests/test_runner.py](tests/test_runner.py)
- [tests/test_setup.py](tests/test_setup.py)
- [tests/util/test_logging.py](tests/util/test_logging.py)
- [tests/util/test_package.py](tests/util/test_package.py)
- [tests/util/test_system_info.py](tests/util/test_system_info.py)

</details>



The Home Assistant Integration Framework is the standardized set of APIs, base classes, and lifecycle management systems that allow the core to support over 1000+ diverse integrations. It provides a common interface for device discovery, configuration onboarding, and state representation.

## Purpose and Scope

This page serves as a high-level technical entry point for understanding how integrations are structured and how they interface with the Home Assistant Core.

Detailed technical specifications are covered in the following child pages:
- **[Integration Architecture and Lifecycle](#5.1)**: Detail how integrations are structured, including `manifest.json`, `ConfigFlow` for onboarding, `async_setup_entry`, platform forwarding, the `DataUpdateCoordinator` pattern, OAuth2 flow helpers (`config_entry_oauth2_flow`), `quality_scale.yaml`, and scaffold tooling.
- **[Discovery and Communication Protocols](#5.2)**: Explain device discovery mechanisms (Zeroconf/mDNS, SSDP/UPnP, DHCP, USB, Bluetooth) and communication protocols used by integrations. Covers generated registry files (`bluetooth.py`, `zeroconf.py`, `dhcp.py`, `ssdp.py`), the bluetooth manager, and the HTTP component's auth/ban system.
- **[Entity Platforms and Domain Components](#5.3)**: Document major entity domain components (`light`, `climate`, `media_player`, `camera`, `cover`, `lock`, `fan`, `vacuum`, etc.), their base classes, service definitions, and virtual/helper entities like `input_boolean`, `timer`, `counter`, `person`, and `zone`.
- **[Marketplace and Supervisor Integration](#5.4)**: Document the marketplace component that installs custom integrations, dashboard resources, themes, and templates from GitHub, plus the `hassio`/Supervisor integration covering add-ons, ingress proxying, hardware boards, and onboarding.

Sources:
- [homeassistant/config_entries.py:1-48]()
- [homeassistant/loader.py:1-55]()

## Core Architecture and Code Entities

The framework bridges the gap between external device APIs and the internal Home Assistant state machine. It relies on a "forwarding" pattern where a single `ConfigEntry` can spawn multiple entities across different platforms (e.g., a single smart plug might create a `switch` entity and a `sensor` for power monitoring).

### Natural Language to Code Mapping

The following diagram maps conceptual integration steps to the specific classes and functions defined in the codebase.

```mermaid
graph TD
    subgraph "Natural Language Space"
        Discovery["Device Discovered"]
        Onboarding["User Configures Device"]
        Startup["HA Starts Up"]
        Update["Data Polling/Push"]
    end

    subgraph "Code Entity Space"
        DiscoveryInfo["DiscoveryServiceInfo<br/>(homeassistant/data_entry_flow.py)"]
        FlowHandler["ConfigFlow<br/>(homeassistant/config_entries.py)"]
        Entry["ConfigEntry<br/>(homeassistant/config_entries.py)"]
        Coordinator["DataUpdateCoordinator<br/>(homeassistant/helpers/update_coordinator.py)"]
        Entity["Entity<br/>(homeassistant/helpers/entity.py)"]
    end

    Discovery --> DiscoveryInfo
    DiscoveryInfo -- "triggers" --> FlowHandler
    Onboarding -- "creates" --> Entry
    Startup -- "calls async_setup_entry" --> Entry
    Entry -- "instantiates" --> Coordinator
    Coordinator -- "updates" --> Entity
```

Sources:
- [homeassistant/config_entries.py:106-122]()
- [homeassistant/data_entry_flow.py:110-113]()
- [homeassistant/helpers/update_coordinator.py:72-118]()

## 5.1 Integration Architecture and Lifecycle

Integrations are packaged as Python packages containing a `manifest.json`, setup entrypoints (`async_setup_entry`), and platform modules. The `ConfigEntries` manager (`homeassistant/config_entries.py`) controls the lifecycle of configuration entries from creation through loading, reloading, and unloading.

For detailed information on manifest schemas, setup phases, platform forwarding, `DataUpdateCoordinator`, OAuth2 helpers, and quality scale definitions, see **[Integration Architecture and Lifecycle](#5.1)**.

Sources:
- [homeassistant/config_entries.py:153-190]()
- [homeassistant/loader.py:1-54]()

## 5.2 Discovery and Communication Protocols

Home Assistant automatically detects hardware and network devices using protocols such as Zeroconf/mDNS, SSDP, DHCP, USB, and Bluetooth. Generated registry files map these signals to specific domains and handlers.

For details on device discovery mechanics, generated registry modules (`bluetooth.py`, `zeroconf.py`, `dhcp.py`, `ssdp.py`), passive update processors, and the HTTP/auth ban system, see **[Discovery and Communication Protocols](#5.2)**.

Sources:
- [homeassistant/loader.py:40-48]()
- [homeassistant/config_entries.py:109-123]()

## 5.3 Entity Platforms and Domain Components

Domain components define the interface between integrations and the core state machine. Base classes like `Entity` and domain-specific subclasses (`LightEntity`, `ClimateEntity`, `MediaPlayerEntity`) enforce consistent attributes, state handling, and service calls.

For a comprehensive guide to entity domains, base classes, helper entities (`input_boolean`, `timer`, etc.), and service targeting, see **[Entity Platforms and Domain Components](#5.3)**.

Sources:
- [homeassistant/core.py:136-162]()
- [homeassistant/setup.py:1-35]()

## 5.4 Marketplace and Supervisor Integration

The Marketplace component manages the installation and updating of custom components, dashboard resources, themes, and templates. Simultaneously, the `hassio` integration bridges Home Assistant Core with the Supervisor environment, managing add-ons, ingress proxying, and hardware board configurations.

For full architectural details on marketplace features, GitHub integration, add-ons, and Supervisor communication, see **[Marketplace and Supervisor Integration](#5.4)**.

Sources:
- [homeassistant/loader.py:177-183]()
- [homeassistant/bootstrap.py:139-141]()

---

