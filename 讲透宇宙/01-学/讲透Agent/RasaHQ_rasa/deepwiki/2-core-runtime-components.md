<!-- source: DeepWiki mcp.deepwiki.com · repo RasaHQ/rasa · page 2 Core Runtime Components · fetched 2026-11-13 -->

# Core Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/static/spec/rasa.yml](docs/static/spec/rasa.yml)
- [rasa/core/actions/action.py](rasa/core/actions/action.py)
- [rasa/core/actions/forms.py](rasa/core/actions/forms.py)
- [rasa/core/agent.py](rasa/core/agent.py)
- [rasa/core/channels/facebook.py](rasa/core/channels/facebook.py)
- [rasa/core/channels/hangouts.py](rasa/core/channels/hangouts.py)
- [rasa/core/channels/rest.py](rasa/core/channels/rest.py)
- [rasa/core/constants.py](rasa/core/constants.py)
- [rasa/core/http_interpreter.py](rasa/core/http_interpreter.py)
- [rasa/core/processor.py](rasa/core/processor.py)
- [rasa/core/run.py](rasa/core/run.py)
- [rasa/core/test.py](rasa/core/test.py)
- [rasa/core/training/interactive.py](rasa/core/training/interactive.py)
- [rasa/core/training/story_conflict.py](rasa/core/training/story_conflict.py)
- [rasa/core/training/training.py](rasa/core/training/training.py)
- [rasa/server.py](rasa/server.py)
- [rasa/shared/core/constants.py](rasa/shared/core/constants.py)
- [rasa/shared/core/domain.py](rasa/shared/core/domain.py)
- [rasa/shared/core/slots.py](rasa/shared/core/slots.py)
- [rasa/shared/core/trackers.py](rasa/shared/core/trackers.py)
- [rasa/shared/utils/common.py](rasa/shared/utils/common.py)
- [tests/conftest.py](tests/conftest.py)
- [tests/core/actions/test_forms.py](tests/core/actions/test_forms.py)
- [tests/core/conftest.py](tests/core/conftest.py)
- [tests/core/test_actions.py](tests/core/test_actions.py)
- [tests/core/test_agent.py](tests/core/test_agent.py)
- [tests/core/test_evaluation.py](tests/core/test_evaluation.py)
- [tests/core/test_examples.py](tests/core/test_examples.py)
- [tests/core/test_processor.py](tests/core/test_processor.py)
- [tests/core/test_restore.py](tests/core/test_restore.py)
- [tests/core/test_test.py](tests/core/test_test.py)
- [tests/core/training/test_interactive.py](tests/core/training/test_interactive.py)
- [tests/core/training/test_story_conflict.py](tests/core/training/test_story_conflict.py)
- [tests/integration_tests/core/actions/test_action.py](tests/integration_tests/core/actions/test_action.py)
- [tests/shared/core/test_domain.py](tests/shared/core/test_domain.py)
- [tests/shared/core/test_slots.py](tests/shared/core/test_slots.py)
- [tests/shared/core/test_trackers.py](tests/shared/core/test_trackers.py)
- [tests/shared/utils/test_common.py](tests/shared/utils/test_common.py)
- [tests/test_server.py](tests/test_server.py)

</details>



This document provides an overview of Rasa's core architecture, explaining the main components and their interactions in the runtime system. The architecture described here focuses on how Rasa processes messages, maintains conversation state, and determines which actions to take. For information about the NLU components, see [NLU Components](#3), and for details about the dialogue policies, see [Dialogue Policies](#4).

## High-Level Architecture

Rasa's architecture is designed around a conversational AI workflow where user messages are processed by various components to determine appropriate responses. The system comprises several key components that work together to handle conversations.

