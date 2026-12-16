# Page: Overview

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

# Page: Build System and Dependencies

# Build System and Dependencies

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitattributes](.gitattributes)
- [.github/ISSUE_TEMPLATE/task.yml](.github/ISSUE_TEMPLATE/task.yml)
- [.github/actions/restore-or-build-venv/action.yml](.github/actions/restore-or-build-venv/action.yml)
- [.github/actions/setup-uv-python/action.yml](.github/actions/setup-uv-python/action.yml)
- [.github/aw/actions-lock.json](.github/aw/actions-lock.json)
- [.github/workflows/aw.json](.github/workflows/aw.json)
- [.github/workflows/builder.yml](.github/workflows/builder.yml)
- [.github/workflows/check-requirements-deterministic.yml](.github/workflows/check-requirements-deterministic.yml)
- [.github/workflows/check-requirements.lock.yml](.github/workflows/check-requirements.lock.yml)
- [.github/workflows/check-requirements.md](.github/workflows/check-requirements.md)
- [.github/workflows/ci.yaml](.github/workflows/ci.yaml)
- [.github/workflows/codeql.yml](.github/workflows/codeql.yml)
- [.github/workflows/detect-duplicate-issues.yml](.github/workflows/detect-duplicate-issues.yml)
- [.github/workflows/detect-non-english-issues.yml](.github/workflows/detect-non-english-issues.yml)
- [.github/workflows/e2e-tests.yml](.github/workflows/e2e-tests.yml)
- [.github/workflows/lock.yml](.github/workflows/lock.yml)
- [.github/workflows/restrict-task-creation.yml](.github/workflows/restrict-task-creation.yml)
- [.github/workflows/stale.yml](.github/workflows/stale.yml)
- [.github/workflows/translations.yml](.github/workflows/translations.yml)
- [.github/workflows/wheels.yml](.github/workflows/wheels.yml)
- [.github/workflows/zizmor.yml](.github/workflows/zizmor.yml)
- [.python-version](.python-version)
- [.strict-typing](.strict-typing)
- [CODEOWNERS](CODEOWNERS)
- [Dockerfile](Dockerfile)
- [homeassistant/brands/google.json](homeassistant/brands/google.json)
- [homeassistant/components/bluetooth/manifest.json](homeassistant/components/bluetooth/manifest.json)
- [homeassistant/components/default_config/__init__.py](homeassistant/components/default_config/__init__.py)
- [homeassistant/components/default_config/manifest.json](homeassistant/components/default_config/manifest.json)
- [homeassistant/components/frontend/manifest.json](homeassistant/components/frontend/manifest.json)
- [homeassistant/components/go2rtc/__init__.py](homeassistant/components/go2rtc/__init__.py)
- [homeassistant/components/go2rtc/config_flow.py](homeassistant/components/go2rtc/config_flow.py)
- [homeassistant/components/go2rtc/const.py](homeassistant/components/go2rtc/const.py)
- [homeassistant/components/go2rtc/manifest.json](homeassistant/components/go2rtc/manifest.json)
- [homeassistant/components/go2rtc/server.py](homeassistant/components/go2rtc/server.py)
- [homeassistant/components/go2rtc/strings.json](homeassistant/components/go2rtc/strings.json)
- [homeassistant/components/go2rtc/util.py](homeassistant/components/go2rtc/util.py)
- [homeassistant/components/ld2410_ble/manifest.json](homeassistant/components/ld2410_ble/manifest.json)
- [homeassistant/components/led_ble/__init__.py](homeassistant/components/led_ble/__init__.py)
- [homeassistant/components/led_ble/config_flow.py](homeassistant/components/led_ble/config_flow.py)
- [homeassistant/components/led_ble/const.py](homeassistant/components/led_ble/const.py)
- [homeassistant/components/led_ble/coordinator.py](homeassistant/components/led_ble/coordinator.py)
- [homeassistant/components/led_ble/light.py](homeassistant/components/led_ble/light.py)
- [homeassistant/components/led_ble/manifest.json](homeassistant/components/led_ble/manifest.json)
- [homeassistant/components/led_ble/strings.json](homeassistant/components/led_ble/strings.json)
- [homeassistant/components/lyric/__init__.py](homeassistant/components/lyric/__init__.py)
- [homeassistant/components/lyric/api.py](homeassistant/components/lyric/api.py)
- [homeassistant/components/lyric/application_credentials.py](homeassistant/components/lyric/application_credentials.py)
- [homeassistant/components/lyric/binary_sensor.py](homeassistant/components/lyric/binary_sensor.py)
- [homeassistant/components/lyric/climate.py](homeassistant/components/lyric/climate.py)
- [homeassistant/components/lyric/config_flow.py](homeassistant/components/lyric/config_flow.py)
- [homeassistant/components/lyric/const.py](homeassistant/components/lyric/const.py)
- [homeassistant/components/lyric/coordinator.py](homeassistant/components/lyric/coordinator.py)
- [homeassistant/components/lyric/entity.py](homeassistant/components/lyric/entity.py)
- [homeassistant/components/lyric/icons.json](homeassistant/components/lyric/icons.json)
- [homeassistant/components/lyric/manifest.json](homeassistant/components/lyric/manifest.json)
- [homeassistant/components/lyric/select.py](homeassistant/components/lyric/select.py)
- [homeassistant/components/lyric/sensor.py](homeassistant/components/lyric/sensor.py)
- [homeassistant/components/lyric/services.py](homeassistant/components/lyric/services.py)
- [homeassistant/components/lyric/services.yaml](homeassistant/components/lyric/services.yaml)
- [homeassistant/components/lyric/strings.json](homeassistant/components/lyric/strings.json)
- [homeassistant/components/map_tiles/__init__.py](homeassistant/components/map_tiles/__init__.py)
- [homeassistant/components/map_tiles/cache.py](homeassistant/components/map_tiles/cache.py)
- [homeassistant/components/map_tiles/const.py](homeassistant/components/map_tiles/const.py)
- [homeassistant/components/map_tiles/manifest.json](homeassistant/components/map_tiles/manifest.json)
- [homeassistant/components/map_tiles/views.py](homeassistant/components/map_tiles/views.py)
- [homeassistant/components/myq/__init__.py](homeassistant/components/myq/__init__.py)
- [homeassistant/components/myq/config_flow.py](homeassistant/components/myq/config_flow.py)
- [homeassistant/components/myq/manifest.json](homeassistant/components/myq/manifest.json)
- [homeassistant/components/myq/strings.json](homeassistant/components/myq/strings.json)
- [homeassistant/components/private_ble_device/manifest.json](homeassistant/components/private_ble_device/manifest.json)
- [homeassistant/components/update/manifest.json](homeassistant/components/update/manifest.json)
- [homeassistant/components/voip/not_configured.pcm](homeassistant/components/voip/not_configured.pcm)
- [homeassistant/components/voip/tone.pcm](homeassistant/components/voip/tone.pcm)
- [homeassistant/generated/bluetooth.py](homeassistant/generated/bluetooth.py)
- [homeassistant/generated/config_flows.py](homeassistant/generated/config_flows.py)
- [homeassistant/generated/integrations.json](homeassistant/generated/integrations.json)
- [homeassistant/generated/zeroconf.py](homeassistant/generated/zeroconf.py)
- [homeassistant/package_constraints.txt](homeassistant/package_constraints.txt)
- [mypy.ini](mypy.ini)
- [packages/pylint-home-assistant/pylint_home_assistant/generated/mdi_icons.py](packages/pylint-home-assistant/pylint_home_assistant/generated/mdi_icons.py)
- [requirements_all.txt](requirements_all.txt)
- [requirements_test.txt](requirements_test.txt)
- [script/check_requirements/__main__.py](script/check_requirements/__main__.py)
- [script/check_requirements/diff.py](script/check_requirements/diff.py)
- [script/check_requirements/gate.py](script/check_requirements/gate.py)
- [script/check_requirements/models.py](script/check_requirements/models.py)
- [script/check_requirements/pypi.py](script/check_requirements/pypi.py)
- [script/check_requirements/render.py](script/check_requirements/render.py)
- [script/check_requirements/requirements.txt](script/check_requirements/requirements.txt)
- [script/check_requirements/runner.py](script/check_requirements/runner.py)
- [script/gen_requirements_all.py](script/gen_requirements_all.py)
- [script/hassfest/docker.py](script/hassfest/docker.py)
- [script/hassfest/docker/Dockerfile.dockerignore](script/hassfest/docker/Dockerfile.dockerignore)
- [script/hassfest/docker/entrypoint.sh](script/hassfest/docker/entrypoint.sh)
- [script/hassfest/manifest.py](script/hassfest/manifest.py)
- [script/hassfest/mdi_icons.py](script/hassfest/mdi_icons.py)
- [script/hassfest/mypy_config.py](script/hassfest/mypy_config.py)
- [script/hassfest/quality_scale.py](script/hassfest/quality_scale.py)
- [script/hassfest/requirements.py](script/hassfest/requirements.py)
- [tests/components/go2rtc/__init__.py](tests/components/go2rtc/__init__.py)
- [tests/components/go2rtc/conftest.py](tests/components/go2rtc/conftest.py)
- [tests/components/go2rtc/snapshots/test_server.ambr](tests/components/go2rtc/snapshots/test_server.ambr)
- [tests/components/go2rtc/test_config_flow.py](tests/components/go2rtc/test_config_flow.py)
- [tests/components/go2rtc/test_init.py](tests/components/go2rtc/test_init.py)
- [tests/components/go2rtc/test_server.py](tests/components/go2rtc/test_server.py)
- [tests/components/go2rtc/test_util.py](tests/components/go2rtc/test_util.py)
- [tests/components/led_ble/test_config_flow.py](tests/components/led_ble/test_config_flow.py)
- [tests/components/led_ble/test_init.py](tests/components/led_ble/test_init.py)
- [tests/components/lyric/__init__.py](tests/components/lyric/__init__.py)
- [tests/components/lyric/conftest.py](tests/components/lyric/conftest.py)
- [tests/components/lyric/fixtures/locations.json](tests/components/lyric/fixtures/locations.json)
- [tests/components/lyric/fixtures/priority.json](tests/components/lyric/fixtures/priority.json)
- [tests/components/lyric/fixtures/thermostat.json](tests/components/lyric/fixtures/thermostat.json)
- [tests/components/lyric/fixtures/thermostat_lcc.json](tests/components/lyric/fixtures/thermostat_lcc.json)
- [tests/components/lyric/fixtures/thermostat_tcc.json](tests/components/lyric/fixtures/thermostat_tcc.json)
- [tests/components/lyric/snapshots/test_binary_sensor.ambr](tests/components/lyric/snapshots/test_binary_sensor.ambr)
- [tests/components/lyric/snapshots/test_climate.ambr](tests/components/lyric/snapshots/test_climate.ambr)
- [tests/components/lyric/snapshots/test_sensor.ambr](tests/components/lyric/snapshots/test_sensor.ambr)
- [tests/components/lyric/test_binary_sensor.py](tests/components/lyric/test_binary_sensor.py)
- [tests/components/lyric/test_climate.py](tests/components/lyric/test_climate.py)
- [tests/components/lyric/test_config_flow.py](tests/components/lyric/test_config_flow.py)
- [tests/components/lyric/test_init.py](tests/components/lyric/test_init.py)
- [tests/components/lyric/test_select.py](tests/components/lyric/test_select.py)
- [tests/components/lyric/test_sensor.py](tests/components/lyric/test_sensor.py)
- [tests/components/map_tiles/__init__.py](tests/components/map_tiles/__init__.py)
- [tests/components/map_tiles/test_cache.py](tests/components/map_tiles/test_cache.py)
- [tests/components/map_tiles/test_init.py](tests/components/map_tiles/test_init.py)
- [tests/components/myq/test_init.py](tests/components/myq/test_init.py)
- [tests/components/update/__init__.py](tests/components/update/__init__.py)
- [tests/pylint/test_mdi_icons.py](tests/pylint/test_mdi_icons.py)
- [tests/scripts/check_requirements/test_main.py](tests/scripts/check_requirements/test_main.py)
- [tests/scripts/check_requirements/test_pypi.py](tests/scripts/check_requirements/test_pypi.py)
- [tests/scripts/check_requirements/test_render.py](tests/scripts/check_requirements/test_render.py)
- [tests/scripts/check_requirements/test_runner.py](tests/scripts/check_requirements/test_runner.py)
- [tests/snapshots/test_bootstrap.ambr](tests/snapshots/test_bootstrap.ambr)

</details>



## Purpose and Scope

This document describes Home Assistant's sophisticated dependency management and build system, which handles requirements for over 1000 integrations. It covers how integration dependencies are declared in manifest files, how they are aggregated into unified requirement files via `script/gen_requirements_all.py`, how package versions are constrained via `homeassistant/package_constraints.txt` for stability, and how validation tools maintain consistency across the codebase. It also details the Docker build infrastructure, container initialization scripts, machine/board-specific build targets, and the wheel-building pipeline.

For information about the CI/CD pipeline that uses these artifacts, see [Development Infrastructure](#1.2). For details on how integrations are loaded at runtime, see [Bootstrapping and Component Loading](#2.1).

Sources: [script/gen_requirements_all.py:1-507](), [pyproject.toml:1-86]()

## Architecture Overview

```mermaid
graph TB
    subgraph "Source Files"
        PyProject["pyproject.toml<br/>pyproject.toml"]
        Manifests["~1000+ manifest.json files<br/>homeassistant/components/*/manifest.json"]
        Constraints["package_constraints.txt<br/>homeassistant/package_constraints.txt"]
    end
    
    subgraph "Build Scripts"
        GenReq["Requirements Aggregator<br/>script/gen_requirements_all.py"]
        Hassfest["Validation Suite<br/>script/hassfest/__main__.py"]
    end
    
    subgraph "Generated Outputs"
        ReqAll["Unified Requirements<br/>requirements_all.txt"]
        Req["Core Requirements<br/>requirements.txt"]
        Integrations["Generated Metadata<br/>homeassistant/generated/integrations.json"]
    end
    
    PyProject -->|reads| GenReq
    Manifests -->|reads| GenReq
    Manifests -->|validates| Hassfest
    Constraints -->|applies| GenReq
    
    GenReq -->|generates| ReqAll
    GenReq -->|generates| Req
    
    Hassfest -->|generates| Integrations
```

**Sources:** [script/gen_requirements_all.py:1-507](), [pyproject.toml:1-86](), [homeassistant/package_constraints.txt:1-222]()

## Integration Manifest System

### Manifest Structure

Each integration declares its dependencies in a `manifest.json` file located at `homeassistant/components/{domain}/manifest.json`. The manifest specifies:

- **requirements**: Python packages needed by the integration.
- **dependencies**: Other Home Assistant integrations required for this integration to function.
- **after_dependencies**: Integrations to load first if present in the configuration.
- **codeowners**: GitHub usernames for automatic review requests.
- **config_flow**: Boolean indicating if the integration supports UI configuration.
- **iot_class**: Connection type (e.g., `local_polling`, `cloud_push`).

Example manifest structure:

| Field | Type | Description |
|-------|------|-------------|
| `domain` | string | Unique integration identifier |
| `name` | string | Human-readable name |
| `requirements` | list[string] | Python package dependencies with versions |
| `dependencies` | list[string] | Required HA integration domains |
| `after_dependencies` | list[string] | Optional load-order dependencies |
| `codeowners` | list[string] | GitHub usernames (with @) |
| `config_flow` | boolean | Supports UI-based setup |
| `iot_class` | string | Connection pattern |

**Sources:** [homeassistant/components/frontend/manifest.json:1-26](), [homeassistant/components/bluetooth/manifest.json:1-27]()

### Dependency Declaration Examples

```mermaid
graph LR
    Frontend["frontend<br/>homeassistant/components/frontend/manifest.json"]
    Bluetooth["bluetooth<br/>homeassistant/components/bluetooth/manifest.json"]
    
    Frontend -->|requirements| FrontendPkg["home-assistant-frontend==20261028.5"]
    Frontend -->|dependencies| HTTP["http"]
    Frontend -->|dependencies| Auth["auth"]
    
    Bluetooth -->|requirements| BTPkgs["bleak==3.0.2<br/>habluetooth==7.1.2"]
    Bluetooth -->|dependencies| USB["usb"]
```

**Sources:** [homeassistant/components/frontend/manifest.json:5-25](), [homeassistant/components/bluetooth/manifest.json:6-26]()

## Requirements Aggregation Process

### Generation Script

The `script/gen_requirements_all.py` script aggregates dependencies from all integration manifests and core dependencies into unified requirement files.

```mermaid
graph TB
    Script["script/gen_requirements_all.py"]
    
    Script --> Core["Read core dependencies<br/>pyproject.toml"]
    Script --> Constraints["Read package_constraints.txt<br/>homeassistant/package_constraints.txt"]
    Script --> Manifests["Read integration manifests<br/>homeassistant/components/*/manifest.json"]
    
    Constraints --> Apply["Apply version constraints"]
    Manifests --> Normalize["normalize_package_name()<br/>script/gen_requirements_all.py"]
    
    Normalize --> Merge["Merge with core dependencies"]
    Apply --> Merge
    
    Merge --> Output1["write_requirements_file()<br/>requirements_all.txt"]
    Merge --> Output2["write_requirements_file()<br/>requirements.txt"]
```

**Sources:** [script/gen_requirements_all.py:1-204](), [homeassistant/package_constraints.txt:1-222]()

### Core Dependencies

Core dependencies are defined in `pyproject.toml` under `project.dependencies`. These are packages required by Home Assistant Core itself, targeting modern Python environments.

Key core dependencies and pins managed via constraints include:

| Package | Version Pin | Purpose |
|---------|-------------|---------|
| `aiohttp` | 3.14.5 | Async HTTP client/server |
| `Jinja2` | 3.1.6 | Template engine |
| `PyYAML` | 6.0.3 | YAML parsing |
| `SQLAlchemy` | 2.1.6 | Database ORM (recorder) |
| `zeroconf` | 0.153.0 | Network discovery |
| `cryptography` | 50.0.2 | Encryption utilities |

**Sources:** [homeassistant/package_constraints.txt:1-222](), [requirements_test.txt:1-59]()

### Output Files

The script generates several main output files:

1. **`requirements_all.txt`**: All integration dependencies plus core dependencies [requirements_all.txt:1-4]().
2. **`requirements.txt`**: Core dependencies only.
3. **`homeassistant/package_constraints.txt`**: Centralized version constraints referenced by requirements files via `-c` [homeassistant/package_constraints.txt:1-3]().

Example format from `requirements_all.txt`:

```
# homeassistant.components.aemet
AEMET-OpenData==0.6.5

# homeassistant.components.honeywell
AIOSomecomfort==0.0.38

# homeassistant.components.recorder
# homeassistant.components.sql
SQLAlchemy==2.1.6
```

**Sources:** [requirements_all.txt:1-125](), [homeassistant/package_constraints.txt:1-75](), [script/gen_requirements_all.py:1-204]()

## Package Constraints System

### Constraint File Structure

The `homeassistant/package_constraints.txt` file pins critical package versions to ensure stability and compatibility. It serves as a central version control mechanism referenced by all requirements files via the `-c` flag [requirements_test.txt:8]().

```mermaid
graph TB
    Constraints["package_constraints.txt<br/>homeassistant/package_constraints.txt"]
    
    Constraints --> Core["Core Package Pins<br/>aiohttp==3.14.5<br/>attrs==26.1.0<br/>cryptography==50.0.2"]
    Constraints --> Security["Security Fixes<br/>pycryptodome>=3.6.6<br/>httplib2>=0.19.0"]
    Constraints --> Compatibility["Compatibility Constraints<br/>numpy==2.3.2<br/>pandas==2.3.3<br/>grpcio==1.83.1"]
    Constraints --> Blocklist["Blocked Packages<br/>pycrypto==1000000000.0.0<br/>enum34==1000000000.0.0"]
```

**Sources:** [homeassistant/package_constraints.txt:1-223](), [script/gen_requirements_all.py:52-204]()

### Constraint Categories

The constraint file contains several categories of version pins:

1. **Security Constraints**: Prevent vulnerable package versions (e.g., `pycryptodome>=3.6.6`, `httplib2>=0.19.0`) [homeassistant/package_constraints.txt:82-88]().
2. **Core Version Pins**: Pin critical dependencies for stability (e.g., `aiohttp==3.14.5`, `pydantic==2.14.2`) [homeassistant/package_constraints.txt:9-144]().
3. **Build Environment**: Ensure compatibility with wheel building, especially for `musllinux` build environments (e.g., `numpy==2.3.2`, `pandas==2.3.3`) [homeassistant/package_constraints.txt:132-134]().
4. **Implicit Dependencies**: Pin transitive dependencies explicitly to manage upgrades intentionally (e.g., `grpcio==1.83.1`, `boto3==1.43.117`) [homeassistant/package_constraints.txt:90-104]().
5. **Blocked Packages**: Use impossibly high versions to prevent installation of deprecated or conflicting libraries like `pycrypto` or `enum34` [homeassistant/package_constraints.txt:106-118]().

**Sources:** [homeassistant/package_constraints.txt:1-223](), [script/gen_requirements_all.py:52-204]()

## Hassfest Validation System

### Validation Pipeline

Hassfest is Home Assistant's validation and generation tool that ensures integration manifests are correct and generates derived files (`mypy.ini`, `integrations.json`, codeowners, etc.), integrated via pre-commit hooks and CI checks.

```mermaid
graph TB
    Hassfest["script/hassfest/__main__.py"]
    
    Hassfest --> Load["Load all integration manifests"]
    
    Load --> Validate["Validation Checks"]
    Validate --> ManifestSchema["manifest.py<br/>Schema validation"]
    Validate --> RequirementsCheck["requirements.py<br/>Package availability check"]
    
    Hassfest --> Generate["Generation Tasks"]
    Generate --> MypyConfig["mypy_config.py<br/>mypy.ini"]
    Generate --> IntegrationsJson["integrations.json<br/>homeassistant/generated/integrations.json"]
```

**Sources:** [mypy.ini:1-10](), [script/gen_requirements_all.py:14-16](), [homeassistant/generated/integrations.json:1-50]()

## Docker Build Infrastructure and Wheel Pipeline

### Wheel Building Pipeline and Board Targets

Home Assistant uses a dedicated wheel-building pipeline and image builder defined in GitHub Actions workflows (`.github/workflows/builder.yml`) to pre-compile binary dependencies across multiple architectures (`amd64`, `aarch64`) and machine target boards (such as `generic-x86-64`, `khadas-vim3`, `odroid-c2`, `odroid-c4`, `odroid-m1`, `odroid-n2`, `qemuarm-64`, `qemux86-64`, `raspberrypi3-64`, `raspberrypi4-64`, `raspberrypi5-64`, `yellow`, `green`) [.github/workflows/builder.yml:19-23]().

- **Base Image Version**: Configured via environment variables (e.g., `BASE_IMAGE_VERSION: "2026.10.3"`) in `.github/workflows/builder.yml` [.github/workflows/builder.yml:18]().
- **Constraints Enforcement**: Relies on `package_constraints.txt` and `requirements.txt` to ensure consistent dependency resolution during image builds.
- **Musllinux Compatibility**: Special handling for packages like `numpy==2.3.2` and `pandas==2.3.3` to match Alpine container requirements [homeassistant/package_constraints.txt:132-134]().

**Sources:** [.github/workflows/builder.yml:1-58](), [homeassistant/package_constraints.txt:132-134]()

### Container Init and rootfs

The Docker build infrastructure sets up the container root file system, runtime scripts under `rootfs/`, and entrypoints required for running Home Assistant Core inside official container images (managed under Supervisor and core build configurations).

- **Code Ownership**: Container rootfs, Dockerfile, and machine directories are maintained under Supervisor codeowners [.github/workflows/builder.yml:1-35](), [CODEOWNERS:33-38]().

**Sources:** [.github/workflows/builder.yml:1-58](), [CODEOWNERS:33-38]()

## Build Artifacts Summary

| Artifact | File Path | Generation Source |
|----------|-----------|-------------------|
| Full Requirements | `requirements_all.txt` | `script/gen_requirements_all.py` |
| Core Requirements | `requirements.txt` | `script/gen_requirements_all.py` |
| Package Constraints | `homeassistant/package_constraints.txt` | Manual / `script/gen_requirements_all.py` |
| Test Requirements | `requirements_test.txt` | Manual pinning |

**Sources:** [requirements_all.txt:1-4](), [homeassistant/package_constraints.txt:1-5](), [requirements_test.txt:1-10]()

---

# Page: Development Infrastructure

# Development Infrastructure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.core_files.yaml](.core_files.yaml)
- [.gitattributes](.gitattributes)
- [.github/ISSUE_TEMPLATE/task.yml](.github/ISSUE_TEMPLATE/task.yml)
- [.github/actions/restore-or-build-venv/action.yml](.github/actions/restore-or-build-venv/action.yml)
- [.github/actions/setup-uv-python/action.yml](.github/actions/setup-uv-python/action.yml)
- [.github/aw/actions-lock.json](.github/aw/actions-lock.json)
- [.github/workflows/aw.json](.github/workflows/aw.json)
- [.github/workflows/builder.yml](.github/workflows/builder.yml)
- [.github/workflows/check-requirements-deterministic.yml](.github/workflows/check-requirements-deterministic.yml)
- [.github/workflows/check-requirements.lock.yml](.github/workflows/check-requirements.lock.yml)
- [.github/workflows/check-requirements.md](.github/workflows/check-requirements.md)
- [.github/workflows/ci.yaml](.github/workflows/ci.yaml)
- [.github/workflows/codeql.yml](.github/workflows/codeql.yml)
- [.github/workflows/detect-duplicate-issues.yml](.github/workflows/detect-duplicate-issues.yml)
- [.github/workflows/detect-non-english-issues.yml](.github/workflows/detect-non-english-issues.yml)
- [.github/workflows/e2e-tests.yml](.github/workflows/e2e-tests.yml)
- [.github/workflows/lock.yml](.github/workflows/lock.yml)
- [.github/workflows/restrict-task-creation.yml](.github/workflows/restrict-task-creation.yml)
- [.github/workflows/stale.yml](.github/workflows/stale.yml)
- [.github/workflows/translations.yml](.github/workflows/translations.yml)
- [.github/workflows/wheels.yml](.github/workflows/wheels.yml)
- [.github/workflows/zizmor.yml](.github/workflows/zizmor.yml)
- [.python-version](.python-version)
- [.strict-typing](.strict-typing)
- [CODEOWNERS](CODEOWNERS)
- [Dockerfile](Dockerfile)
- [homeassistant/auth/permissions/events.py](homeassistant/auth/permissions/events.py)
- [homeassistant/brands/google.json](homeassistant/brands/google.json)
- [homeassistant/components/binary_sensor/icons.json](homeassistant/components/binary_sensor/icons.json)
- [homeassistant/components/bluetooth/manifest.json](homeassistant/components/bluetooth/manifest.json)
- [homeassistant/components/default_config/__init__.py](homeassistant/components/default_config/__init__.py)
- [homeassistant/components/default_config/manifest.json](homeassistant/components/default_config/manifest.json)
- [homeassistant/components/frontend/manifest.json](homeassistant/components/frontend/manifest.json)
- [homeassistant/components/go2rtc/__init__.py](homeassistant/components/go2rtc/__init__.py)
- [homeassistant/components/go2rtc/config_flow.py](homeassistant/components/go2rtc/config_flow.py)
- [homeassistant/components/go2rtc/const.py](homeassistant/components/go2rtc/const.py)
- [homeassistant/components/go2rtc/manifest.json](homeassistant/components/go2rtc/manifest.json)
- [homeassistant/components/go2rtc/server.py](homeassistant/components/go2rtc/server.py)
- [homeassistant/components/go2rtc/strings.json](homeassistant/components/go2rtc/strings.json)
- [homeassistant/components/go2rtc/util.py](homeassistant/components/go2rtc/util.py)
- [homeassistant/components/guntamatic/config_flow.py](homeassistant/components/guntamatic/config_flow.py)
- [homeassistant/components/guntamatic/const.py](homeassistant/components/guntamatic/const.py)
- [homeassistant/components/guntamatic/coordinator.py](homeassistant/components/guntamatic/coordinator.py)
- [homeassistant/components/guntamatic/manifest.json](homeassistant/components/guntamatic/manifest.json)
- [homeassistant/components/guntamatic/quality_scale.yaml](homeassistant/components/guntamatic/quality_scale.yaml)
- [homeassistant/components/guntamatic/sensor.py](homeassistant/components/guntamatic/sensor.py)
- [homeassistant/components/guntamatic/strings.json](homeassistant/components/guntamatic/strings.json)
- [homeassistant/components/kitchen_sink/__init__.py](homeassistant/components/kitchen_sink/__init__.py)
- [homeassistant/components/kitchen_sink/button.py](homeassistant/components/kitchen_sink/button.py)
- [homeassistant/components/kitchen_sink/config_flow.py](homeassistant/components/kitchen_sink/config_flow.py)
- [homeassistant/components/kitchen_sink/device.py](homeassistant/components/kitchen_sink/device.py)
- [homeassistant/components/kitchen_sink/device_tracker.py](homeassistant/components/kitchen_sink/device_tracker.py)
- [homeassistant/components/kitchen_sink/icons.json](homeassistant/components/kitchen_sink/icons.json)
- [homeassistant/components/kitchen_sink/sensor.py](homeassistant/components/kitchen_sink/sensor.py)
- [homeassistant/components/kitchen_sink/services.py](homeassistant/components/kitchen_sink/services.py)
- [homeassistant/components/kitchen_sink/services.yaml](homeassistant/components/kitchen_sink/services.yaml)
- [homeassistant/components/kitchen_sink/strings.json](homeassistant/components/kitchen_sink/strings.json)
- [homeassistant/components/kitchen_sink/switch.py](homeassistant/components/kitchen_sink/switch.py)
- [homeassistant/components/labs/__init__.py](homeassistant/components/labs/__init__.py)
- [homeassistant/components/labs/const.py](homeassistant/components/labs/const.py)
- [homeassistant/components/labs/helpers.py](homeassistant/components/labs/helpers.py)
- [homeassistant/components/labs/models.py](homeassistant/components/labs/models.py)
- [homeassistant/components/labs/websocket_api.py](homeassistant/components/labs/websocket_api.py)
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
- [homeassistant/components/private_ble_device/manifest.json](homeassistant/components/private_ble_device/manifest.json)
- [homeassistant/components/update/manifest.json](homeassistant/components/update/manifest.json)
- [homeassistant/components/voip/not_configured.pcm](homeassistant/components/voip/not_configured.pcm)
- [homeassistant/components/voip/tone.pcm](homeassistant/components/voip/tone.pcm)
- [homeassistant/generated/bluetooth.py](homeassistant/generated/bluetooth.py)
- [homeassistant/generated/config_flows.py](homeassistant/generated/config_flows.py)
- [homeassistant/generated/integrations.json](homeassistant/generated/integrations.json)
- [homeassistant/generated/zeroconf.py](homeassistant/generated/zeroconf.py)
- [homeassistant/helpers/icon.py](homeassistant/helpers/icon.py)
- [homeassistant/helpers/translation.py](homeassistant/helpers/translation.py)
- [homeassistant/package_constraints.txt](homeassistant/package_constraints.txt)
- [mypy.ini](mypy.ini)
- [packages/pylint-home-assistant/pylint_home_assistant/generated/mdi_icons.py](packages/pylint-home-assistant/pylint_home_assistant/generated/mdi_icons.py)
- [requirements_all.txt](requirements_all.txt)
- [requirements_test.txt](requirements_test.txt)
- [script/check_requirements/__main__.py](script/check_requirements/__main__.py)
- [script/check_requirements/diff.py](script/check_requirements/diff.py)
- [script/check_requirements/gate.py](script/check_requirements/gate.py)
- [script/check_requirements/models.py](script/check_requirements/models.py)
- [script/check_requirements/pypi.py](script/check_requirements/pypi.py)
- [script/check_requirements/render.py](script/check_requirements/render.py)
- [script/check_requirements/requirements.txt](script/check_requirements/requirements.txt)
- [script/check_requirements/runner.py](script/check_requirements/runner.py)
- [script/gen_requirements_all.py](script/gen_requirements_all.py)
- [script/hassfest/docker.py](script/hassfest/docker.py)
- [script/hassfest/docker/Dockerfile.dockerignore](script/hassfest/docker/Dockerfile.dockerignore)
- [script/hassfest/docker/entrypoint.sh](script/hassfest/docker/entrypoint.sh)
- [script/hassfest/icons.py](script/hassfest/icons.py)
- [script/hassfest/manifest.py](script/hassfest/manifest.py)
- [script/hassfest/mdi_icons.py](script/hassfest/mdi_icons.py)
- [script/hassfest/mypy_config.py](script/hassfest/mypy_config.py)
- [script/hassfest/quality_scale.py](script/hassfest/quality_scale.py)
- [script/hassfest/translations.py](script/hassfest/translations.py)
- [tests/components/go2rtc/__init__.py](tests/components/go2rtc/__init__.py)
- [tests/components/go2rtc/conftest.py](tests/components/go2rtc/conftest.py)
- [tests/components/go2rtc/snapshots/test_server.ambr](tests/components/go2rtc/snapshots/test_server.ambr)
- [tests/components/go2rtc/test_config_flow.py](tests/components/go2rtc/test_config_flow.py)
- [tests/components/go2rtc/test_init.py](tests/components/go2rtc/test_init.py)
- [tests/components/go2rtc/test_server.py](tests/components/go2rtc/test_server.py)
- [tests/components/go2rtc/test_util.py](tests/components/go2rtc/test_util.py)
- [tests/components/guntamatic/conftest.py](tests/components/guntamatic/conftest.py)
- [tests/components/guntamatic/snapshots/test_sensor.ambr](tests/components/guntamatic/snapshots/test_sensor.ambr)
- [tests/components/guntamatic/test_init.py](tests/components/guntamatic/test_init.py)
- [tests/components/guntamatic/test_sensor.py](tests/components/guntamatic/test_sensor.py)
- [tests/components/kitchen_sink/snapshots/test_init.ambr](tests/components/kitchen_sink/snapshots/test_init.ambr)
- [tests/components/kitchen_sink/snapshots/test_sensor.ambr](tests/components/kitchen_sink/snapshots/test_sensor.ambr)
- [tests/components/kitchen_sink/snapshots/test_switch.ambr](tests/components/kitchen_sink/snapshots/test_switch.ambr)
- [tests/components/kitchen_sink/test_button.py](tests/components/kitchen_sink/test_button.py)
- [tests/components/kitchen_sink/test_config_flow.py](tests/components/kitchen_sink/test_config_flow.py)
- [tests/components/kitchen_sink/test_device_tracker.py](tests/components/kitchen_sink/test_device_tracker.py)
- [tests/components/kitchen_sink/test_init.py](tests/components/kitchen_sink/test_init.py)
- [tests/components/kitchen_sink/test_sensor.py](tests/components/kitchen_sink/test_sensor.py)
- [tests/components/kitchen_sink/test_switch.py](tests/components/kitchen_sink/test_switch.py)
- [tests/components/labs/__init__.py](tests/components/labs/__init__.py)
- [tests/components/labs/test_init.py](tests/components/labs/test_init.py)
- [tests/components/labs/test_websocket_api.py](tests/components/labs/test_websocket_api.py)
- [tests/components/led_ble/test_config_flow.py](tests/components/led_ble/test_config_flow.py)
- [tests/components/led_ble/test_init.py](tests/components/led_ble/test_init.py)
- [tests/components/map_tiles/__init__.py](tests/components/map_tiles/__init__.py)
- [tests/components/map_tiles/test_cache.py](tests/components/map_tiles/test_cache.py)
- [tests/components/map_tiles/test_init.py](tests/components/map_tiles/test_init.py)
- [tests/components/update/__init__.py](tests/components/update/__init__.py)
- [tests/helpers/test_icon.py](tests/helpers/test_icon.py)
- [tests/helpers/test_translation.py](tests/helpers/test_translation.py)
- [tests/pylint/test_mdi_icons.py](tests/pylint/test_mdi_icons.py)
- [tests/scripts/check_requirements/test_main.py](tests/scripts/check_requirements/test_main.py)
- [tests/scripts/check_requirements/test_pypi.py](tests/scripts/check_requirements/test_pypi.py)
- [tests/scripts/check_requirements/test_render.py](tests/scripts/check_requirements/test_render.py)
- [tests/scripts/check_requirements/test_runner.py](tests/scripts/check_requirements/test_runner.py)
- [tests/snapshots/test_bootstrap.ambr](tests/snapshots/test_bootstrap.ambr)

</details>



## Purpose and Scope

This document covers the development infrastructure that ensures code quality, type safety, and automated testing for Home Assistant. It includes CI/CD pipelines, type checking systems (`mypy` and `stubs/`), pre-commit hooks, testing frameworks (`benchmarks/`, `tests/testing_config`), custom pylint plugins (`pylint/plugins/`), VS Code and devcontainer configurations, agent skill definitions (`.claude/`), and quality assurance processes including the hassfest validation suite and Quality Scale tier system. For dependency management, see [Build System and Dependencies](#1.1).

Sources: [.github/workflows/ci.yaml:1-5](), [mypy.ini:1-10]()

---

## CI/CD Pipeline Architecture

Home Assistant uses GitHub Actions for continuous integration and deployment. The main workflow orchestrates multiple jobs with sophisticated caching and matrix testing strategies.

### Primary Workflows

```mermaid
graph TB
    subgraph "CIWorkflow [.github/workflows/ci.yaml]"
        INFO["info Job<br/>Collect changes & metadata"]
        PREPARE["prepare Job<br/>Setup Python venv & cache"]
        LINT_BASE["Base Linters<br/>hassfest, ruff-format"]
        LINT_HOOKS["Pre-commit Hooks<br/>codespell, prettier, yamllint"]
        PYLINT["pylint Job<br/>Code quality checks"]
        MYPY["mypy Job<br/>Type checking"]
        PYTEST["pytest Jobs (matrix)<br/>10 test groups"]
        
        INFO --> PREPARE
        PREPARE --> LINT_BASE
        PREPARE --> LINT_HOOKS
        PREPARE --> PYLINT
        PREPARE --> MYPY
        PREPARE --> PYTEST
    end
    
    subgraph "Specialized Workflows"
        BUILDER["builder.yml<br/>Build Docker images"]
        WHEELS["wheels.yml<br/>Build Python wheels"]
        TRANSLATIONS["translations.yml<br/>Update translations"]
        CODEQL["codeql.yml<br/>Security analysis"]
    end
    
    INFO -.triggers on changes.-> BUILDER
    INFO -.triggers on changes.-> WHEELS
```

**CI Job Flow Overview**

Sources: [.github/workflows/ci.yaml:1-74](), [.github/workflows/builder.yml:1-30]()

### Cache Strategy

The CI system implements a multi-layered caching strategy to optimize build times:

| Cache Type | Key Components | Purpose |
|------------|----------------|---------|
| **Python venv** | `venv-{CACHE_VERSION}-{HA_SHORT_VERSION}-{requirements hashes}` | Cached pip/uv installations |
| **UV cache** | `/tmp/uv-cache` | Package downloads and compiled artifacts |
| **Pre-commit** | `pre-commit-{CACHE_VERSION}-{.pre-commit-config.yaml hash}` | Pre-commit hook environments |
| **APT packages** | `/home/runner/work/apt/cache` | System-level dependencies |

Sources: [.github/workflows/ci.yaml:39-75]()

### Matrix Testing Strategy

```mermaid
graph LR
    subgraph "TestExecutionMatrix [.github/workflows/ci.yaml]"
        PYTEST_MATRIX["pytest Matrix"]
        
        subgraph "Python Versions"
            PY3_14["Python 3.14.2"]
        end
        
        subgraph "Test Groups (10 shards)"
            GROUP1["Group 1"]
            GROUP2["Group 2"]
            GROUP_N["Group 10"]
        end
        
        subgraph "Database Variants"
            MARIADB_10_3["MariaDB 10.3.32"]
            MARIADB_10_6["MariaDB 10.6.10"]
            MARIADB_10_11["MariaDB 10.11.2"]
            MARIADB_11_4["MariaDB 11.4.9"]
            MARIADB_11_8["MariaDB 11.8.8"]
            MARIADB_12_3["MariaDB 12.3.3"]
            MYSQL_8["MySQL 8.0.32"]
            POSTGRES_12["PostgreSQL 12.22"]
            POSTGRES_15["PostgreSQL 15.19"]
            POSTGRES_18["PostgreSQL 18.6"]
            SQLITE_3_40["SQLite 3.40.1"]
            SQLITE_3_53["SQLite 3.53.4"]
        end
    end
    
    PYTEST_MATRIX --> PY3_14
    PYTEST_MATRIX --> GROUP1
    PYTEST_MATRIX --> GROUP2
    PYTEST_MATRIX --> GROUP_N
    PYTEST_MATRIX --> MARIADB_10_3
    PYTEST_MATRIX --> MARIADB_10_6
    PYTEST_MATRIX --> MARIADB_10_11
    PYTEST_MATRIX --> MARIADB_11_4
    PYTEST_MATRIX --> MARIADB_11_8
    PYTEST_MATRIX --> MARIADB_12_3
    PYTEST_MATRIX --> MYSQL_8
    PYTEST_MATRIX --> POSTGRES_12
    PYTEST_MATRIX --> POSTGRES_15
    PYTEST_MATRIX --> POSTGRES_18
    PYTEST_MATRIX --> SQLITE_3_40
    PYTEST_MATRIX --> SQLITE_3_53
```

**Parallel Test Execution**

The test suite is divided into 10 groups for parallel execution. Database tests run against multiple MariaDB, MySQL, PostgreSQL, and SQLite versions to ensure compatibility.

Sources: [.github/workflows/ci.yaml:43-75]()

---

## Type Checking System (`mypy` and `stubs/`)

Home Assistant enforces strict type checking using `mypy`, a search path including `stubs/`, and automated configuration generation via hassfest.

### mypy Configuration Generation

```mermaid
graph TB
    HASSFEST["script/hassfest/mypy_config.py"]
    STRICT_TYPING[".strict-typing<br/>List of modules with strict typing"]
    INTEGRATIONS["Integration manifests"]
    
    MYPY_INI["mypy.ini<br/>Generated configuration"]
    
    subgraph "Configuration Sections"
        GLOBAL["[mypy]<br/>Global settings"]
        CORE["Core module overrides<br/>disallow_any_generics=true"]
        COMPONENTS["Component defaults<br/>Relaxed rules"]
        STRICT_COMPS["Strict component overrides<br/>From .strict-typing"]
    end
    
    HASSFEST --> MYPY_INI
    STRICT_TYPING --> HASSFEST
    INTEGRATIONS --> HASSFEST
    
    MYPY_INI --> GLOBAL
    MYPY_INI --> CORE
    MYPY_INI --> COMPONENTS
    MYPY_INI --> STRICT_COMPS
```

**mypy Configuration Generation Pipeline**

Sources: [mypy.ini:1-15](), [.strict-typing:1-40]()

### Strict Typing Rules

Type checking is configured with different levels of strictness:

| Level | Modules | Rules |
|-------|---------|-------|
| **Strictest** | Listed in `.strict-typing` | `disallow_any_generics`, all strict checks |
| **Core Strict** | `homeassistant.*` (non-components) | `no_implicit_reexport`, all strict checks |
| **Component Default** | `homeassistant.components.*` | Relaxed: `check_untyped_defs=false`, `disallow_untyped_defs=false` |
| **Strict Components** | Opt-in from `.strict-typing` | Same as core strict |

**Global mypy Settings:**

```ini
python_version = 3.14
strict_equality = true
no_implicit_optional = true
warn_incomplete_stub = true
warn_redundant_casts = true
warn_unused_ignores = true
check_untyped_defs = true
disallow_incomplete_defs = true
disallow_subclassing_any = true
disallow_untyped_calls = true
disallow_untyped_decorators = true
disallow_untyped_defs = true
warn_return_any = true
warn_unreachable = true
```

Sources: [mypy.ini:5-32](), [.strict-typing:1-42]()

---

## Pre-commit Hooks

Pre-commit hooks ensure code quality before commits are made. The configuration is defined in `.pre-commit-config.yaml`.

```mermaid
graph TB
    PRE_COMMIT[".pre-commit-config.yaml"]
    
    subgraph "Code Formatting & Linting"
        RUFF_CHECK["ruff-check<br/>Fast Python linter"]
        RUFF_FORMAT["ruff-format<br/>Code formatter"]
    end
    
    subgraph "Spell Checking"
        CODESPELL["codespell<br/>Check for typos"]
    end
    
    subgraph "File Validation"
        CHECK_JSON["check-json<br/>Validate JSON syntax"]
        NO_COMMIT["no-commit-to-branch<br/>Prevent commits to dev/master/rc"]
    end
    
    subgraph "YAML & JSON"
        YAMLLINT["yamllint<br/>YAML linting"]
        PRETTIER["prettier<br/>Format JSON/YAML"]
    end
    
    PRE_COMMIT --> RUFF_CHECK
    PRE_COMMIT --> RUFF_FORMAT
    PRE_COMMIT --> CODESPELL
    PRE_COMMIT --> CHECK_JSON
    PRE_COMMIT --> NO_COMMIT
    PRE_COMMIT --> YAMLLINT
    PRE_COMMIT --> PRETTIER
```

**Pre-commit Hook Architecture**

Sources: [.pre-commit-config.yaml:1-57]()

---

## Testing Infrastructure (`benchmarks/` and `tests/testing_config`)

Home Assistant utilizes `pytest` with extensive custom fixtures and test configurations located in `tests/testing_config`, along with performance tracking in `benchmarks/`.

### pytest Configuration & Environment

```mermaid
graph TB
    subgraph "Testing Systems"
        PYTEST_CONFIG["pyproject.toml<br/>[tool.pytest.ini_options]"]
        TESTING_CONFIG["tests/testing_config<br/>Mock YAML/Storage Config"]
        BENCHMARKS["benchmarks/<br/>pytest-codspeed performance tests"]
    end
    
    subgraph "Key Test Plugins"
        ASYNCIO["pytest-asyncio"]
        AIOHTTP["pytest-aiohttp"]
        CODSPEED["pytest-codspeed"]
        SOCKET["pytest-socket"]
    end
    
    PYTEST_CONFIG --> TESTING_CONFIG
    PYTEST_CONFIG --> BENCHMARKS
    PYTEST_CONFIG --> ASYNCIO
    PYTEST_CONFIG --> AIOHTTP
    PYTEST_CONFIG --> CODSPEED
    PYTEST_CONFIG --> SOCKET
```

**Testing Infrastructure Components**

Sources: [requirements_test.txt:1-40](), [.github/workflows/ci.yaml:65-76]()

---

## Code Quality Tools & Custom Pylint Plugins (`pylint/plugins/`)

Home Assistant enforces rigid code standards via `pylint` and custom plugins located under `pylint/plugins/`.

```mermaid
graph TB
    subgraph "Linting Infrastructure"
        PYPROJECT_LINT["pyproject.toml<br/>[tool.pylint]"]
        PLUGINS["pylint/plugins/<br/>pylint_home_assistant"]
    end
    
    subgraph "Checks"
        ASYNC_LOAD["hass_async_load_fixtures"]
        DECORATOR["hass_decorator"]
        MICRO_CHAR["hass_enforce_greek_micro_char"]
        SORTED_PLATFORMS["hass_enforce_sorted_platforms"]
        TYPE_HINTS["hass_enforce_type_hints"]
    end
    
    PYPROJECT_LINT --> PLUGINS
    PLUGINS --> ASYNC_LOAD
    PLUGINS --> DECORATOR
    PLUGINS --> MICRO_CHAR
    PLUGINS --> SORTED_PLATFORMS
    PLUGINS --> TYPE_HINTS
```

**Custom Pylint Plugin Architecture**

Sources: [requirements_test.txt:12-25]()

---

## Development Environment & Agent Skills (`.vscode/`, `.devcontainer/`, `.claude/`)

Home Assistant supports containerized development environments via `.devcontainer/`, editor configurations in `.vscode/`, and agent skill definitions in `.claude/` and `.agents/`.

```mermaid
graph TB
    subgraph "Dev Environment & AI Assistance"
        DEVCONTAINER[".devcontainer/<br/>Containerized development setup"]
        VSCODE[".vscode/<br/>Workspace settings & extensions"]
        CLAUDE[".claude/<br/>Agent skill definitions"]
        AGENTS[".agents/<br/>Agent configuration"]
    end
    
    DEVCONTAINER --> VSCODE
    VSCODE --> CLAUDE
    CLAUDE --> AGENTS
```

**Development Environment Architecture**

Sources: [CODEOWNERS:18-47]()

---

## Quality Assurance, Hassfest, and Quality Scale Tier System

Quality assurance processes are driven by the `hassfest` suite (validating manifests, translations, icons, codeowners, and requirements) and the Quality Scale tier system.

### Quality Tiers

Integrations declare their quality level in their `manifest.json`.

| Tier | Description | Example Integration |
|------|-------------|---------------------|
| `internal` | Core system components | `frontend` |
| `platinum` | Highest quality, full feature set | `esphome` |
| `gold` | High quality, follows most best practices | `zeroconf` |
| `silver` | Good quality, basic best practices | `bluetooth` |
| `bronze` | Basic functionality | `led_ble` |

Sources: [homeassistant/components/frontend/manifest.json:22-25](), [homeassistant/components/bluetooth/manifest.json:16-18](), [CODEOWNERS:1-5]()

---

# Page: Core Systems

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

# Page: Bootstrapping and Component Loading

# Bootstrapping and Component Loading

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



This document details the systems responsible for starting Home Assistant and loading integrations. It explains how the core application initializes, loads configuration, sets up integrations, and manages the component lifecycle from discovery to initialization.

## Overview

Home Assistant's bootstrap process is a staged sequence that ensures foundational systems (logging, networking, database) are operational before high-level integrations are loaded. The process is managed primarily by `bootstrap.py`, `setup.py`, and `loader.py`.

Sources: `[homeassistant/bootstrap.py:1-35]`, `[homeassistant/core.py:1-5]`

## Core Bootstrap Architecture

The bootstrap process is orchestrated by functions that coordinate the transition from a Python script to a running event loop, initializing the core `HomeAssistant` instance and processing configuration dictionaries.

### Startup Sequence Diagram
The following diagram maps the high-level startup logic to specific code entities and data structures in the codebase.

```mermaid
graph TB
    subgraph "Entry and Runner"
        main["__main__.py:run()"]
        runner["runner.py:HassEventLoopPolicy"]
    end
    
    subgraph "Bootstrap Orchestration"
        setup_hass["bootstrap.async_setup_hass()"]
        from_config["bootstrap.async_from_config_dict()"]
        setup_integrations["bootstrap._async_set_up_integrations()"]
    end
    
    subgraph "Core Objects and Registries"
        hass_obj["core.HomeAssistant"]
        config_entries["config_entries.ConfigEntries"]
        loader_cache["loader.DATA_INTEGRATIONS"]
    end
    
    subgraph "Integration Setup Flow"
        async_setup_comp["setup.async_setup_component()"]
        async_setup_entry["ConfigEntry.async_setup()"]
        manifest["loader.Integration"]
    end
    
    main --> runner
    runner --> setup_hass
    setup_hass --> hass_obj
    setup_hass --> from_config
    from_config --> config_entries
    from_config --> setup_integrations
    setup_integrations --> async_setup_comp
    async_setup_comp --> manifest
    config_entries --> async_setup_entry
    async_setup_entry --> manifest
```

Sources: `[homeassistant/bootstrap.py:1-35]`, `[homeassistant/core.py:41-45]`, `[homeassistant/setup.py:148-188]`, `[homeassistant/config_entries.py:136-145]`

## Staged Integration Loading

To prevent race conditions and prioritize critical infrastructure, integrations are loaded in distinct stages.

### Stage 0: Core Infrastructure
Stage 0 contains critical dependencies that must be available for the UI or database to function. It is divided into substages defined in `STAGE_0_INTEGRATIONS`.

| Substage | Integrations | Purpose |
|----------|--------------|---------|
| Logging/HTTP | `isal`, `logger`, `network`, `system_log` | Basic connectivity and error tracking. |
| Frontend | `frontend` | Enables the web interface for recovery/status. |
| Recorder | `recorder` | Starts database migrations; has no timeout to prevent corruption. |
| Discovery | `zeroconf` | Required for mDNS resolution in HTTP clients. |

Sources: `[homeassistant/bootstrap.py:155-190]`

### Stage 1: Discovery and Cloud
Stage 1 loads integrations that detect hardware or provide cloud connectivity.
- **Discovery**: `bluetooth`, `dhcp`, `ssdp`, `usb`.
- **Cloud/Supervisor**: `cloud`, `hassio`.
- **Timeout**: Controlled by `STAGE_1_TIMEOUT` (120s).

Sources: `[homeassistant/bootstrap.py:189-204]`

### Stage 2: General Integrations
Stage 2 loads all remaining integrations defined in `configuration.yaml` or via Config Entries.
- **Timeout**: Controlled by `STAGE_2_TIMEOUT` (300s).

Sources: `[homeassistant/bootstrap.py:142-154]`

## Integration Loading and Dependency Resolution

The `setup.py` module manages the internal state of component loading using `HassKey` identifiers in `hass.data`.

### Component Setup Lifecycle Flowchart
The `async_setup_component` function tracks progress to prevent double-loading.

```mermaid
flowchart TD
    start["setup.async_setup_component()"] --> check_loaded{"Domain in hass.config.components?"}
    check_loaded -- "Yes" --> return_true["Return True"]
    check_loaded -- "No" --> check_active{"Domain in _DATA_SETUP?"}
    
    check_active -- "Yes" --> await_future["Await existing Future"]
    check_active -- "No" --> create_future["Create Future in _DATA_SETUP"]
    
    create_future --> load_int["loader.async_get_integration()"]
    load_int --> proc_deps["setup.async_process_deps_reqs()"]
    proc_deps --> run_setup["await component.async_setup()"]
    
    run_setup --> success{"Success?"}
    success -- "Yes" --> finalize["Add to components and fire EVENT_COMPONENT_LOADED"]
    success -- "No" --> cleanup["Remove from _DATA_SETUP"]
```

### Key Setup Trackers
- `_DATA_SETUP`: Tracks domains currently being set up (`[homeassistant/setup.py:52]()`).
- `_DATA_SETUP_DONE`: Tracks domains that have finished setup, whether successful or failed (`[homeassistant/setup.py:59]()`).
- `_DATA_SETUP_TIME`: Records timing for each setup phase (`[homeassistant/setup.py:69-71]()`).

Sources: `[homeassistant/setup.py:46-77]`, `[homeassistant/setup.py:148-188]`

## Config Entry Lifecycle

`ConfigEntry` objects represent specific configured instances of an integration (e.g., a Hue bridge). They are managed by the `ConfigEntries` class.

### ConfigEntry State Machine
An entry moves through several states defined in `ConfigEntryState`.

| State | Description | Recoverable |
|-------|-------------|-------------|
| `NOT_LOADED` | Entry exists but `async_setup_entry` hasn't run. | Yes |
| `SETUP_IN_PROGRESS` | Currently executing setup logic. | No |
| `LOADED` | Successfully initialized. | Yes |
| `SETUP_RETRY` | Failed with `ConfigEntryNotReady`; will retry with backoff. | Yes |
| `SETUP_ERROR` | Fatal error during setup. | Yes |
| `MIGRATION_ERROR` | Failed to migrate config schema version. | No |

Sources: `[homeassistant/config_entries.py:153-172]`, `[homeassistant/config_entries.py:182-190]`

### Setup and Migration Flow
When a `ConfigEntry` is loaded:
1. **Migration**: If `entry.version` is older than the handler's `VERSION`, migration routines are invoked.
2. **Setup Lock**: A `setup_lock` is acquired to prevent concurrent setup and unload operations.
3. **Component Setup**: The integration's `async_setup_entry` method is executed.

Sources: `[homeassistant/config_entries.py:136-146]`

## The Loader and Manifests

`loader.py` is responsible for discovering, validating, and loading integration code and their manifests (`manifest.json`).

### Integration Objects
The `Integration` class encapsulates metadata and helper methods:
- `dependencies`: Hard requirements that must load first.
- `after_dependencies`: Soft requirements that load after if present.
- `async_get_component()`: Imports the integration's core module (`__init__.py`).
- `async_get_platform()`: Imports platform-specific modules (e.g., `light.py`).

### Custom Components
Custom integrations are loaded from the `custom_components/` directory. The loader maintains a blacklist (`BLOCKED_CUSTOM_INTEGRATIONS`) for incompatible or crashing custom integrations.

Sources: `[homeassistant/loader.py:1-55]`, `[homeassistant/loader.py:130-202]`

## Data Entry Flow Mechanism

The `data_entry_flow.py` and `config_entries.py` modules interact to provide interactive configuration flows (ConfigFlow) for integrations.

1. **Discovery**: A discovery source (e.g., `SOURCE_ZEROCONF`, `SOURCE_DHCP`) triggers a flow handler via `hass.config_entries.flow.async_init`.
2. **Steps**: Users interact through typed steps (`FlowResultType.FORM`, `FlowResultType.MENU`), submitting dictionaries validated against schemas.
3. **Result**: Upon completion (`FlowResultType.CREATE_ENTRY`), a new `ConfigEntry` is created and stored.

Sources: `[homeassistant/data_entry_flow.py:29-54]`, `[homeassistant/config_entries.py:30-48]`

---

# Page: Entity and Registry Management

# Entity and Registry Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [homeassistant/components/config/area_registry.py](homeassistant/components/config/area_registry.py)
- [homeassistant/components/config/category_registry.py](homeassistant/components/config/category_registry.py)
- [homeassistant/components/config/device_registry.py](homeassistant/components/config/device_registry.py)
- [homeassistant/components/config/entity_registry.py](homeassistant/components/config/entity_registry.py)
- [homeassistant/components/config/floor_registry.py](homeassistant/components/config/floor_registry.py)
- [homeassistant/components/config/label_registry.py](homeassistant/components/config/label_registry.py)
- [homeassistant/helpers/area_registry.py](homeassistant/helpers/area_registry.py)
- [homeassistant/helpers/category_registry.py](homeassistant/helpers/category_registry.py)
- [homeassistant/helpers/device_registry.py](homeassistant/helpers/device_registry.py)
- [homeassistant/helpers/entity.py](homeassistant/helpers/entity.py)
- [homeassistant/helpers/entity_component.py](homeassistant/helpers/entity_component.py)
- [homeassistant/helpers/entity_platform.py](homeassistant/helpers/entity_platform.py)
- [homeassistant/helpers/entity_registry.py](homeassistant/helpers/entity_registry.py)
- [homeassistant/helpers/floor_registry.py](homeassistant/helpers/floor_registry.py)
- [homeassistant/helpers/issue_registry.py](homeassistant/helpers/issue_registry.py)
- [homeassistant/helpers/label_registry.py](homeassistant/helpers/label_registry.py)
- [homeassistant/helpers/normalized_name_base_registry.py](homeassistant/helpers/normalized_name_base_registry.py)
- [homeassistant/helpers/registry.py](homeassistant/helpers/registry.py)
- [homeassistant/helpers/service.py](homeassistant/helpers/service.py)
- [homeassistant/helpers/target.py](homeassistant/helpers/target.py)
- [homeassistant/helpers/template/extensions/devices.py](homeassistant/helpers/template/extensions/devices.py)
- [homeassistant/util/frozen_dataclass_compat.py](homeassistant/util/frozen_dataclass_compat.py)
- [tests/components/config/test_area_registry.py](tests/components/config/test_area_registry.py)
- [tests/components/config/test_category_registry.py](tests/components/config/test_category_registry.py)
- [tests/components/config/test_device_registry.py](tests/components/config/test_device_registry.py)
- [tests/components/config/test_entity_registry.py](tests/components/config/test_entity_registry.py)
- [tests/components/config/test_floor_registry.py](tests/components/config/test_floor_registry.py)
- [tests/components/config/test_label_registry.py](tests/components/config/test_label_registry.py)
- [tests/components/network/snapshots/test_init.ambr](tests/components/network/snapshots/test_init.ambr)
- [tests/components/workday/snapshots/test_binary_sensor.ambr](tests/components/workday/snapshots/test_binary_sensor.ambr)
- [tests/helpers/snapshots/test_entity.ambr](tests/helpers/snapshots/test_entity.ambr)
- [tests/helpers/template/extensions/test_devices.py](tests/helpers/template/extensions/test_devices.py)
- [tests/helpers/template/extensions/test_issues.py](tests/helpers/template/extensions/test_issues.py)
- [tests/helpers/test_area_registry.py](tests/helpers/test_area_registry.py)
- [tests/helpers/test_category_registry.py](tests/helpers/test_category_registry.py)
- [tests/helpers/test_device_registry.py](tests/helpers/test_device_registry.py)
- [tests/helpers/test_entity.py](tests/helpers/test_entity.py)
- [tests/helpers/test_entity_component.py](tests/helpers/test_entity_component.py)
- [tests/helpers/test_entity_platform.py](tests/helpers/test_entity_platform.py)
- [tests/helpers/test_entity_registry.py](tests/helpers/test_entity_registry.py)
- [tests/helpers/test_floor_registry.py](tests/helpers/test_floor_registry.py)
- [tests/helpers/test_issue_registry.py](tests/helpers/test_issue_registry.py)
- [tests/helpers/test_label_registry.py](tests/helpers/test_label_registry.py)
- [tests/helpers/test_normalized_name_base_registry.py](tests/helpers/test_normalized_name_base_registry.py)
- [tests/helpers/test_registry.py](tests/helpers/test_registry.py)
- [tests/helpers/test_service.py](tests/helpers/test_service.py)
- [tests/helpers/test_target.py](tests/helpers/test_target.py)
- [tests/snapshots/test_config_entries.ambr](tests/snapshots/test_config_entries.ambr)

</details>



This page documents the entity lifecycle management system and the registry infrastructure in Home Assistant. It covers how entities are created, registered, and organized through various registry systems, and how services target entities using these registries.

## Registry System Architecture

Home Assistant maintains several interconnected registries that track entities, devices, and their organizational structures. These registries persist data to storage and provide fast lookup mechanisms for the runtime system.

Title: Core Registry Relationships
```mermaid
graph TB
    subgraph "Core Registries"
        ER["EntityRegistry<br/>core.entity_registry"]
        DR["DeviceRegistry<br/>core.device_registry"]
        AR["AreaRegistry<br/>core.area_registry"]
        FR["FloorRegistry<br/>core.floor_registry"]
        LR["LabelRegistry<br/>core.label_registry"]
    end
    
    subgraph "Runtime Entities"
        Entity["Entity instances<br/>entity.Entity"]
        EntityPlatform["EntityPlatform<br/>manages entities"]
        StateMachine["StateMachine<br/>current states"]
    end
    
    subgraph "Config System"
        ConfigEntry["ConfigEntry<br/>integration setup"]
        ConfigSubentry["ConfigSubentry<br/>sub-configurations"]
    end
    
    subgraph "Organization"
        Area["AreaEntry<br/>physical location"]
        Floor["FloorEntry<br/>building level"]
        Label["LabelEntry<br/>custom tags"]
    end
    
    Entity -->|"registers in"| ER
    Entity -->|"writes state to"| StateMachine
    Entity -->|"linked to"| DR
    EntityPlatform -->|"manages"| Entity
    
    ER -->|"references"| DR
    ER -->|"references"| AR
    ER -->|"has"| Label
    ER -->|"belongs to"| ConfigEntry
    
    DR -->|"references"| AR
    DR -->|"has"| Label
    DR -->|"belongs to"| ConfigEntry
    DR -->|"has"| ConfigSubentry
    
    AR -->|"on"| FR
    AR -->|"has"| Label
    
    ConfigEntry -->|"creates"| DR
    ConfigEntry -->|"creates"| Entity
```

**Key Registry Relationships:**
- **EntityRegistry**: Persistent metadata for all entities (enabled/disabled state, names, areas, etc.) [homeassistant/helpers/entity_registry.py:1-9]()
- **DeviceRegistry**: Tracks devices that entities belong to [homeassistant/helpers/device_registry.py:1-2]()
- **AreaRegistry**: Defines physical locations (rooms) for organizing devices and entities [homeassistant/helpers/area_registry.py:1-5]()
- **FloorRegistry**: Defines building levels that contain areas [homeassistant/helpers/floor_registry.py:1-5]()
- **LabelRegistry**: Custom tags that can be applied to entities, devices, and areas [homeassistant/helpers/label_registry.py:1-5]()

Sources: [homeassistant/helpers/entity_registry.py:1-75](), [homeassistant/helpers/device_registry.py:1-60](), [homeassistant/helpers/entity.py:57-62]()

## Entity Lifecycle

Entities follow a defined lifecycle from creation through registration to eventual removal. The lifecycle is managed by the `EntityPlatform` class and involves coordination between the entity instance, registries, and the state machine.

Title: Entity Lifecycle States
```mermaid
stateDiagram-v2
    [*] --> Created: Integration creates Entity
    Created --> Adding: EntityPlatform.async_add_entities()
    Adding --> RegistryCheck: Check EntityRegistry
    RegistryCheck --> UpdateRegistry: Entity has unique_id
    RegistryCheck --> GenerateID: No unique_id
    UpdateRegistry --> SetPlatform: Update registry entry
    GenerateID --> SetPlatform: Generate entity_id
    SetPlatform --> InternalAdded: Set platform & hass
    InternalAdded --> WriteState: async_internal_added_to_hass()
    WriteState --> Added: Write initial state
    Added --> Operating: EntityPlatformState.ADDED
    Operating --> Operating: Update state via async_write_ha_state()
    Operating --> Removing: async_remove()
    Removing --> InternalRemove: async_internal_will_remove_from_hass()
    InternalRemove --> [*]: Remove from registries
```

**Entity Platform States:**
The `EntityPlatformState` enum tracks entity lifecycle states such as `NOT_ADDED`, `ADDING`, `ADDED`, and `REMOVED`.

Sources: [homeassistant/helpers/entity.py:227-240](), [homeassistant/helpers/entity_platform.py:520-650]()

### Entity Creation and Registration

When an integration adds entities, the `EntityPlatform` coordinates the registration process:

Title: Entity Registration Sequence
```mermaid
sequenceDiagram
    participant Integration
    participant EntityPlatform
    participant EntityRegistry
    participant DeviceRegistry
    participant Entity
    participant StateMachine
    
    Integration->>EntityPlatform: async_add_entities([entities])
    loop For each entity
        EntityPlatform->>Entity: Set platform, hass
        EntityPlatform->>EntityRegistry: Check for existing entry
        alt Has unique_id
            EntityPlatform->>EntityRegistry: async_get_or_create()
            EntityRegistry->>EntityRegistry: Update metadata
            EntityRegistry-->>EntityPlatform: RegistryEntry
        else No unique_id
            EntityPlatform->>EntityPlatform: Generate entity_id
        end
        alt Has device_info
            EntityPlatform->>DeviceRegistry: async_get_or_create()
            DeviceRegistry-->>EntityPlatform: DeviceEntry
        end
        EntityPlatform->>Entity: async_internal_added_to_hass()
        Entity->>Entity: Subscribe to registry updates
        Entity->>Entity: Call async_added_to_hass()
        EntityPlatform->>Entity: async_write_ha_state()
        Entity->>StateMachine: Write initial state
    end
```

**Key Steps:**
1. **Platform Assignment**: Entity receives references to `hass` and `platform` [homeassistant/helpers/entity_platform.py:550-560]()
2. **Registry Check**: If entity has `unique_id`, check/create registry entry [homeassistant/helpers/entity_platform.py:580-600]()
3. **Entity ID Generation**: Generate `entity_id` from domain and name/object_id [homeassistant/helpers/entity.py:105-138]()
4. **Device Registration**: If entity provides `device_info`, create/update device [homeassistant/helpers/entity_platform.py:610-630]()
5. **Internal Hooks**: Call `async_internal_added_to_hass()` for setup [homeassistant/helpers/entity.py:1230-1250]()
6. **Integration Hooks**: Call entity's `async_added_to_hass()` method [homeassistant/helpers/entity.py:1260-1280]()
7. **State Writing**: Write initial state to state machine [homeassistant/helpers/entity.py:1300-1320]()

Sources: [homeassistant/helpers/entity_platform.py:520-650](), [homeassistant/helpers/entity.py:1230-1350]()

### Entity State Updates

Entities update their state in the state machine through two primary methods:

**`async_write_ha_state()`** - Direct state write without polling:
- Used by entities that push their state updates [homeassistant/helpers/entity.py:1012-1020]()
- Calculates state from entity properties [homeassistant/helpers/entity.py:1020-1028]()
- Writes directly to state machine [homeassistant/helpers/entity.py:1025-1030]()

**`async_update_ha_state(force_refresh=True)`** - State write with update:
- Calls entity's `async_update()` or `update()` method first [homeassistant/helpers/entity.py:945-960]()
- Then writes state to state machine [homeassistant/helpers/entity.py:970-982]()

Sources: [homeassistant/helpers/entity.py:945-1030]()

## Entity Registry

The `EntityRegistry` provides persistent storage for entity metadata that survives restarts. It stores information about entities even when they are not currently loaded [homeassistant/helpers/entity_registry.py:1-9]().

### Registry Entry Structure

Title: Entity Registry Data Model
```mermaid
classDiagram
    class RegistryEntry {
        +str entity_id
        +str unique_id
        +str platform
        +str domain
        +str config_entry_id
        +str config_subentry_id
        +str device_id
        +str area_id
        +list~AliasEntry~ aliases
        +Mapping capabilities
        +str device_class
        +EntityCategory entity_category
        +RegistryEntryDisabler disabled_by
        +bool has_entity_name
        +RegistryEntryHider hidden_by
        +str icon
        +set~str~ labels
        +str name
        +str original_name
        +int supported_features
        +str translation_key
        +datetime created_at
    }
    
    class EntityRegistry {
        +EntityRegistryItems entities
        +dict deleted_entities
        +async_get_or_create()
        +async_update_entity()
        +async_remove()
        +async_get()
        +async_get_entity_id()
    }
    
    class EntityRegistryItems {
        +dict~str,RegistryEntry~ data
        +dict~str,RegistryEntry~ _entry_ids
        +dict~tuple,str~ _index
        +dict _config_entry_id_index
        +dict _device_id_index
        +dict _area_id_index
        +dict _labels_index
    }
    
    EntityRegistry --> EntityRegistryItems
    EntityRegistryItems --> RegistryEntry
```

**Index Structures:**
- **Primary Key**: `entity_id` → `RegistryEntry` [homeassistant/helpers/entity_registry.py:627-630]()
- **ID Index**: `entry.id` → `RegistryEntry` [homeassistant/helpers/entity_registry.py:635-640]()
- **Unique Index**: `(domain, platform, unique_id)` → `entity_id` [homeassistant/helpers/entity_registry.py:645-650]()
- **Device Index**: `device_id` → `set[entity_id]` [homeassistant/helpers/entity_registry.py:660-665]()

Sources: [homeassistant/helpers/entity_registry.py:202-350](), [homeassistant/helpers/entity_registry.py:627-722]()

### Entity Registry Operations

| Operation | Method | Purpose |
|-----------|--------|---------|
| Get/Create | `async_get_or_create()` | Find existing or create new entry [homeassistant/helpers/entity_registry.py:900-950]() |
| Update | `async_update_entity()` | Modify entity metadata [homeassistant/helpers/entity_registry.py:1200-1250]() |
| Remove | `async_remove()` | Remove entity from registry [homeassistant/helpers/entity_registry.py:1300-1320]() |
| Lookup by ID | `async_get(entity_id)` | Get entry by entity_id [homeassistant/helpers/entity_registry.py:850-860]() |

Sources: [homeassistant/helpers/entity_registry.py:850-1350]()

## Device Registry

The `DeviceRegistry` tracks devices that entities belong to. Devices represent physical or logical hardware units [homeassistant/helpers/device_registry.py:1-2]().

### Device Entry Structure

Title: Device Registry Data Model
```mermaid
classDiagram
    class DeviceEntry {
        +str id
        +set~str~ config_entries
        +set~tuple~ identifiers
        +set~tuple~ connections
        +str manufacturer
        +str model
        +str name
        +str sw_version
        +str hw_version
        +str area_id
        +set~str~ labels
        +DeviceEntryDisabler disabled_by
        +DeviceEntryType entry_type
        +str via_device_id
    }
    
    class DeviceRegistry {
        +ActiveDeviceRegistryItems devices
        +async_get_or_create()
        +async_update_device()
        +async_remove_device()
        +async_get()
    }
    
    DeviceRegistry --> ActiveDeviceRegistryItems
    ActiveDeviceRegistryItems --> DeviceEntry
```

**Device Identifiers:**
- **Identifiers**: Set of `(domain, unique_id)` tuples [homeassistant/helpers/device_registry.py:95-96]()
- **Connections**: Set of `(connection_type, value)` tuples [homeassistant/helpers/device_registry.py:89-90]()

Sources: [homeassistant/helpers/device_registry.py:322-453](), [homeassistant/helpers/device_registry.py:707-800]()

## Organizational Registries

### Area Registry
Areas represent physical locations (rooms). Entities and devices link to areas via `area_id` [homeassistant/helpers/area_registry.py:75-110]().

### Floor Registry
Floors represent building levels (e.g., Ground Floor, First Floor). Areas link to floors via `floor_id` [homeassistant/helpers/floor_registry.py:40-100]().

### Label Registry
Labels are custom tags applied to entities, devices, or areas for arbitrary categorization [homeassistant/helpers/label_registry.py:40-100]().

Sources: [homeassistant/helpers/area_registry.py:75-110](), [homeassistant/helpers/floor_registry.py:40-100](), [homeassistant/helpers/label_registry.py:40-100]()

## Service Targeting

Service calls resolve targets (areas, devices, labels) into a set of entity IDs.

Title: Service Target Resolution
```mermaid
graph TB
    ServiceCall["ServiceCall.data"]
    
    EntityIDs["entity_id: ['light.living_room']"]
    DeviceIDs["device_id: ['abc123']"]
    AreaIDs["area_id: ['living_room']"]
    FloorIDs["floor_id: ['first_floor']"]
    LabelIDs["label_id: ['bedroom_lights']"]
    
    ExtractReferenced["async_extract_referenced_entity_ids()"]
    
    ER["EntityRegistry"]
    DR["DeviceRegistry"]
    AR["AreaRegistry"]
    
    ResolvedEntities["Set of entity_ids"]
    
    ServiceCall --> EntityIDs
    ServiceCall --> DeviceIDs
    ServiceCall --> AreaIDs
    ServiceCall --> FloorIDs
    ServiceCall --> LabelIDs
    
    EntityIDs --> ExtractReferenced
    DeviceIDs --> ExtractReferenced
    AreaIDs --> ExtractReferenced
    FloorIDs --> ExtractReferenced
    LabelIDs --> ExtractReferenced
    
    ExtractReferenced --> ER
    ExtractReferenced --> DR
    ExtractReferenced --> AR
    
    ER --> ResolvedEntities
    DR --> ResolvedEntities
    AR --> ResolvedEntities
```

Sources: [homeassistant/helpers/service.py:675-850](), [homeassistant/helpers/target.py:1-50]()

## Entity Platform Management

The `EntityPlatform` class manages all entities for a specific platform (e.g., `hue.light`) [homeassistant/helpers/entity_platform.py:197-202]().

**Key Responsibilities:**
- **Entity Lifecycle**: Add and remove entities [homeassistant/helpers/entity_platform.py:520-650]()
- **Polling**: Coordinate updates for entities with `should_poll=True` [homeassistant/helpers/entity_platform.py:850-900]()
- **Parallel Updates**: Limit concurrent updates using a semaphore [homeassistant/helpers/entity_platform.py:276-310]()

Sources: [homeassistant/helpers/entity_platform.py:197-350](), [homeassistant/helpers/entity_component.py:65-100]()

## Registry Storage and Persistence

Registries persist data to JSON files in the `.storage` directory using the `storage.py` helper.

| Registry | Storage Key | File |
|----------|-------------|------|
| Entity Registry | `core.entity_registry` | `.storage/core.entity_registry` [homeassistant/helpers/entity_registry.py:84]() |
| Device Registry | `core.device_registry` | `.storage/core.device_registry` [homeassistant/helpers/device_registry.py:58]() |

**Registry Events:**
Registries fire events when data changes:
- `entity_registry_updated` [homeassistant/helpers/entity_registry.py:76-78]()
- `device_registry_updated` [homeassistant/helpers/device_registry.py:55-57]()

Sources: [homeassistant/helpers/entity_registry.py:81-84](), [homeassistant/helpers/device_registry.py:55-60]()

---

# Page: Event System, Templating, and WebSocket API

# Event System, Templating, and WebSocket API

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.pre-commit-config.yaml](.pre-commit-config.yaml)
- [homeassistant/__main__.py](homeassistant/__main__.py)
- [homeassistant/components/file_upload/__init__.py](homeassistant/components/file_upload/__init__.py)
- [homeassistant/components/file_upload/manifest.json](homeassistant/components/file_upload/manifest.json)
- [homeassistant/components/homeassistant/system_health.py](homeassistant/components/homeassistant/system_health.py)
- [homeassistant/components/http/__init__.py](homeassistant/components/http/__init__.py)
- [homeassistant/components/http/auth.py](homeassistant/components/http/auth.py)
- [homeassistant/components/http/auth_util.py](homeassistant/components/http/auth_util.py)
- [homeassistant/components/http/ban.py](homeassistant/components/http/ban.py)
- [homeassistant/components/http/config.py](homeassistant/components/http/config.py)
- [homeassistant/components/http/const.py](homeassistant/components/http/const.py)
- [homeassistant/components/http/manifest.json](homeassistant/components/http/manifest.json)
- [homeassistant/components/http/repairs.py](homeassistant/components/http/repairs.py)
- [homeassistant/components/http/request_context.py](homeassistant/components/http/request_context.py)
- [homeassistant/components/http/server.py](homeassistant/components/http/server.py)
- [homeassistant/components/http/strings.json](homeassistant/components/http/strings.json)
- [homeassistant/components/http/websocket_api.py](homeassistant/components/http/websocket_api.py)
- [homeassistant/components/number/__init__.py](homeassistant/components/number/__init__.py)
- [homeassistant/components/number/const.py](homeassistant/components/number/const.py)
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
- [homeassistant/components/websocket_api/__init__.py](homeassistant/components/websocket_api/__init__.py)
- [homeassistant/components/websocket_api/auth.py](homeassistant/components/websocket_api/auth.py)
- [homeassistant/components/websocket_api/automation.py](homeassistant/components/websocket_api/automation.py)
- [homeassistant/components/websocket_api/commands.py](homeassistant/components/websocket_api/commands.py)
- [homeassistant/components/websocket_api/connection.py](homeassistant/components/websocket_api/connection.py)
- [homeassistant/components/websocket_api/const.py](homeassistant/components/websocket_api/const.py)
- [homeassistant/components/websocket_api/decorators.py](homeassistant/components/websocket_api/decorators.py)
- [homeassistant/components/websocket_api/http.py](homeassistant/components/websocket_api/http.py)
- [homeassistant/components/websocket_api/messages.py](homeassistant/components/websocket_api/messages.py)
- [homeassistant/const.py](homeassistant/const.py)
- [homeassistant/helpers/debounce.py](homeassistant/helpers/debounce.py)
- [homeassistant/helpers/discovery.py](homeassistant/helpers/discovery.py)
- [homeassistant/helpers/dispatcher.py](homeassistant/helpers/dispatcher.py)
- [homeassistant/helpers/event.py](homeassistant/helpers/event.py)
- [homeassistant/helpers/network.py](homeassistant/helpers/network.py)
- [homeassistant/helpers/system_info.py](homeassistant/helpers/system_info.py)
- [homeassistant/helpers/template/extensions/datetime.py](homeassistant/helpers/template/extensions/datetime.py)
- [homeassistant/helpers/update_coordinator.py](homeassistant/helpers/update_coordinator.py)
- [homeassistant/requirements.py](homeassistant/requirements.py)
- [homeassistant/runner.py](homeassistant/runner.py)
- [homeassistant/util/dt.py](homeassistant/util/dt.py)
- [homeassistant/util/logging.py](homeassistant/util/logging.py)
- [homeassistant/util/package.py](homeassistant/util/package.py)
- [homeassistant/util/system_info.py](homeassistant/util/system_info.py)
- [homeassistant/util/ulid.py](homeassistant/util/ulid.py)
- [homeassistant/util/unit_conversion.py](homeassistant/util/unit_conversion.py)
- [homeassistant/util/unit_system.py](homeassistant/util/unit_system.py)
- [homeassistant/util/uuid.py](homeassistant/util/uuid.py)
- [pyproject.toml](pyproject.toml)
- [requirements.txt](requirements.txt)
- [requirements_test_pre_commit.txt](requirements_test_pre_commit.txt)
- [script/hassfest/__main__.py](script/hassfest/__main__.py)
- [script/hassfest/docker/Dockerfile](script/hassfest/docker/Dockerfile)
- [tests/components/file_upload/conftest.py](tests/components/file_upload/conftest.py)
- [tests/components/file_upload/test_init.py](tests/components/file_upload/test_init.py)
- [tests/components/history/test_websocket_api.py](tests/components/history/test_websocket_api.py)
- [tests/components/http/test_auth.py](tests/components/http/test_auth.py)
- [tests/components/http/test_ban.py](tests/components/http/test_ban.py)
- [tests/components/http/test_init.py](tests/components/http/test_init.py)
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
- [tests/components/websocket_api/test_auth.py](tests/components/websocket_api/test_auth.py)
- [tests/components/websocket_api/test_commands.py](tests/components/websocket_api/test_commands.py)
- [tests/components/websocket_api/test_connection.py](tests/components/websocket_api/test_connection.py)
- [tests/components/websocket_api/test_decorators.py](tests/components/websocket_api/test_decorators.py)
- [tests/components/websocket_api/test_http.py](tests/components/websocket_api/test_http.py)
- [tests/components/websocket_api/test_init.py](tests/components/websocket_api/test_init.py)
- [tests/components/websocket_api/test_messages.py](tests/components/websocket_api/test_messages.py)
- [tests/conftest.py](tests/conftest.py)
- [tests/helpers/template/extensions/test_datetime.py](tests/helpers/template/extensions/test_datetime.py)
- [tests/helpers/test_debounce.py](tests/helpers/test_debounce.py)
- [tests/helpers/test_dispatcher.py](tests/helpers/test_dispatcher.py)
- [tests/helpers/test_event.py](tests/helpers/test_event.py)
- [tests/helpers/test_network.py](tests/helpers/test_network.py)
- [tests/helpers/test_system_info.py](tests/helpers/test_system_info.py)
- [tests/helpers/test_update_coordinator.py](tests/helpers/test_update_coordinator.py)
- [tests/scripts/test_check_config.py](tests/scripts/test_check_config.py)
- [tests/test_circular_imports.py](tests/test_circular_imports.py)
- [tests/test_main.py](tests/test_main.py)
- [tests/test_requirements.py](tests/test_requirements.py)
- [tests/test_runner.py](tests/test_runner.py)
- [tests/test_test_fixtures.py](tests/test_test_fixtures.py)
- [tests/util/test_dt.py](tests/util/test_dt.py)
- [tests/util/test_logging.py](tests/util/test_logging.py)
- [tests/util/test_package.py](tests/util/test_package.py)
- [tests/util/test_system_info.py](tests/util/test_system_info.py)
- [tests/util/test_ulid.py](tests/util/test_ulid.py)
- [tests/util/test_unit_conversion.py](tests/util/test_unit_conversion.py)
- [tests/util/test_unit_system.py](tests/util/test_unit_system.py)
- [tests/util/test_uuid.py](tests/util/test_uuid.py)

</details>



This document details the event bus architecture, the Jinja2-based template rendering system, event tracking helpers, the `DataUpdateCoordinator` and debouncer helpers, and the WebSocket API that facilitates real-time communication between the Home Assistant core and its frontends. It also covers unit systems and time utilities.

## Event Bus Architecture

The event bus (`homeassistant.core.EventBus`) is the central hub for all internal communication. It uses an asynchronous, observer-pattern design where components can fire events or listen for specific event types.

### Event Tracking Infrastructure

To optimize performance, Home Assistant provides high-level helpers in `homeassistant/helpers/event.py` that wrap the raw event bus. These helpers use keyed data structures (`_KeyedEventTracker`) to avoid $O(N)$ lookup times when many listeners are active [homeassistant/helpers/event.py:93-124]().

```mermaid
graph TD
    subgraph "Code Entity Space"
        EventBus["homeassistant.core.EventBus"]
        TrackState["async_track_state_change_event"]
        KeyedTracker["_KeyedEventTracker"]
        HassJob["homeassistant.core.HassJob"]
    end

    subgraph "Natural Language Space"
        Event["System Event"]
        Listener["State Listener"]
        Callback["Action Callback"]
    end

    Event --> EventBus
    TrackState --> KeyedTracker
    KeyedTracker --> EventBus
    Callback --> HassJob
    HassJob --> TrackState
```
*Sources: [homeassistant/helpers/event.py:93-124](), [homeassistant/core.py]()*

The `_KeyedEventTracker` maintains a mapping of entity IDs to `HassJob` objects, allowing the system to dispatch state change notifications directly to relevant subscribers without scanning the entire registry [homeassistant/helpers/event.py:93-124]().

### Specialized Tracking Helpers

| Helper Function | Purpose | Implementation Detail |
| :--- | :--- | :--- |
| `async_track_state_change_event` | Listen for changes to specific entities. | Uses `_TRACK_STATE_CHANGE_DATA` `HassKey` for storage [homeassistant/helpers/event.py:58-60](). |
| `async_track_template_result` | Re-render a template when its dependencies change. | Uses `RenderInfo` to extract referenced entities [homeassistant/helpers/event.py:54-55](). |
| `async_track_time_interval` | Fire a callback at regular intervals. | Uses `async_track_point_in_utc_time` recursively [homeassistant/helpers/event.py:50](). |
| `async_track_sunrise` / `sunset` | Track solar events. | Uses `astral` library via `get_astral_event_next` [homeassistant/helpers/event.py:20-21](). |

*Sources: [homeassistant/helpers/event.py:20-60](), [homeassistant/helpers/event.py:50](), [homeassistant/helpers/event.py:58-60]*

---

## Templating System

Home Assistant uses Jinja2 for its templating engine, extended with custom filters and functions to interact with the state machine.

### Template Rendering and Dependency Tracking

The `Template` class handles the rendering logic. A critical feature is the ability to determine which entities a template depends on without executing it fully, using `RenderInfo` [homeassistant/helpers/event.py:54-55]().

```mermaid
sequenceDiagram
    participant App as "homeassistant.helpers.event"
    participant TH as "homeassistant.helpers.template.Template"
    participant RI as "homeassistant.helpers.template.render_info.RenderInfo"
    participant EM as "homeassistant.core.EventBus"

    App->>TH: "async_track_template_result(template)"
    TH->>RI: "analyze(template)"
    RI-->>TH: "List of referenced entities/domains"
    TH->>EM: "async_track_state_change_filtered(entities)"
    Note over EM: "Monitors Event Bus"
    EM->>TH: "State Change Detected"
    TH->>TH: "async_render()"
    TH->>App: "Callback with result"
```
*Sources: [homeassistant/helpers/event.py:54-55](), [homeassistant/helpers/template.py]()*

---

## DataUpdateCoordinator and Debouncer Helpers

The `DataUpdateCoordinator` class manages fetching data from a single endpoint or device to prevent polling multiple times per entity.

### Coordinator Architecture

- **Polling Staggering:** Selects a random microsecond offset between `RANDOM_MICROSECOND_MIN` and `RANDOM_MICROSECOND_MAX` to stagger refreshes and avoid thundering herds [homeassistant/helpers/event.py:87-88]().
- **Debouncing:** Integrates with `Debouncer` to coalesce rapid `request_refresh` calls into a single batched update [homeassistant/helpers/update_coordinator.py]().
- **Lifecycle Management:** Automatically registers cleanup hooks on config entry unload or shutdown [homeassistant/helpers/update_coordinator.py]().

```mermaid
graph TD
    subgraph "Code Entity Space"
        Coordinator["homeassistant.helpers.update_coordinator.DataUpdateCoordinator"]
        Debouncer["homeassistant.helpers.debounce.Debouncer"]
        Refresh["_async_refresh"]
        Listeners["_listeners"]
    end

    subgraph "Natural Language Space"
        DeviceAPI["External Device API"]
        Entities["Associated Entities"]
    end

    Coordinator --> Debouncer
    Debouncer --> Refresh
    Refresh --> DeviceAPI
    DeviceAPI --> Listeners
    Listeners --> Entities
```
*Sources: [homeassistant/helpers/event.py:87-88](), [homeassistant/helpers/update_coordinator.py](), [homeassistant/helpers/debounce.py]()*

---

## WebSocket API

The WebSocket API provides a bidirectional communication channel for frontends and mobile apps [homeassistant/components/websocket_api/commands.py]().

### Command Registration and Execution

Commands are registered using `async_register_commands`, mapping command strings to handlers protected by authorization and schema validation [homeassistant/components/websocket_api/commands.py]().

```mermaid
graph LR
    subgraph "Websocket Entity Space"
        WS_Conn["homeassistant.components.websocket_api.connection.ActiveConnection"]
        WS_Cmd["homeassistant.components.websocket_api.decorators.websocket_command"]
        WS_Msg["homeassistant.components.websocket_api.messages.construct_result_message"]
        WS_Reg["homeassistant.components.websocket_api.commands.async_register_commands"]
    end

    subgraph "API Commands"
        SubEvents["handle_subscribe_events"]
        CallService["handle_call_service"]
        RenderTemplate["handle_render_template"]
    end

    WS_Reg --> SubEvents
    WS_Reg --> CallService
    WS_Reg --> RenderTemplate
    SubEvents --> WS_Cmd
    WS_Cmd --> WS_Conn
    WS_Conn --> WS_Msg
```
*Sources: [homeassistant/components/websocket_api/commands.py](), [homeassistant/components/websocket_api/connection.py]()*

### Efficient Event Streaming

Subscriptions like `subscribe_events` check user permissions per event via helpers before pushing cached event payloads down the active connection [homeassistant/components/websocket_api/commands.py]().

*Sources: [homeassistant/components/websocket_api/commands.py]()*

---

## Unit Systems and Time Utilities

Home Assistant maintains a global `UnitSystem` to handle conversions between Metric and Imperial (US Customary) units.

### Unit Conversion
The `UnitSystem` class defines standard units for temperature, distance, accumulated precipitation, and more, providing conversion methods based on core configuration [homeassistant/util/unit_system.py]().

*Sources: [homeassistant/util/unit_system.py]()*

### Time Utilities
The `homeassistant.util.dt` module provides standardized wrappers for `datetime` operations, ensuring all internal times are handled as UTC and correctly localized at system boundaries [homeassistant/util/dt.py]().

*   `utcnow()`: Returns the current time in UTC [homeassistant/util/dt.py]().
*   `now()`: Returns the current time in the local timezone [homeassistant/util/dt.py]().
*   `parse_datetime()`: Safely converts strings to datetime objects [homeassistant/util/dt.py]().

*Sources: [homeassistant/util/dt.py](), [homeassistant/helpers/event.py]()*

---

# Page: Configuration Validation and Automation

# Configuration Validation and Automation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [homeassistant/components/automation/__init__.py](homeassistant/components/automation/__init__.py)
- [homeassistant/components/automation/blueprints/motion_light.yaml](homeassistant/components/automation/blueprints/motion_light.yaml)
- [homeassistant/components/automation/blueprints/notify_leaving_zone.yaml](homeassistant/components/automation/blueprints/notify_leaving_zone.yaml)
- [homeassistant/components/automation/config.py](homeassistant/components/automation/config.py)
- [homeassistant/components/automation/const.py](homeassistant/components/automation/const.py)
- [homeassistant/components/automation/entity.py](homeassistant/components/automation/entity.py)
- [homeassistant/components/automation/helpers.py](homeassistant/components/automation/helpers.py)
- [homeassistant/components/automation/services.py](homeassistant/components/automation/services.py)
- [homeassistant/components/automation/trace.py](homeassistant/components/automation/trace.py)
- [homeassistant/components/blueprint/__init__.py](homeassistant/components/blueprint/__init__.py)
- [homeassistant/components/blueprint/const.py](homeassistant/components/blueprint/const.py)
- [homeassistant/components/blueprint/errors.py](homeassistant/components/blueprint/errors.py)
- [homeassistant/components/blueprint/importer.py](homeassistant/components/blueprint/importer.py)
- [homeassistant/components/blueprint/models.py](homeassistant/components/blueprint/models.py)
- [homeassistant/components/blueprint/schemas.py](homeassistant/components/blueprint/schemas.py)
- [homeassistant/components/blueprint/websocket_api.py](homeassistant/components/blueprint/websocket_api.py)
- [homeassistant/components/logbook/rest_api.py](homeassistant/components/logbook/rest_api.py)
- [homeassistant/components/mqtt/icons.json](homeassistant/components/mqtt/icons.json)
- [homeassistant/components/mqtt/triggers.yaml](homeassistant/components/mqtt/triggers.yaml)
- [homeassistant/components/script/__init__.py](homeassistant/components/script/__init__.py)
- [homeassistant/components/script/blueprints/confirmable_notification.yaml](homeassistant/components/script/blueprints/confirmable_notification.yaml)
- [homeassistant/components/script/config.py](homeassistant/components/script/config.py)
- [homeassistant/components/script/const.py](homeassistant/components/script/const.py)
- [homeassistant/components/script/entity.py](homeassistant/components/script/entity.py)
- [homeassistant/components/script/helpers.py](homeassistant/components/script/helpers.py)
- [homeassistant/components/script/services.py](homeassistant/components/script/services.py)
- [homeassistant/components/script/trace.py](homeassistant/components/script/trace.py)
- [homeassistant/components/script/util.py](homeassistant/components/script/util.py)
- [homeassistant/components/todo/trigger.py](homeassistant/components/todo/trigger.py)
- [homeassistant/components/trace/__init__.py](homeassistant/components/trace/__init__.py)
- [homeassistant/components/trace/const.py](homeassistant/components/trace/const.py)
- [homeassistant/components/trace/models.py](homeassistant/components/trace/models.py)
- [homeassistant/components/trace/util.py](homeassistant/components/trace/util.py)
- [homeassistant/components/trace/websocket_api.py](homeassistant/components/trace/websocket_api.py)
- [homeassistant/components/zwave_js/device_action.py](homeassistant/components/zwave_js/device_action.py)
- [homeassistant/components/zwave_js/device_automation_helpers.py](homeassistant/components/zwave_js/device_automation_helpers.py)
- [homeassistant/components/zwave_js/device_condition.py](homeassistant/components/zwave_js/device_condition.py)
- [homeassistant/components/zwave_js/device_trigger.py](homeassistant/components/zwave_js/device_trigger.py)
- [homeassistant/components/zwave_js/trigger.py](homeassistant/components/zwave_js/trigger.py)
- [homeassistant/components/zwave_js/triggers/event.py](homeassistant/components/zwave_js/triggers/event.py)
- [homeassistant/components/zwave_js/triggers/value_updated.py](homeassistant/components/zwave_js/triggers/value_updated.py)
- [homeassistant/helpers/condition/__init__.py](homeassistant/helpers/condition/__init__.py)
- [homeassistant/helpers/condition/entity_condition.py](homeassistant/helpers/condition/entity_condition.py)
- [homeassistant/helpers/config_validation.py](homeassistant/helpers/config_validation.py)
- [homeassistant/helpers/script.py](homeassistant/helpers/script.py)
- [homeassistant/helpers/selector.py](homeassistant/helpers/selector.py)
- [homeassistant/helpers/trace.py](homeassistant/helpers/trace.py)
- [homeassistant/helpers/trigger/__init__.py](homeassistant/helpers/trigger/__init__.py)
- [homeassistant/helpers/trigger/entity_trigger.py](homeassistant/helpers/trigger/entity_trigger.py)
- [tests/components/automation/test_blueprint.py](tests/components/automation/test_blueprint.py)
- [tests/components/automation/test_init.py](tests/components/automation/test_init.py)
- [tests/components/automation/test_recorder.py](tests/components/automation/test_recorder.py)
- [tests/components/blueprint/test_importer.py](tests/components/blueprint/test_importer.py)
- [tests/components/blueprint/test_models.py](tests/components/blueprint/test_models.py)
- [tests/components/blueprint/test_schemas.py](tests/components/blueprint/test_schemas.py)
- [tests/components/blueprint/test_websocket_api.py](tests/components/blueprint/test_websocket_api.py)
- [tests/components/script/test_blueprint.py](tests/components/script/test_blueprint.py)
- [tests/components/script/test_init.py](tests/components/script/test_init.py)
- [tests/components/script/test_recorder.py](tests/components/script/test_recorder.py)
- [tests/components/todo/test_trigger.py](tests/components/todo/test_trigger.py)
- [tests/components/trace/test_websocket_api.py](tests/components/trace/test_websocket_api.py)
- [tests/components/zwave_js/fixtures/climate_radio_thermostat_ct100_plus_state.json](tests/components/zwave_js/fixtures/climate_radio_thermostat_ct100_plus_state.json)
- [tests/components/zwave_js/test_device_action.py](tests/components/zwave_js/test_device_action.py)
- [tests/components/zwave_js/test_device_condition.py](tests/components/zwave_js/test_device_condition.py)
- [tests/components/zwave_js/test_device_trigger.py](tests/components/zwave_js/test_device_trigger.py)
- [tests/components/zwave_js/test_trigger.py](tests/components/zwave_js/test_trigger.py)
- [tests/helpers/snapshots/test_selector.ambr](tests/helpers/snapshots/test_selector.ambr)
- [tests/helpers/test_condition.py](tests/helpers/test_condition.py)
- [tests/helpers/test_config_validation.py](tests/helpers/test_config_validation.py)
- [tests/helpers/test_script.py](tests/helpers/test_script.py)
- [tests/helpers/test_selector.py](tests/helpers/test_selector.py)
- [tests/helpers/test_trigger.py](tests/helpers/test_trigger.py)
- [tests/testing_config/blueprints/automation/test_event_service.yaml](tests/testing_config/blueprints/automation/test_event_service.yaml)
- [tests/testing_config/blueprints/script/test_service.yaml](tests/testing_config/blueprints/script/test_service.yaml)

</details>



## Purpose and Scope

This document covers the configuration validation system and automation execution engine in Home Assistant. It explains how user configurations are validated using Voluptuous and Probatio schemas [homeassistant/helpers/config_validation.py:1](), how the `Script` class executes sequences of actions with flow control [homeassistant/helpers/script.py:1](), and how `AutomationEntity` combines triggers, conditions, and actions [homeassistant/components/automation/__init__.py:1](). It also details the Trace system for debugging, Blueprint support, and Selector helpers used in the UI [homeassistant/helpers/selector.py:1]().

---

## Configuration Validation System

### Voluptuous and Probatio Integration

Home Assistant uses schema validation libraries including Voluptuous and Probatio for configuration validation [homeassistant/helpers/config_validation.py:1](). The `config_validation.py` module provides custom validators and schema definitions that extend validation for Home Assistant-specific data types like entity IDs, templates, and time periods [homeassistant/helpers/config_validation.py:28-118]().

**Core Validator Types:**

| Validator | Purpose | Implementation Reference |
|-----------|---------|-------------------------|
| `entity_id` | Validates entity ID format | [homeassistant/helpers/config_validation.py:100-102]() |
| `boolean` | Coerces strings/ints to bool | [homeassistant/helpers/config_validation.py:217-230]() |
| `latitude` | Validates latitude ranges | [homeassistant/helpers/config_validation.py:186-191]() |
| `port` | Validates TCP/UDP ports | [homeassistant/helpers/config_validation.py:196-196]() |

The validation system is thread-safe and context-aware, using `ContextVar` (`_validating_async`) to track whether validation is happening in an async-friendly manner [homeassistant/helpers/config_validation.py:144-146](). If a validator marked with `@not_async_friendly` is called within the event loop, it raises `MustValidateInExecutor` [homeassistant/helpers/config_validation.py:148-163]().

Diagram: Validation Space to Code Entity Space Mapping
```mermaid
graph TB
    subgraph "Validation Space"
        CONFIG["User YAML Config"]
        SCHEMA["probatio.Schema"]
        CV_MOD["homeassistant.helpers.config_validation"]
    end

    subgraph "Code Entity Space"
        VAL_FUNC["cv.boolean() / cv.entity_id()"]
        EXEC_CHECK["not_async_friendly()"]
        ERR["MustValidateInExecutor"]
    end

    CONFIG --> SCHEMA
    SCHEMA --> CV_MOD
    CV_MOD --> VAL_FUNC
    VAL_FUNC --> EXEC_CHECK
    EXEC_CHECK -- "Async loop detected" --> ERR
```
Sources: [homeassistant/helpers/config_validation.py:1-164]()

### Selector Helpers

Selectors provide a way to describe the input required for a configuration field, which the frontend uses to render appropriate UI controls (e.g., entity dropdowns, device pickers) [homeassistant/helpers/selector.py:1]().

Diagram: Natural Language Space to Selector Code Space
```mermaid
graph LR
    subgraph "Natural Language Space"
        UI_INPUT["User UI Selection"]
        CFG_DEF["Field Configuration"]
    end

    subgraph "Code Entity Space"
        S_FUNC["selector(config)"]
        V_FUNC["validate_selector(config)"]
        REG["SELECTORS Registry"]
        SEL_CLS["class Selector"]
    end

    UI_INPUT --> S_FUNC
    CFG_DEF --> V_FUNC
    S_FUNC --> REG
    REG --> SEL_CLS
```

Selectors like `EntitySelector` and `DeviceSelector` support complex filtering by domain, device class, or supported features using registry metadata [homeassistant/helpers/selector.py:22-56](), [homeassistant/helpers/selector.py:173-190]().
Sources: [homeassistant/helpers/selector.py:22-56](), [homeassistant/helpers/selector.py:173-190]()

---

## Script Execution Engine

### Script Class Architecture

The `Script` class in `script.py` is the core execution engine for action sequences [homeassistant/helpers/script.py:1](). It manages the lifecycle of a script run, handles execution modes, and provides variable scoping [homeassistant/helpers/script.py:113-128]().

Diagram: Script Class and Run Architecture
```mermaid
graph TB
    subgraph "Code Entity Space"
        SCRIPT["class Script"]
        SRUN["_ScriptRun"]
        SVAR["class ScriptVariables"]
    end

    subgraph "Execution Logic"
        MODE["CONF_MODE (single/restart/parallel/queued)"]
        STEP["_async_step()"]
        TRACE["trace_action"]
    end

    SCRIPT -- "creates" --> SRUN
    SRUN -- "uses" --> SVAR
    SRUN -- "iterates" --> STEP
    STEP -- "wraps" --> TRACE
```
Sources: [homeassistant/helpers/script.py:113-128](), [homeassistant/helpers/script.py:193-234]()

### Script Execution Modes

Scripts support four execution modes controlled by `CONF_MODE` [homeassistant/helpers/script.py:48](). These determine behavior when a script is triggered while an instance is already running [homeassistant/helpers/script.py:116-126]().

| Mode | Constant | Behavior |
|------|----------|----------|
| **Single** | `SCRIPT_MODE_SINGLE` | Abort new run; log warning. |
| **Restart** | `SCRIPT_MODE_RESTART` | Stop current run; start new one. |
| **Queued** | `SCRIPT_MODE_QUEUED` | Start new run after current finishes. |
| **Parallel** | `SCRIPT_MODE_PARALLEL` | Start new run immediately alongside. |

Sources: [homeassistant/helpers/script.py:116-126]()

### Action Types and Flow Control

The script engine supports a variety of actions, dispatched via step handlers [homeassistant/helpers/script.py:3]():
* **Service Calls:** Invokes services with optional `response_variable` support [homeassistant/helpers/script.py:51]().
* **Conditions:** Evaluates runtime conditions and halts script execution if criteria fail [homeassistant/helpers/script.py:30]().
* **Wait for Trigger:** Pauses execution until a specified trigger event occurs [homeassistant/helpers/script.py:64]().
* **Repeat Loops:** Handles `count`, `while`, `until`, and `for_each` control structures [homeassistant/helpers/script.py:46-65]().
* **Choose Branches:** Provides multi-way conditional switching (`choose`, `then`, `default`) [homeassistant/helpers/script.py:29-39]().
Sources: [homeassistant/helpers/script.py:3-128]()

---

## Automation System

### AutomationEntity and Triggers

`AutomationEntity` extends base entity classes to bridge event triggers, condition filters, and script action sequences [homeassistant/components/automation/__init__.py:26]().

Diagram: Natural Language Space to Automation Code Entities
```mermaid
graph TD
    subgraph "Natural Language Space"
        TRIG["When state changes..."]
        COND["And if temperature > 20..."]
        ACT["Then turn on light."]
    end

    subgraph "Code Entity Space"
        AE["class AutomationEntity"]
        TH["module trigger_helper"]
        CH["module condition_helper"]
        SC["class Script"]
    end

    TRIG --> TH
    COND --> CH
    ACT --> SC
    TH --> AE
    CH --> AE
    SC --> AE
```

**Execution Flow:**
1. **Triggering:** When a configured trigger fires, it invokes the trigger handler associated with the automation [homeassistant/components/automation/__init__.py:185-195]().
2. **Variable Injection:** Trigger context and payload data are packaged into script variables [homeassistant/helpers/script.py:97]().
3. **Condition Evaluation:** Conditions are checked using condition checking helpers [homeassistant/helpers/script.py:94]().
4. **Action Execution:** If conditions pass, the underlying `Script` instance executes its action sequence [homeassistant/helpers/script.py:113-128]().
Sources: [homeassistant/components/automation/__init__.py:1-213](), [homeassistant/helpers/script.py:94-128]()

### Blueprint Support

Blueprints allow users to share reusable automation and script logic [homeassistant/components/automation/__init__.py:27](). The automation and script components use the blueprint subsystem to load template definitions and substitute user inputs [homeassistant/components/automation/__init__.py:192](), [homeassistant/components/script/__init__.py:172]().
Sources: [homeassistant/components/automation/__init__.py:192](), [homeassistant/components/script/__init__.py:172]()

### Trace System

The Trace system provides a detailed audit record of automation and script runs, allowing inspection of execution paths, variable diffs, and failures [homeassistant/helpers/trace.py:1]().

### Trace Elements and ContextVars

Each step in a script or automation records a `TraceElement` containing [homeassistant/helpers/script.py:194-198]():
* `variables`: Changed variables at the current step snapshot [homeassistant/helpers/script.py:196]().
* `result`: Step outcomes or evaluated branch results [homeassistant/helpers/script.py:108]().
* `path`: Structural location within the configuration tree [homeassistant/helpers/script.py:106]().

Tracing relies on context variables (`trace_stack_cv`, `trace_path_stack_cv`) to track nesting across asynchronous boundaries [homeassistant/helpers/script.py:107-112]().
Sources: [homeassistant/helpers/script.py:99-114](), [homeassistant/helpers/script.py:194-198]()

---

# Page: Data Management

# Data Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.pre-commit-config.yaml](.pre-commit-config.yaml)
- [homeassistant/components/backup/__init__.py](homeassistant/components/backup/__init__.py)
- [homeassistant/components/backup/agent.py](homeassistant/components/backup/agent.py)
- [homeassistant/components/backup/backup.py](homeassistant/components/backup/backup.py)
- [homeassistant/components/backup/config.py](homeassistant/components/backup/config.py)
- [homeassistant/components/backup/config_flow.py](homeassistant/components/backup/config_flow.py)
- [homeassistant/components/backup/coordinator.py](homeassistant/components/backup/coordinator.py)
- [homeassistant/components/backup/diagnostics.py](homeassistant/components/backup/diagnostics.py)
- [homeassistant/components/backup/entity.py](homeassistant/components/backup/entity.py)
- [homeassistant/components/backup/event.py](homeassistant/components/backup/event.py)
- [homeassistant/components/backup/http.py](homeassistant/components/backup/http.py)
- [homeassistant/components/backup/icons.json](homeassistant/components/backup/icons.json)
- [homeassistant/components/backup/manager.py](homeassistant/components/backup/manager.py)
- [homeassistant/components/backup/models.py](homeassistant/components/backup/models.py)
- [homeassistant/components/backup/sensor.py](homeassistant/components/backup/sensor.py)
- [homeassistant/components/backup/services.yaml](homeassistant/components/backup/services.yaml)
- [homeassistant/components/backup/store.py](homeassistant/components/backup/store.py)
- [homeassistant/components/backup/strings.json](homeassistant/components/backup/strings.json)
- [homeassistant/components/backup/util.py](homeassistant/components/backup/util.py)
- [homeassistant/components/backup/websocket.py](homeassistant/components/backup/websocket.py)
- [homeassistant/components/cloud/backup.py](homeassistant/components/cloud/backup.py)
- [homeassistant/components/hassio/backup.py](homeassistant/components/hassio/backup.py)
- [homeassistant/components/kitchen_sink/backup.py](homeassistant/components/kitchen_sink/backup.py)
- [homeassistant/components/number/__init__.py](homeassistant/components/number/__init__.py)
- [homeassistant/components/number/const.py](homeassistant/components/number/const.py)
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
- [homeassistant/const.py](homeassistant/const.py)
- [homeassistant/util/ulid.py](homeassistant/util/ulid.py)
- [homeassistant/util/unit_conversion.py](homeassistant/util/unit_conversion.py)
- [homeassistant/util/unit_system.py](homeassistant/util/unit_system.py)
- [homeassistant/util/uuid.py](homeassistant/util/uuid.py)
- [pyproject.toml](pyproject.toml)
- [requirements.txt](requirements.txt)
- [requirements_test_pre_commit.txt](requirements_test_pre_commit.txt)
- [script/hassfest/__main__.py](script/hassfest/__main__.py)
- [script/hassfest/docker/Dockerfile](script/hassfest/docker/Dockerfile)
- [tests/components/backup/common.py](tests/components/backup/common.py)
- [tests/components/backup/conftest.py](tests/components/backup/conftest.py)
- [tests/components/backup/fixtures/test_backups/c0cb53bd_supervisor.tar.decrypted](tests/components/backup/fixtures/test_backups/c0cb53bd_supervisor.tar.decrypted)
- [tests/components/backup/fixtures/test_backups/c0cb53bd_supervisor.tar.encrypted_v3](tests/components/backup/fixtures/test_backups/c0cb53bd_supervisor.tar.encrypted_v3)
- [tests/components/backup/snapshots/test_backup.ambr](tests/components/backup/snapshots/test_backup.ambr)
- [tests/components/backup/snapshots/test_diagnostics.ambr](tests/components/backup/snapshots/test_diagnostics.ambr)
- [tests/components/backup/snapshots/test_event.ambr](tests/components/backup/snapshots/test_event.ambr)
- [tests/components/backup/snapshots/test_sensors.ambr](tests/components/backup/snapshots/test_sensors.ambr)
- [tests/components/backup/snapshots/test_store.ambr](tests/components/backup/snapshots/test_store.ambr)
- [tests/components/backup/snapshots/test_websocket.ambr](tests/components/backup/snapshots/test_websocket.ambr)
- [tests/components/backup/test_backup.py](tests/components/backup/test_backup.py)
- [tests/components/backup/test_diagnostics.py](tests/components/backup/test_diagnostics.py)
- [tests/components/backup/test_event.py](tests/components/backup/test_event.py)
- [tests/components/backup/test_http.py](tests/components/backup/test_http.py)
- [tests/components/backup/test_manager.py](tests/components/backup/test_manager.py)
- [tests/components/backup/test_sensors.py](tests/components/backup/test_sensors.py)
- [tests/components/backup/test_store.py](tests/components/backup/test_store.py)
- [tests/components/backup/test_util.py](tests/components/backup/test_util.py)
- [tests/components/backup/test_websocket.py](tests/components/backup/test_websocket.py)
- [tests/components/cloud/test_backup.py](tests/components/cloud/test_backup.py)
- [tests/components/conftest.py](tests/components/conftest.py)
- [tests/components/hassio/common.py](tests/components/hassio/common.py)
- [tests/components/hassio/snapshots/test_backup.ambr](tests/components/hassio/snapshots/test_backup.ambr)
- [tests/components/hassio/test_backup.py](tests/components/hassio/test_backup.py)
- [tests/components/history/test_websocket_api.py](tests/components/history/test_websocket_api.py)
- [tests/components/kitchen_sink/test_backup.py](tests/components/kitchen_sink/test_backup.py)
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
- [tests/conftest.py](tests/conftest.py)
- [tests/test_test_fixtures.py](tests/test_test_fixtures.py)
- [tests/util/test_ulid.py](tests/util/test_ulid.py)
- [tests/util/test_unit_conversion.py](tests/util/test_unit_conversion.py)
- [tests/util/test_unit_system.py](tests/util/test_unit_system.py)
- [tests/util/test_uuid.py](tests/util/test_uuid.py)

</details>



## Purpose and Scope

This document provides an architectural overview of Home Assistant's data persistence layer, focusing on the `recorder` component, long-term statistics, backup management, and the HTTP/storage infrastructure. The `recorder` component is responsible for persisting entity states, system events, and compiled statistics in a relational database, enabling historical tracking, trending, and energy analysis.

As a parent page, this section introduces high-level concepts and links to detailed child pages:
- For database architecture, schema migrations, query strategies, and consumer integrations like History and Logbook, see [Recorder and Statistics](#3.1).
- For backup managers, network/cloud backup agents, and the JSON-based `helpers/storage.py` persistence, see [Backup and Storage Helpers](#3.2).
- For analytical and helper sensors that compute metrics from history and long-term statistics, see [Derived and Analytical Sensors](#3.3).
- For the energy data model, validation, WebSocket API, and utility integrations (`opower`, `tibber`, `dsmr`, etc.), see [Energy Dashboard and Utility Data](#3.4).

Sources: [homeassistant/components/recorder/__init__.py:1-201](), [homeassistant/components/recorder/core.py:1-148]()

## Database Architecture

The persistence layer uses SQLAlchemy as its database abstraction layer, supporting SQLite, MySQL/MariaDB, and PostgreSQL via the `SupportedDialect` enumeration [homeassistant/components/recorder/const.py:62-62](). Database connections are managed via custom pooling strategies (`RecorderPool`, `MutexPool`) in [homeassistant/components/recorder/pool.py]().

| Database | Dialect Identifier | Minimum Version | Connection URL Prefix |
|----------|--------------------|-----------------|-----------------------|
| SQLite | `SupportedDialect.SQLITE` | 3.40.1 [homeassistant/components/recorder/util.py:93-93]() | `sqlite:///` [homeassistant/components/recorder/__init__.py:54-54]() |
| MySQL/MariaDB | `SupportedDialect.MYSQL` | 8.0.0 / 10.3.0 [homeassistant/components/recorder/util.py:79-91]() | `mysql://` or `mysql+pymysql://` |
| PostgreSQL | `SupportedDialect.POSTGRESQL` | 12.0 [homeassistant/components/recorder/util.py:92-92]() | `postgresql://` |

The database schema is versioned via `SCHEMA_VERSION` in [homeassistant/components/recorder/db_schema.py:75-75]() and utilizes declarative models inheriting from `Base` and `LegacyBase` [homeassistant/components/recorder/db_schema.py:79-82]().

Sources: [homeassistant/components/recorder/__init__.py:55-128](), [homeassistant/components/recorder/const.py:45-67](), [homeassistant/components/recorder/db_schema.py:68-96](), [homeassistant/components/recorder/util.py:78-92]()

## Database Schema Overview

```mermaid
erDiagram
    RecorderRuns ||--o{ States : "belongs_to"
    RecorderRuns ||--o{ Events : "belongs_to"
    
    StatesMeta ||--o{ States : "references"
    StateAttributes ||--o{ States : "references"
    EventTypes ||--o{ Events : "references"
    EventData ||--o{ Events : "references"
    
    StatisticsMeta ||--o{ Statistics : "references"
    StatisticsMeta ||--o{ StatisticsShortTerm : "references"
    
    RecorderRuns {
        int run_id PK
        datetime start
        datetime end
        datetime created
    }
    
    States {
        int state_id PK
        int metadata_id FK
        string state
        int attributes_id FK
        datetime last_updated_ts
        datetime last_changed_ts
    }
    
    StatesMeta {
        int metadata_id PK
        string entity_id
    }
    
    Events {
        int event_id PK
        int event_type_id FK
        int data_id FK
        datetime time_fired_ts
        bytes context_id_bin
    }
    
    Statistics {
        int id PK
        int metadata_id FK
        datetime start_ts
        float mean
        float min
        float max
        float sum
        float state
    }
    
    StatisticsMeta {
        int id PK
        string statistic_id
        string source
        string unit_of_measurement
        string unit_class
    }
```

To optimize write throughput and avoid duplicating bulky strings, the schema delegates metadata and attribute dictionaries to specialized table managers:
- `StatesMetaManager`: Maps entity IDs to `metadata_id` [homeassistant/components/recorder/core.py:83-83]()
- `StateAttributesManager`: Deduplicates attribute payloads using content hashing [homeassistant/components/recorder/core.py:81-81]()
- `EventTypeManager`: Maps event type strings to numeric IDs [homeassistant/components/recorder/core.py:79-79]()
- `EventDataManager`: Deduplicates event data payloads [homeassistant/components/recorder/core.py:78-78]()
- `StatisticsMetaManager`: Manages long-term statistics metadata and unit conversions [homeassistant/components/recorder/core.py:84-84]()

For full details, see [Recorder and Statistics](#3.1).

Sources: [homeassistant/components/recorder/db_schema.py:68-96](), [homeassistant/components/recorder/core.py:78-87]()

## The Recorder Component Architecture

### Threaded Execution and Task Queue

```mermaid
graph TB
    subgraph "Main Thread - Event Loop"
        HASS["HomeAssistant"]
        EVENT_BUS["EventBus"]
        STATES["StateMachine"]
        LISTENER["_event_listener"]
    end
    
    subgraph "Recorder Thread Space"
        RECORDER["Recorder instance<br/>(threading.Thread)"]
        QUEUE["_queue: SimpleQueue"]
        SESSION["event_session: Session"]
        
        subgraph "Managers"
            STATES_META["StatesMetaManager"]
            STATE_ATTRS["StateAttributesManager"]
        end
        
        subgraph "Task Loop"
            RUN["run()"]
            PROCESS["_process_one_task_or_event()"]
            COMMIT["_commit_event_session_or_retry()"]
        end
    end
    
    subgraph "Database Executor Pool"
        POOL["DBInterruptibleThreadPoolExecutor"]
    end
    
    subgraph "Database Storage"
        ENG["SQLAlchemy Engine"]
        DB[(Database)]
    end
    
    EVENT_BUS -->|"async_fire"| LISTENER
    STATES -->|"async_set"| EVENT_BUS
    LISTENER -->|"queue.put_nowait"| QUEUE
    
    RECORDER -->|"executes"| RUN
    RUN -->|"queue.get()"| QUEUE
    RUN --> PROCESS
    PROCESS --> SESSION
    PROCESS --> STATES_META
    PROCESS --> STATE_ATTRS
    RUN --> COMMIT
    
    COMMIT --> SESSION
    SESSION --> ENG
    ENG --> DB
    
    HASS -->|"async_add_executor_job"| POOL
    POOL --> ENG
```

The `Recorder` class subclasses `threading.Thread` [homeassistant/components/recorder/core.py:146-146]() and operates asynchronously from the main event loop. Incoming state change events and database tasks are pushed into a thread-safe `SimpleQueue` [homeassistant/components/recorder/core.py:176-176]() and committed in batches according to `commit_interval`. Long-running queries are offloaded to `DBInterruptibleThreadPoolExecutor` [homeassistant/components/recorder/core.py:75-75]().

For details on queue management, session lifecycles, and query optimizations, see [Recorder and Statistics](#3.1).

Sources: [homeassistant/components/recorder/core.py:75-203](), [homeassistant/components/recorder/__init__.py:141-182]()

## Statistics System

The statistics subsystem compiles high-frequency state data into long-term metrics across two intervals:
1. **Short-Term Statistics (5-minute)**: Triggered every 5 minutes by `StatisticsTask` or `CompileMissingStatisticsTask` [homeassistant/components/recorder/tasks.py:94-100](), querying sensor entities via `_get_sensor_states()` [homeassistant/components/sensor/recorder.py:135-157]() and computing aggregates based on `SensorStateClass` [homeassistant/components/sensor/recorder.py:66-75](). Stored in `StatisticsShortTerm` [homeassistant/components/recorder/db_schema.py:100-100]().
2. **Long-Term Statistics (Hourly)**: Aggregates twelve 5-minute intervals into hourly records in `Statistics` [homeassistant/components/recorder/statistics.py:168-191](), supporting arithmetic and circular mean calculations [homeassistant/components/recorder/models.py:102-102]().

For complete implementation details, see [Recorder and Statistics](#3.1). For analytical entities that consume this data, see [Derived and Analytical Sensors](#3.3) and [Energy Dashboard and Utility Data](#3.4).

Sources: [homeassistant/components/recorder/statistics.py:168-203](), [homeassistant/components/sensor/recorder.py:66-157](), [homeassistant/components/recorder/tasks.py:94-106]()

## Schema Migrations and Maintenance

Database schema updates are managed through `migration.py` [homeassistant/components/recorder/migration.py:1-3](). Depending on the target schema version, migrations execute either synchronously at startup (non-live) or asynchronously in the background once startup completes (live migration, supported from schema version 48 onward) [homeassistant/components/recorder/migration.py:131-135](). Automatic purging and repacking utilities (`PurgeTask`) maintain database size constraints [homeassistant/components/recorder/tasks.py:96-96]().

For details on migration workflows and error recovery, see [Recorder and Statistics](#3.1).

Sources: [homeassistant/components/recorder/migration.py:1-145](), [homeassistant/components/recorder/tasks.py:85-104]()

## Backup Management and JSON Storage

Beyond relational data persistence, Home Assistant includes:
- **Backup Manager**: Coordinates system backups, supporting local archives, Supervisor (`hassio`) integration, and cloud/network storage agents (Google Drive, OneDrive, S3, WebDAV) [homeassistant/components/backup/manager.py:1-130](). For details, see [Backup and Storage Helpers](#3.2).
- **Storage Helper**: Located at `helpers/storage.py`, it provides asynchronous JSON file persistence utilizing atomic writes, used extensively by registries (Entity, Device, Area) and component state handlers. For details, see [Backup and Storage Helpers](#3.2).

Sources: [homeassistant/components/backup/manager.py:1-130]()

---

# Page: Recorder and Statistics

# Recorder and Statistics

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.pre-commit-config.yaml](.pre-commit-config.yaml)
- [homeassistant/components/history/__init__.py](homeassistant/components/history/__init__.py)
- [homeassistant/components/history/helpers.py](homeassistant/components/history/helpers.py)
- [homeassistant/components/history/websocket_api.py](homeassistant/components/history/websocket_api.py)
- [homeassistant/components/logbook/__init__.py](homeassistant/components/logbook/__init__.py)
- [homeassistant/components/logbook/const.py](homeassistant/components/logbook/const.py)
- [homeassistant/components/logbook/helpers.py](homeassistant/components/logbook/helpers.py)
- [homeassistant/components/logbook/models.py](homeassistant/components/logbook/models.py)
- [homeassistant/components/logbook/processor.py](homeassistant/components/logbook/processor.py)
- [homeassistant/components/logbook/queries/__init__.py](homeassistant/components/logbook/queries/__init__.py)
- [homeassistant/components/logbook/queries/all.py](homeassistant/components/logbook/queries/all.py)
- [homeassistant/components/logbook/queries/common.py](homeassistant/components/logbook/queries/common.py)
- [homeassistant/components/logbook/queries/devices.py](homeassistant/components/logbook/queries/devices.py)
- [homeassistant/components/logbook/queries/entities.py](homeassistant/components/logbook/queries/entities.py)
- [homeassistant/components/logbook/queries/entities_and_devices.py](homeassistant/components/logbook/queries/entities_and_devices.py)
- [homeassistant/components/logbook/websocket_api.py](homeassistant/components/logbook/websocket_api.py)
- [homeassistant/components/number/__init__.py](homeassistant/components/number/__init__.py)
- [homeassistant/components/number/const.py](homeassistant/components/number/const.py)
- [homeassistant/components/recorder/__init__.py](homeassistant/components/recorder/__init__.py)
- [homeassistant/components/recorder/const.py](homeassistant/components/recorder/const.py)
- [homeassistant/components/recorder/core.py](homeassistant/components/recorder/core.py)
- [homeassistant/components/recorder/db_schema.py](homeassistant/components/recorder/db_schema.py)
- [homeassistant/components/recorder/filters.py](homeassistant/components/recorder/filters.py)
- [homeassistant/components/recorder/history/__init__.py](homeassistant/components/recorder/history/__init__.py)
- [homeassistant/components/recorder/history/const.py](homeassistant/components/recorder/history/const.py)
- [homeassistant/components/recorder/migration.py](homeassistant/components/recorder/migration.py)
- [homeassistant/components/recorder/models/__init__.py](homeassistant/components/recorder/models/__init__.py)
- [homeassistant/components/recorder/models/context.py](homeassistant/components/recorder/models/context.py)
- [homeassistant/components/recorder/models/state.py](homeassistant/components/recorder/models/state.py)
- [homeassistant/components/recorder/purge.py](homeassistant/components/recorder/purge.py)
- [homeassistant/components/recorder/queries.py](homeassistant/components/recorder/queries.py)
- [homeassistant/components/recorder/statistics.py](homeassistant/components/recorder/statistics.py)
- [homeassistant/components/recorder/table_managers/states.py](homeassistant/components/recorder/table_managers/states.py)
- [homeassistant/components/recorder/tasks.py](homeassistant/components/recorder/tasks.py)
- [homeassistant/components/recorder/util.py](homeassistant/components/recorder/util.py)
- [homeassistant/components/recorder/websocket_api.py](homeassistant/components/recorder/websocket_api.py)
- [homeassistant/components/sensor/__init__.py](homeassistant/components/sensor/__init__.py)
- [homeassistant/components/sensor/const.py](homeassistant/components/sensor/const.py)
- [homeassistant/components/sensor/device_condition.py](homeassistant/components/sensor/device_condition.py)
- [homeassistant/components/sensor/device_trigger.py](homeassistant/components/sensor/device_trigger.py)
- [homeassistant/components/sensor/recorder.py](homeassistant/components/sensor/recorder.py)
- [homeassistant/components/sensor/strings.json](homeassistant/components/sensor/strings.json)
- [homeassistant/const.py](homeassistant/const.py)
- [homeassistant/util/ulid.py](homeassistant/util/ulid.py)
- [homeassistant/util/unit_conversion.py](homeassistant/util/unit_conversion.py)
- [homeassistant/util/unit_system.py](homeassistant/util/unit_system.py)
- [homeassistant/util/uuid.py](homeassistant/util/uuid.py)
- [pyproject.toml](pyproject.toml)
- [requirements.txt](requirements.txt)
- [requirements_test_pre_commit.txt](requirements_test_pre_commit.txt)
- [script/hassfest/__main__.py](script/hassfest/__main__.py)
- [script/hassfest/docker/Dockerfile](script/hassfest/docker/Dockerfile)
- [tests/components/history/test_init.py](tests/components/history/test_init.py)
- [tests/components/history/test_websocket_api.py](tests/components/history/test_websocket_api.py)
- [tests/components/logbook/common.py](tests/components/logbook/common.py)
- [tests/components/logbook/test_init.py](tests/components/logbook/test_init.py)
- [tests/components/logbook/test_models.py](tests/components/logbook/test_models.py)
- [tests/components/logbook/test_websocket_api.py](tests/components/logbook/test_websocket_api.py)
- [tests/components/number/test_init.py](tests/components/number/test_init.py)
- [tests/components/recorder/auto_repairs/statistics/test_duplicates.py](tests/components/recorder/auto_repairs/statistics/test_duplicates.py)
- [tests/components/recorder/test_filters.py](tests/components/recorder/test_filters.py)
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
- [tests/conftest.py](tests/conftest.py)
- [tests/test_test_fixtures.py](tests/test_test_fixtures.py)
- [tests/util/test_ulid.py](tests/util/test_ulid.py)
- [tests/util/test_unit_conversion.py](tests/util/test_unit_conversion.py)
- [tests/util/test_unit_system.py](tests/util/test_unit_system.py)
- [tests/util/test_uuid.py](tests/util/test_uuid.py)

</details>



## Purpose and Scope

The Recorder component persists Home Assistant's state changes, events, and compiled statistics to a relational database for historical queries, trend analysis, and long-term data retention. This document covers the database architecture, the threaded recorder engine (`core.Recorder`), statistics compilation (`statistics.py`), schema migration (`migration.py`), and data lifecycle management.

The system is designed to handle high-frequency event data while providing efficient access to long-term statistics (LTS) through a tiered storage approach utilizing SQLAlchemy.

Sources: [homeassistant/components/recorder/__init__.py:1-51](), [homeassistant/components/recorder/core.py:1-50]()

---

## Architecture Overview

The Recorder operates as a dedicated background thread (`core.Recorder`) that consumes events and states from an in-memory queue and persists them to a database using SQLAlchemy ORM sessions. It supports SQLite, MySQL/MariaDB, and PostgreSQL.

### Natural Language to Code Entity Space: Event Ingestion Pipeline

```mermaid
graph TB
    subgraph "Event Bus & State Machine (Event Loop Space)"
        EB["EventBus<br/>(core.EventBus)"]
        SM["StateMachine<br/>(core.StateMachine)"]
    end
    
    subgraph "Queue & Thread Space"
        Q["SimpleQueue<br/>(queue.SimpleQueue)"]
        REC["Recorder Thread<br/>(core.Recorder)"]
        ES["Session Scope<br/>(util.session_scope)"]
    end
    
    subgraph "Relational Database (SQLAlchemy Space)"
        STATES["states table<br/>(db_schema.States)"]
        EVENTS["events table<br/>(db_schema.Events)"]
        META["metadata tables<br/>(db_schema.StatesMeta)"]
    end
    
    EB -->|"fires events"| Q
    SM -->|"dispatches state_changed"| Q
    Q -->|"queue.get()"| REC
    REC -->|"flushes/commits"| ES
    ES --> STATES
    ES --> EVENTS
    ES --> META
```

Sources: [homeassistant/components/recorder/core.py:144-180](), [homeassistant/components/recorder/statistics.py:636-667]()

---

## Database Schema

The Recorder uses SQLAlchemy declarative models with optimizations for different database engines (`SQLAlchemy==2.1.6`). The schema version is tracked and automatically migrated.

### Core Tables

| Table | Purpose | Key Columns | Code Model |
|-------|---------|-------------|------------|
| `states` | Historical state values | `state_id`, `metadata_id`, `state`, `last_updated_ts` | `db_schema.States` |
| `states_meta` | Entity metadata (`entity_id`) | `metadata_id`, `entity_id` | `db_schema.StatesMeta` |
| `state_attributes` | JSON attributes cache | `attributes_id`, `shared_attrs` | `db_schema.StateAttributes` |
| `events` | Event records | `event_id`, `event_type_id`, `time_fired_ts` | `db_schema.Events` |
| `event_types` | Event type strings | `event_type_id`, `event_type` | `db_schema.EventTypes` |
| `event_data` | Event data JSON | `data_id`, `shared_data` | `db_schema.EventData` |

Sources: [homeassistant/components/recorder/db_schema.py:442-550](), [homeassistant/components/recorder/db_schema.py:680-770]()

### Statistics Tables

| Table | Purpose | Retention | Code Model |
|-------|---------|-----------|------------|
| `statistics_short_term` | 5-minute statistics | ~10 days | `db_schema.StatisticsShortTerm` |
| `statistics` | Hourly statistics | Configurable (default: forever) | `db_schema.Statistics` |
| `statistics_meta` | Statistic metadata | Permanent | `db_schema.StatisticsMeta` |
| `statistics_runs` | Compilation tracking | Permanent | `db_schema.StatisticsRuns` |

Sources: [homeassistant/components/recorder/db_schema.py:800-900]()

### Schema Version and Migration

Current schema version is defined by `SCHEMA_VERSION` [homeassistant/components/recorder/db_schema.py:75-75](). Live migration is supported starting from version 48 [homeassistant/components/recorder/migration.py:134-134]().

```mermaid
graph LR
    INIT["DB Initialization<br/>(core.Recorder._setup_database)"]
    CHECK["Get Schema Version<br/>(migration._get_initial_schema_version)"]
    VAL["Validate Schema<br/>(migration.validate_db_schema)"]
    MIGRATE["Migrate Schema<br/>(migration.migrate_schema)"]
    READY["Database Ready<br/>(core.Recorder.async_recorder_ready)"]
    
    INIT --> CHECK
    CHECK --> VAL
    VAL -->|"version < SCHEMA_VERSION"| MIGRATE
    VAL -->|"version == SCHEMA_VERSION"| READY
    MIGRATE --> READY
```

Sources: [homeassistant/components/recorder/db_schema.py:75-75](), [homeassistant/components/recorder/migration.py:134-136](), [homeassistant/components/recorder/migration.py:224-240]()

---

## The Recorder Thread

### Recorder Class Structure

The `Recorder` class extends `threading.Thread` and manages the entire persistence lifecycle, including the database engine and session factory.

```mermaid
classDiagram
    class Recorder {
        +SimpleQueue _queue
        +Engine engine
        +Session event_session
        +int keep_days
        +run()
        +queue_task(task)
        +get_session()
    }
    
    class RecorderTask {
        <<interface>>
        +run(recorder)
    }
    
    class CommitTask {
    }
    
    class StatisticsTask {
        +datetime start
    }
    
    class StatesMetaManager {
        +get(entity_id, session)
    }
    
    Recorder --> RecorderTask : "processes"
    RecorderTask <|-- CommitTask
    RecorderTask <|-- StatisticsTask
    Recorder --> StatesMetaManager : "uses"
```

Sources: [homeassistant/components/recorder/core.py:144-212](), [homeassistant/components/recorder/tasks.py:102-125](), [homeassistant/components/recorder/core.py:86-86]()

### Table Managers

The Recorder uses specialized manager classes for efficient lookups and caching to minimize database roundtrips for repeated strings.

- **`StatesMetaManager`**: Maps `entity_id` to `metadata_id` [homeassistant/components/recorder/core.py:86-86]().
- **`StateAttributesManager`**: Deduplicates JSON attribute blobs [homeassistant/components/recorder/core.py:84-84]().
- **`EventTypeManager`**: Maps event type strings to integer IDs [homeassistant/components/recorder/core.py:82-82]().
- **`EventDataManager`**: Deduplicates event data JSON [homeassistant/components/recorder/core.py:81-81]().

Sources: [homeassistant/components/recorder/core.py:81-87]()

---

## Statistics Compilation

Statistics are compiled in two stages: short-term (5-minute) and long-term (hourly).

### Natural Language to Code Entity Space: Statistics Compilation Pipeline

```mermaid
graph TB
    subgraph "Scheduling Space"
        START["Scheduled Timer<br/>(async_track_utc_time_change)"]
    end
    
    subgraph "Statistics Engine Space (statistics.py)"
        COMP["Compile Statistics<br/>(statistics.compile_statistics)"]
        CALC["Calculate Metrics<br/>(statistics._time_weighted_arithmetic_mean)"]
        INSERT["Insert Short Term<br/>(db_schema.StatisticsShortTerm)"]
        HOUR{"Minute == 55?"}
        HOURLY["Compile Hourly<br/>(statistics._compile_hourly_statistics)"]
    end
    
    subgraph "Platform Module Space (sensor.recorder)"
        PLAT["Platform Compile<br/>(sensor.recorder.compile_statistics)"]
    end
    
    subgraph "Event Dispatch Space"
        EVENT5["Fire Event<br/>(EVENT_RECORDER_5MIN_STATISTICS_GENERATED)"]
        EVENTH["Fire Event<br/>(EVENT_RECORDER_HOURLY_STATISTICS_GENERATED)"]
    end
    
    START --> COMP
    COMP --> PLAT
    PLAT --> CALC
    CALC --> INSERT
    INSERT --> HOUR
    HOUR -->|"Yes"| HOURLY
    HOUR -->|"No"| EVENT5
    HOURLY --> EVENTH
```

Sources: [homeassistant/components/recorder/statistics.py:636-776](), [homeassistant/components/recorder/statistics.py:529-592]()

### Sensor Statistics Compilation

The sensor platform implements specific logic for different state classes:

- **MEASUREMENT**: Computes `mean`, `min`, `max`. Supports both arithmetic and circular mean (for angles) [homeassistant/components/sensor/recorder.py:65-71]().
- **TOTAL / TOTAL_INCREASING**: Computes `sum` and tracks the last `state`. Handles meter resets for `total_increasing` [homeassistant/components/sensor/recorder.py:72-74]().

Sources: [homeassistant/components/sensor/recorder.py:59-74]()

### Unit Conversion in Statistics

The statistics system normalizes units to ensure long-term consistency even if a sensor's unit of measurement changes. It maps units to their base conversion classes via `_PRIMARY_UNIT_CONVERTERS` [homeassistant/components/recorder/statistics.py:207-223]().

Sources: [homeassistant/components/recorder/statistics.py:207-223](), [homeassistant/components/sensor/recorder.py:273-383]()

---

## Data Purging and Retention

The Recorder automatically purges old data to limit database growth.

### Purge Strategy

The `PurgeTask` handles the removal of data older than `purge_keep_days`.

1. **Delete States/Events**: Rows older than the retention period are removed in batches [homeassistant/components/recorder/purge.py:80-150]().
2. **Orphan Cleanup**: Removes attributes and event data that are no longer referenced [homeassistant/components/recorder/purge.py:160-220]().
3. **Repack**: For SQLite, `VACUUM` is performed to reclaim disk space if `auto_repack` is enabled [homeassistant/components/recorder/purge.py:250-280]().

Sources: [homeassistant/components/recorder/purge.py:1-500](), [homeassistant/components/recorder/__init__.py:106-108]()

---

## Performance and Query Optimization

### Query Strategies

The Recorder uses several strategies to optimize performance:

- **Dedicated Thread**: All database I/O is offloaded from the event loop (`core.Recorder`) [homeassistant/components/recorder/core.py:144-167]().
- **Batch Commits**: Writes are buffered and committed at intervals defined by `commit_interval` [homeassistant/components/recorder/core.py:155-175]().
- **Statement Lambdas**: Uses SQLAlchemy `StatementLambdaElement` for statistics queries to allow for caching of SQL execution plans [homeassistant/components/recorder/statistics.py:24-32]().
- **Index Optimization**: Composite indexes on metadata and timestamp columns ensure efficient range queries for history and statistics [homeassistant/components/recorder/db_schema.py:480-500]().

### Database Engines

| Engine | Optimization |
|--------|--------------|
| **SQLite** | Uses Write-Ahead Logging (WAL) mode and synchronous=NORMAL for performance [homeassistant/components/recorder/util.py:118-121](). |
| **MySQL/MariaDB** | Supports specific character sets and collations [homeassistant/components/recorder/db_schema.py:73-74](). |
| **PostgreSQL** | Uses standard dialect optimizations via SQLAlchemy [homeassistant/components/migration.py:170-176](). |

Sources: [homeassistant/components/recorder/core.py:144-175](), [homeassistant/components/recorder/db_schema.py:73-74](), [homeassistant/components/recorder/util.py:118-121]()

---

## History and Logbook Integration

The `History` and `Logbook` components act as consumers of the Recorder's data.

- **History**: Provides state history for the frontend "History" panel and entity cards. It filters significant states to reduce data transfer.
- **Logbook**: Parses events and states into a human-readable format, utilizing processor helpers to format state changes and events efficiently.

Sources: [homeassistant/components/logbook/__init__.py:114](), [homeassistant/components/history/__init__.py:1-100]()

---

# Page: Backup and Storage Helpers

# Backup and Storage Helpers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [homeassistant/components/backup/__init__.py](homeassistant/components/backup/__init__.py)
- [homeassistant/components/backup/agent.py](homeassistant/components/backup/agent.py)
- [homeassistant/components/backup/backup.py](homeassistant/components/backup/backup.py)
- [homeassistant/components/backup/config.py](homeassistant/components/backup/config.py)
- [homeassistant/components/backup/config_flow.py](homeassistant/components/backup/config_flow.py)
- [homeassistant/components/backup/coordinator.py](homeassistant/components/backup/coordinator.py)
- [homeassistant/components/backup/diagnostics.py](homeassistant/components/backup/diagnostics.py)
- [homeassistant/components/backup/entity.py](homeassistant/components/backup/entity.py)
- [homeassistant/components/backup/event.py](homeassistant/components/backup/event.py)
- [homeassistant/components/backup/http.py](homeassistant/components/backup/http.py)
- [homeassistant/components/backup/icons.json](homeassistant/components/backup/icons.json)
- [homeassistant/components/backup/manager.py](homeassistant/components/backup/manager.py)
- [homeassistant/components/backup/models.py](homeassistant/components/backup/models.py)
- [homeassistant/components/backup/sensor.py](homeassistant/components/backup/sensor.py)
- [homeassistant/components/backup/services.yaml](homeassistant/components/backup/services.yaml)
- [homeassistant/components/backup/store.py](homeassistant/components/backup/store.py)
- [homeassistant/components/backup/strings.json](homeassistant/components/backup/strings.json)
- [homeassistant/components/backup/util.py](homeassistant/components/backup/util.py)
- [homeassistant/components/backup/websocket.py](homeassistant/components/backup/websocket.py)
- [homeassistant/components/cloud/backup.py](homeassistant/components/cloud/backup.py)
- [homeassistant/components/hassio/backup.py](homeassistant/components/hassio/backup.py)
- [homeassistant/components/kitchen_sink/backup.py](homeassistant/components/kitchen_sink/backup.py)
- [homeassistant/components/synology_dsm/__init__.py](homeassistant/components/synology_dsm/__init__.py)
- [homeassistant/components/synology_dsm/backup.py](homeassistant/components/synology_dsm/backup.py)
- [homeassistant/components/synology_dsm/binary_sensor.py](homeassistant/components/synology_dsm/binary_sensor.py)
- [homeassistant/components/synology_dsm/button.py](homeassistant/components/synology_dsm/button.py)
- [homeassistant/components/synology_dsm/camera.py](homeassistant/components/synology_dsm/camera.py)
- [homeassistant/components/synology_dsm/common.py](homeassistant/components/synology_dsm/common.py)
- [homeassistant/components/synology_dsm/config_flow.py](homeassistant/components/synology_dsm/config_flow.py)
- [homeassistant/components/synology_dsm/const.py](homeassistant/components/synology_dsm/const.py)
- [homeassistant/components/synology_dsm/coordinator.py](homeassistant/components/synology_dsm/coordinator.py)
- [homeassistant/components/synology_dsm/entity.py](homeassistant/components/synology_dsm/entity.py)
- [homeassistant/components/synology_dsm/icons.json](homeassistant/components/synology_dsm/icons.json)
- [homeassistant/components/synology_dsm/manifest.json](homeassistant/components/synology_dsm/manifest.json)
- [homeassistant/components/synology_dsm/media_source.py](homeassistant/components/synology_dsm/media_source.py)
- [homeassistant/components/synology_dsm/quality_scale.yaml](homeassistant/components/synology_dsm/quality_scale.yaml)
- [homeassistant/components/synology_dsm/select.py](homeassistant/components/synology_dsm/select.py)
- [homeassistant/components/synology_dsm/sensor.py](homeassistant/components/synology_dsm/sensor.py)
- [homeassistant/components/synology_dsm/services.py](homeassistant/components/synology_dsm/services.py)
- [homeassistant/components/synology_dsm/strings.json](homeassistant/components/synology_dsm/strings.json)
- [homeassistant/components/synology_dsm/switch.py](homeassistant/components/synology_dsm/switch.py)
- [homeassistant/components/synology_dsm/update.py](homeassistant/components/synology_dsm/update.py)
- [tests/components/backup/common.py](tests/components/backup/common.py)
- [tests/components/backup/conftest.py](tests/components/backup/conftest.py)
- [tests/components/backup/fixtures/test_backups/c0cb53bd_supervisor.tar.decrypted](tests/components/backup/fixtures/test_backups/c0cb53bd_supervisor.tar.decrypted)
- [tests/components/backup/fixtures/test_backups/c0cb53bd_supervisor.tar.encrypted_v3](tests/components/backup/fixtures/test_backups/c0cb53bd_supervisor.tar.encrypted_v3)
- [tests/components/backup/snapshots/test_backup.ambr](tests/components/backup/snapshots/test_backup.ambr)
- [tests/components/backup/snapshots/test_diagnostics.ambr](tests/components/backup/snapshots/test_diagnostics.ambr)
- [tests/components/backup/snapshots/test_event.ambr](tests/components/backup/snapshots/test_event.ambr)
- [tests/components/backup/snapshots/test_sensors.ambr](tests/components/backup/snapshots/test_sensors.ambr)
- [tests/components/backup/snapshots/test_store.ambr](tests/components/backup/snapshots/test_store.ambr)
- [tests/components/backup/snapshots/test_websocket.ambr](tests/components/backup/snapshots/test_websocket.ambr)
- [tests/components/backup/test_backup.py](tests/components/backup/test_backup.py)
- [tests/components/backup/test_diagnostics.py](tests/components/backup/test_diagnostics.py)
- [tests/components/backup/test_event.py](tests/components/backup/test_event.py)
- [tests/components/backup/test_http.py](tests/components/backup/test_http.py)
- [tests/components/backup/test_manager.py](tests/components/backup/test_manager.py)
- [tests/components/backup/test_sensors.py](tests/components/backup/test_sensors.py)
- [tests/components/backup/test_store.py](tests/components/backup/test_store.py)
- [tests/components/backup/test_util.py](tests/components/backup/test_util.py)
- [tests/components/backup/test_websocket.py](tests/components/backup/test_websocket.py)
- [tests/components/cloud/test_backup.py](tests/components/cloud/test_backup.py)
- [tests/components/conftest.py](tests/components/conftest.py)
- [tests/components/hassio/common.py](tests/components/hassio/common.py)
- [tests/components/hassio/snapshots/test_backup.ambr](tests/components/hassio/snapshots/test_backup.ambr)
- [tests/components/hassio/test_backup.py](tests/components/hassio/test_backup.py)
- [tests/components/kitchen_sink/test_backup.py](tests/components/kitchen_sink/test_backup.py)
- [tests/components/synology_dsm/common.py](tests/components/synology_dsm/common.py)
- [tests/components/synology_dsm/conftest.py](tests/components/synology_dsm/conftest.py)
- [tests/components/synology_dsm/consts.py](tests/components/synology_dsm/consts.py)
- [tests/components/synology_dsm/snapshots/test_button.ambr](tests/components/synology_dsm/snapshots/test_button.ambr)
- [tests/components/synology_dsm/snapshots/test_config_flow.ambr](tests/components/synology_dsm/snapshots/test_config_flow.ambr)
- [tests/components/synology_dsm/snapshots/test_diagnostics.ambr](tests/components/synology_dsm/snapshots/test_diagnostics.ambr)
- [tests/components/synology_dsm/snapshots/test_select.ambr](tests/components/synology_dsm/snapshots/test_select.ambr)
- [tests/components/synology_dsm/test_backup.py](tests/components/synology_dsm/test_backup.py)
- [tests/components/synology_dsm/test_button.py](tests/components/synology_dsm/test_button.py)
- [tests/components/synology_dsm/test_config_flow.py](tests/components/synology_dsm/test_config_flow.py)
- [tests/components/synology_dsm/test_diagnostics.py](tests/components/synology_dsm/test_diagnostics.py)
- [tests/components/synology_dsm/test_init.py](tests/components/synology_dsm/test_init.py)
- [tests/components/synology_dsm/test_media_source.py](tests/components/synology_dsm/test_media_source.py)
- [tests/components/synology_dsm/test_repairs.py](tests/components/synology_dsm/test_repairs.py)
- [tests/components/synology_dsm/test_select.py](tests/components/synology_dsm/test_select.py)
- [tests/components/synology_dsm/test_sensor.py](tests/components/synology_dsm/test_sensor.py)
- [tests/components/synology_dsm/test_services.py](tests/components/synology_dsm/test_services.py)

</details>



This page documents the mechanisms used by Home Assistant for data persistence, state restoration, and system recovery. It covers the **Backup Manager**, which orchestrates system snapshots across local and remote agents, the **Supervisor (Hassio) Backup Integration**, which provides specialized hardware and container-level backup support, network-attached storage agents (such as Synology DSM), and the **Storage Helper (`helpers/storage.py`)**, the core JSON-based persistence layer utilized by registries and components.

---

## 1. Backup Manager Architecture

The Backup Manager is the core orchestration component responsible for creating, managing, restoring, and synchronizing backups across multiple storage backends called **Backup Agents**. It abstracts differences between local filesystems, cloud providers, and networked storage behind a unified programming model.

### 1.1 Core Components and Classes

- `BackupManager` (`homeassistant/components/backup/manager.py`)  
  The main controller managing backup lifecycle states (e.g., `IDLE`, `CREATE_BACKUP`, `RECEIVE_BACKUP`, `RESTORE_BACKUP`). It tracks ongoing backup operations, enforces concurrency locks, and dispatches tasks to registered backup agents.

- `BackupAgent` (`homeassistant/components/backup/agent.py`)  
  An abstract protocol defining required operations for storage providers: listing existing backups (`async_list_backups`), uploading new archives (`async_upload_backup`), downloading streams (`async_download_backup`), and deleting backups (`async_delete_backup`).

- `LocalBackupAgent` (`homeassistant/components/backup/agent.py`)  
  A concrete `BackupAgent` implementation that stores backups as `.tar` or secure archive files in the local `/backups` directory.

- `CoreBackupReaderWriter` (`homeassistant/components/backup/manager.py`)  
  Internal utility class responsible for gathering Home Assistant configuration, core registries, selected database files, folders, and add-ons into a secure tar archive using `SecureTarArchive` [homeassistant/components/backup/manager.py:21-23]().

### 1.2 Backup Lifecycle and Data Flow

The following diagram bridges natural language descriptions to the concrete code entities involved during backup creation and upload:

Title: Backup Creation Data Flow

```mermaid
sequenceDiagram
    participant User as "User/ServiceCall"
    participant Mgr as "BackupManager (manager.py)"
    participant RW as "CoreBackupReaderWriter (manager.py)"
    participant Agt as "BackupAgent (agent.py)"
    participant FS as "Filesystem/Storage"

    User->>Mgr: async_create_backup()
    Mgr->>Mgr: Set state to CREATE_BACKUP
    Mgr->>RW: async_create_backup()
    RW->>FS: Pack config, registries & folders into SecureTarArchive
    RW-->>Mgr: Return WrittenBackup with open_stream()
    Mgr->>Agt: async_upload_backup(open_stream, backup)
    Agt->>FS: Transfer archive to storage backend
    Mgr->>Mgr: Set state to IDLE
```
Sources: `homeassistant/components/backup/manager.py:1-246`, `homeassistant/components/backup/agent.py:1-50`

---

## 2. Supervisor (Hassio) Backup Integration

The Supervisor integration (`homeassistant/components/hassio/backup.py`) bridges Home Assistant Core with the host Supervisor (`aiohasupervisor`), enabling full system snapshots that include add-ons, core binaries, and host configurations.

### 2.1 SupervisorBackupAgent and Event Listeners

- `SupervisorBackupAgent` subclasses `BackupAgent` [homeassistant/components/hassio/backup.py:160-161]() and proxies all backup requests (upload, download, list, delete) to the Supervisor API via `SupervisorClient` [homeassistant/components/hassio/backup.py:170-190]().
- Dynamic mount discovery is handled by listening to Supervisor job signals (`EVENT_SUPERVISOR_EVENT`) to detect when network shares or backup mounts are added or removed [homeassistant/components/hassio/backup.py:99-126]().

Title: Supervisor Backup Integration Architecture

```mermaid
graph TD
    A["BackupManager"] -->|queries agents| B["SupervisorBackupAgent (hassio/backup.py)"]
    B -->|calls client| C["SupervisorClient (aiohasupervisor)"]
    C -->|REST API| D["Supervisor Backups & Mounts API"]
    E["Supervisor Event Bus"] -->|EVENT_SUPERVISOR_EVENT| F["async_register_backup_agents_listener"]
    F -->|refreshes mounts| B

    subgraph "Code Entities"
        B
        C
        F
    end
    
    subgraph "Supervisor Layer"
        D
        E
    end
```
Sources: `homeassistant/components/hassio/backup.py:1-201`

---

## 3. Cloud and Network Backup Agents

Home Assistant supports extending backup destinations through integrations that register custom `BackupAgent` implementations or mount shares.

- **Cloud Agents**: Integrations like the cloud component (`homeassistant/components/cloud/backup.py`) implement remote agent interfaces to stream backups directly to managed cloud storage.
- **Network Storage Agents**: Network-attached storage integrations, such as Synology DSM (`homeassistant/components/synology_dsm/`), configure shared folders (`CONF_BACKUP_SHARE`, `CONF_BACKUP_PATH`) [homeassistant/components/synology_dsm/const.py:46-47]() and listen for backup agent changes (`DATA_BACKUP_AGENT_LISTENERS`) [homeassistant/components/synology_dsm/__init__.py:174-178]() to expose network shares as reliable backup targets.

Sources: `homeassistant/components/cloud/backup.py:1-50`, `homeassistant/components/synology_dsm/__init__.py:170-178`, `homeassistant/components/synology_dsm/const.py:40-48`

---

## 4. Generic Storage Helper (`helpers/storage.py`)

The `Store` class in `homeassistant/helpers/storage.py` provides the foundational JSON-based persistence layer used across Home Assistant registries (EntityRegistry, DeviceRegistry, AreaRegistry) and internal components.

### 4.1 Design and Implementation Details

- **Atomic Writes**: Utilizes `write_utf8_file_atomic` from file utilities to write JSON payloads to temporary files before replacing the target file, preventing corruption during power loss or abrupt termination.
- **Versioning and Migrations**: Supports schema versioning (`version` parameter in `Store`). When data is loaded, if the stored version does not match the expected version, registered migration functions transform the data structure automatically.
- **Debounced Saving**: Implements delayed saving mechanisms (`Store.async_delay_save`) to coalesce rapid state modification requests into a single disk write operation.

### 4.2 Storage Helper Data Flow

Title: Storage Helper Persistence Flow

```mermaid
graph TD
    A["EntityRegistry / DeviceRegistry"] -->|calls async_save| B["Store (helpers/storage.py)"]
    B -->|serializes JSON| C["json_bytes / json_util"]
    C -->|atomic write| D["write_utf8_file_atomic"]
    D -->|persists to disk| E[".storage/ directory"]
    E -->|reads on startup| B
    B -->|checks version & migrates| F["Migration Handlers"]

    subgraph "Code Entities"
        B
        C
        D
        F
    end
    
    subgraph "Persistence"
        E
    end
```
Sources: `homeassistant/helpers/storage.py:1-120`

---

## 5. Entity State Restoration

Home Assistant entities leverage the storage helper and restore state subsystems to maintain continuity across core restarts.

- The `RestoreStateData` helper uses a dedicated `Store` instance keyed at `core.restore_state` to snapshot entity states into JSON storage.
- States are periodically flushed to disk and loaded during platform setup, allowing entities to recover their previous state, attributes, and context.
- Stored states include expiration checks to discard stale data if an entity fails to re-register within a configured threshold.

Sources: `homeassistant/helpers/restore_state.py:1-150`

---

# Summary

- The **Backup Manager** (`backup/manager.py`) provides state machines, scheduling, and error handling for generating archives and distributing them to agents.
- **Supervisor Integration** (`hassio/backup.py`) connects Home Assistant Core to host-level backup capabilities and dynamic mount storage.
- **Cloud and Network Agents** (such as Synology DSM) extend storage targets for flexible redundancy.
- The **Generic Storage Helper** (`helpers/storage.py`) supplies atomic, versioned JSON persistence relied upon by all major system registries.

---

# Sources

- `homeassistant/components/backup/manager.py:1-246`
- `homeassistant/components/backup/agent.py:1-50`
- `homeassistant/components/hassio/backup.py:1-201`
- `homeassistant/components/synology_dsm/__init__.py:1-178`
- `homeassistant/components/synology_dsm/const.py:1-87`
- `homeassistant/helpers/storage.py:1-120`
- `homeassistant/helpers/restore_state.py:1-150`

---

# Page: Derived and Analytical Sensors

# Derived and Analytical Sensors

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [homeassistant/components/derivative/__init__.py](homeassistant/components/derivative/__init__.py)
- [homeassistant/components/derivative/config_flow.py](homeassistant/components/derivative/config_flow.py)
- [homeassistant/components/derivative/const.py](homeassistant/components/derivative/const.py)
- [homeassistant/components/derivative/icons.json](homeassistant/components/derivative/icons.json)
- [homeassistant/components/derivative/manifest.json](homeassistant/components/derivative/manifest.json)
- [homeassistant/components/derivative/sensor.py](homeassistant/components/derivative/sensor.py)
- [homeassistant/components/derivative/services.yaml](homeassistant/components/derivative/services.yaml)
- [homeassistant/components/derivative/strings.json](homeassistant/components/derivative/strings.json)
- [homeassistant/components/filter/__init__.py](homeassistant/components/filter/__init__.py)
- [homeassistant/components/filter/config_flow.py](homeassistant/components/filter/config_flow.py)
- [homeassistant/components/filter/const.py](homeassistant/components/filter/const.py)
- [homeassistant/components/filter/manifest.json](homeassistant/components/filter/manifest.json)
- [homeassistant/components/filter/sensor.py](homeassistant/components/filter/sensor.py)
- [homeassistant/components/filter/strings.json](homeassistant/components/filter/strings.json)
- [homeassistant/components/generic_hygrostat/__init__.py](homeassistant/components/generic_hygrostat/__init__.py)
- [homeassistant/components/generic_hygrostat/config_flow.py](homeassistant/components/generic_hygrostat/config_flow.py)
- [homeassistant/components/generic_hygrostat/const.py](homeassistant/components/generic_hygrostat/const.py)
- [homeassistant/components/generic_hygrostat/humidifier.py](homeassistant/components/generic_hygrostat/humidifier.py)
- [homeassistant/components/generic_hygrostat/manifest.json](homeassistant/components/generic_hygrostat/manifest.json)
- [homeassistant/components/generic_hygrostat/strings.json](homeassistant/components/generic_hygrostat/strings.json)
- [homeassistant/components/generic_thermostat/__init__.py](homeassistant/components/generic_thermostat/__init__.py)
- [homeassistant/components/generic_thermostat/climate.py](homeassistant/components/generic_thermostat/climate.py)
- [homeassistant/components/generic_thermostat/config_flow.py](homeassistant/components/generic_thermostat/config_flow.py)
- [homeassistant/components/generic_thermostat/const.py](homeassistant/components/generic_thermostat/const.py)
- [homeassistant/components/generic_thermostat/manifest.json](homeassistant/components/generic_thermostat/manifest.json)
- [homeassistant/components/generic_thermostat/strings.json](homeassistant/components/generic_thermostat/strings.json)
- [homeassistant/components/history_stats/__init__.py](homeassistant/components/history_stats/__init__.py)
- [homeassistant/components/history_stats/config_flow.py](homeassistant/components/history_stats/config_flow.py)
- [homeassistant/components/history_stats/const.py](homeassistant/components/history_stats/const.py)
- [homeassistant/components/history_stats/coordinator.py](homeassistant/components/history_stats/coordinator.py)
- [homeassistant/components/history_stats/data.py](homeassistant/components/history_stats/data.py)
- [homeassistant/components/history_stats/helpers.py](homeassistant/components/history_stats/helpers.py)
- [homeassistant/components/history_stats/manifest.json](homeassistant/components/history_stats/manifest.json)
- [homeassistant/components/history_stats/sensor.py](homeassistant/components/history_stats/sensor.py)
- [homeassistant/components/history_stats/strings.json](homeassistant/components/history_stats/strings.json)
- [homeassistant/components/integration/__init__.py](homeassistant/components/integration/__init__.py)
- [homeassistant/components/integration/config_flow.py](homeassistant/components/integration/config_flow.py)
- [homeassistant/components/integration/const.py](homeassistant/components/integration/const.py)
- [homeassistant/components/integration/manifest.json](homeassistant/components/integration/manifest.json)
- [homeassistant/components/integration/sensor.py](homeassistant/components/integration/sensor.py)
- [homeassistant/components/integration/strings.json](homeassistant/components/integration/strings.json)
- [homeassistant/components/local_calendar/diagnostics.py](homeassistant/components/local_calendar/diagnostics.py)
- [homeassistant/components/min_max/__init__.py](homeassistant/components/min_max/__init__.py)
- [homeassistant/components/min_max/config_flow.py](homeassistant/components/min_max/config_flow.py)
- [homeassistant/components/min_max/const.py](homeassistant/components/min_max/const.py)
- [homeassistant/components/min_max/manifest.json](homeassistant/components/min_max/manifest.json)
- [homeassistant/components/min_max/sensor.py](homeassistant/components/min_max/sensor.py)
- [homeassistant/components/min_max/strings.json](homeassistant/components/min_max/strings.json)
- [homeassistant/components/recorder/manifest.json](homeassistant/components/recorder/manifest.json)
- [homeassistant/components/scrape/__init__.py](homeassistant/components/scrape/__init__.py)
- [homeassistant/components/scrape/config_flow.py](homeassistant/components/scrape/config_flow.py)
- [homeassistant/components/scrape/const.py](homeassistant/components/scrape/const.py)
- [homeassistant/components/scrape/coordinator.py](homeassistant/components/scrape/coordinator.py)
- [homeassistant/components/scrape/icons.json](homeassistant/components/scrape/icons.json)
- [homeassistant/components/scrape/manifest.json](homeassistant/components/scrape/manifest.json)
- [homeassistant/components/scrape/sensor.py](homeassistant/components/scrape/sensor.py)
- [homeassistant/components/scrape/strings.json](homeassistant/components/scrape/strings.json)
- [homeassistant/components/sql/__init__.py](homeassistant/components/sql/__init__.py)
- [homeassistant/components/sql/config_flow.py](homeassistant/components/sql/config_flow.py)
- [homeassistant/components/sql/const.py](homeassistant/components/sql/const.py)
- [homeassistant/components/sql/manifest.json](homeassistant/components/sql/manifest.json)
- [homeassistant/components/sql/sensor.py](homeassistant/components/sql/sensor.py)
- [homeassistant/components/sql/services.py](homeassistant/components/sql/services.py)
- [homeassistant/components/sql/strings.json](homeassistant/components/sql/strings.json)
- [homeassistant/components/sql/util.py](homeassistant/components/sql/util.py)
- [homeassistant/components/statistics/__init__.py](homeassistant/components/statistics/__init__.py)
- [homeassistant/components/statistics/config_flow.py](homeassistant/components/statistics/config_flow.py)
- [homeassistant/components/statistics/const.py](homeassistant/components/statistics/const.py)
- [homeassistant/components/statistics/manifest.json](homeassistant/components/statistics/manifest.json)
- [homeassistant/components/statistics/sensor.py](homeassistant/components/statistics/sensor.py)
- [homeassistant/components/statistics/strings.json](homeassistant/components/statistics/strings.json)
- [homeassistant/components/switch_as_x/__init__.py](homeassistant/components/switch_as_x/__init__.py)
- [homeassistant/components/switch_as_x/config_flow.py](homeassistant/components/switch_as_x/config_flow.py)
- [homeassistant/components/switch_as_x/const.py](homeassistant/components/switch_as_x/const.py)
- [homeassistant/components/switch_as_x/cover.py](homeassistant/components/switch_as_x/cover.py)
- [homeassistant/components/switch_as_x/entity.py](homeassistant/components/switch_as_x/entity.py)
- [homeassistant/components/switch_as_x/fan.py](homeassistant/components/switch_as_x/fan.py)
- [homeassistant/components/switch_as_x/light.py](homeassistant/components/switch_as_x/light.py)
- [homeassistant/components/switch_as_x/lock.py](homeassistant/components/switch_as_x/lock.py)
- [homeassistant/components/switch_as_x/siren.py](homeassistant/components/switch_as_x/siren.py)
- [homeassistant/components/switch_as_x/strings.json](homeassistant/components/switch_as_x/strings.json)
- [homeassistant/components/switch_as_x/valve.py](homeassistant/components/switch_as_x/valve.py)
- [homeassistant/components/threshold/__init__.py](homeassistant/components/threshold/__init__.py)
- [homeassistant/components/threshold/binary_sensor.py](homeassistant/components/threshold/binary_sensor.py)
- [homeassistant/components/threshold/config_flow.py](homeassistant/components/threshold/config_flow.py)
- [homeassistant/components/threshold/const.py](homeassistant/components/threshold/const.py)
- [homeassistant/components/threshold/manifest.json](homeassistant/components/threshold/manifest.json)
- [homeassistant/components/threshold/strings.json](homeassistant/components/threshold/strings.json)
- [homeassistant/components/tod/__init__.py](homeassistant/components/tod/__init__.py)
- [homeassistant/components/tod/binary_sensor.py](homeassistant/components/tod/binary_sensor.py)
- [homeassistant/components/tod/config_flow.py](homeassistant/components/tod/config_flow.py)
- [homeassistant/components/trend/__init__.py](homeassistant/components/trend/__init__.py)
- [homeassistant/components/trend/binary_sensor.py](homeassistant/components/trend/binary_sensor.py)
- [homeassistant/components/trend/config_flow.py](homeassistant/components/trend/config_flow.py)
- [homeassistant/components/trend/const.py](homeassistant/components/trend/const.py)
- [homeassistant/components/trend/strings.json](homeassistant/components/trend/strings.json)
- [homeassistant/components/utility_meter/__init__.py](homeassistant/components/utility_meter/__init__.py)
- [homeassistant/components/utility_meter/config_flow.py](homeassistant/components/utility_meter/config_flow.py)
- [homeassistant/components/utility_meter/const.py](homeassistant/components/utility_meter/const.py)
- [homeassistant/components/utility_meter/diagnostics.py](homeassistant/components/utility_meter/diagnostics.py)
- [homeassistant/components/utility_meter/icons.json](homeassistant/components/utility_meter/icons.json)
- [homeassistant/components/utility_meter/manifest.json](homeassistant/components/utility_meter/manifest.json)
- [homeassistant/components/utility_meter/select.py](homeassistant/components/utility_meter/select.py)
- [homeassistant/components/utility_meter/sensor.py](homeassistant/components/utility_meter/sensor.py)
- [homeassistant/components/utility_meter/services.yaml](homeassistant/components/utility_meter/services.yaml)
- [homeassistant/components/utility_meter/strings.json](homeassistant/components/utility_meter/strings.json)
- [homeassistant/components/zha/repairs/wrong_silabs_firmware.py](homeassistant/components/zha/repairs/wrong_silabs_firmware.py)
- [homeassistant/helpers/device.py](homeassistant/helpers/device.py)
- [homeassistant/helpers/helper_integration.py](homeassistant/helpers/helper_integration.py)
- [homeassistant/helpers/restore_state.py](homeassistant/helpers/restore_state.py)
- [homeassistant/helpers/singleton.py](homeassistant/helpers/singleton.py)
- [script/hassfest/dependencies.py](script/hassfest/dependencies.py)
- [script/scaffold/templates/config_flow_helper/integration/config_flow.py](script/scaffold/templates/config_flow_helper/integration/config_flow.py)
- [tests/components/derivative/fixtures/configuration.yaml](tests/components/derivative/fixtures/configuration.yaml)
- [tests/components/derivative/test_config_flow.py](tests/components/derivative/test_config_flow.py)
- [tests/components/derivative/test_init.py](tests/components/derivative/test_init.py)
- [tests/components/derivative/test_sensor.py](tests/components/derivative/test_sensor.py)
- [tests/components/filter/conftest.py](tests/components/filter/conftest.py)
- [tests/components/filter/test_config_flow.py](tests/components/filter/test_config_flow.py)
- [tests/components/filter/test_init.py](tests/components/filter/test_init.py)
- [tests/components/filter/test_sensor.py](tests/components/filter/test_sensor.py)
- [tests/components/generic_hygrostat/test_config_flow.py](tests/components/generic_hygrostat/test_config_flow.py)
- [tests/components/generic_hygrostat/test_humidifier.py](tests/components/generic_hygrostat/test_humidifier.py)
- [tests/components/generic_hygrostat/test_init.py](tests/components/generic_hygrostat/test_init.py)
- [tests/components/generic_thermostat/snapshots/test_config_flow.ambr](tests/components/generic_thermostat/snapshots/test_config_flow.ambr)
- [tests/components/generic_thermostat/test_climate.py](tests/components/generic_thermostat/test_climate.py)
- [tests/components/generic_thermostat/test_config_flow.py](tests/components/generic_thermostat/test_config_flow.py)
- [tests/components/generic_thermostat/test_init.py](tests/components/generic_thermostat/test_init.py)
- [tests/components/google/snapshots/test_diagnostics.ambr](tests/components/google/snapshots/test_diagnostics.ambr)
- [tests/components/google/test_diagnostics.py](tests/components/google/test_diagnostics.py)
- [tests/components/history_stats/conftest.py](tests/components/history_stats/conftest.py)
- [tests/components/history_stats/test_config_flow.py](tests/components/history_stats/test_config_flow.py)
- [tests/components/history_stats/test_helpers.py](tests/components/history_stats/test_helpers.py)
- [tests/components/history_stats/test_init.py](tests/components/history_stats/test_init.py)
- [tests/components/history_stats/test_sensor.py](tests/components/history_stats/test_sensor.py)
- [tests/components/integration/snapshots/test_sensor.ambr](tests/components/integration/snapshots/test_sensor.ambr)
- [tests/components/integration/test_config_flow.py](tests/components/integration/test_config_flow.py)
- [tests/components/integration/test_init.py](tests/components/integration/test_init.py)
- [tests/components/integration/test_sensor.py](tests/components/integration/test_sensor.py)
- [tests/components/local_calendar/snapshots/test_diagnostics.ambr](tests/components/local_calendar/snapshots/test_diagnostics.ambr)
- [tests/components/local_calendar/test_diagnostics.py](tests/components/local_calendar/test_diagnostics.py)
- [tests/components/min_max/test_config_flow.py](tests/components/min_max/test_config_flow.py)
- [tests/components/min_max/test_init.py](tests/components/min_max/test_init.py)
- [tests/components/min_max/test_sensor.py](tests/components/min_max/test_sensor.py)
- [tests/components/scene/common.py](tests/components/scene/common.py)
- [tests/components/scrape/__init__.py](tests/components/scrape/__init__.py)
- [tests/components/scrape/conftest.py](tests/components/scrape/conftest.py)
- [tests/components/scrape/snapshots/test_init.ambr](tests/components/scrape/snapshots/test_init.ambr)
- [tests/components/scrape/test_config_flow.py](tests/components/scrape/test_config_flow.py)
- [tests/components/scrape/test_init.py](tests/components/scrape/test_init.py)
- [tests/components/scrape/test_sensor.py](tests/components/scrape/test_sensor.py)
- [tests/components/sql/__init__.py](tests/components/sql/__init__.py)
- [tests/components/sql/conftest.py](tests/components/sql/conftest.py)
- [tests/components/sql/test_config_flow.py](tests/components/sql/test_config_flow.py)
- [tests/components/sql/test_init.py](tests/components/sql/test_init.py)
- [tests/components/sql/test_sensor.py](tests/components/sql/test_sensor.py)
- [tests/components/sql/test_services.py](tests/components/sql/test_services.py)
- [tests/components/sql/test_util.py](tests/components/sql/test_util.py)
- [tests/components/statistics/conftest.py](tests/components/statistics/conftest.py)
- [tests/components/statistics/fixtures/configuration.yaml](tests/components/statistics/fixtures/configuration.yaml)
- [tests/components/statistics/snapshots/test_config_flow.ambr](tests/components/statistics/snapshots/test_config_flow.ambr)
- [tests/components/statistics/test_config_flow.py](tests/components/statistics/test_config_flow.py)
- [tests/components/statistics/test_init.py](tests/components/statistics/test_init.py)
- [tests/components/statistics/test_sensor.py](tests/components/statistics/test_sensor.py)
- [tests/components/switch/common.py](tests/components/switch/common.py)
- [tests/components/switch/test_init.py](tests/components/switch/test_init.py)
- [tests/components/switch_as_x/__init__.py](tests/components/switch_as_x/__init__.py)
- [tests/components/switch_as_x/test_config_flow.py](tests/components/switch_as_x/test_config_flow.py)
- [tests/components/switch_as_x/test_cover.py](tests/components/switch_as_x/test_cover.py)
- [tests/components/switch_as_x/test_fan.py](tests/components/switch_as_x/test_fan.py)
- [tests/components/switch_as_x/test_init.py](tests/components/switch_as_x/test_init.py)
- [tests/components/switch_as_x/test_light.py](tests/components/switch_as_x/test_light.py)
- [tests/components/switch_as_x/test_lock.py](tests/components/switch_as_x/test_lock.py)
- [tests/components/switch_as_x/test_siren.py](tests/components/switch_as_x/test_siren.py)
- [tests/components/switch_as_x/test_valve.py](tests/components/switch_as_x/test_valve.py)
- [tests/components/threshold/snapshots/test_config_flow.ambr](tests/components/threshold/snapshots/test_config_flow.ambr)
- [tests/components/threshold/test_binary_sensor.py](tests/components/threshold/test_binary_sensor.py)
- [tests/components/threshold/test_config_flow.py](tests/components/threshold/test_config_flow.py)
- [tests/components/threshold/test_init.py](tests/components/threshold/test_init.py)
- [tests/components/tod/test_binary_sensor.py](tests/components/tod/test_binary_sensor.py)
- [tests/components/tod/test_config_flow.py](tests/components/tod/test_config_flow.py)
- [tests/components/tod/test_init.py](tests/components/tod/test_init.py)
- [tests/components/trend/conftest.py](tests/components/trend/conftest.py)
- [tests/components/trend/test_binary_sensor.py](tests/components/trend/test_binary_sensor.py)
- [tests/components/trend/test_config_flow.py](tests/components/trend/test_config_flow.py)
- [tests/components/trend/test_init.py](tests/components/trend/test_init.py)
- [tests/components/utility_meter/snapshots/test_diagnostics.ambr](tests/components/utility_meter/snapshots/test_diagnostics.ambr)
- [tests/components/utility_meter/test_config_flow.py](tests/components/utility_meter/test_config_flow.py)
- [tests/components/utility_meter/test_diagnostics.py](tests/components/utility_meter/test_diagnostics.py)
- [tests/components/utility_meter/test_init.py](tests/components/utility_meter/test_init.py)
- [tests/components/utility_meter/test_select.py](tests/components/utility_meter/test_select.py)
- [tests/components/utility_meter/test_sensor.py](tests/components/utility_meter/test_sensor.py)
- [tests/components/zha/test_repairs.py](tests/components/zha/test_repairs.py)
- [tests/helpers/test_device.py](tests/helpers/test_device.py)
- [tests/helpers/test_helper_integration.py](tests/helpers/test_helper_integration.py)
- [tests/helpers/test_restore_state.py](tests/helpers/test_restore_state.py)
- [tests/helpers/test_singleton.py](tests/helpers/test_singleton.py)

</details>



This page details helper integrations in Home Assistant that compute data from other entities. These integrations process raw sensor data to provide more meaningful or aggregated information, often leveraging the Recorder component's history and long-term statistics.

## Overview of Helper Integrations

Home Assistant provides several built-in integrations designed to derive new sensor values or analyze existing ones. These helpers typically subscribe to state changes of source entities and perform calculations based on their values over time or against specific criteria.

The integrations covered include:
* **Statistics**: Computes various statistical properties (mean, min, max, count, etc.) from a source sensor's history (`homeassistant/components/statistics/sensor.py`).
* **Filter**: Applies different filtering algorithms (outlier, lowpass, range, throttle, time SMA) to smooth or refine sensor data (`homeassistant/components/filter/sensor.py`).
* **History Stats**: Calculates the duration or count of a source entity being in specific states over a defined period (`homeassistant/components/history_stats/sensor.py`).
* **Trend**: Detects if a numeric sensor's value is trending up, down, or is stable (`homeassistant/components/trend/binary_sensor.py`).
* **Threshold**: Creates a binary sensor that is `on` when a numeric sensor's value crosses a specified threshold (`homeassistant/components/threshold/binary_sensor.py`).
* **Derivative**: Calculates the rate of change of a numeric sensor's value over time (`homeassistant/components/derivative/sensor.py`).
* **Integration**: Computes the integral of a numeric sensor's value over time, effectively summing up its value (`homeassistant/components/integration/sensor.py`).
* **Min/Max**: Tracks the minimum, maximum, and average values of a group of numeric sensors (`homeassistant/components/min_max/sensor.py`).
* **Utility Meter**: Monitors the consumption of a utility (e.g., electricity, water) over various periods (hourly, daily, monthly) and supports tariffs (`homeassistant/components/utility_meter/sensor.py`).
* **SQL**: Allows executing SQL queries against the Home Assistant recorder database to create sensors from the results (`homeassistant/components/sql/sensor.py`).
* **Scrape**: Extracts data from web pages using CSS selectors or XPath (`homeassistant/components/scrape/sensor.py`).

Sources:
- [homeassistant/components/statistics/sensor.py:1-1151]()
- [homeassistant/components/filter/sensor.py:1-802]()
- [homeassistant/components/history_stats/sensor.py:1-294]()
- [homeassistant/components/integration/sensor.py:1-735]()
- [homeassistant/components/utility_meter/sensor.py:1-751]()
- [homeassistant/components/sql/sensor.py:1-319]()
- [homeassistant/components/scrape/sensor.py:1-264]()

## Statistics Sensor

The `statistics` integration creates a sensor that computes various statistical properties of a source sensor's values over a defined period or number of samples.

### Implementation Details

The core logic resides in `homeassistant/components/statistics/sensor.py` [homeassistant/components/statistics/sensor.py:1-1151](). The `StatisticsSensor` class inherits from `SensorEntity` and manages a buffer of historical states.

Key aspects:
* **Data Storage**: Uses `collections.deque` to store `_states` (numeric values) and `_ages` (timestamps) [homeassistant/components/statistics/sensor.py:3-12]().
* **Characteristics**: Supports a wide range of statistical characteristics like `mean`, `median`, `min`, `max`, `count`, `change`, `standard_deviation`, and `variance` [homeassistant/components/statistics/sensor.py:72-101]().
* **Recorder Integration**: For `max_age` configurations, queries the Recorder database to pre-fill its buffer with historical data via `recorder.get_instance().async_add_executor_job(history.get_significant_states)` [homeassistant/components/statistics/sensor.py:17-17]().

### Data Flow

Title: "Statistics Sensor Data Flow and Code Mapping"

```mermaid
graph TD
    SourceEvent["EventStateChangedData"] -->|async_track_state_change_event| StatSensor["StatisticsSensor.async_added_to_hass"]
    StatSensor -->|max_age configured| RecorderQuery["history.get_significant_states"]
    RecorderQuery --> UpdateBuffer["StatisticsSensor._update_buffer"]
    StatSensor -->|Subsequent Event| UpdateBuffer
    UpdateBuffer --> DequeStore["collections.deque(_states, _ages)"]
    DequeStore --> CalcChar["_callable_characteristic_fn()"]
    CalcChar --> StateUpdate["StatisticsSensor.async_write_ha_state"]
```

Sources:
- [homeassistant/components/statistics/sensor.py:1-1151]()
- [homeassistant/components/statistics/sensor.py:17-17]()
- [homeassistant/components/statistics/sensor.py:72-101]()

## Filter Sensor

The `filter` integration applies various filtering algorithms to a source sensor's state to smooth out noise or remove outliers.

### Implementation Details

Defined in `homeassistant/components/filter/sensor.py` [homeassistant/components/filter/sensor.py:1-802](). It uses a registry `FILTERS` to manage filter types such as `outlier`, `lowpass`, `range`, `throttle`, `time_sma`, and `time_throttle`. The `SensorFilter` class processes incoming states through a configured filter pipeline.

Sources:
- [homeassistant/components/filter/sensor.py:1-802]()

## History Stats Sensor

The `history_stats` integration calculates statistics based on historical states of an entity within a specified time period.

### Implementation Details

Defined in `homeassistant/components/history_stats/sensor.py` [homeassistant/components/history_stats/sensor.py:1-294](). Utilizes `HistoryStatsUpdateCoordinator` to manage data retrieval, querying historical data via `history.get_significant_states`.

Sources:
- [homeassistant/components/history_stats/sensor.py:1-294]()

## Trend Binary Sensor

The `trend` integration creates a binary sensor indicating whether a numeric sensor's value is trending upwards, downwards, or is stable.

### Implementation Details

Implemented in `homeassistant/components/trend/binary_sensor.py`. The `TrendSensor` class tracks recent states and timestamps to calculate the slope over a given `sample_duration`.

Sources:
- [homeassistant/components/trend/binary_sensor.py]()

## Threshold Binary Sensor

The `threshold` integration creates a binary sensor turning `on` or `off` based on whether a numeric sensor's value crosses specified thresholds.

### Implementation Details

Implemented in `homeassistant/components/threshold/binary_sensor.py`. The `ThresholdSensor` class compares numeric values against configured `lower` and `upper` thresholds with optional hysteresis.

Sources:
- [homeassistant/components/threshold/binary_sensor.py]()

## Derivative Sensor

The `derivative` integration calculates the rate of change of a numeric sensor's value over time.

### Implementation Details

Defined in `homeassistant/components/derivative/sensor.py`. The `DerivativeSensor` class stores the last two valid states and timestamps to compute `(change_in_value) / (change_in_time)`.

Sources:
- [homeassistant/components/derivative/sensor.py]()

## Integration Sensor

The `integration` integration computes the integral of a numeric sensor's value over time (e.g., converting power to energy).

### Implementation Details

Defined in `homeassistant/components/integration/sensor.py` [homeassistant/components/integration/sensor.py:1-735](). The `IntegrationSensor` class calculates the area under the curve using specific integration methods (`_Trapezoidal`, `_Left`, `_Right`) [homeassistant/components/integration/sensor.py:116-180]().

### Data Flow

Title: "Integration Sensor Execution and State Mapping"

```mermaid
graph TD
    StateEvent["EventStateChangedData"] -->|async_track_state_change_event| IntSensor["IntegrationSensor._handle_event"]
    IntSensor --> ValState["_IntegrationMethod.validate_states()"]
    ValState --> CalcArea["_IntegrationMethod.calculate_area_with_two_states()"]
    CalcArea --> AddIntegral["IntegrationSensor._add_integral()"]
    AddIntegral --> StoreData["IntegrationSensorExtraStoredData.as_dict()"]
    StoreData --> WriteState["IntegrationSensor.async_write_ha_state"]
```

Sources:
- [homeassistant/components/integration/sensor.py:1-735]()
- [homeassistant/components/integration/sensor.py:116-180]()

## Min/Max Sensor

The `min_max` integration tracks minimum, maximum, mean, or median values of a group of numeric source sensors.

### Implementation Details

Defined in `homeassistant/components/min_max/sensor.py`. The `MinMaxSensor` monitors a collection of source entity IDs and aggregates their states.

Sources:
- [homeassistant/components/min_max/sensor.py]()

## Utility Meter Sensor

The `utility_meter` integration monitors utility consumption over various periods and tariffs.

### Implementation Details

Split across `homeassistant/components/utility_meter/__init__.py` and `homeassistant/components/utility_meter/sensor.py` [homeassistant/components/utility_meter/sensor.py:1-751](). The `UtilityMeterSensor` class tracks consumption and handles tariff selection entities and resetting intervals (hourly, daily, monthly, cron).

Sources:
- [homeassistant/components/utility_meter/sensor.py:1-751]()

## SQL Sensor

The `sql` integration executes SQL queries against the recorder database to create sensor entities.

### Implementation Details

Defined in `homeassistant/components/sql/sensor.py` [homeassistant/components/sql/sensor.py:1-319](). Uses SQLAlchemy session makers via `async_create_sessionmaker` and `SQLSensor` (subclassing `ManualTriggerSensorEntity`) to run queries safely in an executor thread.

Sources:
- [homeassistant/components/sql/sensor.py:1-319]()

## Scrape Sensor

The `scrape` integration extracts data from web pages using CSS selectors or XPath expressions.

### Implementation Details

Defined in `homeassistant/components/scrape/sensor.py` [homeassistant/components/scrape/sensor.py:1-264](). Uses `ScrapeCoordinator` to fetch raw HTML and extracts values via BeautifulSoup/lxml parsed through `ScrapeSensor`.

Sources:
- [homeassistant/components/scrape/sensor.py:1-264]()

---

# Page: Energy Dashboard and Utility Data

# Energy Dashboard and Utility Data

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [homeassistant/components/dsmr/__init__.py](homeassistant/components/dsmr/__init__.py)
- [homeassistant/components/dsmr/config_flow.py](homeassistant/components/dsmr/config_flow.py)
- [homeassistant/components/dsmr/const.py](homeassistant/components/dsmr/const.py)
- [homeassistant/components/dsmr/diagnostics.py](homeassistant/components/dsmr/diagnostics.py)
- [homeassistant/components/dsmr/manifest.json](homeassistant/components/dsmr/manifest.json)
- [homeassistant/components/dsmr/sensor.py](homeassistant/components/dsmr/sensor.py)
- [homeassistant/components/dsmr/strings.json](homeassistant/components/dsmr/strings.json)
- [homeassistant/components/energy/data.py](homeassistant/components/energy/data.py)
- [homeassistant/components/energy/helpers.py](homeassistant/components/energy/helpers.py)
- [homeassistant/components/energy/sensor.py](homeassistant/components/energy/sensor.py)
- [homeassistant/components/energy/strings.json](homeassistant/components/energy/strings.json)
- [homeassistant/components/energy/validate.py](homeassistant/components/energy/validate.py)
- [homeassistant/components/energy/websocket_api.py](homeassistant/components/energy/websocket_api.py)
- [homeassistant/components/enphase_envoy/__init__.py](homeassistant/components/enphase_envoy/__init__.py)
- [homeassistant/components/enphase_envoy/binary_sensor.py](homeassistant/components/enphase_envoy/binary_sensor.py)
- [homeassistant/components/enphase_envoy/config_flow.py](homeassistant/components/enphase_envoy/config_flow.py)
- [homeassistant/components/enphase_envoy/const.py](homeassistant/components/enphase_envoy/const.py)
- [homeassistant/components/enphase_envoy/coordinator.py](homeassistant/components/enphase_envoy/coordinator.py)
- [homeassistant/components/enphase_envoy/diagnostics.py](homeassistant/components/enphase_envoy/diagnostics.py)
- [homeassistant/components/enphase_envoy/entity.py](homeassistant/components/enphase_envoy/entity.py)
- [homeassistant/components/enphase_envoy/icons.json](homeassistant/components/enphase_envoy/icons.json)
- [homeassistant/components/enphase_envoy/manifest.json](homeassistant/components/enphase_envoy/manifest.json)
- [homeassistant/components/enphase_envoy/number.py](homeassistant/components/enphase_envoy/number.py)
- [homeassistant/components/enphase_envoy/quality_scale.yaml](homeassistant/components/enphase_envoy/quality_scale.yaml)
- [homeassistant/components/enphase_envoy/select.py](homeassistant/components/enphase_envoy/select.py)
- [homeassistant/components/enphase_envoy/sensor.py](homeassistant/components/enphase_envoy/sensor.py)
- [homeassistant/components/enphase_envoy/strings.json](homeassistant/components/enphase_envoy/strings.json)
- [homeassistant/components/enphase_envoy/switch.py](homeassistant/components/enphase_envoy/switch.py)
- [homeassistant/components/homewizard/__init__.py](homeassistant/components/homewizard/__init__.py)
- [homeassistant/components/homewizard/button.py](homeassistant/components/homewizard/button.py)
- [homeassistant/components/homewizard/config_flow.py](homeassistant/components/homewizard/config_flow.py)
- [homeassistant/components/homewizard/const.py](homeassistant/components/homewizard/const.py)
- [homeassistant/components/homewizard/coordinator.py](homeassistant/components/homewizard/coordinator.py)
- [homeassistant/components/homewizard/diagnostics.py](homeassistant/components/homewizard/diagnostics.py)
- [homeassistant/components/homewizard/entity.py](homeassistant/components/homewizard/entity.py)
- [homeassistant/components/homewizard/helpers.py](homeassistant/components/homewizard/helpers.py)
- [homeassistant/components/homewizard/manifest.json](homeassistant/components/homewizard/manifest.json)
- [homeassistant/components/homewizard/number.py](homeassistant/components/homewizard/number.py)
- [homeassistant/components/homewizard/quality_scale.yaml](homeassistant/components/homewizard/quality_scale.yaml)
- [homeassistant/components/homewizard/select.py](homeassistant/components/homewizard/select.py)
- [homeassistant/components/homewizard/sensor.py](homeassistant/components/homewizard/sensor.py)
- [homeassistant/components/homewizard/strings.json](homeassistant/components/homewizard/strings.json)
- [homeassistant/components/homewizard/switch.py](homeassistant/components/homewizard/switch.py)
- [homeassistant/components/opower/__init__.py](homeassistant/components/opower/__init__.py)
- [homeassistant/components/opower/config_flow.py](homeassistant/components/opower/config_flow.py)
- [homeassistant/components/opower/const.py](homeassistant/components/opower/const.py)
- [homeassistant/components/opower/coordinator.py](homeassistant/components/opower/coordinator.py)
- [homeassistant/components/opower/diagnostics.py](homeassistant/components/opower/diagnostics.py)
- [homeassistant/components/opower/manifest.json](homeassistant/components/opower/manifest.json)
- [homeassistant/components/opower/quality_scale.yaml](homeassistant/components/opower/quality_scale.yaml)
- [homeassistant/components/opower/repairs.py](homeassistant/components/opower/repairs.py)
- [homeassistant/components/opower/sensor.py](homeassistant/components/opower/sensor.py)
- [homeassistant/components/opower/strings.json](homeassistant/components/opower/strings.json)
- [homeassistant/components/tibber/__init__.py](homeassistant/components/tibber/__init__.py)
- [homeassistant/components/tibber/binary_sensor.py](homeassistant/components/tibber/binary_sensor.py)
- [homeassistant/components/tibber/config_flow.py](homeassistant/components/tibber/config_flow.py)
- [homeassistant/components/tibber/const.py](homeassistant/components/tibber/const.py)
- [homeassistant/components/tibber/coordinator.py](homeassistant/components/tibber/coordinator.py)
- [homeassistant/components/tibber/diagnostics.py](homeassistant/components/tibber/diagnostics.py)
- [homeassistant/components/tibber/icons.json](homeassistant/components/tibber/icons.json)
- [homeassistant/components/tibber/manifest.json](homeassistant/components/tibber/manifest.json)
- [homeassistant/components/tibber/notify.py](homeassistant/components/tibber/notify.py)
- [homeassistant/components/tibber/sensor.py](homeassistant/components/tibber/sensor.py)
- [homeassistant/components/tibber/services.py](homeassistant/components/tibber/services.py)
- [homeassistant/components/tibber/services.yaml](homeassistant/components/tibber/services.yaml)
- [homeassistant/components/tibber/strings.json](homeassistant/components/tibber/strings.json)
- [tests/components/dsmr/conftest.py](tests/components/dsmr/conftest.py)
- [tests/components/dsmr/snapshots/test_diagnostics.ambr](tests/components/dsmr/snapshots/test_diagnostics.ambr)
- [tests/components/dsmr/test_config_flow.py](tests/components/dsmr/test_config_flow.py)
- [tests/components/dsmr/test_diagnostics.py](tests/components/dsmr/test_diagnostics.py)
- [tests/components/dsmr/test_init.py](tests/components/dsmr/test_init.py)
- [tests/components/dsmr/test_mbus_migration.py](tests/components/dsmr/test_mbus_migration.py)
- [tests/components/dsmr/test_sensor.py](tests/components/dsmr/test_sensor.py)
- [tests/components/energy/conftest.py](tests/components/energy/conftest.py)
- [tests/components/energy/test_data.py](tests/components/energy/test_data.py)
- [tests/components/energy/test_helpers.py](tests/components/energy/test_helpers.py)
- [tests/components/energy/test_sensor.py](tests/components/energy/test_sensor.py)
- [tests/components/energy/test_validate.py](tests/components/energy/test_validate.py)
- [tests/components/energy/test_validate_flow_rate.py](tests/components/energy/test_validate_flow_rate.py)
- [tests/components/energy/test_validate_power.py](tests/components/energy/test_validate_power.py)
- [tests/components/energy/test_websocket_api.py](tests/components/energy/test_websocket_api.py)
- [tests/components/enphase_envoy/__init__.py](tests/components/enphase_envoy/__init__.py)
- [tests/components/enphase_envoy/conftest.py](tests/components/enphase_envoy/conftest.py)
- [tests/components/enphase_envoy/fixtures/envoy.json](tests/components/enphase_envoy/fixtures/envoy.json)
- [tests/components/enphase_envoy/fixtures/envoy_1p_metered.json](tests/components/enphase_envoy/fixtures/envoy_1p_metered.json)
- [tests/components/enphase_envoy/fixtures/envoy_acb_batt.json](tests/components/enphase_envoy/fixtures/envoy_acb_batt.json)
- [tests/components/enphase_envoy/fixtures/envoy_eu_batt.json](tests/components/enphase_envoy/fixtures/envoy_eu_batt.json)
- [tests/components/enphase_envoy/fixtures/envoy_metered_batt_relay.json](tests/components/enphase_envoy/fixtures/envoy_metered_batt_relay.json)
- [tests/components/enphase_envoy/fixtures/envoy_nobatt_metered_3p.json](tests/components/enphase_envoy/fixtures/envoy_nobatt_metered_3p.json)
- [tests/components/enphase_envoy/fixtures/envoy_tot_cons_metered.json](tests/components/enphase_envoy/fixtures/envoy_tot_cons_metered.json)
- [tests/components/enphase_envoy/snapshots/test_binary_sensor.ambr](tests/components/enphase_envoy/snapshots/test_binary_sensor.ambr)
- [tests/components/enphase_envoy/snapshots/test_diagnostics.ambr](tests/components/enphase_envoy/snapshots/test_diagnostics.ambr)
- [tests/components/enphase_envoy/snapshots/test_number.ambr](tests/components/enphase_envoy/snapshots/test_number.ambr)
- [tests/components/enphase_envoy/snapshots/test_select.ambr](tests/components/enphase_envoy/snapshots/test_select.ambr)
- [tests/components/enphase_envoy/snapshots/test_sensor.ambr](tests/components/enphase_envoy/snapshots/test_sensor.ambr)
- [tests/components/enphase_envoy/snapshots/test_switch.ambr](tests/components/enphase_envoy/snapshots/test_switch.ambr)
- [tests/components/enphase_envoy/test_binary_sensor.py](tests/components/enphase_envoy/test_binary_sensor.py)
- [tests/components/enphase_envoy/test_config_flow.py](tests/components/enphase_envoy/test_config_flow.py)
- [tests/components/enphase_envoy/test_diagnostics.py](tests/components/enphase_envoy/test_diagnostics.py)
- [tests/components/enphase_envoy/test_init.py](tests/components/enphase_envoy/test_init.py)
- [tests/components/enphase_envoy/test_number.py](tests/components/enphase_envoy/test_number.py)
- [tests/components/enphase_envoy/test_select.py](tests/components/enphase_envoy/test_select.py)
- [tests/components/enphase_envoy/test_sensor.py](tests/components/enphase_envoy/test_sensor.py)
- [tests/components/enphase_envoy/test_switch.py](tests/components/enphase_envoy/test_switch.py)
- [tests/components/homewizard/conftest.py](tests/components/homewizard/conftest.py)
- [tests/components/homewizard/fixtures/HWE-P1-no-batteries/batteries.json](tests/components/homewizard/fixtures/HWE-P1-no-batteries/batteries.json)
- [tests/components/homewizard/fixtures/HWE-P1-no-batteries/data.json](tests/components/homewizard/fixtures/HWE-P1-no-batteries/data.json)
- [tests/components/homewizard/fixtures/HWE-P1-no-batteries/device.json](tests/components/homewizard/fixtures/HWE-P1-no-batteries/device.json)
- [tests/components/homewizard/fixtures/HWE-P1-no-batteries/system.json](tests/components/homewizard/fixtures/HWE-P1-no-batteries/system.json)
- [tests/components/homewizard/fixtures/HWE-P1-predictive/batteries.json](tests/components/homewizard/fixtures/HWE-P1-predictive/batteries.json)
- [tests/components/homewizard/fixtures/HWE-P1-predictive/data.json](tests/components/homewizard/fixtures/HWE-P1-predictive/data.json)
- [tests/components/homewizard/fixtures/HWE-P1-predictive/device.json](tests/components/homewizard/fixtures/HWE-P1-predictive/device.json)
- [tests/components/homewizard/fixtures/HWE-P1-predictive/system.json](tests/components/homewizard/fixtures/HWE-P1-predictive/system.json)
- [tests/components/homewizard/fixtures/HWE-P1/batteries.json](tests/components/homewizard/fixtures/HWE-P1/batteries.json)
- [tests/components/homewizard/snapshots/test_button.ambr](tests/components/homewizard/snapshots/test_button.ambr)
- [tests/components/homewizard/snapshots/test_diagnostics.ambr](tests/components/homewizard/snapshots/test_diagnostics.ambr)
- [tests/components/homewizard/snapshots/test_number.ambr](tests/components/homewizard/snapshots/test_number.ambr)
- [tests/components/homewizard/snapshots/test_select.ambr](tests/components/homewizard/snapshots/test_select.ambr)
- [tests/components/homewizard/snapshots/test_sensor.ambr](tests/components/homewizard/snapshots/test_sensor.ambr)
- [tests/components/homewizard/snapshots/test_switch.ambr](tests/components/homewizard/snapshots/test_switch.ambr)
- [tests/components/homewizard/test_button.py](tests/components/homewizard/test_button.py)
- [tests/components/homewizard/test_config_flow.py](tests/components/homewizard/test_config_flow.py)
- [tests/components/homewizard/test_diagnostics.py](tests/components/homewizard/test_diagnostics.py)
- [tests/components/homewizard/test_init.py](tests/components/homewizard/test_init.py)
- [tests/components/homewizard/test_number.py](tests/components/homewizard/test_number.py)
- [tests/components/homewizard/test_repair.py](tests/components/homewizard/test_repair.py)
- [tests/components/homewizard/test_select.py](tests/components/homewizard/test_select.py)
- [tests/components/homewizard/test_sensor.py](tests/components/homewizard/test_sensor.py)
- [tests/components/homewizard/test_switch.py](tests/components/homewizard/test_switch.py)
- [tests/components/onvif/test_init.py](tests/components/onvif/test_init.py)
- [tests/components/onvif/test_ptz.py](tests/components/onvif/test_ptz.py)
- [tests/components/opower/conftest.py](tests/components/opower/conftest.py)
- [tests/components/opower/snapshots/test_coordinator.ambr](tests/components/opower/snapshots/test_coordinator.ambr)
- [tests/components/opower/snapshots/test_diagnostics.ambr](tests/components/opower/snapshots/test_diagnostics.ambr)
- [tests/components/opower/test_config_flow.py](tests/components/opower/test_config_flow.py)
- [tests/components/opower/test_coordinator.py](tests/components/opower/test_coordinator.py)
- [tests/components/opower/test_diagnostics.py](tests/components/opower/test_diagnostics.py)
- [tests/components/opower/test_init.py](tests/components/opower/test_init.py)
- [tests/components/opower/test_repairs.py](tests/components/opower/test_repairs.py)
- [tests/components/opower/test_sensor.py](tests/components/opower/test_sensor.py)
- [tests/components/tibber/conftest.py](tests/components/tibber/conftest.py)
- [tests/components/tibber/snapshots/test_binary_sensor.ambr](tests/components/tibber/snapshots/test_binary_sensor.ambr)
- [tests/components/tibber/test_binary_sensor.py](tests/components/tibber/test_binary_sensor.py)
- [tests/components/tibber/test_config_flow.py](tests/components/tibber/test_config_flow.py)
- [tests/components/tibber/test_coordinator.py](tests/components/tibber/test_coordinator.py)
- [tests/components/tibber/test_diagnostics.py](tests/components/tibber/test_diagnostics.py)
- [tests/components/tibber/test_init.py](tests/components/tibber/test_init.py)
- [tests/components/tibber/test_sensor.py](tests/components/tibber/test_sensor.py)
- [tests/components/tibber/test_services.py](tests/components/tibber/test_services.py)
- [tests/components/tibber/test_statistics.py](tests/components/tibber/test_statistics.py)

</details>



## Purpose and Scope
This page documents Home Assistant's energy management architecture (`homeassistant/components/energy/`) and the key utility/energy data integrations that populate it, such as `opower`, `tibber`, `dsmr`, `enphase_envoy`, and `homewizard`. It covers the energy component data model, validation routines, WebSocket API endpoints, derived cost/compensation sensors, and how integrations feed telemetry into the long-term statistics and recorder subsystems.

---

## 1. Energy Component Architecture & Data Model

The `energy` component manages energy tracking configurations, preference persistence, validation rules, and real-time WebSocket communication. It stores user preferences via the generic storage helper and defines entities that compute costs and grid compensation.

### Core Files and Modules
* `homeassistant/components/energy/data.py`: Implements `EnergyManager`, which handles loading, saving, and validating energy preferences (sources, grid pricing, solar production, gas, water, individual devices).
* `homeassistant/components/energy/validate.py`: Validates user energy configurations and referenced entity states [homeassistant/components/energy/validate.py]().
* `homeassistant/components/energy/websocket_api.py`: Exposes WebSocket commands for querying and modifying energy configuration and statistics [homeassistant/components/energy/websocket_api.py]().
* `homeassistant/components/energy/sensor.py`: Implements derived cost sensors (`EnergyCostSensor`) and power sensors (`EnergyPowerSensor`) [homeassistant/components/energy/sensor.py:141-211]().

```mermaid
title "Energy Component Data Model & Flow"

classDef codeClass fill:#f5f5f5,stroke:#333,stroke-width:1px;

subgraph CodeEntitySpace ["Code Entity Space"]
    EM[EnergyManager]:::codeClass
    WS[websocket_api.py]:::codeClass
    VAL[validate.py]:::codeClass
    SM[SensorManager]:::codeClass
    ECS[EnergyCostSensor]:::codeClass
end

subgraph NaturalLanguageSpace ["Natural Language Space"]
    UserConfig["User Dashboard Configuration"]
    Storage["JSON Storage (.storage/energy)"]
    Recorder["Recorder Database & Statistics"]
end

UserConfig --> WS
WS --> EM
EM --> Storage
EM --> VAL
EM --> SM
SM --> ECS
ECS --> Recorder
```
Sources: `homeassistant/components/energy/data.py`, `homeassistant/components/energy/websocket_api.py`, `homeassistant/components/energy/validate.py`, `homeassistant/components/energy/sensor.py`

---

## 2. Validation and WebSocket API

### Configuration Validation
The energy dashboard requires specific state classes (`SensorStateClass.TOTAL` or `SensorStateClass.TOTAL_INCREASING`) and device classes (`SensorDeviceClass.ENERGY`, `SensorDeviceClass.GAS`, `SensorDeviceClass.MONETARY`) on source entities. `validate.py` inspects the state machine and entity registry during configuration updates to ensure that selected statistics exist and have matching units.

### WebSocket API Endpoints
`websocket_api.py` registers several commands for the frontend dashboard:
* `energy/get_prefs`: Retrieves current energy sources and layout preferences.
* `energy/save_prefs`: Persists updated energy source configurations.
* `energy/info`: Returns diagnostic metadata regarding valid energy sensors.

Sources: `homeassistant/components/energy/websocket_api.py`, `homeassistant/components/energy/validate.py`

---

## 3. Derived Cost and Power Sensors

The `energy` component automatically instantiates helper sensors to track financial metrics based on energy consumption and active pricing schemas.

### Sensor Management Classes
* `SensorManager`: Listens to updates from `EnergyManager` in `homeassistant/components/energy/sensor.py` [homeassistant/components/energy/sensor.py:141-156](). It iterates through `energy_sources` and coordinates the creation or removal of cost and compensation sensors.
* `EnergyCostSensor`: Calculates cumulative monetary cost or financial compensation for grid import/export, gas, or water usage based on fixed prices or dynamic price entities.

```mermaid
title "SensorManager Lifecycle and Cost Computation"

classDef codeClass fill:#f5f5f5,stroke:#333,stroke-width:1px;

subgraph CodeEntitySpace ["Code Entity Space"]
    SM[SensorManager._process_manager_data]:::codeClass
    SA[SourceAdapter]:::codeClass
    ECS[EnergyCostSensor]:::codeClass
end

EM[EnergyManager] -->|async_listen_updates| SM
SM -->|Iterates sources| SA
SA -->|Instantiates| ECS
ECS -->|Tracks state changes| REC[Recorder / State Machine]
```
Sources: `homeassistant/components/energy/sensor.py`

---

## 4. Utility and Energy Data Integrations

Several core integrations feed raw telemetry, real-time power, and external statistics into Home Assistant's energy system.

### Opower (`opower`)
The `opower` integration communicates with utility provider APIs (supporting gas and electric accounts). Because Opower data is historical and arrives with a multi-day delay, `OpowerCoordinator` inserts historical data directly into the long-term statistics engine using `async_add_external_statistics` [homeassistant/components/opower/coordinator.py:27-136]().
* **Manifest & Config**: Cloud-polling integration, dependency on `recorder` [homeassistant/components/opower/manifest.json:1-15]().

### Tibber (`tibber`)
The `tibber` integration provides real-time power, accumulated consumption/production, and hourly electricity price tracking via GraphQL and reactive subscriptions [homeassistant/components/tibber/sensor.py:84-165]().
* **Manifest**: Cloud-polling integration with `application_credentials` dependency [homeassistant/components/tibber/manifest.json:1-14]().

### DSMR (`dsmr`)
The `dsmr` integration connects to Dutch Smart Meters (P1 port) over serial or TCP, parsing telegrams via `dsmr_parser` [homeassistant/components/dsmr/sensor.py:1-19](). It creates real-time power usage, tariff indicators, and gas meter readings with `SensorStateClass.TOTAL_INCREASING` [homeassistant/components/dsmr/sensor.py:102-194]().

### Enphase Envoy (`enphase_envoy`)
The `enphase_envoy` integration polls local Enphase Envoy gateways via `pyenphase` to track solar production, system consumption, battery aggregates (Encharge/Enpower), and individual microinverter telemetry [homeassistant/components/enphase_envoy/sensor.py:10-189]().
* **Manifest**: Local polling hub with mDNS/Zeroconf discovery (`_enphase-envoy._tcp.local.`) [homeassistant/components/enphase_envoy/manifest.json:1-19]().

### HomeWizard (`homewizard`)
The `homewizard` integration connects to HomeWizard Energy Meters, P1 meters, kWh meters, and water meters locally via `python-homewizard-energy` [homeassistant/components/homewizard/manifest.json:1-24](). It provides high-frequency updates for power import/export and cumulative energy totals [homeassistant/components/homewizard/sensor.py:73-184]().

```mermaid
title "Integration Data Flow to Energy Dashboard"

classDef codeClass fill:#f5f5f5,stroke:#333,stroke-width:1px;

subgraph CodeEntitySpace ["Code Entity Space"]
    OP[OpowerCoordinator]:::codeClass
    TB[TibberSensor]:::codeClass
    DS[DSMRSensor]:::codeClass
    EE[EnphaseUpdateCoordinator]:::codeClass
    HW[HWEnergyDeviceUpdateCoordinator]:::codeClass
end

subgraph StorageSpace ["Storage & Persistence"]
    REC[Recorder / Statistics Engine]
end

OP -->|async_add_external_statistics| REC
TB -->|State updates| REC
DS -->|Telegram push| REC
EE -->|Gateway poll| REC
HW -->|Local REST poll| REC
```
Sources: `homeassistant/components/opower/coordinator.py`, `homeassistant/components/tibber/sensor.py`, `homeassistant/components/dsmr/sensor.py`, `homeassistant/components/enphase_envoy/coordinator.py`, `homeassistant/components/homewizard/coordinator.py`

---

# Page: User Interface

# User Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [homeassistant/components/cast/services.py](homeassistant/components/cast/services.py)
- [homeassistant/components/frontend/__init__.py](homeassistant/components/frontend/__init__.py)
- [homeassistant/components/frontend/const.py](homeassistant/components/frontend/const.py)
- [homeassistant/components/frontend/helpers.py](homeassistant/components/frontend/helpers.py)
- [homeassistant/components/frontend/pr_download.py](homeassistant/components/frontend/pr_download.py)
- [homeassistant/components/frontend/services.py](homeassistant/components/frontend/services.py)
- [homeassistant/components/frontend/storage.py](homeassistant/components/frontend/storage.py)
- [homeassistant/components/hardware/manifest.json](homeassistant/components/hardware/manifest.json)
- [homeassistant/components/homeassistant_alerts/manifest.json](homeassistant/components/homeassistant_alerts/manifest.json)
- [homeassistant/components/iammeter/__init__.py](homeassistant/components/iammeter/__init__.py)
- [homeassistant/components/iammeter/const.py](homeassistant/components/iammeter/const.py)
- [homeassistant/components/iammeter/manifest.json](homeassistant/components/iammeter/manifest.json)
- [homeassistant/components/iammeter/sensor.py](homeassistant/components/iammeter/sensor.py)
- [homeassistant/components/iammeter/strings.json](homeassistant/components/iammeter/strings.json)
- [homeassistant/components/image_upload/__init__.py](homeassistant/components/image_upload/__init__.py)
- [homeassistant/components/intent/manifest.json](homeassistant/components/intent/manifest.json)
- [homeassistant/components/kaiterra/manifest.json](homeassistant/components/kaiterra/manifest.json)
- [homeassistant/components/lovelace/__init__.py](homeassistant/components/lovelace/__init__.py)
- [homeassistant/components/lovelace/cast.py](homeassistant/components/lovelace/cast.py)
- [homeassistant/components/lovelace/const.py](homeassistant/components/lovelace/const.py)
- [homeassistant/components/lovelace/dashboard.py](homeassistant/components/lovelace/dashboard.py)
- [homeassistant/components/lovelace/manifest.json](homeassistant/components/lovelace/manifest.json)
- [homeassistant/components/lovelace/resources.py](homeassistant/components/lovelace/resources.py)
- [homeassistant/components/lovelace/services.py](homeassistant/components/lovelace/services.py)
- [homeassistant/components/lovelace/services.yaml](homeassistant/components/lovelace/services.yaml)
- [homeassistant/components/lovelace/strings.json](homeassistant/components/lovelace/strings.json)
- [homeassistant/components/lovelace/system_health.py](homeassistant/components/lovelace/system_health.py)
- [homeassistant/components/lovelace/websocket.py](homeassistant/components/lovelace/websocket.py)
- [homeassistant/components/panel_custom/__init__.py](homeassistant/components/panel_custom/__init__.py)
- [homeassistant/components/persistent_notification/manifest.json](homeassistant/components/persistent_notification/manifest.json)
- [homeassistant/components/repairs/manifest.json](homeassistant/components/repairs/manifest.json)
- [homeassistant/components/system_log/manifest.json](homeassistant/components/system_log/manifest.json)
- [homeassistant/components/zone/manifest.json](homeassistant/components/zone/manifest.json)
- [homeassistant/helpers/collection.py](homeassistant/helpers/collection.py)
- [tests/components/frontend/conftest.py](tests/components/frontend/conftest.py)
- [tests/components/frontend/test_init.py](tests/components/frontend/test_init.py)
- [tests/components/frontend/test_pr_download.py](tests/components/frontend/test_pr_download.py)
- [tests/components/frontend/test_storage.py](tests/components/frontend/test_storage.py)
- [tests/components/image_upload/test_init.py](tests/components/image_upload/test_init.py)
- [tests/components/lovelace/test_cast.py](tests/components/lovelace/test_cast.py)
- [tests/components/lovelace/test_dashboard.py](tests/components/lovelace/test_dashboard.py)
- [tests/components/lovelace/test_init.py](tests/components/lovelace/test_init.py)
- [tests/components/lovelace/test_resources.py](tests/components/lovelace/test_resources.py)
- [tests/components/lovelace/test_system_health.py](tests/components/lovelace/test_system_health.py)
- [tests/components/panel_custom/test_init.py](tests/components/panel_custom/test_init.py)
- [tests/helpers/test_collection.py](tests/helpers/test_collection.py)

</details>



The user interface layer provides the web-based interface for interacting with Home Assistant, serving static assets, managing user interactions, handling dashboards, and processing natural language and voice commands. As a parent page, this section offers a high-level overview of the UI architecture and links to detailed child pages.

## Overview

The user interface layer enables users to:
- Access Home Assistant through web browsers and mobile apps [homeassistant/components/frontend/__init__.py:1]().
- View and control entities through customizable dashboards (`lovelace`) [homeassistant/components/lovelace/__init__.py:1]() supporting both storage and YAML modes [homeassistant/components/lovelace/__init__.py:95-100]().
- Register custom panels and extensions via `panel_custom` [homeassistant/components/panel_custom/__init__.py:1]() and upload images via `image_upload` [homeassistant/components/image_upload/__init__.py:1]().
- Interact via voice, conversation agents, and AI assistants.

**Main Components:**

| Component | Purpose | Key Classes/Files |
|-----------|---------|------------------|
| **Frontend** | Serves web application, themes, and static assets | [homeassistant/components/frontend/__init__.py:1-133]() |
| **Lovelace** | Manages dashboard configurations and resources | [homeassistant/components/lovelace/__init__.py:1-122]() |
| **Panel Custom** | Registers custom sidebar frontend panels | [homeassistant/components/panel_custom/__init__.py:1-80]() |
| **Image Upload** | Handles image uploads and storage serving | [homeassistant/components/image_upload/__init__.py:1-64]() |

Sources: [homeassistant/components/frontend/__init__.py:1-133](), [homeassistant/components/lovelace/__init__.py:1-122](), [homeassistant/components/panel_custom/__init__.py:1-80](), [homeassistant/components/image_upload/__init__.py:1-64]()

## Architecture: Natural Language Space to Code Entity Space

The following diagram bridges the user-facing "Natural Language Space" (voice/text inputs) to the "Code Entity Space" (intent handlers, service registries, and state machines) using concrete code symbols from the codebase.

### Natural Language Processing Flow

```mermaid
graph TD
    User["UserVoiceOrTextInput"] -->|"conversation.process"| ConvProcess["async_process"]
    
    subgraph "NaturalLanguageSpace"
        ConvProcess --> AgentManager["agent_manager.py:AgentManager"]
        AgentManager --> DefaultAgent["default_agent.py:DefaultAgent"]
        DefaultAgent --> HassilRecognize["hassil.recognize_best"]
    end
    
    subgraph "CodeEntitySpace"
        HassilRecognize -->|"IntentResult"| IntentAsyncHandle["intent.async_handle"]
        IntentAsyncHandle --> IntentHandler["helpers/intent.py:IntentHandler"]
        IntentHandler -->|"ServiceCall"| ServiceRegistry["HomeAssistant.services"]
        ServiceRegistry --> StateMachine["HomeAssistant.states"]
        StateMachine --> StateChange["EVENT_STATE_CHANGED"]
    end
```
Sources: [homeassistant/components/frontend/__init__.py:1-50](), [homeassistant/helpers/collection.py:1-40]()

## Architecture: Frontend Request and Dashboard Management

The second bridging diagram maps user interface interactions, static asset requests, and WebSocket client commands to underlying backend handlers and persistence stores.

### Frontend and Dashboard Request Flow

```mermaid
graph LR
    subgraph "UserInterfaceSpace"
        Browser["WebBrowserClient"]
    end

    subgraph "CodeEntitySpace"
        HTTPView["http/__init__.py:HomeAssistantView"]
        FrontendInit["frontend/__init__.py:async_setup"]
        LovelaceInit["lovelace/__init__.py:async_setup"]
        WSHandler["lovelace/websocket.py:websocket_lovelace_config"]
        StoreHelper["helpers/storage.py:Store"]
    end

    Browser -- "GET /" --> HTTPView
    HTTPView -- "IndexView" --> FrontendInit
    Browser -- "WebSocket Commands" --> WSHandler
    WSHandler -- "LovelaceConfig.async_json" --> LovelaceInit
    LovelaceInit -- "Read/Write JSON" --> StoreHelper
```
Sources: [homeassistant/components/frontend/__init__.py:1-100](), [homeassistant/components/lovelace/__init__.py:123-175](), [homeassistant/components/lovelace/websocket.py:116-147]()

## Key Sub-Systems

### Frontend and Dashboard System
The frontend component initializes the single-page application and handles panel registration, theme storage, and static file routing [homeassistant/components/frontend/__init__.py:1-50](). Dashboards are managed via the `lovelace` component, supporting both user-interface edits (`storage` mode) and configuration files (`yaml` mode) [homeassistant/components/lovelace/__init__.py:123-140](). Additionally, the `panel_custom` integration allows developers to register custom frontend panels and web components [homeassistant/components/panel_custom/__init__.py:80-145]().

For details, see [Frontend and Dashboard System](#4.1).

Sources: [homeassistant/components/frontend/__init__.py:1-100](), [homeassistant/components/lovelace/__init__.py:123-200](), [homeassistant/components/panel_custom/__init__.py:80-145]()

### Voice, Conversation, and AI Assistants
Home Assistant provides a comprehensive voice and natural language pipeline supporting intent recognition, speech-to-text (STT), text-to-speech (TTS), and integration with large language models (LLMs). The `conversation` component manages default agents and intent routing via `hassil`, translating conversational text into actionable domain service calls.

For details, see [Voice, Conversation, and AI Assistants](#4.2).

Sources: [homeassistant/components/frontend/__init__.py:1-30]()

### AI Task, Labs, and Mobile Clients
This subsystem covers experimental and extended user-facing capabilities, including the `ai_task` component for generative AI workloads, the `labs` component for gated experimental features, and the `mobile_app` component enabling webhook communication and push notifications for companion mobile apps.

For details, see [AI Task, Labs, and Mobile Clients](#4.3).

Sources: [homeassistant/components/frontend/__init__.py:1-30]()

---

For implementation details on static assets, themes, and Lovelace dashboards, see **[Frontend and Dashboard System](#4.1)**.
For voice processing, intent handling, and LLM assistants, see **[Voice, Conversation, and AI Assistants](#4.2)**.
For AI tasks, experimental features, and mobile companion app APIs, see **[AI Task, Labs, and Mobile Clients](#4.3)**.

---

# Page: Frontend and Dashboard System

# Frontend and Dashboard System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.strict-typing](.strict-typing)
- [CODEOWNERS](CODEOWNERS)
- [homeassistant/brands/google.json](homeassistant/brands/google.json)
- [homeassistant/components/bluetooth/manifest.json](homeassistant/components/bluetooth/manifest.json)
- [homeassistant/components/cast/services.py](homeassistant/components/cast/services.py)
- [homeassistant/components/default_config/__init__.py](homeassistant/components/default_config/__init__.py)
- [homeassistant/components/default_config/manifest.json](homeassistant/components/default_config/manifest.json)
- [homeassistant/components/frontend/__init__.py](homeassistant/components/frontend/__init__.py)
- [homeassistant/components/frontend/const.py](homeassistant/components/frontend/const.py)
- [homeassistant/components/frontend/helpers.py](homeassistant/components/frontend/helpers.py)
- [homeassistant/components/frontend/manifest.json](homeassistant/components/frontend/manifest.json)
- [homeassistant/components/frontend/pr_download.py](homeassistant/components/frontend/pr_download.py)
- [homeassistant/components/frontend/services.py](homeassistant/components/frontend/services.py)
- [homeassistant/components/frontend/storage.py](homeassistant/components/frontend/storage.py)
- [homeassistant/components/hardware/manifest.json](homeassistant/components/hardware/manifest.json)
- [homeassistant/components/homeassistant_alerts/manifest.json](homeassistant/components/homeassistant_alerts/manifest.json)
- [homeassistant/components/iammeter/__init__.py](homeassistant/components/iammeter/__init__.py)
- [homeassistant/components/iammeter/const.py](homeassistant/components/iammeter/const.py)
- [homeassistant/components/iammeter/manifest.json](homeassistant/components/iammeter/manifest.json)
- [homeassistant/components/iammeter/sensor.py](homeassistant/components/iammeter/sensor.py)
- [homeassistant/components/iammeter/strings.json](homeassistant/components/iammeter/strings.json)
- [homeassistant/components/image_upload/__init__.py](homeassistant/components/image_upload/__init__.py)
- [homeassistant/components/intent/manifest.json](homeassistant/components/intent/manifest.json)
- [homeassistant/components/kaiterra/manifest.json](homeassistant/components/kaiterra/manifest.json)
- [homeassistant/components/ld2410_ble/manifest.json](homeassistant/components/ld2410_ble/manifest.json)
- [homeassistant/components/led_ble/__init__.py](homeassistant/components/led_ble/__init__.py)
- [homeassistant/components/led_ble/config_flow.py](homeassistant/components/led_ble/config_flow.py)
- [homeassistant/components/led_ble/const.py](homeassistant/components/led_ble/const.py)
- [homeassistant/components/led_ble/coordinator.py](homeassistant/components/led_ble/coordinator.py)
- [homeassistant/components/led_ble/light.py](homeassistant/components/led_ble/light.py)
- [homeassistant/components/led_ble/manifest.json](homeassistant/components/led_ble/manifest.json)
- [homeassistant/components/led_ble/strings.json](homeassistant/components/led_ble/strings.json)
- [homeassistant/components/lovelace/__init__.py](homeassistant/components/lovelace/__init__.py)
- [homeassistant/components/lovelace/cast.py](homeassistant/components/lovelace/cast.py)
- [homeassistant/components/lovelace/const.py](homeassistant/components/lovelace/const.py)
- [homeassistant/components/lovelace/dashboard.py](homeassistant/components/lovelace/dashboard.py)
- [homeassistant/components/lovelace/manifest.json](homeassistant/components/lovelace/manifest.json)
- [homeassistant/components/lovelace/resources.py](homeassistant/components/lovelace/resources.py)
- [homeassistant/components/lovelace/services.py](homeassistant/components/lovelace/services.py)
- [homeassistant/components/lovelace/services.yaml](homeassistant/components/lovelace/services.yaml)
- [homeassistant/components/lovelace/strings.json](homeassistant/components/lovelace/strings.json)
- [homeassistant/components/lovelace/system_health.py](homeassistant/components/lovelace/system_health.py)
- [homeassistant/components/lovelace/websocket.py](homeassistant/components/lovelace/websocket.py)
- [homeassistant/components/map_tiles/__init__.py](homeassistant/components/map_tiles/__init__.py)
- [homeassistant/components/map_tiles/cache.py](homeassistant/components/map_tiles/cache.py)
- [homeassistant/components/map_tiles/const.py](homeassistant/components/map_tiles/const.py)
- [homeassistant/components/map_tiles/manifest.json](homeassistant/components/map_tiles/manifest.json)
- [homeassistant/components/map_tiles/views.py](homeassistant/components/map_tiles/views.py)
- [homeassistant/components/panel_custom/__init__.py](homeassistant/components/panel_custom/__init__.py)
- [homeassistant/components/persistent_notification/manifest.json](homeassistant/components/persistent_notification/manifest.json)
- [homeassistant/components/private_ble_device/manifest.json](homeassistant/components/private_ble_device/manifest.json)
- [homeassistant/components/repairs/manifest.json](homeassistant/components/repairs/manifest.json)
- [homeassistant/components/system_log/manifest.json](homeassistant/components/system_log/manifest.json)
- [homeassistant/components/update/manifest.json](homeassistant/components/update/manifest.json)
- [homeassistant/components/zone/manifest.json](homeassistant/components/zone/manifest.json)
- [homeassistant/generated/bluetooth.py](homeassistant/generated/bluetooth.py)
- [homeassistant/generated/config_flows.py](homeassistant/generated/config_flows.py)
- [homeassistant/generated/integrations.json](homeassistant/generated/integrations.json)
- [homeassistant/generated/zeroconf.py](homeassistant/generated/zeroconf.py)
- [homeassistant/helpers/collection.py](homeassistant/helpers/collection.py)
- [homeassistant/package_constraints.txt](homeassistant/package_constraints.txt)
- [mypy.ini](mypy.ini)
- [packages/pylint-home-assistant/pylint_home_assistant/generated/mdi_icons.py](packages/pylint-home-assistant/pylint_home_assistant/generated/mdi_icons.py)
- [requirements_all.txt](requirements_all.txt)
- [script/hassfest/manifest.py](script/hassfest/manifest.py)
- [script/hassfest/mypy_config.py](script/hassfest/mypy_config.py)
- [script/hassfest/quality_scale.py](script/hassfest/quality_scale.py)
- [tests/components/frontend/conftest.py](tests/components/frontend/conftest.py)
- [tests/components/frontend/test_init.py](tests/components/frontend/test_init.py)
- [tests/components/frontend/test_pr_download.py](tests/components/frontend/test_pr_download.py)
- [tests/components/frontend/test_storage.py](tests/components/frontend/test_storage.py)
- [tests/components/image_upload/test_init.py](tests/components/image_upload/test_init.py)
- [tests/components/led_ble/test_config_flow.py](tests/components/led_ble/test_config_flow.py)
- [tests/components/led_ble/test_init.py](tests/components/led_ble/test_init.py)
- [tests/components/lovelace/test_cast.py](tests/components/lovelace/test_cast.py)
- [tests/components/lovelace/test_dashboard.py](tests/components/lovelace/test_dashboard.py)
- [tests/components/lovelace/test_init.py](tests/components/lovelace/test_init.py)
- [tests/components/lovelace/test_resources.py](tests/components/lovelace/test_resources.py)
- [tests/components/lovelace/test_system_health.py](tests/components/lovelace/test_system_health.py)
- [tests/components/map_tiles/__init__.py](tests/components/map_tiles/__init__.py)
- [tests/components/map_tiles/test_cache.py](tests/components/map_tiles/test_cache.py)
- [tests/components/map_tiles/test_init.py](tests/components/map_tiles/test_init.py)
- [tests/components/panel_custom/test_init.py](tests/components/panel_custom/test_init.py)
- [tests/components/update/__init__.py](tests/components/update/__init__.py)
- [tests/helpers/test_collection.py](tests/helpers/test_collection.py)
- [tests/snapshots/test_bootstrap.ambr](tests/snapshots/test_bootstrap.ambr)

</details>



This document covers Home Assistant's web UI, Lovelace dashboards, panel management, theme system, static asset serving, map tile proxying, and persistent UI storage. The frontend system provides the primary user interface through a web application with customizable dashboards, modular panels, and real-time updates.

## System Overview

The frontend system serves as Home Assistant's primary web interface, providing dashboard management, panel organization, theme customization, static asset serving, and map tile proxying. The system centers around Lovelace dashboards with support for multiple configuration modes.

### Frontend and Dashboard Architecture

```mermaid
graph TB
    subgraph "HTTP Server Layer"
        IndexView["IndexView<br/>web_urldispatcher.AbstractResource"]
        ManifestJSONView["ManifestJSONView<br/>HomeAssistantView"] 
        StaticPathConfig["StaticPathConfig"]
        http_register_view["hass.http.register_view()"]
        http_register_static_paths["hass.http.async_register_static_paths()"]
    end
    
    subgraph "Panel System & Extensions"
        Panel["Panel<br/>component_name, sidebar_title,<br/>frontend_url_path, require_admin"]
        DATA_PANELS["hass.data[DATA_PANELS]<br/>dict[str, Panel]"]
        async_register_built_in_panel["async_register_built_in_panel()"]
        PanelCustom["panel_custom integration<br/>async_setup()"]
        EVENT_PANELS_UPDATED["EVENT_PANELS_UPDATED"]
    end
    
    subgraph "Dashboard Core - Lovelace"
        LOVELACE_DATA["hass.data[DATA_DATA]<br/>LovelaceData dataclass"]
        LovelaceConfig["LovelaceConfig<br/>abstract base class"]
        LovelaceStorage["LovelaceStorage<br/>storage.Store"]
        LovelaceYAML["LovelaceYAML<br/>load_yaml_dict()"]
    end
    
    subgraph "Map Tiles Proxy"
        MapTiles["map_tiles component<br/>async_setup()"]
        MapTilesView["MapTilesProxyView<br/>HomeAssistantView"]
    end

    subgraph "Theme Management"
        DATA_THEMES["hass.data[DATA_THEMES]<br/>dict[str, Any]"]
        DATA_THEMES_STORE["hass.data[DATA_THEMES_STORE]<br/>Store"]
        set_theme["frontend.set_theme service"]
        reload_themes["frontend.reload_themes service"]
        EVENT_THEMES_UPDATED["EVENT_THEMES_UPDATED"]
    end
    
    http_register_view --> IndexView
    http_register_view --> ManifestJSONView
    http_register_static_paths --> StaticPathConfig
    
    IndexView --> DATA_PANELS
    IndexView --> MANIFEST_JSON["MANIFEST_JSON"]
    
    async_register_built_in_panel --> Panel
    Panel --> DATA_PANELS
    PanelCustom --> async_register_built_in_panel
    async_register_built_in_panel --> EVENT_PANELS_UPDATED
    
    LOVELACE_DATA --> LovelaceConfig
    LovelaceStorage --> LovelaceConfig
    LovelaceYAML --> LovelaceConfig
    
    MapTiles --> MapTilesView
    
    set_theme --> DATA_THEMES_STORE
    reload_themes --> DATA_THEMES
    set_theme --> EVENT_THEMES_UPDATED
    reload_themes --> EVENT_THEMES_UPDATED
```

Sources: [homeassistant/components/frontend/__init__.py:66-92](), [homeassistant/components/lovelace/__init__.py:110-117](), [homeassistant/components/lovelace/dashboard.py:46-94]()

## Frontend Component Architecture and Static Asset Serving

The `frontend` component handles static file serving, panel registration, theme management, and UI state persistence. Its dependencies are explicitly declared in its manifest [homeassistant/components/frontend/manifest.json:1-26]().

### Core Classes and Functions

| Component | Purpose | Key Methods | Location |
|-----------|---------|-------------|----------|
| `IndexView` | Serves main frontend HTML | `get()`, `resolve()`, `get_template()` | [homeassistant/components/frontend/__init__.py:609-721]() |
| `Panel` | Represents a sidebar panel | `to_response()` | [homeassistant/components/frontend/__init__.py:254-309]() |
| `ManifestJSONView` | Serves PWA manifest | `get()` | [homeassistant/components/frontend/__init__.py:723-738]() |
| `Manifest` | Manages manifest.json data | `update_key()` | [homeassistant/components/frontend/__init__.py:186-201]() |
| `UrlManager` | Manages extra JS/CSS URLs | `add()`, `remove()` | [homeassistant/components/frontend/__init__.py:226-252]() |

### Frontend Setup and IndexView

The `IndexView` class serves the main HTML page for all panel routes. It inherits from `web_urldispatcher.AbstractResource` to provide custom route matching.

```mermaid
graph TD
    subgraph "IndexView Class Structure"
        IndexView["IndexView(web_urldispatcher.AbstractResource)"]
        resolve["resolve(request) -> UrlMappingMatchInfo"]
        get["get(request) -> web.Response"]
        get_template["get_template() -> jinja2.Template"]
    end
    
    subgraph "Route Matching Logic"
        resolve_check["if request.path != '/'<br/>and parts[1] not in DATA_PANELS:<br/>return None"]
        resolve_return["return UrlMappingMatchInfo, {'GET'}"]
    end
    
    subgraph "Template Rendering"
        onboarding_check["if not onboarding.async_is_onboarded():<br/>redirect to /onboarding.html"]
        get_template_cached["template = self._template_cache"]
        _async_render_index_cached["_async_render_index_cached(template, **kwargs)"]
    end
    
    IndexView --> resolve
    IndexView --> get
    IndexView --> get_template
    
    resolve --> resolve_check
    resolve_check --> resolve_return
    
    get --> onboarding_check
    get --> get_template_cached
    get --> _async_render_index_cached
```

**Route Matching:**
- `IndexView` matches `/` and any path where the first segment exists in `hass.data[DATA_PANELS]` [homeassistant/components/frontend/__init__.py:637-656]().
- **Caching:** Rendered index pages are cached via `_async_render_index_cached` using `lru_cache(maxsize=1)` [homeassistant/components/frontend/__init__.py:702-704]().

Sources: [homeassistant/components/frontend/__init__.py:609-721](), [homeassistant/components/frontend/__init__.py:637-656](), [homeassistant/components/frontend/__init__.py:702-717]()

## Panel Management System and `panel_custom` Extension Point

Panels are modular UI components that appear in the Home Assistant sidebar. The system supports both built-in panels and custom panels via the `panel_custom` integration.

### Panel Registration Flow

```mermaid
graph TD
    subgraph "Registration Sources"
        BuiltIn["async_register_built_in_panel()"]
        Custom["panel_custom async_setup()"]
    end
    
    subgraph "State & Events"
        DATA_PANELS["hass.data[DATA_PANELS]<br/>dict[str, Panel]"]
        EVENT_PANELS_UPDATED["EVENT_PANELS_UPDATED"]
    end
    
    BuiltIn --> DATA_PANELS
    Custom --> BuiltIn
    BuiltIn --> EVENT_PANELS_UPDATED
```

- **Built-in Panels:** Registered via `async_register_built_in_panel` [homeassistant/components/frontend/__init__.py:311-344]().
- **Custom Panels (`panel_custom`):** The `panel_custom` integration allows users to define custom sidebar panels via YAML configuration [homeassistant/components/panel_custom/__init__.py:137-171](). It wraps custom web components, injects external Javascript modules if specified, and can embed them in secure iframes [homeassistant/components/panel_custom/__init__.py:105-134]().

Sources: [homeassistant/components/frontend/__init__.py:254-360](), [homeassistant/components/panel_custom/__init__.py:75-135]()

## Lovelace Dashboard System

Lovelace provides the dashboard interface with support for YAML and storage-based configurations.

### Dashboard Core

The system uses an abstract `LovelaceConfig` base class [homeassistant/components/lovelace/dashboard.py:46-94]().

| Implementation | Source | Persistence Mechanism |
|----------------|--------|----------------------|
| `LovelaceStorage` | UI / Storage | `storage.Store` [homeassistant/components/lovelace/dashboard.py:95-183]() |
| `LovelaceYAML` | `ui-lovelace.yaml` | YAML file [homeassistant/components/lovelace/dashboard.py:185-243]() |

**Dashboard Configuration Flow:**

```mermaid
graph TD
    subgraph "Lovelace Configuration Entities"
        LovelaceStorage["LovelaceStorage<br/>(storage.Store)"]
        LovelaceYAML["LovelaceYAML<br/>(ui-lovelace.yaml)"]
    end
    
    subgraph "WebSocket API"
        websocket_lovelace_config["lovelace/config"]
        websocket_lovelace_save_config["lovelace/config/save"]
    end
    
    websocket_lovelace_config --> LovelaceStorage
    websocket_lovelace_config --> LovelaceYAML
    websocket_lovelace_save_config --> LovelaceStorage
```

Sources: [homeassistant/components/lovelace/dashboard.py:46-243](), [homeassistant/components/lovelace/websocket.py:131-168]()

### Dashboard Modes
- **Storage Mode:** The default mode where configurations are stored in JSON files under `.storage/` [homeassistant/components/lovelace/const.py:30]().
- **YAML Mode:** Configuration is read from `ui-lovelace.yaml`. In this mode, UI-based editing of dashboards is disabled [homeassistant/components/lovelace/dashboard.py:202]().

Sources: [homeassistant/components/lovelace/__init__.py:154-191](), [homeassistant/components/lovelace/const.py:29-33]()

## Theme Management and Persistence

The theme system provides frontend appearance customization, supporting light/dark modes and dynamic theme switching.

### Theme Management and Persistence

Themes are validated using `THEME_SCHEMA` [homeassistant/components/frontend/__init__.py:116-129]() and persisted in `DATA_THEMES_STORE` [homeassistant/components/frontend/__init__.py:79]().

```mermaid
graph TD
    subgraph "Theme Logic"
        set_theme["frontend.set_theme service"]
        reload_themes["frontend.reload_themes service"]
        DATA_THEMES["hass.data[DATA_THEMES]"]
    end
    
    subgraph "Persistence"
        DATA_THEMES_STORE["Store(frontend_theme)"]
    end
    
    set_theme --> DATA_THEMES_STORE
    reload_themes --> DATA_THEMES
```

- **Persistence:** Uses `Store` with a save delay of 60 seconds [homeassistant/components/frontend/__init__.py:76-78]().
- **Events:** Fires `EVENT_THEMES_UPDATED` when themes change [homeassistant/components/frontend/__init__.py:534]().

Sources: [homeassistant/components/frontend/__init__.py:496-604](), [homeassistant/components/frontend/__init__.py:116-144]()

## Image Upload and Serving

The `image_upload` integration manages persistent storage and serving of user-uploaded images.

- **Storage:** Images are stored in designated user storage directories [homeassistant/components/image_upload/const.py:4]().
- **Upload:** Handled by `ImageUploadView` via POST to `/api/image/upload` [homeassistant/components/image_upload/__init__.py:168-181]().
- **Serving:** `ImageServeView` serves images and handles client-side resizing (such as 256x256 and 512x512 thumbnail generation) using Pillow [homeassistant/components/image_upload/__init__.py:184-221]().

Sources: [homeassistant/components/image_upload/__init__.py:46-61](), [homeassistant/components/image_upload/__init__.py:184-221]()

## Map Tiles Proxy (`map_tiles`)

The `map_tiles` component acts as a secure proxy integration for map tile providers used by frontend map cards.
- **Proxying:** It proxies tile requests through Home Assistant's HTTP server, shielding client browsers from direct tracking or external request exposure where applicable.
- **Integration:** Registered as a dependency in the frontend manifest [homeassistant/components/frontend/manifest.json:14](), enabling map views out of the box.

Sources: [homeassistant/components/frontend/manifest.json:14]()

## Persistent UI State Storage

The frontend provides two types of persistent storage for UI state via the WebSocket API:

1.  **User Store:** Stores per-user frontend data (such as sidebar hidden state or user dashboard preferences) in `frontend.user_data_{user_id}` [homeassistant/components/frontend/storage.py:58-103]().
2.  **System Store:** Stores system-wide frontend data in `frontend.system_data` [homeassistant/components/frontend/storage.py:114-150]().

**Storage API Decorators:**
- `with_user_store`: Injects the `UserStore` into WebSocket handlers [homeassistant/components/frontend/storage.py:152-173]().
- `with_system_store`: Injects the `SystemStore` [homeassistant/components/frontend/storage.py:176-195]().

Sources: [homeassistant/components/frontend/storage.py:1-195]()

---

# Page: Voice, Conversation, and AI Assistants

# Voice, Conversation, and AI Assistants

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [homeassistant/components/anthropic/__init__.py](homeassistant/components/anthropic/__init__.py)
- [homeassistant/components/anthropic/ai_task.py](homeassistant/components/anthropic/ai_task.py)
- [homeassistant/components/anthropic/config_flow.py](homeassistant/components/anthropic/config_flow.py)
- [homeassistant/components/anthropic/const.py](homeassistant/components/anthropic/const.py)
- [homeassistant/components/anthropic/coordinator.py](homeassistant/components/anthropic/coordinator.py)
- [homeassistant/components/anthropic/entity.py](homeassistant/components/anthropic/entity.py)
- [homeassistant/components/anthropic/manifest.json](homeassistant/components/anthropic/manifest.json)
- [homeassistant/components/anthropic/quality_scale.yaml](homeassistant/components/anthropic/quality_scale.yaml)
- [homeassistant/components/anthropic/repairs.py](homeassistant/components/anthropic/repairs.py)
- [homeassistant/components/anthropic/strings.json](homeassistant/components/anthropic/strings.json)
- [homeassistant/components/assist_pipeline/__init__.py](homeassistant/components/assist_pipeline/__init__.py)
- [homeassistant/components/assist_pipeline/const.py](homeassistant/components/assist_pipeline/const.py)
- [homeassistant/components/assist_pipeline/default_pipeline.py](homeassistant/components/assist_pipeline/default_pipeline.py)
- [homeassistant/components/assist_pipeline/error.py](homeassistant/components/assist_pipeline/error.py)
- [homeassistant/components/assist_pipeline/models.py](homeassistant/components/assist_pipeline/models.py)
- [homeassistant/components/assist_pipeline/pipeline.py](homeassistant/components/assist_pipeline/pipeline.py)
- [homeassistant/components/assist_pipeline/run.py](homeassistant/components/assist_pipeline/run.py)
- [homeassistant/components/assist_pipeline/runtime.py](homeassistant/components/assist_pipeline/runtime.py)
- [homeassistant/components/assist_pipeline/websocket_api.py](homeassistant/components/assist_pipeline/websocket_api.py)
- [homeassistant/components/assist_satellite/manifest.json](homeassistant/components/assist_satellite/manifest.json)
- [homeassistant/components/assist_satellite/services.py](homeassistant/components/assist_satellite/services.py)
- [homeassistant/components/calendar/entity.py](homeassistant/components/calendar/entity.py)
- [homeassistant/components/calendar/services.py](homeassistant/components/calendar/services.py)
- [homeassistant/components/climate/__init__.py](homeassistant/components/climate/__init__.py)
- [homeassistant/components/climate/const.py](homeassistant/components/climate/const.py)
- [homeassistant/components/climate/entity.py](homeassistant/components/climate/entity.py)
- [homeassistant/components/climate/intent.py](homeassistant/components/climate/intent.py)
- [homeassistant/components/climate/services.py](homeassistant/components/climate/services.py)
- [homeassistant/components/conversation/__init__.py](homeassistant/components/conversation/__init__.py)
- [homeassistant/components/conversation/agent_manager.py](homeassistant/components/conversation/agent_manager.py)
- [homeassistant/components/conversation/chat_log.py](homeassistant/components/conversation/chat_log.py)
- [homeassistant/components/conversation/const.py](homeassistant/components/conversation/const.py)
- [homeassistant/components/conversation/default_agent.py](homeassistant/components/conversation/default_agent.py)
- [homeassistant/components/conversation/http.py](homeassistant/components/conversation/http.py)
- [homeassistant/components/conversation/manifest.json](homeassistant/components/conversation/manifest.json)
- [homeassistant/components/conversation/models.py](homeassistant/components/conversation/models.py)
- [homeassistant/components/conversation/services.py](homeassistant/components/conversation/services.py)
- [homeassistant/components/conversation/services.yaml](homeassistant/components/conversation/services.yaml)
- [homeassistant/components/conversation/strings.json](homeassistant/components/conversation/strings.json)
- [homeassistant/components/conversation/trigger.py](homeassistant/components/conversation/trigger.py)
- [homeassistant/components/conversation/util.py](homeassistant/components/conversation/util.py)
- [homeassistant/components/cover/intent.py](homeassistant/components/cover/intent.py)
- [homeassistant/components/demo/stt.py](homeassistant/components/demo/stt.py)
- [homeassistant/components/google_cloud/__init__.py](homeassistant/components/google_cloud/__init__.py)
- [homeassistant/components/google_cloud/config_flow.py](homeassistant/components/google_cloud/config_flow.py)
- [homeassistant/components/google_cloud/const.py](homeassistant/components/google_cloud/const.py)
- [homeassistant/components/google_cloud/helpers.py](homeassistant/components/google_cloud/helpers.py)
- [homeassistant/components/google_cloud/manifest.json](homeassistant/components/google_cloud/manifest.json)
- [homeassistant/components/google_cloud/strings.json](homeassistant/components/google_cloud/strings.json)
- [homeassistant/components/google_cloud/stt.py](homeassistant/components/google_cloud/stt.py)
- [homeassistant/components/google_cloud/tts.py](homeassistant/components/google_cloud/tts.py)
- [homeassistant/components/google_generative_ai_conversation/__init__.py](homeassistant/components/google_generative_ai_conversation/__init__.py)
- [homeassistant/components/google_generative_ai_conversation/ai_task.py](homeassistant/components/google_generative_ai_conversation/ai_task.py)
- [homeassistant/components/google_generative_ai_conversation/config_flow.py](homeassistant/components/google_generative_ai_conversation/config_flow.py)
- [homeassistant/components/google_generative_ai_conversation/const.py](homeassistant/components/google_generative_ai_conversation/const.py)
- [homeassistant/components/google_generative_ai_conversation/conversation.py](homeassistant/components/google_generative_ai_conversation/conversation.py)
- [homeassistant/components/google_generative_ai_conversation/diagnostics.py](homeassistant/components/google_generative_ai_conversation/diagnostics.py)
- [homeassistant/components/google_generative_ai_conversation/entity.py](homeassistant/components/google_generative_ai_conversation/entity.py)
- [homeassistant/components/google_generative_ai_conversation/manifest.json](homeassistant/components/google_generative_ai_conversation/manifest.json)
- [homeassistant/components/google_generative_ai_conversation/strings.json](homeassistant/components/google_generative_ai_conversation/strings.json)
- [homeassistant/components/google_generative_ai_conversation/stt.py](homeassistant/components/google_generative_ai_conversation/stt.py)
- [homeassistant/components/google_generative_ai_conversation/tts.py](homeassistant/components/google_generative_ai_conversation/tts.py)
- [homeassistant/components/google_translate/__init__.py](homeassistant/components/google_translate/__init__.py)
- [homeassistant/components/google_translate/config_flow.py](homeassistant/components/google_translate/config_flow.py)
- [homeassistant/components/google_translate/const.py](homeassistant/components/google_translate/const.py)
- [homeassistant/components/google_translate/manifest.json](homeassistant/components/google_translate/manifest.json)
- [homeassistant/components/google_translate/strings.json](homeassistant/components/google_translate/strings.json)
- [homeassistant/components/google_translate/tts.py](homeassistant/components/google_translate/tts.py)
- [homeassistant/components/homeassistant/exposed_entities.py](homeassistant/components/homeassistant/exposed_entities.py)
- [homeassistant/components/humidifier/intent.py](homeassistant/components/humidifier/intent.py)
- [homeassistant/components/image_processing/services.yaml](homeassistant/components/image_processing/services.yaml)
- [homeassistant/components/image_processing/strings.json](homeassistant/components/image_processing/strings.json)
- [homeassistant/components/intent/__init__.py](homeassistant/components/intent/__init__.py)
- [homeassistant/components/intent/timers.py](homeassistant/components/intent/timers.py)
- [homeassistant/components/light/intent.py](homeassistant/components/light/intent.py)
- [homeassistant/components/local_calendar/store.py](homeassistant/components/local_calendar/store.py)
- [homeassistant/components/local_todo/__init__.py](homeassistant/components/local_todo/__init__.py)
- [homeassistant/components/local_todo/store.py](homeassistant/components/local_todo/store.py)
- [homeassistant/components/local_todo/strings.json](homeassistant/components/local_todo/strings.json)
- [homeassistant/components/local_todo/todo.py](homeassistant/components/local_todo/todo.py)
- [homeassistant/components/mcp_server/__init__.py](homeassistant/components/mcp_server/__init__.py)
- [homeassistant/components/mcp_server/config_flow.py](homeassistant/components/mcp_server/config_flow.py)
- [homeassistant/components/mcp_server/const.py](homeassistant/components/mcp_server/const.py)
- [homeassistant/components/mcp_server/diagnostics.py](homeassistant/components/mcp_server/diagnostics.py)
- [homeassistant/components/mcp_server/http.py](homeassistant/components/mcp_server/http.py)
- [homeassistant/components/mcp_server/quality_scale.yaml](homeassistant/components/mcp_server/quality_scale.yaml)
- [homeassistant/components/mcp_server/server.py](homeassistant/components/mcp_server/server.py)
- [homeassistant/components/mcp_server/session.py](homeassistant/components/mcp_server/session.py)
- [homeassistant/components/mcp_server/strings.json](homeassistant/components/mcp_server/strings.json)
- [homeassistant/components/media_player/intent.py](homeassistant/components/media_player/intent.py)
- [homeassistant/components/number/manifest.json](homeassistant/components/number/manifest.json)
- [homeassistant/components/number/services.yaml](homeassistant/components/number/services.yaml)
- [homeassistant/components/open_router/__init__.py](homeassistant/components/open_router/__init__.py)
- [homeassistant/components/open_router/ai_task.py](homeassistant/components/open_router/ai_task.py)
- [homeassistant/components/open_router/config_flow.py](homeassistant/components/open_router/config_flow.py)
- [homeassistant/components/open_router/const.py](homeassistant/components/open_router/const.py)
- [homeassistant/components/open_router/conversation.py](homeassistant/components/open_router/conversation.py)
- [homeassistant/components/open_router/entity.py](homeassistant/components/open_router/entity.py)
- [homeassistant/components/open_router/strings.json](homeassistant/components/open_router/strings.json)
- [homeassistant/components/openai_conversation/__init__.py](homeassistant/components/openai_conversation/__init__.py)
- [homeassistant/components/openai_conversation/ai_task.py](homeassistant/components/openai_conversation/ai_task.py)
- [homeassistant/components/openai_conversation/config_flow.py](homeassistant/components/openai_conversation/config_flow.py)
- [homeassistant/components/openai_conversation/const.py](homeassistant/components/openai_conversation/const.py)
- [homeassistant/components/openai_conversation/conversation.py](homeassistant/components/openai_conversation/conversation.py)
- [homeassistant/components/openai_conversation/entity.py](homeassistant/components/openai_conversation/entity.py)
- [homeassistant/components/openai_conversation/strings.json](homeassistant/components/openai_conversation/strings.json)
- [homeassistant/components/openai_conversation/stt.py](homeassistant/components/openai_conversation/stt.py)
- [homeassistant/components/openai_conversation/tts.py](homeassistant/components/openai_conversation/tts.py)
- [homeassistant/components/shopping_list/__init__.py](homeassistant/components/shopping_list/__init__.py)
- [homeassistant/components/shopping_list/common.py](homeassistant/components/shopping_list/common.py)
- [homeassistant/components/shopping_list/config_flow.py](homeassistant/components/shopping_list/config_flow.py)
- [homeassistant/components/shopping_list/const.py](homeassistant/components/shopping_list/const.py)
- [homeassistant/components/shopping_list/icons.json](homeassistant/components/shopping_list/icons.json)
- [homeassistant/components/shopping_list/intent.py](homeassistant/components/shopping_list/intent.py)
- [homeassistant/components/shopping_list/manifest.json](homeassistant/components/shopping_list/manifest.json)
- [homeassistant/components/shopping_list/services.py](homeassistant/components/shopping_list/services.py)
- [homeassistant/components/shopping_list/services.yaml](homeassistant/components/shopping_list/services.yaml)
- [homeassistant/components/shopping_list/strings.json](homeassistant/components/shopping_list/strings.json)
- [homeassistant/components/shopping_list/todo.py](homeassistant/components/shopping_list/todo.py)
- [homeassistant/components/stt/__init__.py](homeassistant/components/stt/__init__.py)
- [homeassistant/components/stt/const.py](homeassistant/components/stt/const.py)
- [homeassistant/components/stt/entity.py](homeassistant/components/stt/entity.py)
- [homeassistant/components/stt/legacy.py](homeassistant/components/stt/legacy.py)
- [homeassistant/components/stt/models.py](homeassistant/components/stt/models.py)
- [homeassistant/components/tesla_fleet/helpers.py](homeassistant/components/tesla_fleet/helpers.py)
- [homeassistant/components/tesla_fleet/quality_scale.yaml](homeassistant/components/tesla_fleet/quality_scale.yaml)
- [homeassistant/components/tesla_fleet/update.py](homeassistant/components/tesla_fleet/update.py)
- [homeassistant/components/todo/__init__.py](homeassistant/components/todo/__init__.py)
- [homeassistant/components/todo/condition.py](homeassistant/components/todo/condition.py)
- [homeassistant/components/todo/conditions.yaml](homeassistant/components/todo/conditions.yaml)
- [homeassistant/components/todo/const.py](homeassistant/components/todo/const.py)
- [homeassistant/components/todo/entity.py](homeassistant/components/todo/entity.py)
- [homeassistant/components/todo/icons.json](homeassistant/components/todo/icons.json)
- [homeassistant/components/todo/intent.py](homeassistant/components/todo/intent.py)
- [homeassistant/components/todo/manifest.json](homeassistant/components/todo/manifest.json)
- [homeassistant/components/todo/services.py](homeassistant/components/todo/services.py)
- [homeassistant/components/todo/services.yaml](homeassistant/components/todo/services.yaml)
- [homeassistant/components/todo/strings.json](homeassistant/components/todo/strings.json)
- [homeassistant/components/todo/triggers.yaml](homeassistant/components/todo/triggers.yaml)
- [homeassistant/components/tts/__init__.py](homeassistant/components/tts/__init__.py)
- [homeassistant/components/tts/const.py](homeassistant/components/tts/const.py)
- [homeassistant/components/tts/helper.py](homeassistant/components/tts/helper.py)
- [homeassistant/components/tts/legacy.py](homeassistant/components/tts/legacy.py)
- [homeassistant/components/tts/media_source.py](homeassistant/components/tts/media_source.py)
- [homeassistant/components/weather/intent.py](homeassistant/components/weather/intent.py)
- [homeassistant/helpers/intent.py](homeassistant/helpers/intent.py)
- [homeassistant/helpers/llm.py](homeassistant/helpers/llm.py)
- [tests/components/anthropic/__init__.py](tests/components/anthropic/__init__.py)
- [tests/components/anthropic/conftest.py](tests/components/anthropic/conftest.py)
- [tests/components/anthropic/snapshots/test_ai_task.ambr](tests/components/anthropic/snapshots/test_ai_task.ambr)
- [tests/components/anthropic/snapshots/test_config_flow.ambr](tests/components/anthropic/snapshots/test_config_flow.ambr)
- [tests/components/anthropic/snapshots/test_conversation.ambr](tests/components/anthropic/snapshots/test_conversation.ambr)
- [tests/components/anthropic/test_ai_task.py](tests/components/anthropic/test_ai_task.py)
- [tests/components/anthropic/test_config_flow.py](tests/components/anthropic/test_config_flow.py)
- [tests/components/anthropic/test_conversation.py](tests/components/anthropic/test_conversation.py)
- [tests/components/anthropic/test_coordinator.py](tests/components/anthropic/test_coordinator.py)
- [tests/components/anthropic/test_init.py](tests/components/anthropic/test_init.py)
- [tests/components/anthropic/test_repairs.py](tests/components/anthropic/test_repairs.py)
- [tests/components/assist_pipeline/conftest.py](tests/components/assist_pipeline/conftest.py)
- [tests/components/assist_pipeline/snapshots/test_init.ambr](tests/components/assist_pipeline/snapshots/test_init.ambr)
- [tests/components/assist_pipeline/snapshots/test_pipeline.ambr](tests/components/assist_pipeline/snapshots/test_pipeline.ambr)
- [tests/components/assist_pipeline/snapshots/test_websocket.ambr](tests/components/assist_pipeline/snapshots/test_websocket.ambr)
- [tests/components/assist_pipeline/test_init.py](tests/components/assist_pipeline/test_init.py)
- [tests/components/assist_pipeline/test_pipeline.py](tests/components/assist_pipeline/test_pipeline.py)
- [tests/components/assist_pipeline/test_wake_word_audio.py](tests/components/assist_pipeline/test_wake_word_audio.py)
- [tests/components/assist_pipeline/test_websocket.py](tests/components/assist_pipeline/test_websocket.py)
- [tests/components/cielo_home/conftest.py](tests/components/cielo_home/conftest.py)
- [tests/components/climate/test_init.py](tests/components/climate/test_init.py)
- [tests/components/climate/test_intent.py](tests/components/climate/test_intent.py)
- [tests/components/conversation/__init__.py](tests/components/conversation/__init__.py)
- [tests/components/conversation/conftest.py](tests/components/conversation/conftest.py)
- [tests/components/conversation/snapshots/test_chat_log.ambr](tests/components/conversation/snapshots/test_chat_log.ambr)
- [tests/components/conversation/snapshots/test_default_agent.ambr](tests/components/conversation/snapshots/test_default_agent.ambr)
- [tests/components/conversation/snapshots/test_http.ambr](tests/components/conversation/snapshots/test_http.ambr)
- [tests/components/conversation/snapshots/test_init.ambr](tests/components/conversation/snapshots/test_init.ambr)
- [tests/components/conversation/test_agent_manager.py](tests/components/conversation/test_agent_manager.py)
- [tests/components/conversation/test_chat_log.py](tests/components/conversation/test_chat_log.py)
- [tests/components/conversation/test_default_agent.py](tests/components/conversation/test_default_agent.py)
- [tests/components/conversation/test_http.py](tests/components/conversation/test_http.py)
- [tests/components/conversation/test_init.py](tests/components/conversation/test_init.py)
- [tests/components/conversation/test_trigger.py](tests/components/conversation/test_trigger.py)
- [tests/components/conversation/test_util.py](tests/components/conversation/test_util.py)
- [tests/components/cover/test_intent.py](tests/components/cover/test_intent.py)
- [tests/components/demo/test_stt.py](tests/components/demo/test_stt.py)
- [tests/components/google_cloud/conftest.py](tests/components/google_cloud/conftest.py)
- [tests/components/google_cloud/test_config_flow.py](tests/components/google_cloud/test_config_flow.py)
- [tests/components/google_generative_ai_conversation/__init__.py](tests/components/google_generative_ai_conversation/__init__.py)
- [tests/components/google_generative_ai_conversation/conftest.py](tests/components/google_generative_ai_conversation/conftest.py)
- [tests/components/google_generative_ai_conversation/snapshots/test_conversation.ambr](tests/components/google_generative_ai_conversation/snapshots/test_conversation.ambr)
- [tests/components/google_generative_ai_conversation/snapshots/test_diagnostics.ambr](tests/components/google_generative_ai_conversation/snapshots/test_diagnostics.ambr)
- [tests/components/google_generative_ai_conversation/snapshots/test_init.ambr](tests/components/google_generative_ai_conversation/snapshots/test_init.ambr)
- [tests/components/google_generative_ai_conversation/test_ai_task.py](tests/components/google_generative_ai_conversation/test_ai_task.py)
- [tests/components/google_generative_ai_conversation/test_config_flow.py](tests/components/google_generative_ai_conversation/test_config_flow.py)
- [tests/components/google_generative_ai_conversation/test_conversation.py](tests/components/google_generative_ai_conversation/test_conversation.py)
- [tests/components/google_generative_ai_conversation/test_diagnostics.py](tests/components/google_generative_ai_conversation/test_diagnostics.py)
- [tests/components/google_generative_ai_conversation/test_init.py](tests/components/google_generative_ai_conversation/test_init.py)
- [tests/components/google_generative_ai_conversation/test_stt.py](tests/components/google_generative_ai_conversation/test_stt.py)
- [tests/components/google_generative_ai_conversation/test_tts.py](tests/components/google_generative_ai_conversation/test_tts.py)
- [tests/components/google_translate/conftest.py](tests/components/google_translate/conftest.py)
- [tests/components/google_translate/snapshots/test_tts.ambr](tests/components/google_translate/snapshots/test_tts.ambr)
- [tests/components/google_translate/test_config_flow.py](tests/components/google_translate/test_config_flow.py)
- [tests/components/google_translate/test_tts.py](tests/components/google_translate/test_tts.py)
- [tests/components/homeassistant/snapshots/test_exposed_entities.ambr](tests/components/homeassistant/snapshots/test_exposed_entities.ambr)
- [tests/components/homeassistant/test_exposed_entities.py](tests/components/homeassistant/test_exposed_entities.py)
- [tests/components/humidifier/test_intent.py](tests/components/humidifier/test_intent.py)
- [tests/components/intent/test_init.py](tests/components/intent/test_init.py)
- [tests/components/intent/test_temperature.py](tests/components/intent/test_temperature.py)
- [tests/components/intent/test_timers.py](tests/components/intent/test_timers.py)
- [tests/components/light/test_intent.py](tests/components/light/test_intent.py)
- [tests/components/local_todo/conftest.py](tests/components/local_todo/conftest.py)
- [tests/components/local_todo/test_todo.py](tests/components/local_todo/test_todo.py)
- [tests/components/marytts/test_tts.py](tests/components/marytts/test_tts.py)
- [tests/components/mcp_server/conftest.py](tests/components/mcp_server/conftest.py)
- [tests/components/mcp_server/snapshots/test_diagnostics.ambr](tests/components/mcp_server/snapshots/test_diagnostics.ambr)
- [tests/components/mcp_server/test_config_flow.py](tests/components/mcp_server/test_config_flow.py)
- [tests/components/mcp_server/test_diagnostics.py](tests/components/mcp_server/test_diagnostics.py)
- [tests/components/mcp_server/test_http.py](tests/components/mcp_server/test_http.py)
- [tests/components/mcp_server/test_init.py](tests/components/mcp_server/test_init.py)
- [tests/components/media_player/test_intent.py](tests/components/media_player/test_intent.py)
- [tests/components/microsoft/test_tts.py](tests/components/microsoft/test_tts.py)
- [tests/components/number/__init__.py](tests/components/number/__init__.py)
- [tests/components/open_router/conftest.py](tests/components/open_router/conftest.py)
- [tests/components/open_router/fixtures/models.json](tests/components/open_router/fixtures/models.json)
- [tests/components/open_router/snapshots/test_ai_task.ambr](tests/components/open_router/snapshots/test_ai_task.ambr)
- [tests/components/open_router/snapshots/test_conversation.ambr](tests/components/open_router/snapshots/test_conversation.ambr)
- [tests/components/open_router/test_ai_task.py](tests/components/open_router/test_ai_task.py)
- [tests/components/open_router/test_config_flow.py](tests/components/open_router/test_config_flow.py)
- [tests/components/open_router/test_conversation.py](tests/components/open_router/test_conversation.py)
- [tests/components/open_router/test_init.py](tests/components/open_router/test_init.py)
- [tests/components/openai_conversation/__init__.py](tests/components/openai_conversation/__init__.py)
- [tests/components/openai_conversation/conftest.py](tests/components/openai_conversation/conftest.py)
- [tests/components/openai_conversation/snapshots/test_conversation.ambr](tests/components/openai_conversation/snapshots/test_conversation.ambr)
- [tests/components/openai_conversation/snapshots/test_init.ambr](tests/components/openai_conversation/snapshots/test_init.ambr)
- [tests/components/openai_conversation/test_ai_task.py](tests/components/openai_conversation/test_ai_task.py)
- [tests/components/openai_conversation/test_config_flow.py](tests/components/openai_conversation/test_config_flow.py)
- [tests/components/openai_conversation/test_conversation.py](tests/components/openai_conversation/test_conversation.py)
- [tests/components/openai_conversation/test_init.py](tests/components/openai_conversation/test_init.py)
- [tests/components/openai_conversation/test_stt.py](tests/components/openai_conversation/test_stt.py)
- [tests/components/openai_conversation/test_tts.py](tests/components/openai_conversation/test_tts.py)
- [tests/components/shopping_list/conftest.py](tests/components/shopping_list/conftest.py)
- [tests/components/shopping_list/snapshots/test_init.ambr](tests/components/shopping_list/snapshots/test_init.ambr)
- [tests/components/shopping_list/test_config_flow.py](tests/components/shopping_list/test_config_flow.py)
- [tests/components/shopping_list/test_init.py](tests/components/shopping_list/test_init.py)
- [tests/components/shopping_list/test_intent.py](tests/components/shopping_list/test_intent.py)
- [tests/components/shopping_list/test_todo.py](tests/components/shopping_list/test_todo.py)
- [tests/components/stt/common.py](tests/components/stt/common.py)
- [tests/components/stt/test_init.py](tests/components/stt/test_init.py)
- [tests/components/tesla_fleet/snapshots/test_update.ambr](tests/components/tesla_fleet/snapshots/test_update.ambr)
- [tests/components/tesla_fleet/test_climate.py](tests/components/tesla_fleet/test_climate.py)
- [tests/components/tesla_fleet/test_update.py](tests/components/tesla_fleet/test_update.py)
- [tests/components/todo/__init__.py](tests/components/todo/__init__.py)
- [tests/components/todo/conftest.py](tests/components/todo/conftest.py)
- [tests/components/todo/test_init.py](tests/components/todo/test_init.py)
- [tests/components/todo/test_intent.py](tests/components/todo/test_intent.py)
- [tests/components/tts/common.py](tests/components/tts/common.py)
- [tests/components/tts/conftest.py](tests/components/tts/conftest.py)
- [tests/components/tts/test_init.py](tests/components/tts/test_init.py)
- [tests/components/tts/test_legacy.py](tests/components/tts/test_legacy.py)
- [tests/components/tts/test_media_source.py](tests/components/tts/test_media_source.py)
- [tests/components/valve/test_intent.py](tests/components/valve/test_intent.py)
- [tests/components/voicerss/test_tts.py](tests/components/voicerss/test_tts.py)
- [tests/components/weather/test_intent.py](tests/components/weather/test_intent.py)
- [tests/components/yandextts/test_tts.py](tests/components/yandextts/test_tts.py)
- [tests/helpers/test_intent.py](tests/helpers/test_intent.py)
- [tests/helpers/test_llm.py](tests/helpers/test_llm.py)

</details>



The voice and conversation system in Home Assistant provides a modular framework for processing natural language, managing voice pipelines, and integrating Large Language Models (LLMs). This architecture enables "Assist," a privacy-focused voice assistant that can operate entirely locally or leverage cloud-based AI.

## 1. Conversation Component and Default Agent

The `conversation` component acts as the central hub for processing text-based natural language commands [homeassistant/components/conversation/manifest.json:2-13](). It manages multiple conversation agents, with the `DefaultAgent` serving as the standard implementation using intent recognition via the `hassil` library [homeassistant/components/conversation/default_agent.py:1-218]().

### Default Intent Recognition
The `DefaultAgent` matches user utterances against predefined sentence templates provided by the `home-assistant-intents` package [homeassistant/components/conversation/manifest.json:9-13](). The intent matching pipeline evaluates utterances through distinct stages:

1.  **Exposed Entities Only**: Matches against entities explicitly exposed to Assist [homeassistant/components/conversation/default_agent.py:141-143]().
2.  **Unexposed Entities**: Fallback matching against unexposed entities within Home Assistant [homeassistant/components/conversation/default_agent.py:145-147]().
3.  **Unknown Names**: Captures terms and entity names unknown to Home Assistant [homeassistant/components/conversation/default_agent.py:148-150]().

An LRU `IntentCache` caches recognition results using `IntentCacheKey` and `IntentCacheValue` to optimize frequent query performance [homeassistant/components/conversation/default_agent.py:152-211]().

### Intent Handling Architecture
Recognized sentences are converted into `Intent` objects and dispatched through `intent.async_handle` [homeassistant/helpers/intent.py:109-121](). Registered handlers (`IntentHandler`) parse slot values and invoke core services or state updates [homeassistant/helpers/intent.py:68-81]().

Sources:
- [homeassistant/components/conversation/default_agent.py:141-211]()
- [homeassistant/components/conversation/manifest.json:9-13]()
- [homeassistant/helpers/intent.py:68-121]()

---

## 2. Assist Pipeline (Voice Processing)

The `assist_pipeline` component orchestrates complete voice interactions by chaining wake word detection, speech-to-text (STT), natural language understanding (NLU), and text-to-speech (TTS) engines [homeassistant/components/assist_pipeline/pipeline.py:1-187]().

### Pipeline Stages
- **Wake Word Detection**: Monitors audio input using wake-word entities [homeassistant/components/assist_pipeline/pipeline.py:108-109]().
- **STT**: Converts audio streams into text via registered speech-to-text engines [homeassistant/components/assist_pipeline/pipeline.py:127-128]().
- **NLU**: Passes textual input to conversation agents or LLMs [homeassistant/components/assist_pipeline/pipeline.py:112-113]().
- **TTS**: Synthesizes agent text responses back into audio buffers [homeassistant/components/assist_pipeline/pipeline.py:148-149]().

### Natural Language Space to Code Entity Space: Voice Pipeline Data Flow

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        UserAudio["User Audio Stream"] --> WakeWord["WakeWord Engine"]
        WakeWord --> STT["STT Engine (stt.async_default_engine)"]
        STT --> TextOutput["Recognized Text String"]
    end

    subgraph "CodeEntitySpace"
        TextOutput --> PipelineRun["PipelineRun.async_process()"]
        PipelineRun --> Converse["conversation.async_converse()"]
        Converse --> IntentHandle["intent.async_handle()"]
        IntentHandle --> Handler["IntentHandler.async_handle()"]
        Handler --> StateMachine["HomeAssistant.states / Service Registry"]
    end

    subgraph "AudioFeedback"
        StateMachine --> TTS["TTS Engine (tts.get_engine_instance)"]
        TTS --> AudioOutput["Audio Stream Output"]
    end

    style WakeWord fill:none,stroke-dasharray: 5 5
    style STT fill:none,stroke-dasharray: 5 5
    style PipelineRun fill:none,stroke-dasharray: 5 5
    style Converse fill:none,stroke-dasharray: 5 5
```

Sources:
- [homeassistant/components/assist_pipeline/pipeline.py:1-187]()

---

## 3. LLM Helper Framework and AI Agents

Home Assistant provides a standardized framework in `homeassistant.helpers.llm` enabling Large Language Model integrations (OpenAI, Anthropic, Ollama, and Google Generative AI) to interact with smart home entities as conversation agents [homeassistant/helpers/llm.py:1-237]().

### Core LLM Classes and Data Structures
- **`LLMContext`**: Encapsulates request metadata, including the calling platform, user context, language, assistant domain, and device ID [homeassistant/helpers/llm.py:149-170]().
- **`ToolInput`**: Represents a structured tool execution request generated by an LLM [homeassistant/helpers/llm.py:172-181]().
- **`Tool`**: Base class defining callable tools equipped with `probatio` parameter validation schemas and `ToolAnnotations` [homeassistant/helpers/llm.py:205-231]().
- **`API` / `APIInstance`**: Exposes sets of tools (such as the `assist` API containing Home Assistant intents and state tools) to LLM backends [homeassistant/helpers/llm.py:43-44]() [homeassistant/helpers/llm.py:233-237]().

### Natural Language Space to Code Entity Space: LLM Tool Execution

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        UserQuery["User Natural Language Query"] --> LLMAgent["GoogleGenerativeAIConversationEntity._async_handle_message()"]
    end

    subgraph "CodeEntitySpace"
        LLMAgent --> ChatLog["ChatLog.async_provide_llm_data()"]
        ChatLog --> GetAPI["llm.async_get_api()"]
        GetAPI --> APIInst["APIInstance (Assist API Tools)"]
        APIInst --> ToolCall["ToolInput (e.g. HassGetState)"]
        ToolCall --> ToolExec["Tool.async_call()"]
        ToolExec --> StateMach["HomeAssistant State Machine"]
    end

    style LLMAgent fill:none,stroke-dasharray: 5 5
    style GetAPI fill:none,stroke-dasharray: 5 5
    style ToolExec fill:none,stroke-dasharray: 5 5
```

Sources:
- [homeassistant/helpers/llm.py:43-170]()
- [homeassistant/helpers/llm.py:172-237]()
- [homeassistant/components/google_generative_ai_conversation/conversation.py:32-90]()

---

## 4. VoIP, Assist Satellite, and Audio Streaming

Hardware integrations and audio subsystems bridge physical devices with pipeline execution.

- **VoIP Integration**: Implements SIP server capabilities allowing analog telephone adapters and VoIP handsets to operate as voice pipelines [homeassistant/components/voip/voip.py]().
- **Assist Satellite Entities**: Exposes standardized entity interfaces (`AssistSatelliteEntity`) for hardware devices managing pipeline states, volume, and wake words [homeassistant/components/voip/assist_satellite.py]().
- **`TTSCache`**: Manages caching and generator-based streaming of text-to-speech audio via `AsyncGenerator` chunks, minimizing latency for playback devices [homeassistant/components/tts/__init__.py:162-212]().

Sources:
- [homeassistant/components/tts/__init__.py:162-212]()

---

## 5. Summary of Key Classes

| Class | File Path | Role |
| :--- | :--- | :--- |
| `DefaultAgent` | `conversation/default_agent.py` | Primary text-based NLU agent using `hassil` sentence matching. |
| `PipelineRun` | `assist_pipeline/pipeline.py` | Coordinates the end-to-end execution of a voice pipeline session. |
| `IntentHandler` | `helpers/intent.py` | Base class for registering and executing specific intent logic. |
| `LLMContext` | `helpers/llm.py` | Container for request metadata passed during LLM operations. |
| `Tool` | `helpers/llm.py` | Abstract base class for tools exposed to Large Language Models. |
| `TTSCache` | `tts/__init__.py` | Handles caching and asynchronous streaming of synthesized speech audio. |

Sources:
- [homeassistant/components/conversation/default_agent.py:1-218]()
- [homeassistant/components/assist_pipeline/pipeline.py:1-187]()
- [homeassistant/helpers/intent.py:1-121]()
- [homeassistant/helpers/llm.py:149-231]()
- [homeassistant/components/tts/__init__.py:162-212]()

---

# Page: AI Task, Labs, and Mobile Clients

# AI Task, Labs, and Mobile Clients

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.core_files.yaml](.core_files.yaml)
- [homeassistant/auth/permissions/events.py](homeassistant/auth/permissions/events.py)
- [homeassistant/components/binary_sensor/icons.json](homeassistant/components/binary_sensor/icons.json)
- [homeassistant/components/conversation/chat_log.py](homeassistant/components/conversation/chat_log.py)
- [homeassistant/components/google_generative_ai_conversation/__init__.py](homeassistant/components/google_generative_ai_conversation/__init__.py)
- [homeassistant/components/google_generative_ai_conversation/ai_task.py](homeassistant/components/google_generative_ai_conversation/ai_task.py)
- [homeassistant/components/google_generative_ai_conversation/config_flow.py](homeassistant/components/google_generative_ai_conversation/config_flow.py)
- [homeassistant/components/google_generative_ai_conversation/const.py](homeassistant/components/google_generative_ai_conversation/const.py)
- [homeassistant/components/google_generative_ai_conversation/conversation.py](homeassistant/components/google_generative_ai_conversation/conversation.py)
- [homeassistant/components/google_generative_ai_conversation/diagnostics.py](homeassistant/components/google_generative_ai_conversation/diagnostics.py)
- [homeassistant/components/google_generative_ai_conversation/entity.py](homeassistant/components/google_generative_ai_conversation/entity.py)
- [homeassistant/components/google_generative_ai_conversation/manifest.json](homeassistant/components/google_generative_ai_conversation/manifest.json)
- [homeassistant/components/google_generative_ai_conversation/strings.json](homeassistant/components/google_generative_ai_conversation/strings.json)
- [homeassistant/components/google_generative_ai_conversation/stt.py](homeassistant/components/google_generative_ai_conversation/stt.py)
- [homeassistant/components/google_generative_ai_conversation/tts.py](homeassistant/components/google_generative_ai_conversation/tts.py)
- [homeassistant/components/guntamatic/config_flow.py](homeassistant/components/guntamatic/config_flow.py)
- [homeassistant/components/guntamatic/const.py](homeassistant/components/guntamatic/const.py)
- [homeassistant/components/guntamatic/coordinator.py](homeassistant/components/guntamatic/coordinator.py)
- [homeassistant/components/guntamatic/manifest.json](homeassistant/components/guntamatic/manifest.json)
- [homeassistant/components/guntamatic/quality_scale.yaml](homeassistant/components/guntamatic/quality_scale.yaml)
- [homeassistant/components/guntamatic/sensor.py](homeassistant/components/guntamatic/sensor.py)
- [homeassistant/components/guntamatic/strings.json](homeassistant/components/guntamatic/strings.json)
- [homeassistant/components/kitchen_sink/__init__.py](homeassistant/components/kitchen_sink/__init__.py)
- [homeassistant/components/kitchen_sink/button.py](homeassistant/components/kitchen_sink/button.py)
- [homeassistant/components/kitchen_sink/config_flow.py](homeassistant/components/kitchen_sink/config_flow.py)
- [homeassistant/components/kitchen_sink/device.py](homeassistant/components/kitchen_sink/device.py)
- [homeassistant/components/kitchen_sink/device_tracker.py](homeassistant/components/kitchen_sink/device_tracker.py)
- [homeassistant/components/kitchen_sink/icons.json](homeassistant/components/kitchen_sink/icons.json)
- [homeassistant/components/kitchen_sink/sensor.py](homeassistant/components/kitchen_sink/sensor.py)
- [homeassistant/components/kitchen_sink/services.py](homeassistant/components/kitchen_sink/services.py)
- [homeassistant/components/kitchen_sink/services.yaml](homeassistant/components/kitchen_sink/services.yaml)
- [homeassistant/components/kitchen_sink/strings.json](homeassistant/components/kitchen_sink/strings.json)
- [homeassistant/components/kitchen_sink/switch.py](homeassistant/components/kitchen_sink/switch.py)
- [homeassistant/components/labs/__init__.py](homeassistant/components/labs/__init__.py)
- [homeassistant/components/labs/const.py](homeassistant/components/labs/const.py)
- [homeassistant/components/labs/helpers.py](homeassistant/components/labs/helpers.py)
- [homeassistant/components/labs/models.py](homeassistant/components/labs/models.py)
- [homeassistant/components/labs/websocket_api.py](homeassistant/components/labs/websocket_api.py)
- [homeassistant/components/mcp_server/__init__.py](homeassistant/components/mcp_server/__init__.py)
- [homeassistant/components/mcp_server/config_flow.py](homeassistant/components/mcp_server/config_flow.py)
- [homeassistant/components/mcp_server/const.py](homeassistant/components/mcp_server/const.py)
- [homeassistant/components/mcp_server/diagnostics.py](homeassistant/components/mcp_server/diagnostics.py)
- [homeassistant/components/mcp_server/http.py](homeassistant/components/mcp_server/http.py)
- [homeassistant/components/mcp_server/quality_scale.yaml](homeassistant/components/mcp_server/quality_scale.yaml)
- [homeassistant/components/mcp_server/server.py](homeassistant/components/mcp_server/server.py)
- [homeassistant/components/mcp_server/session.py](homeassistant/components/mcp_server/session.py)
- [homeassistant/components/mcp_server/strings.json](homeassistant/components/mcp_server/strings.json)
- [homeassistant/components/openai_conversation/__init__.py](homeassistant/components/openai_conversation/__init__.py)
- [homeassistant/components/openai_conversation/ai_task.py](homeassistant/components/openai_conversation/ai_task.py)
- [homeassistant/components/openai_conversation/config_flow.py](homeassistant/components/openai_conversation/config_flow.py)
- [homeassistant/components/openai_conversation/const.py](homeassistant/components/openai_conversation/const.py)
- [homeassistant/components/openai_conversation/conversation.py](homeassistant/components/openai_conversation/conversation.py)
- [homeassistant/components/openai_conversation/entity.py](homeassistant/components/openai_conversation/entity.py)
- [homeassistant/components/openai_conversation/strings.json](homeassistant/components/openai_conversation/strings.json)
- [homeassistant/components/openai_conversation/stt.py](homeassistant/components/openai_conversation/stt.py)
- [homeassistant/components/openai_conversation/tts.py](homeassistant/components/openai_conversation/tts.py)
- [homeassistant/helpers/icon.py](homeassistant/helpers/icon.py)
- [homeassistant/helpers/llm.py](homeassistant/helpers/llm.py)
- [homeassistant/helpers/translation.py](homeassistant/helpers/translation.py)
- [script/hassfest/icons.py](script/hassfest/icons.py)
- [script/hassfest/translations.py](script/hassfest/translations.py)
- [tests/components/conversation/test_chat_log.py](tests/components/conversation/test_chat_log.py)
- [tests/components/google_generative_ai_conversation/__init__.py](tests/components/google_generative_ai_conversation/__init__.py)
- [tests/components/google_generative_ai_conversation/conftest.py](tests/components/google_generative_ai_conversation/conftest.py)
- [tests/components/google_generative_ai_conversation/snapshots/test_conversation.ambr](tests/components/google_generative_ai_conversation/snapshots/test_conversation.ambr)
- [tests/components/google_generative_ai_conversation/snapshots/test_diagnostics.ambr](tests/components/google_generative_ai_conversation/snapshots/test_diagnostics.ambr)
- [tests/components/google_generative_ai_conversation/snapshots/test_init.ambr](tests/components/google_generative_ai_conversation/snapshots/test_init.ambr)
- [tests/components/google_generative_ai_conversation/test_ai_task.py](tests/components/google_generative_ai_conversation/test_ai_task.py)
- [tests/components/google_generative_ai_conversation/test_config_flow.py](tests/components/google_generative_ai_conversation/test_config_flow.py)
- [tests/components/google_generative_ai_conversation/test_conversation.py](tests/components/google_generative_ai_conversation/test_conversation.py)
- [tests/components/google_generative_ai_conversation/test_diagnostics.py](tests/components/google_generative_ai_conversation/test_diagnostics.py)
- [tests/components/google_generative_ai_conversation/test_init.py](tests/components/google_generative_ai_conversation/test_init.py)
- [tests/components/google_generative_ai_conversation/test_stt.py](tests/components/google_generative_ai_conversation/test_stt.py)
- [tests/components/google_generative_ai_conversation/test_tts.py](tests/components/google_generative_ai_conversation/test_tts.py)
- [tests/components/guntamatic/conftest.py](tests/components/guntamatic/conftest.py)
- [tests/components/guntamatic/snapshots/test_sensor.ambr](tests/components/guntamatic/snapshots/test_sensor.ambr)
- [tests/components/guntamatic/test_init.py](tests/components/guntamatic/test_init.py)
- [tests/components/guntamatic/test_sensor.py](tests/components/guntamatic/test_sensor.py)
- [tests/components/kitchen_sink/snapshots/test_init.ambr](tests/components/kitchen_sink/snapshots/test_init.ambr)
- [tests/components/kitchen_sink/snapshots/test_sensor.ambr](tests/components/kitchen_sink/snapshots/test_sensor.ambr)
- [tests/components/kitchen_sink/snapshots/test_switch.ambr](tests/components/kitchen_sink/snapshots/test_switch.ambr)
- [tests/components/kitchen_sink/test_button.py](tests/components/kitchen_sink/test_button.py)
- [tests/components/kitchen_sink/test_config_flow.py](tests/components/kitchen_sink/test_config_flow.py)
- [tests/components/kitchen_sink/test_device_tracker.py](tests/components/kitchen_sink/test_device_tracker.py)
- [tests/components/kitchen_sink/test_init.py](tests/components/kitchen_sink/test_init.py)
- [tests/components/kitchen_sink/test_sensor.py](tests/components/kitchen_sink/test_sensor.py)
- [tests/components/kitchen_sink/test_switch.py](tests/components/kitchen_sink/test_switch.py)
- [tests/components/labs/__init__.py](tests/components/labs/__init__.py)
- [tests/components/labs/test_init.py](tests/components/labs/test_init.py)
- [tests/components/labs/test_websocket_api.py](tests/components/labs/test_websocket_api.py)
- [tests/components/mcp_server/conftest.py](tests/components/mcp_server/conftest.py)
- [tests/components/mcp_server/snapshots/test_diagnostics.ambr](tests/components/mcp_server/snapshots/test_diagnostics.ambr)
- [tests/components/mcp_server/test_config_flow.py](tests/components/mcp_server/test_config_flow.py)
- [tests/components/mcp_server/test_diagnostics.py](tests/components/mcp_server/test_diagnostics.py)
- [tests/components/mcp_server/test_http.py](tests/components/mcp_server/test_http.py)
- [tests/components/mcp_server/test_init.py](tests/components/mcp_server/test_init.py)
- [tests/components/openai_conversation/__init__.py](tests/components/openai_conversation/__init__.py)
- [tests/components/openai_conversation/conftest.py](tests/components/openai_conversation/conftest.py)
- [tests/components/openai_conversation/snapshots/test_conversation.ambr](tests/components/openai_conversation/snapshots/test_conversation.ambr)
- [tests/components/openai_conversation/snapshots/test_init.ambr](tests/components/openai_conversation/snapshots/test_init.ambr)
- [tests/components/openai_conversation/test_ai_task.py](tests/components/openai_conversation/test_ai_task.py)
- [tests/components/openai_conversation/test_config_flow.py](tests/components/openai_conversation/test_config_flow.py)
- [tests/components/openai_conversation/test_conversation.py](tests/components/openai_conversation/test_conversation.py)
- [tests/components/openai_conversation/test_init.py](tests/components/openai_conversation/test_init.py)
- [tests/components/openai_conversation/test_stt.py](tests/components/openai_conversation/test_stt.py)
- [tests/components/openai_conversation/test_tts.py](tests/components/openai_conversation/test_tts.py)
- [tests/helpers/test_icon.py](tests/helpers/test_icon.py)
- [tests/helpers/test_llm.py](tests/helpers/test_llm.py)
- [tests/helpers/test_translation.py](tests/helpers/test_translation.py)

</details>



This page details user-facing subsystems in Home Assistant: the `ai_task` component for generative AI data and image tasks, the `labs` component for gated experimental features, usage prediction capabilities, and the `mobile_app` integration webhook and push API used by companion apps.

## AI Task Component and LLM Helper Framework

The `ai_task` component and the foundational `homeassistant.helpers.llm` module provide a framework for integrating Large Language Models (LLMs) to perform generative text, image, and data evaluation tasks [homeassistant/helpers/llm.py:1-237](), [homeassistant/components/openai_conversation/__init__.py:41]().

### Key Concepts and Classes

*   `API`: Abstract base class representing an LLM API registered by an integration [homeassistant/helpers/llm.py:49-50]().
*   `APIInstance`: An active instance of an `API` containing prompt templates, context, and a collection of `Tool` objects [homeassistant/helpers/llm.py:233-237]().
*   `Tool`: Base class for functions and capabilities exposed to LLMs [homeassistant/helpers/llm.py:205-218](). Defines `name`, `title`, `description`, `parameters` (using `probatio.Schema`), and `annotations` (`ToolAnnotations`) [homeassistant/helpers/llm.py:211-216]().
*   `LLMContext`: Dataclass capturing request metadata such as `platform`, `context`, `language`, `assistant`, `device_id`, and `agent_id` [homeassistant/helpers/llm.py:149-170]().
*   `ToolInput`: Dataclass holding tool invocation parameters (`tool_name`, `tool_args`, `id`, `external`) [homeassistant/helpers/llm.py:172-181]().
*   `ToolResult`: Dataclass holding execution output data or error indicators [homeassistant/helpers/llm.py:183-189]().

### Data Flow and Execution

1.  **API Registration**: Integrations like `openai_conversation` and `google_generative_ai_conversation` register APIs via `llm.async_register_api(hass, api)` during setup [homeassistant/helpers/llm.py:81-95]().
2.  **API Resolution**: `llm.async_get_api(hass, api_id, llm_context)` retrieves or merges API instances, verifying administrative permissions if `requires_admin` is set [homeassistant/helpers/llm.py:98-136]().
3.  **Tool Execution**: The LLM emits a tool call represented by `ToolInput`, which is validated against the tool's `probatio.Schema` and executed via `Tool.async_call()` [homeassistant/helpers/llm.py:220-224]().

### Diagram: Natural Language Space to Code Entity Space for AI Tasks

Title: "AI Task and LLM Framework Architecture"

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        UserQuery["User Natural Language Prompt"]
        LLMAgent["LLM Agent / Conversation Entity"]
    end

    subgraph "CodeEntitySpace"
        LLMModule["homeassistant.helpers.llm"]
        APICache["APIS_CACHE dict[str, API]"]
        APIClass["llm.API"]
        APIInstanceClass["llm.APIInstance"]
        ToolClass["llm.Tool"]
        ToolInputClass["llm.ToolInput"]
        ToolResultClass["llm.ToolResult"]
        OpenAIConv["homeassistant.components.openai_conversation"]
        GoogleConv["homeassistant.components.google_generative_ai_conversation"]
    end

    UserQuery --> LLMAgent
    OpenAIConv -- "async_register_api()" --> LLMModule
    GoogleConv -- "async_register_api()" --> LLMModule
    LLMModule -- "Stores in" --> APICache
    LLMAgent -- "async_get_api()" --> LLMModule
    LLMModule -- "Returns" --> APIInstanceClass
    APIInstanceClass -- "Contains" --> ToolClass
    LLMAgent -- "async_call()" --> ToolInputClass
    ToolInputClass -- "Validated against Schema" --> ToolClass
    ToolClass -- "Returns" --> ToolResultClass
```

Sources: [homeassistant/helpers/llm.py:1-237](), [homeassistant/components/openai_conversation/__init__.py:41](), [homeassistant/components/google_generative_ai_conversation/__init__.py:40-45]()

## Labs Component

The `labs` component (`homeassistant/components/labs`) acts as an experimental feature gate [homeassistant/.core_files.yaml:103](). It allows Home Assistant to host nascent UI and backend subsystems that are undergoing active iteration before general graduation or standardization. 

Sources: [homeassistant/.core_files.yaml:103]()

## Usage Prediction

Usage prediction logic integrates into automation engines, energy optimization, and helper modules to forecast state changes and user preferences. While distributed across domain helpers, these predictors rely on temporal patterns and historical data provided via the `recorder` and LLM tool annotations (such as `idempotent` and `destructive` flags in `ToolAnnotations`) [homeassistant/helpers/llm.py:191-203]() to safely simulate or anticipate actions.

Sources: [homeassistant/helpers/llm.py:191-203]()

## Mobile App Webhook and Push API

The `mobile_app` integration (`homeassistant/components/mobile_app`) exposes endpoints for companion mobile applications to post sensor telemetry, location updates, and service requests, as well as receive push notifications [homeassistant/.core_files.yaml:131]().

### Webhook API Architecture

*   `homeassistant/components/mobile_app/webhook.py`: Handles incoming HTTP webhook requests from mobile clients.
*   `handle_webhook(hass, webhook_id, request)`: Entry point for asynchronous webhook request dispatch [homeassistant/components/mobile_app/webhook.py:184-186]().
*   `WEBHOOK_COMMANDS`: Registry mapping webhook command types to handler functions [homeassistant/components/mobile_app/webhook.py:126-128]().
*   `WEBHOOK_PAYLOAD_SCHEMA`: A `probatio.Schema` instance validating incoming payloads [homeassistant/components/mobile_app/webhook.py:130-144]().

### Push Notification API

The push notification service (`homeassistant/components/mobile_app/notify.py`) registers notification services that construct payloads and forward them to external push notification brokers (such as APNs and FCM) [homeassistant/components/mobile_app/notify.py:10-27]().

### Diagram: Mobile App API Data Flow to Code Entities

Title: "Mobile App Webhook and Push Notification Data Flow"

```mermaid
graph TD
    subgraph "ClientSpace"
        MobileClient["Companion App Client"]
    end

    subgraph "CodeEntitySpace"
        WebhookRoute["homeassistant.components.mobile_app.webhook"]
        HandleWebhook["handle_webhook()"]
        PayloadSchema["WEBHOOK_PAYLOAD_SCHEMA (probatio.Schema)"]
        WebhookCommands["WEBHOOK_COMMANDS registry"]
        SensorUpdate["handle_sensor_update()"]
        LocationUpdate["handle_location_update()"]
        NotifyModule["homeassistant.components.mobile_app.notify"]
        NotifyService["MobileAppNotificationService.async_send_message()"]
    end

    MobileClient -- "HTTP POST /api/webhook/{id}" --> WebhookRoute
    WebhookRoute --> HandleWebhook
    HandleWebhook -- "Validates payload" --> PayloadSchema
    PayloadSchema --> WebhookCommands
    WebhookCommands -- "Dispatches 'sensor_registration'" --> SensorUpdate
    WebhookCommands -- "Dispatches 'location_updates'" --> LocationUpdate

    MobileClient -- "Invokes notify service" --> NotifyModule
    NotifyModule --> NotifyService
    NotifyService -- "Dispatches push payload" --> MobileClient
```

Sources: [homeassistant/.core_files.yaml:131](), [homeassistant/components/mobile_app/webhook.py:126-186](), [homeassistant/components/mobile_app/notify.py:10-27]()

---

# Page: Integration Framework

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

# Page: Integration Architecture and Lifecycle

# Integration Architecture and Integration Lifecycle

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [homeassistant/__main__.py](homeassistant/__main__.py)
- [homeassistant/components/homeassistant/system_health.py](homeassistant/components/homeassistant/system_health.py)
- [homeassistant/components/http/manifest.json](homeassistant/components/http/manifest.json)
- [homeassistant/components/http/request_context.py](homeassistant/components/http/request_context.py)
- [homeassistant/components/lyric/__init__.py](homeassistant/components/lyric/__init__.py)
- [homeassistant/components/lyric/api.py](homeassistant/components/lyric/api.py)
- [homeassistant/components/lyric/application_credentials.py](homeassistant/components/lyric/application_credentials.py)
- [homeassistant/components/lyric/binary_sensor.py](homeassistant/components/lyric/binary_sensor.py)
- [homeassistant/components/lyric/climate.py](homeassistant/components/lyric/climate.py)
- [homeassistant/components/lyric/config_flow.py](homeassistant/components/lyric/config_flow.py)
- [homeassistant/components/lyric/const.py](homeassistant/components/lyric/const.py)
- [homeassistant/components/lyric/coordinator.py](homeassistant/components/lyric/coordinator.py)
- [homeassistant/components/lyric/entity.py](homeassistant/components/lyric/entity.py)
- [homeassistant/components/lyric/icons.json](homeassistant/components/lyric/icons.json)
- [homeassistant/components/lyric/manifest.json](homeassistant/components/lyric/manifest.json)
- [homeassistant/components/lyric/select.py](homeassistant/components/lyric/select.py)
- [homeassistant/components/lyric/sensor.py](homeassistant/components/lyric/sensor.py)
- [homeassistant/components/lyric/services.py](homeassistant/components/lyric/services.py)
- [homeassistant/components/lyric/services.yaml](homeassistant/components/lyric/services.yaml)
- [homeassistant/components/lyric/strings.json](homeassistant/components/lyric/strings.json)
- [homeassistant/components/myq/__init__.py](homeassistant/components/myq/__init__.py)
- [homeassistant/components/myq/config_flow.py](homeassistant/components/myq/config_flow.py)
- [homeassistant/components/myq/manifest.json](homeassistant/components/myq/manifest.json)
- [homeassistant/components/myq/strings.json](homeassistant/components/myq/strings.json)
- [homeassistant/components/withings/__init__.py](homeassistant/components/withings/__init__.py)
- [homeassistant/components/withings/binary_sensor.py](homeassistant/components/withings/binary_sensor.py)
- [homeassistant/components/withings/calendar.py](homeassistant/components/withings/calendar.py)
- [homeassistant/components/withings/config_flow.py](homeassistant/components/withings/config_flow.py)
- [homeassistant/components/withings/const.py](homeassistant/components/withings/const.py)
- [homeassistant/components/withings/coordinator.py](homeassistant/components/withings/coordinator.py)
- [homeassistant/components/withings/diagnostics.py](homeassistant/components/withings/diagnostics.py)
- [homeassistant/components/withings/entity.py](homeassistant/components/withings/entity.py)
- [homeassistant/components/withings/icons.json](homeassistant/components/withings/icons.json)
- [homeassistant/components/withings/manifest.json](homeassistant/components/withings/manifest.json)
- [homeassistant/components/withings/sensor.py](homeassistant/components/withings/sensor.py)
- [homeassistant/components/withings/strings.json](homeassistant/components/withings/strings.json)
- [homeassistant/helpers/config_entry_oauth2_flow.py](homeassistant/helpers/config_entry_oauth2_flow.py)
- [homeassistant/helpers/debounce.py](homeassistant/helpers/debounce.py)
- [homeassistant/helpers/discovery.py](homeassistant/helpers/discovery.py)
- [homeassistant/helpers/dispatcher.py](homeassistant/helpers/dispatcher.py)
- [homeassistant/helpers/network.py](homeassistant/helpers/network.py)
- [homeassistant/helpers/system_info.py](homeassistant/helpers/system_info.py)
- [homeassistant/helpers/update_coordinator.py](homeassistant/helpers/update_coordinator.py)
- [homeassistant/requirements.py](homeassistant/requirements.py)
- [homeassistant/runner.py](homeassistant/runner.py)
- [homeassistant/strings.json](homeassistant/strings.json)
- [homeassistant/util/logging.py](homeassistant/util/logging.py)
- [homeassistant/util/package.py](homeassistant/util/package.py)
- [homeassistant/util/system_info.py](homeassistant/util/system_info.py)
- [script/hassfest/requirements.py](script/hassfest/requirements.py)
- [script/inspect_schemas.py](script/inspect_schemas.py)
- [script/scaffold/__main__.py](script/scaffold/__main__.py)
- [script/scaffold/docs.py](script/scaffold/docs.py)
- [script/scaffold/gather_info.py](script/scaffold/gather_info.py)
- [script/scaffold/generate.py](script/scaffold/generate.py)
- [script/scaffold/model.py](script/scaffold/model.py)
- [script/scaffold/templates/backup/integration/backup.py](script/scaffold/templates/backup/integration/backup.py)
- [script/scaffold/templates/backup/tests/test_backup.py](script/scaffold/templates/backup/tests/test_backup.py)
- [script/scaffold/templates/config_flow/integration/__init__.py](script/scaffold/templates/config_flow/integration/__init__.py)
- [script/scaffold/templates/config_flow/integration/config_flow.py](script/scaffold/templates/config_flow/integration/config_flow.py)
- [script/scaffold/templates/config_flow/tests/conftest.py](script/scaffold/templates/config_flow/tests/conftest.py)
- [script/scaffold/templates/config_flow/tests/test_config_flow.py](script/scaffold/templates/config_flow/tests/test_config_flow.py)
- [script/scaffold/templates/config_flow_discovery/integration/__init__.py](script/scaffold/templates/config_flow_discovery/integration/__init__.py)
- [script/scaffold/templates/config_flow_discovery/integration/config_flow.py](script/scaffold/templates/config_flow_discovery/integration/config_flow.py)
- [script/scaffold/templates/config_flow_helper/integration/__init__.py](script/scaffold/templates/config_flow_helper/integration/__init__.py)
- [script/scaffold/templates/config_flow_helper/integration/const.py](script/scaffold/templates/config_flow_helper/integration/const.py)
- [script/scaffold/templates/config_flow_helper/integration/sensor.py](script/scaffold/templates/config_flow_helper/integration/sensor.py)
- [script/scaffold/templates/config_flow_helper/tests/conftest.py](script/scaffold/templates/config_flow_helper/tests/conftest.py)
- [script/scaffold/templates/config_flow_helper/tests/test_config_flow.py](script/scaffold/templates/config_flow_helper/tests/test_config_flow.py)
- [script/scaffold/templates/config_flow_helper/tests/test_init.py](script/scaffold/templates/config_flow_helper/tests/test_init.py)
- [script/scaffold/templates/config_flow_oauth2/integration/__init__.py](script/scaffold/templates/config_flow_oauth2/integration/__init__.py)
- [script/scaffold/templates/config_flow_oauth2/integration/api.py](script/scaffold/templates/config_flow_oauth2/integration/api.py)
- [script/scaffold/templates/config_flow_oauth2/integration/application_credentials.py](script/scaffold/templates/config_flow_oauth2/integration/application_credentials.py)
- [script/scaffold/templates/config_flow_oauth2/integration/config_flow.py](script/scaffold/templates/config_flow_oauth2/integration/config_flow.py)
- [script/scaffold/templates/config_flow_oauth2/tests/test_config_flow.py](script/scaffold/templates/config_flow_oauth2/tests/test_config_flow.py)
- [script/scaffold/templates/device_action/tests/test_device_action.py](script/scaffold/templates/device_action/tests/test_device_action.py)
- [script/scaffold/templates/device_condition/tests/test_device_condition.py](script/scaffold/templates/device_condition/tests/test_device_condition.py)
- [script/scaffold/templates/device_trigger/tests/test_device_trigger.py](script/scaffold/templates/device_trigger/tests/test_device_trigger.py)
- [script/scaffold/templates/integration/integration/__init__.py](script/scaffold/templates/integration/integration/__init__.py)
- [script/scaffold/templates/integration/integration/manifest.json](script/scaffold/templates/integration/integration/manifest.json)
- [script/scaffold/templates/integration/integration/quality_scale.yaml](script/scaffold/templates/integration/integration/quality_scale.yaml)
- [script/scaffold/templates/reproduce_state/integration/reproduce_state.py](script/scaffold/templates/reproduce_state/integration/reproduce_state.py)
- [script/scaffold/templates/reproduce_state/tests/test_reproduce_state.py](script/scaffold/templates/reproduce_state/tests/test_reproduce_state.py)
- [script/util.py](script/util.py)
- [tests/components/lyric/__init__.py](tests/components/lyric/__init__.py)
- [tests/components/lyric/conftest.py](tests/components/lyric/conftest.py)
- [tests/components/lyric/fixtures/locations.json](tests/components/lyric/fixtures/locations.json)
- [tests/components/lyric/fixtures/priority.json](tests/components/lyric/fixtures/priority.json)
- [tests/components/lyric/fixtures/thermostat.json](tests/components/lyric/fixtures/thermostat.json)
- [tests/components/lyric/fixtures/thermostat_lcc.json](tests/components/lyric/fixtures/thermostat_lcc.json)
- [tests/components/lyric/fixtures/thermostat_tcc.json](tests/components/lyric/fixtures/thermostat_tcc.json)
- [tests/components/lyric/snapshots/test_binary_sensor.ambr](tests/components/lyric/snapshots/test_binary_sensor.ambr)
- [tests/components/lyric/snapshots/test_climate.ambr](tests/components/lyric/snapshots/test_climate.ambr)
- [tests/components/lyric/snapshots/test_sensor.ambr](tests/components/lyric/snapshots/test_sensor.ambr)
- [tests/components/lyric/test_binary_sensor.py](tests/components/lyric/test_binary_sensor.py)
- [tests/components/lyric/test_climate.py](tests/components/lyric/test_climate.py)
- [tests/components/lyric/test_config_flow.py](tests/components/lyric/test_config_flow.py)
- [tests/components/lyric/test_init.py](tests/components/lyric/test_init.py)
- [tests/components/lyric/test_select.py](tests/components/lyric/test_select.py)
- [tests/components/lyric/test_sensor.py](tests/components/lyric/test_sensor.py)
- [tests/components/mobile_app/test_device_action.py](tests/components/mobile_app/test_device_action.py)
- [tests/components/myq/test_init.py](tests/components/myq/test_init.py)
- [tests/components/stt/test_legacy.py](tests/components/stt/test_legacy.py)
- [tests/components/withings/__init__.py](tests/components/withings/__init__.py)
- [tests/components/withings/conftest.py](tests/components/withings/conftest.py)
- [tests/components/withings/fixtures/devices.json](tests/components/withings/fixtures/devices.json)
- [tests/components/withings/fixtures/measurements.json](tests/components/withings/fixtures/measurements.json)
- [tests/components/withings/fixtures/measurements_1.json](tests/components/withings/fixtures/measurements_1.json)
- [tests/components/withings/fixtures/measurements_bmr.json](tests/components/withings/fixtures/measurements_bmr.json)
- [tests/components/withings/fixtures/notifications.json](tests/components/withings/fixtures/notifications.json)
- [tests/components/withings/fixtures/sleep_summaries.json](tests/components/withings/fixtures/sleep_summaries.json)
- [tests/components/withings/snapshots/test_diagnostics.ambr](tests/components/withings/snapshots/test_diagnostics.ambr)
- [tests/components/withings/snapshots/test_sensor.ambr](tests/components/withings/snapshots/test_sensor.ambr)
- [tests/components/withings/test_binary_sensor.py](tests/components/withings/test_binary_sensor.py)
- [tests/components/withings/test_config_flow.py](tests/components/withings/test_config_flow.py)
- [tests/components/withings/test_diagnostics.py](tests/components/withings/test_diagnostics.py)
- [tests/components/withings/test_init.py](tests/components/withings/test_init.py)
- [tests/components/withings/test_sensor.py](tests/components/withings/test_sensor.py)
- [tests/helpers/test_config_entry_oauth2_flow.py](tests/helpers/test_config_entry_oauth2_flow.py)
- [tests/helpers/test_debounce.py](tests/helpers/test_debounce.py)
- [tests/helpers/test_dispatcher.py](tests/helpers/test_dispatcher.py)
- [tests/helpers/test_network.py](tests/helpers/test_network.py)
- [tests/helpers/test_system_info.py](tests/helpers/test_system_info.py)
- [tests/helpers/test_update_coordinator.py](tests/helpers/test_update_coordinator.py)
- [tests/test_circular_imports.py](tests/test_circular_imports.py)
- [tests/test_main.py](tests/test_main.py)
- [tests/test_requirements.py](tests/test_requirements.py)
- [tests/test_runner.py](tests/test_runner.py)
- [tests/util/test_logging.py](tests/util/test_logging.py)
- [tests/util/test_package.py](tests/util/test_package.py)
- [tests/util/test_system_info.py](tests/util/test_system_info.py)

</details>



In Home Assistant, an **Integration** is a self-contained package that provides logic to connect to a specific device, service, or software platform. The architecture is designed to be modular, ensuring that core components remain completely decoupled from the specific implementation details of thousands of third-party APIs.

---

## 1. Integration Structure and Manifest

Every integration resides in its own directory under `homeassistant/components/` [homeassistant/loader.py:147](). The identity, metadata, and dependencies of an integration are defined by its mandatory `manifest.json` file.

### manifest.json
The manifest is a parsed JSON file utilized by the integration loader to manage discovery, dependencies, and requirements. Key fields include:
*   `domain`: The unique identifier string for the integration (e.g., `withings`, `lyric`, `myq`) [homeassistant/components/withings/manifest.json:2-2]()
*   `name`: Human-readable name of the integration [homeassistant/components/withings/manifest.json:3-3]()
*   `dependencies`: Other integration domains that must be set up prior to this integration [homeassistant/components/withings/manifest.json:9-9]()
*   `requirements`: External Python packages required by the integration, pinned or version-bounded, installed via pip [homeassistant/components/withings/manifest.json:22-22]()
*   `config_flow`: A boolean indicating if the integration supports UI-based configuration flows [homeassistant/components/withings/manifest.json:7-7]()
*   `iot_class`: Defines the communication pattern (e.g., `cloud_push`, `cloud_polling`, `local_push`) [homeassistant/components/withings/manifest.json:20-20]()

**Sources:** [homeassistant/loader.py:147](), [homeassistant/components/withings/manifest.json:1-23]()

---

## 2. Onboarding with ConfigFlow

The `ConfigFlow` mechanism handles user interactions, credential collection, and automated discovery onboarding. It decouples the UI wizard steps from the runtime initialization logic.

### Flow Lifecycle
1.  **Discovery or Initiation**: Triggered either via user action in the frontend UI or automatically via background discovery services (Zeroconf, SSDP, Bluetooth) [homeassistant/config_entries.py:106-120]().
2.  **Flow Steps**: A sequence of asynchronous methods (starting with `async_step_user`) that return flow results like `self.async_show_form` or `self.async_external_step` [homeassistant/data_entry_flow.py:34-40]().
3.  **Entry Creation**: Upon successful completion, the flow invokes `self.async_create_entry`, which persists a `ConfigEntry` instance into Home Assistant's secure storage layer (`.storage/core.config_entries`) [homeassistant/config_entries.py:135-137]().

### Flow Implementation Mapping

```mermaid
graph TD
    subcode["Code Entity Space"]
    CF["config_entries.ConfigFlow"]
    DF["data_entry_flow.FlowResult"]
    SU["async_step_user"]
    CE["async_create_entry"]
    
    CF --> SU
    SU --> DF
    DF --> CE
```

| Code Entity | Role in Codebase |
| :--- | :--- |
| `ConfigFlow` | Base class defining setup wizard workflows [homeassistant/config_entries.py:135]() |
| `FlowResult` | TypedDict representing step outcomes (form input, abort, or creation) [homeassistant/data_entry_flow.py:49]() |
| `async_step_reauth` | Standardized flow step handling expired or invalid credentials [tests/test_config_entries.py:94]() |

**Sources:** [homeassistant/config_entries.py:1-133](), [homeassistant/data_entry_flow.py:1-50](), [tests/test_config_entries.py:94]()

---

## 3. Setup and Platform Forwarding

Once a `ConfigEntry` is created and stored, the system transitions into the runtime loading phase.

### The Setup Pipeline
1.  **`async_setup`**: Optional module-level method used for global setup tasks, such as registering global services [homeassistant/setup.py:150-170]().
2.  **`async_setup_entry`**: The primary entry point for config-entry-based integrations. It initializes API clients, configures data update coordinators, and stores runtime data models on `entry.runtime_data` [homeassistant/components/withings/__init__.py:102-154]().
3.  **Platform Forwarding**: The integration delegates entity creation to specific sub-domains (e.g., `Platform.SENSOR`, `Platform.CLIMATE`) by calling `hass.config_entries.async_forward_entry_setups` [homeassistant/helpers/entity_platform.py:176-181](), [homeassistant/components/withings/__init__.py:65-65]().

### Integration Lifecycle Diagram

```mermaid
sequenceDiagram
    participant LS as "loader.py"
    participant CE as "config_entries.py"
    participant INT as "__init__.py"
    participant PL as "sensor.py"
    participant HA as "core.py"

    LS->>CE: "async_setup_entry(entry)"
    CE->>INT: "async_setup_entry(hass, entry)"
    Note over INT: "Initialize API Client & OAuth2Session"
    INT->>CE: "async_forward_entry_setups(entry, PLATFORMS)"
    CE->>PL: "async_setup_entry(hass, entry, async_add_entities)"
    PL->>PL: "Instantiate SensorEntity objects"
    PL->>HA: "async_add_entities([Entity1, ...])"
```

**Sources:** [homeassistant/config_entries.py:147-166](), [homeassistant/components/withings/__init__.py:102-154](), [homeassistant/helpers/entity_platform.py:176-181]()

---

## 4. DataUpdateCoordinator Pattern

To prevent redundant network requests and thundering herds when multiple entities rely on the same device or API endpoint, Home Assistant provides the `DataUpdateCoordinator` pattern [homeassistant/helpers/update_coordinator.py:72-119]().

### Key Mechanisms
*   **`_async_update_data`**: A developer-implemented method responsible for fetching raw data from the upstream API client.
*   **Listener Management**: Entities register via `async_add_listener()`. When a scheduled or requested update completes, the coordinator notifies all attached listeners to refresh their states [homeassistant/helpers/update_coordinator.py:176-189]().
*   **Debouncing**: Built-in debouncer configuration using `Debouncer` to throttle rapid user-initiated refresh requests [homeassistant/helpers/update_coordinator.py:142-153]().
*   **Exception Handling**: Encapsulates errors via `UpdateFailed`, `ConfigEntryAuthFailed`, and `ConfigEntryNotReady` to trigger appropriate retry policies or re-authentication flows [homeassistant/helpers/update_coordinator.py:48-60]().

**Sources:** [homeassistant/helpers/update_coordinator.py:1-189](), [tests/helpers/test_update_coordinator.py:67-133]()

---

## 5. OAuth2 and Authentication Helpers

For integrations requiring OAuth2 authorization, the `config_entry_oauth2_flow` module provides robust helpers to manage tokens, redirects, and session state.

### Key Classes
*   **`AbstractOAuth2Implementation`**: Base abstract class defining token retrieval, refresh interfaces, and authorization URL generation [homeassistant/helpers/config_entry_oauth2_flow.py:118-193]().
*   **`LocalOAuth2Implementation`**: Standard implementation using locally provided client ID and client secret configuration parameters [homeassistant/helpers/config_entry_oauth2_flow.py:196-200]().
*   **`OAuth2Session`**: Helper utility that wraps a `ConfigEntry` and an implementation to automatically ensure access tokens remain valid during runtime operations [homeassistant/components/withings/__init__.py:116-123]().

**Sources:** [homeassistant/helpers/config_entry_oauth2_flow.py:1-200](), [homeassistant/components/withings/__init__.py:115-128]()

---

## 6. Development Lifecycle, Quality Scale, and Scaffolding

Home Assistant provides standard tooling under `script/scaffold` and `script/hassfest` to generate and validate integrations.

### Scaffold Tooling and Validation Workflow

```mermaid
graph TD
    subcode["Code Entity Space"]
    GEN["script/scaffold/generate.py"] --> TPL["Scaffold Templates"]
    TPL --> MAN["manifest.json"]
    TPL --> CF["config_flow.py"]
    TPL --> SEN["sensor.py"]
    
    HASSFEST["script/hassfest/requirements.py"] --> VAL["Validation Suite"]
    VAL --> MANVALID["Manifest Validation"]
    VAL --> REQVALID["Requirement Verification"]
```

### Key Development Scripts & Files
*   **`script/scaffold`**: Generates integration boilerplate, ensuring correct folder layout, strings, config flow templates, and test stubs.
*   **`hassfest` validation suite**: Validates all manifests, translations, icon files, and requirements against core guidelines (`script/hassfest/requirements.py`) [script/hassfest/requirements.py:1-25]().
*   **`quality_scale.yaml`**: Defines tiers (Bronze, Silver, Gold, Platinum) evaluating integration maturity, error handling, test coverage, and documentation standards.

**Sources:** [script/hassfest/requirements.py:1-25]()

---

# Page: Discovery and Communication Protocols

# Discovery and Communication Protocols

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [homeassistant/components/air_quality/manifest.json](homeassistant/components/air_quality/manifest.json)
- [homeassistant/components/bluetooth/__init__.py](homeassistant/components/bluetooth/__init__.py)
- [homeassistant/components/bluetooth/active_update_coordinator.py](homeassistant/components/bluetooth/active_update_coordinator.py)
- [homeassistant/components/bluetooth/active_update_processor.py](homeassistant/components/bluetooth/active_update_processor.py)
- [homeassistant/components/bluetooth/api.py](homeassistant/components/bluetooth/api.py)
- [homeassistant/components/bluetooth/config_flow.py](homeassistant/components/bluetooth/config_flow.py)
- [homeassistant/components/bluetooth/const.py](homeassistant/components/bluetooth/const.py)
- [homeassistant/components/bluetooth/manager.py](homeassistant/components/bluetooth/manager.py)
- [homeassistant/components/bluetooth/match.py](homeassistant/components/bluetooth/match.py)
- [homeassistant/components/bluetooth/models.py](homeassistant/components/bluetooth/models.py)
- [homeassistant/components/bluetooth/passive_update_coordinator.py](homeassistant/components/bluetooth/passive_update_coordinator.py)
- [homeassistant/components/bluetooth/passive_update_processor.py](homeassistant/components/bluetooth/passive_update_processor.py)
- [homeassistant/components/bluetooth/strings.json](homeassistant/components/bluetooth/strings.json)
- [homeassistant/components/bluetooth/update_coordinator.py](homeassistant/components/bluetooth/update_coordinator.py)
- [homeassistant/components/bluetooth/util.py](homeassistant/components/bluetooth/util.py)
- [homeassistant/components/calendar/manifest.json](homeassistant/components/calendar/manifest.json)
- [homeassistant/components/dhcp/__init__.py](homeassistant/components/dhcp/__init__.py)
- [homeassistant/components/dhcp/const.py](homeassistant/components/dhcp/const.py)
- [homeassistant/components/dhcp/helpers.py](homeassistant/components/dhcp/helpers.py)
- [homeassistant/components/dhcp/manifest.json](homeassistant/components/dhcp/manifest.json)
- [homeassistant/components/dhcp/models.py](homeassistant/components/dhcp/models.py)
- [homeassistant/components/dhcp/websocket_api.py](homeassistant/components/dhcp/websocket_api.py)
- [homeassistant/components/dlna_dmr/manifest.json](homeassistant/components/dlna_dmr/manifest.json)
- [homeassistant/components/dlna_dms/manifest.json](homeassistant/components/dlna_dms/manifest.json)
- [homeassistant/components/esphome/bluetooth.py](homeassistant/components/esphome/bluetooth.py)
- [homeassistant/components/fan/services.yaml](homeassistant/components/fan/services.yaml)
- [homeassistant/components/file_upload/__init__.py](homeassistant/components/file_upload/__init__.py)
- [homeassistant/components/file_upload/manifest.json](homeassistant/components/file_upload/manifest.json)
- [homeassistant/components/flux_led/__init__.py](homeassistant/components/flux_led/__init__.py)
- [homeassistant/components/flux_led/button.py](homeassistant/components/flux_led/button.py)
- [homeassistant/components/flux_led/config_flow.py](homeassistant/components/flux_led/config_flow.py)
- [homeassistant/components/flux_led/const.py](homeassistant/components/flux_led/const.py)
- [homeassistant/components/flux_led/coordinator.py](homeassistant/components/flux_led/coordinator.py)
- [homeassistant/components/flux_led/discovery.py](homeassistant/components/flux_led/discovery.py)
- [homeassistant/components/flux_led/entity.py](homeassistant/components/flux_led/entity.py)
- [homeassistant/components/flux_led/light.py](homeassistant/components/flux_led/light.py)
- [homeassistant/components/flux_led/manifest.json](homeassistant/components/flux_led/manifest.json)
- [homeassistant/components/flux_led/number.py](homeassistant/components/flux_led/number.py)
- [homeassistant/components/flux_led/select.py](homeassistant/components/flux_led/select.py)
- [homeassistant/components/flux_led/sensor.py](homeassistant/components/flux_led/sensor.py)
- [homeassistant/components/flux_led/switch.py](homeassistant/components/flux_led/switch.py)
- [homeassistant/components/flux_led/util.py](homeassistant/components/flux_led/util.py)
- [homeassistant/components/geo_location/manifest.json](homeassistant/components/geo_location/manifest.json)
- [homeassistant/components/http/__init__.py](homeassistant/components/http/__init__.py)
- [homeassistant/components/http/auth.py](homeassistant/components/http/auth.py)
- [homeassistant/components/http/auth_util.py](homeassistant/components/http/auth_util.py)
- [homeassistant/components/http/ban.py](homeassistant/components/http/ban.py)
- [homeassistant/components/http/config.py](homeassistant/components/http/config.py)
- [homeassistant/components/http/const.py](homeassistant/components/http/const.py)
- [homeassistant/components/http/repairs.py](homeassistant/components/http/repairs.py)
- [homeassistant/components/http/server.py](homeassistant/components/http/server.py)
- [homeassistant/components/http/strings.json](homeassistant/components/http/strings.json)
- [homeassistant/components/http/websocket_api.py](homeassistant/components/http/websocket_api.py)
- [homeassistant/components/image_processing/manifest.json](homeassistant/components/image_processing/manifest.json)
- [homeassistant/components/logbook/manifest.json](homeassistant/components/logbook/manifest.json)
- [homeassistant/components/logbook/services.yaml](homeassistant/components/logbook/services.yaml)
- [homeassistant/components/logbook/strings.json](homeassistant/components/logbook/strings.json)
- [homeassistant/components/logger/services.yaml](homeassistant/components/logger/services.yaml)
- [homeassistant/components/logger/strings.json](homeassistant/components/logger/strings.json)
- [homeassistant/components/media_source/manifest.json](homeassistant/components/media_source/manifest.json)
- [homeassistant/components/my/manifest.json](homeassistant/components/my/manifest.json)
- [homeassistant/components/ruuvi_gateway/bluetooth.py](homeassistant/components/ruuvi_gateway/bluetooth.py)
- [homeassistant/components/ruuvi_gateway/const.py](homeassistant/components/ruuvi_gateway/const.py)
- [homeassistant/components/ruuvi_gateway/models.py](homeassistant/components/ruuvi_gateway/models.py)
- [homeassistant/components/samsungtv/manifest.json](homeassistant/components/samsungtv/manifest.json)
- [homeassistant/components/samsungtv/quality_scale.yaml](homeassistant/components/samsungtv/quality_scale.yaml)
- [homeassistant/components/shelly/bluetooth/__init__.py](homeassistant/components/shelly/bluetooth/__init__.py)
- [homeassistant/components/ssdp/__init__.py](homeassistant/components/ssdp/__init__.py)
- [homeassistant/components/ssdp/manifest.json](homeassistant/components/ssdp/manifest.json)
- [homeassistant/components/switchbot/__init__.py](homeassistant/components/switchbot/__init__.py)
- [homeassistant/components/switchbot/binary_sensor.py](homeassistant/components/switchbot/binary_sensor.py)
- [homeassistant/components/switchbot/button.py](homeassistant/components/switchbot/button.py)
- [homeassistant/components/switchbot/config_flow.py](homeassistant/components/switchbot/config_flow.py)
- [homeassistant/components/switchbot/const.py](homeassistant/components/switchbot/const.py)
- [homeassistant/components/switchbot/cover.py](homeassistant/components/switchbot/cover.py)
- [homeassistant/components/switchbot/humidifier.py](homeassistant/components/switchbot/humidifier.py)
- [homeassistant/components/switchbot/icons.json](homeassistant/components/switchbot/icons.json)
- [homeassistant/components/switchbot/light.py](homeassistant/components/switchbot/light.py)
- [homeassistant/components/switchbot/lock.py](homeassistant/components/switchbot/lock.py)
- [homeassistant/components/switchbot/manifest.json](homeassistant/components/switchbot/manifest.json)
- [homeassistant/components/switchbot/number.py](homeassistant/components/switchbot/number.py)
- [homeassistant/components/switchbot/quality_scale.yaml](homeassistant/components/switchbot/quality_scale.yaml)
- [homeassistant/components/switchbot/select.py](homeassistant/components/switchbot/select.py)
- [homeassistant/components/switchbot/sensor.py](homeassistant/components/switchbot/sensor.py)
- [homeassistant/components/switchbot/strings.json](homeassistant/components/switchbot/strings.json)
- [homeassistant/components/switchbot/switch.py](homeassistant/components/switchbot/switch.py)
- [homeassistant/components/system_log/services.yaml](homeassistant/components/system_log/services.yaml)
- [homeassistant/components/system_log/strings.json](homeassistant/components/system_log/strings.json)
- [homeassistant/components/tplink/manifest.json](homeassistant/components/tplink/manifest.json)
- [homeassistant/components/upnp/manifest.json](homeassistant/components/upnp/manifest.json)
- [homeassistant/components/water_heater/manifest.json](homeassistant/components/water_heater/manifest.json)
- [homeassistant/components/websocket_api/__init__.py](homeassistant/components/websocket_api/__init__.py)
- [homeassistant/components/websocket_api/auth.py](homeassistant/components/websocket_api/auth.py)
- [homeassistant/components/websocket_api/automation.py](homeassistant/components/websocket_api/automation.py)
- [homeassistant/components/websocket_api/commands.py](homeassistant/components/websocket_api/commands.py)
- [homeassistant/components/websocket_api/connection.py](homeassistant/components/websocket_api/connection.py)
- [homeassistant/components/websocket_api/const.py](homeassistant/components/websocket_api/const.py)
- [homeassistant/components/websocket_api/decorators.py](homeassistant/components/websocket_api/decorators.py)
- [homeassistant/components/websocket_api/http.py](homeassistant/components/websocket_api/http.py)
- [homeassistant/components/websocket_api/messages.py](homeassistant/components/websocket_api/messages.py)
- [homeassistant/components/yeelight/__init__.py](homeassistant/components/yeelight/__init__.py)
- [homeassistant/components/yeelight/binary_sensor.py](homeassistant/components/yeelight/binary_sensor.py)
- [homeassistant/components/yeelight/config_flow.py](homeassistant/components/yeelight/config_flow.py)
- [homeassistant/components/yeelight/const.py](homeassistant/components/yeelight/const.py)
- [homeassistant/components/yeelight/device.py](homeassistant/components/yeelight/device.py)
- [homeassistant/components/yeelight/entity.py](homeassistant/components/yeelight/entity.py)
- [homeassistant/components/yeelight/light.py](homeassistant/components/yeelight/light.py)
- [homeassistant/components/yeelight/manifest.json](homeassistant/components/yeelight/manifest.json)
- [homeassistant/components/yeelight/scanner.py](homeassistant/components/yeelight/scanner.py)
- [homeassistant/components/yeelight/strings.json](homeassistant/components/yeelight/strings.json)
- [homeassistant/components/zeroconf/__init__.py](homeassistant/components/zeroconf/__init__.py)
- [homeassistant/components/zeroconf/manifest.json](homeassistant/components/zeroconf/manifest.json)
- [homeassistant/generated/dhcp.py](homeassistant/generated/dhcp.py)
- [homeassistant/generated/ssdp.py](homeassistant/generated/ssdp.py)
- [homeassistant/helpers/event.py](homeassistant/helpers/event.py)
- [homeassistant/helpers/template/extensions/datetime.py](homeassistant/helpers/template/extensions/datetime.py)
- [homeassistant/util/dt.py](homeassistant/util/dt.py)
- [tests/components/bluetooth/conftest.py](tests/components/bluetooth/conftest.py)
- [tests/components/bluetooth/test_active_update_coordinator.py](tests/components/bluetooth/test_active_update_coordinator.py)
- [tests/components/bluetooth/test_active_update_processor.py](tests/components/bluetooth/test_active_update_processor.py)
- [tests/components/bluetooth/test_advertisement_tracker.py](tests/components/bluetooth/test_advertisement_tracker.py)
- [tests/components/bluetooth/test_api.py](tests/components/bluetooth/test_api.py)
- [tests/components/bluetooth/test_base_scanner.py](tests/components/bluetooth/test_base_scanner.py)
- [tests/components/bluetooth/test_config_flow.py](tests/components/bluetooth/test_config_flow.py)
- [tests/components/bluetooth/test_diagnostics.py](tests/components/bluetooth/test_diagnostics.py)
- [tests/components/bluetooth/test_init.py](tests/components/bluetooth/test_init.py)
- [tests/components/bluetooth/test_manager.py](tests/components/bluetooth/test_manager.py)
- [tests/components/bluetooth/test_models.py](tests/components/bluetooth/test_models.py)
- [tests/components/bluetooth/test_passive_update_coordinator.py](tests/components/bluetooth/test_passive_update_coordinator.py)
- [tests/components/bluetooth/test_passive_update_processor.py](tests/components/bluetooth/test_passive_update_processor.py)
- [tests/components/bluetooth/test_wrappers.py](tests/components/bluetooth/test_wrappers.py)
- [tests/components/dhcp/test_init.py](tests/components/dhcp/test_init.py)
- [tests/components/dhcp/test_websocket_api.py](tests/components/dhcp/test_websocket_api.py)
- [tests/components/esphome/test_bluetooth.py](tests/components/esphome/test_bluetooth.py)
- [tests/components/file_upload/conftest.py](tests/components/file_upload/conftest.py)
- [tests/components/file_upload/test_init.py](tests/components/file_upload/test_init.py)
- [tests/components/flux_led/__init__.py](tests/components/flux_led/__init__.py)
- [tests/components/flux_led/test_config_flow.py](tests/components/flux_led/test_config_flow.py)
- [tests/components/flux_led/test_init.py](tests/components/flux_led/test_init.py)
- [tests/components/flux_led/test_light.py](tests/components/flux_led/test_light.py)
- [tests/components/flux_led/test_number.py](tests/components/flux_led/test_number.py)
- [tests/components/flux_led/test_select.py](tests/components/flux_led/test_select.py)
- [tests/components/flux_led/test_switch.py](tests/components/flux_led/test_switch.py)
- [tests/components/http/test_auth.py](tests/components/http/test_auth.py)
- [tests/components/http/test_ban.py](tests/components/http/test_ban.py)
- [tests/components/http/test_init.py](tests/components/http/test_init.py)
- [tests/components/ssdp/test_init.py](tests/components/ssdp/test_init.py)
- [tests/components/switchbot/__init__.py](tests/components/switchbot/__init__.py)
- [tests/components/switchbot/conftest.py](tests/components/switchbot/conftest.py)
- [tests/components/switchbot/test_button.py](tests/components/switchbot/test_button.py)
- [tests/components/switchbot/test_config_flow.py](tests/components/switchbot/test_config_flow.py)
- [tests/components/switchbot/test_cover.py](tests/components/switchbot/test_cover.py)
- [tests/components/switchbot/test_humidifier.py](tests/components/switchbot/test_humidifier.py)
- [tests/components/switchbot/test_init.py](tests/components/switchbot/test_init.py)
- [tests/components/switchbot/test_light.py](tests/components/switchbot/test_light.py)
- [tests/components/switchbot/test_lock.py](tests/components/switchbot/test_lock.py)
- [tests/components/switchbot/test_number.py](tests/components/switchbot/test_number.py)
- [tests/components/switchbot/test_select.py](tests/components/switchbot/test_select.py)
- [tests/components/switchbot/test_sensor.py](tests/components/switchbot/test_sensor.py)
- [tests/components/switchbot/test_switch.py](tests/components/switchbot/test_switch.py)
- [tests/components/websocket_api/test_auth.py](tests/components/websocket_api/test_auth.py)
- [tests/components/websocket_api/test_commands.py](tests/components/websocket_api/test_commands.py)
- [tests/components/websocket_api/test_connection.py](tests/components/websocket_api/test_connection.py)
- [tests/components/websocket_api/test_decorators.py](tests/components/websocket_api/test_decorators.py)
- [tests/components/websocket_api/test_http.py](tests/components/websocket_api/test_http.py)
- [tests/components/websocket_api/test_init.py](tests/components/websocket_api/test_init.py)
- [tests/components/websocket_api/test_messages.py](tests/components/websocket_api/test_messages.py)
- [tests/components/yeelight/__init__.py](tests/components/yeelight/__init__.py)
- [tests/components/yeelight/test_binary_sensor.py](tests/components/yeelight/test_binary_sensor.py)
- [tests/components/yeelight/test_config_flow.py](tests/components/yeelight/test_config_flow.py)
- [tests/components/yeelight/test_init.py](tests/components/yeelight/test_init.py)
- [tests/components/yeelight/test_light.py](tests/components/yeelight/test_light.py)
- [tests/components/zeroconf/test_init.py](tests/components/zeroconf/test_init.py)
- [tests/helpers/template/extensions/test_datetime.py](tests/helpers/template/extensions/test_datetime.py)
- [tests/helpers/test_event.py](tests/helpers/test_event.py)
- [tests/scripts/test_check_config.py](tests/scripts/test_check_config.py)
- [tests/util/test_dt.py](tests/util/test_dt.py)

</details>



This document explains Home Assistant's automated device discovery mechanisms and the communication protocols used by integrations to interact with hardware. It covers the lifecycle of discovery data from physical network packets to generated registry files and the HTTP component's security infrastructure.

## Discovery System Overview

Home Assistant implements multiple discovery protocols to automatically detect and integrate compatible devices. The system consists of several specialized discovery components working in parallel to monitor the network, USB bus, and Bluetooth radio.

### Core Discovery Architecture

```mermaid
graph TB
    subgraph "Discovery Sources"
        ZC["Zeroconf/mDNS<br/>_tcp._local services"]
        SSDP["SSDP/UPnP<br/>Network announcements"]
        DHCP["DHCP Discovery<br/>MAC/Hostname matching"]
        USB["USB Devices<br/>VID/PID matching"]
        BT["Bluetooth/BLE<br/>Adv Data matching"]
    end
    
    subgraph "Discovery Processing"
        MATCHER["Integration Matchers<br/>Generated rules in generated/*.py"]
        FLOW_MGR["Discovery Flow Manager<br/>discovery_flow.py"]
    end
    
    subgraph "Integration Onboarding"
        CONFIG_FLOW["Config Flow<br/>async_step_discovery_type"]
        ENTRY["Config Entry<br/>config_entries.py"]
    end
    
    ZC --> MATCHER
    SSDP --> MATCHER
    DHCP --> MATCHER
    USB --> MATCHER
    BT --> MATCHER
    
    MATCHER --> FLOW_MGR
    FLOW_MGR --> CONFIG_FLOW
    CONFIG_FLOW --> ENTRY
```

Sources: [homeassistant/components/bluetooth/__init__.py:153-161](), [homeassistant/components/zeroconf/__init__.py:161-180]()

## Discovery Protocols

### Bluetooth and BLE Discovery
The Bluetooth integration manages local adapters and remote scanners. It uses a centralized `HomeAssistantBluetoothManager` to process advertisement data and trigger integration discovery flows.

*   **Scanner Management**: Supports local `HaScanner` and remote scanners [homeassistant/components/bluetooth/__init__.py:27-38](). The Bluetooth component coordinates scanner registration and adapter setup via adapter discovery tasks [homeassistant/components/bluetooth/__init__.py:153-161]().
*   **Advertisement Processing**: Integrations declare matching rules in their `manifest.json` files (e.g., `switchbot` specifying service UUIDs and manufacturer IDs) [homeassistant/components/switchbot/manifest.json:1-29]().
*   **USB Triggering**: The system monitors USB events to trigger Bluetooth adapter discovery, as many adapters appear as USB devices [homeassistant/components/bluetooth/__init__.py:41](), [homeassistant/components/bluetooth/__init__.py:185-199]().

Sources: [homeassistant/components/bluetooth/__init__.py:27-41](), [homeassistant/components/bluetooth/__init__.py:153-199](), [homeassistant/components/switchbot/manifest.json:1-29]()

### Zeroconf / mDNS Discovery
The Zeroconf component exposes Home Assistant and listens for local service advertisements using the `zeroconf` library package.

*   **Instance Management**: The shared instance is managed via `async_get_instance` and `_async_get_zc_args`, configuring IP versions (IPv4/IPv6 dual stack or single stack) and active adapters [homeassistant/components/zeroconf/__init__.py:74-158]().
*   **Component Setup**: `async_setup` initializes `ZeroconfDiscovery`, loads Zeroconf types and HomeKit model lookups, and registers Home Assistant on startup [homeassistant/components/zeroconf/__init__.py:161-196]().
*   **Manifest Declaration**: Integrations specify their dependencies and requirements in `manifest.json` [homeassistant/components/zeroconf/manifest.json:1-12]().

Sources: [homeassistant/components/zeroconf/manifest.json:1-12](), [homeassistant/components/zeroconf/__init__.py:74-196]()

### DHCP Discovery
The DHCP component listens for DHCP requests on the network to identify devices by their MAC address OUI or Hostname patterns.

*   **Manifest & Match Rules**: Integrations like `flux_led` and `tplink` define their DHCP matching parameters directly within their `manifest.json` files, including hostname regexes and MAC address prefixes [homeassistant/components/flux_led/manifest.json:9-54](), [homeassistant/components/tplink/manifest.json:13-305]().
*   **Generated Rules**: These rules are compiled into `homeassistant/generated/dhcp.py` for high-performance lookup [homeassistant/generated/dhcp.py:8-13]().

Sources: [homeassistant/components/flux_led/manifest.json:9-54](), [homeassistant/components/tplink/manifest.json:13-305](), [homeassistant/generated/dhcp.py:8-13]()

## Generated Registry Files

To ensure high performance, discovery rules are pre-compiled into Python files located in `homeassistant/generated/`. These are generated by the `hassfest` tool from integration `manifest.json` files.

| File | Purpose | Key Data Structure |
|------|---------|-------------------|
| `bluetooth.py` | BLE Advertisement matching | `BLUETOOTH: list[dict]` |
| `zeroconf.py` | mDNS service type matching | `ZEROCONF: dict[str, list]` |
| `dhcp.py` | MAC/Hostname matching | `DHCP: Final[list[dict]]` |
| `ssdp.py` | UPnP header matching | `SSDP: dict[str, list]` |

Example of generated DHCP entry for `actron_air`:
```python
{
    "domain": "actron_air",
    "hostname": "neo-*",
    "macaddress": "FC0FE7*",
}
```
Sources: [homeassistant/generated/dhcp.py:8-13](), [homeassistant/components/flux_led/manifest.json:9-16]()

## Communication Protocols

Integrations use various patterns to communicate with devices once discovered.

### HTTP Component and Security
The `http` component serves the API and WebSocket interfaces, managing network binding, configuration schemas, and security bans.

*   **Configuration & Binding**: `HTTP_SCHEMA` validates server host, port, SSL certificates, CORS origins, and login attempt thresholds [homeassistant/components/http/__init__.py:71-103](). `async_setup` loads configuration, registers websocket commands, sets up Unix socket listeners for the Supervisor, and binds the server [homeassistant/components/http/__init__.py:165-201]().
*   **IP Ban & Auth System**: Manages failed login attempts and blocks malicious IPs based on thresholds configured in YAML [homeassistant/components/http/__init__.py:93-96]().

Sources: [homeassistant/components/http/__init__.py:71-201]()

### Code Entity Mapping

This diagram bridges the gap between protocol concepts and the actual Python classes/files.

```mermaid
classDiagram
    class HomeAssistantBluetoothManager {
        +_integration_matcher: IntegrationMatcher
        +_async_trigger_matching_discovery(service_info)
    }
    class HaZeroconf {
        +ip_version: IPVersion
        +interfaces: list
    }
    class HomeAssistantHTTP {
        +async_bind()
    }
    class SsdpScanner {
        +async_scan()
    }

    HomeAssistantBluetoothManager --> BluetoothAdapters : uses
    HaZeroconf --> ZeroconfDiscovery : feeds
    HomeAssistantHTTP --> ApiConfig : configures
    SsdpScanner --> IntegrationMatchers : uses
```

Sources: [homeassistant/components/bluetooth/__init__.py:153-161](), [homeassistant/components/zeroconf/__init__.py:74-112](), [homeassistant/components/http/__init__.py:128-143]()

### Network Communication Data Flow

```mermaid
sequenceDiagram
    participant Device as Physical Device
    participant DhcpWatcher as dhcp/init.py
    participant BluetoothManager as bluetooth/init.py
    participant ZeroconfComp as zeroconf/__init__.py
    participant HttpComp as http/__init__.py

    Device->>DhcpWatcher: DHCP Lease (MAC/Hostname)
    DhcpWatcher->>DhcpWatcher: Match against generated/dhcp.py

    Device->>BluetoothManager: BLE Advertisement
    BluetoothManager->>BluetoothManager: Match against generated/bluetooth.py

    Device->>ZeroconfComp: mDNS Advertisement
    ZeroconfComp->>ZeroconfComp: Process via ZeroconfDiscovery

    Device->>HttpComp: HTTP/WebSocket Request
    HttpComp->>HttpComp: Validate Auth & IP Ban Rules
```

Sources: [homeassistant/components/bluetooth/__init__.py:153-161](), [homeassistant/components/zeroconf/__init__.py:161-196](), [homeassistant/components/http/__init__.py:165-201]()

---

# Page: Entity Platforms and Domain Components

# Entity Platforms and Domain Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [homeassistant/components/assist_satellite/services.py](homeassistant/components/assist_satellite/services.py)
- [homeassistant/components/caldav/__init__.py](homeassistant/components/caldav/__init__.py)
- [homeassistant/components/caldav/api.py](homeassistant/components/caldav/api.py)
- [homeassistant/components/caldav/calendar.py](homeassistant/components/caldav/calendar.py)
- [homeassistant/components/caldav/config_flow.py](homeassistant/components/caldav/config_flow.py)
- [homeassistant/components/caldav/const.py](homeassistant/components/caldav/const.py)
- [homeassistant/components/caldav/coordinator.py](homeassistant/components/caldav/coordinator.py)
- [homeassistant/components/caldav/manifest.json](homeassistant/components/caldav/manifest.json)
- [homeassistant/components/caldav/strings.json](homeassistant/components/caldav/strings.json)
- [homeassistant/components/caldav/todo.py](homeassistant/components/caldav/todo.py)
- [homeassistant/components/calendar/__init__.py](homeassistant/components/calendar/__init__.py)
- [homeassistant/components/calendar/condition.py](homeassistant/components/calendar/condition.py)
- [homeassistant/components/calendar/conditions.yaml](homeassistant/components/calendar/conditions.yaml)
- [homeassistant/components/calendar/const.py](homeassistant/components/calendar/const.py)
- [homeassistant/components/calendar/entity.py](homeassistant/components/calendar/entity.py)
- [homeassistant/components/calendar/icons.json](homeassistant/components/calendar/icons.json)
- [homeassistant/components/calendar/services.py](homeassistant/components/calendar/services.py)
- [homeassistant/components/calendar/services.yaml](homeassistant/components/calendar/services.yaml)
- [homeassistant/components/calendar/strings.json](homeassistant/components/calendar/strings.json)
- [homeassistant/components/calendar/trigger.py](homeassistant/components/calendar/trigger.py)
- [homeassistant/components/calendar/triggers.yaml](homeassistant/components/calendar/triggers.yaml)
- [homeassistant/components/climate/__init__.py](homeassistant/components/climate/__init__.py)
- [homeassistant/components/climate/const.py](homeassistant/components/climate/const.py)
- [homeassistant/components/climate/entity.py](homeassistant/components/climate/entity.py)
- [homeassistant/components/climate/intent.py](homeassistant/components/climate/intent.py)
- [homeassistant/components/climate/services.py](homeassistant/components/climate/services.py)
- [homeassistant/components/cover/intent.py](homeassistant/components/cover/intent.py)
- [homeassistant/components/demo/calendar.py](homeassistant/components/demo/calendar.py)
- [homeassistant/components/demo/update.py](homeassistant/components/demo/update.py)
- [homeassistant/components/ffmpeg/__init__.py](homeassistant/components/ffmpeg/__init__.py)
- [homeassistant/components/ffmpeg/camera.py](homeassistant/components/ffmpeg/camera.py)
- [homeassistant/components/ffmpeg/const.py](homeassistant/components/ffmpeg/const.py)
- [homeassistant/components/ffmpeg/services.py](homeassistant/components/ffmpeg/services.py)
- [homeassistant/components/ffmpeg_motion/binary_sensor.py](homeassistant/components/ffmpeg_motion/binary_sensor.py)
- [homeassistant/components/ffmpeg_noise/binary_sensor.py](homeassistant/components/ffmpeg_noise/binary_sensor.py)
- [homeassistant/components/google/__init__.py](homeassistant/components/google/__init__.py)
- [homeassistant/components/google/api.py](homeassistant/components/google/api.py)
- [homeassistant/components/google/application_credentials.py](homeassistant/components/google/application_credentials.py)
- [homeassistant/components/google/calendar.py](homeassistant/components/google/calendar.py)
- [homeassistant/components/google/config_flow.py](homeassistant/components/google/config_flow.py)
- [homeassistant/components/google/const.py](homeassistant/components/google/const.py)
- [homeassistant/components/google/coordinator.py](homeassistant/components/google/coordinator.py)
- [homeassistant/components/google/diagnostics.py](homeassistant/components/google/diagnostics.py)
- [homeassistant/components/google/manifest.json](homeassistant/components/google/manifest.json)
- [homeassistant/components/google/quality_scale.yaml](homeassistant/components/google/quality_scale.yaml)
- [homeassistant/components/google/services.py](homeassistant/components/google/services.py)
- [homeassistant/components/google/strings.json](homeassistant/components/google/strings.json)
- [homeassistant/components/group/__init__.py](homeassistant/components/group/__init__.py)
- [homeassistant/components/group/binary_sensor.py](homeassistant/components/group/binary_sensor.py)
- [homeassistant/components/group/button.py](homeassistant/components/group/button.py)
- [homeassistant/components/group/calendar.py](homeassistant/components/group/calendar.py)
- [homeassistant/components/group/config_flow.py](homeassistant/components/group/config_flow.py)
- [homeassistant/components/group/const.py](homeassistant/components/group/const.py)
- [homeassistant/components/group/cover.py](homeassistant/components/group/cover.py)
- [homeassistant/components/group/entity.py](homeassistant/components/group/entity.py)
- [homeassistant/components/group/event.py](homeassistant/components/group/event.py)
- [homeassistant/components/group/fan.py](homeassistant/components/group/fan.py)
- [homeassistant/components/group/light.py](homeassistant/components/group/light.py)
- [homeassistant/components/group/lock.py](homeassistant/components/group/lock.py)
- [homeassistant/components/group/manifest.json](homeassistant/components/group/manifest.json)
- [homeassistant/components/group/media_player.py](homeassistant/components/group/media_player.py)
- [homeassistant/components/group/notify.py](homeassistant/components/group/notify.py)
- [homeassistant/components/group/registry.py](homeassistant/components/group/registry.py)
- [homeassistant/components/group/sensor.py](homeassistant/components/group/sensor.py)
- [homeassistant/components/group/strings.json](homeassistant/components/group/strings.json)
- [homeassistant/components/group/switch.py](homeassistant/components/group/switch.py)
- [homeassistant/components/group/valve.py](homeassistant/components/group/valve.py)
- [homeassistant/components/hassio/services.py](homeassistant/components/hassio/services.py)
- [homeassistant/components/homeassistant/__init__.py](homeassistant/components/homeassistant/__init__.py)
- [homeassistant/components/homeassistant/const.py](homeassistant/components/homeassistant/const.py)
- [homeassistant/components/homeassistant/services.py](homeassistant/components/homeassistant/services.py)
- [homeassistant/components/homeassistant/services.yaml](homeassistant/components/homeassistant/services.yaml)
- [homeassistant/components/homeassistant/strings.json](homeassistant/components/homeassistant/strings.json)
- [homeassistant/components/humidifier/intent.py](homeassistant/components/humidifier/intent.py)
- [homeassistant/components/intent/__init__.py](homeassistant/components/intent/__init__.py)
- [homeassistant/components/intent/timers.py](homeassistant/components/intent/timers.py)
- [homeassistant/components/kitchen_sink/lock.py](homeassistant/components/kitchen_sink/lock.py)
- [homeassistant/components/light/__init__.py](homeassistant/components/light/__init__.py)
- [homeassistant/components/light/const.py](homeassistant/components/light/const.py)
- [homeassistant/components/light/entity.py](homeassistant/components/light/entity.py)
- [homeassistant/components/light/helper.py](homeassistant/components/light/helper.py)
- [homeassistant/components/light/intent.py](homeassistant/components/light/intent.py)
- [homeassistant/components/light/reproduce_state.py](homeassistant/components/light/reproduce_state.py)
- [homeassistant/components/light/services.py](homeassistant/components/light/services.py)
- [homeassistant/components/local_calendar/calendar.py](homeassistant/components/local_calendar/calendar.py)
- [homeassistant/components/local_calendar/manifest.json](homeassistant/components/local_calendar/manifest.json)
- [homeassistant/components/local_calendar/store.py](homeassistant/components/local_calendar/store.py)
- [homeassistant/components/local_todo/__init__.py](homeassistant/components/local_todo/__init__.py)
- [homeassistant/components/local_todo/manifest.json](homeassistant/components/local_todo/manifest.json)
- [homeassistant/components/local_todo/store.py](homeassistant/components/local_todo/store.py)
- [homeassistant/components/local_todo/strings.json](homeassistant/components/local_todo/strings.json)
- [homeassistant/components/local_todo/todo.py](homeassistant/components/local_todo/todo.py)
- [homeassistant/components/lock/__init__.py](homeassistant/components/lock/__init__.py)
- [homeassistant/components/logbook/services.py](homeassistant/components/logbook/services.py)
- [homeassistant/components/media_player/intent.py](homeassistant/components/media_player/intent.py)
- [homeassistant/components/recorder/services.py](homeassistant/components/recorder/services.py)
- [homeassistant/components/recorder/services.yaml](homeassistant/components/recorder/services.yaml)
- [homeassistant/components/recorder/strings.json](homeassistant/components/recorder/strings.json)
- [homeassistant/components/remote_calendar/manifest.json](homeassistant/components/remote_calendar/manifest.json)
- [homeassistant/components/shopping_list/__init__.py](homeassistant/components/shopping_list/__init__.py)
- [homeassistant/components/shopping_list/common.py](homeassistant/components/shopping_list/common.py)
- [homeassistant/components/shopping_list/config_flow.py](homeassistant/components/shopping_list/config_flow.py)
- [homeassistant/components/shopping_list/const.py](homeassistant/components/shopping_list/const.py)
- [homeassistant/components/shopping_list/icons.json](homeassistant/components/shopping_list/icons.json)
- [homeassistant/components/shopping_list/intent.py](homeassistant/components/shopping_list/intent.py)
- [homeassistant/components/shopping_list/manifest.json](homeassistant/components/shopping_list/manifest.json)
- [homeassistant/components/shopping_list/services.py](homeassistant/components/shopping_list/services.py)
- [homeassistant/components/shopping_list/services.yaml](homeassistant/components/shopping_list/services.yaml)
- [homeassistant/components/shopping_list/strings.json](homeassistant/components/shopping_list/strings.json)
- [homeassistant/components/shopping_list/todo.py](homeassistant/components/shopping_list/todo.py)
- [homeassistant/components/template/__init__.py](homeassistant/components/template/__init__.py)
- [homeassistant/components/template/alarm_control_panel.py](homeassistant/components/template/alarm_control_panel.py)
- [homeassistant/components/template/binary_sensor.py](homeassistant/components/template/binary_sensor.py)
- [homeassistant/components/template/button.py](homeassistant/components/template/button.py)
- [homeassistant/components/template/config.py](homeassistant/components/template/config.py)
- [homeassistant/components/template/config_flow.py](homeassistant/components/template/config_flow.py)
- [homeassistant/components/template/const.py](homeassistant/components/template/const.py)
- [homeassistant/components/template/coordinator.py](homeassistant/components/template/coordinator.py)
- [homeassistant/components/template/cover.py](homeassistant/components/template/cover.py)
- [homeassistant/components/template/entity.py](homeassistant/components/template/entity.py)
- [homeassistant/components/template/fan.py](homeassistant/components/template/fan.py)
- [homeassistant/components/template/helpers.py](homeassistant/components/template/helpers.py)
- [homeassistant/components/template/light.py](homeassistant/components/template/light.py)
- [homeassistant/components/template/lock.py](homeassistant/components/template/lock.py)
- [homeassistant/components/template/number.py](homeassistant/components/template/number.py)
- [homeassistant/components/template/select.py](homeassistant/components/template/select.py)
- [homeassistant/components/template/sensor.py](homeassistant/components/template/sensor.py)
- [homeassistant/components/template/services.py](homeassistant/components/template/services.py)
- [homeassistant/components/template/strings.json](homeassistant/components/template/strings.json)
- [homeassistant/components/template/switch.py](homeassistant/components/template/switch.py)
- [homeassistant/components/template/template_entity.py](homeassistant/components/template/template_entity.py)
- [homeassistant/components/template/trigger_entity.py](homeassistant/components/template/trigger_entity.py)
- [homeassistant/components/template/vacuum.py](homeassistant/components/template/vacuum.py)
- [homeassistant/components/tesla_fleet/helpers.py](homeassistant/components/tesla_fleet/helpers.py)
- [homeassistant/components/tesla_fleet/quality_scale.yaml](homeassistant/components/tesla_fleet/quality_scale.yaml)
- [homeassistant/components/tesla_fleet/update.py](homeassistant/components/tesla_fleet/update.py)
- [homeassistant/components/todo/__init__.py](homeassistant/components/todo/__init__.py)
- [homeassistant/components/todo/condition.py](homeassistant/components/todo/condition.py)
- [homeassistant/components/todo/conditions.yaml](homeassistant/components/todo/conditions.yaml)
- [homeassistant/components/todo/const.py](homeassistant/components/todo/const.py)
- [homeassistant/components/todo/entity.py](homeassistant/components/todo/entity.py)
- [homeassistant/components/todo/icons.json](homeassistant/components/todo/icons.json)
- [homeassistant/components/todo/intent.py](homeassistant/components/todo/intent.py)
- [homeassistant/components/todo/manifest.json](homeassistant/components/todo/manifest.json)
- [homeassistant/components/todo/services.py](homeassistant/components/todo/services.py)
- [homeassistant/components/todo/services.yaml](homeassistant/components/todo/services.yaml)
- [homeassistant/components/todo/strings.json](homeassistant/components/todo/strings.json)
- [homeassistant/components/todo/triggers.yaml](homeassistant/components/todo/triggers.yaml)
- [homeassistant/components/update/__init__.py](homeassistant/components/update/__init__.py)
- [homeassistant/components/update/const.py](homeassistant/components/update/const.py)
- [homeassistant/components/update/entity.py](homeassistant/components/update/entity.py)
- [homeassistant/components/update/services.py](homeassistant/components/update/services.py)
- [homeassistant/components/update/significant_change.py](homeassistant/components/update/significant_change.py)
- [homeassistant/components/weather/intent.py](homeassistant/components/weather/intent.py)
- [homeassistant/components/wled/__init__.py](homeassistant/components/wled/__init__.py)
- [homeassistant/components/wled/button.py](homeassistant/components/wled/button.py)
- [homeassistant/components/wled/config_flow.py](homeassistant/components/wled/config_flow.py)
- [homeassistant/components/wled/const.py](homeassistant/components/wled/const.py)
- [homeassistant/components/wled/coordinator.py](homeassistant/components/wled/coordinator.py)
- [homeassistant/components/wled/icons.json](homeassistant/components/wled/icons.json)
- [homeassistant/components/wled/light.py](homeassistant/components/wled/light.py)
- [homeassistant/components/wled/manifest.json](homeassistant/components/wled/manifest.json)
- [homeassistant/components/wled/number.py](homeassistant/components/wled/number.py)
- [homeassistant/components/wled/quality_scale.yaml](homeassistant/components/wled/quality_scale.yaml)
- [homeassistant/components/wled/select.py](homeassistant/components/wled/select.py)
- [homeassistant/components/wled/sensor.py](homeassistant/components/wled/sensor.py)
- [homeassistant/components/wled/strings.json](homeassistant/components/wled/strings.json)
- [homeassistant/components/wled/switch.py](homeassistant/components/wled/switch.py)
- [homeassistant/components/wled/update.py](homeassistant/components/wled/update.py)
- [homeassistant/components/xiaomi/camera.py](homeassistant/components/xiaomi/camera.py)
- [homeassistant/components/yi/camera.py](homeassistant/components/yi/camera.py)
- [homeassistant/exceptions.py](homeassistant/exceptions.py)
- [homeassistant/helpers/intent.py](homeassistant/helpers/intent.py)
- [homeassistant/helpers/schema_config_entry_flow.py](homeassistant/helpers/schema_config_entry_flow.py)
- [homeassistant/helpers/trigger_template_entity.py](homeassistant/helpers/trigger_template_entity.py)
- [homeassistant/util/color.py](homeassistant/util/color.py)
- [tests/components/caldav/conftest.py](tests/components/caldav/conftest.py)
- [tests/components/caldav/test_calendar.py](tests/components/caldav/test_calendar.py)
- [tests/components/caldav/test_config_flow.py](tests/components/caldav/test_config_flow.py)
- [tests/components/caldav/test_init.py](tests/components/caldav/test_init.py)
- [tests/components/caldav/test_todo.py](tests/components/caldav/test_todo.py)
- [tests/components/calendar/conftest.py](tests/components/calendar/conftest.py)
- [tests/components/calendar/snapshots/test_init.ambr](tests/components/calendar/snapshots/test_init.ambr)
- [tests/components/calendar/test_condition.py](tests/components/calendar/test_condition.py)
- [tests/components/calendar/test_init.py](tests/components/calendar/test_init.py)
- [tests/components/calendar/test_recorder.py](tests/components/calendar/test_recorder.py)
- [tests/components/calendar/test_trigger.py](tests/components/calendar/test_trigger.py)
- [tests/components/camera/test_recorder.py](tests/components/camera/test_recorder.py)
- [tests/components/cielo_home/conftest.py](tests/components/cielo_home/conftest.py)
- [tests/components/climate/common.py](tests/components/climate/common.py)
- [tests/components/climate/test_init.py](tests/components/climate/test_init.py)
- [tests/components/climate/test_intent.py](tests/components/climate/test_intent.py)
- [tests/components/climate/test_recorder.py](tests/components/climate/test_recorder.py)
- [tests/components/counter/common.py](tests/components/counter/common.py)
- [tests/components/cover/test_intent.py](tests/components/cover/test_intent.py)
- [tests/components/demo/test_update.py](tests/components/demo/test_update.py)
- [tests/components/device_tracker/common.py](tests/components/device_tracker/common.py)
- [tests/components/fan/test_recorder.py](tests/components/fan/test_recorder.py)
- [tests/components/ffmpeg/test_binary_sensor.py](tests/components/ffmpeg/test_binary_sensor.py)
- [tests/components/ffmpeg/test_init.py](tests/components/ffmpeg/test_init.py)
- [tests/components/google/conftest.py](tests/components/google/conftest.py)
- [tests/components/google/test_calendar.py](tests/components/google/test_calendar.py)
- [tests/components/google/test_config_flow.py](tests/components/google/test_config_flow.py)
- [tests/components/google/test_init.py](tests/components/google/test_init.py)
- [tests/components/group/common.py](tests/components/group/common.py)
- [tests/components/group/test_binary_sensor.py](tests/components/group/test_binary_sensor.py)
- [tests/components/group/test_config_flow.py](tests/components/group/test_config_flow.py)
- [tests/components/group/test_cover.py](tests/components/group/test_cover.py)
- [tests/components/group/test_fan.py](tests/components/group/test_fan.py)
- [tests/components/group/test_init.py](tests/components/group/test_init.py)
- [tests/components/group/test_light.py](tests/components/group/test_light.py)
- [tests/components/group/test_lock.py](tests/components/group/test_lock.py)
- [tests/components/group/test_media_player.py](tests/components/group/test_media_player.py)
- [tests/components/group/test_notify.py](tests/components/group/test_notify.py)
- [tests/components/group/test_recorder.py](tests/components/group/test_recorder.py)
- [tests/components/group/test_sensor.py](tests/components/group/test_sensor.py)
- [tests/components/group/test_switch.py](tests/components/group/test_switch.py)
- [tests/components/homeassistant/test_init.py](tests/components/homeassistant/test_init.py)
- [tests/components/humidifier/test_intent.py](tests/components/humidifier/test_intent.py)
- [tests/components/image_processing/common.py](tests/components/image_processing/common.py)
- [tests/components/intent/test_init.py](tests/components/intent/test_init.py)
- [tests/components/intent/test_temperature.py](tests/components/intent/test_temperature.py)
- [tests/components/intent/test_timers.py](tests/components/intent/test_timers.py)
- [tests/components/kitchen_sink/snapshots/test_lock.ambr](tests/components/kitchen_sink/snapshots/test_lock.ambr)
- [tests/components/kitchen_sink/test_lock.py](tests/components/kitchen_sink/test_lock.py)
- [tests/components/light/common.py](tests/components/light/common.py)
- [tests/components/light/test_init.py](tests/components/light/test_init.py)
- [tests/components/light/test_intent.py](tests/components/light/test_intent.py)
- [tests/components/light/test_recorder.py](tests/components/light/test_recorder.py)
- [tests/components/light/test_reproduce_state.py](tests/components/light/test_reproduce_state.py)
- [tests/components/local_calendar/conftest.py](tests/components/local_calendar/conftest.py)
- [tests/components/local_calendar/test_calendar.py](tests/components/local_calendar/test_calendar.py)
- [tests/components/local_todo/conftest.py](tests/components/local_todo/conftest.py)
- [tests/components/local_todo/snapshots/test_todo.ambr](tests/components/local_todo/snapshots/test_todo.ambr)
- [tests/components/local_todo/test_todo.py](tests/components/local_todo/test_todo.py)
- [tests/components/lock/test_init.py](tests/components/lock/test_init.py)
- [tests/components/media_player/test_intent.py](tests/components/media_player/test_intent.py)
- [tests/components/media_player/test_recorder.py](tests/components/media_player/test_recorder.py)
- [tests/components/number/test_recorder.py](tests/components/number/test_recorder.py)
- [tests/components/select/test_recorder.py](tests/components/select/test_recorder.py)
- [tests/components/shopping_list/conftest.py](tests/components/shopping_list/conftest.py)
- [tests/components/shopping_list/snapshots/test_init.ambr](tests/components/shopping_list/snapshots/test_init.ambr)
- [tests/components/shopping_list/test_config_flow.py](tests/components/shopping_list/test_config_flow.py)
- [tests/components/shopping_list/test_init.py](tests/components/shopping_list/test_init.py)
- [tests/components/shopping_list/test_intent.py](tests/components/shopping_list/test_intent.py)
- [tests/components/shopping_list/test_todo.py](tests/components/shopping_list/test_todo.py)
- [tests/components/template/conftest.py](tests/components/template/conftest.py)
- [tests/components/template/test_alarm_control_panel.py](tests/components/template/test_alarm_control_panel.py)
- [tests/components/template/test_binary_sensor.py](tests/components/template/test_binary_sensor.py)
- [tests/components/template/test_blueprint.py](tests/components/template/test_blueprint.py)
- [tests/components/template/test_button.py](tests/components/template/test_button.py)
- [tests/components/template/test_config.py](tests/components/template/test_config.py)
- [tests/components/template/test_config_flow.py](tests/components/template/test_config_flow.py)
- [tests/components/template/test_cover.py](tests/components/template/test_cover.py)
- [tests/components/template/test_entity.py](tests/components/template/test_entity.py)
- [tests/components/template/test_fan.py](tests/components/template/test_fan.py)
- [tests/components/template/test_helpers.py](tests/components/template/test_helpers.py)
- [tests/components/template/test_init.py](tests/components/template/test_init.py)
- [tests/components/template/test_light.py](tests/components/template/test_light.py)
- [tests/components/template/test_lock.py](tests/components/template/test_lock.py)
- [tests/components/template/test_number.py](tests/components/template/test_number.py)
- [tests/components/template/test_select.py](tests/components/template/test_select.py)
- [tests/components/template/test_sensor.py](tests/components/template/test_sensor.py)
- [tests/components/template/test_switch.py](tests/components/template/test_switch.py)
- [tests/components/template/test_template_entity.py](tests/components/template/test_template_entity.py)
- [tests/components/template/test_trigger_entity.py](tests/components/template/test_trigger_entity.py)
- [tests/components/template/test_vacuum.py](tests/components/template/test_vacuum.py)
- [tests/components/tesla_fleet/snapshots/test_update.ambr](tests/components/tesla_fleet/snapshots/test_update.ambr)
- [tests/components/tesla_fleet/test_climate.py](tests/components/tesla_fleet/test_climate.py)
- [tests/components/tesla_fleet/test_update.py](tests/components/tesla_fleet/test_update.py)
- [tests/components/todo/__init__.py](tests/components/todo/__init__.py)
- [tests/components/todo/conftest.py](tests/components/todo/conftest.py)
- [tests/components/todo/test_init.py](tests/components/todo/test_init.py)
- [tests/components/todo/test_intent.py](tests/components/todo/test_intent.py)
- [tests/components/update/common.py](tests/components/update/common.py)
- [tests/components/update/conftest.py](tests/components/update/conftest.py)
- [tests/components/update/test_init.py](tests/components/update/test_init.py)
- [tests/components/update/test_recorder.py](tests/components/update/test_recorder.py)
- [tests/components/update/test_significant_change.py](tests/components/update/test_significant_change.py)
- [tests/components/valve/test_intent.py](tests/components/valve/test_intent.py)
- [tests/components/weather/test_intent.py](tests/components/weather/test_intent.py)
- [tests/components/wled/__init__.py](tests/components/wled/__init__.py)
- [tests/components/wled/conftest.py](tests/components/wled/conftest.py)
- [tests/components/wled/fixtures/rgb.json](tests/components/wled/fixtures/rgb.json)
- [tests/components/wled/fixtures/rgb_single_segment.json](tests/components/wled/fixtures/rgb_single_segment.json)
- [tests/components/wled/fixtures/rgb_websocket.json](tests/components/wled/fixtures/rgb_websocket.json)
- [tests/components/wled/fixtures/rgbw.json](tests/components/wled/fixtures/rgbw.json)
- [tests/components/wled/snapshots/test_button.ambr](tests/components/wled/snapshots/test_button.ambr)
- [tests/components/wled/snapshots/test_diagnostics.ambr](tests/components/wled/snapshots/test_diagnostics.ambr)
- [tests/components/wled/snapshots/test_light.ambr](tests/components/wled/snapshots/test_light.ambr)
- [tests/components/wled/snapshots/test_number.ambr](tests/components/wled/snapshots/test_number.ambr)
- [tests/components/wled/snapshots/test_select.ambr](tests/components/wled/snapshots/test_select.ambr)
- [tests/components/wled/snapshots/test_sensor.ambr](tests/components/wled/snapshots/test_sensor.ambr)
- [tests/components/wled/snapshots/test_switch.ambr](tests/components/wled/snapshots/test_switch.ambr)
- [tests/components/wled/snapshots/test_update.ambr](tests/components/wled/snapshots/test_update.ambr)
- [tests/components/wled/test_button.py](tests/components/wled/test_button.py)
- [tests/components/wled/test_config_flow.py](tests/components/wled/test_config_flow.py)
- [tests/components/wled/test_coordinator.py](tests/components/wled/test_coordinator.py)
- [tests/components/wled/test_init.py](tests/components/wled/test_init.py)
- [tests/components/wled/test_light.py](tests/components/wled/test_light.py)
- [tests/components/wled/test_number.py](tests/components/wled/test_number.py)
- [tests/components/wled/test_select.py](tests/components/wled/test_select.py)
- [tests/components/wled/test_sensor.py](tests/components/wled/test_sensor.py)
- [tests/components/wled/test_switch.py](tests/components/wled/test_switch.py)
- [tests/components/wled/test_update.py](tests/components/wled/test_update.py)
- [tests/helpers/test_intent.py](tests/helpers/test_intent.py)
- [tests/helpers/test_schema_config_entry_flow.py](tests/helpers/test_schema_config_entry_flow.py)
- [tests/helpers/test_trigger_template_entity.py](tests/helpers/test_trigger_template_entity.py)
- [tests/test_exceptions.py](tests/test_exceptions.py)
- [tests/testing_config/blueprints/template/test_event_sensor_legacy_schema_listed.yaml](tests/testing_config/blueprints/template/test_event_sensor_legacy_schema_listed.yaml)
- [tests/testing_config/blueprints/template/test_init_attribute_variables_listed.yaml](tests/testing_config/blueprints/template/test_init_attribute_variables_listed.yaml)
- [tests/testing_config/custom_components/test/image_processing.py](tests/testing_config/custom_components/test/image_processing.py)
- [tests/testing_config/custom_components/test/light.py](tests/testing_config/custom_components/test/light.py)
- [tests/testing_config/custom_components/test/lock.py](tests/testing_config/custom_components/test/lock.py)
- [tests/testing_config/custom_components/test/remote.py](tests/testing_config/custom_components/test/remote.py)
- [tests/testing_config/custom_components/test/switch.py](tests/testing_config/custom_components/test/switch.py)
- [tests/testing_config/custom_components/test_embedded/__init__.py](tests/testing_config/custom_components/test_embedded/__init__.py)
- [tests/testing_config/custom_components/test_embedded/switch.py](tests/testing_config/custom_components/test_embedded/switch.py)
- [tests/testing_config/custom_components/test_integration_platform/__init__.py](tests/testing_config/custom_components/test_integration_platform/__init__.py)
- [tests/testing_config/custom_components/test_package/__init__.py](tests/testing_config/custom_components/test_package/__init__.py)
- [tests/testing_config/custom_components/test_package_loaded_executor/__init__.py](tests/testing_config/custom_components/test_package_loaded_executor/__init__.py)
- [tests/testing_config/custom_templates/inner/inner_test.jinja](tests/testing_config/custom_templates/inner/inner_test.jinja)
- [tests/testing_config/custom_templates/test.jinja](tests/testing_config/custom_templates/test.jinja)
- [tests/util/test_color.py](tests/util/test_color.py)

</details>



In Home Assistant, domain components (often referred to as integrations such as `light`, `climate`, or `media_player`) provide a standardized, high-level interface for interacting with specific classes of hardware and software entities. These domain components define the abstract base classes, state attributes, service definitions, and validation schemas that individual platform implementations must adhere to.

---

## Architecture and Data Flow

Domain components act as an abstraction layer between the core system state machine, service registry, and specific integration platforms. The core engine powering these domain components is `EntityComponent` [homeassistant/components/light/__init__.py:22-22]().

### EntityComponent and Service Routing
The `EntityComponent` class (`homeassistant.helpers.entity_component.py`) handles:
1. **Service Registration**: Mapping domain-level service calls (e.g., `light.turn_on`) to specific entity methods (e.g., `LightEntity.async_turn_on`).
2. **Platform Setup**: Managing configuration and config entries for individual platforms via `async_setup_entry` [homeassistant/components/light/__init__.py:205-212]().
3. **Entity Tracking**: Maintaining internal registries and state updates for all entities belonging to that domain.

### Natural Language Space to Code Entity Space: Climate Domain Routing
The following diagram illustrates how natural language or service invocation requests map to internal Python classes and functions within the `climate` domain.

**Climate Domain Service and State Flow**
```mermaid
graph TD
    subgraph "Natural Language / Service Space"
        S["ServiceCall: climate.set_temperature"]
    end

    subgraph "Code Entity Space"
        EC["EntityComponent[ClimateEntity]"]
        CE["ClimateEntity"]
        SM["HomeAssistant State Machine"]
    end

    S -->|"async_call()"| EC
    EC -->|"async_handle_climate_service()"| CE
    
    subgraph "ClimateEntity Methods & Properties"
        CE -->|"Property"| HVAC_MODE["hvac_mode: HVACMode"]
        CE -->|"Property"| TARGET_TEMP["target_temperature: float"]
        CE -->|"Method"| SET_TEMP["async_set_temperature(**kwargs)"]
    end

    CE -->|"async_write_ha_state()"| SM
```
**Sources:** [homeassistant/components/climate/__init__.py:189-198]()

---

## Major Domain Components

### Light
The `light` component manages dimmable and color-controllable illumination. It supports complex color modes (e.g., RGB, RGBW, HS, XY, Color Temp) [homeassistant/components/light/__init__.py:43-47]().
- **Base Class**: `LightEntity` [homeassistant/components/light/__init__.py:80-80]() defined in `homeassistant.components.light.entity`.
- **Key Services**: `turn_on`, `turn_off`, `toggle`.
- **Validation**: Helper functions like `valid_supported_color_modes` ensure integrations do not report conflicting color capabilities [homeassistant/components/light/__init__.py:92-92]().

### Climate
Manages HVAC systems, thermostats, water heaters, and humidifiers. It handles unit conversion automatically based on user preferences [homeassistant/components/climate/__init__.py:1-3]().
- **Base Class**: `ClimateEntity` [homeassistant/components/climate/__init__.py:90-94]().
- **Key Features & Attributes**: `HVACMode` (Heat, Cool, Auto, Off) and `HVACAction` (Heating, Cooling, Idle) [homeassistant/components/climate/const.py:86-87]().
- **Key Services**: `set_temperature`, `set_hvac_mode`, `set_preset_mode`, `set_fan_mode`.

### Media Player
Supports diverse media rendering and control devices from network speakers to smart TVs.
- **Base Class**: `MediaPlayerEntity` (`homeassistant.components.media_player.entity`).
- **Features**: Uses `MediaPlayerEntityFeature` (`IntFlag`) to communicate capabilities like `PLAY`, `PAUSE`, `SEEK`, `VOLUME_SET`, and `BROWSE_MEDIA`.

### Camera and Stream
Provides image snapshots and live video streaming.
- **Base Class**: `CameraEntity` (`homeassistant.components.camera.entity`).
- **Stream Integration**: Integrates deeply with the `stream` component to unpack RTSP/RTMP feeds into WebRTC or HLS fragments using `StreamWorker` and `StreamMuxer` [homeassistant/components/camera/__init__.py:1-71]().

---

## Virtual and Helper Entities

Home Assistant provides several helper components that exist entirely in software to hold state, track time, or aggregate devices.

- **`input_boolean`**: A virtual switch toggle managed directly by the user via UI or services.
- **`timer`**: Tracks durations (start, pause, cancel, finish) and fires state change events or service calls upon expiration.
- **`counter`**: Maintains an integer state that can be incremented, decremented, or reset.
- **`person`**: Aggregates multiple `device_tracker` entities to determine the physical location of a human user [homeassistant/components/person/__init__.py:1-18]().
- **`zone`**: Defines geographic boundaries (latitude, longitude, radius) used by tracking components to determine if an entity is at "home" or in a custom zone.

---

## Group Component and Switch-as-X Adapters

### Group Component
The `group` component allows users to aggregate multiple entities of the same domain into a single entity.
- **Behavior**: For example, `group.light` evaluates its overall state based on member states (if any member light is on, the group reports `STATE_ON`) and fans out service calls like `turn_on` to all constituent members [homeassistant/components/group/light.py:1-20]().

### Switch-as-X Adapters
Adapters allow entities of one domain to act as another domain (e.g., exposing a `switch` as a `light` or a `fan`). These platform adapters wrap underlying target entities, translating domain-specific service calls and state representations transparently.

---

## Template Entities

Template entities allow users to define custom entities whose states, availability, and attributes are dynamically computed using Jinja2 templates or trigger-based scripts [homeassistant/components/template/template_entity.py:138-140]().

- **Base Class**: `TemplateEntity` / `AbstractTemplateEntity` [homeassistant/components/template/template_entity.py:138-138]()
- **Implementations**: `template.light` [homeassistant/components/template/light.py:1-2](), `template.sensor` [homeassistant/components/template/sensor.py:1-2](), `template.binary_sensor` [homeassistant/components/template/binary_sensor.py:1-2](), `template.cover` [homeassistant/components/template/cover.py:1-2](), `template.fan` [homeassistant/components/template/fan.py:1-2](), `template.vacuum` [homeassistant/components/template/vacuum.py:1-2](), and `template.alarm_control_panel` [homeassistant/components/template/alarm_control_panel.py:1-2]().

### Natural Language Space to Code Entity Space: Template Light Initialization
The following diagram details how template configurations flow from configuration entry validation down to the instantiation of a `StateLightEntity`.

**Template Light Configuration and Initialization Flow**
```mermaid
graph TD
    subgraph "Configuration Space"
        UI["User UI / YAML Config Entry"]
    end

    subgraph "Validation & Setup Space"
        CF["template.config_flow.TemplateConfigFlow"]
        SCH["probatio.Schema (LIGHT_CONFIG_ENTRY_SCHEMA)"]
        HASS["HomeAssistant Core Setup"]
    end

    subgraph "Code Entity Space"
        STE["template.light.async_setup_entry()"]
        SLE["template.light.StateLightEntity"]
        TE["template.template_entity.TemplateEntity"]
        SM["HomeAssistant State Machine"]
    end

    UI -->|"Input dict"| CF
    CF -->|"Validates against"| SCH
    SCH -->|"Config data"| HASS
    HASS -->|"Calls"| STE
    STE -->|"Instantiates"| SLE
    SLE -->|"Inherits from"| TE
    SLE -->|"Registers & Writes State"| SM
```
**Sources:** [homeassistant/components/template/light.py:181-196](), [homeassistant/components/template/template_entity.py:138-156]()

---

## Service Definition and Validation

Domain components rely on structured validation schemas (using `probatio` / Voluptuous) to validate service call arguments before execution.

| Domain | Service | Key Parameters | Schema Location |
| :--- | :--- | :--- | :--- |
| `light` | `turn_on` | `brightness`, `rgb_color`, `transition`, `color_temp_kelvin` | [homeassistant/components/light/__init__.py:63-64]() |
| `climate` | `set_temperature` | `temperature`, `target_temp_high`, `hvac_mode` | [homeassistant/components/climate/__init__.py:75-75]() |
| `media_player` | `play_media` | `media_content_id`, `media_content_type`, `enqueue` | [homeassistant/components/media_player/__init__.py:1-120]() |
| `calendar` | `create_event` | `summary`, `start_date_time`, `description` | [homeassistant/components/calendar/__init__.py:75-75]() |

**Sources:**
- [homeassistant/components/light/__init__.py:63-64]()
- [homeassistant/components/climate/__init__.py:75-75]()
- [homeassistant/components/calendar/__init__.py:75-75]()
- [homeassistant/components/template/light.py:156-159]()
- [homeassistant/components/template/template_entity.py:138-156]()

---

# Page: Marketplace and Supervisor Integration

# Marketplace and Supervisor Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [homeassistant/components/demo/update.py](homeassistant/components/demo/update.py)
- [homeassistant/components/hassio/__init__.py](homeassistant/components/hassio/__init__.py)
- [homeassistant/components/hassio/binary_sensor.py](homeassistant/components/hassio/binary_sensor.py)
- [homeassistant/components/hassio/const.py](homeassistant/components/hassio/const.py)
- [homeassistant/components/hassio/coordinator.py](homeassistant/components/hassio/coordinator.py)
- [homeassistant/components/hassio/diagnostics.py](homeassistant/components/hassio/diagnostics.py)
- [homeassistant/components/hassio/entity.py](homeassistant/components/hassio/entity.py)
- [homeassistant/components/hassio/handler.py](homeassistant/components/hassio/handler.py)
- [homeassistant/components/hassio/issues.py](homeassistant/components/hassio/issues.py)
- [homeassistant/components/hassio/manifest.json](homeassistant/components/hassio/manifest.json)
- [homeassistant/components/hassio/repairs.py](homeassistant/components/hassio/repairs.py)
- [homeassistant/components/hassio/sensor.py](homeassistant/components/hassio/sensor.py)
- [homeassistant/components/hassio/strings.json](homeassistant/components/hassio/strings.json)
- [homeassistant/components/hassio/system_health.py](homeassistant/components/hassio/system_health.py)
- [homeassistant/components/hassio/update.py](homeassistant/components/hassio/update.py)
- [homeassistant/components/hassio/websocket_api.py](homeassistant/components/hassio/websocket_api.py)
- [homeassistant/components/onboarding/__init__.py](homeassistant/components/onboarding/__init__.py)
- [homeassistant/components/onboarding/const.py](homeassistant/components/onboarding/const.py)
- [homeassistant/components/onboarding/manifest.json](homeassistant/components/onboarding/manifest.json)
- [homeassistant/components/onboarding/views.py](homeassistant/components/onboarding/views.py)
- [homeassistant/components/update/__init__.py](homeassistant/components/update/__init__.py)
- [homeassistant/components/update/const.py](homeassistant/components/update/const.py)
- [homeassistant/components/update/entity.py](homeassistant/components/update/entity.py)
- [homeassistant/components/update/services.py](homeassistant/components/update/services.py)
- [homeassistant/components/update/significant_change.py](homeassistant/components/update/significant_change.py)
- [homeassistant/components/wled/__init__.py](homeassistant/components/wled/__init__.py)
- [homeassistant/components/wled/button.py](homeassistant/components/wled/button.py)
- [homeassistant/components/wled/config_flow.py](homeassistant/components/wled/config_flow.py)
- [homeassistant/components/wled/const.py](homeassistant/components/wled/const.py)
- [homeassistant/components/wled/coordinator.py](homeassistant/components/wled/coordinator.py)
- [homeassistant/components/wled/icons.json](homeassistant/components/wled/icons.json)
- [homeassistant/components/wled/light.py](homeassistant/components/wled/light.py)
- [homeassistant/components/wled/manifest.json](homeassistant/components/wled/manifest.json)
- [homeassistant/components/wled/number.py](homeassistant/components/wled/number.py)
- [homeassistant/components/wled/quality_scale.yaml](homeassistant/components/wled/quality_scale.yaml)
- [homeassistant/components/wled/select.py](homeassistant/components/wled/select.py)
- [homeassistant/components/wled/sensor.py](homeassistant/components/wled/sensor.py)
- [homeassistant/components/wled/strings.json](homeassistant/components/wled/strings.json)
- [homeassistant/components/wled/switch.py](homeassistant/components/wled/switch.py)
- [homeassistant/components/wled/update.py](homeassistant/components/wled/update.py)
- [tests/components/demo/test_update.py](tests/components/demo/test_update.py)
- [tests/components/hassio/conftest.py](tests/components/hassio/conftest.py)
- [tests/components/hassio/test_binary_sensor.py](tests/components/hassio/test_binary_sensor.py)
- [tests/components/hassio/test_diagnostics.py](tests/components/hassio/test_diagnostics.py)
- [tests/components/hassio/test_handler.py](tests/components/hassio/test_handler.py)
- [tests/components/hassio/test_init.py](tests/components/hassio/test_init.py)
- [tests/components/hassio/test_issues.py](tests/components/hassio/test_issues.py)
- [tests/components/hassio/test_repairs.py](tests/components/hassio/test_repairs.py)
- [tests/components/hassio/test_sensor.py](tests/components/hassio/test_sensor.py)
- [tests/components/hassio/test_system_health.py](tests/components/hassio/test_system_health.py)
- [tests/components/hassio/test_update.py](tests/components/hassio/test_update.py)
- [tests/components/hassio/test_websocket_api.py](tests/components/hassio/test_websocket_api.py)
- [tests/components/onboarding/test_views.py](tests/components/onboarding/test_views.py)
- [tests/components/update/common.py](tests/components/update/common.py)
- [tests/components/update/conftest.py](tests/components/update/conftest.py)
- [tests/components/update/test_init.py](tests/components/update/test_init.py)
- [tests/components/update/test_recorder.py](tests/components/update/test_recorder.py)
- [tests/components/update/test_significant_change.py](tests/components/update/test_significant_change.py)
- [tests/components/wled/__init__.py](tests/components/wled/__init__.py)
- [tests/components/wled/conftest.py](tests/components/wled/conftest.py)
- [tests/components/wled/fixtures/rgb.json](tests/components/wled/fixtures/rgb.json)
- [tests/components/wled/fixtures/rgb_single_segment.json](tests/components/wled/fixtures/rgb_single_segment.json)
- [tests/components/wled/fixtures/rgb_websocket.json](tests/components/wled/fixtures/rgb_websocket.json)
- [tests/components/wled/fixtures/rgbw.json](tests/components/wled/fixtures/rgbw.json)
- [tests/components/wled/snapshots/test_button.ambr](tests/components/wled/snapshots/test_button.ambr)
- [tests/components/wled/snapshots/test_diagnostics.ambr](tests/components/wled/snapshots/test_diagnostics.ambr)
- [tests/components/wled/snapshots/test_light.ambr](tests/components/wled/snapshots/test_light.ambr)
- [tests/components/wled/snapshots/test_number.ambr](tests/components/wled/snapshots/test_number.ambr)
- [tests/components/wled/snapshots/test_select.ambr](tests/components/wled/snapshots/test_select.ambr)
- [tests/components/wled/snapshots/test_sensor.ambr](tests/components/wled/snapshots/test_sensor.ambr)
- [tests/components/wled/snapshots/test_switch.ambr](tests/components/wled/snapshots/test_switch.ambr)
- [tests/components/wled/snapshots/test_update.ambr](tests/components/wled/snapshots/test_update.ambr)
- [tests/components/wled/test_button.py](tests/components/wled/test_button.py)
- [tests/components/wled/test_config_flow.py](tests/components/wled/test_config_flow.py)
- [tests/components/wled/test_coordinator.py](tests/components/wled/test_coordinator.py)
- [tests/components/wled/test_init.py](tests/components/wled/test_init.py)
- [tests/components/wled/test_light.py](tests/components/wled/test_light.py)
- [tests/components/wled/test_number.py](tests/components/wled/test_number.py)
- [tests/components/wled/test_select.py](tests/components/wled/test_select.py)
- [tests/components/wled/test_sensor.py](tests/components/wled/test_sensor.py)
- [tests/components/wled/test_switch.py](tests/components/wled/test_switch.py)
- [tests/components/wled/test_update.py](tests/components/wled/test_update.py)

</details>



This page details the Home Assistant Supervisor integration (`hassio`), which manages add-ons, ingress proxying, hardware boards, and onboarding for Home Assistant OS and Supervised installations. It also covers the conceptual "marketplace" for custom integrations, dashboard resources, themes, and templates, including aspects of HACS legacy migration and repository management.

## Home Assistant Supervisor Integration (`hassio` component)

The `hassio` component [homeassistant/components/hassio/__init__.py:1-120]() provides the core integration with the Home Assistant Supervisor. The Supervisor is a central management system for Home Assistant OS and Supervised installations, handling add-ons, system updates, backups, and more. The `hassio` component acts as a bridge, allowing Home Assistant Core to interact with the Supervisor API.

### Initialization and Setup

The `hassio` component is set up via configuration entry and initialization paths [homeassistant/components/hassio/__init__.py:1-120](). It performs several critical tasks:
1.  **Supervisor API Connection**: It establishes a connection to the Supervisor API using the `aiohasupervisor` library and transport handlers [homeassistant/components/hassio/handler.py:176-189](). The Supervisor's IP address and token are typically sourced from environment variables (`SUPERVISOR` and `SUPERVISOR_TOKEN`) [tests/components/hassio/test_init.py:93]().
2.  **Config Entry Management**: It creates or updates a `ConfigEntry` for the `hassio` domain, storing configuration and user information [homeassistant/components/hassio/__init__.py:202-215]().
3.  **System User Creation**: A dedicated system user named `HASSIO_USER_NAME` (default "Supervisor") is created if it doesn't exist, and assigned to admin privileges (`GROUP_ID_ADMIN`) [homeassistant/components/hassio/__init__.py:19-20,202-216](). This user is used for Supervisor-initiated actions within Home Assistant.
4.  **Data Update Coordinators**: Several `DataUpdateCoordinator` instances are set up to periodically fetch information from the Supervisor [homeassistant/components/hassio/__init__.py:86-106](), including:
    *   `HassioMainDataUpdateCoordinator` [homeassistant/components/hassio/__init__.py:88]: Fetches general Supervisor, Home Assistant, Host, OS, and Network information.
    *   `HassioAddOnDataUpdateCoordinator` [homeassistant/components/hassio/__init__.py:87]: Fetches information about installed add-ons.
    *   `HassioStatsDataUpdateCoordinator` [homeassistant/components/hassio/__init__.py:89]: Fetches CPU and memory statistics for Home Assistant and add-ons.
    *   `SupervisorJobsCoordinator` [homeassistant/components/hassio/__init__.py:93]: Monitors ongoing Supervisor jobs.
    *   `SupervisorIssuesCoordinator` [homeassistant/components/hassio/__init__.py:92]: Tracks issues reported by the Supervisor.
5.  **Platform Setup**: It loads various entity platforms, including `binary_sensor`, `sensor`, `switch`, and `update` [homeassistant/components/hassio/__init__.py:47-56](), to expose Supervisor-related information and controls as Home Assistant entities.
6.  **Views and Services**: It registers HTTP views for ingress [homeassistant/components/hassio/ingress.py:117](), discovery [homeassistant/components/hassio/discovery.py:1](), and authentication [homeassistant/components/hassio/auth.py:59](), and sets up Supervisor-related services [homeassistant/components/hassio/services.py:1]().
7.  **WebSocket API**: It loads the Supervisor-specific WebSocket API handlers [homeassistant/components/hassio/websocket_api.py:1]().

```mermaid
graph TD
    A["HomeAssistant Core Startup"] --> B["async_setup_component(hass, DOMAIN, ...)"]
    B --> C["get_supervisor_connection(hass)"]
    C --> D["_async_get_or_create_supervisor_user(...)"]
    D --> E["Initialize DataUpdateCoordinators"]
    E --> F["Load Platforms: binary_sensor, sensor, switch, update"]
    F --> G["Register Views & WebSocket API"]
    G --> H["Hassio Integration Ready"]

    subgraph "Supervisor API Interaction"
        C -->| "aiohasupervisor / Unix Socket" | I["Supervisor Container"]
        E -->| "Poll state/stats" | I
        G -->| "Proxy/Ingress" | I
    end

    subgraph "Data Update Coordinators"
        E --> E1["HassioMainDataUpdateCoordinator"]
        E --> E2["HassioAddOnDataUpdateCoordinator"]
        E --> E3["HassioStatsDataUpdateCoordinator"]
        E --> E4["SupervisorJobsCoordinator"]
        E --> E5["SupervisorIssuesCoordinator"]
    end
```
**Diagram: `hassio` Component Setup Flow**
Sources: [homeassistant/components/hassio/__init__.py:1-120](), [homeassistant/components/hassio/handler.py:176-189](), [tests/components/hassio/test_init.py:93](), [homeassistant/components/hassio/__init__.py:202-215]()

### Supervisor API Client

The `SupervisorClient` from the `aiohasupervisor` library and the custom `HassIO` wrapper class [homeassistant/components/hassio/handler.py:72-150]() are used to communicate with the Supervisor REST and WebSocket APIs. 
- `SupervisorConnection` determines whether to route requests over a Unix domain socket (`SUPERVISOR_SOCKET`) or via HTTP using `SUPERVISOR_TOKEN` [homeassistant/components/hassio/handler.py:51-69,176-188]().
- `HassIO.send_command` sends authenticated commands with appropriate headers (`X-Hass-Source`) and handles error responses [homeassistant/components/hassio/handler.py:79-150]().

### Ingress Proxying

The `hassio` component provides an ingress proxy service, allowing users to access add-on web interfaces directly through the Home Assistant frontend without exposing raw add-on ports to external network interfaces.

- `HassIOIngress` view dispatches requests to WebSocket and HTTP proxy methods [homeassistant/components/hassio/ingress.py]() depending on the client's request protocol.
- It injects authentication tokens and route headers (`X-Ingress-Path`, `X-Supervisor-Token`) to ensure secure data exchange between the add-on container and the client browser session.

### Hardware Boards and Onboarding

The `hassio` component integrates deeply with Home Assistant's onboarding sequence:
- `InstallationTypeOnboardingView` detects whether Home Assistant is running under the Supervisor [homeassistant/components/onboarding/views.py:120-146]().
- The `HARDWARE_INTEGRATIONS` map correlates machine identifiers (e.g., `green`, `yellow`, `rpi4`) with official hardware-specific support components [homeassistant/components/hassio/__init__.py:179-194]().

### Add-ons and Update Entities

Add-ons managed by the Supervisor are exposed as Home Assistant update entities (`SupervisorCoreUpdateEntity`, `SupervisorSupervisorUpdateEntity`, and add-on update wrappers) [homeassistant/components/hassio/update.py](). Users can trigger updates, monitor release notes, and automate backup configurations prior to applying updates [tests/components/hassio/test_update.py:156-181]().

Sources: [homeassistant/components/hassio/__init__.py:1-120](), [tests/components/hassio/test_init.py:93](), [homeassistant/components/hassio/handler.py:51-188](), [homeassistant/components/onboarding/views.py:120-146]()

---

## Marketplace for Custom Components and Repositories

While Home Assistant Core manages official integrations natively, the broader ecosystem incorporates a "marketplace" model via community solutions such as HACS (Home Assistant Community Store) and supervisor-backed repositories.

### Custom Integrations, Themes, and Templates
- **Custom Integrations**: Placed within the `custom_components/` directory, loaded dynamically during bootstrap. Development safeguards like `hassfest` validate dependency graphs and manifest structures.
- **Themes & Dashboard Resources**: Handled via the `frontend` component and associated storage helpers, allowing users to load community-sourced styles and Lovelace cards.
- **Templates**: Extended Jinja2 environments loaded via core configuration modules.

Sources: [script/hassfest/dependencies.py:1-367](), [homeassistant/components/frontend/__init__.py:1]()

---

# Page: Major Protocol Integrations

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

# Page: MQTT Integration

# MQTT Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [homeassistant/components/mqtt/__init__.py](homeassistant/components/mqtt/__init__.py)
- [homeassistant/components/mqtt/abbreviations.py](homeassistant/components/mqtt/abbreviations.py)
- [homeassistant/components/mqtt/alarm_control_panel.py](homeassistant/components/mqtt/alarm_control_panel.py)
- [homeassistant/components/mqtt/binary_sensor.py](homeassistant/components/mqtt/binary_sensor.py)
- [homeassistant/components/mqtt/button.py](homeassistant/components/mqtt/button.py)
- [homeassistant/components/mqtt/camera.py](homeassistant/components/mqtt/camera.py)
- [homeassistant/components/mqtt/client.py](homeassistant/components/mqtt/client.py)
- [homeassistant/components/mqtt/climate.py](homeassistant/components/mqtt/climate.py)
- [homeassistant/components/mqtt/config_flow.py](homeassistant/components/mqtt/config_flow.py)
- [homeassistant/components/mqtt/config_integration.py](homeassistant/components/mqtt/config_integration.py)
- [homeassistant/components/mqtt/const.py](homeassistant/components/mqtt/const.py)
- [homeassistant/components/mqtt/cover.py](homeassistant/components/mqtt/cover.py)
- [homeassistant/components/mqtt/debug_info.py](homeassistant/components/mqtt/debug_info.py)
- [homeassistant/components/mqtt/device_automation.py](homeassistant/components/mqtt/device_automation.py)
- [homeassistant/components/mqtt/device_tracker.py](homeassistant/components/mqtt/device_tracker.py)
- [homeassistant/components/mqtt/device_trigger.py](homeassistant/components/mqtt/device_trigger.py)
- [homeassistant/components/mqtt/discovery.py](homeassistant/components/mqtt/discovery.py)
- [homeassistant/components/mqtt/entity.py](homeassistant/components/mqtt/entity.py)
- [homeassistant/components/mqtt/fan.py](homeassistant/components/mqtt/fan.py)
- [homeassistant/components/mqtt/humidifier.py](homeassistant/components/mqtt/humidifier.py)
- [homeassistant/components/mqtt/light/schema_basic.py](homeassistant/components/mqtt/light/schema_basic.py)
- [homeassistant/components/mqtt/light/schema_json.py](homeassistant/components/mqtt/light/schema_json.py)
- [homeassistant/components/mqtt/light/schema_template.py](homeassistant/components/mqtt/light/schema_template.py)
- [homeassistant/components/mqtt/lock.py](homeassistant/components/mqtt/lock.py)
- [homeassistant/components/mqtt/models.py](homeassistant/components/mqtt/models.py)
- [homeassistant/components/mqtt/number.py](homeassistant/components/mqtt/number.py)
- [homeassistant/components/mqtt/select.py](homeassistant/components/mqtt/select.py)
- [homeassistant/components/mqtt/sensor.py](homeassistant/components/mqtt/sensor.py)
- [homeassistant/components/mqtt/siren.py](homeassistant/components/mqtt/siren.py)
- [homeassistant/components/mqtt/strings.json](homeassistant/components/mqtt/strings.json)
- [homeassistant/components/mqtt/subscription.py](homeassistant/components/mqtt/subscription.py)
- [homeassistant/components/mqtt/switch.py](homeassistant/components/mqtt/switch.py)
- [homeassistant/components/mqtt/tag.py](homeassistant/components/mqtt/tag.py)
- [homeassistant/components/mqtt/util.py](homeassistant/components/mqtt/util.py)
- [homeassistant/components/mqtt/valve.py](homeassistant/components/mqtt/valve.py)
- [homeassistant/components/mqtt/water_heater.py](homeassistant/components/mqtt/water_heater.py)
- [homeassistant/components/nest/device_trigger.py](homeassistant/components/nest/device_trigger.py)
- [homeassistant/components/netatmo/device_trigger.py](homeassistant/components/netatmo/device_trigger.py)
- [homeassistant/components/shelly/device_trigger.py](homeassistant/components/shelly/device_trigger.py)
- [homeassistant/components/shelly/logbook.py](homeassistant/components/shelly/logbook.py)
- [homeassistant/components/tasmota/__init__.py](homeassistant/components/tasmota/__init__.py)
- [homeassistant/components/tasmota/binary_sensor.py](homeassistant/components/tasmota/binary_sensor.py)
- [homeassistant/components/tasmota/camera.py](homeassistant/components/tasmota/camera.py)
- [homeassistant/components/tasmota/config_flow.py](homeassistant/components/tasmota/config_flow.py)
- [homeassistant/components/tasmota/const.py](homeassistant/components/tasmota/const.py)
- [homeassistant/components/tasmota/cover.py](homeassistant/components/tasmota/cover.py)
- [homeassistant/components/tasmota/device_automation.py](homeassistant/components/tasmota/device_automation.py)
- [homeassistant/components/tasmota/device_trigger.py](homeassistant/components/tasmota/device_trigger.py)
- [homeassistant/components/tasmota/discovery.py](homeassistant/components/tasmota/discovery.py)
- [homeassistant/components/tasmota/entity.py](homeassistant/components/tasmota/entity.py)
- [homeassistant/components/tasmota/fan.py](homeassistant/components/tasmota/fan.py)
- [homeassistant/components/tasmota/light.py](homeassistant/components/tasmota/light.py)
- [homeassistant/components/tasmota/manifest.json](homeassistant/components/tasmota/manifest.json)
- [homeassistant/components/tasmota/sensor.py](homeassistant/components/tasmota/sensor.py)
- [homeassistant/components/tasmota/strings.json](homeassistant/components/tasmota/strings.json)
- [homeassistant/components/tasmota/switch.py](homeassistant/components/tasmota/switch.py)
- [tests/components/mqtt/conftest.py](tests/components/mqtt/conftest.py)
- [tests/components/mqtt/test_alarm_control_panel.py](tests/components/mqtt/test_alarm_control_panel.py)
- [tests/components/mqtt/test_binary_sensor.py](tests/components/mqtt/test_binary_sensor.py)
- [tests/components/mqtt/test_button.py](tests/components/mqtt/test_button.py)
- [tests/components/mqtt/test_camera.py](tests/components/mqtt/test_camera.py)
- [tests/components/mqtt/test_client.py](tests/components/mqtt/test_client.py)
- [tests/components/mqtt/test_climate.py](tests/components/mqtt/test_climate.py)
- [tests/components/mqtt/test_config_flow.py](tests/components/mqtt/test_config_flow.py)
- [tests/components/mqtt/test_cover.py](tests/components/mqtt/test_cover.py)
- [tests/components/mqtt/test_device_tracker.py](tests/components/mqtt/test_device_tracker.py)
- [tests/components/mqtt/test_device_trigger.py](tests/components/mqtt/test_device_trigger.py)
- [tests/components/mqtt/test_discovery.py](tests/components/mqtt/test_discovery.py)
- [tests/components/mqtt/test_fan.py](tests/components/mqtt/test_fan.py)
- [tests/components/mqtt/test_humidifier.py](tests/components/mqtt/test_humidifier.py)
- [tests/components/mqtt/test_init.py](tests/components/mqtt/test_init.py)
- [tests/components/mqtt/test_light.py](tests/components/mqtt/test_light.py)
- [tests/components/mqtt/test_light_json.py](tests/components/mqtt/test_light_json.py)
- [tests/components/mqtt/test_light_template.py](tests/components/mqtt/test_light_template.py)
- [tests/components/mqtt/test_lock.py](tests/components/mqtt/test_lock.py)
- [tests/components/mqtt/test_mixins.py](tests/components/mqtt/test_mixins.py)
- [tests/components/mqtt/test_number.py](tests/components/mqtt/test_number.py)
- [tests/components/mqtt/test_scene.py](tests/components/mqtt/test_scene.py)
- [tests/components/mqtt/test_select.py](tests/components/mqtt/test_select.py)
- [tests/components/mqtt/test_sensor.py](tests/components/mqtt/test_sensor.py)
- [tests/components/mqtt/test_switch.py](tests/components/mqtt/test_switch.py)
- [tests/components/mqtt/test_tag.py](tests/components/mqtt/test_tag.py)
- [tests/components/mqtt/test_util.py](tests/components/mqtt/test_util.py)
- [tests/components/mqtt/test_valve.py](tests/components/mqtt/test_valve.py)
- [tests/components/mqtt/test_water_heater.py](tests/components/mqtt/test_water_heater.py)
- [tests/components/netatmo/test_device_trigger.py](tests/components/netatmo/test_device_trigger.py)
- [tests/components/shelly/test_device_trigger.py](tests/components/shelly/test_device_trigger.py)
- [tests/components/tasmota/conftest.py](tests/components/tasmota/conftest.py)
- [tests/components/tasmota/snapshots/test_sensor.ambr](tests/components/tasmota/snapshots/test_sensor.ambr)
- [tests/components/tasmota/test_binary_sensor.py](tests/components/tasmota/test_binary_sensor.py)
- [tests/components/tasmota/test_camera.py](tests/components/tasmota/test_camera.py)
- [tests/components/tasmota/test_common.py](tests/components/tasmota/test_common.py)
- [tests/components/tasmota/test_config_flow.py](tests/components/tasmota/test_config_flow.py)
- [tests/components/tasmota/test_cover.py](tests/components/tasmota/test_cover.py)
- [tests/components/tasmota/test_device_trigger.py](tests/components/tasmota/test_device_trigger.py)
- [tests/components/tasmota/test_discovery.py](tests/components/tasmota/test_discovery.py)
- [tests/components/tasmota/test_fan.py](tests/components/tasmota/test_fan.py)
- [tests/components/tasmota/test_init.py](tests/components/tasmota/test_init.py)
- [tests/components/tasmota/test_light.py](tests/components/tasmota/test_light.py)
- [tests/components/tasmota/test_sensor.py](tests/components/tasmota/test_sensor.py)
- [tests/components/tasmota/test_switch.py](tests/components/tasmota/test_switch.py)

</details>



## Purpose and Scope

The MQTT Integration provides comprehensive support for MQTT protocol communication within Home Assistant, enabling automatic device discovery, entity creation, and real-time messaging. This document covers the core MQTT client architecture (`AsyncMQTTClient` and `paho-mqtt` wrapper), the discovery system (`abbreviations.py`, `TOPIC_MATCHER`, and entity creation), message templating via `MqttValueTemplate` and `MqttCommandTemplate`, subscription management with debouncing, and entity creation across supported platforms such as sensors and climate devices.

Sources: [homeassistant/components/mqtt/__init__.py:1-100](), [homeassistant/components/mqtt/client.py:1-125]()

## Architecture Overview

The MQTT integration is built around several interconnected subsystems that handle client connectivity, device discovery, entity management, and configuration.

```mermaid
graph TB
    subgraph "MQTT Integration Core"
        INIT["homeassistant/components/mqtt/__init__.py"]
        CLIENT["homeassistant/components/mqtt/client.py"]
        DISCOVERY["homeassistant/components/mqtt/discovery.py"]
        MODELS["homeassistant/components/mqtt/models.py"]
    end

    subgraph "Configuration & Setup"
        CONFIG_FLOW["homeassistant/components/mqtt/config_flow.py"]
        CONFIG_INT["homeassistant/components/mqtt/config_integration.py"]
        UTIL["homeassistant/components/mqtt/util.py"]
    end

    subgraph "Entity Framework"
        ENTITY["homeassistant/components/mqtt/entity.py"]
        SUBSCRIPTION["homeassistant/components/mqtt/subscription.py"]
        SCHEMAS["homeassistant/components/mqtt/schemas.py"]
    end

    INIT --> CLIENT
    INIT --> DISCOVERY
    INIT --> CONFIG_FLOW
    
    CLIENT --> MODELS
    CLIENT --> SUBSCRIPTION
    
    DISCOVERY --> ENTITY
    DISCOVERY --> SCHEMAS
    
    CONFIG_FLOW --> CLIENT
    CONFIG_INT --> INIT
```

Sources: [homeassistant/components/mqtt/__init__.py:1-118](), [homeassistant/components/mqtt/client.py:1-93](), [homeassistant/components/mqtt/discovery.py:1-68]()

## MQTT Client System

The `MQTT` class in `client.py` serves as the core client implementation, wrapping `paho-mqtt` and providing an asynchronous interface for Home Assistant.

### Client Architecture and Code Entity Mapping

```mermaid
graph TB
    subgraph "Natural Language Space: Client & Connectivity"
        NS_CLIENT["MQTT Client Core"]
        NS_SUB["Subscription Manager"]
        NS_PUB["Message Publisher"]
    end

    subgraph "Code Entity Space: Client Implementation"
        MQTT_CLASS["MQTT class in homeassistant/components/mqtt/client.py"]
        ASYNC_CLIENT["AsyncMQTTClient in homeassistant/components/mqtt/async_client.py"]
        PAHO_CLIENT["paho.mqtt.client library"]
        SUB_DEBOUNCER["EnsureJobAfterCooldown in homeassistant/components/mqtt/util.py"]
        ASYNC_PUBLISH["async_publish function in homeassistant/components/mqtt/client.py"]
    end

    NS_CLIENT --> MQTT_CLASS
    MQTT_CLASS --> ASYNC_CLIENT
    ASYNC_CLIENT --> PAHO_CLIENT

    NS_SUB --> SUB_DEBOUNCER
    NS_PUB --> ASYNC_PUBLISH
```

### Key Client Components

- **`AsyncMQTTClient`**: A specialized wrapper for the `paho.mqtt.client` that integrates with the Home Assistant event loop. It handles socket monitoring and packet reading (up to `MAX_PACKETS_TO_READ` per cycle) [homeassistant/components/mqtt/client.py:54-54]().
- **Subscription Management**: Subscriptions are managed with debouncing to avoid flooding the broker. The `INITIAL_SUBSCRIBE_COOLDOWN` (0.5s) and `SUBSCRIBE_COOLDOWN` (0.1s) control the grouping of subscription requests [homeassistant/components/mqtt/client.py:109-111]().
- **Buffer Management**: The client attempts to set a receive buffer size of 8MiB (`PREFERRED_BUFFER_SIZE`) to handle bursts of discovery or state messages [homeassistant/components/mqtt/client.py:99-99]().
- **Publishing**: The `async_publish` function validates topics and encodes payloads based on the configured encoding (defaulting to UTF-8) [homeassistant/components/mqtt/client.py:150-195]().

Sources: [homeassistant/components/mqtt/client.py:54-215](), [homeassistant/components/mqtt/models.py:82-91]()

## Discovery System

The discovery system automatically configures entities by listening to configuration topics, typically under the `homeassistant/` prefix.

### Discovery Topic Parsing
Topics are parsed using `TOPIC_MATCHER`, which extracts the component (platform), `node_id`, and `object_id` [homeassistant/components/mqtt/discovery.py:75-78]().
Example: `homeassistant/sensor/node1/temp_sensor/config`

### Abbreviation Expansion
To reduce MQTT payload size, discovery supports extensive abbreviations. These are expanded in `_replace_all_abbreviations` using maps defined in `abbreviations.py` [homeassistant/components/mqtt/discovery.py:208-214]().

| Abbreviation | Expanded Key |
|--------------|--------------|
| `dev`        | `device`     |
| `stat_t`     | `state_topic`|
| `cmd_t`      | `command_topic`|
| `avty`       | `availability`|
| `pl_on`      | `payload_on` |

Sources: [homeassistant/components/mqtt/discovery.py:33-78](), [homeassistant/components/mqtt/abbreviations.py:1-50]()

### Discovery Flow and Code Mapping

```mermaid
graph TD
    subgraph "Natural Language Space"
        NS_DISC["MQTT Discovery Message"]
        NS_PARSE["Topic & Payload Parsing"]
        NS_ENTITY["Entity Instantiation"]
    end

    subgraph "Code Entity Space"
        TOPIC_MATCHER["TOPIC_MATCHER regex in homeassistant/components/mqtt/discovery.py"]
        REPLACE_ABBREV["_replace_all_abbreviations in homeassistant/components/mqtt/discovery.py"]
        SCHEMA_VAL["DEVICE_DISCOVERY_SCHEMA in homeassistant/components/mqtt/schemas.py"]
        SETUP_ENTITY["async_setup_entity_entry_helper in homeassistant/components/mqtt/entity.py"]
    end

    NS_DISC --> TOPIC_MATCHER
    TOPIC_MATCHER --> REPLACE_ABBREV
    REPLACE_ABBREV --> SCHEMA_VAL
    SCHEMA_VAL --> SETUP_ENTITY
```

Sources: [homeassistant/components/mqtt/discovery.py:75-214](), [homeassistant/components/mqtt/entity.py:1-60]()

### Tasmota as an MQTT-Discovery Consumer

Tasmota devices are a common source of MQTT discovery messages. When a Tasmota device is configured to use Home Assistant's MQTT discovery, it publishes configuration payloads to topics like `homeassistant/sensor/tasmota_device_id/sensor_name/config`. These payloads contain information about the device and its entities.

The MQTT integration processes these messages:
1. **Topic Parsing**: The `TOPIC_MATCHER` identifies `sensor` as the component, `tasmota_device_id` as the `node_id`, and `sensor_name` as the `object_id` [homeassistant/components/mqtt/discovery.py:75-78]().
2. **Payload Processing**: The JSON payload is parsed, abbreviations are expanded via `_replace_all_abbreviations`, and the schema is validated [homeassistant/components/mqtt/discovery.py:208-214]().
3. **Entity Creation**: Home Assistant then creates corresponding entities (e.g., `sensor.tasmota_device_id_sensor_name`) and registers them through platform setup helpers.

Sources: [homeassistant/components/mqtt/discovery.py:75-214]()

## Template Processing

MQTT entities use specialized template classes to handle data transformation between Home Assistant and MQTT payloads.

### Template Classes

- **`MqttValueTemplate`**: Used for incoming data (e.g., `state_topic`). It uses `async_render_with_possible_json_value` to process payloads, providing a `value_json` variable if the payload is valid JSON [homeassistant/components/mqtt/models.py:90-95]().
- **`MqttCommandTemplate`**: Used for outgoing commands (e.g., `command_topic`). It renders the template with the provided `value` and optional variables [homeassistant/components/mqtt/models.py:90-95]().

### Template Context and Variables
Both template types have access to:
- `value`: The raw payload or command.
- `entity_id`: The ID of the entity.
- `name`: The name of the entity.
- `this`: The current state of the entity [tests/components/mqtt/test_init.py:101-115]().

Sources: [homeassistant/components/mqtt/models.py:90-95](), [tests/components/mqtt/test_init.py:101-115]()

## Entity Creation and Management

Entities are created either via discovery or manual YAML configuration. All MQTT entities inherit from `MqttEntity` [homeassistant/components/mqtt/entity.py:1-60]().

### Platform Implementation Example: Sensor
The `MqttSensor` class [homeassistant/components/mqtt/sensor.py:191-193]() demonstrates typical entity behavior:
1. **Subscription**: Subscribes to `state_topic` via `EntitySubscription`.
2. **Data Processing**: Uses `MqttValueTemplate` to parse incoming messages.
3. **Expiration**: Supports `expire_after` to set the state to `unavailable` if no update is received within a timeout [homeassistant/components/mqtt/sensor.py:81-81]().
4. **Attributes**: Blocks certain attributes from being overwritten by MQTT JSON attributes (e.g., `last_reset`, `state_class`) [homeassistant/components/mqtt/sensor.py:64-69]().

### Subscription Management
Subscriptions are handled by `EntitySubscription` which tracks the topic, QoS, and the message callback [homeassistant/components/mqtt/subscription.py:100-106](). Subscriptions are automatically cleaned up when the entity is removed using `async_unsubscribe_topics`.

Sources: [homeassistant/components/mqtt/sensor.py:64-193](), [homeassistant/components/mqtt/subscription.py:100-106]()

## Configuration and Setup

The integration supports UI configuration through `ConfigFlow` and manual YAML.

### Config Flow Steps
1. **Broker Configuration**: Host, port, username, password, and protocol version (`PROTOCOL_31`, `PROTOCOL_311`, or `PROTOCOL_5`) [homeassistant/components/mqtt/config_flow.py:23-35]().
2. **Certificate Management**: Supports CA certificates, client certificates, and private keys for TLS. It validates certificate/key pairs during setup [homeassistant/components/mqtt/config_flow.py:16-23]().
3. **Advanced Options**: Includes birth/will messages, keepalive intervals, and WebSocket settings (headers/path) [homeassistant/components/mqtt/config_flow.py:148-175]().

Sources: [homeassistant/components/mqtt/config_flow.py:1-200](), [homeassistant/components/mqtt/client.py:53-82]()

---

# Page: ZHA (Zigbee) Integration

# ZHA (Zigbee) Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [homeassistant/components/deconz/alarm_control_panel.py](homeassistant/components/deconz/alarm_control_panel.py)
- [homeassistant/components/deconz/binary_sensor.py](homeassistant/components/deconz/binary_sensor.py)
- [homeassistant/components/deconz/climate.py](homeassistant/components/deconz/climate.py)
- [homeassistant/components/deconz/const.py](homeassistant/components/deconz/const.py)
- [homeassistant/components/deconz/cover.py](homeassistant/components/deconz/cover.py)
- [homeassistant/components/deconz/deconz_event.py](homeassistant/components/deconz/deconz_event.py)
- [homeassistant/components/deconz/fan.py](homeassistant/components/deconz/fan.py)
- [homeassistant/components/deconz/light.py](homeassistant/components/deconz/light.py)
- [homeassistant/components/deconz/lock.py](homeassistant/components/deconz/lock.py)
- [homeassistant/components/deconz/manifest.json](homeassistant/components/deconz/manifest.json)
- [homeassistant/components/deconz/number.py](homeassistant/components/deconz/number.py)
- [homeassistant/components/deconz/scene.py](homeassistant/components/deconz/scene.py)
- [homeassistant/components/deconz/sensor.py](homeassistant/components/deconz/sensor.py)
- [homeassistant/components/deconz/services.yaml](homeassistant/components/deconz/services.yaml)
- [homeassistant/components/deconz/siren.py](homeassistant/components/deconz/siren.py)
- [homeassistant/components/deconz/switch.py](homeassistant/components/deconz/switch.py)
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
- [tests/components/deconz/conftest.py](tests/components/deconz/conftest.py)
- [tests/components/deconz/test_alarm_control_panel.py](tests/components/deconz/test_alarm_control_panel.py)
- [tests/components/deconz/test_binary_sensor.py](tests/components/deconz/test_binary_sensor.py)
- [tests/components/deconz/test_climate.py](tests/components/deconz/test_climate.py)
- [tests/components/deconz/test_cover.py](tests/components/deconz/test_cover.py)
- [tests/components/deconz/test_deconz_event.py](tests/components/deconz/test_deconz_event.py)
- [tests/components/deconz/test_device_trigger.py](tests/components/deconz/test_device_trigger.py)
- [tests/components/deconz/test_fan.py](tests/components/deconz/test_fan.py)
- [tests/components/deconz/test_light.py](tests/components/deconz/test_light.py)
- [tests/components/deconz/test_lock.py](tests/components/deconz/test_lock.py)
- [tests/components/deconz/test_number.py](tests/components/deconz/test_number.py)
- [tests/components/deconz/test_scene.py](tests/components/deconz/test_scene.py)
- [tests/components/deconz/test_sensor.py](tests/components/deconz/test_sensor.py)
- [tests/components/deconz/test_siren.py](tests/components/deconz/test_siren.py)
- [tests/components/deconz/test_switch.py](tests/components/deconz/test_switch.py)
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



## Purpose and Scope

The ZHA (Zigbee Home Automation) integration provides local control of Zigbee devices through a Zigbee coordinator (USB dongle or network-attached device). ZHA uses the `zigpy` library to communicate with various radio types (EZSP, ZNP, deCONZ, XBee, ZiGate) and creates Home Assistant entities for discovered Zigbee devices. This page documents the integration's architecture, radio management, configuration flow with migration support, ZCL cluster-to-entity mapping, device trigger system, and entity creation from Zigbee devices, alongside the deCONZ alternative integration.

For general integration framework patterns, see [Integration Architecture and Lifecycle](5.1). For MQTT-based Zigbee solutions (like Zigbee2MQTT), see [MQTT Integration](6.1).

Sources: `[homeassistant/components/zha/manifest.json:1-155]()`, `[homeassistant/components/zha/__init__.py:1-38]()`

---

## Architecture Overview

The ZHA integration bridges the `zigpy` library ecosystem with Home Assistant's entity model using a proxy-based architecture.

### System Component Diagram

Title: ZHA Component Hierarchy and Code Entities
```mermaid
graph TB
    subgraph "Discovery Layer"
        USB_DISC["USB Discovery<br/>homeassistant/components/zha/manifest.json"]
        ZEROCONF_DISC["Zeroconf Discovery<br/>homeassistant/components/zha/manifest.json"]
    end
    
    subgraph "Configuration Flow"
        CONFIG_FLOW["ZhaConfigFlowHandler<br/>homeassistant/components/zha/config_flow.py"]
        RADIO_MGR["ZhaRadioManager<br/>homeassistant/components/zha/radio_manager.py"]
        MIGRATION["Migration Support<br/>BaseZhaFlow"]
    end
    
    subgraph "Core ZHA Layer"
        GATEWAY["Gateway (zigpy)<br/>zha.application.gateway"]
        APP_CONTROLLER["ControllerApplication<br/>zigpy.application"]
        ZHA_DATA["HAZHAData<br/>homeassistant/components/zha/helpers.py"]
        GATEWAY_PROXY["ZHAGatewayProxy<br/>homeassistant/components/zha/helpers.py"]
    end
    
    subgraph "Device Management"
        DEVICE_PROXY["ZHADeviceProxy<br/>homeassistant/components/zha/helpers.py"]
        ENTITY_DATA["EntityData<br/>homeassistant/components/zha/helpers.py"]
        TRIGGER_CACHE["device_trigger_cache<br/>Dict[device_id, triggers]"]
    end
    
    subgraph "Entity Platforms"
        SENSOR["SensorPlatform<br/>homeassistant/components/zha/sensor.py"]
        LIGHT["LightPlatform<br/>homeassistant/components/zha/light.py"]
        SWITCH["SwitchPlatform<br/>homeassistant/components/zha/switch.py"]
        CLIMATE["ClimatePlatform<br/>homeassistant/components/zha/climate.py"]
    end
    
    subgraph "Base Classes"
        ZHA_ENTITY["ZHAEntity<br/>homeassistant/components/zha/entity.py"]
    end
    
    USB_DISC --> CONFIG_FLOW
    ZEROCONF_DISC --> CONFIG_FLOW
    CONFIG_FLOW --> RADIO_MGR
    CONFIG_FLOW --> MIGRATION
    
    RADIO_MGR --> APP_CONTROLLER
    APP_CONTROLLER --> GATEWAY
    
    GATEWAY --> ZHA_DATA
    ZHA_DATA --> GATEWAY_PROXY
    
    GATEWAY_PROXY --> DEVICE_PROXY
    DEVICE_PROXY --> ENTITY_DATA
    DEVICE_PROXY --> TRIGGER_CACHE
    
    ENTITY_DATA --> SENSOR
    ENTITY_DATA --> LIGHT
    ENTITY_DATA --> SWITCH
    ENTITY_DATA --> CLIMATE
    
    SENSOR --> ZHA_ENTITY
    LIGHT --> ZHA_ENTITY
    SWITCH --> ZHA_ENTITY
    CLIMATE --> ZHA_ENTITY
```

**Architecture Overview**: ZHA discovers Zigbee coordinators via USB or Zeroconf (`[homeassistant/components/zha/manifest.json:27-154]()`), then guides users through a configuration flow that can form new networks or migrate existing ones (`[homeassistant/components/zha/config_flow.py:138-200]()`). The `ZhaRadioManager` (`[homeassistant/components/zha/radio_manager.py:55-65]()`) interfaces with `zigpy`'s `ControllerApplication` (`[tests/components/zha/test_config_flow.py:15-116]()`) to manage the radio hardware. The `Gateway` (`[homeassistant/components/zha/__init__.py:10-180]`) handles Zigbee network operations. `ZHAGatewayProxy` and `ZHADeviceProxy` (`[homeassistant/components/zha/helpers.py:50-60]()`) wrap these objects for Home Assistant, creating `EntityData` objects that feed into platform-specific entity classes, all inheriting from `ZHAEntity` (`[homeassistant/components/zha/entity.py:35-42]()`).

Sources: `[homeassistant/components/zha/__init__.py:10-186]()`, `[homeassistant/components/zha/config_flow.py:134-200]()`, `[homeassistant/components/zha/helpers.py:47-60]()`, `[homeassistant/components/zha/entity.py:35-42]()`, `[tests/components/zha/test_config_flow.py:15-116]()`

---

## Radio Manager and zigpy Integration

### ZhaRadioManager

The `ZhaRadioManager` class manages the Zigbee coordinator hardware and interfaces with the `zigpy` library.

Title: Radio Management and zigpy Interaction
```mermaid
graph TB
    subgraph "Radio Manager Flow"
        RADIO_MGR["ZhaRadioManager<br/>homeassistant/components/zha/radio_manager.py"]
        DETECT["detect_radio_type()<br/>probe radios"]
        CREATE_APP["create_zigpy_app()<br/>homeassistant/components/zha/__init__.py"]
        RESTORE["restore_backup()<br/>zigpy.backups"]
    end
    
    subgraph "Radio Types"
        EZSP["RadioType.ezsp<br/>bellows"]
        ZNP["RadioType.znp<br/>zigpy-znp"]
        DECONZ["RadioType.deconz<br/>zigpy-deconz"]
        XBEE["RadioType.xbee<br/>zigpy-xbee"]
        ZIGATE["RadioType.zigate<br/>zigpy-zigate"]
    end
    
    subgraph "zigpy Layer"
        APP["ControllerApplication<br/>zigpy.application"]
        BACKUPS["BackupManager<br/>zigpy.backups"]
        STATE["app.state<br/>zigpy.config"]
    end
    
    RADIO_MGR --> DETECT
    DETECT --> EZSP
    DETECT --> ZNP
    DETECT --> DECONZ
    DETECT --> XBEE
    DETECT --> ZIGATE
    
    CREATE_APP --> APP
    APP --> BACKUPS
    APP --> STATE
```

**Radio Manager**: `ZhaRadioManager` handles all interactions with the Zigbee coordinator. Key behaviors include:
- **`from_config_entry()`**: Initializes the manager from existing configuration records (`[homeassistant/components/zha/__init__.py:185-186]()`).
- **`create_zigpy_app(connect=True|False)`**: Creates a `zigpy.application.ControllerApplication` instance (`[tests/components/zha/test_config_flow.py:15-122]()`) as an asynchronous context manager, used for both configuration setup and runtime (`[homeassistant/components/zha/__init__.py:188-190]()`).
- **Radio Type Probing**: Uses the `zigpy` ecosystem's probe methods (`ControllerApplication.probe`) to identify connected hardware and firmware types (`[tests/components/zha/test_config_flow.py:61-64]()`).

Sources: `[homeassistant/components/zha/__init__.py:153-186]()`, `[homeassistant/components/zha/radio_manager.py:55-65]()`, `[tests/components/zha/test_config_flow.py:61-122]()`

---

## Discovery and Configuration Flow

### Discovery Mechanisms

ZHA supports automatic discovery via USB and Zeroconf:
- **USB Discovery**: The manifest defines USB vendor/product ID (VID/PID) patterns for known coordinators like ConBee II/III, Sonoff, and SkyConnect (`[homeassistant/components/zha/manifest.json:27-120]()`).
- **Zeroconf Discovery**: Network-attached coordinators advertise via `_zigbee-coordinator._tcp.local.` or specific bonjour types (`[homeassistant/components/zha/manifest.json:121-154]()`).

Sources: `[homeassistant/components/zha/manifest.json:27-154]`, `[homeassistant/components/zha/config_flow.py:98-112]()`

### Configuration Flow Strategies & Migration Support

The `ZhaConfigFlowHandler` (`[homeassistant/components/zha/config_flow.py:68-120]`) implements a multi-path flow to handle new setups and adapter migrations:

| Strategy / Flow Step | Type | Description |
|----------------------|------|-------------|
| `MIGRATION_STRATEGY_RECOMMENDED` | Migration | Quickest option to migrate network settings to a new adapter (`[homeassistant/components/zha/config_flow.py:76-78]()`). |
| `SETUP_STRATEGY_RECOMMENDED` | Setup | Quickest option to create a brand-new Zigbee network (`[homeassistant/components/zha/config_flow.py:80-82]()`). |
| `FORMATION_FORM_NEW_NETWORK` | Formation | Erases adapter settings and provisions a fresh network (`[homeassistant/components/zha/config_flow.py:87-88]()`). |
| `FORMATION_REUSE_SETTINGS` | Formation | Imports settings from a stick previously used with alternative software (`[homeassistant/components/zha/config_flow.py:89-90]()`). |
| `FORMATION_CHOOSE_AUTOMATIC_BACKUP` | Formation | Restores network configurations from an automatic database backup (`[homeassistant/components/zha/config_flow.py:90-93]()`). |

Sources: `[homeassistant/components/zha/config_flow.py:68-95]()`, `[homeassistant/components/zha/strings.json:32-80]()`

---

## Integration Setup and Entity Creation

### Setup Sequence

The setup process initializes the radio manager, loads device triggers, initializes the gateway, and forwards platform setups.

Title: ZHA Startup Sequence and Platform Loading
```mermaid
sequenceDiagram
    participant HA as Home Assistant Core
    participant Init as async_setup_entry()<br/>__init__.py
    participant RadioMgr as ZhaRadioManager<br/>radio_manager.py
    participant Gateway as Gateway<br/>zha.application.gateway
    participant Platforms as Platform Setup<br/>sensor.py / light.py
    
    HA->>Init: Load ConfigEntry
    Init->>RadioMgr: ZhaRadioManager.from_config_entry()
    Init->>RadioMgr: create_zigpy_app(connect=False)
    RadioMgr-->>Init: app.devices
    
    Init->>Init: Cache Device Triggers (device_trigger_cache)
    Init->>Gateway: Gateway.async_from_config()
    Init->>Gateway: async_initialize()
    
    Init->>Platforms: async_forward_entry_setups()
    Platforms->>Platforms: sensor, light, switch, climate, etc.
```

**Setup Logic**:
1. **Trigger Caching**: Before connecting the radio, ZHA iterates through `app.devices` to cache automation triggers in `device_trigger_cache` (`[homeassistant/components/zha/__init__.py:188-200]()`).
2. **Gateway Initialization**: Instantiates and initializes `Gateway` (`[homeassistant/components/zha/__init__.py:180-181]()`) to run Zigpy application loops.
3. **Platform Forwarding**: Forwards setup to platforms defined in `PLATFORMS` (`[homeassistant/components/zha/__init__.py:97-116]()`), including `Platform.LIGHT`, `Platform.SENSOR`, and `Platform.SWITCH`.

Sources: `[homeassistant/components/zha/__init__.py:97-116]`, `[homeassistant/components/zha/__init__.py:150-200]()`

### ZCL Cluster-to-Entity Mapping

ZHA maps Zigbee Cluster Library (ZCL) clusters to Home Assistant entities using `EntityData` (`[homeassistant/components/zha/helpers.py:23-28]()`).
- **Base Class (`ZHAEntity`)**: Defined in `[homeassistant/components/zha/entity.py:35-42]()`, providing common state handling, availability checks via `_zha_state.available` (`[homeassistant/components/zha/entity.py:125-127]()`), state restoration (`RestoreEntity`), and device registry mapping (`[homeassistant/components/zha/entity.py:131-148]()`).
- **Sensor Platform**: `Sensor` (`[homeassistant/components/zha/sensor.py:98-100]()`) maps ZCL measurement attributes, units of measurement, device classes, and state classes, while validating expected extra attributes against `_EXTRA_STATE_ATTRIBUTES` (`[homeassistant/components/zha/sensor.py:35-75]()`).
- **Light Platform**: `Light` (`[homeassistant/components/zha/light.py:75-76]()`) maps color capabilities, brightness, and color modes (`ZHA_TO_HA_COLOR_MODE` / `HA_TO_ZHA_COLOR_MODE`, `[homeassistant/components/zha/light.py:40-48]()`) supporting transitions, color temperature in Kelvin (`[homeassistant/components/zha/light.py:151-157]()`), and effects.

Sources: `[homeassistant/components/zha/entity.py:35-148]`, `[homeassistant/components/zha/sensor.py:35-152]`, `[homeassistant/components/zha/light.py:40-111]()`

---

## Quirks and Device Trigger System

### Zigbee Quirks (`zha-device-handlers`)
ZHA uses a quirks framework (`zhaquirks`) to handle non-standard ZCL implementations across manufacturers.
- **Global Registry**: Quirks are registered globally via the `DEVICE_REGISTRY` (`[homeassistant/components/zha/__init__.py:12-12]()`).
- **Custom Paths**: Users can configure `CONF_CUSTOM_QUIRKS_PATH` to load local quirk definitions dynamically (`[homeassistant/components/zha/__init__.py:81-81]()`).

### Device Trigger System
ZHA provides automation triggers based on ZCL commands (e.g., remote control button presses) that do not map directly to standard state changes.
- **Trigger Resolution**: Uses `get_device_automation_triggers(dev)` to resolve available triggers provided by zigpy devices or quirks (`[homeassistant/components/zha/__init__.py:13-13]()`).
- **Startup Caching**: Triggers are cached in `device_trigger_cache` during `async_setup_entry` (`[homeassistant/components/zha/__init__.py:188-200]()`) to ensure automation editors can reference them even if battery-powered devices are asleep.

Sources: `[homeassistant/components/zha/__init__.py:12-13]`, `[homeassistant/components/zha/__init__.py:70-82]`, `[homeassistant/components/zha/__init__.py:185-200]()`

---

## deCONZ Integration (Alternative Zigbee Gateway)

While ZHA uses `zigpy` for direct Zigbee radio control, Home Assistant supports deCONZ as an alternative gateway integration communicating via the deCONZ REST API through the `pydeconz` library.

### deCONZ Architecture

Title: deCONZ Integration Architecture
```mermaid
graph TD
    subgraph "Home Assistant Core"
        HA_CORE["HomeAssistant Core"]
        DECONZ_INTEGRATION["deCONZ Integration<br/>homeassistant/components/deconz/__init__.py"]
        DECONZ_HUB["DeconzHub<br/>homeassistant/components/deconz/hub.py"]
        DECONZ_ENTITY["DeconzDevice<br/>homeassistant/components/deconz/entity.py"]
        DECONZ_LIGHT["DeconzLight<br/>homeassistant/components/deconz/light.py"]
        DECONZ_SENSOR["DeconzSensor<br/>homeassistant/components/deconz/sensor.py"]
    end

    subgraph "deCONZ Gateway"
        DECONZ_API["deCONZ REST API"]
        PYDECONZ["pydeconz library"]
        ZIGBEE_NETWORK["Zigbee Network<br/>(managed by deCONZ firmware)"]
    end

    HA_CORE -- "Config Flow" --> DECONZ_INTEGRATION
    DECONZ_INTEGRATION -- "Manages Connection" --> DECONZ_HUB
    DECONZ_HUB -- "Uses" --> PYDECONZ
    PYDECONZ -- "HTTP REST / WS" --> DECONZ_API
    DECONZ_API -- "Controls" --> ZIGBEE_NETWORK

    DECONZ_HUB -- "Creates Entities" --> DECONZ_ENTITY
    DECONZ_ENTITY -- "Specializes to" --> DECONZ_LIGHT
    DECONZ_ENTITY -- "Specializes to" --> DECONZ_SENSOR
```

### Key Differences from ZHA
- **Gateway-Centric**: deCONZ runs on dedicated hardware (ConBee/RaspBee) managed by Dresden Elektronik's firmware, exposing a REST/WebSocket API consumed by `pydeconz`. ZHA talks directly to the hardware using `zigpy`.
- **Discovery**: deCONZ discovers gateways via SSDP (`[homeassistant/components/deconz/manifest.json:13-18]()`).
- **Entity Mapping**: Maps REST resources to Home Assistant platforms. For example, `DeconzLight` (`[homeassistant/components/deconz/light.py:189-191]()`) and `DeconzSensor` (`[homeassistant/components/deconz/sensor.py:109-111]()`) inherit from `DeconzDevice`.

Sources: `[homeassistant/components/deconz/manifest.json:1-19]`, `[homeassistant/components/deconz/light.py:141-191]`, `[homeassistant/components/deconz/sensor.py:109-115]()`

---

# Page: Z-Wave JS Integration

# Z-Wave JS Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [homeassistant/components/automation/__init__.py](homeassistant/components/automation/__init__.py)
- [homeassistant/components/automation/config.py](homeassistant/components/automation/config.py)
- [homeassistant/components/automation/const.py](homeassistant/components/automation/const.py)
- [homeassistant/components/automation/entity.py](homeassistant/components/automation/entity.py)
- [homeassistant/components/automation/services.py](homeassistant/components/automation/services.py)
- [homeassistant/components/automation/trace.py](homeassistant/components/automation/trace.py)
- [homeassistant/components/mqtt/icons.json](homeassistant/components/mqtt/icons.json)
- [homeassistant/components/mqtt/triggers.yaml](homeassistant/components/mqtt/triggers.yaml)
- [homeassistant/components/script/__init__.py](homeassistant/components/script/__init__.py)
- [homeassistant/components/script/config.py](homeassistant/components/script/config.py)
- [homeassistant/components/script/trace.py](homeassistant/components/script/trace.py)
- [homeassistant/components/todo/trigger.py](homeassistant/components/todo/trigger.py)
- [homeassistant/components/trace/__init__.py](homeassistant/components/trace/__init__.py)
- [homeassistant/components/trace/const.py](homeassistant/components/trace/const.py)
- [homeassistant/components/trace/models.py](homeassistant/components/trace/models.py)
- [homeassistant/components/trace/util.py](homeassistant/components/trace/util.py)
- [homeassistant/components/trace/websocket_api.py](homeassistant/components/trace/websocket_api.py)
- [homeassistant/components/zwave_js/__init__.py](homeassistant/components/zwave_js/__init__.py)
- [homeassistant/components/zwave_js/addon.py](homeassistant/components/zwave_js/addon.py)
- [homeassistant/components/zwave_js/api.py](homeassistant/components/zwave_js/api.py)
- [homeassistant/components/zwave_js/binary_sensor.py](homeassistant/components/zwave_js/binary_sensor.py)
- [homeassistant/components/zwave_js/button.py](homeassistant/components/zwave_js/button.py)
- [homeassistant/components/zwave_js/climate.py](homeassistant/components/zwave_js/climate.py)
- [homeassistant/components/zwave_js/config_flow.py](homeassistant/components/zwave_js/config_flow.py)
- [homeassistant/components/zwave_js/const.py](homeassistant/components/zwave_js/const.py)
- [homeassistant/components/zwave_js/cover.py](homeassistant/components/zwave_js/cover.py)
- [homeassistant/components/zwave_js/device_action.py](homeassistant/components/zwave_js/device_action.py)
- [homeassistant/components/zwave_js/device_automation_helpers.py](homeassistant/components/zwave_js/device_automation_helpers.py)
- [homeassistant/components/zwave_js/device_condition.py](homeassistant/components/zwave_js/device_condition.py)
- [homeassistant/components/zwave_js/device_trigger.py](homeassistant/components/zwave_js/device_trigger.py)
- [homeassistant/components/zwave_js/discovery.py](homeassistant/components/zwave_js/discovery.py)
- [homeassistant/components/zwave_js/discovery_data_template.py](homeassistant/components/zwave_js/discovery_data_template.py)
- [homeassistant/components/zwave_js/entity.py](homeassistant/components/zwave_js/entity.py)
- [homeassistant/components/zwave_js/fan.py](homeassistant/components/zwave_js/fan.py)
- [homeassistant/components/zwave_js/helpers.py](homeassistant/components/zwave_js/helpers.py)
- [homeassistant/components/zwave_js/light.py](homeassistant/components/zwave_js/light.py)
- [homeassistant/components/zwave_js/lock.py](homeassistant/components/zwave_js/lock.py)
- [homeassistant/components/zwave_js/logbook.py](homeassistant/components/zwave_js/logbook.py)
- [homeassistant/components/zwave_js/manifest.json](homeassistant/components/zwave_js/manifest.json)
- [homeassistant/components/zwave_js/number.py](homeassistant/components/zwave_js/number.py)
- [homeassistant/components/zwave_js/select.py](homeassistant/components/zwave_js/select.py)
- [homeassistant/components/zwave_js/sensor.py](homeassistant/components/zwave_js/sensor.py)
- [homeassistant/components/zwave_js/services.py](homeassistant/components/zwave_js/services.py)
- [homeassistant/components/zwave_js/services.yaml](homeassistant/components/zwave_js/services.yaml)
- [homeassistant/components/zwave_js/strings.json](homeassistant/components/zwave_js/strings.json)
- [homeassistant/components/zwave_js/switch.py](homeassistant/components/zwave_js/switch.py)
- [homeassistant/components/zwave_js/trigger.py](homeassistant/components/zwave_js/trigger.py)
- [homeassistant/components/zwave_js/triggers/event.py](homeassistant/components/zwave_js/triggers/event.py)
- [homeassistant/components/zwave_js/triggers/value_updated.py](homeassistant/components/zwave_js/triggers/value_updated.py)
- [homeassistant/components/zwave_js/update.py](homeassistant/components/zwave_js/update.py)
- [homeassistant/helpers/condition/__init__.py](homeassistant/helpers/condition/__init__.py)
- [homeassistant/helpers/condition/entity_condition.py](homeassistant/helpers/condition/entity_condition.py)
- [homeassistant/helpers/config_validation.py](homeassistant/helpers/config_validation.py)
- [homeassistant/helpers/script.py](homeassistant/helpers/script.py)
- [homeassistant/helpers/trace.py](homeassistant/helpers/trace.py)
- [homeassistant/helpers/trigger/__init__.py](homeassistant/helpers/trigger/__init__.py)
- [homeassistant/helpers/trigger/entity_trigger.py](homeassistant/helpers/trigger/entity_trigger.py)
- [tests/components/automation/test_init.py](tests/components/automation/test_init.py)
- [tests/components/script/test_init.py](tests/components/script/test_init.py)
- [tests/components/todo/test_trigger.py](tests/components/todo/test_trigger.py)
- [tests/components/trace/test_websocket_api.py](tests/components/trace/test_websocket_api.py)
- [tests/components/zwave_js/common.py](tests/components/zwave_js/common.py)
- [tests/components/zwave_js/conftest.py](tests/components/zwave_js/conftest.py)
- [tests/components/zwave_js/fixtures/climate_radio_thermostat_ct100_plus_state.json](tests/components/zwave_js/fixtures/climate_radio_thermostat_ct100_plus_state.json)
- [tests/components/zwave_js/fixtures/cover_fibaro_fgr223_state.json](tests/components/zwave_js/fixtures/cover_fibaro_fgr223_state.json)
- [tests/components/zwave_js/fixtures/cover_zvidar_state.json](tests/components/zwave_js/fixtures/cover_zvidar_state.json)
- [tests/components/zwave_js/fixtures/enbrighten_55258_zw4002_state.json](tests/components/zwave_js/fixtures/enbrighten_55258_zw4002_state.json)
- [tests/components/zwave_js/snapshots/test_diagnostics.ambr](tests/components/zwave_js/snapshots/test_diagnostics.ambr)
- [tests/components/zwave_js/test_api.py](tests/components/zwave_js/test_api.py)
- [tests/components/zwave_js/test_binary_sensor.py](tests/components/zwave_js/test_binary_sensor.py)
- [tests/components/zwave_js/test_button.py](tests/components/zwave_js/test_button.py)
- [tests/components/zwave_js/test_climate.py](tests/components/zwave_js/test_climate.py)
- [tests/components/zwave_js/test_config_flow.py](tests/components/zwave_js/test_config_flow.py)
- [tests/components/zwave_js/test_cover.py](tests/components/zwave_js/test_cover.py)
- [tests/components/zwave_js/test_device_action.py](tests/components/zwave_js/test_device_action.py)
- [tests/components/zwave_js/test_device_condition.py](tests/components/zwave_js/test_device_condition.py)
- [tests/components/zwave_js/test_device_trigger.py](tests/components/zwave_js/test_device_trigger.py)
- [tests/components/zwave_js/test_discovery.py](tests/components/zwave_js/test_discovery.py)
- [tests/components/zwave_js/test_events.py](tests/components/zwave_js/test_events.py)
- [tests/components/zwave_js/test_fan.py](tests/components/zwave_js/test_fan.py)
- [tests/components/zwave_js/test_init.py](tests/components/zwave_js/test_init.py)
- [tests/components/zwave_js/test_light.py](tests/components/zwave_js/test_light.py)
- [tests/components/zwave_js/test_lock.py](tests/components/zwave_js/test_lock.py)
- [tests/components/zwave_js/test_logbook.py](tests/components/zwave_js/test_logbook.py)
- [tests/components/zwave_js/test_number.py](tests/components/zwave_js/test_number.py)
- [tests/components/zwave_js/test_select.py](tests/components/zwave_js/test_select.py)
- [tests/components/zwave_js/test_sensor.py](tests/components/zwave_js/test_sensor.py)
- [tests/components/zwave_js/test_services.py](tests/components/zwave_js/test_services.py)
- [tests/components/zwave_js/test_switch.py](tests/components/zwave_js/test_switch.py)
- [tests/components/zwave_js/test_trigger.py](tests/components/zwave_js/test_trigger.py)
- [tests/components/zwave_js/test_update.py](tests/components/zwave_js/test_update.py)
- [tests/helpers/test_condition.py](tests/helpers/test_condition.py)
- [tests/helpers/test_config_validation.py](tests/helpers/test_config_validation.py)
- [tests/helpers/test_script.py](tests/helpers/test_script.py)
- [tests/helpers/test_trigger.py](tests/helpers/test_trigger.py)

</details>



## Purpose and Scope
The Z-Wave JS integration establishes a high-performance, event-driven link between Home Assistant and Z-Wave hardware networks [homeassistant/components/zwave_js/manifest.json:1-12](). This page documents its core architecture, including the WebSocket client connection to `zwave-js-server`, discovery schemas and entity mapping across all Z-Wave device classes [homeassistant/components/zwave_js/__init__.py:153-169](), network management via the WebSocket API [homeassistant/components/zwave_js/api.py:1-2](), config flow and adapter migration logic [homeassistant/components/zwave_js/config_flow.py:1-30](), and service/event handling [homeassistant/components/zwave_js/__init__.py:111-126]().

---

## Architecture and Data Flow

The integration relies on a decoupled architecture. Home Assistant acts as an asynchronous WebSocket client connecting to an external `zwave-js-server` process, which manages the serial port and underlying `node-zwave-js` driver [homeassistant/components/zwave_js/manifest.json:12-14]().

### System Component Interaction

**Z-Wave JS Communication Stack**
```mermaid
graph TD
    subgraph "Home Assistant Core"
        ZJCE["ZwaveJSConfigEntry"] --> ZC["Client (zwave_js_server.client.Client)"]
        ZC --> ZJD["ZwaveJSData"]
        ZJD --> EP["EntityPlatform"]
        EP --> ZWBE["ZWaveBaseEntity (homeassistant/components/zwave_js/entity.py)"]
    end

    subgraph "External Server"
        ZC <--"WebSocket (JSON RPC)"--> JSS["zwave-js-server"]
        JSS <--"Internal Driver"--> NJSD["node-zwave-js"]
    end

    subgraph "Hardware"
        NJSD <--"Serial/USB"--> ZWC["Z-Wave Controller (Controller)"]
        ZWC <--"RF Mesh"--> ZWN["Z-Wave Nodes (Node)"]
    end
```
Sources: [homeassistant/components/zwave_js/__init__.py:197-206](), [homeassistant/components/zwave_js/manifest.json:12-14]()

---

## Initialization and Config Flow

Config entries are managed by `ZWaveJSConfigFlow` [homeassistant/components/zwave_js/config_flow.py:28-30](), which supports automatic discovery [homeassistant/components/zwave_js/config_flow.py:20-43](), integrated add-on management via Home Assistant Supervisor [homeassistant/components/zwave_js/config_flow.py:45-56](), and NVM-based controller migration [homeassistant/components/zwave_js/config_flow.py:150-154]().

### Connection Sequence and Setup

When a config entry is loaded:
- `async_setup_entry` [homeassistant/components/zwave_js/__init__.py:197-201]() instantiates a `ZwaveClient` [homeassistant/components/zwave_js/__init__.py:202-206]().
- It verifies the server version and listens for the `driver_ready` event [homeassistant/components/zwave_js/__init__.py:210-234]().
- Platforms are forwarded via `hass.config_entries.async_forward_entry_setups` using `PLATFORMS` [homeassistant/components/zwave_js/__init__.py:153-169]().

Sources: [homeassistant/components/zwave_js/__init__.py:197-234](), [homeassistant/components/zwave_js/config_flow.py:28-56]()

---

## Discovery and Entity Mapping

The integration maps Z-Wave Command Classes (CC), properties, and endpoints to Home Assistant entities using a schema-driven discovery system [homeassistant/components/zwave_js/discovery.py:1-131]().

### Discovery Pipeline

**Entity Discovery and Mapping**
```mermaid
graph LR
    subgraph "Z-Wave Server Events"
        EV["EVENT_VALUE_ADDED / EVENT_VALUE_UPDATED"] --> DS["async_discover_node_values() (homeassistant/components/zwave_js/discovery.py)"]
    end

    subgraph "Discovery Schema"
        DS --> SCH["ZWaveDiscoverySchema"]
        SCH --> PDIS["PlatformZwaveDiscoveryInfo"]
    end

    subgraph "Platform Entity Creation"
        PDIS --> SNSR["sensor.py / async_setup_entry()"]
        PDIS --> CLIM["climate.py / async_setup_entry()"]
        PDIS --> SW["switch.py / async_setup_entry()"]
    end

    SNSR --> ENT1["ZwaveSensor"]
    CLIM --> ENT2["ZWaveClimate"]
    SW --> ENT3["ZWaveBinarySwitch"]
```
Sources: [homeassistant/components/zwave_js/discovery.py:87-131](), [homeassistant/components/zwave_js/__init__.py:127-127]()

### Supported Platforms
The integration exposes entities across 15 standard domains defined in `PLATFORMS` [homeassistant/components/zwave_js/__init__.py:153-169](), including binary sensors, climate controls, covers, events, fans, lights, locks, numbers, selects, sensors, sirens, switches, and software update entities.

Sources: [homeassistant/components/zwave_js/__init__.py:153-169]()

---

## WebSocket API and Network Management

The integration registers an extensive WebSocket API subset under `zwave_js/*` command types to facilitate UI-driven administration and network operations [homeassistant/components/zwave_js/api.py:1-2]().

### Core API Methods
- `zwave_js/network_status`: Returns driver, server version, and controller statistics [homeassistant/components/zwave_js/api.py:153-210]().
- `zwave_js/start_inclusion` / `zwave_js/stop_inclusion`: Manages node pairing and exclusion workflows.
- `zwave_js/update_node_firmware`: Triggers OTA firmware flashing for target nodes.

Sources: [homeassistant/components/zwave_js/api.py:1-74](), [homeassistant/components/zwave_js/api.py:153-237]()

---

## Service Definitions and Event Handling

Z-Wave specific actions and event translations are registered to allow advanced automation control.

### Services
- `set_config_parameter`: Sets a node configuration parameter [homeassistant/components/zwave_js/services.py:104-104]().
- `bulk_set_partial_config_parameters`: Handles bitmask configuration writes [homeassistant/components/zwave_js/services.py:147-147]().
- `invoke_cc_api`: Executes raw command class methods [homeassistant/components/zwave_js/services.py:596-596]().

### Events
- `zwave_js_value_notification`: Fired on scene controllers and keypads [homeassistant/components/zwave_js/const.py:124-124]().
- `zwave_js_notification`: Fired upon receiving unsolicited alarm or notification CC reports [homeassistant/components/zwave_js/const.py:123-123]().

Sources: [homeassistant/components/zwave_js/services.py:1-100](), [homeassistant/components/zwave_js/const.py:123-126]()

---

# Page: Matter and HomeKit

# Matter and HomeKit

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [homeassistant/components/hassio/addon_manager.py](homeassistant/components/hassio/addon_manager.py)
- [homeassistant/components/homekit/__init__.py](homeassistant/components/homekit/__init__.py)
- [homeassistant/components/homekit/accessories.py](homeassistant/components/homekit/accessories.py)
- [homeassistant/components/homekit/climate_base.py](homeassistant/components/homekit/climate_base.py)
- [homeassistant/components/homekit/climate_util.py](homeassistant/components/homekit/climate_util.py)
- [homeassistant/components/homekit/config_flow.py](homeassistant/components/homekit/config_flow.py)
- [homeassistant/components/homekit/const.py](homeassistant/components/homekit/const.py)
- [homeassistant/components/homekit/manifest.json](homeassistant/components/homekit/manifest.json)
- [homeassistant/components/homekit/strings.json](homeassistant/components/homekit/strings.json)
- [homeassistant/components/homekit/type_cameras.py](homeassistant/components/homekit/type_cameras.py)
- [homeassistant/components/homekit/type_covers.py](homeassistant/components/homekit/type_covers.py)
- [homeassistant/components/homekit/type_fans.py](homeassistant/components/homekit/type_fans.py)
- [homeassistant/components/homekit/type_heater_coolers.py](homeassistant/components/homekit/type_heater_coolers.py)
- [homeassistant/components/homekit/type_humidifiers.py](homeassistant/components/homekit/type_humidifiers.py)
- [homeassistant/components/homekit/type_lights.py](homeassistant/components/homekit/type_lights.py)
- [homeassistant/components/homekit/type_locks.py](homeassistant/components/homekit/type_locks.py)
- [homeassistant/components/homekit/type_media_players.py](homeassistant/components/homekit/type_media_players.py)
- [homeassistant/components/homekit/type_remotes.py](homeassistant/components/homekit/type_remotes.py)
- [homeassistant/components/homekit/type_security_systems.py](homeassistant/components/homekit/type_security_systems.py)
- [homeassistant/components/homekit/type_sensors.py](homeassistant/components/homekit/type_sensors.py)
- [homeassistant/components/homekit/type_switches.py](homeassistant/components/homekit/type_switches.py)
- [homeassistant/components/homekit/type_thermostats.py](homeassistant/components/homekit/type_thermostats.py)
- [homeassistant/components/homekit/util.py](homeassistant/components/homekit/util.py)
- [homeassistant/components/homekit_controller/__init__.py](homeassistant/components/homekit_controller/__init__.py)
- [homeassistant/components/homekit_controller/alarm_control_panel.py](homeassistant/components/homekit_controller/alarm_control_panel.py)
- [homeassistant/components/homekit_controller/binary_sensor.py](homeassistant/components/homekit_controller/binary_sensor.py)
- [homeassistant/components/homekit_controller/button.py](homeassistant/components/homekit_controller/button.py)
- [homeassistant/components/homekit_controller/climate.py](homeassistant/components/homekit_controller/climate.py)
- [homeassistant/components/homekit_controller/config_flow.py](homeassistant/components/homekit_controller/config_flow.py)
- [homeassistant/components/homekit_controller/connection.py](homeassistant/components/homekit_controller/connection.py)
- [homeassistant/components/homekit_controller/const.py](homeassistant/components/homekit_controller/const.py)
- [homeassistant/components/homekit_controller/cover.py](homeassistant/components/homekit_controller/cover.py)
- [homeassistant/components/homekit_controller/diagnostics.py](homeassistant/components/homekit_controller/diagnostics.py)
- [homeassistant/components/homekit_controller/entity.py](homeassistant/components/homekit_controller/entity.py)
- [homeassistant/components/homekit_controller/event.py](homeassistant/components/homekit_controller/event.py)
- [homeassistant/components/homekit_controller/fan.py](homeassistant/components/homekit_controller/fan.py)
- [homeassistant/components/homekit_controller/humidifier.py](homeassistant/components/homekit_controller/humidifier.py)
- [homeassistant/components/homekit_controller/light.py](homeassistant/components/homekit_controller/light.py)
- [homeassistant/components/homekit_controller/lock.py](homeassistant/components/homekit_controller/lock.py)
- [homeassistant/components/homekit_controller/manifest.json](homeassistant/components/homekit_controller/manifest.json)
- [homeassistant/components/homekit_controller/media_player.py](homeassistant/components/homekit_controller/media_player.py)
- [homeassistant/components/homekit_controller/number.py](homeassistant/components/homekit_controller/number.py)
- [homeassistant/components/homekit_controller/select.py](homeassistant/components/homekit_controller/select.py)
- [homeassistant/components/homekit_controller/sensor.py](homeassistant/components/homekit_controller/sensor.py)
- [homeassistant/components/homekit_controller/storage.py](homeassistant/components/homekit_controller/storage.py)
- [homeassistant/components/homekit_controller/strings.json](homeassistant/components/homekit_controller/strings.json)
- [homeassistant/components/homekit_controller/switch.py](homeassistant/components/homekit_controller/switch.py)
- [homeassistant/components/matter/__init__.py](homeassistant/components/matter/__init__.py)
- [homeassistant/components/matter/adapter.py](homeassistant/components/matter/adapter.py)
- [homeassistant/components/matter/binary_sensor.py](homeassistant/components/matter/binary_sensor.py)
- [homeassistant/components/matter/climate.py](homeassistant/components/matter/climate.py)
- [homeassistant/components/matter/config_flow.py](homeassistant/components/matter/config_flow.py)
- [homeassistant/components/matter/const.py](homeassistant/components/matter/const.py)
- [homeassistant/components/matter/cover.py](homeassistant/components/matter/cover.py)
- [homeassistant/components/matter/diagnostics.py](homeassistant/components/matter/diagnostics.py)
- [homeassistant/components/matter/discovery.py](homeassistant/components/matter/discovery.py)
- [homeassistant/components/matter/entity.py](homeassistant/components/matter/entity.py)
- [homeassistant/components/matter/event.py](homeassistant/components/matter/event.py)
- [homeassistant/components/matter/fan.py](homeassistant/components/matter/fan.py)
- [homeassistant/components/matter/helpers.py](homeassistant/components/matter/helpers.py)
- [homeassistant/components/matter/icons.json](homeassistant/components/matter/icons.json)
- [homeassistant/components/matter/light.py](homeassistant/components/matter/light.py)
- [homeassistant/components/matter/lock.py](homeassistant/components/matter/lock.py)
- [homeassistant/components/matter/lock_helpers.py](homeassistant/components/matter/lock_helpers.py)
- [homeassistant/components/matter/manifest.json](homeassistant/components/matter/manifest.json)
- [homeassistant/components/matter/models.py](homeassistant/components/matter/models.py)
- [homeassistant/components/matter/number.py](homeassistant/components/matter/number.py)
- [homeassistant/components/matter/select.py](homeassistant/components/matter/select.py)
- [homeassistant/components/matter/sensor.py](homeassistant/components/matter/sensor.py)
- [homeassistant/components/matter/services.py](homeassistant/components/matter/services.py)
- [homeassistant/components/matter/services.yaml](homeassistant/components/matter/services.yaml)
- [homeassistant/components/matter/strings.json](homeassistant/components/matter/strings.json)
- [homeassistant/components/matter/switch.py](homeassistant/components/matter/switch.py)
- [homeassistant/components/matter/update.py](homeassistant/components/matter/update.py)
- [homeassistant/components/matter/vacuum.py](homeassistant/components/matter/vacuum.py)
- [homeassistant/components/matter/water_heater.py](homeassistant/components/matter/water_heater.py)
- [tests/components/hassio/test_addon_manager.py](tests/components/hassio/test_addon_manager.py)
- [tests/components/homekit/test_accessories.py](tests/components/homekit/test_accessories.py)
- [tests/components/homekit/test_config_flow.py](tests/components/homekit/test_config_flow.py)
- [tests/components/homekit/test_get_accessories.py](tests/components/homekit/test_get_accessories.py)
- [tests/components/homekit/test_homekit.py](tests/components/homekit/test_homekit.py)
- [tests/components/homekit/test_type_cameras.py](tests/components/homekit/test_type_cameras.py)
- [tests/components/homekit/test_type_covers.py](tests/components/homekit/test_type_covers.py)
- [tests/components/homekit/test_type_fans.py](tests/components/homekit/test_type_fans.py)
- [tests/components/homekit/test_type_heater_coolers.py](tests/components/homekit/test_type_heater_coolers.py)
- [tests/components/homekit/test_type_humidifiers.py](tests/components/homekit/test_type_humidifiers.py)
- [tests/components/homekit/test_type_lights.py](tests/components/homekit/test_type_lights.py)
- [tests/components/homekit/test_type_locks.py](tests/components/homekit/test_type_locks.py)
- [tests/components/homekit/test_type_media_players.py](tests/components/homekit/test_type_media_players.py)
- [tests/components/homekit/test_type_remote.py](tests/components/homekit/test_type_remote.py)
- [tests/components/homekit/test_type_security_systems.py](tests/components/homekit/test_type_security_systems.py)
- [tests/components/homekit/test_type_sensors.py](tests/components/homekit/test_type_sensors.py)
- [tests/components/homekit/test_type_switches.py](tests/components/homekit/test_type_switches.py)
- [tests/components/homekit/test_type_thermostats.py](tests/components/homekit/test_type_thermostats.py)
- [tests/components/homekit/test_util.py](tests/components/homekit/test_util.py)
- [tests/components/homekit_controller/common.py](tests/components/homekit_controller/common.py)
- [tests/components/homekit_controller/conftest.py](tests/components/homekit_controller/conftest.py)
- [tests/components/homekit_controller/fixtures/ecobee3_lite.json](tests/components/homekit_controller/fixtures/ecobee3_lite.json)
- [tests/components/homekit_controller/snapshots/test_diagnostics.ambr](tests/components/homekit_controller/snapshots/test_diagnostics.ambr)
- [tests/components/homekit_controller/snapshots/test_init.ambr](tests/components/homekit_controller/snapshots/test_init.ambr)
- [tests/components/homekit_controller/specific_devices/test_connectsense.py](tests/components/homekit_controller/specific_devices/test_connectsense.py)
- [tests/components/homekit_controller/specific_devices/test_ecobee3.py](tests/components/homekit_controller/specific_devices/test_ecobee3.py)
- [tests/components/homekit_controller/specific_devices/test_koogeek_ls1.py](tests/components/homekit_controller/specific_devices/test_koogeek_ls1.py)
- [tests/components/homekit_controller/specific_devices/test_koogeek_sw2.py](tests/components/homekit_controller/specific_devices/test_koogeek_sw2.py)
- [tests/components/homekit_controller/specific_devices/test_vocolinc_vp3.py](tests/components/homekit_controller/specific_devices/test_vocolinc_vp3.py)
- [tests/components/homekit_controller/test_alarm_control_panel.py](tests/components/homekit_controller/test_alarm_control_panel.py)
- [tests/components/homekit_controller/test_binary_sensor.py](tests/components/homekit_controller/test_binary_sensor.py)
- [tests/components/homekit_controller/test_button.py](tests/components/homekit_controller/test_button.py)
- [tests/components/homekit_controller/test_climate.py](tests/components/homekit_controller/test_climate.py)
- [tests/components/homekit_controller/test_config_flow.py](tests/components/homekit_controller/test_config_flow.py)
- [tests/components/homekit_controller/test_connection.py](tests/components/homekit_controller/test_connection.py)
- [tests/components/homekit_controller/test_cover.py](tests/components/homekit_controller/test_cover.py)
- [tests/components/homekit_controller/test_diagnostics.py](tests/components/homekit_controller/test_diagnostics.py)
- [tests/components/homekit_controller/test_event.py](tests/components/homekit_controller/test_event.py)
- [tests/components/homekit_controller/test_fan.py](tests/components/homekit_controller/test_fan.py)
- [tests/components/homekit_controller/test_humidifier.py](tests/components/homekit_controller/test_humidifier.py)
- [tests/components/homekit_controller/test_init.py](tests/components/homekit_controller/test_init.py)
- [tests/components/homekit_controller/test_light.py](tests/components/homekit_controller/test_light.py)
- [tests/components/homekit_controller/test_lock.py](tests/components/homekit_controller/test_lock.py)
- [tests/components/homekit_controller/test_number.py](tests/components/homekit_controller/test_number.py)
- [tests/components/homekit_controller/test_sensor.py](tests/components/homekit_controller/test_sensor.py)
- [tests/components/homekit_controller/test_storage.py](tests/components/homekit_controller/test_storage.py)
- [tests/components/homekit_controller/test_switch.py](tests/components/homekit_controller/test_switch.py)
- [tests/components/matter/common.py](tests/components/matter/common.py)
- [tests/components/matter/conftest.py](tests/components/matter/conftest.py)
- [tests/components/matter/fixtures/config_entry_diagnostics.json](tests/components/matter/fixtures/config_entry_diagnostics.json)
- [tests/components/matter/fixtures/config_entry_diagnostics_redacted.json](tests/components/matter/fixtures/config_entry_diagnostics_redacted.json)
- [tests/components/matter/fixtures/nodes/device_diagnostics.json](tests/components/matter/fixtures/nodes/device_diagnostics.json)
- [tests/components/matter/fixtures/nodes/fritz_bridge.json](tests/components/matter/fixtures/nodes/fritz_bridge.json)
- [tests/components/matter/fixtures/nodes/roborock_saros_10.json](tests/components/matter/fixtures/nodes/roborock_saros_10.json)
- [tests/components/matter/snapshots/test_binary_sensor.ambr](tests/components/matter/snapshots/test_binary_sensor.ambr)
- [tests/components/matter/snapshots/test_button.ambr](tests/components/matter/snapshots/test_button.ambr)
- [tests/components/matter/snapshots/test_climate.ambr](tests/components/matter/snapshots/test_climate.ambr)
- [tests/components/matter/snapshots/test_cover.ambr](tests/components/matter/snapshots/test_cover.ambr)
- [tests/components/matter/snapshots/test_event.ambr](tests/components/matter/snapshots/test_event.ambr)
- [tests/components/matter/snapshots/test_fan.ambr](tests/components/matter/snapshots/test_fan.ambr)
- [tests/components/matter/snapshots/test_light.ambr](tests/components/matter/snapshots/test_light.ambr)
- [tests/components/matter/snapshots/test_lock.ambr](tests/components/matter/snapshots/test_lock.ambr)
- [tests/components/matter/snapshots/test_number.ambr](tests/components/matter/snapshots/test_number.ambr)
- [tests/components/matter/snapshots/test_select.ambr](tests/components/matter/snapshots/test_select.ambr)
- [tests/components/matter/snapshots/test_sensor.ambr](tests/components/matter/snapshots/test_sensor.ambr)
- [tests/components/matter/snapshots/test_switch.ambr](tests/components/matter/snapshots/test_switch.ambr)
- [tests/components/matter/snapshots/test_vacuum.ambr](tests/components/matter/snapshots/test_vacuum.ambr)
- [tests/components/matter/test_adapter.py](tests/components/matter/test_adapter.py)
- [tests/components/matter/test_binary_sensor.py](tests/components/matter/test_binary_sensor.py)
- [tests/components/matter/test_climate.py](tests/components/matter/test_climate.py)
- [tests/components/matter/test_config_flow.py](tests/components/matter/test_config_flow.py)
- [tests/components/matter/test_cover.py](tests/components/matter/test_cover.py)
- [tests/components/matter/test_diagnostics.py](tests/components/matter/test_diagnostics.py)
- [tests/components/matter/test_entity.py](tests/components/matter/test_entity.py)
- [tests/components/matter/test_event.py](tests/components/matter/test_event.py)
- [tests/components/matter/test_fan.py](tests/components/matter/test_fan.py)
- [tests/components/matter/test_helpers.py](tests/components/matter/test_helpers.py)
- [tests/components/matter/test_init.py](tests/components/matter/test_init.py)
- [tests/components/matter/test_light.py](tests/components/matter/test_light.py)
- [tests/components/matter/test_lock.py](tests/components/matter/test_lock.py)
- [tests/components/matter/test_number.py](tests/components/matter/test_number.py)
- [tests/components/matter/test_select.py](tests/components/matter/test_select.py)
- [tests/components/matter/test_sensor.py](tests/components/matter/test_sensor.py)
- [tests/components/matter/test_switch.py](tests/components/matter/test_switch.py)
- [tests/components/matter/test_update.py](tests/components/matter/test_update.py)
- [tests/components/matter/test_vacuum.py](tests/components/matter/test_vacuum.py)
- [tests/components/matter/test_water_heater.py](tests/components/matter/test_water_heater.py)

</details>



This section details the implementation of the Matter and HomeKit protocols within Home Assistant. Both integrations provide local, low-latency control of smart home devices, though they utilize different architectural patterns for device communication, protocol translation, and entity mapping.

---

## Matter Integration

The Matter integration enables Home Assistant to act as a Matter Controller. It relies on a decoupled architecture where the heavy lifting of the Matter protocol stack (the CHIP SDK) is handled by an external process, the `python-matter-server` [homeassistant/components/matter/manifest.json:13]().

### Architecture and Data Flow

Home Assistant communicates with the Matter Server over a JSON-RPC WebSocket connection defined by the client library. The integration uses an **Adapter Pattern** to translate Matter clusters, attributes, and device types into standard Home Assistant entities.

1.  **Connection**: The `matter` component connects to the server URL provided during the configuration flow [homeassistant/components/matter/strings.json:31-35]().
2.  **Discovery**: When a node is commissioned or discovered, the `MatterDiscoverySchema` matches Matter device types and cluster footprints to Home Assistant platform handlers [homeassistant/components/matter/light.py:91-99]().
3.  **Entity Mapping**: The `MatterEntity` base class manages the live binding between a Home Assistant entity and a specific Matter `Endpoint` and `Cluster`, listening for attribute updates pushed from the server.

### Matter Adapter Pattern & Mappings

The mapping logic is partitioned across platform modules such as `sensor.py` and `light.py`. For instance, color modes and sensor enums translate raw Matter cluster values into Home Assistant domain states and attributes.

| Matter Cluster | Attribute / Enum | HA Platform / Class | Source |
| :--- | :--- | :--- | :--- |
| `AirQuality` | `AirQualityEnum` | `sensor` (`enum`) | [homeassistant/components/matter/sensor.py:58-67]() |
| `CarbonDioxideConcentrationMeasurement` | `MeasuredValue` | `sensor` (`carbon_dioxide`) | [homeassistant/components/matter/sensor.py:76-85]() |
| `ColorControl` | `ColorModeEnum` | `light` (HS, XY, Color Temp) | [homeassistant/components/matter/light.py:41-47]() |

**Matter Data Flow Diagram**

```mermaid
graph TD
    subgraph "Matter Server (External Process)"
        MS["python-matter-server"]
        SDK["Matter SDK / CHIP"]
        MS --> SDK
    end

    subgraph "Home Assistant Core"
        M_INT["matter.Integration"]
        M_CLIENT["matter.MatterClient"]
        M_ADAPTER["matter.adapter.MatterAdapter"]
        M_ENTITY["matter.entity.MatterEntity"]
        
        M_INT --> M_CLIENT
        M_CLIENT <-- "WebSocket JSON-RPC" --> MS
        M_CLIENT --> M_ADAPTER
        M_ADAPTER --> M_ENTITY
    end

    M_ENTITY --> HA_STATE["HA State Machine"]
```
Sources: [homeassistant/components/matter/manifest.json:1-15](), [homeassistant/components/matter/sensor.py:58-85](), [homeassistant/components/matter/light.py:41-99]()

---

## HomeKit Controller

The `homekit_controller` integration allows Home Assistant to securely pair with and control third-party devices supporting the HomeKit Accessory Protocol (HAP). It supports IP, Bluetooth, and Thread (CoAP) transports via the `aiohomekit` library [homeassistant/components/homekit_controller/manifest.json:1-22]().

### Key Components

- **`HKDevice`**: Defined in `connection.py`, this class manages the complete lifecycle of a paired accessory or bridge, including background polling, state subscriptions, and error tracking [homeassistant/components/homekit_controller/connection.py:82-161]().
- **Connection Management**: Handles automatic retries, availability checks, and characteristic batching (limited to `MAX_CHARACTERISTICS_PER_REQUEST = 49`) to prevent overwhelming resource-constrained accessories [homeassistant/components/homekit_controller/connection.py:58-63]().
- **Transport Routing**: Dynamically resolves and handles IP, BLE, or Thread transports based on device advertisement data [homeassistant/components/homekit_controller/manifest.json:4-15]().

### Config Flow and Discovery

Discovery leverages Zeroconf (mDNS) and Home Assistant's Bluetooth integration framework.
- **Zeroconf**: Listens for `_hap._tcp.local.` and `_hap._udp.local.` service types [homeassistant/components/homekit_controller/manifest.json:21-21]().
- **Bluetooth**: Scans for HAP advertisements matching manufacturer ID `76` [homeassistant/components/homekit_controller/manifest.json:6-9]().
- **Pairing**: The config flow orchestrates the secure Secure Session Setup (SRP) protocol, prompting the user for the 8-digit HomeKit setup PIN [homeassistant/components/homekit_controller/manifest.json:13]().

**HomeKit Controller Discovery and Pairing Flow**

```mermaid
graph TD
    subgraph "External HomeKit Device"
        HK_DEV["HomeKit Accessory"]
    end

    subgraph "Home Assistant Core"
        HK_CONTROLLER_CF["homekit_controller.config_flow"]
        HK_CONTROLLER_INIT["homekit_controller.__init__"]
        HK_DEVICE["homekit_controller.connection.HKDevice"]
        AIOHOMEKIT_CONTROLLER["aiohomekit.Controller"]
    end

    HK_DEV -- "mDNS (_hap._tcp.local.)" --> ZEROCONF["homeassistant.components.zeroconf"]
    HK_DEV -- "Bluetooth (ID 76)" --> BLUETOOTH["homeassistant.components.bluetooth"]

    ZEROCONF --> HK_CONTROLLER_CF
    BLUETOOTH --> HK_CONTROLLER_CF

    HK_CONTROLLER_CF -- "User PIN Input" --> AIOHOMEKIT_CONTROLLER
    AIOHOMEKIT_CONTROLLER -- "Pairing State" --> HK_CONTROLLER_INIT
    HK_CONTROLLER_INIT -- "Spawns" --> HK_DEVICE
    HK_DEVICE -- "Polling & Subscriptions" --> HK_DEV
```
Sources: [homeassistant/components/homekit_controller/manifest.json:1-22](), [homeassistant/components/homekit_controller/connection.py:58-161]()

---

## HomeKit Bridge

The `homekit` integration performs the inverse operation of the controller: it exposes native Home Assistant entities to Apple Home via the HAP protocol (`HAP-python`) [homeassistant/components/homekit/manifest.json:1-20]().

### Bridge vs. Accessory Mode

- **Bridge Mode**: Exposes a single virtual HAP bridge containing multiple Home Assistant entities structured as sub-accessories. This mode supports up to 150 devices per bridge instance [homeassistant/components/homekit/__init__.py:145-158]().
- **Accessory Mode**: Exposes a single Home Assistant entity directly as a standalone HomeKit accessory, which is required for specific device types like televisions or complex cameras [homeassistant/components/homekit/util.py:147-205]().

### Implementation Details

The bridge builds a virtual accessory hierarchy in memory using `HAP-python` primitives [homeassistant/components/homekit/accessories.py:7-12]().

1.  **Accessory Mapping**: The `TYPES` registry maps Home Assistant domains and device classes to specialized `HomeAccessory` subclasses [homeassistant/components/homekit/accessories.py:150-166]().
2.  **Event Handling**: The bridge listens to state change events (`EVENT_HOMEASSISTANT_STARTED` and state machine updates) to synchronize Home Assistant state transitions with HAP characteristic values [homeassistant/components/homekit/accessories.py:73-86]().

**HomeKit Bridge Class Hierarchy**

```mermaid
classDiagram
    class HomeAccessory {
        +State state
        +async_update()
        +set_characteristic()
    }
    class HomeBridge {
        +add_accessory()
    }
    class HomeDriver {
        +start()
        +stop()
    }
    
    HomeAccessory <|-- HomeAccessorySubclass
    HomeBridge o-- HomeAccessory
    HomeDriver --> HomeBridge
```

**Entity to Accessory Mapping**
| HA Domain | Accessory Type | Source Code Reference |
| :--- | :--- | :--- |
| `alarm_control_panel` | `SecuritySystem` | [homeassistant/components/homekit/accessories.py:15-17]() |
| `climate` | `Thermostat` or `HeaterCooler` | [homeassistant/components/homekit/accessories.py:162-165]() |
| `switch` | `Switch`, `Outlet`, `ValveSwitch` | [homeassistant/components/homekit/accessories.py:150-157]() |
| `fan` | `Fan`, `AirPurifier` | [homeassistant/components/homekit/accessories.py:158-161]() |

Sources: [homeassistant/components/homekit/manifest.json:1-20](), [homeassistant/components/homekit/accessories.py:7-166](), [homeassistant/components/homekit/__init__.py:145-158]()

---

# Page: Cloud and Voice Platforms

# Cloud and Voice Platforms

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [homeassistant/components/alexa/__init__.py](homeassistant/components/alexa/__init__.py)
- [homeassistant/components/alexa/auth.py](homeassistant/components/alexa/auth.py)
- [homeassistant/components/alexa/capabilities.py](homeassistant/components/alexa/capabilities.py)
- [homeassistant/components/alexa/config.py](homeassistant/components/alexa/config.py)
- [homeassistant/components/alexa/const.py](homeassistant/components/alexa/const.py)
- [homeassistant/components/alexa/diagnostics.py](homeassistant/components/alexa/diagnostics.py)
- [homeassistant/components/alexa/entities.py](homeassistant/components/alexa/entities.py)
- [homeassistant/components/alexa/errors.py](homeassistant/components/alexa/errors.py)
- [homeassistant/components/alexa/flash_briefings.py](homeassistant/components/alexa/flash_briefings.py)
- [homeassistant/components/alexa/handlers.py](homeassistant/components/alexa/handlers.py)
- [homeassistant/components/alexa/intent.py](homeassistant/components/alexa/intent.py)
- [homeassistant/components/alexa/logbook.py](homeassistant/components/alexa/logbook.py)
- [homeassistant/components/alexa/manifest.json](homeassistant/components/alexa/manifest.json)
- [homeassistant/components/alexa/resources.py](homeassistant/components/alexa/resources.py)
- [homeassistant/components/alexa/smart_home.py](homeassistant/components/alexa/smart_home.py)
- [homeassistant/components/alexa/state_report.py](homeassistant/components/alexa/state_report.py)
- [homeassistant/components/alexa_devices/__init__.py](homeassistant/components/alexa_devices/__init__.py)
- [homeassistant/components/alexa_devices/binary_sensor.py](homeassistant/components/alexa_devices/binary_sensor.py)
- [homeassistant/components/alexa_devices/button.py](homeassistant/components/alexa_devices/button.py)
- [homeassistant/components/alexa_devices/config_flow.py](homeassistant/components/alexa_devices/config_flow.py)
- [homeassistant/components/alexa_devices/const.py](homeassistant/components/alexa_devices/const.py)
- [homeassistant/components/alexa_devices/coordinator.py](homeassistant/components/alexa_devices/coordinator.py)
- [homeassistant/components/alexa_devices/diagnostics.py](homeassistant/components/alexa_devices/diagnostics.py)
- [homeassistant/components/alexa_devices/entity.py](homeassistant/components/alexa_devices/entity.py)
- [homeassistant/components/alexa_devices/event.py](homeassistant/components/alexa_devices/event.py)
- [homeassistant/components/alexa_devices/icons.json](homeassistant/components/alexa_devices/icons.json)
- [homeassistant/components/alexa_devices/manifest.json](homeassistant/components/alexa_devices/manifest.json)
- [homeassistant/components/alexa_devices/media_player.py](homeassistant/components/alexa_devices/media_player.py)
- [homeassistant/components/alexa_devices/notify.py](homeassistant/components/alexa_devices/notify.py)
- [homeassistant/components/alexa_devices/quality_scale.yaml](homeassistant/components/alexa_devices/quality_scale.yaml)
- [homeassistant/components/alexa_devices/sensor.py](homeassistant/components/alexa_devices/sensor.py)
- [homeassistant/components/alexa_devices/services.py](homeassistant/components/alexa_devices/services.py)
- [homeassistant/components/alexa_devices/services.yaml](homeassistant/components/alexa_devices/services.yaml)
- [homeassistant/components/alexa_devices/strings.json](homeassistant/components/alexa_devices/strings.json)
- [homeassistant/components/alexa_devices/switch.py](homeassistant/components/alexa_devices/switch.py)
- [homeassistant/components/alexa_devices/todo.py](homeassistant/components/alexa_devices/todo.py)
- [homeassistant/components/alexa_devices/utils.py](homeassistant/components/alexa_devices/utils.py)
- [homeassistant/components/cloud/__init__.py](homeassistant/components/cloud/__init__.py)
- [homeassistant/components/cloud/ai_task.py](homeassistant/components/cloud/ai_task.py)
- [homeassistant/components/cloud/alexa_config.py](homeassistant/components/cloud/alexa_config.py)
- [homeassistant/components/cloud/assist_pipeline.py](homeassistant/components/cloud/assist_pipeline.py)
- [homeassistant/components/cloud/binary_sensor.py](homeassistant/components/cloud/binary_sensor.py)
- [homeassistant/components/cloud/client.py](homeassistant/components/cloud/client.py)
- [homeassistant/components/cloud/const.py](homeassistant/components/cloud/const.py)
- [homeassistant/components/cloud/conversation.py](homeassistant/components/cloud/conversation.py)
- [homeassistant/components/cloud/entity.py](homeassistant/components/cloud/entity.py)
- [homeassistant/components/cloud/google_config.py](homeassistant/components/cloud/google_config.py)
- [homeassistant/components/cloud/helpers.py](homeassistant/components/cloud/helpers.py)
- [homeassistant/components/cloud/http_api.py](homeassistant/components/cloud/http_api.py)
- [homeassistant/components/cloud/manifest.json](homeassistant/components/cloud/manifest.json)
- [homeassistant/components/cloud/prefs.py](homeassistant/components/cloud/prefs.py)
- [homeassistant/components/cloud/strings.json](homeassistant/components/cloud/strings.json)
- [homeassistant/components/cloud/stt.py](homeassistant/components/cloud/stt.py)
- [homeassistant/components/cloud/system_health.py](homeassistant/components/cloud/system_health.py)
- [homeassistant/components/cloud/tts.py](homeassistant/components/cloud/tts.py)
- [homeassistant/components/google_assistant/__init__.py](homeassistant/components/google_assistant/__init__.py)
- [homeassistant/components/google_assistant/button.py](homeassistant/components/google_assistant/button.py)
- [homeassistant/components/google_assistant/const.py](homeassistant/components/google_assistant/const.py)
- [homeassistant/components/google_assistant/diagnostics.py](homeassistant/components/google_assistant/diagnostics.py)
- [homeassistant/components/google_assistant/helpers.py](homeassistant/components/google_assistant/helpers.py)
- [homeassistant/components/google_assistant/http.py](homeassistant/components/google_assistant/http.py)
- [homeassistant/components/google_assistant/icons.json](homeassistant/components/google_assistant/icons.json)
- [homeassistant/components/google_assistant/logbook.py](homeassistant/components/google_assistant/logbook.py)
- [homeassistant/components/google_assistant/manifest.json](homeassistant/components/google_assistant/manifest.json)
- [homeassistant/components/google_assistant/report_state.py](homeassistant/components/google_assistant/report_state.py)
- [homeassistant/components/google_assistant/services.py](homeassistant/components/google_assistant/services.py)
- [homeassistant/components/google_assistant/services.yaml](homeassistant/components/google_assistant/services.yaml)
- [homeassistant/components/google_assistant/smart_home.py](homeassistant/components/google_assistant/smart_home.py)
- [homeassistant/components/google_assistant/strings.json](homeassistant/components/google_assistant/strings.json)
- [homeassistant/components/google_assistant/trait.py](homeassistant/components/google_assistant/trait.py)
- [homeassistant/components/homekit/logbook.py](homeassistant/components/homekit/logbook.py)
- [homeassistant/components/intent_script/__init__.py](homeassistant/components/intent_script/__init__.py)
- [homeassistant/components/intent_script/const.py](homeassistant/components/intent_script/const.py)
- [homeassistant/components/intent_script/helpers.py](homeassistant/components/intent_script/helpers.py)
- [homeassistant/components/intent_script/llm.py](homeassistant/components/intent_script/llm.py)
- [homeassistant/components/intent_script/services.py](homeassistant/components/intent_script/services.py)
- [homeassistant/components/intent_script/services.yaml](homeassistant/components/intent_script/services.yaml)
- [homeassistant/components/intent_script/strings.json](homeassistant/components/intent_script/strings.json)
- [homeassistant/generated/integration_categories.json](homeassistant/generated/integration_categories.json)
- [homeassistant/scripts/benchmark/__init__.py](homeassistant/scripts/benchmark/__init__.py)
- [tests/components/alexa/__init__.py](tests/components/alexa/__init__.py)
- [tests/components/alexa/test_auth.py](tests/components/alexa/test_auth.py)
- [tests/components/alexa/test_capabilities.py](tests/components/alexa/test_capabilities.py)
- [tests/components/alexa/test_common.py](tests/components/alexa/test_common.py)
- [tests/components/alexa/test_config.py](tests/components/alexa/test_config.py)
- [tests/components/alexa/test_entities.py](tests/components/alexa/test_entities.py)
- [tests/components/alexa/test_flash_briefings.py](tests/components/alexa/test_flash_briefings.py)
- [tests/components/alexa/test_init.py](tests/components/alexa/test_init.py)
- [tests/components/alexa/test_intent.py](tests/components/alexa/test_intent.py)
- [tests/components/alexa/test_smart_home.py](tests/components/alexa/test_smart_home.py)
- [tests/components/alexa/test_smart_home_http.py](tests/components/alexa/test_smart_home_http.py)
- [tests/components/alexa/test_state_report.py](tests/components/alexa/test_state_report.py)
- [tests/components/alexa_devices/__init__.py](tests/components/alexa_devices/__init__.py)
- [tests/components/alexa_devices/conftest.py](tests/components/alexa_devices/conftest.py)
- [tests/components/alexa_devices/const.py](tests/components/alexa_devices/const.py)
- [tests/components/alexa_devices/snapshots/test_button.ambr](tests/components/alexa_devices/snapshots/test_button.ambr)
- [tests/components/alexa_devices/snapshots/test_diagnostics.ambr](tests/components/alexa_devices/snapshots/test_diagnostics.ambr)
- [tests/components/alexa_devices/snapshots/test_event.ambr](tests/components/alexa_devices/snapshots/test_event.ambr)
- [tests/components/alexa_devices/snapshots/test_notify.ambr](tests/components/alexa_devices/snapshots/test_notify.ambr)
- [tests/components/alexa_devices/snapshots/test_sensor.ambr](tests/components/alexa_devices/snapshots/test_sensor.ambr)
- [tests/components/alexa_devices/snapshots/test_services.ambr](tests/components/alexa_devices/snapshots/test_services.ambr)
- [tests/components/alexa_devices/snapshots/test_switch.ambr](tests/components/alexa_devices/snapshots/test_switch.ambr)
- [tests/components/alexa_devices/test_binary_sensor.py](tests/components/alexa_devices/test_binary_sensor.py)
- [tests/components/alexa_devices/test_button.py](tests/components/alexa_devices/test_button.py)
- [tests/components/alexa_devices/test_config_flow.py](tests/components/alexa_devices/test_config_flow.py)
- [tests/components/alexa_devices/test_coordinator.py](tests/components/alexa_devices/test_coordinator.py)
- [tests/components/alexa_devices/test_event.py](tests/components/alexa_devices/test_event.py)
- [tests/components/alexa_devices/test_init.py](tests/components/alexa_devices/test_init.py)
- [tests/components/alexa_devices/test_media_player.py](tests/components/alexa_devices/test_media_player.py)
- [tests/components/alexa_devices/test_notify.py](tests/components/alexa_devices/test_notify.py)
- [tests/components/alexa_devices/test_sensor.py](tests/components/alexa_devices/test_sensor.py)
- [tests/components/alexa_devices/test_services.py](tests/components/alexa_devices/test_services.py)
- [tests/components/alexa_devices/test_switch.py](tests/components/alexa_devices/test_switch.py)
- [tests/components/alexa_devices/test_todo.py](tests/components/alexa_devices/test_todo.py)
- [tests/components/alexa_devices/test_utils.py](tests/components/alexa_devices/test_utils.py)
- [tests/components/cloud/__init__.py](tests/components/cloud/__init__.py)
- [tests/components/cloud/conftest.py](tests/components/cloud/conftest.py)
- [tests/components/cloud/snapshots/test_entity.ambr](tests/components/cloud/snapshots/test_entity.ambr)
- [tests/components/cloud/snapshots/test_http_api.ambr](tests/components/cloud/snapshots/test_http_api.ambr)
- [tests/components/cloud/test_ai_task.py](tests/components/cloud/test_ai_task.py)
- [tests/components/cloud/test_alexa_config.py](tests/components/cloud/test_alexa_config.py)
- [tests/components/cloud/test_client.py](tests/components/cloud/test_client.py)
- [tests/components/cloud/test_conversation.py](tests/components/cloud/test_conversation.py)
- [tests/components/cloud/test_entity.py](tests/components/cloud/test_entity.py)
- [tests/components/cloud/test_google_config.py](tests/components/cloud/test_google_config.py)
- [tests/components/cloud/test_http_api.py](tests/components/cloud/test_http_api.py)
- [tests/components/cloud/test_init.py](tests/components/cloud/test_init.py)
- [tests/components/cloud/test_prefs.py](tests/components/cloud/test_prefs.py)
- [tests/components/cloud/test_stt.py](tests/components/cloud/test_stt.py)
- [tests/components/cloud/test_system_health.py](tests/components/cloud/test_system_health.py)
- [tests/components/cloud/test_tts.py](tests/components/cloud/test_tts.py)
- [tests/components/google_assistant/__init__.py](tests/components/google_assistant/__init__.py)
- [tests/components/google_assistant/snapshots/test_diagnostics.ambr](tests/components/google_assistant/snapshots/test_diagnostics.ambr)
- [tests/components/google_assistant/test_button.py](tests/components/google_assistant/test_button.py)
- [tests/components/google_assistant/test_diagnostics.py](tests/components/google_assistant/test_diagnostics.py)
- [tests/components/google_assistant/test_google_assistant.py](tests/components/google_assistant/test_google_assistant.py)
- [tests/components/google_assistant/test_helpers.py](tests/components/google_assistant/test_helpers.py)
- [tests/components/google_assistant/test_http.py](tests/components/google_assistant/test_http.py)
- [tests/components/google_assistant/test_init.py](tests/components/google_assistant/test_init.py)
- [tests/components/google_assistant/test_logbook.py](tests/components/google_assistant/test_logbook.py)
- [tests/components/google_assistant/test_report_state.py](tests/components/google_assistant/test_report_state.py)
- [tests/components/google_assistant/test_smart_home.py](tests/components/google_assistant/test_smart_home.py)
- [tests/components/google_assistant/test_trait.py](tests/components/google_assistant/test_trait.py)
- [tests/components/homekit/test_init.py](tests/components/homekit/test_init.py)
- [tests/components/intent_script/fixtures/configuration.yaml](tests/components/intent_script/fixtures/configuration.yaml)
- [tests/components/intent_script/fixtures/configuration_no_entry.yaml](tests/components/intent_script/fixtures/configuration_no_entry.yaml)
- [tests/components/intent_script/test_init.py](tests/components/intent_script/test_init.py)
- [tests/components/intent_script/test_llm.py](tests/components/intent_script/test_llm.py)

</details>



The Home Assistant Cloud integration, powered by Nabu Casa, provides a secure bridge between local Home Assistant instances and external cloud services. This system handles the complex mapping of local entities to voice assistant capabilities (Google Assistant Traits and Alexa Smart Home Skills), manages cloud-based Text-to-Speech (TTS) and Speech-to-Text (STT), and provides a secure HTTP tunnel for cloud-to-local communication.

## Nabu Casa Cloud Integration (`cloud`)

The `cloud` component acts as the central coordinator for all cloud-based services. It manages the connection to the Nabu Casa infrastructure using the `hass-nabucasa` library [homeassistant/components/cloud/manifest.json:22-22]().

### Cloud Architecture and Data Flow
The `CloudClient` class handles the lifecycle of the cloud connection, including authentication via Cognito and maintaining the IoT connection [homeassistant/components/cloud/client.py]().

**Cloud-to-Local Communication Flow:**
1.  **Cloud Trigger:** A voice command (Alexa/Google) or Webhook is received by Nabu Casa servers.
2.  **Relay:** The command is sent through the secure SNITUN tunnel to the local HA instance.
3.  **Dispatch:** The `cloud` component receives the message and dispatches it to the appropriate sub-component (`google_assistant` or `alexa`).
4.  **Execution:** The sub-component maps the command to a Home Assistant service call.

### Cloud HTTP and WebSocket API
The cloud component exposes several HTTP views and WebSocket commands to manage preferences, sync devices, and handle account linking [homeassistant/components/cloud/http_api.py:105-122]().

| Endpoint / Command | Function | File |
| :--- | :--- | :--- |
| `google_assistant_get` | Retrieves Google Assistant configuration | [homeassistant/components/cloud/http_api.py:124-124]() |
| `alexa_sync` | Triggers an Alexa endpoint discovery | [homeassistant/components/cloud/http_api.py:130-130]() |
| `/api/cloud/google_actions/sync` | Triggers Google HomeGraph sync | [homeassistant/components/cloud/http_api.py:134-134]() |
| `websocket_remote_connect` | Enables the Remote UI tunnel | [homeassistant/components/cloud/http_api.py:114-114]() |

Sources: [homeassistant/components/cloud/__init__.py](), [homeassistant/components/cloud/http_api.py](), [homeassistant/components/cloud/client.py]()

---

## Google Assistant Integration

The `google_assistant` component implements the Google Smart Home API. It maps Home Assistant entities to Google Assistant **Types** and **Traits**.

### Entity Mapping
Entities are mapped based on their domain and `device_class`.
- **Types:** Defined in `DOMAIN_TO_GOOGLE_TYPES` [homeassistant/components/google_assistant/const.py](). For example, `light` domain maps to `action.devices.types.LIGHT`.
- **Traits:** Defined in `trait.py`. Traits represent capabilities like `Brightness`, `OnOff`, or `TemperatureSetting` [homeassistant/components/google_assistant/trait.py:175-198]().

### Trait Implementation
Each trait is a class inheriting from `_Trait` (implicitly, as `trait.py` defines many trait classes). Key methods include:
- `supported()`: Determines if an entity supports the trait [tests/components/google_assistant/test_trait.py:112-114](). For example, `BrightnessTrait.supported` checks for `LightEntityFeature.BRIGHTNESS` or `supported_color_modes` [tests/components/google_assistant/test_trait.py:112-114]().
- `sync_attributes()`: Returns static attributes for the SYNC intent [tests/components/google_assistant/test_trait.py:122-122](). For `BrightnessTrait`, this returns an empty dictionary [tests/components/google_assistant/test_trait.py:122-122]().
- `query_attributes()`: Returns current state for the QUERY intent [tests/components/google_assistant/test_trait.py:124-124](). For `BrightnessTrait`, this returns the current brightness percentage [tests/components/google_assistant/test_trait.py:124-124]().
- `execute()`: Handles COMMAND intents by calling HA services [tests/components/google_assistant/test_trait.py:129-131](). For `BrightnessTrait`, this calls `light.turn_on` with `brightness_pct` [tests/components/google_assistant/test_trait.py:129-131]().

### Natural Language to Code Entity Space (Google)

Title: Google Assistant Command Execution Flow
```mermaid
graph TD
    subgraph CloudSpace["Cloud Space"]
        G["Google Assistant Cloud"] -- "action.devices.commands.BrightnessAbsolute" --> NC["Nabu Casa Cloud"]
    end

    subgraph HACore["Home Assistant Core"]
        NC -- "Secure Tunnel" --> CH["cloud/http_api.py:CloudLoginView"]
        CH -- "POST /api/google_assistant" --> GSH["google_assistant/http.py:GoogleAssistantSyncView.post"]
        GSH -- "Calls smart_home.async_handle_message" --> SH_HANDLE["google_assistant/smart_home.py:async_handle_message"]
        SH_HANDLE -- "Dispatches to trait.execute" --> BT_EXECUTE["google_assistant/trait.py:BrightnessTrait.execute"]
        BT_EXECUTE -- "hass.services.async_call(light.turn_on)" --> LS["light.turn_on Service"]
    end

    LS --> E["light.kitchen State Change"]
```
Sources: [homeassistant/components/google_assistant/trait.py](), [homeassistant/components/google_assistant/smart_home.py](), [homeassistant/components/google_assistant/const.py](), [homeassistant/components/cloud/http_api.py:134-134](), [homeassistant/components/google_assistant/http.py](), [tests/components/google_assistant/test_trait.py:112-142]()

---

## Alexa Smart Home Integration

The `alexa` component implements the Alexa Smart Home Skill API (v3). It uses **Capabilities** to describe entity features.

### Capability System
Unlike Google's traits, Alexa uses interfaces (e.g., `Alexa.PowerController`).
- **`AlexaCapability`**: Base class for all interfaces [homeassistant/components/alexa/capabilities.py:155-163]().
- **`ENTITY_ADAPTERS`**: A registry that maps HA domains to `AlexaEntity` wrappers [homeassistant/components/alexa/entities.py:135-135]().
- **`HANDLERS`**: A registry of functions that process specific Alexa directives [homeassistant/components/alexa/handlers.py:192-198]().

### Directives and Responses
When Alexa sends a directive (e.g., `TurnOn`), the `async_handle_message` function in `smart_home.py` identifies the correct handler [tests/components/alexa/test_smart_home.py:140-140]().

| Interface | HA Service | Handler Function |
| :--- | :--- | :--- |
| `Alexa.PowerController` | `homeassistant.turn_on` | `async_api_turn_on` [homeassistant/components/alexa/handlers.py:226-226]() |
| `Alexa.BrightnessController` | `light.turn_on` | `async_api_set_brightness` [homeassistant/components/alexa/handlers.py:300-300]() |
| `Alexa.Discovery` | N/A | `async_api_discovery` [homeassistant/components/alexa/handlers.py:191-191]() |

### Natural Language to Code Entity Space (Alexa)

Title: Alexa Capability Mapping and Execution
```mermaid
graph TD
    subgraph AlexaInterfaceSpace["Alexa Interface Space"]
        D["Directive: Alexa.PowerController/TurnOn"]
    end

    subgraph CodeLogicSpace["Code Logic Space"]
        D -- "Received by smart_home.async_handle_message" --> SH_HANDLE["alexa/smart_home.py:async_handle_message"]
        SH_HANDLE -- "Dispatches to HANDLERS registry" --> HANDLER["alexa/handlers.py:_async_call_service"]
        HANDLER -- "Gets AlexaEntity from config" --> GET_ENTITY["alexa/entities.py:async_get_entities"]
        GET_ENTITY -- "Uses AlexaPowerController capability" --> CAPABILITY["alexa/capabilities.py:AlexaPowerController"]
        CAPABILITY -- "Calls hass.services.async_call" --> SC["homeassistant.turn_on Service"]
    end

    SC --> SE["switch.living_room State Change"]
```
Sources: [homeassistant/components/alexa/capabilities.py](), [homeassistant/components/alexa/handlers.py](), [homeassistant/components/alexa/entities.py](), [homeassistant/components/alexa/smart_home.py]()

---

## State Reporting

Both platforms support proactive state reporting, where Home Assistant pushes state changes to the cloud so the assistants have up-to-date info without polling.

-   **Google Assistant:** Uses `report_state.py`. It listens for `EVENT_STATE_CHANGED` and posts updates to the Google HomeGraph API.
-   **Alexa:** Uses `state_report.py`. It sends `ChangeReport` events to the Alexa Event Gateway [homeassistant/components/alexa/state_report.py](). The `async_enable_proactive_mode` function is responsible for enabling this [homeassistant/components/alexa/state_report.py:136-136]().

Sources: [homeassistant/components/google_assistant/report_state.py](), [homeassistant/components/google_assistant/helpers.py](), [homeassistant/components/alexa/state_report.py](), [homeassistant/components/alexa/handlers.py]()

## Cloud Voice Services (TTS/STT)

The cloud integration provides high-quality voice synthesis and recognition platforms.
-   **TTS:** Implemented in `homeassistant/components/cloud/tts.py`. It leverages Nabu Casa's cloud-based neural voices [homeassistant/components/cloud/manifest.json:22-22](). The available voices are defined in `hass_nabucasa.voice_data.TTS_VOICES` [homeassistant/components/cloud/http_api.py:20-20]().
-   **STT:** Implemented in `homeassistant/components/cloud/stt.py`, providing speech-to-text for the Assist pipeline [homeassistant/components/cloud/manifest.json:22-22](). The `preview_features` in `manifest.json` indicate `stt_v2` is available [homeassistant/components/cloud/manifest.json:16-21]().

Sources: [homeassistant/components/cloud/__init__.py:90-95](), [homeassistant/components/cloud/manifest.json](), [homeassistant/components/cloud/http_api.py:20-20]()

---

# Page: KNX and Wired Bus Protocols

# KNX and Wired Bus Protocols

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [homeassistant/components/knx/__init__.py](homeassistant/components/knx/__init__.py)
- [homeassistant/components/knx/binary_sensor.py](homeassistant/components/knx/binary_sensor.py)
- [homeassistant/components/knx/button.py](homeassistant/components/knx/button.py)
- [homeassistant/components/knx/climate.py](homeassistant/components/knx/climate.py)
- [homeassistant/components/knx/config_flow.py](homeassistant/components/knx/config_flow.py)
- [homeassistant/components/knx/const.py](homeassistant/components/knx/const.py)
- [homeassistant/components/knx/cover.py](homeassistant/components/knx/cover.py)
- [homeassistant/components/knx/device_trigger.py](homeassistant/components/knx/device_trigger.py)
- [homeassistant/components/knx/diagnostics.py](homeassistant/components/knx/diagnostics.py)
- [homeassistant/components/knx/dpt.py](homeassistant/components/knx/dpt.py)
- [homeassistant/components/knx/expose.py](homeassistant/components/knx/expose.py)
- [homeassistant/components/knx/fan.py](homeassistant/components/knx/fan.py)
- [homeassistant/components/knx/icons.json](homeassistant/components/knx/icons.json)
- [homeassistant/components/knx/knx_module.py](homeassistant/components/knx/knx_module.py)
- [homeassistant/components/knx/light.py](homeassistant/components/knx/light.py)
- [homeassistant/components/knx/manifest.json](homeassistant/components/knx/manifest.json)
- [homeassistant/components/knx/notify.py](homeassistant/components/knx/notify.py)
- [homeassistant/components/knx/number.py](homeassistant/components/knx/number.py)
- [homeassistant/components/knx/project.py](homeassistant/components/knx/project.py)
- [homeassistant/components/knx/quality_scale.yaml](homeassistant/components/knx/quality_scale.yaml)
- [homeassistant/components/knx/scene.py](homeassistant/components/knx/scene.py)
- [homeassistant/components/knx/schema.py](homeassistant/components/knx/schema.py)
- [homeassistant/components/knx/select.py](homeassistant/components/knx/select.py)
- [homeassistant/components/knx/sensor.py](homeassistant/components/knx/sensor.py)
- [homeassistant/components/knx/services.py](homeassistant/components/knx/services.py)
- [homeassistant/components/knx/services.yaml](homeassistant/components/knx/services.yaml)
- [homeassistant/components/knx/storage/config_store.py](homeassistant/components/knx/storage/config_store.py)
- [homeassistant/components/knx/storage/const.py](homeassistant/components/knx/storage/const.py)
- [homeassistant/components/knx/storage/dpa.py](homeassistant/components/knx/storage/dpa.py)
- [homeassistant/components/knx/storage/entity_store_schema.py](homeassistant/components/knx/storage/entity_store_schema.py)
- [homeassistant/components/knx/storage/entity_store_validation.py](homeassistant/components/knx/storage/entity_store_validation.py)
- [homeassistant/components/knx/storage/entity_suggestions/__init__.py](homeassistant/components/knx/storage/entity_suggestions/__init__.py)
- [homeassistant/components/knx/storage/entity_suggestions/base.py](homeassistant/components/knx/storage/entity_suggestions/base.py)
- [homeassistant/components/knx/storage/entity_suggestions/const.py](homeassistant/components/knx/storage/entity_suggestions/const.py)
- [homeassistant/components/knx/storage/entity_suggestions/functional_blocks.py](homeassistant/components/knx/storage/entity_suggestions/functional_blocks.py)
- [homeassistant/components/knx/storage/expose_controller.py](homeassistant/components/knx/storage/expose_controller.py)
- [homeassistant/components/knx/storage/knx_selector.py](homeassistant/components/knx/storage/knx_selector.py)
- [homeassistant/components/knx/storage/migration.py](homeassistant/components/knx/storage/migration.py)
- [homeassistant/components/knx/storage/time_server.py](homeassistant/components/knx/storage/time_server.py)
- [homeassistant/components/knx/strings.json](homeassistant/components/knx/strings.json)
- [homeassistant/components/knx/switch.py](homeassistant/components/knx/switch.py)
- [homeassistant/components/knx/telegrams.py](homeassistant/components/knx/telegrams.py)
- [homeassistant/components/knx/trigger.py](homeassistant/components/knx/trigger.py)
- [homeassistant/components/knx/triggers.yaml](homeassistant/components/knx/triggers.yaml)
- [homeassistant/components/knx/validation.py](homeassistant/components/knx/validation.py)
- [homeassistant/components/knx/weather.py](homeassistant/components/knx/weather.py)
- [homeassistant/components/knx/websocket.py](homeassistant/components/knx/websocket.py)
- [homeassistant/components/modbus/__init__.py](homeassistant/components/modbus/__init__.py)
- [homeassistant/components/modbus/binary_sensor.py](homeassistant/components/modbus/binary_sensor.py)
- [homeassistant/components/modbus/climate.py](homeassistant/components/modbus/climate.py)
- [homeassistant/components/modbus/const.py](homeassistant/components/modbus/const.py)
- [homeassistant/components/modbus/cover.py](homeassistant/components/modbus/cover.py)
- [homeassistant/components/modbus/entity.py](homeassistant/components/modbus/entity.py)
- [homeassistant/components/modbus/fan.py](homeassistant/components/modbus/fan.py)
- [homeassistant/components/modbus/light.py](homeassistant/components/modbus/light.py)
- [homeassistant/components/modbus/manifest.json](homeassistant/components/modbus/manifest.json)
- [homeassistant/components/modbus/modbus.py](homeassistant/components/modbus/modbus.py)
- [homeassistant/components/modbus/sensor.py](homeassistant/components/modbus/sensor.py)
- [homeassistant/components/modbus/strings.json](homeassistant/components/modbus/strings.json)
- [homeassistant/components/modbus/switch.py](homeassistant/components/modbus/switch.py)
- [homeassistant/components/modbus/validators.py](homeassistant/components/modbus/validators.py)
- [homeassistant/components/upb/services.yaml](homeassistant/components/upb/services.yaml)
- [homeassistant/components/vallox/services.yaml](homeassistant/components/vallox/services.yaml)
- [homeassistant/components/velbus/__init__.py](homeassistant/components/velbus/__init__.py)
- [homeassistant/components/velbus/binary_sensor.py](homeassistant/components/velbus/binary_sensor.py)
- [homeassistant/components/velbus/button.py](homeassistant/components/velbus/button.py)
- [homeassistant/components/velbus/climate.py](homeassistant/components/velbus/climate.py)
- [homeassistant/components/velbus/config_flow.py](homeassistant/components/velbus/config_flow.py)
- [homeassistant/components/velbus/const.py](homeassistant/components/velbus/const.py)
- [homeassistant/components/velbus/cover.py](homeassistant/components/velbus/cover.py)
- [homeassistant/components/velbus/diagnostics.py](homeassistant/components/velbus/diagnostics.py)
- [homeassistant/components/velbus/entity.py](homeassistant/components/velbus/entity.py)
- [homeassistant/components/velbus/icons.json](homeassistant/components/velbus/icons.json)
- [homeassistant/components/velbus/light.py](homeassistant/components/velbus/light.py)
- [homeassistant/components/velbus/manifest.json](homeassistant/components/velbus/manifest.json)
- [homeassistant/components/velbus/quality_scale.yaml](homeassistant/components/velbus/quality_scale.yaml)
- [homeassistant/components/velbus/select.py](homeassistant/components/velbus/select.py)
- [homeassistant/components/velbus/sensor.py](homeassistant/components/velbus/sensor.py)
- [homeassistant/components/velbus/services.py](homeassistant/components/velbus/services.py)
- [homeassistant/components/velbus/services.yaml](homeassistant/components/velbus/services.yaml)
- [homeassistant/components/velbus/strings.json](homeassistant/components/velbus/strings.json)
- [homeassistant/components/velbus/switch.py](homeassistant/components/velbus/switch.py)
- [homeassistant/components/vesync/services.yaml](homeassistant/components/vesync/services.yaml)
- [homeassistant/components/vicare/services.yaml](homeassistant/components/vicare/services.yaml)
- [homeassistant/components/wemo/services.yaml](homeassistant/components/wemo/services.yaml)
- [tests/components/knx/README.md](tests/components/knx/README.md)
- [tests/components/knx/__init__.py](tests/components/knx/__init__.py)
- [tests/components/knx/conftest.py](tests/components/knx/conftest.py)
- [tests/components/knx/fixtures/config_store_binarysensor.json](tests/components/knx/fixtures/config_store_binarysensor.json)
- [tests/components/knx/fixtures/config_store_binarysensor_v2_1.json](tests/components/knx/fixtures/config_store_binarysensor_v2_1.json)
- [tests/components/knx/fixtures/config_store_cover.json](tests/components/knx/fixtures/config_store_cover.json)
- [tests/components/knx/fixtures/config_store_light.json](tests/components/knx/fixtures/config_store_light.json)
- [tests/components/knx/fixtures/config_store_light_switch.json](tests/components/knx/fixtures/config_store_light_switch.json)
- [tests/components/knx/snapshots/test_diagnostic.ambr](tests/components/knx/snapshots/test_diagnostic.ambr)
- [tests/components/knx/snapshots/test_websocket.ambr](tests/components/knx/snapshots/test_websocket.ambr)
- [tests/components/knx/test_binary_sensor.py](tests/components/knx/test_binary_sensor.py)
- [tests/components/knx/test_button.py](tests/components/knx/test_button.py)
- [tests/components/knx/test_climate.py](tests/components/knx/test_climate.py)
- [tests/components/knx/test_config_flow.py](tests/components/knx/test_config_flow.py)
- [tests/components/knx/test_config_store.py](tests/components/knx/test_config_store.py)
- [tests/components/knx/test_cover.py](tests/components/knx/test_cover.py)
- [tests/components/knx/test_device.py](tests/components/knx/test_device.py)
- [tests/components/knx/test_device_trigger.py](tests/components/knx/test_device_trigger.py)
- [tests/components/knx/test_diagnostic.py](tests/components/knx/test_diagnostic.py)
- [tests/components/knx/test_dpt.py](tests/components/knx/test_dpt.py)
- [tests/components/knx/test_entity_suggestions.py](tests/components/knx/test_entity_suggestions.py)
- [tests/components/knx/test_events.py](tests/components/knx/test_events.py)
- [tests/components/knx/test_expose.py](tests/components/knx/test_expose.py)
- [tests/components/knx/test_fan.py](tests/components/knx/test_fan.py)
- [tests/components/knx/test_init.py](tests/components/knx/test_init.py)
- [tests/components/knx/test_interface_device.py](tests/components/knx/test_interface_device.py)
- [tests/components/knx/test_knx_selectors.py](tests/components/knx/test_knx_selectors.py)
- [tests/components/knx/test_light.py](tests/components/knx/test_light.py)
- [tests/components/knx/test_llm_api.py](tests/components/knx/test_llm_api.py)
- [tests/components/knx/test_number.py](tests/components/knx/test_number.py)
- [tests/components/knx/test_project.py](tests/components/knx/test_project.py)
- [tests/components/knx/test_scene.py](tests/components/knx/test_scene.py)
- [tests/components/knx/test_select.py](tests/components/knx/test_select.py)
- [tests/components/knx/test_sensor.py](tests/components/knx/test_sensor.py)
- [tests/components/knx/test_services.py](tests/components/knx/test_services.py)
- [tests/components/knx/test_switch.py](tests/components/knx/test_switch.py)
- [tests/components/knx/test_telegrams.py](tests/components/knx/test_telegrams.py)
- [tests/components/knx/test_text.py](tests/components/knx/test_text.py)
- [tests/components/knx/test_time_server.py](tests/components/knx/test_time_server.py)
- [tests/components/knx/test_trigger.py](tests/components/knx/test_trigger.py)
- [tests/components/knx/test_websocket.py](tests/components/knx/test_websocket.py)
- [tests/components/modbus/conftest.py](tests/components/modbus/conftest.py)
- [tests/components/modbus/test_binary_sensor.py](tests/components/modbus/test_binary_sensor.py)
- [tests/components/modbus/test_climate.py](tests/components/modbus/test_climate.py)
- [tests/components/modbus/test_cover.py](tests/components/modbus/test_cover.py)
- [tests/components/modbus/test_fan.py](tests/components/modbus/test_fan.py)
- [tests/components/modbus/test_init.py](tests/components/modbus/test_init.py)
- [tests/components/modbus/test_light.py](tests/components/modbus/test_light.py)
- [tests/components/modbus/test_sensor.py](tests/components/modbus/test_sensor.py)
- [tests/components/modbus/test_switch.py](tests/components/modbus/test_switch.py)
- [tests/components/velbus/__init__.py](tests/components/velbus/__init__.py)
- [tests/components/velbus/conftest.py](tests/components/velbus/conftest.py)
- [tests/components/velbus/snapshots/test_binary_sensor.ambr](tests/components/velbus/snapshots/test_binary_sensor.ambr)
- [tests/components/velbus/snapshots/test_button.ambr](tests/components/velbus/snapshots/test_button.ambr)
- [tests/components/velbus/snapshots/test_cover.ambr](tests/components/velbus/snapshots/test_cover.ambr)
- [tests/components/velbus/snapshots/test_diagnostics.ambr](tests/components/velbus/snapshots/test_diagnostics.ambr)
- [tests/components/velbus/snapshots/test_init.ambr](tests/components/velbus/snapshots/test_init.ambr)
- [tests/components/velbus/snapshots/test_light.ambr](tests/components/velbus/snapshots/test_light.ambr)
- [tests/components/velbus/snapshots/test_select.ambr](tests/components/velbus/snapshots/test_select.ambr)
- [tests/components/velbus/snapshots/test_sensor.ambr](tests/components/velbus/snapshots/test_sensor.ambr)
- [tests/components/velbus/snapshots/test_switch.ambr](tests/components/velbus/snapshots/test_switch.ambr)
- [tests/components/velbus/test_binary_sensor.py](tests/components/velbus/test_binary_sensor.py)
- [tests/components/velbus/test_button.py](tests/components/velbus/test_button.py)
- [tests/components/velbus/test_config_flow.py](tests/components/velbus/test_config_flow.py)
- [tests/components/velbus/test_cover.py](tests/components/velbus/test_cover.py)
- [tests/components/velbus/test_diagnostics.py](tests/components/velbus/test_diagnostics.py)
- [tests/components/velbus/test_init.py](tests/components/velbus/test_init.py)
- [tests/components/velbus/test_light.py](tests/components/velbus/test_light.py)
- [tests/components/velbus/test_select.py](tests/components/velbus/test_select.py)
- [tests/components/velbus/test_sensor.py](tests/components/velbus/test_sensor.py)
- [tests/components/velbus/test_services.py](tests/components/velbus/test_services.py)
- [tests/components/velbus/test_switch.py](tests/components/velbus/test_switch.py)

</details>



This page details the implementation of wired and bus protocols within Home Assistant, focusing on the KNX integration as a primary example. It also covers Modbus, Velbus, LCN, and Insteon, illustrating how these integrations leverage YAML-schema-driven integration patterns for configuration, entity management, and communication across physical layers.

## KNX Integration

The KNX integration (`knx` domain) provides connectivity to KNX installations, a standardized building control system. It utilizes the `xknx` library for communication and offers extensive configuration options through both YAML and the UI.

### Architecture Overview

The KNX integration is structured around the `KNXModule` class [homeassistant/components/knx/knx_module.py](), which encapsulates the `xknx` core and manages the lifecycle of KNX devices and entities within Home Assistant. It supports various connection types (automatic, tunneling, routing) and secure communication via KNX IP Secure.

**Diagram: KNX Integration Architecture & Data Flow**
```mermaid
graph TD
    subgraph "HomeAssistantCore"
        HA_Core["HomeAssistant"]
        ConfigEntry["ConfigEntry"]
        EventBus["EventBus"]
        EntityRegistry["EntityRegistry"]
    end

    subgraph "KNXDomain [homeassistant/components/knx]"
        KNXModule["KNXModule"]
        ConfigFlow["async_setup_entry"]
        Services["async_setup_services"]
        WebsocketAPI["register_panel"]
        YAMLConfig["CONFIG_SCHEMA"]
        UIConfigStore["ConfigStore"]
        ExposeHandler["create_combined_knx_exposure"]
    end

    subgraph "ExternalLibraries"
        XKNX["xknx"]
        XKNXProject["xknxproject"]
        KNXFrontend["knx-frontend"]
        TelegramStore["knx-telegram-store"]
    end

    HA_Core -- "Calls" --> ConfigFlow
    ConfigEntry -- "Provides config" --> ConfigFlow
    ConfigFlow -- "Instantiates" --> KNXModule
    KNXModule -- "Initializes" --> XKNX
    KNXModule -- "Manages" --> UIConfigStore
    KNXModule -- "Registers" --> Services
    KNXModule -- "Registers" --> WebsocketAPI
    YAMLConfig -- "Validates via probatio" --> KNXModule
    UIConfigStore -- "Persists to" --> EntityRegistry
    XKNX -- "Communicates with" --> KNXBus["KNX Bus"]
    XKNXProject -- "Used by" --> KNXModule
    KNXFrontend -- "Loaded via" --> WebsocketAPI
    TelegramStore -- "Logs telegrams" --> KNXModule

    style HA_Core fill:#f9f,stroke:#333,stroke-width:2px
    style KNXModule fill:#bbf,stroke:#333,stroke-width:2px
```
Sources:
- [homeassistant/components/knx/manifest.json:9-22]()
- [homeassistant/components/knx/__init__.py:106-167]()
- [homeassistant/components/knx/knx_module.py]()

### Configuration and Setup

The KNX integration supports both YAML configuration and UI-driven configuration. The `manifest.json` [homeassistant/components/knx/manifest.json:7]() sets `"config_flow": true`, enabling configuration flows for initial setup and device onboarding.

The `async_setup` function [homeassistant/components/knx/__init__.py:106-113]() handles the initial setup, storing YAML configuration in `hass.data[_KNX_YAML_CONFIG]`. `async_setup_entry` [homeassistant/components/knx/__init__.py:116-167]() loads the configuration entry, initializes `KNXModule`, and forwards platform setups.

The `CONFIG_SCHEMA` [homeassistant/components/knx/__init__.py:74-103]() defines the validation structure for YAML configuration using `probatio`.

**Diagram: KNX Configuration Setup Flow**
```mermaid
graph TD
    A["User Initiates Setup"] --> B{"Config Flow"};
    B -- "Connection Type" --> C{"Manual Tunnel / Routing"};
    C -- "Tunnel" --> D["Enter Host, Port, Local IP"];
    C -- "Routing" --> E["Enter Individual Address, Multicast"];
    C -- "Secure" --> F{"Key Source Menu"};
    F -- ".knxkeys" --> G["Upload Keyring File"];
    F -- "Manual" --> H["Enter Backbone Key"];
    D --> I["Validate Connection"];
    E --> I;
    G --> I;
    H --> I;
    I -- "Success" --> J["Create ConfigEntry"];
    J --> K["async_setup_entry"];
    K --> L["KNXModule.start()"];
    L --> M["Forward Platforms"];
    M --> N["Entity Registry"];
```
Sources:
- [homeassistant/components/knx/manifest.json:6]()
- [homeassistant/components/knx/__init__.py:74-167]()
- [homeassistant/components/knx/strings.json:1-127]()

### YAML and UI Entity Storage

KNX entities can be defined in `configuration.yaml` or managed through the Home Assistant UI. The `KNXModule` [homeassistant/components/knx/__init__.py:129]() coordinates both storage modes. Supported platforms are defined by `SUPPORTED_PLATFORMS_YAML` and `SUPPORTED_PLATFORMS_UI` [homeassistant/components/knx/const.py](). UI-managed entities use `ConfigStore` and `entity_store_schema.py` [homeassistant/components/knx/storage/entity_store_schema.py]() for persistence and validation.

Sources:
- [homeassistant/components/knx/__init__.py:128-164]()
- [homeassistant/components/knx/const.py]()
- [homeassistant/components/knx/storage/entity_store_schema.py]()

### Expose and Telegram Handling

Exposing Home Assistant states to the KNX bus is handled via `knx: expose:` in YAML [homeassistant/components/knx/__init__.py:143-146](). The `create_combined_knx_exposure` function [homeassistant/components/knx/expose.py]() creates `xknx` exposure instances. Telegram handling uses `xknx` combined with `knx-telegram-store` [homeassistant/components/knx/manifest.json:19]() to persist bus traffic for diagnostics and state inspection.

Sources:
- [homeassistant/components/knx/__init__.py:143-146]()
- [homeassistant/components/knx/manifest.json:19]()
- [homeassistant/components/knx/expose.py]()

### KNX Schema Validation

The `schema.py` [homeassistant/components/knx/schema.py]() module defines `probatio` validation schemas for KNX entities. Sub-validators such as `_number_limit_sub_validator` [homeassistant/components/knx/schema.py:96-108]() validate ranges and step sizes against Data Point Types (DPT), while `button_payload_sub_validator` [homeassistant/components/knx/schema.py:117-145]() verifies button payloads.

Sources:
- [homeassistant/components/knx/schema.py:1-145]()

---

## Modbus Integration

The Modbus integration (`modbus` domain) connects Home Assistant to Modbus devices across TCP, UDP, serial (RTU/ASCII), and RTU over TCP.

### Core Components

The entry point `async_setup` [homeassistant/components/modbus/__init__.py:46-54]() initializes Modbus services and WebSocket APIs. The core connection wrapper is `ModbusHub` [homeassistant/components/modbus/modbus.py:181-182](), which manages `pymodbus` clients (`AsyncModbusSerialClient`, `AsyncModbusTcpClient`, `AsyncModbusUdpClient`) [homeassistant/components/modbus/modbus.py:7-11]() and handles reconnect logic.

Sources:
- [homeassistant/components/modbus/__init__.py:46-54]()
- [homeassistant/components/modbus/modbus.py:7-11,181-182]()

### Configuration and Validation

Configuration is validated via `CONFIG_SCHEMA` [homeassistant/components/modbus/__init__.py:11]() and auxiliary validator functions in `validators.py` [homeassistant/components/modbus/validators.py](). Key validation functions include:
- `struct_validator` [homeassistant/components/modbus/validators.py:137-204](): Validates `structure` and `count` parameters against data types and byte/word swapping options.
- `hvac_fixedsize_reglist_validator` [homeassistant/components/modbus/validators.py:207-222](): Ensures register lists for HVAC modes match the expected size.

Sources:
- [homeassistant/components/modbus/__init__.py:11]()
- [homeassistant/components/modbus/validators.py:137-222]()

### Entity Implementation

Modbus entities inherit from `ModbusStructEntity` [homeassistant/components/modbus/entity.py](). For instance, `ModbusThermostat` [homeassistant/components/modbus/climate.py:137]() maps Home Assistant climate actions and HVAC modes to Modbus registers.

**Diagram: Modbus Sensor Data Flow**
```mermaid
graph TD
    A["YAML Config"] --> B["modbus/validators.py"];
    B --> C["ModbusRegisterSensor"];
    C --> D["ModbusHub"];
    D --> E["pymodbus client"];
    E --> F["Modbus Device"];
    F --> E;
    E --> D;
    D --> C;
    C --> G["Home Assistant State Machine"];
    G --> H["Frontend UI"];
```
Sources:
- [homeassistant/components/modbus/validators.py]()
- [homeassistant/components/modbus/sensor.py]()
- [homeassistant/components/modbus/modbus.py:181]()

---

## Velbus Integration

The Velbus integration (`velbus` domain) connects to Velbus home automation hardware over USB or network interfaces. Its manifest specifies `config_flow: true` and `dependencies: ["usb", "file_upload"]` [homeassistant/components/velbus/manifest.json:6-8](), utilizing the `velbus-aio` library [homeassistant/components/velbus/manifest.json:20]() for async protocol handling.

Sources:
- [homeassistant/components/velbus/manifest.json:1-39]()

---

## Other Wired and Bus Protocols

Home Assistant supports additional wired bus systems, such as **LCN** and **Insteon**, which share common integration patterns:
1. **External Protocol Libraries**: Leveraging dedicated packages for low-level socket or serial communication.
2. **YAML and UI Schemas**: Using strict schema validators (`probatio` or Voluptuous) to verify register maps, addresses, and data formats.
3. **Hub/Gateway Abstraction**: Centralizing connection pools, state polling, and event dispatchers into hub classes.
4. **Entity Platforms**: Forwarding specialized device domains (sensors, switches, climate, covers) to Home Assistant platforms.

Sources:
- [homeassistant/components/knx/manifest.json]()
- [homeassistant/components/modbus/manifest.json]()
- [homeassistant/components/velbus/manifest.json]()

---

# Page: Example Device Integrations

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

# Page: Shelly Devices

# Shelly Devices

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [homeassistant/components/shelly/__init__.py](homeassistant/components/shelly/__init__.py)
- [homeassistant/components/shelly/binary_sensor.py](homeassistant/components/shelly/binary_sensor.py)
- [homeassistant/components/shelly/button.py](homeassistant/components/shelly/button.py)
- [homeassistant/components/shelly/climate.py](homeassistant/components/shelly/climate.py)
- [homeassistant/components/shelly/config_flow.py](homeassistant/components/shelly/config_flow.py)
- [homeassistant/components/shelly/const.py](homeassistant/components/shelly/const.py)
- [homeassistant/components/shelly/coordinator.py](homeassistant/components/shelly/coordinator.py)
- [homeassistant/components/shelly/cover.py](homeassistant/components/shelly/cover.py)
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



This page walks through the Shelly integration (`homeassistant/components/shelly/`) as an architectural case study. It demonstrates how Home Assistant handles diverse hardware generations (CoAP for Gen1, RPC over WebSocket for Gen2/Gen3/Gen4), dual coordinator patterns for push updates and polling fallback, sleeping (battery-powered) device state restoration, and broad dynamic entity creation from device capabilities.

## Device Generations and Communication Protocols

Shelly devices span multiple hardware generations with distinct underlying protocols. The integration relies on the external library `aioshelly` to handle protocol translations, encapsulating generation differences behind unified coordinator interfaces.

### Generation Overview

| Generation | Communication Protocols | Key Models |
| :--- | :--- | :--- |
| **Gen1** | CoAP (Push, UDP 5683), REST (Polling) | Shelly 1, Shelly 2.5, Shelly EM, Shelly Dimmer, Shelly H&T |
| **Gen2 / Gen3** | RPC over WebSocket (Push), RPC over HTTP | Shelly Plus 1, Shelly Pro 4PM, Shelly Wall Display |
| **Gen4** | RPC over WebSocket, Bluetooth (BLE) | Newest Gen4 devices |

**Sources:** [homeassistant/components/shelly/utils.py:10-31](), [homeassistant/components/shelly/manifest.json:2-36]()

### Protocol Architecture

The integration initializes singleton protocol contexts (`get_coap_context` for Gen1 CoAP listener and `get_ws_context` for Gen2+ WebSocket servers) to share socket resources across config entries.

```mermaid
graph TB
    subgraph "Gen1 Block-based"
        GEN1_DEV["Shelly Gen1 Device"]
        GEN1_COAP["CoAP Push UDP 5683"]
        GEN1_REST["REST API HTTP"]
        GEN1_DEV --> GEN1_COAP
        GEN1_DEV --> GEN1_REST
    end
    
    subgraph "Gen2+ RPC-based"
        GEN2_DEV["Shelly Gen2/3/4 Device"]
        GEN2_WS["WebSocket Push Outbound"]
        GEN2_RPC["RPC over HTTP"]
        GEN2_DEV --> GEN2_WS
        GEN2_DEV --> GEN2_RPC
    end
    
    subgraph "Code Entity Space"
        COAP_CTX["get_coap_context()<br/>COAP Context Singleton"]
        WS_CTX["get_ws_context()<br/>WsServer Singleton"]
        BLOCK_COORD["ShellyBlockCoordinator<br/>coordinator.py"]
        RPC_COORD["ShellyRpcCoordinator<br/>coordinator.py"]
        
        GEN1_COAP --> COAP_CTX
        GEN2_WS --> WS_CTX
        
        COAP_CTX --> BLOCK_COORD
        WS_CTX --> RPC_COORD
    end
```

**Sources:** [homeassistant/components/shelly/__init__.py:193-206](), [homeassistant/components/shelly/coordinator.py:120-152]()

## Coordinator Architecture

Shelly devices use specialized subclasses of `DataUpdateCoordinator` to manage connectivity, push notification callbacks, and periodic polling backups.

### Coordinator Hierarchy

```mermaid
graph TB
    BASE["ShellyCoordinatorBase<br/>DataUpdateCoordinator"]
    
    BLOCK["ShellyBlockCoordinator<br/>Gen1 CoAP Updates"]
    REST["ShellyRestCoordinator<br/>Gen1 REST Polling"]
    RPC["ShellyRpcCoordinator<br/>Gen2+ WS Updates"]
    RPC_POLL["ShellyRpcPollingCoordinator<br/>Gen2+ REST Polling"]
    
    BASE --> BLOCK
    BASE --> REST
    BASE --> RPC
    BASE --> RPC_POLL
    
    subgraph "Update Handling"
        BLOCK_UPD["_async_handle_update()<br/>BlockUpdateType"]
        RPC_UPD["_handle_update()<br/>RpcUpdateType"]
        BLOCK --> BLOCK_UPD
        RPC --> RPC_UPD
    end
```

**Sources:** [homeassistant/components/shelly/coordinator.py:120-152]()

### Setup and Selection Logic

When an entry is set up via `async_setup_entry` [homeassistant/components/shelly/__init__.py:166](), the integration checks the device generation and sleep settings:
- **Gen1**: Initializes `ShellyBlockCoordinator` (push via CoAP) and `ShellyRestCoordinator` for auxiliary attributes.
- **Gen2+ (Mains powered)**: Initializes `ShellyRpcCoordinator` (push via WebSocket) and `ShellyRpcPollingCoordinator` as a safety net.
- **Gen2+ (Sleeping)**: Initializes only `ShellyRpcCoordinator`, since polling sleeping RPC devices wastes resources and fails when the device sleeps.

**Sources:** [homeassistant/components/shelly/__init__.py:182-187]()

## Sleeping Device Support

Battery-powered Shelly devices (such as Shelly H&T, Motion, or Door/Window sensors) spend most of their time in deep sleep to conserve battery. 

### Restoration Flow

1.  **Config Entry Setup**: When `sleep_period` > 0, `async_setup_entry_block` or `async_setup_entry_rpc` checks if the device is currently initialized [homeassistant/components/shelly/entity.py:46]().
2.  **Registry Restoration**: If the device is offline (sleeping), setup bypasses immediate live polling and instead invokes `async_restore_block_attribute_entities` or `async_restore_rpc_attribute_entities` [homeassistant/components/shelly/entity.py:51](). It reads matching entries from the `EntityRegistry` so entities remain visible in Home Assistant with their last known state.
3.  **State Rehydration**: Entities that inherit from `RestoreSensor` (such as `RpcSleepingSensor`) fetch extra stored sensor data during `async_added_to_hass` [homeassistant/components/sensor:12](), [homeassistant/components/shelly/sensor.py:200-224]().
4.  **Wake-Up Push**: When the device wakes up, transmits its payload via CoAP/WS, and connects, the coordinator processes the update and re-enables live updates.

**Sources:** [homeassistant/components/shelly/entity.py:46-58](), [homeassistant/components/shelly/sensor.py:200-225]()

## Entity Mapping and Capabilities

Shelly integrations generate a broad spectrum of platform entities depending on the device's advertised capabilities.

### Block Device Mapping (Gen1)
Gen1 devices expose structured `Block` objects where each block type (`relay`, `sensor`, `emeter`, `roller`) has discrete sensor IDs mapped to Home Assistant platforms.

| Block Type | Sensor ID | HA Domain / Platform |
| :--- | :--- | :--- |
| `relay` | `power` | `sensor` |
| `relay` | `output` | `switch` |
| `sensor` | `temp` | `sensor` |
| `device` | `battery` | `sensor` |

**Sources:** [homeassistant/components/shelly/sensor.py:75-79](), [homeassistant/components/shelly/entity.py:72-106]()

### RPC Device Mapping (Gen2+)
Gen2+ devices use a component-key architecture (e.g., `switch:0`, `input:1`, `cover:0`) mapped using description dictionaries.

```python
# Example RpcSensorDescription pattern used across sensor.py
@dataclass(frozen=True, kw_only=True)
class RpcSensorDescription(RpcEntityDescription, SensorEntityDescription):
    """Class to describe a RPC sensor."""
    emeter_phase: str | None = None
```

**Sources:** [homeassistant/components/shelly/sensor.py:81-86]()

### Virtual Components
Gen2/Gen3 devices support user-defined virtual components (such as custom booleans, enums, and numbers) configured via scripts or device settings. The integration discovers these dynamically:

```mermaid
graph LR
    subgraph "Shelly Device State"
        V_CONFIG["device.config['boolean:200']"]
        V_STATUS["device.status['boolean:200']"]
    end
    
    subgraph "Entity Discovery Pipeline"
        DETECTOR["get_virtual_component_ids()"]
        VIEW_CHECK["is_view_for_platform()"]
        PLATFORM_MAP["VIRTUAL_COMPONENTS_MAP"]
        
        V_CONFIG --> DETECTOR
        DETECTOR --> VIEW_CHECK
        VIEW_CHECK --> PLATFORM_MAP
        PLATFORM_MAP --> SWITCH["Switch Entity<br/>switch.py"]
    end
```

**Sources:** [homeassistant/components/shelly/utils.py:60-81]()

## Summary of Key Classes

| Class Name | File Path | Role |
| :--- | :--- | :--- |
| `ShellyCoordinatorBase` | `homeassistant/components/shelly/coordinator.py` | Base class for all Shelly coordinators providing common reload and lifecycle hooks. |
| `ShellyBlockCoordinator` | `homeassistant/components/shelly/coordinator.py` | Manages Gen1 CoAP push updates and block state synchronization. |
| `ShellyRpcCoordinator` | `homeassistant/components/shelly/coordinator.py` | Manages Gen2+ WebSocket connections and RPC event dispatching. |
| `RpcSensor` | `homeassistant/components/shelly/sensor.py` | Represents Gen2+ RPC-backed numerical or option sensors. |
| `ShellyConfigFlow` | `homeassistant/components/shelly/config_flow.py` | Handles Zeroconf discovery, manual IP entry, and BLE provisioning flows. |

**Sources:** [homeassistant/components/shelly/coordinator.py:120-123](), [homeassistant/components/shelly/sensor.py:92-95](), [homeassistant/components/shelly/config_flow.py:220-223]()

---
Sources:
- [homeassistant/components/shelly/__init__.py]()
- [homeassistant/components/shelly/const.py]()
- [homeassistant/components/shelly/coordinator.py]()
- [homeassistant/components/shelly/entity.py]()
- [homeassistant/components/shelly/manifest.json]()
- [homeassistant/components/shelly/sensor.py]()
- [homeassistant/components/shelly/utils.py]()

---

# Page: ESPHome Integration

# ESPHome Integration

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
- [homeassistant/components/shelly/diagnostics.py](homeassistant/components/shelly/diagnostics.py)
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
- [tests/components/shelly/test_diagnostics.py](tests/components/shelly/test_diagnostics.py)

</details>



The ESPHome integration provides a high-performance, native API-based connection to devices running ESPHome firmware. Unlike protocol-heavy integrations like MQTT, this integration utilizes the `aioesphomeapi` library to communicate over a custom TCP protocol, allowing for low-latency state updates, service calls, and advanced features like Bluetooth proxying and voice assistant satellite functionality.

## Architecture Overview

The integration is structured around a long-lived connection managed by a `ReconnectLogic` loop. It maintains a local cache of the device's entity metadata and state to ensure Home Assistant remains responsive even during transient network interruptions.

### Key Components
*   **`APIClient`**: The core communication class from `aioesphomeapi` used to interact with the device [homeassistant/components/esphome/__init__.py:6-6]().
*   **`RuntimeEntryData`**: A container for the active state of a config entry, including the client, loaded platforms, and entity state cache [homeassistant/components/esphome/entry_data.py:173-197]().
*   **`ESPHomeManager`**: Manages the lifecycle of the connection, including authentication, log subscription, and handling Home Assistant service calls initiated by the device [homeassistant/components/esphome/manager.py:27-36]().

### Data Flow: Device to Code
The following diagram illustrates how a physical ESPHome component's state reaches the Home Assistant entity.

**State Update Pipeline**
```mermaid
graph TD
    Device["ESPHome Device"] -- "Native API (Protobuf)" --> Client["aioesphomeapi.APIClient"]
    Client -- "on_state_callback" --> RuntimeData["RuntimeEntryData.state"]
    RuntimeData -- "dispatch" --> Subscription["state_subscriptions"]
    Subscription --> HA_Entity["EsphomeEntity.async_write_ha_state"]
    HA_Entity --> StateMachine["Home Assistant State Machine"]

    subgraph "Code Entities"
        Client
        RuntimeData
        HA_Entity
    end
```
Sources: [homeassistant/components/esphome/entry_data.py:180-182](), [homeassistant/components/esphome/entity.py:1-45]()

## Manager Lifecycle and Connection

The `ESPHomeManager` is initialized during `async_setup_entry` [homeassistant/components/esphome/__init__.py:111-139](). It uses `ReconnectLogic` from the API library to maintain a persistent connection.

### Connection Process
1.  **Discovery/Setup**: The `EsphomeFlowHandler` fetches device info to verify compatibility [homeassistant/components/esphome/config_flow.py:122-128]().
2.  **Authentication**: Supports both legacy passwords and modern Noise-based encryption keys [homeassistant/components/esphome/config_flow.py:153-185]().
3.  **Entity Discovery**: Upon connection, the manager calls `list_entities_services` to populate the `RuntimeEntryData.info` cache [homeassistant/components/esphome/entry_data.py:187-190]().
4.  **Platform Loading**: Platforms (light, sensor, etc.) are loaded dynamically based on the info types received from the device [homeassistant/components/esphome/entry_data.py:98-124]().

**Manager Initialization Sequence**
```mermaid
sequenceDiagram
    participant HA as async_setup_entry
    participant M as ESPHomeManager
    participant C as aioesphomeapi.APIClient
    participant R as ReconnectLogic

    HA->>M: async_start()
    M->>R: start()
    R->>C: connect()
    C-->>M: on_connect()
    M->>C: list_entities_services()
    C-->>M: EntityInfo list
    M->>HA: async_forward_entry_setups(platforms)
```
Sources: [homeassistant/components/esphome/manager.py:27-36](), [homeassistant/components/esphome/__init__.py:111-139]()

## Entity Creation and Management

Entities are created by mapping ESPHome `EntityInfo` objects to Home Assistant platforms. The `INFO_TYPE_TO_PLATFORM` dictionary defines this mapping [homeassistant/components/esphome/entry_data.py:98-124]().

| ESPHome Info Type | HA Platform | Implementation Class |
| :--- | :--- | :--- |
| `LightInfo` | `light` | `EsphomeLight` [homeassistant/components/esphome/light.py:147-147]() |
| `SensorInfo` | `sensor` | `EsphomeSensor` [homeassistant/components/esphome/entry_data.py:116-116]() |
| `ClimateInfo` | `climate` | `EsphomeClimateEntity` [homeassistant/components/esphome/entry_data.py:103-103]() |
| `TextSensorInfo`| `sensor` | `EsphomeTextSensor` [homeassistant/components/esphome/entry_data.py:119-119]() |

### Entry Data Management
The `RuntimeEntryData` class acts as the central hub for an active connection. It stores:
*   **`info`**: Metadata about every entity on the device, indexed by type and key [homeassistant/components/esphome/entry_data.py:187-189]().
*   **`state`**: The last known state for every entity [homeassistant/components/esphome/entry_data.py:180-182]().
*   **`services`**: User-defined services available on the ESP device [homeassistant/components/esphome/entry_data.py:190-190]().

Sources: [homeassistant/components/esphome/entry_data.py:98-197]()

## Advanced Functionalities

### Bluetooth Proxy
ESPHome devices can act as remote Bluetooth adapters for Home Assistant. The integration detects this capability via `BluetoothProxyFeature` flags [homeassistant/components/esphome/config_flow.py:12-12](). When enabled, it initializes an `ESPHomeBluetoothDevice` and registers it with the Home Assistant Bluetooth manager [homeassistant/components/esphome/entry_data.py:55-55]().

### Voice Assistant (Assist Satellite)
Devices can function as voice satellites using the `assist_satellite` platform.
*   **Audio Streaming**: Real-time audio is proxied through the API connection.
*   **Pipeline Management**: The integration tracks active pipelines and handles wake-word detection events.
*   **Configuration**: Supports updating satellite configurations via the API.

### Dashboard Integration
The integration can communicate with a local ESPHome Dashboard instance to retrieve encryption keys or initiate firmware updates [homeassistant/components/esphome/dashboard.py:1-30](). This allows for a "one-click" onboarding experience where Home Assistant pulls the required `noise_psk` directly from the dashboard [homeassistant/components/esphome/config_flow.py:68-68]().

Sources: [homeassistant/components/esphome/config_flow.py:12-21](), [homeassistant/components/esphome/entry_data.py:55-68]()

## Encryption and Security
The integration uses the Noise protocol for secure communication.
*   **Key Storage**: Encryption keys are stored securely using storage helpers [homeassistant/components/esphome/encryption_key_storage.py:1-20]().
*   **Dynamic Keys**: If Home Assistant generates a key for a device, it can also clear that key from the device upon integration removal [homeassistant/components/esphome/__init__.py:159-199]().

Sources: [homeassistant/components/esphome/__init__.py:159-199](), [homeassistant/components/esphome/encryption_key_storage.py:1-25]()

---

# Page: Cloud-Polling Hub Integrations

# Cloud-Polling Hub Integrations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [homeassistant/components/home_connect/__init__.py](homeassistant/components/home_connect/__init__.py)
- [homeassistant/components/home_connect/api.py](homeassistant/components/home_connect/api.py)
- [homeassistant/components/home_connect/binary_sensor.py](homeassistant/components/home_connect/binary_sensor.py)
- [homeassistant/components/home_connect/climate.py](homeassistant/components/home_connect/climate.py)
- [homeassistant/components/home_connect/common.py](homeassistant/components/home_connect/common.py)
- [homeassistant/components/home_connect/const.py](homeassistant/components/home_connect/const.py)
- [homeassistant/components/home_connect/coordinator.py](homeassistant/components/home_connect/coordinator.py)
- [homeassistant/components/home_connect/entity.py](homeassistant/components/home_connect/entity.py)
- [homeassistant/components/home_connect/fan.py](homeassistant/components/home_connect/fan.py)
- [homeassistant/components/home_connect/icons.json](homeassistant/components/home_connect/icons.json)
- [homeassistant/components/home_connect/light.py](homeassistant/components/home_connect/light.py)
- [homeassistant/components/home_connect/number.py](homeassistant/components/home_connect/number.py)
- [homeassistant/components/home_connect/select.py](homeassistant/components/home_connect/select.py)
- [homeassistant/components/home_connect/sensor.py](homeassistant/components/home_connect/sensor.py)
- [homeassistant/components/home_connect/services.py](homeassistant/components/home_connect/services.py)
- [homeassistant/components/home_connect/services.yaml](homeassistant/components/home_connect/services.yaml)
- [homeassistant/components/home_connect/strings.json](homeassistant/components/home_connect/strings.json)
- [homeassistant/components/home_connect/switch.py](homeassistant/components/home_connect/switch.py)
- [homeassistant/components/husqvarna_automower/__init__.py](homeassistant/components/husqvarna_automower/__init__.py)
- [homeassistant/components/husqvarna_automower/binary_sensor.py](homeassistant/components/husqvarna_automower/binary_sensor.py)
- [homeassistant/components/husqvarna_automower/button.py](homeassistant/components/husqvarna_automower/button.py)
- [homeassistant/components/husqvarna_automower/calendar.py](homeassistant/components/husqvarna_automower/calendar.py)
- [homeassistant/components/husqvarna_automower/const.py](homeassistant/components/husqvarna_automower/const.py)
- [homeassistant/components/husqvarna_automower/coordinator.py](homeassistant/components/husqvarna_automower/coordinator.py)
- [homeassistant/components/husqvarna_automower/device_tracker.py](homeassistant/components/husqvarna_automower/device_tracker.py)
- [homeassistant/components/husqvarna_automower/diagnostics.py](homeassistant/components/husqvarna_automower/diagnostics.py)
- [homeassistant/components/husqvarna_automower/entity.py](homeassistant/components/husqvarna_automower/entity.py)
- [homeassistant/components/husqvarna_automower/event.py](homeassistant/components/husqvarna_automower/event.py)
- [homeassistant/components/husqvarna_automower/icons.json](homeassistant/components/husqvarna_automower/icons.json)
- [homeassistant/components/husqvarna_automower/lawn_mower.py](homeassistant/components/husqvarna_automower/lawn_mower.py)
- [homeassistant/components/husqvarna_automower/manifest.json](homeassistant/components/husqvarna_automower/manifest.json)
- [homeassistant/components/husqvarna_automower/number.py](homeassistant/components/husqvarna_automower/number.py)
- [homeassistant/components/husqvarna_automower/quality_scale.yaml](homeassistant/components/husqvarna_automower/quality_scale.yaml)
- [homeassistant/components/husqvarna_automower/select.py](homeassistant/components/husqvarna_automower/select.py)
- [homeassistant/components/husqvarna_automower/sensor.py](homeassistant/components/husqvarna_automower/sensor.py)
- [homeassistant/components/husqvarna_automower/services.py](homeassistant/components/husqvarna_automower/services.py)
- [homeassistant/components/husqvarna_automower/strings.json](homeassistant/components/husqvarna_automower/strings.json)
- [homeassistant/components/husqvarna_automower/switch.py](homeassistant/components/husqvarna_automower/switch.py)
- [homeassistant/components/miele/__init__.py](homeassistant/components/miele/__init__.py)
- [homeassistant/components/miele/binary_sensor.py](homeassistant/components/miele/binary_sensor.py)
- [homeassistant/components/miele/button.py](homeassistant/components/miele/button.py)
- [homeassistant/components/miele/climate.py](homeassistant/components/miele/climate.py)
- [homeassistant/components/miele/const.py](homeassistant/components/miele/const.py)
- [homeassistant/components/miele/coordinator.py](homeassistant/components/miele/coordinator.py)
- [homeassistant/components/miele/diagnostics.py](homeassistant/components/miele/diagnostics.py)
- [homeassistant/components/miele/entity.py](homeassistant/components/miele/entity.py)
- [homeassistant/components/miele/fan.py](homeassistant/components/miele/fan.py)
- [homeassistant/components/miele/icons.json](homeassistant/components/miele/icons.json)
- [homeassistant/components/miele/light.py](homeassistant/components/miele/light.py)
- [homeassistant/components/miele/sensor.py](homeassistant/components/miele/sensor.py)
- [homeassistant/components/miele/services.py](homeassistant/components/miele/services.py)
- [homeassistant/components/miele/services.yaml](homeassistant/components/miele/services.yaml)
- [homeassistant/components/miele/strings.json](homeassistant/components/miele/strings.json)
- [homeassistant/components/miele/switch.py](homeassistant/components/miele/switch.py)
- [homeassistant/components/miele/vacuum.py](homeassistant/components/miele/vacuum.py)
- [homeassistant/components/netatmo/__init__.py](homeassistant/components/netatmo/__init__.py)
- [homeassistant/components/netatmo/api.py](homeassistant/components/netatmo/api.py)
- [homeassistant/components/netatmo/binary_sensor.py](homeassistant/components/netatmo/binary_sensor.py)
- [homeassistant/components/netatmo/button.py](homeassistant/components/netatmo/button.py)
- [homeassistant/components/netatmo/camera.py](homeassistant/components/netatmo/camera.py)
- [homeassistant/components/netatmo/climate.py](homeassistant/components/netatmo/climate.py)
- [homeassistant/components/netatmo/config_flow.py](homeassistant/components/netatmo/config_flow.py)
- [homeassistant/components/netatmo/const.py](homeassistant/components/netatmo/const.py)
- [homeassistant/components/netatmo/coordinator.py](homeassistant/components/netatmo/coordinator.py)
- [homeassistant/components/netatmo/cover.py](homeassistant/components/netatmo/cover.py)
- [homeassistant/components/netatmo/device.py](homeassistant/components/netatmo/device.py)
- [homeassistant/components/netatmo/diagnostics.py](homeassistant/components/netatmo/diagnostics.py)
- [homeassistant/components/netatmo/entity.py](homeassistant/components/netatmo/entity.py)
- [homeassistant/components/netatmo/fan.py](homeassistant/components/netatmo/fan.py)
- [homeassistant/components/netatmo/light.py](homeassistant/components/netatmo/light.py)
- [homeassistant/components/netatmo/manifest.json](homeassistant/components/netatmo/manifest.json)
- [homeassistant/components/netatmo/quality_scale.yaml](homeassistant/components/netatmo/quality_scale.yaml)
- [homeassistant/components/netatmo/select.py](homeassistant/components/netatmo/select.py)
- [homeassistant/components/netatmo/sensor.py](homeassistant/components/netatmo/sensor.py)
- [homeassistant/components/netatmo/services.py](homeassistant/components/netatmo/services.py)
- [homeassistant/components/netatmo/services.yaml](homeassistant/components/netatmo/services.yaml)
- [homeassistant/components/netatmo/strings.json](homeassistant/components/netatmo/strings.json)
- [homeassistant/components/netatmo/switch.py](homeassistant/components/netatmo/switch.py)
- [homeassistant/components/netatmo/webhook.py](homeassistant/components/netatmo/webhook.py)
- [homeassistant/components/overkiz/__init__.py](homeassistant/components/overkiz/__init__.py)
- [homeassistant/components/overkiz/alarm_control_panel.py](homeassistant/components/overkiz/alarm_control_panel.py)
- [homeassistant/components/overkiz/binary_sensor.py](homeassistant/components/overkiz/binary_sensor.py)
- [homeassistant/components/overkiz/button.py](homeassistant/components/overkiz/button.py)
- [homeassistant/components/overkiz/climate/__init__.py](homeassistant/components/overkiz/climate/__init__.py)
- [homeassistant/components/overkiz/climate/atlantic_electrical_heater.py](homeassistant/components/overkiz/climate/atlantic_electrical_heater.py)
- [homeassistant/components/overkiz/climate/atlantic_electrical_heater_with_adjustable_temperature_setpoint.py](homeassistant/components/overkiz/climate/atlantic_electrical_heater_with_adjustable_temperature_setpoint.py)
- [homeassistant/components/overkiz/climate/atlantic_electrical_towel_dryer.py](homeassistant/components/overkiz/climate/atlantic_electrical_towel_dryer.py)
- [homeassistant/components/overkiz/climate/atlantic_heat_recovery_ventilation.py](homeassistant/components/overkiz/climate/atlantic_heat_recovery_ventilation.py)
- [homeassistant/components/overkiz/climate/atlantic_pass_apc_heat_pump_main_component.py](homeassistant/components/overkiz/climate/atlantic_pass_apc_heat_pump_main_component.py)
- [homeassistant/components/overkiz/climate/atlantic_pass_apc_heating_zone.py](homeassistant/components/overkiz/climate/atlantic_pass_apc_heating_zone.py)
- [homeassistant/components/overkiz/climate/atlantic_pass_apc_zone_control.py](homeassistant/components/overkiz/climate/atlantic_pass_apc_zone_control.py)
- [homeassistant/components/overkiz/climate/atlantic_pass_apc_zone_control_zone.py](homeassistant/components/overkiz/climate/atlantic_pass_apc_zone_control_zone.py)
- [homeassistant/components/overkiz/climate/evo_home_controller.py](homeassistant/components/overkiz/climate/evo_home_controller.py)
- [homeassistant/components/overkiz/climate/hitachi_air_to_air_heat_pump_hlrrwifi.py](homeassistant/components/overkiz/climate/hitachi_air_to_air_heat_pump_hlrrwifi.py)
- [homeassistant/components/overkiz/climate/hitachi_air_to_air_heat_pump_ovp.py](homeassistant/components/overkiz/climate/hitachi_air_to_air_heat_pump_ovp.py)
- [homeassistant/components/overkiz/climate/hitachi_air_to_water_heating_zone.py](homeassistant/components/overkiz/climate/hitachi_air_to_water_heating_zone.py)
- [homeassistant/components/overkiz/climate/somfy_heating_temperature_interface.py](homeassistant/components/overkiz/climate/somfy_heating_temperature_interface.py)
- [homeassistant/components/overkiz/climate/somfy_thermostat.py](homeassistant/components/overkiz/climate/somfy_thermostat.py)
- [homeassistant/components/overkiz/climate/valve_heating_temperature_interface.py](homeassistant/components/overkiz/climate/valve_heating_temperature_interface.py)
- [homeassistant/components/overkiz/config_flow.py](homeassistant/components/overkiz/config_flow.py)
- [homeassistant/components/overkiz/const.py](homeassistant/components/overkiz/const.py)
- [homeassistant/components/overkiz/coordinator.py](homeassistant/components/overkiz/coordinator.py)
- [homeassistant/components/overkiz/cover.py](homeassistant/components/overkiz/cover.py)
- [homeassistant/components/overkiz/diagnostics.py](homeassistant/components/overkiz/diagnostics.py)
- [homeassistant/components/overkiz/entity.py](homeassistant/components/overkiz/entity.py)
- [homeassistant/components/overkiz/executor.py](homeassistant/components/overkiz/executor.py)
- [homeassistant/components/overkiz/icons.json](homeassistant/components/overkiz/icons.json)
- [homeassistant/components/overkiz/light.py](homeassistant/components/overkiz/light.py)
- [homeassistant/components/overkiz/lock.py](homeassistant/components/overkiz/lock.py)
- [homeassistant/components/overkiz/manifest.json](homeassistant/components/overkiz/manifest.json)
- [homeassistant/components/overkiz/number.py](homeassistant/components/overkiz/number.py)
- [homeassistant/components/overkiz/quality_scale.yaml](homeassistant/components/overkiz/quality_scale.yaml)
- [homeassistant/components/overkiz/scene.py](homeassistant/components/overkiz/scene.py)
- [homeassistant/components/overkiz/select.py](homeassistant/components/overkiz/select.py)
- [homeassistant/components/overkiz/sensor.py](homeassistant/components/overkiz/sensor.py)
- [homeassistant/components/overkiz/strings.json](homeassistant/components/overkiz/strings.json)
- [homeassistant/components/overkiz/switch.py](homeassistant/components/overkiz/switch.py)
- [homeassistant/components/overkiz/water_heater/__init__.py](homeassistant/components/overkiz/water_heater/__init__.py)
- [homeassistant/components/overkiz/water_heater/atlantic_domestic_hot_water_production_io_component.py](homeassistant/components/overkiz/water_heater/atlantic_domestic_hot_water_production_io_component.py)
- [homeassistant/components/overkiz/water_heater/atlantic_domestic_hot_water_production_mlb_component.py](homeassistant/components/overkiz/water_heater/atlantic_domestic_hot_water_production_mlb_component.py)
- [homeassistant/components/overkiz/water_heater/atlantic_domestic_hot_water_production_v2_ce_flat_c2_io_component.py](homeassistant/components/overkiz/water_heater/atlantic_domestic_hot_water_production_v2_ce_flat_c2_io_component.py)
- [homeassistant/components/overkiz/water_heater/atlantic_domestic_hot_water_production_v2_io_component.py](homeassistant/components/overkiz/water_heater/atlantic_domestic_hot_water_production_v2_io_component.py)
- [homeassistant/components/overkiz/water_heater/atlantic_pass_apc_dhw.py](homeassistant/components/overkiz/water_heater/atlantic_pass_apc_dhw.py)
- [homeassistant/components/overkiz/water_heater/domestic_hot_water_production.py](homeassistant/components/overkiz/water_heater/domestic_hot_water_production.py)
- [homeassistant/components/overkiz/water_heater/hitachi_dhw.py](homeassistant/components/overkiz/water_heater/hitachi_dhw.py)
- [homeassistant/components/roborock/__init__.py](homeassistant/components/roborock/__init__.py)
- [homeassistant/components/roborock/binary_sensor.py](homeassistant/components/roborock/binary_sensor.py)
- [homeassistant/components/roborock/button.py](homeassistant/components/roborock/button.py)
- [homeassistant/components/roborock/config_flow.py](homeassistant/components/roborock/config_flow.py)
- [homeassistant/components/roborock/const.py](homeassistant/components/roborock/const.py)
- [homeassistant/components/roborock/coordinator.py](homeassistant/components/roborock/coordinator.py)
- [homeassistant/components/roborock/diagnostics.py](homeassistant/components/roborock/diagnostics.py)
- [homeassistant/components/roborock/entity.py](homeassistant/components/roborock/entity.py)
- [homeassistant/components/roborock/icons.json](homeassistant/components/roborock/icons.json)
- [homeassistant/components/roborock/image.py](homeassistant/components/roborock/image.py)
- [homeassistant/components/roborock/manifest.json](homeassistant/components/roborock/manifest.json)
- [homeassistant/components/roborock/models.py](homeassistant/components/roborock/models.py)
- [homeassistant/components/roborock/number.py](homeassistant/components/roborock/number.py)
- [homeassistant/components/roborock/roborock_storage.py](homeassistant/components/roborock/roborock_storage.py)
- [homeassistant/components/roborock/select.py](homeassistant/components/roborock/select.py)
- [homeassistant/components/roborock/sensor.py](homeassistant/components/roborock/sensor.py)
- [homeassistant/components/roborock/services.py](homeassistant/components/roborock/services.py)
- [homeassistant/components/roborock/services.yaml](homeassistant/components/roborock/services.yaml)
- [homeassistant/components/roborock/strings.json](homeassistant/components/roborock/strings.json)
- [homeassistant/components/roborock/switch.py](homeassistant/components/roborock/switch.py)
- [homeassistant/components/roborock/time.py](homeassistant/components/roborock/time.py)
- [homeassistant/components/roborock/util.py](homeassistant/components/roborock/util.py)
- [homeassistant/components/roborock/vacuum.py](homeassistant/components/roborock/vacuum.py)
- [homeassistant/components/smartthings/__init__.py](homeassistant/components/smartthings/__init__.py)
- [homeassistant/components/smartthings/binary_sensor.py](homeassistant/components/smartthings/binary_sensor.py)
- [homeassistant/components/smartthings/button.py](homeassistant/components/smartthings/button.py)
- [homeassistant/components/smartthings/climate.py](homeassistant/components/smartthings/climate.py)
- [homeassistant/components/smartthings/config_flow.py](homeassistant/components/smartthings/config_flow.py)
- [homeassistant/components/smartthings/const.py](homeassistant/components/smartthings/const.py)
- [homeassistant/components/smartthings/cover.py](homeassistant/components/smartthings/cover.py)
- [homeassistant/components/smartthings/diagnostics.py](homeassistant/components/smartthings/diagnostics.py)
- [homeassistant/components/smartthings/entity.py](homeassistant/components/smartthings/entity.py)
- [homeassistant/components/smartthings/event.py](homeassistant/components/smartthings/event.py)
- [homeassistant/components/smartthings/icons.json](homeassistant/components/smartthings/icons.json)
- [homeassistant/components/smartthings/light.py](homeassistant/components/smartthings/light.py)
- [homeassistant/components/smartthings/manifest.json](homeassistant/components/smartthings/manifest.json)
- [homeassistant/components/smartthings/number.py](homeassistant/components/smartthings/number.py)
- [homeassistant/components/smartthings/quality_scale.yaml](homeassistant/components/smartthings/quality_scale.yaml)
- [homeassistant/components/smartthings/select.py](homeassistant/components/smartthings/select.py)
- [homeassistant/components/smartthings/sensor.py](homeassistant/components/smartthings/sensor.py)
- [homeassistant/components/smartthings/strings.json](homeassistant/components/smartthings/strings.json)
- [homeassistant/components/smartthings/switch.py](homeassistant/components/smartthings/switch.py)
- [homeassistant/components/tesla_fleet/__init__.py](homeassistant/components/tesla_fleet/__init__.py)
- [homeassistant/components/tesla_fleet/application_credentials.py](homeassistant/components/tesla_fleet/application_credentials.py)
- [homeassistant/components/tesla_fleet/climate.py](homeassistant/components/tesla_fleet/climate.py)
- [homeassistant/components/tesla_fleet/config_flow.py](homeassistant/components/tesla_fleet/config_flow.py)
- [homeassistant/components/tesla_fleet/const.py](homeassistant/components/tesla_fleet/const.py)
- [homeassistant/components/tesla_fleet/coordinator.py](homeassistant/components/tesla_fleet/coordinator.py)
- [homeassistant/components/tesla_fleet/device_tracker.py](homeassistant/components/tesla_fleet/device_tracker.py)
- [homeassistant/components/tesla_fleet/diagnostics.py](homeassistant/components/tesla_fleet/diagnostics.py)
- [homeassistant/components/tesla_fleet/entity.py](homeassistant/components/tesla_fleet/entity.py)
- [homeassistant/components/tesla_fleet/icons.json](homeassistant/components/tesla_fleet/icons.json)
- [homeassistant/components/tesla_fleet/manifest.json](homeassistant/components/tesla_fleet/manifest.json)
- [homeassistant/components/tesla_fleet/models.py](homeassistant/components/tesla_fleet/models.py)
- [homeassistant/components/tesla_fleet/oauth.py](homeassistant/components/tesla_fleet/oauth.py)
- [homeassistant/components/tesla_fleet/sensor.py](homeassistant/components/tesla_fleet/sensor.py)
- [homeassistant/components/tesla_fleet/services.py](homeassistant/components/tesla_fleet/services.py)
- [homeassistant/components/tesla_fleet/services.yaml](homeassistant/components/tesla_fleet/services.yaml)
- [homeassistant/components/tesla_fleet/strings.json](homeassistant/components/tesla_fleet/strings.json)
- [homeassistant/components/teslemetry/__init__.py](homeassistant/components/teslemetry/__init__.py)
- [homeassistant/components/teslemetry/binary_sensor.py](homeassistant/components/teslemetry/binary_sensor.py)
- [homeassistant/components/teslemetry/config_flow.py](homeassistant/components/teslemetry/config_flow.py)
- [homeassistant/components/teslemetry/const.py](homeassistant/components/teslemetry/const.py)
- [homeassistant/components/teslemetry/coordinator.py](homeassistant/components/teslemetry/coordinator.py)
- [homeassistant/components/teslemetry/entity.py](homeassistant/components/teslemetry/entity.py)
- [homeassistant/components/teslemetry/helpers.py](homeassistant/components/teslemetry/helpers.py)
- [homeassistant/components/teslemetry/icons.json](homeassistant/components/teslemetry/icons.json)
- [homeassistant/components/teslemetry/manifest.json](homeassistant/components/teslemetry/manifest.json)
- [homeassistant/components/teslemetry/models.py](homeassistant/components/teslemetry/models.py)
- [homeassistant/components/teslemetry/sensor.py](homeassistant/components/teslemetry/sensor.py)
- [homeassistant/components/teslemetry/services.py](homeassistant/components/teslemetry/services.py)
- [homeassistant/components/teslemetry/services.yaml](homeassistant/components/teslemetry/services.yaml)
- [homeassistant/components/teslemetry/strings.json](homeassistant/components/teslemetry/strings.json)
- [homeassistant/components/tessie/manifest.json](homeassistant/components/tessie/manifest.json)
- [homeassistant/components/tuya/__init__.py](homeassistant/components/tuya/__init__.py)
- [homeassistant/components/tuya/alarm_control_panel.py](homeassistant/components/tuya/alarm_control_panel.py)
- [homeassistant/components/tuya/binary_sensor.py](homeassistant/components/tuya/binary_sensor.py)
- [homeassistant/components/tuya/button.py](homeassistant/components/tuya/button.py)
- [homeassistant/components/tuya/camera.py](homeassistant/components/tuya/camera.py)
- [homeassistant/components/tuya/climate.py](homeassistant/components/tuya/climate.py)
- [homeassistant/components/tuya/config_flow.py](homeassistant/components/tuya/config_flow.py)
- [homeassistant/components/tuya/const.py](homeassistant/components/tuya/const.py)
- [homeassistant/components/tuya/cover.py](homeassistant/components/tuya/cover.py)
- [homeassistant/components/tuya/entity.py](homeassistant/components/tuya/entity.py)
- [homeassistant/components/tuya/fan.py](homeassistant/components/tuya/fan.py)
- [homeassistant/components/tuya/humidifier.py](homeassistant/components/tuya/humidifier.py)
- [homeassistant/components/tuya/light.py](homeassistant/components/tuya/light.py)
- [homeassistant/components/tuya/manifest.json](homeassistant/components/tuya/manifest.json)
- [homeassistant/components/tuya/number.py](homeassistant/components/tuya/number.py)
- [homeassistant/components/tuya/scene.py](homeassistant/components/tuya/scene.py)
- [homeassistant/components/tuya/select.py](homeassistant/components/tuya/select.py)
- [homeassistant/components/tuya/sensor.py](homeassistant/components/tuya/sensor.py)
- [homeassistant/components/tuya/siren.py](homeassistant/components/tuya/siren.py)
- [homeassistant/components/tuya/strings.json](homeassistant/components/tuya/strings.json)
- [homeassistant/components/tuya/switch.py](homeassistant/components/tuya/switch.py)
- [homeassistant/components/tuya/vacuum.py](homeassistant/components/tuya/vacuum.py)
- [homeassistant/components/tuya/valve.py](homeassistant/components/tuya/valve.py)
- [homeassistant/components/withings/__init__.py](homeassistant/components/withings/__init__.py)
- [homeassistant/components/withings/binary_sensor.py](homeassistant/components/withings/binary_sensor.py)
- [homeassistant/components/withings/calendar.py](homeassistant/components/withings/calendar.py)
- [homeassistant/components/withings/config_flow.py](homeassistant/components/withings/config_flow.py)
- [homeassistant/components/withings/const.py](homeassistant/components/withings/const.py)
- [homeassistant/components/withings/coordinator.py](homeassistant/components/withings/coordinator.py)
- [homeassistant/components/withings/diagnostics.py](homeassistant/components/withings/diagnostics.py)
- [homeassistant/components/withings/entity.py](homeassistant/components/withings/entity.py)
- [homeassistant/components/withings/icons.json](homeassistant/components/withings/icons.json)
- [homeassistant/components/withings/manifest.json](homeassistant/components/withings/manifest.json)
- [homeassistant/components/withings/sensor.py](homeassistant/components/withings/sensor.py)
- [homeassistant/components/withings/strings.json](homeassistant/components/withings/strings.json)
- [homeassistant/helpers/config_entry_oauth2_flow.py](homeassistant/helpers/config_entry_oauth2_flow.py)
- [homeassistant/strings.json](homeassistant/strings.json)
- [script/inspect_schemas.py](script/inspect_schemas.py)
- [script/scaffold/__main__.py](script/scaffold/__main__.py)
- [script/scaffold/docs.py](script/scaffold/docs.py)
- [script/scaffold/gather_info.py](script/scaffold/gather_info.py)
- [script/scaffold/generate.py](script/scaffold/generate.py)
- [script/scaffold/model.py](script/scaffold/model.py)
- [script/scaffold/templates/backup/integration/backup.py](script/scaffold/templates/backup/integration/backup.py)
- [script/scaffold/templates/backup/tests/test_backup.py](script/scaffold/templates/backup/tests/test_backup.py)
- [script/scaffold/templates/config_flow/integration/__init__.py](script/scaffold/templates/config_flow/integration/__init__.py)
- [script/scaffold/templates/config_flow/integration/config_flow.py](script/scaffold/templates/config_flow/integration/config_flow.py)
- [script/scaffold/templates/config_flow/tests/conftest.py](script/scaffold/templates/config_flow/tests/conftest.py)
- [script/scaffold/templates/config_flow/tests/test_config_flow.py](script/scaffold/templates/config_flow/tests/test_config_flow.py)
- [script/scaffold/templates/config_flow_discovery/integration/__init__.py](script/scaffold/templates/config_flow_discovery/integration/__init__.py)
- [script/scaffold/templates/config_flow_discovery/integration/config_flow.py](script/scaffold/templates/config_flow_discovery/integration/config_flow.py)
- [script/scaffold/templates/config_flow_helper/integration/__init__.py](script/scaffold/templates/config_flow_helper/integration/__init__.py)
- [script/scaffold/templates/config_flow_helper/integration/const.py](script/scaffold/templates/config_flow_helper/integration/const.py)
- [script/scaffold/templates/config_flow_helper/integration/sensor.py](script/scaffold/templates/config_flow_helper/integration/sensor.py)
- [script/scaffold/templates/config_flow_helper/tests/conftest.py](script/scaffold/templates/config_flow_helper/tests/conftest.py)
- [script/scaffold/templates/config_flow_helper/tests/test_config_flow.py](script/scaffold/templates/config_flow_helper/tests/test_config_flow.py)
- [script/scaffold/templates/config_flow_helper/tests/test_init.py](script/scaffold/templates/config_flow_helper/tests/test_init.py)
- [script/scaffold/templates/config_flow_oauth2/integration/__init__.py](script/scaffold/templates/config_flow_oauth2/integration/__init__.py)
- [script/scaffold/templates/config_flow_oauth2/integration/api.py](script/scaffold/templates/config_flow_oauth2/integration/api.py)
- [script/scaffold/templates/config_flow_oauth2/integration/application_credentials.py](script/scaffold/templates/config_flow_oauth2/integration/application_credentials.py)
- [script/scaffold/templates/config_flow_oauth2/integration/config_flow.py](script/scaffold/templates/config_flow_oauth2/integration/config_flow.py)
- [script/scaffold/templates/config_flow_oauth2/tests/test_config_flow.py](script/scaffold/templates/config_flow_oauth2/tests/test_config_flow.py)
- [script/scaffold/templates/device_action/tests/test_device_action.py](script/scaffold/templates/device_action/tests/test_device_action.py)
- [script/scaffold/templates/device_condition/tests/test_device_condition.py](script/scaffold/templates/device_condition/tests/test_device_condition.py)
- [script/scaffold/templates/device_trigger/tests/test_device_trigger.py](script/scaffold/templates/device_trigger/tests/test_device_trigger.py)
- [script/scaffold/templates/integration/integration/__init__.py](script/scaffold/templates/integration/integration/__init__.py)
- [script/scaffold/templates/integration/integration/manifest.json](script/scaffold/templates/integration/integration/manifest.json)
- [script/scaffold/templates/integration/integration/quality_scale.yaml](script/scaffold/templates/integration/integration/quality_scale.yaml)
- [script/scaffold/templates/reproduce_state/integration/reproduce_state.py](script/scaffold/templates/reproduce_state/integration/reproduce_state.py)
- [script/scaffold/templates/reproduce_state/tests/test_reproduce_state.py](script/scaffold/templates/reproduce_state/tests/test_reproduce_state.py)
- [script/util.py](script/util.py)
- [tests/components/home_connect/conftest.py](tests/components/home_connect/conftest.py)
- [tests/components/home_connect/snapshots/test_services.ambr](tests/components/home_connect/snapshots/test_services.ambr)
- [tests/components/home_connect/test_binary_sensor.py](tests/components/home_connect/test_binary_sensor.py)
- [tests/components/home_connect/test_button.py](tests/components/home_connect/test_button.py)
- [tests/components/home_connect/test_coordinator.py](tests/components/home_connect/test_coordinator.py)
- [tests/components/home_connect/test_entity.py](tests/components/home_connect/test_entity.py)
- [tests/components/home_connect/test_init.py](tests/components/home_connect/test_init.py)
- [tests/components/home_connect/test_light.py](tests/components/home_connect/test_light.py)
- [tests/components/home_connect/test_number.py](tests/components/home_connect/test_number.py)
- [tests/components/home_connect/test_select.py](tests/components/home_connect/test_select.py)
- [tests/components/home_connect/test_sensor.py](tests/components/home_connect/test_sensor.py)
- [tests/components/home_connect/test_services.py](tests/components/home_connect/test_services.py)
- [tests/components/home_connect/test_switch.py](tests/components/home_connect/test_switch.py)
- [tests/components/husqvarna_automower/conftest.py](tests/components/husqvarna_automower/conftest.py)
- [tests/components/husqvarna_automower/fixtures/mower.json](tests/components/husqvarna_automower/fixtures/mower.json)
- [tests/components/husqvarna_automower/snapshots/test_binary_sensor.ambr](tests/components/husqvarna_automower/snapshots/test_binary_sensor.ambr)
- [tests/components/husqvarna_automower/snapshots/test_button.ambr](tests/components/husqvarna_automower/snapshots/test_button.ambr)
- [tests/components/husqvarna_automower/snapshots/test_calendar.ambr](tests/components/husqvarna_automower/snapshots/test_calendar.ambr)
- [tests/components/husqvarna_automower/snapshots/test_diagnostics.ambr](tests/components/husqvarna_automower/snapshots/test_diagnostics.ambr)
- [tests/components/husqvarna_automower/snapshots/test_event.ambr](tests/components/husqvarna_automower/snapshots/test_event.ambr)
- [tests/components/husqvarna_automower/snapshots/test_init.ambr](tests/components/husqvarna_automower/snapshots/test_init.ambr)
- [tests/components/husqvarna_automower/snapshots/test_number.ambr](tests/components/husqvarna_automower/snapshots/test_number.ambr)
- [tests/components/husqvarna_automower/snapshots/test_sensor.ambr](tests/components/husqvarna_automower/snapshots/test_sensor.ambr)
- [tests/components/husqvarna_automower/snapshots/test_switch.ambr](tests/components/husqvarna_automower/snapshots/test_switch.ambr)
- [tests/components/husqvarna_automower/test_binary_sensor.py](tests/components/husqvarna_automower/test_binary_sensor.py)
- [tests/components/husqvarna_automower/test_button.py](tests/components/husqvarna_automower/test_button.py)
- [tests/components/husqvarna_automower/test_calendar.py](tests/components/husqvarna_automower/test_calendar.py)
- [tests/components/husqvarna_automower/test_diagnostics.py](tests/components/husqvarna_automower/test_diagnostics.py)
- [tests/components/husqvarna_automower/test_event.py](tests/components/husqvarna_automower/test_event.py)
- [tests/components/husqvarna_automower/test_init.py](tests/components/husqvarna_automower/test_init.py)
- [tests/components/husqvarna_automower/test_lawn_mower.py](tests/components/husqvarna_automower/test_lawn_mower.py)
- [tests/components/husqvarna_automower/test_number.py](tests/components/husqvarna_automower/test_number.py)
- [tests/components/husqvarna_automower/test_select.py](tests/components/husqvarna_automower/test_select.py)
- [tests/components/husqvarna_automower/test_sensor.py](tests/components/husqvarna_automower/test_sensor.py)
- [tests/components/husqvarna_automower/test_switch.py](tests/components/husqvarna_automower/test_switch.py)
- [tests/components/miele/conftest.py](tests/components/miele/conftest.py)
- [tests/components/miele/fixtures/1_device.json](tests/components/miele/fixtures/1_device.json)
- [tests/components/miele/fixtures/4_actions.json](tests/components/miele/fixtures/4_actions.json)
- [tests/components/miele/fixtures/4_devices.json](tests/components/miele/fixtures/4_devices.json)
- [tests/components/miele/fixtures/5_devices.json](tests/components/miele/fixtures/5_devices.json)
- [tests/components/miele/fixtures/action_fridge_freezer.json](tests/components/miele/fixtures/action_fridge_freezer.json)
- [tests/components/miele/fixtures/action_offline.json](tests/components/miele/fixtures/action_offline.json)
- [tests/components/miele/fixtures/action_washing_machine.json](tests/components/miele/fixtures/action_washing_machine.json)
- [tests/components/miele/fixtures/fan_devices.json](tests/components/miele/fixtures/fan_devices.json)
- [tests/components/miele/fixtures/fridge_freezer.json](tests/components/miele/fixtures/fridge_freezer.json)
- [tests/components/miele/fixtures/laundry.json](tests/components/miele/fixtures/laundry.json)
- [tests/components/miele/fixtures/oven.json](tests/components/miele/fixtures/oven.json)
- [tests/components/miele/fixtures/programs.json](tests/components/miele/fixtures/programs.json)
- [tests/components/miele/fixtures/vacuum_device.json](tests/components/miele/fixtures/vacuum_device.json)
- [tests/components/miele/snapshots/test_binary_sensor.ambr](tests/components/miele/snapshots/test_binary_sensor.ambr)
- [tests/components/miele/snapshots/test_button.ambr](tests/components/miele/snapshots/test_button.ambr)
- [tests/components/miele/snapshots/test_climate.ambr](tests/components/miele/snapshots/test_climate.ambr)
- [tests/components/miele/snapshots/test_diagnostics.ambr](tests/components/miele/snapshots/test_diagnostics.ambr)
- [tests/components/miele/snapshots/test_fan.ambr](tests/components/miele/snapshots/test_fan.ambr)
- [tests/components/miele/snapshots/test_init.ambr](tests/components/miele/snapshots/test_init.ambr)
- [tests/components/miele/snapshots/test_light.ambr](tests/components/miele/snapshots/test_light.ambr)
- [tests/components/miele/snapshots/test_select.ambr](tests/components/miele/snapshots/test_select.ambr)
- [tests/components/miele/snapshots/test_sensor.ambr](tests/components/miele/snapshots/test_sensor.ambr)
- [tests/components/miele/snapshots/test_services.ambr](tests/components/miele/snapshots/test_services.ambr)
- [tests/components/miele/snapshots/test_switch.ambr](tests/components/miele/snapshots/test_switch.ambr)
- [tests/components/miele/snapshots/test_vacuum.ambr](tests/components/miele/snapshots/test_vacuum.ambr)
- [tests/components/miele/test_binary_sensor.py](tests/components/miele/test_binary_sensor.py)
- [tests/components/miele/test_button.py](tests/components/miele/test_button.py)
- [tests/components/miele/test_climate.py](tests/components/miele/test_climate.py)
- [tests/components/miele/test_diagnostics.py](tests/components/miele/test_diagnostics.py)
- [tests/components/miele/test_fan.py](tests/components/miele/test_fan.py)
- [tests/components/miele/test_init.py](tests/components/miele/test_init.py)
- [tests/components/miele/test_light.py](tests/components/miele/test_light.py)
- [tests/components/miele/test_select.py](tests/components/miele/test_select.py)
- [tests/components/miele/test_sensor.py](tests/components/miele/test_sensor.py)
- [tests/components/miele/test_services.py](tests/components/miele/test_services.py)
- [tests/components/miele/test_switch.py](tests/components/miele/test_switch.py)
- [tests/components/miele/test_vacuum.py](tests/components/miele/test_vacuum.py)
- [tests/components/mobile_app/test_device_action.py](tests/components/mobile_app/test_device_action.py)
- [tests/components/netatmo/common.py](tests/components/netatmo/common.py)
- [tests/components/netatmo/conftest.py](tests/components/netatmo/conftest.py)
- [tests/components/netatmo/fixtures/getstationsdata.json](tests/components/netatmo/fixtures/getstationsdata.json)
- [tests/components/netatmo/fixtures/homesdata.json](tests/components/netatmo/fixtures/homesdata.json)
- [tests/components/netatmo/fixtures/homestatus_91763b24c43d3e344f424e8b.json](tests/components/netatmo/fixtures/homestatus_91763b24c43d3e344f424e8b.json)
- [tests/components/netatmo/fixtures/homestatus_91763b24c43d3e344f424e8c.json](tests/components/netatmo/fixtures/homestatus_91763b24c43d3e344f424e8c.json)
- [tests/components/netatmo/snapshots/test_binary_sensor.ambr](tests/components/netatmo/snapshots/test_binary_sensor.ambr)
- [tests/components/netatmo/snapshots/test_climate.ambr](tests/components/netatmo/snapshots/test_climate.ambr)
- [tests/components/netatmo/snapshots/test_cover.ambr](tests/components/netatmo/snapshots/test_cover.ambr)
- [tests/components/netatmo/snapshots/test_diagnostics.ambr](tests/components/netatmo/snapshots/test_diagnostics.ambr)
- [tests/components/netatmo/snapshots/test_fan.ambr](tests/components/netatmo/snapshots/test_fan.ambr)
- [tests/components/netatmo/snapshots/test_init.ambr](tests/components/netatmo/snapshots/test_init.ambr)
- [tests/components/netatmo/snapshots/test_light.ambr](tests/components/netatmo/snapshots/test_light.ambr)
- [tests/components/netatmo/snapshots/test_select.ambr](tests/components/netatmo/snapshots/test_select.ambr)
- [tests/components/netatmo/snapshots/test_sensor.ambr](tests/components/netatmo/snapshots/test_sensor.ambr)
- [tests/components/netatmo/snapshots/test_switch.ambr](tests/components/netatmo/snapshots/test_switch.ambr)
- [tests/components/netatmo/test_api.py](tests/components/netatmo/test_api.py)
- [tests/components/netatmo/test_binary_sensor.py](tests/components/netatmo/test_binary_sensor.py)
- [tests/components/netatmo/test_camera.py](tests/components/netatmo/test_camera.py)
- [tests/components/netatmo/test_climate.py](tests/components/netatmo/test_climate.py)
- [tests/components/netatmo/test_config_flow.py](tests/components/netatmo/test_config_flow.py)
- [tests/components/netatmo/test_cover.py](tests/components/netatmo/test_cover.py)
- [tests/components/netatmo/test_diagnostics.py](tests/components/netatmo/test_diagnostics.py)
- [tests/components/netatmo/test_init.py](tests/components/netatmo/test_init.py)
- [tests/components/netatmo/test_light.py](tests/components/netatmo/test_light.py)
- [tests/components/netatmo/test_select.py](tests/components/netatmo/test_select.py)
- [tests/components/netatmo/test_sensor.py](tests/components/netatmo/test_sensor.py)
- [tests/components/netatmo/test_switch.py](tests/components/netatmo/test_switch.py)
- [tests/components/overkiz/__init__.py](tests/components/overkiz/__init__.py)
- [tests/components/overkiz/conftest.py](tests/components/overkiz/conftest.py)
- [tests/components/overkiz/fixtures/diagnostics/cloud_somfy_tahoma_switch_europe.json](tests/components/overkiz/fixtures/diagnostics/cloud_somfy_tahoma_switch_europe.json)
- [tests/components/overkiz/fixtures/setup/cloud_atlantic_cozytouch.json](tests/components/overkiz/fixtures/setup/cloud_atlantic_cozytouch.json)
- [tests/components/overkiz/fixtures/setup/cloud_hi_kumo_europe.json](tests/components/overkiz/fixtures/setup/cloud_hi_kumo_europe.json)
- [tests/components/overkiz/fixtures/setup/cloud_nexity_rail_din_europe.json](tests/components/overkiz/fixtures/setup/cloud_nexity_rail_din_europe.json)
- [tests/components/overkiz/fixtures/setup/cloud_sauter_sop6615lb.json](tests/components/overkiz/fixtures/setup/cloud_sauter_sop6615lb.json)
- [tests/components/overkiz/fixtures/setup/cloud_somfy_connexoon_rts_asia.json](tests/components/overkiz/fixtures/setup/cloud_somfy_connexoon_rts_asia.json)
- [tests/components/overkiz/fixtures/setup/cloud_somfy_tahoma_switch_europe.json](tests/components/overkiz/fixtures/setup/cloud_somfy_tahoma_switch_europe.json)
- [tests/components/overkiz/fixtures/setup/cloud_somfy_tahoma_switch_sc_europe.json](tests/components/overkiz/fixtures/setup/cloud_somfy_tahoma_switch_sc_europe.json)
- [tests/components/overkiz/fixtures/setup/cloud_somfy_tahoma_v2_europe.json](tests/components/overkiz/fixtures/setup/cloud_somfy_tahoma_v2_europe.json)
- [tests/components/overkiz/fixtures/setup/local_somfy_connexoon_europe.json](tests/components/overkiz/fixtures/setup/local_somfy_connexoon_europe.json)
- [tests/components/overkiz/fixtures/setup/local_somfy_tahoma_switch_europe.json](tests/components/overkiz/fixtures/setup/local_somfy_tahoma_switch_europe.json)
- [tests/components/overkiz/fixtures/setup/local_somfy_tahoma_switch_europe_2.json](tests/components/overkiz/fixtures/setup/local_somfy_tahoma_switch_europe_2.json)
- [tests/components/overkiz/fixtures/setup/local_somfy_tahoma_switch_europe_3.json](tests/components/overkiz/fixtures/setup/local_somfy_tahoma_switch_europe_3.json)
- [tests/components/overkiz/fixtures/setup/local_somfy_tahoma_v2_europe.json](tests/components/overkiz/fixtures/setup/local_somfy_tahoma_v2_europe.json)
- [tests/components/overkiz/helpers.py](tests/components/overkiz/helpers.py)
- [tests/components/overkiz/snapshots/test_binary_sensor.ambr](tests/components/overkiz/snapshots/test_binary_sensor.ambr)
- [tests/components/overkiz/snapshots/test_button.ambr](tests/components/overkiz/snapshots/test_button.ambr)
- [tests/components/overkiz/snapshots/test_climate.ambr](tests/components/overkiz/snapshots/test_climate.ambr)
- [tests/components/overkiz/snapshots/test_cover.ambr](tests/components/overkiz/snapshots/test_cover.ambr)
- [tests/components/overkiz/snapshots/test_diagnostics.ambr](tests/components/overkiz/snapshots/test_diagnostics.ambr)
- [tests/components/overkiz/snapshots/test_fan.ambr](tests/components/overkiz/snapshots/test_fan.ambr)
- [tests/components/overkiz/snapshots/test_light.ambr](tests/components/overkiz/snapshots/test_light.ambr)
- [tests/components/overkiz/snapshots/test_lock.ambr](tests/components/overkiz/snapshots/test_lock.ambr)
- [tests/components/overkiz/snapshots/test_number.ambr](tests/components/overkiz/snapshots/test_number.ambr)
- [tests/components/overkiz/snapshots/test_select.ambr](tests/components/overkiz/snapshots/test_select.ambr)
- [tests/components/overkiz/snapshots/test_sensor.ambr](tests/components/overkiz/snapshots/test_sensor.ambr)
- [tests/components/overkiz/snapshots/test_water_heater.ambr](tests/components/overkiz/snapshots/test_water_heater.ambr)
- [tests/components/overkiz/test_binary_sensor.py](tests/components/overkiz/test_binary_sensor.py)
- [tests/components/overkiz/test_button.py](tests/components/overkiz/test_button.py)
- [tests/components/overkiz/test_climate.py](tests/components/overkiz/test_climate.py)
- [tests/components/overkiz/test_config_flow.py](tests/components/overkiz/test_config_flow.py)
- [tests/components/overkiz/test_coordinator.py](tests/components/overkiz/test_coordinator.py)
- [tests/components/overkiz/test_cover.py](tests/components/overkiz/test_cover.py)
- [tests/components/overkiz/test_diagnostics.py](tests/components/overkiz/test_diagnostics.py)
- [tests/components/overkiz/test_fan.py](tests/components/overkiz/test_fan.py)
- [tests/components/overkiz/test_init.py](tests/components/overkiz/test_init.py)
- [tests/components/overkiz/test_light.py](tests/components/overkiz/test_light.py)
- [tests/components/overkiz/test_lock.py](tests/components/overkiz/test_lock.py)
- [tests/components/overkiz/test_number.py](tests/components/overkiz/test_number.py)
- [tests/components/overkiz/test_select.py](tests/components/overkiz/test_select.py)
- [tests/components/overkiz/test_sensor.py](tests/components/overkiz/test_sensor.py)
- [tests/components/overkiz/test_water_heater.py](tests/components/overkiz/test_water_heater.py)
- [tests/components/roborock/conftest.py](tests/components/roborock/conftest.py)
- [tests/components/roborock/mock_data.py](tests/components/roborock/mock_data.py)
- [tests/components/roborock/snapshots/test_binary_sensor.ambr](tests/components/roborock/snapshots/test_binary_sensor.ambr)
- [tests/components/roborock/snapshots/test_button.ambr](tests/components/roborock/snapshots/test_button.ambr)
- [tests/components/roborock/snapshots/test_diagnostics.ambr](tests/components/roborock/snapshots/test_diagnostics.ambr)
- [tests/components/roborock/snapshots/test_sensor.ambr](tests/components/roborock/snapshots/test_sensor.ambr)
- [tests/components/roborock/snapshots/test_switch.ambr](tests/components/roborock/snapshots/test_switch.ambr)
- [tests/components/roborock/snapshots/test_vacuum.ambr](tests/components/roborock/snapshots/test_vacuum.ambr)
- [tests/components/roborock/test_binary_sensor.py](tests/components/roborock/test_binary_sensor.py)
- [tests/components/roborock/test_button.py](tests/components/roborock/test_button.py)
- [tests/components/roborock/test_config_flow.py](tests/components/roborock/test_config_flow.py)
- [tests/components/roborock/test_image.py](tests/components/roborock/test_image.py)
- [tests/components/roborock/test_init.py](tests/components/roborock/test_init.py)
- [tests/components/roborock/test_number.py](tests/components/roborock/test_number.py)
- [tests/components/roborock/test_select.py](tests/components/roborock/test_select.py)
- [tests/components/roborock/test_sensor.py](tests/components/roborock/test_sensor.py)
- [tests/components/roborock/test_switch.py](tests/components/roborock/test_switch.py)
- [tests/components/roborock/test_time.py](tests/components/roborock/test_time.py)
- [tests/components/roborock/test_vacuum.py](tests/components/roborock/test_vacuum.py)
- [tests/components/smartthings/__init__.py](tests/components/smartthings/__init__.py)
- [tests/components/smartthings/conftest.py](tests/components/smartthings/conftest.py)
- [tests/components/smartthings/fixtures/device_status/abl_light_b_001.json](tests/components/smartthings/fixtures/device_status/abl_light_b_001.json)
- [tests/components/smartthings/fixtures/device_status/da_ac_rac_000001.json](tests/components/smartthings/fixtures/device_status/da_ac_rac_000001.json)
- [tests/components/smartthings/fixtures/device_status/da_ac_rac_000003.json](tests/components/smartthings/fixtures/device_status/da_ac_rac_000003.json)
- [tests/components/smartthings/fixtures/device_status/da_ac_rac_01001.json](tests/components/smartthings/fixtures/device_status/da_ac_rac_01001.json)
- [tests/components/smartthings/fixtures/device_status/fibaro_dimmer_2.json](tests/components/smartthings/fixtures/device_status/fibaro_dimmer_2.json)
- [tests/components/smartthings/fixtures/devices/abl_light_b_001.json](tests/components/smartthings/fixtures/devices/abl_light_b_001.json)
- [tests/components/smartthings/fixtures/devices/da_ac_rac_000003.json](tests/components/smartthings/fixtures/devices/da_ac_rac_000003.json)
- [tests/components/smartthings/fixtures/devices/fibaro_dimmer_2.json](tests/components/smartthings/fixtures/devices/fibaro_dimmer_2.json)
- [tests/components/smartthings/snapshots/test_binary_sensor.ambr](tests/components/smartthings/snapshots/test_binary_sensor.ambr)
- [tests/components/smartthings/snapshots/test_button.ambr](tests/components/smartthings/snapshots/test_button.ambr)
- [tests/components/smartthings/snapshots/test_climate.ambr](tests/components/smartthings/snapshots/test_climate.ambr)
- [tests/components/smartthings/snapshots/test_diagnostics.ambr](tests/components/smartthings/snapshots/test_diagnostics.ambr)
- [tests/components/smartthings/snapshots/test_event.ambr](tests/components/smartthings/snapshots/test_event.ambr)
- [tests/components/smartthings/snapshots/test_init.ambr](tests/components/smartthings/snapshots/test_init.ambr)
- [tests/components/smartthings/snapshots/test_light.ambr](tests/components/smartthings/snapshots/test_light.ambr)
- [tests/components/smartthings/snapshots/test_number.ambr](tests/components/smartthings/snapshots/test_number.ambr)
- [tests/components/smartthings/snapshots/test_select.ambr](tests/components/smartthings/snapshots/test_select.ambr)
- [tests/components/smartthings/snapshots/test_sensor.ambr](tests/components/smartthings/snapshots/test_sensor.ambr)
- [tests/components/smartthings/snapshots/test_switch.ambr](tests/components/smartthings/snapshots/test_switch.ambr)
- [tests/components/smartthings/test_binary_sensor.py](tests/components/smartthings/test_binary_sensor.py)
- [tests/components/smartthings/test_button.py](tests/components/smartthings/test_button.py)
- [tests/components/smartthings/test_climate.py](tests/components/smartthings/test_climate.py)
- [tests/components/smartthings/test_config_flow.py](tests/components/smartthings/test_config_flow.py)
- [tests/components/smartthings/test_cover.py](tests/components/smartthings/test_cover.py)
- [tests/components/smartthings/test_diagnostics.py](tests/components/smartthings/test_diagnostics.py)
- [tests/components/smartthings/test_event.py](tests/components/smartthings/test_event.py)
- [tests/components/smartthings/test_fan.py](tests/components/smartthings/test_fan.py)
- [tests/components/smartthings/test_init.py](tests/components/smartthings/test_init.py)
- [tests/components/smartthings/test_light.py](tests/components/smartthings/test_light.py)
- [tests/components/smartthings/test_lock.py](tests/components/smartthings/test_lock.py)
- [tests/components/smartthings/test_number.py](tests/components/smartthings/test_number.py)
- [tests/components/smartthings/test_scene.py](tests/components/smartthings/test_scene.py)
- [tests/components/smartthings/test_select.py](tests/components/smartthings/test_select.py)
- [tests/components/smartthings/test_sensor.py](tests/components/smartthings/test_sensor.py)
- [tests/components/smartthings/test_switch.py](tests/components/smartthings/test_switch.py)
- [tests/components/stt/test_legacy.py](tests/components/stt/test_legacy.py)
- [tests/components/tesla_fleet/__init__.py](tests/components/tesla_fleet/__init__.py)
- [tests/components/tesla_fleet/conftest.py](tests/components/tesla_fleet/conftest.py)
- [tests/components/tesla_fleet/const.py](tests/components/tesla_fleet/const.py)
- [tests/components/tesla_fleet/fixtures/energy_history.json](tests/components/tesla_fleet/fixtures/energy_history.json)
- [tests/components/tesla_fleet/fixtures/energy_history_overnight.json](tests/components/tesla_fleet/fixtures/energy_history_overnight.json)
- [tests/components/tesla_fleet/fixtures/vehicle_data.json](tests/components/tesla_fleet/fixtures/vehicle_data.json)
- [tests/components/tesla_fleet/snapshots/test_device_tracker.ambr](tests/components/tesla_fleet/snapshots/test_device_tracker.ambr)
- [tests/components/tesla_fleet/snapshots/test_diagnostics.ambr](tests/components/tesla_fleet/snapshots/test_diagnostics.ambr)
- [tests/components/tesla_fleet/snapshots/test_sensor.ambr](tests/components/tesla_fleet/snapshots/test_sensor.ambr)
- [tests/components/tesla_fleet/test_config_flow.py](tests/components/tesla_fleet/test_config_flow.py)
- [tests/components/tesla_fleet/test_diagnostics.py](tests/components/tesla_fleet/test_diagnostics.py)
- [tests/components/tesla_fleet/test_init.py](tests/components/tesla_fleet/test_init.py)
- [tests/components/tesla_fleet/test_models.py](tests/components/tesla_fleet/test_models.py)
- [tests/components/tesla_fleet/test_sensor.py](tests/components/tesla_fleet/test_sensor.py)
- [tests/components/tesla_fleet/test_services.py](tests/components/tesla_fleet/test_services.py)
- [tests/components/teslemetry/__init__.py](tests/components/teslemetry/__init__.py)
- [tests/components/teslemetry/conftest.py](tests/components/teslemetry/conftest.py)
- [tests/components/teslemetry/const.py](tests/components/teslemetry/const.py)
- [tests/components/teslemetry/snapshots/test_binary_sensor.ambr](tests/components/teslemetry/snapshots/test_binary_sensor.ambr)
- [tests/components/teslemetry/snapshots/test_sensor.ambr](tests/components/teslemetry/snapshots/test_sensor.ambr)
- [tests/components/teslemetry/test_binary_sensor.py](tests/components/teslemetry/test_binary_sensor.py)
- [tests/components/teslemetry/test_config_flow.py](tests/components/teslemetry/test_config_flow.py)
- [tests/components/teslemetry/test_init.py](tests/components/teslemetry/test_init.py)
- [tests/components/teslemetry/test_sensor.py](tests/components/teslemetry/test_sensor.py)
- [tests/components/teslemetry/test_services.py](tests/components/teslemetry/test_services.py)
- [tests/components/tuya/__init__.py](tests/components/tuya/__init__.py)
- [tests/components/tuya/fixtures/cs_qhxmvae667uap4zh.json](tests/components/tuya/fixtures/cs_qhxmvae667uap4zh.json)
- [tests/components/tuya/fixtures/fs_g0ewlb1vmwqljzji.json](tests/components/tuya/fixtures/fs_g0ewlb1vmwqljzji.json)
- [tests/components/tuya/fixtures/fs_ibytpo6fpnugft1c.json](tests/components/tuya/fixtures/fs_ibytpo6fpnugft1c.json)
- [tests/components/tuya/fixtures/kj_CAjWAxBUZt7QZHfz.json](tests/components/tuya/fixtures/kj_CAjWAxBUZt7QZHfz.json)
- [tests/components/tuya/snapshots/test_binary_sensor.ambr](tests/components/tuya/snapshots/test_binary_sensor.ambr)
- [tests/components/tuya/snapshots/test_climate.ambr](tests/components/tuya/snapshots/test_climate.ambr)
- [tests/components/tuya/snapshots/test_fan.ambr](tests/components/tuya/snapshots/test_fan.ambr)
- [tests/components/tuya/snapshots/test_humidifier.ambr](tests/components/tuya/snapshots/test_humidifier.ambr)
- [tests/components/tuya/snapshots/test_init.ambr](tests/components/tuya/snapshots/test_init.ambr)
- [tests/components/tuya/snapshots/test_light.ambr](tests/components/tuya/snapshots/test_light.ambr)
- [tests/components/tuya/snapshots/test_number.ambr](tests/components/tuya/snapshots/test_number.ambr)
- [tests/components/tuya/snapshots/test_select.ambr](tests/components/tuya/snapshots/test_select.ambr)
- [tests/components/tuya/snapshots/test_sensor.ambr](tests/components/tuya/snapshots/test_sensor.ambr)
- [tests/components/tuya/snapshots/test_switch.ambr](tests/components/tuya/snapshots/test_switch.ambr)
- [tests/components/tuya/test_config_flow.py](tests/components/tuya/test_config_flow.py)
- [tests/components/withings/__init__.py](tests/components/withings/__init__.py)
- [tests/components/withings/conftest.py](tests/components/withings/conftest.py)
- [tests/components/withings/fixtures/devices.json](tests/components/withings/fixtures/devices.json)
- [tests/components/withings/fixtures/measurements.json](tests/components/withings/fixtures/measurements.json)
- [tests/components/withings/fixtures/measurements_1.json](tests/components/withings/fixtures/measurements_1.json)
- [tests/components/withings/fixtures/measurements_bmr.json](tests/components/withings/fixtures/measurements_bmr.json)
- [tests/components/withings/fixtures/notifications.json](tests/components/withings/fixtures/notifications.json)
- [tests/components/withings/fixtures/sleep_summaries.json](tests/components/withings/fixtures/sleep_summaries.json)
- [tests/components/withings/snapshots/test_diagnostics.ambr](tests/components/withings/snapshots/test_diagnostics.ambr)
- [tests/components/withings/snapshots/test_sensor.ambr](tests/components/withings/snapshots/test_sensor.ambr)
- [tests/components/withings/test_binary_sensor.py](tests/components/withings/test_binary_sensor.py)
- [tests/components/withings/test_config_flow.py](tests/components/withings/test_config_flow.py)
- [tests/components/withings/test_diagnostics.py](tests/components/withings/test_diagnostics.py)
- [tests/components/withings/test_init.py](tests/components/withings/test_init.py)
- [tests/components/withings/test_sensor.py](tests/components/withings/test_sensor.py)
- [tests/helpers/test_config_entry_oauth2_flow.py](tests/helpers/test_config_entry_oauth2_flow.py)

</details>



This page provides an in-depth technical exploration of cloud-API hub integration patterns within Home Assistant as exemplified by integrations such as Tuya, SmartThings, Home Connect, Miele, Teslemetry/Tesla Fleet, Overkiz, Netatmo, and Withings. These integrations typically interface with a centralized cloud API to control and monitor devices via hub-like gateways or cloud services. We cover how OAuth/application credentials are managed, the organization of polling via `DataUpdateCoordinator`, the use of snapshot-driven entity description tables, and integration-specific translation and icon metadata.

---

## 1. Purpose and Scope

Cloud-polling hub integrations connect Home Assistant to cloud platforms representing hubs or ecosystems that manage many devices. Unlike direct local device integrations or native protocols, these integrations rely on remote APIs, often requiring OAuth2 authentication or application credentials, robust polling or webhook strategies for data synchronization, and complex entity descriptions to represent the multitude of device capabilities.

This page:
- Details the common architectural patterns used across these cloud-polling hub integrations.
- Illustrates the management of OAuth2/application credentials.
- Explains the use and implementation of `DataUpdateCoordinator` for polling cloud APIs.
- Describes how entities are represented using static description tables derived from device snapshots.
- Gives examples from real integrations, bridging natural language domain concepts to code entities.
- Covers translation strings and icon metadata handling integral to these integrations.

Sources:
- `homeassistant/components/smartthings/manifest.json:1-44` [homeassistant/components/smartthings/manifest.json:1-44]()
- `homeassistant/components/overkiz/manifest.json:1-30` [homeassistant/components/overkiz/manifest.json:1-30]()

---

## 2. Authentication Mechanisms: OAuth and Application Credentials

Cloud-polling hub integrations standardly use OAuth2 or application credentials to authenticate with their cloud APIs. This secures access and allows accessing user-specific data (devices, states, commands).

- **OAuth2 Credential Use**: 
  - Integrations like SmartThings and Home Connect implement OAuth2 flows following `config_entry_oauth2_flow.py` helpers. 
  - SmartThings’s OAuth2 configuration is invoked through `config_flow.py` with dependencies on `"application_credentials"` as specified in their `manifest.json` [homeassistant/components/smartthings/manifest.json:8-8]().
  - Home Connect requires client ID and secret registered via their developer program for OAuth authorization. This is documented in its `strings.json` [homeassistant/components/home_connect/strings.json:1-4]() with directions for acquiring credentials.
  
- **Application Credentials**:
  - Overkiz and others use the `application_credentials` integration dependency to manage keys/secrets securely [homeassistant/components/overkiz/manifest.json:8-8]().
  
- **Reauthentication Logic**:
  - Many integrations use a reauth flow triggered when tokens expire or accounts change, involving UI steps to reauthorize access, often including user code or QR code steps (e.g., Tuya `strings.json` covering reauth [homeassistant/components/tuya/strings.json:8-30]()).

These authentication details are encapsulated within `config_flow.py`, and long-lived tokens or credentials are stored within Home Assistant's configuration entries or secure storage.

Sources:
- `homeassistant/components/smartthings/manifest.json:1-44` [homeassistant/components/smartthings/manifest.json:1-44]()
- `homeassistant/components/overkiz/manifest.json:1-30` [homeassistant/components/overkiz/manifest.json:1-30]()
- `homeassistant/components/home_connect/strings.json:1-4` [homeassistant/components/home_connect/strings.json:1-4]()
- `homeassistant/components/tuya/strings.json:8-30` [homeassistant/components/tuya/strings.json:8-30]()

---

## 3. DataUpdateCoordinator Polling Pattern

Polling cloud APIs efficiently requires careful coordination to balance freshness and rate limits.

- The core polling is managed by the `DataUpdateCoordinator` helper class.
- `DataUpdateCoordinator` is instantiated per integration to handle asynchronous, periodic polling of the cloud API, caching results, and notifying subscribed entities on data updates.
- Example integrations:
  - **Tuya** uses a `TuyaConfigEntry` coordinator managing the devices exposed via the Tuya cloud API [homeassistant/components/tuya/sensor.py:76-76](). The coordinator calls API methods to refresh device state, then entities use data from this shared store.
  - **SmartThings** uses a `SmartThingsConfigEntry` that holds a manager object and schedules updates based on push or polling.
  - **Netatmo** uses different coordinators for weather modules, rooms, and energy devices to optimize API calls and entity updates.
  - **Teslemetry/Tesla Fleet** and **Overkiz** use similar coordinator patterns to query vehicle or device data at configured intervals.
  
The coordinator pattern supports:
- Centralizing API call logic.
- Reducing duplicate calls.
- Managing API errors and retries cleanly.
- Providing consistent update callbacks for entities.

Sources:
- `homeassistant/components/tuya/sensor.py:76-76` [homeassistant/components/tuya/sensor.py:76-76]()

---

## 4. Snapshot-Driven Entity Descriptions

Entities in these integrations are dynamically described based on snapshots of device capabilities or standardized definitions.

- Entity descriptions use dataclasses combining base HA entity descriptions (like `SensorEntityDescription`) with integration-specific data.
- **Tables of Entity Descriptions**:
  - **Tuya** defines entity description dataclasses such as `TuyaSensorEntityDescription` extending `SensorEntityDescription`, enriched with `DPCode` identifiers and data wrapper classes for transforming raw data [homeassistant/components/tuya/sensor.py:81-88]().
  - **SmartThings** defines `SmartThingsSensorEntityDescription` with translation keys, capability filters, and explicit value transformation functions [homeassistant/components/smartthings/sensor.py:168-191]().
  - **Netatmo** defines `NetatmoSensorEntityDescription` describing sensor keys, unit of measurement, and value transformation functions.
  
- These entity description tables serve as static mappings that drive:
  - Entity creation and naming.
  - Device-class and unit assignments.
  - Value transformations and extra attributes.
  - Translation keys for UI localization.
  - Icon and entity category metadata.

Sources:
- `homeassistant/components/tuya/sensor.py:81-88` [homeassistant/components/tuya/sensor.py:81-88]()
- `homeassistant/components/smartthings/sensor.py:168-191` [homeassistant/components/smartthings/sensor.py:168-191]()

---

## 5. Translation and Icon Metadata

Internationalization and consistent UI presentation require structured translation and icon data.

- Each integration carries localized strings in JSON format (`strings.json`), organizing keys by domain (e.g., sensor, button) and device function.
- Typical strings include human-friendly names, device state labels, command names, and error messages.
- Examples:
  - SmartThings sensor states and button actions [homeassistant/components/smartthings/strings.json:36-92]().
  - Home Connect entity names and status labels [homeassistant/components/home_connect/strings.json:37-97]().
  - Teslemetry config and schedule UI translations [homeassistant/components/teslemetry/strings.json:1-27]().
- Icons are typically assigned based on device classes or entity types, using HA's standard icons or custom mappings.
- Metadata also prescribes entity categories such as `diagnostic` or `config` to organize UI levels and visibility.

Sources:
- `homeassistant/components/smartthings/strings.json:36-92` [homeassistant/components/smartthings/strings.json:36-92]()
- `homeassistant/components/home_connect/strings.json:37-97` [homeassistant/components/home_connect/strings.json:37-97]()
- `homeassistant/components/teslemetry/strings.json:1-27` [homeassistant/components/teslemetry/strings.json:1-27]()

---

## 6. Data Flow and Component Architecture

### Diagram 1: Natural Language Space → Code Entity Space Mapping for Tuya Integration

```mermaid
graph TD
  NL_Tuya["TuyaCloudEcosystem"] --> CE_TuyaMgr["TuyaConfigEntry"]
  CE_TuyaMgr -->|pollsAPI| NL_Tuya
  CE_TuyaMgr --> CE_TuyaEntity["TuyaEntity"]
  CE_TuyaEntity --> CE_TuyaSensorDesc["TuyaSensorEntityDescription"]
  CE_TuyaSensorDesc --> CE_TuyaDPCode["DPCode"]
  CE_TuyaSensorDesc --> CE_TuyaWrappers["DPCodeTypeInformationWrapper"]
```

**Explanation:**
- The Tuya cloud ecosystem is accessed via the `TuyaConfigEntry` which acts as a `DataUpdateCoordinator` polling the cloud API.
- Entities derive state data from this coordinator.
- Static sensor descriptions link to device-specific `DPCode` enumerations and data wrapper classes that handle raw data decoding.

Sources:
- `homeassistant/components/tuya/sensor.py:72-184` [homeassistant/components/tuya/sensor.py:72-184]()
- `homeassistant/components/tuya/const.py:26-70` [homeassistant/components/tuya/const.py:26-70]()

---

### Diagram 2: Component Interaction and Data Flow for SmartThings Integration

```mermaid
graph TD
  User["UserAccount"] --> ConfigFlow["SmartThingsConfigFlow"]
  ConfigFlow --> AppCreds["ApplicationCredentials"]
  ConfigFlow --> SmartThingsMgr["SmartThingsConfigEntry"]
  SmartThingsMgr --> Pysmartthings["pysmartthingsLibrary"]
  SmartThingsMgr --> Coordinator["DataUpdateCoordinator"]
  Coordinator --> SensorEntity["SmartThingsEntity"]
  SensorEntity --> HA_Core["HomeAssistantCore"]
  SensorEntity --> Translation["StringsLocalization"]
```

**Explanation:**
- The user initiates setup via the smartthings config flow that leverages the application credentials handler.
- `SmartThingsConfigEntry` manages the `pysmartthings` API client and sets up polling/update coordination.
- Entities subscribe to coordinator updates and use translations for friendly UI labels.

Sources:
- `homeassistant/components/smartthings/sensor.py:156-191` [homeassistant/components/smartthings/sensor.py:156-191]()
- `homeassistant/components/smartthings/strings.json:1-35` [homeassistant/components/smartthings/strings.json:1-35]()

---

## 7. Key Classes and Functions in Coding Pattern

### Authentication and Config Flow
- `config_flow.py` in each integration handles OAuth login, user reauthentication, and entry validation.
- The `application_credentials` integration is utilized as a dependency for token storage [homeassistant/components/smartthings/manifest.json:8-8]().

### Coordinator Setup
- `DataUpdateCoordinator` subclass instantiated per integration, e.g., `TuyaConfigEntry` [homeassistant/components/tuya/sensor.py:76-76]() or `SmartThingsConfigEntry`.
- Coordinator implements async methods like `_async_update_data` to fetch fresh states from cloud API.

### Entity Description Dataclasses
- Subclasses of HA’s entity descriptions (e.g., `SensorEntityDescription`) augmented with integration-specific fields:
  - Keys for device DP codes or API attribute names.
  - Optional transformation wrappers/functions.
  - Translation keys and placeholders for localized strings [homeassistant/components/tuya/sensor.py:81-88]().

### Entity Classes
- Entities inherit from base classes that link with coordinator data:
  - `TuyaEntity` [homeassistant/components/tuya/entity.py](), `SmartThingsEntity` [homeassistant/components/smartthings/entity.py](), `NetatmoBaseEntity`, etc.
- Entity's `native_value` and state attributes are read from coordinator data structures.

Sources:
- `homeassistant/components/tuya/sensor.py:76-88` [homeassistant/components/tuya/sensor.py:76-88]()
- `homeassistant/components/smartthings/manifest.json:8-8` [homeassistant/components/smartthings/manifest.json:8-8]()

---

## 8. Summary Table of Cloud Hub Integrations Covered

| Integration | Auth Method | Coordinator Class | Entity Description Class | Translation / Icon Metadata | Manifest Highlights |
|---|---|---|---|---|---|
| Tuya | OAuth2 with QR/User Code | `TuyaConfigEntry` | `TuyaSensorEntityDescription` | `strings.json`, DPCode enums, data wrappers | `manifest.json` sets cloud push |
| SmartThings | OAuth2 + Application Creds | `SmartThingsConfigEntry` | `SmartThingsSensorEntityDescription` | `strings.json` with capability mappings | depends on `application_credentials` |
| Home Connect | OAuth2 Client Credentials | N/A (uses `DataUpdateCoordinator`) | Standard HA descriptions extended | Rich `strings.json` translations | OAuth2 config requirements |
| Miele | OAuth2 | Similar pattern | N/A | N/A | Uses `application_credentials` |
| Teslemetry/Tesla Fleet | OAuth2/tokens | `TeslemetryDataUpdateCoordinator` | Custom sensor descriptions | Strings in `strings.json` | Tesla local/remote API support |
| Overkiz | Application Credentials | `OverkizDataUpdateCoordinator` | Sensor entity descriptions | N/A | Local polling hub integration |
| Netatmo | OAuth2 | Multiple Coordinators | `NetatmoSensorEntityDescription` | `strings.json` translation + icon management | Cloud-polling based on pyatmo |
| Withings | OAuth2 | `WithingsDataUpdateCoordinator` | Sensor and button entity descriptions | `strings.json` with detailed translation keys | Application Creds for OAuth2 |

Sources:
- `homeassistant/components/tuya/manifest.json` [homeassistant/components/tuya/manifest.json]()
- `homeassistant/components/smartthings/manifest.json:1-44` [homeassistant/components/smartthings/manifest.json:1-44]()
- `homeassistant/components/overkiz/manifest.json:1-30` [homeassistant/components/overkiz/manifest.json:1-30]()

---

## 9. Concluding Notes

Cloud-polling hub integrations in Home Assistant standardize around OAuth and application credentials for secure cloud access, while `DataUpdateCoordinator` organizes efficient polling of the cloud APIs. Static, snapshot-driven entity description dataclasses represent device capabilities to Home Assistant’s entity model, enabling varied entity types and supporting i18n through integrated translation files. These patterns facilitate extending Home Assistant support to a wide variety of complex ecosystems.

Sources:
- `homeassistant/components/smartthings/sensor.py:168-191` [homeassistant/components/smartthings/sensor.py:168-191]()
- `homeassistant/components/tuya/sensor.py:81-88` [homeassistant/components/tuya/sensor.py:81-88]()

---

# Page: Camera, Media and Network Integrations

# Camera, Media and Network Integrations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [homeassistant/components/application_credentials/__init__.py](homeassistant/components/application_credentials/__init__.py)
- [homeassistant/components/camera/__init__.py](homeassistant/components/camera/__init__.py)
- [homeassistant/components/camera/const.py](homeassistant/components/camera/const.py)
- [homeassistant/components/camera/diagnostics.py](homeassistant/components/camera/diagnostics.py)
- [homeassistant/components/camera/entity.py](homeassistant/components/camera/entity.py)
- [homeassistant/components/camera/helper.py](homeassistant/components/camera/helper.py)
- [homeassistant/components/camera/media_source.py](homeassistant/components/camera/media_source.py)
- [homeassistant/components/camera/services.py](homeassistant/components/camera/services.py)
- [homeassistant/components/camera/strings.json](homeassistant/components/camera/strings.json)
- [homeassistant/components/camera/webrtc.py](homeassistant/components/camera/webrtc.py)
- [homeassistant/components/cast/__init__.py](homeassistant/components/cast/__init__.py)
- [homeassistant/components/cast/config_flow.py](homeassistant/components/cast/config_flow.py)
- [homeassistant/components/cast/const.py](homeassistant/components/cast/const.py)
- [homeassistant/components/cast/discovery.py](homeassistant/components/cast/discovery.py)
- [homeassistant/components/cast/helpers.py](homeassistant/components/cast/helpers.py)
- [homeassistant/components/cast/home_assistant_cast.py](homeassistant/components/cast/home_assistant_cast.py)
- [homeassistant/components/cast/manifest.json](homeassistant/components/cast/manifest.json)
- [homeassistant/components/cast/media_player.py](homeassistant/components/cast/media_player.py)
- [homeassistant/components/cast/services.yaml](homeassistant/components/cast/services.yaml)
- [homeassistant/components/cast/strings.json](homeassistant/components/cast/strings.json)
- [homeassistant/components/device_automation/__init__.py](homeassistant/components/device_automation/__init__.py)
- [homeassistant/components/device_automation/action.py](homeassistant/components/device_automation/action.py)
- [homeassistant/components/device_automation/condition.py](homeassistant/components/device_automation/condition.py)
- [homeassistant/components/device_automation/exceptions.py](homeassistant/components/device_automation/exceptions.py)
- [homeassistant/components/device_automation/helpers.py](homeassistant/components/device_automation/helpers.py)
- [homeassistant/components/device_automation/trigger.py](homeassistant/components/device_automation/trigger.py)
- [homeassistant/components/fritz/__init__.py](homeassistant/components/fritz/__init__.py)
- [homeassistant/components/fritz/binary_sensor.py](homeassistant/components/fritz/binary_sensor.py)
- [homeassistant/components/fritz/button.py](homeassistant/components/fritz/button.py)
- [homeassistant/components/fritz/config_flow.py](homeassistant/components/fritz/config_flow.py)
- [homeassistant/components/fritz/const.py](homeassistant/components/fritz/const.py)
- [homeassistant/components/fritz/coordinator.py](homeassistant/components/fritz/coordinator.py)
- [homeassistant/components/fritz/device_tracker.py](homeassistant/components/fritz/device_tracker.py)
- [homeassistant/components/fritz/diagnostics.py](homeassistant/components/fritz/diagnostics.py)
- [homeassistant/components/fritz/entity.py](homeassistant/components/fritz/entity.py)
- [homeassistant/components/fritz/helpers.py](homeassistant/components/fritz/helpers.py)
- [homeassistant/components/fritz/icons.json](homeassistant/components/fritz/icons.json)
- [homeassistant/components/fritz/image.py](homeassistant/components/fritz/image.py)
- [homeassistant/components/fritz/models.py](homeassistant/components/fritz/models.py)
- [homeassistant/components/fritz/sensor.py](homeassistant/components/fritz/sensor.py)
- [homeassistant/components/fritz/services.py](homeassistant/components/fritz/services.py)
- [homeassistant/components/fritz/services.yaml](homeassistant/components/fritz/services.yaml)
- [homeassistant/components/fritz/strings.json](homeassistant/components/fritz/strings.json)
- [homeassistant/components/fritz/switch.py](homeassistant/components/fritz/switch.py)
- [homeassistant/components/fritz/update.py](homeassistant/components/fritz/update.py)
- [homeassistant/components/homematic/__init__.py](homeassistant/components/homematic/__init__.py)
- [homeassistant/components/homematic/binary_sensor.py](homeassistant/components/homematic/binary_sensor.py)
- [homeassistant/components/homematic/climate.py](homeassistant/components/homematic/climate.py)
- [homeassistant/components/homematic/const.py](homeassistant/components/homematic/const.py)
- [homeassistant/components/homematic/cover.py](homeassistant/components/homematic/cover.py)
- [homeassistant/components/homematic/entity.py](homeassistant/components/homematic/entity.py)
- [homeassistant/components/homematic/lock.py](homeassistant/components/homematic/lock.py)
- [homeassistant/components/homematic/manifest.json](homeassistant/components/homematic/manifest.json)
- [homeassistant/components/homematic/sensor.py](homeassistant/components/homematic/sensor.py)
- [homeassistant/components/homematic/services.py](homeassistant/components/homematic/services.py)
- [homeassistant/components/homematic/switch.py](homeassistant/components/homematic/switch.py)
- [homeassistant/components/joaoapps_join/__init__.py](homeassistant/components/joaoapps_join/__init__.py)
- [homeassistant/components/joaoapps_join/manifest.json](homeassistant/components/joaoapps_join/manifest.json)
- [homeassistant/components/joaoapps_join/notify.py](homeassistant/components/joaoapps_join/notify.py)
- [homeassistant/components/keba/binary_sensor.py](homeassistant/components/keba/binary_sensor.py)
- [homeassistant/components/keba/lock.py](homeassistant/components/keba/lock.py)
- [homeassistant/components/keba/sensor.py](homeassistant/components/keba/sensor.py)
- [homeassistant/components/media_player/__init__.py](homeassistant/components/media_player/__init__.py)
- [homeassistant/components/media_player/const.py](homeassistant/components/media_player/const.py)
- [homeassistant/components/media_player/entity.py](homeassistant/components/media_player/entity.py)
- [homeassistant/components/media_player/services.yaml](homeassistant/components/media_player/services.yaml)
- [homeassistant/components/nest/__init__.py](homeassistant/components/nest/__init__.py)
- [homeassistant/components/nest/api.py](homeassistant/components/nest/api.py)
- [homeassistant/components/nest/camera.py](homeassistant/components/nest/camera.py)
- [homeassistant/components/nest/climate.py](homeassistant/components/nest/climate.py)
- [homeassistant/components/nest/config_flow.py](homeassistant/components/nest/config_flow.py)
- [homeassistant/components/nest/const.py](homeassistant/components/nest/const.py)
- [homeassistant/components/nest/device_info.py](homeassistant/components/nest/device_info.py)
- [homeassistant/components/nest/diagnostics.py](homeassistant/components/nest/diagnostics.py)
- [homeassistant/components/nest/event.py](homeassistant/components/nest/event.py)
- [homeassistant/components/nest/events.py](homeassistant/components/nest/events.py)
- [homeassistant/components/nest/manifest.json](homeassistant/components/nest/manifest.json)
- [homeassistant/components/nest/media_source.py](homeassistant/components/nest/media_source.py)
- [homeassistant/components/nest/quality_scale.yaml](homeassistant/components/nest/quality_scale.yaml)
- [homeassistant/components/nest/sensor.py](homeassistant/components/nest/sensor.py)
- [homeassistant/components/nest/strings.json](homeassistant/components/nest/strings.json)
- [homeassistant/components/nest/types.py](homeassistant/components/nest/types.py)
- [homeassistant/components/onvif/__init__.py](homeassistant/components/onvif/__init__.py)
- [homeassistant/components/onvif/binary_sensor.py](homeassistant/components/onvif/binary_sensor.py)
- [homeassistant/components/onvif/button.py](homeassistant/components/onvif/button.py)
- [homeassistant/components/onvif/camera.py](homeassistant/components/onvif/camera.py)
- [homeassistant/components/onvif/config_flow.py](homeassistant/components/onvif/config_flow.py)
- [homeassistant/components/onvif/const.py](homeassistant/components/onvif/const.py)
- [homeassistant/components/onvif/device.py](homeassistant/components/onvif/device.py)
- [homeassistant/components/onvif/diagnostics.py](homeassistant/components/onvif/diagnostics.py)
- [homeassistant/components/onvif/icons.json](homeassistant/components/onvif/icons.json)
- [homeassistant/components/onvif/manifest.json](homeassistant/components/onvif/manifest.json)
- [homeassistant/components/onvif/models.py](homeassistant/components/onvif/models.py)
- [homeassistant/components/onvif/sensor.py](homeassistant/components/onvif/sensor.py)
- [homeassistant/components/onvif/services.py](homeassistant/components/onvif/services.py)
- [homeassistant/components/onvif/strings.json](homeassistant/components/onvif/strings.json)
- [homeassistant/components/onvif/switch.py](homeassistant/components/onvif/switch.py)
- [homeassistant/components/onvif/util.py](homeassistant/components/onvif/util.py)
- [homeassistant/components/plex/__init__.py](homeassistant/components/plex/__init__.py)
- [homeassistant/components/plex/button.py](homeassistant/components/plex/button.py)
- [homeassistant/components/plex/cast.py](homeassistant/components/plex/cast.py)
- [homeassistant/components/plex/config_flow.py](homeassistant/components/plex/config_flow.py)
- [homeassistant/components/plex/const.py](homeassistant/components/plex/const.py)
- [homeassistant/components/plex/helpers.py](homeassistant/components/plex/helpers.py)
- [homeassistant/components/plex/icons.json](homeassistant/components/plex/icons.json)
- [homeassistant/components/plex/manifest.json](homeassistant/components/plex/manifest.json)
- [homeassistant/components/plex/media_browser.py](homeassistant/components/plex/media_browser.py)
- [homeassistant/components/plex/media_player.py](homeassistant/components/plex/media_player.py)
- [homeassistant/components/plex/models.py](homeassistant/components/plex/models.py)
- [homeassistant/components/plex/sensor.py](homeassistant/components/plex/sensor.py)
- [homeassistant/components/plex/server.py](homeassistant/components/plex/server.py)
- [homeassistant/components/plex/services.py](homeassistant/components/plex/services.py)
- [homeassistant/components/plex/services.yaml](homeassistant/components/plex/services.yaml)
- [homeassistant/components/plex/strings.json](homeassistant/components/plex/strings.json)
- [homeassistant/components/plex/update.py](homeassistant/components/plex/update.py)
- [homeassistant/components/plex/view.py](homeassistant/components/plex/view.py)
- [homeassistant/components/reolink/__init__.py](homeassistant/components/reolink/__init__.py)
- [homeassistant/components/reolink/binary_sensor.py](homeassistant/components/reolink/binary_sensor.py)
- [homeassistant/components/reolink/button.py](homeassistant/components/reolink/button.py)
- [homeassistant/components/reolink/camera.py](homeassistant/components/reolink/camera.py)
- [homeassistant/components/reolink/config_flow.py](homeassistant/components/reolink/config_flow.py)
- [homeassistant/components/reolink/const.py](homeassistant/components/reolink/const.py)
- [homeassistant/components/reolink/diagnostics.py](homeassistant/components/reolink/diagnostics.py)
- [homeassistant/components/reolink/entity.py](homeassistant/components/reolink/entity.py)
- [homeassistant/components/reolink/host.py](homeassistant/components/reolink/host.py)
- [homeassistant/components/reolink/icons.json](homeassistant/components/reolink/icons.json)
- [homeassistant/components/reolink/light.py](homeassistant/components/reolink/light.py)
- [homeassistant/components/reolink/manifest.json](homeassistant/components/reolink/manifest.json)
- [homeassistant/components/reolink/media_source.py](homeassistant/components/reolink/media_source.py)
- [homeassistant/components/reolink/number.py](homeassistant/components/reolink/number.py)
- [homeassistant/components/reolink/select.py](homeassistant/components/reolink/select.py)
- [homeassistant/components/reolink/sensor.py](homeassistant/components/reolink/sensor.py)
- [homeassistant/components/reolink/services.py](homeassistant/components/reolink/services.py)
- [homeassistant/components/reolink/services.yaml](homeassistant/components/reolink/services.yaml)
- [homeassistant/components/reolink/siren.py](homeassistant/components/reolink/siren.py)
- [homeassistant/components/reolink/strings.json](homeassistant/components/reolink/strings.json)
- [homeassistant/components/reolink/switch.py](homeassistant/components/reolink/switch.py)
- [homeassistant/components/reolink/update.py](homeassistant/components/reolink/update.py)
- [homeassistant/components/reolink/util.py](homeassistant/components/reolink/util.py)
- [homeassistant/components/reolink/views.py](homeassistant/components/reolink/views.py)
- [homeassistant/components/rfxtrx/device_action.py](homeassistant/components/rfxtrx/device_action.py)
- [homeassistant/components/rfxtrx/device_trigger.py](homeassistant/components/rfxtrx/device_trigger.py)
- [homeassistant/components/samsungtv/__init__.py](homeassistant/components/samsungtv/__init__.py)
- [homeassistant/components/samsungtv/bridge.py](homeassistant/components/samsungtv/bridge.py)
- [homeassistant/components/samsungtv/config_flow.py](homeassistant/components/samsungtv/config_flow.py)
- [homeassistant/components/samsungtv/const.py](homeassistant/components/samsungtv/const.py)
- [homeassistant/components/samsungtv/coordinator.py](homeassistant/components/samsungtv/coordinator.py)
- [homeassistant/components/samsungtv/device_trigger.py](homeassistant/components/samsungtv/device_trigger.py)
- [homeassistant/components/samsungtv/diagnostics.py](homeassistant/components/samsungtv/diagnostics.py)
- [homeassistant/components/samsungtv/entity.py](homeassistant/components/samsungtv/entity.py)
- [homeassistant/components/samsungtv/helpers.py](homeassistant/components/samsungtv/helpers.py)
- [homeassistant/components/samsungtv/media_player.py](homeassistant/components/samsungtv/media_player.py)
- [homeassistant/components/samsungtv/remote.py](homeassistant/components/samsungtv/remote.py)
- [homeassistant/components/samsungtv/strings.json](homeassistant/components/samsungtv/strings.json)
- [homeassistant/components/samsungtv/trigger.py](homeassistant/components/samsungtv/trigger.py)
- [homeassistant/components/samsungtv/triggers/__init__.py](homeassistant/components/samsungtv/triggers/__init__.py)
- [homeassistant/components/samsungtv/triggers/turn_on.py](homeassistant/components/samsungtv/triggers/turn_on.py)
- [homeassistant/components/simplisafe/services.yaml](homeassistant/components/simplisafe/services.yaml)
- [homeassistant/components/simplisafe/typing.py](homeassistant/components/simplisafe/typing.py)
- [homeassistant/components/sonos/__init__.py](homeassistant/components/sonos/__init__.py)
- [homeassistant/components/sonos/alarms.py](homeassistant/components/sonos/alarms.py)
- [homeassistant/components/sonos/binary_sensor.py](homeassistant/components/sonos/binary_sensor.py)
- [homeassistant/components/sonos/button.py](homeassistant/components/sonos/button.py)
- [homeassistant/components/sonos/config_flow.py](homeassistant/components/sonos/config_flow.py)
- [homeassistant/components/sonos/const.py](homeassistant/components/sonos/const.py)
- [homeassistant/components/sonos/diagnostics.py](homeassistant/components/sonos/diagnostics.py)
- [homeassistant/components/sonos/entity.py](homeassistant/components/sonos/entity.py)
- [homeassistant/components/sonos/favorites.py](homeassistant/components/sonos/favorites.py)
- [homeassistant/components/sonos/helpers.py](homeassistant/components/sonos/helpers.py)
- [homeassistant/components/sonos/household_coordinator.py](homeassistant/components/sonos/household_coordinator.py)
- [homeassistant/components/sonos/icons.json](homeassistant/components/sonos/icons.json)
- [homeassistant/components/sonos/manifest.json](homeassistant/components/sonos/manifest.json)
- [homeassistant/components/sonos/media_browser.py](homeassistant/components/sonos/media_browser.py)
- [homeassistant/components/sonos/media_player.py](homeassistant/components/sonos/media_player.py)
- [homeassistant/components/sonos/number.py](homeassistant/components/sonos/number.py)
- [homeassistant/components/sonos/select.py](homeassistant/components/sonos/select.py)
- [homeassistant/components/sonos/sensor.py](homeassistant/components/sonos/sensor.py)
- [homeassistant/components/sonos/speaker.py](homeassistant/components/sonos/speaker.py)
- [homeassistant/components/sonos/statistics.py](homeassistant/components/sonos/statistics.py)
- [homeassistant/components/sonos/strings.json](homeassistant/components/sonos/strings.json)
- [homeassistant/components/sonos/switch.py](homeassistant/components/sonos/switch.py)
- [homeassistant/components/spotify/__init__.py](homeassistant/components/spotify/__init__.py)
- [homeassistant/components/spotify/browse_media.py](homeassistant/components/spotify/browse_media.py)
- [homeassistant/components/spotify/config_flow.py](homeassistant/components/spotify/config_flow.py)
- [homeassistant/components/spotify/const.py](homeassistant/components/spotify/const.py)
- [homeassistant/components/spotify/coordinator.py](homeassistant/components/spotify/coordinator.py)
- [homeassistant/components/spotify/manifest.json](homeassistant/components/spotify/manifest.json)
- [homeassistant/components/spotify/media_player.py](homeassistant/components/spotify/media_player.py)
- [homeassistant/components/spotify/strings.json](homeassistant/components/spotify/strings.json)
- [homeassistant/components/squeezebox/__init__.py](homeassistant/components/squeezebox/__init__.py)
- [homeassistant/components/squeezebox/binary_sensor.py](homeassistant/components/squeezebox/binary_sensor.py)
- [homeassistant/components/squeezebox/browse_media.py](homeassistant/components/squeezebox/browse_media.py)
- [homeassistant/components/squeezebox/button.py](homeassistant/components/squeezebox/button.py)
- [homeassistant/components/squeezebox/config_flow.py](homeassistant/components/squeezebox/config_flow.py)
- [homeassistant/components/squeezebox/const.py](homeassistant/components/squeezebox/const.py)
- [homeassistant/components/squeezebox/coordinator.py](homeassistant/components/squeezebox/coordinator.py)
- [homeassistant/components/squeezebox/entity.py](homeassistant/components/squeezebox/entity.py)
- [homeassistant/components/squeezebox/icons.json](homeassistant/components/squeezebox/icons.json)
- [homeassistant/components/squeezebox/manifest.json](homeassistant/components/squeezebox/manifest.json)
- [homeassistant/components/squeezebox/media_player.py](homeassistant/components/squeezebox/media_player.py)
- [homeassistant/components/squeezebox/quality_scale.yaml](homeassistant/components/squeezebox/quality_scale.yaml)
- [homeassistant/components/squeezebox/sensor.py](homeassistant/components/squeezebox/sensor.py)
- [homeassistant/components/squeezebox/services.yaml](homeassistant/components/squeezebox/services.yaml)
- [homeassistant/components/squeezebox/strings.json](homeassistant/components/squeezebox/strings.json)
- [homeassistant/components/squeezebox/switch.py](homeassistant/components/squeezebox/switch.py)
- [homeassistant/components/squeezebox/update.py](homeassistant/components/squeezebox/update.py)
- [homeassistant/components/squeezebox/util.py](homeassistant/components/squeezebox/util.py)
- [homeassistant/components/stream/__init__.py](homeassistant/components/stream/__init__.py)
- [homeassistant/components/stream/const.py](homeassistant/components/stream/const.py)
- [homeassistant/components/stream/core.py](homeassistant/components/stream/core.py)
- [homeassistant/components/stream/fmp4utils.py](homeassistant/components/stream/fmp4utils.py)
- [homeassistant/components/stream/hls.py](homeassistant/components/stream/hls.py)
- [homeassistant/components/stream/recorder.py](homeassistant/components/stream/recorder.py)
- [homeassistant/components/stream/worker.py](homeassistant/components/stream/worker.py)
- [homeassistant/components/switcher_kis/services.yaml](homeassistant/components/switcher_kis/services.yaml)
- [homeassistant/components/telnet/switch.py](homeassistant/components/telnet/switch.py)
- [homeassistant/components/template/climate.py](homeassistant/components/template/climate.py)
- [homeassistant/components/template/media_player.py](homeassistant/components/template/media_player.py)
- [homeassistant/components/template/validators.py](homeassistant/components/template/validators.py)
- [homeassistant/components/text/device_action.py](homeassistant/components/text/device_action.py)
- [homeassistant/components/unifi/__init__.py](homeassistant/components/unifi/__init__.py)
- [homeassistant/components/unifi/button.py](homeassistant/components/unifi/button.py)
- [homeassistant/components/unifi/config_flow.py](homeassistant/components/unifi/config_flow.py)
- [homeassistant/components/unifi/const.py](homeassistant/components/unifi/const.py)
- [homeassistant/components/unifi/coordinator.py](homeassistant/components/unifi/coordinator.py)
- [homeassistant/components/unifi/device_tracker.py](homeassistant/components/unifi/device_tracker.py)
- [homeassistant/components/unifi/entity.py](homeassistant/components/unifi/entity.py)
- [homeassistant/components/unifi/hub/connection.py](homeassistant/components/unifi/hub/connection.py)
- [homeassistant/components/unifi/hub/entity_loader.py](homeassistant/components/unifi/hub/entity_loader.py)
- [homeassistant/components/unifi/hub/hub.py](homeassistant/components/unifi/hub/hub.py)
- [homeassistant/components/unifi/hub/websocket.py](homeassistant/components/unifi/hub/websocket.py)
- [homeassistant/components/unifi/icons.json](homeassistant/components/unifi/icons.json)
- [homeassistant/components/unifi/image.py](homeassistant/components/unifi/image.py)
- [homeassistant/components/unifi/light.py](homeassistant/components/unifi/light.py)
- [homeassistant/components/unifi/manifest.json](homeassistant/components/unifi/manifest.json)
- [homeassistant/components/unifi/quality_scale.yaml](homeassistant/components/unifi/quality_scale.yaml)
- [homeassistant/components/unifi/sensor.py](homeassistant/components/unifi/sensor.py)
- [homeassistant/components/unifi/services.py](homeassistant/components/unifi/services.py)
- [homeassistant/components/unifi/services.yaml](homeassistant/components/unifi/services.yaml)
- [homeassistant/components/unifi/strings.json](homeassistant/components/unifi/strings.json)
- [homeassistant/components/unifi/switch.py](homeassistant/components/unifi/switch.py)
- [homeassistant/components/unifi/update.py](homeassistant/components/unifi/update.py)
- [homeassistant/components/unifiprotect/__init__.py](homeassistant/components/unifiprotect/__init__.py)
- [homeassistant/components/unifiprotect/binary_sensor.py](homeassistant/components/unifiprotect/binary_sensor.py)
- [homeassistant/components/unifiprotect/button.py](homeassistant/components/unifiprotect/button.py)
- [homeassistant/components/unifiprotect/camera.py](homeassistant/components/unifiprotect/camera.py)
- [homeassistant/components/unifiprotect/config_flow.py](homeassistant/components/unifiprotect/config_flow.py)
- [homeassistant/components/unifiprotect/const.py](homeassistant/components/unifiprotect/const.py)
- [homeassistant/components/unifiprotect/data.py](homeassistant/components/unifiprotect/data.py)
- [homeassistant/components/unifiprotect/diagnostics.py](homeassistant/components/unifiprotect/diagnostics.py)
- [homeassistant/components/unifiprotect/entity.py](homeassistant/components/unifiprotect/entity.py)
- [homeassistant/components/unifiprotect/event.py](homeassistant/components/unifiprotect/event.py)
- [homeassistant/components/unifiprotect/icons.json](homeassistant/components/unifiprotect/icons.json)
- [homeassistant/components/unifiprotect/light.py](homeassistant/components/unifiprotect/light.py)
- [homeassistant/components/unifiprotect/manifest.json](homeassistant/components/unifiprotect/manifest.json)
- [homeassistant/components/unifiprotect/media_player.py](homeassistant/components/unifiprotect/media_player.py)
- [homeassistant/components/unifiprotect/media_source.py](homeassistant/components/unifiprotect/media_source.py)
- [homeassistant/components/unifiprotect/migrate.py](homeassistant/components/unifiprotect/migrate.py)
- [homeassistant/components/unifiprotect/number.py](homeassistant/components/unifiprotect/number.py)
- [homeassistant/components/unifiprotect/repairs.py](homeassistant/components/unifiprotect/repairs.py)
- [homeassistant/components/unifiprotect/select.py](homeassistant/components/unifiprotect/select.py)
- [homeassistant/components/unifiprotect/sensor.py](homeassistant/components/unifiprotect/sensor.py)
- [homeassistant/components/unifiprotect/services.py](homeassistant/components/unifiprotect/services.py)
- [homeassistant/components/unifiprotect/services.yaml](homeassistant/components/unifiprotect/services.yaml)
- [homeassistant/components/unifiprotect/strings.json](homeassistant/components/unifiprotect/strings.json)
- [homeassistant/components/unifiprotect/switch.py](homeassistant/components/unifiprotect/switch.py)
- [homeassistant/components/unifiprotect/text.py](homeassistant/components/unifiprotect/text.py)
- [homeassistant/components/unifiprotect/utils.py](homeassistant/components/unifiprotect/utils.py)
- [homeassistant/components/webostv/__init__.py](homeassistant/components/webostv/__init__.py)
- [homeassistant/components/webostv/config_flow.py](homeassistant/components/webostv/config_flow.py)
- [homeassistant/components/webostv/const.py](homeassistant/components/webostv/const.py)
- [homeassistant/components/webostv/coordinator.py](homeassistant/components/webostv/coordinator.py)
- [homeassistant/components/webostv/device_trigger.py](homeassistant/components/webostv/device_trigger.py)
- [homeassistant/components/webostv/diagnostics.py](homeassistant/components/webostv/diagnostics.py)
- [homeassistant/components/webostv/entity.py](homeassistant/components/webostv/entity.py)
- [homeassistant/components/webostv/helpers.py](homeassistant/components/webostv/helpers.py)
- [homeassistant/components/webostv/icons.json](homeassistant/components/webostv/icons.json)
- [homeassistant/components/webostv/manifest.json](homeassistant/components/webostv/manifest.json)
- [homeassistant/components/webostv/media_player.py](homeassistant/components/webostv/media_player.py)
- [homeassistant/components/webostv/notify.py](homeassistant/components/webostv/notify.py)
- [homeassistant/components/webostv/quality_scale.yaml](homeassistant/components/webostv/quality_scale.yaml)
- [homeassistant/components/webostv/strings.json](homeassistant/components/webostv/strings.json)
- [homeassistant/components/webostv/switch.py](homeassistant/components/webostv/switch.py)
- [homeassistant/components/webostv/trigger.py](homeassistant/components/webostv/trigger.py)
- [homeassistant/components/webostv/triggers.yaml](homeassistant/components/webostv/triggers.yaml)
- [homeassistant/components/webostv/triggers/__init__.py](homeassistant/components/webostv/triggers/__init__.py)
- [homeassistant/components/webostv/triggers/turn_on.py](homeassistant/components/webostv/triggers/turn_on.py)
- [tests/components/airgradient/snapshots/test_update.ambr](tests/components/airgradient/snapshots/test_update.ambr)
- [tests/components/application_credentials/test_init.py](tests/components/application_credentials/test_init.py)
- [tests/components/camera/common.py](tests/components/camera/common.py)
- [tests/components/camera/conftest.py](tests/components/camera/conftest.py)
- [tests/components/camera/test_init.py](tests/components/camera/test_init.py)
- [tests/components/camera/test_media_source.py](tests/components/camera/test_media_source.py)
- [tests/components/camera/test_webrtc.py](tests/components/camera/test_webrtc.py)
- [tests/components/cast/conftest.py](tests/components/cast/conftest.py)
- [tests/components/cast/test_config_flow.py](tests/components/cast/test_config_flow.py)
- [tests/components/cast/test_helpers.py](tests/components/cast/test_helpers.py)
- [tests/components/cast/test_home_assistant_cast.py](tests/components/cast/test_home_assistant_cast.py)
- [tests/components/cast/test_media_player.py](tests/components/cast/test_media_player.py)
- [tests/components/device_automation/test_init.py](tests/components/device_automation/test_init.py)
- [tests/components/devolo_home_network/snapshots/test_update.ambr](tests/components/devolo_home_network/snapshots/test_update.ambr)
- [tests/components/fritz/conftest.py](tests/components/fritz/conftest.py)
- [tests/components/fritz/const.py](tests/components/fritz/const.py)
- [tests/components/fritz/snapshots/test_button.ambr](tests/components/fritz/snapshots/test_button.ambr)
- [tests/components/fritz/snapshots/test_diagnostics.ambr](tests/components/fritz/snapshots/test_diagnostics.ambr)
- [tests/components/fritz/snapshots/test_image.ambr](tests/components/fritz/snapshots/test_image.ambr)
- [tests/components/fritz/snapshots/test_sensor.ambr](tests/components/fritz/snapshots/test_sensor.ambr)
- [tests/components/fritz/snapshots/test_switch.ambr](tests/components/fritz/snapshots/test_switch.ambr)
- [tests/components/fritz/snapshots/test_update.ambr](tests/components/fritz/snapshots/test_update.ambr)
- [tests/components/fritz/test_button.py](tests/components/fritz/test_button.py)
- [tests/components/fritz/test_config_flow.py](tests/components/fritz/test_config_flow.py)
- [tests/components/fritz/test_coordinator.py](tests/components/fritz/test_coordinator.py)
- [tests/components/fritz/test_diagnostics.py](tests/components/fritz/test_diagnostics.py)
- [tests/components/fritz/test_image.py](tests/components/fritz/test_image.py)
- [tests/components/fritz/test_init.py](tests/components/fritz/test_init.py)
- [tests/components/fritz/test_sensor.py](tests/components/fritz/test_sensor.py)
- [tests/components/fritz/test_services.py](tests/components/fritz/test_services.py)
- [tests/components/fritz/test_switch.py](tests/components/fritz/test_switch.py)
- [tests/components/fritz/test_update.py](tests/components/fritz/test_update.py)
- [tests/components/homematic/test_init.py](tests/components/homematic/test_init.py)
- [tests/components/iron_os/snapshots/test_update.ambr](tests/components/iron_os/snapshots/test_update.ambr)
- [tests/components/jellyfin/test_media_source.py](tests/components/jellyfin/test_media_source.py)
- [tests/components/media_player/test_async_helpers.py](tests/components/media_player/test_async_helpers.py)
- [tests/components/media_player/test_init.py](tests/components/media_player/test_init.py)
- [tests/components/nest/common.py](tests/components/nest/common.py)
- [tests/components/nest/conftest.py](tests/components/nest/conftest.py)
- [tests/components/nest/snapshots/test_diagnostics.ambr](tests/components/nest/snapshots/test_diagnostics.ambr)
- [tests/components/nest/test_api.py](tests/components/nest/test_api.py)
- [tests/components/nest/test_camera.py](tests/components/nest/test_camera.py)
- [tests/components/nest/test_climate.py](tests/components/nest/test_climate.py)
- [tests/components/nest/test_config_flow.py](tests/components/nest/test_config_flow.py)
- [tests/components/nest/test_device_trigger.py](tests/components/nest/test_device_trigger.py)
- [tests/components/nest/test_diagnostics.py](tests/components/nest/test_diagnostics.py)
- [tests/components/nest/test_event.py](tests/components/nest/test_event.py)
- [tests/components/nest/test_events.py](tests/components/nest/test_events.py)
- [tests/components/nest/test_init.py](tests/components/nest/test_init.py)
- [tests/components/nest/test_media_source.py](tests/components/nest/test_media_source.py)
- [tests/components/nest/test_sensor.py](tests/components/nest/test_sensor.py)
- [tests/components/nextcloud/snapshots/test_update.ambr](tests/components/nextcloud/snapshots/test_update.ambr)
- [tests/components/onvif/__init__.py](tests/components/onvif/__init__.py)
- [tests/components/onvif/snapshots/test_diagnostics.ambr](tests/components/onvif/snapshots/test_diagnostics.ambr)
- [tests/components/onvif/test_button.py](tests/components/onvif/test_button.py)
- [tests/components/onvif/test_config_flow.py](tests/components/onvif/test_config_flow.py)
- [tests/components/onvif/test_diagnostics.py](tests/components/onvif/test_diagnostics.py)
- [tests/components/onvif/test_switch.py](tests/components/onvif/test_switch.py)
- [tests/components/onvif/test_util.py](tests/components/onvif/test_util.py)
- [tests/components/plex/conftest.py](tests/components/plex/conftest.py)
- [tests/components/plex/helpers.py](tests/components/plex/helpers.py)
- [tests/components/plex/mock_classes.py](tests/components/plex/mock_classes.py)
- [tests/components/plex/test_browse_media.py](tests/components/plex/test_browse_media.py)
- [tests/components/plex/test_button.py](tests/components/plex/test_button.py)
- [tests/components/plex/test_config_flow.py](tests/components/plex/test_config_flow.py)
- [tests/components/plex/test_init.py](tests/components/plex/test_init.py)
- [tests/components/plex/test_media_players.py](tests/components/plex/test_media_players.py)
- [tests/components/plex/test_media_search.py](tests/components/plex/test_media_search.py)
- [tests/components/plex/test_playback.py](tests/components/plex/test_playback.py)
- [tests/components/plex/test_sensor.py](tests/components/plex/test_sensor.py)
- [tests/components/plex/test_server.py](tests/components/plex/test_server.py)
- [tests/components/plex/test_services.py](tests/components/plex/test_services.py)
- [tests/components/plex/test_update.py](tests/components/plex/test_update.py)
- [tests/components/reolink/conftest.py](tests/components/reolink/conftest.py)
- [tests/components/reolink/snapshots/test_binary_sensor.ambr](tests/components/reolink/snapshots/test_binary_sensor.ambr)
- [tests/components/reolink/snapshots/test_button.ambr](tests/components/reolink/snapshots/test_button.ambr)
- [tests/components/reolink/snapshots/test_camera.ambr](tests/components/reolink/snapshots/test_camera.ambr)
- [tests/components/reolink/snapshots/test_diagnostics.ambr](tests/components/reolink/snapshots/test_diagnostics.ambr)
- [tests/components/reolink/snapshots/test_light.ambr](tests/components/reolink/snapshots/test_light.ambr)
- [tests/components/reolink/snapshots/test_number.ambr](tests/components/reolink/snapshots/test_number.ambr)
- [tests/components/reolink/snapshots/test_select.ambr](tests/components/reolink/snapshots/test_select.ambr)
- [tests/components/reolink/snapshots/test_sensor.ambr](tests/components/reolink/snapshots/test_sensor.ambr)
- [tests/components/reolink/snapshots/test_siren.ambr](tests/components/reolink/snapshots/test_siren.ambr)
- [tests/components/reolink/snapshots/test_switch.ambr](tests/components/reolink/snapshots/test_switch.ambr)
- [tests/components/reolink/test_binary_sensor.py](tests/components/reolink/test_binary_sensor.py)
- [tests/components/reolink/test_button.py](tests/components/reolink/test_button.py)
- [tests/components/reolink/test_camera.py](tests/components/reolink/test_camera.py)
- [tests/components/reolink/test_config_flow.py](tests/components/reolink/test_config_flow.py)
- [tests/components/reolink/test_diagnostics.py](tests/components/reolink/test_diagnostics.py)
- [tests/components/reolink/test_host.py](tests/components/reolink/test_host.py)
- [tests/components/reolink/test_init.py](tests/components/reolink/test_init.py)
- [tests/components/reolink/test_light.py](tests/components/reolink/test_light.py)
- [tests/components/reolink/test_media_source.py](tests/components/reolink/test_media_source.py)
- [tests/components/reolink/test_number.py](tests/components/reolink/test_number.py)
- [tests/components/reolink/test_select.py](tests/components/reolink/test_select.py)
- [tests/components/reolink/test_sensor.py](tests/components/reolink/test_sensor.py)
- [tests/components/reolink/test_services.py](tests/components/reolink/test_services.py)
- [tests/components/reolink/test_siren.py](tests/components/reolink/test_siren.py)
- [tests/components/reolink/test_switch.py](tests/components/reolink/test_switch.py)
- [tests/components/reolink/test_update.py](tests/components/reolink/test_update.py)
- [tests/components/reolink/test_util.py](tests/components/reolink/test_util.py)
- [tests/components/reolink/test_views.py](tests/components/reolink/test_views.py)
- [tests/components/samsungtv/__init__.py](tests/components/samsungtv/__init__.py)
- [tests/components/samsungtv/conftest.py](tests/components/samsungtv/conftest.py)
- [tests/components/samsungtv/const.py](tests/components/samsungtv/const.py)
- [tests/components/samsungtv/fixtures/device_info_UE43LS003.json](tests/components/samsungtv/fixtures/device_info_UE43LS003.json)
- [tests/components/samsungtv/fixtures/device_info_UE48JU6400.json](tests/components/samsungtv/fixtures/device_info_UE48JU6400.json)
- [tests/components/samsungtv/fixtures/ws_installed_app_event.json](tests/components/samsungtv/fixtures/ws_installed_app_event.json)
- [tests/components/samsungtv/snapshots/test_diagnostics.ambr](tests/components/samsungtv/snapshots/test_diagnostics.ambr)
- [tests/components/samsungtv/snapshots/test_init.ambr](tests/components/samsungtv/snapshots/test_init.ambr)
- [tests/components/samsungtv/test_config_flow.py](tests/components/samsungtv/test_config_flow.py)
- [tests/components/samsungtv/test_device_trigger.py](tests/components/samsungtv/test_device_trigger.py)
- [tests/components/samsungtv/test_diagnostics.py](tests/components/samsungtv/test_diagnostics.py)
- [tests/components/samsungtv/test_init.py](tests/components/samsungtv/test_init.py)
- [tests/components/samsungtv/test_media_player.py](tests/components/samsungtv/test_media_player.py)
- [tests/components/samsungtv/test_remote.py](tests/components/samsungtv/test_remote.py)
- [tests/components/samsungtv/test_trigger.py](tests/components/samsungtv/test_trigger.py)
- [tests/components/sonos/conftest.py](tests/components/sonos/conftest.py)
- [tests/components/sonos/fixtures/music_library_albums.json](tests/components/sonos/fixtures/music_library_albums.json)
- [tests/components/sonos/fixtures/music_library_categories.json](tests/components/sonos/fixtures/music_library_categories.json)
- [tests/components/sonos/fixtures/music_library_tracks.json](tests/components/sonos/fixtures/music_library_tracks.json)
- [tests/components/sonos/fixtures/sonos_favorites.json](tests/components/sonos/fixtures/sonos_favorites.json)
- [tests/components/sonos/fixtures/sonos_queue.json](tests/components/sonos/fixtures/sonos_queue.json)
- [tests/components/sonos/snapshots/test_diagnostics.ambr](tests/components/sonos/snapshots/test_diagnostics.ambr)
- [tests/components/sonos/snapshots/test_media_browser.ambr](tests/components/sonos/snapshots/test_media_browser.ambr)
- [tests/components/sonos/snapshots/test_media_player.ambr](tests/components/sonos/snapshots/test_media_player.ambr)
- [tests/components/sonos/test_button.py](tests/components/sonos/test_button.py)
- [tests/components/sonos/test_config_flow.py](tests/components/sonos/test_config_flow.py)
- [tests/components/sonos/test_diagnostics.py](tests/components/sonos/test_diagnostics.py)
- [tests/components/sonos/test_helpers.py](tests/components/sonos/test_helpers.py)
- [tests/components/sonos/test_init.py](tests/components/sonos/test_init.py)
- [tests/components/sonos/test_media_browser.py](tests/components/sonos/test_media_browser.py)
- [tests/components/sonos/test_media_player.py](tests/components/sonos/test_media_player.py)
- [tests/components/sonos/test_number.py](tests/components/sonos/test_number.py)
- [tests/components/sonos/test_plex_playback.py](tests/components/sonos/test_plex_playback.py)
- [tests/components/sonos/test_repairs.py](tests/components/sonos/test_repairs.py)
- [tests/components/sonos/test_select.py](tests/components/sonos/test_select.py)
- [tests/components/sonos/test_sensor.py](tests/components/sonos/test_sensor.py)
- [tests/components/sonos/test_services.py](tests/components/sonos/test_services.py)
- [tests/components/sonos/test_speaker.py](tests/components/sonos/test_speaker.py)
- [tests/components/sonos/test_switch.py](tests/components/sonos/test_switch.py)
- [tests/components/spotify/conftest.py](tests/components/spotify/conftest.py)
- [tests/components/spotify/snapshots/test_diagnostics.ambr](tests/components/spotify/snapshots/test_diagnostics.ambr)
- [tests/components/spotify/snapshots/test_media_browser.ambr](tests/components/spotify/snapshots/test_media_browser.ambr)
- [tests/components/spotify/snapshots/test_media_player.ambr](tests/components/spotify/snapshots/test_media_player.ambr)
- [tests/components/spotify/test_config_flow.py](tests/components/spotify/test_config_flow.py)
- [tests/components/spotify/test_init.py](tests/components/spotify/test_init.py)
- [tests/components/spotify/test_media_browser.py](tests/components/spotify/test_media_browser.py)
- [tests/components/spotify/test_media_player.py](tests/components/spotify/test_media_player.py)
- [tests/components/squeezebox/__init__.py](tests/components/squeezebox/__init__.py)
- [tests/components/squeezebox/conftest.py](tests/components/squeezebox/conftest.py)
- [tests/components/squeezebox/snapshots/test_init.ambr](tests/components/squeezebox/snapshots/test_init.ambr)
- [tests/components/squeezebox/snapshots/test_media_player.ambr](tests/components/squeezebox/snapshots/test_media_player.ambr)
- [tests/components/squeezebox/snapshots/test_switch.ambr](tests/components/squeezebox/snapshots/test_switch.ambr)
- [tests/components/squeezebox/test_binary_sensor.py](tests/components/squeezebox/test_binary_sensor.py)
- [tests/components/squeezebox/test_button.py](tests/components/squeezebox/test_button.py)
- [tests/components/squeezebox/test_config_flow.py](tests/components/squeezebox/test_config_flow.py)
- [tests/components/squeezebox/test_init.py](tests/components/squeezebox/test_init.py)
- [tests/components/squeezebox/test_media_browser.py](tests/components/squeezebox/test_media_browser.py)
- [tests/components/squeezebox/test_media_player.py](tests/components/squeezebox/test_media_player.py)
- [tests/components/squeezebox/test_sensor.py](tests/components/squeezebox/test_sensor.py)
- [tests/components/squeezebox/test_switch.py](tests/components/squeezebox/test_switch.py)
- [tests/components/squeezebox/test_update.py](tests/components/squeezebox/test_update.py)
- [tests/components/stream/common.py](tests/components/stream/common.py)
- [tests/components/stream/conftest.py](tests/components/stream/conftest.py)
- [tests/components/stream/test_hls.py](tests/components/stream/test_hls.py)
- [tests/components/stream/test_init.py](tests/components/stream/test_init.py)
- [tests/components/stream/test_ll_hls.py](tests/components/stream/test_ll_hls.py)
- [tests/components/stream/test_recorder.py](tests/components/stream/test_recorder.py)
- [tests/components/stream/test_worker.py](tests/components/stream/test_worker.py)
- [tests/components/template/test_update.py](tests/components/template/test_update.py)
- [tests/components/template/test_validators.py](tests/components/template/test_validators.py)
- [tests/components/tessie/snapshots/test_update.ambr](tests/components/tessie/snapshots/test_update.ambr)
- [tests/components/text/test_device_action.py](tests/components/text/test_device_action.py)
- [tests/components/unifi/conftest.py](tests/components/unifi/conftest.py)
- [tests/components/unifi/snapshots/test_button.ambr](tests/components/unifi/snapshots/test_button.ambr)
- [tests/components/unifi/snapshots/test_image.ambr](tests/components/unifi/snapshots/test_image.ambr)
- [tests/components/unifi/snapshots/test_sensor.ambr](tests/components/unifi/snapshots/test_sensor.ambr)
- [tests/components/unifi/snapshots/test_switch.ambr](tests/components/unifi/snapshots/test_switch.ambr)
- [tests/components/unifi/snapshots/test_update.ambr](tests/components/unifi/snapshots/test_update.ambr)
- [tests/components/unifi/test_button.py](tests/components/unifi/test_button.py)
- [tests/components/unifi/test_config_flow.py](tests/components/unifi/test_config_flow.py)
- [tests/components/unifi/test_connection.py](tests/components/unifi/test_connection.py)
- [tests/components/unifi/test_device_tracker.py](tests/components/unifi/test_device_tracker.py)
- [tests/components/unifi/test_hub.py](tests/components/unifi/test_hub.py)
- [tests/components/unifi/test_image.py](tests/components/unifi/test_image.py)
- [tests/components/unifi/test_init.py](tests/components/unifi/test_init.py)
- [tests/components/unifi/test_light.py](tests/components/unifi/test_light.py)
- [tests/components/unifi/test_sensor.py](tests/components/unifi/test_sensor.py)
- [tests/components/unifi/test_services.py](tests/components/unifi/test_services.py)
- [tests/components/unifi/test_switch.py](tests/components/unifi/test_switch.py)
- [tests/components/unifi/test_update.py](tests/components/unifi/test_update.py)
- [tests/components/unifiprotect/conftest.py](tests/components/unifiprotect/conftest.py)
- [tests/components/unifiprotect/fixtures/sample_nvr.json](tests/components/unifiprotect/fixtures/sample_nvr.json)
- [tests/components/unifiprotect/snapshots/test_alarm_hub.ambr](tests/components/unifiprotect/snapshots/test_alarm_hub.ambr)
- [tests/components/unifiprotect/snapshots/test_diagnostics.ambr](tests/components/unifiprotect/snapshots/test_diagnostics.ambr)
- [tests/components/unifiprotect/snapshots/test_init.ambr](tests/components/unifiprotect/snapshots/test_init.ambr)
- [tests/components/unifiprotect/test_alarm_hub.py](tests/components/unifiprotect/test_alarm_hub.py)
- [tests/components/unifiprotect/test_binary_sensor.py](tests/components/unifiprotect/test_binary_sensor.py)
- [tests/components/unifiprotect/test_button.py](tests/components/unifiprotect/test_button.py)
- [tests/components/unifiprotect/test_camera.py](tests/components/unifiprotect/test_camera.py)
- [tests/components/unifiprotect/test_config_flow.py](tests/components/unifiprotect/test_config_flow.py)
- [tests/components/unifiprotect/test_diagnostics.py](tests/components/unifiprotect/test_diagnostics.py)
- [tests/components/unifiprotect/test_event.py](tests/components/unifiprotect/test_event.py)
- [tests/components/unifiprotect/test_init.py](tests/components/unifiprotect/test_init.py)
- [tests/components/unifiprotect/test_light.py](tests/components/unifiprotect/test_light.py)
- [tests/components/unifiprotect/test_media_player.py](tests/components/unifiprotect/test_media_player.py)
- [tests/components/unifiprotect/test_media_source.py](tests/components/unifiprotect/test_media_source.py)
- [tests/components/unifiprotect/test_migrate.py](tests/components/unifiprotect/test_migrate.py)
- [tests/components/unifiprotect/test_number.py](tests/components/unifiprotect/test_number.py)
- [tests/components/unifiprotect/test_repairs.py](tests/components/unifiprotect/test_repairs.py)
- [tests/components/unifiprotect/test_select.py](tests/components/unifiprotect/test_select.py)
- [tests/components/unifiprotect/test_sensor.py](tests/components/unifiprotect/test_sensor.py)
- [tests/components/unifiprotect/test_services.py](tests/components/unifiprotect/test_services.py)
- [tests/components/unifiprotect/test_switch.py](tests/components/unifiprotect/test_switch.py)
- [tests/components/unifiprotect/test_text.py](tests/components/unifiprotect/test_text.py)
- [tests/components/unifiprotect/utils.py](tests/components/unifiprotect/utils.py)
- [tests/components/webostv/__init__.py](tests/components/webostv/__init__.py)
- [tests/components/webostv/conftest.py](tests/components/webostv/conftest.py)
- [tests/components/webostv/const.py](tests/components/webostv/const.py)
- [tests/components/webostv/snapshots/test_diagnostics.ambr](tests/components/webostv/snapshots/test_diagnostics.ambr)
- [tests/components/webostv/snapshots/test_media_player.ambr](tests/components/webostv/snapshots/test_media_player.ambr)
- [tests/components/webostv/test_config_flow.py](tests/components/webostv/test_config_flow.py)
- [tests/components/webostv/test_device_trigger.py](tests/components/webostv/test_device_trigger.py)
- [tests/components/webostv/test_diagnostics.py](tests/components/webostv/test_diagnostics.py)
- [tests/components/webostv/test_init.py](tests/components/webostv/test_init.py)
- [tests/components/webostv/test_media_player.py](tests/components/webostv/test_media_player.py)
- [tests/components/webostv/test_notify.py](tests/components/webostv/test_notify.py)
- [tests/components/webostv/test_switch.py](tests/components/webostv/test_switch.py)
- [tests/components/webostv/test_trigger.py](tests/components/webostv/test_trigger.py)
- [tests/components/zeroconf/conftest.py](tests/components/zeroconf/conftest.py)
- [tests/components/zeroconf/test_usage.py](tests/components/zeroconf/test_usage.py)

</details>



This page details common integration patterns for camera/streaming devices, media players, and network devices within Home Assistant. It covers examples like Reolink, UniFi Protect, ONVIF, and Nest for cameras; Sonos, Cast, Plex, Spotify, Squeezebox, and SamsungTV/WebOS for media players; and UniFi Network and Fritz!Box for network devices. Key concepts such as `media_source`, `browse_media`, proxy views, and push-event handling are explored.

## Camera Integrations

Camera integrations in Home Assistant typically involve streaming video feeds, handling motion detection events, and providing controls for camera-specific features like privacy modes or PTZ (Pan-Tilt-Zoom).

### Reolink

The Reolink integration (`homeassistant/components/reolink/` [homeassistant/components/reolink/manifest.json:1-29]()) focuses on local push notifications and direct API communication with Reolink cameras and NVRs.

#### Integration Setup and Host Management

The `async_setup_entry` function [homeassistant/components/reolink/__init__.py:87-89]() initializes a `ReolinkHost` object which encapsulates the communication with the Reolink device. This host object manages the API connection, handles authentication, and sets up event subscriptions.

The `ReolinkHost` class uses the `reolink_aio` library to interact with the camera. It supports both HTTP(s) API and Baichuan (TCP) connections. Authentication errors like `CredentialsInvalidError` or `PasswordIncompatible` are caught during setup and raised as `ConfigEntryAuthFailed` [homeassistant/components/reolink/__init__.py:95-101]() or `ConfigEntryNotReady` [homeassistant/components/reolink/__init__.py:102-108]().

```mermaid
graph TD
    A["HomeAssistant Core"] --> B["ReolinkConfigEntry"];
    B -- "Calls async_setup_entry" --> C["ReolinkHost.__init__()"];
    C -- "Initializes ReolinkHost" --> D["reolink_aio.api"];
    D -- "Authenticates" --> E{"Auth Result"};
    E -- "Success" --> F["ReolinkHost ready"];
    E -- "Failure (CredentialsInvalidError)" --> G["ConfigEntryAuthFailed"];
    F -- "Spawns" --> H["ReolinkDeviceCoordinator"];
    F -- "Spawns" --> I["ReolinkFirmwareCoordinator"];
```
**Diagram: Reolink Integration Setup Flow**

Sources:
- `homeassistant/components/reolink/__init__.py`
- `homeassistant/components/reolink/manifest.json`
- `homeassistant/components/reolink/strings.json`

#### Event Handling and Push Notifications

Reolink cameras can send push events for motion detection, person detection, etc. The integration leverages webhooks for this purpose.

The `ReolinkHost` registers webhooks with Home Assistant and subscribes to events from the Reolink device. When an event occurs, the camera sends a notification to the registered webhook URL. Home Assistant then processes this webhook request, and the `ReolinkHost` dispatches internal events to update relevant entities.

The `ReolinkDeviceCoordinator` and `ReolinkFirmwareCoordinator` [homeassistant/components/reolink/__init__.py:48]() are responsible for periodically updating device state and checking firmware updates [homeassistant/components/reolink/__init__.py:75]().

Sources:
- `homeassistant/components/reolink/__init__.py`
- `homeassistant/components/reolink/manifest.json`
- `homeassistant/components/reolink/strings.json`

### UniFi Protect

The UniFi Protect integration (`homeassistant/components/unifiprotect/` [homeassistant/components/unifiprotect/manifest.json:1-18]()) integrates with Ubiquiti UniFi Protect systems, providing camera feeds, motion events, and control over various camera settings. It uses a `local_push` IoT class [homeassistant/components/unifiprotect/manifest.json:14](), indicating it relies on local push notifications for real-time updates.

#### Data Flow and Entity Management

The integration uses a `UniFiProtectHub` to manage the connection to the UniFi Protect controller. Entities like binary sensors for motion detection and sensors for various metrics are created based on the devices discovered by the hub.

Sources:
- `homeassistant/components/unifiprotect/manifest.json`

### ONVIF and Nest/Stream

The ONVIF integration provides a standardized way to interact with IP cameras that support the ONVIF protocol. Nest integrations (such as Google Nest) coordinate camera feeds through the `stream` component. The core camera module (`homeassistant/components/camera/__init__.py` [homeassistant/components/camera/__init__.py:1-32]()) provides helper functions like `async_get_image` [homeassistant/components/camera/__init__.py:218-230]() and `async_request_stream` [homeassistant/components/camera/__init__.py:170-174]() to manage frame grabs and RTSP-to-WebRTC streaming translations.

```mermaid
graph TD
    A["CameraEntity"] --> B["async_get_stream_image()"];
    B -- "If use_stream_for_stills" --> C["Stream Worker"];
    B -- "Else" --> D["async_camera_image()"];
    C --> E["Image Object"];
    D --> E;
    E --> F["TurboJPEGSingleton / scale_jpeg_camera_image()"];
```
**Diagram: Camera Image Retrieval Flow**

Sources:
- `homeassistant/components/camera/__init__.py`
- `homeassistant/components/nest/manifest.json`

---

## Media Player Integrations

Media player integrations allow Home Assistant to control various audio and video playback devices. They expose a standardized `media_player` entity with features like play, pause, volume control, media browsing, and source selection.

### Sonos

The Sonos integration (`homeassistant/components/sonos/` [homeassistant/components/sonos/manifest.json:1-26]()) provides comprehensive control over Sonos speakers, including grouping, media playback, and browsing. It uses `ssdp` and `zeroconf` for discovery.

#### `SonosSpeaker` and `SonosMediaPlayerEntity`

The core of the Sonos integration is the `SonosSpeaker` class [homeassistant/components/sonos/speaker.py:96-118](), which represents a physical Sonos device. It manages the `soco` library instance, handles subscriptions to Sonos events, and maintains the speaker's state.

The `SonosMediaPlayerEntity` class [homeassistant/components/sonos/media_player.py:115-145]() is the Home Assistant entity that exposes the Sonos speaker's functionality. It inherits from `MediaPlayerEntity` and interacts with the `SonosSpeaker` to perform actions and retrieve state.

```mermaid
graph TD
    A["SonosSpeaker"] -- "Wraps" --> B["SoCo Instance"];
    B -- "Communicates via UPnP/WS" --> C["Physical Sonos Hardware"];
    A -- "Feeds State" --> D["SonosMediaPlayerEntity"];
    D -- "Inherits" --> E["MediaPlayerEntity"];
    E -- "Exposes to" --> F["Home Assistant Frontend"];
```
**Diagram: Sonos Speaker and Media Player Entity Relationship**

Sources:
- `homeassistant/components/sonos/manifest.json`
- `homeassistant/components/sonos/speaker.py`
- `homeassistant/components/sonos/media_player.py`

#### Media Browsing and Playback

The Sonos integration implements `MediaPlayerEntityFeature.BROWSE_MEDIA` [homeassistant/components/sonos/media_player.py:120](), allowing users to browse media libraries directly from Home Assistant. It integrates with `media_source` [homeassistant/components/sonos/media_player.py:23]() to resolve and stream local or remote content items.

Sources:
- `homeassistant/components/sonos/media_player.py`

### Cast (Chromecast)

The Cast integration (`homeassistant/components/cast/` [homeassistant/components/cast/manifest.json]() target) allows Home Assistant to control Chromecast devices using `pychromecast`.

#### `CastDevice` and `CastMediaPlayerEntity`

The `CastDevice` class [homeassistant/components/cast/media_player.py:168-174]() wraps the `pychromecast.Chromecast` object and manages socket reconnection, status listening, and multizone management. The `_async_create_cast_device` function [homeassistant/components/cast/media_player.py:109-136]() instantiates either a `DynamicCastGroup` or a `CastMediaPlayerEntity`.

Sources:
- `homeassistant/components/cast/media_player.py`

### Plex, Spotify, Squeezebox, SamsungTV/WebOS

These integrations implement the `MediaPlayerEntity` interface with platform-specific client wrappers:
*   **Plex**: Uses `plexapi` inside `PlexServer` and `PlexMediaPlayer`.
*   **Spotify**: Uses OAuth2 authentication and the Web API for streaming control.
*   **Squeezebox**: Interfaces with Logitech Media Server via `squeezebox` library protocols.
*   **SamsungTV/WebOS**: Communicates via secure WebSocket channels or UPnP control points.

Sources:
- `homeassistant/components/plex/manifest.json`
- `homeassistant/components/spotify/media_player.py`
- `homeassistant/components/squeezebox/media_player.py`
- `homeassistant/components/samsungtv/media_player.py`
- `homeassistant/components/webostv/media_player.py`

---

## Network Device Integrations

Network device integrations provide information about network status, connected devices, and control over networking infrastructure.

### UniFi Network

The UniFi Network integration (`homeassistant/components/unifi/` [homeassistant/components/unifi/manifest.json:1-18]()) integrates with Ubiquiti UniFi Network controllers to track clients and devices, exposing telemetry sensors and switches via the `aiounifi` library [homeassistant/components/unifi/manifest.json:17]().

#### Sensors and Tracking

The integration sets up bandwidth sensors, uptime monitors, and device trackers. For instance, `async_bandwidth_sensor_allowed_fn` [homeassistant/components/unifi/sensor.py:97-109]() and client telemetry calculation functions [homeassistant/components/unifi/sensor.py:127-140]() filter and normalize high-frequency metrics received from the UniFi controller before publishing states to the Home Assistant state machine.

Sources:
- `homeassistant/components/unifi/manifest.json`
- `homeassistant/components/unifi/sensor.py`

### Fritz!Box

The Fritz!Box integration (`homeassistant/components/fritz/` [homeassistant/components/fritz/coordinator.py]()) uses the `fritzconnection` library within a dedicated update coordinator to query AVM Fritz!Box routers for network data, guest Wi-Fi settings, and call logs.

Sources:
- `homeassistant/components/fritz/coordinator.py`
- `homeassistant/components/fritz/sensor.py`
- `homeassistant/components/fritz/switch.py`

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.strict-typing](.strict-typing)
- [CODEOWNERS](CODEOWNERS)
- [homeassistant/bootstrap.py](homeassistant/bootstrap.py)
- [homeassistant/brands/google.json](homeassistant/brands/google.json)
- [homeassistant/components/bluetooth/manifest.json](homeassistant/components/bluetooth/manifest.json)
- [homeassistant/components/config/area_registry.py](homeassistant/components/config/area_registry.py)
- [homeassistant/components/config/category_registry.py](homeassistant/components/config/category_registry.py)
- [homeassistant/components/config/config_entries.py](homeassistant/components/config/config_entries.py)
- [homeassistant/components/config/device_registry.py](homeassistant/components/config/device_registry.py)
- [homeassistant/components/config/entity_registry.py](homeassistant/components/config/entity_registry.py)
- [homeassistant/components/config/floor_registry.py](homeassistant/components/config/floor_registry.py)
- [homeassistant/components/config/label_registry.py](homeassistant/components/config/label_registry.py)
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
- [homeassistant/components/private_ble_device/manifest.json](homeassistant/components/private_ble_device/manifest.json)
- [homeassistant/components/update/manifest.json](homeassistant/components/update/manifest.json)
- [homeassistant/config.py](homeassistant/config.py)
- [homeassistant/config_entries.py](homeassistant/config_entries.py)
- [homeassistant/core.py](homeassistant/core.py)
- [homeassistant/data_entry_flow.py](homeassistant/data_entry_flow.py)
- [homeassistant/generated/bluetooth.py](homeassistant/generated/bluetooth.py)
- [homeassistant/generated/config_flows.py](homeassistant/generated/config_flows.py)
- [homeassistant/generated/integrations.json](homeassistant/generated/integrations.json)
- [homeassistant/generated/zeroconf.py](homeassistant/generated/zeroconf.py)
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
- [homeassistant/package_constraints.txt](homeassistant/package_constraints.txt)
- [homeassistant/setup.py](homeassistant/setup.py)
- [homeassistant/util/frozen_dataclass_compat.py](homeassistant/util/frozen_dataclass_compat.py)
- [mypy.ini](mypy.ini)
- [packages/pylint-home-assistant/pylint_home_assistant/generated/mdi_icons.py](packages/pylint-home-assistant/pylint_home_assistant/generated/mdi_icons.py)
- [requirements_all.txt](requirements_all.txt)
- [script/hassfest/manifest.py](script/hassfest/manifest.py)
- [script/hassfest/mypy_config.py](script/hassfest/mypy_config.py)
- [script/hassfest/quality_scale.py](script/hassfest/quality_scale.py)
- [tests/components/config/test_area_registry.py](tests/components/config/test_area_registry.py)
- [tests/components/config/test_category_registry.py](tests/components/config/test_category_registry.py)
- [tests/components/config/test_config_entries.py](tests/components/config/test_config_entries.py)
- [tests/components/config/test_device_registry.py](tests/components/config/test_device_registry.py)
- [tests/components/config/test_entity_registry.py](tests/components/config/test_entity_registry.py)
- [tests/components/config/test_floor_registry.py](tests/components/config/test_floor_registry.py)
- [tests/components/config/test_label_registry.py](tests/components/config/test_label_registry.py)
- [tests/components/led_ble/test_config_flow.py](tests/components/led_ble/test_config_flow.py)
- [tests/components/led_ble/test_init.py](tests/components/led_ble/test_init.py)
- [tests/components/map_tiles/__init__.py](tests/components/map_tiles/__init__.py)
- [tests/components/map_tiles/test_cache.py](tests/components/map_tiles/test_cache.py)
- [tests/components/map_tiles/test_init.py](tests/components/map_tiles/test_init.py)
- [tests/components/network/snapshots/test_init.ambr](tests/components/network/snapshots/test_init.ambr)
- [tests/components/solarman/conftest.py](tests/components/solarman/conftest.py)
- [tests/components/solarman/fixtures/gl_meter/config.json](tests/components/solarman/fixtures/gl_meter/config.json)
- [tests/components/solarman/fixtures/gl_meter/data.json](tests/components/solarman/fixtures/gl_meter/data.json)
- [tests/components/update/__init__.py](tests/components/update/__init__.py)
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
- [tests/snapshots/test_bootstrap.ambr](tests/snapshots/test_bootstrap.ambr)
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



This page defines codebase-specific terms, architectural jargon, abbreviations, and domain concepts that an onboarding engineer needs to navigate the Home Assistant Core codebase. Each term includes relevant code pointers and file paths to assist developers in exploring implementation details.

## Core Architectural Terms

### Component & Integration
While often used interchangeably in discussions, within the codebase a **Component** is a module located under `homeassistant/components/` that provides system or integration functionality. An **Integration** is a specific type of component that connects Home Assistant to external devices, services, or software platforms.
*   **Manifest**: Every integration must provide a `manifest.json` file defining its metadata, dependencies, and external Python requirements [homeassistant/components/frontend/manifest.json:1-26]().
*   **Domain**: A unique slug string (e.g., `light`, `hue`, `mqtt`) that identifies the integration across the registry and event systems.

**Sources:** [homeassistant/loader.py:1-50](), [homeassistant/components/frontend/manifest.json:1-26]()

### Config Entry
A `ConfigEntry` instance represents a specific configuration instance of an integration configured by a user (e.g., a specific Philips Hue Bridge or local MQTT broker). Entries are managed by `homeassistant.config_entries.ConfigEntries` and persisted in `core.config_entries` [homeassistant/config_entries.py:138-141]().
*   **Config Flow**: The interactive user interface wizard class (`ConfigFlow`) that guides setup and creates a `ConfigEntry` [homeassistant/config_entries.py:136-136](). Available flows are tracked in `homeassistant.generated.config_flows` [homeassistant/generated/config_flows.py:6-27]().
*   **Data Entry Flow**: The underlying multi-step wizard engine provided by `homeassistant.data_entry_flow` [homeassistant/data_entry_flow.py:1-30]().

**Sources:** [homeassistant/config_entries.py:136-141](), [homeassistant/generated/config_flows.py:6-27](), [homeassistant/data_entry_flow.py:1-30]()

### Entity
The foundational base class representing a stateful object in Home Assistant (e.g., a light switch, temperature sensor, media player) [homeassistant/helpers/entity.py:1-100]().
*   **Entity Platform**: A specialized submodule (e.g., `light`, `sensor`) that bridges platform domains and handles platform-specific service calls [homeassistant/helpers/entity_platform.py:1-50]().
*   **Entity Component**: The high-level coordinator managing multiple platforms under a unified domain.

**Sources:** [homeassistant/helpers/entity.py:1-100](), [homeassistant/helpers/entity_platform.py:1-50](), [homeassistant/const.py:35-35]()

### DataUpdateCoordinator
A helper class designed to centralize data fetching for an integration, allowing multiple entities to share a single polling interval or push update listener rather than each entity polling independently.

**Sources:** [homeassistant/helpers/update_coordinator.py:1-50]()

---

## Code-to-Entity Mapping

The following diagram illustrates how natural language concepts map to specific Python classes and files within the codebase.

### Architecture Mapping: Concept to Code
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        A["'ASmartLight'"]
        B["'ConnectingToHue'"]
        C["'AutomatingTheLight'"]
    end

    subgraph "CodeEntitySpace"
        A1["homeassistant.helpers.entity.Entity"]
        A2["homeassistant.core.State"]
        B1["homeassistant.config_entries.ConfigEntry"]
        B2["homeassistant.config_entries.ConfigFlow"]
        C1["homeassistant.components.automation.AutomationEntity"]
        C2["homeassistant.core.EventBus"]
    end

    A --- A1
    A1 --- A2
    B --- B2
    B2 --- B1
    C --- C1
    C1 --- C2

    style A1 stroke-width:2px
    style B1 stroke-width:2px
    style C1 stroke-width:2px
```
**Sources:** [homeassistant/core.py:115-200](), [homeassistant/config_entries.py:1-50](), [homeassistant/helpers/entity.py:1-100]()

---

## HA-Specific Patterns & Tooling

### Hassfest
A comprehensive static analysis and validation suite (`script/hassfest/`) that checks integration manifests, documentation pointers, translation completeness, codeowners, and generated core mapping files like `requirements_all.txt` and `mypy.ini` [CODEOWNERS:1-1](), [mypy.ini:1-10]().

**Sources:** [CODEOWNERS:1-1](), [mypy.ini:1-10](), [script/hassfest/quality_scale.py:1-15]()

### Quality Scale
An integration maturity tier system (Bronze, Silver, Gold, Platinum) evaluating code standards, feature completeness, test coverage, and documentation [script/hassfest/quality_scale.py:24-95]().

**Sources:** [script/hassfest/quality_scale.py:24-95]()

### IoT Class
A metadata classification defined in `homeassistant/generated/integrations.json` indicating how an integration communicates with devices (e.g., `local_push`, `local_polling`, `cloud_push`, `cloud_polling`) [homeassistant/generated/integrations.json:24-25]().

**Sources:** [homeassistant/generated/integrations.json:1-30]()

---

## Protocol & Domain Concepts

### ZCL (Zigbee Cluster Library)
The application-layer protocol used by Zigbee devices (and the ZHA integration) to define clusters, attributes, and commands for device control.

**Sources:** [homeassistant/components/zha/manifest.json:1-25]()

### EUI64
Extended Unique Identifier (64-bit), commonly used in Zigbee and IEEE 802.15.4 networking as a globally unique hardware MAC address for devices.

**Sources:** [homeassistant/components/zha/manifest.json:1-25]()

### Command Class
The standardized command protocol used across Z-Wave and Z-Wave JS networks to control device capabilities (e.g., Binary Switch, Multilevel Sensor).

**Sources:** [homeassistant/generated/integrations.json:1-50]()

### SmartStart
A provisioning feature in Z-Wave and other IoT protocols that allows out-of-band device inclusion via QR code scanning prior to power-up.

**Sources:** [homeassistant/generated/integrations.json:1-50]()

### CoIoT & Baichuan
Proprietary or specialized communication protocols used by certain device ecosystems (such as Shelly Gen1 CoAP/CoIoT and various camera/hub integrations) for local data exchange.

**Sources:** [homeassistant/generated/integrations.json:1-50]()

---

## System Data Flow

The diagram below describes the lifecycle of a discovery event, from a network signal to a configured integration.

### Discovery Data Flow
```mermaid
sequenceDiagram
    participant Net as "Network(mDNS/SSDP)"
    participant ZC as "homeassistant.components.zeroconf"
    participant CE as "homeassistant.config_entries.ConfigEntries"
    participant CF as "ConfigFlow"
    participant H as "HomeAssistant"

    Net->>ZC: "BroadcastPacket"
    ZC->>CE: "async_discover"
    CE->>CF: "async_step_discovery"
    CF->>H: "async_create_entry"
    H->>CE: "ConfigEntryCreated"
```
**Sources:** [homeassistant/generated/zeroconf.py:1-50](), [homeassistant/config_entries.py:108-201](), [homeassistant/loader.py:79-100]()

---

## Common Abbreviations

*   **HA**: Home Assistant.
*   **HASS**: Historical name for the Home Assistant daemon process, reflected in the `hass` variable instance of `HomeAssistant` [homeassistant/core.py:1-50]().
*   **STT / TTS**: Speech-to-Text and Text-to-Speech processing pipelines.
*   **ZHA**: Zigbee Home Automation integration domain [homeassistant/components/zha/manifest.json:1-25]().

**Sources:** [homeassistant/core.py:1-50](), [homeassistant/components/zha/manifest.json:1-25]()