<!-- source: DeepWiki mcp.deepwiki.com · repo Haehnchen/crypto-trading-bot · page 2 Installation and Configuration · fetched 2026-11-12 -->

# Installation and Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [conf.json.dist](conf.json.dist)
- [instance.js.dist](instance.js.dist)
- [package-lock.json](package-lock.json)
- [package.json](package.json)
- [test/deploy.test.js](test/deploy.test.js)

</details>



This page guides you through the process of installing and configuring the crypto-trading-bot. It covers the prerequisites, installation methods, and detailed configuration of exchanges, trading pairs, and strategies. For information about the core architecture and how different components interact, see [Core Architecture](#3).

## Prerequisites

Before installing the crypto-trading-bot, ensure your system meets the following requirements:

- Node.js 20.0 or higher (as specified in [package.json:61-63]())
- SQLite3 database
- Git (for cloning the repository)

Additionally, the bot relies on several technical indicator libraries:
- technicalindicators
- tulind (tulipindicators)
- TA-Lib

Sources: [package.json:42-53]()

## Installation Process

### Standard Installation

The installation process follows several steps as outlined in the diagram below:

```mermaid
flowchart TD
    A["Prerequisites Check"] --> B["Install Build Tools (if using tulind)"]
    B --> C["Install Node Packages"]
    C --> D["Create Configuration Files"]
    D --> E["Setup SQLite Database"]
    E --> F["Start Bot"]

    style A stroke-width:2px
    style F stroke-width:2px
```

#### 1. Optional Preinstall

The tulip library (used for technical indicators) sometimes has compilation issues:

```bash
sudo apt-get install build-essential
```

#### 2. Install Packages

```bash
npm install --production
npm run postinstall
```

The `postinstall` script runs the patch-package tool, which applies patches to dependencies.

#### 3. Create Configuration Files

```bash
cp instance.js.dist instance.js
cp conf.json.dist conf.json
```

#### 4. Create SQLite Database

```bash
sqlite3 bot.db < bot.sql
```

#### 5. Start the Bot

```bash
npm start
```

This command executes `node index.js trade` as defined in [package.json:87]().

Sources: [README.md:51-96](), [package.json:87-92]()

### Docker Installation

For containerized deployment:

```bash
cp instance.js.dist instance.js && cp conf.json.dist conf.json && sqlite3 bot.db < bot.sql
docker-compose build
docker-compose up -d
```

This will provide a running bot accessible via http://127.0.0.1:8080

Sources: [README.md:97-107]()

## Configuration System

The crypto-trading-bot uses two primary configuration files:

```mermaid
graph TD
    subgraph "Configuration System"
        conf["conf.json
        Global Settings:
        - Exchange credentials
        - Notification settings
        - Webserver configuration
        - Logging options"]
        
        instance["instance.js
        Trading Configuration:
        - Trading pairs
        - Strategy selection
        - Capital allocation
        - Risk management rules"]
    end
    
    subgraph "Trading System"
        bot["Crypto Trading Bot"]
    end
    
    subgraph "Storage"
        db[(SQLite Database
        bot.db)]
    end
    
    conf --> bot
    instance --> bot
    bot --> db
```

Sources: [conf.json.dist](), [instance.js.dist]()

### Exchange Configuration (conf.json)

The `conf.json` file contains API credentials for all supported exchanges, notification settings, and webserver configuration.

Here's a simplified example:

```json
{
    "exchanges": {
        "binance": {
            "key": "YOUR_API_KEY",
            "secret": "YOUR_API_SECRET"
        },
        "bitmex": {
            "key": "YOUR_API_KEY",
            "secret": "YOUR_API_SECRET"
        }
    },
    "webserver": {
        "ip": "0.0.0.0",
        "port": 8080,
        "username": "admin",
        "password": "secure_password"
    }
}
```

#### Supported Exchanges

| Exchange | Type | Credentials Required | Special Parameters |
|----------|------|---------------------|-------------------|
| Binance | Spot | `key`, `secret` | - |
| Binance Margin | Margin | `key`, `secret` | - |
| Binance Futures | Futures | `key`, `secret` | - |
| BitMEX | Futures | `key`, `secret` | - |
| Bitfinex | Margin | `key`, `secret` | - |
| Coinbase Pro | Spot | `key`, `secret`, `passphrase` | Requires additional passphrase |
| Bybit | Futures | `key`, `secret` | - |

Sources: [conf.json.dist:2-40](), [README.md:21-33]()

### Trading Configuration (instance.js)

The `instance.js` file defines which trading pairs to monitor or trade, along with strategies and risk management settings.

Basic example of a trading pair configuration:

```javascript
c.symbols.push({
    'symbol': 'BTCUSDT',
    'periods': ['1m', '15m', '1h'],
    'exchange': 'binance',
    'state': 'watch',
    'strategies': [
        {
            'strategy': 'cci',
            'options': {
                'period': '15m'
            }
        }
    ]
})
```

Sources: [instance.js.dist:226-254]()

## Trading Pair Configuration

Each trading pair is configured with several options:

```mermaid
graph TD
    subgraph "Trading Pair Configuration"
        symbol["Symbol (e.g., BTCUSDT)"]
        exchange["Exchange (e.g., binance)"]
        periods["Time Periods to Track
        (e.g., 1m, 15m, 1h)"]
        state["State (watch or trade)"]
        
        capital["Capital Management
        - Fixed amount
        - Currency amount
        - Balance percentage"]
        
        strategies["Trading Strategies
        - Strategy selection
        - Strategy options
        - Execution intervals"]
        
        watchdogs["Risk Management
        - Stop loss
        - Take profit
        - Trailing stop"]
        
        extra["Exchange-Specific Settings
        - Leverage
        - Order sync interval"]
    end
    
    symbol --> pair
    exchange --> pair
    periods --> pair
    state --> pair
    capital --> pair
    strategies --> pair
    watchdogs --> pair
    extra --> pair
    
    subgraph "Trading System"
        pair["Trading Pair Instance"]
    end
```

### Capital Allocation

There are three ways to allocate capital for trading:

```javascript
c.symbols.push({
    // ... other settings
    'trade': {
        'capital': 0.015,  // Trade with 0.015 BTC
        // OR
        'currency_capital': 50,  // Trade with 50 EUR/USD
        // OR
        'balance_percent': 75,  // Use 75% of available balance (Bitfinex only)
    }
})
```

Sources: [instance.js.dist:149-151](), [README.md:285-299]()

### Strategy Configuration

Trading strategies define when to enter or exit positions:

```javascript
c.symbols.push({
    // ... other settings
    'strategies': [
        {
            'strategy': 'cci',
            'options': {
                'period': '15m'
            }
        },
        {
            'strategy': 'macd',
            'options': {
                'period': '1h'
            }
        }
    ]
})
```

For live trading, strategies must be specified inside the `trade` section:

```javascript
c.symbols.push({
    // ... other settings
    'trade': {
        'currency_capital': 10,
        'strategies': [
            {
                'strategy': 'dip_catcher',
                'interval': '15m',
                'options': {
                    'period': '15m'
                }
            }
        ]
    }
})
```

Sources: [instance.js.dist:163-178](), [README.md:301-322]()

### Tick Intervals

You can specify custom execution intervals for each strategy:

```javascript
'strategies': [
    {
        'strategy': 'cci',
        'interval': '15m'  // Run every 15 minutes
    },
    {
        'strategy': 'macd',
        'interval': '60m'  // Run every hour
    }
]
```

Supported units are "m" (minutes) and "s" (seconds).

Sources: [README.md:258-280]()

### Risk Management (Watchdogs)

Watchdogs provide risk management features to protect your capital:

```javascript
'watchdogs': [
    {
        'name': 'stoploss',
        'percent': 3,  // Stop loss at 3% below entry
    },
    {
        'name': 'risk_reward_ratio',
        'target_percent': 6,  // Take profit at 6% above entry
        'stop_percent': 3,  // Stop loss at 3% below entry
    }
]
```

Available watchdogs:

| Watchdog | Purpose | Parameters |
|----------|---------|------------|
| `stoploss` | Creates standard stop-loss order | `percent`: % below entry |
| `risk_reward_ratio` | Creates take-profit and stop-loss | `target_percent`: % above entry<br>`stop_percent`: % below entry |
| `stoploss_watch` | For exchanges without stop-loss orders | `stop`: % below entry |
| `trailing_stop` | Moving stop-loss that follows price | `target_percent`: Activation %<br>`stop_percent`: Trail distance % |

Sources: [instance.js.dist:194-199](), [README.md:227-254]()

### Exchange-Specific Settings

Some exchanges require additional configuration:

```javascript
'extra': {
    'bitmex_leverage': 5,  // Set BitMEX leverage to 5x
    'bitmex_rest_order_sync': 45000  // Order sync interval in ms
}
```

```javascript
'extra': {
    'bybit_leverage': 5  // Set Bybit leverage to 5x
}
```

Sources: [instance.js.dist:145-148](), [README.md:365-384]()

## Webserver Configuration

The bot includes a web interface accessible by default at http://127.0.0.1:8080

### Basic Settings

Configure the webserver in `conf.json`:

```json
"webserver": {
    "ip": "0.0.0.0",  // Listen on all interfaces
    "port": 8080,
    "username": "admin",  // Basic auth username
    "password": "secure_password"  // Basic auth password
}
```

Sources: [conf.json.dist:66-71](), [README.md:153-169]()

### Security for Public Servers

For public servers, it's recommended to use HTTPS with a reverse proxy like Nginx and restrict the webserver to localhost:

```json
"webserver": {
    "ip": "127.0.0.1",  // Only listen on localhost
    "port": 8080
}
```

Sample Nginx configuration:

```
server {
    server_name YOUR_HOST;

    location / {
        proxy_pass http://127.0.0.1:8080;
    }

    listen 443 ssl;
    ssl_certificate /path/to/cert.pem;
    ssl_certificate_key /path/to/key.pem;
}
```

Sources: [README.md:153-180]()

## Notification Configuration

### Slack

Configure Slack notifications in `conf.json`:

```json
"notify": {
    "slack": {
        "webhook": "https://hooks.slack.com/services/YOUR/WEBHOOK/URL",
        "name": "crypto-bot",
        "icon_emoji": ":ghost:"
    }
}
```

### Email

Configure email notifications:

```json
"notify": {
    "mail": {
        "to": "recipient@example.com",
        "username": "sender@example.com",
        "password": "your_password",
        "server": "smtp.example.com",
        "port": 465
    }
}
```

### Telegram

Set up Telegram notifications:

```json
"notify": {
    "telegram": {
        "chat_id": "-1001118554477",
        "token": "your_bot_token"
    }
}
```

You can also configure Telegram for logging:

```json
"log": {
    "telegram": {
        "chatId": "-1001118554477",
        "token": "your_bot_token",
        "level": "info"
    }
}
```

For detailed instructions on setting up Telegram:
1. Create a bot via BotFather and get the token
2. Create a group and add the bot as administrator
3. Get the chat ID (invite @RawDataBot to your group)

Sources: [conf.json.dist:41-65](), [README.md:109-140]()

## Dashboard Configuration

The dashboard views can be customized in `conf.json`:

```json
"dashboard": {
    "periods": ["15m", "1h"]
}
```

You can also configure custom desks (trading views):

```json
"desks": [
    {
        "name": "Top 10",
        "grid": 4,
        "intervals": [15, 60, 1440],
        "height": 400,
        "pairs": [
            {"symbol": "bitmex:XBTUSD"},
            {"symbol": "binance:ETHUSDT"}
            // More pairs...
        ]
    }
]
```

Sources: [conf.json.dist:84-161]()

## Full Configuration Example

The full example configurations can be found in:
- [conf.json.dist]() - Template for main configuration
- [instance.js.dist]() - Template for trading pairs and strategies
- [instance.js.dist_trade]() (mentioned in README) - Example with live trading

Sources: [README.md:333-362]()

---

