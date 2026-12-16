<!-- source: DeepWiki mcp.deepwiki.com · repo chrisleekr/binance-trading-bot · page 5 Configuration System · fetched 2026-11-12 -->

# Configuration System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [app/cronjob/trailingTrade/step/__tests__/get-indicators.test.js](app/cronjob/trailingTrade/step/__tests__/get-indicators.test.js)
- [app/cronjob/trailingTrade/step/get-indicators.js](app/cronjob/trailingTrade/step/get-indicators.js)
- [app/cronjob/trailingTradeHelper/__tests__/configuration.test.js](app/cronjob/trailingTradeHelper/__tests__/configuration.test.js)
- [app/cronjob/trailingTradeHelper/configuration.js](app/cronjob/trailingTradeHelper/configuration.js)
- [app/frontend/websocket/handlers/__tests__/setting-update.test.js](app/frontend/websocket/handlers/__tests__/setting-update.test.js)
- [app/frontend/websocket/handlers/setting-update.js](app/frontend/websocket/handlers/setting-update.js)
- [config/custom-environment-variables.json](config/custom-environment-variables.json)
- [config/default.json](config/default.json)
- [public/js/CoinWrapperSetting.js](public/js/CoinWrapperSetting.js)
- [public/js/Header.js](public/js/Header.js)
- [public/js/SettingIcon.js](public/js/SettingIcon.js)
- [public/js/SymbolSettingIcon.js](public/js/SymbolSettingIcon.js)

</details>



## Introduction

The Configuration System is the central component that manages all settings and parameters for the Binance Trading Bot. It provides a hierarchical structure for storing and retrieving settings that control the bot's trading behaviors, risk management, and integration with external services. This page explains the architecture, components, and management of the configuration system.

