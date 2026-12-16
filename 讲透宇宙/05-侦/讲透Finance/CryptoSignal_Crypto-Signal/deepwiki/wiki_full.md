# Page: Overview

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

# Page: Installation & Setup

# Installation & Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Dockerfile](Dockerfile)
- [Makefile](Makefile)
- [README.md](README.md)
- [app/requirements-step-1.txt](app/requirements-step-1.txt)
- [app/requirements-step-2.txt](app/requirements-step-2.txt)
- [docker-compose.dev.yml](docker-compose.dev.yml)
- [docker-compose.yml](docker-compose.yml)
- [lib/ta-lib-0.4.0-src.tar.gz](lib/ta-lib-0.4.0-src.tar.gz)

</details>



This document provides comprehensive instructions for installing and configuring Crypto-Signal, a command-line tool for automated cryptocurrency technical analysis. For information about the overall system architecture, see [System Architecture](#1.2).

## Prerequisites

Before installing Crypto-Signal, ensure you have the following:

1. A computer with Docker CE installed
2. Basic knowledge of YAML file format (for configuration)
3. Access to cryptocurrency exchanges (optional, for live data)

## Installation Methods

Crypto-Signal is designed to be run as a Docker container, which simplifies installation and ensures consistent behavior across different environments.

### Docker Installation (Recommended)

```mermaid
flowchart TD
    A["Install Docker CE"] --> B["Create config.yml file"]
    B --> C["Run Docker container"]
    C --> D["Verify installation"]
    D --> E["Update as needed"]
    
    style A stroke-width:2px
    style B stroke-width:2px
    style C stroke-width:2px
```

Sources: [README.md:38-47](), [docker-compose.yml:1-8](), [Dockerfile:1-22]()

#### Step 1: Install Docker CE

Install Docker Community Edition by following the official instructions at [docs.docker.com/install/](https://docs.docker.com/install/).

#### Step 2: Create Configuration File

Create a `config.yml` file in your current working directory. The basic structure includes:
- Exchange settings
- Market pairs to analyze
- Indicators to use
- Notification settings

A minimal example of a `config.yml` file:

```yaml
settings:
  log_level: INFO
  update_interval: 300
  market_pairs:
    - BTC/USDT
    - ETH/BTC

exchanges:
  binance:
    enabled: true
    key: ''
    secret: ''

indicators:
  rsi:
    - enabled: true
      alert_enabled: true
      hot: 30
      cold: 70
      candle_period: 1d
```

For detailed configuration options, see [Configuration File Structure](#2.1).

#### Step 3: Run the Application

Execute one of the following commands to run Crypto-Signal:

**Using Docker directly:**
```bash
docker run --rm -v $PWD/config.yml:/app/config.yml shadowreaver/crypto-signal:master
```

**Using Docker Compose:**
Create a `docker-compose.yml` file with the contents from the repository and run:
```bash
docker-compose up
```

**Using Makefile:**
```bash
make run
```

#### Step 4: Update the Application

To update to the latest version:
```bash
docker pull shadowreaver/crypto-signal:master
```

Sources: [README.md:38-47](), [Makefile:1-12](), [docker-compose.yml:1-8]()

## Docker Architecture

Crypto-Signal uses Docker to create a self-contained environment with all dependencies pre-installed.

```mermaid
flowchart TD
    A["Host Machine"] --> B["Docker Container"]
    B --> C["Python 3.6 Environment"]
    C --> D["TA-Lib Library"]
    C --> E["Python Dependencies"]
    
    F["config.yml file"] --> |"Volume Mount"| G["Container config.yml"]
    A --> F
    G --> H["CryptoSignal Application"]
    
    D --> H
    E --> H

    subgraph "Docker Container Components"
        B
        C
        D
        E
        G
        H
    end
```

Sources: [Dockerfile:1-22](), [docker-compose.yml:1-8](), [docker-compose.dev.yml:1-9]()

The Docker container for Crypto-Signal includes:

1. Python 3.6 as the base environment
2. TA-Lib (Technical Analysis Library) compiled from source
3. Python dependencies installed in two steps:
   - Step 1: Core numeric libraries (NumPy, Cython)
   - Step 2: Analysis and communication libraries (CCXT, Pandas, TA-Lib Python wrapper, etc.)

## Configuration System

The configuration file (`config.yml`) is the primary way to customize Crypto-Signal's behavior.

```mermaid
flowchart TD
    A["config.yml"] --> B["Crypto-Signal Application"]
    B --> C["Exchange Interface"]
    B --> D["Indicator System"]
    B --> E["Notification System"]
    
    C --> F["CCXT Library"]
    F --> G["Cryptocurrency Exchanges"]
    
    D --> H["Technical Analysis"]
    
    E --> I["Notification Channels"]
    
    J["Indicators Config"] --> D
    K["Exchange Config"] --> C
    L["Notifier Config"] --> E
    M["Settings Config"] --> B
    
    A --> J
    A --> K
    A --> L
    A --> M
```

Sources: [README.md:49-51](), [docker-compose.yml:5-7]()

## Running in Development Mode

For development purposes, you can use the development Docker Compose configuration:

```bash
docker-compose -f docker-compose.dev.yml up
```

This mounts the local app directory into the container, allowing for real-time code changes without rebuilding the Docker image.

Sources: [docker-compose.dev.yml:1-9]()

## Dependencies Overview

Crypto-Signal relies on several key dependencies:

| Category | Libraries | Purpose |
|----------|-----------|---------|
| Core Analysis | TA-Lib, Pandas, NumPy | Technical analysis calculations |
| Exchange API | CCXT | Uniform interface to cryptocurrency exchanges |
| Notifications | Twilio, Slack, Telegram, Discord | Sending alerts through various channels |
| Utilities | PyYAML, Jinja2, Requests | Configuration and communication |

Sources: [app/requirements-step-1.txt:1-3](), [app/requirements-step-2.txt:1-17]()

## Troubleshooting

### Common Issues

1. **Docker installation problems**:
   - Ensure Docker has sufficient permissions
   - Verify Docker service is running with `docker info`

2. **Configuration errors**:
   - Check YAML syntax is valid
   - Ensure file paths are correct when mounting volumes

3. **Exchange connection issues**:
   - Verify API keys have correct permissions
   - Check network connectivity to exchange servers

### Logging

By default, Crypto-Signal logs to standard output. You can adjust the log level in your `config.yml` file:

```yaml
settings:
  log_level: INFO  # Options: DEBUG, INFO, WARN, ERROR
```

For more detailed information about logging and debugging, see [Logging & Debugging](#7.2).

Sources: [README.md:38-47](), [app/requirements-step-2.txt:1-17]()

---

# Page: System Architecture

# System Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [app/analysis.py](app/analysis.py)
- [app/app.py](app/app.py)
- [app/behaviour.py](app/behaviour.py)

</details>



This document provides a comprehensive overview of the CryptoSignal system architecture, explaining the core components and how they interact. It focuses on the high-level design of the system, the relationships between components, and the flow of data through the application. For information about configuring the system, see [Configuration System](#2) and for technical analysis details, see [Technical Analysis System](#3).

## System Overview

CryptoSignal is structured as a modular application that processes cryptocurrency market data through a pipeline of analysis and notification components. The system is designed to run on a continuous cycle, fetching updated market data at configurable intervals.

```mermaid
graph TD
    A["App"] --> B["Configuration"]
    A --> C["Behaviour"]
    C --> D["ExchangeInterface"]
    C --> E["StrategyAnalyzer"]
    C --> F["Notifier"]
    D --> G["Exchange APIs"]
    E --> H["Indicators"]
    E --> I["Informants"]
    E --> J["Crossovers"]
    F --> K["Notification Channels"]
```

Sources: [app/app.py:17-47](), [app/behaviour.py:17-42](), [app/analysis.py:15-23]()

## Core Components

### Main Application Loop

The entry point of the system is the `main()` function in `app.py`. It initializes all components and runs the main application loop, which periodically triggers analysis based on the configured update interval.

```mermaid
sequenceDiagram
    participant "app.py:main()" as Main
    participant "Configuration" as Config
    participant "ExchangeInterface" as Exchange
    participant "Notifier" as Notify
    participant "Behaviour" as Behavior
    
    Main->>Config: Configuration()
    Main->>Exchange: ExchangeInterface(config.exchanges)
    Main->>Notify: Notifier(config.notifiers)
    Main->>Behavior: Behaviour(config, exchange_interface, notifier)
    
    loop Every update_interval seconds
        Main->>Behavior: run(market_pairs, output_mode)
        Note over Behavior: Process analysis
        Main->>Main: time.sleep(update_interval)
    end
```

Sources: [app/app.py:17-41]()

### Behaviour System

The `Behaviour` class is the central orchestrator of the analysis process. It coordinates data retrieval, analysis, and notification. When its `run()` method is called, it fetches market data, passes it through the analysis pipeline, and triggers notifications.

```mermaid
graph TD
    A["Behaviour.run()"] --> B["get_exchange_markets()"]
    A --> C["_test_strategies()"]
    C --> D["_get_indicator_results()"]
    C --> E["_get_informant_results()"]
    C --> F["_get_crossover_results()"]
    D --> G["_get_historical_data()"]
    E --> G
    D --> H["_get_analysis_result()"]
    E --> H
    C --> I["notify_all()"]
```

The Behaviour class manages the complete analysis workflow:
1. Retrieves market data from configured exchanges
2. Processes technical indicators for each market pair
3. Processes informants for additional market information
4. Calculates crossovers between indicators
5. Sends notifications for significant events
6. Outputs results to the console in the specified format

Sources: [app/behaviour.py:17-42](), [app/behaviour.py:44-66](), [app/behaviour.py:68-112]()

### Strategy Analyzer

The `StrategyAnalyzer` class provides the technical analysis functionality. It offers three main "dispatcher" dictionaries that map analysis names to their implementation functions:

1. **Indicator Dispatcher**: Maps indicator names to analysis functions (RSI, MACD, etc.)
2. **Informant Dispatcher**: Maps informant names to analysis functions (SMA, EMA, etc.)
3. **Crossover Dispatcher**: Maps crossover types to analysis functions

```mermaid
classDiagram
    class StrategyAnalyzer {
        +indicator_dispatcher()
        +informant_dispatcher()
        +crossover_dispatcher()
    }
    
    class Indicators {
        +RSI
        +MACD
        +Momentum
        +MFI
        +StochasticRSI
        +OBV
        +Ichimoku
    }
    
    class Informants {
        +SMA
        +EMA
        +VWAP
        +BollingerBands
        +OHLCV
    }
    
    class Crossovers {
        +CrossOver
    }
    
    StrategyAnalyzer --> Indicators : dispatches to
    StrategyAnalyzer --> Informants : dispatches to
    StrategyAnalyzer --> Crossovers : dispatches to
```

Sources: [app/analysis.py:15-73]()

## Data Flow Architecture

The following diagram illustrates how data flows through the CryptoSignal system, from initial market data retrieval to analysis results and notifications.

```mermaid
flowchart TD
    A["Market Pairs Configuration"] --> B["Behaviour.run()"]
    B --> C["Exchange Interface\nget_exchange_markets()"]
    C --> D["Market Data"]
    D --> E["_test_strategies()"]
    
    E --> F["_get_historical_data()"]
    F --> G["Historical OHLCV Data"]
    
    G --> H["_get_indicator_results()"]
    G --> I["_get_informant_results()"]
    
    H --> J["Indicator Results"]
    I --> K["Informant Results"]
    
    J --> L["_get_crossover_results()"]
    K --> L
    
    L --> M["Crossover Results"]
    
    J --> N["Combined Analysis Results"]
    K --> N
    M --> N
    
    N --> O["notify_all()"]
    N --> P["Console Output"]
    
    O --> Q["Notification Channels"]
```

This data flow shows how:
1. Market pair configurations are passed to the Behaviour
2. Exchange data is retrieved for those pairs
3. Historical OHLCV data is fetched for each pair
4. Indicators, informants, and crossovers are calculated
5. Results are combined for notification and display

Sources: [app/behaviour.py:44-66](), [app/behaviour.py:68-112](), [app/behaviour.py:114-169](), [app/behaviour.py:172-223]()

## Analysis Process

The analysis process is a key part of the CryptoSignal system. The `_test_strategies()` method in the Behaviour class coordinates this process.

```mermaid
sequenceDiagram
    participant "Behaviour" as B
    participant "ExchangeInterface" as EI
    participant "StrategyAnalyzer" as SA
    participant "Indicators" as I
    participant "Informants" as Inf
    participant "Crossovers" as C
    participant "Notifier" as N
    
    B->>EI: get_exchange_markets(markets)
    EI-->>B: market_data
    
    loop For each exchange
        loop For each market pair
            B->>EI: get_historical_data(market_pair, exchange, candle_period)
            EI-->>B: historical_data
            
            B->>SA: indicator_dispatcher()
            SA-->>B: indicator_functions
            
            loop For each enabled indicator
                B->>I: analyze(historical_data, signal, hot_thresh, cold_thresh)
                I-->>B: indicator_result
            end
            
            B->>SA: informant_dispatcher()
            SA-->>B: informant_functions
            
            loop For each enabled informant
                B->>Inf: analyze(historical_data)
                Inf-->>B: informant_result
            end
            
            B->>SA: crossover_dispatcher()
            SA-->>B: crossover_functions
            
            loop For each enabled crossover
                B->>C: analyze(key_indicator, crossed_indicator)
                C-->>B: crossover_result
            end
        end
    end
    
    B->>N: notify_all(new_result)
```

Sources: [app/behaviour.py:68-112](), [app/behaviour.py:114-169](), [app/behaviour.py:172-223](), [app/behaviour.py:226-266]()

## Component Relationships

The following diagram illustrates the relationships between the major classes in CryptoSignal.

```mermaid
classDiagram
    class Configuration {
        +settings
        +indicators
        +informants
        +crossovers
        +exchanges
        +notifiers
    }
    
    class ExchangeInterface {
        +exchanges
        +get_exchange_markets()
        +get_historical_data()
    }
    
    class Notifier {
        +notifiers
        +notify_all()
    }
    
    class Behaviour {
        +indicator_conf
        +informant_conf
        +crossover_conf
        +exchange_interface
        +strategy_analyzer
        +notifier
        +run()
        +_test_strategies()
        +_get_indicator_results()
        +_get_informant_results()
        +_get_crossover_results()
        +_get_historical_data()
        +_get_analysis_result()
    }
    
    class StrategyAnalyzer {
        +indicator_dispatcher()
        +informant_dispatcher()
        +crossover_dispatcher()
    }
    
    Behaviour --> Configuration : uses
    Behaviour --> ExchangeInterface : uses
    Behaviour --> Notifier : uses
    Behaviour --> StrategyAnalyzer : uses
```

Sources: [app/app.py:28-36](), [app/behaviour.py:17-42](), [app/analysis.py:15-23]()

## Execution Flow

The overall execution flow of CryptoSignal follows this sequence:

1. **Initialization**:
   - Load configuration from files
   - Set up logging
   - Initialize exchange interface, notifier, and behaviour components

2. **Main Loop**:
   - Enter continuous loop that runs at configured intervals
   - For each iteration:
     - Retrieve market data
     - Perform technical analysis
     - Send notifications if configured thresholds are crossed
     - Wait for the next interval

```mermaid
graph TD
    A["Initialize Configuration"] --> B["Create ExchangeInterface"]
    B --> C["Create Notifier"]
    C --> D["Create Behaviour"]
    D --> E["Enter Main Loop"]
    
    E --> F["Behaviour.run()"]
    F --> G["Get Exchange Markets"]
    G --> H["_test_strategies()"]
    H --> I["Get Indicator Results"]
    H --> J["Get Informant Results"]
    I --> K["Get Crossover Results"]
    J --> K
    K --> L["Send Notifications"]
    L --> M["Sleep for update_interval"]
    M --> F
```

Sources: [app/app.py:17-41](), [app/behaviour.py:44-66]()

## Technical Analysis Architecture

The technical analysis subsystem is built around three types of analyzers:

1. **Indicators**: Generate trading signals (buy/sell) based on market data
2. **Informants**: Provide additional market information without explicit signals
3. **Crossovers**: Detect when indicators cross each other, which can signal trend changes

```mermaid
graph TD
    A["StrategyAnalyzer"] --> B["Indicator Dispatcher"]
    A --> C["Informant Dispatcher"]
    A --> D["Crossover Dispatcher"]
    
    B --> E["RSI"]
    B --> F["MACD"]
    B --> G["Momentum"]
    B --> H["MFI"]
    B --> I["StochasticRSI"]
    B --> J["OBV"]
    B --> K["Ichimoku"]
    
    C --> L["SMA"]
    C --> M["EMA"]
    C --> N["VWAP"]
    C --> O["BollingerBands"]
    C --> P["OHLCV"]
    
    D --> Q["StandardCrossover"]
```

Each analyzer implements an `analyze()` method that takes historical data and configuration parameters and returns analysis results, which may include "hot" and "cold" signals that can trigger notifications.

Sources: [app/analysis.py:24-41](), [app/analysis.py:44-59](), [app/analysis.py:62-73]()

## Summary

The CryptoSignal system architecture is designed around a core loop that periodically:

1. Retrieves market data from cryptocurrency exchanges
2. Performs technical analysis using various indicators, informants, and crossovers
3. Generates signals based on the analysis
4. Notifies users when configured conditions are met

The modular design allows for easy extension with new indicators, exchanges, and notification channels. The configuration system provides flexibility to customize the behavior of the system without code changes.

The main components (Configuration, Behaviour, ExchangeInterface, StrategyAnalyzer, and Notifier) work together to provide a complete cryptocurrency technical analysis system.

Sources: [app/app.py:17-47](), [app/behaviour.py:17-42](), [app/analysis.py:15-23]()

---

# Page: Configuration System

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

# Page: Configuration File Structure

# Configuration File Structure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [app/defaults.yml](app/defaults.yml)
- [app/notification.py](app/notification.py)
- [docs/config.md](docs/config.md)

</details>



## Purpose and Scope

This document describes the structure and configuration options of the YAML-based configuration file used by Crypto-Signal. It details how to set up your own `config.yml` file to customize the behavior of the system, including which exchanges to monitor, which technical indicators to use, and how to configure notifications. For information about how Crypto-Signal loads and uses this configuration internally, see [Configuration System](#2).

## Configuration File Hierarchy

Crypto-Signal uses a hierarchical configuration system that consists of defaults and user-provided overrides.

```mermaid
flowchart TD
    A["defaults.yml"] --> C["Configuration Loader"]
    B["config.yml"] -->|"Overrides defaults"| C
    D["Environment Variables"] -->|"May override"| C
    
    C --> E["Runtime Configuration"]
    
    subgraph "System Provided"
        A
    end
    
    subgraph "User Provided"
        B
        D
    end
    
    E --> F["Settings"]
    E --> G["Exchanges"]
    E --> H["Notifiers"]
    E --> I["Indicators"]
    E --> J["Informants"]
    E --> K["Crossovers"]
```

Sources: [app/defaults.yml:1-178](), [docs/config.md:1-21]()

## Basic Configuration Structure

The configuration file uses YAML syntax and contains six main sections:

```mermaid
classDiagram
    class "Configuration" {
        settings
        exchanges
        notifiers
        indicators
        informants
        crossovers
    }
    
    class "settings" {
        log_mode
        log_level
        output_mode
        update_interval
        market_pairs
    }
    
    class "exchanges" {
        exchange_name
        required
        enabled
    }
    
    class "notifiers" {
        twilio
        slack
        gmail
        telegram
        discord
        webhook
        stdout
    }
    
    class "indicators" {
        momentum
        mfi
        rsi
        macd
        stoch_rsi
        obv
        ichimoku
    }
    
    class "informants" {
        sma
        ema
        vwap
        bollinger_bands
        ohlcv
    }
    
    class "crossovers" {
        std_crossover
    }
    
    "Configuration" --> "settings" 
    "Configuration" --> "exchanges"
    "Configuration" --> "notifiers"
    "Configuration" --> "indicators"
    "Configuration" --> "informants"
    "Configuration" --> "crossovers"
```

Sources: [docs/config.md:12-20](), [app/defaults.yml:5-177]()

## Detailed Configuration Sections

### Settings

The `settings` section controls general system behavior:

| Setting | Default | Description |
|---------|---------|-------------|
| `log_mode` | `text` | Log format: `text`, `json`, or `standard` |
| `log_level` | `INFO` | Verbosity level: `DEBUG`, `INFO`, `WARN`, `ERROR` |
| `output_mode` | `cli` | Output format: `cli`, `csv`, or `json` (deprecated) |
| `update_interval` | `300` | Time in seconds between analysis runs |
| `market_pairs` | `null` | List of market pairs to analyze (e.g., `ETH/BTC`) |

Example:
```yaml
settings:
  log_mode: text
  log_level: INFO
  output_mode: cli
  update_interval: 300
  market_pairs:
    - ETH/BTC
    - LTC/BTC
    - XMR/BTC
```

Sources: [docs/config.md:24-64](), [app/defaults.yml:5-10]()

### Exchanges

The `exchanges` section configures which cryptocurrency exchanges to use for data retrieval:

| Setting | Default | Required | Description |
|---------|---------|----------|-------------|
| `enabled` | `False` | Yes | Whether to use this exchange |

Example:
```yaml
exchanges:
  bittrex:
    required:
      enabled: true
  binance:
    required:
      enabled: true
```

Sources: [docs/config.md:66-81](), [app/defaults.yml:12]()

### Notifiers

The `notifiers` section configures notification channels for alerts. Crypto-Signal supports multiple notification methods, each with its own configuration:

```mermaid
flowchart LR
    A["Notifier System"] --> B["Twilio"]
    A --> C["Slack"]
    A --> D["Gmail"]
    A --> E["Telegram"]
    A --> F["Discord"]
    A --> G["Webhook"]
    A --> H["Stdout"]
    
    B --> B1["SMS Notifications"]
    C --> C1["Slack Channel Alerts"]
    D --> D1["Email Alerts"]
    E --> E1["Telegram Bot Alerts"]
    F --> F1["Discord Channel Alerts"]
    G --> G1["HTTP POST to External System"]
    H --> H1["Terminal Output"]
```

Sources: [docs/config.md:83-300](), [app/notification.py:1-95](), [app/defaults.yml:14-59]()

#### Twilio Configuration

| Setting | Required | Description |
|---------|----------|-------------|
| `key` | Yes | Twilio API key |
| `secret` | Yes | Twilio API secret |
| `sender_number` | Yes | Sender phone number |
| `receiver_number` | Yes | Recipient phone number |
| `template` | No | Notification message template |

Sources: [docs/config.md:86-124](), [app/notification.py:33-41](), [app/defaults.yml:15-22]()

#### Slack Configuration

| Setting | Required | Description |
|---------|----------|-------------|
| `webhook` | Yes | Slack webhook URL |
| `template` | No | Notification message template |

Sources: [docs/config.md:126-146](), [app/notification.py:52-57](), [app/defaults.yml:30-34]()

#### Gmail Configuration

| Setting | Required | Description |
|---------|----------|-------------|
| `username` | Yes | Gmail username |
| `password` | Yes | Gmail password |
| `destination_emails` | Yes | List of recipient emails |
| `template` | No | Notification message template |

Sources: [docs/config.md:148-181](), [app/notification.py:59-66](), [app/defaults.yml:35-41]()

#### Telegram Configuration

| Setting | Required | Description |
|---------|----------|-------------|
| `token` | Yes | Telegram bot token |
| `chat_id` | Yes | Telegram chat ID |
| `parse_mode` | No | Text formatting parser (`html` or `markdown`) |
| `template` | No | Notification message template |

Sources: [docs/config.md:183-215](), [app/notification.py:68-75](), [app/defaults.yml:42-48]()

#### Discord Configuration

| Setting | Required | Description |
|---------|----------|-------------|
| `webhook` | Yes | Discord webhook URL |
| `username` | Yes | Display name for messages |
| `avatar` | No | URL to avatar image |
| `template` | No | Notification message template |

Sources: [docs/config.md:217-249](), [app/notification.py:43-50](), [app/defaults.yml:23-29]()

#### Webhook Configuration

| Setting | Required | Description |
|---------|----------|-------------|
| `url` | Yes | HTTP endpoint URL |
| `username` | No | Basic auth username |
| `password` | No | Basic auth password |

Sources: [docs/config.md:251-277](), [app/notification.py:77-84](), [app/defaults.yml:49-54]()

#### Stdout Configuration

| Setting | Required | Description |
|---------|----------|-------------|
| `enable` | Yes | Whether to enable stdout output |
| `template` | No | Notification message template |

Sources: [docs/config.md:279-300](), [app/notification.py:86-89](), [app/defaults.yml:55-59]()

### Indicators

The `indicators` section configures technical indicators that generate trading signals. Each indicator can have multiple configurations with different parameters:

| Setting | Default | Required | Description |
|---------|---------|----------|-------------|
| `enabled` | `true` | No | Whether this indicator is enabled |
| `alert_enabled` | `true` | No | Whether to send alerts for this indicator |
| `alert_frequency` | `once` | No | `always` or `once` (only on status change) |
| `signal` | Varies | No | Signal line(s) to use (indicator-specific) |
| `hot` | Varies | No | Threshold for "hot" signal |
| `cold` | Varies | No | Threshold for "cold" signal |
| `candle_period` | `1d` | No | Time period for candles (e.g., `5m`, `1h`, `1d`) |
| `period_count` | Varies | No | Number of candles to analyze |

Available indicators include:
- momentum
- mfi (Money Flow Index)
- obv (On-Balance Volume)
- rsi (Relative Strength Index)
- stoch_rsi (Stochastic RSI)
- macd (Moving Average Convergence Divergence)
- ichimoku (Ichimoku Cloud)

Sources: [docs/config.md:334-398](), [app/defaults.yml:62-131]()

### Informants

The `informants` section configures technical data providers that don't generate trading signals but provide market information:

| Setting | Default | Required | Description |
|---------|---------|----------|-------------|
| `enabled` | `true` | No | Whether this informant is enabled |
| `signal` | Varies | No | Signal line(s) to use (informant-specific) |
| `candle_period` | `1d` | No | Time period for candles |
| `period_count` | Varies | No | Number of candles to analyze |

Available informants include:
- vwap (Volume Weighted Average Price)
- sma (Simple Moving Average)
- ema (Exponential Moving Average)
- bollinger_bands (Bollinger Bands)
- ohlcv (Open, High, Low, Close, Volume)

Sources: [docs/config.md:400-441](), [app/defaults.yml:132-163]()

### Crossovers

The `crossovers` section configures detection of when indicators cross each other, which can be significant trading signals:

| Setting | Default | Required | Description |
|---------|---------|----------|-------------|
| `enabled` | `false` | No | Whether this crossover is enabled |
| `alert_enabled` | `false` | No | Whether to send alerts for this crossover |
| `alert_frequency` | `once` | No | `always` or `once` (only on status change) |
| `key_indicator` | N/A | Yes | The indicator that crosses another |
| `key_indicator_index` | N/A | Yes | Index of the key indicator configuration |
| `key_indicator_type` | N/A | Yes | Type: `indicators` or `informants` |
| `key_signal` | N/A | Yes | Signal line from key indicator |
| `crossed_indicator` | N/A | Yes | The indicator being crossed |
| `crossed_indicator_index` | N/A | Yes | Index of the crossed indicator configuration |
| `crossed_indicator_type` | N/A | Yes | Type: `indicators` or `informants` |
| `crossed_signal` | N/A | Yes | Signal line from crossed indicator |

Sources: [docs/config.md:443-512](), [app/defaults.yml:165-177]()

## Template Variables for Notifications

All notification channels (except webhook) use a templating system based on Jinja2. The following variables are available for customizing notification messages:

| Variable | Description |
|----------|-------------|
| `exchange` | Exchange name |
| `market` | Market pair (e.g., `BTC/USD`) |
| `base_currency` | First part of the market pair (e.g., `BTC`) |
| `quote_currency` | Second part of the market pair (e.g., `USD`) |
| `indicator` | Indicator name |
| `indicator_number` | Configuration instance of the indicator |
| `status` | Current status: `hot`, `cold`, or `neutral` |
| `last_status` | Previous status |
| `values.<signal>` | Formatted value of the signal |
| `analysis.result.<signal>` | Raw value of the signal |
| `analysis.result.is_hot` | Boolean indicator of hot status |
| `analysis.result.is_cold` | Boolean indicator of cold status |
| `analysis.config.*` | Access to configuration parameters |

Example template:
```
[{{analysis.config.candle_period}}] {{market}} on {{exchange}} is {{status}}
```

Output: `[1h] BURST/BTC on bittrex is hot`

Sources: [docs/config.md:302-332](), [app/notification.py:242-339]()

## Complete Configuration Example

```yaml
settings:
  update_interval: 300
  market_pairs:
    - ETH/BTC
    - DOGE/BTC

exchanges:
  bittrex:
    required:
      enabled: true

indicators:
  rsi:
    - enabled: true
      alert_enabled: true
      alert_frequency: once
      signal:
        - rsi
      hot: 30
      cold: 70
      candle_period: 1d
      period_count: 21
    - enabled: true
      alert_enabled: true
      alert_frequency: once
      signal:
        - rsi
      hot: 30
      cold: 70
      candle_period: 1h
      period_count: 50

informants:
  sma:
    - enabled: true
      signal:
        - sma
      candle_period: 1h
      period_count: 9

notifiers:
  telegram:
    required:
      token: YOUR_TOKEN_HERE
      chat_id: YOUR_CHAT_ID_HERE
    optional:
      parse_mode: html
      template: "[{{analysis.config.candle_period}}] {{exchange}}-{{market}}-{{indicator}} is {{status}}!"
```

Sources: [docs/config.md:514-586]()

## Configuration File Location

The configuration file, `config.yml`, should be placed outside of the application directory. During development, it's common to place it in the repository's root directory. The file is excluded from version control via `.gitignore` to prevent accidental sharing of sensitive information like API keys.

Sources: [.gitignore:3](), [app/defaults.yml:1-3]()

---

# Page: Exchange Configuration

# Exchange Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [app/exchange.py](app/exchange.py)
- [app/notification.py](app/notification.py)
- [docs/config.md](docs/config.md)

</details>



This page explains how to configure cryptocurrency exchanges in CryptoSignal. It covers the exchange configuration section of the config.yml file, supported exchanges, and how the system interacts with them. For information about the overall configuration file structure, see [Configuration File Structure](#2.1). For notification configuration, see [Notification Configuration](#2.3).

## Overview

CryptoSignal uses the CCXT library to connect to various cryptocurrency exchanges. CCXT is a popular JavaScript / Python / PHP library that provides a unified interface to more than 100 cryptocurrency exchanges. Exchange configuration in CryptoSignal is intentionally simple - you only need to specify which exchanges you want to enable.

```mermaid
graph TD
    A["config.yml"] --> B["exchanges:"]
    B --> C["exchange_name_1:"]
    B --> D["exchange_name_2:"]
    C --> E["required:"]
    E --> G["enabled: true/false"]
```

Sources: [docs/config.md:66-81]()

## Supported Exchanges

CryptoSignal supports all exchanges available in the CCXT library. The README specifically mentions:

- Bittrex
- Binance
- Bitfinex
- Coinbase
- Gemini

However, any exchange supported by CCXT can be used. The list includes more than 100 cryptocurrency exchanges around the world.

Sources: [README.md:9-10]()

## Basic Configuration

The minimum required configuration for an exchange is simply to enable it. Here's a basic example:

```yaml
exchanges:
    bittrex:
        required:
            enabled: true
```

To configure multiple exchanges, add them to the exchanges section:

```yaml
exchanges:
    bittrex:
        required:
            enabled: true
    binance:
        required:
            enabled: true
    kraken:
        required:
            enabled: false  # This exchange will be ignored
```

Sources: [docs/config.md:66-81](), [docs/config.md:517-523]()

## Market Pairs Configuration

While not strictly part of the exchange configuration, you'll likely want to specify which market pairs to analyze. This is done in the `settings` section of the config.yml file:

```yaml
settings:
    market_pairs:
        - ETH/BTC
        - LTC/BTC
        - XMR/BTC
```

If you don't specify market pairs, the system will analyze all available pairs on the enabled exchanges, which could be resource-intensive.

Sources: [docs/config.md:47-50](), [docs/config.md:525-537]()

## Technical Implementation

### Exchange Interface Architecture

The diagram below illustrates how exchange configuration flows through the CryptoSignal system:

```mermaid
sequenceDiagram
    participant Config as "config.yml"
    participant App as "CryptoSignal App"
    participant ExchangeI as "ExchangeInterface"
    participant CCXT as "CCXT Library"
    participant API as "Exchange APIs"
    
    Config->>App: Load configuration
    App->>ExchangeI: Initialize with exchange_config
    ExchangeI->>ExchangeI: For each enabled exchange
    ExchangeI->>CCXT: getattr(ccxt, exchange_name)
    CCXT->>ExchangeI: Return exchange object
    ExchangeI->>ExchangeI: Store in self.exchanges
    App->>ExchangeI: get_historical_data(market, exchange, ...)
    ExchangeI->>CCXT: fetch_ohlcv
    CCXT->>API: API request
    API->>CCXT: OHLCV data
    CCXT->>ExchangeI: Return data
    ExchangeI->>App: Return processed data
```

Sources: [app/exchange.py:17-38](), [app/exchange.py:41-112]()

### Code Implementation

The `ExchangeInterface` class in [app/exchange.py]() handles the initialization of exchanges and data retrieval:

```python
# Loads the exchanges using ccxt.
for exchange in exchange_config:
    if exchange_config[exchange]['required']['enabled']:
        new_exchange = getattr(ccxt, exchange)({
            "enableRateLimit": True
        })

        # sets up api permissions for user if given
        if new_exchange:
            self.exchanges[new_exchange.id] = new_exchange
        else:
            self.logger.error("Unable to load exchange %s", new_exchange)
```

This code:
1. Iterates through each exchange in the configuration
2. Checks if the exchange is enabled
3. Initializes the exchange using CCXT
4. Enables rate limiting to avoid being blocked by exchanges

Sources: [app/exchange.py:17-38]()

### Data Retrieval Methods

The `ExchangeInterface` provides two primary methods for interacting with exchanges:

1. `get_historical_data` - Retrieves OHLCV (Open, High, Low, Close, Volume) data for technical analysis
2. `get_exchange_markets` - Gets market data for symbol pairs listed on configured exchanges

Both methods include error handling and automatic retry logic.

Sources: [app/exchange.py:41-112](), [app/exchange.py:115-151]()

## Exchange-Specific Considerations

### Timeframe Support

Different exchanges support different timeframes for OHLCV data. The `ExchangeInterface` checks this compatibility:

```python
if time_unit not in self.exchanges[exchange].timeframes:
    raise ValueError(
        "{} does not support {} timeframe for OHLCV data. Possible values are: {}".format(
            exchange,
            time_unit,
            list(self.exchanges[exchange].timeframes)
        )
    )
```

Common timeframes include:
- `1m` - 1 minute
- `5m` - 5 minutes
- `1h` - 1 hour
- `4h` - 4 hours
- `1d` - 1 day

Sources: [app/exchange.py:61-68](), [docs/config.md:371-374]()

### Rate Limiting

CryptoSignal respects exchange rate limits to avoid being blocked. This is handled automatically through:

1. The `enableRateLimit` setting passed to CCXT
2. Sleep periods after API calls: `time.sleep(self.exchanges[exchange].rateLimit / 1000)`

Sources: [app/exchange.py:30-32](), [app/exchange.py:110](), [app/exchange.py:149]()

## Complete Example

Here's a complete example configuration with multiple exchanges and market pairs:

```yaml
settings:
    update_interval: 300
    market_pairs:
        - ETH/BTC
        - LTC/BTC
        - XMR/BTC

exchanges:
    bittrex:
        required:
            enabled: true
    binance:
        required:
            enabled: true
```

This configuration:
1. Updates market data every 300 seconds (5 minutes)
2. Analyzes three market pairs: ETH/BTC, LTC/BTC, and XMR/BTC
3. Uses data from both Bittrex and Binance exchanges

Sources: [docs/config.md:525-537]()

## Exchange Data Flow

The diagram below shows how data flows from exchanges through the CryptoSignal system:

```mermaid
graph TD
    A["Configured Exchanges"] --> B["ExchangeInterface"]
    B --> C["get_historical_data()"]
    B --> D["get_exchange_markets()"]
    C --> E["Historical OHLCV Data"]
    D --> F["Market Information"]
    E --> G["Strategy Analyzer"]
    F --> G
    G --> H["Technical Indicators"]
    G --> I["Informants"]
    G --> J["Crossovers"]
    H --> K["Analysis Results"]
    I --> K
    J --> K
    K --> L["Notification System"]
```

Sources: [app/exchange.py:41-112](), [app/exchange.py:115-151]()

## Troubleshooting

Common issues with exchange configuration include:

| Issue | Possible Solution |
|-------|-------------------|
| Invalid exchange name | Check that the exchange name is supported by CCXT |
| Unsupported timeframe | Verify the timeframe is supported by the exchange (error will list valid options) |
| Rate limiting errors | Reduce update frequency in your configuration |
| Network connectivity | Check your internet connection and firewall settings |
| No data returned | Ensure the market pair exists on the exchange |

For persistent issues, check the logs for specific error messages from the `ExchangeInterface` class.

Sources: [app/exchange.py:61-68](), [app/exchange.py:104-105]()

---

# Page: Notification Configuration

# Notification Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [app/notification.py](app/notification.py)
- [app/notifiers/gmail_client.py](app/notifiers/gmail_client.py)
- [app/notifiers/slack_client.py](app/notifiers/slack_client.py)
- [app/notifiers/telegram_client.py](app/notifiers/telegram_client.py)
- [app/notifiers/utils.py](app/notifiers/utils.py)
- [docs/config.md](docs/config.md)

</details>



This document describes how to configure and use the notification system in CryptoSignal. The notification system is responsible for alerting users when specific trading indicators meet user-defined hot or cold thresholds. For information about the technical analysis indicators that trigger these notifications, see [Technical Analysis System](#3).

## Notification System Architecture

The notification system processes analysis results and sends alerts through various channels when configured criteria are met. It allows you to receive notifications via SMS, email, chat platforms, webhooks, or console output.

```mermaid
graph TD
    A["Analysis Results"] --> B["Notifier"]
    B --> C["Message Templating"]
    C --> D["Alert Decision Logic"]
    
    D --> E["Notification Channels"]
    E --> F1["Twilio (SMS)"]
    E --> F2["Gmail (Email)"]
    E --> F3["Slack"]
    E --> F4["Discord"]
    E --> F5["Telegram"]
    E --> F6["Webhook"]
    E --> F7["StdOut (Console)"]
    
    subgraph "Alert Configuration"
        G["hot_thresh"]
        H["cold_thresh"]
        I["alert_frequency"]
    end
    
    G --> D
    H --> D
    I --> D
```

Sources: [app/notification.py:1-340](), [docs/config.md:84-85]()

## Notification Class Implementation

The `Notifier` class serves as the central component of the notification system, managing all notification channels and deciding when to send alerts.

```mermaid
classDiagram
    class Notifier {
        +notifier_config
        +last_analysis
        +notify_all(new_analysis)
        +notify_discord(new_analysis)
        +notify_slack(new_analysis)
        +notify_twilio(new_analysis)
        +notify_gmail(new_analysis)
        +notify_telegram(new_analysis)
        +notify_webhook(new_analysis)
        +notify_stdout(new_analysis)
        -_validate_required_config(notifier, notifier_config)
        -_indicator_message_templater(new_analysis, template)
    }
    
    class NotifierUtils {
        +chunk_message(message, max_message_size)
    }
    
    class TwilioNotifier {
        +notify(message)
    }
    
    class SlackNotifier {
        +notify(message)
    }
    
    class DiscordNotifier {
        +notify(message)
    }
    
    class GmailNotifier {
        +notify(message)
    }
    
    class TelegramNotifier {
        +notify(message)
    }
    
    class WebhookNotifier {
        +notify(message)
    }
    
    class StdoutNotifier {
        +notify(message)
    }
    
    Notifier ..> TwilioNotifier : uses
    Notifier ..> SlackNotifier : uses
    Notifier ..> DiscordNotifier : uses
    Notifier ..> GmailNotifier : uses
    Notifier ..> TelegramNotifier : uses
    Notifier ..> WebhookNotifier : uses
    Notifier ..> StdoutNotifier : uses
    
    TwilioNotifier --|> NotifierUtils
    SlackNotifier --|> NotifierUtils
    DiscordNotifier --|> NotifierUtils
    GmailNotifier --|> NotifierUtils
    TelegramNotifier --|> NotifierUtils
    WebhookNotifier --|> NotifierUtils
    StdoutNotifier --|> NotifierUtils
```

Sources: [app/notification.py:16-340](), [app/notifiers/utils.py:1-42]()

## Supported Notification Channels

CryptoSignal supports several notification channels, each with its own configuration requirements.

### Twilio (SMS)

Sends SMS notifications via the Twilio service.

| Parameter | Necessity | Description |
|-----------|-----------|-------------|
| key | Required | The Twilio API key |
| secret | Required | The Twilio API key secret |
| sender_number | Required | The Twilio phone number for sending messages |
| receiver_number | Required | The receiving phone number |
| template | Optional | Message template format (see Templating section) |

Sources: [docs/config.md:86-124](), [app/notification.py:33-41](), [app/notification.py:141-154]()

### Slack

Sends notifications to a Slack channel via webhooks.

| Parameter | Necessity | Description |
|-----------|-----------|-------------|
| webhook | Required | The Slack webhook URL |
| template | Optional | Message template format (see Templating section) |

Sources: [docs/config.md:126-146](), [app/notification.py:52-57](), [app/notification.py:125-138](), [app/notifiers/slack_client.py:1-37]()

### Gmail

Sends email notifications via Gmail.

| Parameter | Necessity | Description |
|-----------|-----------|-------------|
| username | Required | Your Gmail username |
| password | Required | Your Gmail password |
| destination_emails | Required | List of email addresses to notify |
| template | Optional | Message template format (see Templating section) |

Sources: [docs/config.md:148-181](), [app/notification.py:59-66](), [app/notification.py:157-170](), [app/notifiers/gmail_client.py:1-54]()

### Telegram

Sends notifications to a Telegram chat.

| Parameter | Necessity | Description |
|-----------|-----------|-------------|
| token | Required | Your Telegram bot token |
| chat_id | Required | The chat ID to send messages to |
| parse_mode | Optional | Text formatting parser (html or markdown) |
| template | Optional | Message template format (see Templating section) |

Sources: [docs/config.md:183-215](), [app/notification.py:68-75](), [app/notification.py:173-186](), [app/notifiers/telegram_client.py:1-49]()

### Discord

Sends notifications to a Discord channel via webhooks.

| Parameter | Necessity | Description |
|-----------|-----------|-------------|
| webhook | Required | The Discord webhook URL |
| username | Required | The Discord username for sending messages |
| avatar | Optional | The Discord avatar image URL |
| template | Optional | Message template format (see Templating section) |

Sources: [docs/config.md:217-249](), [app/notification.py:43-50](), [app/notification.py:109-122]()

### Webhook

Sends JSON payloads to a custom endpoint.

| Parameter | Necessity | Description |
|-----------|-----------|-------------|
| url | Required | The URL to send the JSON payload to |
| username | Optional | Username for basic authentication |
| password | Optional | Password for basic authentication |

Sources: [docs/config.md:251-277](), [app/notification.py:77-84](), [app/notification.py:189-208]()

### StdOut (Console)

Outputs notifications to the console (standard output).

| Parameter | Necessity | Description |
|-----------|-----------|-------------|
| enable | Required | Set to true to enable console output |
| template | Optional | Message template format (see Templating section) |

Sources: [docs/config.md:279-300](), [app/notification.py:86-89](), [app/notification.py:210-223]()

## Message Templating System

CryptoSignal uses the Jinja2 templating engine to format notification messages. This allows for highly customizable alerts with dynamic information about the indicators and market conditions.

### Available Template Variables

| Variable | Description |
|----------|-------------|
| exchange | The name of the exchange for the indicator |
| market | The name of the market for the indicator |
| base_currency | The name of the base currency (e.g., BTC in BTC/USD) |
| quote_currency | The name of the quote currency (e.g., USD in BTC/USD) |
| indicator | The name of the analyzer used for this indicator |
| indicator_number | Which configured instance of the analyzer this indicator applies to |
| status | Whether the indicator is hot, cold, or neutral |
| last_status | The status of the previous analysis run |
| values.\<signal\> | The stringified value from the selected signal line |
| analysis.result.\<signal\> | The raw value from the selected signal line |
| analysis.result.is_hot | The raw boolean value of if the indicator is hot |
| analysis.result.is_cold | The raw boolean value of if the indicator is cold |
| analysis.config.enabled | If this indicator is enabled |
| analysis.config.alert_enabled | If this indicator alert is enabled |
| analysis.config.alert_frequency | Whether this alert is always sent or only sent once per status change |
| analysis.config.hot | The configured hot threshold |
| analysis.config.cold | The configured cold threshold |
| analysis.config.candle_period | The time period of candles used |
| analysis.config.period_count | How many candles are gathered |
| analysis.config.signal | The configured signal lines |

Sources: [docs/config.md:302-332](), [app/notification.py:243-339]()

### Template Example

```
template: "[{{analysis.config.candle_period}}] {{market}} on {{exchange}} is {{status}} ({{values.rsi}})"
```

This would generate a message like: `[1h] BTC/USDT on binance is hot (28.43921234)`

Sources: [docs/config.md:328-332]()

## Alert Decision Logic

The notification system determines when to send alerts based on several factors:

1. **Hot/Cold Thresholds**: Each indicator has configurable hot and cold thresholds that determine when an indicator is considered hot (potentially bullish) or cold (potentially bearish).

2. **Alert Frequency**: Can be set to:
   - `once`: Alert only when the indicator changes status (e.g., from neutral to hot)
   - `always`: Alert every time the indicator is evaluated and meets the criteria

3. **Alert Enabled**: Each indicator can have alerts individually enabled or disabled.

The decision logic is implemented in the `_indicator_message_templater` method in the `Notifier` class, which filters and formats notifications based on these settings.

```mermaid
flowchart TD
    A["Analyze indicators"] --> B["Indicator is hot/cold?"]
    B -->|No| C["No alert"]
    B -->|Yes| D["Alert enabled?"]
    D -->|No| C
    D -->|Yes| E["Check alert frequency"]
    E -->|"once"| F["Status changed since last analysis?"]
    F -->|No| C
    F -->|Yes| G["Send alert"]
    E -->|"always"| G
```

Sources: [app/notification.py:298-321]()

## Configuration Examples

### Basic Notification Setup

This example enables Telegram notifications:

```yaml
notifiers:
  telegram:
    required:
      token: "YOUR_TELEGRAM_BOT_TOKEN"
      chat_id: "YOUR_CHAT_ID"
    optional:
      parse_mode: html
      template: "{{exchange}}-{{market}}-{{indicator}}-{{indicator_number}} is {{status}}! ({{values}})"
```

### Multiple Notification Channels

This example configures both Telegram and Discord notifications:

```yaml
notifiers:
  telegram:
    required:
      token: "YOUR_TELEGRAM_BOT_TOKEN"
      chat_id: "YOUR_CHAT_ID"
    optional:
      parse_mode: html
      template: "{{exchange}}-{{market}}-{{indicator}}-{{indicator_number}} is {{status}}! ({{values}})"
  
  discord:
    required:
      webhook: "YOUR_DISCORD_WEBHOOK_URL"
      username: "CryptoSignal"
    optional:
      avatar: "https://example.com/avatar.png"
      template: "[{{analysis.config.candle_period}}] {{market}} on {{exchange}} is {{status}}"
```

### Custom Email Template

This example shows a custom email notification template:

```yaml
notifiers:
  gmail:
    required:
      username: "your_email@gmail.com"
      password: "your_password"
      destination_emails:
        - "your_email@gmail.com"
        - "another_email@example.com"
    optional:
      template: |
        Market: {{market}}
        Exchange: {{exchange}}
        Indicator: {{indicator}}
        Status: {{status}}
        Value: {{values}}
        Time period: {{analysis.config.candle_period}}
        Hot threshold: {{analysis.config.hot}}
        Cold threshold: {{analysis.config.cold}}
```

Sources: [docs/config.md:515-747]()

## Notification Workflow

The notification process follows these steps:

1. The system performs technical analysis on configured market pairs
2. Analysis results are passed to the `Notifier.notify_all()` method
3. For each notification channel, the system:
   - Checks if the channel is configured
   - Applies the message template to the analysis results
   - Filters alerts based on the alert decision logic
   - Sends formatted messages to the appropriate channels

```mermaid
sequenceDiagram
    participant B as "Behaviour System"
    participant N as "Notifier"
    participant T as "Templating Engine"
    participant C as "Notification Channels"
    
    B->>N: notify_all(analysis_results)
    loop For each notification channel
        N->>N: Check if channel is configured
        N->>T: Format message using template
        T->>N: Return formatted message
        loop For each indicator
            N->>N: Check if indicator is hot/cold
            N->>N: Check if alert should be sent
        end
        N->>C: Send notification
    end
```

Sources: [app/notification.py:94-107](), [app/notification.py:243-339]()

## Troubleshooting Notifications

If notifications are not working as expected, check the following:

1. **Configuration Validation**: Ensure all required parameters for your notification channels are correctly set.
2. **Alert Thresholds**: Verify that your indicator hot/cold thresholds are set to values that will trigger alerts.
3. **Alert Frequency**: If using `once` frequency, alerts will only be sent when the status changes.
4. **Alert Enabled**: Confirm that `alert_enabled` is set to `true` for indicators you want to receive alerts for.
5. **API Keys and Credentials**: Verify that API keys, tokens, and credentials for notification services are correct.
6. **Message Templates**: Ensure your custom templates use valid Jinja2 syntax with existing variables.

Sources: [app/notification.py:225-240]()

---

# Page: Technical Analysis System

# Technical Analysis System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [app/analysis.py](app/analysis.py)
- [app/behaviour.py](app/behaviour.py)

</details>



The Technical Analysis System is the core analytical engine of Crypto-Signal, responsible for processing cryptocurrency market data to identify potential trading opportunities through various technical indicators and analysis methods. This system processes historical price and volume data to generate trading signals that can trigger notifications when specific conditions are met.

For information about how the analysis is orchestrated, see [Behavior System](#4). For details on how historical data is retrieved, see [Exchange Integration](#5).

## Architecture Overview

The Technical Analysis System consists of three primary components:

1. **Strategy Analyzer** - The central coordinator that dispatches analysis tasks
2. **Analysis Components** - Three types of analysis tools:
   - **Indicators** - Tools that generate explicit trading signals (RSI, MACD, etc.)
   - **Informants** - Tools that provide market information without explicit signals (Moving Averages, etc.)
   - **Crossovers** - Tools that detect when indicators intersect
3. **Analysis Processing** - The workflow that executes analysis and generates results

### Technical Analysis System Components

```mermaid
graph TD
    SA["StrategyAnalyzer
    (analysis.py)"] --> ID["indicator_dispatcher()"]
    SA --> FD["informant_dispatcher()"]
    SA --> CD["crossover_dispatcher()"]
    
    ID --> I["Indicators
    (analyzers/indicators/)"]
    FD --> INF["Informants
    (analyzers/informants/)"]
    CD --> C["Crossovers
    (analyzers/crossover/)"]
    
    I --> I1["RSI.analyze()"]
    I --> I2["MACD.analyze()"]
    I --> I3["Momentum.analyze()"]
    I --> I4["StochasticRSI.analyze()"]
    I --> I5["MFI.analyze()"]
    I --> I6["OBV.analyze()"]
    I --> I7["Ichimoku.analyze()"]
    
    INF --> INF1["SMA.analyze()"]
    INF --> INF2["EMA.analyze()"]
    INF --> INF3["VWAP.analyze()"]
    INF --> INF4["Bollinger.analyze()"]
    INF --> INF5["OHLCV.analyze()"]
    
    C --> C1["CrossOver.analyze()"]
```

Sources: [app/analysis.py:15-73](), [README.md:12-21]()

## Strategy Analyzer

The `StrategyAnalyzer` class serves as the central coordination mechanism for all technical analysis operations. It provides three dispatcher methods that return dictionaries of analysis functions:

```mermaid
classDiagram
    class StrategyAnalyzer {
        +__init__()
        +indicator_dispatcher()
        +informant_dispatcher()
        +crossover_dispatcher()
    }
    
    class IndicatorDispatcher {
        +ichimoku: Ichimoku.analyze
        +macd: MACD.analyze
        +rsi: RSI.analyze
        +momentum: Momentum.analyze
        +mfi: MFI.analyze
        +stoch_rsi: StochasticRSI.analyze
        +obv: OBV.analyze
    }
    
    class InformantDispatcher {
        +sma: SMA.analyze
        +ema: EMA.analyze
        +vwap: VWAP.analyze
        +bollinger_bands: Bollinger.analyze
        +ohlcv: OHLCV.analyze
    }
    
    class CrossoverDispatcher {
        +std_crossover: CrossOver.analyze
    }
    
    StrategyAnalyzer -- IndicatorDispatcher: returns
    StrategyAnalyzer -- InformantDispatcher: returns
    StrategyAnalyzer -- CrossoverDispatcher: returns
```

Each dispatcher creates a mapping between a technical analysis method name and its corresponding implementation function. This design allows the system to dynamically select and execute various analysis methods based on configuration.

Sources: [app/analysis.py:24-73]()

## Analysis Components

### Indicators

Indicators are technical analysis tools that generate explicit trading signals based on mathematical calculations of price and/or volume data. CryptoSignal supports the following indicators:

| Indicator | Description | Signal Type |
|-----------|-------------|-------------|
| RSI (Relative Strength Index) | Measures the speed and change of price movements | Overbought/Oversold |
| MACD (Moving Average Convergence Divergence) | Shows the relationship between two moving averages of a security's price | Bullish/Bearish |
| Momentum | Measures the rate of change in price | Positive/Negative |
| Stochastic RSI | Combines Stochastic Oscillator and RSI | Overbought/Oversold |
| MFI (Money Flow Index) | Volume-weighted RSI | Overbought/Oversold |
| OBV (On-Balance Volume) | Relates volume to price change | Accumulation/Distribution |
| Ichimoku Cloud | Multiple components for identifying trend direction | Support/Resistance |

Each indicator analyzes historical market data and produces "hot" (buy) or "cold" (sell) signals based on configured thresholds.

Sources: [app/analysis.py:31-39](), [README.md:12-21]()

### Informants

Informants provide contextual market information without generating explicit trading signals. They include:

| Informant | Description | Primary Use |
|-----------|-------------|-------------|
| SMA (Simple Moving Average) | Average price over a period | Trend identification |
| EMA (Exponential Moving Average) | Weighted moving average giving more importance to recent prices | Trend identification |
| VWAP (Volume Weighted Average Price) | Average price weighted by volume | Price reference |
| Bollinger Bands | Price channels based on standard deviations | Volatility measure |
| OHLCV (Open, High, Low, Close, Volume) | Raw price and volume data | Market status |

Informants help traders understand market conditions and can be used in combination with indicators to make more informed trading decisions.

Sources: [app/analysis.py:51-57](), [README.md:12-21]()

### Crossovers

Crossovers detect when different indicators or informants intersect, which can signal potential changes in market trends. The primary crossover type in CryptoSignal is the standard crossover (`std_crossover`).

Sources: [app/analysis.py:69-72]()

## Analysis Workflow

The Technical Analysis System processes data through a sequence of steps coordinated by the `Behaviour` class:

```mermaid
flowchart TD
    HD["Historical Data
    (Behaviour._get_historical_data)"] -->|"Market Data"| IR["Indicator Results
    (Behaviour._get_indicator_results)"]
    
    HD -->|"Market Data"| FR["Informant Results
    (Behaviour._get_informant_results)"]
    
    IR -->|"Indicator Analysis"| ID["indicator_dispatcher"]
    ID -->|"Function Call"| IA["Indicator Analyzer
    (e.g., RSI.analyze())"]
    
    FR -->|"Informant Analysis"| FD["informant_dispatcher"]
    FD -->|"Function Call"| FA["Informant Analyzer
    (e.g., SMA.analyze())"]
    
    IA -->|"Results"| CR["Crossover Results
    (Behaviour._get_crossover_results)"]
    FA -->|"Results"| CR
    
    CR -->|"Crossover Analysis"| CD["crossover_dispatcher"]
    CD -->|"Function Call"| CA["Crossover Analyzer
    (CrossOver.analyze())"]
    
    CA -->|"Final Results"| TR["Trading Signals"]
```

This workflow shows how market data flows through the analysis system:

1. Historical data is retrieved for a specific market pair and time period
2. Data is passed to indicators and informants for initial analysis
3. Results from indicators and informants are combined for crossover analysis
4. Final results are used to generate trading signals based on configured thresholds

Sources: [app/behaviour.py:68-112](), [app/behaviour.py:115-225](), [app/behaviour.py:226-266]()

## Signal Generation Process

The system generates hot/cold signals through a multi-stage process:

1. **Data Collection**: Historical OHLCV (Open, High, Low, Close, Volume) data is retrieved via the Exchange Interface
2. **Indicator Analysis**: Technical indicators calculate values based on the historical data
3. **Threshold Comparison**: Results are compared against configured hot/cold thresholds
4. **Signal Generation**: When a threshold is crossed, a hot (buy) or cold (sell) signal is generated

A critical aspect of the signal generation is the configuration of thresholds in the `config.yml` file, which determines the sensitivity of the system's alerts.

```mermaid
flowchart LR
    MD["Market Data"] --> TA["Technical Analysis"]
    TA --> TV["Analysis Values"]
    TV --> TC{"Threshold Comparison"}
    
    CO["Configuration
    hot_thresh
    cold_thresh"] --> TC
    
    TC -->|"Value > hot_thresh"| HS["Hot Signal (Buy)"]
    TC -->|"Value < cold_thresh"| CS["Cold Signal (Sell)"]
    TC -->|"No threshold crossed"| NO["No Signal"]
    
    HS --> NT["Notification Trigger"]
    CS --> NT
```

Sources: [app/behaviour.py:115-166]()

## Integration with Other Systems

The Technical Analysis System integrates with several other components of the CryptoSignal application:

```mermaid
flowchart TD
    CS["Configuration System"] -->|"Indicator Settings"| TAS["Technical Analysis System"]
    
    TAS <-->|"Historical Data Request"| EI["Exchange Interface"]
    EI <-->|"Market Data"| EX["Cryptocurrency Exchanges"]
    
    TAS -->|"Analysis Results"| NS["Notification System"]
    NS -->|"Alerts"| NU["Notification Users
    (Email, Slack, etc.)"]
    
    TAS -->|"Analysis Results"| BS["Behaviour System"]
    BS -->|"Orchestration"| TAS
```

Key interactions include:

1. Receiving configuration settings from the Configuration System
2. Requesting historical market data from the Exchange Interface
3. Providing analysis results to the Notification System for alerting
4. Being orchestrated by the Behaviour System which controls the analysis workflow

This integration ensures that the Technical Analysis System functions as part of a cohesive trading assistant platform.

Sources: [app/behaviour.py:17-42](), [app/behaviour.py:44-66]()

## Supported Analysis Methods

CryptoSignal provides a comprehensive set of technical analysis methods. The full list of supported methods is defined in the dispatcher dictionaries in the `StrategyAnalyzer` class:

| Category | Methods |
|----------|---------|
| Indicators | ichimoku, macd, rsi, momentum, mfi, stoch_rsi, obv |
| Informants | sma, ema, vwap, bollinger_bands, ohlcv |
| Crossovers | std_crossover |

Each method is implemented as a separate class with an `analyze()` method that processes historical data and returns analysis results.

Sources: [app/analysis.py:31-39](), [app/analysis.py:51-57](), [app/analysis.py:69-72]()

## Extending the System

The Technical Analysis System is designed to be modular and extensible. New indicators, informants, or crossovers can be added by:

1. Creating a new class in the appropriate directory
2. Implementing the required `analyze()` method
3. Adding the new analysis method to the corresponding dispatcher dictionary

This modular design allows for ongoing enhancement of the system's analytical capabilities.

In conclusion, the Technical Analysis System provides a flexible and powerful framework for analyzing cryptocurrency markets and identifying potential trading opportunities through a variety of technical analysis methods.

---

# Page: Strategy Analyzer

# Strategy Analyzer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [app/analysis.py](app/analysis.py)
- [app/analyzers/crossover.py](app/analyzers/crossover.py)
- [app/outputs.py](app/outputs.py)

</details>



## Purpose and Scope

The Strategy Analyzer is a core component of the CryptoSignal Technical Analysis System. It serves as the central dispatcher responsible for coordinating all technical analysis operations. The Strategy Analyzer processes market data through different types of analytical tools and generates trading signals based on the results.

This document explains the architecture, functionality, and implementation of the Strategy Analyzer component. For information about specific technical indicators, see [Indicators](#3.2). For information about informants, see [Informants](#3.3). For information about crossovers, see [Crossovers](#3.4).

Sources: [app/analysis.py:15-22]()

## Architecture Overview

The Strategy Analyzer acts as a coordinator between the raw market data and specialized analysis components. It maintains dispatcher dictionaries that map analysis types to their corresponding implementation functions.

```mermaid
graph TD
    A["Historical Market Data"] --> B["StrategyAnalyzer"]
    
    B --> C["indicator_dispatcher()"]
    B --> D["informant_dispatcher()"]
    B --> E["crossover_dispatcher()"]
    
    C --> F["Indicators"]
    F --> F1["RSI"]
    F --> F2["MACD"]
    F --> F3["Momentum"]
    F --> F4["StochasticRSI"]
    F --> F5["MFI"]
    F --> F6["OBV"]
    F --> F7["Ichimoku"]
    
    D --> G["Informants"]
    G --> G1["SMA"]
    G --> G2["EMA"]
    G --> G3["VWAP"]
    G --> G4["Bollinger"]
    G --> G5["OHLCV"]
    
    E --> H["Crossovers"]
    H --> H1["CrossOver"]
    
    F --> I["Analysis Results"]
    G --> I
    H --> I
    
    I --> J["Hot/Cold Signals"]
```

**Figure: Strategy Analyzer Component Architecture**

Sources: [app/analysis.py:15-73]()

## Component Implementation

The Strategy Analyzer is implemented as a Python class with three main dispatcher methods that create mappings between analysis types and their implementation functions.

```mermaid
classDiagram
    class StrategyAnalyzer {
        +logger
        +__init__()
        +indicator_dispatcher()
        +informant_dispatcher()
        +crossover_dispatcher()
    }
    
    class IndicatorAnalyzers {
        <<interface>>
        +analyze()
    }
    
    class InformantAnalyzers {
        <<interface>>
        +analyze()
    }
    
    class CrossoverAnalyzers {
        <<interface>>
        +analyze()
    }
    
    StrategyAnalyzer --> IndicatorAnalyzers : dispatches to
    StrategyAnalyzer --> InformantAnalyzers : dispatches to
    StrategyAnalyzer --> CrossoverAnalyzers : dispatches to
    
    class Ichimoku {
        +analyze()
    }
    
    class MACD {
        +analyze()
    }
    
    class RSI {
        +analyze()
    }
    
    class SMA {
        +analyze()
    }
    
    class EMA {
        +analyze()
    }
    
    class CrossOver {
        +analyze()
    }
    
    IndicatorAnalyzers <|-- Ichimoku
    IndicatorAnalyzers <|-- MACD
    IndicatorAnalyzers <|-- RSI
    
    InformantAnalyzers <|-- SMA
    InformantAnalyzers <|-- EMA
    
    CrossoverAnalyzers <|-- CrossOver
```

**Figure: Strategy Analyzer Class Structure**

Sources: [app/analysis.py:15-73]()

## Dispatcher Mechanisms

The Strategy Analyzer uses three dispatcher methods to route analysis requests to the appropriate analytical tools.

### Indicator Dispatcher

The indicator dispatcher maps technical indicator names to their corresponding analysis functions. Indicators generate trading signals based on price and volume data.

```
indicator_dispatcher() → {
    'ichimoku': ichimoku.Ichimoku().analyze,
    'macd': macd.MACD().analyze,
    'rsi': rsi.RSI().analyze,
    'momentum': momentum.Momentum().analyze,
    'mfi': mfi.MFI().analyze,
    'stoch_rsi': stoch_rsi.StochasticRSI().analyze,
    'obv': obv.OBV().analyze
}
```

Sources: [app/analysis.py:24-41]()

### Informant Dispatcher

The informant dispatcher maps informant names to their corresponding analysis functions. Informants provide market information but don't directly generate trading signals.

```
informant_dispatcher() → {
    'sma': sma.SMA().analyze,
    'ema': ema.EMA().analyze,
    'vwap': vwap.VWAP().analyze,
    'bollinger_bands': bollinger_bands.Bollinger().analyze,
    'ohlcv': ohlcv.OHLCV().analyze
}
```

Sources: [app/analysis.py:44-59]()

### Crossover Dispatcher

The crossover dispatcher maps crossover strategy names to their corresponding analysis functions. Crossovers detect when indicators cross each other, which can signal potential trading opportunities.

```
crossover_dispatcher() → {
    'std_crossover': crossover.CrossOver().analyze
}
```

Sources: [app/analysis.py:62-73]()

## Data Flow

The Strategy Analyzer processes data from exchanges and distributes it to the appropriate analysis components. Each component returns a result, which is then combined to form hot/cold signals.

```mermaid
sequenceDiagram
    participant BH as "Behaviour"
    participant SA as "StrategyAnalyzer"
    participant ID as "Indicator Classes"
    participant IFD as "Informant Classes"
    participant CD as "Crossover Classes"
    participant OP as "Output"
    
    BH->>SA: Create StrategyAnalyzer instance
    SA->>SA: Initialize logger
    
    BH->>SA: Request indicator_dispatcher()
    SA-->>BH: Return indicator mapping
    BH->>ID: Call analyze() with market data
    ID-->>BH: Return indicator results
    
    BH->>SA: Request informant_dispatcher()
    SA-->>BH: Return informant mapping
    BH->>IFD: Call analyze() with market data
    IFD-->>BH: Return informant results
    
    BH->>SA: Request crossover_dispatcher()
    SA-->>BH: Return crossover mapping
    BH->>CD: Call analyze() with indicator results
    CD-->>BH: Return crossover results
    
    BH->>OP: Format and output results
```

**Figure: Strategy Analyzer Data Flow**

Sources: [app/analysis.py:15-73](), [app/analyzers/crossover.py:11-48]()

## Result Structure

The analysis results from each component are structured as pandas DataFrames containing the calculated values and boolean flags indicating whether signals are "hot" (buy signal) or "cold" (sell signal).

For example, in the crossover analyzer:

```python
combined_data['is_hot'] = combined_data[key_indicator_name] > combined_data[crossed_indicator_name]
combined_data['is_cold'] = combined_data[key_indicator_name] < combined_data[crossed_indicator_name]
```

These results are then processed by the output system to generate formatted messages for the user.

Sources: [app/analyzers/crossover.py:45-46](), [app/outputs.py:25-105]()

## Result Output

The analysis results are processed by the output system, which formats them for display. The output can highlight hot and cold signals with different colors in the CLI output.

```mermaid
graph TD
    A["Analysis Results"] --> B["Output System"]
    B --> C["CLI Output"]
    B --> D["CSV Output (Deprecated)"]
    B --> E["JSON Output (Deprecated)"]
    
    C --> F["Formatted CLI Message"]
    F --> G["Normal Values"]
    F --> H["Hot Values (Red)"]
    F --> I["Cold Values (Cyan)"]
```

**Figure: Output Processing for Analysis Results**

Sources: [app/outputs.py:25-105]()

## Output Format Example

For each market pair, the analysis results are formatted and displayed. Here's a typical CLI output structure:

```
MARKET_PAIR:
    
INDICATORS:
    RSI #0: 42.31 
    MACD #0: -0.00012345/0.00005678 
    
INFORMANTS:
    SMA #0: 0.00123456 
    EMA #0: 0.00123789 
    
CROSSOVERS:
    STD_CROSSOVER #0: 0.00123456/0.00123789 
```

Hot signals (buy indicators) are displayed in red, while cold signals (sell indicators) are displayed in cyan.

Sources: [app/outputs.py:25-105]()

## Integration with Behavior System

The Strategy Analyzer integrates with the Behavior System, which orchestrates the entire analysis process. The Behavior System:

1. Retrieves market data from exchanges
2. Uses the Strategy Analyzer to dispatch analysis tasks
3. Collects and processes the results
4. Sends notifications if configured thresholds are met

For more details on how the Behavior System integrates with the Strategy Analyzer, see [Behavior System](#4).

Sources: [app/analysis.py:15-73]()

---

# Page: Indicators

# Indicators

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [app/analyzers/__init__.py](app/analyzers/__init__.py)
- [app/analyzers/indicators/__init__.py](app/analyzers/indicators/__init__.py)
- [app/analyzers/indicators/ichimoku.py](app/analyzers/indicators/ichimoku.py)
- [app/analyzers/indicators/macd.py](app/analyzers/indicators/macd.py)
- [app/analyzers/indicators/obv.py](app/analyzers/indicators/obv.py)
- [app/analyzers/indicators/stoch_rsi.py](app/analyzers/indicators/stoch_rsi.py)
- [app/analyzers/informants/__init__.py](app/analyzers/informants/__init__.py)
- [app/analyzers/informants/ohlcv.py](app/analyzers/informants/ohlcv.py)
- [app/analyzers/informants/vwap.py](app/analyzers/informants/vwap.py)

</details>



## Purpose and Scope

This document details the Indicators subsystem within CryptoSignal's Technical Analysis framework. Indicators are specialized analytical tools that process historical market data to generate trading signals, specifically identifying potential buy ("hot") or sell ("cold") opportunities. This page focuses on the available indicators, their implementation, and how they generate signals. For information about the Strategy Analyzer that orchestrates these indicators, see [Strategy Analyzer](#3.1). For information about Informants that provide supportive market data, see [Informants](#3.3). For information about Crossovers that detect when indicators intersect, see [Crossovers](#3.4).

Sources: [app/analyzers/indicators/__init__.py]()

## Overview of Indicators

CryptoSignal implements several common technical analysis indicators, each designed to identify different market conditions and generate trading signals. These indicators form a critical component of the Technical Analysis System shown in the system architecture.

### Indicator List and Purpose

| Indicator | Purpose | Signal Type |
|-----------|---------|-------------|
| RSI | Measures momentum by comparing the magnitude of recent gains to recent losses | Overbought/Oversold |
| Stochastic RSI | Applies the stochastic oscillator formula to RSI values | Overbought/Oversold |
| MACD | Trend-following momentum indicator showing relationship between two moving averages | Trend/Momentum |
| Momentum | Measures the rate of price change over time | Momentum |
| MFI | Money Flow Index; volume-weighted RSI | Overbought/Oversold |
| OBV | On-Balance Volume; relates volume to price change | Volume Trend |
| Ichimoku Cloud | Multiple component indicator showing support/resistance, momentum and trend direction | Trend/Support/Resistance |

Sources: [app/analyzers/indicators/__init__.py]()

## Indicator Architecture

### Class Hierarchy and Structure

```mermaid
classDiagram
    class "IndicatorUtils" {
        +convert_to_dataframe(historical_data)
    }
    
    class "RSI" {
        +analyze(historical_data, period_count, signal, hot_thresh, cold_thresh)
    }
    
    class "StochasticRSI" {
        +analyze(historical_data, period_count, signal, hot_thresh, cold_thresh)
    }
    
    class "MACD" {
        +analyze(historical_data, signal, hot_thresh, cold_thresh)
    }
    
    class "Momentum" {
        +analyze(historical_data, period_count, signal, hot_thresh, cold_thresh)
    }
    
    class "MFI" {
        +analyze(historical_data, period_count, signal, hot_thresh, cold_thresh)
    }
    
    class "OBV" {
        +analyze(historical_data, signal, hot_thresh, cold_thresh)
    }
    
    class "Ichimoku" {
        +analyze(historical_data, signal, hot_thresh, cold_thresh)
    }
    
    IndicatorUtils <|-- RSI
    IndicatorUtils <|-- StochasticRSI
    IndicatorUtils <|-- MACD
    IndicatorUtils <|-- Momentum
    IndicatorUtils <|-- MFI
    IndicatorUtils <|-- OBV
    IndicatorUtils <|-- Ichimoku
```

All indicators in CryptoSignal inherit from the `IndicatorUtils` class, which provides common utilities like converting historical data to pandas DataFrames. Each indicator class implements an `analyze` method that processes historical market data and returns analysis results with signals.

Sources: [app/analyzers/indicators/stoch_rsi.py](), [app/analyzers/indicators/macd.py](), [app/analyzers/indicators/ichimoku.py](), [app/analyzers/indicators/obv.py]()

## Signal Generation Process

### How Indicators Process Data

```mermaid
flowchart TD
    A["Historical OHLCV Data"] --> B["Convert to DataFrame\n(IndicatorUtils.convert_to_dataframe)"]
    B --> C["Calculate Indicator Values\n(Using TA-Lib or custom algorithm)"]
    C --> D["Apply Hot/Cold Thresholds\n(Generate is_hot/is_cold flags)"]
    D --> E["Return DataFrame with\nIndicator Values and Signals"]
    
    subgraph "Input Parameters"
        F["hot_thresh\n(Buy threshold)"]
        G["cold_thresh\n(Sell threshold)"]
        H["period_count\n(Lookback period)"]
        I["signal\n(Which value to check)"]
    end
    
    F --> D
    G --> D
    H --> C
    I --> D
```

Each indicator takes historical OHLCV (Open, High, Low, Close, Volume) data and processes it through these general steps:

1. Convert the historical data to a pandas DataFrame
2. Calculate the specific indicator values using TA-Lib or custom algorithms
3. Apply the hot/cold thresholds to generate trading signals
4. Return a DataFrame containing both the indicator values and signals

Sources: [app/analyzers/indicators/stoch_rsi.py:13-56](), [app/analyzers/indicators/macd.py:12-37]()

## Available Indicators

### Stochastic RSI

The Stochastic RSI combines two momentum oscillators—Stochastic and RSI—to create a more sensitive indicator that helps identify overbought and oversold conditions.

#### Implementation Details:

```mermaid
flowchart TD
    A["Historical Data"] --> B["Calculate RSI\n(period_count*2)"]
    B --> C["Calculate Stochastic RSI\n(Min/Max normalization over period_count)"]
    C --> D["Calculate slow_k\n(3-period SMA of Stoch RSI)"]
    D --> E["Calculate slow_d\n(3-period SMA of slow_k)"]
    E --> F["Apply Thresholds\n(is_hot when below hot_thresh)\n(is_cold when above cold_thresh)"]
```

The Stochastic RSI indicator:
- Calculates RSI using double the period count
- Normalizes RSI values based on their min/max over the specified period
- Calculates slow_k and slow_d values as moving averages
- Generates a buy signal when the indicator falls below the hot threshold
- Generates a sell signal when the indicator rises above the cold threshold

Default parameter: period_count=14 (resulting in a 28-period RSI calculation)

Sources: [app/analyzers/indicators/stoch_rsi.py:13-56]()

### MACD (Moving Average Convergence Divergence)

MACD is a trend-following momentum indicator that shows the relationship between two moving averages of a security's price.

#### Implementation Details:

The MACD indicator:
- Uses TA-Lib's MACD implementation
- Returns three components: MACD line, signal line, and histogram
- Generates a buy signal when the MACD line rises above the hot threshold
- Generates a sell signal when the MACD line falls below the cold threshold

Sources: [app/analyzers/indicators/macd.py:12-37]()

### Ichimoku Cloud

The Ichimoku Cloud is a comprehensive indicator that defines support and resistance, identifies trend direction, gauges momentum, and provides trading signals.

#### Implementation Details:

```mermaid
flowchart TD
    A["Historical Data"] --> B["Calculate Tenkan-sen\n(9-period avg of high+low)"]
    A --> C["Calculate Kijun-sen\n(26-period avg of high+low)"]
    A --> D["Calculate Leading Span B\n(52-period avg of high+low)"]
    B --> E["Calculate Leading Span A\n((Tenkan-sen + Kijun-sen)/2)"]
    
    E --> F["Apply Thresholds\nHot when:\n- Leading Span A > Leading Span B\n- Price > Leading Span A\nCold when:\n- Leading Span A < Leading Span B\n- Price < Leading Span A"]
    C --> F
    D --> F
```

The Ichimoku Cloud indicator:
- Calculates four main components:
  - Tenkan-sen (Conversion Line): 9-period average of high+low
  - Kijun-sen (Base Line): 26-period average of high+low
  - Senkou Span A (Leading Span A): Average of Tenkan-sen and Kijun-sen
  - Senkou Span B (Leading Span B): 52-period average of high+low
- Uses a complex signal generation logic based on the relationship between price and the cloud components

Sources: [app/analyzers/indicators/ichimoku.py:13-94]()

### OBV (On-Balance Volume)

OBV is a momentum indicator that uses volume flow to predict changes in stock price.

#### Implementation Details:

The OBV indicator:
- Uses TA-Lib's OBV implementation
- Calculates cumulative volume adjusted by price direction
- Generates a buy signal when the OBV value rises above the hot threshold
- Generates a sell signal when the OBV value falls below the cold threshold

Sources: [app/analyzers/indicators/obv.py:12-39]()

## Common Interface and Hot/Cold Signals

All indicators follow a standard interface pattern that makes them easily interchangeable and configurable:

```python
def analyze(self, historical_data, [indicator-specific params], 
            signal=['default_signal'], hot_thresh=None, cold_thresh=None):
    # Calculate indicator values
    # ...
    
    # Apply hot/cold thresholds
    indicator_values['is_hot'] = indicator_values[signal[0]] {comparison} hot_thresh
    indicator_values['is_cold'] = indicator_values[signal[0]] {comparison} cold_thresh
    
    return indicator_values
```

Where `{comparison}` is typically `>` for trending indicators (MACD, OBV) and `<` for oscillators (RSI, Stochastic RSI) when determining hot signals, and the opposite for cold signals.

The Strategy Analyzer uses these hot/cold flags to determine when to generate trade signals.

Sources: [app/analyzers/indicators/stoch_rsi.py:13-56](), [app/analyzers/indicators/macd.py:12-37](), [app/analyzers/indicators/obv.py:12-39]()

## Extending with Custom Indicators

To add a new indicator to CryptoSignal, you need to:

1. Create a new Python file in the `app/analyzers/indicators/` directory
2. Implement a class that inherits from `IndicatorUtils`
3. Implement the `analyze` method with the standard interface
4. Add the indicator to the `__init__.py` file

The new indicator will be automatically integrated with the Strategy Analyzer system.

For example, to add a simple "Price ROC (Rate of Change)" indicator:

```python
class ROC(IndicatorUtils):
    def analyze(self, historical_data, period_count=10,
                signal=['roc'], hot_thresh=None, cold_thresh=None):
        """Performs a Rate of Change analysis on the historical data
        
        Args:
            historical_data (list): A matrix of historical OHCLV data.
            period_count (int, optional): Defaults to 10. The period for ROC calculation.
            signal (list, optional): Defaults to roc. The indicator line to check hot/cold against.
            hot_thresh (float, optional): Defaults to None. The threshold at which this might be
                good to purchase.
            cold_thresh (float, optional): Defaults to None. The threshold at which this might be
                good to sell.
                
        Returns:
            pandas.DataFrame: A dataframe containing the indicators and hot/cold values.
        """
        
        dataframe = self.convert_to_dataframe(historical_data)
        roc_values = abstract.ROC(dataframe, timeperiod=period_count).to_frame()
        roc_values.rename(columns={0: 'roc'}, inplace=True)
        
        if roc_values[signal[0]].shape[0]:
            roc_values['is_hot'] = roc_values[signal[0]] > hot_thresh
            roc_values['is_cold'] = roc_values[signal[0]] < cold_thresh
            
        return roc_values
```

Sources: [app/analyzers/indicators/stoch_rsi.py:13-56](), [app/analyzers/indicators/macd.py:12-37]()

---

# Page: Informants

# Informants

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [app/analyzers/__init__.py](app/analyzers/__init__.py)
- [app/analyzers/indicators/__init__.py](app/analyzers/indicators/__init__.py)
- [app/analyzers/indicators/mfi.py](app/analyzers/indicators/mfi.py)
- [app/analyzers/indicators/momentum.py](app/analyzers/indicators/momentum.py)
- [app/analyzers/indicators/obv.py](app/analyzers/indicators/obv.py)
- [app/analyzers/indicators/rsi.py](app/analyzers/indicators/rsi.py)
- [app/analyzers/informants/__init__.py](app/analyzers/informants/__init__.py)
- [app/analyzers/informants/bollinger_bands.py](app/analyzers/informants/bollinger_bands.py)
- [app/analyzers/informants/ohlcv.py](app/analyzers/informants/ohlcv.py)

</details>



## Purpose and Scope

This document details the Informants subsystem within CryptoSignal's Technical Analysis System. Unlike [Indicators](3.2) which generate trading signals through hot/cold values, Informants provide market information that contextualizes those signals without making direct trading recommendations. For information about how indicators generate signals, see [Indicators](3.2), and for information about detecting when indicators cross each other, see [Crossovers](3.4).

## Overview

Informants are analytical tools that calculate and return statistical measurements about market data to provide context for technical analysis. They serve as informational components that help traders understand market conditions but don't generate explicit buy/sell signals.

```mermaid
flowchart TD
    A["Historical Market Data"] --> B["Strategy Analyzer"]
    B --> C["Informants"]
    C --> D["SMA"]
    C --> E["EMA"] 
    C --> F["VWAP"]
    C --> G["Bollinger Bands"]
    C --> H["OHLCV"]
    
    D --> I["Informational Results"]
    E --> I
    F --> I
    G --> I
    H --> I
    
    I --> J["Combined Analysis Results"]
    
    style B stroke-width:2px
    style C stroke-width:2px
    style I stroke-width:2px
```

Sources: [app/analyzers/informants/__init__.py:1-7]()

## Available Informants

CryptoSignal supports the following informant types:

| Informant | Description | Primary Use |
|-----------|-------------|-------------|
| Bollinger Bands | Upper/middle/lower bands based on standard deviations from SMA | Volatility and potential reversal points |
| EMA | Exponential Moving Average | Trend identification with more weight on recent prices |
| SMA | Simple Moving Average | Basic trend identification |
| VWAP | Volume Weighted Average Price | Price levels with volume consideration |
| OHLCV | Open, High, Low, Close, Volume | Raw market data for reference |

Sources: [app/analyzers/informants/__init__.py:1-7]()

## Implementation Architecture

Informants share a common structure and inheritance pattern with other analysis tools in CryptoSignal.

```mermaid
classDiagram
    class IndicatorUtils {
        +convert_to_dataframe()
    }
    
    class Bollinger {
        +analyze(historical_data, period_count)
    }
    
    class OHLCV {
        +analyze(historical_data, period_count)
    }
    
    class SMA {
        +analyze(historical_data, period_count)
    }
    
    class EMA {
        +analyze(historical_data, period_count)
    }
    
    class VWAP {
        +analyze(historical_data, period_count)
    }
    
    IndicatorUtils <|-- Bollinger
    IndicatorUtils <|-- OHLCV
    IndicatorUtils <|-- SMA
    IndicatorUtils <|-- EMA
    IndicatorUtils <|-- VWAP
```

Sources: [app/analyzers/informants/bollinger_bands.py:14-54](), [app/analyzers/informants/ohlcv.py:6-19]()

### Key Differences Between Informants and Indicators

Understanding the difference between Informants and Indicators is crucial:

```mermaid
flowchart TD
    subgraph "Indicators"
        A1["Input: OHLCV Data"] --> B1["Calculate Indicator Value"]
        B1 --> C1["Compare Against Thresholds"]
        C1 --> D1["Output: Values + Hot/Cold Signals"]
    end
    
    subgraph "Informants"
        A2["Input: OHLCV Data"] --> B2["Calculate Informant Value"]
        B2 --> D2["Output: Values Only (No Signals)"]
    end
```

Sources: [app/analyzers/indicators/rsi.py:12-41](), [app/analyzers/informants/bollinger_bands.py:14-54]()

Key differences:
1. **Output Structure**: Informants return calculated values without hot/cold signal determinations
2. **Purpose**: Informants provide market context rather than trading signals
3. **Implementation**: Informants lack threshold comparison logic that indicators use to determine signals

## Detailed Informant Implementations

### Bollinger Bands

Bollinger Bands calculate upper and lower bands at standard deviations from a simple moving average.

```mermaid
flowchart TD
    A["Input: Historical OHLCV Data"] --> B["Convert to DataFrame"]
    B --> C["Prepare DataFrame with NaN Values"]
    C --> D["Extract Close Prices"]
    D --> E["Calculate Bollinger Bands with Tulipy"]
    E --> F["Populate DataFrames with Values"]
    F --> G["Output: DataFrame with Upper/Middle/Lower Bands"]
```

Source: [app/analyzers/informants/bollinger_bands.py:14-54]()

Key implementation details:
- Uses the Tulipy library for Bollinger Bands calculation
- Default period is 21 data points
- Returns upper, middle, and lower bands in a pandas DataFrame
- Does not include hot/cold signal determinations

### OHLCV

The simplest informant that just returns the raw market data in a structured format.

Source: [app/analyzers/informants/ohlcv.py:6-19]()

## Usage in System

Informants are used by the Strategy Analyzer component as part of the overall technical analysis process:

```mermaid
sequenceDiagram
    participant B as "Behaviour System"
    participant SA as "Strategy Analyzer"
    participant IF as "Informants"
    participant DB as "Market Data"
    
    B->>DB: Retrieve historical market data
    B->>SA: Analyze market data
    SA->>IF: Process with informants
    IF->>IF: Calculate informant values
    IF-->>SA: Return informant results
    SA-->>B: Return combined analysis
```

Sources: [app/analyzers/informants/bollinger_bands.py:14-54](), [app/analyzers/informants/ohlcv.py:6-19]()

## Integration with Other Subsystems

Informants are one of three types of analysis tools in the Strategy Analyzer subsystem:

1. **Indicators**: Generate trading signals (hot/cold values)
2. **Informants**: Provide market information without signals
3. **Crossovers**: Detect when indicators cross each other

The Strategy Analyzer combines results from all three types to provide comprehensive market analysis.

## Extending Informants

To create a new informant:

1. Create a new class in the `app/analyzers/informants/` directory
2. Inherit from `IndicatorUtils`
3. Implement the `analyze()` method
4. Add the module name to `__all__` in `app/analyzers/informants/__init__.py`

The implementation should follow the pattern of converting historical data to a DataFrame, calculating the informant values, and returning the result DataFrame.

---

# Page: Crossovers

# Crossovers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [app/analysis.py](app/analysis.py)
- [app/analyzers/crossover.py](app/analyzers/crossover.py)
- [app/outputs.py](app/outputs.py)

</details>



## Purpose and Scope

This document describes the Crossovers subsystem of CryptoSignal, which detects when one technical indicator crosses over another. Crossovers are a key component of the Technical Analysis System alongside Indicators and Informants. While Indicators (covered in [Indicators](#3.2)) generate standalone trading signals and Informants (covered in [Informants](#3.3)) provide market information, Crossovers specifically analyze the relationship between two different indicators or informants to generate trading signals when one crosses above or below the other.

## What are Crossovers?

In technical analysis, a crossover occurs when one indicator line crosses another indicator line, or when an indicator crosses a predefined threshold. Crossovers are significant because they often signal potential trend changes or confirmation of existing trends. For example, when a faster-moving average crosses above a slower-moving average, it may indicate a bullish trend reversal.

Sources: [app/analyzers/crossover.py:1-11]()

## Crossover Architecture

The Crossover system in CryptoSignal integrates with the Strategy Analyzer through a dispatcher mechanism, similar to how indicators and informants are implemented.

```mermaid
flowchart TD
    A["StrategyAnalyzer"]
    B["CrossoverDispatcher"]
    C["CrossOver.analyze()"]
    D["key_indicator"]
    E["crossed_indicator"]
    F["Analysis Results"]

    A --> B
    B --> C
    D --> C
    E --> C
    C --> F

    subgraph "Input Data"
        D
        E
    end

    subgraph "Processing"
        C
    end

    subgraph "Output"
        F["Combined DataFrame with:\n- Key indicator values\n- Crossed indicator values\n- is_hot signals\n- is_cold signals"]
    end
```

The Crossover system depends on data from other indicators or informants as inputs. It compares these inputs to generate signals when one crosses the other.

Sources: [app/analysis.py:62-73](), [app/analyzers/crossover.py:11-28]()

## Implementation Details

### CrossOver Class

The CrossOver implementation is relatively straightforward compared to other technical indicators. It primarily compares two existing indicator values rather than performing complex calculations on raw market data.

```mermaid
classDiagram
    class CrossOver {
        +analyze(key_indicator, key_signal, key_indicator_index, crossed_indicator, crossed_signal, crossed_indicator_index)
    }
    class IndicatorUtils {
        +get_historical_data(market_pair, exchange)
        +convert_to_dataframe(historical_data)
        +other_utility_methods()
    }
    
    CrossOver --|> IndicatorUtils : inherits
```

The CrossOver class inherits from IndicatorUtils, which provides common functionality for all technical analysis tools in the system.

Sources: [app/analyzers/crossover.py:11-13]()

### The analyze Method

The core functionality is in the `analyze` method which:

1. Takes two indicators (and their configuration parameters) as input
2. Renames the columns in each to include their respective indices
3. Combines the data into a single DataFrame
4. Determines crossover conditions:
   - `is_hot` = when key_indicator > crossed_indicator
   - `is_cold` = when key_indicator < crossed_indicator

```mermaid
flowchart TD
    A["Input: Two indicator DataFrames"] --> B["Rename columns to include indices"]
    B --> C["Concatenate DataFrames"]
    C --> D["Remove rows with missing values"]
    D --> E["Calculate is_hot and is_cold signals"]
    E --> F["Return combined DataFrame"]
    
    subgraph "Determine Signals"
        E1["is_hot = key > crossed"]
        E2["is_cold = key < crossed"]
        E --> E1
        E --> E2
    end
```

Sources: [app/analyzers/crossover.py:12-48]()

## Integration with the Strategy Analyzer

The Strategy Analyzer accesses the Crossover functionality through a dispatcher mechanism:

```mermaid
flowchart LR
    A["StrategyAnalyzer"] --> B["crossover_dispatcher()"]
    B --> C{{"dispatcher dictionary"}}
    C --> D["'std_crossover': CrossOver().analyze"]
    
    style C stroke-dasharray: 5 5
```

This dispatcher pattern allows the Strategy Analyzer to dynamically select and execute the appropriate crossover analysis based on configuration.

Sources: [app/analysis.py:62-73]()

## Data Processing Workflow

The data processing flow for crossovers follows these steps:

```mermaid
sequenceDiagram
    participant SA as StrategyAnalyzer
    participant CD as CrossoverDispatcher
    participant CO as CrossOver
    participant DF as DataFrame

    SA->>CD: Request crossover analysis
    CD->>CO: Call analyze with parameters
    CO->>CO: Create indexed indicator names
    CO->>CO: Copy and rename indicator columns
    CO->>DF: Concatenate DataFrames
    CO->>DF: Remove rows with NaN values
    CO->>DF: Calculate is_hot (key > crossed)
    CO->>DF: Calculate is_cold (key < crossed)
    CO->>SA: Return combined DataFrame
```

Sources: [app/analyzers/crossover.py:12-48]()

## Output Interpretation

The Crossover analysis returns a DataFrame containing:

1. The values of both indicators being compared (renamed to include their indices)
2. Boolean columns `is_hot` and `is_cold` indicating crossover conditions

The output system has special handling for crossover results in the CLI output:

```
Market Pair:
    crossovers:	
        std_crossover #0: key_value/crossed_value
```

Where:
- `key_value` is the value of the key indicator
- `crossed_value` is the value of the crossed indicator
- Values are color-coded:
  - Red for "hot" signals (key > crossed)
  - Cyan for "cold" signals (key < crossed)
  - Normal color for neither

Sources: [app/outputs.py:59-86](), [app/outputs.py:127-148]()

## Example Usage

A typical use case for crossovers is comparing moving averages:
- Short-term EMA crossing above long-term EMA → Bullish signal
- Short-term EMA crossing below long-term EMA → Bearish signal

For example, comparing a 9-period EMA (key indicator) with a 21-period EMA (crossed indicator):
- When 9 EMA > 21 EMA → `is_hot` = True (possible buy signal)
- When 9 EMA < 21 EMA → `is_cold` = True (possible sell signal)

## Limitations and Considerations

When using crossovers, it's important to note:

1. Crossovers only compare the most recent values of indicators
2. False signals can occur in choppy or sideways markets
3. The system only detects that a crossover has occurred, not necessarily the precise moment it happened

## Summary

The Crossover subsystem provides a simple but effective way to compare different indicators and generate trading signals based on their relationship to each other. It integrates with the broader Technical Analysis System and follows similar patterns to the Indicators and Informants subsystems.

---

# Page: Behavior System

# Behavior System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [app/app.py](app/app.py)
- [app/behaviour.py](app/behaviour.py)

</details>



The Behavior System is the core orchestration mechanism in CryptoSignal that coordinates the technical analysis process. It sits at the heart of the application, managing the flow of data from exchanges to analysis tools and ultimately to notification channels. This document explains the architecture, components, and execution flow of the Behavior System.

For information about how the Behavior System is configured, see [Configuration System](#2). For details on the technical analysis it coordinates, see [Technical Analysis System](#3).

## Overview

The Behavior System serves as the central coordinator in CryptoSignal. Its primary responsibilities include:

1. Retrieving market data from cryptocurrency exchanges
2. Dispatching data to the Strategy Analyzer for technical analysis
3. Collecting analysis results and formatting them for output
4. Triggering notifications when configured conditions are met

```mermaid
graph TD
    A["Configuration"] --> B["Behaviour"]
    B --> C["Exchange Interface"]
    C --> D["Cryptocurrency Exchanges"]
    D --> C
    C --> B
    B --> E["Strategy Analyzer"]
    E --> F["Indicators"]
    E --> G["Informants"]
    E --> H["Crossovers"]
    B --> I["Notifier"]
    I --> J["Notification Channels"]
    
    B -->|"outputs"| K["Analysis Results"]
```

Title: Behavior System Component Interactions

Sources: [app/behaviour.py:17-42](), [app/app.py:32-36]()

## System Architecture

The Behavior System is implemented through the `Behaviour` class, which connects to other major components of the system. It maintains no persistent state between analysis runs, functioning instead as a coordinator of the analysis workflow.

```mermaid
classDiagram
    class Behaviour {
        +indicator_conf
        +informant_conf
        +crossover_conf
        +exchange_interface
        +strategy_analyzer
        +notifier
        +output
        +run(market_pairs, output_mode)
        -_test_strategies(market_data, output_mode)
        -_get_indicator_results(exchange, market_pair)
        -_get_informant_results(exchange, market_pair)
        -_get_crossover_results(new_result)
        -_get_historical_data(market_pair, exchange, candle_period)
        -_get_analysis_result(dispatcher, indicator, dispatcher_args, market_pair)
    }
    Behaviour --> StrategyAnalyzer
    Behaviour --> ExchangeInterface
    Behaviour --> Notifier
    Behaviour --> Output
```

Title: Behavior Class Structure

Sources: [app/behaviour.py:17-42]()

### Core Components

1. **Behaviour Class**: The central class that implements the Behavior System logic
2. **Exchange Interface**: Provides access to market data from cryptocurrency exchanges
3. **Strategy Analyzer**: Performs technical analysis on the market data
4. **Notifier**: Handles sending alerts when analysis results meet specified criteria
5. **Output**: Formats and displays analysis results in the console

Sources: [app/behaviour.py:17-42](), [app/app.py:29-36]()

## Execution Flow

The Behavior System follows a clear execution flow, starting from the main application loop and flowing through the analysis process.

```mermaid
sequenceDiagram
    participant App
    participant Behaviour
    participant ExchangeInterface
    participant StrategyAnalyzer
    participant Notifier
    
    App->>Behaviour: run(market_pairs, output_mode)
    Behaviour->>ExchangeInterface: get_exchange_markets(markets)
    ExchangeInterface-->>Behaviour: market_data
    
    loop For each exchange and market pair
        Behaviour->>ExchangeInterface: get_historical_data(market_pair, exchange, candle_period)
        ExchangeInterface-->>Behaviour: historical_data
        
        Behaviour->>StrategyAnalyzer: Process indicators
        StrategyAnalyzer-->>Behaviour: indicator_results
        
        Behaviour->>StrategyAnalyzer: Process informants
        StrategyAnalyzer-->>Behaviour: informant_results
        
        Behaviour->>StrategyAnalyzer: Process crossovers
        StrategyAnalyzer-->>Behaviour: crossover_results
        
        Behaviour->>Behaviour: Format and display results
    end
    
    Behaviour->>Notifier: notify_all(results)
    Behaviour-->>App: Return control
```

Title: Behavior System Execution Flow

Sources: [app/behaviour.py:44-66](), [app/app.py:38-41]()

### Main Application Loop

The Behavior System runs within a continuous loop in the main application. At each iteration:

1. The `run()` method is called with configured market pairs and output mode
2. Analysis is performed on all specified market pairs
3. Results are displayed and notifications sent if thresholds are crossed
4. The system sleeps for the configured interval before the next analysis cycle

Sources: [app/app.py:38-41]()

### Analysis Process

The `run()` method orchestrates the entire analysis process:

1. Retrieves market data for specified market pairs (or all available pairs if none specified)
2. Calls `_test_strategies()` to analyze each market pair
3. Sends notifications based on analysis results

Sources: [app/behaviour.py:44-66]()

## Strategy Testing Process

The `_test_strategies()` method is the core of the analysis functionality. It processes each exchange and market pair, gathering results from different types of analysis.

```mermaid
flowchart TD
    A["_test_strategies()"] --> B["Loop through exchanges"]
    B --> C["Loop through market pairs"]
    C --> D["_get_indicator_results()"]
    C --> E["_get_informant_results()"]
    C --> F["_get_crossover_results()"]
    C --> G["Format results for output"]
    A --> H["Return all results"]
```

Title: Strategy Testing Process Flow

Sources: [app/behaviour.py:68-112]()

For each market pair, the system:

1. Retrieves indicator results using `_get_indicator_results()`
2. Retrieves informant results using `_get_informant_results()`
3. Calculates crossover results using `_get_crossover_results()`
4. Formats and displays results according to the configured output mode

The analyzed data is organized in a nested dictionary structure:
```
{
  exchange_name: {
    market_pair: {
      'indicators': {...},
      'informants': {...},
      'crossovers': {...}
    }
  }
}
```

Sources: [app/behaviour.py:68-112]()

## Data Collection

The Behavior System collects historical market data through the Exchange Interface component. This data is then cached to minimize redundant requests during analysis.

### Historical Data Retrieval

The `_get_historical_data()` method handles retrieving OHLCV (Open, High, Low, Close, Volume) data from exchanges:

```mermaid
flowchart TD
    A["_get_historical_data()"] --> B["Call exchange_interface.get_historical_data()"]
    B --> C{"Success?"}
    C -->|"Yes"| D["Return historical data"]
    C -->|"No"| E["Handle error"]
    E --> F["Log error message"]
    E --> G["Return empty list"]
```

Title: Historical Data Retrieval Process

Sources: [app/behaviour.py:269-311]()

The method includes comprehensive error handling for various failure scenarios:
- Retry errors (too many failed attempts)
- Exchange errors (bad data from exchange)
- Value errors (invalid data formats)
- Attribute errors (unexpected data structure)

Sources: [app/behaviour.py:269-311]()

## Analysis Execution

The Behavior System delegates the actual technical analysis to the Strategy Analyzer component, which provides three main types of analysis:

1. **Indicators**: Technical indicators that generate trading signals (e.g., RSI, MACD)
2. **Informants**: Market information providers that don't generate signals (e.g., SMA, EMA)
3. **Crossovers**: Analysis of when different indicators cross each other

### Indicator Processing

The `_get_indicator_results()` method:
1. Gets the indicator dispatcher from the Strategy Analyzer
2. Iterates through configured indicators
3. Retrieves historical data for each indicator's candle period
4. Dispatches analysis to the appropriate function
5. Returns results with the indicator's configuration

```mermaid
flowchart TD
    A["_get_indicator_results()"] --> B["Get indicator_dispatcher from strategy_analyzer"]
    B --> C["Loop through configured indicators"]
    C --> D{"Indicator enabled?"}
    D -->|"No"| C
    D -->|"Yes"| E["Get historical data for candle period"]
    E --> F{"Historical data available?"}
    F -->|"No"| C
    F -->|"Yes"| G["Prepare analysis arguments"]
    G --> H["Call _get_analysis_result()"]
    H --> I["Store results with configuration"]
    I --> C
    A --> J["Return all indicator results"]
```

Title: Indicator Processing Flow

Sources: [app/behaviour.py:115-169]()

### Informant Processing

The `_get_informant_results()` method works similarly to indicator processing, but for informants:
1. Gets the informant dispatcher from the Strategy Analyzer
2. Iterates through configured informants
3. Retrieves historical data for each informant's candle period
4. Dispatches analysis to the appropriate function
5. Returns results with the informant's configuration

Sources: [app/behaviour.py:172-223]()

### Crossover Processing

The `_get_crossover_results()` method processes crossovers between indicators and informants:
1. Gets the crossover dispatcher from the Strategy Analyzer
2. Iterates through configured crossovers
3. Retrieves the key indicator and crossed indicator results
4. Dispatches analysis to the appropriate function
5. Returns results with the crossover's configuration

Sources: [app/behaviour.py:226-266]()

## Integration with Other Systems

The Behavior System integrates with several other key components of CryptoSignal:

| Component | Integration Point | Purpose |
|-----------|-------------------|---------|
| Configuration System | Constructor | Receives indicator, informant, and crossover configurations |
| Exchange Interface | Constructor & Methods | Retrieves market data and historical OHLCV data |
| Strategy Analyzer | Constructor & Methods | Performs technical analysis on market data |
| Notifier | Constructor & Methods | Sends alerts when analysis results meet criteria |
| Output | Constructor | Formats and displays analysis results |

Sources: [app/behaviour.py:21-41](), [app/app.py:32-36]()

## Error Handling

The Behavior System implements comprehensive error handling to ensure the application continues running even when encountering issues with exchanges or data formats. Key error handling areas include:

1. **Historical Data Retrieval**: Catches and logs exceptions from exchange connections
2. **Analysis Execution**: Handles errors in technical analysis calculations
3. **Indicator/Informant/Crossover Availability**: Checks if requested analysis types exist

This approach ensures that problems with one market pair or exchange don't prevent analysis of others.

Sources: [app/behaviour.py:269-311](), [app/behaviour.py:313-337]()

## Summary

The Behavior System is the orchestration layer of CryptoSignal, coordinating the flow of data from exchanges through analysis tools to output and notification channels. It manages the complexities of retrieving market data, applying technical analysis, and generating trading signals, all while maintaining a robust error handling approach that ensures application stability.

For more detailed information about the execution flow and scheduling, see [Main Loop & Execution Flow](#4.1). For details on how market data is retrieved and processed, see [Data Collection Process](#4.2).

---

# Page: Main Loop & Execution Flow

# Main Loop & Execution Flow

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [app/app.py](app/app.py)
- [app/behaviour.py](app/behaviour.py)

</details>



This document explains the main execution loop of CryptoSignal and details how analysis is triggered. It covers the initialization of core components, the main application loop, and the execution flow within each analysis cycle. For information about the data collection process specifically, see [Data Collection Process](#4.2).

## Overview

CryptoSignal operates through a continuous loop mechanism that periodically performs technical analysis on configured cryptocurrency pairs and notifies users when specific conditions are met. The main loop is responsible for orchestrating all system components, from data collection to analysis and notification.

```mermaid
flowchart TD
    A["main() function"] --> B["Initialize Configuration"]
    B --> C["Setup Logging"]
    C --> D["Initialize Exchange Interface"]
    D --> E["Initialize Notifier"]
    E --> F["Initialize Behaviour"]
    F --> G["Enter Main Loop"]
    G --> H["Run Behaviour"]
    H --> I["Sleep for update_interval"]
    I --> G
```

Sources: [app/app.py:17-41]()

## Application Initialization

The application starts with the initialization of several core components:

1. **Configuration**: Loads settings from configuration files and environment variables
2. **Logging**: Sets up the logging system based on configuration
3. **Exchange Interface**: Creates an interface to interact with cryptocurrency exchanges
4. **Notifier**: Initializes notification services
5. **Behaviour**: Sets up the main behavior engine that orchestrates the analysis process

```mermaid
sequenceDiagram
    participant "Main App" as App
    participant "Configuration" as Config
    participant "Exchange Interface" as Exchange
    participant "Notifier" as Notify
    participant "Behaviour" as Behavior

    App->>Config: Create Configuration object
    Config-->>App: Return settings
    App->>App: Configure logging
    App->>Exchange: Initialize ExchangeInterface(config.exchanges)
    App->>Notify: Initialize Notifier(config.notifiers)
    App->>Behavior: Initialize Behaviour(config, exchange_interface, notifier)
    App->>App: Enter main loop
```

Sources: [app/app.py:20-36]()

## Main Loop Implementation

The main execution loop is implemented in `app.py`. It's a simple infinite loop that:

1. Calls the behaviour's `run()` method with configured market pairs and output mode
2. Logs a sleep message
3. Sleeps for a configured interval
4. Repeats

This creates a periodic analysis cycle that runs at the frequency defined by the `update_interval` setting.

```python
while True:
    behaviour.run(settings['market_pairs'], settings['output_mode'])
    logger.info("Sleeping for %s seconds", settings['update_interval'])
    time.sleep(settings['update_interval'])
```

The loop continues indefinitely until interrupted (e.g., by a keyboard interrupt), at which point the system exits cleanly.

Sources: [app/app.py:38-41](), [app/app.py:43-47]()

## Behaviour Run Execution Flow

When the main loop calls `behaviour.run()`, it triggers a complete analysis cycle. This is the most complex part of the execution flow and consists of several stages:

```mermaid
flowchart TD
    A["behaviour.run()"] --> B["Log Start"]
    B --> C["Validate Market Pairs"]
    C --> D["Get Exchange Markets"]
    D --> E["Test Strategies"]
    E --> F1["Get Indicator Results"]
    E --> F2["Get Informant Results"]
    E --> F3["Get Crossover Results"]
    F1 --> G["Notify Results"]
    F2 --> G
    F3 --> G
```

Sources: [app/behaviour.py:44-65]()

### Step 1: Market Data Retrieval

The first step in the behavior run is to retrieve market data for the specified market pairs (or all available pairs if none are specified):

1. Log the start of analysis
2. Check if market pairs are configured
3. Retrieve exchange markets data using `exchange_interface.get_exchange_markets()`

This establishes what market pairs will be analyzed in the current cycle.

Sources: [app/behaviour.py:52-61]()

### Step 2: Strategy Testing

After retrieving market data, the behavior executes the `_test_strategies()` method, which analyzes each market pair on each exchange:

```mermaid
flowchart TD
    A["_test_strategies()"] --> B["Initialize results dictionary"]
    B --> C["For each exchange"]
    C --> D["For each market pair"]
    D --> E1["Get indicator results"]
    D --> E2["Get informant results"]
    D --> E3["Get crossover results"]
    E1 --> F["Output results"]
    E2 --> F
    E3 --> F
    F --> D
    D --> C
```

Sources: [app/behaviour.py:68-112]()

For each market pair, the system:

1. Retrieves historical data (OHLCV) for each configured time period
2. Runs indicator analysis (technical indicators that generate signals)
3. Runs informant analysis (provides market information without signals)
4. Runs crossover analysis (detects when indicators cross each other)
5. Outputs results according to the configured output mode

### Step 3: Historical Data Retrieval

Historical data retrieval is a critical sub-process handled by the `_get_historical_data()` method:

```mermaid
sequenceDiagram
    participant "Behaviour" as B
    participant "Exchange Interface" as EI
    
    B->>B: _get_historical_data(market_pair, exchange, candle_period)
    B->>EI: get_historical_data(market_pair, exchange, candle_period)
    alt Success
        EI-->>B: Return OHLCV data
    else Error
        EI-->>B: Raise exception
        B->>B: Log error and continue
    end
```

The system includes error handling for various failure scenarios:
- Too many retries (RetryError)
- Exchange errors (ExchangeError)
- Invalid data (ValueError)
- Other errors (AttributeError)

Sources: [app/behaviour.py:269-311]()

### Step 4: Analysis Execution

Each type of analysis (indicators, informants, crossovers) has its own method to handle execution:

1. `_get_indicator_results()`: Processes technical indicators that generate trade signals
2. `_get_informant_results()`: Processes informants that provide market information
3. `_get_crossover_results()`: Processes crossovers between different indicators

Each of these methods follows a similar pattern:
- Get the appropriate dispatcher from the strategy analyzer
- Initialize results data structure
- For each enabled analysis component, retrieve necessary data and execute analysis
- Collect and return results

Sources: [app/behaviour.py:115-266]()

### Step 5: Notification

The final step in each analysis cycle is notification. After all analysis is complete, the results are passed to the notifier:

```python
self.notifier.notify_all(new_result)
```

This triggers notifications through all configured channels if any signals meet the threshold criteria.

Sources: [app/behaviour.py:65]()

## Analysis Execution Detail

Let's look more closely at how a single analysis component is executed:

```mermaid
flowchart TD
    A["Start Analysis"] --> B["Retrieve Historical Data"]
    B --> C{Historical Data Available?}
    C -->|Yes| D["Prepare Analysis Arguments"]
    C -->|No| E["Skip Analysis"]
    D --> F["Call Analysis Function"]
    F --> G{Success?}
    G -->|Yes| H["Store Results"]
    G -->|No| I["Log Error and Continue"]
    H --> J["Next Analysis"]
    I --> J
```

The system caches historical data by candle period to avoid redundant data retrieval when multiple indicators use the same timeframe.

Sources: [app/behaviour.py:115-169]()

## Error Handling

The execution flow includes robust error handling to ensure the main loop continues running even when errors occur:

1. **Application Level**: Catches KeyboardInterrupt to exit cleanly
2. **Behavior Level**: Logs errors but continues execution
3. **Analysis Level**: Handles errors for each individual analysis component
4. **Data Retrieval Level**: Handles exchange errors, retry errors, and invalid data

This multi-layered approach ensures that failures in one part of the system don't bring down the entire application.

Sources: [app/app.py:43-47](), [app/behaviour.py:269-311](), [app/behaviour.py:313-337]()

## Complete Execution Flow

Here's a comprehensive view of the entire execution flow from application start to completion of an analysis cycle:

```mermaid
sequenceDiagram
    participant App
    participant Config as Configuration
    participant Ex as Exchange Interface
    participant Beh as Behaviour
    participant SA as Strategy Analyzer
    participant Not as Notifier

    App->>Config: Load configuration
    App->>Ex: Initialize exchange interface
    App->>Not: Initialize notifier
    App->>Beh: Initialize behaviour
    
    loop Every update_interval
        App->>Beh: run(market_pairs, output_mode)
        Beh->>Ex: get_exchange_markets()
        Ex-->>Beh: Return market data
        
        Beh->>Beh: _test_strategies()
        
        loop For each exchange and market pair
            Beh->>Ex: get_historical_data()
            Ex-->>Beh: Return OHLCV data
            
            Beh->>SA: Get indicator dispatcher
            Beh->>Beh: _get_indicator_results()
            
            Beh->>SA: Get informant dispatcher
            Beh->>Beh: _get_informant_results()
            
            Beh->>SA: Get crossover dispatcher
            Beh->>Beh: _get_crossover_results()
            
            Beh->>App: Output results
        end
        
        Beh->>Not: notify_all(results)
        Not-->>Not: Send notifications if thresholds met
        
        App->>App: Sleep for update_interval
    end
```

Sources: [app/app.py:17-41](), [app/behaviour.py:44-65](), [app/behaviour.py:68-112]()

## Key Components in the Execution Flow

| Component | Class/Function | Purpose |
|-----------|--------------|---------|
| Main Application | `main()` in `app.py` | Entry point that sets up components and runs the main loop |
| Configuration | `Configuration` | Loads and provides access to system configuration |
| Exchange Interface | `ExchangeInterface` | Provides methods to interact with cryptocurrency exchanges |
| Behaviour | `Behaviour` | Orchestrates the analysis process |
| Strategy Analyzer | `StrategyAnalyzer` | Provides dispatchers for technical analysis functions |
| Notifier | `Notifier` | Handles notifications when signals meet thresholds |

Sources: [app/app.py:17-41](), [app/behaviour.py:17-42]()

## Summary

The main execution loop of CryptoSignal follows these steps:
1. Initialize all system components
2. Enter an infinite loop that:
   - Retrieves market data
   - Analyzes each market pair using indicators, informants, and crossovers
   - Notifies users when significant signals are detected
   - Sleeps for a configured interval
   - Repeats

This design allows for periodic, automated technical analysis of cryptocurrency markets with configurable analysis components and notification thresholds.

---

# Page: Data Collection Process

# Data Collection Process

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [app/behaviour.py](app/behaviour.py)
- [app/exchange.py](app/exchange.py)

</details>



This document explains how CryptoSignal collects market data from cryptocurrency exchanges, which is the foundation for all technical analysis performed by the system. The data collection process involves retrieving market data and historical OHLCV (Open, High, Low, Close, Volume) data from supported exchanges via the CCXT library.

For information about how this data is analyzed, see [Technical Analysis System](#3) and for details on the historical data retrieval mechanisms, see [Historical Data Retrieval](#5.2).

## Overview

The data collection process in CryptoSignal has two main components:

1. **Market Data Collection** - Retrieves available markets and pairs from the configured exchanges
2. **Historical Data Retrieval** - Fetches OHLCV data for specific market pairs over a defined timeframe

These processes are orchestrated by the Behaviour system and executed through the Exchange Interface, which provides a unified way to interact with multiple cryptocurrency exchanges.

```mermaid
flowchart TD
    A["Behaviour.run()"] --> B["get_exchange_markets()"]
    B --> C["Exchange API Calls"]
    C --> D["Market Data"]
    A --> E["_test_strategies()"]
    E --> F["_get_historical_data()"]
    F --> G["exchange_interface.get_historical_data()"]
    G --> H["Historical OHLCV Data"]
    H --> I["Technical Analysis"]
    
    subgraph "Exchange Interface"
        C
        G
    end
    
    subgraph "Data Processing"
        I
    end
```

Sources: [app/behaviour.py:44-65](), [app/exchange.py:41-112]()

## Data Collection Architecture

The data collection process is primarily managed by two main classes:

1. **Behaviour** - Orchestrates the analysis process, including data collection
2. **ExchangeInterface** - Provides methods to interact with cryptocurrency exchanges

The Exchange Interface initializes connections to all enabled exchanges using the CCXT library, which provides a standardized way to interact with different cryptocurrency exchanges through a unified API.

```mermaid
classDiagram
    class Behaviour {
        +run(market_pairs, output_mode)
        -_test_strategies(market_data, output_mode)
        -_get_historical_data(market_pair, exchange, candle_period)
        -_get_indicator_results(exchange, market_pair)
        -_get_informant_results(exchange, market_pair)
    }
    
    class ExchangeInterface {
        +get_exchange_markets(exchanges, markets)
        +get_historical_data(market_pair, exchange, time_unit, start_date, max_periods)
    }
    
    class CCXT {
        +exchanges
        +fetch_ohlcv()
        +load_markets()
    }
    
    Behaviour --> ExchangeInterface: uses
    ExchangeInterface --> CCXT: uses
    CCXT --> "Cryptocurrency Exchanges": connects to
```

Sources: [app/behaviour.py:17-42](), [app/exchange.py:13-39]()

## Market Data Collection

The market data collection process begins when the `run` method in the `Behaviour` class is called. This method retrieves market data for all configured exchanges or specific market pairs.

### Process Flow

1. The `run` method is called with optional market pairs
2. It calls `get_exchange_markets` on the Exchange Interface
3. For each enabled exchange, the method loads all markets or filters for specified markets
4. The resulting market data is returned as a dictionary indexed by exchange and market pair

```mermaid
sequenceDiagram
    participant B as "Behaviour"
    participant E as "ExchangeInterface"
    participant CCXT as "CCXT Library"
    participant Ex as "Exchanges"
    
    B->>B: "run(market_pairs, output_mode)"
    B->>E: "get_exchange_markets(markets=market_pairs)"
    E->>CCXT: "load_markets()"
    CCXT->>Ex: "API Request"
    Ex-->>CCXT: "Market Data"
    CCXT-->>E: "Market Data"
    
    loop For each exchange
        E->>E: "Filter markets if specified"
        E->>E: "Respect exchange rate limits"
    end
    
    E-->>B: "Return exchange_markets dictionary"
    B->>B: "Process market data for analysis"
```

Sources: [app/behaviour.py:44-59](), [app/exchange.py:115-151]()

### Market Data Structure

The market data returned by `get_exchange_markets` is structured as follows:

```
{
    "exchange_name": {
        "market_pair": {
            // Market details
        },
        // More market pairs
    },
    // More exchanges
}
```

This structure allows the system to iterate through each exchange and market pair for subsequent data collection and analysis.

Sources: [app/behaviour.py:76-82](), [app/exchange.py:135-150]()

## Historical Data Retrieval

After collecting market data, the system retrieves historical OHLCV data for each market pair, which is used for technical analysis.

### Process Flow

1. For each indicator and informant configuration, the system checks if historical data for the specified candle period is already cached
2. If not cached, it calls `_get_historical_data` which in turn calls `exchange_interface.get_historical_data`
3. The Exchange Interface retrieves OHLCV data from the exchange using the CCXT library
4. The data is returned as a list of lists containing timestamp, open, high, low, close, and volume values

```mermaid
flowchart TD
    A["_get_indicator_results()"] --> B{"Historical data\nin cache?"}
    B -- "No" --> C["_get_historical_data()"]
    B -- "Yes" --> D["Use cached data"]
    C --> E["exchange_interface.get_historical_data()"]
    E --> F["Calculate start_date if not provided"]
    F --> G["CCXT fetch_ohlcv()"]
    G --> H["Sort data by timestamp"]
    H --> I["Return historical data"]
    I --> J["Cache data"]
    J --> K["Perform analysis"]
    D --> K
```

Sources: [app/behaviour.py:115-169](), [app/behaviour.py:269-311](), [app/exchange.py:41-112]()

### Historical Data Parameters

The `get_historical_data` method in the Exchange Interface accepts several important parameters:

| Parameter | Type | Description |
|-----------|------|-------------|
| market_pair | string | Symbol pair to operate on (e.g., "BTC/USDT") |
| exchange | string | Exchange to fetch data from |
| time_unit | string | Timeframe for candles (e.g., "5m", "1h", "1d") |
| start_date | int, optional | Timestamp in milliseconds for starting point |
| max_periods | int, optional | Maximum number of time periods to fetch (default: 100) |

If `start_date` is not provided, the system calculates it based on the `time_unit` and `max_periods` parameters, ensuring that enough historical data is retrieved for analysis.

Sources: [app/exchange.py:41-96]()

## Data Caching and Processing

To optimize performance and reduce API calls, CryptoSignal implements a simple caching mechanism for historical data.

### Caching Mechanism

1. A `historical_data_cache` dictionary is created for each analysis run
2. The cache is indexed by candle periods (e.g., "5m", "1h")
3. Before requesting data from an exchange, the system checks if the required data is already in the cache
4. If found, the cached data is used; otherwise, new data is fetched and stored in the cache

This caching mechanism is implemented separately for indicators and informants:

```mermaid
flowchart TD
    A["_get_indicator_results()"] --> B["Initialize historical_data_cache"]
    A --> C["Loop through each indicator configuration"]
    C --> D{"Is candle_period\nin cache?"}
    D -- "No" --> E["_get_historical_data()"]
    D -- "Yes" --> F["Use cached data"]
    E --> G["Store in cache"]
    G --> H["Use for analysis"]
    F --> H
    
    I["_get_informant_results()"] --> J["Initialize historical_data_cache"]
    I --> K["Loop through each informant configuration"]
    K --> L{"Is candle_period\nin cache?"}
    L -- "No" --> M["_get_historical_data()"]
    L -- "Yes" --> N["Use cached data"]
    M --> O["Store in cache"]
    O --> P["Use for analysis"]
    N --> P
```

Sources: [app/behaviour.py:126-148](), [app/behaviour.py:183-204]()

## Error Handling

The data collection process includes robust error handling to manage various issues that may occur when interacting with cryptocurrency exchanges.

### Retry Mechanism

Both `get_historical_data` and `get_exchange_markets` methods in the Exchange Interface use the `@retry` decorator from the tenacity library, which automatically retries the operation if a network error occurs, up to 3 attempts.

```python
@retry(retry=retry_if_exception_type(ccxt.NetworkError), stop=stop_after_attempt(3))
```

Sources: [app/exchange.py:41](), [app/exchange.py:115]()

### Exception Handling

The `_get_historical_data` method in the Behaviour class handles several types of exceptions:

1. **RetryError**: When too many retry attempts fail
2. **ExchangeError**: When the exchange supplies bad data
3. **ValueError**: When invalid data is encountered
4. **AttributeError**: When something unexpected goes wrong

In all these cases, the system logs the error and skips the problematic market pair, allowing the analysis to continue with other pairs.

Sources: [app/behaviour.py:282-310]()

## Integration with Analysis System

After collecting the necessary data, the system integrates it with the analysis components to generate trading signals.

### Data Flow to Analysis

1. Historical data is collected and cached as described above
2. The data is passed to indicator, informant, and crossover analysis functions
3. Results from these analyses are combined into a structured result dictionary
4. This dictionary is then used for notifications and output

```mermaid
flowchart TD
    A["Historical Data"] --> B["_get_indicator_results()"]
    A --> C["_get_informant_results()"]
    B --> D["Indicator Results"]
    C --> E["Informant Results"]
    D --> F["_get_crossover_results()"]
    E --> F
    F --> G["Crossover Results"]
    D --> H["Combined Analysis Results"]
    E --> H
    G --> H
    H --> I["Notification System"]
    H --> J["Output System"]
```

Sources: [app/behaviour.py:67-112]()

## Rate Limiting

To respect exchange API limits and avoid being blocked, CryptoSignal implements rate limiting between requests.

After each request to an exchange, the system pauses for a duration determined by the exchange's rate limit:

```python
time.sleep(self.exchanges[exchange].rateLimit / 1000)
```

This ensures that the system does not exceed the rate limits imposed by cryptocurrency exchanges.

Sources: [app/exchange.py:110](), [app/exchange.py:149]()

---

# Page: Exchange Integration

# Exchange Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [app/exchange.py](app/exchange.py)

</details>



## Purpose and Scope

This page documents the Exchange Integration system within CryptoSignal, which is responsible for connecting to cryptocurrency exchanges and retrieving market data for technical analysis. The Exchange Integration layer serves as a critical bridge between external exchange APIs and internal analysis components, enabling CryptoSignal to fetch historical price data across multiple exchanges.

For specific details on supported exchanges, see [Supported Exchanges](#5.1), and for detailed information on how historical data is retrieved and cached, see [Historical Data Retrieval](#5.2).

## Architecture Overview

The Exchange Integration system is built around the `ExchangeInterface` class, which provides a unified interface to interact with multiple cryptocurrency exchanges through the CCXT library. This architecture allows CryptoSignal to support over 500 coins across exchanges like Bittrex, Binance, Bitfinex, Coinbase, and Gemini.

### Exchange Integration Architecture

```mermaid
flowchart TB
    subgraph "CryptoSignal"
        B["Behaviour System"]
        C["Exchange Interface"]
        D["Strategy Analyzer"]
    end

    E["CCXT Library"]
    
    subgraph "External Exchanges"
        F1["Binance API"]
        F2["Bittrex API"]
        F3["Coinbase API"]
        F4["Bitfinex API"]
        F5["Gemini API"]
        F6["Other Exchanges..."]
    end
    
    B -->|"Requests market data"| C
    C -->|"Uses"| E
    E -->|"Standardized API calls"| F1
    E -->|"Standardized API calls"| F2
    E -->|"Standardized API calls"| F3
    E -->|"Standardized API calls"| F4
    E -->|"Standardized API calls"| F5
    E -->|"Standardized API calls"| F6
    
    F1 -->|"OHLCV Data"| E
    F2 -->|"OHLCV Data"| E
    F3 -->|"OHLCV Data"| E
    F4 -->|"OHLCV Data"| E
    F5 -->|"OHLCV Data"| E
    F6 -->|"OHLCV Data"| E
    
    E -->|"Normalized Data"| C
    C -->|"Returns processed data"| B
    B -->|"Passes data for analysis"| D
```

Sources: [app/exchange.py:1-152](), [README.md:9-10]()

## ExchangeInterface Class

The `ExchangeInterface` class is the central component that abstracts away the complexity of interacting with different exchange APIs. It leverages the CCXT library to provide a consistent interface regardless of the underlying exchange.

### Class Structure and Initialization

```mermaid
classDiagram
    class ExchangeInterface {
        +logger: StructLogger
        +exchanges: dict
        +__init__(exchange_config)
        +get_historical_data(market_pair, exchange, time_unit, start_date, max_periods)
        +get_exchange_markets(exchanges, markets)
    }
    
    ExchangeInterface --> "CCXT Exchange Instances"
```

The `ExchangeInterface` is initialized with an exchange configuration dictionary that specifies which exchanges to enable and any required API credentials.

Sources: [app/exchange.py:13-38]()

### Key Methods

The `ExchangeInterface` class provides two primary methods for interaction with exchanges:

1. **get_historical_data**: Retrieves OHLCV (Open, High, Low, Close, Volume) data for a specific market pair from an exchange.
2. **get_exchange_markets**: Retrieves market data for all symbol pairs from configured exchanges.

#### Data Flow for Historical Data Retrieval

```mermaid
sequenceDiagram
    participant B as "Behaviour System"
    participant E as "ExchangeInterface"
    participant C as "CCXT Library"
    participant X as "Exchange API"
    
    B->>E: get_historical_data(market_pair, exchange, time_unit)
    E->>E: Validate timeframe support
    E->>E: Calculate start_date if not provided
    E->>C: fetch_ohlcv(market_pair, timeframe, since)
    C->>X: Standardized API request
    X->>C: OHLCV data response
    C->>E: Raw historical data
    E->>E: Sort data by timestamp
    E->>E: Apply rate limiting
    E->>B: Return processed historical data
```

Sources: [app/exchange.py:42-112]()

## CCXT Integration

CryptoSignal uses the [CCXT (CryptoCurrency eXchange Trading) library](https://github.com/ccxt/ccxt) to provide a unified interface to multiple cryptocurrency exchanges. This integration abstracts away the differences between exchange APIs and provides a consistent way to:

1. Load market data
2. Fetch historical OHLCV data
3. Handle exchange-specific rate limits
4. Standardize error handling

### Exchange Initialization Process

```mermaid
flowchart TD
    A["ExchangeInterface.__init__"] -->|"For each exchange in config"| B{"Exchange enabled?"}
    B -->|"Yes"| C["Create ccxt exchange instance"]
    B -->|"No"| D["Skip exchange"]
    C --> E["Store in self.exchanges dictionary"]
    E --> F["Next exchange in config"]
```

Sources: [app/exchange.py:17-38]()

## Historical Data Retrieval

The `get_historical_data` method is responsible for fetching OHLCV data from exchanges. It includes several important features:

1. **Timeframe Validation**: Checks if the requested time unit (e.g., '5m', '1h', '1d') is supported by the exchange.
2. **Dynamic Start Date Calculation**: If no start date is provided, it calculates one based on the requested time unit and maximum periods.
3. **Retry Logic**: Uses the `tenacity` library to retry operations in case of network errors.
4. **Rate Limiting**: Respects exchange-specific rate limits to avoid being blocked.

### Time Unit Processing

The system supports various time units for historical data:
- 'm': minutes
- 'h': hours
- 'd': days
- 'w': weeks
- 'M': months
- 'y': years

The code parses these time units to calculate appropriate time deltas when determining start dates for historical data queries.

Sources: [app/exchange.py:42-112]()

## Market Data Retrieval

The `get_exchange_markets` method retrieves market data for all configured exchanges or a specific subset. This data includes information about available trading pairs and their properties.

### Market Filtering Process

```mermaid
flowchart TD
    A["get_exchange_markets"] -->|"For each exchange"| B["Load all markets"]
    B --> C{"Specific markets requested?"}
    C -->|"Yes"| D["Filter to requested markets only"]
    C -->|"No"| E["Keep all markets"]
    D --> F["Log missing markets"]
    E --> G["Apply rate limiting"]
    F --> G
    G --> H["Return exchange markets dictionary"]
```

Sources: [app/exchange.py:116-151]()

## Error Handling and Resilience

The Exchange Integration system incorporates several mechanisms to handle errors and ensure resilient operation:

1. **Retry Mechanism**: Both main methods use the `@retry` decorator from the `tenacity` library to automatically retry operations that fail due to network errors, up to three attempts.

2. **Error Logging**: Comprehensive logging using the `structlog` library to record errors and significant events.

3. **Validation**: Checks for supported timeframes and validates returned data to prevent downstream processing errors.

### Example of Error Handling in Historical Data Retrieval

```
- Validate that timeframe is supported by exchange
- Try to fetch data with retry decorator active
- Check if returned data is empty
- Handle exceptions appropriately with logging
- Implement rate limiting to prevent API throttling
```

Sources: [app/exchange.py:41-112](), [app/exchange.py:115-151]()

## Rate Limiting

To prevent being rate-limited or banned by exchanges, CryptoSignal respects the rate limits specified by each exchange. This is handled in two ways:

1. **CCXT Rate Limiting**: When initializing exchange instances, the `enableRateLimit` option is set to `True`, allowing CCXT to handle basic rate limiting.

2. **Manual Delays**: After each API call, the code adds delays based on the exchange's specified rate limit:
   ```python
   time.sleep(self.exchanges[exchange].rateLimit / 1000)
   ```

Sources: [app/exchange.py:30-32](), [app/exchange.py:110](), [app/exchange.py:149]()

## Integration with Other Components

The Exchange Integration system connects with other CryptoSignal components:

1. **Behaviour System**: Requests market data and historical data for analysis.
2. **Strategy Analyzer**: Receives the historical data for technical indicator calculations.
3. **Configuration System**: Provides the exchange configuration for initialization.

### System Integration Diagram

```mermaid
flowchart LR
    subgraph "Configuration System"
        A["Exchange Configuration"]
    end
    
    subgraph "Exchange Integration"
        B["ExchangeInterface"]
    end
    
    subgraph "Behaviour System"
        C["Behaviour"]
    end
    
    subgraph "Analysis"
        D["Strategy Analyzer"]
        E["Indicators/Informants"]
    end
    
    subgraph "Notification"
        F["Notifier"]
    end
    
    A -->|"Initialize with"| B
    C -->|"Request data"| B
    B -->|"Provide historical data"| C
    C -->|"Pass data for analysis"| D
    D -->|"Calculate indicators"| E
    E -->|"Return signals"| D
    D -->|"Pass signals"| C
    C -->|"Trigger alerts"| F
```

Sources: [app/exchange.py:13-38]()

## Summary

The Exchange Integration system provides a robust and flexible interface for CryptoSignal to interact with various cryptocurrency exchanges. By leveraging the CCXT library and implementing additional features like retry logic, dynamic time period handling, and rate limiting, it ensures reliable access to market data for technical analysis.

The system's modular design allows for easy addition of new exchanges and customization of data retrieval parameters, making it a key component in CryptoSignal's architecture.

---

# Page: Supported Exchanges

# Supported Exchanges

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [app/exchange.py](app/exchange.py)

</details>



This document details the cryptocurrency exchanges that CryptoSignal can connect to for retrieving market data and performing technical analysis. For information about how historical data is retrieved from these exchanges, see [Historical Data Retrieval](#5.2).

## Exchange Integration Architecture

CryptoSignal integrates with cryptocurrency exchanges through the `ExchangeInterface` class, which leverages the CCXT library (Cryptocurrency Exchange Trading Toolkit). This architecture allows CryptoSignal to support numerous exchanges without implementing exchange-specific code.

```mermaid
classDiagram
    class ExchangeInterface {
        +dict exchanges
        +"__init__(exchange_config)"
        +"get_historical_data(market_pair, exchange, time_unit, start_date, max_periods)"
        +"get_exchange_markets(exchanges, markets)"
    }
    
    class ccxt {
        +"binance()"
        +"bittrex()"
        +"coinbase()"
        +"gemini()"
        +"bitfinex()"
        +"others..."
    }
    
    ExchangeInterface --> ccxt : "uses"
    ccxt --> "ExchangeAPIs" : "connects to"
```

Sources: [app/exchange.py:13-39]()

The `ExchangeInterface` class dynamically initializes connections to enabled exchanges based on the user's configuration:

```mermaid
flowchart TD
    ConfigYML["config.yml\nexchange_config"] --> ExchangeInit["ExchangeInterface.__init__()"]
    ExchangeInit --> ForEachExchange["For each exchange\nin config"]
    ForEachExchange --> IsEnabled["exchange.enabled?"]
    IsEnabled -->|"Yes"| CreateExchange["getattr(ccxt, exchange)()"]
    CreateExchange --> StoreExchange["self.exchanges[exchange.id] = new_exchange"]
    IsEnabled -->|"No"| SkipExchange["Skip exchange"]
```

Sources: [app/exchange.py:17-38]()

## List of Supported Exchanges

CryptoSignal supports all exchanges available through the CCXT library, which includes over 100 cryptocurrency exchanges. The README explicitly mentions these major exchanges:

| Exchange | CCXT ID | Description |
|----------|---------|-------------|
| Binance  | binance | One of the largest cryptocurrency exchanges by volume |
| Bittrex  | bittrex | US-based exchange with many altcoin listings |
| Bitfinex | bitfinex | One of the oldest Bitcoin exchanges |
| Coinbase | coinbase | Popular beginner-friendly US-based exchange |
| Gemini   | gemini  | US-regulated exchange with focus on compliance |

Sources: [README.md:9]()

The actual list of exchanges available to you depends on:
1. Which exchanges are currently supported by the CCXT library
2. Which exchanges you enable in your configuration file

## Exchange API Methods

The `ExchangeInterface` provides two primary methods for interacting with exchanges:

### 1. get_historical_data Method

This method retrieves OHLCV (Open, High, Low, Close, Volume) data for a specific market pair:

```mermaid
sequenceDiagram
    participant App as "App"
    participant EI as "ExchangeInterface"
    participant CCXT as "CCXT"
    participant Exchange as "Exchange"
    
    App->>EI: "get_historical_data(market_pair, exchange, time_unit, start_date, max_periods)"
    EI->>EI: "Validate timeframe support"
    EI->>EI: "Calculate start_date if not provided"
    EI->>CCXT: "exchanges[exchange].fetch_ohlcv(market_pair, timeframe, since)"
    CCXT->>Exchange: "HTTP Request"
    Exchange-->>CCXT: "OHLCV Data"
    CCXT-->>EI: "Raw OHLCV Data"
    EI->>EI: "Sort by timestamp"
    EI->>EI: "Apply rate limiting"
    EI-->>App: "Return historical_data"
```

Sources: [app/exchange.py:41-112]()

### 2. get_exchange_markets Method

This method retrieves market data for trading pairs across configured exchanges:

```mermaid
sequenceDiagram
    participant App as "App"
    participant EI as "ExchangeInterface"
    participant CCXT as "CCXT"
    participant Exchange as "Exchange"
    
    App->>EI: "get_exchange_markets(exchanges, markets)"
    Note over EI: "If exchanges is empty, use all exchanges"
    loop "For each exchange"
        EI->>CCXT: "exchanges[exchange].load_markets()"
        CCXT->>Exchange: "HTTP Request"
        Exchange-->>CCXT: "Markets Data"
        CCXT-->>EI: "Parsed Markets Data"
        Note over EI: "Filter markets if specified"
        EI->>EI: "Apply rate limiting"
    end
    EI-->>App: "Return exchange_markets"
```

Sources: [app/exchange.py:115-151]()

## Exchange Configuration

To use specific exchanges with CryptoSignal, you must configure them in the `config.yml` file. Here's an example configuration structure:

```yaml
exchanges:
    binance:
        required:
            enabled: true
        optional:
            api_key: your_api_key
            api_secret: your_api_secret
            
    bittrex:
        required:
            enabled: true
        optional:
            api_key: null
            api_secret: null
```

Each exchange entry contains:
- `required/enabled`: Boolean to enable or disable the exchange
- `optional/api_key` and `optional/api_secret`: API credentials if needed for private API calls

Sources: [app/exchange.py:28-38]()

## Technical Considerations

When working with cryptocurrency exchanges in CryptoSignal, be aware of these technical aspects:

### 1. Rate Limiting

The system respects exchange rate limits to avoid being blocked:

```python
time.sleep(self.exchanges[exchange].rateLimit / 1000)
```

Sources: [app/exchange.py:110](), [app/exchange.py:149]()

### 2. Error Handling

Network errors are handled using the `tenacity` library for automatic retries:

```python
@retry(retry=retry_if_exception_type(ccxt.NetworkError), stop=stop_after_attempt(3))
```

Sources: [app/exchange.py:41](), [app/exchange.py:115]()

### 3. Timeframe Validation

The system validates that the requested timeframe is supported by the exchange:

```python
if time_unit not in self.exchanges[exchange].timeframes:
    raise ValueError("... does not support ... timeframe for OHLCV data")
```

Sources: [app/exchange.py:60-68]()

### 4. Market Availability

Not all trading pairs are available on all exchanges. The system logs an info message when a requested market is not available:

```python
if market not in exchange_markets[exchange]:
    self.logger.info('%s has no market %s, ignoring.', exchange, market)
```

Sources: [app/exchange.py:146-147]()

## Conclusion

CryptoSignal's exchange integration system provides a flexible and powerful way to connect to multiple cryptocurrency exchanges simultaneously. By leveraging the CCXT library, it offers broad exchange support while maintaining a consistent interface for retrieving market data.

The design allows users to easily add or remove exchanges from their analysis, facilitating comprehensive market monitoring across different trading platforms.

---

# Page: Historical Data Retrieval

# Historical Data Retrieval

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [app/behaviour.py](app/behaviour.py)
- [app/exchange.py](app/exchange.py)

</details>



## Purpose and Scope

This document details how CryptoSignal retrieves, processes, and caches historical market data from cryptocurrency exchanges. This data forms the foundation for all technical analysis performed by the system. For information about the technical indicators that use this data, see [Technical Analysis System](#3).

## Overview

Historical data retrieval in CryptoSignal involves fetching OHLCV (Open, High, Low, Close, Volume) data from various cryptocurrency exchanges through the CCXT library. This data is essential for calculating technical indicators, informants, and crossovers that drive trading signals.

```mermaid
flowchart TD
    A["Behaviour._test_strategies()"] --> B["Indicator/Informant Analysis"]
    B --> C["_get_historical_data()"]
    C --> D["ExchangeInterface.get_historical_data()"]
    D --> E["CCXT Exchange API"]
    E --> F["Historical OHLCV Data"]
    F --> G["Technical Analysis"]

    subgraph "Data Flow"
        C
        D
        E
        F
    end
```

Sources: [app/behaviour.py:67-92](), [app/behaviour.py:269-311](), [app/exchange.py:41-112]()

## Data Retrieval Components

The historical data retrieval system consists of two main components:

1. **ExchangeInterface**: Handles direct communication with exchange APIs through CCXT
2. **Behaviour Class**: Orchestrates the data retrieval process and implements caching

```mermaid
classDiagram
    class ExchangeInterface {
        +exchanges: dict
        +__init__(exchange_config)
        +get_historical_data(market_pair, exchange, time_unit, start_date, max_periods)
        +get_exchange_markets(exchanges, markets)
    }
    
    class Behaviour {
        +exchange_interface: ExchangeInterface
        +strategy_analyzer: StrategyAnalyzer
        +__init__(config, exchange_interface, notifier)
        +_get_historical_data(market_pair, exchange, candle_period)
        +_test_strategies(market_data, output_mode)
        +_get_indicator_results(exchange, market_pair)
        +_get_informant_results(exchange, market_pair)
    }
    
    Behaviour --> ExchangeInterface : uses
```

Sources: [app/exchange.py:13-41](), [app/behaviour.py:17-42]()

## Historical Data Retrieval Process

### ExchangeInterface.get_historical_data()

The `get_historical_data()` method in the `ExchangeInterface` class is the primary function for retrieving historical OHLCV data:

```mermaid
sequenceDiagram
    participant B as "Behaviour"
    participant EI as "ExchangeInterface"
    participant CCXT as "CCXT Library"
    participant Exchange as "Exchange API"
    
    B->>EI: _get_historical_data(market_pair, exchange, candle_period)
    EI->>EI: Validate timeframe support
    
    alt start_date not provided
        EI->>EI: Calculate start_date based on time_unit and max_periods
    end
    
    EI->>CCXT: fetch_ohlcv(market_pair, timeframe, since)
    CCXT->>Exchange: HTTP Request
    Exchange->>CCXT: OHLCV Data
    CCXT->>EI: Historical Data
    
    EI->>EI: Sort data by timestamp
    EI->>EI: Wait for rate limit
    
    EI->>B: Return historical data
```

Sources: [app/exchange.py:41-112]()

Key features of this function:

1. **Parameters**:
   - `market_pair`: The trading pair (e.g., "BTC/USDT")
   - `exchange`: The exchange to query
   - `time_unit`: Timeframe for candles (e.g., "5m", "1h", "1d")
   - `start_date`: Optional timestamp for starting point
   - `max_periods`: Maximum number of candles to retrieve (default: 100)

2. **Timeframe Validation**:
   - Checks if the requested timeframe is supported by the exchange
   - Raises an error if the timeframe is not supported

3. **Start Date Calculation**:
   - If no start date is provided, calculates it based on the time_unit and max_periods
   - Uses regex to parse the time unit (e.g., "5m" → 5 minutes)
   - Converts to appropriate timedelta format

4. **Error Handling and Retry Logic**:
   - Uses the `tenacity` library to retry on network errors
   - Implements a stop condition after 3 attempts

Sources: [app/exchange.py:41-112]()

### Behaviour._get_historical_data()

The `Behaviour` class implements a wrapper method to handle exceptions and provide a consistent interface:

```mermaid
flowchart TD
    A["_get_historical_data()"] --> B{"Try to get data"}
    B -->|Success| C["Return historical data"]
    B -->|RetryError| D["Log 'Too many retries'"]
    B -->|ExchangeError| E["Log 'Bad data from exchange'"]
    B -->|ValueError| F["Log 'Invalid data'"]
    B -->|AttributeError| G["Log 'Something went wrong'"]
    
    D --> H["Return empty list"]
    E --> H
    F --> H
    G --> H
```

Sources: [app/behaviour.py:269-311]()

## Data Caching Mechanism

To optimize performance and reduce redundant API calls, the `Behaviour` class implements a caching mechanism for historical data:

```mermaid
flowchart TD
    A["_get_indicator_results()/_get_informant_results()"] --> B{"Is candle_period in cache?"}
    B -->|No| C["_get_historical_data()"]
    C --> D["Store in historical_data_cache"]
    B -->|Yes| E["Use cached data"]
    D --> F["Use for analysis"]
    E --> F
```

Sources: [app/behaviour.py:115-168](), [app/behaviour.py:172-223]()

The caching implementation:

1. When analyzing indicators or informants, a `historical_data_cache` dictionary is created
2. Before fetching data, the system checks if the needed candle period is already in the cache
3. If not in cache, it calls `_get_historical_data()` and stores the result in the cache
4. All subsequent analyses for the same candle period use the cached data

This caching mechanism is implemented at two levels:
- In `_get_indicator_results()` (lines 126-129)
- In `_get_informant_results()` (lines 184-187)

Sources: [app/behaviour.py:126-147](), [app/behaviour.py:184-204]()

## Error Handling and Resilience

The historical data retrieval system implements multiple layers of error handling:

| Error Type | Handler | Response |
|------------|---------|----------|
| NetworkError | Tenacity retry decorator | Retry up to 3 times |
| RetryError | try/except in _get_historical_data | Log error and return empty list |
| ExchangeError | try/except in _get_historical_data | Log error about bad data and return empty list |
| ValueError | try/except in _get_historical_data | Log error about invalid data and return empty list |
| AttributeError | try/except in _get_historical_data | Log generic error and return empty list |

Sources: [app/exchange.py:41](), [app/behaviour.py:282-310]()

## Integration with Analysis System

Historical data retrieved through this system is directly fed into the technical analysis components:

```mermaid
flowchart LR
    A["historical_data_cache"] --> B["Indicator Analysis"]
    A --> C["Informant Analysis"]
    B --> D["Analysis Results"]
    C --> D
    D --> E["Crossover Analysis"]
    E --> F["Signals & Notifications"]
```

Sources: [app/behaviour.py:87-101]()

The analysis process:

1. For each market pair, indicators and informants are calculated using historical data
2. Results are stored in a results dictionary for each indicator/informant
3. Crossover analysis is performed on these results
4. Combined results are used to generate signals and notifications

## Timeframe Handling

The system supports various timeframes for historical data:

1. **Parsing timeframes**: Uses regex to extract quantity and unit (e.g., "5m" → 5 minutes)
2. **Converting to timedelta**: Maps time units to appropriate timedelta arguments
3. **Calculating date ranges**: Determines start date based on max_periods and timeframe

```mermaid
flowchart TD
    A["Time Unit (e.g., '5m')"] --> B["Parse with regex"]
    B --> C["Extract quantity (5) and unit (m)"]
    C --> D["Convert to timedelta"]
    D --> E["Calculate start_date"]
    E --> F["Fetch data from exchange"]
```

Sources: [app/exchange.py:76-96]()

## Conclusion

The historical data retrieval system in CryptoSignal provides a robust foundation for technical analysis by:

1. Efficiently retrieving OHLCV data from various exchanges through CCXT
2. Implementing caching to minimize redundant API calls
3. Handling errors and network issues gracefully
4. Supporting various timeframes for different analysis needs
5. Feeding clean, sorted historical data to the analysis components

For details on how this data is analyzed, see [Technical Analysis System](#3) and [Strategy Analyzer](#3.1).

---

# Page: Notification System

# Notification System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [app/notification.py](app/notification.py)
- [app/notifiers/gmail_client.py](app/notifiers/gmail_client.py)
- [app/notifiers/slack_client.py](app/notifiers/slack_client.py)
- [app/notifiers/telegram_client.py](app/notifiers/telegram_client.py)
- [app/notifiers/utils.py](app/notifiers/utils.py)
- [docs/config.md](docs/config.md)

</details>



## Purpose and Scope

The Notification System in CryptoSignal is responsible for alerting users when technical analysis indicators meet specific conditions. It processes analysis results, determines when alerts should be triggered, formats notification messages, and delivers them through various communication channels. This document covers the architecture, components, and configuration of the notification system.

For information about configuring specific notification channels, see [Notification Configuration](#2.3).

## System Architecture

The notification system is designed to process analysis results and deliver alerts through multiple communication channels when configured conditions are met.

```mermaid
graph TD
    A["Analysis Results"] --> B["Notifier"]
    B --> C["Alert Decision Logic"]
    C --> D["Message Templating"]
    D --> E["Notification Delivery"]
    
    E --> F1["Twilio SMS"]
    E --> F2["Slack"]
    E --> F3["Discord"]
    E --> F4["Gmail"]
    E --> F5["Telegram"]
    E --> F6["Webhook"]
    E --> F7["Console Output"]
    
    subgraph "Configuration"
        G["Notification Channels"]
        H["Message Templates"]
        I["Alert Thresholds"]
        J["Alert Frequency"]
    end
    
    G --> B
    H --> D
    I --> C
    J --> C
```

Sources: [app/notification.py:1-92](), [docs/config.md:83-146]()

## Notifier Class

The `Notifier` class serves as the central component of the notification system. It initializes all configured notification channels and orchestrates the notification process.

```mermaid
classDiagram
    class Notifier {
        +__init__(notifier_config)
        +notify_all(new_analysis)
        +notify_discord(new_analysis)
        +notify_slack(new_analysis)
        +notify_twilio(new_analysis)
        +notify_gmail(new_analysis)
        +notify_telegram(new_analysis)
        +notify_webhook(new_analysis)
        +notify_stdout(new_analysis)
        -_validate_required_config(notifier, notifier_config)
        -_indicator_message_templater(new_analysis, template)
    }
    
    Notifier --> TwilioNotifier
    Notifier --> SlackNotifier
    Notifier --> DiscordNotifier
    Notifier --> GmailNotifier
    Notifier --> TelegramNotifier
    Notifier --> WebhookNotifier
    Notifier --> StdoutNotifier
```

Sources: [app/notification.py:16-92]()

### Initialization

When the `Notifier` class is initialized, it:

1. Loads the notification configuration
2. Validates required configuration for each notifier
3. Initializes each configured notification client
4. Tracks the last analysis state for determining alert frequency

Sources: [app/notification.py:20-91]()

### Notification Workflow

The main notification workflow is handled by the `notify_all()` method which:

1. Receives analysis results from the analysis system
2. Calls individual notification methods for each configured channel
3. Each channel formats messages using templates
4. Sends notifications through the appropriate service

Sources: [app/notification.py:94-107]()

### Alert Decision Logic

The notification system determines whether to send alerts based on:

1. Whether the indicator is hot or cold (crossed the configured threshold)
2. Alert frequency configuration (once vs. always)
3. Whether alerts are enabled for that indicator

```mermaid
flowchart TD
    A["Analysis Result"] --> B{"Is Hot or Cold?"}
    B -->|"No"| C["No Alert"]
    B -->|"Yes"| D{"Alert Enabled?"}
    D -->|"No"| C
    D -->|"Yes"| E{"Alert Frequency = 'once'?"}
    E -->|"No"| F["Send Alert"]
    E -->|"Yes"| G{"Status Changed?"}
    G -->|"No"| C
    G -->|"Yes"| F
```

Sources: [app/notification.py:308-335]()

## Notification Channels

The notification system supports multiple channels for delivering alerts:

| Channel | Description | Configuration Requirements |
|---------|-------------|----------------------------|
| Twilio | SMS notifications | API key, secret, sender number, receiver number |
| Slack | Messages to Slack channels | Webhook URL |
| Discord | Messages to Discord channels | Webhook URL, username |
| Gmail | Email notifications | Username, password, destination emails |
| Telegram | Messages to Telegram chats | Bot token, chat ID |
| Webhook | HTTP POST requests | URL endpoint, optional authentication |
| Stdout | Console output | Enable flag |

Sources: [app/notification.py:109-223](), [docs/config.md:86-300]()

### Channel Implementation

Each notification channel is implemented as a separate client class with a consistent interface:

```mermaid
classDiagram
    class NotifierUtils {
        +chunk_message(message, max_message_size)
    }
    
    class TwilioNotifier {
        +__init__(twilio_key, twilio_secret, twilio_sender_number, twilio_receiver_number)
        +notify(message)
    }
    
    class SlackNotifier {
        +__init__(slack_webhook)
        +notify(message)
    }
    
    class DiscordNotifier {
        +__init__(webhook, username, avatar)
        +notify(message)
    }
    
    class GmailNotifier {
        +__init__(username, password, destination_addresses)
        +notify(message)
    }
    
    class TelegramNotifier {
        +__init__(token, chat_id, parse_mode)
        +notify(message)
    }
    
    class WebhookNotifier {
        +__init__(url, username, password)
        +notify(message)
    }
    
    class StdoutNotifier {
        +notify(message)
    }
    
    NotifierUtils <|-- TwilioNotifier
    NotifierUtils <|-- SlackNotifier
    NotifierUtils <|-- DiscordNotifier
    NotifierUtils <|-- GmailNotifier
    NotifierUtils <|-- TelegramNotifier
    NotifierUtils <|-- WebhookNotifier
    NotifierUtils <|-- StdoutNotifier
```

Sources: [app/notifiers/gmail_client.py:1-53](), [app/notifiers/telegram_client.py:1-48](), [app/notifiers/slack_client.py:1-36](), [app/notifiers/utils.py:1-41]()

## Message Templating

The notification system uses Jinja2 templates to format notification messages. This allows for customized, context-rich notifications that include specific information about the analysis results.

### Template Variables

The following variables are available in notification templates:

| Variable | Description |
|----------|-------------|
| exchange | Name of the exchange (e.g., Bittrex, Binance) |
| market | Name of the market pair (e.g., BTC/USD) |
| base_currency | The base currency in the market pair |
| quote_currency | The quote currency in the market pair |
| indicator | Name of the technical indicator |
| indicator_number | Index of the configured indicator instance |
| status | Current indicator status (hot, cold, neutral) |
| last_status | Previous indicator status |
| values.&lt;signal&gt; | Stringified value from the selected signal line |
| analysis.result.&lt;signal&gt; | Raw value from the selected signal line |
| analysis.result.is_hot | Boolean value indicating if indicator is hot |
| analysis.result.is_cold | Boolean value indicating if indicator is cold |
| analysis.config.* | Various configuration values for the indicator |

Sources: [docs/config.md:302-325](), [app/notification.py:243-335]()

### Template Processing Flow

```mermaid
flowchart TD
    A["Analysis Results"] --> B["_indicator_message_templater()"]
    B --> C["Loop through exchanges"]
    C --> D["Loop through markets"]
    D --> E["Loop through indicator types"]
    E --> F["Loop through indicators"]
    F --> G["Loop through analysis instances"]
    
    G --> H{"Is hot or cold?"}
    H -->|"No"| C
    
    H -->|"Yes"| I{"Should alert?"}
    I -->|"No"| C
    
    I -->|"Yes"| J["Format message with template"]
    J --> K["Add to new_message"]
    
    K --> L["Return formatted message"]
```

Sources: [app/notification.py:243-339]()

## Configuration

The notification system is configured in the `config.yml` file under the `notifiers` section.

### Basic Configuration Structure

```yaml
notifiers:
  <notifier_name>:
    required:
      # Required configuration parameters
    optional:
      # Optional configuration parameters
```

Where `<notifier_name>` can be: twilio, slack, discord, gmail, telegram, webhook, or stdout.

Sources: [docs/config.md:83-300]()

### Alert Configuration

Alerts are configured at the indicator level with the following parameters:

| Parameter | Description |
|-----------|-------------|
| alert_enabled | Whether to enable alerts for this indicator |
| alert_frequency | "once" (only alert on status change) or "always" |
| hot | Threshold for hot condition |
| cold | Threshold for cold condition |

Sources: [docs/config.md:336-345]()

## Integration with Analysis System

The notification system integrates with the analysis system through the `notify_all()` method which receives analysis results in a nested dictionary structure.

```mermaid
sequenceDiagram
    participant BS as "Behaviour System"
    participant SA as "Strategy Analyzer"
    participant N as "Notifier"
    participant NC as "Notification Channels"
    
    BS->>SA: Process market data
    SA->>BS: Return analysis results
    BS->>N: notify_all(results)
    
    N->>N: Process results
    N->>N: Apply alert logic
    
    alt Alert Triggered
        N->>N: Format message with template
        N->>NC: Send notification
    end
```

Sources: [app/notification.py:94-107](), [app/notification.py:243-339]()

### Alert Conditions

The system checks for "hot" and "cold" conditions in the analysis results:

1. **Hot**: The indicator value has crossed above a specific threshold (bullish signal)
2. **Cold**: The indicator value has crossed below a specific threshold (bearish signal)

The notification system tracks the previous status of each indicator to support the "once" alert frequency, which only sends alerts when the status changes.

Sources: [app/notification.py:308-322]()

---

# Page: Alert Mechanisms

# Alert Mechanisms

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [app/behaviour.py](app/behaviour.py)
- [app/notification.py](app/notification.py)
- [docs/config.md](docs/config.md)

</details>



This document details the alert mechanisms in the CryptoSignal system. It focuses on how alerts are generated, when they are triggered, and the various configuration options that control alert behavior. For information about message formatting and templating, see [Message Formatting](#6.2).

## 1. Overview

The alert mechanism in CryptoSignal is responsible for determining when to notify users about significant signals detected in cryptocurrency markets. The system analyzes market data through various technical indicators and generates alerts when specified conditions (thresholds) are met.

```mermaid
flowchart TD
    A["Analysis Results"] --> B["Alert Decision Logic"]
    B -- "Alert Triggered" --> C["Notification System"]
    C --> D1["Twilio/SMS"]
    C --> D2["Email/Gmail"]
    C --> D3["Slack"] 
    C --> D4["Discord"]
    C --> D5["Telegram"]
    C --> D6["Webhook"]
    C --> D7["Console Output"]
    
    E["Alert Configuration"] --> B
    F["Indicator Thresholds"] --> B
    G["Previous Alert Status"] --> B
```

Sources: [app/notification.py:95-107](), [app/notification.py:243-339]()

## 2. Alert Decision Logic

The core of the alert mechanism is the decision logic that determines when an alert should be triggered.

### 2.1 Hot/Cold Signal Determination

CryptoSignal uses a "hot" and "cold" terminology to represent market signals:

- **Hot Signal**: Typically indicates a potential buying opportunity (e.g., RSI below 30)
- **Cold Signal**: Typically indicates a potential selling opportunity (e.g., RSI above 70)
- **Neutral Signal**: When neither hot nor cold conditions are met

These determinations are made based on the configurable thresholds for each indicator.

```mermaid
flowchart TD
    A["Technical Analysis Result"] --> B{"Is signal below\nhot threshold?"}
    B -- "Yes" --> C["Mark as HOT"]
    B -- "No" --> D{"Is signal above\ncold threshold?"}
    D -- "Yes" --> E["Mark as COLD"]
    D -- "No" --> F["Mark as NEUTRAL"]
    
    C --> G["Should Alert?"]
    E --> G
    F --> H["No Alert"]
    
    G -- "Yes" --> I["Generate Alert"]
    G -- "No" --> H
```

Sources: [app/notification.py:299-304](), [app/behaviour.py:150-155]()

### 2.2 Alert Triggering Conditions

An alert is triggered only when all of the following conditions are met:

1. The indicator result is either "hot" or "cold" (based on configured thresholds)
2. The `alert_enabled` setting for the indicator is set to `true`
3. The alert frequency condition is satisfied:
   - If `alert_frequency` is set to `once`, an alert is only sent when the status changes (e.g., from neutral to hot)
   - If not set to `once`, alerts are sent every time the conditions are met

This logic is implemented in the `_indicator_message_templater` method of the `Notifier` class:

```mermaid
flowchart TD
    A["Latest Analysis Result"] --> B{"Is Hot or Cold?"}
    B -- "No" --> C["No Alert"]
    B -- "Yes" --> D{"Alert Enabled?"}
    D -- "No" --> C
    D -- "Yes" --> E{"Alert Frequency = once?"}
    E -- "No" --> F["Send Alert"]
    E -- "Yes" --> G{"Status Changed?"}
    G -- "No" --> C
    G -- "Yes" --> F
```

Sources: [app/notification.py:308-322]()

## 3. Alert Configuration

Alert behavior is controlled through configuration settings in the `config.yml` file.

### 3.1 Indicator Alert Settings

Each indicator can have its own alert configuration:

| Setting | Description | Default |
|---------|-------------|---------|
| `alert_enabled` | Whether to send alerts for this indicator | `true` |
| `alert_frequency` | Controls how often alerts are sent (`once` sends only on status change) | Not specified |
| `hot` | The threshold at which the indicator becomes "hot" | Varies by indicator |
| `cold` | The threshold at which the indicator becomes "cold" | Varies by indicator |

Example configuration:

```yaml
indicators:
  rsi:
    - enabled: true
      alert_enabled: true
      alert_frequency: once
      signal:
        - rsi
      hot: 30
      cold: 70
      candle_period: 1d
      period_count: 21
```

Sources: [docs/config.md:335-365](), [docs/config.md:387-398]()

### 3.2 Notification Channel Configuration

CryptoSignal supports multiple notification channels, each with its own configuration:

| Channel | Description |
|---------|-------------|
| Twilio | SMS notifications |
| Slack | Slack workspace messages |
| Gmail | Email notifications |
| Telegram | Telegram bot messages |
| Discord | Discord channel messages |
| Webhook | HTTP POST to configured URL |
| StdOut | Console output |

Each channel's configuration includes required authentication information and optional message templating.

Sources: [docs/config.md:84-300](), [app/notification.py:16-91]()

## 4. Alert Flow

The following diagram illustrates the complete flow from analysis to alert notification:

```mermaid
sequenceDiagram
    participant BH as "Behaviour"
    participant SA as "StrategyAnalyzer"
    participant NO as "Notifier"
    participant NC as "Notification Channels"
    
    BH->>SA: Process indicators/informants/crossovers
    SA-->>BH: Return analysis results
    BH->>NO: notify_all(results)
    
    Note over NO: Process each exchange, market, indicator
    
    loop For each analysis result
        NO->>NO: Determine status (hot/cold/neutral)
        NO->>NO: Check if should alert
        
        alt Should alert
            NO->>NO: Format message from template
            NO->>NC: Send notification
        end
    end
```

Sources: [app/behaviour.py:65](), [app/notification.py:94-107](), [app/notification.py:243-339]()

## 5. Internal Alert Processing

CryptoSignal maintains state between analysis runs to support the "alert once" feature. When an indicator status changes from hot to cold or vice versa, the system uses the stored state to determine if a new alert should be sent.

```mermaid
flowchart TD
    A["Analysis Results"] --> B["Notifier._indicator_message_templater()"]
    B --> C{"Process Each\nIndicator"}
    C --> D["Check Current Status"]
    D --> E{"Compare with\nPrevious Status"}
    E --> F["Determine if\nAlert Needed"]
    F --> G["Format Message\nusing Template"]
    G --> H["Send to\nConfigured Channels"]
    
    I["Last Analysis State"] --> E
    F --> J["Update Last\nAnalysis State"]
```

The system stores the last analysis state in the `last_analysis` attribute of the `Notifier` class, which is updated after each analysis run:

```python
# Merge changes from new analysis into last analysis
self.last_analysis = {**self.last_analysis, **new_analysis}
```

Sources: [app/notification.py:254-338]()

## 6. Notification Process

When an alert is triggered, the notification process follows these steps:

1. The `notify_all` method is called from the `Behaviour` class, passing the analysis results
2. For each configured notification channel, the notification method is called
3. Each notification method uses the `_indicator_message_templater` to format the message
4. The formatted message is sent through the appropriate notification client

```mermaid
flowchart TD
    A["notify_all()"] --> B1["notify_slack()"]
    A --> B2["notify_discord()"]
    A --> B3["notify_twilio()"]
    A --> B4["notify_gmail()"]
    A --> B5["notify_telegram()"]
    A --> B6["notify_webhook()"]
    A --> B7["notify_stdout()"]
    
    subgraph "Message Processing"
        C["_indicator_message_templater()"]
    end
    
    B1 --> C
    B2 --> C
    B3 --> C
    B4 --> C
    B5 --> C
    B7 --> C
    
    C --> D1["SlackNotifier.notify()"]
    C --> D2["DiscordNotifier.notify()"]
    C --> D3["TwilioNotifier.notify()"]
    C --> D4["GmailNotifier.notify()"]
    C --> D5["TelegramNotifier.notify()"]
    C --> D7["StdoutNotifier.notify()"]
    
    B6 --> E["WebhookNotifier.notify()"]
```

Sources: [app/notification.py:94-223]()

## 7. Practical Example

To illustrate the complete alert flow, here's a step-by-step scenario:

1. User configures RSI indicator with `hot: 30`, `cold: 70`, and `alert_frequency: once`
2. CryptoSignal analyzes market data and finds RSI value = 29 for BTC/USD
3. System determines this is a "hot" signal (below the threshold of 30)
4. System checks if alerts are enabled for this indicator (`alert_enabled: true`)
5. System checks if this is a status change from the previous analysis
6. If it's a new status, the system formats the alert message using the configured template
7. The alert is sent through all configured notification channels

This process ensures users receive timely notifications about significant market signals without being overwhelmed with redundant alerts.

Sources: [app/behaviour.py:44-65](), [app/notification.py:243-339]()

---

# Page: Message Formatting

# Message Formatting

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [app/notification.py](app/notification.py)
- [app/notifiers/gmail_client.py](app/notifiers/gmail_client.py)
- [app/notifiers/slack_client.py](app/notifiers/slack_client.py)
- [app/notifiers/telegram_client.py](app/notifiers/telegram_client.py)
- [app/notifiers/utils.py](app/notifiers/utils.py)
- [docs/config.md](docs/config.md)

</details>



This page documents the message formatting system used in CryptoSignal's notification subsystem. It explains how notification messages are created, formatted, and customized using templates before being sent through various notification channels. For information about the alert triggering mechanisms, see [Alert Mechanisms](#6.1).

## Overview

CryptoSignal uses a templating system based on Jinja2 to format notification messages before they are sent to configured notification channels (such as Telegram, Discord, Slack, etc.). This allows users to customize the content and layout of notifications to include specific information from the technical analysis results.

```mermaid
flowchart TD
    A["Analysis Results"] --> B["Notifier System"]
    B --> C["Message Formatting"]
    C --> D["Message Template"]
    
    subgraph "Message Formatting Process"
        C --> E["Extract Signal Values"]
        C --> F["Determine Status (hot/cold/neutral)"]
        C --> G["Check Alert Conditions"]
        E --> H["Template Rendering"]
        F --> H
        G --> H
        D --> H
    end
    
    H --> I["Formatted Messages"]
    I --> J["Notification Channels"]
    J --> K["Twilio/SMS"]
    J --> L["Email/Gmail"]
    J --> M["Slack"]
    J --> N["Discord"]
    J --> O["Telegram"]
    J --> P["Webhook"]
    J --> Q["Console/StdOut"]
```

Sources: [app/notification.py:243-339]()

## Template Configuration

Each notification channel can have its own message template configured in the `config.yml` file. Templates are specified under the `optional` section of each notifier configuration.

### Default Template

The default template format is:

```
{{exchange}}-{{market}}-{{analyzer}}-{{analyzer_number}} is {{status}}!{{ '\n' -}}
```

Which produces outputs similar to: `bittrex-ETH/BTC-rsi-0 is hot!`

### Example Configuration

Here's how templates are configured for different notification channels:

```yml
notifiers:
    telegram:
        required:
            token: YOUR_TOKEN_HERE
            chat_id: YOUR_CHAT_ID_HERE
        optional:
            parse_mode: html
            template: "[{{analysis.config.candle_period}} / {{analysis.config.period_count}}] {{exchange}}-{{market}}-{{indicator}}-{{indicator_number}} is {{status}}! ({{values}}){{ '\n' -}}"
```

Sources: [docs/config.md:107-111](), [docs/config.md:132-135](), [docs/config.md:164-167](), [docs/config.md:199-202](), [docs/config.md:233-236](), [docs/config.md:285-299]()

## Template Variables

The templating system provides access to various data points from the analysis results. The following variables are available for use in templates:

| Variable | Description | Example |
|----------|-------------|---------|
| `exchange` | The name of the exchange | `bittrex` |
| `market` | The market pair | `BTC/USD` |
| `base_currency` | The base currency | `BTC` (in BTC/USD) |
| `quote_currency` | The quote currency | `USD` (in BTC/USD) |
| `indicator` | The indicator name | `rsi` |
| `indicator_number` | The indicator instance index | `0` |
| `status` | Current indicator status | `hot`, `cold`, or `neutral` |
| `last_status` | Previous status | `hot`, `cold`, or `neutral` |
| `values` | Signal values as strings | `{'rsi': '30.25'}` |
| `analysis.result` | Raw analysis results | DataFrame access |
| `analysis.config` | Indicator configuration | Configuration access |

Sources: [docs/config.md:303-324](), [app/notification.py:323-335]()

## Message Formatting Process

```mermaid
sequenceDiagram
    participant NA as "New Analysis"
    participant N as "Notifier"
    participant MT as "Message Templater"
    participant T as "Jinja2 Template"
    participant NC as "Notification Channels"
    
    NA->>N: notify_all(new_analysis)
    
    loop For each enabled notifier
        N->>MT: _indicator_message_templater(new_analysis, template)
        
        loop For each market pair
            loop For each indicator
                MT->>MT: Extract values
                MT->>MT: Determine status
                MT->>MT: Check alert conditions
                
                alt Should alert
                    MT->>T: Render template with context
                    T-->>MT: Return formatted message
                    MT->>MT: Append to message
                end
            end
        end
        
        MT-->>N: Return formatted message
        N->>NC: Send notification
    end
```

Sources: [app/notification.py:94-107](), [app/notification.py:243-339]()

## Code Implementation

The message formatting is primarily implemented in the `_indicator_message_templater` method of the `Notifier` class. This method:

1. Takes the new analysis results and a template string
2. Extracts signal values for each indicator
3. Determines the status (hot/cold/neutral) based on analysis conditions
4. Checks if an alert should be sent based on configuration and previous status
5. Renders the template with the relevant context data
6. Returns the complete formatted message

### Template Rendering

The Jinja2 templating engine is used to render the templates with the provided context data:

```python
base_currency, quote_currency = market.split('/')
new_message += message_template.render(
    values=values,
    exchange=exchange,
    market=market,
    base_currency=base_currency,
    quote_currency=quote_currency,
    indicator=indicator,
    indicator_number=index,
    analysis=analysis,
    status=status,
    last_status=last_status
)
```

Sources: [app/notification.py:243-339](), [app/notification.py:323-335]()

## Message Handling for Different Channels

Different notification channels may have different requirements for message handling. The system addresses these differences in the following ways:

### Message Chunking

For notification services that have message size limitations (like Telegram and Slack), the system includes a message chunking utility that splits long messages into smaller chunks:

```mermaid
flowchart TD
    A["Message"] --> B{"Message > max_size?"}
    B -->|Yes| C["Split message into lines"]
    B -->|No| D["Return original message"]
    
    C --> E["Process each line"]
    E --> F{"Current chunk + line > max_size?"}
    F -->|No| G["Add line to current chunk"]
    F -->|Yes| H["Store current chunk"]
    H --> I["Start new chunk"]
    I --> E
    
    G --> E
    E -->|All lines processed| J["Return chunked messages"]
    D --> K["Single Message"]
    J --> L["Multiple Message Chunks"]
```

Sources: [app/notifiers/utils.py:14-41](), [app/notifiers/telegram_client.py:44-48](), [app/notifiers/slack_client.py:32-36]()

### Channel-Specific Formatting

Some notification channels have specific formatting requirements:

1. **Telegram** supports HTML or Markdown parse modes
2. **Gmail** requires a specific header format
3. **Webhook** sends structured JSON data instead of text

For example, the Gmail notifier adds appropriate email headers to the message:

```python
header = 'From: %s\n' % self.username
header += 'To: %s\n' % self.destination_addresses
header += 'Content-Type: text/plain\n'
header += 'Subject: Crypto-signal alert!\n\n'
message = header + message
```

Sources: [app/notifiers/gmail_client.py:42-46](), [app/notifiers/telegram_client.py:28](), [app/notification.py:197-208]()

## Advanced Template Examples

### Basic Status Notification
```
{{exchange}}-{{market}}-{{indicator}}-{{indicator_number}} is {{status}}!
```

### With Time Period Information
```
[{{analysis.config.candle_period}}] {{market}} on {{exchange}} is {{status}}
```

### With Signal Values
```
{{base_currency}}/{{quote_currency}} - {{indicator}}: {{values}}
```

### Detailed Analysis Template
```
[{{analysis.config.candle_period}} / {{analysis.config.period_count}}] {{exchange}}-{{market}}-{{indicator}}-{{indicator_number}} is {{status}}! ({{values}})
```

Sources: [docs/config.md:326-332](), [docs/config.md:745-747]()

## Integration with Alert System

The message formatting system is tightly integrated with the alert system. It checks alert conditions before sending notifications:

1. Checks if alerts are enabled for the indicator
2. Respects the alert frequency setting (`once` vs `always`)
3. Only formats messages for indicators that are hot or cold (based on threshold settings)
4. Maintains state of previous alerts to implement the `once` frequency setting

Sources: [app/notification.py:308-322]()

---

# Page: Development & Deployment

# Development & Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Dockerfile](Dockerfile)
- [Makefile](Makefile)
- [README.md](README.md)
- [app/requirements-step-1.txt](app/requirements-step-1.txt)
- [app/requirements-step-2.txt](app/requirements-step-2.txt)
- [docker-compose.dev.yml](docker-compose.dev.yml)
- [docker-compose.yml](docker-compose.yml)
- [lib/ta-lib-0.4.0-src.tar.gz](lib/ta-lib-0.4.0-src.tar.gz)

</details>



This page provides comprehensive information for developers working with or deploying the CryptoSignal application. We'll cover setting up a development environment, building the application, deployment options, and debugging techniques. For information about the configuration system and options, see [Configuration System](#2).

## Development State

CryptoSignal is currently in a Beta development state. This means that while the code is generally stable, documentation may sometimes lag behind the latest features and changes.

Sources: [README.md:3-3]()

## Development Environment Setup

### Requirements

To develop and deploy CryptoSignal, you need:

- Docker CE (Community Edition)
- Git
- A text editor or IDE
- Python 3.6+ (if developing outside Docker)

### Development Workflow

```mermaid
flowchart TD
    A["Git Repository"] --> B["Configure config.yml"]
    B --> C["Development Mode"]
    C --> D["Code Changes"]
    D --> E["Testing"]
    E --> F["Build Docker Image"]
    F --> G["Deploy"]
    
    E -->|"Issues Found"| D
    
    subgraph "Local Development"
        C
        D
        E
    end
    
    subgraph "Deployment"
        F
        G
    end
```

### Setting Up Development Environment

CryptoSignal provides a Docker-based development environment that allows you to make code changes without rebuilding the Docker image.

1. Clone the repository
2. Create a `config.yml` file in the root directory
3. Use the development Docker Compose file:

```bash
docker-compose -f docker-compose.dev.yml up
```

The development Docker Compose file mounts your local `./app` directory into the container, allowing you to make code changes that are immediately reflected in the running application.

Sources: [docker-compose.dev.yml:1-9](), [README.md:38-48]()

## Building the Application

### Docker Build Process

CryptoSignal uses Docker for both development and deployment. The build process is defined in the `Dockerfile`.

```mermaid
flowchart TD
    A["Python 3.6 Base Image"] --> B["Install TA-Lib"]
    B --> C["Add Application Code"]
    C --> D["Install Python Dependencies"]
    D --> E["Set Entrypoint to app.py"]
    
    subgraph "Dependencies Installation"
        F["requirements-step-1.txt (NumPy, Cython)"]
        G["requirements-step-2.txt (TA-Lib, ccxt, etc.)"]
    end
    
    F --> D
    G --> D
```

The Docker build process:

1. Starts with a Python 3.6 base image
2. Installs TA-lib (required for technical analysis)
3. Adds the application code to the `/app` directory
4. Installs Python dependencies in two sequential steps:
   - First from `requirements-step-1.txt` (core dependencies like NumPy)
   - Then from `requirements-step-2.txt` (remaining dependencies)
5. Sets the entrypoint to `app.py`

This two-step dependency installation is necessary because pip doesn't install requirements sequentially, and some packages have specific installation order requirements.

### Using the Makefile

The repository includes a `Makefile` to simplify Docker operations:

| Command | Description |
|---------|-------------|
| `make build` | Builds the Docker image and tags it with the current Git branch name |
| `make run` | Runs the application with your local config.yml mounted |

Example usage:
```bash
make build  # Build the Docker image
make run    # Run the application
```

Sources: [Dockerfile:1-22](), [Makefile:1-12]()

## Docker Environment Architecture

The following diagram illustrates the Docker container environment for CryptoSignal:

```mermaid
flowchart TD
    A["Local config.yml"] --> |"Mount"| C["CryptoSignal Container"]
    C --> D["app/ Directory"]
    D --> G["app.py (Entry Point)"]
    
    C --> E["TA-Lib 0.4.0"]
    C --> F["Python Dependencies"]
    
    F --> F1["ccxt (Exchange API)"]
    F --> F2["TA-lib (Technical Analysis)"]
    F --> F3["structlog (Logging)"]
    F --> F4["pandas (Data Processing)"]
    F --> F5["Notification Libraries"]
    
    subgraph "Container Environment"
        D
        E
        F
        G
    end
```

Sources: [Dockerfile:1-22](), [app/requirements-step-1.txt:1-3](), [app/requirements-step-2.txt:1-17]()

## Deployment Options

### Simple Docker Deployment

The most straightforward way to deploy CryptoSignal is using Docker directly:

```bash
# Pull the latest image
docker pull shadowreaver/crypto-signal:master

# Run the application
docker run --rm -v $PWD/config.yml:/app/config.yml shadowreaver/crypto-signal:master
```

### Docker Compose Deployment

For a more managed deployment, you can use Docker Compose:

```bash
# Using the provided docker-compose.yml
docker-compose up
```

The docker-compose.yml file defines a simple service setup that:
- Uses the shadowreaver/crypto-signal:master image
- Mounts your local config.yml file into the container

```mermaid
flowchart TD
    A["docker-compose.yml"] --> B["Docker Compose"]
    B --> C["CryptoSignal Container"]
    D["Local config.yml"] --> |"Mount"| C
    C --> E["app.py Process"]
```

Sources: [docker-compose.yml:1-8](), [README.md:38-48]()

## Dependency Management

CryptoSignal's dependencies are managed through two requirement files:

### Core Dependencies (requirements-step-1.txt)

```
numpy==1.14.0
Cython==0.28.2
```

These are installed first as they are prerequisites for other packages.

### Application Dependencies (requirements-step-2.txt)

The main application dependencies include:

| Category | Dependencies |
|----------|-------------|
| Exchange Integration | ccxt==1.13.26 |
| Technical Analysis | TA-lib==0.4.15, tulipy==0.2.1, stockstats==0.2.0 |
| Data Processing | pandas==0.22.0 |
| Notifications | twilio==6.6.3, slackweb==1.0.5, python-telegram-bot==10.0.1, webcord==0.2 |
| Logging | structlog==17.2.0, python-json-logger==0.1.8 |
| Utilities | tabulate==0.8.2, tenacity==4.8.0, jinja2==2.10, requests==2.18.4, PyYAML==3.12 |

Sources: [app/requirements-step-1.txt:1-3](), [app/requirements-step-2.txt:1-17](), [Dockerfile:16-20]()

## Logging & Debugging

CryptoSignal uses `structlog` and `python-json-logger` for structured logging that is easy to parse and analyze.

### Debugging Process

```mermaid
flowchart TD
    A["Run CryptoSignal Container"] --> B["Check Container Logs"]
    B --> C{"Issues?"}
    C -->|"Yes"| D["Examine Error Messages"]
    C -->|"No"| E["Review Analysis Results"]
    
    D --> F["Update Configuration/Code"]
    F --> A
    
    E --> G["Validate Results"]
    G --> H{"Expected Results?"}
    H -->|"No"| F
    H -->|"Yes"| I["Success"]
```

### Accessing Logs

To view the application logs when running in Docker:

```bash
# For direct Docker execution
docker logs <container_id>

# For Docker Compose
docker-compose logs
```

### Development Debugging Techniques

1. **Live Code Changes**: Use the development Docker Compose file to mount your local code into the container, allowing you to add debug statements and see changes immediately.

2. **Container Shell Access**: Access the running container to explore the environment:
   ```bash
   docker exec -it <container_id> /bin/bash
   ```

3. **Environment Inspection**: Examine the installed dependencies and configuration:
   ```bash
   # Inside the container
   pip list
   ls -la /app
   ```

Sources: [app/requirements-step-2.txt:3-4](), [docker-compose.dev.yml:1-9]()

## Feature Development

CryptoSignal is designed with modularity in mind, making it easy to extend with new features:

```mermaid
flowchart TD
    A["app.py (Entry Point)"] --> B["Behaviour System"]
    B --> C["Exchange Interface"]
    B --> D["Strategy Analyzer"]
    D --> E["Technical Indicators"]
    D --> F["Informants"]
    D --> G["Crossovers"]
    B --> H["Notifier"]
    
    subgraph "Extension Points"
        E
        F
        G
        H
    end
```

When developing new features, focus on these modular extension points:
- Adding new technical indicators
- Implementing new informants
- Creating custom crossover strategies
- Adding notification channels

Sources: [README.md:12-33]()

---

# Page: Docker Environment

# Docker Environment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Dockerfile](Dockerfile)
- [Makefile](Makefile)
- [app/requirements-step-1.txt](app/requirements-step-1.txt)
- [app/requirements-step-2.txt](app/requirements-step-2.txt)
- [docker-compose.dev.yml](docker-compose.dev.yml)
- [docker-compose.yml](docker-compose.yml)
- [lib/ta-lib-0.4.0-src.tar.gz](lib/ta-lib-0.4.0-src.tar.gz)

</details>



This document explains the Docker environment for CryptoSignal, detailing the containerization setup, how to build and run the application using Docker, and how to customize the environment for both development and production use. For information about logging and debugging within Docker, see [Logging & Debugging](#7.2).

## Overview

CryptoSignal provides Docker configuration files that enable users to run the application in a consistent and isolated environment without having to manually install dependencies. The Docker setup consists of:

- A Dockerfile that defines the application image
- Docker Compose configurations for both production and development
- Makefile commands to simplify Docker operations

## Docker Components and Architecture

**Docker Environment Architecture**
```mermaid
graph TD
    A["Dockerfile"] -->|"builds"| B["crypto-signal Docker Image"]
    B -->|"runs as"| C["Docker Container"]
    D["docker-compose.yml"] -->|"configures"| C
    E["docker-compose.dev.yml"] -->|"configures dev environment"| C
    F["Makefile"] -->|"simplifies"| G["build/run commands"]
    G -->|"manages"| B
    G -->|"manages"| C
    H["config.yml"] -->|"mounted to"| I["/app/config.yml in container"]
    J["local app/ directory"] -->|"mounted in dev mode"| K["/app in container"]
```

Sources: [Dockerfile](), [docker-compose.yml](), [docker-compose.dev.yml](), [Makefile]()

## Docker Image Structure

**CryptoSignal Docker Image Components**
```mermaid
graph TD
    A["python:3.6-jessie Base Image"] -->|"builds upon"| B["shadowreaver/crypto-signal"]
    B -->|"includes"| C["TA-lib v0.4.0"]
    B -->|"includes"| D["Python Dependencies"]
    D -->|"step 1"| E["numpy, Cython"]
    D -->|"step 2"| F["ccxt, pandas, TA-lib, etc."]
    B -->|"contains"| G["/app Directory"]
    G -->|"entry point"| H["app.py"]
    I["WorkDir: /app"] -->|"sets"| B
```

Sources: [Dockerfile:1-22](), [app/requirements-step-1.txt](), [app/requirements-step-2.txt]()

## Building and Running with Docker

### Using the Makefile

The project includes a Makefile that simplifies Docker operations:

```mermaid
graph LR
    A["make build"] -->|"executes"| B["docker build command"]
    B -->|"creates"| C["Docker image"]
    C -->|"tagged as"| D["shadowreaver/crypto-signal:branch"]
    C -->|"tagged as"| E["shadowreaver/crypto-signal:latest"]
    
    F["make run"] -->|"executes"| G["docker run command"]
    G -->|"starts"| H["Container with mounted config.yml"]
```

The Makefile defines environment variables that control the build process:
- `DOCKER_REPO_NAME`: Repository name (default: "shadowreaver/")
- `DOCKER_CONTAINER_NAME`: Container name (default: "crypto-signal")
- `GIT_BRANCH`: Current git branch (used for tagging)

Sources: [Makefile:1-11]()

### Using Docker Compose

Docker Compose provides a declarative way to define and run the Docker application:

| Compose File | Purpose | Image Used | Mounted Volumes |
|--------------|---------|------------|-----------------|
| docker-compose.yml | Production | shadowreaver/crypto-signal:master | ./config.yml:/app/config.yml |
| docker-compose.dev.yml | Development | shadowreaver/crypto-signal:latest | ./app:/app<br>./config.yml:/app/config.yml |

Sources: [docker-compose.yml:1-7](), [docker-compose.dev.yml:1-8]()

## Development vs. Production Setup

**Development vs. Production Environment Comparison**
```mermaid
graph TD
    subgraph "Production Environment"
        A1["docker-compose.yml"] -->|"configures"| B1["Container"]
        B1 -->|"runs"| C1["shadowreaver/crypto-signal:master"]
        D1["config.yml volume mount"] -->|"provides configuration"| B1
        C1 -->|"contains built"| E1["Application Code"]
    end
    
    subgraph "Development Environment"
        A2["docker-compose.dev.yml"] -->|"configures"| B2["Container"]
        B2 -->|"runs"| C2["shadowreaver/crypto-signal:latest"]
        D2["config.yml volume mount"] -->|"provides configuration"| B2
        E2["app/ directory mount"] -->|"enables live code changes"| B2
    end
```

The key difference between development and production setups:
- Production uses the `master` image tag and only mounts the configuration file
- Development uses the `latest` image tag and mounts both the configuration and the entire app directory, enabling live code changes without rebuilding the image

Sources: [docker-compose.yml:4-7](), [docker-compose.dev.yml:4-8]()

## Dockerfile Details

The Dockerfile defines how to build the CryptoSignal application image:

1. Uses Python 3.6-jessie as the base image
2. Installs TA-lib (Technical Analysis library) from source
   - Copies the TA-lib source to /tmp
   - Extracts, configures, and installs it
3. Adds the application code to the /app directory
4. Sets the working directory to /app
5. Installs Python dependencies in two steps:
   - First installs requirements-step-1.txt (numpy and Cython)
   - Then installs requirements-step-2.txt (all other dependencies)
6. Sets the command to run app.py when the container starts

Sources: [Dockerfile:1-22]()

## Running the Application

### Production Mode

To run CryptoSignal in production mode:

```bash
docker-compose up
```

This will:
- Use the `shadowreaver/crypto-signal:master` image
- Mount your local `config.yml` file to `/app/config.yml` in the container
- Run the application with your specified configuration

Sources: [docker-compose.yml:1-7]()

### Development Mode

To run CryptoSignal in development mode:

```bash
docker-compose -f docker-compose.dev.yml up
```

This will:
- Use the `shadowreaver/crypto-signal:latest` image
- Mount your local `app/` directory to `/app` in the container
- Mount your local `config.yml` file to `/app/config.yml` in the container
- Run the application with live code reloading when files change

Sources: [docker-compose.dev.yml:1-8]()

## Customizing the Docker Environment

### Custom Configuration

The most common customization is modifying the configuration file. Since `config.yml` is mounted as a volume, you can modify it without rebuilding the Docker image:

1. Edit your local `config.yml` file
2. If the container is already running, changes will be immediately available to the application

Sources: [docker-compose.yml:6-7](), [docker-compose.dev.yml:7-8]()

### Custom Docker Image

If you need to modify the dependencies or application code:

1. Modify the Dockerfile or application code
2. Build a custom image:
   ```bash
   make build
   ```
   or with custom repository name:
   ```bash
   DOCKER_REPO_NAME=yourusername/ make build
   ```
3. Update the `docker-compose.yml` to use your custom image

Sources: [Makefile:6-8](), [Dockerfile]()

## Dependencies Management in Docker

The CryptoSignal Docker image installs Python dependencies from two requirement files:

1. `requirements-step-1.txt`: Contains numpy and Cython which need to be installed first
2. `requirements-step-2.txt`: Contains all other dependencies including:
   - ccxt for exchange integration
   - pandas for data manipulation
   - TA-lib for technical analysis
   - Various notification libraries (Twilio, Slack, Telegram, etc.)
   - Other utility libraries

This two-step installation process ensures dependencies are installed in the correct order.

Sources: [Dockerfile:16-20](), [app/requirements-step-1.txt:1-2](), [app/requirements-step-2.txt:1-16]()

## Best Practices

1. **Configuration Management**: Always mount your `config.yml` file from the host instead of baking it into the image. This allows you to change configuration without rebuilding.

2. **Development Workflow**: Use the development setup with mounted app directory during development to see code changes without rebuilding.

3. **Image Versioning**: When building custom images, use meaningful tags to track different versions.

4. **Dockerfile Modifications**: If you need to add system-level dependencies, modify the Dockerfile and rebuild the image.

5. **Resource Limits**: Consider setting resource limits in your Docker Compose files for production deployments.

Sources: [docker-compose.yml](), [docker-compose.dev.yml](), [Dockerfile](), [Makefile]()

---

# Page: Logging & Debugging

# Logging & Debugging

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [app/behaviour.py](app/behaviour.py)
- [app/logs.py](app/logs.py)

</details>



This document explains the logging system in Crypto-Signal and how to use it for debugging purposes. It covers the logging configuration, log formats, and techniques for troubleshooting common issues that may arise during operation.

## Logging System Overview

Crypto-Signal uses a structured logging system built on top of Python's standard logging facilities. The system is designed to provide consistent, informative logs that can be used for both regular operational monitoring and in-depth debugging when issues occur.

```mermaid
flowchart TD
    A["Configuration"] --> B["logs.py configure_logging()"]
    B --> C["Log Level Setup"]
    B --> D["Log Format Configuration"]
    
    C --> E["Structured Logging"]
    D --> E
    
    E --> F["JSON Format"]
    E --> G["Text Format"]
    E --> H["Standard Format"]
    
    F --> I["Application Loggers"]
    G --> I
    H --> I
    
    I --> J["Behaviour System"]
    I --> K["Exchange Interface"]
    I --> L["Notifier System"]
    I --> M["Analysis System"]
```

Sources: [app/logs.py:1-57]()

## Log Configuration

The logging system is configured through the `configure_logging` function in `logs.py`. This function accepts two parameters:

1. `loglevel`: Determines the verbosity of logging
2. `log_mode`: Determines the format of log output

### Log Levels

Crypto-Signal supports standard Python logging levels:

| Level | Description | Use Case |
|-------|-------------|----------|
| DEBUG | Detailed information for debugging | Development and troubleshooting |
| INFO | Confirmation that things are working | Normal operation |
| WARNING | Indication that something unexpected happened | Potential issues |
| ERROR | Due to a problem, the software couldn't perform some function | Operational failures |
| CRITICAL | A serious error that may prevent the program from continuing | Severe issues |

The default log level is INFO if none is specified.

### Log Modes

Three formatting options are available:

| Mode | Format | Purpose |
|------|--------|---------|
| text | Simple message only output | Human-readable logs for direct consumption |
| json | Structured JSON format | Machine-parsable logs for aggregation systems |
| standard | Timestamp, logger name, level, and message | Traditional logging format |

Sources: [app/logs.py:10-40]()

## Logging System Architecture

The logging architecture in Crypto-Signal combines Python's standard logging library with `structlog` for structured logging capabilities.

```mermaid
flowchart TD
    A["Application Code"] --> B["structlog.get_logger()"]
    B --> C["Bound Logger"]
    
    C --> D["Log Processing Pipeline"]
    
    D --> E["Filter by Level"]
    E --> F["Add Metadata"]
    F --> G["Format Exception Info"]
    G --> H["Unicode Decoding"]
    H --> I["Render to Log Format"]
    
    I --> J["Log Handler"]
    J --> K["Standard Output"]
    
    L["configure_logging()"] --> B
    L --> J
```

Sources: [app/logs.py:42-57]()

The logging configuration sets up a processing pipeline for log messages that:

1. Filters messages based on log level
2. Adds contextual information (logger name, log level)
3. Formats exception information when present
4. Renders messages in the configured format

## Using Logs for Debugging

### Key Logging Points

Crypto-Signal includes logging statements at critical points in the application flow, making it easier to track operations and identify issues.

```mermaid
sequenceDiagram
    participant User
    participant App
    participant Behaviour
    participant Exchange
    participant Logger
    
    User->>App: Start application
    App->>Logger: Initialize logger
    App->>Behaviour: Run analysis
    
    Behaviour->>Logger: Log "Starting default analyzer..."
    Behaviour->>Logger: Log configured markets
    
    Behaviour->>Exchange: Get exchange markets
    Behaviour->>Logger: Log exchanges in use
    
    loop For each market pair
        Behaviour->>Logger: Log "Beginning analysis of [market]"
        Behaviour->>Exchange: Get historical data
        
        alt Data retrieval failure
            Exchange-->>Behaviour: Error
            Behaviour->>Logger: Log detailed error
        else Data retrieval success
            Exchange-->>Behaviour: Historical data
            Behaviour->>Logger: Log analysis progress
        end
    end
```

Sources: [app/behaviour.py:52-62](), [app/behaviour.py:78-84](), [app/behaviour.py:289-310]()

### Common Log Patterns

The Behaviour class, which contains the core functionality of Crypto-Signal, demonstrates several common logging patterns:

1. **Operation Start**: Log when beginning a significant operation
   ```
   self.logger.info("Starting default analyzer...")
   ```

2. **Configuration Information**: Log configuration details
   ```
   self.logger.info("Found configured markets: %s", market_pairs)
   ```

3. **Progress Updates**: Log progress through iterations
   ```
   self.logger.info("Beginning analysis of %s", market_pair)
   ```

4. **Warning Conditions**: Log when something is unexpected but not fatal
   ```
   self.logger.warn("No such indicator %s, skipping.", indicator)
   ```

5. **Error Handling**: Log detailed information when errors occur
   ```
   self.logger.error(
       'Too many retries fetching information for pair %s, skipping',
       market_pair
   )
   ```

6. **Debug Information**: Log detailed debugging information including stack traces
   ```
   self.logger.debug(traceback.format_exc())
   ```

Sources: [app/behaviour.py:52-335]()

## Troubleshooting Common Issues

### Exchange Connectivity Problems

When encountering exchange connectivity issues, logs will contain error messages like:

```
Too many retries fetching information for pair [market_pair], skipping
```

This indicates the application tried to fetch data from the exchange but exceeded the maximum retry limit. Possible causes include:

1. Network connectivity issues
2. Exchange API rate limiting
3. Incorrect API credentials

Check the logs for additional error details that may be included with the traceback information.

Sources: [app/behaviour.py:289-292]()

### Data Quality Issues

Data quality issues from exchanges will generate logs like:

```
Exchange supplied bad data for pair [market_pair], skipping
```

or

```
Invalid data encountered while processing pair [market_pair], skipping
```

These errors indicate that the data received from the exchange was malformed or otherwise unusable. This may be due to:

1. Temporary exchange API issues
2. Unsupported market pairs
3. Changes in exchange API response format

Sources: [app/behaviour.py:293-304]()

### Analysis Errors

When issues occur during technical analysis, logs will contain messages like:

```
Invalid type encountered while processing pair [market_pair] for indicator [indicator], skipping
```

This typically indicates a problem with the input data or the analysis parameters for a specific technical indicator. Check that:

1. The historical data is sufficient for the analysis period
2. The indicator configuration is valid
3. The market pair has enough trading volume/data for analysis

Sources: [app/behaviour.py:327-336]()

## Advanced Debugging

### Enabling Debug Logging

For more detailed logs, configure the application with the DEBUG log level. This will include additional information about application flow, variable values, and detailed error information.

### Using Traceback Information

For critical errors, Crypto-Signal logs the full traceback information which can help identify the exact location and cause of the error. These tracebacks include:

1. The sequence of function calls leading to the error
2. Line numbers where each function was called
3. The specific exception that was raised

This information is logged using:

```
self.logger.debug(traceback.format_exc())
```

Sources: [app/behaviour.py:304](), [app/behaviour.py:310](), [app/behaviour.py:335]()

### Adding Custom Debug Points

When debugging specific issues, you may need to add temporary logging statements to provide more visibility into internal state. Some strategic places to add logging include:

1. Before and after API calls to exchanges
2. When processing configuration values
3. During data transformation steps
4. Before and after technical analysis calculations

## Log Storage and Management

By default, logs are output to standard output (stdout), which makes them:

1. Visible in the console when running directly
2. Captured by Docker logs when running in a container
3. Available to be redirected to files or log aggregation systems

If you need persistent log storage, consider:

1. Redirecting stdout to a file when running the application
2. Using a log aggregation system with the JSON log format
3. Modifying the logging configuration to write directly to a file

Sources: [app/logs.py:36-40]()