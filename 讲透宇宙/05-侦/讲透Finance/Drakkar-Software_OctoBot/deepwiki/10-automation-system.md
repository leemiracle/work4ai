<!-- source: DeepWiki mcp.deepwiki.com · repo Drakkar-Software/OctoBot · page 10 Automation System · fetched 2026-11-12 -->

# Automation System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [octobot/automation/__init__.py](octobot/automation/__init__.py)
- [octobot/automation/automation.py](octobot/automation/automation.py)
- [packages/flow/octobot_flow/entities/__init__.py](packages/flow/octobot_flow/entities/__init__.py)
- [packages/flow/octobot_flow/entities/automations/__init__.py](packages/flow/octobot_flow/entities/automations/__init__.py)
- [packages/flow/octobot_flow/entities/automations/automation_details.py](packages/flow/octobot_flow/entities/automations/automation_details.py)
- [packages/flow/octobot_flow/entities/automations/octobot_process_state.py](packages/flow/octobot_flow/entities/automations/octobot_process_state.py)
- [packages/flow/octobot_flow/entities/community/trading_signal.py](packages/flow/octobot_flow/entities/community/trading_signal.py)
- [packages/flow/octobot_flow/repositories/community/__init__.py](packages/flow/octobot_flow/repositories/community/__init__.py)
- [packages/flow/octobot_flow/repositories/community/trading_signals_channel.py](packages/flow/octobot_flow/repositories/community/trading_signals_channel.py)
- [packages/protocol/docs/AutomationConfiguration.md](packages/protocol/docs/AutomationConfiguration.md)
- [packages/protocol/octobot_protocol/models/automation_configuration.py](packages/protocol/octobot_protocol/models/automation_configuration.py)

</details>



The OctoBot Automation System is a flexible engine designed to execute specific tasks based on market events or bot states. It allows users and developers to define "If-This-Then-That" logic within the trading environment, enabling automated responses such as stopping trading when a loss threshold is hit, sending notifications based on price movements, or mirroring accounts.

The system is built on a modular architecture where each automation consists of a **Trigger**, optional **Conditions**, and one or more **Actions**. These components are implemented as tentacles, allowing for easy extension of the automation capabilities.

### Automation Engine Overview

The core of the system is the `Automation` class [octobot/automation/automation.py:48-55](), which manages the lifecycle of all configured automations. It is responsible for loading configurations, initializing the necessary tentacle instances, and managing the asynchronous tasks that monitor for trigger events.

In advanced or distributed deployments (such as the OctoBot Node), the execution logic is orchestrated by the `AutomationDetails` entity [packages/flow/octobot_flow/entities/automations/automation_details.py:25-34](), which bundles an `ActionsDAG` [packages/flow/octobot_flow/entities/actions/actions_dag.py:1-20]() defining the workflow, along with account elements and execution state. The system can also respond to internal community events via the `TradingSignal` model [packages/flow/octobot_flow/entities/community/trading_signal.py:7-11]().

#### System Flow Diagram
The following diagram illustrates how the `Automation` class orchestrates the interaction between triggers, conditions, and actions, and how it maps to the underlying `octobot_flow` execution logic used in distributed modes.

**Automation Execution Flow**
```mermaid
graph TD
    subgraph "OctoBot Core Loop (Standard Mode)"
        A["[Automation]._run_automation()"] --> B["[AbstractTriggerEvent].wait_for_event()"]
        B --> C{"Event Triggered?"}
        C -- "Yes" --> D["[AbstractCondition].check_condition()"]
        D -- "All Conditions Met" --> E["[AbstractAction].execute()"]
        E --> B
        D -- "Condition Failed" --> B
    end

    subgraph "Flow Execution Engine (Node Mode)"
        F["[AutomationDetails]"] --> G["[ActionsDAG]"]
        G --> H["[octobot_flow] Execution"]
        H -- "Re-Schedule" --> F
    end

    subgraph "Data Entities Mapping"
        direction LR
        AE["Automation Class"] --- A
        ATE["AbstractTriggerEvent"] --- B
        AC["AbstractCondition"] --- D
        AA["AbstractAction"] --- E
        AD["AutomationDetails"] --- F
        DAG["ActionsDAG"] --- G
    end
```
Sources: [octobot/automation/automation.py:107-112](), [octobot/automation/automation.py:228-251](), [packages/flow/octobot_flow/entities/automations/automation_details.py:25-42](), [packages/flow/octobot_flow/entities/actions/actions_dag.py:1-20]()

---

### Key Components

The automation engine utilizes a structured data model to represent and execute logic:

