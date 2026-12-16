<!-- source: DeepWiki mcp.deepwiki.com · repo CryptoSignal/Crypto-Signal · page 2 Configuration System · fetched 2026-11-12 -->

# Configuration System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [app/conf.py](app/conf.py)
- [app/defaults.yml](app/defaults.yml)
- [app/notification.py](app/notification.py)
- [docs/config.md](docs/config.md)

</details>



The CryptoSignal Configuration System is responsible for loading, parsing, and managing application settings. It provides a flexible mechanism for users to customize all aspects of CryptoSignal's operation - from exchange connections and technical indicators to notification services. This page documents the configuration architecture and how it interacts with other system components.

For guidance on specific configuration values and options, see [Configuration File Structure](#2.1).

## Overview

The Configuration System is the foundation of CryptoSignal's operation. It loads sensible defaults while allowing users to override any setting according to their needs. The system supports a layered configuration approach where default values can be progressively overridden by user-specified values.

```mermaid
flowchart TD
    A["defaults.yml"] --> C["Configuration Class"]
    B["config.yml"] -->|"Overrides"| C
    D["CCXT Library"] -->|"Exchange List"| C
    
    C --> E["Settings Object"]
    C --> F["Exchanges Object"]
    C --> G["Notifiers Object"]
    C --> H["Indicators Object"]
    C --> I["Informants Object"]
    C --> J["Crossovers Object"]
    
    subgraph "User Input"
        B
    end
    
    subgraph "System Defaults"
        A
        D
    end
    
    subgraph "Runtime Configuration"
        E
        F
        G
        H
        I
        J
    end
```

Sources: [app/conf.py:9-62](), [app/defaults.yml:1-178]()

## Configuration Loading Process

The Configuration System follows a specific loading sequence to ensure default values are properly merged with user-defined values:

1. First, it loads the system defaults from the `defaults.yml` file
2. Next, it checks for and loads user settings from `config.yml` if it exists
3. For each configuration section, it merges the user settings on top of the defaults
4. Finally, it populates the exchanges dict with all available exchanges from the CCXT library

```mermaid
sequenceDiagram
    participant U as User
    participant App as Application
    participant Config as Configuration Class
    participant Defaults as defaults.yml
    participant UserConfig as config.yml
    participant CCXT as CCXT Library
    
    U->>App: Start application
    App->>Config: Initialize Configuration
    Config->>Defaults: Load default configuration
    Defaults-->>Config: Return defaults
    
    Config->>UserConfig: Check if exists
    alt config.yml exists
        UserConfig-->>Config: Return user configuration
        Config->>Config: Merge user config with defaults
    else
        Config->>Config: Use defaults only
    end
    
    Config->>CCXT: Get available exchanges
    CCXT-->>Config: Return exchange list
    Config->>Config: Add all exchanges to configuration
    
    Config-->>App: Return complete configuration
    App->>U: Ready for operation
```

Sources: [app/conf.py:13-62]()

## Configuration Structure

The Configuration System organizes settings into six main sections, each serving a specific purpose:

| Section | Description | Default Location |
|---------|-------------|------------------|
| settings | General application settings including log level, update intervals, and market pairs | [defaults.yml:5-10]() |
| exchanges | Exchange-specific settings including API keys and enabled status | [defaults.yml:12]() |
| notifiers | Configuration for notification services like Slack, Discord, Telegram | [defaults.yml:14-59]() |
| indicators | Technical indicators that generate trading signals | [defaults.yml:62-131]() |
| informants | Informational indicators that provide market data | [defaults.yml:132-163]() |
| crossovers | Configuration for crossover analysis between indicators | [defaults.yml:165-177]() |

Sources: [app/conf.py:26-62](), [app/defaults.yml:1-178]()

## Configuration Class Implementation

The central piece of the Configuration System is the `Configuration` class, which handles loading and merging configuration from different sources:

```mermaid
classDiagram
    class Configuration {
        +settings
        +exchanges
        +notifiers
        +indicators
        +informants
        +crossovers
        +__init__()
    }
    
    class Settings {
        +log_mode
        +log_level
        +output_mode
        +update_interval
        +market_pairs
    }
    
    class Exchanges {
        +exchange_name
        +enabled
        +...other_exchange_settings
    }
    
    class Notifiers {
        +twilio
        +slack
        +discord
        +gmail
        +telegram
        +webhook
        +stdout
    }
    
    class Indicators {
        +momentum
        +rsi
        +macd
        +stoch_rsi
        +...other_indicators
    }
    
    class Informants {
        +sma
        +ema
        +vwap
        +bollinger_bands
        +...other_informants
    }
    
    class Crossovers {
        +std_crossover
        +...other_crossovers
    }
    
    Configuration --> Settings
    Configuration --> Exchanges
    Configuration --> Notifiers
    Configuration --> Indicators
    Configuration --> Informants
    Configuration --> Crossovers
```

Sources: [app/conf.py:9-62]()

## Integration with Other Systems

The Configuration System interacts with many other components of CryptoSignal:

### Notifier System Integration

The Configuration System provides the notification settings to the Notifier system, which uses them to determine:

1. Which notification channels are enabled
2. How to authenticate with each notification service
3. How to format messages using templates
4. When to send notifications based on alert frequency settings

The Notifier initializes its clients based on the configuration values:

```mermaid
flowchart TD
    A["Configuration"] -->|"notifiers section"| B["Notifier Class"]
    
    B -->|"validate config"| C["Configure Notification Clients"]
    
    C --> D["Twilio Client"]
    C --> E["Slack Client"] 
    C --> F["Discord Client"]
    C --> G["Gmail Client"]
    C --> H["Telegram Client"]
    C --> I["Webhook Client"]
    C --> J["Stdout Client"]
    
    B -->|"notify_all"| K["Send Notifications"]
    
    K --> L["Format Messages with Templates"]
    L -->|"configured templates"| M["Send to Enabled Channels"]
```

Sources: [app/notification.py:16-339]()

### Exchange Integration

The Configuration System automatically adds all exchanges supported by the CCXT library to the exchange configuration, with a disabled state by default. Users can then enable specific exchanges in their `config.yml`.

```mermaid
flowchart TD
    A["Configuration"] -->|"exchanges section"| B["Exchange Interface"]
    B -->|"get_exchange_markets"| C["CCXT Library"]
    C --> D["Exchange API"]
    
    subgraph "Per Exchange"
        E["Binance"]
        F["Bittrex"]
        G["Coinbase"]
        H["...other exchanges"]
    end
    
    D --> E
    D --> F
    D --> G
    D --> H
```

Sources: [app/conf.py:51-62]()

## Best Practices

For effective use of the Configuration System:

1. **Never modify defaults.yml**: Create a separate `config.yml` file outside the app directory to override defaults
2. **Layered Configuration**: Only specify the settings you want to override in your `config.yml`
3. **Check Documentation**: Refer to [Configuration File Structure](#2.1) for detailed explanations of all configuration options
4. **Use Templates**: Customize notification templates to provide relevant information for your trading strategy

## Configuration Files

### defaults.yml

This file contains all the default configuration values and serves as a template. It should never be edited directly.

Key sections include:
- General settings (update interval, logging)
- Default indicator settings and thresholds
- Notification service templates

### config.yml

This is the user-created configuration file that overrides any defaults. The file follows the same structure as `defaults.yml` but only needs to include the values you wish to change.

This file is intentionally excluded from the Git repository (listed in `.gitignore`) to allow users to maintain their private configurations.

Sources: [.gitignore:1-7](), [app/defaults.yml:1-178]()

## Example Configuration Flow

When a user starts CryptoSignal:

1. The application instantiates the `Configuration` class
2. The class loads `defaults.yml` to establish baseline settings
3. If `config.yml` exists, it is loaded and its values override the defaults
4. The configuration is organized into distinct sections in memory
5. Other components like the Behaviour System and Notifier receive their relevant configuration sections
6. The application operates based on the merged configuration

Sources: [app/conf.py:13-62]()

---