For information about specific trading strategies and how they use these configurations, see [Trading Strategies](#4).

Sources: [config/default.json:1-176](), [CHANGELOG.md:1-350]()

## Configuration Architecture

The configuration system in Binance Trading Bot follows a layered approach that allows for both global settings and symbol-specific customizations. This hierarchical design ensures flexibility while maintaining a coherent set of defaults.

```mermaid
flowchart TD
    subgraph "Configuration Hierarchy"
        default["Default Configuration\n(config/default.json)"] --> |"Base settings"| global["Global Configuration\n(MongoDB)"]
        global --> |"Override per symbol"| symbol["Symbol Configuration\n(MongoDB)"]
        env["Environment Variables\n(custom-environment-variables.json)"] -.-> |"Override"| global
    end
    
    subgraph "Storage Layer"
        global <--> mongo[(MongoDB)]
        symbol <--> mongo
        
        mongo --> |"Cache for faster access"| redis[(Redis Cache)]
        
        subgraph "Cache Keys"
            rk1["trailing-trade-configurations:*"]
            rk2["trailing-trade-symbols:*-symbol-info"]
        end
    end
    
    subgraph "Usage"
        ts["Trading System"] --> |"Reads"| redis
        ui["Web UI"] --> |"Reads/Updates"| mongo
        ui -.-> |"Invalidates"| redis
    end
```

The configuration is stored in multiple layers:

1. **Default Configuration**: Defined in `config/default.json`, providing baseline settings
2. **Global Configuration**: Stored in MongoDB as a document with key "configuration" in the "trailing-trade-common" collection
3. **Symbol-specific Configuration**: Stored in MongoDB with keys like "[SYMBOL]-configuration" in the "trailing-trade-symbols" collection
4. **Environment Variables**: Can override configuration values via mappings in `custom-environment-variables.json`

Sources: [app/cronjob/trailingTradeHelper/configuration.js:1-150](), [config/default.json:1-176](), [config/custom-environment-variables.json:1-336]()

## Configuration Components

The configuration system manages several key components that control different aspects of the trading bot:

```mermaid
flowchart TD
    config["Configuration System"] --> candles["Candle Settings"]
    config --> buy["Buy Configuration"]
    config --> sell["Sell Configuration"]
    config --> botOptions["Bot Options"]
    config --> system["System Settings"]
    
    candles --> cInterval["Interval (1m, 3m, 5m, etc.)"]
    candles --> cLimit["Limit (Number of candles)"]
    
    buy --> bEnabled["Trading Enabled"]
    buy --> gridTradeBuy["Grid Trade Settings"]
    buy --> lastBuyPriceRemoveThreshold["Last Buy Price Removal Threshold"]
    buy --> athRestriction["ATH Restriction Settings"]
    
    gridTradeBuy --> triggerPercentageBuy["Trigger Percentage"]
    gridTradeBuy --> stopPercentageBuy["Stop Percentage"]
    gridTradeBuy --> limitPercentageBuy["Limit Percentage"]
    gridTradeBuy --> minPurchaseAmount["Min Purchase Amount"]
    gridTradeBuy --> maxPurchaseAmount["Max Purchase Amount"]
    
    sell --> sEnabled["Trading Enabled"]
    sell --> gridTradeSell["Grid Trade Settings"]
    sell --> stopLoss["Stop Loss Settings"]
    sell --> conservativeMode["Conservative Mode"]
    
    gridTradeSell --> triggerPercentageSell["Trigger Percentage"]
    gridTradeSell --> stopPercentageSell["Stop Percentage"]
    gridTradeSell --> limitPercentageSell["Limit Percentage"]
    gridTradeSell --> quantityPercentage["Quantity Percentage"]
    
    stopLoss --> slEnabled["Enabled"]
    stopLoss --> maxLossPercentage["Max Loss Percentage"]
    stopLoss --> disableBuyMinutes["Disable Buy Minutes"]
    stopLoss --> orderType["Order Type"]
    
    conservativeMode --> cmEnabled["Enabled"]
    conservativeMode --> factor["Factor"]
    
    botOptions --> autoTriggerBuy["Auto Trigger Buy"]
    botOptions --> orderLimit["Order Limit"]
    botOptions --> tradingViews["TradingView Settings"]
    botOptions --> logs["Log Settings"]
    
    tradingViews --> tvInterval["Interval"]
    tradingViews --> buyConditions["Buy Conditions"]
    tradingViews --> sellConditions["Sell Conditions"]
    
    system --> temporaryDisableAction["Temporary Disable Action"]
    system --> checkManualOrderPeriod["Check Manual Order Period"]
    system --> refreshAccountInfoPeriod["Refresh Account Info Period"]
```

### Key Configuration Settings

| Configuration Category | Description | Key Settings |
|------------------------|-------------|--------------|
| Candles | Controls the time period and number of candles used for analysis | `interval`, `limit` |
| Buy | Controls when and how to place buy orders | `enabled`, `gridTrade`, `lastBuyPriceRemoveThreshold`, `athRestriction` |
| Sell | Controls when and how to place sell orders | `enabled`, `gridTrade`, `stopLoss`, `conservativeMode` |
| Bot Options | General bot behavior settings | `autoTriggerBuy`, `orderLimit`, `tradingViews`, `logs` |
| System | System-level behavior settings | `temporaryDisableActionAfterConfirmingOrder`, `checkManualOrderPeriod`, `refreshAccountInfoPeriod` |

Sources: [config/default.json:58-166](), [app/cronjob/trailingTrade/step/get-indicators.js:1-100]()

## Configuration Storage and Retrieval

The configuration system uses MongoDB for persistent storage and Redis for caching to improve performance. Here's how the system manages configuration data:

```mermaid
sequenceDiagram
    participant Client as "Web UI/API"
    participant Handler as "WebSocket Handler"
    participant ConfigService as "Configuration Service"
    participant Cache as "Redis Cache"
    participant DB as "MongoDB"
    
    Client->>Handler: sendWebSocket('setting-update', config)
    Handler->>ConfigService: saveGlobalConfiguration(config)
    ConfigService->>DB: Find existing configuration
    DB-->>ConfigService: Return configuration
    ConfigService->>DB: upsertOne(newConfiguration)
    ConfigService->>Cache: hdelall('trailing-trade-configurations:*')
    ConfigService->>Handler: Return result
    Handler->>Client: Send confirmation
    
    Note over ConfigService,DB: When reading configuration
    Client->>Handler: Request configuration
    Handler->>ConfigService: getGlobalConfiguration()
    ConfigService->>Cache: Check cache
    alt Cache hit
        Cache-->>ConfigService: Return cached config
    else Cache miss
        ConfigService->>DB: Find configuration
        DB-->>ConfigService: Return configuration
        ConfigService->>Cache: Cache configuration
    end
    ConfigService-->>Handler: Return configuration
    Handler-->>Client: Send configuration
```

### Key Configuration Functions

The configuration system provides several key functions for managing configurations:

1. **Global Configuration**
   - `getGlobalConfiguration`: Retrieves the global configuration, merging with defaults
   - `saveGlobalConfiguration`: Saves the global configuration and invalidates caches

2. **Symbol-specific Configuration**
   - `getSymbolConfiguration`: Retrieves configuration for a specific symbol
   - `saveSymbolConfiguration`: Saves configuration for a specific symbol

3. **Grid Trade Configuration**
   - `getSymbolGridTrade`: Retrieves grid trade settings for a symbol
   - `saveSymbolGridTrade`: Saves grid trade settings for a symbol
   - `archiveSymbolGridTrade`: Archives completed grid trades

Sources: [app/cronjob/trailingTradeHelper/configuration.js:100-530](), [app/frontend/websocket/handlers/setting-update.js:1-94]()

## Configuration Interface

The bot provides a user-friendly interface for modifying configurations through the web UI. There are separate interfaces for global and symbol-specific settings:

### Global Settings

The global settings interface allows configuration of parameters that apply to all trading symbols unless overridden by symbol-specific configurations.

```mermaid
flowchart TD
    settingIcon["SettingIcon Component"] --> modal["Settings Modal"]
    
    modal --> symbolsSection["Symbols Section\n(Select trading pairs)"]
    modal --> candlesSection["Candles Section\n(Configure intervals)"]
    modal --> buySection["Buy Configuration Section"]
    modal --> sellSection["Sell Configuration Section"]
    modal --> botOptionsSection["Bot Options Section"]
    
    buySection --> buyGridTradeSection["Grid Trade Settings"]
    buySection --> lastBuyPriceSection["Last Buy Price Removal"]
    buySection --> athSection["ATH Restriction Settings"]
    
    sellSection --> sellGridTradeSection["Grid Trade Settings"]
    sellSection --> stopLossSection["Stop Loss Settings"]
    sellSection --> conservativeModeSection["Conservative Mode"]
    
    botOptionsSection --> autoTriggerSection["Auto Trigger Buy Settings"]
    botOptionsSection --> orderLimitSection["Order Limit Settings"]
    botOptionsSection --> tradingViewSection["TradingView Settings"]
    
    modal --> saveButton["Save Configuration"]
    saveButton --> handleFormSubmit["Handle Form Submit"]
    handleFormSubmit --> sendWebSocket["Send WebSocket\n'setting-update'"]
```

### Symbol-Specific Settings

Symbol-specific settings allow overriding global configurations for individual trading pairs.

```mermaid
flowchart TD
    symbolSettingIcon["SymbolSettingIcon Component"] --> modal["Symbol Settings Modal"]
    
    modal --> symbolInfo["Symbol Information\n(Display current symbol)"]
    modal --> candlesSection["Candles Section"]
    modal --> buySection["Buy Configuration Section"]
    modal --> sellSection["Sell Configuration Section"]
    modal --> botOptionsSection["Bot Options Section"]
    
    modal --> handleFormSubmit["Handle Form Submit"]
    handleFormSubmit --> sendWebSocket["Send WebSocket\n'symbol-setting-update'"]
```

The configuration UI provides visual indicators to show whether a symbol is using the global configuration or has customized settings.

Sources: [public/js/SettingIcon.js:1-500](), [public/js/SymbolSettingIcon.js:1-500](), [public/js/CoinWrapperSetting.js:1-500]()

## Configuration Environment Variables

The bot supports configuration through environment variables, which is useful for deployment in different environments. The mapping between environment variables and configuration settings is defined in `custom-environment-variables.json`.

Example environment variable structure:

```
BINANCE_MODE=live
BINANCE_LIVE_API_KEY=your_api_key
BINANCE_LIVE_SECRET_KEY=your_secret_key
BINANCE_JOBS_TRAILING_TRADE_SYMBOLS=["BTCUSDT","ETHUSDT"]
BINANCE_JOBS_TRAILING_TRADE_CANDLES_INTERVAL=1h
```

Sources: [config/custom-environment-variables.json:1-336]()

## Integration with Trading System

The configuration system is tightly integrated with the trading system. Configuration values control all aspects of the trading behavior including:

1. **Trading Decisions**: The buy and sell trigger conditions are determined by configuration
2. **Grid Trading**: The grid trade levels and parameters are configured through the configuration system
3. **Risk Management**: Stop loss, ATH restrictions, and other risk parameters are defined in configuration
4. **TradingView Integration**: Parameters for TradingView indicator usage are configured

When configurations change, related caches are invalidated, and affected subsystems are notified to reset or reload as needed.

Sources: [app/cronjob/trailingTrade/step/get-indicators.js:150-527](), [app/cronjob/trailingTradeHelper/configuration.js:540-740]()

## Configuration Backup and Restore

The system supports backup and restore functionality for configurations, allowing users to save their configurations and restore them later or transfer them to another instance.

This feature was added in version 0.0.91, as noted in the changelog:

> Added backup/restore functions - [#501](https://github.com/chrisleekr/binance-trading-bot/pull/501)

Sources: [CHANGELOG.md:78-79]()

## Demo Mode Restrictions

When the bot is running in demo mode, configuration changes through the UI are disabled to maintain a consistent demonstration environment:

```javascript
// From setting-update.js
if (config.get('demoMode')) {
  PubSub.publish('frontend-notification', {
    type: 'warning',
    title: `You cannot update settings in the demo mode.`
  });
  return;
}
```

Sources: [app/frontend/websocket/handlers/setting-update.js:33-41]()

## Conclusion

The Configuration System is the backbone of the Binance Trading Bot, providing a flexible and powerful way to control all aspects of trading behavior. It supports both global and symbol-specific settings, with persistent storage in MongoDB and cache acceleration through Redis. The web UI provides an intuitive interface for managing these configurations without having to modify files directly.

Understanding how to effectively configure the bot is essential for successful trading, as the configuration directly determines the trading strategies, risk management, and overall behavior of the bot.

---