```mermaid
graph TD
    classDef important fill:#f96,stroke:#333,stroke-width:2px
    classDef secondary fill:#afd,stroke:#333,stroke-width:1px

    User["User"] -->|"sends message"| InputChannel["Input Channels"]
    InputChannel -->|"webhooks"| Server["Rasa Server"]:::important
    Server -->|"routes to"| Agent["Agent"]:::important
    Agent -->|"handles message"| MessageProcessor["Message Processor"]:::important
    MessageProcessor -->|"extracts intent/entities"| NLU["NLU Pipeline"]:::important
    MessageProcessor -->|"updates"| DialogueTracker["Dialogue Tracker"]:::important
    MessageProcessor -->|"predicts next action"| PolicyEnsemble["Policy Ensemble"]:::important
    MessageProcessor -->|"executes"| Action["Action Execution"]:::important
    Action -->|"generates response"| OutputChannel["Output Channel"]
    OutputChannel -->|"Response to"| User
    
    Domain["Domain"]:::important --> NLU
    Domain --> PolicyEnsemble
    Domain --> Action
    Domain --> DialogueTracker
    
    TrackerStore["Tracker Store"]:::important <--> DialogueTracker
    LockStore["Lock Store"]:::secondary --> DialogueTracker
    EventBroker["Event Broker"]:::secondary <-- "Events" --- DialogueTracker
```

Sources:
- [rasa/server.py:1-127](rasa/server.py:1-127)
- [rasa/core/agent.py:38-112](rasa/core/agent.py:38-112)
- [rasa/core/processor.py:1-40](rasa/core/processor.py:1-40)
- [rasa/shared/core/domain.py:1-68](rasa/shared/core/domain.py:1-68)

## Key Components

### Server

The Rasa Server provides HTTP endpoints for interacting with the system. It handles requests from various input channels, manages conversations, and returns responses.

Key responsibilities:
- Exposing REST API endpoints for conversations
- Routing messages to the Agent
- Managing model loading
- Authenticating requests
- Handling multiple conversations

```mermaid
graph TD
    API["/"] -->|"Hello from Rasa"| Server["Rasa Server"]
    API_Status["/status"] -->|"Returns model status"| Server
    API_Version["/version"] -->|"Returns Rasa version"| Server
    API_Parse["/model/parse"] -->|"Parses a message"| Server
    API_Train["/model/train"] -->|"Trains a model"| Server
    API_Conversations["/conversations/{id}/..."] -->|"Manages conversations"| Server
    Server -->|"Creates and loads"| Agent["Agent"]
```

Sources:
- [rasa/server.py:640-726](rasa/server.py:640-726)
- [rasa/server.py:973-995](rasa/server.py:973-995)
- [rasa/server.py:260-379](rasa/server.py:260-379)

### Agent

The Agent is the central coordination component in Rasa. It's responsible for:
- Loading and maintaining the trained model
- Coordinating message handling
- Managing the conversation flow
- Interacting with tracker stores and action endpoints

The Agent is the entry point for handling messages, and it delegates the actual processing to the MessageProcessor.

```python
# Agent's main workflow
async def handle_message(self, message: UserMessage) -> Optional[List[Dict[Text, Any]]]:
    processor = self.processor
    await processor.handle_message(message)
```

Sources:
- [rasa/core/agent.py:1-112](rasa/core/agent.py:1-112)
- [rasa/core/agent.py:473-506](rasa/core/agent.py:473-506)
- [tests/core/test_agent.py:1-16](tests/core/test_agent.py:1-16)

### Message Processor

The MessageProcessor is a core component that handles the logic of processing user messages. It's responsible for:
- Parsing messages using NLU
- Updating the dialogue state tracker
- Running policies to predict the next action
- Executing actions
- Handling session management

```mermaid
sequenceDiagram
    participant User
    participant Agent
    participant MessageProcessor
    participant NLU
    participant Tracker
    participant PolicyEnsemble
    participant ActionExecutor

    User->>Agent: send message
    Agent->>MessageProcessor: handle_message()
    MessageProcessor->>NLU: parse_message()
    NLU-->>MessageProcessor: intent & entities
    MessageProcessor->>Tracker: log_message()
    MessageProcessor->>Tracker: run_action_extract_slots()
    MessageProcessor->>PolicyEnsemble: predict_next_action()
    PolicyEnsemble-->>MessageProcessor: next action
    MessageProcessor->>ActionExecutor: run()
    ActionExecutor-->>MessageProcessor: events
    MessageProcessor->>Tracker: update_with_events()
    MessageProcessor-->>Agent: response
    Agent-->>User: sends response
```

