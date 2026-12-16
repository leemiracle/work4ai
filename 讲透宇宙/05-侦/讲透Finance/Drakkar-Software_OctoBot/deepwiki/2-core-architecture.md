<!-- source: DeepWiki mcp.deepwiki.com · repo Drakkar-Software/OctoBot · page 2 Core Architecture · fetched 2026-11-12 -->

# Core Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [BUILD](BUILD)
- [octobot/__init__.py](octobot/__init__.py)
- [octobot/initializer.py](octobot/initializer.py)
- [octobot/octobot.py](octobot/octobot.py)
- [octobot/octobot_api.py](octobot/octobot_api.py)
- [octobot/octobot_channel_consumer.py](octobot/octobot_channel_consumer.py)
- [octobot/producers/evaluator_producer.py](octobot/producers/evaluator_producer.py)
- [octobot/producers/exchange_producer.py](octobot/producers/exchange_producer.py)
- [octobot/producers/interface_producer.py](octobot/producers/interface_producer.py)
- [octobot/producers/service_feed_producer.py](octobot/producers/service_feed_producer.py)
- [octobot/task_manager.py](octobot/task_manager.py)
- [packages/tentacles_manager/tests/configuration/test_tentacle_configuration.py](packages/tentacles_manager/tests/configuration/test_tentacle_configuration.py)
- [packages/tentacles_manager/tests/conftest.py](packages/tentacles_manager/tests/conftest.py)
- [start.py](start.py)
- [tests/unit_tests/community/test_community_tentacles_package.py](tests/unit_tests/community/test_community_tentacles_package.py)
- [tests/unit_tests/community/test_tentacles_packages.py](tests/unit_tests/community/test_tentacles_packages.py)
- [tests/unit_tests/test_configuration_manager.py](tests/unit_tests/test_configuration_manager.py)
- [tests/unit_tests/test_octobot_version.py](tests/unit_tests/test_octobot_version.py)
- [tests/unit_tests/updater/test_updater.py](tests/unit_tests/updater/test_updater.py)

</details>



The OctoBot core architecture is built on an asynchronous, event-driven foundation designed to handle high-frequency market data and complex trading strategies concurrently. At its heart, the system utilizes a centralized `OctoBot` instance that orchestrates lifecycle management, inter-module communication via a pub/sub channel system, and a "Producer/Consumer" pattern for data flow.

### The OctoBot Class

The `OctoBot` class [octobot/octobot.py:54-119]() serves as the central hub of the application. It initializes all major components, manages the configuration state through the `ConfigurationManager` [octobot/octobot.py:72-73](), and maintains the global `OctoBotChannel` via the `OctoBotChannelGlobalConsumer` [octobot/octobot.py:90]().

**Key Responsibilities:**
*   **State Management:** Tracks bot initialization status, start time, and unique `bot_id` [octobot/octobot.py:62-93]().
*   **Component Orchestration:** Houses the `Initializer`, `TaskManager`, and the four primary Producers (Exchange, Evaluator, Interface, and Service Feed) [octobot/octobot.py:105-115]().
*   **API Access:** Provides an `OctoBotAPI` instance [octobot/octobot.py:96]() for internal and external requests to the running bot.
*   **Automation:** Orchestrates the `Automation` engine for event-based triggers [octobot/octobot.py:166]().

### High-Level Component Interaction

The following diagram illustrates how the core entities relate to the runtime environment and the communication bus.

**System Component Map**
```mermaid
graph TD
    subgraph "Runtime_Environment"
        TM["TaskManager [octobot/task_manager.py]"]
        Loop["asyncio_Event_Loop"]
    end

    subgraph "Core_Hub"
        OB["OctoBot_Class [octobot/octobot.py]"]
        Init["Initializer [octobot/initializer.py]"]
        CM["ConfigurationManager [octobot/configuration_manager.py]"]
        API["OctoBotAPI [octobot/octobot_api.py]"]
    end

    subgraph "Communication_Bus"
        GC["OctoBotChannelGlobalConsumer [octobot/octobot_channel_consumer.py]"]
        Chan["OctoBot_Channel_PubSub"]
    end

    OB --> TM
    OB --> Init
    OB --> CM
    OB --> API
    TM --> Loop
    OB --> GC
    GC --> Chan
    
    Chan -.->|"Events/Data"| Producers["Producers [octobot/producers/]"]
```
**Sources:** [octobot/octobot.py:54-117](), [octobot/task_manager.py:35-56](), [octobot/initializer.py:23-30](), [octobot/octobot_api.py:40-46]()

