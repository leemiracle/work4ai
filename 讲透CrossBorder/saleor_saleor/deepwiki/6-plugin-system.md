<!-- source: DeepWiki mcp.deepwiki.com · repo saleor/saleor · page 6 Plugin System · fetched 2026-11-17 -->

# Plugin System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [saleor/app/installation_utils.py](saleor/app/installation_utils.py)
- [saleor/app/manifest_validations.py](saleor/app/manifest_validations.py)
- [saleor/app/models.py](saleor/app/models.py)
- [saleor/app/tests/test_installation_utils.py](saleor/app/tests/test_installation_utils.py)
- [saleor/app/tests/test_validators.py](saleor/app/tests/test_validators.py)
- [saleor/app/types.py](saleor/app/types.py)
- [saleor/app/validators.py](saleor/app/validators.py)
- [saleor/graphql/account/enums.py](saleor/graphql/account/enums.py)
- [saleor/graphql/account/tests/queries/test_address_validation_rules.py](saleor/graphql/account/tests/queries/test_address_validation_rules.py)
- [saleor/graphql/app/enums.py](saleor/graphql/app/enums.py)
- [saleor/graphql/app/filters.py](saleor/graphql/app/filters.py)
- [saleor/graphql/app/tests/mutations/test_app_fetch_manifest.py](saleor/graphql/app/tests/mutations/test_app_fetch_manifest.py)
- [saleor/graphql/app/tests/queries/test_app_extension.py](saleor/graphql/app/tests/queries/test_app_extension.py)
- [saleor/graphql/app/tests/queries/test_app_extensions.py](saleor/graphql/app/tests/queries/test_app_extensions.py)
- [saleor/graphql/app/types.py](saleor/graphql/app/types.py)
- [saleor/graphql/webhook/enums.py](saleor/graphql/webhook/enums.py)
- [saleor/graphql/webhook/subscription_types.py](saleor/graphql/webhook/subscription_types.py)
- [saleor/plugins/base_plugin.py](saleor/plugins/base_plugin.py)
- [saleor/plugins/manager.py](saleor/plugins/manager.py)
- [saleor/plugins/webhook/plugin.py](saleor/plugins/webhook/plugin.py)
- [saleor/webhook/event_types.py](saleor/webhook/event_types.py)

</details>



The Saleor Plugin System provides a modular architecture for extending Saleor's functionality. It enables customization and integration with third-party services such as payment gateways, tax providers, shipping methods, and notification systems without modifying the core codebase. This page describes the plugin architecture, plugin manager, and the mechanism for extending functionality.