Sources:
- [rasa/core/processor.py:84-153](rasa/core/processor.py:84-153)
- [rasa/core/processor.py:251-272](rasa/core/processor.py:251-272)
- [tests/core/test_processor.py:98-153](tests/core/test_processor.py:98-153)

### Dialogue State Tracker

The DialogueStateTracker maintains the state of a conversation. It's responsible for:
- Storing the history of events in a conversation
- Providing access to the current state
- Updating state based on new events
- Maintaining slot values and active forms

Each conversation has its own tracker, identified by a unique conversation ID.

Sources:
- [rasa/shared/core/trackers.py:1-107](rasa/shared/core/trackers.py:1-107)
- [rasa/core/processor.py:374-397](rasa/core/processor.py:374-397)
- [tests/core/test_processor.py:119-127](tests/core/test_processor.py:119-127)

### Domain

The Domain defines the universe in which the bot operates. It specifies:
- Intents that the bot can recognize
- Entities that can be extracted
- Slots that store conversation context
- Actions the bot can take
- Responses the bot can use
- Forms for structured information collection

The Domain is used by many components throughout the system to understand the capabilities and constraints of the bot.

Sources:
- [rasa/shared/core/domain.py:160-229](rasa/shared/core/domain.py:160-229)
- [tests/shared/core/test_domain.py:52-64](tests/shared/core/test_domain.py:52-64)

### Policy Ensemble

The Policy Ensemble contains multiple policies that work together to predict the next action. Key policies include:
- TEDPolicy: Machine learning policy based on transformer architecture
- RulePolicy: Rule-based policy for deterministic behaviors
- MemoizationPolicy: Policy that remembers action sequences from training data

Policies use the current state of the conversation to predict the most appropriate next action.

```mermaid
graph TD
    subgraph "Policy Ensemble"
        TEDPolicy["TEDPolicy"]
        RulePolicy["RulePolicy"]
        MemoizationPolicy["MemoizationPolicy"]
    end
    
    Tracker["Dialogue Tracker"] -->|"Current state"| TEDPolicy
    Tracker -->|"Current state"| RulePolicy
    Tracker -->|"Current state"| MemoizationPolicy
    
    TEDPolicy -->|"Prediction"| Ensemble["Policy Prediction"]
    RulePolicy -->|"Prediction"| Ensemble
    MemoizationPolicy -->|"Prediction"| Ensemble
    
    Ensemble -->|"Next action"| ActionExecutor["Action Executor"]
```

Sources:
- [rasa/core/policies/ted_policy.py:151-169](rasa/core/policies/ted_policy.py:151-169)
- [rasa/core/processor.py:509-543](rasa/core/processor.py:509-543)

### Actions

Actions define what the bot can do. The main types of actions include:
- ActionBotResponse: For sending predefined responses
- ActionEndToEndResponse: For sending directly generated responses
- RemoteAction: For calling actions implemented in a separate action server
- FormAction: For handling multi-turn form filling

```mermaid
graph TD
    subgraph "Action Types"
        Action["Action (base class)"]
        ActionBotResponse["ActionBotResponse"]
        ActionEndToEndResponse["ActionEndToEndResponse"]
        ActionRetrieveResponse["ActionRetrieveResponse"]
        RemoteAction["RemoteAction"]
        FormAction["FormAction"]
        DefaultActions["Default Actions (Listen, Restart, etc.)"]
    end
    
    Action --> ActionBotResponse
    Action --> ActionEndToEndResponse
    Action --> ActionRetrieveResponse
    Action --> RemoteAction
    Action --> FormAction
    Action --> DefaultActions
    
    MessageProcessor["Message Processor"] -->|"execute action"| Action
    Action -->|"generates"| Events["Events (SlotSet, BotUttered, etc.)"]
    Events -->|"update"| Tracker["Dialogue Tracker"]
```

