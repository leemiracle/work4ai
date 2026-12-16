<!-- source: DeepWiki mcp.deepwiki.com · repo Drakkar-Software/OctoBot · page 5 Evaluators & Strategy Engine · fetched 2026-11-12 -->

# Evaluators & Strategy Engine

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [dev_requirements.txt](dev_requirements.txt)
- [octobot/backtesting/abstract_backtesting_test.py](octobot/backtesting/abstract_backtesting_test.py)
- [octobot/community/errors_upload/sentry_aiohttp_transport.py](octobot/community/errors_upload/sentry_aiohttp_transport.py)
- [octobot/strategy_optimizer/optimizer_data_files/ExchangeHistoryDataCollector_1711122002.311132.data](octobot/strategy_optimizer/optimizer_data_files/ExchangeHistoryDataCollector_1711122002.311132.data)
- [setup.cfg](setup.cfg)
- [tests/functional_tests/evaluators_tests/__init__.py](tests/functional_tests/evaluators_tests/__init__.py)
- [tests/functional_tests/evaluators_tests/abstract_TA_test.py](tests/functional_tests/evaluators_tests/abstract_TA_test.py)
- [tests/functional_tests/strategy_evaluators_tests/abstract_strategy_test.py](tests/functional_tests/strategy_evaluators_tests/abstract_strategy_test.py)
- [tests/static/AbstractExchangeHistoryCollector_1586017993.616272.data](tests/static/AbstractExchangeHistoryCollector_1586017993.616272.data)
- [tests/static/config.json](tests/static/config.json)
- [tests/static/default_tentacles_config.json](tests/static/default_tentacles_config.json)
- [tests/test_utils/config.py](tests/test_utils/config.py)
- [tests/test_utils/data_bank.py](tests/test_utils/data_bank.py)
- [tests/test_utils/memory_check_util.py](tests/test_utils/memory_check_util.py)
- [tests/unit_tests/community/errors_upload/test_sentry_aiohttp_transport.py](tests/unit_tests/community/errors_upload/test_sentry_aiohttp_transport.py)

</details>



OctoBot's analysis engine is built on a modular "Evaluator" system. Evaluators are responsible for consuming data—ranging from raw market OHLCV to social media sentiment and LLM analysis—and transforming it into standardized signals. These signals are aggregated within a central **Matrix** to drive trading decisions.

The system is managed primarily by the `EvaluatorProducer` [octobot/producers/evaluator_producer.py:27-30](), which initializes the evaluation environment, creates the signal matrix via the `evaluator_api`, and manages the lifecycle of analysis tentacles.

### Analysis Pipeline Overview

The evaluation process follows a structured flow from data acquisition to signal generation:
1.  **Data Ingestion**: Market data (via `ExchangeProducer` [octobot/producers/exchange_producer.py:28-30]()) or external feeds (via `ServiceFeedProducer` [octobot/producers/service_feed_producer.py:29-32]()) provide raw inputs.
2.  **Evaluation**: Specialized Evaluator tentacles process this data. The `EvaluatorProducer` triggers their creation via the `EVALUATOR` action [octobot/producers/evaluator_producer.py:54-62]().
3.  **Signal Matrix**: Evaluators publish their findings to a central matrix identified by a unique `matrix_id` [octobot/producers/evaluator_producer.py:42]().
4.  **Strategy Consumption**: Trading modes listen to the matrix to decide when to open or close positions based on `EvaluatorStates` (e.g., `VERY_LONG`, `SHORT`).

#### System Architecture Diagram
This diagram illustrates the relationship between the producers and the evaluation entities.

```mermaid
graph TD
    subgraph "Producers [octobot/producers/]"
        EP["ExchangeProducer"]
        SFP["ServiceFeedProducer"]
        EvP["EvaluatorProducer"]
    end

    subgraph "Evaluator Engine [octobot_evaluators]"
        Matrix["Matrix (evaluator_api.create_matrix)"]
        Chan["Evaluator Channels"]
    end

    subgraph "Analysis Tentacles"
        TA["TAEvaluator (Technical Analysis)"]
        Social["SocialEvaluator (Sentiment/Trends)"]
        AI["AI/LLM Evaluators"]
    end

    EP -- "OHLCV Data" --> TA
    SFP -- "Social/External Feeds" --> Social
    SFP -- "LLM Services" --> AI
    
    TA -- "Signals" --> Matrix
    Social -- "Signals" --> Matrix
    AI -- "Signals" --> Matrix

    EvP -- "Manages [octobot/producers/evaluator_producer.py:42]" --> Matrix
    EvP -- "Initializes Channels [octobot/producers/evaluator_producer.py:43]" --> Chan
```
**Sources:** [octobot/producers/evaluator_producer.py:40-49](), [octobot/producers/service_feed_producer.py:41-50](), [octobot/octobot_channel_consumer.py:63-69]()

