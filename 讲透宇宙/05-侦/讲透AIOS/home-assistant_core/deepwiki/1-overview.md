<!-- source: DeepWiki mcp.deepwiki.com · repo home-assistant/core · page 1 Overview · fetched 2026-11-16 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.pre-commit-config.yaml](.pre-commit-config.yaml)
- [.strict-typing](.strict-typing)
- [CODEOWNERS](CODEOWNERS)
- [homeassistant/bootstrap.py](homeassistant/bootstrap.py)
- [homeassistant/brands/google.json](homeassistant/brands/google.json)
- [homeassistant/components/bluetooth/manifest.json](homeassistant/components/bluetooth/manifest.json)
- [homeassistant/components/config/config_entries.py](homeassistant/components/config/config_entries.py)
- [homeassistant/components/default_config/__init__.py](homeassistant/components/default_config/__init__.py)
- [homeassistant/components/default_config/manifest.json](homeassistant/components/default_config/manifest.json)
- [homeassistant/components/frontend/manifest.json](homeassistant/components/frontend/manifest.json)
- [homeassistant/components/ld2410_ble/manifest.json](homeassistant/components/ld2410_ble/manifest.json)
- [homeassistant/components/led_ble/__init__.py](homeassistant/components/led_ble/__init__.py)
- [homeassistant/components/led_ble/config_flow.py](homeassistant/components/led_ble/config_flow.py)
- [homeassistant/components/led_ble/const.py](homeassistant/components/led_ble/const.py)
- [homeassistant/components/led_ble/coordinator.py](homeassistant/components/led_ble/coordinator.py)
- [homeassistant/components/led_ble/light.py](homeassistant/components/led_ble/light.py)
- [homeassistant/components/led_ble/manifest.json](homeassistant/components/led_ble/manifest.json)
- [homeassistant/components/led_ble/strings.json](homeassistant/components/led_ble/strings.json)
- [homeassistant/components/map_tiles/__init__.py](homeassistant/components/map_tiles/__init__.py)
- [homeassistant/components/map_tiles/cache.py](homeassistant/components/map_tiles/cache.py)
- [homeassistant/components/map_tiles/const.py](homeassistant/components/map_tiles/const.py)
- [homeassistant/components/map_tiles/manifest.json](homeassistant/components/map_tiles/manifest.json)
- [homeassistant/components/map_tiles/views.py](homeassistant/components/map_tiles/views.py)
- [homeassistant/components/number/__init__.py](homeassistant/components/number/__init__.py)
- [homeassistant/components/number/const.py](homeassistant/components/number/const.py)
- [homeassistant/components/private_ble_device/manifest.json](homeassistant/components/private_ble_device/manifest.json)
- [homeassistant/components/recorder/__init__.py](homeassistant/components/recorder/__init__.py)
- [homeassistant/components/recorder/const.py](homeassistant/components/recorder/const.py)
- [homeassistant/components/recorder/core.py](homeassistant/components/recorder/core.py)
- [homeassistant/components/recorder/db_schema.py](homeassistant/components/recorder/db_schema.py)
- [homeassistant/components/recorder/history/__init__.py](homeassistant/components/recorder/history/__init__.py)
- [homeassistant/components/recorder/history/const.py](homeassistant/components/recorder/history/const.py)
- [homeassistant/components/recorder/migration.py](homeassistant/components/recorder/migration.py)
- [homeassistant/components/recorder/models/__init__.py](homeassistant/components/recorder/models/__init__.py)
- [homeassistant/components/recorder/models/context.py](homeassistant/components/recorder/models/context.py)
- [homeassistant/components/recorder/models/state.py](homeassistant/components/recorder/models/state.py)
- [homeassistant/components/recorder/purge.py](homeassistant/components/recorder/purge.py)
- [homeassistant/components/recorder/queries.py](homeassistant/components/recorder/queries.py)
- [homeassistant/components/recorder/statistics.py](homeassistant/components/recorder/statistics.py)
- [homeassistant/components/recorder/tasks.py](homeassistant/components/recorder/tasks.py)
- [homeassistant/components/recorder/util.py](homeassistant/components/recorder/util.py)
- [homeassistant/components/recorder/websocket_api.py](homeassistant/components/recorder/websocket_api.py)
- [homeassistant/components/sensor/__init__.py](homeassistant/components/sensor/__init__.py)
- [homeassistant/components/sensor/const.py](homeassistant/components/sensor/const.py)
- [homeassistant/components/sensor/device_condition.py](homeassistant/components/sensor/device_condition.py)
- [homeassistant/components/sensor/device_trigger.py](homeassistant/components/sensor/device_trigger.py)
- [homeassistant/components/sensor/recorder.py](homeassistant/components/sensor/recorder.py)
- [homeassistant/components/sensor/strings.json](homeassistant/components/sensor/strings.json)
- [homeassistant/components/update/manifest.json](homeassistant/components/update/manifest.json)
- [homeassistant/config.py](homeassistant/config.py)
- [homeassistant/config_entries.py](homeassistant/config_entries.py)
- [homeassistant/const.py](homeassistant/const.py)
- [homeassistant/core.py](homeassistant/core.py)
- [homeassistant/data_entry_flow.py](homeassistant/data_entry_flow.py)
- [homeassistant/generated/bluetooth.py](homeassistant/generated/bluetooth.py)
- [homeassistant/generated/config_flows.py](homeassistant/generated/config_flows.py)
- [homeassistant/generated/integrations.json](homeassistant/generated/integrations.json)
- [homeassistant/generated/zeroconf.py](homeassistant/generated/zeroconf.py)
- [homeassistant/helpers/check_config.py](homeassistant/helpers/check_config.py)
- [homeassistant/helpers/data_entry_flow.py](homeassistant/helpers/data_entry_flow.py)
- [homeassistant/helpers/field_visibility.py](homeassistant/helpers/field_visibility.py)
- [homeassistant/loader.py](homeassistant/loader.py)
- [homeassistant/package_constraints.txt](homeassistant/package_constraints.txt)
- [homeassistant/setup.py](homeassistant/setup.py)
- [homeassistant/util/ulid.py](homeassistant/util/ulid.py)
- [homeassistant/util/unit_conversion.py](homeassistant/util/unit_conversion.py)
- [homeassistant/util/unit_system.py](homeassistant/util/unit_system.py)
- [homeassistant/util/uuid.py](homeassistant/util/uuid.py)
- [mypy.ini](mypy.ini)
- [packages/pylint-home-assistant/pylint_home_assistant/generated/mdi_icons.py](packages/pylint-home-assistant/pylint_home_assistant/generated/mdi_icons.py)
- [pyproject.toml](pyproject.toml)
- [requirements.txt](requirements.txt)
- [requirements_all.txt](requirements_all.txt)
- [requirements_test_pre_commit.txt](requirements_test_pre_commit.txt)
- [script/hassfest/__main__.py](script/hassfest/__main__.py)
- [script/hassfest/docker/Dockerfile](script/hassfest/docker/Dockerfile)
- [script/hassfest/manifest.py](script/hassfest/manifest.py)
- [script/hassfest/mypy_config.py](script/hassfest/mypy_config.py)
- [script/hassfest/quality_scale.py](script/hassfest/quality_scale.py)
- [tests/components/config/test_config_entries.py](tests/components/config/test_config_entries.py)
- [tests/components/history/test_websocket_api.py](tests/components/history/test_websocket_api.py)
- [tests/components/led_ble/test_config_flow.py](tests/components/led_ble/test_config_flow.py)
- [tests/components/led_ble/test_init.py](tests/components/led_ble/test_init.py)
- [tests/components/map_tiles/__init__.py](tests/components/map_tiles/__init__.py)
- [tests/components/map_tiles/test_cache.py](tests/components/map_tiles/test_cache.py)
- [tests/components/map_tiles/test_init.py](tests/components/map_tiles/test_init.py)
- [tests/components/number/test_init.py](tests/components/number/test_init.py)
- [tests/components/recorder/auto_repairs/statistics/test_duplicates.py](tests/components/recorder/auto_repairs/statistics/test_duplicates.py)
- [tests/components/recorder/test_history.py](tests/components/recorder/test_history.py)
- [tests/components/recorder/test_init.py](tests/components/recorder/test_init.py)
- [tests/components/recorder/test_migrate.py](tests/components/recorder/test_migrate.py)
- [tests/components/recorder/test_migration_from_schema_32.py](tests/components/recorder/test_migration_from_schema_32.py)
- [tests/components/recorder/test_migration_run_time_migrations_remember.py](tests/components/recorder/test_migration_run_time_migrations_remember.py)
- [tests/components/recorder/test_models.py](tests/components/recorder/test_models.py)
- [tests/components/recorder/test_purge.py](tests/components/recorder/test_purge.py)
- [tests/components/recorder/test_purge_v32_schema.py](tests/components/recorder/test_purge_v32_schema.py)
- [tests/components/recorder/test_statistics.py](tests/components/recorder/test_statistics.py)
- [tests/components/recorder/test_statistics_v23_migration.py](tests/components/recorder/test_statistics_v23_migration.py)
- [tests/components/recorder/test_util.py](tests/components/recorder/test_util.py)
- [tests/components/recorder/test_v32_migration.py](tests/components/recorder/test_v32_migration.py)
- [tests/components/recorder/test_websocket_api.py](tests/components/recorder/test_websocket_api.py)
- [tests/components/sensor/common.py](tests/components/sensor/common.py)
- [tests/components/sensor/test_device_condition.py](tests/components/sensor/test_device_condition.py)
- [tests/components/sensor/test_device_trigger.py](tests/components/sensor/test_device_trigger.py)
- [tests/components/sensor/test_init.py](tests/components/sensor/test_init.py)
- [tests/components/sensor/test_recorder.py](tests/components/sensor/test_recorder.py)
- [tests/components/solarman/conftest.py](tests/components/solarman/conftest.py)
- [tests/components/solarman/fixtures/gl_meter/config.json](tests/components/solarman/fixtures/gl_meter/config.json)
- [tests/components/solarman/fixtures/gl_meter/data.json](tests/components/solarman/fixtures/gl_meter/data.json)
- [tests/components/update/__init__.py](tests/components/update/__init__.py)
- [tests/components/xbox/fixtures/people_batch_gamerpic.json](tests/components/xbox/fixtures/people_batch_gamerpic.json)
- [tests/components/xbox/test_image.py](tests/components/xbox/test_image.py)
- [tests/conftest.py](tests/conftest.py)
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
- [tests/helpers/test_field_visibility.py](tests/helpers/test_field_visibility.py)
- [tests/snapshots/test_bootstrap.ambr](tests/snapshots/test_bootstrap.ambr)
- [tests/snapshots/test_config.ambr](tests/snapshots/test_config.ambr)
- [tests/test_bootstrap.py](tests/test_bootstrap.py)
- [tests/test_config.py](tests/test_config.py)
- [tests/test_config_entries.py](tests/test_config_entries.py)
- [tests/test_core.py](tests/test_core.py)
- [tests/test_data_entry_flow.py](tests/test_data_entry_flow.py)
- [tests/test_loader.py](tests/test_loader.py)
- [tests/test_setup.py](tests/test_setup.py)
- [tests/test_test_fixtures.py](tests/test_test_fixtures.py)
- [tests/util/test_ulid.py](tests/util/test_ulid.py)
- [tests/util/test_unit_conversion.py](tests/util/test_unit_conversion.py)
- [tests/util/test_unit_system.py](tests/util/test_unit_system.py)
- [tests/util/test_uuid.py](tests/util/test_uuid.py)