Sources:
- [rasa/core/actions/action.py:232-265](rasa/core/actions/action.py:232-265)
- [rasa/core/actions/action.py:286-332](rasa/core/actions/action.py:286-332)
- [tests/core/test_actions.py:15-29](tests/core/test_actions.py:15-29)

## Conversation Processing Flow

The flow of a message through the Rasa architecture follows these steps:

1. A user sends a message through an input channel (e.g., REST, Slack, Telegram)
2. The message is received by the Rasa Server 
3. The Server passes the message to the Agent
4. The Agent delegates to the MessageProcessor
5. The MessageProcessor:
   - Parses the message to extract intent and entities
   - Updates the DialogueStateTracker with new events
   - Runs slot extraction to populate slots from entities
   - Predicts the next action using policies
   - Executes the selected action
   - Updates the tracker with resulting events
6. The response from the action is sent back to the user

```mermaid
sequenceDiagram
    participant User
    participant InputChannel as Input Channel
    participant Server as Rasa Server
    participant Agent
    participant MP as Message Processor
    participant NLU as NLU Pipeline
    participant Tracker as Dialogue Tracker
    participant Policies as Policy Ensemble
    participant Actions as Action Executor
    participant OutputChannel as Output Channel

    User->>InputChannel: Send message
    InputChannel->>Server: Forward message
    Server->>Agent: handle_message()
    Agent->>MP: handle_message()
    
    MP->>NLU: parse_message()
    NLU-->>MP: Intent & entities
    MP->>Tracker: log_message()
    
    MP->>Actions: run_action_extract_slots()
    Actions-->>MP: Slot events
    MP->>Tracker: update_with_events()
    
    MP->>Policies: predict_next_action()
    Policies-->>MP: Next action
    MP->>Actions: run()
    Actions-->>MP: Response events
    MP->>Tracker: update_with_events()
    
    MP-->>Agent: Response
    Agent-->>OutputChannel: Send response
    OutputChannel-->>User: Show response
```

Sources:
- [rasa/core/processor.py:152-170](rasa/core/processor.py:152-170)
- [rasa/core/processor.py:180-211](rasa/core/processor.py:180-211)
- [tests/core/test_processor.py:98-107](tests/core/test_processor.py:98-107)

## Storage and Persistence

Rasa uses several storage mechanisms to maintain conversation state and improve scalability:

### Tracker Store

The TrackerStore persists conversation state, allowing conversations to continue across server restarts. Common implementations include:
- InMemoryTrackerStore: For development and testing
- SQLTrackerStore: For production using SQL databases
- MongoTrackerStore: For production using MongoDB
- RedisTrackerStore: For production using Redis

### Lock Store

The LockStore provides concurrency control, ensuring that only one process updates a conversation at a time. This is especially important in distributed environments.

### Event Broker

The EventBroker publishes conversation events to external systems for monitoring, analytics, or integration. Implementations include:
- PikaEventBroker: For RabbitMQ
- KafkaEventBroker: For Apache Kafka

```mermaid
graph TD
    MessageProcessor["Message Processor"] -->|"update"| Tracker["Dialogue Tracker"]
    Tracker -->|"save"| TrackerStore["Tracker Store"]
    Tracker -->|"publish events"| EventBroker["Event Broker"]
    
    subgraph "Tracker Store Implementations"
        InMemoryTrackerStore["InMemoryTrackerStore"]
        SQLTrackerStore["SQLTrackerStore"]
        MongoTrackerStore["MongoTrackerStore"]
        RedisTrackerStore["RedisTrackerStore"]
    end
    
    subgraph "Event Broker Implementations"
        PikaEventBroker["PikaEventBroker"]
        KafkaEventBroker["KafkaEventBroker"]
    end
    
    TrackerStore --> InMemoryTrackerStore
    TrackerStore --> SQLTrackerStore
    TrackerStore --> MongoTrackerStore
    TrackerStore --> RedisTrackerStore
    
    EventBroker --> PikaEventBroker
    EventBroker --> KafkaEventBroker
```