| Component | Class / Base Class | Role |
| :--- | :--- | :--- |
| **Automation Manager** | `Automation` | Manages lifecycle (`start`, `stop`, `restart`) of tasks in standard mode [octobot/automation/automation.py:48](). |
| **Automation Logic** | `AutomationDetails` | Groups a trigger, conditions, and an `ActionsDAG` [octobot/automation/automation.py:36-40]() [packages/flow/octobot_flow/entities/automations/automation_details.py:25-42](). |
| **Trigger Event** | `AbstractTriggerEvent` | Defines the event that starts the automation (e.g., price change, timer) [octobot/automation/bases/abstract_trigger_event.py:1-10](). |
| **Condition** | `AbstractCondition` | Optional check performed after a trigger [octobot/automation/bases/abstract_condition.py:1-10](). |
| **Action** | `AbstractAction` | Task executed when trigger and conditions are met [octobot/automation/bases/abstract_action.py:1-10](). |
| **Configuration** | `AutomationConfiguration` | Protocol model for defining automation metadata and account references [packages/protocol/octobot_protocol/models/automation_configuration.py:29-40](). |

For a deep dive into the class hierarchy and the task execution loop, see **[Automation Architecture](#10.1)**.

---

### Configuration and Tentacles

Automations are configured via the OctoBot interface and stored in the bot's configuration. Each step of an automation (Trigger, Condition, Action) is a specific type of tentacle.

- **Loading:** The `Automation` class uses `tentacles_management` to discover available steps [octobot/automation/automation.py:141-150]().
- **User Inputs:** Each automation step can define its own required parameters which are gathered via `init_user_inputs` [octobot/automation/automation.py:174-180]().
- **Persistence:** Configurations are managed through the `tentacles_manager_api` to ensure they persist across bot restarts [octobot/automation/automation.py:124-132]().
- **Execution State:** The `AutomationState` entity tracks the current progress and state of a flow-based automation [packages/flow/octobot_flow/entities/automations/automation_state.py:1-15]().
- **Process Management:** In distributed environments, `OctobotProcessState` is used to track the status of child processes managed by automations [packages/flow/octobot_flow/entities/automations/octobot_process_state.py:10-26]().

#### Configuration Mapping
The following diagram maps the high-level automation concepts to their implementation in the tentacles system and the protocol layer.

**Automation Entity Mapping**
```mermaid
classDiagram
    class "AbstractTentacle" {
        <<Interface>>
    }
    class "Automation" {
        +automation_tasks: list
        +automation_details: list
        +start()
        +stop()
    }
    class "AutomationStep" {
        +get_name()
        +get_description()
    }
    class "AutomationConfiguration" {
        +id: str
        +strategy: StrategyReference
        +accounts: list
    }
    class "AutomationDetails" {
        +metadata: AutomationMetadata
        +actions_dag: ActionsDAG
        +exchange_account_elements: ExchangeAccountElements
    }

    "AbstractTentacle" <|-- "Automation"
    "AutomationStep" <|-- "AbstractTriggerEvent"
    "AutomationStep" <|-- "AbstractCondition"
    "AutomationStep" <|-- "AbstractAction"
    "Automation" ..> "AutomationStep" : manages
    "AutomationConfiguration" ..> "AutomationDetails" : configures
```
Sources: [octobot/automation/automation.py:48-55](), [octobot/automation/automation.py:151-164](), [packages/protocol/octobot_protocol/models/automation_configuration.py:29-40](), [packages/flow/octobot_flow/entities/automations/automation_details.py:25-42]()

---

### Built-in Capabilities

OctoBot comes with several pre-defined automation components and sophisticated communication mechanisms:

- **Triggers:** Periodic checks (time-based), price threshold crossings, and profitability changes.
- **Actions:** Notification dispatch (Telegram/Web), order cancellation, and stopping the trading engine.
- **Internal Signaling:** The `TradingSignalsChannel` allows the automation system to produce or consume internal signals [packages/flow/octobot_flow/repositories/community/trading_signals_channel.py:22-26]().
- **Community Integration:** Automations can be linked to `CommunityRepository` for authentication and custom community actions [packages/flow/octobot_flow/repositories/community/community_repository.py:1-15]().
- **Process Control:** The `is_run_octobot_process_dsl_action` utility identifies actions that manage independent OctoBot process lifecycles [packages/flow/octobot_flow/entities/automations/octobot_process_state.py:42-49]().

For a complete list of available triggers and actions and their configuration parameters, see **[Built-in Triggers, Conditions & Actions](#10.2)**.

---
**Sources:**
- [octobot/automation/automation.py:1-251]()
- [octobot/automation/__init__.py:1-41]()
- [packages/flow/octobot_flow/entities/automations/automation_details.py:1-57]()
- [packages/flow/octobot_flow/entities/automations/octobot_process_state.py:1-64]()
- [packages/protocol/octobot_protocol/models/automation_configuration.py:1-112]()
- [packages/flow/octobot_flow/repositories/community/trading_signals_channel.py:1-58]()

---