For information about the Webhook System specifically, which is implemented as a plugin, see [Webhook System](#6.1).
For details on App extensions and external integrations, see [App Extensions](#6.2).
For built-in implementations like taxes and email notifications, see [Tax and Email Plugins](#6.3).

## Plugin Architecture Overview

The plugin system is built around two core components:

1. `BasePlugin`: An abstract class that defines the interface for all plugins [saleor/plugins/base_plugin.py:100-106]().
2. `PluginsManager`: A manager class that loads, initializes, and orchestrates the execution of plugins [saleor/plugins/manager.py:89-90]().

## Plugin System Architecture

```mermaid
classDiagram
    class PluginsManager {
        +plugins_per_channel: dict[str, list[BasePlugin]]
        +global_plugins: list[BasePlugin]
        +all_plugins: list[BasePlugin]
        +loaded_channels: set[str]
        +loaded_global: bool
        +__init__(plugins, requestor_getter, allow_replica)
        +_load_plugin(PluginClass, db_configs_map, channel)
        +_ensure_channel_plugins_loaded(channel_slug, channel)
        +get_plugins(channel_slug, active_only, plugin_ids)
        +__run_method_on_plugins(method_name, default_value, channel_slug, plugin_ids)
        +__run_method_on_single_plugin(plugin, method_name, previous_value)
    }
    
    class BasePlugin {
        +PLUGIN_NAME: str
        +PLUGIN_ID: str
        +PLUGIN_DESCRIPTION: str
        +CONFIG_STRUCTURE: dict
        +CONFIGURATION_PER_CHANNEL: bool
        +DEFAULT_CONFIGURATION: list
        +DEFAULT_ACTIVE: bool
        +configuration: PluginConfigurationType
        +active: bool
        +channel: Channel
        +db_config: PluginConfiguration
        +allow_replica: bool
        +__init__(configuration, active, channel, requestor_getter, db_config, allow_replica)
        +check_plugin_id(plugin_id): bool
    }
    
    class WebhookPlugin {
        +PLUGIN_ID: "mirumee.webhooks"
        +PLUGIN_NAME: "Webhooks"
        +DEFAULT_ACTIVE: True
        +trigger_webhooks_async(payload, event_type, webhooks, data, requestor)
        +order_created(order, previous_value, webhooks)
    }
    
    class PluginConfiguration {
        +identifier: str
        +name: str
        +active: bool
        +channel: Channel
        +configuration: JSONField
    }
    
    BasePlugin <|-- WebhookPlugin : extends
    PluginsManager --> BasePlugin : manages
    PluginsManager --> PluginConfiguration : loads_config
    BasePlugin --> PluginConfiguration : configured_by
```

Sources: [saleor/plugins/manager.py:89-151](), [saleor/plugins/base_plugin.py:100-148](), [saleor/plugins/webhook/plugin.py:158-163](), [saleor/plugins/models.py:34]()

## Plugin Manager

The `PluginsManager` is the central piece of the plugin system, responsible for:

1. Loading plugins based on configuration defined in `settings.PLUGINS` [saleor/plugins/manager.py:133-157]().
2. Managing plugin lifecycle, including channel-specific loading [saleor/plugins/manager.py:151-180]().
3. Delegating method calls to plugins using a sequential execution chain [saleor/plugins/manager.py:212-232]().
4. Handling plugin responses and passing them as `previous_value` to the next plugin in the queue [saleor/plugins/base_plugin.py:103-106]().

### Plugin Manager Lifecycle and Execution

```mermaid
sequenceDiagram
    participant App as "Saleor Application"
    participant Manager as "PluginsManager"
    participant DB as "PluginConfiguration (DB)"
    participant Plugin1 as "Plugin Instance 1"
    participant Plugin2 as "Plugin Instance 2"
    
    App->>Manager: __init__(plugins, requestor_getter, allow_replica)
    Manager->>Manager: Initialize empty collections (global_plugins, plugins_per_channel)
    
    App->>Manager: calculate_checkout_total(checkout_info, lines, address)
    Manager->>Manager: _ensure_channel_plugins_loaded(channel_slug)
    
    alt Channel not loaded
        Manager->>DB: _get_db_plugin_configs(channel)
        DB-->>Manager: Plugin configurations
        loop For each plugin path
            Manager->>Manager: import_string(plugin_path)
            Manager->>Manager: _load_plugin(PluginClass, db_configs_map, channel)
            Manager->>Plugin1: __init__(configuration, active, channel, ...)
        end
    end
    
    Manager->>Manager: __run_method_on_plugins("calculate_checkout_total", default_value, ...)
    
    Manager->>Plugin1: __run_method_on_single_plugin(plugin1, "calculate_checkout_total", default_value, ...)
    Plugin1-->>Manager: modified_value_1
    
    Manager->>Plugin2: __run_method_on_single_plugin(plugin2, "calculate_checkout_total", modified_value_1, ...)
    Plugin2-->>Manager: final_value
    
    Manager-->>App: final_value
```

Sources: [saleor/plugins/manager.py:131-150](), [saleor/plugins/manager.py:151-200](), [saleor/plugins/manager.py:212-256](), [saleor/plugins/manager.py:104-129]()

## Types of Plugins

Saleor supports two main categories of plugins:

### Channel-specific vs. Global Plugins

- **Channel-specific plugins**: Configuration applies only to specific channels. Defined by setting `CONFIGURATION_PER_CHANNEL = True` in the plugin class [saleor/plugins/base_plugin.py:113]().
- **Global plugins**: Configuration applies across all channels, such as the `WebhookPlugin`. Defined by setting `CONFIGURATION_PER_CHANNEL = False` [saleor/plugins/webhook/plugin.py:162]().

### Channel-Aware Plugin Management

```mermaid
flowchart TD
    subgraph PluginsManager["PluginsManager"]
        direction TB
        global_plugins["global_plugins: list[BasePlugin]"]
        plugins_per_channel["plugins_per_channel: dict[str, list[BasePlugin]]"]
        all_plugins["all_plugins: list[BasePlugin]"]
    end

    subgraph GlobalScope["Global Plugins (CONFIGURATION_PER_CHANNEL=False)"]
        direction TB
        WebhookPlugin["WebhookPlugin"]
    end

    subgraph ChannelScope["Channel-Specific Plugins (CONFIGURATION_PER_CHANNEL=True)"]
        direction TB
        subgraph USD["Channel: USD"]
            AvataxUSD["AvataxPlugin (USD config)"]
        end
        subgraph EUR["Channel: EUR"]
            AvataxEUR["AvataxPlugin (EUR config)"]
        end
    end

    global_plugins --> GlobalScope
    plugins_per_channel --> ChannelScope
    WebhookPlugin --> all_plugins
    AvataxUSD --> all_plugins
    AvataxEUR --> all_plugins
```

Sources: [saleor/plugins/manager.py:92-94](), [saleor/plugins/manager.py:151-200](), [saleor/plugins/base_plugin.py:113](), [saleor/plugins/webhook/plugin.py:162]()

## Plugin Configuration

Plugins are configured through a standardized format using `CONFIG_STRUCTURE` and `DEFAULT_CONFIGURATION` [saleor/plugins/base_plugin.py:111-114]().

### Configuration Structure

| Attribute | Purpose |
|-----------|---------|
| `DEFAULT_CONFIGURATION` | Default configuration values as a list of dictionaries [saleor/plugins/base_plugin.py:114](). |
| `CONFIG_STRUCTURE` | Field definitions with types (e.g., `STRING`, `SECRET`, `BOOLEAN`) and metadata [saleor/plugins/base_plugin.py:73-89](). |
| `CONFIGURATION_PER_CHANNEL` | Boolean flag determining if the plugin can have different settings per channel [saleor/plugins/base_plugin.py:113](). |

The `_load_plugin` method merges these defaults with database-stored values from the `PluginConfiguration` model [saleor/plugins/manager.py:104-129]().

Sources: [saleor/plugins/base_plugin.py:73-91](), [saleor/plugins/base_plugin.py:111-114](), [saleor/plugins/manager.py:104-129](), [saleor/plugins/models.py:34]()

## Plugin Lifecycle

The plugin system follows a specific lifecycle managed by `PluginsManager`:

1. **Registration**: Defined in `settings.PLUGINS`.
2. **Loading**: `PluginsManager` imports the plugin string and initializes the class [saleor/plugins/manager.py:159-161]().
3. **Initialization**: The plugin is instantiated with its configuration and assigned to a channel if applicable [saleor/plugins/manager.py:122-129]().
4. **Execution**: Methods are called via `__run_method_on_plugins` which chains calls across all active plugins [saleor/plugins/manager.py:212-232]().
5. **Cleanup**: The `__del__` method clears references to plugin instances to allow garbage collection [saleor/plugins/manager.py:143-150]().

Sources: [saleor/plugins/manager.py:131-142](), [saleor/plugins/manager.py:104-129](), [saleor/plugins/manager.py:212-232](), [saleor/plugins/manager.py:143-150]()

## Key Extension Points

`BasePlugin` defines numerous hooks that plugins can override to inject logic:

### Calculation Hooks
- `calculate_checkout_total`, `calculate_checkout_subtotal`, `calculate_checkout_shipping` [saleor/plugins/base_plugin.py:347-380]().
- `calculate_order_total`, `calculate_order_shipping` [saleor/plugins/base_plugin.py:408-443]().

### Event Hooks
- `order_created`, `order_confirmed`, `order_fully_paid` [saleor/plugins/base_plugin.py:700-750]().
- `customer_created`, `product_created`, `product_updated` [saleor/plugins/base_plugin.py:800-850]().

### Authentication & Payment Hooks
- `authenticate_user`, `external_obtain_access_tokens` [saleor/plugins/base_plugin.py:1000-1050]().
- `authorize_payment`, `capture_payment`, `process_payment` [saleor/plugins/base_plugin.py:1100-1150]().

Sources: [saleor/plugins/base_plugin.py:347-1150](), [saleor/plugins/manager.py:258-368](), [saleor/webhook/event_types.py:23-197]()

## Webhook Plugin

The `WebhookPlugin` is a specialized global plugin that handles asynchronous event notifications and synchronous requests (e.g., for taxes or shipping) by delegating to external services via HTTP [saleor/plugins/webhook/plugin.py:158-163]().

- **Async Events**: Uses `trigger_webhooks_async` to send payloads to external apps [saleor/plugins/webhook/plugin.py:196-204]().
- **Sync Events**: Uses `trigger_webhook_sync_promise` for real-time integrations like payment processing or tax calculation [saleor/plugins/webhook/plugin.py:109-113]().

For details on the event types and payload generation, see [Webhook System](#6.1).

Sources: [saleor/plugins/webhook/plugin.py:158-204](), [saleor/webhook/transport/asynchronous/transport.py:90-96](), [saleor/webhook/transport/synchronous/transport.py:109-113]()

---