Sources:
- [rasa/core/brokers/pika.py:29-76](rasa/core/brokers/pika.py:29-76)
- [rasa/core/brokers/kafka.py:1-8](rasa/core/brokers/kafka.py:1-8)
- [tests/core/test_broker.py:1-16](tests/core/test_broker.py:1-16)

## Integration Interfaces

Rasa provides several interfaces for integration with external systems:

### Input and Output Channels

Input and output channels handle communication with users through various platforms like:
- REST: For custom integration
- Slack: For Slack integration
- Telegram: For Telegram integration
- Facebook Messenger: For Facebook integration

### Custom Actions

Custom actions allow extending the bot's capabilities by implementing actions in an external action server. The communication between Rasa and the action server happens over HTTP.

```mermaid
graph TD
    subgraph "Rasa Server" 
        MP["Message Processor"]
        RemoteAction["RemoteAction"]
    end
    
    subgraph "Action Server"
        ActionEndpoint["HTTP Endpoint"]
        CustomAction1["Custom Action 1"]
        CustomAction2["Custom Action 2"]
    end
    
    MP -->|"execute action"| RemoteAction
    RemoteAction -->|"HTTP request"| ActionEndpoint
    ActionEndpoint -->|"execute"| CustomAction1
    ActionEndpoint -->|"execute"| CustomAction2
    CustomAction1 -->|"HTTP response"| RemoteAction
    CustomAction2 -->|"HTTP response"| RemoteAction
    RemoteAction -->|"events"| MP
```

Sources:
- [rasa/core/actions/action.py:469-536](rasa/core/actions/action.py:469-536)
- [tests/core/test_actions.py:240-296](tests/core/test_actions.py:240-296)

## Natural Language Understanding

While detailed in its own section [NLU Components](#3), the NLU pipeline plays a crucial role in the core architecture:

1. Receives user messages from the MessageProcessor
2. Extracts intents, entities, and other linguistic features
3. Returns structured data used for dialogue management

Key NLU components include:
- DIETClassifier: For intent classification and entity extraction
- ResponseSelector: For selecting appropriate responses for retrieval intents
- EntityExtractors: For identifying entities in user messages

Sources:
- [rasa/nlu/classifiers/diet_classifier.py:133-144](rasa/nlu/classifiers/diet_classifier.py:133-144)
- [rasa/nlu/selectors/response_selector.py:113-130](rasa/nlu/selectors/response_selector.py:113-130)
- [tests/nlu/classifiers/test_diet_classifier.py:24-102](tests/nlu/classifiers/test_diet_classifier.py:24-102)

## Dialogue Policies

Covered in more detail in [Dialogue Policies](#4), policies are responsible for determining the next action based on the conversation state. Key policies include:

- TEDPolicy: A transformer-based neural network that learns patterns from dialogue history
- RulePolicy: For implementing deterministic rules based on conditions
- MemoizationPolicy: For learning and recalling exact dialogue patterns

Sources:
- [rasa/core/policies/ted_policy.py:151-169](rasa/core/policies/ted_policy.py:151-169)
- [tests/core/policies/test_ted_policy.py](tests/core/policies/test_ted_policy.py)

## Summary

Rasa's core architecture is built around a set of modular components that work together to process messages, track conversation state, and decide on appropriate actions. The main flow involves:

1. Users communicate via input channels
2. Messages are processed by the NLU pipeline
3. Conversation state is tracked and updated
4. Policies determine the next actions
5. Actions are executed and generate responses
6. Users receive responses via output channels

This architecture allows for flexibility in extending or customizing components while maintaining a consistent conversation processing flow.

Sources:
- [rasa/server.py](rasa/server.py)
- [rasa/core/agent.py](rasa/core/agent.py)
- [rasa/core/processor.py](rasa/core/processor.py)
- [rasa/shared/core/domain.py](rasa/shared/core/domain.py)
- [rasa/core/actions/action.py](rasa/core/actions/action.py)

---

