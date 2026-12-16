<!-- source: DeepWiki mcp.deepwiki.com · repo CryptoSignal/Crypto-Signal · page 1 Overview · fetched 2026-11-12 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [app/app.py](app/app.py)

</details>



## Purpose and Scope

This document provides a comprehensive overview of CryptoSignal, a command-line tool designed for automated cryptocurrency technical analysis. It introduces the system's architecture, key components, and core functionality. The overview serves as an entry point to understanding CryptoSignal's capabilities and how its various subsystems interact.

For detailed installation instructions, see [Installation & Setup](#1.1).
For an in-depth look at system architecture, see [System Architecture](#1.2).

## What is CryptoSignal?

CryptoSignal is an open-source tool that automates cryptocurrency technical analysis across multiple exchanges. It monitors market data, calculates various technical indicators, and generates alerts when specific conditions are met, allowing traders to make more informed decisions.

The system can track over 500 coins across exchanges like Bittrex, Binance, Bitfinex, Coinbase, and Gemini, applying technical analysis algorithms to identify potential trading signals.

Sources: [README.md:7-10]()

## Key Features

CryptoSignal offers a comprehensive set of features for cryptocurrency technical analysis:

### Technical Indicators
- Momentum
- Relative Strength Index (RSI)
- Ichimoku Cloud
- Simple Moving Average (SMA)
- Exponential Moving Average (EMA)
- MACD (Moving Average Convergence Divergence)
- MFI (Money Flow Index)
- OBV (On-Balance Volume)
- VWAP (Volume Weighted Average Price)

### Notification Channels
- SMS via Twilio
- Email
- Slack
- Telegram
- Discord
- Webhook

### Additional Features
- Modular architecture for easy trading strategy implementation
- Docker-based deployment
- Extensibility for custom algorithms and machine learning models

Sources: [README.md:12-34]()

## System Architecture Overview

The following diagram illustrates the high-level architecture of CryptoSignal, showing how major components interact:

### High-Level System Architecture
```mermaid
graph TD
    A["User/Config"] --> B["Configuration"]
    B --> C["Behaviour"]
    C --> D["ExchangeInterface"]
    D --> E["Cryptocurrency Exchanges"]
    E --> D
    D --> C
    C --> F["Strategy Analyzer"]
    F --> G["Indicators"]
    F --> H["Informants"]
    F --> I["Crossovers"]
    C --> J["Notifier"]
    J --> K["Notification Services"]
    
    subgraph "Core Components"
        B
        C
        D
        F
        J
    end
    
    subgraph "Analysis Tools"
        G
        H
        I
    end
    
    subgraph "External Systems"
        E
        K
    end
```

The system begins with user configuration, which is loaded by the Configuration component. The Behaviour component orchestrates the analysis process by retrieving market data through the ExchangeInterface, analyzing it using the Strategy Analyzer, and sending alerts via the Notifier when defined conditions are met.

Sources: [app/app.py:11-37]()

## Core Components

CryptoSignal consists of five main components, each with specific responsibilities:

1. **Configuration System**: Manages user settings and system configuration
2. **Behaviour System**: Orchestrates the analysis workflow
3. **Exchange Interface**: Communicates with cryptocurrency exchanges
4. **Strategy Analyzer**: Performs technical analysis on market data
5. **Notifier**: Sends alerts through configured channels

### Component Relationships
```mermaid
classDiagram
    class Configuration {
        +settings
        +exchanges
        +notifiers
        +indicators
        +informants
        +crossovers
    }
    
    class Behaviour {
        +config
        +exchange_interface
        +notifier
        +run()
    }
    
    class ExchangeInterface {
        +exchanges
        +get_historical_data()
        +get_exchange_markets()
    }
    
    class Notifier {
        +notifiers
        +notify_all()
    }
    
    Behaviour --> Configuration : uses
    Behaviour --> ExchangeInterface : uses
    Behaviour --> Notifier : uses
```

These core components work together to form the backbone of CryptoSignal's functionality. The code initialization in `app.py` demonstrates how these components are instantiated and connected:

Sources: [app/app.py:20-36]()

## Data Flow

The following diagram illustrates how data flows through the CryptoSignal system:

### Data Flow Architecture
```mermaid
flowchart TD
    A["Configuration"] --> B["Main App"]
    B --> C["Behaviour"]
    
    C --> D["ExchangeInterface"]
    D --> E["Historical Data"]
    E --> F["Strategy Analyzer"]
    
    F --> G["Indicators"]
    F --> H["Informants"]
    F --> I["Crossovers"]
    
    G --> J["Analysis Results"]
    H --> J
    I --> J
    
    J --> K["Notifier"]
    J --> L["Output"]
    
    K --> M["Notification Channels"]
    L --> S["Console Output"]
```

1. The system begins by loading configuration from the `config.yml` file
2. The Behaviour component requests market data from configured exchanges
3. Historical price data is passed to the Strategy Analyzer
4. The Strategy Analyzer processes the data using various indicators and analysis methods
5. Analysis results are evaluated to generate trading signals
6. If signals meet the configured criteria, notifications are sent through configured channels

Sources: [app/app.py:38-41]()

## Execution Model

CryptoSignal operates on a continuous loop, performing analysis at regular intervals as defined in the configuration:

### Execution Flow
```mermaid
sequenceDiagram
    participant User
    participant App
    participant Config
    participant Behaviour
    participant Exchange
    participant Analyzer
    participant Notifier
    
    User->>App: Start application
    App->>Config: Load configuration
    Config-->>App: Return configured settings
    
    loop Every update_interval
        App->>Behaviour: run(market_pairs, output_mode)
        Behaviour->>Exchange: get_exchange_markets()
        Exchange-->>Behaviour: Return market data
        
        loop For each market pair
            Behaviour->>Exchange: get_historical_data()
            Exchange-->>Behaviour: Return OHLCV data
            Behaviour->>Analyzer: Analyze market data
            Analyzer-->>Behaviour: Return analysis results
        end
        
        Behaviour->>Notifier: notify_all(results)
        Notifier-->>User: Send notifications
        Behaviour-->>App: Return results
    end
```

The main execution loop in `app.py` shows how the system runs continuously:

```python
while True:
    behaviour.run(settings['market_pairs'], settings['output_mode'])
    logger.info("Sleeping for %s seconds", settings['update_interval'])
    time.sleep(settings['update_interval'])
```

This loop ensures that the system regularly fetches fresh market data and performs new analysis based on the latest information.

Sources: [app/app.py:38-41]()

## Summary

CryptoSignal provides a comprehensive platform for automated cryptocurrency technical analysis. Its modular architecture allows for easy extension and customization, while its wide range of supported exchanges and notification channels makes it versatile for different trading strategies and preferences.

The system's core strengths include:

1. Support for multiple technical indicators and analysis methods
2. Integration with major cryptocurrency exchanges
3. Diverse notification options
4. Modular and extensible design
5. Docker-based deployment for easy setup

For more detailed information about specific components, please refer to the related wiki pages linked throughout this document.

---