---

### OctoBot Lifecycle & Task Manager
The bot's execution is managed by the `TaskManager` [octobot/task_manager.py:35](), which encapsulates the `asyncio` event loop. It handles the transition from synchronous startup (CLI) to the asynchronous runtime via `run_forever` [octobot/task_manager.py:84-97](). The `Initializer` [octobot/initializer.py:23]() handles the sequential setup of databases, tentacle configurations, and internal communication channels before the bot starts processing market data. The bot enters a "ready" state only after `initialize()` [octobot/octobot.py:120-132]() completes.

For details, see [OctoBot Lifecycle & Task Manager](#2.1).

**Sources:** [octobot/task_manager.py:57-97](), [octobot/initializer.py:23-57](), [octobot/octobot.py:120-132]()

---

### Producer & Consumer Architecture
OctoBot uses a specialized Producer pattern to decouple data acquisition from data processing. 
*   **Producers:** Classes such as `ExchangeProducer` [octobot/octobot.py:137](), `EvaluatorProducer` [octobot/octobot.py:139](), `InterfaceProducer` [octobot/octobot.py:140](), and `ServiceFeedProducer` [octobot/octobot.py:141]() publish events to the internal channel.
*   **Channels:** All data is published to the `OctoBotChannel` using the `send` method inherited from `OctoBotChannelProducer`.
*   **Consumers:** The `OctoBotChannelGlobalConsumer` [octobot/octobot.py:90]() manages subscribers that react to specific message types, such as market updates or signal changes.

For details, see [Producer & Consumer Architecture](#2.2).

**Sources:** [octobot/octobot.py:133-149](), [octobot/producers/exchange_producer.py:28-38](), [octobot/producers/evaluator_producer.py:27-39](), [octobot/producers/interface_producer.py:31-43](), [octobot/producers/service_feed_producer.py:29-40]()

---

### Async Logging & Monitoring
To prevent I/O blocking in the trading loop, OctoBot implements a non-blocking logging system. The `OctoBotChannelGlobalConsumer` attaches a dedicated logger consumer [octobot/octobot.py:134-136]() that listens to the internal channel via `init_octobot_chan_logger`. This allows the bot to broadcast system events and trading data—such as OHLCV updates, balance changes, and trade executions—across different interfaces simultaneously.

For details, see [Async Logging & Monitoring](#2.3).

**Sources:** [octobot/octobot.py:134-136](), [octobot/producers/evaluator_producer.py:49-49]()

---

### Code Entity Relationship
This diagram bridges the functional names to the specific classes and files responsible for the core execution.

**Core Entity Relationships**
```mermaid
classDiagram
    class OctoBot {
        +bot_id: str
        +global_consumer: OctoBotChannelGlobalConsumer
        +initialize()
        +create_producers()
    }
    class TaskManager {
        +async_loop: AbstractEventLoop
        +run_forever(coroutine)
        +stop_tasks()
    }
    class Initializer {
        +create(init_bot_storage)
    }
    class OctoBotChannelGlobalConsumer {
        +octobot_channel: OctoBotChannel
        +add_consumer(consumer)
        +initialize()
    }
    class ConfigurationManager {
        +add_element(key, element)
        +get_edited_config(key)
    }

    OctoBot "1" *-- "1" TaskManager : manages_loop
    OctoBot "1" *-- "1" Initializer : handles_setup
    OctoBot "1" *-- "1" OctoBotChannelGlobalConsumer : communicates_via
    OctoBot "1" *-- "1" ConfigurationManager : stores_state
    OctoBotChannelGlobalConsumer "1" o-- "n" OctoBotChannelProducer : receives_from
```
**Sources:** [octobot/octobot.py:54-117](), [octobot/task_manager.py:35-56](), [octobot/initializer.py:23-30](), [octobot/configuration_manager.py:1-40]()

---

