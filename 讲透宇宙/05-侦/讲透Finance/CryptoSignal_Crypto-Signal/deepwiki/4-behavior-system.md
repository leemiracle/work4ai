<!-- source: DeepWiki mcp.deepwiki.com · repo CryptoSignal/Crypto-Signal · page 4 Behavior System · fetched 2026-11-12 -->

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