</details>



This page introduces Home Assistant's architecture as a home automation platform, explaining the major subsystems and how they interact. It provides a high-level understanding of how Home Assistant connects devices, executes automations, and serves user interfaces.

For detailed information about specific subsystems, see:
- Build system and dependency management: [Build System and Dependencies](#1.1)
- CI/CD pipelines and testing: [Development Infrastructure](#1.2)
- Core runtime components: [Core Systems](#2)
- Data persistence: [Data Management](#3)
- User interface: [User Interface](#4)
- Integration framework: [Integration Framework](#5)

Sources: [pyproject.toml:1-97](), [homeassistant/package_constraints.txt:1-80]()

## What is Home Assistant

Home Assistant is an open-source home automation platform written in Python that runs on Python 3.14+ [pyproject.toml:10-24](). The codebase is located at [https://github.com/home-assistant/core](https://github.com/home-assistant/core) [pyproject.toml:89]() and consists of:

- **Core runtime system**: Event bus, state machine, service registry [homeassistant/core.py:1-3013]().
- **1000+ integrations**: Device-specific code located in `homeassistant/components/`.
- **Dependency management**: Automated generation of requirements files via `gen_requirements_all.py` [script/gen_requirements_all.py:1-100]().
- **Web UI**: Frontend served via `aiohttp` [homeassistant/components/frontend/manifest.json:1-26]().

The platform version and requirements are defined in `pyproject.toml` [pyproject.toml:1-25]():
```toml
[project]
name = "homeassistant"
version = "2026.12.0.dev0"
requires-python = ">=3.14.2"
```

Sources: [pyproject.toml:1-89](), [homeassistant/components/frontend/manifest.json:1-26]()

## Major Subsystems

Home Assistant is organized into several major subsystems that work together to provide home automation functionality.

### System Architecture Map

```mermaid
graph TB
    subgraph BuildDev["Build & Development"]
        GenReq["gen_requirements_all.py<br/>Dependency aggregation"]
        Hassfest["script/hassfest<br/>Manifest validation"]
        GitHub["GitHub Actions<br/>.github/workflows/ci.yaml"]
    end
    
    subgraph CoreRuntime["Core Runtime"]
        HACore["HomeAssistant<br/>homeassistant/core.py::HomeAssistant"]
        EventBus["Event Bus<br/>homeassistant/core.py::EventBus"]
        StateMachine["State Machine<br/>homeassistant/core.py::StateMachine"]
        ServiceRegistry["Service Registry<br/>homeassistant/core.py::ServiceRegistry"]
    end
    
    subgraph Persistence["Data Persistence"]
        Recorder["recorder component<br/>SQLAlchemy DB"]
        EntityReg["Entity Registry<br/>homeassistant/helpers/entity_registry.py"]
        DeviceReg["Device Registry<br/>homeassistant/helpers/device_registry.py"]
    end
    
    subgraph UI["User Interface"]
        Frontend["frontend component<br/>HTTP server"]
        WebSocketAPI["websocket_api<br/>Real-time communication"]
    end
    
    subgraph AutomationSys["Automation System"]
        AutoComp["automation component<br/>Trigger-Condition-Action"]
        ScriptComp["script component<br/>Action sequences"]
    end
    
    subgraph IntegrationFW["Integration Framework"]
        Loader["homeassistant/loader.py<br/>Integration loading"]
        ConfigEntries["homeassistant/config_entries.py<br/>ConfigEntry management"]
    end
    
    subgraph Integrations["Device Integrations"]
        MQTT["mqtt integration<br/>Message broker"]
        ESPHome["esphome integration<br/>Native API"]
        Other["1000+ others"]
    end
    
    GenReq -->|"generates"| HACore
    Hassfest -->|"validates"| Loader
    GitHub -->|"builds/tests"| HACore
    
    HACore -->|"contains"| EventBus
    HACore -->|"contains"| StateMachine
    HACore -->|"contains"| ServiceRegistry
    
    EventBus -->|"writes to"| Recorder
    StateMachine -->|"updates"| EntityReg
    
    Frontend -->|"exposes"| WebSocketAPI
    WebSocketAPI -->|"reads/writes"| StateMachine
    
    AutoComp -->|"uses"| ScriptComp
    AutoComp -->|"triggers via"| EventBus
    
    Loader -->|"loads"| Integrations
    ConfigEntries -->|"manages"| Integrations
    
    MQTT -->|"reports to"| StateMachine
    ESPHome -->|"reports to"| StateMachine
```

Sources: [homeassistant/core.py:1-100](), [homeassistant/loader.py:1-100](), [homeassistant/config_entries.py:1-100](), [.github/workflows/ci.yaml:1-100]()

## Core Class Hierarchy

The following diagram shows the primary classes that form Home Assistant's runtime foundation:

```mermaid
classDiagram
    class HomeAssistant {
        +EventBus bus
        +StateMachine states
        +ServiceRegistry services
        +Config config
        +async_block_till_done()
        +async_start()
        +async_stop()
    }
    
    class EventBus {
        +async_fire(event_type, event_data)
        +async_listen(event_type, listener)
    }
    
    class StateMachine {
        +async_set(entity_id, state)
        +get(entity_id)
    }
    
    class ServiceRegistry {
        +async_register(domain, service, handler)
        +async_call(domain, service, data)
    }
    
    class ConfigEntry {
        +entry_id str
        +domain str
        +data dict
        +state ConfigEntryState
    }
    
    class Integration {
        +domain str
        +name str
        +requirements list
        +get_component()
    }
    
    HomeAssistant "1" --> "1" EventBus
    HomeAssistant "1" --> "1" StateMachine
    HomeAssistant "1" --> "1" ServiceRegistry
    HomeAssistant "1" --> "*" ConfigEntry
    ConfigEntry "*" --> "1" Integration
```

Sources: [homeassistant/core.py:165-3000](), [homeassistant/config_entries.py:440-900](), [homeassistant/loader.py:350-850]()

## Startup Sequence

Home Assistant follows a multi-stage startup process managed by `bootstrap.py`.

### Startup Flow with Code Entities

```mermaid
sequenceDiagram
    participant Main as "homeassistant.__main__"
    participant Bootstrap as "homeassistant.bootstrap"
    participant HACore as "homeassistant.core.HomeAssistant"
    participant Loader as "homeassistant.loader"
    participant ConfigEntries as "homeassistant.config_entries"
    
    Main->>Bootstrap: async_setup_and_run_hass()
    Bootstrap->>HACore: HomeAssistant()
    Note over HACore: Init EventBus, StateMachine,<br/>ServiceRegistry
    
    Bootstrap->>Loader: async_get_integration("frontend")
    Note over Bootstrap: Stage 0: Core (recorder, frontend)
    
    Bootstrap->>Loader: async_get_integration("zeroconf")
    Note over Bootstrap: Stage 1: Discovery (bluetooth, zeroconf)
    
    Bootstrap->>ConfigEntries: async_setup()
    ConfigEntries->>Loader: async_get_integration()
    Note over ConfigEntries: Stage 2: User Integrations
    
    HACore->>HACore: bus.async_fire(EVENT_HOMEASSISTANT_START)
```

Sources: [homeassistant/bootstrap.py:1-900](), [homeassistant/setup.py:1-400](), [homeassistant/config_entries.py:1000-1100]()

## Dependency Management

Home Assistant manages dependencies for 1000+ integrations through an automated system.

### Dependency Generation Flow

```mermaid
graph LR
    PyProject["pyproject.toml<br/>Core dependencies"]
    Manifests["manifest.json<br/>Integration requirements"]
    Constraints["homeassistant/package_constraints.txt<br/>Version pins"]
    
    GenScript["script/gen_requirements_all.py"]
    
    ReqAll["requirements_all.txt"]
    ReqTest["requirements_test.txt"]
    ReqCore["requirements.txt"]
    
    PyProject --> GenScript
    Manifests --> GenScript
    Constraints --> GenScript
    
    GenScript --> ReqAll
    GenScript --> ReqTest
    GenScript --> ReqCore
```

The `gen_requirements_all.py` script aggregates requirements from `pyproject.toml` [pyproject.toml:25-89]() and all integration `manifest.json` files, ensuring they adhere to pins in `package_constraints.txt` [homeassistant/package_constraints.txt:1-80]().

Sources: [script/gen_requirements_all.py:1-100](), [requirements_all.txt:1-50](), [homeassistant/package_constraints.txt:1-80]()

## Child Pages

For deep technical dives into specific areas, refer to the following child pages:

### [Build System and Dependencies](#1.1)
Covers the requirements management system, including `gen_requirements_all.py`, `package_constraints.txt`, and the Docker build infrastructure used for the wheel-building pipeline.

### [Development Infrastructure](#1.2)
Documents the CI/CD pipelines defined in `.github/workflows/ci.yaml`, testing infrastructure, type checking with `mypy` [mypy.ini:1-35](), and the `hassfest` validation suite.

Sources: [.github/workflows/ci.yaml:1-100](), [mypy.ini:1-35](), [requirements_test.txt:1-45]()

---