---

### Evaluator Architecture & Social Evaluators
The core of the system is the `Matrix`, which acts as a pub/sub hub for signals. Evaluators are categorized by their data sources. **Social Evaluators** leverage the `ServiceFeedProducer` to analyze external data like Google Trends or Reddit sentiment.

*   **Evaluator Channels**: Created by the `EvaluatorProducer` to broadcast signal updates [octobot/producers/evaluator_producer.py:43-45]().
*   **Matrix System**: Aggregates signals from multiple timeframes and symbols into a unified state, allowing strategies to query the overall market sentiment.
*   **Testing**: Evaluators are tested using frameworks like `AbstractStrategyTest` [tests/functional_tests/strategy_evaluators_tests/abstract_strategy_test.py:37-40]() which handle tentacle activation and configuration for backtesting scenarios via `_update_tentacles_config` [tests/functional_tests/strategy_evaluators_tests/abstract_strategy_test.py:78-98]().

For details on base classes and social logic, see [Evaluator Architecture & Social Evaluators](#5.1).

---

### Technical Analysis (TA) Evaluators
TA Evaluators process OHLCV (Open, High, Low, Close, Volume) data. They are initialized when an exchange is registered [octobot/octobot_channel_consumer.py:96-97]().

| Component | Role |
| :--- | :--- |
| **OHLCV Consumer** | Receives real-time candle updates from the `OHLCV_CHANNEL` [octobot/logger.py:120-123](). |
| **Indicators** | Implements logic for RSI, MACD, Bollinger Bands, etc. |
| **Data Bank** | `DataBank` [tests/test_utils/data_bank.py:40-42]() provides standardized market scenarios (e.g., `sudden_dump_mode` [tests/test_utils/data_bank.py:117-119]()) for testing. |
| **Testing Framework** | `AbstractTATest` [tests/functional_tests/evaluators_tests/abstract_TA_test.py:27-31]() provides a black-box testing suite for stress tests and pump/dump reactions. |

For details on technical indicators, see [Technical Analysis Evaluators](#5.2).

---

### AI & LLM-Based Evaluators
OctoBot supports advanced AI analysis, bridging traditional technical analysis with Large Language Models. These evaluators often require specialized service feeds managed by the `ServiceFeedProducer` [octobot/producers/service_feed_producer.py:43-46]().

*   **AI Trading Mode**: A specialized trading mode that consumes signals generated by AI agents.
*   **Deep Agent Teams**: Complex strategies involving multiple agents (e.g., Research, Risk, Signal) to provide comprehensive market analysis.
*   **Error Tracking**: AI and community services utilize `SentryAiohttpTransport` [octobot/community/errors_upload/sentry_aiohttp_transport.py:28-31]() and its `AiohttpWorker` [octobot/community/errors_upload/sentry_aiohttp_transport.py:172-175]() for non-blocking error reporting during async operations.

For details on AI agents and LangChain integration, see [AI & LLM-Based Evaluators](#5.4).

---

### DSL Trading Mode & Scripting
For users requiring complex logic beyond standard evaluators, OctoBot provides a **Domain Specific Language (DSL)**. This allows for the composition of evaluators into logic flows. The DSL interpreter processes expressions, which can include operators for exchange data, automation, and standard Python functions.

*   **OctoBot Flow**: The execution engine that handles DAG-based automation and trading logic.
*   **Signal Translation**: Translates external signals (like TradingView) into internal actions.
*   **Backtesting Integration**: DSL strategies can be validated using `create_independent_backtesting` [tests/test_utils/memory_check_util.py:72-74]() which supports isolated runs with specific data files [tests/test_utils/memory_check_util.py:71]().

For details on scripting and automation flows, see [DSL Trading Mode & Scripting](#5.3).

---

### Signal Routing Entity Map
This diagram shows how code entities translate market data into signals stored in the Matrix.

```mermaid
sequenceDiagram
    participant E as ExchangeManager
    participant P as EvaluatorProducer
    participant T as Evaluator (Tentacle)
    participant M as EvaluatorMatrix (evaluator_api)
    
    E->>P: Register Exchange [octobot/octobot_channel_consumer.py:94]
    P->>T: Create Evaluators [octobot/producers/evaluator_producer.py:51]
    Note over T: Subscribes to OHLCV_CHANNEL [octobot/logger.py:120]
    T->>M: Publish Signal (matrix_id) [octobot/producers/evaluator_producer.py:42]
    Note over M: Aggregates EvaluatorStates
```
**Sources:** [octobot/producers/evaluator_producer.py:42-62](), [octobot/octobot_channel_consumer.py:91-97](), [octobot/logger.py:120-123]()

---

