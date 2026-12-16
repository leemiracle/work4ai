# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.typo-ci.yml](.typo-ci.yml)
- [CHANGELOG.mdx](CHANGELOG.mdx)
- [LICENSE.txt](LICENSE.txt)
- [NOTICE](NOTICE)
- [README.md](README.md)
- [docs/docs/command-line-interface.mdx](docs/docs/command-line-interface.mdx)
- [docs/docs/components.mdx](docs/docs/components.mdx)
- [docs/docs/default-actions.mdx](docs/docs/default-actions.mdx)
- [docs/docs/domain.mdx](docs/docs/domain.mdx)
- [docs/docs/forms.mdx](docs/docs/forms.mdx)
- [docs/docs/generating-nlu-data.mdx](docs/docs/generating-nlu-data.mdx)
- [docs/docs/introduction.mdx](docs/docs/introduction.mdx)
- [docs/docs/migration-guide.mdx](docs/docs/migration-guide.mdx)
- [docs/docs/nlu-training-data.mdx](docs/docs/nlu-training-data.mdx)
- [docs/docs/policies.mdx](docs/docs/policies.mdx)
- [docs/docs/rasa-pro.mdx](docs/docs/rasa-pro.mdx)
- [docs/docs/training-data-format.mdx](docs/docs/training-data-format.mdx)
- [docs/sidebars.js](docs/sidebars.js)
- [poetry.lock](poetry.lock)
- [pyproject.toml](pyproject.toml)
- [rasa/nlu/extractors/entity_synonyms.py](rasa/nlu/extractors/entity_synonyms.py)
- [rasa/version.py](rasa/version.py)
- [scripts/release.py](scripts/release.py)
- [tests/nlu/extractors/test_entity_synonyms.py](tests/nlu/extractors/test_entity_synonyms.py)

</details>



This page provides a technical overview of the Rasa framework, an open-source machine learning system for building conversational AI assistants. It explains the core architecture, main components, and workflows involved in building, training, and running Rasa assistants.

Rasa is designed to process natural language input, maintain conversation state, predict appropriate responses, and integrate with various messaging platforms. For information about deploying Rasa assistants, see [Deploying Assistants](#6), and for action server details, see [Action Server](#5.1).

Sources: [pyproject.toml:11-24]()

## Core Architecture

Rasa's architecture consists of several interconnected components that together form a complete conversational AI system. The following diagram illustrates how these components work together:

```mermaid
graph TD
    User["User"] -->|"sends message"| InputChannel["Input Channels"]
    InputChannel -->|"webhook"| Server["Rasa Server"]
    Server -->|"processes"| NLU["NLU Pipeline"]
    NLU -->|"Intent & Entities"| DialogueTracker["Dialogue Tracker"]
    DialogueTracker -->|"current state"| PolicyEnsemble["Policy Ensemble"]
    PolicyEnsemble -->|"predicts"| Action["Action Execution"]
    Action -->|"generates response"| OutputChannel["Output Channel"]
    OutputChannel -->|"response"| User
    
    Domain["Domain"] --> NLU
    Domain --> PolicyEnsemble
    Domain --> Action
    
    EventBroker["Event Broker"] <-- "Events" --- DialogueTracker
    TrackerStore["Tracker Store"] <--> DialogueTracker
    LockStore["Lock Store"] --> DialogueTracker

    subgraph "NLU Components"
        NLU --> DIETClassifier["DIET Classifier"]
        NLU --> EntityExtractors["Entity Extractors"]
        NLU --> ResponseSelector["Response Selector"]
    end
    
    subgraph "Policies"
        PolicyEnsemble --> RulePolicy["Rule Policy"]
        PolicyEnsemble --> TEDPolicy["TED Policy"] 
        PolicyEnsemble --> MemoizationPolicy["Memoization Policy"]
    end
```

Sources: [docs/docs/policies.mdx:34-47](), [docs/docs/components.mdx:11-131]()

### Key Components

#### Rasa Server
The central component that receives requests via various input channels, processes them through the NLU pipeline and dialogue management system, and returns responses.

#### NLU Pipeline
Processes user messages to extract intents (what the user wants) and entities (specific information). The pipeline consists of components like tokenizers, featurizers, intent classifiers, and entity extractors.

#### Dialogue Tracker
Maintains the state of the conversation, including past user messages, actions performed, and slot values.

#### Policy Ensemble
Collection of policies that decide what action to take next based on the current conversation state. Different policies specialize in different aspects of conversation management.

#### Action Execution
Executes the selected action, which might be sending a response, calling an API, or updating the conversation state.

#### Domain
Defines the universe in which the assistant operates - the intents, entities, slots, responses, actions, and forms.

#### Storage Components
- **Tracker Store**: Persists conversation state
- **Lock Store**: Manages concurrency for conversations
- **Event Broker**: Publishes events about conversations

Sources: [docs/docs/domain.mdx:1-6](), [docs/docs/policies.mdx:1-6](), [docs/docs/components.mdx:1-9]()

## Request Flow

The following sequence diagram illustrates how a user message flows through the Rasa system:

```mermaid
sequenceDiagram
    participant User
    participant InputChannel as "Input Channel"
    participant Server as "Rasa Server"
    participant NLU as "NLU Pipeline"
    participant Tracker as "Dialogue Tracker"
    participant Policies as "Policy Ensemble"
    participant Actions as "Action Executor"
    
    User->>InputChannel: Send message
    InputChannel->>Server: Forward message
    Server->>NLU: Process message
    NLU->>Server: Return intent & entities
    Server->>Tracker: Update conversation state
    Tracker->>Policies: Get current state
    Policies->>Server: Predict next action
    Server->>Actions: Execute action
    Actions->>InputChannel: Generate response
    InputChannel->>User: Show response
```

Sources: [docs/sidebars.js:176-186]()

## Training Pipeline

Rasa uses a sophisticated training pipeline to transform training data into machine learning models. The diagram below illustrates the training process:

```mermaid
flowchart TD
    CLI["rasa train"] --> TrainingDataImporter["Training Data Importer"]
    
    TrainingDataImporter --> NLUData["NLU Training Data"]
    TrainingDataImporter --> Stories["Stories"]
    TrainingDataImporter --> Rules["Rules"]
    TrainingDataImporter --> Domain["Domain"]
    TrainingDataImporter --> Config["Model Configuration"]
    
    NLUData --> DataValidation["Data Validation"]
    Stories --> DataValidation
    Rules --> DataValidation
    Domain --> DataValidation
    Config --> DataValidation
    
    DataValidation --> |"Valid"| TrainingProcess["Training Process"]
    
    TrainingProcess --> NLUTraining["NLU Model Training"]
    TrainingProcess --> CoreTraining["Dialogue Model Training"]
    
    NLUTraining --> Tokenization["Tokenization"]
    Tokenization --> Featurization["Featurization"]
    Featurization --> Classification["Intent Classification"]
    Featurization --> Extraction["Entity Extraction"]
    
    CoreTraining --> PolicyTraining["Policy Training"]
    
    Classification --> NLUModel["NLU Model"]
    Extraction --> NLUModel
    PolicyTraining --> CoreModel["Core Model"]
    
    NLUModel --> ModelCombination["Model Combination"]
    CoreModel --> ModelCombination
    ModelCombination --> TrainedModel["Final Trained Model"]
```

Sources: [Makefile:132-196](), [docs/docs/command-line-interface.mdx:15-16]()

### Training Data

Rasa uses three types of training data:

1. **NLU Training Data**: Examples of user messages with annotated intents and entities
2. **Stories**: Example conversations showing the flow between user intents and bot actions
3. **Rules**: Specific patterns that should always behave the same way

Training data is typically stored in YAML format, which can be split across multiple files or directories.

Sources: [docs/docs/training-data-format.mdx:1-25](), [docs/docs/nlu-training-data.mdx:1-15]()

### Configuration

The training process is configured in the `config.yml` file, which specifies:
- The NLU pipeline components
- The dialogue policies
- Parameters for each component

Example configuration:

```yaml
recipe: default.v1
language: en

pipeline:
  - name: WhitespaceTokenizer
  - name: CountVectorsFeaturizer
  - name: DIETClassifier
    epochs: 100

policies:
  - name: MemoizationPolicy
  - name: TEDPolicy
    epochs: 200
  - name: RulePolicy
```

Sources: [docs/docs/policies.mdx:7-24](), [docs/docs/components.mdx:45-56]()

## NLU Components

The NLU pipeline consists of a series of components that process user input sequentially. The diagram below shows how these components interact:

```mermaid
flowchart LR
    Message["User Message"] --> Tokenizer["Tokenizer"]
    Tokenizer --> Featurizer["Featurizer"]
    Featurizer --> IntentClassifier["Intent Classifier"]
    Featurizer --> EntityExtractor["Entity Extractor"]
    
    subgraph "Tokenizers"
        WhitespaceTokenizer["WhitespaceTokenizer"]
        SpacyTokenizer["SpacyTokenizer"]
    end
    
    subgraph "Featurizers"
        SpacyFeaturizer["SpacyFeaturizer"]
        RegexFeaturizer["RegexFeaturizer"]
        CountVectorsFeaturizer["CountVectorsFeaturizer"]
        LanguageModelFeaturizer["LanguageModelFeaturizer"]
    end
    
    subgraph "Intent Classifiers"
        DIETClassifier["DIETClassifier"]
        SklearnIntentClassifier["SklearnIntentClassifier"]
    end
    
    subgraph "Entity Extractors"
        DIETClassifier["DIETClassifier"]
        CRFEntityExtractor["CRFEntityExtractor"]
        EntitySynonymMapper["EntitySynonymMapper"]
    end
```

Sources: [docs/docs/components.mdx:132-182](), [rasa/nlu/extractors/entity_synonyms.py:1-14](), [tests/nlu/extractors/test_entity_synonyms.py:1-4]()

### Key NLU Components

| Component Type | Examples | Purpose |
|----------------|----------|---------|
| Language Models | MitieNLP, SpacyNLP | Initialize language processing backends |
| Tokenizers | WhitespaceTokenizer, SpacyTokenizer | Split text into tokens |
| Featurizers | SpacyFeaturizer, CountVectorsFeaturizer | Convert tokens to numeric features |
| Intent Classifiers | DIETClassifier, SklearnIntentClassifier | Predict the user's intent |
| Entity Extractors | CRFEntityExtractor, DIETClassifier | Extract entities from user input |
| Entity Synonyms | EntitySynonymMapper | Map entity synonyms to canonical values |

Sources: [docs/docs/components.mdx:11-43](), [docs/docs/components.mdx:145-179]()

## Dialogue Management

Dialogue management in Rasa is handled by a combination of the tracker and policies. The following diagram illustrates this process:

```mermaid
flowchart TD
    UserInput["User Input"] --> Tracker["Dialogue Tracker"]
    Tracker --> |"Current State"| Policies["Policies"]
    Policies --> |"Predict Action"| Action["Action"]
    Action --> |"Update"| Tracker
    
    subgraph "Policies"
        TEDPolicy["TED Policy"]
        RulePolicy["Rule Policy"]
        MemoizationPolicy["Memoization Policy"]
    end
    
    subgraph "State Tracking"
        DialogueStateTracker["DialogueStateTracker"]
        Events["Events"]
        Slots["Slots"]
    end
    
    subgraph "Actions"
        ActionRespond["Response Actions"]
        ActionListen["Action Listen"]
        FormAction["Form Actions"]
        CustomActions["Custom Actions"]
    end
```

Sources: [docs/docs/policies.mdx:34-65](), [docs/docs/forms.mdx:9-83](), [docs/docs/default-actions.mdx:1-7]()

### Policies

Policies are responsible for predicting the next action based on the current state of the conversation. Key policies include:

1. **TEDPolicy**: A machine learning policy based on transformers for flexible dialogue patterns
2. **RulePolicy**: A rule-based policy for enforcing specific conversation paths
3. **MemoizationPolicy**: Memorizes conversations from training data

Sources: [docs/docs/policies.mdx:82-175]()

### Action Selection

When multiple policies predict different actions, the policy with the highest confidence wins. If there's a tie, policies have different priorities:

| Policy | Priority |
|--------|----------|
| RulePolicy | 6 |
| MemoizationPolicy | 3 |
| UnexpecTEDIntentPolicy | 2 |
| TEDPolicy | 1 |

Sources: [docs/docs/policies.mdx:49-79]()

### Forms

Forms are a special type of action used for collecting structured information from users (slot filling). They manage the process of asking for required information until all necessary slots are filled.

Example form definition:

```yaml
forms:
  restaurant_form:
    required_slots:
      - cuisine
      - num_people
```

Sources: [docs/docs/forms.mdx:20-49]()

## Deployment Components

When deployed, Rasa consists of several components as illustrated in the diagram below:

```mermaid
flowchart TD
    Client["Client Application"] -->|"HTTP/WebSocket"| RasaServer["Rasa Server"]
    RasaServer -->|"HTTP"| ActionServer["Action Server"]
    
    RasaServer --> TrackerStore["Tracker Store"]
    RasaServer --> LockStore["Lock Store"]
    RasaServer --> EventBroker["Event Broker"]
    
    subgraph "Storage Options"
        InMemory["In-Memory"]
        SQL["SQL Database"]
        MongoDB["MongoDB"]
        Redis["Redis"]
    end
    
    subgraph "Event Brokers"
        Kafka["Kafka"]
        Pika["Pika"]
    end
    
    subgraph "Channels"
        REST["REST"]
        WebSocket["WebSocket"]
        Slack["Slack"]
        Facebook["Facebook Messenger"]
        Telegram["Telegram"]
    end
```

Sources: [docs/sidebars.js:67-77](), [docs/docs/command-line-interface.mdx:22-25]()

### Key Components

1. **Rasa Server**: The main server that processes incoming messages
2. **Action Server**: A separate server for running custom actions
3. **Tracker Store**: Stores conversation state (SQL, MongoDB, Redis, etc.)
4. **Lock Store**: Ensures conversation consistency (InMemory, Redis)
5. **Event Broker**: Publishes conversation events (Kafka, Pika)

Sources: [docs/sidebars.js:176-186]()

## Command Line Interface

Rasa provides a comprehensive command line interface for building, training, and running assistants. The most commonly used commands include:

| Command | Purpose |
|---------|---------|
| `rasa init` | Create a new project with example training data |
| `rasa train` | Train a model using NLU data and stories |
| `rasa interactive` | Start an interactive learning session |
| `rasa shell` | Talk to your assistant on the command line |
| `rasa run` | Start a server with your trained model |
| `rasa run actions` | Start an action server |
| `rasa test` | Test a trained Rasa model |
| `rasa data validate` | Check data for inconsistencies |

Sources: [docs/docs/command-line-interface.mdx:12-32](), [Makefile:1-59]()

## Version Information

The current version of Rasa is 3.6.21. The framework supports Python versions 3.8, 3.9, and 3.10.

Sources: [rasa/version.py:1-4](), [pyproject.toml:90-91]()

---

# Page: Terminology and Concepts

# Terminology and Concepts

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [data/test_trackers/tracker_moodbot.json](data/test_trackers/tracker_moodbot.json)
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



## Purpose and Scope

This page defines the fundamental concepts and terminology used throughout the Rasa Open Source codebase. These concepts form the building blocks for understanding how Rasa processes conversations, maintains state, and generates responses. Understanding these terms is essential before diving into specific subsystems like NLU components, dialogue policies, or the runtime server.

For information about the overall system architecture and how components interact, see [System Architecture Overview](#1.2). For training-specific concepts, see [Training Data Formats](#5.2).

---

## Natural Language Understanding (NLU) Concepts

### Intent

An **intent** represents the user's goal or purpose behind a message. Intents are defined in `domain.yml` and training data, and are predicted by NLU classifiers during message processing.

**Code Representation:**
- Constant: `INTENT_NAME_KEY = "name"` in [rasa/shared/nlu/constants.py:22-23]()
- Storage: Parse data dictionary with key `INTENT` containing `{"name": "intent_name", "confidence": 0.95}`
- Domain property: `Domain.intents` and `Domain.intent_properties` in [rasa/shared/core/domain.py:592-599]()

**Special Intent Types:**
- **Retrieval Intents**: Intents with `is_retrieval_intent: true` flag, used for FAQ-style responses. Identified by `IS_RETRIEVAL_INTENT_KEY` in domain properties.
- **Default Intents**: Built-in intents like `/restart`, `/session_start` defined in `DEFAULT_INTENTS` constant [rasa/shared/core/constants.py:19-27]()

**Intent Properties in Domain:**
```python
# From domain YAML, intents can specify:
# - use_entities: list of entities to extract (or True for all)
# - ignore_entities: entities to skip
# Internally converted to used_entities by Domain._transform_intent_properties_for_internal_use()
```

**Sources:** [rasa/shared/core/domain.py:493-590](), [rasa/shared/nlu/constants.py:22-66](), [rasa/core/processor.py:661-694]()

---

### Entity

An **entity** is a structured piece of information extracted from a user message (e.g., "pizza" as a food type, "tomorrow" as a date). Entities can have additional attributes like roles and groups.

**Code Representation:**
- Constants in [rasa/shared/nlu/constants.py:69-82]():
  - `ENTITY_ATTRIBUTE_TYPE`: The entity type/name (e.g., "city")
  - `ENTITY_ATTRIBUTE_VALUE`: The extracted value (e.g., "New York")
  - `ENTITY_ATTRIBUTE_ROLE`: Optional role (e.g., "departure" vs "arrival" city)
  - `ENTITY_ATTRIBUTE_GROUP`: Optional group identifier
  - `ENTITY_ATTRIBUTE_START`, `ENTITY_ATTRIBUTE_END`: Character positions
  - `EXTRACTOR`: Name of component that extracted the entity

**Entity Configuration in Domain:**
```yaml
entities:
  - city  # Simple entity
  - entity: location
    roles:
      - from
      - to
    groups:
      - 1
      - 2
```

**Entity Properties Class:**
```python
# EntityProperties dataclass in domain.py:150-158
@dataclass
class EntityProperties:
    entities: List[Text]
    roles: Dict[Text, List[Text]]
    groups: Dict[Text, List[Text]]
    default_ignored_entities: List[Text]
```

**Sources:** [rasa/shared/core/domain.py:150-158](), [rasa/shared/nlu/constants.py:69-82](), [rasa/core/processor.py:684-693]()

---

### Parse Data

**Parse data** is the structured output from NLU processing, containing the recognized intent, extracted entities, and confidence scores.

**Structure:**
```python
{
    "text": "I want a pizza",
    "intent": {"name": "order_food", "confidence": 0.98},
    "entities": [
        {
            "entity": "food",
            "value": "pizza",
            "start": 9,
            "end": 14,
            "extractor": "DIETClassifier"
        }
    ],
    "intent_ranking": [...],  # All intent predictions sorted by confidence
    "response_selector": {...}  # For retrieval intents
}
```

**Key Constants:**
- `TEXT`, `INTENT`, `ENTITIES` from [rasa/shared/nlu/constants.py:15-40]()
- `INTENT_RANKING_KEY`, `PREDICTED_CONFIDENCE_KEY`

**Sources:** [rasa/shared/nlu/constants.py:15-68](), [rasa/core/processor.py:702-752]()

---

## Dialogue State Concepts

### Slot

A **slot** is a key-value store that holds information extracted during a conversation. Slots can influence dialogue flow (when `influence_conversation: true`) or simply store data.

**Slot Type Hierarchy:**

```mermaid
graph TB
    Slot["Slot (Abstract Base Class)"]
    Slot --> TextSlot["TextSlot"]
    Slot --> BooleanSlot["BooleanSlot"]
    Slot --> FloatSlot["FloatSlot"]
    Slot --> CategoricalSlot["CategoricalSlot"]
    Slot --> ListSlot["ListSlot"]
    Slot --> AnySlot["AnySlot"]
    
    TextSlot -.->|"featurizes as"| TextVec["One-hot encoding<br/>or acts as text"]
    BooleanSlot -.->|"featurizes as"| BoolVal["[1.0] or [0.0]"]
    FloatSlot -.->|"featurizes as"| FloatVal["[normalized_value]"]
    CategoricalSlot -.->|"featurizes as"| CatVec["One-hot vector"]
    ListSlot -.->|"featurizes as"| ListVal["[length]"]
    AnySlot -.->|"featurizes as"| AnyVal["[1.0] if set else [0.0]"]
```

**Slot Definition in Code:**
- Base class: `Slot` in [rasa/shared/core/slots.py:22-89]()
- Type resolution: `Slot.resolve_by_type()` in [rasa/shared/core/slots.py:54-76]()
- Slot collection: `Domain.collect_slots()` in [rasa/shared/core/domain.py:478-490]()

**Slot Properties:**
```yaml
slots:
  cuisine:
    type: text
    influence_conversation: true
    mappings:
      - type: from_entity
        entity: cuisine
      - type: from_text
        conditions:
          - active_loop: restaurant_form
            requested_slot: cuisine
```

**Slot Mapping Types** (from [rasa/shared/core/constants.py:135-142]()):
- `SlotMappingType.FROM_ENTITY`: Fill from extracted entity
- `SlotMappingType.FROM_TEXT`: Fill from entire message text
- `SlotMappingType.FROM_INTENT`: Fill from intent detection
- `SlotMappingType.CUSTOM`: Custom extraction via action server
- `SlotMappingType.FROM_TRIGGER_INTENT`: Fill when specific intent triggers

**Sources:** [rasa/shared/core/slots.py:1-320](), [rasa/shared/core/domain.py:478-490](), [rasa/shared/core/constants.py:135-142]()

---

### Tracker

A **tracker** (specifically `DialogueStateTracker`) maintains the complete conversation state for a single user. It stores the sequence of events, current slot values, active form/loop, and metadata.

**DialogueStateTracker Class Structure:**

```mermaid
graph TB
    DST["DialogueStateTracker"]
    DST --> Props["Core Properties"]
    DST --> Methods["Key Methods"]
    DST --> State["State Derivation"]
    
    Props --> sender_id["sender_id: Text<br/>(conversation ID)"]
    Props --> slots["slots: Dict[Text, Slot]"]
    Props --> events_deque["events: Deque[Event]"]
    Props --> active_loop_prop["active_loop: TrackerActiveLoop"]
    Props --> latest_message["latest_message: Optional[Dict]"]
    Props --> followup["followup_action: Optional[Text]"]
    Props --> paused["paused: bool"]
    
    Methods --> update["update(event, domain)<br/>Apply event to state"]
    Methods --> current_state_method["current_state(verbosity)<br/>Serialize tracker state"]
    Methods --> applied_events["applied_events()<br/>Events after last restart"]
    Methods --> get_slot["get_slot(name)<br/>Retrieve slot value"]
    Methods --> travel_back["travel_back_in_time(time)<br/>Rewind to timestamp"]
    
    State --> latest_action["latest_action_name: Text"]
    State --> intent_name["latest_intent_name: Text"]
    State --> entity_list["latest_entities: List"]
```

**Key Tracker Properties:**
- `sender_id`: Unique conversation identifier (default: `DEFAULT_SENDER_ID = "default"`)
- `events`: Deque of all events (uses `collections.deque` for efficient append/pop)
- `slots`: Dictionary mapping slot names to Slot instances
- `active_loop`: `TrackerActiveLoop` dataclass tracking form state [rasa/shared/core/trackers.py:76-83]()

**Tracker State Serialization:**
```python
# From DialogueStateTracker.current_state() in trackers.py:592-645
{
    "sender_id": "user123",
    "slots": {"cuisine": "italian", "num_people": 2},
    "latest_message": {...},
    "latest_event_time": 1234567890.0,
    "followup_action": None,
    "paused": False,
    "events": [...],  # Filtered by EventVerbosity
    "latest_input_channel": "rest",
    "active_loop": {"name": "restaurant_form", ...},
    "latest_action": {...},
    "latest_action_name": "action_listen"
}
```

**Sources:** [rasa/shared/core/trackers.py:110-1051](), [rasa/core/processor.py:374-452]()

---

### Domain

The **domain** defines the universe in which the bot operates. It specifies all valid intents, entities, slots, actions, forms, and responses.

**Domain Components Map:**

```mermaid
graph LR
    Domain["Domain Class<br/>(rasa/shared/core/domain.py)"]
    
    Domain --> Intents["intents: List<br/>intent_properties: Dict"]
    Domain --> Entities["entities: List<br/>EntityProperties"]
    Domain --> Slots["slots: List[Slot]"]
    Domain --> Actions["action_names_or_texts: List"]
    Domain --> Forms["forms: Dict<br/>(form_name → config)"]
    Domain --> Responses["responses: Dict<br/>(response_name → templates)"]
    Domain --> Session["session_config: SessionConfig"]
    
    Intents -.->|"used by"| NLU["NLU Pipeline"]
    Entities -.->|"extracted by"| NLU
    Slots -.->|"filled by"| Extraction["ActionExtractSlots"]
    Actions -.->|"predicted by"| Policies["Policy Ensemble"]
    Forms -.->|"executed as"| FormAction["FormAction"]
    Responses -.->|"generated by"| NLG["NLG System"]
```

**Domain File Structure:**
```yaml
version: "3.1"
intents:
  - greet
  - inform:
      use_entities:
        - cuisine
        - location
entities:
  - cuisine
  - location
slots:
  cuisine:
    type: text
    mappings:
      - type: from_entity
        entity: cuisine
actions:
  - action_search_restaurants
forms:
  restaurant_form:
    required_slots:
      - cuisine
      - num_people
responses:
  utter_greet:
    - text: "Hello! How can I help?"
session_config:
  session_expiration_time: 60
  carry_over_slots_to_new_session: true
```

**Key Domain Constants** (from [rasa/shared/core/domain.py:84-102]()):
- `KEY_SLOTS = "slots"`
- `KEY_INTENTS = "intents"`
- `KEY_ENTITIES = "entities"`
- `KEY_ACTIONS = "actions"`
- `KEY_FORMS = "forms"`
- `KEY_RESPONSES = "responses"`
- `KEY_E2E_ACTIONS = "e2e_actions"`

**Domain Loading Methods:**
- `Domain.load(paths)`: Load from file(s) [rasa/shared/core/domain.py:173-188]()
- `Domain.from_dict(data)`: Create from dictionary [rasa/shared/core/domain.py:229-274]()
- `Domain.merge(other)`: Merge two domains [rasa/shared/core/domain.py:306-331]()

**Sources:** [rasa/shared/core/domain.py:160-1346](), [rasa/core/processor.py:87-122]()

---

## Action System

### Action Types

An **action** represents something the bot can do in response to user input. All actions inherit from the base `Action` class.

**Action Type Hierarchy:**

```mermaid
graph TB
    Action["Action<br/>(Abstract Base)"]
    
    Action --> Listen["ActionListen<br/>ACTION_LISTEN_NAME"]
    Action --> BotResponse["ActionBotResponse<br/>UTTER_PREFIX + name"]
    Action --> Remote["RemoteAction<br/>(Custom actions)"]
    Action --> Loop["LoopAction<br/>(Abstract for forms)"]
    Action --> System["System Actions"]
    
    BotResponse --> Retrieve["ActionRetrieveResponse<br/>(FAQ/Retrieval intents)"]
    BotResponse --> E2E["ActionEndToEndResponse<br/>(E2E predicted text)"]
    
    Loop --> Form["FormAction<br/>(Slot filling)"]
    
    System --> Restart["ActionRestart<br/>ACTION_RESTART_NAME"]
    System --> SessionStart["ActionSessionStart<br/>ACTION_SESSION_START_NAME"]
    System --> Fallback["ActionDefaultFallback<br/>ACTION_DEFAULT_FALLBACK_NAME"]
    System --> Back["ActionBack<br/>ACTION_BACK_NAME"]
    System --> Extract["ActionExtractSlots<br/>ACTION_EXTRACT_SLOTS"]
```

**Default Action Names** (from [rasa/shared/core/constants.py:29-51]()):
- `ACTION_LISTEN_NAME = "action_listen"`: Wait for user input
- `ACTION_RESTART_NAME = "action_restart"`: Reset conversation
- `ACTION_SESSION_START_NAME = "action_session_start"`: Start new session
- `ACTION_DEFAULT_FALLBACK_NAME = "action_default_fallback"`: Fallback handler
- `ACTION_EXTRACT_SLOTS = "action_extract_slots"`: Extract slots from entities

**Action Execution Flow:**
```python
# From Action.run() in action.py:239-260
async def run(
    self,
    output_channel: OutputChannel,
    nlg: NaturalLanguageGenerator,
    tracker: DialogueStateTracker,
    domain: Domain,
) -> List[Event]:
    """Execute action and return list of events to apply"""
    # Implementation varies by action type
    pass
```

**Action Resolution** in [rasa/core/actions/action.py:162-208]():
```python
def action_for_name_or_text(
    action_name_or_text: Text,
    domain: Domain,
    action_endpoint: Optional[EndpointConfig]
) -> Action:
    """Map action name/text to Action instance"""
    # Check default actions
    # Check if retrieval action
    # Check if E2E action
    # Check if bot response (utter_*)
    # Check if form
    # Otherwise, treat as RemoteAction
```

**Sources:** [rasa/core/actions/action.py:232-286](), [rasa/shared/core/constants.py:29-51](), [rasa/core/processor.py:695-700]()

---

### Form

A **form** (`FormAction`) is a specialized action that manages multi-turn conversations to collect required information (slots) from the user.

**Form Lifecycle:**

```mermaid
stateDiagram-v2
    [*] --> Inactive
    Inactive --> Active: Form activated<br/>(ActiveLoop event)
    Active --> RequestingSlot: Request next<br/>unfilled slot
    RequestingSlot --> WaitingInput: Bot asks question<br/>(e.g., utter_ask_cuisine)
    WaitingInput --> ValidatingSlot: User responds<br/>(ActionExtractSlots)
    ValidatingSlot --> RequestingSlot: Validation failed<br/>or more slots needed
    ValidatingSlot --> Deactivating: All slots filled
    Deactivating --> Inactive: ActiveLoop(None)
    Inactive --> [*]
```

**Form Configuration in Domain:**
```yaml
forms:
  restaurant_form:
    required_slots:
      - cuisine
      - num_people
      - outdoor_seating

slots:
  cuisine:
    type: text
    mappings:
      - type: from_entity
        entity: cuisine
        conditions:
          - active_loop: restaurant_form
```

**FormAction Key Methods** (from [rasa/core/actions/forms.py:39-340]()):
- `required_slots(domain)`: Returns list of slots to fill
- `get_mappings_for_slot(slot, domain)`: Get extraction mappings for a slot
- `activate()`: Start form loop
- `validate_slots()`: Validate extracted slot values
- `deactivate()`: End form loop when complete

**Form Events:**
- `ActiveLoop(form_name)`: Activates the form
- `ActiveLoop(None)`: Deactivates the form
- `SlotSet(REQUESTED_SLOT, slot_name)`: Indicates which slot to ask for
- `SlotSet(slot_name, value)`: Sets the extracted slot value

**Sources:** [rasa/core/actions/forms.py:39-340](), [rasa/shared/core/constants.py:64-69](), [rasa/shared/core/domain.py:260-262]()

---

## Event System

### Event Types

An **event** represents a state change in the conversation. Events are the building blocks of the event-sourcing architecture used by Rasa to track conversation history.

**Core Event Type Taxonomy:**

```mermaid
graph TB
    Event["Event<br/>(Abstract Base Class)<br/>rasa/shared/core/events.py"]
    
    Event --> User["User Events"]
    Event --> Bot["Bot Events"]
    Event --> State["State Events"]
    Event --> Control["Control Events"]
    Event --> Loop["Loop Events"]
    
    User --> UserUttered["UserUttered<br/>text, intent, entities,<br/>parse_data, input_channel"]
    
    Bot --> BotUttered["BotUttered<br/>text, data, metadata"]
    Bot --> AgentUttered["AgentUttered<br/>(from human agent)"]
    
    State --> SlotSet["SlotSet<br/>key, value"]
    State --> AllSlotsReset["AllSlotsReset"]
    State --> ReminderScheduled["ReminderScheduled<br/>intent, entities, trigger_datetime"]
    State --> ReminderCancelled["ReminderCancelled<br/>action_name, intent"]
    State --> ConversationPaused["ConversationPaused"]
    State --> ConversationResumed["ConversationResumed"]
    
    Control --> Restarted["Restarted<br/>(clears history)"]
    Control --> SessionStarted["SessionStarted"]
    Control --> ActionReverted["ActionReverted<br/>(undo last action)"]
    Control --> UserUtteranceReverted["UserUtteranceReverted<br/>(undo last utterance)"]
    
    Loop --> ActiveLoop["ActiveLoop<br/>name, rejected, triggered"]
    Loop --> LoopInterrupted["LoopInterrupted<br/>is_interrupted"]
    
    Event --> Action["Action Events"]
    Action --> ActionExecuted["ActionExecuted<br/>action_name, policy,<br/>confidence, metadata"]
    Action --> ActionExecutionRejected["ActionExecutionRejected<br/>action_name, policy"]
    Action --> FollowupAction["FollowupAction<br/>action_name"]
```

**Event Base Class Properties** (from [rasa/shared/core/events.py:69-153]()):
```python
class Event:
    type_name: str  # Event type identifier (e.g., "user", "slot")
    timestamp: Optional[float]
    metadata: Optional[Dict[Text, Any]]
    
    def as_dict(self) -> Dict[Text, Any]:
        """Serialize event to dictionary"""
    
    @classmethod
    def from_parameters(cls, parameters: Dict) -> Optional["Event"]:
        """Deserialize event from dictionary"""
    
    def apply_to(self, tracker: DialogueStateTracker) -> None:
        """Apply this event's changes to the tracker"""
```

**Event Sourcing Pattern:**
The tracker state is reconstructed by replaying all events in sequence. Each event's `apply_to()` method modifies the tracker state:

```python
# From DialogueStateTracker.update() in trackers.py:301-328
def update(self, event: Event, domain: Optional[Domain] = None) -> None:
    """Apply event to update tracker state"""
    event.apply_to(self)
    self.events.append(event)
```

**Key Event Constants** (from [rasa/shared/core/events.py:33-66]()):
- `UserUttered.type_name = "user"`
- `BotUttered.type_name = "bot"`
- `ActionExecuted.type_name = "action"`
- `SlotSet.type_name = "slot"`
- `Restarted.type_name = "restart"`
- `SessionStarted.type_name = "session_started"`

**Sources:** [rasa/shared/core/events.py:69-2155](), [rasa/shared/core/trackers.py:301-328](), [rasa/core/processor.py:152-178]()

---

### Event Application Examples

**UserUttered Event:**
```python
# From events.py:416-517
UserUttered(
    text="I want pizza",
    intent={"name": "inform", "confidence": 0.95},
    entities=[{"entity": "food", "value": "pizza"}],
    parse_data={...},  # Full NLU output
    input_channel="rest",
    message_id="abc123"
)
# Applying this event updates:
# - tracker.latest_message
# - tracker.latest_action = ACTION_LISTEN_NAME
```

**SlotSet Event:**
```python
# From events.py:655-710
SlotSet(key="cuisine", value="italian")
# Applying this event:
# - Updates tracker.slots["cuisine"].value = "italian"
# - Stores in tracker._slot_states for featurization
```

**ActionExecuted Event:**
```python
# From events.py:773-850
ActionExecuted(
    action_name="utter_greet",
    policy="RulePolicy",
    confidence=1.0,
    metadata={"model_id": "abc", "assistant_id": "xyz"}
)
# Applying this event:
# - Sets tracker.latest_action_name = "utter_greet"
# - Stores policy and confidence for analysis
```

**Sources:** [rasa/shared/core/events.py:416-850](), [rasa/shared/core/trackers.py:301-328]()

---

## Policy System

### Policy

A **policy** predicts the next action the bot should take based on the conversation history. Multiple policies work together in an ensemble.

**Policy Prediction Structure:**

```mermaid
graph TB
    Tracker["DialogueStateTracker<br/>(Current conversation state)"]
    
    Tracker --> Ensemble["PolicyPredictionEnsemble<br/>(rasa/core/policies/ensemble.py)"]
    
    Ensemble --> Rule["RulePolicy<br/>priority: 6<br/>Deterministic rules"]
    Ensemble --> Memo["MemoizationPolicy<br/>priority: 3<br/>Exact matching"]
    Ensemble --> TED["TEDPolicy<br/>priority: 1<br/>ML-based prediction"]
    Ensemble --> UnexpecTED["UnexpecTEDIntentPolicy<br/>priority: 2<br/>Unlikely intent detection"]
    
    Rule --> RulePred["PolicyPrediction<br/>max_confidence: 1.0<br/>is_no_user_prediction: True"]
    Memo --> MemoPred["PolicyPrediction<br/>max_confidence: 1.0"]
    TED --> TEDPred["PolicyPrediction<br/>max_confidence: 0.0-1.0<br/>probabilities array"]
    UnexpecTED --> UnexpecPred["PolicyPrediction<br/>action: action_unlikely_intent"]
    
    RulePred --> Selection["Policy Selection Logic<br/>1. is_no_user_prediction<br/>2. is_end_to_end<br/>3. max_confidence<br/>4. priority"]
    MemoPred --> Selection
    TEDPred --> Selection
    UnexpecPred --> Selection
    
    Selection --> FinalPred["Selected PolicyPrediction<br/>action index + metadata"]
```

**PolicyPrediction Dataclass** (from [rasa/core/policies/policy.py:41-81]()):
```python
@dataclass
class PolicyPrediction:
    probabilities: List[float]  # Probability for each action
    policy_name: Optional[Text]
    policy_priority: int
    max_confidence: float
    max_confidence_index: int  # Index of predicted action
    
    # Special flags for prediction selection
    is_end_to_end_prediction: bool = False
    is_no_user_prediction: bool = False
    diagnostic_data: Optional[Dict[Text, Any]] = None
    hide_rule_turn: bool = False
    action_metadata: Optional[Dict[str, Any]] = None
```

**Policy Selection Algorithm** (from ensemble selection logic):
1. Filter policies by `is_no_user_prediction` (rules without user events take precedence)
2. Filter by `is_end_to_end_prediction` (end-to-end predictions are preferred)
3. Select highest `max_confidence`
4. Break ties using `policy_priority` (higher number = higher priority)

**Policy Priorities** (from [rasa/core/constants.py:29-40]()):
- `RulePolicy`: Priority 6 (highest)
- `MemoizationPolicy`: Priority 3
- `UnexpecTEDIntentPolicy`: Priority 2
- `TEDPolicy`: Priority 1 (default ML policy)

**Sources:** [rasa/core/policies/policy.py:41-141](), [rasa/core/policies/ensemble.py:1-385](), [rasa/core/processor.py:509-543]()

---

## Relationships: Putting It All Together

**End-to-End Message Processing Flow:**

```mermaid
graph TB
    UserMsg["User Message<br/>'I want pizza'"]
    
    UserMsg --> Parse["MessageProcessor.parse_message()<br/>rasa/core/processor.py:702-752"]
    
    Parse --> ParseData["Parse Data Dict<br/>intent: {name, confidence}<br/>entities: [{entity, value}]"]
    
    ParseData --> UserEvent["UserUttered Event<br/>rasa/shared/core/events.py:416-517"]
    
    UserEvent --> TrackerUpdate["tracker.update(event)<br/>rasa/shared/core/trackers.py:301-328"]
    
    TrackerUpdate --> ExtractSlots["ActionExtractSlots.run()<br/>rasa/core/actions/action.py:1183-1341"]
    
    ExtractSlots --> SlotEvents["SlotSet Events<br/>Based on slot mappings"]
    
    SlotEvents --> TrackerUpdate2["tracker.update_with_events()"]
    
    TrackerUpdate2 --> PredictLoop["MessageProcessor._run_prediction_loop()<br/>rasa/core/processor.py:757-898"]
    
    PredictLoop --> PolicyPredict["PolicyEnsemble.probabilities_using_best_policy()<br/>rasa/core/policies/ensemble.py"]
    
    PolicyPredict --> ActionPredict["PolicyPrediction<br/>action_name, policy, confidence"]
    
    ActionPredict --> ActionGet["action_for_name_or_text()<br/>rasa/core/actions/action.py:162-208"]
    
    ActionGet --> ActionInstance["Action Instance<br/>(e.g., ActionBotResponse)"]
    
    ActionInstance --> ActionRun["action.run(output_channel, nlg, tracker, domain)<br/>Returns List[Event]"]
    
    ActionRun --> ActionEvents["Events: BotUttered, SlotSet, etc."]
    
    ActionEvents --> TrackerUpdate3["tracker.update_with_events()"]
    
    TrackerUpdate3 --> CheckListen{"Next action =<br/>action_listen?"}
    
    CheckListen -->|No| PredictLoop
    CheckListen -->|Yes| SaveTracker["tracker_store.save(tracker)"]
    
    SaveTracker --> Response["Return bot messages"]
```

**Key Code Entities by Role:**

| Concept | Primary Class/File | Key Methods/Properties |
|---------|-------------------|----------------------|
| **Intent** | Domain, parse_data dict | `intent_properties`, `INTENT_NAME_KEY` |
| **Entity** | Parse_data dict, Domain | `entities`, `EntityProperties`, entity attribute constants |
| **Slot** | `Slot` classes in [rasa/shared/core/slots.py]() | `value`, `as_feature()`, `type_name` |
| **Tracker** | `DialogueStateTracker` in [rasa/shared/core/trackers.py]() | `sender_id`, `events`, `slots`, `update()`, `current_state()` |
| **Domain** | `Domain` in [rasa/shared/core/domain.py]() | `intents`, `entities`, `slots`, `action_names_or_texts`, `forms` |
| **Action** | `Action` base in [rasa/core/actions/action.py]() | `name()`, `run()`, action_for_name_or_text() |
| **Form** | `FormAction` in [rasa/core/actions/forms.py]() | `required_slots()`, `activate()`, `validate_slots()` |
| **Event** | `Event` base in [rasa/shared/core/events.py]() | `type_name`, `as_dict()`, `apply_to()` |
| **Policy** | Policy classes, `PolicyPrediction` | `predict_action_probabilities()`, `policy_priority` |
| **Processor** | `MessageProcessor` in [rasa/core/processor.py]() | `handle_message()`, `parse_message()`, `_run_prediction_loop()` |

**Sources:** [rasa/core/processor.py:84-898](), [rasa/shared/core/trackers.py:110-1051](), [rasa/core/actions/action.py:232-286](), [rasa/shared/core/events.py:69-2155](), [rasa/core/policies/policy.py:41-141]()

---

## Additional Terminology

### Session

A **session** represents a period of continuous conversation. Sessions can expire after a configured time, after which a new session starts with `SessionStarted` event and `action_session_start` execution.

**SessionConfig** (from [rasa/shared/core/domain.py:124-148]()):
```python
@dataclass
class SessionConfig:
    session_expiration_time: float  # in minutes (0 = never expire)
    carry_over_slots: bool  # Whether to keep slots across sessions
```

**Configuration:**
```yaml
session_config:
  session_expiration_time: 60  # minutes
  carry_over_slots_to_new_session: true
```

**Sources:** [rasa/shared/core/domain.py:124-148](), [rasa/core/processor.py:285-323]()

---

### Story and Rule

**Stories** and **rules** are training data formats that specify conversation flows.

- **Story**: A sequence of user intents and bot actions representing a conversation path. Used to train ML policies.
- **Rule**: A deterministic conversation flow that must be followed exactly. Trained by RulePolicy.

**Example:**
```yaml
stories:
  - story: order food
    steps:
      - intent: greet
      - action: utter_greet
      - intent: inform
        entities:
          - cuisine
      - action: restaurant_form
      - active_loop: restaurant_form

rules:
  - rule: always say goodbye
    steps:
      - intent: goodbye
      - action: utter_goodbye
```

**Sources:** [rasa/shared/core/training_data/structures.py](), Domain high-level diagram reference

---

### NLG (Natural Language Generation)

**NLG** refers to the system that generates bot response text from response templates.

**Main Interface:** `NaturalLanguageGenerator` in [rasa/core/nlg/__init__.py]()

**Template NLG:**
```python
# TemplatedNaturalLanguageGenerator uses domain responses
responses:
  utter_greet:
    - text: "Hello {name}!"
    - text: "Hi there!"
```

**Sources:** [rasa/core/nlg/__init__.py](), [rasa/core/nlg/response.py]()

---

### Output Channel

An **output channel** is the interface through which bot responses are sent back to the user (e.g., REST API, Facebook Messenger, Slack).

**Base Class:** `OutputChannel` in [rasa/core/channels/channel.py]()

**Key Method:**
```python
async def send_text_message(
    self, recipient_id: Text, text: Text, **kwargs: Any
) -> None:
    """Send a text message to the user"""
```

**Sources:** [rasa/core/channels/channel.py:33-148](), [rasa/server.py:60-64]()

---

## Summary

The Rasa conversational AI system is built on these fundamental concepts:

1. **NLU concepts** (intent, entity, parse data) handle understanding user input
2. **State concepts** (slot, tracker, domain) maintain and define conversation state
3. **Action system** (actions, forms) defines bot behaviors and structured workflows
4. **Event system** provides event-sourcing architecture for state changes
5. **Policy system** predicts which actions to take based on conversation history

These concepts work together in the `MessageProcessor` to handle the complete message processing flow: parse → update state → predict action → execute action → save state.

**Sources:** All sections above, [rasa/core/processor.py:84-1071](), [rasa/core/agent.py:1-543]()

---

# Page: System Architecture Overview

# System Architecture Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [data/test_endpoints/__init__.py](data/test_endpoints/__init__.py)
- [data/test_endpoints/example_endpoints.yml](data/test_endpoints/example_endpoints.yml)
- [docs/docs/lock-stores.mdx](docs/docs/lock-stores.mdx)
- [docs/docs/tracker-stores.mdx](docs/docs/tracker-stores.mdx)
- [docs/static/spec/rasa.yml](docs/static/spec/rasa.yml)
- [rasa/core/agent.py](rasa/core/agent.py)
- [rasa/core/lock.py](rasa/core/lock.py)
- [rasa/core/lock_store.py](rasa/core/lock_store.py)
- [rasa/core/policies/ensemble.py](rasa/core/policies/ensemble.py)
- [rasa/core/policies/memoization.py](rasa/core/policies/memoization.py)
- [rasa/core/policies/policy.py](rasa/core/policies/policy.py)
- [rasa/core/policies/rule_policy.py](rasa/core/policies/rule_policy.py)
- [rasa/core/policies/ted_policy.py](rasa/core/policies/ted_policy.py)
- [rasa/core/processor.py](rasa/core/processor.py)
- [rasa/core/run.py](rasa/core/run.py)
- [rasa/core/test.py](rasa/core/test.py)
- [rasa/core/tracker_store.py](rasa/core/tracker_store.py)
- [rasa/core/training/interactive.py](rasa/core/training/interactive.py)
- [rasa/core/training/story_conflict.py](rasa/core/training/story_conflict.py)
- [rasa/core/training/training.py](rasa/core/training/training.py)
- [rasa/nlu/classifiers/diet_classifier.py](rasa/nlu/classifiers/diet_classifier.py)
- [rasa/nlu/classifiers/mitie_intent_classifier.py](rasa/nlu/classifiers/mitie_intent_classifier.py)
- [rasa/nlu/classifiers/sklearn_intent_classifier.py](rasa/nlu/classifiers/sklearn_intent_classifier.py)
- [rasa/nlu/extractors/crf_entity_extractor.py](rasa/nlu/extractors/crf_entity_extractor.py)
- [rasa/nlu/extractors/mitie_entity_extractor.py](rasa/nlu/extractors/mitie_entity_extractor.py)
- [rasa/nlu/extractors/spacy_entity_extractor.py](rasa/nlu/extractors/spacy_entity_extractor.py)
- [rasa/nlu/selectors/response_selector.py](rasa/nlu/selectors/response_selector.py)
- [rasa/server.py](rasa/server.py)
- [rasa/shared/core/trackers.py](rasa/shared/core/trackers.py)
- [rasa/utils/tensorflow/constants.py](rasa/utils/tensorflow/constants.py)
- [rasa/utils/tensorflow/crf.py](rasa/utils/tensorflow/crf.py)
- [rasa/utils/tensorflow/data_generator.py](rasa/utils/tensorflow/data_generator.py)
- [rasa/utils/tensorflow/layers.py](rasa/utils/tensorflow/layers.py)
- [rasa/utils/tensorflow/model_data.py](rasa/utils/tensorflow/model_data.py)
- [rasa/utils/tensorflow/model_data_utils.py](rasa/utils/tensorflow/model_data_utils.py)
- [rasa/utils/tensorflow/models.py](rasa/utils/tensorflow/models.py)
- [rasa/utils/tensorflow/rasa_layers.py](rasa/utils/tensorflow/rasa_layers.py)
- [rasa/utils/tensorflow/transformer.py](rasa/utils/tensorflow/transformer.py)
- [rasa/utils/train_utils.py](rasa/utils/train_utils.py)
- [tests/conftest.py](tests/conftest.py)
- [tests/core/conftest.py](tests/core/conftest.py)
- [tests/core/policies/test_rule_policy.py](tests/core/policies/test_rule_policy.py)
- [tests/core/test_agent.py](tests/core/test_agent.py)
- [tests/core/test_ensemble.py](tests/core/test_ensemble.py)
- [tests/core/test_evaluation.py](tests/core/test_evaluation.py)
- [tests/core/test_examples.py](tests/core/test_examples.py)
- [tests/core/test_lock_store.py](tests/core/test_lock_store.py)
- [tests/core/test_policies.py](tests/core/test_policies.py)
- [tests/core/test_processor.py](tests/core/test_processor.py)
- [tests/core/test_restore.py](tests/core/test_restore.py)
- [tests/core/test_test.py](tests/core/test_test.py)
- [tests/core/test_tracker_stores.py](tests/core/test_tracker_stores.py)
- [tests/core/training/test_interactive.py](tests/core/training/test_interactive.py)
- [tests/core/training/test_story_conflict.py](tests/core/training/test_story_conflict.py)
- [tests/integration_tests/__init__.py](tests/integration_tests/__init__.py)
- [tests/integration_tests/core/__init__.py](tests/integration_tests/core/__init__.py)
- [tests/integration_tests/core/conftest.py](tests/integration_tests/core/conftest.py)
- [tests/integration_tests/core/test_lock_store.py](tests/integration_tests/core/test_lock_store.py)
- [tests/integration_tests/core/test_tracker_store.py](tests/integration_tests/core/test_tracker_store.py)
- [tests/nlu/classifiers/test_diet_classifier.py](tests/nlu/classifiers/test_diet_classifier.py)
- [tests/nlu/classifiers/test_sklearn_classifier.py](tests/nlu/classifiers/test_sklearn_classifier.py)
- [tests/nlu/extractors/test_crf_entity_extractor.py](tests/nlu/extractors/test_crf_entity_extractor.py)
- [tests/nlu/selectors/test_selectors.py](tests/nlu/selectors/test_selectors.py)
- [tests/shared/core/test_trackers.py](tests/shared/core/test_trackers.py)
- [tests/test_server.py](tests/test_server.py)
- [tests/utils/tensorflow/test_rasa_layers.py](tests/utils/tensorflow/test_rasa_layers.py)
- [tests/utils/test_train_utils.py](tests/utils/test_train_utils.py)

</details>



## Purpose and Scope

This document provides a high-level architectural overview of the Rasa Open Source system, describing the major components, their relationships, and the data flows between them. It covers both the runtime serving architecture (how user messages are processed) and the training architecture (how models are built).

For detailed information about individual components:
- **Terminology and concepts** (intents, entities, slots, etc.) → See [Terminology and Concepts](#1.1)
- **HTTP server and API endpoints** → See [HTTP Server and Agent](#2.1)
- **Message processing logic** → See [Message Processor](#2.2)
- **NLU pipeline details** → See [NLU Components](#3)
- **Dialogue policy details** → See [Dialogue Policies](#4)
- **Training workflows** → See [Training and Evaluation](#5)
- **State persistence strategies** → See [State Management and Persistence](#6)

---

## Major System Components

Rasa's architecture separates concerns into distinct layers, each responsible for specific functionality. The system can be divided into three main operational phases: **Development/Training**, **Model Serving**, and **State Management**.

### Component Overview

| Component Layer | Key Classes | Responsibility | Primary Files |
|----------------|-------------|----------------|---------------|
| **HTTP Layer** | `Sanic`, `create_app()` | API endpoints, authentication, request routing | [rasa/server.py]() |
| **Orchestration** | `Agent`, `MessageProcessor` | Coordinate NLU, policies, actions | [rasa/core/agent.py](), [rasa/core/processor.py]() |
| **NLU** | `DIETClassifier`, `ResponseSelector` | Intent/entity extraction, response retrieval | [rasa/nlu/classifiers/diet_classifier.py](), [rasa/nlu/selectors/response_selector.py]() |
| **Dialogue** | `TEDPolicy`, `RulePolicy`, `PolicyPredictionEnsemble` | Action prediction, rule matching | [rasa/core/policies/ted_policy.py](), [rasa/core/policies/rule_policy.py]() |
| **State** | `TrackerStore`, `DialogueStateTracker`, `Event` | Conversation state, event sourcing | [rasa/core/tracker_store.py](), [rasa/shared/core/trackers.py]() |
| **Concurrency** | `LockStore`, `TicketLock` | Conversation-level locking | [rasa/core/lock_store.py]() |
| **Training** | `train()`, `GraphRunner`, `RasaModel` | Model training, graph execution | [rasa/model_training.py](), [rasa/utils/tensorflow/models.py]() |

**Sources:** [rasa/server.py](), [rasa/core/agent.py](), [rasa/core/processor.py](), [rasa/nlu/classifiers/diet_classifier.py](), [rasa/core/policies/ted_policy.py](), [rasa/core/tracker_store.py](), [rasa/core/lock_store.py]()

---

## Runtime Architecture: Components and Data Flow

The following diagram shows the primary runtime components and how they interact when processing user messages. Node names correspond to actual class names and file locations in the codebase.

```mermaid
graph TB
    subgraph "HTTP Layer"
        SanicServer["Sanic HTTP Server<br/>(server.py:create_app)"]
        Endpoints["REST Endpoints<br/>/webhooks/*<br/>/conversations/*<br/>/model/*"]
        Auth["Authentication<br/>(requires_auth decorator)"]
    end
    
    subgraph "Orchestration Layer"
        Agent["Agent<br/>(agent.py:Agent)"]
        MessageProcessor["MessageProcessor<br/>(processor.py:MessageProcessor)"]
        NLG["NaturalLanguageGenerator<br/>(nlg.py)"]
    end
    
    subgraph "NLU Components"
        GraphRunner["GraphRunner<br/>(DaskGraphRunner)"]
        DIETClassifier["DIETClassifier<br/>(diet_classifier.py)"]
        ResponseSelector["ResponseSelector<br/>(response_selector.py)"]
        EntityExtractors["EntityExtractors<br/>(CRF, Regex, etc.)"]
    end
    
    subgraph "Dialogue Components"
        PolicyEnsemble["PolicyPredictionEnsemble<br/>(ensemble.py)"]
        TEDPolicy["TEDPolicy<br/>(ted_policy.py)"]
        RulePolicy["RulePolicy<br/>(rule_policy.py)"]
        Domain["Domain<br/>(domain.py)"]
    end
    
    subgraph "State Management"
        TrackerStore["TrackerStore<br/>(tracker_store.py)<br/>InMemory/Redis/SQL/Mongo/Dynamo"]
        DialogueStateTracker["DialogueStateTracker<br/>(trackers.py)"]
        EventBroker["EventBroker<br/>(Kafka/RabbitMQ)"]
        LockStore["LockStore<br/>(lock_store.py)<br/>InMemory/Redis"]
    end
    
    subgraph "Action Execution"
        ActionServer["Action Server<br/>(External service)"]
        FormAction["FormAction<br/>(forms.py)"]
    end
    
    SanicServer --> Auth
    Auth --> Endpoints
    Endpoints --> Agent
    Agent --> LockStore
    Agent --> MessageProcessor
    
    MessageProcessor --> GraphRunner
    GraphRunner --> DIETClassifier
    GraphRunner --> ResponseSelector
    GraphRunner --> EntityExtractors
    
    MessageProcessor --> PolicyEnsemble
    PolicyEnsemble --> TEDPolicy
    PolicyEnsemble --> RulePolicy
    TEDPolicy --> Domain
    RulePolicy --> Domain
    
    MessageProcessor --> DialogueStateTracker
    MessageProcessor --> ActionServer
    MessageProcessor --> FormAction
    MessageProcessor --> NLG
    
    DialogueStateTracker --> TrackerStore
    TrackerStore --> EventBroker
    
    Agent --> TrackerStore
```

**Sources:** [rasa/server.py:640-690](), [rasa/core/agent.py:1-250](), [rasa/core/processor.py:84-178](), [rasa/nlu/classifiers/diet_classifier.py:133-144](), [rasa/core/policies/ted_policy.py:148-169](), [rasa/core/policies/rule_policy.py:96-150](), [rasa/core/policies/ensemble.py:64-100](), [rasa/core/tracker_store.py:131-190](), [rasa/core/lock_store.py:40-90]()

---

## Message Processing Flow

This sequence diagram illustrates the complete lifecycle of a user message through the system, showing the actual method calls and class interactions.

```mermaid
sequenceDiagram
    participant User
    participant Sanic["Sanic Server<br/>server.py"]
    participant Agent["Agent<br/>agent.py"]
    participant LockStore["LockStore<br/>lock_store.py"]
    participant Processor["MessageProcessor<br/>processor.py"]
    participant GraphRunner["GraphRunner<br/>(NLU execution)"]
    participant TrackerStore["TrackerStore<br/>tracker_store.py"]
    participant Tracker["DialogueStateTracker<br/>trackers.py"]
    participant Ensemble["PolicyPredictionEnsemble<br/>ensemble.py"]
    participant Action["Action/Form"]
    
    User->>Sanic: POST /webhooks/rest/webhook
    Sanic->>Agent: handle_message(sender_id, text)
    
    Agent->>LockStore: lock(conversation_id)
    Note over LockStore: TicketLock ensures FIFO<br/>prevents concurrent processing
    LockStore-->>Agent: Lock acquired
    
    Agent->>TrackerStore: get_or_create_tracker(sender_id)
    TrackerStore->>Tracker: retrieve() or create()
    TrackerStore-->>Agent: DialogueStateTracker
    
    Agent->>Processor: handle_message(UserMessage)
    
    Processor->>Processor: fetch_tracker_and_update_session()
    Note over Processor: Check session expiration<br/>run action_session_start if needed
    
    Processor->>GraphRunner: run(PLACEHOLDER_MESSAGE)
    GraphRunner->>GraphRunner: DIETClassifier.process()
    GraphRunner->>GraphRunner: EntityExtractors.process()
    GraphRunner-->>Processor: {intent, entities, confidence}
    
    Processor->>Tracker: update(UserUttered event)
    
    Processor->>Processor: run_action_extract_slots()
    Note over Processor: Execute action_extract_slots<br/>to fill slots from entities
    
    loop Until action_listen predicted
        Processor->>Ensemble: predict_next_with_tracker()
        
        Ensemble->>RulePolicy: predict()
        Ensemble->>TEDPolicy: predict()
        Ensemble->>Ensemble: combine_predictions_from_kwargs()
        Note over Ensemble: Priority: RulePolicy(6) > TEDPolicy(1)<br/>Selects highest confidence/priority
        
        Ensemble-->>Processor: PolicyPrediction(action, confidence, policy)
        
        Processor->>Action: run(tracker, domain, nlg)
        Action-->>Processor: List[Event]
        
        Processor->>Tracker: update_with_events()
    end
    
    Processor->>Processor: run_anonymization_pipeline()
    Processor->>TrackerStore: save(tracker)
    TrackerStore->>EventBroker: stream_events()
    
    Processor-->>Agent: messages (BotUttered)
    Agent->>LockStore: unlock(conversation_id)
    Agent-->>Sanic: response messages
    Sanic-->>User: JSON response
```

**Sources:** [rasa/server.py:994-1030](), [rasa/core/agent.py:209-250](), [rasa/core/processor.py:152-178](), [rasa/core/processor.py:180-210](), [rasa/core/processor.py:509-543](), [rasa/core/policies/ensemble.py:145-230](), [rasa/core/tracker_store.py:191-244](), [rasa/core/lock_store.py:40-120]()

---

## NLU Component Architecture

The NLU system uses a graph-based execution model where components are chained together. Each component processes a `Message` object and adds features, intents, or entities.

```mermaid
graph TB
    subgraph "Input Processing"
        UserText["User Input Text"]
        Message["Message Object<br/>(message.py)"]
    end
    
    subgraph "Graph Execution (engine/)"
        GraphRunner["GraphRunner<br/>loader.py:load_predict_graph_runner"]
        GraphSchema["GraphSchema<br/>(execution graph)"]
    end
    
    subgraph "Tokenization"
        WhitespaceTokenizer["WhitespaceTokenizer"]
        SpacyTokenizer["SpacyTokenizer"]
        Tokens["Token objects<br/>added to Message"]
    end
    
    subgraph "Featurization"
        CountVectors["CountVectorsFeaturizer<br/>(sparse features)"]
        LanguageModel["LanguageModelFeaturizer<br/>(dense features)"]
        Features["Features object<br/>sparse_features<br/>dense_features"]
    end
    
    subgraph "Classification & Extraction"
        DIET["DIETClassifier<br/>diet_classifier.py<br/>Multi-task:<br/>Intent + Entities"]
        CRFExtractor["CRFEntityExtractor<br/>crf_entity_extractor.py"]
        RegexExtractor["RegexEntityExtractor"]
        ResponseSel["ResponseSelector<br/>response_selector.py<br/>Retrieval intents"]
    end
    
    subgraph "Post-processing"
        EntitySynonym["EntitySynonymMapper"]
        Output["Message with:<br/>intent<br/>entities<br/>response_selector"]
    end
    
    UserText --> Message
    Message --> GraphRunner
    GraphRunner --> GraphSchema
    
    GraphSchema --> WhitespaceTokenizer
    GraphSchema --> SpacyTokenizer
    WhitespaceTokenizer --> Tokens
    SpacyTokenizer --> Tokens
    
    Tokens --> CountVectors
    Tokens --> LanguageModel
    CountVectors --> Features
    LanguageModel --> Features
    
    Features --> DIET
    Features --> CRFExtractor
    Features --> ResponseSel
    Message --> RegexExtractor
    
    DIET --> EntitySynonym
    CRFExtractor --> EntitySynonym
    RegexExtractor --> EntitySynonym
    ResponseSel --> Output
    EntitySynonym --> Output
```

**Key NLU Classes:**

- **`DIETClassifier`** ([rasa/nlu/classifiers/diet_classifier.py:133-419]()): Dual Intent and Entity Transformer. Uses a shared transformer architecture for multi-task learning (intent classification + entity extraction).
- **`ResponseSelector`** ([rasa/nlu/selectors/response_selector.py:110-125]()): Extends `DIETClassifier` for retrieval intents and FAQ handling.
- **`CRFEntityExtractor`** ([rasa/nlu/extractors/crf_entity_extractor.py]()): CRF-based entity extraction using hand-crafted features.
- **`GraphRunner`** ([rasa/engine/runner/interface.py]()): Executes the component graph during prediction.

**Sources:** [rasa/nlu/classifiers/diet_classifier.py:133-419](), [rasa/nlu/selectors/response_selector.py:110-125](), [rasa/nlu/extractors/crf_entity_extractor.py:1-50](), [rasa/engine/loader.py](), [rasa/shared/nlu/training_data/message.py]()

---

## Dialogue Policy Architecture

The dialogue system uses multiple policies that predict the next action. Each policy examines the conversation state (represented by `DialogueStateTracker`) and produces a `PolicyPrediction`.

```mermaid
graph TB
    subgraph "Input State"
        Tracker["DialogueStateTracker<br/>trackers.py<br/>- events: Deque[Event]<br/>- slots: Dict<br/>- active_loop: str<br/>- latest_message"]
    end
    
    subgraph "Featurization"
        TrackerFeat["TrackerFeaturizer<br/>MaxHistoryTrackerFeaturizer<br/>Converts tracker to features"]
        StateRepresentation["State Representation<br/>- Dialogue features<br/>- Intent/Entity features<br/>- Slot features<br/>- Active loop state"]
    end
    
    subgraph "Policy Prediction"
        RulePolicy["RulePolicy<br/>rule_policy.py<br/>Priority: 6<br/>Deterministic rules"]
        TEDPolicy["TEDPolicy<br/>ted_policy.py<br/>Priority: 1<br/>Transformer model"]
        MemoPolicy["MemoizationPolicy<br/>Priority: 3<br/>Exact matching"]
        UnexpecTED["UnexpecTEDIntentPolicy<br/>Priority: 2<br/>Handles unlikely intents"]
    end
    
    subgraph "Ensemble Selection"
        Ensemble["DefaultPolicyPredictionEnsemble<br/>ensemble.py:combine_predictions_from_kwargs"]
        Selection["Selection Logic:<br/>1. is_end_to_end_prediction<br/>2. max(confidence)<br/>3. max(priority)"]
    end
    
    subgraph "Output"
        PolicyPred["PolicyPrediction<br/>policy.py<br/>- action_name<br/>- max_confidence<br/>- policy_name<br/>- probabilities"]
        ActionExec["Action Execution<br/>processor.py:_run_action"]
    end
    
    Tracker --> TrackerFeat
    TrackerFeat --> StateRepresentation
    
    StateRepresentation --> RulePolicy
    StateRepresentation --> TEDPolicy
    StateRepresentation --> MemoPolicy
    StateRepresentation --> UnexpecTED
    
    RulePolicy --> Ensemble
    TEDPolicy --> Ensemble
    MemoPolicy --> Ensemble
    UnexpecTED --> Ensemble
    
    Ensemble --> Selection
    Selection --> PolicyPred
    PolicyPred --> ActionExec
```

**Key Policy Classes:**

- **`RulePolicy`** ([rasa/core/policies/rule_policy.py:96-150]()): Handles deterministic rules with priority 6. Uses exact state matching and supports forms, conditions, and conversation start rules.
- **`TEDPolicy`** ([rasa/core/policies/ted_policy.py:148-226]()): Transformer Embedding Dialogue policy. ML-based action prediction using transformer architecture. Priority 1.
- **`PolicyPredictionEnsemble`** ([rasa/core/policies/ensemble.py:64-100]()): Combines predictions from multiple policies using confidence and priority.
- **`DefaultPolicyPredictionEnsemble`** ([rasa/core/policies/ensemble.py:145-230]()): Default implementation that prioritizes end-to-end predictions, then confidence, then policy priority.

**Sources:** [rasa/core/policies/rule_policy.py:96-150](), [rasa/core/policies/ted_policy.py:148-226](), [rasa/core/policies/ensemble.py:64-230](), [rasa/core/policies/policy.py:1-100](), [rasa/shared/core/trackers.py:1-100]()

---

## State Management: Event Sourcing and Persistence

Rasa uses event sourcing for conversation state. Every change to a conversation produces an `Event`, and the `DialogueStateTracker` is reconstructed by replaying events.

```mermaid
graph TB
    subgraph "Event Types"
        UserUttered["UserUttered<br/>events.py<br/>- text<br/>- intent<br/>- entities"]
        ActionExecuted["ActionExecuted<br/>- action_name<br/>- policy<br/>- confidence"]
        BotUttered["BotUttered<br/>- text<br/>- data (buttons, images)"]
        SlotSet["SlotSet<br/>- key<br/>- value"]
        ActiveLoop["ActiveLoop<br/>- name (form)"]
        SessionStarted["SessionStarted"]
    end
    
    subgraph "Tracker"
        Events["Events: Deque<br/>(ordered event history)"]
        CurrentState["Current State<br/>computed from events:<br/>- slots: Dict<br/>- latest_message<br/>- active_loop<br/>- followup_action"]
        Tracker["DialogueStateTracker<br/>trackers.py<br/>sender_id: str<br/>events: Deque<br/>_slots: Dict"]
    end
    
    subgraph "Persistence Implementations"
        InMemory["InMemoryTrackerStore<br/>tracker_store.py:372<br/>Dict[str, str]"]
        Redis["RedisTrackerStore<br/>tracker_store.py:444<br/>Key: tracker:sender_id<br/>Serialized as JSON text"]
        SQL["SQLTrackerStore<br/>tracker_store.py:700+<br/>SQLAlchemy ORM<br/>SQLEvent table"]
        Mongo["MongoTrackerStore<br/>tracker_store.py:900+<br/>Document per conversation<br/>Events array"]
        Dynamo["DynamoTrackerStore<br/>tracker_store.py:1100+<br/>AWS DynamoDB"]
    end
    
    subgraph "Concurrency"
        LockStore["LockStore<br/>lock_store.py:40-90"]
        TicketLock["TicketLock<br/>lock.py<br/>FIFO ticket queue<br/>now_serving counter"]
        RedisLock["RedisLockStore<br/>lock_store.py:120+<br/>Distributed locking"]
    end
    
    subgraph "Streaming"
        EventBroker["EventBroker<br/>brokers/<br/>Kafka/RabbitMQ/Pika"]
        Analytics["External Analytics<br/>(stream new events)"]
    end
    
    UserUttered --> Events
    ActionExecuted --> Events
    BotUttered --> Events
    SlotSet --> Events
    ActiveLoop --> Events
    SessionStarted --> Events
    
    Events --> Tracker
    Tracker --> CurrentState
    
    Tracker --> InMemory
    Tracker --> Redis
    Tracker --> SQL
    Tracker --> Mongo
    Tracker --> Dynamo
    
    SQL --> EventBroker
    Redis --> EventBroker
    EventBroker --> Analytics
    
    LockStore --> TicketLock
    LockStore --> RedisLock
```

**Key State Management Classes:**

| Class | File | Purpose | Storage Format |
|-------|------|---------|---------------|
| `DialogueStateTracker` | [rasa/shared/core/trackers.py]() | In-memory conversation state with event history | Events in `Deque`, computed slots |
| `InMemoryTrackerStore` | [rasa/core/tracker_store.py:372-442]() | Single-process storage | `Dict[str, str]` (JSON serialized) |
| `RedisTrackerStore` | [rasa/core/tracker_store.py:444-650]() | Distributed storage with expiration | Redis key: `tracker:{sender_id}`, value: JSON |
| `SQLTrackerStore` | [rasa/core/tracker_store.py:700-900]() | Relational database storage | `SQLEvent` table with columns for each field |
| `LockStore` | [rasa/core/lock_store.py:40-90]() | Conversation-level locks | Abstract base for locking |
| `TicketLock` | [rasa/core/lock.py]() | FIFO ticket-based locking (Lamport's bakery) | Ticket numbers + `now_serving` counter |

**Sources:** [rasa/shared/core/trackers.py:1-400](), [rasa/core/tracker_store.py:131-442](), [rasa/core/tracker_store.py:444-900](), [rasa/core/lock_store.py:40-150](), [rasa/shared/core/events.py]()

---

## Training vs. Runtime Separation

Rasa clearly separates training and runtime concerns. Models are trained offline and loaded for serving.

```mermaid
graph LR
    subgraph "Training Phase (Offline)"
        TrainData["Training Data<br/>- nlu.yml<br/>- stories.yml<br/>- rules.yml<br/>- domain.yml"]
        TrainConfig["config.yml<br/>- pipeline<br/>- policies"]
        
        Train["train()<br/>model_training.py"]
        GraphRunner["GraphRunner<br/>(Training mode)"]
        
        NLUTrain["NLU Training<br/>DIETClassifier.train()<br/>ResponseSelector.train()"]
        CoreTrain["Core Training<br/>TEDPolicy.train()<br/>RulePolicy.train()"]
        
        Package["Model Package<br/>model.tar.gz<br/>+ metadata.json<br/>+ fingerprint"]
    end
    
    subgraph "Runtime Phase (Online)"
        LoadModel["load_agent()<br/>agent.py:load_from_server"]
        ModelUnpack["Unpack model.tar.gz<br/>LocalModelStorage"]
        
        Agent["Agent<br/>(with loaded model)"]
        Processor["MessageProcessor<br/>+ loaded GraphRunner<br/>+ loaded policies"]
        
        Serve["Sanic Server<br/>Serving API"]
    end
    
    TrainData --> Train
    TrainConfig --> Train
    Train --> GraphRunner
    GraphRunner --> NLUTrain
    GraphRunner --> CoreTrain
    NLUTrain --> Package
    CoreTrain --> Package
    
    Package --> LoadModel
    LoadModel --> ModelUnpack
    ModelUnpack --> Agent
    Agent --> Processor
    Processor --> Serve
```

**Training Entry Points:**

- **`train()`** ([rasa/model_training.py]()): Main training function that coordinates NLU and Core training.
- **`train_nlu()`** ([rasa/model_training.py]()): Trains only NLU components.
- **`train_core()`** ([rasa/model_training.py]()): Trains only dialogue policies.
- **Training components**: Each component implements `train()` and `process()` methods as part of the `GraphComponent` interface.

**Runtime Entry Points:**

- **`load_agent()`** ([rasa/core/agent.py:265-330]()): Loads a model from path, server, or remote storage.
- **`_load_model()`** ([rasa/core/processor.py:123-150]()): Unpacks model archive and initializes `GraphRunner` and policies.
- **`create_app()`** ([rasa/server.py:640-690]()): Creates Sanic application with loaded agent.

**Model Metadata:**

The model package (`model.tar.gz`) contains:
- **`metadata.json`**: `assistant_id`, `model_id`, `training_type`, `domain`
- **NLU model artifacts**: Trained component weights and vocabularies
- **Policy artifacts**: Trained policy weights and featurizers
- **`fingerprint`**: Hash for change detection

**Sources:** [rasa/model_training.py](), [rasa/core/agent.py:265-330](), [rasa/core/processor.py:123-150](), [rasa/server.py:640-690](), [rasa/engine/storage/local_model_storage.py]()

---

## Key Architectural Patterns

### 1. Event Sourcing
All state changes are represented as immutable `Event` objects. The `DialogueStateTracker` is reconstructed by replaying events, enabling time-travel debugging and easy state rollback.

**Implementation:** [rasa/shared/core/trackers.py:200-500](), [rasa/shared/core/events.py]()

### 2. Graph-Based Component Execution
NLU components are organized in a directed acyclic graph (DAG). The `GraphRunner` executes components in topological order, passing the `Message` object through the pipeline.

**Implementation:** [rasa/engine/runner/interface.py](), [rasa/engine/graph.py]()

### 3. Policy Ensemble with Priorities
Multiple policies predict actions simultaneously. The `PolicyPredictionEnsemble` combines predictions using confidence scores and policy priorities to select the final action.

**Implementation:** [rasa/core/policies/ensemble.py:64-230]()

### 4. Ticket-Based Concurrency Control
The `LockStore` uses Lamport's bakery algorithm to ensure FIFO ordering of concurrent requests for the same conversation, preventing race conditions in distributed deployments.

**Implementation:** [rasa/core/lock_store.py:40-150](), [rasa/core/lock.py]()

### 5. Abstract Store Pattern
Both `TrackerStore` and `LockStore` use abstract base classes with multiple concrete implementations (in-memory, Redis, SQL, etc.), allowing easy swapping of persistence backends.

**Implementation:** [rasa/core/tracker_store.py:131-370](), [rasa/core/lock_store.py:40-90]()

### 6. Fail-Safe Wrapper Pattern
The `FailSafeTrackerStore` wraps a primary tracker store with a fallback (typically in-memory), ensuring the system continues operating even if the primary store fails.

**Implementation:** [rasa/core/tracker_store.py:1200-1350]()

**Sources:** [rasa/shared/core/trackers.py](), [rasa/engine/runner/interface.py](), [rasa/core/policies/ensemble.py](), [rasa/core/lock_store.py](), [rasa/core/tracker_store.py:131-1350]()

---

## Request Processing Summary

When a user message arrives:

1. **HTTP Layer** ([rasa/server.py:994-1030]()): Sanic receives POST to `/webhooks/{channel}/webhook`
2. **Authentication** ([rasa/server.py:193-276]()): `requires_auth` decorator validates token/JWT
3. **Agent Orchestration** ([rasa/core/agent.py:209-250]()): `Agent.handle_message()` coordinates processing
4. **Locking** ([rasa/core/lock_store.py]()): Acquire conversation lock using `TicketLock`
5. **Tracker Retrieval** ([rasa/core/tracker_store.py:191-244]()): Load or create `DialogueStateTracker`
6. **Session Management** ([rasa/core/processor.py:285-324]()): Check expiration, run `action_session_start` if needed
7. **NLU Processing** ([rasa/core/processor.py:603-650]()): Parse message via `GraphRunner` → intent/entities
8. **Event Logging** ([rasa/core/processor.py:453-471]()): Create `UserUttered` event, update tracker
9. **Slot Extraction** ([rasa/core/processor.py:180-210]()): Run `action_extract_slots`
10. **Prediction Loop** ([rasa/core/processor.py:687-800]()):
    - Policies predict next action via `PolicyPredictionEnsemble`
    - Execute action (form, custom action, or utter)
    - Update tracker with events
    - Repeat until `action_listen`
11. **Persistence** ([rasa/core/tracker_store.py:246-248]()): Save tracker, stream events to broker
12. **Response** ([rasa/core/agent.py:230-250]()): Return bot messages to client
13. **Cleanup** ([rasa/core/lock_store.py]()): Release conversation lock

**Sources:** [rasa/server.py:994-1030](), [rasa/core/agent.py:209-250](), [rasa/core/processor.py:152-800](), [rasa/core/tracker_store.py:191-248](), [rasa/core/lock_store.py]()

---

# Page: Core Runtime Components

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

# Page: HTTP Server and Agent

# HTTP Server and Agent

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/static/spec/rasa.yml](docs/static/spec/rasa.yml)
- [rasa/core/agent.py](rasa/core/agent.py)
- [rasa/core/processor.py](rasa/core/processor.py)
- [rasa/core/run.py](rasa/core/run.py)
- [rasa/core/test.py](rasa/core/test.py)
- [rasa/core/training/interactive.py](rasa/core/training/interactive.py)
- [rasa/core/training/story_conflict.py](rasa/core/training/story_conflict.py)
- [rasa/core/training/training.py](rasa/core/training/training.py)
- [rasa/server.py](rasa/server.py)
- [rasa/shared/core/trackers.py](rasa/shared/core/trackers.py)
- [tests/conftest.py](tests/conftest.py)
- [tests/core/conftest.py](tests/core/conftest.py)
- [tests/core/test_agent.py](tests/core/test_agent.py)
- [tests/core/test_evaluation.py](tests/core/test_evaluation.py)
- [tests/core/test_examples.py](tests/core/test_examples.py)
- [tests/core/test_processor.py](tests/core/test_processor.py)
- [tests/core/test_restore.py](tests/core/test_restore.py)
- [tests/core/test_test.py](tests/core/test_test.py)
- [tests/core/training/test_interactive.py](tests/core/training/test_interactive.py)
- [tests/core/training/test_story_conflict.py](tests/core/training/test_story_conflict.py)
- [tests/shared/core/test_trackers.py](tests/shared/core/test_trackers.py)
- [tests/test_server.py](tests/test_server.py)

</details>



The HTTP Server provides a REST API for interacting with Rasa, while the Agent orchestrates the core components (NLU pipeline, dialogue management, state persistence) to process conversations. This page documents the Sanic-based HTTP server architecture and the Agent's role as the orchestration layer.

## Overview

The Rasa HTTP server is built using Sanic, an async Python web framework. The server exposes REST endpoints for model interaction, conversation management, and training. The `Agent` class acts as the primary interface between the HTTP layer and the underlying components.

**Architecture Diagram: HTTP Server and Agent Components**

```mermaid
graph TB
    Client["Client/Channel"] -->|"HTTP Request"| Sanic["Sanic Server<br/>rasa.server.create_app"]
    Sanic -->|"Authentication"| Auth["requires_auth<br/>JWT/Token"]
    Auth -->|"Validation"| Ensure["ensure_loaded_agent<br/>ensure_conversation_exists"]
    Ensure -->|"Delegates to"| Agent["Agent<br/>rasa.core.agent.Agent"]
    
    Agent -->|"Uses"| Processor["MessageProcessor<br/>agent.processor"]
    Agent -->|"Accesses"| TrackerStore["TrackerStore<br/>agent.tracker_store"]
    Agent -->|"Coordinates"| LockStore["LockStore<br/>agent.lock_store"]
    Agent -->|"Generates responses"| NLG["NaturalLanguageGenerator<br/>agent.nlg"]
    
    Processor -->|"Loads"| Domain["Domain<br/>processor.domain"]
    Processor -->|"Runs"| GraphRunner["GraphRunner<br/>processor.graph_runner"]
    
    Sanic -->|"Returns"| Response["HTTP Response"]
```

Sources: [rasa/server.py:640-689](), [rasa/core/agent.py:286-318](), [rasa/core/processor.py:84-122]()

## HTTP Server Architecture (Sanic)

Rasa's HTTP server is implemented using Sanic, an async Python web framework that supports high-performance request handling.

### Server Creation and Configuration

The `create_app` function in [rasa/server.py:640-689]() creates and configures the Sanic application:

```python
def create_app(
    agent: Optional["Agent"] = None,
    cors_origins: Union[Text, List[Text], None] = "*",
    auth_token: Optional[Text] = None,
    response_timeout: int = DEFAULT_RESPONSE_TIMEOUT,
    jwt_secret: Optional[Text] = None,
    jwt_private_key: Optional[Text] = None,
    jwt_method: Text = "HS256",
    endpoints: Optional[AvailableEndpoints] = None,
) -> Sanic
```

The server instance is stored with key components:
- `app.ctx.agent`: The Agent instance that handles requests
- `app.ctx.active_training_processes`: Counter for concurrent training jobs
- `app.config.RESPONSE_TIMEOUT`: Timeout for long-running operations

**Server Configuration Flow**

```mermaid
flowchart TD
    CreateApp["create_app()"] --> ConfigCORS["configure_cors()<br/>rasa/server.py:505-517"]
    ConfigCORS --> SetupJWT{"JWT enabled?"}
    SetupJWT -->|"Yes"| InitJWT["Initialize(app)<br/>sanic-jwt<br/>rasa/server.py:656-677"]
    SetupJWT -->|"No"| SetAgent["app.ctx.agent = agent"]
    InitJWT --> SetAgent
    SetAgent --> AddRoutes["Add route handlers<br/>@app.get, @app.post"]
    AddRoutes --> RegisterChannels["channel.register()<br/>Input channels"]
    RegisterChannels --> ReturnApp["Return Sanic app"]
```

Sources: [rasa/server.py:640-689](), [rasa/server.py:505-517](), [rasa/core/run.py:99-184]()

### CORS Configuration

CORS (Cross-Origin Resource Sharing) is configured via `configure_cors` [rasa/server.py:505-517]():

```python
def configure_cors(
    app: Sanic, cors_origins: Union[Text, List[Text], None] = ""
) -> None:
    app.config.CORS_AUTOMATIC_OPTIONS = True
    app.config.CORS_SUPPORTS_CREDENTIALS = True
    app.config.CORS_EXPOSE_HEADERS = "filename"
    
    CORS(
        app, resources={r"/*": {"origins": cors_origins or ""}}, automatic_options=True
    )
```

This allows the server to handle cross-origin requests from web applications.

Sources: [rasa/server.py:505-517]()

### SSL/TLS Support

The server supports SSL/TLS for secure connections via `create_ssl_context` [rasa/server.py:412-441]():

```python
def create_ssl_context(
    ssl_certificate: Optional[Text],
    ssl_keyfile: Optional[Text],
    ssl_ca_file: Optional[Text] = None,
    ssl_password: Optional[Text] = None,
) -> Optional["SSLContext"]
```

When SSL is configured, the server runs on HTTPS instead of HTTP.

Sources: [rasa/server.py:412-441](), [rasa/core/run.py:242-244]()

## REST API Endpoints

The Sanic server exposes numerous REST endpoints for interacting with the bot. Below is a categorized overview of the main endpoints.

### Health and Status Endpoints

| Endpoint | Method | Description | Handler |
|----------|--------|-------------|---------|
| `/` | GET | Health check, returns "Hello from Rasa: {version}" | [rasa/server.py:520-526]() |
| `/version` | GET | Returns Rasa version and minimum compatible version | [rasa/server.py:692-700]() |
| `/status` | GET | Returns model file, model ID, and active training jobs | [rasa/server.py:702-713]() |

**Example `/status` Response:**
```json
{
  "model_file": "20231215-123456.tar.gz",
  "model_id": "abc123...",
  "num_active_training_jobs": 0
}
```

Sources: [rasa/server.py:520-526](), [rasa/server.py:692-713]()

### Model Endpoints

| Endpoint | Method | Description | Handler |
|----------|--------|-------------|---------|
| `/model/parse` | POST | Parse a message with NLU, returns intent and entities | [rasa/server.py]() |
| `/model/train` | POST | Train a new model from YAML/JSON training data | [rasa/server.py]() |
| `/model/test/stories` | POST | Evaluate dialogue model on test stories | [rasa/server.py]() |
| `/model/test/intents` | POST | Evaluate NLU model, optionally with cross-validation | [rasa/server.py]() |

**NLU Parse Request Example:**
```json
POST /model/parse
{
  "text": "I want to order pizza",
  "message_id": "optional-unique-id"
}
```

**Response:**
```json
{
  "intent": {"name": "order", "confidence": 0.98},
  "entities": [{"entity": "food", "value": "pizza"}],
  "text": "I want to order pizza",
  "intent_ranking": [...]
}
```

The server supports emulation modes for compatibility with other NLU services (wit.ai, LUIS, Dialogflow) via the `?emulation_mode` query parameter [rasa/server.py:444-470]().

Sources: [rasa/server.py:444-470](), [tests/test_server.py:228-326]()

### Conversation Management Endpoints

**Tracker Management:**

| Endpoint | Method | Description | Handler |
|----------|--------|-------------|---------|
| `GET /conversations/{id}/tracker` | GET | Retrieve current tracker state | [rasa/server.py:715-740]() |
| `POST /conversations/{id}/tracker/events` | POST | Append events to tracker | [rasa/server.py:742-776]() |
| `PUT /conversations/{id}/tracker/events` | PUT | Replace tracker events | [rasa/server.py:801-826]() |
| `GET /conversations/{id}/story` | GET | Export conversation as test story | [rasa/server.py:828-853]() |

**Message and Action Endpoints:**

| Endpoint | Method | Description | Handler |
|----------|--------|-------------|---------|
| `POST /conversations/{id}/messages` | POST | Add a user message to the tracker | [rasa/server.py:994-1042]() |
| `POST /conversations/{id}/execute` | POST | Execute a specific action | [rasa/server.py:855-914]() |
| `POST /conversations/{id}/predict` | POST | Predict next action without executing | [rasa/server.py:974-992]() |
| `POST /conversations/{id}/trigger_intent` | POST | Trigger an intent as if user said it | [rasa/server.py:916-972]() |

**Conversation Endpoints Flow**

```mermaid
sequenceDiagram
    participant Client
    participant Server["Sanic Server"]
    participant Auth["@requires_auth"]
    participant AgentCheck["@ensure_loaded_agent"]
    participant LockStore["app.ctx.agent.lock_store"]
    participant Processor["app.ctx.agent.processor"]
    participant TrackerStore["app.ctx.agent.tracker_store"]
    
    Client->>Server: POST /conversations/user123/messages
    Server->>Auth: Check authentication
    Auth->>AgentCheck: Verify agent is loaded
    AgentCheck->>LockStore: lock(conversation_id)
    LockStore-->>AgentCheck: Lock acquired
    AgentCheck->>Processor: log_message(message)
    Processor->>TrackerStore: retrieve(sender_id)
    Processor->>Processor: Update tracker with events
    Processor->>TrackerStore: save(tracker)
    TrackerStore-->>Processor: Saved
    Processor-->>AgentCheck: Updated tracker
    AgentCheck->>LockStore: Release lock
    AgentCheck-->>Server: Return tracker state
    Server-->>Client: JSON response
```

Sources: [rasa/server.py:715-972](), [rasa/server.py:994-1042]()

### Training and Testing Endpoints

Training and testing endpoints are computationally intensive and support async processing via `callback_url`:

**Training with Callback:**
```json
POST /model/train?callback_url=https://example.com/webhook
Content-Type: application/x-yaml

version: "3.1"
stories:
  - story: greet
    steps:
      - intent: greet
      - action: utter_greet
...
```

When a `callback_url` is provided, the endpoint returns `204 No Content` immediately and POSTs results to the callback URL when complete [rasa/server.py:529-588]().

Sources: [rasa/server.py:529-588](), [tests/test_server.py:896-953]()

## Authentication and Authorization

The server supports two authentication mechanisms: simple token-based authentication and JWT-based authentication with role-based access control.

### Token-Based Authentication

Simple token authentication checks for a token in the `token` query parameter [rasa/server.py:193-276]():

```python
@requires_auth(app, auth_token)
async def some_endpoint(request: Request) -> HTTPResponse:
    # Only executes if token is valid
    pass
```

**Request Example:**
```http
GET /status?token=my_secret_token HTTP/1.1
```

Sources: [rasa/server.py:193-276]()

### JWT Authentication

JWT authentication is more sophisticated, supporting both symmetric (HS256) and asymmetric (RS256) algorithms [rasa/server.py:656-677]():

**JWT Configuration in `create_app`:**
```python
if jwt_secret and jwt_method:
    app.config["USE_JWT"] = True
    Initialize(
        app,
        secret=jwt_secret,
        private_key=jwt_private_key,
        authenticate=authenticate,  # Custom callback that raises error
        algorithm=jwt_method,
        user_id="username",
    )
```

The `authenticate` callback [rasa/server.py:403-409]() always raises an error because Rasa expects pre-issued JWTs from an external authentication provider.

Sources: [rasa/server.py:656-677](), [rasa/server.py:403-409](), [tests/conftest.py:579-586]()

### Role-Based Access Control

JWT tokens can contain user information with roles [rasa/server.py:212-231]():

```python
async def sufficient_scope(request: Request, *args: Any, **kwargs: Any) -> Optional[bool]:
    jwt_data = await rasa.utils.common.call_potential_coroutine(
        request.app.ctx.auth.extract_payload(request)
    )
    
    user = jwt_data.get("user", {})
    role = user.get("role", None)
    
    if role == "admin":
        return True  # Admins can access everything
    elif role == "user":
        # Users can only access their own conversations
        conversation_id = conversation_id_from_args(args, kwargs)
        return conversation_id is not None and username == conversation_id
    else:
        return False
```

**JWT Token Example:**
```json
{
  "user": {
    "username": "alice",
    "role": "admin"
  },
  "exp": 1234567890
}
```

Sources: [rasa/server.py:212-231](), [tests/conftest.py:516-576]()

## Agent Orchestration Layer

The `Agent` class serves as the primary orchestration point, coordinating between the HTTP layer and core components.

### Agent Initialization

The `Agent` constructor [rasa/core/agent.py:293-317]() initializes key components:

```python
class Agent:
    def __init__(
        self,
        domain: Optional[Domain] = None,
        generator: Union[EndpointConfig, NaturalLanguageGenerator, None] = None,
        tracker_store: Optional[TrackerStore] = None,
        lock_store: Optional[LockStore] = None,
        action_endpoint: Optional[EndpointConfig] = None,
        fingerprint: Optional[Text] = None,
        model_server: Optional[EndpointConfig] = None,
        remote_storage: Optional[Text] = None,
        http_interpreter: Optional[RasaNLUHttpInterpreter] = None,
    ):
        self.domain = domain
        self.processor: Optional[MessageProcessor] = None
        self.nlg = NaturalLanguageGenerator.create(generator, self.domain)
        self.tracker_store = self._create_tracker_store(tracker_store, self.domain)
        self.lock_store = self._create_lock_store(lock_store)
        self.action_endpoint = action_endpoint
        self.http_interpreter = http_interpreter
        self._set_fingerprint(fingerprint)
        self.model_server = model_server
        self.remote_storage = remote_storage
```

**Agent Component Relationships**

```mermaid
graph TD
    Agent["Agent"] --> Domain["domain: Domain<br/>Intents, entities, slots, actions"]
    Agent --> Processor["processor: MessageProcessor<br/>Message handling & action prediction"]
    Agent --> NLG["nlg: NaturalLanguageGenerator<br/>Response generation"]
    Agent --> TrackerStore["tracker_store: TrackerStore<br/>Conversation state persistence"]
    Agent --> LockStore["lock_store: LockStore<br/>Concurrency control"]
    Agent --> ActionEndpoint["action_endpoint: EndpointConfig<br/>Custom action server URL"]
    
    Processor --> ProcessorDomain["domain: Domain"]
    Processor --> GraphRunner["graph_runner: GraphRunner<br/>NLU pipeline execution"]
    Processor --> ProcessorTrackerStore["tracker_store: TrackerStore"]
    Processor --> ProcessorLockStore["lock_store: LockStore"]
    Processor --> ProcessorNLG["nlg: NaturalLanguageGenerator"]
```

Sources: [rasa/core/agent.py:293-317](), [rasa/core/processor.py:84-122]()

### Model Loading Strategies

The `Agent` supports three model loading strategies:

**1. From Local File** [rasa/core/agent.py:252-258]():
```python
agent.load_model(model_path)
```

**2. From Remote Storage** [rasa/core/agent.py:249-250]():
```python
agent.load_model_from_remote_storage(model_path)
```

**3. From Model Server** [rasa/core/agent.py:39-95]():
```python
await load_from_server(agent, model_server=EndpointConfig(...))
```

**Model Server Loading Flow**

```mermaid
sequenceDiagram
    participant Agent
    participant ModelServer["Model Server<br/>(HTTP Endpoint)"]
    participant TempDir["Temporary Directory"]
    participant Loader["loader.load_predict_graph_runner"]
    
    Agent->>ModelServer: GET /model<br/>Headers: If-None-Match: {fingerprint}
    ModelServer-->>Agent: 200 OK<br/>ETag: new_fingerprint<br/>Body: model.tar.gz
    Agent->>TempDir: Extract model.tar.gz
    Agent->>Loader: load_predict_graph_runner(temp_dir)
    Loader-->>Agent: metadata, runner
    Agent->>Agent: Update processor with new model
    
    Note over Agent,ModelServer: Periodic polling via APScheduler job
    
    Agent->>ModelServer: GET /model<br/>Headers: If-None-Match: {current_fingerprint}
    ModelServer-->>Agent: 304 Not Modified
    Agent->>Agent: Keep current model
```

The model server can be configured to periodically pull updates [rasa/core/agent.py:182-192]():

```python
await _schedule_model_pulling(model_server, wait_time_between_pulls, agent)
```

Sources: [rasa/core/agent.py:39-95](), [rasa/core/agent.py:182-192](), [tests/core/test_agent.py:141-161]()

### Message Handling Flow

The Agent delegates message handling to its `MessageProcessor` [rasa/core/agent.py:407-434]():

**High-Level Flow:**

```mermaid
flowchart TD
    Agent_handle["Agent.handle_message()"] --> LockAcquire["lock_store.lock(sender_id)"]
    LockAcquire --> ProcessorHandle["processor.handle_message(message)"]
    ProcessorHandle --> ParseNLU["Parse message with NLU"]
    ParseNLU --> LogMessage["Log UserUttered event"]
    LogMessage --> ExtractSlots["Run action_extract_slots"]
    ExtractSlots --> PredictionLoop["Run prediction loop"]
    PredictionLoop --> PredictAction["Predict next action"]
    PredictAction --> ExecuteAction["Execute action"]
    ExecuteAction --> UpdateTracker["Update tracker with events"]
    UpdateTracker --> CheckListen{"Is action_listen?"}
    CheckListen -->|No| PredictAction
    CheckListen -->|Yes| SaveTracker["Save tracker"]
    SaveTracker --> ReleaseLock["Release lock"]
    ReleaseLock --> ReturnMessages["Return bot messages"]
```

**Agent Method Delegation:**
- `agent.handle_text()`: Convenience wrapper around `handle_message()` [rasa/core/agent.py:371-385]()
- `agent.handle_message()`: Acquires lock, delegates to processor [rasa/core/agent.py:407-434]()
- `agent.parse_message()`: NLU parsing only [rasa/core/agent.py:387-406]()
- `agent.predict_next()`: Action prediction without execution [rasa/core/agent.py:518-525]()

Sources: [rasa/core/agent.py:371-434](), [rasa/core/agent.py:518-525](), [rasa/core/processor.py:152-178]()

### Integration with Components

The Agent coordinates with multiple backend components:

**Component Access Pattern:**

```python
# From HTTP endpoint handler
@app.post("/conversations/<conversation_id>/messages")
async def add_message(request: Request, conversation_id: Text):
    # Access agent from app context
    agent = request.app.ctx.agent
    
    # Agent provides access to all components
    async with agent.lock_store.lock(conversation_id):
        tracker = await agent.processor.log_message(user_message)
        await agent.tracker_store.save(tracker)
```

The Agent is attached to the Sanic app context as `app.ctx.agent` [rasa/server.py:679]() and accessed throughout request handlers.

Sources: [rasa/server.py:679](), [rasa/server.py:752-768](), [rasa/core/agent.py]()

## Request Decorators and Middleware

The server uses several decorators to enforce authentication, validation, and async processing.

### Authentication Decorators

**`@requires_auth(app, auth_token)`** [rasa/server.py:193-276]()

Validates authentication via token or JWT:

```python
@app.get("/status")
@requires_auth(app, auth_token)
@ensure_loaded_agent(app)
async def status(request: Request) -> HTTPResponse:
    return response.json({
        "model_file": app.ctx.agent.processor.model_filename,
        "model_id": app.ctx.agent.model_id,
    })
```

The decorator checks:
1. Token query parameter (`?token=...`)
2. JWT authentication (if enabled)
3. Role-based permissions for conversation-specific endpoints

Sources: [rasa/server.py:193-276]()

### Validation Decorators

**`@ensure_loaded_agent(app, require_core_is_ready=False)`** [rasa/server.py:143-169]()

Ensures the agent is loaded and ready before processing requests:

```python
def ensure_loaded_agent(app: Sanic, require_core_is_ready: bool = False):
    def decorator(f: Callable) -> Callable:
        @wraps(f)
        def decorated(*args: Any, **kwargs: Any) -> Any:
            if not app.ctx.agent or not app.ctx.agent.is_ready():
                raise ErrorResponse(
                    HTTPStatus.CONFLICT,
                    "Conflict",
                    "No agent loaded. To continue processing, a "
                    "model of a trained agent needs to be loaded.",
                )
            return f(*args, **kwargs)
        return decorated
    return decorator
```

**`@ensure_conversation_exists()`** [rasa/server.py:172-190]()

Verifies that a conversation tracker exists before processing:

```python
async with app.ctx.agent.tracker_store.exists(conversation_id):
    return await f(request, *args, **kwargs)
```

Sources: [rasa/server.py:143-190]()

### Async Processing

**`@async_if_callback_url(f)`** [rasa/server.py:529-588]()

Enables async request processing when a `callback_url` is provided:

```python
@app.post("/model/train")
@async_if_callback_url
async def train_model(request: Request) -> HTTPResponse:
    # Long-running training operation
    pass
```

**Async Flow with Callback:**

```mermaid
sequenceDiagram
    participant Client
    participant Server["Sanic Endpoint"]
    participant Background["Background Task<br/>request.app.add_task()"]
    participant Callback["Callback URL"]
    
    Client->>Server: POST /model/train?callback_url=https://...
    Server->>Background: Start task in background
    Server-->>Client: 204 No Content (immediate)
    
    Background->>Background: Execute long-running operation
    Background->>Background: Operation completes
    Background->>Callback: POST https://...<br/>Body: result or error
    Callback-->>Background: 200 OK
```

The decorator returns `204 No Content` immediately and uses `request.app.add_task()` to run the operation in the background [rasa/server.py:583]().

Sources: [rasa/server.py:529-588]()

**`@run_in_thread(f)`** [rasa/server.py:591-618]()

Runs computationally intensive operations in a separate thread:

```python
@app.post("/model/train")
@run_in_thread
@async_if_callback_url
async def train_model(request: Request) -> HTTPResponse:
    # Runs in ThreadPoolExecutor to avoid blocking event loop
    pass
```

This prevents blocking the Sanic event loop during CPU-intensive operations like training.

Sources: [rasa/server.py:591-618]()

**`@inject_temp_dir(f)`** [rasa/server.py:621-637]()

Provides a temporary directory that's automatically cleaned up:

```python
@app.post("/model/train")
@inject_temp_dir
async def train_model(request: Request, temporary_directory: Path) -> HTTPResponse:
    # Use temporary_directory for intermediate files
    # Directory is automatically deleted after request
    pass
```

Sources: [rasa/server.py:621-637]()

## Error Handling

The server uses a custom `ErrorResponse` exception class [rasa/server.py:104-135]() for consistent error responses:

```python
class ErrorResponse(Exception):
    def __init__(
        self,
        status: Union[int, HTTPStatus],
        reason: Text,
        message: Text,
        details: Any = None,
        help_url: Optional[Text] = None,
    ):
        self.error_info = {
            "version": rasa.__version__,
            "status": "failure",
            "message": message,
            "reason": reason,
            "details": details or {},
            "help": help_url,
            "code": status,
        }
        self.status = status
```

**Error Response Format:**

```json
{
  "version": "3.0.0",
  "status": "failure",
  "message": "No agent loaded. To continue processing, a model needs to be loaded.",
  "reason": "Conflict",
  "details": {},
  "help": "https://rasa.com/docs/...",
  "code": 409
}
```

The Sanic app registers an exception handler [rasa/server.py:684-688]():

```python
@app.exception(ErrorResponse)
async def handle_error_response(request: Request, exception: ErrorResponse) -> HTTPResponse:
    return response.json(exception.error_info, status=exception.status)
```

Sources: [rasa/server.py:104-135](), [rasa/server.py:684-688]()

## Deployment Considerations

### Server Configuration

The server is configured via `rasa.core.run.configure_app()` [rasa/core/run.py:99-184]():

```python
app = configure_app(
    input_channels=input_channels,
    cors="*",
    auth_token="secret_token",
    enable_api=True,
    response_timeout=60,
    jwt_secret="jwt_secret",
    jwt_method="HS256",
    port=5005,
    endpoints=endpoints,
)
```

Key configuration options:
- **input_channels**: List of input channel implementations (REST, Facebook, Slack, etc.)
- **cors**: CORS origins for web applications
- **auth_token**: Simple token authentication
- **jwt_secret/jwt_method**: JWT authentication configuration
- **response_timeout**: Timeout for long-running operations
- **endpoints**: Tracker store, lock store, action server configuration

Sources: [rasa/core/run.py:99-184]()

### Loading Agent on Startup

The agent is loaded when the server starts via a Sanic listener [rasa/core/run.py:249-252]():

```python
app.register_listener(
    partial(load_agent_on_start, model_path, endpoints, remote_storage),
    "before_server_start",
)
```

**`load_agent_on_start` Function** [rasa/core/run.py:26-53]():

```python
async def load_agent_on_start(
    model_path: Text,
    endpoints: AvailableEndpoints,
    remote_storage: Optional[Text],
    app: Sanic,
    loop: AbstractEventLoop,
) -> Agent:
    """Load agent on server startup."""
    app.ctx.agent = await load_agent(
        model_path=model_path,
        endpoints=endpoints,
        remote_storage=remote_storage,
        loop=loop,
    )
    
    if not app.ctx.agent:
        logger.warning("Agent could not be loaded with the provided configuration.")
```

Sources: [rasa/core/run.py:26-53](), [rasa/core/run.py:249-252]()

### Multi-Worker Deployment

For production deployments, Sanic can run with multiple worker processes [rasa/core/run.py:256-262]():

```python
number_of_workers = rasa.core.utils.number_of_sanic_workers(
    endpoints.lock_store
)

rasa.utils.common.update_sanic_log_level()

app.run(
    host=interface,
    port=port,
    ssl=ssl_context,
    backlog=int(os.environ.get(ENV_SANIC_BACKLOG, "100")),
    workers=number_of_workers,
)
```

**Important**: When using multiple workers, a distributed lock store (Redis) and tracker store must be configured. `InMemoryLockStore` and `InMemoryTrackerStore` only work with a single worker.

Sources: [rasa/core/run.py:256-262](), [rasa/core/utils.py]()

### Health Checks and Readiness Probes

For Kubernetes deployments, use these endpoints for liveness and readiness probes:

**Liveness Probe:**
```yaml
livenessProbe:
  httpGet:
    path: /
    port: 5005
```

**Readiness Probe:**
```yaml
readinessProbe:
  httpGet:
    path: /status
    port: 5005
```

The `/status` endpoint returns `409 Conflict` if no agent is loaded, which can be used to delay routing traffic until the model is ready.

Sources: [rasa/server.py:520-526](), [rasa/server.py:702-713](), [tests/test_server.py:217-221]()

## Performance Considerations

Several factors affect the performance of the conversation management system:

1. **Tracker Store Choice**: In-memory is fastest but not persistent; database stores add latency
2. **Lock Store Implementation**: Redis provides distributed locking for scalable deployments
3. **Event History Size**: Large trackers with many events can slow down processing
4. **Concurrent Conversations**: System can handle many conversations in parallel but locks on a per-conversation basis

For high-throughput deployments, consider:
- Using RedisTrackerStore and RedisLockStore for distributed processing
- Setting appropriate max_event_history limits to prevent trackers from growing too large
- Using an event broker to offload event processing

Sources: [rasa/core/tracker_store.py]()/[rasa/core/lock_store.py]()

## Common Issues and Troubleshooting

Common issues with conversation management include:

1. **Lost Context**: If the tracker store is not persistent, context is lost on restart
2. **Race Conditions**: Improper lock management can lead to inconsistent tracker states
3. **Performance Degradation**: Large trackers can slow down processing
4. **Database Connection Issues**: Failures connecting to the tracker store database

To troubleshoot these issues:
- Check logs for errors related to tracker stores or lock stores
- Verify database connectivity and credentials
- Ensure lock stores are properly configured for distributed setups
- Consider implementing tracker pruning for long-running conversations

Sources: [rasa/core/tracker_store.py]()/[rasa/core/lock_store.py]()/[rasa/core/processor.py]()

## Conclusion

Rasa's Conversation Management system provides a robust architecture for tracking and maintaining conversation state. The combination of DialogueStateTracker, TrackerStore, and LockStore enables:

1. **Stateful Conversations**: Bots remember context across multiple turns
2. **Persistence**: Conversations can continue across system restarts
3. **Concurrency Management**: Multiple messages for the same conversation are processed safely
4. **Scalability**: Deployments can scale horizontally with appropriate store implementations
5. **External Integration**: Systems can interact with conversations via the HTTP API

Understanding this system is crucial for developing, deploying, and troubleshooting Rasa assistants that provide coherent and contextual conversational experiences.

Sources: [rasa/core/agent.py]()/[rasa/core/processor.py]()/[rasa/core/tracker_store.py]()/[rasa/shared/core/trackers.py]()/[rasa/core/lock_store.py]()/[rasa/server.py]()

---

# Page: Message Processor

# Message Processor

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/static/spec/rasa.yml](docs/static/spec/rasa.yml)
- [rasa/core/agent.py](rasa/core/agent.py)
- [rasa/core/policies/ensemble.py](rasa/core/policies/ensemble.py)
- [rasa/core/policies/memoization.py](rasa/core/policies/memoization.py)
- [rasa/core/policies/policy.py](rasa/core/policies/policy.py)
- [rasa/core/policies/rule_policy.py](rasa/core/policies/rule_policy.py)
- [rasa/core/processor.py](rasa/core/processor.py)
- [rasa/core/run.py](rasa/core/run.py)
- [rasa/core/test.py](rasa/core/test.py)
- [rasa/core/training/interactive.py](rasa/core/training/interactive.py)
- [rasa/core/training/story_conflict.py](rasa/core/training/story_conflict.py)
- [rasa/core/training/training.py](rasa/core/training/training.py)
- [rasa/server.py](rasa/server.py)
- [rasa/shared/core/trackers.py](rasa/shared/core/trackers.py)
- [tests/conftest.py](tests/conftest.py)
- [tests/core/conftest.py](tests/core/conftest.py)
- [tests/core/policies/test_rule_policy.py](tests/core/policies/test_rule_policy.py)
- [tests/core/test_agent.py](tests/core/test_agent.py)
- [tests/core/test_ensemble.py](tests/core/test_ensemble.py)
- [tests/core/test_evaluation.py](tests/core/test_evaluation.py)
- [tests/core/test_examples.py](tests/core/test_examples.py)
- [tests/core/test_policies.py](tests/core/test_policies.py)
- [tests/core/test_processor.py](tests/core/test_processor.py)
- [tests/core/test_restore.py](tests/core/test_restore.py)
- [tests/core/test_test.py](tests/core/test_test.py)
- [tests/core/training/test_interactive.py](tests/core/training/test_interactive.py)
- [tests/core/training/test_story_conflict.py](tests/core/training/test_story_conflict.py)
- [tests/shared/core/test_trackers.py](tests/shared/core/test_trackers.py)
- [tests/test_server.py](tests/test_server.py)

</details>



The `MessageProcessor` is the core runtime component responsible for processing user messages, managing conversation state, and orchestrating the dialogue action prediction loop. It serves as the central coordinator between NLU parsing, policy prediction, action execution, and state persistence.

For information about the HTTP server and Agent orchestration, see [HTTP Server and Agent](#2.1). For details on domain configuration, see [Domain and Configuration](#2.3).

---

## Purpose and Scope

The `MessageProcessor` class ([rasa/core/processor.py:84-1053]()) handles the complete lifecycle of message processing in Rasa:

1. **Message ingestion**: Parsing user input into structured NLU data (intent, entities)
2. **State management**: Fetching, updating, and persisting conversation trackers
3. **Action prediction**: Using trained policies to predict the next action
4. **Action execution**: Running actions and collecting their events
5. **Session management**: Handling conversation session lifecycle
6. **Concurrency**: Managing conversation locks to ensure ordered processing

The processor is instantiated with a trained model and acts as the interface between the HTTP server layer and the core dialogue management logic.

**Sources**: [rasa/core/processor.py:84-122]()

---

## Architecture Overview

```mermaid
graph TB
    UserMessage["UserMessage<br/>(text, sender_id, metadata)"]
    Agent["Agent<br/>(orchestration)"]
    MP["MessageProcessor<br/>(core logic)"]
    
    subgraph "MessageProcessor Components"
        Model["model_metadata<br/>graph_runner<br/>domain"]
        TrackerStore["TrackerStore<br/>(state persistence)"]
        LockStore["LockStore<br/>(concurrency)"]
        NLG["NaturalLanguageGenerator<br/>(response generation)"]
        ActionEndpoint["action_endpoint<br/>(custom actions)"]
        HttpInterpreter["http_interpreter<br/>(external NLU)"]
    end
    
    subgraph "Core Methods"
        HandleMessage["handle_message()"]
        ParseMessage["parse_message()"]
        RunPredLoop["_run_prediction_loop()"]
        ExtractSlots["run_action_extract_slots()"]
        PredictNext["predict_next_with_tracker_if_should()"]
        RunAction["_run_action()"]
    end
    
    UserMessage --> Agent
    Agent --> MP
    MP --> Model
    MP --> TrackerStore
    MP --> LockStore
    MP --> NLG
    MP --> ActionEndpoint
    MP --> HttpInterpreter
    
    MP --> HandleMessage
    HandleMessage --> ParseMessage
    HandleMessage --> ExtractSlots
    HandleMessage --> RunPredLoop
    RunPredLoop --> PredictNext
    RunPredLoop --> RunAction
    
    style MP fill:#e1f5ff
```

**Sources**: [rasa/core/processor.py:84-122](), [rasa/core/agent.py:286-318]()

---

## Message Processing Flow

```mermaid
sequenceDiagram
    participant UserMsg as UserMessage
    participant MP as MessageProcessor
    participant TS as TrackerStore
    participant NLU as parse_message()
    participant Extract as action_extract_slots
    participant Loop as _run_prediction_loop()
    participant Policy as _predict_next_with_tracker()
    participant Action as Action Execution
    participant Anon as Anonymization Pipeline
    
    UserMsg->>MP: handle_message(message)
    MP->>MP: log_message(message)
    MP->>TS: fetch_tracker_and_update_session(sender_id)
    TS-->>MP: DialogueStateTracker
    
    MP->>MP: _handle_message_with_tracker()
    MP->>NLU: parse_message(message)
    NLU-->>MP: intent, entities, confidence
    MP->>MP: _check_for_unseen_features()
    MP->>MP: tracker.update(UserUttered event)
    
    MP->>Extract: run_action_extract_slots()
    Extract->>Extract: Execute action_extract_slots
    Extract-->>MP: SlotSet events
    MP->>MP: tracker.update(extraction events)
    
    MP->>Loop: _run_prediction_loop(tracker)
    loop Until action_listen predicted
        Loop->>Policy: predict_next_with_tracker_if_should()
        Policy-->>Loop: action, PolicyPrediction
        Loop->>Loop: Check action_limit_reached()
        Loop->>Action: _run_action(action, tracker)
        Action-->>Loop: events from action
        Loop->>Loop: tracker.update(events)
        Loop->>Loop: _send_bot_messages()
    end
    
    MP->>Anon: run_anonymization_pipeline(tracker)
    MP->>TS: save_tracker(tracker)
    MP-->>UserMsg: response messages
```

**Sources**: [rasa/core/processor.py:152-178](), [rasa/core/processor.py:702-956]()

---

## Initialization and Model Loading

The `MessageProcessor` is initialized with a trained model and runtime dependencies:

```mermaid
graph LR
    Init["MessageProcessor.__init__()"]
    LoadModel["_load_model()"]
    Unpack["Unpack model.tar.gz"]
    LoadGraph["loader.load_predict_graph_runner()"]
    
    Init --> LoadModel
    LoadModel --> Unpack
    Unpack --> LoadGraph
    LoadGraph --> GraphRunner["GraphRunner<br/>(DaskGraphRunner)"]
    LoadGraph --> Metadata["ModelMetadata<br/>(domain, assistant_id, model_id)"]
    
    Init --> TrackerStore
    Init --> LockStore
    Init --> NLG
    Init --> ActionEndpoint
    Init --> HttpInterpreter
```

### Key Initialization Parameters

| Parameter | Type | Purpose |
|-----------|------|---------|
| `model_path` | Text/Path | Path to trained model (file or directory) |
| `tracker_store` | TrackerStore | Persistence for conversation state |
| `lock_store` | LockStore | Concurrency control for conversations |
| `generator` | NaturalLanguageGenerator | Response generation |
| `action_endpoint` | EndpointConfig | Custom action server endpoint |
| `max_number_of_predictions` | int | Circuit breaker limit (default 10) |
| `on_circuit_break` | LambdaType | Callback when action limit reached |
| `http_interpreter` | RasaNLUHttpInterpreter | Optional external NLU service |

**Model Loading Process** ([rasa/core/processor.py:123-150]()):
1. Resolve model path (file or latest in directory)
2. Extract model.tar.gz to temporary directory
3. Load prediction graph runner using `loader.load_predict_graph_runner()`
4. Extract model metadata (domain, assistant_id, model_id)
5. Return filename, metadata, and graph runner

**Sources**: [rasa/core/processor.py:87-150]()

---

## Core Processing Methods

### handle_message()

Main entry point for processing a user message ([rasa/core/processor.py:152-178]()):

```python
async def handle_message(message: UserMessage) -> Optional[List[Dict[Text, Any]]]
```

**Flow**:
1. Call `log_message()` to parse and update tracker
2. Check if NLU-only model (skip action prediction if so)
3. Run `run_action_extract_slots()` to extract slots
4. Run `_run_prediction_loop()` to execute actions
5. Run `run_anonymization_pipeline()` if configured
6. Save tracker to store
7. Return collected messages if `CollectingOutputChannel` used

**Sources**: [rasa/core/processor.py:152-178]()

---

### parse_message()

Parses user text into structured NLU data ([rasa/core/processor.py:702-756]()):

```python
async def parse_message(message: UserMessage) -> Dict[Text, Any]
```

**Parsing Strategy**:
1. If message has `parse_data` (pre-parsed), use it
2. If message has intent format (e.g., `/greet`), parse as intent
3. If `http_interpreter` configured, use external NLU service
4. Otherwise, use embedded NLU model via `graph_runner`

**Output Structure**:
```python
{
    "text": "hello",
    "intent": {"name": "greet", "confidence": 0.98},
    "entities": [{"entity": "name", "value": "John", "start": 6, "end": 10}],
    "intent_ranking": [...],
    "response_selector": {...}  # for retrieval intents
}
```

**Sources**: [rasa/core/processor.py:702-756]()

---

### _run_prediction_loop()

Executes actions iteratively until `action_listen` is predicted ([rasa/core/processor.py:957-1026]()):

```python
async def _run_prediction_loop(
    output_channel: OutputChannel,
    tracker: DialogueStateTracker
) -> None
```

**Loop Logic**:
```mermaid
graph TD
    Start["Start Loop"]
    Predict["predict_next_with_tracker_if_should()"]
    CheckListen{"action == action_listen?"}
    Execute["_run_action(action)"]
    Update["tracker.update(events)"]
    SendMsgs["_send_bot_messages()"]
    End["End Loop"]
    CircuitBreak["ActionLimitReached Exception"]
    
    Start --> Predict
    Predict --> CheckListen
    CheckListen -->|Yes| End
    CheckListen -->|No| Execute
    Execute --> Update
    Update --> SendMsgs
    SendMsgs --> Predict
    
    Predict -.->|max_predictions reached| CircuitBreak
```

**Circuit Breaker**: If `max_number_of_predictions` actions are executed without `action_listen`, raises `ActionLimitReached` to prevent infinite loops ([rasa/core/processor.py:1028-1042]()).

**Sources**: [rasa/core/processor.py:957-1053]()

---

### run_action_extract_slots()

Extracts slots from the user message after NLU parsing ([rasa/core/processor.py:180-210]()):

```python
async def run_action_extract_slots(
    output_channel: OutputChannel,
    tracker: DialogueStateTracker
) -> DialogueStateTracker
```

**Process**:
1. Get `action_extract_slots` action (built-in action)
2. Execute action with current tracker
3. Collect `SlotSet` events from action
4. Update tracker with extraction events
5. Send any bot messages generated during extraction
6. Return updated tracker

This action is automatically run after every user utterance to extract slots based on:
- Entity mappings defined in domain
- Custom slot mappings
- Pre-filled slot values from parse_data

**Sources**: [rasa/core/processor.py:180-210]()

---

### predict_next_with_tracker_if_should()

Predicts the next action using the policy ensemble ([rasa/core/processor.py:509-543]()):

```python
def predict_next_with_tracker_if_should(
    tracker: DialogueStateTracker
) -> Tuple[Action, PolicyPrediction]
```

**Process**:
1. Check if another action should be predicted (based on `latest_action_name`)
2. Check if action limit is reached (circuit breaker)
3. Call `_predict_next_with_tracker()` to get policy predictions
4. Use `action_for_index()` to get the Action object
5. Log predicted action with confidence
6. Return action and prediction metadata

**Policy Prediction** ([rasa/core/processor.py:758-831]()):
- Calls `graph_runner.predict()` with placeholder message/tracker
- Graph runner executes policy prediction nodes
- Returns `PolicyPrediction` with:
  - `max_confidence`: Confidence of predicted action
  - `max_confidence_index`: Index in action list
  - `probabilities`: Full probability distribution
  - `policy_name`: Name of policy that made prediction
  - `optional_events`: Events like `DefinePrevUserUtteredFeaturization`
  - `is_end_to_end_prediction`: Whether prediction used text
  - `is_no_user_prediction`: Whether prediction is for no-user-input

**Sources**: [rasa/core/processor.py:509-543](), [rasa/core/processor.py:758-831]()

---

## Session Management

The processor manages conversation sessions, which can expire based on `SessionConfig` in the domain:

```mermaid
graph TD
    FetchTracker["fetch_tracker_and_update_session()"]
    CheckSession{"Has events?<br/>Session expired?"}
    StartSession["_update_tracker_session()"]
    ActionSessionStart["Execute action_session_start"]
    SetMetadata["Set session_start_metadata slot"]
    Return["Return tracker"]
    
    FetchTracker --> CheckSession
    CheckSession -->|No events or expired| StartSession
    CheckSession -->|Active session| Return
    StartSession --> SetMetadata
    SetMetadata --> ActionSessionStart
    ActionSessionStart --> Return
```

### Session Update Logic

**fetch_tracker_and_update_session()** ([rasa/core/processor.py:325-347]()):
- Fetches tracker from store
- Updates session if expired or no events
- Returns tracker ready for message processing

**_update_tracker_session()** ([rasa/core/processor.py:285-323]()):
- Checks if session expired using `_has_session_expired()` ([rasa/core/processor.py:1044-1053]())
- If expired or no events:
  - Sets `session_start_metadata` slot with metadata from message
  - Executes `action_session_start` action
  - Action adds `SessionStarted` and `ActionExecuted` events

**Session Expiration Check**:
```python
def _has_session_expired(tracker: DialogueStateTracker) -> bool:
    session_config = domain.session_config
    if not session_config.are_sessions_enabled():
        return False
    
    user_uttered_event = tracker.get_last_event_for(UserUttered, skip=1)
    if not user_uttered_event:
        return False
    
    time_delta = time.time() - user_uttered_event.timestamp
    return time_delta > session_config.session_expiration_time
```

**Sources**: [rasa/core/processor.py:285-347](), [rasa/core/processor.py:1044-1053]()

---

## Tracker Management

The processor provides multiple methods for retrieving trackers with different behaviors:

| Method | Session Start | Include After Restart | Use Case |
|--------|---------------|----------------------|----------|
| `get_tracker()` | No | No | Basic retrieval without modification |
| `fetch_tracker_and_update_session()` | If expired | No | Standard message processing |
| `fetch_tracker_with_initial_session()` | If empty | No | API endpoints that need session |
| `fetch_full_tracker_with_initial_session()` | If empty | Yes | Full conversation history |
| `get_trackers_for_all_conversation_sessions()` | N/A | Yes (split by session) | Testing/evaluation |

### Tracker Retrieval Methods

**get_tracker()** ([rasa/core/processor.py:374-397]()):
- Pure retrieval without session management
- Sets `model_id` and `assistant_id` from model metadata
- Does not append `action_listen` or start session

**fetch_tracker_and_update_session()** ([rasa/core/processor.py:325-347]()):
- Standard method for message processing
- Updates session if expired or empty
- Returns tracker ready for action prediction

**get_trackers_for_all_conversation_sessions()** ([rasa/core/processor.py:432-451]()):
- Retrieves full tracker with all events
- Splits into separate trackers per session
- Used for test story generation and evaluation

**Sources**: [rasa/core/processor.py:325-451]()

---

## Action Execution

Actions are executed through the `_run_action()` method ([rasa/core/processor.py:833-955]()):

```mermaid
sequenceDiagram
    participant Loop as _run_prediction_loop()
    participant Run as _run_action()
    participant Action as Action.run()
    participant NLG as NaturalLanguageGenerator
    participant Track as DialogueStateTracker
    participant Send as _send_bot_messages()
    
    Loop->>Run: _run_action(action, tracker, output_channel)
    Run->>Run: Log action execution start
    
    Run->>Action: action.run(output_channel, nlg, tracker, domain)
    Action->>NLG: Generate response (if bot utterance)
    NLG-->>Action: Response text/content
    Action-->>Run: List[Event] (ActionExecuted, BotUttered, SlotSet, etc.)
    
    Run->>Send: _send_bot_messages(events, tracker, output_channel)
    Send->>Send: Filter BotUttered events
    Send->>Send: output_channel.send_*() for each message
    
    Run->>Track: tracker.update_with_events(events, domain)
    Run->>Run: Log action execution complete
    Run-->>Loop: Return
```

### Action Types

**Built-in Actions**:
- `action_listen`: Waits for user input (terminates prediction loop)
- `action_session_start`: Initializes conversation session
- `action_extract_slots`: Extracts slots from user message
- `action_restart`: Clears conversation history
- `action_default_fallback`: Default fallback action
- `action_unlikely_intent`: Handles unlikely user intents

**Custom Actions**:
- Executed via `action_endpoint` (remote action server)
- Return events that modify conversation state
- Can perform external API calls, database queries, etc.

**Utterance Actions**:
- Actions prefixed with `utter_` (e.g., `utter_greet`)
- Generate responses from domain templates
- Handled by `ActionBotResponse` class

### Action Execution Process

1. **Pre-execution**: Log action start with structlog
2. **Execution**: Call `action.run()` with output channel, NLG, tracker, domain
3. **Event Collection**: Collect events returned by action
4. **Message Sending**: Send `BotUttered` events to output channel
5. **State Update**: Update tracker with all events
6. **Post-execution**: Log action complete with events

**Sources**: [rasa/core/processor.py:833-955]()

---

## Reminders and External Triggers

The processor supports asynchronous reminders and external intent triggering:

### handle_reminder()

Processes scheduled reminders ([rasa/core/processor.py:573-598]()):

```python
async def handle_reminder(
    reminder_event: ReminderScheduled,
    sender_id: Text,
    output_channel: OutputChannel
) -> None
```

**Reminder Validation**:
1. Check if reminder is still valid (not restarted)
2. Check if user message occurred after reminder (if `kill_on_user_message`)
3. If valid, trigger the reminder intent using `trigger_external_user_uttered()`

### trigger_external_user_uttered()

Triggers an intent programmatically ([rasa/core/processor.py:600-648]()):

```python
async def trigger_external_user_uttered(
    intent_name: Text,
    entities: Optional[Union[List[Dict], Dict]],
    tracker: DialogueStateTracker,
    output_channel: OutputChannel
) -> None
```

**Use Cases**:
- Reminder execution
- External system integration (e.g., `/trigger_intent` API endpoint)
- Scheduled tasks

**Process**:
1. Parse entities (list or shorthand dict format)
2. Create `UserUttered.create_external()` event
3. Update tracker with external utterance
4. Run `action_extract_slots` on the triggered intent
5. Run prediction loop
6. Save updated tracker

**Sources**: [rasa/core/processor.py:573-648]()

---

## Concurrency and Locking

While the processor itself doesn't directly manage locks, it relies on the Agent to acquire locks before processing:

```mermaid
graph LR
    Request["HTTP Request"]
    Agent["Agent.handle_message()"]
    Lock["LockStore.lock(sender_id)"]
    Process["MessageProcessor.handle_message()"]
    Release["Release Lock"]
    
    Request --> Agent
    Agent --> Lock
    Lock --> Process
    Process --> Release
```

The Agent ensures that:
1. Only one message per conversation is processed at a time
2. Messages are processed in FIFO order (via ticket-based locking)
3. Lock is released even if processing fails

See [Lock Stores](#6.3) for details on the locking mechanism.

**Sources**: [rasa/server.py:752-777](), [rasa/core/agent.py:379-431]()

---

## Anonymization Pipeline

If configured via plugin, the processor runs an anonymization pipeline on new events ([rasa/core/processor.py:212-230]()):

```python
async def run_anonymization_pipeline(tracker: DialogueStateTracker) -> None
```

**Process**:
1. Get anonymization pipeline from plugin manager
2. Retrieve old tracker state from store
3. Compute diff of new events using `TrackerEventDiffEngine.event_difference()`
4. For each new event:
   - Convert to dict with `sender_id`
   - Run through anonymization pipeline
   - Pipeline can modify event data in-place

This allows PII (Personally Identifiable Information) to be removed or redacted before storage.

**Sources**: [rasa/core/processor.py:212-230]()

---

## Testing and Evaluation

The processor is used in test/evaluation scenarios:

### Story Evaluation Flow

```mermaid
graph TD
    TestStories["Test Stories (YAML)"]
    Generator["TrainingDataGenerator"]
    Processor["MessageProcessor"]
    CollectPreds["_collect_story_predictions()"]
    Compare["Compare predicted vs expected actions"]
    Results["Evaluation Results<br/>(accuracy, failed stories)"]
    
    TestStories --> Generator
    Generator --> Processor
    Processor --> CollectPreds
    CollectPreds --> Compare
    Compare --> Results
```

**Key Test Methods**:
- `predict_next_for_sender_id()`: Predict next action for a conversation ([rasa/core/processor.py:232-249]())
- `get_trackers_for_all_conversation_sessions()`: Get all session trackers for evaluation
- `execute_action()`: Execute specific action (used in interactive learning)

**Test Story Generation**:
The processor can generate test stories from conversation trackers using `get_test_stories()` ([rasa/server.py:299-347]()):
1. Fetch trackers for conversation
2. Optionally filter by time or session
3. Convert trackers to story format using `YAMLStoryWriter`

**Sources**: [rasa/core/test.py:427-453](), [rasa/server.py:299-347](), [rasa/core/processor.py:232-249]()

---

## Error Handling and Circuit Breaking

### Action Limit Circuit Breaker

Prevents infinite action loops ([rasa/core/processor.py:1028-1042]()):

```python
def is_action_limit_reached(
    tracker: DialogueStateTracker,
    should_predict_another_action: bool
) -> bool:
    num_predicted_actions = sum(
        1 for e in tracker.applied_events()
        if isinstance(e, ActionExecuted)
    )
    return (
        num_predicted_actions >= self.max_number_of_predictions
        and should_predict_another_action
    )
```

**Configuration**:
- Default limit: 10 actions (from `MAX_NUMBER_OF_PREDICTIONS` env var)
- Raises `ActionLimitReached` exception when limit hit
- Can configure `on_circuit_break` callback for custom handling

### Feature Validation

Checks for unseen intents/entities ([rasa/core/processor.py:661-693]()):

```python
def _check_for_unseen_features(parse_data: Dict[Text, Any]) -> None
```

Warns if:
- Intent not in domain
- Entity not in domain

This helps catch domain configuration issues at runtime.

**Sources**: [rasa/core/processor.py:661-693](), [rasa/core/processor.py:1028-1042]()

---

## Integration Points

### HTTP Server Integration

The processor is instantiated by the Agent and used in HTTP endpoints:

```python
# In rasa/server.py
@app.post("/conversations/<conversation_id>/messages")
async def add_message(request: Request, conversation_id: Text):
    async with app.ctx.agent.lock_store.lock(conversation_id):
        processor = app.ctx.agent.processor
        tracker = await processor.log_message(user_message)
        # ...
```

Key server endpoints using processor:
- `/conversations/<id>/messages`: Add user message ([rasa/server.py:994-1041]())
- `/conversations/<id>/predict`: Predict next action ([rasa/server.py:974-992]())
- `/conversations/<id>/execute`: Execute specific action ([rasa/server.py:855-914]())
- `/conversations/<id>/tracker`: Get tracker state ([rasa/server.py:715-740]())

### Agent Integration

The Agent wraps the processor and manages lifecycle:

```python
# In rasa/core/agent.py
class Agent:
    def __init__(self, ...):
        self.processor: Optional[MessageProcessor] = None
    
    def load_model(self, model_path: Text):
        self.processor = MessageProcessor(
            model_path=model_path,
            tracker_store=self.tracker_store,
            lock_store=self.lock_store,
            generator=self.nlg,
            action_endpoint=self.action_endpoint,
            http_interpreter=self.http_interpreter
        )
```

**Sources**: [rasa/server.py:715-1041](), [rasa/core/agent.py:376-431]()

---

## Configuration and Customization

### Model Path Resolution

The processor accepts multiple model path formats:
- **File path**: Direct path to `model.tar.gz`
- **Directory path**: Uses latest model in directory (`get_latest_model()`)
- **Remote storage**: Agent handles downloading before processor creation

### NLU Interpretation

The processor supports multiple NLU backends:

1. **Embedded NLU**: Uses `graph_runner` from model
2. **HTTP Interpreter**: External NLU service via `RasaNLUHttpInterpreter`
3. **Pre-parsed**: Accepts pre-parsed `parse_data` in `UserMessage`

**Selection Logic** ([rasa/core/processor.py:702-756]()):
```python
if message.parse_data:
    return message.parse_data
elif message.text and message.text.startswith(INTENT_MESSAGE_PREFIX):
    return self._parse_message_with_graph(message)
elif self.http_interpreter:
    return await self.http_interpreter.parse(message.text)
else:
    return self._parse_message_with_graph(message)
```

### Action Endpoint

Custom actions are executed via HTTP endpoint defined in `endpoints.yml`:

```yaml
action_endpoint:
  url: "http://localhost:5055/webhook"
```

The processor uses this to execute custom actions via `RemoteAction` class.

**Sources**: [rasa/core/processor.py:87-122](), [rasa/core/processor.py:702-756]()

---

## Key Classes and Interfaces

### MessageProcessor

| Attribute | Type | Description |
|-----------|------|-------------|
| `model_path` | Path | Path to loaded model |
| `model_filename` | Text | Name of model file |
| `model_metadata` | ModelMetadata | Model metadata (domain, assistant_id) |
| `graph_runner` | GraphRunner | Executes ML pipeline for predictions |
| `domain` | Domain | Bot domain configuration |
| `nlg` | NaturalLanguageGenerator | Response generation |
| `tracker_store` | TrackerStore | Conversation state persistence |
| `lock_store` | LockStore | Concurrency control |
| `action_endpoint` | EndpointConfig | Custom action server endpoint |
| `max_number_of_predictions` | int | Circuit breaker limit |
| `on_circuit_break` | LambdaType | Circuit break callback |
| `http_interpreter` | RasaNLUHttpInterpreter | External NLU service |

### UserMessage

Container for user input ([rasa/core/channels/channel.py]()):

| Attribute | Type | Description |
|-----------|------|-------------|
| `text` | Text | User message text |
| `sender_id` | Text | Conversation ID |
| `output_channel` | OutputChannel | Channel to send responses |
| `parse_data` | Dict | Pre-parsed NLU data (optional) |
| `metadata` | Dict | Additional metadata |
| `message_id` | Text | Unique message identifier |

### PolicyPrediction

Result of policy prediction ([rasa/core/policies/policy.py]()):

| Attribute | Type | Description |
|-----------|------|-------------|
| `probabilities` | np.ndarray | Probability distribution over actions |
| `policy_name` | Text | Name of policy that made prediction |
| `max_confidence` | float | Confidence of predicted action |
| `max_confidence_index` | int | Index of predicted action |
| `optional_events` | List[Event] | Additional events from prediction |
| `is_end_to_end_prediction` | bool | Whether prediction used text |
| `is_no_user_prediction` | bool | Whether prediction is for no user input |

**Sources**: [rasa/core/processor.py:84-122](), [rasa/core/channels/channel.py:13-95](), [rasa/core/policies/policy.py:277-386]()

---

## Summary

The `MessageProcessor` is the heart of Rasa's runtime dialogue management system. It orchestrates the complete message processing pipeline:

1. **Parse** user input via NLU (embedded or HTTP)
2. **Extract** slots using `action_extract_slots`
3. **Predict** next action using trained policies
4. **Execute** actions and collect events
5. **Update** conversation state (tracker)
6. **Persist** state to tracker store
7. **Repeat** steps 3-6 until `action_listen` predicted

Key design principles:
- **Event-sourced state**: All state changes represented as events
- **Plugin architecture**: Support for custom NLU, NLG, anonymization
- **Circuit breaking**: Prevents infinite loops with action limits
- **Session management**: Automatic session start and expiration
- **Concurrency safe**: Relies on lock store for ordered processing

The processor is instantiated once per loaded model and shared across all conversations, making it critical for scalable deployments.

**Sources**: [rasa/core/processor.py:84-1053](), [rasa/server.py:299-1041](), [rasa/core/agent.py:286-431]()

---

# Page: Domain and Configuration

# Domain and Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.typo-ci.yml](.typo-ci.yml)
- [CHANGELOG.mdx](CHANGELOG.mdx)
- [LICENSE.txt](LICENSE.txt)
- [NOTICE](NOTICE)
- [README.md](README.md)
- [docs/docs/command-line-interface.mdx](docs/docs/command-line-interface.mdx)
- [docs/docs/components.mdx](docs/docs/components.mdx)
- [docs/docs/default-actions.mdx](docs/docs/default-actions.mdx)
- [docs/docs/domain.mdx](docs/docs/domain.mdx)
- [docs/docs/forms.mdx](docs/docs/forms.mdx)
- [docs/docs/generating-nlu-data.mdx](docs/docs/generating-nlu-data.mdx)
- [docs/docs/introduction.mdx](docs/docs/introduction.mdx)
- [docs/docs/migration-guide.mdx](docs/docs/migration-guide.mdx)
- [docs/docs/nlu-training-data.mdx](docs/docs/nlu-training-data.mdx)
- [docs/docs/policies.mdx](docs/docs/policies.mdx)
- [docs/docs/rasa-pro.mdx](docs/docs/rasa-pro.mdx)
- [docs/docs/training-data-format.mdx](docs/docs/training-data-format.mdx)
- [docs/sidebars.js](docs/sidebars.js)
- [poetry.lock](poetry.lock)
- [pyproject.toml](pyproject.toml)
- [rasa/core/actions/action.py](rasa/core/actions/action.py)
- [rasa/core/actions/forms.py](rasa/core/actions/forms.py)
- [rasa/core/channels/facebook.py](rasa/core/channels/facebook.py)
- [rasa/core/channels/hangouts.py](rasa/core/channels/hangouts.py)
- [rasa/core/channels/rest.py](rasa/core/channels/rest.py)
- [rasa/core/constants.py](rasa/core/constants.py)
- [rasa/core/http_interpreter.py](rasa/core/http_interpreter.py)
- [rasa/nlu/extractors/entity_synonyms.py](rasa/nlu/extractors/entity_synonyms.py)
- [rasa/shared/core/constants.py](rasa/shared/core/constants.py)
- [rasa/shared/core/domain.py](rasa/shared/core/domain.py)
- [rasa/shared/core/slots.py](rasa/shared/core/slots.py)
- [rasa/shared/utils/common.py](rasa/shared/utils/common.py)
- [rasa/version.py](rasa/version.py)
- [scripts/release.py](scripts/release.py)
- [tests/core/actions/test_forms.py](tests/core/actions/test_forms.py)
- [tests/core/test_actions.py](tests/core/test_actions.py)
- [tests/integration_tests/core/actions/test_action.py](tests/integration_tests/core/actions/test_action.py)
- [tests/nlu/extractors/test_entity_synonyms.py](tests/nlu/extractors/test_entity_synonyms.py)
- [tests/shared/core/test_domain.py](tests/shared/core/test_domain.py)
- [tests/shared/core/test_slots.py](tests/shared/core/test_slots.py)
- [tests/shared/utils/test_common.py](tests/shared/utils/test_common.py)

</details>



The domain and configuration files form the foundational blueprint for your Rasa assistant. This document explains how these two critical components work together to define your assistant's capabilities and behavior. For information about training data formats, see [Training Data Format](#5.1).

## Domain Overview

The domain defines the universe in which your assistant operates. It specifies all the intents, entities, slots, responses, actions, and forms your assistant should know about.

```mermaid
graph TD
    subgraph "Domain Components"
        Domain["Domain"] --> Intents["Intents\n(what users say)"]
        Domain --> Entities["Entities\n(data to extract)"]
        Domain --> Slots["Slots\n(conversation state)"]
        Domain --> Responses["Responses\n(what bot says)"]
        Domain --> Actions["Actions\n(what bot does)"]
        Domain --> Forms["Forms\n(data collection)"]
        Domain --> SessionConfig["Session Config\n(conversation settings)"]
    end
```

Sources: [rasa/shared/core/domain.py:92-102](rasa/shared/core/domain.py:92-102), [docs/docs/domain.mdx:5-6](docs/docs/domain.mdx:5-6)

### Domain File Format

The domain is defined using YAML. Here's a simplified example:

```yaml
version: "3.1"

intents:
  - greet
  - goodbye
  - inform

entities:
  - name
  - cuisine

slots:
  name:
    type: text
    mappings:
    - type: from_entity
      entity: name
  cuisine:
    type: text
    mappings:
    - type: from_entity
      entity: cuisine

responses:
  utter_greet:
    - text: "Hello! How can I help you?"
  utter_goodbye:
    - text: "Bye!"

forms:
  restaurant_form:
    required_slots:
      - cuisine
      - name

actions:
  - action_search_restaurants
  - utter_greet
  - utter_goodbye

session_config:
  session_expiration_time: 60
  carry_over_slots_to_new_session: true
```

Sources: [docs/docs/domain.mdx:8-13](docs/docs/domain.mdx:8-13)

### Multiple Domain Files

For better organization, the domain can be split across multiple YAML files. Rasa automatically merges them during loading. This is useful for large projects where keeping everything in a single file becomes unwieldy.

```mermaid
flowchart TD
    subgraph "Domain Loading Process"
        Load["Domain.load()"] --> Empty["Initialize Empty Domain"]
        Empty --> Iterate["Iterate Through Paths"]
        Iterate --> IsFile{"Is File?"}
        IsFile -->|Yes| ParseFile["Parse Domain File"]
        IsFile -->|No| ParseDir["Parse All Files in Directory"]
        ParseFile --> Merge["Merge with Current Domain"]
        ParseDir --> DirLoop["For Each File in Directory"]
        DirLoop --> ParseInDir["Parse Domain File"]
        ParseInDir --> MergeFromDir["Merge with Current Domain"]
        MergeFromDir --> DirLoop
        Merge --> Iterate
        Iterate -->|All Processed| FinalDomain["Return Final Merged Domain"]
    end
```

Sources: [rasa/shared/core/domain.py:173-205](rasa/shared/core/domain.py:173-205), [rasa/shared/core/domain.py:290-332](rasa/shared/core/domain.py:290-332)

## Domain Components in Detail

### Intents

Intents represent the purpose of a user's message. In the domain, you can define intents with additional properties:

```yaml
intents:
  - greet:
      use_entities: []  # Don't use any entities with this intent
  - search_restaurant:
      use_entities:  # Only use these specific entities with this intent
        - cuisine
        - location
  - provide_info:
      ignore_entities:  # Ignore these specific entities with this intent
        - credit_card
        - ssn
```

The `use_entities` and `ignore_entities` parameters control which entities should be used or ignored for a particular intent. This helps the assistant focus on relevant information.

Sources: [rasa/shared/core/domain.py:32-39](rasa/shared/core/domain.py:32-39), [docs/docs/domain.mdx:26-86](docs/docs/domain.mdx:26-86)

### Entities

Entities are structured pieces of information extracted from user messages. In the domain, you can define:

```yaml
entities:
  - cuisine
  - location:
      roles:
        - origin
        - destination
      groups:
        - city
        - country
  - person:
      influence_conversation: false
```

Entities can have roles and groups to provide more context. The `influence_conversation` flag determines whether an entity affects the conversation flow.

Sources: [rasa/shared/core/domain.py:149-153](rasa/shared/core/domain.py:149-153), [docs/docs/domain.mdx:88-95](docs/docs/domain.mdx:88-95)

### Slots

Slots store information during a conversation. Each slot has a type and mappings that define how it gets filled:

```yaml
slots:
  cuisine:
    type: text
    mappings:
    - type: from_entity
      entity: cuisine
  num_people:
    type: float
    influence_conversation: true
    mappings:
    - type: from_entity
      entity: number
  outdoor_seating:
    type: bool
    mappings:
    - type: from_intent
      intent: affirm
      value: true
    - type: from_intent
      intent: deny 
      value: false
```

Slot types include `text`, `bool`, `categorical`, `float`, `list`, and `any`. The `influence_conversation` flag determines whether changes to a slot affect the conversation flow.

Sources: [rasa/shared/core/domain.py:477-490](rasa/shared/core/domain.py:477-490), [rasa/shared/core/slots.py:31-53](rasa/shared/core/slots.py:31-53)

### Slot Mappings

Slot mappings define how slots get values from conversations:

1. `from_entity`: Fill from an entity in the user message
2. `from_intent`: Fill with a predefined value when a specific intent is detected
3. `from_text`: Fill with the entire user message text
4. `from_trigger_intent`: Fill when a form is activated by a specific intent
5. `custom`: Fill using a custom action

```yaml
slots:
  cuisine:
    type: text
    mappings:
    - type: from_entity
      entity: cuisine
      conditions:
      - active_loop: restaurant_form
```

The `conditions` field allows you to specify when a mapping should be applied, such as only when a specific form is active.

Sources: [rasa/core/actions/forms.py:103-121](rasa/core/actions/forms.py:103-121)

### Responses

Responses are templates for what your assistant can say. They can include text, buttons, images, and custom payloads:

```yaml
responses:
  utter_greet:
    - text: "Hello! How can I help you?"
  utter_ask_cuisine:
    - text: "What cuisine would you like?"
      buttons:
      - title: "Italian"
        payload: "/inform{\"cuisine\": \"Italian\"}"
      - title: "Chinese"
        payload: "/inform{\"cuisine\": \"Chinese\"}"
  utter_restaurant_results:
    - text: "I found {count} restaurants matching your criteria."
      image: "https://example.com/restaurants.jpg"
```

Responses are typically prefixed with `utter_` by convention.

Sources: [docs/docs/domain.mdx](docs/docs/domain.mdx)

### Actions

Actions define what your assistant can do. They include:

1. Predefined actions (e.g., `action_listen`, `action_restart`)
2. Response actions (e.g., `utter_greet`)
3. Custom actions (e.g., `action_search_restaurants`)
4. Form actions (e.g., `restaurant_form`)

```yaml
actions:
  - action_search_restaurants
  - utter_greet
  - utter_goodbye
```

Sources: [rasa/core/actions/action.py:95-112](rasa/core/actions/action.py:95-112), [rasa/core/actions/action.py:232-260](rasa/core/actions/action.py:232-260)

### Forms

Forms are a special type of action that collect information from users in a structured way:

```yaml
forms:
  restaurant_form:
    required_slots:
      - cuisine
      - num_people
      - outdoor_seating
    ignored_intents:
      - chitchat
```

Forms define required slots that need to be filled and can have ignored intents that won't trigger slot filling.

Sources: [rasa/core/actions/forms.py:39-72](rasa/core/actions/forms.py:39-72), [docs/docs/forms.mdx:45-82](docs/docs/forms.mdx:45-82)

### Session Configuration

The session configuration determines how conversation sessions are managed:

```yaml
session_config:
  session_expiration_time: 60  # minutes
  carry_over_slots_to_new_session: true
```

This configures:
- How long a session should last before expiring
- Whether slots should persist across sessions

Sources: [rasa/shared/core/domain.py:123-146](rasa/shared/core/domain.py:123-146)

## Configuration

The configuration defines how your assistant processes messages and makes decisions. It is specified in a YAML file typically named `config.yml`.

### Configuration Structure

```mermaid
graph TD
    subgraph "Configuration Structure"
        Config["config.yml"] --> Recipe["Recipe\n(processing framework)"]
        Config --> Language["Language"]
        Config --> Pipeline["NLU Pipeline\n(message processing)"]
        Config --> Policies["Policies\n(decision making)"]
        
        Pipeline --> Tokenizers["Tokenizers"]
        Pipeline --> Featurizers["Featurizers"]
        Pipeline --> IntentClassifiers["Intent Classifiers"]
        Pipeline --> EntityExtractors["Entity Extractors"]
        
        Policies --> RulePolicy["Rule Policy"]
        Policies --> TEDPolicy["TED Policy"]
        Policies --> MemoizationPolicy["Memoization Policy"]
    end
```

Sources: [docs/docs/policies.mdx:13-25](docs/docs/policies.mdx:13-25), [docs/docs/components.mdx](docs/docs/components.mdx)

A basic configuration includes:

```yaml
recipe: default.v1
language: en

pipeline:
  - name: WhitespaceTokenizer
  - name: RegexFeaturizer
  - name: CountVectorsFeaturizer
  - name: DIETClassifier
    epochs: 100
  - name: EntitySynonymMapper
  - name: ResponseSelector
    epochs: 100

policies:
  - name: MemoizationPolicy
  - name: TEDPolicy
    max_history: 5
    epochs: 100
  - name: RulePolicy
```

Sources: [docs/docs/policies.mdx:13-25](docs/docs/policies.mdx:13-25)

### Pipeline Components

The NLU pipeline consists of components that process user messages:

1. **Language Models**: `MitieNLP`, `SpacyNLP` - Initialize the language processing engine
2. **Tokenizers**: `WhitespaceTokenizer`, `SpacyTokenizer`, `JiebaTokenizer` - Split text into tokens
3. **Featurizers**: `RegexFeaturizer`, `CountVectorsFeaturizer` - Convert tokens into features
4. **Intent Classifiers**: `DIETClassifier` - Predict user intents
5. **Entity Extractors**: `CRFEntityExtractor`, `DIETClassifier` - Extract entities from messages
6. **Response Selectors**: `ResponseSelector` - Select appropriate responses

Each component has its own configuration options. For example, `DIETClassifier` can be configured with `epochs`, `transformer_size`, and other parameters.

Sources: [docs/docs/components.mdx:11-196](docs/docs/components.mdx:11-196)

### Policies

Policies determine what action to take next based on the conversation state:

1. **Rule Policy**: Implements predefined rules (priority: 6)
2. **Memoization Policy**: Recalls patterns from training data (priority: 3)
3. **TED Policy**: Transformer-based dialogue policy for complex conversations (priority: 1)

```yaml
policies:
  - name: RulePolicy
    core_fallback_threshold: 0.3
    core_fallback_action_name: "action_default_fallback"
  - name: MemoizationPolicy
    max_history: 5
  - name: TEDPolicy
    max_history: 5
    epochs: 200
    constrain_similarities: true
```

The policy with the highest confidence predicts the next action. If multiple policies predict with equal confidence, the one with higher priority wins.

Sources: [docs/docs/policies.mdx:34-73](docs/docs/policies.mdx:34-73), [rasa/core/constants.py:31-52](rasa/core/constants.py:31-52)

## How Domain and Configuration Work Together

The domain and configuration are closely interconnected in the Rasa architecture:

```mermaid
graph TD
    subgraph "Message Processing Flow"
        User["User Message"] --> NLU["NLU Pipeline\n(from config.yml)"]
        NLU --> Tracker["Dialogue Tracker"]
        Tracker --> PolicyEnsemble["Policy Ensemble\n(from config.yml)"]
        PolicyEnsemble --> ActionExecutor["Action Executor"]
        ActionExecutor --> Response["Response to User"]
        
        Domain["domain.yml"] -->|"Defines intents\nand entities"| NLU
        Domain -->|"Defines slots\nand states"| Tracker
        Domain -->|"Defines forms\nand rules"| PolicyEnsemble
        Domain -->|"Defines actions\nand responses"| ActionExecutor
    end
```

Sources: [rasa/core/actions/action.py:115-153](rasa/core/actions/action.py:115-153)

The relationship between domain and configuration:
- The NLU pipeline (configured in `config.yml`) processes user messages to identify intents and entities defined in the domain
- The dialogue policies (configured in `config.yml`) predict which actions (defined in the domain) to take
- Forms (defined in the domain) are managed by the RulePolicy (configured in `config.yml`)

## Best Practices

### Domain Organization

1. **Split large domains**: For complex assistants, split the domain across multiple files organized by component type
2. **Use clear naming conventions**: Follow conventions like prefixing responses with `utter_`
3. **Document your domain**: Add comments to explain the purpose of components

### Configuration Guidelines

1. **Start simple**: Begin with the suggested configuration and customize as needed
2. **Pipeline ordering matters**: Components in the pipeline run in sequence, so order is important
3. **Test different configurations**: Experiment with different components and parameters
4. **Policy priorities**: Be careful when adjusting policy priorities as it can lead to unexpected behavior

### Common Patterns and Pitfalls

1. **Entity and slot coordination**: Ensure entities and slots are properly connected through slot mappings
2. **Form configuration**: Pay special attention to form configuration and required slot definitions
3. **Session management**: Configure session expiration time and slot persistence appropriately
4. **Using the right slot types**: Choose slot types that match your needs and set `influence_conversation` appropriately

## Domain and Configuration Loading

When you start your Rasa assistant, it loads the domain and configuration files in the following process:

```mermaid
sequenceDiagram
    participant User as "Command Line"
    participant Loader as "ModelLoader"
    participant DomainProcessor as "DomainProcessor"
    participant ConfigProcessor as "ConfigProcessor"
    participant Assistant as "Rasa Assistant"
    
    User->>Loader: "rasa run" or "rasa shell"
    Loader->>DomainProcessor: Load domain files
    DomainProcessor->>DomainProcessor: Parse and validate YAML
    DomainProcessor->>DomainProcessor: Merge multiple domain files
    DomainProcessor->>Loader: Return Domain object
    
    Loader->>ConfigProcessor: Load config.yml
    ConfigProcessor->>ConfigProcessor: Parse and validate YAML
    ConfigProcessor->>ConfigProcessor: Initialize pipeline and policies
    ConfigProcessor->>Loader: Return Configuration
    
    Loader->>Assistant: Initialize with Domain and Configuration
    Assistant->>User: Ready to process messages
```

Sources: [rasa/shared/core/domain.py:173-205](rasa/shared/core/domain.py:173-205)

---

# Page: Forms and Slot Filling

# Forms and Slot Filling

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



This document describes the form system in Rasa, which handles multi-turn slot collection through the `FormAction` class and slot mapping mechanisms. Forms enable conversational assistants to systematically gather multiple pieces of information from users across several dialogue turns.

For information about domain configuration structure, see [Domain and Configuration](#2.3). For details about the dialogue policy system that activates forms, see [Policy System and Ensemble](#4.1).

---

## Overview

Forms are a special type of action in Rasa that orchestrate the collection of multiple slot values through a conversational workflow. When a form is active, it controls the dialogue flow by requesting missing slot values, validating user inputs, and maintaining state until all required information is collected.

The form system consists of three primary components:

- **FormAction**: The action class that implements form logic [rasa/core/actions/forms.py:39-354]()
- **Slot Mappings**: Declarative configurations that define how slots are filled from user input
- **ActionExtractSlots**: A default action that extracts slot values based on mappings [rasa/core/actions/action.py:895-1168]()

**Key Classes and Files:**

| Component | Location | Purpose |
|-----------|----------|---------|
| `FormAction` | [rasa/core/actions/forms.py:39]() | Implements form activation, slot requests, and deactivation |
| `ActionExtractSlots` | [rasa/core/actions/action.py:895]() | Extracts slots from user messages based on mappings |
| `SlotMapping` | [rasa/shared/core/slot_mappings.py]() | Validates and processes slot mapping configurations |
| Form constants | [rasa/shared/core/constants.py:22-45]() | Defines `REQUESTED_SLOT`, `ACTIVE_LOOP`, etc. |

Sources: [rasa/core/actions/forms.py:1-354](), [rasa/core/actions/action.py:895-1168](), [rasa/shared/core/domain.py:1-1500]()

---

## Form Lifecycle

A form progresses through distinct states during its execution. The lifecycle is managed by the `FormAction` class and tracked through events in the dialogue state.

```mermaid
stateDiagram-v2
    [*] --> Inactive
    Inactive --> Active: ActiveLoop(form_name)
    Active --> RequestingSlot: SlotSet(requested_slot, slot_name)
    RequestingSlot --> WaitingForUser: BotUttered(utter_ask_{slot})
    WaitingForUser --> Extracting: UserUttered
    Extracting --> ValidatingSlot: ActionExtractSlots
    ValidatingSlot --> SlotFilled: Validation Success
    ValidatingSlot --> RequestingSlot: Validation Failed
    SlotFilled --> CheckComplete: Update Tracker
    CheckComplete --> RequestingSlot: More Slots Needed
    CheckComplete --> Deactivated: All Slots Filled
    Deactivated --> [*]: ActiveLoop(None)
    
    Active --> Interrupted: Unexpected Intent
    Interrupted --> Active: Resume
    Interrupted --> Deactivated: Abort
```

**Lifecycle Methods in FormAction:**

The `FormAction.run()` method orchestrates the lifecycle [rasa/core/actions/forms.py:237-354]():

1. **Activation**: If form is not active, emit `ActiveLoop` event
2. **Slot Extraction**: Extract slots from user message using mappings
3. **Validation**: Validate extracted slot values (if custom validation exists)
4. **Request Next**: Determine next required slot and request it
5. **Deactivation**: When all required slots are filled, deactivate the form

Sources: [rasa/core/actions/forms.py:237-354](), [rasa/core/actions/forms.py:62-68](), [tests/core/actions/test_forms.py:42-74]()

---

## Slot Mappings

Slot mappings define how slot values are extracted from user input. They are configured in the domain file under each slot's `mappings` key. The `ActionExtractSlots` action processes these mappings during form execution.

### Mapping Types

```mermaid
graph TB
    UserMessage["UserMessage<br/>(text, entities, intent)"]
    
    UserMessage --> FromEntity["from_entity<br/>Extract from NLU entity"]
    UserMessage --> FromIntent["from_intent<br/>Map intent to slot value"]
    UserMessage --> FromText["from_text<br/>Use entire message text"]
    UserMessage --> FromTriggerIntent["from_trigger_intent<br/>Set value on form activation"]
    UserMessage --> Custom["custom<br/>Use action server logic"]
    
    FromEntity --> EntityMatch["Match entity name<br/>+ role + group"]
    FromIntent --> IntentMatch["Match intent name"]
    FromText --> TextCapture["Capture full text"]
    FromTriggerIntent --> TriggerCheck["Check trigger_intent"]
    Custom --> ActionServer["POST to action server<br/>validate_{form}_{slot}"]
    
    EntityMatch --> Conditions["Check conditions:<br/>- active_loop<br/>- intent<br/>- not_intent"]
    IntentMatch --> Conditions
    TextCapture --> Conditions
    TriggerCheck --> Conditions
    
    Conditions --> SlotSet["SlotSet(slot_name, value)"]
```

**Slot Mapping Configuration:**

| Mapping Type | Description | Configuration |
|--------------|-------------|---------------|
| `from_entity` | Extract from entity recognized by NLU | `entity`, `role`, `group`, `intent`, `not_intent` |
| `from_intent` | Map specific intent to a slot value | `intent`, `value`, `not_intent` |
| `from_text` | Use the entire user message as value | `intent`, `not_intent` |
| `from_trigger_intent` | Set value when form is triggered | `intent`, `value` |
| `custom` | Delegate to action server for extraction | Requires `action_validate_{form}` implementation |

Sources: [rasa/shared/core/constants.py:22-29](), [rasa/core/actions/action.py:943-1062](), [rasa/shared/core/slot_mappings.py:1-400]()

### Mapping Conditions

All mapping types support conditions that control when the mapping is applied:

```mermaid
graph LR
    Mapping["Slot Mapping"] --> LoopCheck{"active_loop<br/>matches?"}
    LoopCheck -->|Yes| IntentCheck{"intent in<br/>allowed list?"}
    LoopCheck -->|No| Skip["Skip Mapping"]
    IntentCheck -->|Yes| NotIntentCheck{"intent NOT in<br/>excluded list?"}
    IntentCheck -->|No| Skip
    NotIntentCheck -->|Yes| Apply["Apply Mapping"]
    NotIntentCheck -->|No| Skip
```

**Condition Keys** [rasa/shared/core/constants.py:40-45]():

- `active_loop`: Only apply when specified form is active (or any form if `null`)
- `intent`: List of intents for which this mapping applies
- `not_intent`: List of intents for which this mapping should NOT apply

Sources: [rasa/shared/core/slot_mappings.py:89-183](), [rasa/core/actions/action.py:1009-1062]()

---

## Form Configuration in Domain

Forms are defined in `domain.yml` under the `forms` key. Each form specifies its required slots, and slots define their mappings.

### Domain Structure

```yaml
slots:
  cuisine:
    type: text
    mappings:
    - type: from_entity
      entity: cuisine
      conditions:
      - active_loop: restaurant_form
  
  num_people:
    type: float
    mappings:
    - type: from_entity
      entity: number
      conditions:
      - active_loop: restaurant_form

forms:
  restaurant_form:
    required_slots:
    - cuisine
    - num_people

responses:
  utter_ask_cuisine:
  - text: "What cuisine would you like?"
  
  utter_ask_num_people:
  - text: "How many people?"
```

**Required Slots Retrieval** [rasa/core/actions/forms.py:62-68]():

```python
def required_slots(self, domain: Domain) -> List[Text]:
    """A list of required slots that the form has to fill."""
    return domain.required_slots_for_form(self.name())
```

The domain's `required_slots_for_form()` method [rasa/shared/core/domain.py:1267-1284]() retrieves the slot list from the form configuration.

Sources: [rasa/shared/core/domain.py:260-261](), [rasa/core/actions/forms.py:62-68](), [tests/core/actions/test_forms.py:42-74]()

---

## Slot Extraction Process

The slot extraction process is implemented by `ActionExtractSlots`, which is automatically run before form actions execute.

```mermaid
sequenceDiagram
    participant User
    participant Processor as MessageProcessor
    participant ExtractSlots as ActionExtractSlots
    participant FormAction
    participant Tracker
    participant Domain
    
    User->>Processor: UserUttered("I want Italian food")
    Processor->>ExtractSlots: run(tracker, domain)
    
    ExtractSlots->>Domain: get slot mappings
    Domain-->>ExtractSlots: List[SlotMapping]
    
    loop For each slot with mappings
        ExtractSlots->>ExtractSlots: Check mapping conditions
        alt Conditions met
            ExtractSlots->>ExtractSlots: Extract value from message
            ExtractSlots->>Tracker: SlotSet("cuisine", "italian")
        end
    end
    
    ExtractSlots-->>Processor: List[SlotSet events]
    Processor->>Tracker: update_with_events()
    
    Processor->>FormAction: run(tracker, domain)
    FormAction->>FormAction: Check required_slots()
    alt All slots filled
        FormAction->>Tracker: ActiveLoop(None)
    else More slots needed
        FormAction->>Tracker: SlotSet(requested_slot, "num_people")
        FormAction->>Tracker: BotUttered("How many people?")
    end
```

**Key Implementation Details:**

The `ActionExtractSlots.run()` method [rasa/core/actions/action.py:917-980]() performs:

1. **Unique Entity Mapping Detection** [rasa/core/actions/action.py:924-938](): Identifies entity mappings that uniquely set a slot
2. **Slot Extraction Loop** [rasa/core/actions/action.py:943-976](): Iterates through slots and applies applicable mappings
3. **Condition Checking** [rasa/core/actions/action.py:1009-1062](): Validates active_loop, intent, and not_intent conditions
4. **Value Extraction** [rasa/core/actions/action.py:1074-1127](): Extracts values using mapping type-specific logic

**Slot Value Sources** [rasa/core/actions/action.py:1074-1127]():

```python
def _value_from_mapping(
    self, mapping: SlotMapping, tracker: DialogueStateTracker
) -> Optional[Any]:
    """Extract slot value based on mapping type."""
    if mapping.get(MAPPING_TYPE) == str(SlotMappingType.FROM_ENTITY):
        return self._extract_value_from_entity(mapping, tracker)
    elif mapping.get(MAPPING_TYPE) == str(SlotMappingType.FROM_INTENT):
        return mapping.get("value")
    elif mapping.get(MAPPING_TYPE) == str(SlotMappingType.FROM_TEXT):
        return tracker.latest_message.text
    # ... etc
```

Sources: [rasa/core/actions/action.py:895-1168](), [rasa/core/processor.py:180-210](), [rasa/shared/core/slot_mappings.py:89-183]()

---

## Form Validation

Forms support custom validation logic to verify that extracted slot values are acceptable. Validation can be implemented via the action server.

### Validation Architecture

```mermaid
graph TB
    FormAction["FormAction.run()"]
    
    FormAction --> HasEndpoint{"action_endpoint<br/>configured?"}
    HasEndpoint -->|No| UseExtracted["Use extracted values"]
    HasEndpoint -->|Yes| CallValidation["RemoteAction.run()<br/>action: validate_{form}"]
    
    CallValidation --> ActionServer["Action Server<br/>POST /webhook"]
    ActionServer --> ValidationLogic["Custom Validation<br/>validate_{form}_{slot}()"]
    
    ValidationLogic --> ValidCheck{"Value valid?"}
    ValidCheck -->|Yes| ReturnValid["Return SlotSet(slot, value)"]
    ValidCheck -->|No| ReturnRejected["Return SlotSet(slot, None)<br/>+ BotUttered(error)"]
    
    ReturnValid --> UpdateTracker["Update Tracker"]
    ReturnRejected --> UpdateTracker
    UseExtracted --> UpdateTracker
    
    UpdateTracker --> CheckComplete{"All required<br/>slots filled?"}
    CheckComplete -->|Yes| Deactivate["ActiveLoop(None)"]
    CheckComplete -->|No| RequestNext["Request next slot"]
```

**Validation in FormAction** [rasa/core/actions/forms.py:293-316]():

The form attempts to instantiate a validation action:

```python
def _validation_action(self, domain: Domain) -> Optional[RemoteAction]:
    """Get validation action if action endpoint is configured."""
    validation_action_name = f"validate_{self._form_name}"
    
    if self.action_endpoint and validation_action_name in domain.action_names:
        return RemoteAction(validation_action_name, self.action_endpoint)
    
    return None
```

If a validation action exists, the form runs it and processes returned events [rasa/core/actions/forms.py:318-354]().

Sources: [rasa/core/actions/forms.py:293-354](), [tests/core/actions/test_forms.py:244-312]()

### Validation Events

The validation action returns events that modify the tracker:

| Event Type | Purpose |
|------------|---------|
| `SlotSet(slot, value)` | Accept and set the validated value |
| `SlotSet(slot, None)` | Reject the value, will re-request |
| `BotUttered` | Provide feedback to user about validation |
| `ActionExecutionRejected` | Abort form execution |

Sources: [rasa/shared/core/events.py](), [tests/core/actions/test_forms.py:244-312]()

---

## Form Interruption and Resumption

Forms can be interrupted when users say something unexpected (e.g., asking a question while filling a form). The system handles interruptions through the policy ensemble.

### Interruption Flow

```mermaid
sequenceDiagram
    participant User
    participant Processor as MessageProcessor
    participant Policies as PolicyEnsemble
    participant FormAction
    participant Tracker
    
    Note over Tracker: Active: restaurant_form<br/>Requested: num_people
    
    User->>Processor: "What's your phone number?"
    Processor->>Processor: Parse intent: ask_phone
    
    Processor->>Policies: predict_next_action()
    Policies->>Policies: Check RulePolicy for interruption
    Policies-->>Processor: action: utter_phone_number
    
    Processor->>Tracker: ActionExecuted(utter_phone_number)
    Processor->>Tracker: BotUttered("Our phone is 555-1234")
    
    Note over Tracker: Active: restaurant_form (still active)<br/>Requested: num_people (unchanged)
    
    Processor->>Policies: predict_next_action()
    Policies-->>Processor: action: restaurant_form
    
    Processor->>FormAction: run()
    FormAction->>FormAction: Check required_slots()
    FormAction->>FormAction: requested_slot still None
    FormAction->>Tracker: BotUttered("How many people?")
```

**Interruption Handling in FormAction:**

The form checks if `requested_slot` is already set when it runs [rasa/core/actions/forms.py:237-292]():

```python
async def run(self, output_channel, nlg, tracker, domain):
    # If form is not active, activate it
    if not self._is_active(tracker):
        events = [ActiveLoop(self._form_name)]
    else:
        events = []
    
    # Extract and validate slots
    # ...
    
    # Find next slot to request
    next_slot = self._find_next_slot_to_request(tracker, domain)
    
    if next_slot:
        # Request the slot
        events.append(SlotSet(REQUESTED_SLOT, next_slot))
        # Generate question
    else:
        # All slots filled, deactivate
        events.append(SlotSet(REQUESTED_SLOT, None))
        events.append(ActiveLoop(None))
```

If the form is still active but the user responded to an interruption, `requested_slot` will still point to the unfilled slot, so the form resumes by re-asking.

Sources: [rasa/core/actions/forms.py:237-354](), [rasa/shared/core/constants.py:31-34](), [tests/core/actions/test_forms.py:700-800]()

---

## Integration with Message Processor

Forms integrate with the core message processing loop through several touch points.

### Message Processing Flow with Forms

```mermaid
graph TB
    UserMsg["UserMessage"]
    
    UserMsg --> Processor["MessageProcessor.handle_message()"]
    Processor --> LogMsg["log_message()"]
    LogMsg --> ExtractSlots["run_action_extract_slots()"]
    
    ExtractSlots --> ActionExtractSlots["ActionExtractSlots.run()"]
    ActionExtractSlots --> CheckMappings["Check slot mappings<br/>for all slots"]
    CheckMappings --> ApplyMappings["Apply applicable mappings"]
    ApplyMappings --> SlotEvents["Generate SlotSet events"]
    SlotEvents --> UpdateTracker1["Update tracker"]
    
    UpdateTracker1 --> PredictLoop["_run_prediction_loop()"]
    
    PredictLoop --> Predict["predict_next_with_tracker_if_should()"]
    Predict --> Policies["PolicyEnsemble.probabilities_using_best_policy()"]
    
    Policies --> CheckActive{"Active form?"}
    CheckActive -->|Yes| FormPriority["RulePolicy returns<br/>form action"]
    CheckActive -->|No| OtherAction["Other policy prediction"]
    
    FormPriority --> RunAction["_run_action()"]
    OtherAction --> RunAction
    
    RunAction --> IsForm{"Action is<br/>FormAction?"}
    IsForm -->|Yes| FormRun["FormAction.run()"]
    IsForm -->|No| OtherRun["Other Action.run()"]
    
    FormRun --> Validate["Validate slots (if endpoint)"]
    Validate --> CheckAllFilled{"All required<br/>slots filled?"}
    CheckAllFilled -->|Yes| Deactivate["ActiveLoop(None)"]
    CheckAllFilled -->|No| RequestSlot["SlotSet(requested_slot)<br/>BotUttered(question)"]
    
    Deactivate --> UpdateTracker2["Update tracker"]
    RequestSlot --> UpdateTracker2
    OtherRun --> UpdateTracker2
    
    UpdateTracker2 --> NextIter{"More actions<br/>to predict?"}
    NextIter -->|Yes| Predict
    NextIter -->|No| SaveTracker["save_tracker()"]
```

**Key Integration Points:**

1. **Slot Extraction** [rasa/core/processor.py:180-210](): Called before prediction loop
2. **Form Action Retrieval** [rasa/core/actions/action.py:200-208](): `action_for_name_or_text()` instantiates `FormAction`
3. **Policy Prediction** [rasa/core/policies/policy.py](): `RulePolicy` typically predicts form actions
4. **Form Execution** [rasa/core/processor.py:790-850](): `_run_action()` executes form and processes events

Sources: [rasa/core/processor.py:152-178](), [rasa/core/processor.py:180-210](), [rasa/core/actions/action.py:200-208](), [rasa/core/actions/forms.py:237-354]()

---

## Form State Tracking

The dialogue tracker maintains form state through special slots and events.

### State Representation

```mermaid
graph LR
    subgraph "Tracker State"
        ActiveLoopSlot["active_loop<br/>(slot)"]
        RequestedSlotValue["requested_slot<br/>(slot)"]
        RegularSlots["Regular Slots<br/>(cuisine, num_people, etc.)"]
    end
    
    subgraph "Events"
        ActiveLoopEvent["ActiveLoop(form_name)<br/>or ActiveLoop(None)"]
        SlotSetEvent["SlotSet(requested_slot, name)"]
        SlotValueEvents["SlotSet(slot_name, value)"]
    end
    
    ActiveLoopEvent -->|Updates| ActiveLoopSlot
    SlotSetEvent -->|Updates| RequestedSlotValue
    SlotValueEvents -->|Updates| RegularSlots
    
    ActiveLoopSlot -->|Read by| FormLogic["Form Logic"]
    RequestedSlotValue -->|Read by| FormLogic
    RegularSlots -->|Read by| FormLogic
```

**State Slots** [rasa/shared/core/constants.py:46-52]():

| Slot Name | Type | Purpose |
|-----------|------|---------|
| `active_loop` | System | Name of currently active form, or `None` |
| `requested_slot` | System | Name of slot currently being requested by form |

**Key State Checks in FormAction** [rasa/core/actions/forms.py:180-235]():

```python
def _is_active(self, tracker: DialogueStateTracker) -> bool:
    """Check if form is currently active."""
    return tracker.active_loop_name == self._form_name

def _find_next_slot_to_request(self, tracker, domain):
    """Find the next required slot that hasn't been filled."""
    for slot in self.required_slots(domain):
        if tracker.get_slot(slot) is None:
            return slot
    return None
```

Sources: [rasa/shared/core/constants.py:46-52](), [rasa/shared/core/trackers.py:76-83](), [rasa/core/actions/forms.py:180-235]()

---

## Advanced Mapping Patterns

### Unique Entity Mappings

Forms optimize slot extraction by identifying "unique" entity mappings—entity/role/group combinations that can only fill one slot.

```mermaid
graph TB
    UserMsg["User: 'Book flight from NYC to LA'"]
    
    UserMsg --> Entities["Entities:<br/>city(NYC, role=from)<br/>city(LA, role=to)"]
    
    Entities --> FormExtract["FormAction._create_unique_entity_mappings()"]
    
    FormExtract --> Check1["departure_city mapping:<br/>from_entity(city, role=from)"]
    FormExtract --> Check2["arrival_city mapping:<br/>from_entity(city, role=to)"]
    FormExtract --> Check3["Both slots:<br/>from_entity(city)"]
    
    Check1 -->|Unique| Set1["Uniquely sets departure_city"]
    Check2 -->|Unique| Set2["Uniquely sets arrival_city"]
    Check3 -->|Not Unique| Set3["Can set either slot"]
    
    Set1 --> Optimize["Use unique mappings first<br/>Prevents ambiguous fills"]
    Set2 --> Optimize
```

**Implementation** [rasa/core/actions/forms.py:123-180]():

The `_create_unique_entity_mappings()` method identifies mappings that uniquely determine a slot by checking if the same entity configuration maps to multiple slots.

Sources: [rasa/core/actions/forms.py:123-180](), [tests/core/actions/test_forms.py:513-592]()

### Conditional Slot Filling

Slots can be conditionally filled based on which form is active and what intent was used:

```yaml
slots:
  outdoor_seating:
    type: bool
    mappings:
    - type: from_intent
      intent: affirm
      value: true
      conditions:
      - active_loop: restaurant_form
      - requested_slot: outdoor_seating
    - type: from_intent
      intent: deny  
      value: false
      conditions:
      - active_loop: restaurant_form
      - requested_slot: outdoor_seating
```

This configuration ensures `outdoor_seating` is only filled when the form is active AND currently requesting that specific slot, preventing unintended slot fills from generic affirmations.

Sources: [rasa/shared/core/slot_mappings.py:89-183](), [tests/core/actions/test_forms.py:430-512]()

---

## Error Handling and Edge Cases

### Form Rejection

Forms can be rejected during execution by raising `ActionExecutionRejection` or returning `ActionExecutionRejected` events.

```mermaid
graph TB
    FormRun["FormAction.run()"]
    
    FormRun --> Validate["Validate extracted slots"]
    Validate --> ServerCall["Call validate_{form} action"]
    
    ServerCall --> ServerError{"Action server<br/>error?"}
    ServerError -->|Yes| Rejection1["Raise ActionExecutionRejection"]
    
    ServerCall --> ValidResp["Validation response"]
    ValidResp --> CheckEvents{"Events contain<br/>ActionExecutionRejected?"}
    CheckEvents -->|Yes| Rejection2["Form execution stops"]
    
    Rejection1 --> Cleanup["Deactivate form<br/>ActiveLoop(None)"]
    Rejection2 --> Cleanup
```

**Rejection Scenarios:**

1. **Action Server Failure** [rasa/core/actions/forms.py:318-340](): If validation action fails
2. **Explicit Rejection** [rasa/core/actions/forms.py:341-354](): If validation returns `ActionExecutionRejected` event
3. **Missing Required Slots** [rasa/shared/core/domain.py:1267-1284](): If `required_slots` is empty or invalid

Sources: [rasa/core/actions/forms.py:318-354](), [rasa/core/actions/action.py:27-30](), [tests/core/actions/test_forms.py:313-380]()

### List Slot Accumulation

When a slot's type is `ListSlot`, the form can accumulate multiple values across turns:

```yaml
slots:
  toppings:
    type: list
    mappings:
    - type: from_entity
      entity: topping
```

**Behavior** [rasa/core/actions/action.py:1128-1153]():

- First extraction: `SlotSet("toppings", ["pepperoni"])`
- Second extraction: `SlotSet("toppings", ["pepperoni", "mushrooms"])` (appended)
- For non-list slots, new values overwrite

Sources: [rasa/core/actions/action.py:1128-1153](), [rasa/shared/core/slots.py:300-350]()

---

## Implementation Reference

### Class Hierarchy

```mermaid
graph TB
    Action["Action<br/>(abstract base)"]
    
    Action --> LoopAction["LoopAction<br/>(loop control)"]
    Action --> DefaultActions["ActionListen, etc."]
    Action --> RemoteAction["RemoteAction<br/>(custom actions)"]
    Action --> ActionExtractSlots["ActionExtractSlots<br/>(slot extraction)"]
    
    LoopAction --> FormAction["FormAction<br/>(form logic)"]
    
    FormAction -.->|instantiates| RemoteAction
    FormAction -.->|calls| ActionExtractSlots
```

**Key Methods:**

| Class | Method | Location | Purpose |
|-------|--------|----------|---------|
| `FormAction` | `name()` | [rasa/core/actions/forms.py:58-60]() | Returns form name |
| `FormAction` | `required_slots()` | [rasa/core/actions/forms.py:62-68]() | Gets list of required slots |
| `FormAction` | `run()` | [rasa/core/actions/forms.py:237-354]() | Main execution logic |
| `FormAction` | `_validation_action()` | [rasa/core/actions/forms.py:293-316]() | Gets validation action if configured |
| `ActionExtractSlots` | `run()` | [rasa/core/actions/action.py:917-980]() | Extracts all applicable slots |
| `ActionExtractSlots` | `_value_from_mapping()` | [rasa/core/actions/action.py:1074-1127]() | Extracts value for specific mapping |

Sources: [rasa/core/actions/forms.py:39-354](), [rasa/core/actions/action.py:895-1168](), [rasa/core/actions/loops.py]()

### Event Types

Forms generate and consume specific event types:

```mermaid
graph LR
    subgraph "Form Events"
        ActiveLoop["ActiveLoop(name)"]
        SlotSetReq["SlotSet(requested_slot)"]
        SlotSetVal["SlotSet(slot_name, value)"]
        BotUtt["BotUttered(question)"]
        Rejected["ActionExecutionRejected"]
    end
    
    subgraph "Effects"
        StateChange["Update active_loop slot"]
        RequestChange["Update requested_slot"]
        ValueChange["Update slot values"]
        UserResponse["Display to user"]
        Abort["Stop form execution"]
    end
    
    ActiveLoop --> StateChange
    SlotSetReq --> RequestChange
    SlotSetVal --> ValueChange
    BotUtt --> UserResponse
    Rejected --> Abort
```

Sources: [rasa/shared/core/events.py](), [rasa/core/actions/forms.py:237-354]()

---

## Testing and Validation

### Form Test Patterns

Test cases for forms typically verify:

1. **Activation**: Form becomes active and requests first slot
2. **Slot Filling**: Slots are extracted from user messages correctly
3. **Validation**: Custom validation logic accepts/rejects values
4. **Completion**: Form deactivates when all slots are filled
5. **Interruption**: Form resumes after handling interruptions

**Example Test Structure** [tests/core/actions/test_forms.py:42-74]():

```python
async def test_activate():
    tracker = DialogueStateTracker.from_events(sender_id="test", evts=[])
    form = FormAction(form_name="my_form", action_endpoint=None)
    
    events = await form.run(output_channel, nlg, tracker, domain)
    
    # Verify activation
    assert any(isinstance(e, ActiveLoop) for e in events)
    # Verify first slot requested
    assert any(isinstance(e, SlotSet) and e.key == REQUESTED_SLOT for e in events)
```

Sources: [tests/core/actions/test_forms.py:42-800](), [tests/core/test_processor.py:98-160]()

---

## Performance Considerations

### Optimization Strategies

1. **Unique Entity Mappings** [rasa/core/actions/forms.py:123-180](): Pre-computed set reduces slot extraction overhead
2. **Mapping Conditions**: Early filtering of inapplicable mappings via `active_loop` checks
3. **Slot Caching**: Tracker caches slot values to avoid repeated lookups

### Memory Management

Forms maintain minimal state:
- `_unique_entity_mappings`: Set of unique mapping signatures (computed once)
- `_have_unique_entity_mappings_been_initialized`: Boolean flag

All other state is stored in the `DialogueStateTracker`, which is persisted to the `TrackerStore`.

Sources: [rasa/core/actions/forms.py:39-68](), [rasa/shared/core/trackers.py:110-800]()

---

# Page: NLU Components

# NLU Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.typo-ci.yml](.typo-ci.yml)
- [docs/docs/command-line-interface.mdx](docs/docs/command-line-interface.mdx)
- [docs/docs/components.mdx](docs/docs/components.mdx)
- [docs/docs/default-actions.mdx](docs/docs/default-actions.mdx)
- [docs/docs/domain.mdx](docs/docs/domain.mdx)
- [docs/docs/forms.mdx](docs/docs/forms.mdx)
- [docs/docs/generating-nlu-data.mdx](docs/docs/generating-nlu-data.mdx)
- [docs/docs/introduction.mdx](docs/docs/introduction.mdx)
- [docs/docs/migration-guide.mdx](docs/docs/migration-guide.mdx)
- [docs/docs/nlu-training-data.mdx](docs/docs/nlu-training-data.mdx)
- [docs/docs/policies.mdx](docs/docs/policies.mdx)
- [docs/docs/rasa-pro.mdx](docs/docs/rasa-pro.mdx)
- [docs/docs/training-data-format.mdx](docs/docs/training-data-format.mdx)
- [docs/sidebars.js](docs/sidebars.js)
- [rasa/core/policies/ted_policy.py](rasa/core/policies/ted_policy.py)
- [rasa/nlu/classifiers/diet_classifier.py](rasa/nlu/classifiers/diet_classifier.py)
- [rasa/nlu/classifiers/mitie_intent_classifier.py](rasa/nlu/classifiers/mitie_intent_classifier.py)
- [rasa/nlu/classifiers/sklearn_intent_classifier.py](rasa/nlu/classifiers/sklearn_intent_classifier.py)
- [rasa/nlu/extractors/crf_entity_extractor.py](rasa/nlu/extractors/crf_entity_extractor.py)
- [rasa/nlu/extractors/entity_synonyms.py](rasa/nlu/extractors/entity_synonyms.py)
- [rasa/nlu/extractors/mitie_entity_extractor.py](rasa/nlu/extractors/mitie_entity_extractor.py)
- [rasa/nlu/extractors/spacy_entity_extractor.py](rasa/nlu/extractors/spacy_entity_extractor.py)
- [rasa/nlu/selectors/response_selector.py](rasa/nlu/selectors/response_selector.py)
- [rasa/utils/tensorflow/constants.py](rasa/utils/tensorflow/constants.py)
- [rasa/utils/tensorflow/crf.py](rasa/utils/tensorflow/crf.py)
- [rasa/utils/tensorflow/data_generator.py](rasa/utils/tensorflow/data_generator.py)
- [rasa/utils/tensorflow/layers.py](rasa/utils/tensorflow/layers.py)
- [rasa/utils/tensorflow/model_data.py](rasa/utils/tensorflow/model_data.py)
- [rasa/utils/tensorflow/model_data_utils.py](rasa/utils/tensorflow/model_data_utils.py)
- [rasa/utils/tensorflow/models.py](rasa/utils/tensorflow/models.py)
- [rasa/utils/tensorflow/rasa_layers.py](rasa/utils/tensorflow/rasa_layers.py)
- [rasa/utils/tensorflow/transformer.py](rasa/utils/tensorflow/transformer.py)
- [rasa/utils/train_utils.py](rasa/utils/train_utils.py)
- [tests/nlu/classifiers/test_diet_classifier.py](tests/nlu/classifiers/test_diet_classifier.py)
- [tests/nlu/classifiers/test_sklearn_classifier.py](tests/nlu/classifiers/test_sklearn_classifier.py)
- [tests/nlu/extractors/test_crf_entity_extractor.py](tests/nlu/extractors/test_crf_entity_extractor.py)
- [tests/nlu/extractors/test_entity_synonyms.py](tests/nlu/extractors/test_entity_synonyms.py)
- [tests/nlu/selectors/test_selectors.py](tests/nlu/selectors/test_selectors.py)
- [tests/utils/tensorflow/test_rasa_layers.py](tests/utils/tensorflow/test_rasa_layers.py)
- [tests/utils/test_train_utils.py](tests/utils/test_train_utils.py)

</details>



## Purpose and Scope

This document describes the Natural Language Understanding (NLU) pipeline architecture in Rasa, including the types of components, their roles, lifecycle, and how they process user messages to extract intents, entities, and features. For information about how NLU components are integrated into the overall training pipeline, see [Training Pipeline](#5.1). For details on dialogue policies that use NLU outputs, see [Dialogue Policies](#4).

## Pipeline Architecture Overview

The NLU pipeline processes user messages through a sequence of components that progressively transform raw text into structured predictions. Each component performs a specific function (tokenization, featurization, classification, extraction) and passes its output to downstream components.

```mermaid
graph TD
    UserMessage["User Message<br/>(raw text)"]
    
    subgraph "Language Models"
        SpacyNLP["SpacyNLP<br/>spacy.load()"]
        MitieNLP["MitieNLP<br/>MITIE model"]
    end
    
    subgraph "Tokenization"
        WhitespaceTokenizer["WhitespaceTokenizer"]
        SpacyTokenizer["SpacyTokenizer"]
        JiebaTokenizer["JiebaTokenizer"]
    end
    
    subgraph "Featurization"
        SparseFeaturizers["Sparse Featurizers<br/>CountVectorsFeaturizer<br/>RegexFeaturizer<br/>LexicalSyntacticFeaturizer"]
        DenseFeaturizers["Dense Featurizers<br/>SpacyFeaturizer<br/>LanguageModelFeaturizer"]
    end
    
    subgraph "Intent Classification"
        DIETClassifier["DIETClassifier<br/>Multi-task transformer"]
        SklearnClassifier["SklearnIntentClassifier<br/>sklearn.svm.SVC"]
    end
    
    subgraph "Entity Extraction"
        DIETEntities["DIETClassifier<br/>(entity task)"]
        CRFExtractor["CRFEntityExtractor<br/>sklearn_crfsuite.CRF"]
        RegexExtractor["RegexEntityExtractor<br/>pattern matching"]
    end
    
    subgraph "Response Selection"
        ResponseSelector["ResponseSelector<br/>(retrieval intents)"]
    end
    
    subgraph "Post-Processing"
        EntitySynonyms["EntitySynonymMapper<br/>normalize values"]
    end
    
    UserMessage --> SpacyNLP
    UserMessage --> MitieNLP
    UserMessage --> WhitespaceTokenizer
    
    SpacyNLP --> SpacyTokenizer
    WhitespaceTokenizer --> SparseFeaturizers
    SpacyTokenizer --> DenseFeaturizers
    JiebaTokenizer --> SparseFeaturizers
    
    SparseFeaturizers --> DIETClassifier
    DenseFeaturizers --> DIETClassifier
    SparseFeaturizers --> DIETEntities
    DenseFeaturizers --> DIETEntities
    
    SparseFeaturizers --> CRFExtractor
    DenseFeaturizers --> CRFExtractor
    
    DIETClassifier --> IntentOutput["Intent + Confidence"]
    DIETEntities --> EntityOutput["Entities (BILOU tags)"]
    CRFExtractor --> EntityOutput
    RegexExtractor --> EntityOutput
    
    SparseFeaturizers --> ResponseSelector
    DenseFeaturizers --> ResponseSelector
    ResponseSelector --> ResponseOutput["Response Prediction"]
    
    EntityOutput --> EntitySynonyms
    EntitySynonyms --> FinalEntities["Normalized Entities"]
    
    IntentOutput --> MessageObject["Message Object<br/>with predictions"]
    FinalEntities --> MessageObject
    ResponseOutput --> MessageObject
```

**Sources:** [rasa/nlu/classifiers/diet_classifier.py:1-145](), [docs/docs/components.mdx:1-50](), [rasa/nlu/selectors/response_selector.py:110-131](), [rasa/nlu/extractors/crf_entity_extractor.py:111-148]()

## Component Types and Hierarchy

All NLU components implement the `GraphComponent` interface introduced in Rasa 3.0. Components are registered with the `DefaultV1Recipe` using decorators that specify their type and trainability.

```mermaid
graph TB
    GraphComponent["GraphComponent<br/>(engine/graph.py)"]
    
    GraphComponent --> ModelLoader["Model Loaders<br/>ComponentType.MODEL_LOADER"]
    GraphComponent --> Tokenizer["Tokenizers<br/>ComponentType.MESSAGE_TOKENIZER"]
    GraphComponent --> Featurizer["Featurizers<br/>ComponentType.MESSAGE_FEATURIZER"]
    GraphComponent --> IntentClassifier["Intent Classifiers<br/>ComponentType.INTENT_CLASSIFIER"]
    GraphComponent --> EntityExtractor["Entity Extractors<br/>ComponentType.ENTITY_EXTRACTOR"]
    
    ModelLoader --> SpacyNLP["SpacyNLP"]
    ModelLoader --> MitieNLP["MitieNLP"]
    
    Tokenizer --> WhitespaceTokenizer["WhitespaceTokenizer"]
    Tokenizer --> SpacyTokenizer["SpacyTokenizer"]
    Tokenizer --> JiebaTokenizer["JiebaTokenizer"]
    Tokenizer --> MitieTokenizer["MitieTokenizer"]
    
    Featurizer --> SparseFeaturizer["SparseFeaturizer"]
    Featurizer --> DenseFeaturizer["DenseFeaturizer"]
    
    SparseFeaturizer --> CountVectors["CountVectorsFeaturizer"]
    SparseFeaturizer --> RegexFeaturizer["RegexFeaturizer"]
    SparseFeaturizer --> LexicalSyntactic["LexicalSyntacticFeaturizer"]
    
    DenseFeaturizer --> SpacyFeaturizer["SpacyFeaturizer"]
    DenseFeaturizer --> MitieFeaturizer["MitieFeaturizer"]
    DenseFeaturizer --> LanguageModelFeat["LanguageModelFeaturizer"]
    
    IntentClassifier --> DIET_Intent["DIETClassifier<br/>(intent task)"]
    IntentClassifier --> Sklearn["SklearnIntentClassifier"]
    IntentClassifier --> ResponseSel["ResponseSelector"]
    
    EntityExtractor --> EntityExtractorMixin["EntityExtractorMixin"]
    
    EntityExtractorMixin --> DIET_Entity["DIETClassifier<br/>(entity task)"]
    EntityExtractorMixin --> CRF["CRFEntityExtractor"]
    EntityExtractorMixin --> Regex["RegexEntityExtractor"]
    EntityExtractorMixin --> SpacyExtractor["SpacyEntityExtractor"]
    EntityExtractorMixin --> DucklingExtractor["DucklingHTTPExtractor"]
```

**Sources:** [rasa/nlu/classifiers/diet_classifier.py:126-133](), [docs/docs/migration-guide.mdx:164-227](), [rasa/engine/graph.py](), [rasa/nlu/extractors/extractor.py]()

### Component Registration

Components register themselves using the `@DefaultV1Recipe.register` decorator:

```python
@DefaultV1Recipe.register(
    [
        DefaultV1Recipe.ComponentType.INTENT_CLASSIFIER,
        DefaultV1Recipe.ComponentType.ENTITY_EXTRACTOR,
    ],
    is_trainable=True,
)
class DIETClassifier(GraphComponent, IntentClassifier, EntityExtractorMixin):
    ...
```

| Component Type | Purpose | Examples |
|----------------|---------|----------|
| `MODEL_LOADER` | Load pre-trained models (SpaCy, MITIE) | `SpacyNLP`, `MitieNLP` |
| `MESSAGE_TOKENIZER` | Split text into tokens | `WhitespaceTokenizer`, `SpacyTokenizer` |
| `MESSAGE_FEATURIZER` | Convert tokens to numerical features | `CountVectorsFeaturizer`, `SpacyFeaturizer` |
| `INTENT_CLASSIFIER` | Predict user intent | `DIETClassifier`, `SklearnIntentClassifier` |
| `ENTITY_EXTRACTOR` | Extract entities from text | `DIETClassifier`, `CRFEntityExtractor` |

**Sources:** [rasa/nlu/classifiers/diet_classifier.py:126-133](), [docs/docs/migration-guide.mdx:574-615]()

## Component Lifecycle

### 1. Creation and Configuration

Components are instantiated via the `create` class method during training:

```mermaid
sequenceDiagram
    participant Config as config.yml
    participant Recipe as DefaultV1Recipe
    participant Factory as Component Factory
    participant Component as DIETClassifier
    participant Storage as ModelStorage
    
    Config->>Recipe: pipeline configuration
    Recipe->>Factory: create component graph
    Factory->>Component: create(config, model_storage, resource, execution_context)
    Component->>Component: __init__(config, ...)
    Component->>Component: _check_config_parameters()
    Component->>Component: get_default_config()
    Component-->>Factory: component instance
```

Each component has a `get_default_config()` method that returns default configuration parameters:

```python
@staticmethod
def get_default_config() -> Dict[Text, Any]:
    return {
        EPOCHS: 300,
        TRANSFORMER_SIZE: DEFAULT_TRANSFORMER_SIZE,
        NUM_TRANSFORMER_LAYERS: 2,
        HIDDEN_LAYERS_SIZES: {TEXT: [], LABEL: []},
        EMBEDDING_DIMENSION: 20,
        # ... more parameters
    }
```

**Sources:** [rasa/nlu/classifiers/diet_classifier.py:152-296](), [docs/docs/migration-guide.mdx:230-283]()

### 2. Training Phase

During training, components follow this sequence:

```mermaid
sequenceDiagram
    participant TD as TrainingData
    participant Comp as Component
    participant Model as RasaModel/CRF
    participant Storage as ModelStorage
    
    TD->>Comp: train(training_data)
    Comp->>Comp: preprocess_train_data()
    Note over Comp: Extract features,<br/>create model data
    Comp->>Model: instantiate model
    Comp->>Model: fit/compile/train
    Model-->>Comp: trained model
    Comp->>Comp: persist()
    Comp->>Storage: write_to(resource)
    Note over Storage: Save model weights,<br/>metadata, config
    Comp-->>TD: resource (handle)
```

Key methods in the training lifecycle:

| Method | Purpose | Called By |
|--------|---------|-----------|
| `train()` | Main training entry point | Training pipeline |
| `process_training_data()` | Augment training data (tokenizers, featurizers) | Training pipeline |
| `preprocess_train_data()` | Prepare data for model | `train()` |
| `persist()` | Save trained model | `train()` |

**Sources:** [rasa/nlu/classifiers/diet_classifier.py:879-927](), [docs/docs/migration-guide.mdx:284-348]()

### 3. Loading and Inference

Trained components are loaded for inference:

```mermaid
sequenceDiagram
    participant Storage as ModelStorage
    participant Loader as Component.load()
    participant Comp as Component Instance
    participant Msgs as List[Message]
    
    Loader->>Storage: read_from(resource)
    Storage-->>Loader: model files
    Loader->>Comp: __init__(config, model=loaded_model)
    Comp->>Comp: load model weights
    
    Msgs->>Comp: process(messages)
    loop For each message
        Comp->>Comp: extract features
        Comp->>Comp: run inference
        Comp->>Msgs: set intent/entities on message
    end
    Comp-->>Msgs: processed messages
```

The `process()` method handles a list of messages (batch processing):

```python
def process(self, messages: List[Message]) -> List[Message]:
    for message in messages:
        self.predict(message)
    return messages
```

**Sources:** [rasa/nlu/classifiers/diet_classifier.py:1287-1397](), [docs/docs/migration-guide.mdx:351-432]()

## Language Models

Language model components load pre-trained models that provide word vectors and linguistic features.

### SpacyNLP

Loads SpaCy language models using `spacy.load(model_name)`. Provides:
- Word vectors
- Part-of-speech tags
- Dependency parse trees
- Named entity recognition

Configuration:
```yaml
pipeline:
  - name: "SpacyNLP"
    model: "en_core_web_md"
    case_sensitive: False
```

**Sources:** [docs/docs/components.mdx:79-128]()

### MitieNLP

Loads MITIE total word feature extractor models. Provides:
- Word embeddings trained on large corpora
- Language-specific tokenization

Configuration:
```yaml
pipeline:
  - name: "MitieNLP"
    model: "data/total_word_feature_extractor.dat"
```

**Sources:** [docs/docs/components.mdx:17-76]()

## Tokenizers

Tokenizers split text into tokens, which are the basic units for featurization and classification.

### Token Structure

Tokenizers create `Token` objects with:
- `text`: token text
- `start`: character offset in original message
- `end`: end offset
- `data`: additional metadata (POS tags, subword count, patterns)

### WhitespaceTokenizer

Splits on whitespace with configurable patterns. Key features:
- Removes non-alphanumeric characters at word boundaries
- Preserves certain punctuation between numbers (e.g., "10,000.1")
- Configurable via `token_pattern` regex

**Sources:** [docs/docs/components.mdx:145-204](), [rasa/nlu/tokenizers/whitespace_tokenizer.py]()

### Intent Tokenization

All tokenizers support intent tokenization for multi-label or hierarchical intents:

```yaml
pipeline:
  - name: "WhitespaceTokenizer"
    intent_tokenization_flag: True
    intent_split_symbol: "_"
```

This splits intent `"order_food"` into tokens `["order", "food"]`.

**Sources:** [docs/docs/components.mdx:134-143]()

## Featurizers

Featurizers convert tokens into numerical feature vectors. There are two categories:

### Sparse Featurizers

Create sparse feature vectors (mostly zeros) using bag-of-words or regex patterns:

| Featurizer | Method | Features |
|------------|--------|----------|
| `CountVectorsFeaturizer` | Character/word n-grams with TF-IDF | Configurable vocab, OOV handling |
| `RegexFeaturizer` | Pattern matching | Binary features for regex matches |
| `LexicalSyntacticFeaturizer` | Surface features | Prefix, suffix, digit, uppercase flags |

### Dense Featurizers

Create dense feature vectors (all values meaningful) using pre-trained embeddings:

| Featurizer | Method | Features |
|------------|--------|----------|
| `SpacyFeaturizer` | SpaCy word vectors | 300-dim vectors from spaCy models |
| `MitieFeaturizer` | MITIE embeddings | Dimension based on MITIE model |
| `LanguageModelFeaturizer` | Transformers | BERT, RoBERTa, etc. via HuggingFace |

### Sequence vs Sentence Features

Featurizers produce two types of features:

```mermaid
graph LR
    Message["Message: 'book a flight'"]
    
    Message --> SeqFeat["Sequence Features<br/>(tokens x dimensions)"]
    Message --> SentFeat["Sentence Features<br/>(1 x dimensions)"]
    
    SeqFeat --> SeqMatrix["Matrix:<br/>[book] → [0.2, -0.1, ...]<br/>[a] → [0.1, 0.3, ...]<br/>[flight] → [-0.3, 0.5, ...]"]
    
    SentFeat --> SentVector["Vector:<br/>[0.15, 0.22, -0.08, ...]<br/>(averaged or pooled)"]
    
    SeqMatrix --> EntityModel["Entity Extraction<br/>(needs token-level)"]
    SentVector --> IntentModel["Intent Classification<br/>(sentence-level)"]
    SeqMatrix --> IntentModel
```

- **Sequence features**: Matrix of shape `(num_tokens, feature_dim)` for entity extraction
- **Sentence features**: Vector of shape `(1, feature_dim)` for intent classification

**Sources:** [docs/docs/components.mdx:339-356](), [rasa/nlu/classifiers/diet_classifier.py:511-567]()

## Intent Classification

### DIETClassifier

**Dual Intent and Entity Transformer** is the primary multi-task architecture combining intent classification and entity extraction.

#### Architecture

```mermaid
graph TB
    Input["Input Features<br/>(sparse + dense)"]
    
    subgraph "Feature Processing"
        SparseToDense["DenseForSparse<br/>layers.py:DenseForSparse"]
        Dropout["SparseDropout / DenseDropout"]
        Concat["Concatenate Features<br/>concat_dimension"]
    end
    
    subgraph "Transformer Encoder"
        PreEmbed["Pre-Transformer Embedding<br/>hidden_layers_sizes"]
        Transformer["TransformerEncoder<br/>num_transformer_layers<br/>transformer_size<br/>num_heads"]
        CLSToken["CLS Token Embedding"]
    end
    
    subgraph "Intent Task"
        IntentEmbed["Intent Embedding Layer<br/>embedding_dimension"]
        LabelEmbed["Label Embeddings<br/>(all intent labels)"]
        DotProduct["Dot-Product Similarity<br/>softmax/cosine"]
        IntentOut["Intent Prediction<br/>+ Confidence"]
    end
    
    subgraph "Entity Task"
        EntityTransform["Entity Dense Layer"]
        CRFLayer["CRF Tagging Layer<br/>bilou_utils.py"]
        EntityOut["Entity Sequence<br/>(BILOU tags)"]
    end
    
    Input --> SparseToDense
    SparseToDense --> Dropout
    Dropout --> Concat
    Concat --> PreEmbed
    
    PreEmbed --> Transformer
    Transformer --> CLSToken
    Transformer --> EntityTransform
    
    CLSToken --> IntentEmbed
    IntentEmbed --> DotProduct
    LabelEmbed --> DotProduct
    DotProduct --> IntentOut
    
    EntityTransform --> CRFLayer
    CRFLayer --> EntityOut
```

#### Configuration Parameters

Key configuration parameters for DIETClassifier:

```yaml
pipeline:
  - name: DIETClassifier
    # Architecture
    epochs: 300
    transformer_size: 256
    num_transformer_layers: 2
    num_heads: 4
    embedding_dimension: 20
    
    # Tasks
    intent_classification: true
    entity_recognition: true
    
    # Loss and similarity
    loss_type: "cross_entropy"
    similarity_type: "auto"  # inner for cross_entropy
    constrain_similarities: true
    
    # Regularization
    drop_rate: 0.2
    connection_density: 0.2
    regularization_constant: 0.002
    
    # Entity tagging
    BILOU_flag: true
    split_entities_by_comma: true
```

**Sources:** [rasa/nlu/classifiers/diet_classifier.py:133-296](), [docs/docs/components.mdx:1000-1200]()

#### Multi-Task Training

DIETClassifier simultaneously trains on intent and entity tasks:

1. **Intent Loss**: Cross-entropy or margin loss between CLS embedding and label embeddings
2. **Entity Loss**: CRF loss for entity tag sequences
3. **Masked Language Modeling** (optional): Predict masked tokens

Loss components:
```
total_loss = intent_loss + entity_loss + (optional) mlm_loss + regularization
```

**Sources:** [rasa/nlu/classifiers/diet_classifier.py:879-960](), [rasa/utils/tensorflow/models.py:111-193]()

### SklearnIntentClassifier

Alternative classifier using scikit-learn's SVM:

- Uses only dense sentence features
- Faster training for smaller datasets
- No entity extraction capability
- Underlying model: `sklearn.svm.SVC` with linear kernel

Configuration:
```yaml
pipeline:
  - name: SklearnIntentClassifier
    C: 1.0
    kernel: "linear"
    max_cross_validation_folds: 5
```

**Sources:** [rasa/nlu/classifiers/sklearn_intent_classifier.py:31-150]()

## Entity Extraction

### DIETClassifier Entity Extraction

DIETClassifier uses a **Conditional Random Field (CRF)** layer on top of transformer outputs for entity sequence labeling.

#### BILOU Tagging Scheme

When `BILOU_flag: true`, entities are tagged with:
- **B**-entity: Beginning of entity
- **I**-entity: Inside entity
- **L**-entity: Last token of entity
- **O**: Outside entity
- **U**-entity: Unit-length entity (single token)

Example: "book a flight to Berlin"
```
book  → O
a     → O
flight → O
to    → O
Berlin → U-location
```

Multi-token entity: "New York"
```
New  → B-location
York → L-location
```

**Sources:** [rasa/nlu/classifiers/diet_classifier.py:437-463](), [rasa/nlu/utils/bilou_utils.py]()

#### Entity Tag Specifications

DIETClassifier supports three entity tag types:

```python
POSSIBLE_TAGS = [
    ENTITY_ATTRIBUTE_TYPE,    # entity type (e.g., "location")
    ENTITY_ATTRIBUTE_ROLE,    # role (e.g., "destination")
    ENTITY_ATTRIBUTE_GROUP,   # group (e.g., "1", "2")
]
```

Each type has its own tag vocabulary and CRF layer:

```mermaid
graph LR
    TransformerOut["Transformer Output<br/>(token embeddings)"]
    
    TransformerOut --> CRF_Type["CRF Layer (type)<br/>tags: O, B-location, I-location, ..."]
    TransformerOut --> CRF_Role["CRF Layer (role)<br/>tags: O, B-destination, L-destination, ..."]
    TransformerOut --> CRF_Group["CRF Layer (group)<br/>tags: O, B-1, I-1, L-1, ..."]
    
    CRF_Type --> EntityOut["Entity Output:<br/>{<br/>  'entity': 'location',<br/>  'role': 'destination',<br/>  'group': '1'<br/>}"]
    CRF_Role --> EntityOut
    CRF_Group --> EntityOut
```

**Sources:** [rasa/nlu/classifiers/diet_classifier.py:121-122](), [rasa/nlu/classifiers/diet_classifier.py:437-490]()

### CRFEntityExtractor

Standalone CRF-based entity extractor using `sklearn_crfsuite.CRF`.

#### Feature Extraction

CRFEntityExtractor uses handcrafted features:

```python
function_dict = {
    "low": lambda token: token.text.lower(),
    "title": lambda token: token.text.istitle(),
    "prefix5": lambda token: token.text[:5],
    "suffix3": lambda token: token.text[-3:],
    "upper": lambda token: token.text.isupper(),
    "digit": lambda token: token.text.isdigit(),
    "pos": lambda token: token.pos_tag,
    "pattern": lambda token: token.pattern,
    "text_dense_features": lambda token: token.dense_features,
}
```

Configuration specifies features for `[before, current, after]` tokens:

```yaml
pipeline:
  - name: CRFEntityExtractor
    features:
      # Features for token before current
      - ["low", "title", "upper"]
      # Features for current token
      - ["low", "bias", "prefix5", "suffix3", "upper", "digit", "pattern"]
      # Features for token after current
      - ["low", "title", "upper"]
    max_iterations: 50
    L1_c: 0.1
    L2_c: 0.1
```

**Sources:** [rasa/nlu/extractors/crf_entity_extractor.py:114-200](), [docs/docs/components.mdx:1400-1500]()

### RegexEntityExtractor

Pattern-based extraction using regular expressions defined in training data:

```yaml
nlu:
- regex: account_number
  examples: |
    - \d{10,12}
- regex: zipcode
  examples: |
    - \d{5}
```

During inference, matches entire regex pattern and extracts as entity.

**Sources:** [rasa/nlu/extractors/regex_entity_extractor.py](), [docs/docs/components.mdx:1550-1600]()

### EntitySynonymMapper

Post-processes entity values to normalize synonyms:

```yaml
nlu:
- synonym: credit
  examples: |
    - credit card
    - credit account
```

Extracted entity value "credit card" → normalized to "credit"

**Sources:** [rasa/nlu/extractors/entity_synonyms.py:1-100](), [docs/docs/components.mdx:1650-1700]()

## Response Selection

### ResponseSelector

Handles **retrieval intents** (FAQs, chitchat) by selecting appropriate responses from training data.

```mermaid
graph TB
    UserInput["User: 'What's your name?'"]
    
    subgraph "ResponseSelector Architecture"
        Encoder["Text Encoder<br/>(similar to DIET)"]
        UserEmbed["User Text Embedding"]
        
        ResponseBank["Response Bank<br/>utter_ask_name: 'I am Rasa'<br/>utter_faq_hours: 'We are open 9-5'<br/>..."]
        
        ResponseEmbed["Response Embeddings<br/>(one per response)"]
        
        Similarity["Dot-Product Similarity"]
        TopK["Top-k Selection<br/>ranking_length"]
    end
    
    UserInput --> Encoder
    Encoder --> UserEmbed
    
    ResponseBank --> ResponseEmbed
    
    UserEmbed --> Similarity
    ResponseEmbed --> Similarity
    
    Similarity --> TopK
    TopK --> Output["Prediction:<br/>{<br/>  'response': 'utter_ask_name',<br/>  'confidence': 0.95,<br/>  'ranking': [...]<br/>}"]
```

#### Training Data Format

Response training data uses `intent/response_key` pairs:

```yaml
nlu:
- intent: faq/ask_name
  examples: |
    - What's your name?
    - Who are you?

responses:
  utter_faq/ask_name:
    - text: "I am Rasa, an AI assistant."
```

#### Configuration

```yaml
pipeline:
  - name: ResponseSelector
    # Scope: train on all retrieval intents or specific one
    retrieval_intent: null  # or "faq" to train only on faq/* intents
    
    # Architecture (similar to DIET)
    epochs: 300
    transformer_size: 256
    num_transformer_layers: 0  # default: use only dense layers
    hidden_layers_sizes:
      text: [256, 128]
      label: [256, 128]
    
    # Use actual response text as label instead of action name
    use_text_as_label: false
```

#### Multiple Response Selectors

You can train separate selectors for different retrieval intent groups:

```yaml
pipeline:
  - name: ResponseSelector
    retrieval_intent: faq
  - name: ResponseSelector
    retrieval_intent: chitchat
```

**Sources:** [rasa/nlu/selectors/response_selector.py:110-427](), [docs/docs/components.mdx:1800-1950]()

## Data Flow Through Pipeline

### Message Processing Flow

```mermaid
sequenceDiagram
    participant Msg as Message Object
    participant WS as WhitespaceTokenizer
    participant CV as CountVectorsFeaturizer
    participant SF as SpacyFeaturizer
    participant DIET as DIETClassifier
    participant CRF as CRFEntityExtractor
    participant RS as ResponseSelector
    participant Syn as EntitySynonymMapper
    
    Note over Msg: text: "Book a flight to NYC"
    
    Msg->>WS: process_training_data(training_data)
    WS->>Msg: set tokens: ["Book", "a", "flight", "to", "NYC"]
    
    Msg->>CV: process_training_data(training_data)
    CV->>CV: fit vocabulary
    CV->>Msg: set sparse features<br/>(sequence + sentence)
    
    Msg->>SF: process_training_data(training_data)
    SF->>Msg: set dense features<br/>(sequence + sentence)
    
    Note over DIET: Training Phase
    DIET->>DIET: collect features from all messages
    DIET->>DIET: train transformer + CRF
    
    Note over Msg: Inference on new message
    
    Msg->>WS: process([message])
    WS->>Msg: set tokens
    
    Msg->>CV: process([message])
    CV->>Msg: set sparse features
    
    Msg->>SF: process([message])
    SF->>Msg: set dense features
    
    Msg->>DIET: process([message])
    DIET->>Msg: set intent: "book_flight"<br/>confidence: 0.96
    DIET->>Msg: set entities: [{<br/>  "entity": "city",<br/>  "value": "NYC",<br/>  "start": 20, "end": 23<br/>}]
    
    Msg->>CRF: process([message])
    CRF->>Msg: additional entities (if any)
    
    Msg->>RS: process([message])
    RS->>Msg: set response selector predictions
    
    Msg->>Syn: process([message])
    Syn->>Msg: normalize entity values
```

**Sources:** [docs/docs/migration-guide.mdx:470-527](), [rasa/nlu/classifiers/diet_classifier.py:1287-1397]()

### Feature Storage in Messages

Messages store features using the `Features` class:

```python
# Sparse sentence features
message.features.append(Features(
    features=scipy.sparse.csr_matrix(...),
    feature_type=FEATURE_TYPE_SENTENCE,
    attribute=TEXT,
    origin="CountVectorsFeaturizer"
))

# Dense sequence features
message.features.append(Features(
    features=np.ndarray(...),  # shape: (num_tokens, 300)
    feature_type=FEATURE_TYPE_SEQUENCE,
    attribute=TEXT,
    origin="SpacyFeaturizer"
))
```

Components filter features by origin using the `featurizers` config parameter:

```yaml
pipeline:
  - name: DIETClassifier
    featurizers: ["CountVectorsFeaturizer", "SpacyFeaturizer"]
    # Only uses features from these featurizers
```

**Sources:** [rasa/shared/nlu/training_data/features.py](), [rasa/nlu/classifiers/diet_classifier.py:511-567]()

## Component Configuration

### Configuration Merging

Component configurations are merged from:
1. Component default config (`get_default_config()`)
2. Pipeline config in `config.yml`
3. Recipe-specific overrides

```python
final_config = {
    **component.get_default_config(),
    **user_config_from_yml
}
```

### Common Configuration Parameters

Parameters shared across many components:

| Parameter | Used By | Purpose |
|-----------|---------|---------|
| `epochs` | DIET, ResponseSelector, TED | Number of training iterations |
| `batch_size` / `batch_sizes` | DIET, ResponseSelector, TED | Training batch sizes |
| `random_seed` | Most trainable | Reproducibility |
| `featurizers` | Classifiers, extractors | Filter which featurizers to use |
| `transformer_size` | DIET, ResponseSelector, TED | Transformer hidden size |
| `num_transformer_layers` | DIET, ResponseSelector, TED | Number of transformer blocks |
| `embedding_dimension` | DIET, ResponseSelector | Embedding vector size |
| `BILOU_flag` | DIET, CRF | Use BILOU tagging scheme |

### Validation

Components validate configuration in `_check_config_parameters()`:

```python
def _check_config_parameters(self) -> None:
    self.component_config = train_utils.check_deprecated_options(
        self.component_config
    )
    self._check_masked_lm()
    self._check_share_hidden_layers_sizes()
    train_utils.validate_configuration_settings(self.component_config)
    # ...
```

Common validations:
- `MODEL_CONFIDENCE` must be `"softmax"` (not `"cosine"` or `"inner"`)
- `CONSTRAIN_SIMILARITIES` should be `true` with cross-entropy loss
- `RENORMALIZE_CONFIDENCES` only valid with `MODEL_CONFIDENCE="softmax"`
- `TRANSFORMER_SIZE` must be positive if transformers are used

**Sources:** [rasa/nlu/classifiers/diet_classifier.py:374-394](), [rasa/utils/train_utils.py:417-553]()

## Model Persistence and Loading

### Persistence

Components persist themselves at the end of training:

```python
def train(self, training_data: TrainingData) -> Resource:
    # ... train model ...
    
    self.persist()
    return self._resource

def persist(self) -> None:
    with self._model_storage.write_to(self._resource) as directory:
        # Save model weights
        self.model.save(directory / "model.tf")
        
        # Save additional metadata
        io_utils.json_to_file(
            directory / "metadata.json",
            {
                "index_label_id_mapping": self.index_label_id_mapping,
                "entity_tag_specs": [spec.to_dict() for spec in self._entity_tag_specs],
            }
        )
```

**Sources:** [docs/docs/migration-guide.mdx:284-348](), [rasa/nlu/classifiers/diet_classifier.py:1147-1232]()

### Loading

Components load from persisted state:

```python
@classmethod
def load(
    cls,
    config: Dict[Text, Any],
    model_storage: ModelStorage,
    resource: Resource,
    execution_context: ExecutionContext,
    **kwargs: Any,
) -> DIETClassifier:
    with model_storage.read_from(resource) as directory:
        metadata_file = directory / "metadata.json"
        metadata = io_utils.read_json_file(metadata_file)
        
        # Load model architecture and weights
        model = cls._load_model(...)
        
    return cls(
        config=config,
        model_storage=model_storage,
        resource=resource,
        execution_context=execution_context,
        model=model,
        index_label_id_mapping=metadata["index_label_id_mapping"],
        entity_tag_specs=[EntityTagSpec.from_dict(d) for d in metadata["entity_tag_specs"]],
    )
```

**Sources:** [docs/docs/migration-guide.mdx:351-432](), [rasa/nlu/classifiers/diet_classifier.py:1234-1285]()

### Finetuning

Components support incremental training by loading a previous model:

```python
if self.finetune_mode:
    # Adjust model for new data
    self.model.adjust_for_incremental_training(
        data_example=self._data_example,
        new_sparse_feature_sizes=model_data.sparse_feature_sizes()
    )
else:
    # Create new model from scratch
    self.model = self._instantiate_model_class(model_data)
```

During finetuning:
- Vocabulary can expand (new sparse features)
- Dense layers are adjusted if feature sizes change
- Pre-trained weights are retained where possible

**Sources:** [rasa/nlu/classifiers/diet_classifier.py:912-960](), [rasa/utils/tensorflow/rasa_layers.py:46-120]()

---

**Sources:** [rasa/nlu/classifiers/diet_classifier.py:1-1500](), [rasa/nlu/selectors/response_selector.py:1-690](), [rasa/nlu/extractors/crf_entity_extractor.py:1-660](), [docs/docs/components.mdx:1-2500](), [docs/docs/migration-guide.mdx:87-683](), [rasa/utils/tensorflow/models.py:1-600](), [rasa/utils/train_utils.py:1-573]()

---

# Page: NLU Pipeline Architecture

# NLU Pipeline Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.typo-ci.yml](.typo-ci.yml)
- [docs/docs/command-line-interface.mdx](docs/docs/command-line-interface.mdx)
- [docs/docs/components.mdx](docs/docs/components.mdx)
- [docs/docs/default-actions.mdx](docs/docs/default-actions.mdx)
- [docs/docs/domain.mdx](docs/docs/domain.mdx)
- [docs/docs/forms.mdx](docs/docs/forms.mdx)
- [docs/docs/generating-nlu-data.mdx](docs/docs/generating-nlu-data.mdx)
- [docs/docs/introduction.mdx](docs/docs/introduction.mdx)
- [docs/docs/migration-guide.mdx](docs/docs/migration-guide.mdx)
- [docs/docs/nlu-training-data.mdx](docs/docs/nlu-training-data.mdx)
- [docs/docs/policies.mdx](docs/docs/policies.mdx)
- [docs/docs/rasa-pro.mdx](docs/docs/rasa-pro.mdx)
- [docs/docs/training-data-format.mdx](docs/docs/training-data-format.mdx)
- [docs/sidebars.js](docs/sidebars.js)
- [rasa/core/policies/ted_policy.py](rasa/core/policies/ted_policy.py)
- [rasa/nlu/classifiers/diet_classifier.py](rasa/nlu/classifiers/diet_classifier.py)
- [rasa/nlu/classifiers/mitie_intent_classifier.py](rasa/nlu/classifiers/mitie_intent_classifier.py)
- [rasa/nlu/classifiers/sklearn_intent_classifier.py](rasa/nlu/classifiers/sklearn_intent_classifier.py)
- [rasa/nlu/extractors/crf_entity_extractor.py](rasa/nlu/extractors/crf_entity_extractor.py)
- [rasa/nlu/extractors/entity_synonyms.py](rasa/nlu/extractors/entity_synonyms.py)
- [rasa/nlu/extractors/mitie_entity_extractor.py](rasa/nlu/extractors/mitie_entity_extractor.py)
- [rasa/nlu/extractors/spacy_entity_extractor.py](rasa/nlu/extractors/spacy_entity_extractor.py)
- [rasa/nlu/selectors/response_selector.py](rasa/nlu/selectors/response_selector.py)
- [rasa/utils/tensorflow/constants.py](rasa/utils/tensorflow/constants.py)
- [rasa/utils/tensorflow/crf.py](rasa/utils/tensorflow/crf.py)
- [rasa/utils/tensorflow/data_generator.py](rasa/utils/tensorflow/data_generator.py)
- [rasa/utils/tensorflow/layers.py](rasa/utils/tensorflow/layers.py)
- [rasa/utils/tensorflow/model_data.py](rasa/utils/tensorflow/model_data.py)
- [rasa/utils/tensorflow/model_data_utils.py](rasa/utils/tensorflow/model_data_utils.py)
- [rasa/utils/tensorflow/models.py](rasa/utils/tensorflow/models.py)
- [rasa/utils/tensorflow/rasa_layers.py](rasa/utils/tensorflow/rasa_layers.py)
- [rasa/utils/tensorflow/transformer.py](rasa/utils/tensorflow/transformer.py)
- [rasa/utils/train_utils.py](rasa/utils/train_utils.py)
- [tests/nlu/classifiers/test_diet_classifier.py](tests/nlu/classifiers/test_diet_classifier.py)
- [tests/nlu/classifiers/test_sklearn_classifier.py](tests/nlu/classifiers/test_sklearn_classifier.py)
- [tests/nlu/extractors/test_crf_entity_extractor.py](tests/nlu/extractors/test_crf_entity_extractor.py)
- [tests/nlu/extractors/test_entity_synonyms.py](tests/nlu/extractors/test_entity_synonyms.py)
- [tests/nlu/selectors/test_selectors.py](tests/nlu/selectors/test_selectors.py)
- [tests/utils/tensorflow/test_rasa_layers.py](tests/utils/tensorflow/test_rasa_layers.py)
- [tests/utils/test_train_utils.py](tests/utils/test_train_utils.py)

</details>



## Purpose and Scope

This document describes the architecture of Rasa's NLU (Natural Language Understanding) pipeline, which processes user messages to extract intents, entities, and response predictions. The pipeline consists of sequentially-executed components that augment message data with features and predictions.

For information about how to configure NLU pipelines in `config.yml`, see the [Components](#3) documentation. For details on specific NLU components like DIET Classifier, see [DIET Classifier](#3.2). For information on dialogue policies that consume NLU output, see [Dialogue Policies](#4).

## Overview

The NLU pipeline transforms raw text input into structured data through a sequence of components. Each component performs a specific task (tokenization, featurization, classification, or extraction) and augments the `Message` object with its output. Components are executed in the order defined in `config.yml`.

The pipeline architecture supports:
- Sequential component execution with dependency management
- Multiple featurization strategies (sparse and dense)
- Multi-task learning (intent classification + entity extraction)
- Component-level configuration and persistence
- Incremental training (finetuning)

**Sources:** [rasa/nlu/classifiers/diet_classifier.py:1-50](), [docs/docs/migration-guide.mdx:88-112]()

## Component Type Hierarchy

```mermaid
graph TB
    GraphComponent["GraphComponent<br/>(engine.graph)"]
    
    Tokenizer["Tokenizer<br/>(nlu.tokenizers.tokenizer)"]
    Featurizer["Featurizer<br/>(nlu.featurizers.featurizer)"]
    SparseFeaturizer["SparseFeaturizer<br/>(sparse_featurizer.sparse_featurizer)"]
    DenseFeaturizer["DenseFeaturizer<br/>(dense_featurizer.dense_featurizer)"]
    IntentClassifier["IntentClassifier<br/>(nlu.classifiers.classifier)"]
    EntityExtractorMixin["EntityExtractorMixin<br/>(nlu.extractors.extractor)"]
    
    LanguageModel["Language Model Providers<br/>SpacyNLP, MitieNLP"]
    
    ConcreteTokenizers["WhitespaceTokenizer<br/>JiebaTokenizer<br/>SpacyTokenizer<br/>MitieTokenizer"]
    ConcreteSparse["CountVectorsFeaturizer<br/>RegexFeaturizer<br/>LexicalSyntacticFeaturizer"]
    ConcreteDense["SpacyFeaturizer<br/>MitieFeaturizer<br/>LanguageModelFeaturizer<br/>ConveRTFeaturizer"]
    ConcreteClassifiers["DIETClassifier<br/>SklearnIntentClassifier<br/>ResponseSelector"]
    ConcreteExtractors["DIETClassifier<br/>CRFEntityExtractor<br/>RegexEntityExtractor<br/>SpacyEntityExtractor"]
    
    GraphComponent --> Tokenizer
    GraphComponent --> Featurizer
    GraphComponent --> IntentClassifier
    GraphComponent --> EntityExtractorMixin
    GraphComponent --> LanguageModel
    
    Featurizer --> SparseFeaturizer
    Featurizer --> DenseFeaturizer
    
    Tokenizer --> ConcreteTokenizers
    SparseFeaturizer --> ConcreteSparse
    DenseFeaturizer --> ConcreteDense
    IntentClassifier --> ConcreteClassifiers
    EntityExtractorMixin --> ConcreteExtractors
```

**Component Type to Recipe Registration Mapping:**

| Interface/Base Class | `ComponentType` Enum | Example Components |
|---------------------|---------------------|-------------------|
| `Tokenizer` | `MESSAGE_TOKENIZER` | `WhitespaceTokenizer`, `SpacyTokenizer` |
| `SparseFeaturizer`, `DenseFeaturizer` | `MESSAGE_FEATURIZER` | `CountVectorsFeaturizer`, `SpacyFeaturizer` |
| `IntentClassifier` | `INTENT_CLASSIFIER` | `DIETClassifier`, `SklearnIntentClassifier` |
| `EntityExtractorMixin` | `ENTITY_EXTRACTOR` | `CRFEntityExtractor`, `DIETClassifier` |
| Language Model | `MODEL_LOADER` | `SpacyNLP`, `MitieNLP` |

**Sources:** [docs/docs/migration-guide.mdx:574-584](), [rasa/nlu/classifiers/diet_classifier.py:126-133](), [rasa/nlu/extractors/crf_entity_extractor.py:111-114]()

## Pipeline Execution Flow

### Training Flow

```mermaid
sequenceDiagram
    participant CLI as rasa train<br/>(cli/train.py)
    participant Graph as GraphRunner<br/>(engine.graph)
    participant Component1 as Tokenizer
    participant Component2 as Featurizer
    participant Component3 as DIETClassifier
    participant Storage as ModelStorage<br/>(engine.storage)
    
    CLI->>Graph: train(config, training_data)
    Graph->>Component1: create(config, model_storage, resource, execution_context)
    Graph->>Component1: train(training_data)
    Component1->>Component1: process_training_data(training_data)
    Note over Component1: Adds tokens to Message objects
    Component1->>Storage: persist model state
    Component1-->>Graph: return Resource
    
    Graph->>Component2: create(config, model_storage, resource, execution_context)
    Graph->>Component2: train(training_data)
    Component2->>Component2: process_training_data(training_data)
    Note over Component2: Adds features to Message objects<br/>using tokens from Component1
    Component2->>Storage: persist model state
    Component2-->>Graph: return Resource
    
    Graph->>Component3: create(config, model_storage, resource, execution_context)
    Graph->>Component3: train(training_data)
    Note over Component3: Uses features from Component2<br/>to train intent + entity model
    Component3->>Component3: preprocess_train_data(training_data)
    Component3->>Component3: model.fit(data_generator)
    Component3->>Storage: persist model weights + metadata
    Component3-->>Graph: return Resource
    
    Graph-->>CLI: trained model
```

The training flow consists of two distinct phases per component:

1. **Training Phase** (`train` method): Component trains its internal model using the training data
2. **Training Data Augmentation Phase** (`process_training_data` method): Component augments the training data with its output for downstream components

This separation is critical because:
- Featurizers must augment training examples with features for classifiers to use
- Tokenizers must augment examples with tokens for featurizers to use
- Classifiers only train their models; they don't augment training data

**Sources:** [docs/docs/migration-guide.mdx:470-527](), [rasa/nlu/classifiers/diet_classifier.py:879-927]()

### Inference Flow

```mermaid
sequenceDiagram
    participant Server as Sanic Server<br/>(server.py)
    participant Agent as Agent
    participant Processor as MessageProcessor
    participant NLU as NLU Interpreter<br/>(engine.graph)
    participant Token as WhitespaceTokenizer
    participant Feat as CountVectorsFeaturizer
    participant DIET as DIETClassifier
    participant Msg as Message Object
    
    Server->>Agent: handle_message(sender_id, text)
    Agent->>Processor: parse_message(text)
    Processor->>NLU: parse(text)
    
    NLU->>Msg: Create Message(data={TEXT: text})
    
    NLU->>Token: process([message])
    Token->>Token: tokenize(message)
    Token->>Msg: set(TOKENS_NAMES[TEXT], tokens)
    Token-->>NLU: [message]
    
    NLU->>Feat: process([message])
    Feat->>Msg: get(TOKENS_NAMES[TEXT])
    Feat->>Feat: create_features(tokens)
    Feat->>Msg: add_features(features)
    Feat-->>NLU: [message]
    
    NLU->>DIET: process([message])
    DIET->>Msg: get_dense_features(TEXT)
    DIET->>Msg: get_sparse_features(TEXT)
    DIET->>DIET: model.predict_step(batch_in)
    DIET->>Msg: set(INTENT, intent_prediction)
    DIET->>Msg: set(ENTITIES, entity_predictions)
    DIET-->>NLU: [message]
    
    NLU-->>Processor: Message with intent + entities
    Processor-->>Agent: parsed_data
    Agent-->>Server: NLU results
```

Key characteristics of inference:
- Components are loaded from persisted state via `load` class method
- All components process a **list** of messages (batch support)
- Each component returns the modified message list
- Messages accumulate data as they flow through the pipeline

**Sources:** [docs/docs/migration-guide.mdx:529-569](), [rasa/nlu/classifiers/diet_classifier.py:1025-1130]()

## GraphComponent Interface

All NLU components implement the `GraphComponent` interface, which defines the lifecycle methods:

```python
# Simplified interface - see rasa/engine/graph.py
class GraphComponent:
    @classmethod
    def create(
        cls,
        config: Dict[Text, Any],
        model_storage: ModelStorage,
        resource: Resource,
        execution_context: ExecutionContext,
    ) -> GraphComponent:
        """Creates a new untrained component instance."""
        
    @classmethod
    def load(
        cls,
        config: Dict[Text, Any],
        model_storage: ModelStorage,
        resource: Resource,
        execution_context: ExecutionContext,
    ) -> GraphComponent:
        """Loads a trained component from storage."""
        
    @staticmethod
    def get_default_config() -> Dict[Text, Any]:
        """Returns the component's default configuration."""
        
    def train(self, training_data: TrainingData) -> Resource:
        """Trains the component and persists it."""
        
    def process_training_data(self, training_data: TrainingData) -> TrainingData:
        """Augments training data for downstream components."""
        
    def process(self, messages: List[Message]) -> List[Message]:
        """Processes messages during inference."""
```

**Component Registration:**

Components must register themselves with the recipe system using the decorator:

```python
@DefaultV1Recipe.register(
    DefaultV1Recipe.ComponentType.INTENT_CLASSIFIER, 
    is_trainable=True
)
class DIETClassifier(GraphComponent, IntentClassifier, EntityExtractorMixin):
    pass
```

**Sources:** [docs/docs/migration-guide.mdx:164-228](), [rasa/nlu/classifiers/diet_classifier.py:126-133]()

## Feature Types and Data Structures

### Feature Dimensions

NLU components produce two types of features, each with different dimensionality:

| Feature Type | Dimensions | Shape | Usage |
|-------------|-----------|-------|-------|
| **Sequence Features** | `(num_tokens, feature_dim)` | 2D matrix | One feature vector per token; used for entity extraction and transformers |
| **Sentence Features** | `(1, feature_dim)` | 1D vector | One feature vector for entire utterance; used for intent classification |

### Feature Density

| Density | Storage | Examples | Characteristics |
|---------|---------|----------|----------------|
| **Sparse** | `scipy.sparse.spmatrix` | `CountVectorsFeaturizer`, `RegexFeaturizer` | High-dimensional, mostly zeros; memory-efficient |
| **Dense** | `numpy.ndarray` | `SpacyFeaturizer`, `LanguageModelFeaturizer` | Lower-dimensional, no zeros; captures semantic meaning |

### Message Feature Storage

```mermaid
graph TB
    Message["Message Object"]
    
    TextAttr["data[TEXT] = 'hello world'"]
    IntentAttr["data[INTENT] = 'greet'"]
    EntitiesAttr["data[ENTITIES] = [...]"]
    TokensAttr["data[TOKENS_NAMES[TEXT]] = [Token(...), Token(...)]"]
    
    Features["features: List[Features]"]
    
    Feat1["Features<br/>origin='CountVectorsFeaturizer'<br/>type=FEATURE_TYPE_SEQUENCE<br/>attribute=TEXT<br/>features=scipy.sparse"]
    Feat2["Features<br/>origin='CountVectorsFeaturizer'<br/>type=FEATURE_TYPE_SENTENCE<br/>attribute=TEXT<br/>features=scipy.sparse"]
    Feat3["Features<br/>origin='SpacyFeaturizer'<br/>type=FEATURE_TYPE_SEQUENCE<br/>attribute=TEXT<br/>features=np.ndarray"]
    Feat4["Features<br/>origin='SpacyFeaturizer'<br/>type=FEATURE_TYPE_SENTENCE<br/>attribute=TEXT<br/>features=np.ndarray"]
    
    Message --> TextAttr
    Message --> IntentAttr
    Message --> EntitiesAttr
    Message --> TokensAttr
    Message --> Features
    
    Features --> Feat1
    Features --> Feat2
    Features --> Feat3
    Features --> Feat4
```

Components retrieve features using filter methods:

```python
# From Message class
sparse_sequence, sparse_sentence = message.get_sparse_features(TEXT, featurizers)
dense_sequence, dense_sentence = message.get_dense_features(TEXT, featurizers)
```

**Sources:** [rasa/nlu/classifiers/diet_classifier.py:511-567](), [docs/docs/components.mdx:339-356]()

## Component Dependency Management

### Required Components

Components can declare dependencies on other component types:

```python
class DIETClassifier(GraphComponent, IntentClassifier, EntityExtractorMixin):
    @classmethod
    def required_components(cls) -> List[Type]:
        """Components that should be included before this component."""
        return [Featurizer]
```

This ensures that:
- The graph runner validates pipeline configuration
- Necessary features are available when the component executes

### Model Providers

Some components require pretrained models (e.g., SpaCy, MITIE). These are declared via `model_from` parameter:

```python
@DefaultV1Recipe.register(
    DefaultV1Recipe.ComponentType.ENTITY_EXTRACTOR,
    is_trainable=True,
    model_from="SpacyNLP"
)
class SpacyEntityExtractor(GraphComponent, EntityExtractorMixin):
    def train(self, training_data: TrainingData, model: SpacyModel) -> Resource:
        spacy_nlp = model.model  # Access SpaCy language model
```

The model provider component must appear earlier in the pipeline, and its output is automatically injected into dependent components.

**Sources:** [docs/docs/migration-guide.mdx:617-682](), [rasa/nlu/classifiers/diet_classifier.py:146-149]()

## Training Data Flow Through Pipeline

```mermaid
flowchart TD
    Start["TrainingData<br/>List[Message]<br/>intent_examples"]
    
    T1["WhitespaceTokenizer.train()"]
    T1p["WhitespaceTokenizer.process_training_data()"]
    State1["Messages now have:<br/>TOKENS_NAMES[TEXT] = [Token, Token, ...]"]
    
    T2["CountVectorsFeaturizer.train()"]
    T2p["CountVectorsFeaturizer.process_training_data()"]
    State2["Messages now have:<br/>+ sparse sequence features<br/>+ sparse sentence features"]
    
    T3["SpacyFeaturizer.train()"]
    T3p["SpacyFeaturizer.process_training_data()"]
    State3["Messages now have:<br/>+ dense sequence features<br/>+ dense sentence features"]
    
    T4["DIETClassifier.train()"]
    T4a["DIETClassifier.preprocess_train_data()"]
    T4b["Extract features from messages"]
    T4c["Create RasaModelData"]
    T4d["model.fit(data_generator)"]
    T4e["self.persist()"]
    State4["DIETClassifier trained<br/>Model persisted to storage"]
    
    Start --> T1
    T1 --> T1p
    T1p --> State1
    State1 --> T2
    T2 --> T2p
    T2p --> State2
    State2 --> T3
    T3 --> T3p
    T3p --> State3
    State3 --> T4
    T4 --> T4a
    T4a --> T4b
    T4b --> T4c
    T4c --> T4d
    T4d --> T4e
    T4e --> State4
```

**Key Points:**

1. **Augmentation happens in `process_training_data`:** Featurizers and tokenizers must implement this method to add their outputs to messages
2. **Training happens in `train`:** Classifiers and extractors train their models here, using features added by previous components
3. **Messages are mutable:** Each component modifies the same `Message` objects, adding new attributes
4. **Order matters:** Pipeline order in `config.yml` determines execution order

**Sources:** [docs/docs/migration-guide.mdx:470-527](), [rasa/nlu/classifiers/diet_classifier.py:835-873]()

## Major NLU Component Architectures

### DIETClassifier Architecture

`DIETClassifier` (Dual Intent and Entity Transformer) is a multi-task model performing both intent classification and entity extraction:

```mermaid
graph TB
    Input["Input: Message Features<br/>sparse + dense<br/>sequence + sentence"]
    
    subgraph "Feature Processing"
        Concat["ConcatenateSparseDenseFeatures<br/>(rasa_layers.py)"]
        FFN["Feed-Forward Network<br/>HIDDEN_LAYERS_SIZES"]
    end
    
    subgraph "Transformer Encoder"
        Embed["Embedding Layer<br/>EMBEDDING_DIMENSION"]
        Trans["TransformerEncoder<br/>NUM_TRANSFORMER_LAYERS<br/>TRANSFORMER_SIZE<br/>NUM_HEADS"]
    end
    
    subgraph "Intent Classification"
        CLSToken["[CLS] token output"]
        IntentEmbed["Dense Layer<br/>EMBEDDING_DIMENSION"]
        LabelEmbed["Label Embeddings<br/>(precomputed)"]
        DotProduct["Dot-Product Similarity"]
        IntentOut["Intent + Confidence"]
    end
    
    subgraph "Entity Extraction"
        SeqOutput["Sequence outputs<br/>(all token positions)"]
        CRF["CRF Layer<br/>crf_log_likelihood"]
        EntityOut["Entity Tags<br/>BILOU or IO format"]
    end
    
    Input --> Concat
    Concat --> FFN
    FFN --> Embed
    Embed --> Trans
    
    Trans --> CLSToken
    Trans --> SeqOutput
    
    CLSToken --> IntentEmbed
    IntentEmbed --> DotProduct
    LabelEmbed --> DotProduct
    DotProduct --> IntentOut
    
    SeqOutput --> CRF
    CRF --> EntityOut
```

**Configuration Parameters:**

- `TRANSFORMER_SIZE`: Units in transformer (default: 256)
- `NUM_TRANSFORMER_LAYERS`: Number of transformer blocks (default: 2)
- `NUM_HEADS`: Attention heads (default: 4)
- `EMBEDDING_DIMENSION`: Dimension of embeddings (default: 20)
- `LOSS_TYPE`: `cross_entropy` or `margin` (default: `cross_entropy`)
- `ENTITY_RECOGNITION`: Enable entity extraction (default: `True`)
- `INTENT_CLASSIFICATION`: Enable intent classification (default: `True`)
- `BILOU_FLAG`: Use BILOU tagging for entities (default: `True`)

**Sources:** [rasa/nlu/classifiers/diet_classifier.py:133-296](), [rasa/nlu/classifiers/diet_classifier.py:912-927]()

### ResponseSelector Architecture

`ResponseSelector` extends `DIETClassifier` for retrieval-intent handling (FAQs, chitchat):

```mermaid
graph LR
    Input["Input: User Message<br/>Features"]
    
    DIET["DIET Architecture<br/>(inherited)"]
    
    Labels["Response Labels<br/>utter_faq/affirm<br/>utter_chitchat/joke"]
    
    Selector["Response Prediction<br/>Top-k ranking"]
    
    Output["RESPONSE_SELECTOR_PROPERTY_NAME<br/>{<br/>  default: {...},<br/>  faq: {...}<br/>}"]
    
    Input --> DIET
    Labels --> DIET
    DIET --> Selector
    Selector --> Output
```

**Key Differences from DIETClassifier:**

- `ENTITY_RECOGNITION` is forced to `False`
- `INTENT_CLASSIFICATION` is forced to `True`
- Can target specific retrieval intents via `RETRIEVAL_INTENT` config
- Uses response text as labels when `USE_TEXT_AS_LABEL=True`

**Sources:** [rasa/nlu/selectors/response_selector.py:110-131](), [rasa/nlu/selectors/response_selector.py:298-322]()

### CRFEntityExtractor Architecture

`CRFEntityExtractor` uses Conditional Random Fields for sequence labeling:

```mermaid
graph TB
    Input["Input: Tokenized Message"]
    
    subgraph "Feature Extraction"
        CRFToken["CRFToken objects<br/>text, pos_tag, pattern<br/>dense_features, entity_tag"]
        Features["CRF Features<br/>per token position"]
    end
    
    subgraph "Feature Functions"
        F1["low: token.lower()"]
        F2["title: token.istitle()"]
        F3["prefix5/suffix5"]
        F4["pos: part-of-speech tag"]
        F5["digit: token.isdigit()"]
        F6["pattern: regex matches"]
        F7["dense features"]
    end
    
    subgraph "CRF Model (sklearn-crfsuite)"
        Window["Context Window<br/>[-1, 0, +1] tokens"]
        CRFModel["CRF Model<br/>L1_c, L2_c regularization<br/>max_iterations"]
    end
    
    Output["Entity Tags<br/>BILOU format<br/>B-person, I-person, etc."]
    
    Input --> CRFToken
    CRFToken --> Features
    
    Features --> F1
    Features --> F2
    Features --> F3
    Features --> F4
    Features --> F5
    Features --> F6
    Features --> F7
    
    F1 --> Window
    F2 --> Window
    F3 --> Window
    F4 --> Window
    F5 --> Window
    F6 --> Window
    F7 --> Window
    
    Window --> CRFModel
    CRFModel --> Output
```

**Configuration:**

- `features`: 3-element list defining features for [previous, current, next] tokens
- `BILOU_FLAG`: Use BILOU tagging (default: `True`)
- `L1_c`, `L2_c`: Regularization weights (default: 0.1)
- `max_iterations`: Training iterations (default: 50)

**Sources:** [rasa/nlu/extractors/crf_entity_extractor.py:114-200](), [rasa/nlu/extractors/crf_entity_extractor.py:402-453]()

## Model Persistence and Loading

### Persistence Flow

```mermaid
sequenceDiagram
    participant Comp as Component.train()
    participant Storage as ModelStorage
    participant Resource as Resource
    participant Disk as File System
    
    Comp->>Comp: Train model
    Comp->>Storage: write_to(resource)
    Storage->>Disk: Create directory
    Storage-->>Comp: Path context manager
    Comp->>Disk: Write files to path<br/>(model.pkl, metadata.json)
    Comp->>Comp: self._resource = resource
    Comp-->>Storage: return resource
    
    Note over Comp,Disk: Resource contains:<br/>- Unique identifier<br/>- Component name<br/>- Directory path
```

### Loading Flow

```mermaid
sequenceDiagram
    participant Graph as GraphRunner.load()
    participant Comp as Component.load()
    participant Storage as ModelStorage
    participant Disk as File System
    
    Graph->>Comp: load(config, model_storage, resource, execution_context)
    Comp->>Storage: read_from(resource)
    Storage->>Disk: Locate directory
    Storage-->>Comp: Path context manager
    Comp->>Disk: Read files from path
    Comp->>Comp: Reconstruct model state
    Comp-->>Graph: return Component instance
```

**Code Pattern:**

```python
class DIETClassifier(GraphComponent, IntentClassifier, EntityExtractorMixin):
    def train(self, training_data: TrainingData) -> Resource:
        # Train model
        model_data = self.preprocess_train_data(training_data)
        self.model.fit(data_generator)
        
        # Persist
        with self._model_storage.write_to(self._resource) as path:
            model_file = path / "diet_model.tf"
            self.model.save(str(model_file))
            
            metadata_file = path / "metadata.json"
            rasa.shared.utils.io.dump_obj_as_json_to_file(
                metadata_file,
                {"index_label_id_mapping": self.index_label_id_mapping}
            )
        
        return self._resource
    
    @classmethod
    def load(cls, config, model_storage, resource, execution_context):
        with model_storage.read_from(resource) as path:
            model_file = path / "diet_model.tf"
            metadata_file = path / "metadata.json"
            
            # Load state
            index_label_id_mapping = rasa.shared.utils.io.read_json_file(metadata_file)
            
        # Reconstruct instance
        instance = cls(config, model_storage, resource, execution_context,
                      index_label_id_mapping=index_label_id_mapping)
        instance.model = instance.model_class().load(str(model_file), ...)
        return instance
```

**Sources:** [docs/docs/migration-guide.mdx:284-348](), [docs/docs/migration-guide.mdx:351-432]()

## Configuration System

### Component Configuration Hierarchy

```mermaid
graph TB
    DefaultConfig["Component.get_default_config()<br/>(static method)"]
    
    UserConfig["config.yml<br/>pipeline:<br/>  - name: DIETClassifier<br/>    epochs: 200"]
    
    MergedConfig["Merged Configuration<br/>defaults + user overrides"]
    
    ComponentInstance["Component Instance<br/>self.component_config"]
    
    Validation["train_utils.validate_configuration_settings()<br/>train_utils.check_deprecated_options()"]
    
    DefaultConfig --> MergedConfig
    UserConfig --> MergedConfig
    MergedConfig --> Validation
    Validation --> ComponentInstance
```

### Example Configuration

```yaml
# config.yml
pipeline:
  - name: WhitespaceTokenizer
  - name: CountVectorsFeaturizer
    analyzer: word
    max_ngram: 3
  - name: DIETClassifier
    epochs: 200
    transformer_size: 256
    number_of_transformer_layers: 2
    entity_recognition: true
    intent_classification: true
```

**Configuration Validation:**

Components validate their configuration in `_check_config_parameters()`:

```python
def _check_config_parameters(self) -> None:
    self.component_config = train_utils.check_deprecated_options(
        self.component_config
    )
    
    # Component-specific validation
    if self.component_config[MASKED_LM] and \
       self.component_config[NUM_TRANSFORMER_LAYERS] == 0:
        raise ValueError("MASKED_LM requires NUM_TRANSFORMER_LAYERS > 0")
    
    train_utils.validate_configuration_settings(self.component_config)
```

**Sources:** [rasa/nlu/classifiers/diet_classifier.py:152-296](), [rasa/nlu/classifiers/diet_classifier.py:374-394](), [rasa/utils/train_utils.py:417-553]()

## Sparse vs Dense Feature Processing

### Feature Concatenation Strategy

Components like `DIETClassifier` must handle both sparse and dense features of different dimensions:

```mermaid
graph TB
    subgraph "Input Features"
        SparseSeq["Sparse Sequence<br/>(num_tokens, sparse_dim)<br/>CountVectors: 1000+"]
        SparseWent["Sparse Sentence<br/>(1, sparse_dim)<br/>Regex: 100+"]
        DenseSeq["Dense Sequence<br/>(num_tokens, dense_dim)<br/>Spacy: 300"]
        DenseSent["Dense Sentence<br/>(1, dense_dim)<br/>Spacy: 300"]
    end
    
    subgraph "Dimension Transformation"
        SparseToDense["DenseForSparse Layer<br/>sparse_dim → DENSE_DIMENSION[TEXT]"]
        DenseProj["Optional Projection<br/>dense_dim → DENSE_DIMENSION[TEXT]"]
    end
    
    subgraph "Concatenation"
        ConcatSeq["Concatenate Sequence<br/>Along feature axis"]
        ConcatSent["Concatenate Sentence<br/>Along feature axis"]
    end
    
    Output["Combined Features<br/>→ CONCAT_DIMENSION[TEXT]<br/>→ Transformer"]
    
    SparseSeq --> SparseToDense
    SparseWent --> SparseToDense
    DenseSeq --> DenseProj
    DenseSent --> DenseProj
    
    SparseToDense --> ConcatSeq
    SparseToDense --> ConcatSent
    DenseProj --> ConcatSeq
    DenseProj --> ConcatSent
    
    ConcatSeq --> Output
    ConcatSent --> Output
```

**Key Configuration Parameters:**

- `DENSE_DIMENSION[TEXT]`: Target dimension for sparse features (default: 128)
- `CONCAT_DIMENSION[TEXT]`: Dimension after concatenation (default: 128)
- `SPARSE_INPUT_DROPOUT`: Apply dropout to sparse tensors (default: True)
- `DENSE_INPUT_DROPOUT`: Apply dropout to dense tensors (default: True)

**Sources:** [rasa/nlu/classifiers/diet_classifier.py:511-567](), [rasa/utils/tensorflow/rasa_layers.py:46-120]()

## Entity Tagging Schemes

### BILOU vs IO Tagging

Components that extract entities support two tagging schemes:

| Scheme | Tags | Example: "New York" |
|--------|------|-------------------|
| **IO** | Inside, Outside | `I-city I-city` |
| **BILOU** | Begin, Inside, Last, Outside, Unit | `B-city L-city` |

**BILOU Advantages:**
- More rigorous boundary detection
- Distinguishes single-token entities (Unit) from multi-token (Begin/Inside/Last)
- Requires more training data (rule of thumb: 100+ examples per entity)

**Configuration:**

```yaml
pipeline:
  - name: DIETClassifier
    BILOU_flag: true  # Use BILOU (default)
```

### Entity Tag Specifications

Components store entity tag mappings in `EntityTagSpec` objects:

```python
@dataclass
class EntityTagSpec:
    tag_name: str  # "entity", "role", or "group"
    tags_to_ids: Dict[str, int]  # "B-person" -> 1, "I-person" -> 2, ...
    ids_to_tags: Dict[int, str]  # Inverse mapping
    num_tags: int  # Total number of tags
```

Example:
```python
entity_tag_specs = [
    EntityTagSpec(
        tag_name="entity",
        tags_to_ids={"O": 0, "B-person": 1, "I-person": 2, "L-person": 3, ...},
        ids_to_tags={0: "O", 1: "B-person", 2: "I-person", 3: "L-person", ...},
        num_tags=15
    ),
    EntityTagSpec(tag_name="role", ...),
    EntityTagSpec(tag_name="group", ...)
]
```

**Sources:** [rasa/nlu/classifiers/diet_classifier.py:437-463](), [rasa/nlu/utils/bilou_utils.py](), [rasa/utils/tensorflow/constants.py:1-50]()

## Component Communication Pattern

### Message Object as Shared State

```mermaid
graph LR
    subgraph "Pipeline Components"
        T["Tokenizer"]
        F1["Featurizer 1"]
        F2["Featurizer 2"]
        C["Classifier"]
    end
    
    subgraph "Message Object (Mutable)"
        Data["data: Dict"]
        Features["features: List[Features]"]
    end
    
    T -->|"set(TOKENS_NAMES[TEXT], tokens)"| Data
    Data -->|"get(TOKENS_NAMES[TEXT])"| F1
    F1 -->|"add_features(features)"| Features
    Features -->|"get_sparse_features(TEXT)"| F2
    F2 -->|"add_features(features)"| Features
    Features -->|"get_dense_features(TEXT)"| C
    C -->|"set(INTENT, prediction)"| Data
    C -->|"set(ENTITIES, entities)"| Data
```

**Message Data Keys:**

| Key | Type | Set By | Used By |
|-----|------|--------|---------|
| `TEXT` | `str` | User input | All components |
| `TOKENS_NAMES[TEXT]` | `List[Token]` | Tokenizer | Featurizers |
| `INTENT` | `Dict` | Intent classifier | Policies |
| `ENTITIES` | `List[Dict]` | Entity extractors | Policies, Actions |
| `INTENT_RANKING` | `List[Dict]` | Intent classifier | Policies |
| `features` | `List[Features]` | Featurizers | Classifiers, Extractors |

**Sources:** [rasa/nlu/classifiers/diet_classifier.py:511-567](), [rasa/shared/nlu/training_data/message.py]()

## Summary

The NLU pipeline architecture in Rasa provides a flexible, component-based system for processing user messages:

1. **Sequential Execution:** Components execute in order, each augmenting the `Message` object
2. **Separation of Concerns:** Distinct phases for training (`train`) vs training data augmentation (`process_training_data`)
3. **Type Safety:** GraphComponent interface with typed parameters enforces contracts
4. **Dual Feature Types:** Support for both sparse (memory-efficient) and dense (semantic) features
5. **Multi-task Learning:** Components like DIET can perform multiple tasks (intent + entities)
6. **Flexible Persistence:** Components manage their own serialization via `ModelStorage` and `Resource`
7. **Dependency Management:** Components declare required predecessors and model providers

This architecture enables:
- Pipeline flexibility (any combination of components)
- Incremental training (finetuning with new data)
- Efficient feature sharing (featurizers compute once, classifiers reuse)
- Clean separation between training and inference code paths

**Sources:** [rasa/nlu/classifiers/diet_classifier.py:1-1500](), [docs/docs/migration-guide.mdx:88-682](), [docs/docs/components.mdx:1-100]()

---

# Page: DIET Classifier

# DIET Classifier

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [rasa/core/policies/ted_policy.py](rasa/core/policies/ted_policy.py)
- [rasa/nlu/classifiers/diet_classifier.py](rasa/nlu/classifiers/diet_classifier.py)
- [rasa/nlu/classifiers/mitie_intent_classifier.py](rasa/nlu/classifiers/mitie_intent_classifier.py)
- [rasa/nlu/classifiers/sklearn_intent_classifier.py](rasa/nlu/classifiers/sklearn_intent_classifier.py)
- [rasa/nlu/extractors/crf_entity_extractor.py](rasa/nlu/extractors/crf_entity_extractor.py)
- [rasa/nlu/extractors/mitie_entity_extractor.py](rasa/nlu/extractors/mitie_entity_extractor.py)
- [rasa/nlu/extractors/spacy_entity_extractor.py](rasa/nlu/extractors/spacy_entity_extractor.py)
- [rasa/nlu/selectors/response_selector.py](rasa/nlu/selectors/response_selector.py)
- [rasa/utils/tensorflow/constants.py](rasa/utils/tensorflow/constants.py)
- [rasa/utils/tensorflow/crf.py](rasa/utils/tensorflow/crf.py)
- [rasa/utils/tensorflow/data_generator.py](rasa/utils/tensorflow/data_generator.py)
- [rasa/utils/tensorflow/layers.py](rasa/utils/tensorflow/layers.py)
- [rasa/utils/tensorflow/model_data.py](rasa/utils/tensorflow/model_data.py)
- [rasa/utils/tensorflow/model_data_utils.py](rasa/utils/tensorflow/model_data_utils.py)
- [rasa/utils/tensorflow/models.py](rasa/utils/tensorflow/models.py)
- [rasa/utils/tensorflow/rasa_layers.py](rasa/utils/tensorflow/rasa_layers.py)
- [rasa/utils/tensorflow/transformer.py](rasa/utils/tensorflow/transformer.py)
- [rasa/utils/train_utils.py](rasa/utils/train_utils.py)
- [tests/nlu/classifiers/test_diet_classifier.py](tests/nlu/classifiers/test_diet_classifier.py)
- [tests/nlu/classifiers/test_sklearn_classifier.py](tests/nlu/classifiers/test_sklearn_classifier.py)
- [tests/nlu/extractors/test_crf_entity_extractor.py](tests/nlu/extractors/test_crf_entity_extractor.py)
- [tests/nlu/selectors/test_selectors.py](tests/nlu/selectors/test_selectors.py)
- [tests/utils/tensorflow/test_rasa_layers.py](tests/utils/tensorflow/test_rasa_layers.py)
- [tests/utils/test_train_utils.py](tests/utils/test_train_utils.py)

</details>



The DIET (Dual Intent and Entity Transformer) Classifier is Rasa's primary multi-task NLU component that performs both intent classification and entity extraction using a shared transformer architecture. This page covers the architecture, training process, configuration, and integration of the DIET classifier within the NLU pipeline.

For information about the Response Selector component which uses similar DIET architecture for retrieval intents, see [Response Selection](#3.4). For the overall NLU pipeline structure, see [NLU Pipeline Architecture](#3.1).

## Purpose and Capabilities

`DIETClassifier` is a unified model that simultaneously handles:
- **Intent Classification**: Predicts the user's intent from their message using dot-product similarity in an embedding space
- **Entity Extraction**: Identifies and extracts entities using a Conditional Random Field (CRF) layer with BILOU tagging
- **Multi-task Learning**: Shares transformer representations across both tasks for improved generalization

The classifier is located at [rasa/nlu/classifiers/diet_classifier.py:126-144]() and is registered as both an intent classifier and entity extractor component.

**Sources**: [rasa/nlu/classifiers/diet_classifier.py:1-150]()

## Class Structure and Component Hierarchy

```mermaid
graph TB
    DIETClassifier["DIETClassifier<br/>(diet_classifier.py:133)"]
    GraphComponent["GraphComponent<br/>(engine interface)"]
    IntentClassifier["IntentClassifier<br/>(base class)"]
    EntityExtractorMixin["EntityExtractorMixin<br/>(entity extraction interface)"]
    
    DIETClassifier -->|inherits| GraphComponent
    DIETClassifier -->|inherits| IntentClassifier
    DIETClassifier -->|inherits| EntityExtractorMixin
    
    DIET["DIET Model<br/>(models.py)"]
    TransformerRasaModel["TransformerRasaModel<br/>(base model class)"]
    RasaModel["RasaModel<br/>(keras.Model wrapper)"]
    
    DIET -->|inherits| TransformerRasaModel
    TransformerRasaModel -->|inherits| RasaModel
    RasaModel -->|inherits| tf_keras_Model["tf.keras.Model"]
    
    DIETClassifier -.->|instantiates| DIET
    
    Featurizer["Featurizer<br/>(required component)"]
    DIETClassifier -.->|requires| Featurizer
    
    style DIETClassifier fill:#e1f5ff
    style DIET fill:#fff3e0
    style RasaModel fill:#f3e5f5
```

**Sources**: [rasa/nlu/classifiers/diet_classifier.py:126-150](), [rasa/utils/tensorflow/models.py:63-74]()

## Architecture Overview

### Neural Network Structure

DIET employs a transformer-based architecture with separate pathways for text and label processing:

```mermaid
graph TB
    subgraph "Input Processing"
        UserText["User Text<br/>'I want pizza'"]
        Tokenizer["Tokenizer"]
        Featurizers["Featurizers<br/>(sparse + dense)"]
        UserText --> Tokenizer
        Tokenizer --> Featurizers
    end
    
    subgraph "Feature Combination"
        SparseToDense["DenseForSparse Layer<br/>(rasa_layers.py)"]
        Concat["ConcatenateSparseDenseFeatures<br/>(combine all features)"]
        Featurizers --> SparseToDense
        Featurizers --> Concat
        SparseToDense --> Concat
    end
    
    subgraph "Text Processing"
        HiddenLayers["Hidden Layers<br/>(configurable depth)"]
        Dropout1["Dropout"]
        Concat --> HiddenLayers
        HiddenLayers --> Dropout1
    end
    
    subgraph "Transformer Encoder"
        PreTransformer["Pre-Transformer Embedding"]
        TransformerLayers["Transformer Layers<br/>(NUM_TRANSFORMER_LAYERS)"]
        Attention["Multi-Head Attention<br/>(NUM_HEADS)"]
        Dropout1 --> PreTransformer
        PreTransformer --> TransformerLayers
        TransformerLayers --> Attention
    end
    
    subgraph "Intent Classification Path"
        CLSToken["[CLS] Token Embedding"]
        IntentEmbedding["Intent Embedding Layer<br/>(EMBEDDING_DIMENSION)"]
        DotProduct["Dot-Product Similarity<br/>(with label embeddings)"]
        Softmax["Softmax / Loss"]
        Attention --> CLSToken
        CLSToken --> IntentEmbedding
        IntentEmbedding --> DotProduct
        DotProduct --> Softmax
    end
    
    subgraph "Entity Extraction Path"
        SequenceOut["Sequence Output<br/>(token-level)"]
        CRFLayer["CRF Layer<br/>(crf.py)"]
        BILOUTags["BILOU Tags<br/>(B-entity, I-entity, etc.)"]
        Attention --> SequenceOut
        SequenceOut --> CRFLayer
        CRFLayer --> BILOUTags
    end
    
    subgraph "Label Processing"
        LabelData["Label Examples<br/>(intent examples)"]
        LabelFeaturizer["Label Featurization"]
        LabelEmbedding["Label Embedding"]
        LabelData --> LabelFeaturizer
        LabelFeaturizer --> LabelEmbedding
        LabelEmbedding --> DotProduct
    end
    
    style IntentEmbedding fill:#e1f5ff
    style CRFLayer fill:#fff3e0
    style TransformerLayers fill:#f3e5f5
```

The architecture implements the approach described in the DIET paper, where a shared transformer processes input features and separate heads handle intent classification (via embedding similarity) and entity recognition (via CRF tagging).

**Sources**: [rasa/nlu/classifiers/diet_classifier.py:134-144](), [rasa/utils/tensorflow/models.py:550-800]()

## Configuration Parameters

### Key Configuration Groups

The `DIETClassifier` has an extensive default configuration organized into several groups:

| Configuration Group | Key Parameters | Default Values |
|-------------------|----------------|----------------|
| **Architecture** | `HIDDEN_LAYERS_SIZES` | `{TEXT: [], LABEL: []}` |
| | `TRANSFORMER_SIZE` | `256` |
| | `NUM_TRANSFORMER_LAYERS` | `2` |
| | `NUM_HEADS` | `4` |
| **Training** | `BATCH_SIZES` | `[64, 256]` |
| | `EPOCHS` | `300` |
| | `LEARNING_RATE` | `0.001` |
| | `BATCH_STRATEGY` | `"balanced"` |
| **Embeddings** | `EMBEDDING_DIMENSION` | `20` |
| | `DENSE_DIMENSION` | `{TEXT: 128, LABEL: 20}` |
| | `CONCAT_DIMENSION` | `{TEXT: 128, LABEL: 20}` |
| **Loss Function** | `LOSS_TYPE` | `"cross_entropy"` |
| | `SIMILARITY_TYPE` | `"auto"` |
| | `NUM_NEG` | `20` |
| **Regularization** | `DROP_RATE` | `0.2` |
| | `CONNECTION_DENSITY` | `0.2` |
| | `REGULARIZATION_CONSTANT` | `0.002` |
| **Task Control** | `INTENT_CLASSIFICATION` | `True` |
| | `ENTITY_RECOGNITION` | `True` |
| | `MASKED_LM` | `False` |
| | `BILOU_FLAG` | `True` |

**Configuration Validation**: The component validates configuration compatibility through [rasa/utils/train_utils.py:417-553](), checking for valid combinations of loss type, similarity type, and model confidence settings.

**Sources**: [rasa/nlu/classifiers/diet_classifier.py:152-296](), [rasa/utils/train_utils.py:393-523]()

## Training Process

### Training Data Flow

```mermaid
sequenceDiagram
    participant TrainingData
    participant DIETClassifier
    participant Preprocessor as "preprocess_train_data"
    participant LabelCreator as "_create_label_data"
    participant ModelData as "RasaModelData"
    participant Model as "DIET Model"
    participant Trainer as "TensorFlow Training"
    
    TrainingData->>DIETClassifier: train(training_data)
    DIETClassifier->>Preprocessor: preprocess_train_data()
    
    Preprocessor->>Preprocessor: Apply BILOU schema if enabled
    Note over Preprocessor: bilou_utils.apply_bilou_schema()
    
    Preprocessor->>Preprocessor: Create label_id mappings
    Note over Preprocessor: _label_id_index_mapping()
    
    Preprocessor->>LabelCreator: _create_label_data()
    LabelCreator->>LabelCreator: Find example for each label
    LabelCreator->>LabelCreator: Extract or compute label features
    Note over LabelCreator: Either precomputed features<br/>or one-hot encodings
    LabelCreator-->>Preprocessor: RasaModelData (labels)
    
    Preprocessor->>Preprocessor: Create entity tag specs
    Note over Preprocessor: _create_entity_tag_specs()<br/>BILOU tags for entities
    
    Preprocessor->>Preprocessor: Create model data
    Note over Preprocessor: _create_model_data()<br/>Featurize examples
    Preprocessor-->>DIETClassifier: RasaModelData
    
    DIETClassifier->>Model: Instantiate DIET model
    Note over Model: model_class().create()<br/>with data signature
    
    DIETClassifier->>Trainer: compile(optimizer=Adam)
    DIETClassifier->>Trainer: fit(data_generator)
    
    loop For each epoch
        Trainer->>Model: train_step(batch)
        Model->>Model: Calculate loss
        Model->>Model: Update weights
    end
    
    Trainer-->>DIETClassifier: Training complete
    DIETClassifier->>DIETClassifier: persist()
```

### Training Steps in Detail

1. **Data Preprocessing** [rasa/nlu/classifiers/diet_classifier.py:835-873]():
   - Apply BILOU tagging scheme if `BILOU_FLAG=True`
   - Create label-to-index mappings for intents
   - Build entity tag specifications with tag-to-id mappings

2. **Label Data Creation** [rasa/nlu/classifiers/diet_classifier.py:624-684]():
   - Find one example per intent label
   - Extract precomputed features or compute one-hot encodings
   - Create `RasaModelData` structure for labels

3. **Entity Tag Specs** [rasa/nlu/classifiers/diet_classifier.py:437-463]():
   - Create specifications for entity types, roles, and groups
   - Build tag ID dictionaries for BILOU or simple tagging
   - Store in `EntityTagSpec` objects

4. **Model Data Creation** [rasa/nlu/classifiers/diet_classifier.py:699-777]():
   - Featurize all training examples
   - Add sequence lengths
   - Add sparse feature size information for incremental training

5. **Model Instantiation** [rasa/nlu/classifiers/diet_classifier.py:912-920]():
   - Create DIET model instance with data signature
   - Compile with Adam optimizer
   - Use data generators for batching

**Sources**: [rasa/nlu/classifiers/diet_classifier.py:835-970](), [rasa/utils/train_utils.py:297-346]()

## Multi-Task Learning Implementation

### Shared Representations

DIET implements multi-task learning by sharing the transformer encoder between intent classification and entity extraction tasks:

```mermaid
graph TB
    subgraph "Shared Encoder"
        Input["Token Embeddings"]
        Transformer["Shared Transformer<br/>(TransformerEncoder)"]
        Input --> Transformer
    end
    
    subgraph "Intent Classification Head"
        CLSOutput["[CLS] Token Output"]
        IntentDense["Dense Projection<br/>(EMBEDDING_DIMENSION)"]
        IntentSimilarity["Similarity to Label<br/>(dot-product or cosine)"]
        IntentLoss["Cross-Entropy Loss<br/>or Margin Loss"]
        
        Transformer --> CLSOutput
        CLSOutput --> IntentDense
        IntentDense --> IntentSimilarity
        IntentSimilarity --> IntentLoss
    end
    
    subgraph "Entity Extraction Head"
        SequenceOutput["Sequence Outputs<br/>(all tokens)"]
        EntityDense["Dense Projection<br/>(per token)"]
        CRF["CRF Layer<br/>Viterbi decoding"]
        EntityLoss["CRF Negative<br/>Log-Likelihood"]
        
        Transformer --> SequenceOutput
        SequenceOutput --> EntityDense
        EntityDense --> CRF
        CRF --> EntityLoss
    end
    
    subgraph "Combined Loss"
        TotalLoss["Total Loss =<br/>α × IntentLoss + β × EntityLoss"]
        IntentLoss --> TotalLoss
        EntityLoss --> TotalLoss
    end
    
    style Transformer fill:#e1f5ff
    style IntentLoss fill:#fff3e0
    style EntityLoss fill:#fff3e0
    style TotalLoss fill:#f3e5f5
```

### Task Configuration

Users can configure which tasks to perform:

- **Both tasks** (default): `INTENT_CLASSIFICATION=True`, `ENTITY_RECOGNITION=True`
- **Intent only**: `INTENT_CLASSIFICATION=True`, `ENTITY_RECOGNITION=False`
- **Entity only**: `INTENT_CLASSIFICATION=False`, `ENTITY_RECOGNITION=True`

The model architecture adjusts automatically based on these flags [rasa/nlu/classifiers/diet_classifier.py:406-414]().

**Sources**: [rasa/nlu/classifiers/diet_classifier.py:134-144](), [rasa/utils/tensorflow/models.py:550-800]()

## Prediction and Inference

### Inference Flow

```mermaid
sequenceDiagram
    participant Message
    participant DIETClassifier
    participant Model as "DIET Model"
    participant Predictor as "_predict()"
    participant IntentPredictor as "_predict_label()"
    participant EntityPredictor as "extract_entities()"
    
    Message->>DIETClassifier: process([message])
    
    alt INTENT_CLASSIFICATION enabled
        DIETClassifier->>Predictor: _predict(message)
        Predictor->>Predictor: Extract features from message
        Predictor->>Predictor: Create model_data (batch_size=1)
        Predictor->>Model: run_inference(model_data)
        Model->>Model: predict_step(batch)
        Model->>Model: Compute similarities
        Model-->>Predictor: predictions dict
        
        Predictor->>IntentPredictor: _predict_label(out)
        IntentPredictor->>IntentPredictor: rank_and_mask(confidences)
        IntentPredictor->>IntentPredictor: Create label ranking
        IntentPredictor-->>DIETClassifier: intent + ranking
        
        DIETClassifier->>Message: set intent and ranking
    end
    
    alt ENTITY_RECOGNITION enabled
        DIETClassifier->>EntityPredictor: extract_entities(message)
        EntityPredictor->>Model: run_inference(model_data)
        Model->>Model: CRF Viterbi decoding
        Model-->>EntityPredictor: entity tag predictions
        
        EntityPredictor->>EntityPredictor: entity_label_to_tags()
        Note over EntityPredictor: Convert tag IDs to labels<br/>Apply BILOU consistency
        
        EntityPredictor->>EntityPredictor: convert_predictions_into_entities()
        Note over EntityPredictor: Create entity dicts with<br/>start, end, value, type
        
        EntityPredictor-->>DIETClassifier: entities list
        DIETClassifier->>Message: add entities
    end
    
    DIETClassifier-->>Message: processed message
```

### Intent Prediction Details

Intent prediction uses dot-product or cosine similarity in embedding space:

1. **Embedding Computation**: The `[CLS]` token output is projected to `EMBEDDING_DIMENSION`
2. **Similarity Calculation**: Compute similarity with all label embeddings
3. **Confidence Scoring**: 
   - With `MODEL_CONFIDENCE=softmax`: Apply softmax to similarities
   - With `MODEL_CONFIDENCE=auto` (margin loss): Use raw cosine similarities
4. **Ranking**: Top-k intents selected based on `RANKING_LENGTH` parameter
5. **Renormalization**: Optional renormalization if `RENORMALIZE_CONFIDENCES=True`

Implementation at [rasa/nlu/classifiers/diet_classifier.py:1137-1237]().

### Entity Extraction Details

Entity extraction uses CRF-based sequence labeling:

1. **Sequence Labeling**: Each token gets a BILOU tag (B-entity, I-entity, L-entity, U-entity, O)
2. **CRF Decoding**: Viterbi algorithm finds most likely tag sequence [rasa/utils/tensorflow/crf.py:1-300]()
3. **BILOU Consistency**: Ensures valid BILOU sequences [rasa/nlu/utils/bilou_utils.py:1-200]()
4. **Entity Conversion**: Tags converted to entity dictionaries with offsets

Implementation at [rasa/nlu/classifiers/diet_classifier.py:987-1135]().

**Sources**: [rasa/nlu/classifiers/diet_classifier.py:972-1237](), [rasa/utils/tensorflow/models.py:298-340]()

## Model Architecture Components

### Transformer Encoder

The transformer encoder is the core shared component:

```mermaid
graph TB
    subgraph "Transformer Stack"
        Input["Input Embeddings<br/>(ENCODING_DIMENSION)"]
        
        subgraph "Transformer Layer 1"
            MHA1["MultiHeadAttention<br/>(NUM_HEADS heads)"]
            FFN1["Feed-Forward Network<br/>(TRANSFORMER_SIZE)"]
            LN1["Layer Normalization"]
            Dropout1["Dropout<br/>(DROP_RATE)"]
        end
        
        subgraph "Transformer Layer N"
            MHAn["MultiHeadAttention"]
            FFNn["Feed-Forward Network"]
            LNn["Layer Normalization"]
            Dropoutn["Dropout"]
        end
        
        Output["Output Embeddings"]
        
        Input --> MHA1
        MHA1 --> LN1
        LN1 --> FFN1
        FFN1 --> Dropout1
        Dropout1 -.->|"× NUM_TRANSFORMER_LAYERS"| MHAn
        MHAn --> LNn
        LNn --> FFNn
        FFNn --> Dropoutn
        Dropoutn --> Output
    end
    
    subgraph "Attention Configuration"
        direction LR
        KeyAttn["KEY_RELATIVE_ATTENTION<br/>(position encoding)"]
        ValueAttn["VALUE_RELATIVE_ATTENTION<br/>(position encoding)"]
        UniDir["UNIDIRECTIONAL_ENCODER<br/>(causal masking)"]
    end
    
    MHA1 -.->|uses| KeyAttn
    MHA1 -.->|uses| ValueAttn
    MHA1 -.->|uses| UniDir
```

The transformer is implemented in [rasa/utils/tensorflow/transformer.py:1-800]() with relative position embeddings support.

### CRF Layer for Entity Extraction

The Conditional Random Field layer implements structured prediction:

- **Transition Parameters**: Learned weights for tag transitions (e.g., B-entity → I-entity)
- **Viterbi Decoding**: Finds globally optimal tag sequence
- **Training Loss**: Negative log-likelihood of correct tag sequences
- **BILOU Constraints**: Enforces valid BILOU tag transitions

Implementation: [rasa/utils/tensorflow/crf.py:12-300](), [rasa/utils/tensorflow/layers.py:800-1100]()

### Feature Processing Layers

Custom layers handle sparse and dense features:

- **`DenseForSparse`** [rasa/utils/tensorflow/layers.py:91-222](): Converts sparse to dense features
- **`ConcatenateSparseDenseFeatures`** [rasa/utils/tensorflow/rasa_layers.py:169-350](): Combines multiple feature types
- **`RasaFeatureCombiningLayer`** [rasa/utils/tensorflow/rasa_layers.py:400-600](): Combines sentence and sequence features
- **`RandomlyConnectedDense`** [rasa/utils/tensorflow/layers.py:224-400](): Sparsely connected dense layer for regularization

**Sources**: [rasa/utils/tensorflow/transformer.py:1-300](), [rasa/utils/tensorflow/crf.py:1-300](), [rasa/utils/tensorflow/rasa_layers.py:1-900]()

## Integration with NLU Pipeline

### Required Components

`DIETClassifier` requires featurizers to be present in the pipeline before it:

```python
@classmethod
def required_components(cls) -> List[Type]:
    return [Featurizer]
```

From [rasa/nlu/classifiers/diet_classifier.py:146-149]().

### Typical Pipeline Configuration

```yaml
pipeline:
  - name: WhitespaceTokenizer
  - name: CountVectorsFeaturizer
    analyzer: char_wb
    min_ngram: 1
    max_ngram: 4
  - name: DIETClassifier
    epochs: 100
    transformer_size: 256
    number_of_transformer_layers: 2
    entity_recognition: true
    intent_classification: true
```

### Feature Consumption

DIET consumes features from all upstream featurizers:

1. **Sparse Features**: From `CountVectorsFeaturizer`, `RegexFeaturizer`, `LexicalSyntacticFeaturizer`
2. **Dense Features**: From `SpacyFeaturizer`, `ConveRTFeaturizer`, `LanguageModelFeaturizer`
3. **Sequence Features**: Token-level features (used for entity extraction)
4. **Sentence Features**: Aggregated features (used for intent classification)

Feature extraction is handled by [rasa/nlu/classifiers/diet_classifier.py:511-567]().

**Sources**: [rasa/nlu/classifiers/diet_classifier.py:146-149, 511-567](), [tests/nlu/classifiers/test_diet_classifier.py:296-338]()

## Fine-tuning and Incremental Training

### Loading Pre-trained Models

DIET supports fine-tuning from pre-trained models:

```mermaid
graph LR
    PretrainedModel["Pre-trained DIET Model"]
    NewData["New Training Data"]
    Finetuning["Fine-tuning Process"]
    UpdatedModel["Updated Model"]
    
    PretrainedModel --> Finetuning
    NewData --> Finetuning
    Finetuning --> UpdatedModel
    
    subgraph "Adjustments During Fine-tuning"
        AdjustSparse["Adjust DenseForSparse layers<br/>if sparse feature sizes changed"]
        AdjustLabels["Add new label embeddings<br/>for new intents"]
        AdjustTags["Add new entity tags<br/>for new entity types"]
    end
    
    Finetuning -.-> AdjustSparse
    Finetuning -.-> AdjustLabels
    Finetuning -.-> AdjustTags
```

### Incremental Training Mechanics

When fine-tuning with new data:

1. **Sparse Feature Size Adjustment** [rasa/utils/tensorflow/rasa_layers.py:47-166]():
   - If new data adds sparse features, `DenseForSparse` layers are expanded
   - Existing weights are preserved, new weights initialized randomly
   - Ensures model compatibility with expanded feature space

2. **Label Expansion** [rasa/nlu/classifiers/diet_classifier.py:927-970]():
   - New intents added to label space
   - Model adjusted to handle additional label embeddings
   - Existing intent embeddings preserved

3. **Entity Tag Expansion**:
   - New entity types, roles, or groups added to tag specifications
   - CRF transition matrix expanded accordingly

The fine-tuning mode is controlled by `execution_context.is_finetuning` flag [rasa/nlu/classifiers/diet_classifier.py:342]().

**Sources**: [rasa/nlu/classifiers/diet_classifier.py:342, 889-970](), [rasa/utils/tensorflow/rasa_layers.py:47-166]()

## Masked Language Modeling

### Optional Pretraining Task

DIET optionally supports masked language modeling (MLM) as an auxiliary task:

- **Configuration**: Set `MASKED_LM=True` to enable
- **Mechanism**: Random tokens are masked, model predicts original tokens
- **Purpose**: Improves representation learning, especially with limited labeled data
- **Implementation**: Requires `NUM_TRANSFORMER_LAYERS > 0`

Validation at [rasa/nlu/classifiers/diet_classifier.py:346-354]().

### MLM Training Process

When enabled:
1. During training, random tokens in the input are masked
2. The model learns to predict masked tokens from context
3. This auxiliary task trains alongside intent classification and entity extraction
4. Helps the transformer learn better contextual representations

**Note**: MLM adds computational overhead and is recommended primarily when training data is limited or when better contextual understanding is needed.

**Sources**: [rasa/nlu/classifiers/diet_classifier.py:254, 346-354]()

## Persistence and Model Storage

### Save Format

DIET models are persisted using TensorFlow SavedModel format:

```mermaid
graph TB
    Model["DIET Model Instance"]
    Storage["ModelStorage"]
    Resource["Resource (DIET)"]
    
    Model -->|save_weights| TFWeights["TensorFlow Weights<br/>(checkpoint format)"]
    Model -->|serialize metadata| Metadata["Metadata JSON"]
    
    subgraph "Serialized Artifacts"
        TFWeights
        Metadata
        LabelMapping["index_label_id_mapping.pkl"]
        EntitySpecs["entity_tag_specs.pkl"]
        DataExample["data_example.pkl"]
        SparseFeatureSizes["sparse_feature_sizes.json"]
    end
    
    Metadata --> Storage
    LabelMapping --> Storage
    EntitySpecs --> Storage
    DataExample --> Storage
    SparseFeatureSizes --> Storage
    TFWeights --> Storage
    
    Storage -->|managed by| Resource
```

Persistence implementation at [rasa/nlu/classifiers/diet_classifier.py:1239-1380]().

### Loading Process

1. **Read Metadata**: Load configuration and mappings
2. **Instantiate Model**: Create model architecture from signature
3. **Load Weights**: Restore TensorFlow weights from checkpoint
4. **Prepare for Prediction**: Run one inference to trace TF function

Loading implementation at [rasa/nlu/classifiers/diet_classifier.py:1382-1500]().

**Sources**: [rasa/nlu/classifiers/diet_classifier.py:1239-1500](), [rasa/utils/tensorflow/models.py:407-456]()

## Performance Optimization

### Batch Strategy

DIET supports two batching strategies:

| Strategy | Description | Use Case |
|----------|-------------|----------|
| `sequence` | Batch by sequence length | Minimizes padding, faster training |
| `balanced` | Balance examples across labels | Prevents class imbalance effects |

Configured via `BATCH_STRATEGY` parameter [rasa/nlu/classifiers/diet_classifier.py:185]().

### Connection Density

`CONNECTION_DENSITY` parameter controls sparsity in internal dense layers:
- **Default**: `0.2` (20% of connections)
- **Purpose**: Regularization and faster training
- **Implementation**: Uses `RandomlyConnectedDense` layers [rasa/utils/tensorflow/layers.py:224-400]()

### Eager Execution

`RUN_EAGERLY` flag controls TensorFlow execution mode:
- **Default**: `False` (graph mode, faster)
- **Debug mode**: `True` (eager mode, easier debugging)
- **Trade-off**: Graph compilation time vs. execution speed

Configuration at [rasa/nlu/classifiers/diet_classifier.py:289-292]().

**Sources**: [rasa/nlu/classifiers/diet_classifier.py:182-296](), [rasa/utils/tensorflow/layers.py:224-400]()

## Testing and Validation

### Unit Tests

Key test files verify DIET functionality:

- **Training and Persistence**: [tests/nlu/classifiers/test_diet_classifier.py:296-395]()
- **Entity Signature**: [tests/nlu/classifiers/test_diet_classifier.py:275-293]()
- **Confidence Ranking**: [tests/nlu/classifiers/test_diet_classifier.py:397-550]()
- **Fine-tuning**: [tests/nlu/classifiers/test_diet_classifier.py:296-358]()

### Configuration Validation

The `_check_config_parameters` method validates configuration:
- Loss type and similarity type compatibility
- Model confidence and loss type compatibility  
- Evaluation parameter consistency
- Tolerance value ranges

Validation functions at [rasa/utils/train_utils.py:417-553]().

**Sources**: [tests/nlu/classifiers/test_diet_classifier.py:1-600](), [rasa/utils/train_utils.py:417-553]()

## Comparison with Other Classifiers

| Feature | DIETClassifier | ResponseSelector | SklearnIntentClassifier |
|---------|----------------|------------------|------------------------|
| **Intent Classification** | ✓ | ✓ | ✓ |
| **Entity Extraction** | ✓ | ✗ | ✗ |
| **Multi-task Learning** | ✓ | ✗ | ✗ |
| **Transformer-based** | ✓ | ✓ | ✗ |
| **Requires Training** | ✓ | ✓ | ✓ |
| **Sparse Features** | ✓ | ✓ | ✗ |
| **Dense Features** | ✓ | ✓ | ✓ |
| **Fine-tuning Support** | ✓ | ✓ | ✗ |
| **Typical Use Case** | General NLU | FAQ/Chitchat | Simple intent classification |

**Sources**: [rasa/nlu/classifiers/diet_classifier.py](), [rasa/nlu/selectors/response_selector.py](), [rasa/nlu/classifiers/sklearn_intent_classifier.py]()

---

# Page: Entity Extraction

# Entity Extraction

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.typo-ci.yml](.typo-ci.yml)
- [docs/docs/command-line-interface.mdx](docs/docs/command-line-interface.mdx)
- [docs/docs/components.mdx](docs/docs/components.mdx)
- [docs/docs/default-actions.mdx](docs/docs/default-actions.mdx)
- [docs/docs/domain.mdx](docs/docs/domain.mdx)
- [docs/docs/forms.mdx](docs/docs/forms.mdx)
- [docs/docs/generating-nlu-data.mdx](docs/docs/generating-nlu-data.mdx)
- [docs/docs/introduction.mdx](docs/docs/introduction.mdx)
- [docs/docs/migration-guide.mdx](docs/docs/migration-guide.mdx)
- [docs/docs/nlu-training-data.mdx](docs/docs/nlu-training-data.mdx)
- [docs/docs/policies.mdx](docs/docs/policies.mdx)
- [docs/docs/rasa-pro.mdx](docs/docs/rasa-pro.mdx)
- [docs/docs/training-data-format.mdx](docs/docs/training-data-format.mdx)
- [docs/sidebars.js](docs/sidebars.js)
- [rasa/core/policies/ted_policy.py](rasa/core/policies/ted_policy.py)
- [rasa/nlu/classifiers/diet_classifier.py](rasa/nlu/classifiers/diet_classifier.py)
- [rasa/nlu/classifiers/mitie_intent_classifier.py](rasa/nlu/classifiers/mitie_intent_classifier.py)
- [rasa/nlu/classifiers/sklearn_intent_classifier.py](rasa/nlu/classifiers/sklearn_intent_classifier.py)
- [rasa/nlu/extractors/crf_entity_extractor.py](rasa/nlu/extractors/crf_entity_extractor.py)
- [rasa/nlu/extractors/entity_synonyms.py](rasa/nlu/extractors/entity_synonyms.py)
- [rasa/nlu/extractors/mitie_entity_extractor.py](rasa/nlu/extractors/mitie_entity_extractor.py)
- [rasa/nlu/extractors/spacy_entity_extractor.py](rasa/nlu/extractors/spacy_entity_extractor.py)
- [rasa/nlu/selectors/response_selector.py](rasa/nlu/selectors/response_selector.py)
- [rasa/utils/tensorflow/constants.py](rasa/utils/tensorflow/constants.py)
- [rasa/utils/tensorflow/crf.py](rasa/utils/tensorflow/crf.py)
- [rasa/utils/tensorflow/data_generator.py](rasa/utils/tensorflow/data_generator.py)
- [rasa/utils/tensorflow/layers.py](rasa/utils/tensorflow/layers.py)
- [rasa/utils/tensorflow/model_data.py](rasa/utils/tensorflow/model_data.py)
- [rasa/utils/tensorflow/model_data_utils.py](rasa/utils/tensorflow/model_data_utils.py)
- [rasa/utils/tensorflow/models.py](rasa/utils/tensorflow/models.py)
- [rasa/utils/tensorflow/rasa_layers.py](rasa/utils/tensorflow/rasa_layers.py)
- [rasa/utils/tensorflow/transformer.py](rasa/utils/tensorflow/transformer.py)
- [rasa/utils/train_utils.py](rasa/utils/train_utils.py)
- [tests/nlu/classifiers/test_diet_classifier.py](tests/nlu/classifiers/test_diet_classifier.py)
- [tests/nlu/classifiers/test_sklearn_classifier.py](tests/nlu/classifiers/test_sklearn_classifier.py)
- [tests/nlu/extractors/test_crf_entity_extractor.py](tests/nlu/extractors/test_crf_entity_extractor.py)
- [tests/nlu/extractors/test_entity_synonyms.py](tests/nlu/extractors/test_entity_synonyms.py)
- [tests/nlu/selectors/test_selectors.py](tests/nlu/selectors/test_selectors.py)
- [tests/utils/tensorflow/test_rasa_layers.py](tests/utils/tensorflow/test_rasa_layers.py)
- [tests/utils/test_train_utils.py](tests/utils/test_train_utils.py)

</details>



## Purpose and Scope

This document details entity extraction in Rasa, which identifies and extracts structured information (entities) from user messages. Entities represent key pieces of information such as dates, locations, product names, or any other domain-specific values.

This page covers:
- **DIET Classifier's CRF-based entity extraction** - Multi-task learning approach using transformer encoders and Conditional Random Fields
- **CRFEntityExtractor** - Standalone feature-based entity extractor using sklearn-crfsuite
- **Other entity extractors** - Regex-based, SpaCy-based, and MITIE-based extractors
- **Entity synonym mapping** - Post-processing to normalize entity values
- **Entity tag specifications** - BILOU tagging, entity attributes (type, role, group)

For information about intent classification, see [DIET Classifier](#3.2). For the overall NLU pipeline architecture, see [NLU Pipeline Architecture](#3.1).

## Entity Extraction Architecture

Entity extraction in Rasa is performed by multiple components in the NLU pipeline. These components can work independently or in combination to extract different types of entities.

```mermaid
graph TB
    Message["User Message<br/>Message object"]
    Tokenizer["Tokenizer<br/>WhitespaceTokenizer<br/>SpacyTokenizer"]
    Featurizers["Featurizers<br/>CountVectors<br/>SpacyFeaturizer<br/>LanguageModel"]
    
    subgraph "Entity Extractors"
        DIET["DIETClassifier<br/>EntityExtractorMixin<br/>Transformer + CRF"]
        CRF["CRFEntityExtractor<br/>EntityExtractorMixin<br/>sklearn-crfsuite"]
        Regex["RegexEntityExtractor<br/>Pattern matching"]
        Spacy["SpacyEntityExtractor<br/>Pre-trained models"]
        Duckling["DucklingEntityExtractor<br/>Structured entities"]
    end
    
    PostProcess["EntitySynonymMapper<br/>Value normalization"]
    Output["Message with entities"]
    
    Message --> Tokenizer
    Tokenizer --> Featurizers
    Featurizers --> DIET
    Featurizers --> CRF
    Message --> Regex
    Tokenizer --> Spacy
    Message --> Duckling
    
    DIET --> PostProcess
    CRF --> PostProcess
    Regex --> PostProcess
    Spacy --> PostProcess
    Duckling --> PostProcess
    
    PostProcess --> Output
```

**Sources:** [rasa/nlu/classifiers/diet_classifier.py:1-144](), [rasa/nlu/extractors/crf_entity_extractor.py:1-114](), [rasa/nlu/extractors/entity_synonyms.py:1-20]()

## Entity Tag Specifications

Entities in Rasa can have multiple attributes beyond their type. The `EntityTagSpec` class manages the mapping between entity tags and their numeric IDs for training.

### Entity Attributes

Rasa supports three entity attributes:

| Attribute | Description | Example |
|-----------|-------------|---------|
| `ENTITY_ATTRIBUTE_TYPE` | The entity category | `city`, `person`, `date` |
| `ENTITY_ATTRIBUTE_ROLE` | The role the entity plays | `from_location`, `to_location` |
| `ENTITY_ATTRIBUTE_GROUP` | Groups related entities | `trip_1`, `trip_2` |

### BILOU Tagging Schema

The BILOU (Begin, Inside, Last, Outside, Unit) tagging schema provides more precise entity boundary detection compared to simple BIO tagging:

- **B** (Begin) - First token of a multi-token entity
- **I** (Inside) - Middle tokens of a multi-token entity
- **L** (Last) - Last token of a multi-token entity
- **O** (Outside) - Not part of any entity
- **U** (Unit) - Single-token entity

Example tagging:
```
Text:     "I want to fly from Berlin to New York tomorrow"
BILOU:    O  O    O  O   O    U-city O  B-city L-city U-date
Entities: [Berlin (city)], [New York (city)], [tomorrow (date)]
```

BILOU tagging is controlled by the `BILOU_FLAG` configuration parameter. It requires more training examples per entity (rule of thumb: >100 examples) but provides more rigorous labeling.

**Sources:** [rasa/nlu/classifiers/diet_classifier.py:437-490](), [rasa/nlu/extractors/crf_entity_extractor.py:156](), [rasa/shared/nlu/constants.py](), [rasa/nlu/utils/bilou_utils.py]()

## DIET Classifier Entity Extraction

The DIET (Dual Intent and Entity Transformer) classifier performs both intent classification and entity extraction through multi-task learning. Entity extraction is implemented via a CRF layer on top of the transformer encoder output.

### Architecture

```mermaid
graph TB
    Input["User Message Tokens"]
    TokenEmbed["Token Embeddings"]
    
    subgraph "Feature Extraction"
        SparseFeats["Sparse Features<br/>CountVectors<br/>RegexFeaturizer"]
        DenseFeats["Dense Features<br/>LanguageModel<br/>SpacyFeaturizer"]
    end
    
    subgraph "DIET Model"
        Concat["Feature Concatenation<br/>_create_model_data"]
        TransformerEnc["Transformer Encoder<br/>num_transformer_layers<br/>transformer_size"]
        IntentHead["Intent Classification<br/>Dot-product similarity"]
        EntityHead["Entity Extraction<br/>CRF Layer<br/>crf_log_likelihood"]
    end
    
    IntentOut["Intent Prediction"]
    EntityOut["Entity Tags<br/>BILOU sequence"]
    
    Input --> TokenEmbed
    TokenEmbed --> SparseFeats
    TokenEmbed --> DenseFeats
    
    SparseFeats --> Concat
    DenseFeats --> Concat
    
    Concat --> TransformerEnc
    
    TransformerEnc --> IntentHead
    TransformerEnc --> EntityHead
    
    IntentHead --> IntentOut
    EntityHead --> EntityOut
```

### Key Components

The DIET classifier's entity extraction implementation consists of:

1. **Feature Processing** - [rasa/nlu/classifiers/diet_classifier.py:511-567]()
   - Combines sparse and dense features from featurizers
   - Sequence features are required for entity extraction
   - If `num_transformer_layers == 0` and entity recognition is disabled, sequence features are dropped for efficiency

2. **Entity Tag Specifications** - [rasa/nlu/classifiers/diet_classifier.py:437-463]()
   - Creates `EntityTagSpec` objects for each entity attribute (type, role, group)
   - Builds tag-to-ID mappings using `bilou_utils.build_tag_id_dict` if BILOU is enabled
   - `NO_ENTITY_TAG` is mapped to ID 0 for padding

3. **Model Architecture** - [rasa/nlu/classifiers/diet_classifier.py:912-927]()
   - The DIET model uses a shared transformer encoder
   - Entity predictions use a CRF layer for sequence tagging
   - Multi-task loss combines intent classification and entity recognition losses

4. **Training Data Preparation** - [rasa/nlu/classifiers/diet_classifier.py:699-777]()
   - Applies BILOU schema to training data if enabled: `bilou_utils.apply_bilou_schema(training_data)`
   - Creates model data with entity tags for each training example
   - Entity tag specs are stored for prediction

### Configuration Parameters

Key configuration parameters for entity extraction in DIET:

```yaml
pipeline:
  - name: DIETClassifier
    # Enable/disable entity recognition
    entity_recognition: true
    
    # Use BILOU tagging (requires >100 examples per entity)
    BILOU_flag: true
    
    # Split entities separated by commas
    split_entities_by_comma: true
    # Or configure per entity type:
    # split_entities_by_comma:
    #   address: false
    #   ingredients: true
    
    # Transformer configuration
    number_of_transformer_layers: 2
    transformer_size: 256
```

### Prediction Flow

During prediction, the DIET classifier:

1. Processes input features through the transformer encoder
2. Applies the CRF layer to predict entity tag sequences
3. Converts tag IDs back to entity names using `EntityTagSpec.ids_to_tags`
4. If BILOU is enabled, ensures consistent tagging: `bilou_utils.ensure_consistent_bilou_tagging`
5. Extracts entities from tag sequences and adds them to the message

**Sources:** [rasa/nlu/classifiers/diet_classifier.py:133-490](), [rasa/nlu/classifiers/diet_classifier.py:699-873](), [rasa/utils/train_utils.py:251-294]()

## CRFEntityExtractor

The CRFEntityExtractor is a standalone entity extractor that uses Conditional Random Fields (CRF) with hand-crafted features. Unlike DIET, it doesn't use deep learning but relies on feature engineering.

### Feature Set

The CRFEntityExtractor extracts various features from tokens and their context:

```mermaid
graph LR
    subgraph "Token Features"
        Low["low<br/>Lowercase text"]
        Title["title<br/>Is title case"]
        Upper["upper<br/>Is uppercase"]
        Digit["digit<br/>Is digit"]
        Prefix["prefix2/5<br/>Character prefixes"]
        Suffix["suffix1/2/3/5<br/>Character suffixes"]
    end
    
    subgraph "Contextual Features"
        POS["pos/pos2<br/>Part-of-speech tags"]
        Pattern["pattern<br/>Regex patterns"]
        Bias["bias<br/>Bias term"]
    end
    
    subgraph "Dense Features"
        TextDense["text_dense_features<br/>From featurizers"]
    end
    
    Token["CRFToken"] --> Low
    Token --> Title
    Token --> Upper
    Token --> Digit
    Token --> Prefix
    Token --> Suffix
    Token --> POS
    Token --> Pattern
    Token --> Bias
    Token --> TextDense
```

### Feature Configuration

Features are configured as a three-element array `[before, current, after]` specifying which features to use for the previous token, current token, and next token:

```yaml
pipeline:
  - name: CRFEntityExtractor
    # Feature configuration: [before, token, after]
    features: [
      # Features for previous token
      ["low", "title", "upper"],
      # Features for current token
      ["low", "bias", "prefix5", "prefix2", "suffix5", 
       "suffix3", "suffix2", "upper", "title", "digit", "pattern"],
      # Features for next token
      ["low", "title", "upper"]
    ]
    
    # BILOU tagging
    BILOU_flag: true
    
    # CRF training parameters
    max_iterations: 50
    L1_c: 0.1  # L1 regularization
    L2_c: 0.1  # L2 regularization
    
    # Dense featurizers to use
    featurizers: []  # Empty means use all available
```

### CRF Model Structure

The CRFEntityExtractor maintains separate CRF models for each entity attribute:

```mermaid
graph TB
    Tokens["Input Tokens"]
    
    subgraph "Feature Extraction"
        Extract["_convert_to_crf_tokens<br/>rasa/nlu/extractors/crf_entity_extractor.py:395-475"]
        Features["CRFToken objects<br/>text, pos_tag, pattern,<br/>dense_features"]
    end
    
    subgraph "CRF Models"
        TypeCRF["entity_taggers[ENTITY_ATTRIBUTE_TYPE]<br/>sklearn_crfsuite.CRF"]
        RoleCRF["entity_taggers[ENTITY_ATTRIBUTE_ROLE]<br/>sklearn_crfsuite.CRF"]
        GroupCRF["entity_taggers[ENTITY_ATTRIBUTE_GROUP]<br/>sklearn_crfsuite.CRF"]
    end
    
    subgraph "Prediction"
        Predict["_predict_entities<br/>rasa/nlu/extractors/crf_entity_extractor.py:555-592"]
        Entities["Extracted Entities<br/>with type, role, group"]
    end
    
    Tokens --> Extract
    Extract --> Features
    
    Features --> TypeCRF
    Features --> RoleCRF
    Features --> GroupCRF
    
    TypeCRF --> Predict
    RoleCRF --> Predict
    GroupCRF --> Predict
    
    Predict --> Entities
```

### Training Process

The CRF training process:

1. **Token Conversion** - [rasa/nlu/extractors/crf_entity_extractor.py:395-448]()
   - Converts training messages to `CRFToken` objects
   - Extracts dense features from featurizers
   - Retrieves POS tags if SpaCy is used
   - Applies BILOU schema if enabled

2. **Label Generation** - [rasa/nlu/extractors/crf_entity_extractor.py:449-475]()
   - Creates entity tag labels for each token
   - Handles entity attributes (type, role, group)
   - Orders attributes according to `crf_order`: `[ENTITY_ATTRIBUTE_TYPE, ENTITY_ATTRIBUTE_ROLE, ENTITY_ATTRIBUTE_GROUP]`

3. **CRF Training** - [rasa/nlu/extractors/crf_entity_extractor.py:281-325]()
   - Trains separate CRF model for each entity attribute
   - Uses sklearn-crfsuite library
   - Applies L1 and L2 regularization

4. **Model Persistence** - [rasa/nlu/extractors/crf_entity_extractor.py:327-349]()
   - Saves each CRF model separately
   - Stores configuration and entity tag mappings

### Feature Functions

The mapping between feature names and extraction functions: [rasa/nlu/extractors/crf_entity_extractor.py:119-142]()

```python
function_dict: Dict[Text, Callable[[CRFToken], Any]] = {
    CRFEntityExtractorOptions.LOW: lambda crf_token: crf_token.text.lower(),
    CRFEntityExtractorOptions.TITLE: lambda crf_token: crf_token.text.istitle(),
    CRFEntityExtractorOptions.PREFIX5: lambda crf_token: crf_token.text[:5],
    CRFEntityExtractorOptions.SUFFIX2: lambda crf_token: crf_token.text[-2:],
    CRFEntityExtractorOptions.UPPER: lambda crf_token: crf_token.text.isupper(),
    CRFEntityExtractorOptions.DIGIT: lambda crf_token: crf_token.text.isdigit(),
    CRFEntityExtractorOptions.POS: lambda crf_token: crf_token.pos_tag,
    CRFEntityExtractorOptions.PATTERN: lambda crf_token: crf_token.pattern,
    # ... more features
}
```

**Sources:** [rasa/nlu/extractors/crf_entity_extractor.py:1-114](), [rasa/nlu/extractors/crf_entity_extractor.py:119-475](), [rasa/nlu/extractors/crf_entity_extractor.py:555-592]()

## Other Entity Extractors

In addition to DIET and CRF, Rasa provides several specialized entity extractors:

### RegexEntityExtractor

Extracts entities using regular expression patterns defined in training data or configuration.

- **Pattern Matching** - Uses compiled regex patterns
- **Fast Execution** - No ML training required
- **Use Cases** - Email addresses, phone numbers, IDs, structured formats

Configuration:
```yaml
pipeline:
  - name: RegexEntityExtractor
    # Use lookup tables to generate regexes
    use_lookup_tables: true
    # Use regexes defined in NLU training data
    use_regexes: true
    # Case sensitive matching
    case_sensitive: false
```

### SpacyEntityExtractor

Leverages pre-trained SpaCy models for entity extraction.

- **Pre-trained Models** - Uses SpaCy's named entity recognition
- **Multiple Languages** - Supports all SpaCy language models
- **No Training Required** - Works out-of-the-box
- **Entity Types** - PERSON, ORG, GPE, DATE, etc.

Configuration:
```yaml
pipeline:
  - name: SpacyNLP
    model: "en_core_web_md"
  - name: SpacyEntityExtractor
    dimensions: ["PERSON", "ORG", "GPE"]
```

### DucklingEntityExtractor

Extracts structured entities like dates, times, numbers, currencies using the Duckling library.

- **Structured Data** - Dates, times, numbers, amounts, durations
- **Normalization** - Converts to standard formats
- **Language Support** - Multiple languages
- **External Service** - Requires Duckling HTTP server

Configuration:
```yaml
pipeline:
  - name: DucklingEntityExtractor
    url: "http://localhost:8000"
    dimensions: ["time", "number", "amount-of-money", "distance"]
```

**Sources:** [docs/docs/components.mdx:1-1000](), [rasa/nlu/extractors/]()

## Entity Synonym Mapping

The `EntitySynonymMapper` normalizes entity values by mapping different phrasings to canonical forms.

### Purpose

Entity synonym mapping addresses the problem where the same concept can be expressed in multiple ways:
- "New York", "NYC", "New York City" → "New York"
- "tomorrow", "next day" → (same date value)
- "5", "five" → "5"

### Implementation

```mermaid
graph TB
    TrainingData["Training Data<br/>Synonyms defined"]
    BuildMap["_load_synonyms<br/>rasa/nlu/extractors/entity_synonyms.py"]
    
    subgraph "Synonym Storage"
        SynonymMap["EntitySynonymMapper.synonyms<br/>Dict[Text, Text]"]
    end
    
    Entities["Extracted Entities<br/>Original values"]
    Replace["_replace_synonyms<br/>rasa/nlu/extractors/entity_synonyms.py:73-91"]
    Normalized["Entities<br/>Normalized values"]
    
    TrainingData --> BuildMap
    BuildMap --> SynonymMap
    
    Entities --> Replace
    SynonymMap --> Replace
    Replace --> Normalized
```

### Configuration and Usage

Synonyms can be defined in NLU training data:

```yaml
nlu:
  - synonym: New York
    examples: |
      - NYC
      - New York City
      - Big Apple
      
  - intent: search_location
    examples: |
      - I want to fly to [NYC](city)
      - Book flight to [New York](city)
```

Pipeline configuration:
```yaml
pipeline:
  # Entity extractors come first
  - name: DIETClassifier
  - name: RegexEntityExtractor
  
  # EntitySynonymMapper should be last
  - name: EntitySynonymMapper
```

### Synonym Replacement Process

The replacement process: [rasa/nlu/extractors/entity_synonyms.py:73-91]()

1. Iterates through all entities in the message
2. Looks up the entity value (case-insensitive) in the synonym map
3. Replaces the value with the canonical form if found
4. Preserves other entity attributes (start, end, role, group)

**Sources:** [rasa/nlu/extractors/entity_synonyms.py:1-120](), [docs/docs/nlu-training-data.mdx:1-500]()

## Split Entities by Comma

Rasa can automatically split entity values that contain commas into separate entity instances. This is useful for lists like ingredients or items.

### Configuration

The feature can be configured globally or per entity type:

```yaml
# Global setting
pipeline:
  - name: DIETClassifier
    split_entities_by_comma: true

# Per entity type
pipeline:
  - name: DIETClassifier
    split_entities_by_comma:
      ingredients: true    # Split "apple, banana, orange"
      address: false       # Don't split "123 Main St, Apt 4"
      description: false
```

### Implementation

The configuration is processed by `init_split_entities`: [rasa/utils/train_utils.py:555-572]()

```python
def init_split_entities(
    split_entities_config: Union[bool, Dict[Text, Any]], 
    default_split_entity: bool
) -> Dict[Text, bool]:
    """Initialise the behaviour for splitting entities by comma.
    
    Returns:
        Defines desired behaviour for splitting specific entity types and
        default behaviour for splitting any entity types for which no behaviour
        is defined.
    """
    if isinstance(split_entities_config, bool):
        # All entities will be split according to split_entities_config
        split_entities_config = {SPLIT_ENTITIES_BY_COMMA: split_entities_config}
    else:
        # All entities not named in split_entities_config will be split
        # according to default_split_entity
        split_entities_config[SPLIT_ENTITIES_BY_COMMA] = default_split_entity
    return split_entities_config
```

Both `DIETClassifier` and `TEDPolicy` support this feature:
- [rasa/nlu/classifiers/diet_classifier.py:337-340]()
- [rasa/core/policies/ted_policy.py:367-369]()

**Sources:** [rasa/utils/train_utils.py:555-572](), [rasa/nlu/classifiers/diet_classifier.py:337-340](), [rasa/core/policies/ted_policy.py:367-369]()

## Training and Prediction Flow

### Training Flow

The entity extraction training process integrates with the NLU pipeline:

```mermaid
graph TB
    RawData["Training Data<br/>NLU YAML files"]
    
    subgraph "Data Preparation"
        Parse["Load and Parse<br/>TrainingData object"]
        ApplyBILOU["Apply BILOU Schema<br/>bilou_utils.apply_bilou_schema"]
        TagSpec["Create EntityTagSpec<br/>_create_entity_tag_specs"]
    end
    
    subgraph "Feature Extraction"
        Tokenize["Tokenization<br/>WhitespaceTokenizer<br/>SpacyTokenizer"]
        Featurize["Featurization<br/>CountVectors<br/>SpacyFeaturizer"]
    end
    
    subgraph "Model Training"
        PrepData["Prepare Model Data<br/>_create_model_data"]
        TrainDIET["Train DIET<br/>Transformer + CRF"]
        TrainCRF["Train CRF<br/>sklearn-crfsuite"]
    end
    
    Persist["Persist Models<br/>ModelStorage"]
    
    RawData --> Parse
    Parse --> ApplyBILOU
    ApplyBILOU --> TagSpec
    TagSpec --> Tokenize
    Tokenize --> Featurize
    Featurize --> PrepData
    PrepData --> TrainDIET
    PrepData --> TrainCRF
    TrainDIET --> Persist
    TrainCRF --> Persist
```

Key steps:

1. **Load Training Data** - Parse YAML files into `TrainingData` object
2. **Apply BILOU** - If enabled, convert entity annotations to BILOU format
3. **Create Tag Specs** - Build mappings between entity tags and IDs
4. **Tokenize** - Split text into tokens
5. **Featurize** - Extract features from tokens
6. **Prepare Model Data** - Convert features to tensors/matrices
7. **Train Models** - Train DIET and/or CRF models
8. **Persist** - Save trained models and configurations

### Prediction Flow

During inference, entities are extracted and added to the message:

```mermaid
graph TB
    UserMsg["User Message<br/>'Book flight to NYC tomorrow'"]
    
    subgraph "NLU Pipeline Processing"
        Tokenize["Tokenization<br/>tokens created"]
        Featurize["Featurization<br/>features added"]
        Extract["Entity Extraction"]
    end
    
    subgraph "Entity Extraction Components"
        DIET["DIET.process<br/>Transformer + CRF prediction"]
        CRF["CRF.process<br/>Feature-based prediction"]
        Regex["Regex.process<br/>Pattern matching"]
        Spacy["Spacy.process<br/>Pre-trained NER"]
    end
    
    subgraph "Post-Processing"
        Convert["entity_label_to_tags<br/>Convert IDs to tags"]
        Synonyms["EntitySynonymMapper<br/>Normalize values"]
    end
    
    Output["Message with Entities<br/>[NYC (city), tomorrow (date)]"]
    
    UserMsg --> Tokenize
    Tokenize --> Featurize
    Featurize --> Extract
    
    Extract --> DIET
    Extract --> CRF
    Extract --> Regex
    Extract --> Spacy
    
    DIET --> Convert
    CRF --> Convert
    Regex --> Convert
    Spacy --> Convert
    
    Convert --> Synonyms
    Synonyms --> Output
```

The conversion from model predictions to entities is handled by `entity_label_to_tags`: [rasa/utils/train_utils.py:251-294]()

```python
def entity_label_to_tags(
    model_predictions: Dict[Text, Any],
    entity_tag_specs: List["EntityTagSpec"],
    bilou_flag: bool = False,
    prediction_index: int = 0,
) -> Tuple[Dict[Text, List[Text]], Dict[Text, List[float]]]:
    """Convert the output predictions for entities to the actual entity tags.
    
    Args:
        model_predictions: the output predictions using the entity tag indices
        entity_tag_specs: the entity tag specifications
        bilou_flag: if 'True', the BILOU tagging schema was used
        prediction_index: the index in the batch of predictions
            to use for entity extraction
    
    Returns:
        A map of entity tag type to actual entity tags and confidences.
    """
    predicted_tags = {}
    confidence_values = {}
    
    for tag_spec in entity_tag_specs:
        predictions = model_predictions[f"e_{tag_spec.tag_name}_ids"]
        confidences = model_predictions[f"e_{tag_spec.tag_name}_scores"]
        
        confidences = [float(c) for c in confidences[prediction_index]]
        tags = [tag_spec.ids_to_tags[p] for p in predictions[prediction_index]]
        
        if bilou_flag:
            # Ensure BILOU consistency
            tags, confidences = bilou_utils.ensure_consistent_bilou_tagging(
                tags, confidences
            )
        
        predicted_tags[tag_spec.tag_name] = tags
        confidence_values[tag_spec.tag_name] = confidences
    
    return predicted_tags, confidence_values
```

**Sources:** [rasa/nlu/classifiers/diet_classifier.py:835-873](), [rasa/nlu/extractors/crf_entity_extractor.py:239-325](), [rasa/utils/train_utils.py:251-294]()

## Entity Extraction in TEDPolicy

In addition to NLU-based entity extraction, the `TEDPolicy` can also extract entities from user utterances during dialogue. This enables end-to-end learning where the policy predicts both the next action and entities from the conversation context.

### Architecture Integration

```mermaid
graph TB
    UserUtterance["User Utterance<br/>in dialogue"]
    
    subgraph "TEDPolicy Processing"
        Featurize["Featurize Dialogue State<br/>tracker_featurizers"]
        DialogueTransformer["Dialogue Transformer<br/>Multi-layer encoder"]
        UserTransformer["User Text Transformer<br/>Processes user utterance"]
    end
    
    subgraph "Dual Outputs"
        ActionPred["Action Prediction<br/>Next dialogue action"]
        EntityPred["Entity Prediction<br/>CRF layer on user text"]
    end
    
    EntitiesAdded["EntitiesAdded Event<br/>Added to tracker"]
    
    UserUtterance --> Featurize
    Featurize --> DialogueTransformer
    Featurize --> UserTransformer
    
    DialogueTransformer --> ActionPred
    UserTransformer --> EntityPred
    
    EntityPred --> EntitiesAdded
```

Configuration: [rasa/core/policies/ted_policy.py:328-344]()

```yaml
policies:
  - name: TEDPolicy
    # Enable entity recognition in dialogue
    entity_recognition: true
    
    # Use BILOU tagging
    BILOU_flag: true
    
    # Split comma-separated entities
    split_entities_by_comma: true
```

The TEDPolicy creates entity tag specifications similar to DIET: [rasa/core/policies/ted_policy.py:632-637]()

This allows the policy to extract entities from user messages within the dialogue context, which is useful for:
- Correcting entities based on dialogue history
- Extracting entities in multi-turn conversations
- End-to-end learning of dialogue and entity extraction

**Sources:** [rasa/core/policies/ted_policy.py:1-150](), [rasa/core/policies/ted_policy.py:328-344](), [rasa/core/policies/ted_policy.py:485-637]()

---

# Page: Response Selection

# Response Selection

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [rasa/core/policies/ted_policy.py](rasa/core/policies/ted_policy.py)
- [rasa/nlu/classifiers/diet_classifier.py](rasa/nlu/classifiers/diet_classifier.py)
- [rasa/nlu/classifiers/mitie_intent_classifier.py](rasa/nlu/classifiers/mitie_intent_classifier.py)
- [rasa/nlu/classifiers/sklearn_intent_classifier.py](rasa/nlu/classifiers/sklearn_intent_classifier.py)
- [rasa/nlu/extractors/crf_entity_extractor.py](rasa/nlu/extractors/crf_entity_extractor.py)
- [rasa/nlu/extractors/mitie_entity_extractor.py](rasa/nlu/extractors/mitie_entity_extractor.py)
- [rasa/nlu/extractors/spacy_entity_extractor.py](rasa/nlu/extractors/spacy_entity_extractor.py)
- [rasa/nlu/selectors/response_selector.py](rasa/nlu/selectors/response_selector.py)
- [rasa/utils/tensorflow/constants.py](rasa/utils/tensorflow/constants.py)
- [rasa/utils/tensorflow/crf.py](rasa/utils/tensorflow/crf.py)
- [rasa/utils/tensorflow/data_generator.py](rasa/utils/tensorflow/data_generator.py)
- [rasa/utils/tensorflow/layers.py](rasa/utils/tensorflow/layers.py)
- [rasa/utils/tensorflow/model_data.py](rasa/utils/tensorflow/model_data.py)
- [rasa/utils/tensorflow/model_data_utils.py](rasa/utils/tensorflow/model_data_utils.py)
- [rasa/utils/tensorflow/models.py](rasa/utils/tensorflow/models.py)
- [rasa/utils/tensorflow/rasa_layers.py](rasa/utils/tensorflow/rasa_layers.py)
- [rasa/utils/tensorflow/transformer.py](rasa/utils/tensorflow/transformer.py)
- [rasa/utils/train_utils.py](rasa/utils/train_utils.py)
- [tests/nlu/classifiers/test_diet_classifier.py](tests/nlu/classifiers/test_diet_classifier.py)
- [tests/nlu/classifiers/test_sklearn_classifier.py](tests/nlu/classifiers/test_sklearn_classifier.py)
- [tests/nlu/extractors/test_crf_entity_extractor.py](tests/nlu/extractors/test_crf_entity_extractor.py)
- [tests/nlu/selectors/test_selectors.py](tests/nlu/selectors/test_selectors.py)
- [tests/utils/tensorflow/test_rasa_layers.py](tests/utils/tensorflow/test_rasa_layers.py)
- [tests/utils/test_train_utils.py](tests/utils/test_train_utils.py)

</details>



## Purpose and Scope

This page documents the ResponseSelector component in Rasa's NLU pipeline, which handles retrieval-based response prediction for FAQ-style intents and other retrieval use cases. The ResponseSelector uses supervised embeddings to match user messages with appropriate responses from a predefined set.

For information about general intent classification, see [DIET Classifier](#3.2). For entity extraction capabilities, see [Entity Extraction](#3.3).

## Overview

The `ResponseSelector` is a specialized NLU component that extends the DIET (Dual Intent and Entity Transformer) architecture to select appropriate responses for user messages. Unlike standard intent classification which predicts intent labels, response selection maps user inputs directly to specific response templates, making it ideal for FAQ handling and chitchat scenarios.

**Key Characteristics:**
- Embeds both user inputs and response candidates in a shared semantic space
- Uses similarity-based selection to find the best matching response
- Provides ranking of candidate responses with confidence scores
- Supports training on either response text directly or intent-response keys
- Can be specialized to a single retrieval intent or handle all retrieval intents

**Sources:** [rasa/nlu/selectors/response_selector.py:1-130]()

## Component Architecture

### Class Hierarchy

```mermaid
graph TB
    GraphComponent["GraphComponent<br/>(Engine Interface)"]
    IntentClassifier["IntentClassifier<br/>(Base Classifier)"]
    DIETClassifier["DIETClassifier<br/>(Multi-task NLU Model)"]
    ResponseSelector["ResponseSelector<br/>(Response Selection)"]
    
    GraphComponent --> DIETClassifier
    IntentClassifier --> DIETClassifier
    DIETClassifier --> ResponseSelector
    
    RasaModel["RasaModel<br/>(TensorFlow Base)"]
    DIET["DIET<br/>(Transformer Architecture)"]
    DIET2BOW["DIET2BOW<br/>(Intent-Response Key Labels)"]
    DIET2DIET["DIET2DIET<br/>(Text-as-Label Training)"]
    
    RasaModel --> DIET
    DIET --> DIET2BOW
    DIET --> DIET2DIET
    
    ResponseSelector -.->|uses| DIET2BOW
    ResponseSelector -.->|uses| DIET2DIET
```

The `ResponseSelector` class at [rasa/nlu/selectors/response_selector.py:113-591]() inherits from `DIETClassifier`, which provides the underlying transformer-based neural architecture. The key distinction is that ResponseSelector is configured specifically for response selection tasks rather than general intent/entity classification.

**Sources:** [rasa/nlu/selectors/response_selector.py:113-135](), [rasa/nlu/classifiers/diet_classifier.py:126-144]()

### Model Architecture Selection

```mermaid
graph LR
    Config["Configuration"]
    UseTextAsLabel{"use_text_as_label?"}
    
    Config --> UseTextAsLabel
    UseTextAsLabel -->|True| DIET2DIET["DIET2DIET Model<br/>Labels: Response Text"]
    UseTextAsLabel -->|False| DIET2BOW["DIET2BOW Model<br/>Labels: Intent-Response Keys"]
    
    DIET2DIET --> SharedEmbedding["Shared Embedding Space<br/>Input Text + Response Text"]
    DIET2BOW --> BagOfWords["Bag-of-Words Encoding<br/>Intent-Response Keys"]
```

The model class is determined by the `use_text_as_label` configuration parameter at [rasa/nlu/selectors/response_selector.py:334-341]():

- **`DIET2BOW`**: Default mode where labels are intent-response keys (e.g., `"chitchat/ask_weather"`)
- **`DIET2DIET`**: Alternative mode where labels are actual response texts (e.g., `"It's sunny where I live"`)

**Sources:** [rasa/nlu/selectors/response_selector.py:334-341](), [rasa/nlu/selectors/response_selector.py:343-345]()

## Retrieval Intents

Retrieval intents are a special type of intent designed for FAQ and chitchat scenarios where multiple sub-intents share similar structure but have different specific responses.

### Intent Naming Convention

Retrieval intents follow the pattern: `<retrieval_intent>/<sub_intent>`

Example:
- `faq/what_is_rasa`
- `faq/pricing`
- `chitchat/ask_weather`
- `chitchat/ask_name`

### Retrieval Intent Processing

```mermaid
graph TB
    TrainingData["Training Data<br/>NLU Examples"]
    Filter{"retrieval_intent<br/>configured?"}
    
    TrainingData --> ExtractIntents["Extract All Retrieval Intents<br/>Store in all_retrieval_intents"]
    ExtractIntents --> Filter
    
    Filter -->|Specific Intent| FilterData["Filter to Single Intent<br/>e.g., only 'faq' examples"]
    Filter -->|None/All| UseAll["Use All Retrieval Intents<br/>Train on combined data"]
    
    FilterData --> CreateLabels["Create Label Mappings"]
    UseAll --> CreateLabels
    
    CreateLabels --> UseTextFlag{"use_text_as_label?"}
    UseTextFlag -->|False| IntentResponseKey["Labels: Intent-Response Keys<br/>e.g., 'faq/pricing'"]
    UseTextFlag -->|True| ResponseText["Labels: Response Texts<br/>e.g., 'Our pricing starts at...'"]
```

The component processes retrieval intents at [rasa/nlu/selectors/response_selector.py:443-465]():

1. **Collect all retrieval intents** from training data
2. **Filter by `retrieval_intent`** parameter if specified (or use all)
3. **Map to appropriate labels** based on `use_text_as_label` setting

**Sources:** [rasa/nlu/selectors/response_selector.py:443-465](), [rasa/nlu/selectors/response_selector.py:466-492]()

## Training Process

### Data Preprocessing

```mermaid
graph TB
    RawData["Training Data"]
    PreprocessStart["preprocess_train_data()"]
    
    RawData --> PreprocessStart
    
    PreprocessStart --> CollectIntents["Collect All Retrieval Intents<br/>all_retrieval_intents list"]
    CollectIntents --> FilterStep{"retrieval_intent<br/>parameter set?"}
    
    FilterStep -->|Yes| FilterExamples["Filter to Specific Intent<br/>filter_training_examples()"]
    FilterStep -->|No| UseAllExamples["Use All Retrieval Examples"]
    
    FilterExamples --> DetermineAttribute["Determine Label Attribute"]
    UseAllExamples --> DetermineAttribute
    
    DetermineAttribute --> LabelType{"use_text_as_label?"}
    LabelType -->|True| UseResponse["attribute = RESPONSE<br/>Raw response text"]
    LabelType -->|False| UseIntentKey["attribute = INTENT_RESPONSE_KEY<br/>Intent-response keys"]
    
    UseResponse --> CreateMapping["Create Label-ID Mapping<br/>_label_id_index_mapping()"]
    UseIntentKey --> CreateMapping
    
    CreateMapping --> CreateLabelData["Create Label Embeddings<br/>_create_label_data()"]
    CreateLabelData --> CreateModelData["Create Model Data<br/>_create_model_data()"]
    
    CreateModelData --> CheckDimensions["Check Input Dimensions<br/>_check_input_dimension_consistency()"]
    CheckDimensions --> ReturnData["Return RasaModelData"]
```

The preprocessing flow at [rasa/nlu/selectors/response_selector.py:443-492]() prepares data for training:

| Step | Method | Purpose |
|------|--------|---------|
| 1 | `preprocess_train_data()` | Entry point for data preparation |
| 2 | `filter_training_examples()` | Filter to specific retrieval intent if configured |
| 3 | `_label_id_index_mapping()` | Create mapping from label strings to numeric IDs |
| 4 | `_create_label_data()` | Generate embeddings for response labels |
| 5 | `_create_model_data()` | Convert examples to model-ready tensors |

**Sources:** [rasa/nlu/selectors/response_selector.py:443-492]()

### Configuration Parameters

The ResponseSelector inherits most configuration from DIETClassifier but has specific defaults and constraints:

```python
# Key ResponseSelector-specific parameters
{
    "retrieval_intent": None,           # Specific intent or None for all
    "use_text_as_label": False,         # Use response text vs keys
    "transformer_size": None,           # Auto-set if using transformer
    "num_transformer_layers": 0,        # Default: no transformer
    "hidden_layers_sizes": {            # Large hidden layers by default
        TEXT: [256, 128],
        LABEL: [256, 128]
    },
    "ranking_length": 10,               # Top-10 responses returned
    # Forced parameters (cannot be changed)
    "intent_classification": True,      # Always enabled
    "entity_recognition": False,        # Always disabled
    "bilou_flag": None                  # Not used
}
```

Configuration validation occurs at [rasa/nlu/selectors/response_selector.py:421-427]():

**Sources:** [rasa/nlu/selectors/response_selector.py:138-266](), [rasa/nlu/selectors/response_selector.py:299-321]()

### Transformer Configuration

When using transformers (`num_transformer_layers > 0`), the component performs automatic configuration adjustments:

```mermaid
graph TB
    CheckTransformer{"num_transformer_layers > 0?"}
    
    CheckTransformer -->|Yes| CheckHidden["Check hidden_layers_sizes"]
    CheckTransformer -->|No| NoAdjustment["Use Default Config"]
    
    CheckHidden --> IsDefault{"At default value?"}
    IsDefault -->|Yes| WarnDefault["Warn: Recommend<br/>disabling hidden layers"]
    IsDefault -->|No| WarnCustom["Warn: Custom hidden layers<br/>with transformer"]
    
    WarnDefault --> CheckSize["Check transformer_size"]
    WarnCustom --> CheckSize
    
    CheckSize --> IsNone{"transformer_size<br/>is None?"}
    IsNone -->|Yes| SetDefault["Set to DEFAULT_TRANSFORMER_SIZE<br/>transformer_size = 256"]
    IsNone -->|No| UseConfig["Use Configured Size"]
    
    SetDefault --> Continue["Continue Training"]
    UseConfig --> Continue
```

The transformer validation logic at [rasa/nlu/selectors/response_selector.py:408-419]() ensures proper configuration:

1. **Warns if hidden layers not disabled** with transformer enabled
2. **Auto-sets `transformer_size`** to 256 if not specified
3. **Recommends `hidden_layers_sizes = {TEXT: [], LABEL: []}`** for best results

**Sources:** [rasa/nlu/selectors/response_selector.py:347-419]()

## Prediction Process

### Response Selection Flow

```mermaid
graph TB
    Message["User Message"]
    Process["process()"]
    
    Message --> Process
    Process --> Predict["_predict()<br/>Run model inference"]
    
    Predict --> PredictLabel["_predict_label()<br/>Get top predictions"]
    PredictLabel --> TopLabel["Top Label"]
    PredictLabel --> Ranking["Label Ranking<br/>(top N responses)"]
    
    TopLabel --> ResolveKey["_resolve_intent_response_key()<br/>Map to actual response key"]
    
    ResolveKey --> LookupResponses["Lookup Responses<br/>from self.responses dict"]
    
    LookupResponses --> Found{"Responses<br/>found?"}
    Found -->|No| Fallback["Use Fallback<br/>response = label key"]
    Found -->|Yes| UseResponses["Use Actual Responses"]
    
    Fallback --> FormatRanking["Format Ranking Items<br/>Add intent_response_key"]
    UseResponses --> FormatRanking
    
    FormatRanking --> BuildPrediction["Build Prediction Dict<br/>response, ranking, utter_action"]
    
    BuildPrediction --> SelectorKey{"retrieval_intent<br/>specified?"}
    SelectorKey -->|Yes| UseIntent["selector_key = retrieval_intent"]
    SelectorKey -->|No| UseDefault["selector_key = 'default'"]
    
    UseIntent --> SetProperty["Set RESPONSE_SELECTOR_PROPERTY_NAME<br/>on message"]
    UseDefault --> SetProperty
```

The prediction flow at [rasa/nlu/selectors/response_selector.py:520-591]() performs the following:

| Step | Location | Description |
|------|----------|-------------|
| Model Inference | `_predict()` | Run trained model on message features |
| Label Prediction | `_predict_label()` | Convert similarities to ranked labels |
| Key Resolution | `_resolve_intent_response_key()` | Map predicted label to response key |
| Response Lookup | `self.responses.get()` | Retrieve actual response templates |
| Message Annotation | `_set_message_property()` | Attach results to message object |

**Sources:** [rasa/nlu/selectors/response_selector.py:520-591]()

### Label Resolution

The label resolution mechanism at [rasa/nlu/selectors/response_selector.py:494-518]() handles two scenarios:

```mermaid
graph TB
    PredictedLabel["Predicted Label"]
    Resolve["_resolve_intent_response_key()"]
    
    PredictedLabel --> Resolve
    Resolve --> CheckDirect{"Label matches<br/>response key?"}
    
    CheckDirect -->|Yes| ReturnKey["Return Key Directly"]
    CheckDirect -->|No| LoopResponses["Loop Through All Responses"]
    
    LoopResponses --> CheckText{"Response text<br/>matches label?"}
    CheckText -->|Yes| ReturnCorrespondingKey["Return Corresponding Key"]
    CheckText -->|No| NextResponse["Check Next Response"]
    
    NextResponse --> LoopResponses
    ReturnCorrespondingKey --> ConvertKey["Convert to Intent-Response Key<br/>template_key_to_intent_response_key()"]
    ReturnKey --> ConvertKey
```

This two-stage lookup handles both `use_text_as_label` modes:
- **Direct match**: Label is already an intent-response key
- **Text match**: Label is response text, find corresponding key

**Sources:** [rasa/nlu/selectors/response_selector.py:494-518]()

### Message Property Structure

The final prediction is stored in the message under `RESPONSE_SELECTOR_PROPERTY_NAME` with this structure:

```python
{
    "all_retrieval_intents": ["chitchat", "faq"],  # All retrieval intents in training
    "<selector_key>": {                             # "default" or specific intent name
        "response": {
            "responses": [...],                     # Actual response templates
            "confidence": 0.95,                     # Top prediction confidence
            "intent_response_key": "chitchat/ask_weather",
            "utter_action": "utter_chitchat/ask_weather",
            "template_name": "utter_chitchat/ask_weather"
        },
        "ranking": [                                # Top N predictions
            {
                "confidence": 0.95,
                "intent_response_key": "chitchat/ask_weather"
            },
            {
                "confidence": 0.87,
                "intent_response_key": "chitchat/ask_name"
            },
            # ... up to ranking_length items
        ]
    }
}
```

**Sources:** [rasa/nlu/selectors/response_selector.py:429-441](), [rasa/nlu/selectors/response_selector.py:564-588](), [rasa/nlu/constants.py:86-93]()

## Model Classes

### DIET Architecture Variants

The ResponseSelector uses specialized DIET model variants defined in the codebase:

```mermaid
graph TB
    subgraph "Base Architecture"
        RasaModel["RasaModel<br/>TensorFlow Base Class"]
        TransformerRasaModel["TransformerRasaModel<br/>Transformer-specific Base"]
        DIET["DIET<br/>Shared Transformer + Embedding"]
    end
    
    subgraph "ResponseSelector Models"
        DIET2BOW["DIET2BOW<br/>Intent-Response Key Mode"]
        DIET2DIET["DIET2DIET<br/>Text-as-Label Mode"]
    end
    
    RasaModel --> TransformerRasaModel
    TransformerRasaModel --> DIET
    DIET --> DIET2BOW
    DIET --> DIET2DIET
    
    DIET2BOW --> BOWLogic["Encode labels as<br/>one-hot or pre-computed features"]
    DIET2DIET --> TextLogic["Encode labels as<br/>dense text embeddings"]
```

The model class selection at [rasa/nlu/selectors/response_selector.py:334-341]() determines which architecture to use based on configuration.

**Key Differences:**

| Aspect | DIET2BOW | DIET2DIET |
|--------|----------|-----------|
| Label Type | Intent-response keys | Response text |
| Label Encoding | Bag-of-words or one-hot | Dense text embeddings |
| Use Case | Standard FAQ/chitchat | Similar response clustering |
| Training | Faster convergence | More flexible matching |

**Sources:** [rasa/nlu/selectors/response_selector.py:334-341]()

## Configuration Examples

### Basic FAQ Handler

```yaml
# Handles all retrieval intents together
- name: ResponseSelector
  epochs: 100
  # Uses default DIET2BOW with intent-response keys
```

### Specific Intent Selector

```yaml
# Specialized selector for FAQ only
- name: ResponseSelector
  retrieval_intent: faq
  epochs: 100
  ranking_length: 5
```

### Transformer-Based Selector

```yaml
# Uses transformer layers for better understanding
- name: ResponseSelector
  epochs: 100
  num_transformer_layers: 2
  transformer_size: 256
  hidden_layers_sizes:
    text: []      # Disable hidden layers with transformer
    label: []
```

### Text-as-Label Mode

```yaml
# Trains on actual response texts
- name: ResponseSelector
  use_text_as_label: true
  epochs: 100
  dense_dimension:
    text: 512
    label: 512
```

**Sources:** [rasa/nlu/selectors/response_selector.py:138-266]()

## Persistence and Loading

The ResponseSelector persists the following state:

```mermaid
graph TB
    Save["save()"]
    
    Save --> ModelWeights["Model Weights<br/>TensorFlow checkpoint"]
    Save --> Config["Component Config<br/>All parameters"]
    Save --> Mappings["index_label_id_mapping<br/>Label ID to string mapping"]
    Save --> RetrievalIntents["all_retrieval_intents<br/>List of intent names"]
    Save --> Responses["responses<br/>Response templates dict"]
    Save --> FeatureSizes["sparse_feature_sizes<br/>Feature dimensions"]
    
    Load["load()"]
    ModelWeights --> Load
    Config --> Load
    Mappings --> Load
    RetrievalIntents --> Load
    Responses --> Load
    FeatureSizes --> Load
    
    Load --> Reconstruct["Reconstruct ResponseSelector<br/>with all state"]
```

The persistence is handled by the parent `DIETClassifier` mechanisms with additional ResponseSelector-specific state at [rasa/nlu/selectors/response_selector.py:268-321]().

**Persisted State:**
- `index_label_id_mapping`: Maps numeric IDs back to label strings
- `all_retrieval_intents`: All retrieval intent names seen during training
- `responses`: Complete response template dictionary
- `sparse_feature_sizes`: Feature dimensions for incremental training
- Model weights and architecture (via TensorFlow)

**Sources:** [rasa/nlu/selectors/response_selector.py:268-321](), [rasa/nlu/classifiers/diet_classifier.py:1175-1246]()

## Integration with Pipeline

### Required Components

The ResponseSelector requires upstream featurization in the NLU pipeline:

```mermaid
graph LR
    Tokenizer["Tokenizer<br/>(WhitespaceTokenizer,<br/>SpacyTokenizer, etc.)"]
    Featurizer["Featurizer<br/>(CountVectorsFeaturizer,<br/>SpacyFeaturizer, etc.)"]
    ResponseSelector["ResponseSelector"]
    
    Tokenizer --> Featurizer
    Featurizer --> ResponseSelector
    
    Message["User Message"] --> Tokenizer
    ResponseSelector --> Annotated["Annotated Message<br/>with response selection"]
```

The required components are defined at [rasa/nlu/selectors/response_selector.py:132-135]():
- **Featurizer**: Must provide dense and/or sparse features for TEXT attribute

**Common Pipeline Configurations:**

| Tokenizer | Featurizer | Use Case |
|-----------|------------|----------|
| WhitespaceTokenizer | CountVectorsFeaturizer | Simple, fast FAQ |
| SpacyTokenizer | SpacyFeaturizer | Semantic understanding |
| WhitespaceTokenizer | LanguageModelFeaturizer | Pre-trained embeddings |

**Sources:** [rasa/nlu/selectors/response_selector.py:132-135](), [tests/nlu/selectors/test_selectors.py:178-181]()

## Testing and Evaluation

The ResponseSelector includes evaluation capabilities inherited from DIETClassifier:

```mermaid
graph TB
    TestData["Test Data"]
    Evaluate["evaluate()"]
    
    TestData --> Evaluate
    Evaluate --> PredictAll["Predict on All Examples"]
    
    PredictAll --> Metrics["Calculate Metrics"]
    Metrics --> Accuracy["Accuracy"]
    Metrics --> Precision["Precision per Intent"]
    Metrics --> Recall["Recall per Intent"]
    Metrics --> F1["F1 Score"]
    
    Accuracy --> Report["Evaluation Report"]
    Precision --> Report
    Recall --> Report
    F1 --> Report
    
    Report --> ConfusionMatrix["Confusion Matrix<br/>Intent vs Predicted"]
    Report --> ErrorAnalysis["Error Analysis<br/>Misclassified Examples"]
```

Key test scenarios from [tests/nlu/selectors/test_selectors.py]():

1. **Training with multiple retrieval intents** - Ensures selector handles multiple intent types
2. **Label resolution** - Tests both `use_text_as_label` modes correctly resolve to response keys
3. **Ranking length** - Validates top-N response ranking
4. **Model checkpointing** - Tests saving best model during training
5. **Transformer configuration** - Validates warning and auto-correction logic

**Sources:** [tests/nlu/selectors/test_selectors.py:225-300]()

---

# Page: Dialogue Policies

# Dialogue Policies

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [rasa/core/policies/ensemble.py](rasa/core/policies/ensemble.py)
- [rasa/core/policies/memoization.py](rasa/core/policies/memoization.py)
- [rasa/core/policies/policy.py](rasa/core/policies/policy.py)
- [rasa/core/policies/rule_policy.py](rasa/core/policies/rule_policy.py)
- [rasa/core/policies/ted_policy.py](rasa/core/policies/ted_policy.py)
- [rasa/nlu/classifiers/diet_classifier.py](rasa/nlu/classifiers/diet_classifier.py)
- [rasa/nlu/classifiers/mitie_intent_classifier.py](rasa/nlu/classifiers/mitie_intent_classifier.py)
- [rasa/nlu/classifiers/sklearn_intent_classifier.py](rasa/nlu/classifiers/sklearn_intent_classifier.py)
- [rasa/nlu/extractors/crf_entity_extractor.py](rasa/nlu/extractors/crf_entity_extractor.py)
- [rasa/nlu/extractors/mitie_entity_extractor.py](rasa/nlu/extractors/mitie_entity_extractor.py)
- [rasa/nlu/extractors/spacy_entity_extractor.py](rasa/nlu/extractors/spacy_entity_extractor.py)
- [rasa/nlu/selectors/response_selector.py](rasa/nlu/selectors/response_selector.py)
- [rasa/utils/tensorflow/constants.py](rasa/utils/tensorflow/constants.py)
- [rasa/utils/tensorflow/crf.py](rasa/utils/tensorflow/crf.py)
- [rasa/utils/tensorflow/data_generator.py](rasa/utils/tensorflow/data_generator.py)
- [rasa/utils/tensorflow/layers.py](rasa/utils/tensorflow/layers.py)
- [rasa/utils/tensorflow/model_data.py](rasa/utils/tensorflow/model_data.py)
- [rasa/utils/tensorflow/model_data_utils.py](rasa/utils/tensorflow/model_data_utils.py)
- [rasa/utils/tensorflow/models.py](rasa/utils/tensorflow/models.py)
- [rasa/utils/tensorflow/rasa_layers.py](rasa/utils/tensorflow/rasa_layers.py)
- [rasa/utils/tensorflow/transformer.py](rasa/utils/tensorflow/transformer.py)
- [rasa/utils/train_utils.py](rasa/utils/train_utils.py)
- [tests/core/policies/test_rule_policy.py](tests/core/policies/test_rule_policy.py)
- [tests/core/test_ensemble.py](tests/core/test_ensemble.py)
- [tests/core/test_policies.py](tests/core/test_policies.py)
- [tests/nlu/classifiers/test_diet_classifier.py](tests/nlu/classifiers/test_diet_classifier.py)
- [tests/nlu/classifiers/test_sklearn_classifier.py](tests/nlu/classifiers/test_sklearn_classifier.py)
- [tests/nlu/extractors/test_crf_entity_extractor.py](tests/nlu/extractors/test_crf_entity_extractor.py)
- [tests/nlu/selectors/test_selectors.py](tests/nlu/selectors/test_selectors.py)
- [tests/utils/tensorflow/test_rasa_layers.py](tests/utils/tensorflow/test_rasa_layers.py)
- [tests/utils/test_train_utils.py](tests/utils/test_train_utils.py)

</details>



Dialogue policies in Rasa are the components responsible for predicting the bot's next action based on the current state of the conversation. They serve as the decision-making layer in the conversational AI pipeline, determining what the bot should do next after a user message has been understood. For information about NLU components that process and understand user messages, see [NLU Components](#3).

## Overview

Policies analyze the conversation history (as represented by a dialogue tracker) and predict which action the bot should take next. Each policy implements a different approach to making this decision, from simple rule-based matching to complex machine learning algorithms.

```mermaid
flowchart TD
    subgraph "Policy Decision Flow"
        A["Dialogue Tracker"] --> B["Policy Ensemble"]
        B --> C{{"Policies"}}
        C --> D["RulePolicy"]
        C --> E["MemoizationPolicy"]
        C --> F["TEDPolicy"]
        C --> G["Other Policies..."]
        D --> H["Policy Predictions"]
        E --> H
        F --> H
        G --> H
        H --> I["Ensemble Selection"]
        I --> J["Final Action Prediction"]
    end
```

Sources:
- [rasa/core/policies/policy.py:93-489]()
- [rasa/core/policies/ensemble.py:64-126]()

## Policy Architecture

All dialogue policies inherit from the abstract `Policy` base class, which defines a common interface and shared functionality:

```mermaid
classDiagram
    class Policy {
        <<abstract>>
        +featurizer: TrackerFeaturizer
        +priority: int
        +train(trackers, domain): Resource
        +predict_action_probabilities(tracker, domain): PolicyPrediction
        #_prediction_states(tracker, domain): List[State]
        #_featurize_for_prediction(tracker, domain): Features
    }
    
    class MemoizationPolicy {
        +lookup: Dict[Text, Text]
        +recall(states, tracker, domain): Optional[Text]
        -_create_feature_key(states): Text
        -_create_lookup_from_states(): Dict
    }
    
    class AugmentedMemoizationPolicy {
        +recall(states, tracker, domain): Optional[Text]
        -_recall_using_truncation(): Optional[Text]
        -_strip_leading_events_until_action_executed(): Optional[Tracker] 
    }
    
    class RulePolicy {
        +lookup: Dict
        -_rules_sources: DefaultDict
        -_create_loop_unhappy_lookup_from_states(): Dict
        -_analyze_rules(): List[Text]
        -_check_rule_restriction()
        -_check_for_incomplete_rules()
    }
    
    class TEDPolicy {
        -model: TransformerNetwork
        -build_model()
        -preprocess_data()
        -tf_train(): TFModel
    }
    
    Policy <|-- MemoizationPolicy
    MemoizationPolicy <|-- AugmentedMemoizationPolicy
    Policy <|-- RulePolicy
    Policy <|-- TEDPolicy
```

### Policy Base Class

The `Policy` base class [rasa/core/policies/policy.py:93-489]() defines:

- Abstract methods:
  - `train`: Trains the policy on given dialogue examples
  - `predict_action_probabilities`: Predicts the next action based on conversation state

- Common functionality:
  - Featurization helpers for converting dialogue states into machine-readable features
  - Prediction output formatting
  - Persistence and loading capabilities

### Policy Prediction

When a policy predicts an action, it returns a `PolicyPrediction` object [rasa/core/policies/policy.py:492-615]() that contains:

- `probabilities`: Confidence scores for each possible action
- `policy_name`: Name of the policy making the prediction
- `policy_priority`: Priority value for conflict resolution
- `events`: Events to apply to the tracker (regardless of whether this policy "wins")
- `optional_events`: Events to apply only if this policy's prediction is selected
- `is_end_to_end_prediction`: Whether prediction used raw user text rather than interpreted intent
- `is_no_user_prediction`: Whether prediction is independent of user input

Sources:
- [rasa/core/policies/policy.py:93-489]()
- [rasa/core/policies/policy.py:492-615]()

## Core Policy Types

### Rule Policy

The `RulePolicy` [rasa/core/policies/rule_policy.py:99-829]() implements rule-based decision making using exact pattern matching:

- Capabilities:
  - Executes predefined rules for specific conversation patterns
  - Supports default action mappings for common intents (restart, back, session_start)
  - Handles loop (form) execution including unhappy paths
  - Enforces fallback behaviors

- Key features:
  - Creates lookups that map conversation states to actions
  - Enforces constraints on rules (e.g., max number of user inputs)
  - Checks for contradictions between rules and stories
  - Validates rule completeness for slots and active loops

- When to use:
  - For business logic that must always be followed
  - For implementing fallback behaviors
  - For form management
  - For handling specific intents in a deterministic way

```mermaid
flowchart TD
    A["Input: Tracker State"] --> B["Create Feature Key"]
    B --> C{"Match in Rules?"}
    C -->|Yes| D["Return Rule Action"]
    C -->|No| E{"Default Action Mapping?"}
    E -->|Yes| F["Return Default Action"]
    E -->|No| G{"Active Loop?"}
    G -->|Yes| H["Check Loop Rules"]
    G -->|No| I{"Enable Fallback?"}
    I -->|Yes| J["Return Fallback Action"]
    I -->|No| K["Return Default Scores"]
    H --> L["Return Loop Decision"]
    D --> M["Create Prediction"]
    F --> M
    J --> M
    K --> M
    L --> M
```

Sources:
- [rasa/core/policies/rule_policy.py:99-829]()
- [tests/core/policies/test_rule_policy.py:1-631]()

### Memoization Policy

The `MemoizationPolicy` [rasa/core/policies/memoization.py:45-188]() memorizes exact patterns from training dialogues:

- Capabilities:
  - Remembers conversation patterns from training data
  - Provides high-confidence predictions for exact matches
  - Uses a configurable history length to limit context

- Key features:
  - Creates a lookup dictionary mapping dialogue states to actions
  - Recalls actions based on exact state matches
  - Optimized for precision rather than recall
  - Can use NLU confidence as score

- When to use:
  - For conversations that should follow exact paths
  - For ensuring specific responses to critical dialogue patterns
  - As a fallback when more flexible policies are uncertain

```mermaid
flowchart TD
    A["Input: Tracker State"] --> B["Create Feature Key"]
    B --> C{"Key in Lookup?"}
    C -->|Yes| D["Return Memorized Action with Confidence 1.0"]
    C -->|No| E["Return Default Scores"]
    D --> F["Create PolicyPrediction"]
    E --> F
```

Sources:
- [rasa/core/policies/memoization.py:45-188]()
- [tests/core/test_policies.py:340-557]()

### Augmented Memoization Policy

The `AugmentedMemoizationPolicy` [rasa/core/policies/memoization.py:328-536]() extends the standard `MemoizationPolicy`:

- Capabilities:
  - Can match patterns even when some slots differ
  - Handles slot variations in conversation flows
  - More flexible than standard memoization

- Key features:
  - Uses "back to the future" approach to match partial states
  - Progressively truncates conversation history to find matches
  - Can recall turns from training dialogues even with additional slot information

- When to use:
  - For more flexible matching of training examples
  - When slots may vary but conversation flow should be similar
  - To reduce the number of training examples needed for different slot values

```mermaid
flowchart TD
    A["Input: Tracker State"] --> B["Standard Memoization Recall"]
    B -->|Match Found| C["Return Memorized Action"]
    B -->|No Match| D["Truncate History and Try Again"]
    D -->|Match Found| E["Return Truncated Match Action"]
    D -->|No Match| F["Return Default Scores"]
    C --> G["Create PolicyPrediction"]
    E --> G
    F --> G
```

Sources:
- [rasa/core/policies/memoization.py:328-536]()
- [tests/core/test_policies.py:637-804]()

### TED Policy

While not detailed in the provided files, the TED (Transformer Embedding Dialogue) Policy is an ML-based policy that uses transformer neural networks to predict the next action. It learns patterns from training data and can generalize to unseen conversations.

## Policy Ensemble

Since multiple policies can make different predictions for the same conversation state, Rasa uses a policy ensemble to determine the final action.

### Policy Prediction Ensemble

The `PolicyPredictionEnsemble` [rasa/core/policies/ensemble.py:64-126]() is an interface for policy ensembles:

```mermaid
classDiagram
    class PolicyPredictionEnsemble {
        <<abstract>>
        +combine_predictions(predictions, tracker, domain): PolicyPrediction
        +combine_predictions_from_kwargs(tracker, domain, **kwargs): PolicyPrediction
    }
    
    class DefaultPolicyPredictionEnsemble {
        +combine_predictions(predictions, tracker, domain): PolicyPrediction
        -_best_policy_prediction(predictions, tracker, domain): PolicyPrediction
        -_pick_best_policy(predictions): PolicyPrediction
    }
    
    PolicyPredictionEnsemble <|-- DefaultPolicyPredictionEnsemble
```

### Default Ensemble

The `DefaultPolicyPredictionEnsemble` [rasa/core/policies/ensemble.py:128-329]() implements a decision strategy:

1. Set probability of rejected actions to 0
2. Select the best prediction based on:
   - "No user" predictions (e.g., from forms) overrule all others
   - End-to-end predictions overrule intent-based predictions 
   - Higher confidence predictions win over lower confidence ones
   - With equal confidence, higher priority policy wins
3. Combine events from all policies with optional events from the winning policy
4. Add a featurization event if the prediction follows a user utterance

```mermaid
flowchart TD
    A["Input: List of PolicyPredictions"] --> B["Handle Rejected Actions"]
    B --> C{"Any 'No User' Predictions?"}
    C -->|Yes| D["Filter to No User Predictions"]
    C -->|No| E{"Any End-to-End Predictions?"}
    E -->|Yes| F["Filter to E2E Predictions"]
    E -->|No| G["Consider All Predictions"]
    D --> H["Select Best by Confidence and Priority"]
    F --> H
    G --> H
    H --> I["Collect Events from All Policies"]
    I --> J["Add Optional Events from Winner"]
    J --> K{"After User Utterance?"}
    K -->|Yes| L["Add Featurization Event"]
    K -->|No| M["Skip Featurization Event"]
    L --> N["Return Final PolicyPrediction"]
    M --> N
```

Sources:
- [rasa/core/policies/ensemble.py:64-126]()
- [rasa/core/policies/ensemble.py:128-329]()
- [tests/core/test_ensemble.py:1-223]()

## Training and Prediction Workflow

### Training Process

While each policy implements its own training logic, the general process is:

1. Filter training trackers based on supported data type (ML or rule-based)
2. Extract states and actions from trackers
3. Apply policy-specific training logic
4. Validate the trained policy (e.g., check for contradictions)
5. Persist the policy for later use

### Prediction Process

The prediction workflow involves:

1. Featurize the current tracker state
2. Each policy makes a prediction
3. The ensemble selects the best prediction
4. Events from the prediction are applied to the tracker
5. The predicted action is executed

```mermaid
sequenceDiagram
    participant Agent
    participant Tracker as DialogueStateTracker
    participant Policies as Individual Policies
    participant Ensemble as PolicyPredictionEnsemble
    participant ActionExecutor
    
    Agent->>Policies: predict_action_probabilities(tracker, domain)
    
    loop For each policy
        Policies->>Tracker: Get current state
        Policies->>Policies: Apply policy-specific logic
        Policies->>Policies: Create PolicyPrediction
    end
    
    Policies-->>Agent: List of PolicyPredictions
    Agent->>Ensemble: combine_predictions(predictions, tracker, domain)
    Ensemble->>Ensemble: Select best prediction
    Ensemble-->>Agent: Final PolicyPrediction
    
    Agent->>ActionExecutor: Run action from prediction
    ActionExecutor-->>Agent: Action result
    Agent->>Tracker: Apply events from prediction
```

Sources:
- [rasa/core/policies/policy.py:207-260]()
- [rasa/core/policies/ensemble.py:280-329]()

## Policy Configuration

Policies are configured in the Rasa configuration file (`config.yml`). Each policy has its own configuration options:

### Common Configuration Options

| Parameter | Description | Default |
|-----------|-------------|---------|
| `priority` | Policy priority for conflict resolution | Varies by policy |
| `max_history` | Maximum conversation history to consider | Varies by policy |

### Rule Policy Configuration

| Parameter | Description | Default |
|-----------|-------------|---------|
| `core_fallback_threshold` | Confidence threshold for fallback | 0.3 |
| `core_fallback_action_name` | Action to take on fallback | `action_default_fallback` |
| `enable_fallback_prediction` | Whether to predict fallback action | `true` |
| `restrict_rules` | Limit rules to one user input | `true` |
| `check_for_contradictions` | Check for conflicting rules | `true` |

### Memoization Policy Configuration

| Parameter | Description | Default |
|-----------|-------------|---------|
| `enable_feature_string_compression` | Compress features for storage | `true` |
| `use_nlu_confidence_as_score` | Use intent confidence as action score | `false` |

Sources:
- [rasa/core/policies/rule_policy.py:118-141]()
- [rasa/core/policies/memoization.py:66-74]()

## Conclusion

Dialogue policies are the decision-making components in Rasa that determine what action the bot should take next. By combining different policy types - from strict rule-based ones to flexible machine learning approaches - Rasa can handle a wide range of conversation scenarios while maintaining reliability in critical paths.

Understanding how each policy type works and how they're combined by the ensemble is crucial for designing effective conversational AI systems and debugging unexpected behaviors.

---

# Page: Policy System and Ensemble

# Policy System and Ensemble

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [rasa/core/policies/ensemble.py](rasa/core/policies/ensemble.py)
- [rasa/core/policies/memoization.py](rasa/core/policies/memoization.py)
- [rasa/core/policies/policy.py](rasa/core/policies/policy.py)
- [rasa/core/policies/rule_policy.py](rasa/core/policies/rule_policy.py)
- [tests/core/policies/test_rule_policy.py](tests/core/policies/test_rule_policy.py)
- [tests/core/test_ensemble.py](tests/core/test_ensemble.py)
- [tests/core/test_policies.py](tests/core/test_policies.py)

</details>



This page documents the core policy architecture in Rasa, including the base `Policy` class, the `PolicyPrediction` data structure, and the ensemble mechanism that combines predictions from multiple policies to select the next action.

For details on specific policy implementations, see:
- [Rule Policy](#4.2) - Deterministic rule-based predictions
- [TED Policy](#4.3) - Machine learning-based dialogue policy

For information about training policies and the training pipeline, see [Training Pipeline](#5.1).

---

## Overview

The policy system in Rasa is responsible for predicting the next action that the bot should execute given the current conversation state. The architecture consists of:

1. **Individual Policies** - Each policy independently analyzes the conversation history and produces action predictions
2. **Policy Ensemble** - Combines predictions from multiple policies using a selection algorithm
3. **Prediction Metadata** - Policies can attach events and diagnostic data to their predictions

All policies inherit from the `Policy` base class and implement two core methods: `train()` for learning from training data, and `predict_action_probabilities()` for making predictions at runtime.

**Sources:** [rasa/core/policies/policy.py:93-489](), [rasa/core/policies/ensemble.py:64-126]()

---

## Policy Base Class

### Policy Interface

The `Policy` abstract class defines the contract that all policies must implement:

```python
class Policy(GraphComponent):
    def train(
        self,
        training_trackers: List[TrackerWithCachedStates],
        domain: Domain,
        **kwargs: Any,
    ) -> Resource

    def predict_action_probabilities(
        self,
        tracker: DialogueStateTracker,
        domain: Domain,
        rule_only_data: Optional[Dict[Text, Any]] = None,
        **kwargs: Any,
    ) -> PolicyPrediction
```

Each policy maintains:
- **config** - Dictionary of configuration parameters
- **priority** - Integer priority used for tie-breaking (default: `DEFAULT_POLICY_PRIORITY`)
- **featurizer** - `TrackerFeaturizer` for converting tracker state to features
- **finetune_mode** - Boolean indicating whether the policy is being fine-tuned

**Sources:** [rasa/core/policies/policy.py:93-138](), [rasa/core/policies/policy.py:108-126]()

### Diagram: Policy Class Hierarchy

```mermaid
classDiagram
    class Policy {
        <<abstract>>
        +config: Dict
        +priority: int
        +featurizer: TrackerFeaturizer
        +finetune_mode: bool
        +train(trackers, domain) Resource
        +predict_action_probabilities(tracker, domain) PolicyPrediction
        #_prediction_states(tracker, domain) List~State~
        #_default_predictions(domain) List~float~
    }
    
    class MemoizationPolicy {
        +lookup: Dict
        +POLICY_PRIORITY: 3
        +supported_data() ML_DATA
        -_create_lookup_from_states()
        -_recall_states()
    }
    
    class AugmentedMemoizationPolicy {
        -_recall_using_truncation()
        -_strip_leading_events_until_action_executed()
    }
    
    class RulePolicy {
        +POLICY_PRIORITY: 6
        +ALLOWED_NUMBER_OF_USER_INPUTS: 1
        +supported_data() ML_AND_RULE_DATA
        +lookup: Dict[RULES, RULES_FOR_LOOP_UNHAPPY_PATH]
        -_is_rule_applicable()
        -_check_for_contradictions()
    }
    
    class TEDPolicy {
        +POLICY_PRIORITY: 1
        +supported_data() ML_DATA
        +model: RasaModel
        -_featurize_for_training()
    }
    
    Policy <|-- MemoizationPolicy
    MemoizationPolicy <|-- AugmentedMemoizationPolicy
    Policy <|-- RulePolicy
    Policy <|-- TEDPolicy
```

**Sources:** [rasa/core/policies/policy.py:93-490](), [rasa/core/policies/memoization.py:45-326](), [rasa/core/policies/memoization.py:331-481](), [rasa/core/policies/rule_policy.py:96-831]()

---

## PolicyPrediction Data Structure

`PolicyPrediction` encapsulates the result of a policy's prediction, containing:

| Field | Type | Description |
|-------|------|-------------|
| `probabilities` | `List[float]` | Confidence scores for each action (length = number of actions in domain) |
| `policy_name` | `Optional[Text]` | Name of the policy that made the prediction |
| `policy_priority` | `int` | Priority of the policy (higher = more important) |
| `events` | `List[Event]` | Mandatory events applied regardless of whether policy wins |
| `optional_events` | `List[Event]` | Events applied only if this policy wins |
| `is_end_to_end_prediction` | `bool` | True if prediction used user text instead of intent |
| `is_no_user_prediction` | `bool` | True if prediction ignores user input (e.g., form happy path) |
| `diagnostic_data` | `Dict` | Debug information not used for action selection |
| `hide_rule_turn` | `bool` | True if this prediction should be hidden from stories |
| `action_metadata` | `Optional[Dict]` | Additional metadata passed by the policy |

**Sources:** [rasa/core/policies/policy.py:492-615]()

### Creating Predictions

Policies create predictions using the `_prediction()` helper method or the static factory method:

```python
# Create a prediction for a specific action
prediction = PolicyPrediction.for_action_name(
    domain=domain,
    action_name="utter_greet",
    policy_name="RulePolicy",
    confidence=1.0
)
```

**Sources:** [rasa/core/policies/policy.py:376-396](), [rasa/core/policies/policy.py:546-570]()

---

## Supported Data Types

The `SupportedData` enum defines what type of training data a policy can learn from:

| Value | Meaning | Policies |
|-------|---------|----------|
| `ML_DATA` | Only ML-based stories | `MemoizationPolicy`, `TEDPolicy` |
| `RULE_DATA` | Only rule-based data | (none in core) |
| `ML_AND_RULE_DATA` | Both stories and rules | `RulePolicy` |

This distinction affects:
- Which trackers are passed to `train()`
- Whether `action_unlikely_intent` is ignored during featurization
- Whether rule-only turns are filtered from state features

**Diagram: Data Type Filtering**

```mermaid
graph LR
    AllTrackers["All Training Trackers"] --> Filter["SupportedData.trackers_for_supported_data()"]
    
    Filter --> MLData["ML_DATA<br/>Filters to: tracker.is_rule_tracker == False"]
    Filter --> RuleData["RULE_DATA<br/>Filters to: tracker.is_rule_tracker == True"]
    Filter --> BothData["ML_AND_RULE_DATA<br/>No filtering"]
    
    MLData --> MLPolicies["TEDPolicy<br/>MemoizationPolicy"]
    RuleData --> RulePolicies["(future rule-only policies)"]
    BothData --> HybridPolicies["RulePolicy"]
```

**Sources:** [rasa/core/policies/policy.py:57-91](), [rasa/core/policies/rule_policy.py:109-115]()

---

## Prediction Process

### Input: Tracker State

When making a prediction, policies receive:
- **tracker** (`DialogueStateTracker`) - Current conversation state with events, slots, active loop
- **domain** (`Domain`) - Action definitions, slot definitions, entity types
- **rule_only_data** (`Optional[Dict]`) - Slots/loops specific to rules that should be ignored by ML policies

### State Featurization

Policies use a `TrackerFeaturizer` to convert the tracker into feature vectors. The most common is `MaxHistoryTrackerFeaturizer`, which:
1. Calls `tracker.past_states(domain)` to get state dictionaries
2. Limits history to `max_history` turns (if configured)
3. Converts states to feature vectors using a `SingleStateFeaturizer`

```mermaid
graph TB
    Tracker["DialogueStateTracker<br/>events, slots, active_loop"] --> PastStates["past_states(domain)"]
    
    PastStates --> States["List[State]<br/>[{user, prev_action, slots, active_loop}, ...]"]
    
    States --> MaxHistory["MaxHistoryTrackerFeaturizer<br/>max_history: Optional[int]"]
    
    MaxHistory --> Limited["Limited state list<br/>(last max_history actions)"]
    
    Limited --> StateFeaturizer["SingleStateFeaturizer<br/>state → features"]
    
    StateFeaturizer --> Features["Feature vectors<br/>for ML policies"]
    
    States --> DirectUse["Direct state matching<br/>for rule-based policies"]
```

**Sources:** [rasa/core/policies/policy.py:262-290](), [rasa/core/policies/policy.py:177-181]()

### Output: Action Probabilities

Policies return a `PolicyPrediction` with:
- **probabilities** - List of floats, one per action in the domain
- Most policies set one action to 1.0 or a high score, rest to 0.0
- RulePolicy uses exact matching: 1.0 if rule applies, 0.0 otherwise
- TEDPolicy uses neural network to output probability distribution

**Sources:** [rasa/core/policies/policy.py:353-374]()

---

## Policy Ensemble System

### Ensemble Interface

The `PolicyPredictionEnsemble` abstract class defines how multiple policy predictions are combined:

```python
class PolicyPredictionEnsemble(ABC):
    @abstractmethod
    def combine_predictions(
        self,
        predictions: List[PolicyPrediction],
        tracker: DialogueStateTracker,
        domain: Domain,
    ) -> PolicyPrediction:
        """Derives a single prediction from the given list."""
```

**Sources:** [rasa/core/policies/ensemble.py:64-126]()

### Default Ensemble Implementation

`DefaultPolicyPredictionEnsemble` implements a hierarchical selection algorithm:

```mermaid
graph TD
    Start["Receive predictions from all policies"] --> Reject["Set rejected action probabilities to 0.0"]
    
    Reject --> CheckNoUser{"Any 'no_user'<br/>predictions?"}
    
    CheckNoUser -->|Yes| FilterNoUser["Filter to only 'no_user' predictions"]
    CheckNoUser -->|No| CheckE2E{"Any 'end_to_end'<br/>predictions?"}
    
    FilterNoUser --> SelectBest["Select by max_confidence<br/>then priority"]
    
    CheckE2E -->|Yes| FilterE2E["Filter to only 'end_to_end' predictions"]
    CheckE2E -->|No| AllPredictions["Consider all predictions"]
    
    FilterE2E --> SelectBest
    AllPredictions --> SelectBest
    
    SelectBest --> Confidence{"Compare<br/>max_confidence"}
    
    Confidence -->|Higher wins| Winner["Best Prediction"]
    Confidence -->|Tied| Priority{"Compare<br/>priority"}
    
    Priority -->|Higher wins| Winner
    Priority -->|Tied| First["First prediction wins"]
    
    First --> Winner
    Winner --> CombineEvents["Combine events:<br/>- All mandatory events<br/>- Winner's optional events"]
    
    CombineEvents --> AddFeaturization{"Last action was<br/>action_listen?"}
    
    AddFeaturization -->|Yes E2E| AddE2EEvent["Add DefinePrevUserUtteredFeaturization(True)"]
    AddFeaturization -->|Yes Intent| AddIntentEvent["Add DefinePrevUserUtteredFeaturization(False)"]
    AddFeaturization -->|No| Final["Final Prediction"]
    
    AddE2EEvent --> Final
    AddIntentEvent --> Final
```

**Sources:** [rasa/core/policies/ensemble.py:128-329]()

### Selection Rules

The ensemble applies these rules in order:

1. **Rejected Action Handling** - If the previous action was rejected (`ActionExecutionRejected`), set its probability to 0.0 in all predictions
2. **No-User Predictions** - Predictions with `is_no_user_prediction=True` (e.g., form happy paths) override all others
3. **End-to-End Predictions** - Predictions with `is_end_to_end_prediction=True` override intent-based predictions
4. **Maximum Confidence** - Higher `max_confidence` wins
5. **Policy Priority** - If confidence is tied, higher `policy_priority` wins
6. **First Prediction** - If still tied, the first prediction in the list wins

**Table: Default Policy Priorities**

| Policy | Priority Constant | Default Value | Purpose |
|--------|------------------|---------------|---------|
| `RulePolicy` | `RULE_POLICY_PRIORITY` | 6 | Highest - deterministic rules override ML |
| `MemoizationPolicy` | `MEMOIZATION_POLICY_PRIORITY` | 3 | Medium - exact matches from stories |
| `UnexpecTEDIntentPolicy` | - | 2 | Low-medium - detects unlikely intents |
| `TEDPolicy` | - | 1 | Lowest - ML fallback |

**Sources:** [rasa/core/policies/ensemble.py:171-235](), [rasa/core/policies/ensemble.py:236-279](), [rasa/core/constants.py]()

---

## Event Handling

### Mandatory Events

All policies can attach **mandatory events** to their predictions. These events are applied to the tracker regardless of which policy wins:

```python
prediction = PolicyPrediction(
    probabilities=[...],
    policy_name="MyPolicy",
    policy_priority=1,
    events=[SlotSet("some_slot", "value")]  # Applied always
)
```

Common use cases:
- RulePolicy uses mandatory events to signal loop interruptions
- Policies can use events to track internal state

### Optional Events

Policies can also attach **optional events** that are only applied if that policy wins:

```python
prediction = PolicyPrediction(
    probabilities=[...],
    policy_name="MyPolicy",
    policy_priority=1,
    optional_events=[ActionExecuted("utter_debug")]  # Applied if this wins
)
```

### DefinePrevUserUtteredFeaturization Event

The ensemble automatically adds a `DefinePrevUserUtteredFeaturization` event when the last action was `action_listen`:
- `DefinePrevUserUtteredFeaturization(True)` - If prediction is end-to-end (used text)
- `DefinePrevUserUtteredFeaturization(False)` - If prediction is intent-based

This event informs downstream components about how the user message was processed.

**Sources:** [rasa/core/policies/ensemble.py:194-223](), [rasa/core/policies/ensemble.py:280-329]()

---

## Policy Configuration and Lifecycle

### Configuration

Policies are configured via the `config.yml` file and receive their configuration in the constructor:

```python
def __init__(
    self,
    config: Dict[Text, Any],
    model_storage: ModelStorage,
    resource: Resource,
    execution_context: ExecutionContext,
    featurizer: Optional[TrackerFeaturizer] = None,
) -> None:
    self.config = config
    self.priority = config.get(POLICY_PRIORITY, DEFAULT_POLICY_PRIORITY)
    self.featurizer = featurizer or self._create_featurizer()
    self.finetune_mode = execution_context.is_finetuning
```

Each policy defines default configuration via `get_default_config()`.

**Sources:** [rasa/core/policies/policy.py:108-126]()

### Featurizer Configuration

Policies can customize their featurizer via the `featurizer` config key:

```yaml
policies:
  - name: TEDPolicy
    featurizer:
      - name: MaxHistoryTrackerFeaturizer
        max_history: 5
        state_featurizer:
          - name: SingleStateFeaturizer
```

The `_create_featurizer()` method parses this configuration and instantiates the appropriate featurizer classes.

**Sources:** [rasa/core/policies/policy.py:140-175]()

### Training Lifecycle

```mermaid
sequenceDiagram
    participant TP as TrainingProcess
    participant P as Policy
    participant F as TrackerFeaturizer
    participant MS as ModelStorage
    
    TP->>P: train(training_trackers, domain)
    P->>P: Filter trackers by supported_data()
    P->>F: training_states_and_labels(trackers, domain)
    F-->>P: (states, labels)
    
    Note over P: Policy-specific training<br/>(e.g., ML training, lookup creation)
    
    P->>P: persist()
    P->>MS: write_to(resource)
    P->>MS: Save featurizer, model weights, lookup tables
    MS-->>P: Success
    P-->>TP: Resource (locator for trained policy)
```

**Sources:** [rasa/core/policies/policy.py:332-351]()

### Loading Policies

Trained policies are loaded from `ModelStorage`:

```python
@classmethod
def load(
    cls,
    config: Dict[Text, Any],
    model_storage: ModelStorage,
    resource: Resource,
    execution_context: ExecutionContext,
    **kwargs: Any,
) -> Policy:
    featurizer = None
    
    with model_storage.read_from(resource) as path:
        if (Path(path) / FEATURIZER_FILE).is_file():
            featurizer = TrackerFeaturizer.load(path)
        # Load policy-specific data
    
    return cls(config, model_storage, resource, execution_context, featurizer)
```

**Sources:** [rasa/core/policies/policy.py:398-425]()

---

## Prediction Flow Diagram

```mermaid
sequenceDiagram
    participant MP as MessageProcessor
    participant Policies as Policy[]
    participant Ens as PolicyPredictionEnsemble
    participant Tracker as DialogueStateTracker
    
    MP->>Policies: predict_action_probabilities(tracker, domain)
    
    loop For each policy
        Policies->>Policies: _prediction_states(tracker, domain)
        Note over Policies: Convert tracker to states<br/>using TrackerFeaturizer
        
        Policies->>Policies: Policy-specific prediction logic
        Note over Policies: RulePolicy: lookup rules<br/>TEDPolicy: neural network<br/>MemoizationPolicy: recall examples
        
        Policies-->>MP: PolicyPrediction
    end
    
    MP->>Ens: combine_predictions(predictions, tracker, domain)
    
    Ens->>Ens: Handle rejected actions
    Ens->>Ens: Filter by prediction type<br/>(no_user → end_to_end → normal)
    Ens->>Ens: Select by confidence and priority
    Ens->>Ens: Combine events from all predictions
    Ens->>Ens: Add DefinePrevUserUtteredFeaturization
    
    Ens-->>MP: Final PolicyPrediction
    MP->>Tracker: Execute predicted action
```

**Sources:** [rasa/core/policies/policy.py:353-374](), [rasa/core/policies/ensemble.py:280-329]()

---

## Special Policy Behaviors

### is_no_user_prediction

When a policy sets `is_no_user_prediction=True`, it indicates the prediction should execute regardless of user input. This is used for:
- **Form happy paths** - When a form should continue without validating user input
- **Automatic loops** - Actions that execute in a loop without waiting for the user

These predictions **override all others** in the ensemble, including end-to-end predictions.

**Sources:** [rasa/core/policies/ensemble.py:186-201]()

### is_end_to_end_prediction

When `is_end_to_end_prediction=True`, the policy used the actual text of the user message (not the classified intent) to make the prediction. This:
- Overrides intent-based predictions (unless a no_user prediction exists)
- Triggers `DefinePrevUserUtteredFeaturization(True)` event
- Is typically used by policies that support end-to-end learning

**Sources:** [rasa/core/policies/ensemble.py:189-208](), [rasa/core/policies/ensemble.py:314-320]()

### hide_rule_turn

When `hide_rule_turn=True`, the prediction came from a rule that doesn't appear in stories. This signals to the conversation tracker that this turn should be hidden when generating training data or displaying conversation history.

**Sources:** [rasa/core/policies/policy.py:530-531]()

---

## Error Handling

### No Predictions Available

If no predictions are provided to the ensemble, it raises `InvalidConfigException`:

```python
if not predictions:
    raise InvalidConfigException(
        "Expected at least one prediction. Please check your model configuration."
    )
```

**Sources:** [rasa/core/policies/ensemble.py:301-305]()

### Rejected Action Handling

The ensemble automatically sets the probability of rejected actions to 0.0:

```python
if rejected_action_name:
    logger.debug(
        f"Execution of '{rejected_action_name}' was rejected. "
        f"Setting its confidence to 0.0 in all predictions."
    )
    index_of_rejected_action = domain.index_for_action(rejected_action_name)
    for prediction in predictions:
        prediction.probabilities[index_of_rejected_action] = 0.0
```

This ensures that actions rejected by forms or custom actions are not re-predicted immediately.

**Sources:** [rasa/core/policies/ensemble.py:263-277]()

---

## Testing Utilities

The test suite validates ensemble behavior through several scenarios:

| Test | Purpose |
|------|---------|
| `test_default_predict_excludes_rejected_action` | Ensures rejected actions have 0.0 probability |
| `test_default_combine_predictions` | Validates selection logic with various priority/confidence combinations |
| `test_default_predict_complains_if_no_predictions_given` | Ensures error handling when no predictions exist |

**Sources:** [tests/core/test_ensemble.py:1-223]()

---

## Integration Points

The policy system integrates with other Rasa components:

1. **Message Processor** ([#2.2](#2.2)) - Calls policies to predict actions
2. **Domain** ([#2.3](#2.3)) - Provides action/slot definitions for featurization
3. **Tracker** ([#6.1](#6.1)) - Source of conversation state for predictions
4. **Training Pipeline** ([#5.1](#5.1)) - Trains policies on story/rule data
5. **Forms** ([#2.4](#2.4)) - Use `is_no_user_prediction` for happy path predictions

**Sources:** [rasa/core/policies/policy.py:1-662](), [rasa/core/policies/ensemble.py:1-330]()

---

# Page: Rule Policy

# Rule Policy

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [rasa/core/policies/ensemble.py](rasa/core/policies/ensemble.py)
- [rasa/core/policies/memoization.py](rasa/core/policies/memoization.py)
- [rasa/core/policies/policy.py](rasa/core/policies/policy.py)
- [rasa/core/policies/rule_policy.py](rasa/core/policies/rule_policy.py)
- [tests/core/policies/test_rule_policy.py](tests/core/policies/test_rule_policy.py)
- [tests/core/test_ensemble.py](tests/core/test_ensemble.py)
- [tests/core/test_policies.py](tests/core/test_policies.py)

</details>



The Rule Policy is a core dialogue management component in Rasa that handles rule-based conversation patterns. It enables developers to define explicit conversational patterns through rules that dictate exactly how the assistant should respond in specific scenarios. Unlike machine learning policies that learn from examples, the Rule Policy follows exact patterns specified in rule definitions with high precision.

This page documents the Rule Policy implementation, its configuration options, and how it works within the Rasa dialogue management system. For information about writing rules in your assistant, see the [Rules](#5.3) documentation page.

## Overview and Architecture

The Rule Policy inherits from the MemoizationPolicy but is specialized for handling rules, which are predictable conversation paths that should be followed exactly as defined. It supports both machine learning data (stories) and rule-based data, and typically has a higher priority than other policies.

```mermaid
classDiagram
    direction BT
    class Policy {
        <<abstract>>
        +predict_action_probabilities()
        +train()
        +_default_predictions()
    }
    class MemoizationPolicy {
        +lookup
        +recall()
        +_create_feature_key()
    }
    class RulePolicy {
        +lookup
        +_analyze_rules()
        +_check_for_contradictions()
        +_create_lookup_from_trackers()
        +ALLOWED_NUMBER_OF_USER_INPUTS = 1
    }
    Policy <|-- MemoizationPolicy
    MemoizationPolicy <|-- RulePolicy
```

Sources: [rasa/core/policies/rule_policy.py:99-102](rasa/core/policies/rule_policy.py:99-102), [rasa/core/policies/memoization.py:45-63](rasa/core/policies/memoization.py:45-63), [rasa/core/policies/policy.py:93-95](rasa/core/policies/policy.py:93-95)

Within the Rasa architecture, the Rule Policy is one of several policies that contribute to the prediction of the next action:

```mermaid
graph TD
    subgraph "Policy Ensemble"
        RulePolicy["Rule Policy"]
        TEDPolicy["TED Policy"]
        MemoizationPolicy["Memoization Policy"]
    end
    
    DialogueTracker["DialogueStateTracker"] --> PolicyEnsemble["DefaultPolicyPredictionEnsemble"]
    PolicyEnsemble --> RulePolicy
    PolicyEnsemble --> TEDPolicy
    PolicyEnsemble --> MemoizationPolicy
    
    RulePolicy --> PolicyPrediction["PolicyPrediction"]
    TEDPolicy --> PolicyPrediction
    MemoizationPolicy --> PolicyPrediction
    
    PolicyPrediction --> ActionPrediction["Next Action Selection"]
```

Sources: [rasa/core/policies/ensemble.py:128-130](rasa/core/policies/ensemble.py:128-130), [rasa/core/policies/ensemble.py:279-328](rasa/core/policies/ensemble.py:279-328)

## How Rule Policy Works

### Rule Representation and Management

The Rule Policy manages rules through a lookup dictionary that maps dialogue states to actions. Each state is represented as a JSON string (optionally compressed), and the lookup is used to find the appropriate action for a given state.

```mermaid
graph TD
    subgraph "Rule Policy Internals"
        RS["Rule States"] --> FK["Feature Keys"]
        FK --> RLookup["Rules Lookup"]
        RLookup --> ActionPrediction["Next Action"]
    end
    
    subgraph "Additional Lookups"
        ULookup["Loop Unhappy Path Lookup"]
        RNIS["Rules Not In Stories"]
        ROS["Rule-Only Slots"]
        ROL["Rule-Only Loops"]
    end
    
    RS --> ULookup
    RLookup -.-> RNIS
    RS -.-> ROS
    RS -.-> ROL
```

Sources: [rasa/core/policies/rule_policy.py:97-103](rasa/core/policies/rule_policy.py:97-103), [rasa/core/policies/rule_policy.py:147-155](rasa/core/policies/rule_policy.py:147-155), [rasa/core/policies/rule_policy.py:866-867](rasa/core/policies/rule_policy.py:866-867)

### Training Process

During training, the Rule Policy performs several key operations:

1. **Validates rules**: Checks rules for completeness and ensures they don't contradict each other
2. **Creates lookup dictionaries**: Maps dialogue states to actions based on rules
3. **Identifies rule-only slots and loops**: Determines which slots and loops are only used in rules
4. **Analyzes rule-story relationships**: Checks for contradictions between rules and stories

```mermaid
sequenceDiagram
    participant RP as RulePolicy
    participant RT as RuleTrackers
    participant ST as StoryTrackers
    participant D as Domain
    
    RP->>RP: check_rule_restriction()
    RP->>RP: check_for_incomplete_rules()
    RP->>RP: create_lookup_from_trackers()
    RP->>RT: extract states and actions
    RP->>ST: extract states and actions
    RP->>RP: create lookup dictionaries
    RP->>RP: find_rule_only_slots_loops()
    Note over RP: If check_for_contradictions is enabled
    RP->>RP: analyze_rules()
    RP->>RP: collect_rule_sources()
    RP->>RP: find_contradicting_rules()
    RP->>RP: Persist trained policy
```

Sources: [rasa/core/policies/rule_policy.py:785-830](rasa/core/policies/rule_policy.py:785-830)

### Prediction Process

During prediction, the Rule Policy:

1. Evaluates the current dialogue state
2. Searches for matching rules in its lookup
3. If a match is found, predicts the corresponding action with high confidence
4. Handles special cases like forms, default actions, and fallbacks

```mermaid
graph TD
    DS["Dialogue State"] --> RP["Rule Policy"]
    RP --> MR{"Match Rule?"}
    MR -->|Yes| PA["Predict Action with High Confidence"]
    MR -->|No| AF{"Active Form?"}
    AF -->|Yes| PF["Predict Form Action"]
    AF -->|No| DA{"Default Action?"}
    DA -->|Yes| PD["Predict Default Action"]
    DA -->|No| FB{"Fallback Enabled?"}
    FB -->|Yes| PFB["Predict Fallback Action"]
    FB -->|No| DPR["Default Predictions"]
```

Sources: [rasa/core/policies/rule_policy.py:457-473](rasa/core/policies/rule_policy.py:457-473), [rasa/core/policies/rule_policy.py:867-881](rasa/core/policies/rule_policy.py:867-881)

## Key Features

### Default Action Mappings

The Rule Policy automatically handles certain default actions regardless of other rules:

| Intent | Action |
|--------|--------|
| restart | action_restart |
| back | action_back |
| session_start | action_session_start |

Sources: [rasa/core/policies/rule_policy.py:64-68](rasa/core/policies/rule_policy.py:64-68)

### Form/Loop Handling

The Rule Policy has special handling for active forms (loops):

1. It prioritizes the active form action when a form is active
2. It handles loop interruptions through special markers
3. It supports unhappy paths within loops

Sources: [rasa/core/policies/rule_policy.py:212-228](rasa/core/policies/rule_policy.py:212-228), [rasa/core/policies/rule_policy.py:781-783](rasa/core/policies/rule_policy.py:781-783)

### Rule Restriction

By default, the Rule Policy restricts rules to contain at most one user message. This prevents using rules to build complex state machines, which should instead be implemented as stories.

Sources: [rasa/core/policies/rule_policy.py:106](rasa/core/policies/rule_policy.py:106), [rasa/core/policies/rule_policy.py:287-299](rasa/core/policies/rule_policy.py:287-299)

### Contradiction Detection

The Rule Policy can detect and report contradictions between rules and stories, which helps maintain consistency in the bot's behavior.

Sources: [rasa/core/policies/rule_policy.py:573-607](rasa/core/policies/rule_policy.py:573-607), [rasa/core/policies/rule_policy.py:696-742](rasa/core/policies/rule_policy.py:696-742)

## Configuration Options

The Rule Policy can be configured with the following options:

| Parameter | Description | Default |
|-----------|-------------|---------|
| `core_fallback_threshold` | Confidence of prediction when no rule matched | 0.3 |
| `core_fallback_action_name` | Action to predict when no rule matched | "action_default_fallback" |
| `enable_fallback_prediction` | Whether to predict fallback action when no rule matches | True |
| `restrict_rules` | Whether to restrict rules to max 1 user message | True |
| `check_for_contradictions` | Whether to check for contradictions between rules and stories | True |
| `use_nlu_confidence_as_score` | Whether to use the confidence of NLU for action confidence | False |
| `policy_priority` | Priority of the policy (higher wins in ties) | 4 |

Sources: [rasa/core/policies/rule_policy.py:118-141](rasa/core/policies/rule_policy.py:118-141)

## Integration with Policy Ensemble

The Rule Policy is part of the policy ensemble and typically has a higher priority than other policies. The policy ensemble combines predictions from all policies and selects the next action based on confidence and priority.

```mermaid
sequenceDiagram
    participant Tracker as DialogueStateTracker
    participant Ensemble as PolicyEnsemble
    participant RulePolicy as RulePolicy
    participant TEDPolicy as TEDPolicy
    participant Domain as Domain
    
    Tracker->>Ensemble: predict_next_action
    Ensemble->>RulePolicy: predict_action_probabilities
    Ensemble->>TEDPolicy: predict_action_probabilities
    RulePolicy->>RulePolicy: _prediction_states()
    RulePolicy->>RulePolicy: find matching rule
    RulePolicy-->>Ensemble: PolicyPrediction
    TEDPolicy-->>Ensemble: PolicyPrediction
    Ensemble->>Ensemble: combine_predictions
    Ensemble->>Ensemble: _best_policy_prediction
    Ensemble->>Ensemble: _pick_best_policy
    Ensemble-->>Tracker: Final PolicyPrediction
```

Sources: [rasa/core/policies/ensemble.py:280-329](rasa/core/policies/ensemble.py:280-329), [rasa/core/policies/rule_policy.py:457-473](rasa/core/policies/rule_policy.py:457-473)

## Common Use Cases

The Rule Policy is most effective for:

1. **FAQs** - Simple question-answer pairs
2. **Form Handling** - Managing forms activation, validation, and submission
3. **One-turn Interactions** - Simple interactions that don't require context
4. **Fallback Behaviors** - Handling scenarios when the bot doesn't understand the user
5. **Default Responses** - For intents that should always trigger the same response

## Implementation Details

### Rule Matching

The Rule Policy matches rules by comparing the current dialogue state with states stored in its lookup. The matching considers:

1. Previous actions
2. User intents and entities
3. Active forms/loops
4. Slot values

Sources: [rasa/core/policies/rule_policy.py:833-858](rasa/core/policies/rule_policy.py:833-858), [rasa/core/policies/rule_policy.py:868-907](rasa/core/policies/rule_policy.py:868-907)

### Rule Applicability Check

When determining if a rule should apply, the policy checks:

1. If the rule states match the conversation history
2. If special conditions like conversation start are met
3. If there are active forms that should take precedence

Sources: [rasa/core/policies/rule_policy.py:869-906](rasa/core/policies/rule_policy.py:869-906)

### Special States Handling

The Rule Policy has special handling for:

1. **Rule snippet actions** - Used to mark parts of conversations in rules
2. **Form unhappy paths** - Special patterns for handling exceptions in forms
3. **Conversation starts** - Rules that apply only at the beginning of conversations

Sources: [rasa/core/policies/rule_policy.py:192-195](rasa/core/policies/rule_policy.py:192-195), [rasa/core/policies/rule_policy.py:212-228](rasa/core/policies/rule_policy.py:212-228)

## Conclusion

The Rule Policy provides a mechanism for implementing predictable, rule-based conversation patterns in Rasa assistants. It works alongside machine learning policies but takes precedence in scenarios where exact behavior is required. By understanding how the Rule Policy works, you can effectively combine rules and ML-based dialogue management to create robust and predictable assistants.

---

# Page: TED Policy

# TED Policy

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [rasa/core/policies/ensemble.py](rasa/core/policies/ensemble.py)
- [rasa/core/policies/memoization.py](rasa/core/policies/memoization.py)
- [rasa/core/policies/policy.py](rasa/core/policies/policy.py)
- [rasa/core/policies/rule_policy.py](rasa/core/policies/rule_policy.py)
- [rasa/core/policies/ted_policy.py](rasa/core/policies/ted_policy.py)
- [rasa/nlu/classifiers/diet_classifier.py](rasa/nlu/classifiers/diet_classifier.py)
- [rasa/nlu/classifiers/mitie_intent_classifier.py](rasa/nlu/classifiers/mitie_intent_classifier.py)
- [rasa/nlu/classifiers/sklearn_intent_classifier.py](rasa/nlu/classifiers/sklearn_intent_classifier.py)
- [rasa/nlu/extractors/crf_entity_extractor.py](rasa/nlu/extractors/crf_entity_extractor.py)
- [rasa/nlu/extractors/mitie_entity_extractor.py](rasa/nlu/extractors/mitie_entity_extractor.py)
- [rasa/nlu/extractors/spacy_entity_extractor.py](rasa/nlu/extractors/spacy_entity_extractor.py)
- [rasa/nlu/selectors/response_selector.py](rasa/nlu/selectors/response_selector.py)
- [rasa/utils/tensorflow/constants.py](rasa/utils/tensorflow/constants.py)
- [rasa/utils/tensorflow/crf.py](rasa/utils/tensorflow/crf.py)
- [rasa/utils/tensorflow/data_generator.py](rasa/utils/tensorflow/data_generator.py)
- [rasa/utils/tensorflow/layers.py](rasa/utils/tensorflow/layers.py)
- [rasa/utils/tensorflow/model_data.py](rasa/utils/tensorflow/model_data.py)
- [rasa/utils/tensorflow/model_data_utils.py](rasa/utils/tensorflow/model_data_utils.py)
- [rasa/utils/tensorflow/models.py](rasa/utils/tensorflow/models.py)
- [rasa/utils/tensorflow/rasa_layers.py](rasa/utils/tensorflow/rasa_layers.py)
- [rasa/utils/tensorflow/transformer.py](rasa/utils/tensorflow/transformer.py)
- [rasa/utils/train_utils.py](rasa/utils/train_utils.py)
- [tests/core/policies/test_rule_policy.py](tests/core/policies/test_rule_policy.py)
- [tests/core/test_ensemble.py](tests/core/test_ensemble.py)
- [tests/core/test_policies.py](tests/core/test_policies.py)
- [tests/nlu/classifiers/test_diet_classifier.py](tests/nlu/classifiers/test_diet_classifier.py)
- [tests/nlu/classifiers/test_sklearn_classifier.py](tests/nlu/classifiers/test_sklearn_classifier.py)
- [tests/nlu/extractors/test_crf_entity_extractor.py](tests/nlu/extractors/test_crf_entity_extractor.py)
- [tests/nlu/selectors/test_selectors.py](tests/nlu/selectors/test_selectors.py)
- [tests/utils/tensorflow/test_rasa_layers.py](tests/utils/tensorflow/test_rasa_layers.py)
- [tests/utils/test_train_utils.py](tests/utils/test_train_utils.py)

</details>



The Transformer Embedding Dialogue (TED) Policy is a machine learning-based dialogue policy that predicts the next action based on dialogue state. The `TEDPolicy` class [rasa/core/policies/ted_policy.py:151]() uses transformer neural networks to embed dialogue context and system actions into a shared vector space, then selects actions via similarity calculation.

## Overview

`TEDPolicy` processes dialogue history by:
1. Featurizing dialogue state (intents, entities, slots, active loops, previous actions)
2. Encoding features through transformer layers
3. Computing embeddings for dialogue state and available actions
4. Predicting actions via dot-product similarity

The architecture is described in https://arxiv.org/abs/1910.00486.

**High-Level TED Processing Flow**

```mermaid
graph TD
    TrackerState["DialogueStateTracker state"] --> Featurizer["TrackerFeaturizer.featurize_trackers()"]
    Featurizer --> Features["Features: TEXT, INTENT, ENTITIES,\nSLOTS, ACTIVE_LOOP, ACTION_NAME"]
    Features --> ModelData["RasaModelData"]
    ModelData --> TED["TED model (TransformerRasaModel)"]
    TED --> Transformer["Transformer encoding"]
    Transformer --> DialogueEmbed["Dialogue embedding"]
    ActionLabels["Pre-encoded action labels"] --> ActionEmbed["Action embedding"]
    DialogueEmbed --> DotProduct["Dot-product similarity"]
    ActionEmbed --> DotProduct
    DotProduct --> Prediction["PolicyPrediction with probabilities"]
```

Sources:
- [rasa/core/policies/ted_policy.py:151-169]()
- [rasa/core/policies/ted_policy.py:592-642]()
- [rasa/utils/tensorflow/models.py:63-73]()

## Class Structure and Inheritance

`TEDPolicy` inherits from `Policy` [rasa/core/policies/policy.py:93]() and uses the `TED` model class which inherits from `TransformerRasaModel` [rasa/utils/tensorflow/models.py:505]().

**TEDPolicy Class Hierarchy**

```mermaid
classDiagram
    class Policy {
        +config: Dict
        +featurizer: TrackerFeaturizer
        +priority: int
        +train(trackers, domain)
        +predict_action_probabilities(tracker, domain)
    }
    
    class TEDPolicy {
        +model: TED
        +fake_features: Dict
        +entity_tag_specs: List[EntityTagSpec]
        +split_entities_config: Dict
        +model_class() TED
        +train(trackers, domain, precomputations)
        +_prepare_for_training()
        +run_training(model_data, label_ids)
    }
    
    class RasaModel {
        +random_seed: int
        +total_loss: Mean
        +train_step(batch_in)
        +test_step(batch_in)
        +predict_step(batch_in)
        +batch_loss(batch_in)
        +batch_predict(batch_in)
    }
    
    class TransformerRasaModel {
        +text_transformer_layers
        +dialogue_transformer_layers
        +_create_metrics()
        +_compute_dialogue_loss()
    }
    
    class TED {
        +label_signature: Dict
        +label_sub_signature: Dict
        +_prepare_layers()
        +_prepare_embed_layers()
        +_prepare_input_layers()
        +_prepare_encoding_layers()
        +_prepare_label_classification_layers()
        +batch_loss(batch_in)
        +batch_predict(batch_in)
    }
    
    Policy <|-- TEDPolicy
    RasaModel <|-- TransformerRasaModel
    TransformerRasaModel <|-- TED
    TEDPolicy --> TED : uses
```

Sources:
- [rasa/core/policies/ted_policy.py:151]()
- [rasa/core/policies/ted_policy.py:388-395]()
- [rasa/core/policies/policy.py:93]()
- [rasa/utils/tensorflow/models.py:63]()
- [rasa/utils/tensorflow/models.py:505]()

## Model Architecture Implementation

The `TED` class [rasa/utils/tensorflow/models.py:1191]() implements a transformer-based model with these key components:

### Feature Processing Layers

Features are categorized into:
- **Sentence features**: `INTENT`, `ACTION_NAME` - single vector per turn
- **Sequence features**: `TEXT`, `ACTION_TEXT` - token sequences
- **State features**: `ENTITIES`, `SLOTS`, `ACTIVE_LOOP` - dialogue state

**TED Layer Structure**

```mermaid
graph TB
    Input["Input: RasaModelData"] --> InputLayers["_prepare_input_layers()"]
    
    InputLayers --> SparseToFf["DenseForSparse layers\nfor sparse features"]
    InputLayers --> ConcatLayers["Concat layers combine\nsparse + dense features"]
    
    ConcatLayers --> EmbedLayers["_prepare_embed_layers()"]
    EmbedLayers --> FFNNs["FFNN pre-processing\nper feature type"]
    
    FFNNs --> EncodingLayers["_prepare_encoding_layers()"]
    EncodingLayers --> TextTransformer["TransformerEncoder for TEXT"]
    EncodingLayers --> ActionTransformer["TransformerEncoder for ACTION_TEXT"]
    EncodingLayers --> DialogueTransformer["TransformerEncoder for DIALOGUE"]
    
    TextTransformer --> Dialogue["Combine into dialogue state"]
    ActionTransformer --> Dialogue
    DialogueTransformer --> Dialogue
    
    Dialogue --> ClassLayers["_prepare_label_classification_layers()"]
    ClassLayers --> DotProductLoss["DotProductLoss layer"]
    DotProductLoss --> Output["Action predictions"]
```

Sources:
- [rasa/utils/tensorflow/models.py:1191-1250]()
- [rasa/utils/tensorflow/models.py:1283-1372]()
- [rasa/utils/tensorflow/rasa_layers.py:250-400]()

### Transformer Encoding

Each transformer encoder processes features through multi-head attention. The `TransformerEncoder` class [rasa/utils/tensorflow/transformer.py:258]() contains:
- `MultiHeadAttention` layers [rasa/utils/tensorflow/transformer.py:16]()
- Feed-forward networks with dropout
- Layer normalization
- Optional positional embeddings (relative or absolute)

The number of transformer layers and size are configurable via `NUM_TRANSFORMER_LAYERS` and `TRANSFORMER_SIZE` parameters.

Sources:
- [rasa/utils/tensorflow/transformer.py:258-400]()
- [rasa/utils/tensorflow/transformer.py:16-200]()
- [rasa/core/policies/ted_policy.py:208-220]()

## Training Process

### Data Preparation

The `train()` method [rasa/core/policies/ted_policy.py:700-756]() coordinates training:

**Training Data Flow**

```mermaid
sequenceDiagram
    participant Trainer
    participant TEDPolicy
    participant Featurizer as TrackerFeaturizer
    participant TED as TED model
    
    Trainer->>TEDPolicy: train(trackers, domain, precomputations)
    TEDPolicy->>TEDPolicy: _prepare_for_training()
    TEDPolicy->>Featurizer: featurize_trackers(trackers, domain)
    Featurizer-->>TEDPolicy: state_features, label_ids, entity_tags
    
    TEDPolicy->>TEDPolicy: _create_label_data(domain)
    TEDPolicy->>TEDPolicy: _create_model_data(state_features, label_ids, entity_tags)
    TEDPolicy-->>TEDPolicy: RasaModelData
    
    TEDPolicy->>TEDPolicy: run_training(model_data, label_ids)
    TEDPolicy->>TED: instantiate TED model
    TEDPolicy->>TED: compile(optimizer=Adam)
    TEDPolicy->>TED: fit(data_generator, epochs, callbacks)
    TED-->>TEDPolicy: trained model
    TEDPolicy->>TEDPolicy: persist to model_storage
```

Sources:
- [rasa/core/policies/ted_policy.py:700-756]()
- [rasa/core/policies/ted_policy.py:592-642]()
- [rasa/core/policies/ted_policy.py:644-698]()

### Feature Extraction

`_prepare_for_training()` [rasa/core/policies/ted_policy.py:592-642]() extracts features:

1. Calls `featurizer.featurize_trackers()` to get dialogue state features
2. Creates `_label_data` with pre-encoded action embeddings via `_create_label_data()` [rasa/core/policies/ted_policy.py:413-432]()
3. Assembles features into `RasaModelData` via `_create_model_data()` [rasa/core/policies/ted_policy.py:505-575]()
4. Stores `entity_tag_specs` if entity recognition is enabled

The featurizer uses `SENTENCE_FEATURES_TO_ENCODE` (INTENT, TEXT, ACTION_NAME, ACTION_TEXT) and `SEQUENCE_FEATURES_TO_ENCODE` (TEXT, ACTION_TEXT, LABEL_ACTION_TEXT) [rasa/core/policies/ted_policy.py:137-143]().

Sources:
- [rasa/core/policies/ted_policy.py:592-642]()
- [rasa/core/policies/ted_policy.py:413-432]()
- [rasa/core/policies/ted_policy.py:505-575]()
- [rasa/core/policies/ted_policy.py:137-143]()

### Model Instantiation and Training

`run_training()` [rasa/core/policies/ted_policy.py:644-698]() handles the TensorFlow training loop:

1. If not in finetune mode, instantiates new `TED` model with signature from `model_data`
2. Compiles model with Adam optimizer
3. Creates data generators via `rasa.utils.train_utils.create_data_generators()` [rasa/utils/train_utils.py:297-346]()
4. Creates callbacks (TensorBoard, checkpointing) via `rasa.utils.train_utils.create_common_callbacks()` [rasa/utils/train_utils.py:349-390]()
5. Calls `model.fit()` with data generators and callbacks

Sources:
- [rasa/core/policies/ted_policy.py:644-698]()
- [rasa/utils/train_utils.py:297-346]()
- [rasa/utils/train_utils.py:349-390]()

## Prediction Process

The `predict_action_probabilities()` method [rasa/core/policies/policy.py:386-451]() (inherited from `Policy`) coordinates prediction:

**Prediction Flow**

```mermaid
sequenceDiagram
    participant Processor as MessageProcessor
    participant TEDPolicy
    participant Featurizer as TrackerFeaturizer
    participant TED as TED model
    
    Processor->>TEDPolicy: predict_action_probabilities(tracker, domain)
    TEDPolicy->>Featurizer: featurize_trackers([tracker], domain)
    Featurizer-->>TEDPolicy: state_features (no labels)
    
    TEDPolicy->>TEDPolicy: _create_model_data(state_features)
    TEDPolicy-->>TEDPolicy: RasaModelData
    
    TEDPolicy->>TED: run_inference(model_data)
    TED->>TED: batch_predict(batch_in)
    TED->>TED: _calculate_action_probabilities()
    TED-->>TEDPolicy: predictions with action scores
    
    TEDPolicy->>TEDPolicy: rank_and_mask(confidences, ranking_length)
    TEDPolicy-->>Processor: PolicyPrediction(probabilities, policy_name, priority)
```

The `TED.batch_predict()` method [rasa/utils/tensorflow/models.py:1699-1800]() performs the actual inference:

1. Encodes dialogue state through transformer layers
2. Encodes action labels (pre-computed during training)
3. Computes dot-product similarity between dialogue embedding and all action embeddings
4. Applies softmax if `MODEL_CONFIDENCE` is `SOFTMAX`
5. Returns action scores with optional entity predictions

If `RANKING_LENGTH` > 0, `rank_and_mask()` [rasa/utils/train_utils.py:43-84]() masks low-confidence actions. If `RENORMALIZE_CONFIDENCES` is True, confidences are renormalized to sum to 1.

Sources:
- [rasa/core/policies/policy.py:386-451]()
- [rasa/utils/tensorflow/models.py:1699-1800]()
- [rasa/utils/train_utils.py:43-84]()
- [rasa/core/policies/ted_policy.py:505-575]()

## Configuration Parameters

`TEDPolicy.get_default_config()` [rasa/core/policies/ted_policy.py:172-350]() returns default configuration. Key parameters:

### Architecture Parameters

| Parameter | Description | Default | Code Reference |
|-----------|-------------|---------|----------------|
| `TRANSFORMER_SIZE` | Units in transformer for TEXT, ACTION_TEXT, LABEL_ACTION_TEXT, DIALOGUE | `{TEXT: 128, ACTION_TEXT: 128, ...}` | [rasa/core/policies/ted_policy.py:208-213]() |
| `NUM_TRANSFORMER_LAYERS` | Transformer layers per feature type | `{TEXT: 1, ACTION_TEXT: 1, ...}` | [rasa/core/policies/ted_policy.py:215-220]() |
| `NUM_HEADS` | Attention heads in transformer | `4` | [rasa/core/policies/ted_policy.py:222]() |
| `ENCODING_DIMENSION` | Dimension before dialogue transformer | `50` | [rasa/core/policies/ted_policy.py:206]() |
| `EMBEDDING_DIMENSION` | Dimension of embedding vectors | `20` | [rasa/core/policies/ted_policy.py:249]() |
| `HIDDEN_LAYERS_SIZES` | Pre-transformer FFNN layers | `{TEXT: [], ACTION_TEXT: [], ...}` | [rasa/core/policies/ted_policy.py:181-185]() |
| `UNIDIRECTIONAL_ENCODER` | Use unidirectional vs bidirectional | `False` | [rasa/core/policies/ted_policy.py:233]() |
| `KEY_RELATIVE_ATTENTION` | Use key relative embeddings | `False` | [rasa/core/policies/ted_policy.py:224]() |
| `VALUE_RELATIVE_ATTENTION` | Use value relative embeddings | `False` | [rasa/core/policies/ted_policy.py:226]() |
| `MAX_RELATIVE_POSITION` | Max position for relative embeddings | `5` | [rasa/core/policies/ted_policy.py:230]() |

### Training Parameters

| Parameter | Description | Default | Code Reference |
|-----------|-------------|---------|----------------|
| `EPOCHS` | Number of training epochs | `1` | [rasa/core/policies/ted_policy.py:242]() |
| `BATCH_SIZES` | Initial and final batch sizes | `[64, 256]` | [rasa/core/policies/ted_policy.py:237]() |
| `BATCH_STRATEGY` | Batch creation strategy | `BALANCED` | [rasa/core/policies/ted_policy.py:240]() |
| `LEARNING_RATE` | Initial learning rate | `0.001` | [rasa/core/policies/ted_policy.py:246]() |
| `RANDOM_SEED` | Random seed for reproducibility | `None` | [rasa/core/policies/ted_policy.py:244]() |
| `EVAL_NUM_EXAMPLES` | Hold-out validation examples | `0` | [rasa/core/policies/ted_policy.py:312]() |
| `EVAL_NUM_EPOCHS` | Validation frequency | `20` | [rasa/core/policies/ted_policy.py:308]() |

### Loss and Confidence Parameters

| Parameter | Description | Default | Code Reference |
|-----------|-------------|---------|----------------|
| `LOSS_TYPE` | Loss function type | `CROSS_ENTROPY` | [rasa/core/policies/ted_policy.py:256]() |
| `SIMILARITY_TYPE` | Similarity measure | `AUTO` | [rasa/core/policies/ted_policy.py:254]() |
| `NUM_NEG` | Number of negative samples | `20` | [rasa/core/policies/ted_policy.py:252]() |
| `MAX_POS_SIM` | Target positive similarity | `0.8` | [rasa/core/policies/ted_policy.py:270]() |
| `MAX_NEG_SIM` | Maximum negative similarity | `-0.2` | [rasa/core/policies/ted_policy.py:273]() |
| `USE_MAX_NEG_SIM` | Minimize only max neg similarity | `True` | [rasa/core/policies/ted_policy.py:276]() |
| `SCALE_LOSS` | Scale loss by confidence | `True` | [rasa/core/policies/ted_policy.py:279]() |
| `CONSTRAIN_SIMILARITIES` | Apply sigmoid to similarities | `False` | [rasa/core/policies/ted_policy.py:332]() |
| `MODEL_CONFIDENCE` | Confidence calculation method | `SOFTMAX` | [rasa/core/policies/ted_policy.py:335]() |
| `RANKING_LENGTH` | Top-k actions to predict | `0` (all) | [rasa/core/policies/ted_policy.py:260]() |
| `RENORMALIZE_CONFIDENCES` | Renormalize top-k confidences | `False` | [rasa/core/policies/ted_policy.py:266]() |

### Regularization Parameters

| Parameter | Description | Default | Code Reference |
|-----------|-------------|---------|----------------|
| `REGULARIZATION_CONSTANT` | L2 regularization scale | `0.001` | [rasa/core/policies/ted_policy.py:282]() |
| `NEGATIVE_MARGIN_SCALE` | Margin loss scaling | `0.8` | [rasa/core/policies/ted_policy.py:286]() |
| `DROP_RATE_DIALOGUE` | Dropout for dialogue features | `0.1` | [rasa/core/policies/ted_policy.py:288]() |
| `DROP_RATE` | Dropout for utterance features | `0.0` | [rasa/core/policies/ted_policy.py:290]() |
| `DROP_RATE_LABEL` | Dropout for label features | `0.0` | [rasa/core/policies/ted_policy.py:292]() |
| `DROP_RATE_ATTENTION` | Attention dropout | `0.0` | [rasa/core/policies/ted_policy.py:294]() |
| `CONNECTION_DENSITY` | Fraction of trainable weights | `0.2` | [rasa/core/policies/ted_policy.py:296]() |
| `SPARSE_INPUT_DROPOUT` | Apply dropout to sparse tensors | `True` | [rasa/core/policies/ted_policy.py:298]() |
| `DENSE_INPUT_DROPOUT` | Apply dropout to dense tensors | `True` | [rasa/core/policies/ted_policy.py:300]() |
| `MASKED_LM` | Mask random input tokens | `False` | [rasa/core/policies/ted_policy.py:304]() |

### Policy-Specific Parameters

| Parameter | Description | Default | Code Reference |
|-----------|-------------|---------|----------------|
| `ENTITY_RECOGNITION` | Predict entities in utterances | `True` | [rasa/core/policies/ted_policy.py:328]() |
| `BILOU_FLAG` | Use BILOU tagging for entities | `True` | [rasa/core/policies/ted_policy.py:340]() |
| `SPLIT_ENTITIES_BY_COMMA` | Split entity values by comma | Default value | [rasa/core/policies/ted_policy.py:344]() |
| `E2E_CONFIDENCE_THRESHOLD` | Threshold for e2e predictions | `0.5` | [rasa/core/policies/ted_policy.py:323]() |
| `POLICY_MAX_HISTORY` | Max dialogue history | Unbounded | [rasa/core/policies/ted_policy.py:346]() |
| `POLICY_PRIORITY` | Policy priority in ensemble | `1` (default) | [rasa/core/policies/ted_policy.py:348]() |

Configuration updates are validated via `_auto_update_configuration()` [rasa/core/policies/ted_policy.py:406-411]() which calls validation functions from `rasa.utils.train_utils`.

Sources:
- [rasa/core/policies/ted_policy.py:172-350]()
- [rasa/utils/tensorflow/constants.py:1-130]()
- [rasa/utils/train_utils.py:417-573]()

## Entity Recognition

When `ENTITY_RECOGNITION` is `True`, TED Policy predicts entities in user utterances. The implementation:

1. `_create_data_for_entities()` [rasa/core/policies/ted_policy.py:485-503]() checks if entity tags exist in training data
2. Entity tag specifications are obtained from `featurizer.state_featurizer.entity_tag_specs` [rasa/core/policies/ted_policy.py:633-637]()
3. The `TED` model includes CRF layers for entity tagging (similar to DIET classifier)
4. During prediction, `batch_predict()` returns entity predictions alongside action scores

Entity predictions use `entity_label_to_tags()` [rasa/utils/train_utils.py:251-294]() to convert model output to entity tags, applying BILOU consistency if `BILOU_FLAG` is enabled.

Sources:
- [rasa/core/policies/ted_policy.py:485-503]()
- [rasa/core/policies/ted_policy.py:633-637]()
- [rasa/utils/train_utils.py:251-294]()
- [rasa/nlu/utils/bilou_utils.py:200-250]()

## Relationship to Other Components

### Shared Architecture with DIET Classifier

`TEDPolicy` and `DIETClassifier` [rasa/nlu/classifiers/diet_classifier.py:133]() share transformer-based architecture patterns but serve different purposes:

**TED vs DIET Comparison**

```mermaid
graph TB
    subgraph TED["TEDPolicy (Dialogue)"]
        TED_Input["Input: Dialogue state\n(intents, slots, actions, entities)"]
        TED_Trans["Transformer encoding"]
        TED_Output["Output: Action probabilities"]
    end
    
    subgraph DIET["DIETClassifier (NLU)"]
        DIET_Input["Input: User utterance text"]
        DIET_Trans["Transformer encoding"]
        DIET_Output["Output: Intent + Entity predictions"]
    end
    
    SharedBase["TransformerRasaModel base class"]
    SharedLayers["Shared components:\n- TransformerEncoder\n- DotProductLoss\n- CRF layers"]
    
    TED --> SharedBase
    DIET --> SharedBase
    SharedBase --> SharedLayers
```

Both inherit from `RasaModel` and use:
- `TransformerEncoder` [rasa/utils/tensorflow/transformer.py:258]() for encoding
- `DotProductLoss` [rasa/utils/tensorflow/layers.py:800-900]() for similarity-based classification
- Optional CRF layers for sequence tagging

Key differences:
- TED processes multi-turn dialogue features; DIET processes single message
- TED predicts actions; DIET predicts intents and entities
- TED uses `TrackerFeaturizer`; DIET uses NLU featurizers

Sources:
- [rasa/core/policies/ted_policy.py:388-395]()
- [rasa/nlu/classifiers/diet_classifier.py:133-144]()
- [rasa/nlu/classifiers/diet_classifier.py:416-418]()
- [rasa/utils/tensorflow/models.py:505-700]()

### Policy Ensemble Interaction

`TEDPolicy` works with other policies through `DefaultPolicyPredictionEnsemble` [rasa/core/policies/ensemble.py:128]():

**Policy Prediction Selection**

```mermaid
graph TD
    Tracker["DialogueStateTracker"] --> RulePolicy["RulePolicy.predict_action_probabilities()"]
    Tracker --> TEDPolicy["TEDPolicy.predict_action_probabilities()"]
    Tracker --> MemoPolicy["MemoizationPolicy.predict_action_probabilities()"]
    
    RulePolicy --> Pred1["PolicyPrediction\npriority=6, confidence=1.0"]
    TEDPolicy --> Pred2["PolicyPrediction\npriority=1, confidence=0.8"]
    MemoPolicy --> Pred3["PolicyPrediction\npriority=3, confidence=1.0"]
    
    Pred1 --> Ensemble["DefaultPolicyPredictionEnsemble._pick_best_policy()"]
    Pred2 --> Ensemble
    Pred3 --> Ensemble
    
    Ensemble --> Check1{"Any is_no_user_prediction?"}
    Check1 -->|Yes| Filter1["Filter only no_user predictions"]
    Check1 -->|No| Check2{"Any is_end_to_end_prediction?"}
    Check2 -->|Yes| Filter2["Filter only e2e predictions"]
    Check2 -->|No| Compare["Compare (max_confidence, priority)"]
    
    Filter1 --> Compare
    Filter2 --> Compare
    Compare --> BestPred["Best PolicyPrediction"]
```

Selection logic [rasa/core/policies/ensemble.py:172-234]():
1. No-user predictions (e.g., loop happy path) override all others
2. End-to-end predictions override intent-based predictions
3. Higher confidence wins
4. Higher priority breaks ties (RulePolicy=6 > MemoizationPolicy=3 > TEDPolicy=1)

Since TED has the lowest default priority (`DEFAULT_POLICY_PRIORITY` = 1), it acts as the ML fallback when rules don't match.

Sources:
- [rasa/core/policies/ensemble.py:128-234]()
- [rasa/core/policies/ted_policy.py:348]()
- [rasa/core/policies/rule_policy.py:123]()
- [rasa/core/constants.py:10-20]()

## Debugging and Advanced Features

### Model Confidence

TED Policy can calculate confidence scores in different ways:

1. **Softmax**: Normalizes confidences so they sum to 1 (default)
2. **Auto**: Used with margin loss, typically produces cosine similarities

You can optionally renormalize the confidence scores of the top-N predictions by setting `renormalize_confidences` to `true`.

Sources:
- [rasa/utils/train_utils.py:393-414](rasa/utils/train_utils.py)
- [rasa/utils/train_utils.py:476-522](rasa/utils/train_utils.py)

### Entity Recognition

While primarily focused on action prediction, TED Policy can also be configured to predict entities in user utterances by setting `entity_recognition` to `true`.

Sources:
- [rasa/core/policies/ted_policy.py:485-503](rasa/core/policies/ted_policy.py)

## Conclusion

The TED Policy provides a sophisticated machine learning approach to dialogue management in Rasa. By leveraging transformer architectures and similarity-based action selection, it can learn complex conversation patterns from training data. Its flexible configuration options allow it to be adapted to different dialogue complexity levels and use cases.

When used alongside other policies like the Rule Policy, it forms part of a hybrid dialogue management system that combines the reliability of rule-based approaches with the flexibility of machine learning.

---

# Page: Training and Evaluation

# Training and Evaluation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [rasa/cli/arguments/data.py](rasa/cli/arguments/data.py)
- [rasa/cli/arguments/default_arguments.py](rasa/cli/arguments/default_arguments.py)
- [rasa/cli/arguments/interactive.py](rasa/cli/arguments/interactive.py)
- [rasa/cli/arguments/run.py](rasa/cli/arguments/run.py)
- [rasa/cli/arguments/shell.py](rasa/cli/arguments/shell.py)
- [rasa/cli/arguments/test.py](rasa/cli/arguments/test.py)
- [rasa/cli/arguments/train.py](rasa/cli/arguments/train.py)
- [rasa/cli/arguments/x.py](rasa/cli/arguments/x.py)
- [rasa/cli/data.py](rasa/cli/data.py)
- [rasa/cli/interactive.py](rasa/cli/interactive.py)
- [rasa/cli/run.py](rasa/cli/run.py)
- [rasa/cli/scaffold.py](rasa/cli/scaffold.py)
- [rasa/cli/shell.py](rasa/cli/shell.py)
- [rasa/cli/test.py](rasa/cli/test.py)
- [rasa/cli/train.py](rasa/cli/train.py)
- [rasa/cli/utils.py](rasa/cli/utils.py)
- [rasa/core/migrate.py](rasa/core/migrate.py)
- [rasa/core/train.py](rasa/core/train.py)
- [rasa/model.py](rasa/model.py)
- [rasa/nlu/test.py](rasa/nlu/test.py)
- [rasa/nlu/utils/__init__.py](rasa/nlu/utils/__init__.py)
- [rasa/utils/plotting.py](rasa/utils/plotting.py)
- [tests/cli/test_utils.py](tests/cli/test_utils.py)
- [tests/core/test_migrate.py](tests/core/test_migrate.py)
- [tests/core/test_training.py](tests/core/test_training.py)
- [tests/nlu/test_evaluation.py](tests/nlu/test_evaluation.py)
- [tests/nlu/test_utils.py](tests/nlu/test_utils.py)
- [tests/shared/core/test_constants.py](tests/shared/core/test_constants.py)
- [tests/test_model.py](tests/test_model.py)

</details>



## Purpose and Scope

This document describes Rasa's training and evaluation systems, which enable users to train conversational AI models and assess their performance. It covers the high-level workflows for model training, evaluation, and cross-validation, as well as the key components that implement these capabilities.

For detailed information about:
- The internal training pipeline architecture, see [Training Pipeline](#5.1)
- Training data file formats, see [Training Data Formats](#5.2)
- Specific evaluation metrics and testing workflows, see [Evaluation and Testing](#5.3)

---

## Training and Evaluation Overview

Rasa provides a complete lifecycle for developing conversational AI models:

1. **Training**: Build NLU and dialogue models from training data
2. **Evaluation**: Measure model performance on test data
3. **Cross-Validation**: Perform k-fold validation for robust performance estimates
4. **Model Comparison**: Compare multiple configurations to select the best approach

The training and evaluation workflows are closely integrated. Both can be invoked via CLI commands (`rasa train`, `rasa test`) or programmatically through the training and testing APIs.

**Sources**: [rasa/cli/train.py:1-241](), [rasa/cli/test.py:1-281](), [rasa/nlu/test.py:1-89]()

---

## Training Workflow Architecture

```mermaid
graph TD
    CLI["rasa train<br/>(cli/train.py)"]
    Validate["Data Validation<br/>validate_files()"]
    Importer["TrainingDataImporter<br/>Load data/domain/config"]
    
    CLI --> Validate
    Validate --> Importer
    
    Importer --> TrainDecision{"Training Type"}
    
    TrainDecision -->|"NLU + Core"| TrainAll["train()<br/>model_training.py"]
    TrainDecision -->|"NLU only"| TrainNLU["train_nlu()<br/>model_training.py"]
    TrainDecision -->|"Core only"| TrainCore["train_core()<br/>model_training.py"]
    
    TrainAll --> NLUPipeline["NLU Training<br/>DIET/Extractors/ResponseSelector"]
    TrainAll --> CorePolicies["Policy Training<br/>TEDPolicy/RulePolicy"]
    
    TrainNLU --> NLUPipeline
    TrainCore --> CorePolicies
    
    NLUPipeline --> Package["Package Model<br/>model.tar.gz"]
    CorePolicies --> Package
    
    Package --> Metadata["Add Metadata<br/>assistant_id<br/>model_id<br/>fingerprint"]
    
    Metadata --> Output["Output Directory<br/>models/"]
    
    style CLI fill:#e3f2fd
    style Package fill:#c8e6c9
    style Output fill:#fff9c4
```

**Diagram: Training Workflow from CLI to Packaged Model**

The training workflow begins with the CLI and proceeds through several stages:

1. **Data Validation**: The `validate_files()` function checks domain, NLU, and story files for consistency
2. **Data Import**: `TrainingDataImporter` aggregates all training data from multiple sources
3. **Training Execution**: Depending on the command, trains NLU, Core, or both
4. **Model Packaging**: Creates a compressed `.tar.gz` archive with all trained components
5. **Metadata Generation**: Embeds tracking information including assistant ID and fingerprint

**Sources**: [rasa/cli/train.py:67-122](), [rasa/cli/utils.py:215-256](), [rasa/model.py:1-119]()

---

## Evaluation Workflow Architecture

```mermaid
graph TD
    TestCLI["rasa test<br/>(cli/test.py)"]
    
    TestCLI --> TestType{"Test Type"}
    
    TestType -->|"NLU"| NLUTest["run_nlu_test_async()<br/>cli/test.py:149-243"]
    TestType -->|"Core"| CoreTest["run_core_test_async()<br/>cli/test.py:95-147"]
    TestType -->|"Both"| BothTest["test()<br/>cli/test.py:276-280"]
    
    NLUTest --> CrossValDecision{"Cross-Validation?"}
    CrossValDecision -->|"Yes"| CrossVal["cross_validate()<br/>nlu/test.py"]
    CrossValDecision -->|"No"| RunEval["run_evaluation()<br/>nlu/test.py"]
    
    CrossVal --> KFolds["K-Fold Splits<br/>Train/Test Data"]
    KFolds --> TrainFold["Train on K-1 Folds"]
    TrainFold --> EvalFold["Evaluate on 1 Fold"]
    EvalFold --> Loop{"More Folds?"}
    Loop -->|"Yes"| TrainFold
    Loop -->|"No"| CVResults["CVEvaluationResult<br/>train/test/evaluation metrics"]
    
    RunEval --> LoadModel["Load Model<br/>Agent.load()"]
    LoadModel --> GetEvalData["get_eval_data()<br/>Parse test data"]
    GetEvalData --> EvalComponents["Evaluate Components"]
    
    EvalComponents --> EvalIntents["evaluate_intents()<br/>Precision/Recall/F1"]
    EvalComponents --> EvalEntities["evaluate_entities()<br/>Per-extractor metrics"]
    EvalComponents --> EvalResponse["evaluate_response_selections()<br/>Response accuracy"]
    
    EvalIntents --> Reports["Generate Reports<br/>JSON/Confusion Matrix<br/>Histograms"]
    EvalEntities --> Reports
    EvalResponse --> Reports
    
    CVResults --> Reports
    
    Reports --> Output["Output Directory<br/>results/"]
    
    style TestCLI fill:#e3f2fd
    style Reports fill:#c8e6c9
    style Output fill:#fff9c4
```

**Diagram: Evaluation Workflow from CLI to Results**

The evaluation workflow supports multiple modes:

1. **Standard Evaluation**: Test a trained model on held-out test data
2. **Cross-Validation**: Perform k-fold validation to get robust performance estimates
3. **Model Comparison**: Compare multiple model configurations

Each mode produces detailed reports including precision, recall, F1 scores, confusion matrices, and confidence histograms.

**Sources**: [rasa/cli/test.py:149-243](), [rasa/nlu/test.py:1900-2024](), [rasa/nlu/test.py:556-652]()

---

## Evaluation Result Structures

Rasa evaluation produces structured results for different model components:

| Result Type | Named Tuple | Fields | Purpose |
|------------|-------------|--------|---------|
| Intent | `IntentEvaluationResult` | `intent_target`, `intent_prediction`, `message`, `confidence` | Compare predicted vs actual intents |
| Entity | `EntityEvaluationResult` | `entity_targets`, `entity_predictions`, `tokens`, `message` | Compare predicted vs actual entities |
| Response Selection | `ResponseSelectionEvaluationResult` | `intent_response_key_target`, `intent_response_key_prediction`, `message`, `confidence` | Compare response selections |
| Cross-Validation | `CVEvaluationResult` | `train`, `test`, `evaluation` | Aggregate metrics across folds |

These structures are defined in [rasa/nlu/test.py:89-114]() and used throughout the evaluation pipeline.

**Sources**: [rasa/nlu/test.py:89-114](), [rasa/nlu/test.py:556-652](), [rasa/nlu/test.py:839-952]()

---

## Cross-Validation Process

```mermaid
graph TD
    Start["cross_validate()<br/>nlu/test.py:1900"]
    
    Start --> SplitData["Split Data into K Folds<br/>StratifiedKFold"]
    
    SplitData --> Fold1["Fold 1"]
    SplitData --> Fold2["Fold 2"]
    SplitData --> FoldK["Fold K"]
    
    Fold1 --> Train1["Train on Folds 2-K<br/>train_nlu()"]
    Fold2 --> Train2["Train on Folds 1,3-K<br/>train_nlu()"]
    FoldK --> TrainK["Train on Folds 1-(K-1)<br/>train_nlu()"]
    
    Train1 --> Eval1["Evaluate on Fold 1<br/>combine_result()"]
    Train2 --> Eval2["Evaluate on Fold 2<br/>combine_result()"]
    TrainK --> EvalK["Evaluate on Fold K<br/>combine_result()"]
    
    Eval1 --> Metrics1["Intent/Entity/Response Metrics"]
    Eval2 --> Metrics2["Intent/Entity/Response Metrics"]
    EvalK --> MetricsK["Intent/Entity/Response Metrics"]
    
    Metrics1 --> Aggregate["Aggregate Results<br/>CVEvaluationResult"]
    Metrics2 --> Aggregate
    MetricsK --> Aggregate
    
    Aggregate --> TrainMetrics["train: Dict[str, List[float]]<br/>Accuracy/Precision/F1 per fold"]
    Aggregate --> TestMetrics["test: Dict[str, List[float]]<br/>Accuracy/Precision/F1 per fold"]
    Aggregate --> FinalEval["evaluation: Dict<br/>Final report + errors"]
    
    style Start fill:#e3f2fd
    style Aggregate fill:#c8e6c9
```

**Diagram: K-Fold Cross-Validation Process**

Cross-validation provides more reliable performance estimates by training and evaluating multiple times with different data splits. The `cross_validate()` function:

1. Splits training data into K stratified folds
2. For each fold, trains a model on K-1 folds and evaluates on the remaining fold
3. Aggregates metrics across all folds
4. Returns train and test performance for each fold, plus a final evaluation

The `CVEvaluationResult` contains three dictionaries:
- `train`: Training set metrics per fold (e.g., `{"Accuracy": [0.95, 0.96, 0.94], ...}`)
- `test`: Test set metrics per fold
- `evaluation`: Final aggregate report with errors and confused labels

**Sources**: [rasa/nlu/test.py:1900-2024](), [rasa/nlu/test.py:89-95](), [tests/nlu/test_evaluation.py:514-554]()

---

## Model Comparison and Benchmarking

Rasa supports comparing multiple model configurations to select the best approach:

```mermaid
graph LR
    Configs["Multiple Configs<br/>config1.yml<br/>config2.yml<br/>config3.yml"]
    
    Configs --> Compare["compare_nlu_models()<br/>model_testing.py"]
    
    Compare --> Runs["Multiple Runs<br/>runs=3"]
    
    Runs --> Run1["Run 1"]
    Runs --> Run2["Run 2"]
    Runs --> Run3["Run 3"]
    
    Run1 --> Exclusion["Exclusion Percentages<br/>0%, 25%, 50%, 75%"]
    Run2 --> Exclusion
    Run3 --> Exclusion
    
    Exclusion --> TrainMultiple["Train Each Config<br/>on Each Data Split"]
    
    TrainMultiple --> Results["Collect Results<br/>F1 scores per config"]
    
    Results --> Plot["Plot Comparison Curve<br/>plot_curve()"]
    
    Plot --> Output["results/<br/>comparison.pdf"]
    
    style Configs fill:#e3f2fd
    style Output fill:#c8e6c9
```

**Diagram: Model Comparison Workflow**

Model comparison trains multiple configurations with varying amounts of training data to assess:
- How each configuration performs with different data sizes
- Which configuration is most data-efficient
- Statistical variability across multiple runs

The comparison is invoked via `rasa test nlu --config config1.yml config2.yml config3.yml --runs 3 --percentages 0 25 50 75`.

**Sources**: [rasa/cli/test.py:219-225](), [rasa/utils/plotting.py:312-363]()

---

## CLI Commands Reference

### Training Commands

| Command | Function | Purpose |
|---------|----------|---------|
| `rasa train` | `run_training()` | Train both NLU and Core |
| `rasa train nlu` | `run_nlu_training()` | Train NLU only |
| `rasa train core` | `run_core_training()` | Train Core only |

**Key Arguments**:
- `--data`: Training data paths
- `--config`: Model configuration file
- `--domain`: Domain specification
- `--out`: Output directory for trained models
- `--finetune`: Path to model to finetune (or use latest if no path given)
- `--epoch-fraction`: Fraction of epochs for finetuning

**Sources**: [rasa/cli/train.py:67-122](), [rasa/cli/train.py:134-179](), [rasa/cli/train.py:181-216]()

### Testing Commands

| Command | Function | Purpose |
|---------|----------|---------|
| `rasa test` | `test()` | End-to-end testing |
| `rasa test nlu` | `run_nlu_test()` | Test NLU only |
| `rasa test core` | `run_core_test()` | Test Core only |

**Key Arguments**:
- `--model`: Trained model path
- `--nlu` / `--stories`: Test data paths
- `--out`: Output directory for results
- `--cross-validation`: Enable k-fold cross-validation
- `--folds`: Number of folds (default: 5)
- `--runs`: Number of comparison runs (default: 3)
- `--percentages`: Data exclusion percentages for comparison

**Sources**: [rasa/cli/test.py:245-264](), [rasa/cli/test.py:267-273](), [rasa/cli/test.py:276-280]()

---

## Key Evaluation Functions

### Intent Evaluation

The `evaluate_intents()` function [rasa/nlu/test.py:556-652]() evaluates intent classification:

```python
def evaluate_intents(
    intent_results: List[IntentEvaluationResult],
    output_directory: Optional[Text],
    successes: bool,
    errors: bool,
    disable_plotting: bool,
    report_as_dict: Optional[bool] = None,
) -> Dict
```

**Outputs**:
- Classification report with precision, recall, F1 per intent
- Confusion matrix (PNG)
- Confidence histogram (PNG)
- Success/error JSON files (optional)
- Confused labels for each intent

### Entity Evaluation

The `evaluate_entities()` function [rasa/nlu/test.py:839-952]() evaluates entity extraction per extractor:

```python
def evaluate_entities(
    entity_results: List[EntityEvaluationResult],
    extractors: Set[Text],
    output_directory: Optional[Text],
    successes: bool,
    errors: bool,
    disable_plotting: bool,
    report_as_dict: Optional[bool] = None,
) -> Dict
```

**Key Features**:
- Evaluates each entity extractor separately (DIETClassifier, CRFEntityExtractor, etc.)
- Token-level alignment of predictions with ground truth
- Handles overlapping entities
- Produces per-extractor confusion matrices and histograms

### Response Selection Evaluation

The `evaluate_response_selections()` function [rasa/nlu/test.py:387-501]() evaluates response selector performance:

```python
def evaluate_response_selections(
    response_selection_results: List[ResponseSelectionEvaluationResult],
    output_directory: Optional[Text],
    successes: bool,
    errors: bool,
    disable_plotting: bool,
    report_as_dict: Optional[bool] = None,
) -> Dict
```

**Sources**: [rasa/nlu/test.py:556-652](), [rasa/nlu/test.py:839-952](), [rasa/nlu/test.py:387-501]()

---

## Model Management

### Model Discovery and Selection

The `model.py` module [rasa/model.py:1-119]() provides utilities for finding and selecting models:

| Function | Purpose |
|----------|---------|
| `get_latest_model(path)` | Returns the most recently modified `.tar.gz` in a directory |
| `get_local_model(path)` | Validates and returns a local model path |
| `get_model_for_finetuning(path)` | Gets a validated model for finetuning |
| `project_fingerprint()` | Creates a hash from the Git repository |

These functions are used by the CLI to automatically select models when a directory is provided instead of a specific model file.

**Sources**: [rasa/model.py:19-73](), [rasa/model.py:76-104](), [rasa/model.py:106-118]()

---

## Data Validation Before Training

Before training, Rasa validates the training data to catch common errors:

```mermaid
graph TD
    Validate["validate_files()<br/>cli/utils.py:215"]
    
    Validate --> Importer["TrainingDataImporter<br/>Load all data"]
    
    Importer --> Validator["Validator.from_importer()<br/>validator.py"]
    
    Validator --> Checks{"Validation Checks"}
    
    Checks --> Domain["verify_domain_validity()<br/>Domain structure"]
    Checks --> NLU["verify_nlu()<br/>Intent examples"]
    Checks --> Stories["verify_story_structure()<br/>Story consistency"]
    Checks --> Actions["verify_actions_in_stories_rules()<br/>Action existence"]
    Checks --> Forms["verify_forms_in_stories_rules()<br/>Form usage"]
    Checks --> Slots["verify_form_slots()<br/>Slot mappings"]
    
    Domain --> Result{"All Valid?"}
    NLU --> Result
    Stories --> Result
    Actions --> Result
    Forms --> Result
    Slots --> Result
    
    Result -->|"Yes"| Success["Proceed to Training"]
    Result -->|"No"| Fail["Exit with Error<br/>sys.exit(1)"]
    
    style Validate fill:#e3f2fd
    style Success fill:#c8e6c9
    style Fail fill:#ffcdd2
```

**Diagram: Data Validation Process**

The validation process checks:
- **Domain validity**: Proper structure and unique entity/intent/slot names
- **NLU data**: Sufficient examples per intent, no duplicates
- **Story structure**: Valid action sequences, no contradictions
- **Action references**: All actions used in stories/rules are defined
- **Form configuration**: Required slots are properly mapped

If `--fail-on-validation-warnings` is set, warnings also cause training to abort.

**Sources**: [rasa/cli/utils.py:215-256](), [rasa/cli/utils.py:258-289](), [rasa/cli/train.py:92-99]()

---

## Evaluation Output Artifacts

Evaluation produces multiple output files in the results directory:

### NLU Evaluation Outputs

| File | Content | Generator |
|------|---------|-----------|
| `intent_report.json` | Per-intent precision/recall/F1 | `evaluate_intents()` |
| `intent_confusion_matrix.png` | Intent confusion visualization | `plot_confusion_matrix()` |
| `intent_histogram.png` | Confidence distribution | `plot_paired_histogram()` |
| `intent_errors.json` | Misclassified examples | `_get_intent_errors()` |
| `intent_successes.json` | Correctly classified examples | `write_intent_successes()` |
| `{extractor}_report.json` | Per-entity metrics for each extractor | `evaluate_entities()` |
| `{extractor}_confusion_matrix.png` | Entity confusion matrix | `plot_confusion_matrix()` |
| `{extractor}_histogram.png` | Entity confidence distribution | `plot_paired_histogram()` |
| `response_selection_report.json` | Response selector metrics | `evaluate_response_selections()` |

### Core Evaluation Outputs

| File | Content | Source Module |
|------|---------|---------------|
| `failed_test_stories.yml` | Stories with prediction errors | `rasa.core.test` |
| `successful_test_stories.yml` | Correctly predicted stories | `rasa.core.test` |
| `stories_with_warnings.yml` | Stories with warnings | `rasa.core.test` |

**Sources**: [rasa/nlu/test.py:689-693](), [rasa/utils/plotting.py:74-145](), [rasa/utils/plotting.py:220-310]()

---

## Plotting and Visualization

Rasa generates visual reports using matplotlib:

### Confusion Matrix

The `plot_confusion_matrix()` function [rasa/utils/plotting.py:74-145]() creates confusion matrices showing which classes are confused:

- **Diagonal**: Correct predictions
- **Off-diagonal**: Misclassifications
- **Color intensity**: Logarithmic scale (LogNorm) for better visibility

### Confidence Histograms

The `plot_paired_histogram()` function [rasa/utils/plotting.py:220-310]() creates side-by-side histograms showing:

- **Left (cyan)**: Confidence distribution for correct predictions
- **Right (red)**: Confidence distribution for incorrect predictions

This visualization helps identify if the model is well-calibrated (high confidence = correct, low confidence = incorrect).

**Sources**: [rasa/utils/plotting.py:74-145](), [rasa/utils/plotting.py:220-310](), [rasa/utils/plotting.py:17-51]()

---

## Integration with Training Data Formats

The evaluation system works with the same training data formats used for training. Test data can be provided in:

- **YAML format**: Stories, rules, and NLU examples in `.yml` files
- **JSON format**: Legacy NLU format (deprecated but supported)

The `TrainingDataImporter` loads test data using the same loaders as training data, ensuring consistency. For details on data formats, see [Training Data Formats](#5.2).

**Sources**: [rasa/cli/test.py:188-191](), [rasa/shared/importers/importer.py]()

---

## Finetuning Support

Both training and evaluation support model finetuning, where an existing model is loaded and retrained:

```python
# CLI usage
rasa train --finetune models/my-model.tar.gz --epoch-fraction 0.5
```

The `--finetune` argument accepts:
- **Model path**: Path to a specific model to finetune
- **No argument**: Uses latest model from output directory
- **`--epoch-fraction`**: Reduces training epochs (e.g., 0.5 = half the configured epochs)

The `get_model_for_finetuning()` function [rasa/model.py:76-104]() validates the provided model and returns its path.

**Sources**: [rasa/cli/train.py:124-132](), [rasa/model.py:76-104](), [rasa/cli/arguments/train.py:242-263]()

---

## Performance Metrics Summary

Rasa evaluation computes standard classification and extraction metrics:

### Classification Metrics (Intent, Response Selection)

- **Precision**: TP / (TP + FP) - How many predictions were correct
- **Recall**: TP / (TP + FN) - How many actual instances were found
- **F1 Score**: 2 × (Precision × Recall) / (Precision + Recall) - Harmonic mean
- **Accuracy**: (TP + TN) / Total - Overall correctness

### Entity Extraction Metrics

- **Token-level F1**: F1 score at the individual token level
- **Entity-level F1**: F1 score for complete entity spans
- **Per-extractor metrics**: Separate metrics for each entity extractor component

These metrics are computed using scikit-learn's classification report functionality and customized for Rasa's needs.

**Sources**: [rasa/nlu/test.py:655-687](), [rasa/model_testing.py]()

---

# Page: Training Pipeline

# Training Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.mdx](CHANGELOG.mdx)
- [LICENSE.txt](LICENSE.txt)
- [NOTICE](NOTICE)
- [README.md](README.md)
- [poetry.lock](poetry.lock)
- [pyproject.toml](pyproject.toml)
- [rasa/cli/data.py](rasa/cli/data.py)
- [rasa/cli/interactive.py](rasa/cli/interactive.py)
- [rasa/cli/run.py](rasa/cli/run.py)
- [rasa/cli/scaffold.py](rasa/cli/scaffold.py)
- [rasa/cli/shell.py](rasa/cli/shell.py)
- [rasa/cli/train.py](rasa/cli/train.py)
- [rasa/cli/utils.py](rasa/cli/utils.py)
- [rasa/core/train.py](rasa/core/train.py)
- [rasa/model.py](rasa/model.py)
- [rasa/version.py](rasa/version.py)
- [scripts/release.py](scripts/release.py)
- [tests/cli/test_utils.py](tests/cli/test_utils.py)
- [tests/shared/core/test_constants.py](tests/shared/core/test_constants.py)
- [tests/test_model.py](tests/test_model.py)

</details>



## Purpose and Scope

This page documents the training workflow in Rasa Open Source, covering how the `rasa train` command processes training data to produce a packaged model. This includes data validation, NLU and Core training execution, model packaging, and metadata embedding.

**Related pages:**
- For training data format specifications (YAML/JSON), see [Training Data Formats](#5.2)
- For model evaluation and testing workflows, see [Evaluation and Testing](#5.3)
- For NLU component architecture, see [NLU Components](#3)
- For dialogue policy architecture, see [Dialogue Policies](#4)

---

## Training Workflow Overview

The training pipeline orchestrates the entire process from raw training files to a packaged `.tar.gz` model. The workflow consists of:

1. **Data Import** - Load and aggregate training data from multiple sources
2. **Validation** (optional) - Check domain, NLU data, and story consistency
3. **NLU Training** - Train tokenizers, featurizers, classifiers, and extractors
4. **Core Training** - Train dialogue policies based on stories and rules
5. **Model Packaging** - Combine trained components into a single archive
6. **Metadata Embedding** - Add model ID, fingerprint, and assistant ID

### Command Flow Diagram

```mermaid
graph TD
    CLI["rasa train<br/>(rasa/cli/train.py)"]
    ParseArgs["parse arguments<br/>domain, config, data paths"]
    Validate["validate_files()<br/>(rasa/cli/utils.py:215)"]
    TrainAll["train_all()<br/>(rasa/model_training.py)"]
    TrainImporter["TrainingDataImporter.load_from_config()<br/>(rasa.shared.importers.importer)"]
    
    CLI --> ParseArgs
    ParseArgs --> CheckValidation{skip_validation?}
    CheckValidation -->|false| Validate
    CheckValidation -->|true| TrainImporter
    Validate --> TrainImporter
    
    TrainImporter --> TrainAll
    
    TrainAll --> NLUTrain["train_nlu()<br/>(rasa/model_training.py)"]
    TrainAll --> CoreTrain["train_core()<br/>(rasa/model_training.py)"]
    
    NLUTrain --> Package["package_model()<br/>model.tar.gz"]
    CoreTrain --> Package
    
    Package --> Metadata["embed metadata<br/>assistant_id<br/>model_id<br/>fingerprint"]
    
    Metadata --> Output["models/YYYYMMDD-HHMMSS.tar.gz"]
    
    style CLI fill:#f9f9f9
    style TrainAll fill:#f9f9f9
    style Output fill:#f9f9f9
```

**Sources:** [rasa/cli/train.py:67-122](), [rasa/cli/utils.py:215-256]()

---

## CLI Commands and Entry Points

### Main Training Command

The primary entry point is `rasa train`, implemented in [rasa/cli/train.py:67-122](). This command trains both NLU and Core components:

```bash
rasa train --data data/ --config config.yml --domain domain.yml --out models/
```

**Key arguments:**
- `--data`: Training data directory (NLU, stories, rules)
- `--config`: Configuration file path (pipeline and policies)
- `--domain`: Domain file path
- `--out`: Output directory for trained model
- `--fixed-model-name`: Custom name instead of timestamp
- `--force`: Force retraining even if data hasn't changed
- `--dry-run`: Validate without training
- `--finetune`: Path to model for finetuning (see below)
- `--epoch-fraction`: Fraction of epochs for finetuning

### Component-Specific Training

**NLU-only training:**
```bash
rasa train nlu --nlu data/nlu.yml --config config.yml
```
Entry point: [rasa/cli/train.py:181-216]()

**Core-only training:**
```bash
rasa train core --stories data/stories.yml --domain domain.yml --config config.yml
```
Entry point: [rasa/cli/train.py:134-179]()

### Training Mode Matrix

| Mode | CLI Command | Trains NLU | Trains Core | Entry Function |
|------|-------------|------------|-------------|----------------|
| Full | `rasa train` | ✓ | ✓ | `run_training()` |
| NLU-only | `rasa train nlu` | ✓ | - | `run_nlu_training()` |
| Core-only | `rasa train core` | - | ✓ | `run_core_training()` |
| Finetune | `rasa train --finetune <model>` | ✓ | ✓ | `run_training()` with model_to_finetune |

**Sources:** [rasa/cli/train.py:25-65](), [rasa/cli/train.py:134-179](), [rasa/cli/train.py:181-216]()

---

## Training Sequence

### Full Training Process

```mermaid
sequenceDiagram
    participant CLI as CLI<br/>(train.py)
    participant Validator as Validator<br/>(validator.py)
    participant Importer as TrainingDataImporter<br/>(importer.py)
    participant NLU as NLU Training<br/>(model_training.py)
    participant Core as Core Training<br/>(model_training.py)
    participant Packager as Model Packager
    
    CLI->>CLI: parse arguments<br/>domain, config, data
    CLI->>CLI: get_validated_config()<br/>check mandatory keys
    
    alt validation enabled
        CLI->>Validator: create from importer
        Validator->>Importer: load domain, nlu, stories
        Importer-->>Validator: training data
        Validator->>Validator: verify_domain_validity()
        Validator->>Validator: verify_nlu()
        Validator->>Validator: verify_story_structure()
        Validator-->>CLI: validation result
    end
    
    CLI->>Importer: load_from_config()<br/>aggregate data sources
    Importer->>Importer: load domain.yml
    Importer->>Importer: load nlu files
    Importer->>Importer: load story files
    Importer->>Importer: load rules
    Importer-->>CLI: TrainingDataImporter
    
    CLI->>NLU: train_nlu()<br/>config, nlu_data
    NLU->>NLU: build pipeline components
    NLU->>NLU: train each component
    NLU->>NLU: persist to temp directory
    NLU-->>CLI: nlu_model_path
    
    CLI->>Core: train_core()<br/>config, stories, domain
    Core->>Core: featurize stories
    Core->>Core: train each policy
    Core->>Core: persist to temp directory
    Core-->>CLI: core_model_path
    
    CLI->>Packager: package_model()<br/>nlu + core directories
    Packager->>Packager: create tar.gz archive
    Packager->>Packager: embed metadata<br/>assistant_id, model_id
    Packager->>Packager: calculate fingerprint
    Packager-->>CLI: models/YYYYMMDD-HHMMSS.tar.gz
```

**Sources:** [rasa/cli/train.py:67-122](), [rasa/cli/utils.py:215-256]()

---

## Data Validation

Pre-training validation ensures training data consistency before the expensive training process begins. Validation is enabled by default but can be skipped with `--skip-validation`.

### Validation Steps

The validation process is implemented in [rasa/cli/utils.py:215-256]() and checks:

1. **Domain Validity** (`_validate_domain`)
   - Domain YAML structure correctness
   - All actions in stories/rules exist in domain
   - All forms referenced exist
   - Slot mappings are valid
   - Form slots are properly defined

2. **NLU Data** (`_validate_nlu`)
   - Intent examples exist for all domain intents
   - No contradictory examples
   - Entity annotations are well-formed

3. **Story Structure** (`_validate_story_structure`)
   - No story conflicts (same context → different actions)
   - All story actions exist in domain
   - Rules don't contradict each other
   - Form activation/deactivation logic is valid

### Validation Configuration

```python
# From rasa/cli/train.py:92-99
if not args.skip_validation:
    logger.info("Started validating domain and training data...")
    importer = TrainingDataImporter.load_from_config(
        domain_path=args.domain, 
        training_data_paths=args.data, 
        config_path=config
    )
    rasa.cli.utils.validate_files(
        args.fail_on_validation_warnings, 
        args.validation_max_history, 
        importer
    )
```

**Command-line flags:**
- `--skip-validation`: Skip pre-training validation
- `--fail-on-validation-warnings`: Exit on warnings (not just errors)
- `--validation-max-history`: Maximum history depth for story validation

**Sources:** [rasa/cli/train.py:92-99](), [rasa/cli/utils.py:215-289]()

---

## Training Data Import

### TrainingDataImporter

The `TrainingDataImporter` class aggregates training data from multiple sources and formats. It provides a unified interface for accessing domain, NLU data, stories, and configuration.

```mermaid
graph TB
    Importer["TrainingDataImporter<br/>(rasa.shared.importers.importer)"]
    
    DomainFiles["domain.yml<br/>domain/*.yml"]
    NLUFiles["data/nlu.yml<br/>data/*.yml"]
    StoryFiles["data/stories.yml<br/>data/rules.yml"]
    ConfigFile["config.yml"]
    
    DomainFiles --> Importer
    NLUFiles --> Importer
    StoryFiles --> Importer
    ConfigFile --> Importer
    
    Importer --> GetDomain["get_domain()<br/>→ Domain"]
    Importer --> GetNLU["get_nlu_data()<br/>→ TrainingData"]
    Importer --> GetStories["get_stories()<br/>→ StoryGraph"]
    Importer --> GetConfig["get_config()<br/>→ Dict"]
    
    style Importer fill:#f9f9f9
```

**Usage:**
```python
# From rasa/cli/train.py:94-96
importer = TrainingDataImporter.load_from_config(
    domain_path=args.domain,
    training_data_paths=args.data,
    config_path=config
)
```

The importer handles:
- Loading YAML/JSON files
- Merging multiple domain files
- Combining NLU data from different files
- Parsing stories and rules
- Resolving includes and references

**Sources:** [rasa/cli/train.py:94-96](), [rasa/cli/data.py:148-160]()

---

## Model Packaging and Metadata

### Package Structure

Trained models are packaged as `.tar.gz` archives with the following structure:

```
model_YYYYMMDD-HHMMSS.tar.gz
├── nlu/
│   ├── component_1/
│   ├── component_2/
│   └── ...
├── core/
│   ├── policy_1/
│   ├── policy_2/
│   └── ...
└── fingerprint.json
```

### Model Naming

By default, models are named with timestamps: `model_20240115-143022.tar.gz`

Custom names can be specified with `--fixed-model-name`:
```bash
rasa train --fixed-model-name my_model
# Produces: my_model.tar.gz
```

### Metadata Embedding

Each model includes metadata embedded during packaging:

```python
# Metadata structure
{
    "assistant_id": "20240115-143022-amusing-name",  # From config.yml
    "model_id": "unique-uuid",                        # Generated
    "training_type": "both",                          # "nlu", "core", or "both"
    "fingerprint": {
        "config": "hash_of_config",
        "domain": "hash_of_domain", 
        "nlu_data": "hash_of_nlu_data",
        "stories": "hash_of_stories"
    }
}
```

**Assistant ID Generation:**
The `assistant_id` is required in `config.yml`. If missing or set to default, a pseudo-random value is generated and written back to the config file. See [rasa/cli/utils.py:117-145]().

**Sources:** [rasa/cli/utils.py:117-145]()

---

## Model Fingerprinting

### Purpose

Model fingerprinting prevents unnecessary retraining by comparing the hash of training inputs. If the fingerprint hasn't changed since the last training, Rasa skips retraining unless `--force` is specified.

### Fingerprint Components

The fingerprint is computed from:
- **Config file**: Hash of `config.yml` contents
- **Domain file**: Hash of domain YAML
- **NLU data**: Hash of all NLU training examples
- **Stories**: Hash of all story and rule files
- **Project Git commit** (optional): From [rasa/model.py:106-118]()

```python
# From rasa/model.py:106-118
def project_fingerprint() -> Optional[Text]:
    """Create a hash for the project in the current working directory.
    
    Returns:
        project hash
    """
    try:
        remote = check_output(
            ["git", "remote", "get-url", "origin"], stderr=DEVNULL
        )
        return hashlib.sha256(remote).hexdigest()
    except (CalledProcessError, OSError):
        return None
```

### Force Training

To bypass fingerprint checking and force retraining:
```bash
rasa train --force
```

**Sources:** [rasa/model.py:106-118]()

---

## Finetuning Mode

### Overview

Finetuning allows incremental training on top of an existing model, reusing learned weights and requiring fewer epochs. This is useful for:
- Adding new training examples without full retraining
- Adjusting to new data distributions
- Faster iteration during development

### Finetuning Workflow

```mermaid
graph LR
    PrevModel["Previous Model<br/>model.tar.gz"]
    ExtractWeights["Extract Weights<br/>from components"]
    NewData["New Training Data<br/>data/"]
    InitWeights["Initialize with<br/>Previous Weights"]
    PartialTrain["Train with<br/>--epoch-fraction"]
    NewModel["Finetuned Model<br/>new_model.tar.gz"]
    
    PrevModel --> ExtractWeights
    ExtractWeights --> InitWeights
    NewData --> InitWeights
    InitWeights --> PartialTrain
    PartialTrain --> NewModel
    
    style PrevModel fill:#f9f9f9
    style NewModel fill:#f9f9f9
```

### Finetuning Commands

**Finetune from specific model:**
```bash
rasa train --finetune models/20240115-143022.tar.gz --epoch-fraction 0.5
```

**Finetune from latest model in directory:**
```bash
rasa train --finetune models/ --epoch-fraction 0.5
```

The `--epoch-fraction` parameter controls training duration:
- `1.0` = Full epochs (same as fresh training)
- `0.5` = Half the epochs
- `0.1` = 10% of epochs (quick iteration)

### Model Selection for Finetuning

The logic for selecting which model to finetune is in [rasa/cli/train.py:124-131]():

```python
def _model_for_finetuning(args: argparse.Namespace) -> Optional[Text]:
    if args.finetune == train_arguments.USE_LATEST_MODEL_FOR_FINE_TUNING:
        # User specified --finetune without a path
        # Try to load latest model from output directory
        return args.out
    else:
        return args.finetune
```

If a directory is provided, `get_model_for_finetuning()` from [rasa/model.py:76-103]() selects the most recent model:

```python
def get_model_for_finetuning(
    previous_model_file_or_dir: Union[Path, Text]
) -> Optional[Path]:
    model_file: Optional[Union[Path, Text]] = previous_model_file_or_dir
    if Path(previous_model_file_or_dir).is_dir():
        logger.debug(
            f"Trying to load latest model from '{previous_model_file_or_dir}' for "
            f"finetuning."
        )
        model_file = get_latest_model(previous_model_file_or_dir)
    
    if model_file and Path(model_file).is_file():
        return Path(model_file)
    
    return None
```

**Sources:** [rasa/cli/train.py:124-131](), [rasa/model.py:76-103]()

---

## Additional Training Arguments

### Core Training Arguments

Extracted in [rasa/cli/train.py:218-226]():

| Argument | Purpose | Default |
|----------|---------|---------|
| `--augmentation` | Data augmentation factor for story training | 50 |
| `--debug-plots` | Generate policy attention visualizations | False |

### NLU Training Arguments

Extracted in [rasa/cli/train.py:229-235]():

| Argument | Purpose | Default |
|----------|---------|---------|
| `--num-threads` | Number of parallel threads for training | 1 |

### Model Output Arguments

| Argument | Purpose |
|----------|---------|
| `--out` | Output directory for model | `models/` |
| `--fixed-model-name` | Fixed name instead of timestamp | - |
| `--persist-nlu-data` | Include NLU training data in model | False |

**Sources:** [rasa/cli/train.py:218-240]()

---

## Dry Run Mode

Dry run mode validates the training pipeline without actually training:

```bash
rasa train --dry-run
```

This mode:
1. Validates all data files
2. Checks configuration correctness
3. Verifies all components can be instantiated
4. Does NOT execute training
5. Does NOT produce a model file

Useful for:
- CI/CD pipeline validation
- Quick configuration checking
- Debugging training setup issues

**Sources:** [rasa/cli/train.py:106]()

---

## Model Storage and Retrieval

### Getting Latest Model

The `get_latest_model()` function from [rasa/model.py:52-73]() finds the most recently modified model in a directory:

```python
def get_latest_model(model_path: Text = DEFAULT_MODELS_PATH) -> Optional[Text]:
    """Get the latest model from a path.
    
    Args:
        model_path: Path to a directory containing zipped models.
        
    Returns:
        Path to latest model in the given directory.
    """
    if not model_path:
        return None
    
    if not os.path.exists(model_path) or os.path.isfile(model_path):
        model_path = os.path.dirname(model_path)
    
    list_of_files = glob.glob(os.path.join(model_path, "*.tar.gz"))
    
    if len(list_of_files) == 0:
        return None
    
    return max(list_of_files, key=os.path.getmtime)
```

**Note:** Models are sorted by `mtime` (modification time), not by filename timestamp.

### Model Path Validation

The `get_local_model()` function from [rasa/model.py:19-49]() validates and resolves model paths:

- If path is a directory → returns latest model in directory
- If path is a file → validates it's a `.tar.gz` and returns it
- If path doesn't exist → raises `ModelNotFound` exception

**Sources:** [rasa/model.py:19-73]()

---

## Training Configuration Requirements

### Mandatory Configuration Keys

Different training modes require different config keys, validated by [rasa/cli/utils.py:95-114]():

**Full training (`rasa train`):**
- `assistant_id`
- `language` or `pipeline`
- `policies`

**NLU-only training (`rasa train nlu`):**
- `assistant_id`
- `language` or `pipeline`

**Core-only training (`rasa train core`):**
- `assistant_id`
- `policies`

Missing keys cause training to exit with error. See [rasa/shared/constants.py]() for constant definitions:
- `CONFIG_MANDATORY_KEYS` - For full training
- `CONFIG_MANDATORY_KEYS_NLU` - For NLU training
- `CONFIG_MANDATORY_KEYS_CORE` - For Core training

**Sources:** [rasa/cli/train.py:83](), [rasa/cli/train.py:162-164](), [rasa/cli/train.py:192](), [rasa/cli/utils.py:95-114]()

---

## Training Result Object

The training functions return a `TrainingResult` object containing:

```python
@dataclass
class TrainingResult:
    model: Optional[Text]  # Path to trained model, or None if failed
    code: int              # Exit code (0 = success, 1 = failure)
```

The CLI checks this result and exits with the appropriate code if `can_exit=True`:

```python
# From rasa/cli/train.py:118-119
if training_result.code != 0 and can_exit:
    sys.exit(training_result.code)
```

**Sources:** [rasa/cli/train.py:67-122]()

---

## Summary

The Rasa training pipeline orchestrates the complete workflow from raw YAML files to a packaged model:

1. **CLI parsing** (`rasa/cli/train.py`) validates arguments and paths
2. **Data import** via `TrainingDataImporter` aggregates all training data
3. **Validation** (optional) checks domain, NLU, and story consistency
4. **NLU training** builds and trains the component pipeline
5. **Core training** trains dialogue policies
6. **Packaging** combines components into `.tar.gz` with metadata
7. **Fingerprinting** enables incremental training and caching

The pipeline supports multiple training modes (full, NLU-only, Core-only, finetuning) and provides extensive configuration options for customization.

**Sources:** [rasa/cli/train.py:1-241](), [rasa/model.py:1-119](), [rasa/cli/utils.py:1-393](), [rasa/core/train.py:1-108]()

---

# Page: Training Data Formats

# Training Data Formats

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.typo-ci.yml](.typo-ci.yml)
- [docs/docs/command-line-interface.mdx](docs/docs/command-line-interface.mdx)
- [docs/docs/components.mdx](docs/docs/components.mdx)
- [docs/docs/default-actions.mdx](docs/docs/default-actions.mdx)
- [docs/docs/domain.mdx](docs/docs/domain.mdx)
- [docs/docs/forms.mdx](docs/docs/forms.mdx)
- [docs/docs/generating-nlu-data.mdx](docs/docs/generating-nlu-data.mdx)
- [docs/docs/introduction.mdx](docs/docs/introduction.mdx)
- [docs/docs/migration-guide.mdx](docs/docs/migration-guide.mdx)
- [docs/docs/nlu-training-data.mdx](docs/docs/nlu-training-data.mdx)
- [docs/docs/policies.mdx](docs/docs/policies.mdx)
- [docs/docs/rasa-pro.mdx](docs/docs/rasa-pro.mdx)
- [docs/docs/training-data-format.mdx](docs/docs/training-data-format.mdx)
- [docs/sidebars.js](docs/sidebars.js)
- [rasa/cli/data.py](rasa/cli/data.py)
- [rasa/cli/interactive.py](rasa/cli/interactive.py)
- [rasa/cli/run.py](rasa/cli/run.py)
- [rasa/cli/scaffold.py](rasa/cli/scaffold.py)
- [rasa/cli/shell.py](rasa/cli/shell.py)
- [rasa/cli/train.py](rasa/cli/train.py)
- [rasa/cli/utils.py](rasa/cli/utils.py)
- [rasa/core/train.py](rasa/core/train.py)
- [rasa/model.py](rasa/model.py)
- [rasa/nlu/extractors/entity_synonyms.py](rasa/nlu/extractors/entity_synonyms.py)
- [tests/cli/test_utils.py](tests/cli/test_utils.py)
- [tests/nlu/extractors/test_entity_synonyms.py](tests/nlu/extractors/test_entity_synonyms.py)
- [tests/shared/core/test_constants.py](tests/shared/core/test_constants.py)
- [tests/test_model.py](tests/test_model.py)

</details>



## Purpose and Scope

This page documents the file formats and data structures used to define training data in Rasa. Training data includes NLU examples (intents, entities, synonyms, regex patterns), stories (conversation flows), and rules (deterministic conversation patterns). 

For information about the training process itself, see [Training Pipeline](#5.1). For model evaluation procedures, see [Evaluation and Testing](#5.3). For domain definitions including responses and forms, see [Domain and Configuration](#2.3).

**Sources:** [docs/docs/training-data-format.mdx:1-33]()

---

## Format Overview

### Current Standard: YAML

Rasa uses YAML as the unified format for all training data since version 3.0. YAML files can contain any combination of NLU data, stories, and rules, allowing flexible organization of training data across multiple files.

**Top-Level YAML Keys:**

| Key | Purpose | Required |
|-----|---------|----------|
| `version` | Training data format version (currently "3.1") | Recommended |
| `nlu` | NLU training examples, entities, synonyms, regex | Optional |
| `stories` | Conversation flow training data | Optional |
| `rules` | Deterministic conversation patterns | Optional |

**Sources:** [docs/docs/training-data-format.mdx:35-55](), [rasa/shared/constants.py]()

### Legacy Formats

```mermaid
graph LR
    MD["Markdown Format<br/>(Removed in 3.0)"]
    JSON["JSON Format<br/>(Deprecated in 3.1)"]
    YAML["YAML Format<br/>(Current Standard)"]
    
    MD -->|rasa data convert<br/>in Rasa 2.x| YAML
    JSON -->|rasa data convert nlu| YAML
    
    style MD fill:#f9f9f9,stroke:#999,stroke-dasharray: 5 5
    style JSON fill:#fff3cd,stroke:#856404
    style YAML fill:#d4edda,stroke:#155724
```

**Markdown Format**: Completely removed in Rasa 3.0. Must be converted using Rasa 2.x before upgrading.

**JSON Format**: Deprecated as of Rasa 3.1, will be removed in Rasa 4.0. Convert using `rasa data convert nlu -f yaml --data <path>`.

**Sources:** [docs/docs/migration-guide.mdx:31-50](), [rasa/cli/data.py:243-256]()

---

## File Structure and Organization

### Multi-File Support

Training data can be split across multiple files in any directory structure. The `TrainingDataImporter` recursively scans directories and aggregates all valid training files.

```mermaid
graph TB
    Root["data/"]
    NLU["nlu/"]
    Stories["stories/"]
    
    Root --> NLU
    Root --> Stories
    
    NLU --> nlu1["intents.yml"]
    NLU --> nlu2["entities.yml"]
    NLU --> nlu3["lookups.yml"]
    
    Stories --> s1["happy_paths.yml"]
    Stories --> s2["edge_cases.yml"]
    Stories --> r1["rules.yml"]
    
    Importer["TrainingDataImporter"]
    Validator["rasa data validate"]
    
    Root -.->|loads from| Importer
    Importer -.->|reads all yml| nlu1
    Importer -.->|reads all yml| nlu2
    Importer -.->|reads all yml| s1
    Importer -.->|reads all yml| r1
    
    Validator -.->|validates| Importer
```

**Key Classes:**
- `TrainingDataImporter`: [rasa/shared/importers/importer.py]() - Main interface for loading training data
- `YAMLStoryReader`: [rasa/shared/core/training_data/story_reader/yaml_story_reader.py]() - Parses story YAML files
- `RasaNLUReader`: [rasa/shared/nlu/training_data/formats/]() - Parses NLU YAML files

**Sources:** [docs/docs/training-data-format.mdx:14-17](), [rasa/cli/data.py:148-161](), [rasa/shared/importers/importer.py]()

---

## NLU Training Data Format

### Basic Structure

```yaml
version: "3.1"

nlu:
- intent: greet
  examples: |
    - hey
    - hello
    - hi there

- intent: goodbye
  examples: |
    - bye
    - see you later
    - goodbye
```

### Entity Annotations

Rasa supports two syntaxes for annotating entities in training examples:

**Inline Syntax** (for simple entities):
```yaml
nlu:
- intent: book_flight
  examples: |
    - book a flight to [Berlin](city)
    - I want to fly to [London](city)
    - [tomorrow](date) to [Paris](city)
```

**Extended Syntax** (for entities with roles, groups, or custom attributes):
```yaml
nlu:
- intent: book_flight
  examples: |
    - book from [Berlin]{"entity": "city", "role": "origin"} to [Paris]{"entity": "city", "role": "destination"}
    - I want [2 pizzas]{"entity": "quantity", "group": "1"} and [3 salads]{"entity": "quantity", "group": "2"}
```

**Entity Annotation Flow:**

```mermaid
graph LR
    Text["Raw Text:<br/>'book to Berlin'"]
    Annotated["Annotated:<br/>'book to [Berlin](city)'"]
    Message["Message Object"]
    Entities["entities: [{<br/>  entity: 'city',<br/>  value: 'Berlin',<br/>  start: 8,<br/>  end: 14<br/>}]"]
    
    Text -->|Manual Annotation| Annotated
    Annotated -->|TrainingData.load| Message
    Message -->|Entity Extraction| Entities
```

**Sources:** [docs/docs/training-data-format.mdx:164-235](), [docs/docs/nlu-training-data.mdx:28-36](), [rasa/shared/nlu/training_data/message.py]()

### Synonyms

Entity synonyms map extracted entity values to canonical forms:

```yaml
nlu:
- synonym: credit
  examples: |
    - credit card account
    - credit account
    
- synonym: New York City
  examples: |
    - NYC
    - ny
    - the big apple
```

**Processing Flow:**

```mermaid
graph LR
    Extractor["Entity Extractor<br/>(DIET/CRF/Regex)"]
    Raw["Extracted: 'NYC'"]
    Mapper["EntitySynonymMapper"]
    Canonical["Mapped: 'New York City'"]
    
    Extractor -->|extracts| Raw
    Raw -->|EntitySynonymMapper.process| Mapper
    Mapper -->|lookup in<br/>synonym dict| Canonical
```

**Implementation:** `EntitySynonymMapper` class loads synonym mappings during training and applies them during inference.

**Sources:** [docs/docs/nlu-training-data.mdx:37-68](), [rasa/nlu/extractors/entity_synonyms.py:25-98](), [tests/nlu/extractors/test_entity_synonyms.py:10-23]()

### Regular Expressions

Regular expressions provide features for intent classification and entity extraction:

```yaml
nlu:
- regex: account_number
  examples: |
    - \d{10,12}
    
- regex: zipcode
  examples: |
    - [0-9]{5}
    
- regex: help_request
  examples: |
    - \bhelp\b
    - \bassist\b
```

**Components Using Regex:**
- `RegexFeaturizer`: [rasa/nlu/featurizers/sparse_featurizer/regex_featurizer.py]() - Creates features for ML classifiers
- `RegexEntityExtractor`: [rasa/nlu/extractors/regex_entity_extractor.py]() - Directly extracts entities matching patterns

**Sources:** [docs/docs/training-data-format.mdx:145-152](), [docs/docs/nlu-training-data.mdx:69-99]()

### Lookup Tables

Lookup tables provide large lists of examples for entity extraction:

```yaml
nlu:
- lookup: country
  examples: |
    - Afghanistan
    - Albania
    - Algeria
    - Andorra
    
- lookup: product
  examples: path/to/products.txt
```

Lookup tables can be inline (in YAML) or reference external text files. Each line in the file becomes a lookup example.

**Sources:** [docs/docs/training-data-format.mdx:154-163](), [docs/docs/nlu-training-data.mdx:100-129]()

### Metadata

Training examples can include metadata for custom NLU components:

```yaml
nlu:
- intent: greet
  metadata:
    sentiment: positive
  examples:
  - text: |
      hey there!
    metadata:
      language_variant: informal
  - text: |
      good morning
    metadata:
      language_variant: formal
```

**Sources:** [docs/docs/training-data-format.mdx:178-213]()

---

## Stories Format

Stories define example conversation flows for training dialogue management policies.

### Basic Story Structure

```yaml
version: "3.1"

stories:
- story: greet and ask weather
  steps:
  - intent: greet
  - action: utter_greet
  - intent: ask_weather
  - action: utter_weather
  
- story: book restaurant
  steps:
  - intent: book_restaurant
  - action: restaurant_form
  - active_loop: restaurant_form
  - active_loop: null
  - action: utter_booking_complete
```

### Story Components

```mermaid
graph TB
    Story["Story Definition"]
    Steps["steps: []"]
    Intent["- intent: user_intent"]
    Action["- action: bot_action"]
    Slot["- slot_was_set:<br/>    - slot_name: value"]
    Loop["- active_loop: form_name"]
    Checkpoint["- checkpoint: checkpoint_name"]
    OrStatement["- or:<br/>    - intent: intent1<br/>    - intent: intent2"]
    
    Story --> Steps
    Steps --> Intent
    Steps --> Action
    Steps --> Slot
    Steps --> Loop
    Steps --> Checkpoint
    Steps --> OrStatement
    
    Intent -.->|user message| Action
    Action -.->|bot response| Intent
    Slot -.->|state change| Action
    Loop -.->|form active| Action
```

**Key Story Elements:**

| Element | Format | Purpose |
|---------|--------|---------|
| `intent` | `- intent: intent_name` | User message intent |
| `action` | `- action: action_name` | Bot action/response |
| `slot_was_set` | `- slot_was_set: [...]` | Slot values set |
| `active_loop` | `- active_loop: form_name` | Form activation state |
| `checkpoint` | `- checkpoint: name` | Story reuse point |
| `or` | `- or: [...]` | Alternative paths |

**Sources:** [docs/docs/training-data-format.mdx:296-396](), [rasa/shared/core/training_data/story_reader/yaml_story_reader.py]()

### Slot Events

```yaml
stories:
- story: user provides location
  steps:
  - intent: provide_location
    entities:
    - location
  - slot_was_set:
    - location: berlin
  - action: utter_location_confirmed
```

**Sources:** [docs/docs/training-data-format.mdx:348-373]()

### Checkpoints and Story Reuse

```yaml
stories:
- story: beginning part
  steps:
  - intent: greet
  - action: utter_greet
  - checkpoint: greet_completed

- story: path 1 after greeting
  steps:
  - checkpoint: greet_completed
  - intent: ask_weather
  - action: utter_weather
  
- story: path 2 after greeting
  steps:
  - checkpoint: greet_completed
  - intent: goodbye
  - action: utter_goodbye
```

**Sources:** [docs/docs/training-data-format.mdx:374-396]()

---

## Rules Format

Rules define deterministic conversation patterns that always apply.

```yaml
version: "3.1"

rules:
- rule: Say goodbye when user says goodbye
  steps:
  - intent: goodbye
  - action: utter_goodbye

- rule: Activate restaurant form
  steps:
  - intent: request_restaurant
  - action: restaurant_form
  - active_loop: restaurant_form

- rule: Submit restaurant form
  condition:
  - active_loop: restaurant_form
  steps:
  - action: restaurant_form
  - active_loop: null
  - slot_was_set:
    - requested_slot: null
  - action: utter_submit
```

### Rule vs Story

```mermaid
graph TB
    Input["User Message"]
    
    RuleCheck{"Matches Rule?"}
    RulePolicy["RulePolicy<br/>(Priority: 6)<br/>Confidence: 1.0"]
    
    StoryCheck{"Similar to Story?"}
    TEDPolicy["TEDPolicy<br/>(Priority: 1)<br/>ML Prediction"]
    
    Ensemble["PolicyEnsemble"]
    Decision["Action Prediction"]
    
    Input --> RuleCheck
    RuleCheck -->|Yes| RulePolicy
    RuleCheck -->|No| StoryCheck
    StoryCheck -->|Yes| TEDPolicy
    
    RulePolicy --> Ensemble
    TEDPolicy --> Ensemble
    Ensemble --> Decision
    
    Note1["Rules: Deterministic<br/>Always trigger when conditions match"]
    Note2["Stories: Probabilistic<br/>Learn patterns, allow flexibility"]
    
    RulePolicy -.-> Note1
    TEDPolicy -.-> Note2
```

**Sources:** [docs/docs/training-data-format.mdx:398-476](), [docs/docs/rules.mdx](), [docs/docs/policies.mdx:49-79]()

---

## Test Stories Format

Test stories validate assistant behavior and use extended syntax with actual user text:

```yaml
stories:
- story: test happy path
  steps:
  - user: |
      hello there
    intent: greet
  - action: utter_greet
  - user: |
      what's the weather like?
    intent: ask_weather
  - action: utter_weather
```

Test files must:
- Be in a separate file with `test_` prefix
- Include actual user text under `user` key
- Optionally specify expected `intent` for validation

**Sources:** [docs/docs/training-data-format.mdx:89-105](), [docs/docs/training-data-format.mdx:515-551]()

---

## Format Detection and Loading

### File Extension Detection

Rasa determines file format based on extension and content:

```mermaid
graph TB
    File["Training Data File"]
    
    ExtCheck{"File Extension?"}
    YML[".yml / .yaml"]
    JSON[".json"]
    
    ContentCheck{"Content Type?"}
    NLU["NLU Data<br/>(intents, entities)"]
    Stories["Stories<br/>(conversation flows)"]
    Rules["Rules<br/>(deterministic patterns)"]
    Domain["Domain<br/>(responses, slots)"]
    
    Readers["Format Readers"]
    YAMLReader["RasaYAMLReader"]
    JSONReader["RasaJSONReader"]
    
    LoadedData["TrainingData Object"]
    
    File --> ExtCheck
    ExtCheck --> YML
    ExtCheck --> JSON
    
    YML --> ContentCheck
    JSON --> ContentCheck
    
    ContentCheck --> NLU
    ContentCheck --> Stories
    ContentCheck --> Rules
    ContentCheck --> Domain
    
    NLU --> Readers
    Stories --> Readers
    Rules --> Readers
    
    Readers --> YAMLReader
    Readers --> JSONReader
    
    YAMLReader --> LoadedData
    JSONReader --> LoadedData
```

**Key Functions:**
- `get_file_format_extension()`: [rasa/shared/nlu/training_data/util.py]() - Detects format from path
- `TrainingDataImporter.load_from_config()`: [rasa/shared/importers/importer.py]() - Factory for importers
- `RasaFileImporter`: [rasa/shared/importers/rasa.py]() - Default importer implementation

**Sources:** [rasa/cli/data.py:183](), [rasa/shared/importers/importer.py](), [rasa/shared/nlu/training_data/util.py]()

### Training Data Aggregation

```mermaid
sequenceDiagram
    participant CLI as rasa train
    participant Importer as TrainingDataImporter
    participant Reader as YAMLStoryReader
    participant NLU as TrainingData
    participant Stories as StoryGraph
    
    CLI->>Importer: load_from_config(domain, data, config)
    Importer->>Importer: Scan data directories
    
    loop For each .yml file
        Importer->>Reader: read file
        Reader->>Reader: Parse YAML
        Reader-->>Importer: Return parsed content
    end
    
    Importer->>NLU: Aggregate NLU data
    Importer->>Stories: Aggregate stories
    
    NLU-->>Importer: Merged training data
    Stories-->>Importer: Merged story graph
    
    Importer-->>CLI: Combined training data
```

**Sources:** [rasa/cli/train.py:94-99](), [rasa/shared/importers/importer.py]()

---

## Data Conversion

### CLI Commands

Rasa provides commands to convert between formats:

```bash
# Convert NLU data from JSON to YAML
rasa data convert nlu -f yaml --data path/to/nlu.json --out path/to/output

# Convert NLU data from YAML to JSON (deprecated)
rasa data convert nlu -f json --data path/to/nlu.yml --out path/to/output

# Migrate domain from 2.0 to 3.0 format
rasa data migrate --domain path/to/domain.yml --out path/to/output
```

**Implementation:**

```mermaid
graph LR
    Input["Input File<br/>(JSON/YAML)"]
    Detector["Format Detector"]
    Loader["Format-Specific Loader"]
    
    TrainingData["TrainingData Object<br/>(Internal Representation)"]
    
    Writer["Format-Specific Writer"]
    Output["Output File<br/>(YAML/JSON)"]
    
    Input --> Detector
    Detector --> Loader
    Loader --> TrainingData
    TrainingData --> Writer
    Writer --> Output
    
    Detector -.->|RasaJSONReader| Loader
    Detector -.->|RasaYAMLReader| Loader
    
    Writer -.->|RasaYAMLWriter| Output
    Writer -.->|RasaJSONWriter| Output
```

**Key Functions:**
- `convert_training_data()`: [rasa/nlu/convert.py]() - Main conversion logic
- `_convert_nlu_data()`: [rasa/cli/data.py:243-256]() - CLI handler for NLU conversion
- `_migrate_domain()`: [rasa/cli/data.py:272-275]() - CLI handler for domain migration

**Sources:** [rasa/cli/data.py:54-75](), [rasa/cli/data.py:243-256](), [rasa/cli/data.py:258-276](), [docs/docs/migration-guide.mdx:31-50]()

### Conversion Classes

| Class | Purpose | Location |
|-------|---------|----------|
| `TrainingDataWriter` | Abstract writer interface | `rasa/shared/nlu/training_data/formats/` |
| `RasaYAMLWriter` | Writes YAML format | `rasa/shared/nlu/training_data/formats/rasa_yaml.py` |
| `RasaJSONWriter` | Writes JSON format (deprecated) | `rasa/shared/nlu/training_data/formats/rasa.py` |
| `MarkdownWriter` | Writes Markdown (removed) | Removed in 3.0 |

**Sources:** [rasa/shared/nlu/training_data/formats/](), [docs/docs/migration-guide.mdx:40-50]()

---

## Data Validation

### Validation Commands

```bash
# Validate all training data
rasa data validate

# Validate only story structure
rasa data validate stories --max-history 5

# Fail on warnings (for CI/CD)
rasa data validate --fail-on-warnings
```

### Validation Checks

```mermaid
graph TB
    Start["rasa data validate"]
    
    DomainCheck["Domain Validation"]
    NLUCheck["NLU Validation"]
    StoryCheck["Story Validation"]
    
    Start --> DomainCheck
    Start --> NLUCheck
    Start --> StoryCheck
    
    DomainCheck --> D1["Domain validity"]
    DomainCheck --> D2["Actions in stories exist"]
    DomainCheck --> D3["Forms in stories exist"]
    DomainCheck --> D4["Form slots match domain"]
    DomainCheck --> D5["Slot mappings valid"]
    
    NLUCheck --> N1["Intent examples exist"]
    NLUCheck --> N2["Entity annotations valid"]
    NLUCheck --> N3["No contradictions"]
    
    StoryCheck --> S1["Story structure valid"]
    StoryCheck --> S2["No unreachable states"]
    StoryCheck --> S3["Sufficient training coverage"]
    
    Report["Validation Report"]
    
    D1 --> Report
    D2 --> Report
    D3 --> Report
    D4 --> Report
    D5 --> Report
    N1 --> Report
    N2 --> Report
    N3 --> Report
    S1 --> Report
    S2 --> Report
    S3 --> Report
```

**Validator Implementation:**
- `Validator.from_importer()`: [rasa/validator.py]() - Creates validator from training data
- `validate_files()`: [rasa/cli/utils.py:215-256]() - CLI validation entrypoint
- `verify_domain_validity()`: Checks domain structure
- `verify_nlu()`: Validates NLU training data
- `verify_story_structure()`: Validates conversation flows

**Sources:** [rasa/cli/utils.py:215-289](), [rasa/cli/data.py:111-146](), [rasa/validator.py]()

---

## Data Splitting

Rasa provides commands to split training data into train/test sets:

```bash
# Split NLU data (80/20 by default)
rasa data split nlu --training-fraction 0.8 --out output_dir

# Split stories
rasa data split stories --training-fraction 0.8 --out output_dir

# Use custom random seed for reproducibility
rasa data split nlu --random-seed 42
```

### Split Implementation

```mermaid
graph LR
    Input["Training Data<br/>(all examples)"]
    Splitter["train_test_split"]
    Train["training_data.yml<br/>(80%)"]
    Test["test_data.yml<br/>(20%)"]
    
    Input -->|TrainingData.train_test_split| Splitter
    Splitter --> Train
    Splitter --> Test
    
    Note["Uses sklearn.model_selection<br/>for stratified splitting"]
    Splitter -.-> Note
```

**Key Functions:**
- `split_nlu_data()`: [rasa/cli/data.py:173-191]() - Splits NLU examples
- `split_stories_data()`: [rasa/cli/data.py:193-241]() - Splits story files
- `TrainingData.train_test_split()`: [rasa/shared/nlu/training_data/training_data.py]() - Core split logic

**Sources:** [rasa/cli/data.py:76-109](), [rasa/cli/data.py:173-241]()

---

## Summary: Format Decision Matrix

| Use Case | Format | Key Features | Components |
|----------|--------|--------------|------------|
| Intent classification | YAML NLU | Intent examples, entities | `DIETClassifier`, `ResponseSelector` |
| Entity extraction | YAML NLU | Entity annotations, synonyms | `DIETClassifier`, `CRFEntityExtractor` |
| Pattern matching | YAML NLU | Regex, lookup tables | `RegexFeaturizer`, `RegexEntityExtractor` |
| Conversation flows | YAML Stories | User/bot turns, slot events | `TEDPolicy`, `UnexpecTEDIntentPolicy` |
| Fixed behaviors | YAML Rules | Deterministic patterns | `RulePolicy` |
| E2E Testing | YAML Test Stories | Actual user text + expected intents | `rasa test` |

**Sources:** [docs/docs/training-data-format.mdx:1-551](), [docs/docs/components.mdx](), [docs/docs/policies.mdx]()

---

# Page: Evaluation and Testing

# Evaluation and Testing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [rasa/cli/arguments/data.py](rasa/cli/arguments/data.py)
- [rasa/cli/arguments/default_arguments.py](rasa/cli/arguments/default_arguments.py)
- [rasa/cli/arguments/interactive.py](rasa/cli/arguments/interactive.py)
- [rasa/cli/arguments/run.py](rasa/cli/arguments/run.py)
- [rasa/cli/arguments/shell.py](rasa/cli/arguments/shell.py)
- [rasa/cli/arguments/test.py](rasa/cli/arguments/test.py)
- [rasa/cli/arguments/train.py](rasa/cli/arguments/train.py)
- [rasa/cli/arguments/x.py](rasa/cli/arguments/x.py)
- [rasa/cli/data.py](rasa/cli/data.py)
- [rasa/cli/interactive.py](rasa/cli/interactive.py)
- [rasa/cli/run.py](rasa/cli/run.py)
- [rasa/cli/scaffold.py](rasa/cli/scaffold.py)
- [rasa/cli/shell.py](rasa/cli/shell.py)
- [rasa/cli/test.py](rasa/cli/test.py)
- [rasa/cli/train.py](rasa/cli/train.py)
- [rasa/cli/utils.py](rasa/cli/utils.py)
- [rasa/core/migrate.py](rasa/core/migrate.py)
- [rasa/core/train.py](rasa/core/train.py)
- [rasa/model.py](rasa/model.py)
- [rasa/nlu/test.py](rasa/nlu/test.py)
- [rasa/nlu/utils/__init__.py](rasa/nlu/utils/__init__.py)
- [rasa/utils/plotting.py](rasa/utils/plotting.py)
- [tests/cli/test_utils.py](tests/cli/test_utils.py)
- [tests/core/test_migrate.py](tests/core/test_migrate.py)
- [tests/core/test_training.py](tests/core/test_training.py)
- [tests/nlu/test_evaluation.py](tests/nlu/test_evaluation.py)
- [tests/nlu/test_utils.py](tests/nlu/test_utils.py)
- [tests/shared/core/test_constants.py](tests/shared/core/test_constants.py)
- [tests/test_model.py](tests/test_model.py)

</details>



The evaluation and testing system assesses trained model performance through metrics, cross-validation, and report generation. This page documents the evaluation components, CLI testing commands, and output formats.

For information about training models, see [Training Pipeline](#5.1).

## System Architecture

The evaluation system consists of CLI commands, evaluation functions, and report generators:

**Evaluation System Components**
```mermaid
graph TD
    CLI["rasa.cli.test module"] -->|"calls"| RunNLUTest["run_nlu_test_async()"]
    CLI -->|"calls"| RunCoreTest["run_core_test_async()"]
    
    RunNLUTest -->|"invokes"| TestNLU["test_nlu()"]
    RunNLUTest -->|"invokes"| PerformCV["perform_nlu_cross_validation()"]
    RunNLUTest -->|"invokes"| CompareModels["compare_nlu_models()"]
    
    TestNLU -->|"calls"| RunEval["run_evaluation()"]
    RunEval -->|"uses"| GetEvalData["get_eval_data()"]
    GetEvalData -->|"returns"| IntentResults["List[IntentEvaluationResult]"]
    GetEvalData -->|"returns"| EntityResults["List[EntityEvaluationResult]"]
    GetEvalData -->|"returns"| ResponseResults["List[ResponseSelectionEvaluationResult]"]
    
    IntentResults -->|"processed by"| EvaluateIntents["evaluate_intents()"]
    EntityResults -->|"processed by"| EvaluateEntities["evaluate_entities()"]
    ResponseResults -->|"processed by"| EvaluateResponses["evaluate_response_selections()"]
    
    EvaluateIntents -->|"generates"| IntentReport["intent_report.json"]
    EvaluateEntities -->|"generates"| EntityReport["*_report.json per extractor"]
    EvaluateResponses -->|"generates"| ResponseReport["response_selection_report.json"]
    
    EvaluateIntents -->|"generates"| IntentPlots["intent_confusion_matrix.png<br/>intent_histogram.png"]
    EvaluateEntities -->|"generates"| EntityPlots["*_confusion_matrix.png<br/>*_histogram.png"]
    
    RunCoreTest -->|"invokes"| TestCore["test_core()"]
    TestCore -->|"uses"| EvaluateStories["_generate_trackers_and_run_evaluation()"]
    EvaluateStories -->|"returns"| StoryEval["StoryEvaluation"]
    StoryEval -->|"generates"| CoreReports["failed_stories.yml<br/>successful_stories.yml<br/>stories_with_warnings.yml"]
```

Sources:
- [rasa/cli/test.py:149-243]()(CLI entry points)
- [rasa/nlu/test.py:1323-1425]()(run_evaluation function)
- [rasa/nlu/test.py:556-652]()(evaluate_intents)
- [rasa/nlu/test.py:839-952]()(evaluate_entities)
- [rasa/model_testing.py]()(test_nlu, test_core functions)

## NLU Evaluation

NLU evaluation assesses how well the model understands user messages by evaluating intent classification, entity extraction, and response selection.

### Intent Evaluation

Intent evaluation compares predicted intents against expected intents and computes classification metrics.

**Intent Evaluation Data Flow**
```mermaid
flowchart TD
    TestData["TrainingData"] -->|"processed by"| GetEvalData["get_eval_data()"]
    Agent["Agent.processor"] -->|"parses messages"| GetEvalData
    
    GetEvalData -->|"creates"| IntentResults["List[IntentEvaluationResult]<br/>(intent_target, intent_prediction,<br/>message, confidence)"]
    
    IntentResults -->|"filtered by"| RemoveEmpty["remove_empty_intent_examples()"]
    RemoveEmpty -->|"passed to"| EvaluateIntents["evaluate_intents()"]
    
    EvaluateIntents -->|"calls"| TargetsPredictions["_targets_predictions_from()"]
    TargetsPredictions -->|"extracts"| Lists["target_intents: List[Text]<br/>predicted_intents: List[Text]"]
    
    Lists -->|"passed to"| CalculateReport["_calculate_report()"]
    CalculateReport -->|"uses sklearn"| ConfusionMatrix["sklearn.metrics.confusion_matrix()"]
    CalculateReport -->|"uses"| GetMetrics["get_evaluation_metrics()<br/>(precision, recall, f1, accuracy)"]
    
    CalculateReport -->|"enhances with"| AddConfused["_add_confused_labels_to_report()"]
    AddConfused -->|"generates"| Report["Dict with per-intent metrics<br/>and 'confused_with' field"]
    
    EvaluateIntents -->|"writes"| IntentReport["intent_report.json"]
    EvaluateIntents -->|"writes if successes=True"| IntentSuccesses["intent_successes.json"]
    EvaluateIntents -->|"writes if errors=True"| IntentErrors["intent_errors.json"]
    EvaluateIntents -->|"plots if not disabled"| Plots["intent_confusion_matrix.png<br/>intent_histogram.png"]
```

**Key Data Structures:**
- `IntentEvaluationResult = namedtuple("IntentEvaluationResult", "intent_target intent_prediction message confidence")`
- Each result stores the expected intent, predicted intent, original message text, and prediction confidence

Sources:
- [rasa/nlu/test.py:99-101]()(IntentEvaluationResult definition)
- [rasa/nlu/test.py:556-652]()(evaluate_intents implementation)
- [rasa/nlu/test.py:655-686]()(report calculation)
- [rasa/nlu/test.py:503-553]()(confused labels addition)
- [rasa/nlu/test.py:1240-1320]()(get_eval_data)

### Entity Evaluation

Entity evaluation aligns predicted entities with expected entities at the token level and computes metrics per extractor.

**Entity Evaluation Process**
```mermaid
flowchart TD
    EntityResults["List[EntityEvaluationResult]<br/>(entity_targets, entity_predictions,<br/>tokens, message)"] -->|"passed to"| AlignAll["align_all_entity_predictions()"]
    
    AlignAll -->|"for each result"| AlignSingle["align_entity_predictions()"]
    AlignSingle -->|"for each token"| DetermineLabel["determine_token_labels()"]
    
    DetermineLabel -->|"uses"| FindEntity["determine_entity_for_token()"]
    FindEntity -->|"calls"| FindIntersecting["find_intersecting_entities()"]
    FindIntersecting -->|"checks"| IsWithin["is_token_within_entity()"]
    FindIntersecting -->|"checks"| CrossesBorders["does_token_cross_borders()"]
    
    AlignAll -->|"produces"| AlignedPreds["aligned_predictions:<br/>List[Dict[target_labels,<br/>extractor_labels, confidences]]"]
    
    AlignedPreds -->|"for each extractor"| MergeLabels["merge_labels(aligned_predictions, extractor)"]
    MergeLabels -->|"concatenates"| MergedPreds["merged_predictions: List[Text]"]
    
    AlignedPreds -->|"also extracts"| MergeTargets["merge_labels(aligned_predictions)"]
    MergeTargets -->|"concatenates"| MergedTargets["merged_targets: List[Text]"]
    
    MergedPreds -->|"passed to"| CalculateReport["_calculate_report()<br/>exclude_label=NO_ENTITY"]
    MergedTargets -->|"passed to"| CalculateReport
    
    CalculateReport -->|"generates"| ExtractorReport["extractor_report.json"]
    CalculateReport -->|"plots"| ConfMatrix["extractor_confusion_matrix.png"]
    
    MergedPreds -->|"if EXTRACTORS_WITH_CONFIDENCES"| MergeConf["merge_confidences()"]
    MergeConf -->|"plots"| Histogram["extractor_histogram.png"]
```

**Entity Alignment:**
- Token-level alignment matches predicted entity spans to expected entity spans
- `NO_ENTITY_TAG = "O"` marks tokens outside any entity
- `EXTRACTORS_WITH_CONFIDENCES = {"CRFEntityExtractor", "DIETClassifier"}` - only these provide confidence scores

Sources:
- [rasa/nlu/test.py:108-110]()(EntityEvaluationResult definition)
- [rasa/nlu/test.py:839-952]()(evaluate_entities implementation)
- [rasa/nlu/test.py:1105-1238]()(align_all_entity_predictions)
- [rasa/nlu/test.py:1048-1082]()(determine_token_labels)
- [rasa/nlu/test.py:955-1046]()(token-entity intersection functions)
- [rasa/nlu/test.py:86-87]()(EXTRACTORS_WITH_CONFIDENCES)

### Response Selection Evaluation

Response selection evaluation compares predicted responses for retrieval intents against expected responses.

**Response Selection Data Flow**
```mermaid
flowchart TD
    ResponseResults["List[ResponseSelectionEvaluationResult]<br/>(intent_response_key_target,<br/>intent_response_key_prediction,<br/>message, confidence)"] -->|"filtered by"| RemoveEmpty["remove_empty_response_examples()"]
    
    RemoveEmpty -->|"substitutes None with empty string"| Normalized["Normalized results"]
    Normalized -->|"passed to"| EvaluateResp["evaluate_response_selections()"]
    
    EvaluateResp -->|"extracts"| TargetsPreds["target_intent_response_keys<br/>predicted_intent_response_keys"]
    TargetsPreds -->|"passed to"| CalculateReport["_calculate_report()"]
    
    CalculateReport -->|"generates"| Report["response_selection_report.json<br/>per response metrics"]
    CalculateReport -->|"generates"| ConfMatrix["sklearn confusion matrix"]
    
    EvaluateResp -->|"plots"| Plots["response_selection_confusion_matrix.png<br/>response_selection_histogram.png"]
    EvaluateResp -->|"writes if successes=True"| Successes["response_selection_successes.json"]
    EvaluateResp -->|"writes if errors=True"| Errors["response_selection_errors.json"]
```

**Key Constants:**
- `RESPONSE_SELECTOR_DEFAULT_INTENT` - default retrieval intent name
- `RESPONSE_SELECTOR_PROPERTY_NAME` - key in message parse data
- `INTENT_RESPONSE_KEY` - format: `{intent_name}/{response_key}`

Sources:
- [rasa/nlu/test.py:103-106]()(ResponseSelectionEvaluationResult definition)
- [rasa/nlu/test.py:387-500]()(evaluate_response_selections)
- [rasa/nlu/test.py:150-176]()(remove_empty_response_examples)
- [rasa/nlu/constants.py:39-47]()(response selector constants)

### Cross-Validation

Cross-validation splits training data into K folds, trains K models, and aggregates evaluation results.

**Cross-Validation Workflow**
```mermaid
flowchart TD
    TrainingData["TrainingData"] -->|"passed to"| CrossValidate["cross_validate(data, n_folds, nlu_config)"]
    
    CrossValidate -->|"splits data"| CreateFolds["create_folds(n_folds)<br/>using sklearn.model_selection"]
    CreateFolds -->|"generates"| Folds["List of (train_data, test_data) tuples"]
    
    Folds -->|"for each fold"| TrainModel["train_nlu()<br/>trains on fold's train_data"]
    TrainModel -->|"produces"| TempModel["temporary model in temp dir"]
    
    TempModel -->|"loads"| LoadAgent["Agent.load(model_path)"]
    LoadAgent -->|"evaluates on"| TestFold["fold's test_data"]
    
    TestFold -->|"calls"| CombineResult["combine_result()"]
    CombineResult -->|"collects"| FoldResults["intent_results<br/>entity_results<br/>response_selection_results"]
    
    FoldResults -->|"aggregated across folds"| ComputeMetrics["compute metrics<br/>train/test precision/recall/f1"]
    ComputeMetrics -->|"stores in"| CVResult["CVEvaluationResult<br/>(train: Dict, test: Dict, evaluation: Dict)"]
    
    CVResult -->|"writes"| FinalReport["Final cross-validation report"]
```

**CVEvaluationResult Structure:**
```python
CVEvaluationResult(
    train={
        "Accuracy": [0.85, 0.87, ...],  # per fold
        "Precision": [0.82, 0.84, ...],
        "F1-score": [0.83, 0.85, ...]
    },
    test={
        "Accuracy": [0.78, 0.81, ...],
        "Precision": [0.75, 0.79, ...],
        "F1-score": [0.76, 0.80, ...]
    },
    evaluation={
        "report": {...},  # sklearn classification report
        "errors": [...],
        "predictions": [...]
    }
)
```

Sources:
- [rasa/nlu/test.py:89-95]()(CVEvaluationResult definition)
- [rasa/nlu/test.py:1551-1819]()(cross_validate implementation)
- [rasa/nlu/test.py:1428-1548]()(create_folds, combine_result)
- [tests/nlu/test_evaluation.py:514-554]()(cross-validation tests)

## Core Evaluation

Core evaluation tests dialogue management by replaying test stories and comparing predicted actions to expected actions.

### Story Evaluation

**Story Testing Process**
```mermaid
flowchart TD
    TestStories["test stories file"] -->|"loaded by"| ImporterGetStories["importer.get_stories()"]
    ImporterGetStories -->|"returns"| StoryGraph["StoryGraph"]
    
    StoryGraph -->|"passed to"| GenTrackers["_generate_trackers_and_run_evaluation()"]
    GenTrackers -->|"creates"| Generator["TrackerWithCachedStates generator"]
    
    Generator -->|"for each tracker"| PredictLoop["_predict_tracker_actions()"]
    PredictLoop -->|"calls"| ProcessorPredict["processor.predict_next_with_tracker()"]
    ProcessorPredict -->|"returns"| PolicyPrediction["PolicyPrediction(max_confidence, policy_name)"]
    
    PredictLoop -->|"collects"| EvalStore["EvaluationStore"]
    EvalStore -->|"stores"| ActionPreds["action_predictions<br/>action_targets"]
    EvalStore -->|"stores"| IntentPreds["intent_predictions<br/>intent_targets"]
    EvalStore -->|"stores"| EntityPreds["entity_predictions<br/>entity_targets"]
    
    EvalStore -->|"serializes to"| StoryEval["StoryEvaluation"]
    StoryEval -->|"contains"| Report["report: Dict[evaluation metrics]"]
    StoryEval -->|"contains"| FailedStories["failed_stories: List[TestStory]"]
    StoryEval -->|"contains"| SuccessStories["successful_stories: List[TestStory]"]
    StoryEval -->|"contains"| WarningStories["stories_with_warnings: List[TestStory]"]
    
    StoryEval -->|"writes"| FailedFile["failed_stories.yml"]
    StoryEval -->|"writes"| SuccessFile["successful_stories.yml"]
    StoryEval -->|"writes"| WarningFile["stories_with_warnings.yml"]
```

**EvaluationStore Fields:**
- `action_predictions: List[Text]` - predicted action names
- `action_targets: List[Text]` - expected action names
- `intent_predictions: List[Text]` - predicted intents (for E2E)
- `intent_targets: List[Text]` - expected intents (for E2E)
- `entity_predictions: List[Dict]` - predicted entities (for E2E)
- `entity_targets: List[Dict]` - expected entities (for E2E)

Sources:
- [rasa/core/test.py:174-211]()(EvaluationStore class)
- [rasa/core/test.py:73-83]()(StoryEvaluation NamedTuple)
- [rasa/core/test.py:831-1000]()(test_core function)
- [rasa/core/test.py:643-828]()(_generate_trackers_and_run_evaluation)

### End-to-End Evaluation

End-to-end evaluation tests both NLU parsing and action prediction using user messages in test stories.

**E2E Evaluation Flow**
```mermaid
flowchart TD
    E2EStories["E2E test stories<br/>(use_conversation_test_files=True)"] -->|"loaded by"| Reader["YAMLStoryReader"]
    Reader -->|"contains"| UserMessages["UserUttered events<br/>with text instead of intent"]
    
    UserMessages -->|"processed by"| ParseE2E["_collect_user_uttered_predictions()"]
    ParseE2E -->|"calls"| ProcessorParse["processor.parse_message()"]
    ProcessorParse -->|"runs"| NLUPipeline["NLU pipeline components"]
    NLUPipeline -->|"returns"| ParseData["intent, entities, confidence"]
    
    ParseData -->|"compared with"| ExpectedIntent["expected intent/entities<br/>from story"]
    ParseData -->|"if mismatch"| WrongUtterance["WronglyClassifiedUserUtterance(event)"]
    
    ParseData -->|"used for"| ActionPred["_run_action_prediction()"]
    ActionPred -->|"calls"| PredictNext["processor.predict_next()"]
    PredictNext -->|"returns"| PredAction["predicted action"]
    
    PredAction -->|"compared with"| ExpectedAction["expected action<br/>from story"]
    PredAction -->|"if mismatch"| WrongAction["WronglyPredictedAction(event)"]
    
    WrongUtterance -->|"collected in"| EvalStore["EvaluationStore"]
    WrongAction -->|"collected in"| EvalStore
    
    EvalStore -->|"serializes to"| StoryEval["StoryEvaluation<br/>with intent/entity/action metrics"]
```

**E2E Marker Classes:**
- `WronglyClassifiedUserUtterance(UserUttered)` - marks NLU prediction errors
- `WronglyPredictedAction(ActionExecuted)` - marks action prediction errors
- These classes wrap the original events to preserve the story structure while marking failures

Sources:
- [rasa/core/test.py:350-424]()(WronglyClassifiedUserUtterance, WronglyPredictedAction classes)
- [rasa/core/test.py:518-642]()(_collect_user_uttered_predictions, _collect_action_executed_predictions)
- [rasa/core/test.py:427-515]()(_run_action_prediction)
- [rasa/shared/core/training_data/story_reader/yaml_story_reader.py]()(E2E story format)

## Command-Line Interface

The testing CLI is implemented in `rasa.cli.test` with argument parsing in `rasa.cli.arguments.test`.

### Test Commands

**Command Routing**
```mermaid
flowchart TD
    RasaTest["rasa test<br/>calls test()"] -->|"sets e2e=True"| RunCore["run_core_test(args)"]
    RasaTest -->|"then calls"| RunNLU["run_nlu_test(args)"]
    
    TestNLU["rasa test nlu<br/>calls run_nlu_test()"] -->|"invokes"| AsyncNLU["run_nlu_test_async()"]
    TestCore["rasa test core<br/>calls run_core_test()"] -->|"invokes"| AsyncCore["run_core_test_async()"]
    
    AsyncNLU -->|"if --cross-validation"| PerformCV["perform_nlu_cross_validation()"]
    AsyncNLU -->|"if multiple configs"| Compare["compare_nlu_models()"]
    AsyncNLU -->|"else"| TestNLUFunc["test_nlu()"]
    
    AsyncCore -->|"if --evaluate-model-directory"| TestModelsInDir["test_core_models_in_directory()"]
    AsyncCore -->|"if multiple models"| TestMultiple["test_core_models()"]
    AsyncCore -->|"else"| TestCoreFunc["test_core()"]
```

**Key Arguments:**

| Argument | Type | Description |
|----------|------|-------------|
| `--nlu` | str | Path to NLU test data file or folder |
| `--stories` | str | Path to test stories file or folder |
| `--model` | str or List[str] | Model file(s) to test |
| `--out` | str | Output directory (default: `results/`) |
| `--cross-validation` | flag | Perform k-fold cross-validation |
| `--folds` | int | Number of CV folds (default: 5) |
| `--runs` | int | Number of comparison runs (default: 3) |
| `--percentages` | List[int] | Exclusion percentages (default: [0, 25, 50, 75]) |
| `--e2e` | flag | Use end-to-end evaluation |
| `--successes` | flag | Write successful predictions to file |
| `--no-errors` | flag | Do not write errors to file |
| `--no-warnings` | flag | Do not write warnings to file |
| `--disable-plotting` | flag | Do not generate plots |
| `--config` | str or List[str] | Config file(s) for training in comparison mode |

Sources:
- [rasa/cli/test.py:34-74]()(add_subparser)
- [rasa/cli/test.py:95-147]()(run_core_test_async)
- [rasa/cli/test.py:149-243]()(run_nlu_test_async)
- [rasa/cli/test.py:276-280]()(test function for E2E)
- [rasa/cli/arguments/test.py:17-211]()(argument definitions)

### Model Comparison Mode

Multiple models or configs can be compared to determine which performs best.

**Model Comparison Workflow**
```mermaid
flowchart TD
    Configs["List of config files"] -->|"passed to"| CompareModels["compare_nlu_models()"]
    TestData["Test data"] -->|"passed to"| CompareModels
    
    CompareModels -->|"for each config"| ForEachRun["for run in range(runs)"]
    ForEachRun -->|"for each exclusion %"| Exclusion["exclude % of training data"]
    
    Exclusion -->|"trains model"| TrainNLU["train_nlu(config, reduced_data)"]
    TrainNLU -->|"evaluates on"| EvalFull["full test set"]
    
    EvalFull -->|"computes"| Metrics["precision, f1, accuracy"]
    Metrics -->|"stores in"| ResultsDict["results[config_name][%] = metrics"]
    
    ResultsDict -->|"after all runs"| ComputeMean["compute mean and std<br/>across runs"]
    ComputeMean -->|"writes to"| ResultsFile["results.json"]
    ComputeMean -->|"plots to"| CurvePlot["comparison_curve.pdf"]
```

**Results Format:**
```json
{
  "config_name_1": {
    "0": [0.85, 0.87, 0.86],
    "25": [0.80, 0.82, 0.81],
    "50": [0.75, 0.77, 0.76]
  },
  "config_name_2": {
    "0": [0.88, 0.89, 0.87],
    "25": [0.83, 0.85, 0.84],
    "50": [0.78, 0.80, 0.79]
  }
}
```

Sources:
- [rasa/model_testing.py]()(compare_nlu_models function)
- [rasa/cli/test.py:203-225]()(comparison mode invocation)
- [rasa/utils/plotting.py:312-362]()(plot_curve for comparison)
- [rasa/cli/arguments/test.py:143-161]()(comparison arguments)

## Evaluation Outputs

The evaluation system generates JSON reports, visualization plots, and error analysis files.

### Confusion Matrices

Confusion matrices visualize classification errors using `sklearn.metrics.confusion_matrix` and `matplotlib`.

**Confusion Matrix Generation**
```mermaid
flowchart TD
    Targets["target_labels: List[Text]"] -->|"passed to"| SklearnCM["sklearn.metrics.confusion_matrix()"]
    Predictions["predicted_labels: List[Text]"] -->|"passed to"| SklearnCM
    
    SklearnCM -->|"returns"| Matrix["np.ndarray matrix"]
    Matrix -->|"passed to"| PlotCM["plot_confusion_matrix()"]
    
    PlotCM -->|"uses"| MatplotlibImshow["plt.imshow(interpolation='nearest')"]
    PlotCM -->|"applies"| LogNorm["LogNorm(vmin=zmin, vmax=zmax)"]
    
    PlotCM -->|"adds"| ColorBar["plt.colorbar()"]
    PlotCM -->|"labels"| AxesLabels["x: Predicted label<br/>y: True label"]
    PlotCM -->|"saves"| OutputFile["*.png file"]
```

**Generated Files:**
- `intent_confusion_matrix.png` - intent classification matrix
- `{extractor}_confusion_matrix.png` - per-extractor entity matrix (e.g., `DIETClassifier_confusion_matrix.png`)
- `response_selection_confusion_matrix.png` - response selection matrix

Sources:
- [rasa/utils/plotting.py:73-145]()(plot_confusion_matrix function)
- [rasa/nlu/test.py:617-622]()(intent confusion matrix)
- [rasa/nlu/test.py:922-927]()(entity confusion matrix)

### Confidence Histograms

Paired histograms show confidence distributions for correct vs. incorrect predictions.

**Histogram Generation**
```mermaid
flowchart TD
    Results["evaluation results"] -->|"filter correct"| PosHist["pos_hist = [r.confidence<br/>where target == prediction]"]
    Results -->|"filter incorrect"| NegHist["neg_hist = [r.confidence<br/>where target != prediction]"]
    
    PosHist -->|"passed to"| PlotPaired["plot_paired_histogram()"]
    NegHist -->|"passed to"| PlotPaired
    
    PlotPaired -->|"calls"| ExtractSpec["_extract_paired_histogram_specification()"]
    ExtractSpec -->|"computes"| Bins["bins, tallies, x_ranges, y_range"]
    
    Bins -->|"plots using"| MatplotlibBarh["plt.barh(bins, tallies)"]
    MatplotlibBarh -->|"creates"| TwoSubplots["2 subplots (Correct, Wrong)"]
    
    TwoSubplots -->|"shares y-axis"| SharedY["sharey=True"]
    TwoSubplots -->|"inverts left x-axis"| InvertX["axes[0].invert_xaxis()"]
    TwoSubplots -->|"saves"| OutputFile["*_histogram.png"]
```

**Generated Files:**
- `intent_histogram.png` - intent confidence distribution
- `{extractor}_histogram.png` - entity confidence per extractor (only for `CRFEntityExtractor` and `DIETClassifier`)
- `response_selection_histogram.png` - response confidence distribution

Sources:
- [rasa/utils/plotting.py:220-310]()(plot_paired_histogram)
- [rasa/utils/plotting.py:147-218]()(_extract_paired_histogram_specification)
- [rasa/nlu/test.py:625-633]()(intent histogram)
- [rasa/nlu/test.py:929-942]()(entity histogram)

### JSON Reports

The evaluation system generates structured JSON reports using `sklearn.metrics.classification_report`.

**Report Generation Process**
```mermaid
flowchart TD
    Targets["targets: Iterable"] -->|"passed to"| GetMetrics["get_evaluation_metrics()"]
    Predictions["predictions: Iterable"] -->|"passed to"| GetMetrics
    
    GetMetrics -->|"calls"| ClassReport["sklearn.metrics.classification_report()"]
    ClassReport -->|"returns"| BaseReport["Dict with per-class metrics"]
    
    BaseReport -->|"enhanced by"| AddConfused["_add_confused_labels_to_report()"]
    AddConfused -->|"adds"| ConfusedWith["'confused_with' field per label"]
    
    ConfusedWith -->|"written by"| DumpReport["_dump_report(output_dir, filename, report)"]
    DumpReport -->|"uses"| WriteJSON["rasa.shared.utils.io.dump_obj_as_json_to_file()"]
```

**Report Structure:**
```json
{
  "label_1": {
    "precision": 0.92,
    "recall": 0.88,
    "f1-score": 0.90,
    "support": 25,
    "confused_with": {
      "label_2": 2,
      "label_3": 1
    }
  },
  "label_2": {...},
  "accuracy": 0.85,
  "macro avg": {...},
  "weighted avg": {...}
}
```

**Generated Report Files:**
- `intent_report.json`
- `{extractor}_report.json` (e.g., `DIETClassifier_report.json`, `CRFEntityExtractor_report.json`)
- `response_selection_report.json`

Sources:
- [rasa/nlu/test.py:689-692]()(_dump_report)
- [rasa/nlu/test.py:655-686]()(_calculate_report)
- [rasa/nlu/test.py:503-553]()(_add_confused_labels_to_report)
- [rasa/model_testing.py]()(get_evaluation_metrics using sklearn)

## Using the Evaluation Framework

Here's how to effectively use the evaluation framework:

### Testing NLU Models

```bash
# Basic NLU testing
rasa test nlu --nlu test_data.yml --model models/nlu-model.tar.gz

# Cross-validation
rasa test nlu --nlu data/nlu.yml --config config.yml --cross-validation --folds 5

# Comparing multiple NLU configurations
rasa test nlu --nlu data/nlu.yml --config config1.yml config2.yml
```

Sources:
- [rasa/cli/test.py:149-243]()(NLU testing implementation)
- [tests/nlu/test_evaluation.py:443-486]()(NLU testing examples)

### Testing Core Models

```bash
# Basic Core testing
rasa test core --stories test_stories.yml --model models/model.tar.gz

# End-to-end Core testing
rasa test core --stories e2e_stories.yml --model models/model.tar.gz --e2e

# Testing specific failure cases
rasa test core --stories failure_stories.yml --model models/model.tar.gz --fail-on-prediction-errors
```

Sources:
- [rasa/cli/test.py:95-147]()(Core testing implementation)
- [tests/core/test_evaluation.py:57-81]()(Core testing examples)

### End-to-End Testing

```bash
# End-to-end testing (NLU + Core)
rasa test --model models/model.tar.gz --stories e2e_stories.yml --e2e
```

Sources:
- [rasa/cli/test.py:276-280]()(E2E testing implementation)

## Summary

The Rasa Evaluation Framework provides comprehensive tools for assessing model performance:

1. **NLU Evaluation**: Tests intent classification, entity extraction, and response selection capabilities
2. **Core Evaluation**: Tests dialogue management and action prediction accuracy
3. **End-to-End Evaluation**: Tests the entire pipeline from understanding user input to responding appropriately

The framework generates detailed metrics, visualizations, and error analysis files to help identify model strengths and weaknesses, enabling targeted improvements to your conversational AI assistant.

Sources:
- [rasa/nlu/test.py]()(NLU evaluation implementation)
- [rasa/core/test.py]()(Core evaluation implementation)
- [rasa/cli/test.py]()(CLI for testing)

---

# Page: State Management and Persistence

# State Management and Persistence

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [data/test_endpoints/__init__.py](data/test_endpoints/__init__.py)
- [data/test_endpoints/example_endpoints.yml](data/test_endpoints/example_endpoints.yml)
- [data/test_trackers/tracker_moodbot.json](data/test_trackers/tracker_moodbot.json)
- [docs/docs/lock-stores.mdx](docs/docs/lock-stores.mdx)
- [docs/docs/tracker-stores.mdx](docs/docs/tracker-stores.mdx)
- [docs/static/spec/rasa.yml](docs/static/spec/rasa.yml)
- [rasa/core/agent.py](rasa/core/agent.py)
- [rasa/core/lock.py](rasa/core/lock.py)
- [rasa/core/lock_store.py](rasa/core/lock_store.py)
- [rasa/core/processor.py](rasa/core/processor.py)
- [rasa/core/run.py](rasa/core/run.py)
- [rasa/core/test.py](rasa/core/test.py)
- [rasa/core/tracker_store.py](rasa/core/tracker_store.py)
- [rasa/core/training/interactive.py](rasa/core/training/interactive.py)
- [rasa/core/training/story_conflict.py](rasa/core/training/story_conflict.py)
- [rasa/core/training/training.py](rasa/core/training/training.py)
- [rasa/server.py](rasa/server.py)
- [rasa/shared/core/trackers.py](rasa/shared/core/trackers.py)
- [tests/conftest.py](tests/conftest.py)
- [tests/core/conftest.py](tests/core/conftest.py)
- [tests/core/test_agent.py](tests/core/test_agent.py)
- [tests/core/test_evaluation.py](tests/core/test_evaluation.py)
- [tests/core/test_examples.py](tests/core/test_examples.py)
- [tests/core/test_lock_store.py](tests/core/test_lock_store.py)
- [tests/core/test_processor.py](tests/core/test_processor.py)
- [tests/core/test_restore.py](tests/core/test_restore.py)
- [tests/core/test_test.py](tests/core/test_test.py)
- [tests/core/test_tracker_stores.py](tests/core/test_tracker_stores.py)
- [tests/core/training/test_interactive.py](tests/core/training/test_interactive.py)
- [tests/core/training/test_story_conflict.py](tests/core/training/test_story_conflict.py)
- [tests/integration_tests/__init__.py](tests/integration_tests/__init__.py)
- [tests/integration_tests/core/__init__.py](tests/integration_tests/core/__init__.py)
- [tests/integration_tests/core/conftest.py](tests/integration_tests/core/conftest.py)
- [tests/integration_tests/core/test_lock_store.py](tests/integration_tests/core/test_lock_store.py)
- [tests/integration_tests/core/test_tracker_store.py](tests/integration_tests/core/test_tracker_store.py)
- [tests/shared/core/test_trackers.py](tests/shared/core/test_trackers.py)
- [tests/test_server.py](tests/test_server.py)

</details>



This document describes how Rasa manages conversation state, persists tracker data across sessions, and handles concurrent access to conversations. It covers the event-sourced architecture, tracker store implementations, locking mechanisms, and event streaming capabilities.

For information about dialogue policies and action prediction, see [Dialogue Policies](#4). For details on training and model evaluation, see [Training and Evaluation](#5).

## Overview

Rasa uses an **event-sourced architecture** where conversation state is represented as an ordered sequence of events. The `DialogueStateTracker` reconstructs conversation state by replaying events, and `TrackerStore` implementations persist these events to various storage backends. The `LockStore` system ensures safe concurrent access to conversations using ticket-based FIFO locking.

**Core Components:**
- `DialogueStateTracker`: In-memory representation of conversation state
- `TrackerStore`: Abstract interface for persisting trackers (InMemory, Redis, SQL, Mongo, DynamoDB)
- `LockStore`: Concurrency control using ticket locks
- `Event`: Base class for all state-changing operations
- `EventBroker`: Streams events to external systems (Kafka, RabbitMQ)

## DialogueStateTracker and Event-Sourced State

The `DialogueStateTracker` class maintains conversation state by storing a sequence of events. State is never modified directly; instead, events are appended and the current state is derived by replaying them.

### Tracker Structure

```mermaid
graph TB
    subgraph "DialogueStateTracker"
        SenderID["sender_id<br/>(conversation ID)"]
        Events["events: Deque[Event]<br/>(ordered event history)"]
        Slots["slots: Dict[str, Slot]<br/>(current slot values)"]
        ActiveLoop["active_loop: TrackerActiveLoop<br/>(form state)"]
        LatestMessage["latest_message: Dict<br/>(NLU parse data)"]
        ModelID["model_id: str"]
        AssistantID["assistant_id: str"]
    end
    
    subgraph "Event Types"
        UserUttered["UserUttered<br/>text, intent, entities"]
        ActionExecuted["ActionExecuted<br/>action_name, policy"]
        BotUttered["BotUttered<br/>text, data"]
        SlotSet["SlotSet<br/>key, value"]
        ActiveLoopEvent["ActiveLoop<br/>name, trigger_message"]
        SessionStarted["SessionStarted"]
        Restarted["Restarted"]
    end
    
    Events --> UserUttered
    Events --> ActionExecuted
    Events --> BotUttered
    Events --> SlotSet
    Events --> ActiveLoopEvent
    Events --> SessionStarted
    Events --> Restarted
    
    Slots -.->|derived from| SlotSet
    ActiveLoop -.->|derived from| ActiveLoopEvent
    LatestMessage -.->|derived from| UserUttered
```

**Key Methods:**
- `tracker.update(event, domain)` - Apply an event to the tracker [rasa/shared/core/trackers.py:362-380]()
- `tracker.current_state(verbosity)` - Serialize current state to dict [rasa/shared/core/trackers.py:564-669]()
- `tracker.past_states(domain)` - Generate state sequence for training [rasa/shared/core/trackers.py:749-810]()
- `tracker.as_dialogue()` - Convert to `Dialogue` object for persistence [rasa/shared/core/trackers.py:449-462]()

Sources: rasa/shared/core/trackers.py:125-1040, rasa/shared/core/events.py

### Event Types and State Updates

Events are immutable objects that describe state changes. Each event type updates specific aspects of the tracker:

| Event Type | State Impact | Key Attributes |
|------------|--------------|----------------|
| `UserUttered` | Updates latest_message, can set slots | text, intent, entities, parse_data |
| `ActionExecuted` | Records action execution, updates latest_action_name | action_name, policy, confidence |
| `BotUttered` | Records bot response | text, data (buttons, images, etc.) |
| `SlotSet` | Updates slot value | key, value, timestamp |
| `ActiveLoop` | Activates/deactivates form loop | name, trigger_message |
| `SessionStarted` | Marks session boundary | metadata |
| `Restarted` | Clears all state, starts fresh | (no attributes) |
| `ActionReverted` | Undoes last action and its effects | - |
| `UserUtteranceReverted` | Undoes last user utterance | - |

**Event Application Example:**

```python
# From rasa/shared/core/trackers.py:362-380
def update(self, event: Event, domain: Optional[Domain] = None) -> None:
    """Updates tracker state by applying an event"""
    event.apply_to(self)
    self.events.append(event)
```

Each `Event` subclass implements `apply_to()` to modify tracker state. For example, `SlotSet` updates the `slots` dictionary [rasa/shared/core/events.py:683-691]().

Sources: rasa/shared/core/events.py, rasa/shared/core/trackers.py:362-380

### State Reconstruction

Trackers can be reconstructed from stored events by replaying them:

```mermaid
sequenceDiagram
    participant Store as TrackerStore
    participant Tracker as DialogueStateTracker
    participant Events as Event Sequence
    
    Store->>Store: retrieve serialized events
    Store->>Tracker: init_tracker(sender_id)
    Store->>Events: deserialise_events(events_dict)
    
    loop For each event
        Events->>Tracker: event.apply_to(tracker)
        Note over Tracker: Update slots, active_loop,<br/>latest_message, etc.
    end
    
    Tracker-->>Store: Reconstructed tracker
```

The `deserialise_tracker()` method reconstructs a tracker from stored JSON [rasa/core/tracker_store.py:343-360]():

```python
def deserialise_tracker(self, sender_id: Text, serialised_tracker: Union[Text, bytes]) -> Optional[DialogueStateTracker]:
    tracker = self.init_tracker(sender_id)
    dialogue = Dialogue.from_parameters(json.loads(serialised_tracker))
    tracker.recreate_from_dialogue(dialogue)
    return tracker
```

Sources: rasa/core/tracker_store.py:343-360, rasa/shared/core/trackers.py:282-313

## TrackerStore Implementations

The `TrackerStore` abstract class defines the interface for persisting conversation state. Rasa provides multiple implementations for different storage backends.

### TrackerStore Interface

```mermaid
classDiagram
    class TrackerStore {
        <<abstract>>
        +domain: Domain
        +event_broker: EventBroker
        +max_event_history: int
        +save(tracker)* async
        +retrieve(sender_id)* async
        +retrieve_full_tracker(sender_id) async
        +exists(conversation_id) async
        +keys()* async
        +get_or_create_tracker(sender_id) async
        +stream_events(tracker) async
    }
    
    class InMemoryTrackerStore {
        +store: Dict[Text, Text]
        +save(tracker) async
        +retrieve(sender_id) async
    }
    
    class RedisTrackerStore {
        +red: StrictRedis
        +record_exp: float
        +key_prefix: Text
        +save(tracker, timeout) async
        +retrieve(sender_id) async
    }
    
    class SQLTrackerStore {
        +engine: Engine
        +sessionmaker: sessionmaker
        +save(tracker) async
        +retrieve(sender_id) async
    }
    
    class MongoTrackerStore {
        +db: Database
        +collection: Collection
        +save(tracker) async
        +retrieve(sender_id) async
    }
    
    class DynamoTrackerStore {
        +db: DynamoDB.Table
        +table_name: Text
        +save(tracker) async
        +retrieve(sender_id) async
    }
    
    class FailSafeTrackerStore {
        +tracker_store: TrackerStore
        +on_tracker_store_error: Callable
        +fallback_tracker_store: TrackerStore
        +save(tracker) async
        +retrieve(sender_id) async
    }
    
    TrackerStore <|-- InMemoryTrackerStore
    TrackerStore <|-- RedisTrackerStore
    TrackerStore <|-- SQLTrackerStore
    TrackerStore <|-- MongoTrackerStore
    TrackerStore <|-- DynamoTrackerStore
    TrackerStore <|-- FailSafeTrackerStore
    
    FailSafeTrackerStore o-- TrackerStore : wraps
```

Sources: rasa/core/tracker_store.py:131-370

### Serialization Strategies

Different stores use different serialization formats via mixin classes:

- **SerializedTrackerAsText**: Serializes to JSON string (Redis, InMemory) [rasa/core/tracker_store.py:109-118]()
- **SerializedTrackerAsDict**: Serializes to dictionary (Dynamo, Mongo) [rasa/core/tracker_store.py:120-129]()

```python
# SerializedTrackerAsText mixin
@staticmethod
def serialise_tracker(tracker: DialogueStateTracker) -> Text:
    dialogue = tracker.as_dialogue()
    return json.dumps(dialogue.as_dict())
```

Sources: rasa/core/tracker_store.py:100-129

### InMemoryTrackerStore

Stores trackers in a Python dictionary. Suitable for development and testing but not production.

**Key characteristics:**
- Storage: `Dict[Text, Text]` mapping sender_id to serialized tracker
- Persistence: None (data lost on restart)
- Concurrency: Safe within single process only

**Implementation:**
```python
# From rasa/core/tracker_store.py:372-442
class InMemoryTrackerStore(TrackerStore, SerializedTrackerAsText):
    def __init__(self, domain: Domain, event_broker: Optional[EventBroker] = None, **kwargs) -> None:
        self.store: Dict[Text, Text] = {}
        super().__init__(domain, event_broker, **kwargs)
    
    async def save(self, tracker: DialogueStateTracker) -> None:
        await self.stream_events(tracker)
        serialised = InMemoryTrackerStore.serialise_tracker(tracker)
        self.store[tracker.sender_id] = serialised
```

Sources: rasa/core/tracker_store.py:372-442

### RedisTrackerStore

Stores trackers in Redis with optional expiration. Suitable for production with distributed deployments.

**Configuration (endpoints.yml):**
```yaml
tracker_store:
  type: redis
  url: localhost
  port: 6379
  db: 0
  password: ${REDIS_PASSWORD}
  key_prefix: "rasa_tracker"
  record_exp: 86400  # 24 hours
  use_ssl: true
```

**Key characteristics:**
- Storage: Redis key-value store with prefix `tracker:{sender_id}` [rasa/core/tracker_store.py:509-519]()
- Expiration: Optional TTL for automatic cleanup
- Concurrency: Safe across multiple servers via Redis
- Session handling: Merges events from concurrent requests [rasa/core/tracker_store.py:582-617]()

**Tracker Merging Logic:**

When saving a tracker, Redis store checks if events have been added by another process and merges them:

```python
# From rasa/core/tracker_store.py:500-519
async def save(self, tracker: DialogueStateTracker, timeout: Optional[float] = None) -> None:
    await self.stream_events(tracker)
    
    stored = self.red.get(self.key_prefix + tracker.sender_id)
    if stored is not None:
        prior_tracker = self.deserialise_tracker(tracker.sender_id, stored)
        tracker = self._merge_trackers(prior_tracker, tracker)
    
    serialised_tracker = self.serialise_tracker(tracker)
    self.red.set(self.key_prefix + tracker.sender_id, serialised_tracker, ex=timeout)
```

Sources: rasa/core/tracker_store.py:444-617, docs/docs/tracker-stores.mdx:42-95

### SQLTrackerStore

Stores events in a relational database (PostgreSQL, SQLite, Oracle). Uses SQLAlchemy ORM.

**Configuration:**
```yaml
tracker_store:
  type: SQL
  dialect: postgresql
  url: localhost
  port: 5432
  db: rasa
  username: ${DB_USER}
  password: ${DB_PASSWORD}
  login_db: postgres  # for initial connection
```

**Schema:**

The `SQLEvent` table stores individual events:

| Column | Type | Description |
|--------|------|-------------|
| id | Integer | Primary key |
| sender_id | String(255) | Conversation ID (indexed) |
| type_name | String(255) | Event type |
| timestamp | Float | Event timestamp |
| intent_name | String(255) | For UserUttered events |
| action_name | String(255) | For ActionExecuted events |
| data | Text | JSON-serialized event data |

```python
# Table definition from rasa/core/tracker_store.py:739-781
class SQLEvent(Base):
    __tablename__ = "events"
    __table_args__ = (
        Index("idx_events_sender_id", "sender_id"),
        {"schema": POSTGRESQL_SCHEMA}
    )
    
    id = Column(Integer, Sequence("event_id_seq"), primary_key=True)
    sender_id = Column(String(255), nullable=False)
    type_name = Column(String(255), nullable=False)
    timestamp = Column(Float)
    # ... other columns
```

**Retrieval Logic:**

Events are queried by sender_id, ordered by timestamp, then grouped by session:

```python
# From rasa/core/tracker_store.py:944-978
async def retrieve(self, sender_id: Text) -> Optional[DialogueStateTracker]:
    query = self._event_query_for_sender_id(sender_id)
    serialised_events = await self._all_events_from_query(query)
    
    if not serialised_events:
        return None
    
    events = [Event.from_parameters(event) for event in serialised_events]
    # Return only events from last session
    return self._tracker_from_events(sender_id, events, fetch_last_session_only=True)
```

Sources: rasa/core/tracker_store.py:677-1035, docs/docs/tracker-stores.mdx:96-149

### MongoTrackerStore

Stores conversations as documents in MongoDB. Each conversation is a single document with an array of events.

**Configuration:**
```yaml
tracker_store:
  type: mongod
  url: mongodb://localhost:27017
  db: rasa
  username: ${MONGO_USER}
  password: ${MONGO_PASSWORD}
```

**Document Structure:**
```json
{
  "sender_id": "user123",
  "events": [
    {"event": "session_started", "timestamp": 1234567890.0},
    {"event": "action_executed", "name": "action_listen", "timestamp": 1234567891.0},
    {"event": "user", "text": "hello", "intent": {"name": "greet"}, "timestamp": 1234567892.0}
  ]
}
```

**Implementation:**
```python
# From rasa/core/tracker_store.py:1037-1122
async def save(self, tracker: DialogueStateTracker) -> None:
    await self.stream_events(tracker)
    
    serialised = MongoTrackerStore.serialise_tracker(tracker)
    self.collection.update_one(
        {"sender_id": tracker.sender_id},
        {"$set": serialised},
        upsert=True
    )
```

Sources: rasa/core/tracker_store.py:1037-1125, docs/docs/tracker-stores.mdx:150-187

### DynamoTrackerStore

Stores trackers in AWS DynamoDB. Each conversation is an item with serialized event data.

**Configuration:**
```yaml
tracker_store:
  type: dynamo
  table_name: rasa_conversations
  region: us-east-1
```

**Key characteristics:**
- Partition key: `sender_id`
- Event data: Stored as serialized dictionary
- Auto-scaling: Leverages DynamoDB's scalability

Sources: rasa/core/tracker_store.py:620-675, docs/docs/tracker-stores.mdx:188-213

### FailSafeTrackerStore

Wraps a primary tracker store with a fallback (typically InMemory) to handle failures gracefully.

```mermaid
graph LR
    Agent[Agent] -->|save/retrieve| FailSafe[FailSafeTrackerStore]
    FailSafe -->|try primary| Primary[Primary TrackerStore<br/>e.g. RedisTrackerStore]
    FailSafe -->|on error| Fallback[Fallback TrackerStore<br/>InMemoryTrackerStore]
    
    Primary -.->|success| FailSafe
    Primary -.->|failure| ErrorCallback[on_tracker_store_error<br/>callback]
    ErrorCallback --> Fallback
```

**Usage:**
```python
# From rasa/core/tracker_store.py:1127-1233
primary = RedisTrackerStore(domain, host="redis.example.com")
fallback = InMemoryTrackerStore(domain)

fail_safe = FailSafeTrackerStore(
    tracker_store=primary,
    on_tracker_store_error=lambda ex: logger.error(f"Error: {ex}"),
    fallback_tracker_store=fallback
)
```

Sources: rasa/core/tracker_store.py:1127-1233, tests/core/test_tracker_stores.py:603-674

## LockStore and Concurrency Control

The `LockStore` system prevents race conditions when multiple processes handle messages for the same conversation simultaneously. It uses a **ticket-based FIFO locking** mechanism inspired by Lamport's bakery algorithm.

### Ticket Lock Mechanism

```mermaid
sequenceDiagram
    participant P1 as Process 1
    participant P2 as Process 2
    participant Lock as LockStore
    participant Queue as TicketLock<br/>(now_serving=0)
    
    Note over P1,P2: Both receive messages<br/>for conversation "user123"
    
    P1->>Lock: issue_ticket("user123")
    Lock->>Queue: issue_ticket(lifetime=60s)
    Queue->>Queue: ticket=0, last_issued=0
    Queue-->>Lock: ticket 0
    Lock-->>P1: ticket 0
    
    P2->>Lock: issue_ticket("user123")
    Lock->>Queue: issue_ticket(lifetime=60s)
    Queue->>Queue: ticket=1, last_issued=1
    Queue-->>Lock: ticket 1
    Lock-->>P2: ticket 1
    
    P1->>Lock: acquire_lock("user123", ticket=0)
    Lock->>Queue: is_locked(ticket=0)?
    Queue-->>Lock: False (now_serving=0)
    Lock-->>P1: Lock acquired
    
    P2->>Lock: acquire_lock("user123", ticket=1)
    Lock->>Queue: is_locked(ticket=1)?
    Queue-->>Lock: True (now_serving=0, not 1)
    Note over P2: Wait and retry...
    
    P1->>P1: Process message
    P1->>Lock: finish_serving("user123", ticket=0)
    Lock->>Queue: remove_ticket_for(0)
    Queue->>Queue: now_serving=1
    
    P2->>Lock: acquire_lock("user123", ticket=1)
    Lock->>Queue: is_locked(ticket=1)?
    Queue-->>Lock: False (now_serving=1)
    Lock-->>P2: Lock acquired
```

Sources: rasa/core/lock_store.py:89-142, rasa/core/lock.py

### TicketLock Class

The `TicketLock` represents a lock for a single conversation:

**Key attributes:**
- `conversation_id`: The conversation being locked
- `tickets`: Deque of issued tickets with expiration times
- `last_issued`: Number of the last issued ticket (-1 if none)
- `now_serving`: Ticket number currently being served (0 initially)

**Key methods:**
```python
# From rasa/core/lock.py:50-142
class TicketLock:
    def issue_ticket(self, lock_lifetime: float) -> int:
        """Issue a new ticket with expiration time"""
        self.last_issued += 1
        expires = time.time() + lock_lifetime
        self.tickets.append(Ticket(self.last_issued, expires))
        return self.last_issued
    
    def is_locked(self, ticket: int) -> bool:
        """Check if a specific ticket is waiting"""
        self.remove_expired_tickets()
        return ticket != self.now_serving
    
    def remove_ticket_for(self, ticket_number: int) -> None:
        """Finish serving a ticket, advance to next"""
        if ticket_number == self.now_serving:
            self.now_serving += 1
```

Sources: rasa/core/lock.py:13-142

### LockStore Implementations

**InMemoryLockStore:**
- Storage: `Dict[Text, TicketLock]` mapping conversation_id to lock
- Concurrency: Single process only
- Implementation: [rasa/core/lock_store.py:192-252]()

**RedisLockStore:**
- Storage: Redis keys with prefix `lock:{conversation_id}`
- Concurrency: Distributed across multiple servers
- Serialization: TicketLock serialized to JSON
- Implementation: [rasa/core/lock_store.py:255-380]()

**Configuration (endpoints.yml):**
```yaml
lock_store:
  type: redis
  url: localhost
  port: 6379
  db: 1
  password: ${REDIS_PASSWORD}
  key_prefix: "rasa_lock"
```

Sources: rasa/core/lock_store.py:40-380, docs/docs/lock-stores.mdx

### Lock Usage in MessageProcessor

The `MessageProcessor` uses locks to ensure sequential processing:

```python
# From rasa/server.py:752-768
async def append_events(request: Request, conversation_id: Text) -> HTTPResponse:
    async with app.ctx.agent.lock_store.lock(conversation_id):
        processor = app.ctx.agent.processor
        events = _get_events_from_request_body(request)
        
        tracker = await update_conversation_with_events(
            conversation_id, processor, app.ctx.agent.domain, events
        )
        
        await app.ctx.agent.tracker_store.save(tracker)
    
    return response.json(tracker.current_state(verbosity))
```

The lock is acquired before processing and automatically released via the async context manager [rasa/core/lock_store.py:89-108]().

Sources: rasa/server.py:742-776, rasa/core/processor.py:573-599

## Event Streaming with EventBroker

The `EventBroker` interface allows streaming events to external systems for analytics, auditing, or integration with other services.

### EventBroker Architecture

```mermaid
graph TB
    subgraph "Rasa Server"
        Processor[MessageProcessor]
        TrackerStore[TrackerStore]
    end
    
    subgraph "Event Streaming"
        Broker[EventBroker<br/>interface]
        Kafka[KafkaEventBroker]
        Pika[PikaEventBroker]
        FileProducer[FileEventBroker]
        SQL[SQLEventBroker]
    end
    
    subgraph "External Systems"
        KafkaCluster[Kafka Cluster]
        RabbitMQ[RabbitMQ]
        LogFile[Event Log File]
        Analytics[Analytics DB]
    end
    
    Processor -->|save tracker| TrackerStore
    TrackerStore -->|stream_events| Broker
    
    Broker -.->|implements| Kafka
    Broker -.->|implements| Pika
    Broker -.->|implements| FileProducer
    Broker -.->|implements| SQL
    
    Kafka -->|publish| KafkaCluster
    Pika -->|publish| RabbitMQ
    FileProducer -->|write| LogFile
    SQL -->|insert| Analytics
```

### Event Streaming Flow

When a tracker is saved, new events are automatically streamed:

```python
# From rasa/core/tracker_store.py:316-337
async def stream_events(self, tracker: DialogueStateTracker) -> None:
    """Streams events to a message broker"""
    if self.event_broker is None:
        return None
    
    old_tracker = await self.retrieve(tracker.sender_id)
    new_events = TrackerEventDiffEngine.event_difference(old_tracker, tracker)
    
    await self._stream_new_events(self.event_broker, new_events, tracker.sender_id)

async def _stream_new_events(self, event_broker: EventBroker, new_events: List[Event], sender_id: Text) -> None:
    for event in new_events:
        body = {"sender_id": sender_id}
        body.update(event.as_dict())
        event_broker.publish(body)
```

**Event Format:**
```json
{
  "sender_id": "user123",
  "event": "user",
  "text": "I want to order pizza",
  "parse_data": {
    "intent": {"name": "order", "confidence": 0.95},
    "entities": [{"entity": "food", "value": "pizza"}]
  },
  "timestamp": 1234567890.123
}
```

Sources: rasa/core/tracker_store.py:316-337, rasa/core/brokers/broker.py

### EventBroker Configuration

**Kafka:**
```yaml
event_broker:
  type: kafka
  url: kafka:9092
  topic: rasa_events
  security_protocol: SASL_PLAINTEXT
  sasl_username: ${KAFKA_USER}
  sasl_password: ${KAFKA_PASSWORD}
```

**RabbitMQ (Pika):**
```yaml
event_broker:
  type: pika
  url: rabbitmq
  username: ${RABBIT_USER}
  password: ${RABBIT_PASSWORD}
  queue: rasa_events
```

Sources: rasa/core/brokers/kafka.py, rasa/core/brokers/pika.py

## Session Management

Rasa supports **session-based conversations** where state can be reset after periods of inactivity. Sessions are configured in the domain and managed by the `SessionConfig` class.

### Session Configuration

**domain.yml:**
```yaml
session_config:
  session_expiration_time: 60  # minutes of inactivity
  carry_over_slots_to_new_session: true
```

**SessionConfig class:**
```python
# From rasa/shared/core/domain.py
@dataclass
class SessionConfig:
    session_expiration_time: float  # in minutes
    carry_over_slots_to_new_session: bool
    
    @staticmethod
    def default() -> "SessionConfig":
        return SessionConfig(
            session_expiration_time=60,
            carry_over_slots_to_new_session=True
        )
```

### Session Lifecycle

```mermaid
sequenceDiagram
    participant User
    participant Processor as MessageProcessor
    participant Tracker as DialogueStateTracker
    participant Action as action_session_start
    
    User->>Processor: First message after expiry
    Processor->>Tracker: fetch_tracker_and_update_session(sender_id)
    Processor->>Processor: _has_session_expired(tracker)?
    
    alt Session expired or empty
        Processor->>Action: run()
        Note over Action: action_session_start triggered
        
        alt carry_over_slots=true
            Action->>Tracker: SessionStarted()
            Action->>Tracker: ActionExecuted(action_listen)
            Note over Tracker: Slots retained
        else carry_over_slots=false
            Action->>Tracker: SessionStarted()
            Action->>Tracker: AllSlotsReset()
            Action->>Tracker: ActionExecuted(action_listen)
            Note over Tracker: Slots cleared
        end
    else Session active
        Note over Processor: Continue normal processing
    end
    
    Processor->>Tracker: Update with new message
```

**Session Expiration Check:**
```python
# From rasa/core/processor.py:285-302
async def _update_tracker_session(self, tracker: DialogueStateTracker, output_channel: OutputChannel, metadata: Optional[Dict] = None) -> None:
    if not tracker.applied_events() or self._has_session_expired(tracker):
        logger.debug(f"Starting a new session for conversation ID '{tracker.sender_id}'.")
        
        action_session_start = self._get_action(ACTION_SESSION_START_NAME)
        
        if metadata:
            tracker.update(SlotSet(SESSION_START_METADATA_SLOT, metadata), self.domain)
        
        await self._run_action(
            action=action_session_start,
            tracker=tracker,
            output_channel=output_channel,
            nlg=self.nlg,
            prediction=PolicyPrediction.for_action_name(self.domain, ACTION_SESSION_START_NAME)
        )
```

Sources: rasa/core/processor.py:285-323, rasa/shared/core/domain.py

### Handling Multiple Sessions

TrackerStores support retrieving all sessions for a conversation:

```python
# From rasa/core/processor.py:432-451
async def get_trackers_for_all_conversation_sessions(self, conversation_id: Text) -> List[DialogueStateTracker]:
    """Fetches all trackers for a conversation.
    
    Individual trackers are returned for each conversation session found.
    """
    conversation_id = conversation_id or DEFAULT_SENDER_ID
    tracker = await self.tracker_store.retrieve_full_tracker(conversation_id)
    
    return rasa.shared.core.trackers.get_trackers_for_conversation_sessions(tracker)
```

The function `get_trackers_for_conversation_sessions()` splits a full tracker at `SessionStarted` events [rasa/shared/core/trackers.py:1182-1233]().

Sources: rasa/core/processor.py:432-451, rasa/shared/core/trackers.py:1182-1233

## Configuration and Integration

### Endpoint Configuration

TrackerStore and LockStore are configured via `endpoints.yml`:

```yaml
# endpoints.yml
tracker_store:
  type: redis
  url: ${REDIS_HOST}
  port: 6379
  db: 0
  password: ${REDIS_PASSWORD}
  key_prefix: "rasa_prod"
  record_exp: 86400  # 24 hours

lock_store:
  type: redis
  url: ${REDIS_HOST}
  port: 6379
  db: 1
  password: ${REDIS_PASSWORD}
  key_prefix: "lock"

event_broker:
  type: kafka
  url: ${KAFKA_BROKER}
  topic: rasa_events
  partition_by_sender: true
```

**Loading Configuration:**
```python
# From rasa/utils/endpoints.py and rasa/core/agent.py:195-243
async def load_agent(model_path: Optional[Text] = None, endpoints: Optional[AvailableEndpoints] = None) -> Agent:
    tracker_store = None
    lock_store = None
    
    if endpoints:
        broker = await EventBroker.create(endpoints.event_broker)
        tracker_store = TrackerStore.create(endpoints.tracker_store, event_broker=broker)
        lock_store = LockStore.create(endpoints.lock_store)
    
    agent = Agent(
        tracker_store=tracker_store,
        lock_store=lock_store,
        # ... other parameters
    )
    return agent
```

Sources: rasa/utils/endpoints.py, rasa/core/agent.py:195-243

### Factory Pattern

The `create()` static methods use a factory pattern to instantiate the correct store type:

```python
# From rasa/core/tracker_store.py:152-189
@staticmethod
def create(obj: Union[TrackerStore, EndpointConfig, None], domain: Optional[Domain] = None, event_broker: Optional[EventBroker] = None) -> TrackerStore:
    """Factory to create a tracker store"""
    if isinstance(obj, TrackerStore):
        return obj
    
    try:
        tracker_store = plugin_manager().hook.create_tracker_store(
            endpoint_config=obj,
            domain=domain,
            event_broker=event_broker,
        )
        
        if tracker_store:
            return tracker_store
        
        return create_tracker_store(obj, domain, event_broker)
    except (BotoCoreError, pymongo.errors.ConnectionFailure, sqlalchemy.exc.OperationalError) as error:
        raise ConnectionException("Cannot connect to tracker store.") from error
```

The `create_tracker_store()` function maps type strings to classes [rasa/core/tracker_store.py:1236-1334]().

Sources: rasa/core/tracker_store.py:152-189, rasa/core/tracker_store.py:1236-1334

### TrackerStore in Agent

The `Agent` class holds references to the tracker and lock stores:

```python
# From rasa/core/agent.py:286-351
class Agent:
    def __init__(
        self,
        domain: Optional[Union[Domain, Text]] = None,
        generator: Union[EndpointConfig, NaturalLanguageGenerator, None] = None,
        tracker_store: Optional[TrackerStore] = None,
        lock_store: Optional[LockStore] = None,
        action_endpoint: Optional[EndpointConfig] = None,
        fingerprint: Optional[Text] = None,
        model_server: Optional[EndpointConfig] = None,
        remote_storage: Optional[Text] = None,
        http_interpreter: Optional[RasaNLUHttpInterpreter] = None,
    ):
        # Use defaults if not provided
        self.tracker_store = tracker_store or InMemoryTrackerStore(domain)
        self.lock_store = lock_store or InMemoryLockStore()
        # ...
```

When a model is loaded, the `MessageProcessor` uses these stores [rasa/core/agent.py:381-401]().

Sources: rasa/core/agent.py:286-401

## Testing and Debugging

### Tracker Inspection

Retrieve tracker state via HTTP API:

```bash
# Get current tracker state
GET /conversations/{conversation_id}/tracker

# Get tracker up to a specific time
GET /conversations/{conversation_id}/tracker?until=1234567890

# Control event verbosity
GET /conversations/{conversation_id}/tracker?include_events=AFTER_RESTART
```

**Event Verbosity Levels:**
- `NONE`: No events included
- `APPLIED`: Only events that contribute to current state
- `AFTER_RESTART`: Events since last restart
- `ALL`: All events including reverted ones

Sources: rasa/server.py:715-740, rasa/shared/core/trackers.py:91-108

### Testing TrackerStores

**Unit Test Pattern:**
```python
# From tests/core/test_tracker_stores.py:65-77
async def get_or_create_tracker_store(store: TrackerStore) -> None:
    slot_key = "location"
    slot_val = "Easter Island"
    
    tracker = await store.get_or_create_tracker(DEFAULT_SENDER_ID)
    ev = SlotSet(slot_key, slot_val)
    tracker.update(ev)
    assert tracker.get_slot(slot_key) == slot_val
    
    await store.save(tracker)
    
    again = await store.get_or_create_tracker(DEFAULT_SENDER_ID)
    assert again.get_slot(slot_key) == slot_val
```

Sources: tests/core/test_tracker_stores.py:65-77

### Lock Store Testing

**Concurrency Test:**
```python
# From tests/core/test_lock_store.py:198-257
async def test_multiple_conversation_ids(lock_store: LockStore):
    """Test that locks for different conversations don't interfere"""
    conversation_ids = [f"conversation {i}" for i in range(10)]
    
    # Issue tickets for all conversations
    for conversation_id in conversation_ids:
        assert lock_store.issue_ticket(conversation_id) == 0
    
    # All should be unlocked for ticket 0
    for conversation_id in conversation_ids:
        async with lock_store.lock(conversation_id):
            # Do work
            pass
```

Sources: tests/core/test_lock_store.py:198-257

## Performance Considerations

### Event History Limits

Control memory usage by limiting stored events:

```python
# From rasa/core/tracker_store.py:191-213
async def get_or_create_tracker(self, sender_id: Text, max_event_history: Optional[int] = None, append_action_listen: bool = True) -> DialogueStateTracker:
    self.max_event_history = max_event_history
    
    tracker = await self.retrieve(sender_id)
    if tracker is None:
        tracker = await self.create_tracker(sender_id, append_action_listen=append_action_listen)
    
    return tracker
```

The `max_event_history` parameter limits the deque size in `DialogueStateTracker` [rasa/shared/core/trackers.py:131-159]().

### Redis Connection Pooling

RedisTrackerStore uses connection pooling for efficiency:

```python
# From rasa/core/tracker_store.py:447-486
def __init__(self, domain: Domain, host: Text = "localhost", port: int = 6379, db: int = 0, username: Optional[Text] = None, password: Optional[Text] = None, **kwargs):
    import redis
    
    self.red = redis.StrictRedis(
        host=host,
        port=port,
        db=db,
        username=username,
        password=password,
        decode_responses=True
    )
```

### SQL Query Optimization

SQLTrackerStore uses indexed queries:

```python
# Index on sender_id for fast lookups
# From rasa/core/tracker_store.py:739-781
class SQLEvent(Base):
    __tablename__ = "events"
    __table_args__ = (
        Index("idx_events_sender_id", "sender_id"),
        {"schema": POSTGRESQL_SCHEMA}
    )
```

Sources: rasa/core/tracker_store.py:447-486, rasa/core/tracker_store.py:739-781

## Common Patterns

### Custom TrackerStore Implementation

To implement a custom tracker store:

1. Inherit from `TrackerStore` and a serialization mixin
2. Implement required async methods: `save()`, `retrieve()`, `keys()`
3. Optionally override `retrieve_full_tracker()` for session support

```python
from rasa.core.tracker_store import TrackerStore, SerializedTrackerAsText

class CustomTrackerStore(TrackerStore, SerializedTrackerAsText):
    def __init__(self, domain: Domain, **kwargs):
        super().__init__(domain, **kwargs)
        # Initialize your storage backend
    
    async def save(self, tracker: DialogueStateTracker) -> None:
        await self.stream_events(tracker)  # Stream to event broker
        serialised = self.serialise_tracker(tracker)
        # Save to your backend
    
    async def retrieve(self, sender_id: Text) -> Optional[DialogueStateTracker]:
        # Fetch from your backend
        # Deserialize using self.deserialise_tracker(sender_id, data)
        pass
    
    async def keys(self) -> Iterable[Text]:
        # Return all conversation IDs
        pass
```

Register via plugin system or pass directly to `Agent`.

Sources: rasa/core/tracker_store.py:131-370

### Tracker Modification

To programmatically modify trackers:

```python
# Via HTTP API
POST /conversations/{conversation_id}/tracker/events
Content-Type: application/json

[
  {"event": "slot", "name": "cuisine", "value": "italian"},
  {"event": "action", "name": "utter_ask_confirm"}
]

# Via code
async with lock_store.lock(conversation_id):
    tracker = await tracker_store.get_or_create_tracker(conversation_id)
    tracker.update(SlotSet("status", "premium"), domain)
    await tracker_store.save(tracker)
```

Sources: rasa/server.py:742-776

## Summary

Rasa's state management system is built on three core abstractions:

1. **DialogueStateTracker**: Event-sourced in-memory representation of conversation state
2. **TrackerStore**: Persistent storage with multiple backend implementations (Redis, SQL, Mongo, etc.)
3. **LockStore**: Ticket-based FIFO locking for concurrent access control

This architecture provides:
- **Reliability**: Event sourcing enables state reconstruction and debugging
- **Scalability**: Distributed locking and pluggable storage backends support multi-server deployments
- **Flexibility**: Abstract interfaces allow custom implementations
- **Observability**: Event streaming enables real-time analytics and auditing

The system handles session management, automatic state synchronization, and fault tolerance through the `FailSafeTrackerStore` wrapper.

Sources: rasa/core/tracker_store.py, rasa/core/lock_store.py, rasa/shared/core/trackers.py, rasa/core/processor.py, rasa/server.py

---

# Page: Tracker and Events

# Tracker and Events

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [data/test_endpoints/__init__.py](data/test_endpoints/__init__.py)
- [data/test_endpoints/example_endpoints.yml](data/test_endpoints/example_endpoints.yml)
- [data/test_trackers/tracker_moodbot.json](data/test_trackers/tracker_moodbot.json)
- [docs/docs/lock-stores.mdx](docs/docs/lock-stores.mdx)
- [docs/docs/tracker-stores.mdx](docs/docs/tracker-stores.mdx)
- [docs/static/spec/rasa.yml](docs/static/spec/rasa.yml)
- [rasa/core/agent.py](rasa/core/agent.py)
- [rasa/core/lock.py](rasa/core/lock.py)
- [rasa/core/lock_store.py](rasa/core/lock_store.py)
- [rasa/core/processor.py](rasa/core/processor.py)
- [rasa/core/run.py](rasa/core/run.py)
- [rasa/core/test.py](rasa/core/test.py)
- [rasa/core/tracker_store.py](rasa/core/tracker_store.py)
- [rasa/core/training/interactive.py](rasa/core/training/interactive.py)
- [rasa/core/training/story_conflict.py](rasa/core/training/story_conflict.py)
- [rasa/core/training/training.py](rasa/core/training/training.py)
- [rasa/server.py](rasa/server.py)
- [rasa/shared/core/trackers.py](rasa/shared/core/trackers.py)
- [tests/conftest.py](tests/conftest.py)
- [tests/core/conftest.py](tests/core/conftest.py)
- [tests/core/test_agent.py](tests/core/test_agent.py)
- [tests/core/test_evaluation.py](tests/core/test_evaluation.py)
- [tests/core/test_examples.py](tests/core/test_examples.py)
- [tests/core/test_lock_store.py](tests/core/test_lock_store.py)
- [tests/core/test_processor.py](tests/core/test_processor.py)
- [tests/core/test_restore.py](tests/core/test_restore.py)
- [tests/core/test_test.py](tests/core/test_test.py)
- [tests/core/test_tracker_stores.py](tests/core/test_tracker_stores.py)
- [tests/core/training/test_interactive.py](tests/core/training/test_interactive.py)
- [tests/core/training/test_story_conflict.py](tests/core/training/test_story_conflict.py)
- [tests/integration_tests/__init__.py](tests/integration_tests/__init__.py)
- [tests/integration_tests/core/__init__.py](tests/integration_tests/core/__init__.py)
- [tests/integration_tests/core/conftest.py](tests/integration_tests/core/conftest.py)
- [tests/integration_tests/core/test_lock_store.py](tests/integration_tests/core/test_lock_store.py)
- [tests/integration_tests/core/test_tracker_store.py](tests/integration_tests/core/test_tracker_store.py)
- [tests/shared/core/test_trackers.py](tests/shared/core/test_trackers.py)
- [tests/test_server.py](tests/test_server.py)

</details>



This page documents the conversation state management system in Rasa, specifically the `DialogueStateTracker` class and the event-sourced architecture that underpins it. This system is responsible for maintaining the complete history and current state of each conversation.

**Scope**: This page covers the tracker data model, event types, state reconstruction, and basic tracker operations. For information about persisting trackers to databases, see [Tracker Stores](#6.2). For concurrency control when accessing trackers, see [Lock Stores](#6.3).

## Core Concepts

### DialogueStateTracker

The `DialogueStateTracker` class [rasa/shared/core/trackers.py:125-1094]() is the central data structure for conversation state. Each tracker instance represents a single conversation identified by a `sender_id`.

**Key attributes**:
- `sender_id` - Unique conversation identifier
- `events` - Deque of all events that occurred (chronologically ordered)
- `slots` - Dictionary mapping slot names to `Slot` objects with current values
- `active_loop` - Information about any currently active form
- `followup_action` - Next action to execute, if set
- `latest_action_name` - Name of the most recently executed action
- `model_id` - Identifier of the model that processed this conversation
- `assistant_id` - Identifier of the assistant handling this conversation

### Event-Sourced Architecture

Rasa uses event sourcing to manage conversation state. Instead of storing the current state directly, the system stores an immutable log of events. The current state is reconstructed by replaying all events from the beginning.

**Benefits**:
- Complete conversation history is preserved
- State at any point in time can be reconstructed
- Events can be streamed to external systems for analytics
- Debugging is easier with full event log
- Distributed systems can stay synchronized by sharing events

**Sources**: [rasa/shared/core/trackers.py:125-1094](), [rasa/core/tracker_store.py:131-370]()

## Event System

### Base Event Class

All events inherit from the `Event` base class [rasa/shared/core/events.py]() which provides:
- `timestamp` - When the event occurred
- `metadata` - Optional metadata dictionary
- `as_dict()` - Serialization to dictionary
- `from_parameters()` - Deserialization from dictionary

### Event Types

The system includes numerous event types representing different conversation occurrences:

| Event Type | Purpose | Key Attributes |
|------------|---------|----------------|
| `UserUttered` | User sent a message | `text`, `intent`, `entities`, `parse_data` |
| `BotUttered` | Bot sent a response | `text`, `data` (buttons, images, etc.) |
| `ActionExecuted` | An action was executed | `action_name`, `policy`, `confidence` |
| `SlotSet` | A slot value was set | `key`, `value` |
| `ActiveLoop` | Form/loop was activated/deactivated | `name` |
| `SessionStarted` | New session began | N/A |
| `Restarted` | Conversation was restarted | N/A |
| `ActionReverted` | Last action was undone | N/A |
| `UserUtteranceReverted` | Last user utterance was undone | N/A |
| `ReminderScheduled` | Future reminder was scheduled | `intent`, `entities`, `trigger_date_time` |
| `ReminderCancelled` | Scheduled reminder was cancelled | `name`, `intent` |
| `FollowupAction` | Triggered a followup action | `name` |
| `ConversationPaused` | Conversation was paused | N/A |
| `ConversationResumed` | Conversation was resumed | N/A |
| `AllSlotsReset` | All slots were reset | N/A |

**Sources**: [rasa/shared/core/events.py](), [tests/test_server.py:88-111](), [rasa/core/test.py:55-56]()

### Event Flow in Message Processing

```mermaid
sequenceDiagram
    participant User
    participant MessageProcessor
    participant Tracker as DialogueStateTracker
    participant Domain
    participant NLU
    participant Policy
    participant Action
    
    User->>MessageProcessor: UserMessage("hello")
    MessageProcessor->>Tracker: fetch_tracker_and_update_session(sender_id)
    Note over Tracker: Load existing tracker or create new one
    
    MessageProcessor->>NLU: parse_message()
    NLU-->>MessageProcessor: intent & entities
    
    MessageProcessor->>Tracker: update(UserUttered event)
    Note over Tracker: Event appended to events deque
    
    MessageProcessor->>Tracker: update(ActionExecuted "action_extract_slots")
    
    loop Prediction Loop
        MessageProcessor->>Policy: predict_next_action(tracker)
        Policy->>Tracker: current_state()
        Tracker-->>Policy: State dict
        Policy-->>MessageProcessor: action prediction
        
        MessageProcessor->>Action: execute(tracker, domain)
        Action-->>MessageProcessor: List of events
        
        MessageProcessor->>Tracker: update_with_events(events)
        Note over Tracker: Multiple events applied atomically
        
        alt Action is not action_listen
            MessageProcessor->>MessageProcessor: Continue loop
        else Action is action_listen
            MessageProcessor->>MessageProcessor: Exit loop
        end
    end
    
    MessageProcessor->>TrackerStore: save(tracker)
```

**Sources**: [rasa/core/processor.py:152-178](), [rasa/core/processor.py:720-847]()

## Tracker State Model

The tracker maintains derived state computed from events:

```mermaid
graph TB
    Events["events: Deque[Event]<br/>Immutable event log"]
    
    Events -->|"applied_events()"| Applied["Applied Events<br/>Events after last restart"]
    
    Applied -->|update slots| Slots["slots: Dict[str, Slot]<br/>Current slot values"]
    Applied -->|extract latest| LatestMsg["latest_message<br/>Most recent UserUttered"]
    Applied -->|extract latest| LatestAction["latest_action_name<br/>Most recent action"]
    Applied -->|extract active| ActiveLoop["active_loop<br/>Current form info"]
    Applied -->|extract| Followup["followup_action<br/>Next action override"]
    
    Slots -->|"current_state()"| StateDict["State Dictionary<br/>For policy prediction"]
    LatestMsg -->|"current_state()"| StateDict
    LatestAction -->|"current_state()"| StateDict
    ActiveLoop -->|"current_state()"| StateDict
    
    Applied -->|"as_dialogue()"| Dialogue["Dialogue<br/>Serializable format"]
    
    style Events fill:#f9f9f9
    style StateDict fill:#f9f9f9
```

**Key State Methods**:
- `applied_events()` [rasa/shared/core/trackers.py:523-541]() - Returns events after the last `Restarted` event
- `current_state()` [rasa/shared/core/trackers.py:595-672]() - Builds state dictionary for policy prediction
- `past_states()` [rasa/shared/core/trackers.py:674-723]() - Generates historical states for training
- `as_dialogue()` [rasa/shared/core/trackers.py:1027-1047]() - Converts to `Dialogue` object for serialization

**Sources**: [rasa/shared/core/trackers.py:125-1094]()

## Tracker Lifecycle Operations

### Creating and Retrieving Trackers

```mermaid
graph LR
    subgraph "Tracker Store Operations"
        GetOrCreate["get_or_create_tracker()<br/>sender_id"]
        Retrieve["retrieve()<br/>sender_id"]
        Exists{"exists()?"}
        
        GetOrCreate --> Exists
        Exists -->|"No"| Create["create_tracker()<br/>+ SessionStarted<br/>+ action_listen"]
        Exists -->|"Yes"| Load["Load from storage"]
        
        Retrieve --> Load
        Load --> Deserialize["deserialise_tracker()"]
        Deserialize --> Reconstruct["recreate_from_dialogue()"]
        Reconstruct --> Tracker["DialogueStateTracker"]
        Create --> Tracker
    end
```

**Code paths**:
- `TrackerStore.get_or_create_tracker()` [rasa/core/tracker_store.py:191-213]()
- `TrackerStore.create_tracker()` [rasa/core/tracker_store.py:223-244]()
- `TrackerStore.retrieve()` [rasa/core/tracker_store.py:264-275]()
- `MessageProcessor.get_tracker()` [rasa/core/processor.py:374-397]()

### Updating Trackers with Events

Trackers are updated by applying events:

```python
# Single event
tracker.update(SlotSet("name", "Alice"), domain)

# Multiple events (atomic)
events = [
    SlotSet("name", "Alice"),
    SlotSet("age", 30),
    ActionExecuted("utter_greet")
]
tracker.update_with_events(events, domain)
```

**Update process** [rasa/shared/core/trackers.py:388-450]():
1. Event is appended to the `events` deque
2. Event's `apply_to()` method updates derived state (slots, active_loop, etc.)
3. Domain is used to validate slots and actions
4. State changes are reflected immediately in tracker properties

**Sources**: [rasa/shared/core/trackers.py:388-450](), [rasa/core/processor.py:180-210]()

### State Reconstruction

Trackers are serialized as a `Dialogue` object containing the event list:

```mermaid
graph LR
    subgraph "Serialization"
        Tracker1["DialogueStateTracker<br/>events + derived state"]
        Dialogue["Dialogue<br/>name + events"]
        Dict["Dictionary<br/>JSON-serializable"]
        
        Tracker1 -->|"as_dialogue()"| Dialogue
        Dialogue -->|"as_dict()"| Dict
    end
    
    subgraph "Deserialization"
        Dict2["Dictionary<br/>from storage"]
        Dialogue2["Dialogue<br/>parsed"]
        Tracker2["DialogueStateTracker<br/>reconstructed state"]
        
        Dict2 -->|"Dialogue.from_parameters()"| Dialogue2
        Dialogue2 -->|"recreate_from_dialogue()"| Tracker2
    end
```

**Process**:
1. `tracker.as_dialogue()` [rasa/shared/core/trackers.py:1027-1047]() creates a `Dialogue` with all events
2. `dialogue.as_dict()` serializes to JSON-compatible dictionary
3. Storage persists the dictionary (as JSON text, or in database fields)
4. On retrieval, `Dialogue.from_parameters()` deserializes
5. `tracker.recreate_from_dialogue()` [rasa/shared/core/trackers.py:1049-1072]() replays all events to reconstruct state

**Sources**: [rasa/shared/core/trackers.py:1027-1072](), [rasa/core/tracker_store.py:343-360]()

## Time Travel and Session Management

### Time Travel

Trackers support "time travel" to view state at any point in history:

```python
# Go back to a specific timestamp
past_tracker = tracker.travel_back_in_time(target_time=1234567890.0)

# Events are filtered to only include those before target_time
```

Implementation [rasa/shared/core/trackers.py:1074-1094]():
- Creates a new tracker with events filtered by timestamp
- Replays filtered events to reconstruct historical state
- Used for testing, debugging, and exporting partial conversations

### Session Management

Sessions represent continuous conversation periods separated by timeouts or explicit restarts:

```mermaid
graph TB
    CheckSession{"Session expired?"}
    NoEvents{"Has events?"}
    
    MessageArrives["New message arrives"]
    MessageArrives --> NoEvents
    NoEvents -->|"No"| StartSession["Start new session"]
    NoEvents -->|"Yes"| CheckSession
    
    CheckSession -->|"Yes"| ActionSessionStart["Execute action_session_start"]
    CheckSession -->|"No"| Continue["Continue session"]
    
    ActionSessionStart --> SessionStartedEvent["Add SessionStarted event"]
    SessionStartedEvent --> CarryOverSlots["Optionally carry over slots"]
    CarryOverSlots --> Continue
    
    StartSession --> ActionSessionStart
```

**Session configuration** in `domain.yml`:
```yaml
session_config:
  session_expiration_time: 60  # minutes
  carry_over_slots_to_new_session: true
```

**Implementation**:
- `MessageProcessor._update_tracker_session()` [rasa/core/processor.py:285-323]() checks expiration
- `MessageProcessor._has_session_expired()` [rasa/core/processor.py:910-929]() compares timestamps
- `DialogueStateTracker.is_paused()` [rasa/shared/core/trackers.py:1141-1152]() checks for pause state

**Sources**: [rasa/core/processor.py:285-323](), [rasa/shared/core/trackers.py:1141-1152](), [rasa/shared/core/domain.py]()

## HTTP API Integration

The Rasa server exposes tracker operations via HTTP endpoints:

### Key Tracker Endpoints

| Endpoint | Method | Purpose |
|----------|--------|---------|
| `/conversations/{conversation_id}/tracker` | GET | Retrieve tracker state |
| `/conversations/{conversation_id}/tracker/events` | POST | Append events |
| `/conversations/{conversation_id}/tracker/events` | PUT | Replace entire event history |
| `/conversations/{conversation_id}/story` | GET | Export conversation as test story |

### Retrieving Tracker State

```mermaid
sequenceDiagram
    participant Client
    participant Server as Sanic Server
    participant Agent
    participant Processor as MessageProcessor
    participant Store as TrackerStore
    participant Tracker as DialogueStateTracker
    
    Client->>Server: GET /conversations/user123/tracker?include_events=AFTER_RESTART
    Server->>Agent: agent.processor
    Agent->>Processor: fetch_full_tracker_with_initial_session()
    Processor->>Store: get_or_create_full_tracker(sender_id)
    Store->>Store: retrieve_full_tracker()
    Store-->>Processor: DialogueStateTracker
    
    alt until parameter specified
        Processor->>Tracker: travel_back_in_time(until_time)
        Tracker-->>Processor: Past tracker state
    end
    
    Processor->>Tracker: current_state(verbosity)
    Tracker-->>Processor: State dictionary
    Processor-->>Server: State dict
    Server-->>Client: JSON response
```

**Implementation**: [rasa/server.py:715-741]()

**Event verbosity levels** [rasa/shared/core/trackers.py:91-108]():
- `NONE` - No events included
- `APPLIED` - Events that contribute to state (after restarts)
- `AFTER_RESTART` - Events after most recent restart
- `ALL` - Complete event history

### Appending Events

```python
# HTTP Request Body
[
  {
    "event": "slot",
    "name": "cuisine",
    "value": "italian"
  },
  {
    "event": "action",
    "name": "utter_ask_numpeople"
  }
]
```

**Implementation** [rasa/server.py:742-777]():
1. Parse and validate events from request body
2. Acquire lock for conversation_id
3. Load tracker
4. Apply events: `tracker.update(event, domain)`
5. Optionally execute side effects (bot responses, action execution)
6. Save updated tracker
7. Return updated state

**Sources**: [rasa/server.py:715-777](), [rasa/server.py:778-799]()

## Tracker Store Integration

The `MessageProcessor` interacts with tracker stores for persistence:

```mermaid
graph TB
    subgraph "MessageProcessor Operations"
        GetTracker["get_tracker(sender_id)"]
        SaveTracker["save_tracker(tracker)"]
        FetchUpdate["fetch_tracker_and_update_session()"]
    end
    
    subgraph "TrackerStore Interface"
        Retrieve["retrieve(sender_id)"]
        Save["save(tracker)"]
        GetOrCreate["get_or_create_tracker()"]
    end
    
    subgraph "Storage Backend"
        InMem["InMemoryTrackerStore<br/>Dict storage"]
        Redis["RedisTrackerStore<br/>Serialized JSON"]
        SQL["SQLTrackerStore<br/>Event rows in DB"]
        Mongo["MongoTrackerStore<br/>Document per conversation"]
    end
    
    GetTracker --> GetOrCreate
    SaveTracker --> Save
    FetchUpdate --> GetOrCreate
    
    GetOrCreate --> Retrieve
    Retrieve --> InMem & Redis & SQL & Mongo
    Save --> InMem & Redis & SQL & Mongo
    
    Save --> StreamEvents["stream_events()<br/>Publish to EventBroker"]
```

**Key operations**:
- `MessageProcessor.get_tracker()` [rasa/core/processor.py:374-397]() - Retrieves tracker without session logic
- `MessageProcessor.save_tracker()` [rasa/core/processor.py:1043-1045]() - Persists tracker to store
- `MessageProcessor.fetch_tracker_and_update_session()` [rasa/core/processor.py:325-347]() - Retrieves and handles session expiration

**Sources**: [rasa/core/processor.py:374-397](), [rasa/core/processor.py:1043-1045](), [rasa/core/tracker_store.py:191-370]()

## Event Streaming

Trackers can stream new events to external systems:

```mermaid
graph LR
    Tracker["DialogueStateTracker<br/>Updated with new events"]
    Store["TrackerStore.save()"]
    Stream["stream_events()"]
    Compare["Compare old vs new"]
    Broker["EventBroker<br/>Kafka/Pika/FileProducer"]
    
    Tracker --> Store
    Store --> Stream
    Stream --> Compare
    Compare --> Broker
    Broker --> External["External Analytics<br/>Systems"]
```

**Process** [rasa/core/tracker_store.py:316-337]():
1. Retrieve old tracker state from storage
2. Compare events using `TrackerEventDiffEngine.event_difference()`
3. For each new event, publish to event broker with `sender_id`
4. Events are serialized as JSON dictionaries

**Sources**: [rasa/core/tracker_store.py:316-337](), [rasa/shared/core/trackers.py:1430-1460]()

## Advanced Features

### Tracker Copying and State Manipulation

**Methods for creating modified copies**:
- `init_copy()` [rasa/shared/core/trackers.py:343-356]() - Creates empty tracker with same configuration
- `copy()` - Creates shallow copy (events are shared)
- `travel_back_in_time()` [rasa/shared/core/trackers.py:1074-1094]() - Creates copy with filtered events

### State Freezing for Caching

```python
# Convert to frozen (hashable) state for caching
frozen_state = tracker.freeze_current_state()

# Used by TrackerWithCachedStates for training optimization
```

Implementation [rasa/shared/core/trackers.py:781-793]():
- Converts state dictionary to frozenset of tuples
- Enables using state as cache key
- Used in story graph training to avoid recomputing predictions

### Multiple Session Handling

```python
# Get all conversation sessions as separate trackers
trackers = get_trackers_for_conversation_sessions(full_tracker)
```

Implementation [rasa/shared/core/trackers.py:1370-1428]():
- Splits on `SessionStarted` events
- Each session gets its own tracker instance
- Used for exporting test stories per session

**Sources**: [rasa/shared/core/trackers.py:781-793](), [rasa/shared/core/trackers.py:1370-1428](), [rasa/server.py:299-347]()

---

# Page: Tracker Stores

# Tracker Stores

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [data/test_endpoints/__init__.py](data/test_endpoints/__init__.py)
- [data/test_endpoints/example_endpoints.yml](data/test_endpoints/example_endpoints.yml)
- [docs/docs/lock-stores.mdx](docs/docs/lock-stores.mdx)
- [docs/docs/tracker-stores.mdx](docs/docs/tracker-stores.mdx)
- [rasa/core/lock.py](rasa/core/lock.py)
- [rasa/core/lock_store.py](rasa/core/lock_store.py)
- [rasa/core/tracker_store.py](rasa/core/tracker_store.py)
- [tests/core/test_lock_store.py](tests/core/test_lock_store.py)
- [tests/core/test_tracker_stores.py](tests/core/test_tracker_stores.py)
- [tests/integration_tests/__init__.py](tests/integration_tests/__init__.py)
- [tests/integration_tests/core/__init__.py](tests/integration_tests/core/__init__.py)
- [tests/integration_tests/core/conftest.py](tests/integration_tests/core/conftest.py)
- [tests/integration_tests/core/test_lock_store.py](tests/integration_tests/core/test_lock_store.py)
- [tests/integration_tests/core/test_tracker_store.py](tests/integration_tests/core/test_tracker_store.py)

</details>



## Purpose and Scope

Tracker Stores are responsible for persisting and retrieving conversation state in Rasa. They store `DialogueStateTracker` instances containing the complete event history for each conversation ID. This document covers the tracker store architecture, built-in implementations (InMemory, Redis, SQL, Mongo, DynamoDB), serialization strategies, session management, and the fail-safe mechanism.

For information about concurrency control during message processing, see [Lock Stores](#6.3). For details about the events that trackers contain, see [Tracker and Events](#6.1).

---

## Base Architecture

### TrackerStore Interface

The `TrackerStore` class [rasa/core/tracker_store.py:131-370]() defines the abstract interface that all tracker store implementations must follow:

```mermaid
classDiagram
    class TrackerStore {
        +Domain _domain
        +EventBroker event_broker
        +Optional[int] max_event_history
        +create(obj, domain, event_broker)$ TrackerStore
        +save(tracker)* async
        +retrieve(sender_id)* async Optional~DialogueStateTracker~
        +retrieve_full_tracker(sender_id) async Optional~DialogueStateTracker~
        +exists(conversation_id) async bool
        +get_or_create_tracker(sender_id, max_event_history, append_action_listen) async DialogueStateTracker
        +init_tracker(sender_id) DialogueStateTracker
        +stream_events(tracker) async
        +keys()* async Iterable~Text~
        +deserialise_tracker(sender_id, serialised_tracker) Optional~DialogueStateTracker~
    }
    
    class SerializedTrackerAsText {
        +serialise_tracker(tracker)$ Text
    }
    
    class SerializedTrackerAsDict {
        +serialise_tracker(tracker)$ Dict
    }
    
    class InMemoryTrackerStore {
        +Dict[Text, Text] store
    }
    
    class RedisTrackerStore {
        +StrictRedis red
        +Optional[float] record_exp
        +Text key_prefix
    }
    
    class SQLTrackerStore {
        +Engine engine
        +sessionmaker sessionmaker
        +SQLEvent
    }
    
    class MongoTrackerStore {
        +MongoClient client
        +Database db
        +Text collection
    }
    
    class DynamoTrackerStore {
        +dynamodb.Table db
        +Text table_name
        +Text region
    }
    
    class FailSafeTrackerStore {
        +TrackerStore tracker_store
        +Optional[TrackerStore] fallback_tracker_store
        +Optional[Callable] on_tracker_store_error
    }
    
    TrackerStore <|-- InMemoryTrackerStore
    TrackerStore <|-- RedisTrackerStore
    TrackerStore <|-- SQLTrackerStore
    TrackerStore <|-- MongoTrackerStore
    TrackerStore <|-- DynamoTrackerStore
    TrackerStore <|-- FailSafeTrackerStore
    
    SerializedTrackerAsText <|-- InMemoryTrackerStore
    SerializedTrackerAsText <|-- RedisTrackerStore
    SerializedTrackerAsText <|-- SQLTrackerStore
    SerializedTrackerAsText <|-- MongoTrackerStore
    SerializedTrackerAsDict <|-- DynamoTrackerStore
```

**Core Methods:**
- `save(tracker)`: Persists the tracker to storage [rasa/core/tracker_store.py:246-248]()
- `retrieve(sender_id)`: Retrieves tracker for the **latest conversation session** [rasa/core/tracker_store.py:264-275]()
- `retrieve_full_tracker(sender_id)`: Retrieves tracker with **all session history** [rasa/core/tracker_store.py:277-291]()
- `keys()`: Returns all conversation IDs in the store [rasa/core/tracker_store.py:339-341]()

**Helper Methods:**
- `get_or_create_tracker()`: Retrieves existing tracker or creates a new one [rasa/core/tracker_store.py:191-213]()
- `stream_events()`: Publishes new events to the configured `EventBroker` [rasa/core/tracker_store.py:316-337]()

Sources: [rasa/core/tracker_store.py:131-370]()

### Factory Pattern

The static `create()` method provides a factory for instantiating tracker stores from configuration [rasa/core/tracker_store.py:152-189]():

```mermaid
graph TD
    create["TrackerStore.create(obj, domain, event_broker)"]
    check_instance{"isinstance(obj, TrackerStore)?"}
    check_plugin["plugin_manager().hook.create_tracker_store()"]
    create_builtin["create_tracker_store(obj, domain, event_broker)"]
    error_handling["Catch connection errors:<br/>BotoCoreError, pymongo.errors,<br/>sqlalchemy.exc.OperationalError"]
    raise_exception["raise ConnectionException"]
    return_store["return tracker_store"]
    
    create --> check_instance
    check_instance -->|Yes| return_store
    check_instance -->|No| error_handling
    error_handling --> check_plugin
    check_plugin -->|Plugin found| return_store
    check_plugin -->|No plugin| create_builtin
    create_builtin --> return_store
    error_handling -->|Connection error| raise_exception
```

The factory attempts to:
1. Return the object if it's already a `TrackerStore` instance
2. Check for plugin-provided tracker stores
3. Use the built-in `create_tracker_store()` function [rasa/core/tracker_store.py:1273-1330]()
4. Wrap all operations in connection error handling

Sources: [rasa/core/tracker_store.py:152-189](), [rasa/core/tracker_store.py:1273-1330]()

---

## Serialization Strategies

Tracker stores use mixin classes to define how trackers are serialized for storage.

### SerializedTrackerAsText

Used by `InMemoryTrackerStore`, `RedisTrackerStore`, `SQLTrackerStore`, and `MongoTrackerStore` [rasa/core/tracker_store.py:109-117]():

```python
def serialise_tracker(tracker: DialogueStateTracker) -> Text:
    dialogue = tracker.as_dialogue()
    return json.dumps(dialogue.as_dict())
```

This converts the tracker to a `Dialogue` object, then serializes it as JSON text.

### SerializedTrackerAsDict  

Used by `DynamoTrackerStore` [rasa/core/tracker_store.py:120-128]():

```python
def serialise_tracker(tracker: DialogueStateTracker) -> Dict:
    d = tracker.as_dialogue().as_dict()
    d.update({"sender_id": tracker.sender_id})
    return d
```

This returns a Python dictionary that DynamoDB can directly store. The `DynamoTrackerStore` further processes this to convert floats to `Decimal` objects [rasa/core/tracker_store.py:684-693]().

### Deserialization

All tracker stores use the common `deserialise_tracker()` method [rasa/core/tracker_store.py:343-360]():

```python
def deserialise_tracker(
    self, sender_id: Text, serialised_tracker: Union[Text, bytes]
) -> Optional[DialogueStateTracker]:
    tracker = self.init_tracker(sender_id)
    dialogue = Dialogue.from_parameters(json.loads(serialised_tracker))
    tracker.recreate_from_dialogue(dialogue)
    return tracker
```

This reconstructs the tracker from its serialized form by:
1. Creating an empty tracker with `init_tracker()`
2. Parsing the JSON to create a `Dialogue` object
3. Using `recreate_from_dialogue()` to replay events

Sources: [rasa/core/tracker_store.py:100-128](), [rasa/core/tracker_store.py:343-360](), [rasa/core/tracker_store.py:684-693]()

---

## Built-in Implementations

### InMemoryTrackerStore

The default tracker store that keeps all conversation history in a Python dictionary [rasa/core/tracker_store.py:372-441]().

```mermaid
graph LR
    subgraph InMemoryTrackerStore
        store["Dict[Text, Text] store<br/>sender_id → serialized_tracker"]
    end
    
    save["save(tracker)"]
    retrieve["retrieve(sender_id)"]
    
    save -->|"serialise_tracker()"| store
    retrieve -->|"deserialise_tracker()"| store
```

**Key characteristics:**
- **Storage:** Python dictionary `self.store: Dict[Text, Text]` [rasa/core/tracker_store.py:382]()
- **Serialization:** JSON text via `SerializedTrackerAsText`
- **Persistence:** None - data lost on restart
- **Use case:** Development, testing, single-process deployments

**Session handling:** The `_retrieve()` method extracts only the latest session using `get_trackers_for_conversation_sessions()` [rasa/core/tracker_store.py:409-441]().

Sources: [rasa/core/tracker_store.py:372-441]()

### RedisTrackerStore

Stores conversation history in Redis, a fast in-memory key-value store [rasa/core/tracker_store.py:444-617]().

```mermaid
graph TB
    subgraph RedisTrackerStore
        red["redis.StrictRedis<br/>connection"]
        key_prefix["key_prefix = 'tracker:'"]
        record_exp["record_exp: Optional[float]<br/>expiration time"]
    end
    
    save["save(tracker)"]
    retrieve["retrieve(sender_id)"]
    merge["_merge_trackers(prior, new)"]
    
    save -->|"key_prefix + sender_id"| red
    retrieve -->|"red.get(key_prefix + sender_id)"| red
    save --> merge
    red -->|"serialized as JSON text"| storage[("Redis<br/>Key-Value Store")]
```

**Key characteristics:**
- **Storage:** Redis key-value pairs with key format `{key_prefix}{sender_id}` [rasa/core/tracker_store.py:509-519]()
- **Key prefix:** Configurable alphanumeric prefix (default: `"tracker:"`) [rasa/core/tracker_store.py:481-495]()
- **Expiration:** Optional `record_exp` parameter sets TTL on keys [rasa/core/tracker_store.py:506-507]()
- **Serialization:** JSON text via `SerializedTrackerAsText`
- **Persistence:** Optional Redis persistence (RDB/AOF)

**Tracker merging:** When saving, Redis retrieves the existing tracker and merges it with the new one to avoid losing concurrent updates [rasa/core/tracker_store.py:500-519]():

```python
stored = self.red.get(self.key_prefix + tracker.sender_id)
if stored is not None:
    prior_tracker = self.deserialise_tracker(tracker.sender_id, stored)
    tracker = self._merge_trackers(prior_tracker, tracker)
```

The `_merge_trackers()` method [rasa/core/tracker_store.py:582-617]() handles event deduplication by comparing events using `as_dict()`.

**Configuration example** from [data/test_endpoints/example_endpoints.yml:11-23]():
```yaml
tracker_store:
  type: redis
  url: localhost
  port: 6379
  db: 0
  username: username
  password: password
  key_prefix: conversation
  record_exp: 30000
  use_ssl: True
```

Sources: [rasa/core/tracker_store.py:444-617](), [data/test_endpoints/example_endpoints.yml:11-23]()

### SQLTrackerStore

Stores conversation events in a SQL database with support for PostgreSQL, SQLite, and Oracle [rasa/core/tracker_store.py:1041-1259]().

```mermaid
graph TB
    subgraph SQLTrackerStore
        engine["sqlalchemy.Engine"]
        sessionmaker["sessionmaker"]
        
        subgraph SQLEvent_Table["SQLEvent ORM Model"]
            id["id: Integer (PK)"]
            sender_id["sender_id: String(255)"]
            type_name["type_name: String(255)"]
            timestamp["timestamp: Float"]
            intent_name["intent_name: String(255)"]
            action_name["action_name: String(255)"]
            data["data: Text (JSON)"]
        end
    end
    
    save["save(tracker)"]
    retrieve["retrieve(sender_id)"]
    session_scope["session_scope() context manager"]
    
    save --> session_scope
    retrieve --> session_scope
    session_scope --> engine
    engine -->|"INSERT events"| SQLEvent_Table
    SQLEvent_Table -->|"SELECT WHERE sender_id"| retrieve
```

**ORM Model:** Events are stored in the `events` table via the `SQLEvent` declarative model [rasa/core/tracker_store.py:1046-1060]():

```python
class SQLEvent(Base):
    __tablename__ = "events"
    id = sa.Column(sa.Integer, _create_sequence(__tablename__), primary_key=True)
    sender_id = sa.Column(sa.String(255), nullable=False, index=True)
    type_name = sa.Column(sa.String(255), nullable=False)
    timestamp = sa.Column(sa.Float)
    intent_name = sa.Column(sa.String(255))
    action_name = sa.Column(sa.String(255))
    data = sa.Column(sa.Text)
```

**Key characteristics:**
- **Storage:** Relational database table with one row per event
- **Supported databases:** PostgreSQL, Oracle, SQLite [docs/docs/tracker-stores.mdx:106-112]()
- **Serialization:** JSON text in the `data` column
- **Indexing:** `sender_id` column is indexed for fast retrieval [rasa/core/tracker_store.py:1054]()
- **Session management:** Uses `session_scope()` context manager [rasa/core/tracker_store.py:1113-1140]()

**PostgreSQL features:**
- **Schema support:** Via `POSTGRESQL_SCHEMA` environment variable [rasa/core/tracker_store.py:980-984]()
- **Connection pooling:** Configurable `pool_size` and `max_overflow` [rasa/core/tracker_store.py:986-995]()
- **Login database:** `login_db` parameter for creating target database [rasa/core/tracker_store.py:1169-1197]()

**Event retrieval:** Only events after the latest `SessionStarted` are retrieved by default [rasa/core/tracker_store.py:1203-1257]():

```python
query = (
    session.query(self.SQLEvent.data)
    .filter(self.SQLEvent.sender_id == sender_id)
    .filter(self.SQLEvent.type_name == SessionStarted.type_name)
    .order_by(self.SQLEvent.timestamp.desc())
).first()
```

**Configuration example:**
```yaml
tracker_store:
    type: SQL
    dialect: "postgresql"
    url: "localhost"
    db: "rasa"
    username: db_user
    password: db_pass
```

Sources: [rasa/core/tracker_store.py:1041-1259](), [rasa/core/tracker_store.py:966-997](), [docs/docs/tracker-stores.mdx:31-112]()

### MongoTrackerStore

Stores conversation history in MongoDB as documents [rasa/core/tracker_store.py:762-931]().

```mermaid
graph TB
    subgraph MongoTrackerStore
        client["pymongo.MongoClient"]
        db["Database"]
        collection["Collection: 'conversations'"]
    end
    
    subgraph Document_Structure["MongoDB Document"]
        sender_id_field["sender_id: String"]
        events_array["events: Array[Event]"]
        tracker_state["current_state<br/>(without events)"]
    end
    
    save["save(tracker)"]
    retrieve["retrieve(sender_id)"]
    additional_events["_additional_events()"]
    
    save --> additional_events
    additional_events -->|"$push to events array"| collection
    save -->|"$set tracker state"| collection
    collection -->|"find_one({sender_id})"| Document_Structure
    Document_Structure --> retrieve
```

**Key characteristics:**
- **Storage:** MongoDB collection with one document per `sender_id` [rasa/core/tracker_store.py:799-802]()
- **Document structure:** Events stored as an array within each document [rasa/core/tracker_store.py:823-832]()
- **Incremental updates:** Only new events are appended using MongoDB's `$push` operator [rasa/core/tracker_store.py:817-832]()
- **Index:** Created on `sender_id` field [rasa/core/tracker_store.py:804-806]()

**Efficient saves:** The `_additional_events()` method determines which events are new since the last save [rasa/core/tracker_store.py:834-853]():

```python
def _additional_events(self, tracker: DialogueStateTracker) -> Iterator:
    stored = self.conversations.find_one({"sender_id": tracker.sender_id}) or {}
    all_events = self._events_from_serialized_tracker(stored)
    number_events_since_last_session = len(
        self._events_since_last_session_start(all_events)
    )
    return itertools.islice(
        tracker.events, number_events_since_last_session, len(tracker.events)
    )
```

**Session filtering:** Retrieves only events since the latest `SessionStarted` event [rasa/core/tracker_store.py:860-877]().

**Configuration example:**
```yaml
tracker_store:
    type: mongod
    url: mongodb://localhost:27017
    db: rasa
    username: rasa_user
    password: rasa_pass
    auth_source: admin
```

Sources: [rasa/core/tracker_store.py:762-931](), [docs/docs/tracker-stores.mdx:231-309]()

### DynamoTrackerStore

Stores conversation history in AWS DynamoDB [rasa/core/tracker_store.py:620-759]().

```mermaid
graph TB
    subgraph DynamoTrackerStore
        client["boto3.client('dynamodb')"]
        db["boto3.Table resource"]
        table_name["table_name: 'states'"]
        region["region: 'us-east-1'"]
    end
    
    subgraph Table_Schema["DynamoDB Table"]
        hash_key["sender_id (HASH key)"]
        events_attr["events: List"]
        other_attrs["other tracker attributes"]
    end
    
    save["save(tracker)"]
    retrieve["retrieve(sender_id)"]
    replace_floats["replace_floats_with_decimals()"]
    replace_decimals["replace_decimals_with_floats()"]
    
    save --> replace_floats
    replace_floats -->|"put_item()"| db
    db --> Table_Schema
    retrieve -->|"query(KeyConditionExpression)"| db
    db --> replace_decimals
```

**Key characteristics:**
- **Storage:** DynamoDB table with `sender_id` as hash key [rasa/core/tracker_store.py:662]()
- **Serialization:** Dictionary via `SerializedTrackerAsDict` [rasa/core/tracker_store.py:684-693]()
- **Float handling:** Converts floats to `Decimal` for storage, converts back on retrieval [rasa/core/tracker_store.py:691-693](), [rasa/core/tracker_store.py:730-738]()
- **Auto-provisioning:** Creates table if it doesn't exist [rasa/core/tracker_store.py:650-674]()

**Table creation:** The `get_or_create_table()` method ensures the table exists [rasa/core/tracker_store.py:650-674]():

```python
table = dynamo.create_table(
    TableName=self.table_name,
    KeySchema=[{"AttributeName": "sender_id", "KeyType": "HASH"}],
    AttributeDefinitions=[
        {"AttributeName": "sender_id", "AttributeType": "S"}
    ],
    ProvisionedThroughput={"ReadCapacityUnits": 5, "WriteCapacityUnits": 5},
)
```

**Configuration example:**
```yaml
tracker_store:
    type: dynamo
    table_name: rasa_conversations
    region: us-east-1
```

Sources: [rasa/core/tracker_store.py:620-759](), [docs/docs/tracker-stores.mdx:311-344]()

---

## Session Management

Tracker stores distinguish between retrieving the **latest session** and **full conversation history**.

```mermaid
graph TB
    subgraph Full_Tracker["Full Tracker (all sessions)"]
        session1["SessionStarted<br/>UserUttered<br/>BotUttered"]
        session2["SessionStarted<br/>UserUttered<br/>BotUttered"]
        session3["SessionStarted<br/>UserUttered<br/>..."]
    end
    
    subgraph Latest_Session["Latest Session Only"]
        session3_only["SessionStarted<br/>UserUttered<br/>..."]
    end
    
    retrieve_full["retrieve_full_tracker(sender_id)"]
    retrieve["retrieve(sender_id)"]
    
    retrieve_full --> Full_Tracker
    retrieve --> Latest_Session
```

### Methods

**`retrieve(sender_id)`**: Returns tracker with events from the **latest session only** [rasa/core/tracker_store.py:264-275]()
- Default behavior for message processing
- Filters events after the most recent `SessionStarted` event

**`retrieve_full_tracker(sender_id)`**: Returns tracker with **all events across all sessions** [rasa/core/tracker_store.py:277-291]()
- Used for analytics and debugging
- Default implementation just calls `retrieve()` [rasa/core/tracker_store.py:291]()

### Implementation Variations

Different tracker stores implement session filtering differently:

**InMemoryTrackerStore** [rasa/core/tracker_store.py:430-441]():
```python
multiple_tracker_sessions = (
    rasa.shared.core.trackers.get_trackers_for_conversation_sessions(tracker)
)
if 0 <= len(multiple_tracker_sessions) <= 1:
    return tracker
return multiple_tracker_sessions[-1]  # Return last session only
```

**SQLTrackerStore** [rasa/core/tracker_store.py:1203-1229]():
```python
# Find most recent SessionStarted event
last_session_start = (
    session.query(self.SQLEvent.timestamp)
    .filter(self.SQLEvent.sender_id == sender_id)
    .filter(self.SQLEvent.type_name == SessionStarted.type_name)
    .order_by(self.SQLEvent.timestamp.desc())
).first()

# Only retrieve events after that timestamp
if last_session_start:
    query = query.filter(self.SQLEvent.timestamp >= last_session_start[0])
```

**MongoTrackerStore** [rasa/core/tracker_store.py:879-903]():
```python
events = await self._retrieve(sender_id, fetch_events_from_all_sessions=False)
# _retrieve calls _events_since_last_session_start() to filter
```

Sources: [rasa/core/tracker_store.py:264-291](), [rasa/core/tracker_store.py:430-441](), [rasa/core/tracker_store.py:1203-1257](), [rasa/core/tracker_store.py:860-927]()

---

## Event Streaming

Tracker stores can publish events to an `EventBroker` for real-time analytics and monitoring [rasa/core/tracker_store.py:316-337]().

```mermaid
sequenceDiagram
    participant Agent
    participant TrackerStore
    participant EventBroker
    participant Analytics["Analytics System<br/>(Kafka/RabbitMQ)"]
    
    Agent->>TrackerStore: save(tracker)
    TrackerStore->>TrackerStore: stream_events(tracker)
    TrackerStore->>TrackerStore: retrieve(sender_id) - get old tracker
    TrackerStore->>TrackerStore: TrackerEventDiffEngine.event_difference()
    Note over TrackerStore: Identify new events since last save
    
    loop For each new event
        TrackerStore->>EventBroker: publish(event)
        EventBroker->>Analytics: forward event
    end
    
    TrackerStore->>TrackerStore: persist tracker
```

**Implementation** [rasa/core/tracker_store.py:316-337]():

```python
async def stream_events(self, tracker: DialogueStateTracker) -> None:
    if self.event_broker is None:
        logger.debug("No event broker configured. Skipping streaming events.")
        return None

    old_tracker = await self.retrieve(tracker.sender_id)
    new_events = TrackerEventDiffEngine.event_difference(old_tracker, tracker)
    
    await self._stream_new_events(self.event_broker, new_events, tracker.sender_id)
```

**Event difference calculation:** The `TrackerEventDiffEngine` compares the old and new tracker to identify only new events, avoiding duplicate event publishing.

**Configuration:** The `event_broker` is passed to the tracker store constructor [rasa/core/tracker_store.py:134-149]():

```yaml
event_broker:
  type: kafka
  url: localhost
  topic: rasa_events
```

Sources: [rasa/core/tracker_store.py:316-337](), [rasa/core/tracker_store.py:134-149]()

---

## FailSafeTrackerStore

A wrapper that provides fault tolerance by falling back to `InMemoryTrackerStore` when the primary tracker store fails [rasa/core/tracker_store.py:1333-1453]().

```mermaid
graph TB
    subgraph FailSafeTrackerStore
        primary["Primary TrackerStore<br/>(e.g. Redis, SQL)"]
        fallback["Fallback TrackerStore<br/>(InMemoryTrackerStore)"]
        callback["on_tracker_store_error<br/>Callable"]
    end
    
    operation["save() / retrieve() / keys()"]
    try_primary{"Try primary<br/>tracker store"}
    error{"Exception?"}
    use_fallback["Use fallback<br/>tracker store"]
    execute_callback["Execute error<br/>callback"]
    success["Return result"]
    
    operation --> try_primary
    try_primary --> error
    error -->|No error| success
    error -->|Error occurred| execute_callback
    execute_callback --> use_fallback
    use_fallback --> success
```

**Key characteristics:**
- **Automatic fallback:** Catches exceptions from primary store and uses fallback [rasa/core/tracker_store.py:1376-1387]()
- **Error callback:** Optional callback function for error handling/monitoring [rasa/core/tracker_store.py:1389-1400]()
- **Transparent behavior:** Implements same interface as `TrackerStore`
- **Default fallback:** Uses `InMemoryTrackerStore` by default [rasa/core/tracker_store.py:1345-1349]()

**Implementation example** [rasa/core/tracker_store.py:1376-1400]():

```python
async def save(self, tracker: DialogueStateTracker) -> None:
    try:
        result = self.tracker_store.save(tracker)
        if isawaitable(result):
            await result
    except Exception as e:
        self._log_error_and_save_to_fallback(
            tracker, e, "save", self.fallback_tracker_store.save
        )
        
async def retrieve(self, sender_id: Text) -> Optional[DialogueStateTracker]:
    try:
        return await self._call_and_await_if_needed(
            self.tracker_store.retrieve, sender_id
        )
    except Exception as e:
        self._log_error_and_return_no_tracker(sender_id, e, "retrieve")
        return None
```

**Error handling flow:**
1. Attempt operation on primary tracker store
2. If exception occurs:
   - Log the error
   - Call `on_tracker_store_error` callback if configured
   - Use fallback tracker store for `save()` operations
   - Return `None` or empty results for `retrieve()` and `keys()`

**Domain synchronization:** When setting the domain, it's propagated to both primary and fallback stores [rasa/core/tracker_store.py:1454-1457]():

```python
@TrackerStore.domain.setter
def domain(self, domain: Optional[Domain]) -> None:
    self.tracker_store.domain = domain
    if self.fallback_tracker_store:
        self.fallback_tracker_store.domain = domain
```

**Limitations:** [docs/docs/tracker-stores.mdx:400-408]()
- Previous states saved in the fallback `InMemoryTrackerStore` are **lost** when the primary store recovers
- New conversation sessions are started for each turn while fallback is active
- No automatic recovery/sync mechanism when primary store comes back online

Sources: [rasa/core/tracker_store.py:1333-1457](), [docs/docs/tracker-stores.mdx:400-415]()

---

## Configuration and Creation

### Endpoint Configuration

Tracker stores are configured in `endpoints.yml` [docs/docs/tracker-stores.mdx:39-50]():

```yaml
tracker_store:
  type: redis  # or SQL, mongod, dynamo, or custom module path
  url: localhost
  port: 6379
  db: 0
  password: secret
  # ... implementation-specific parameters
```

### Factory Function

The `create_tracker_store()` function instantiates tracker stores based on configuration [rasa/core/tracker_store.py:1273-1330]():

```mermaid
graph TD
    create["create_tracker_store(endpoint_config, domain, event_broker)"]
    check_type{"endpoint_config.type?"}
    
    in_memory["InMemoryTrackerStore"]
    redis["RedisTrackerStore"]
    sql["SQLTrackerStore"]
    mongo["MongoTrackerStore"]
    dynamo["DynamoTrackerStore"]
    custom["Load custom class<br/>from module path"]
    fallback["Fallback to<br/>InMemoryTrackerStore"]
    
    wrap["Wrap in<br/>FailSafeTrackerStore"]
    return_store["return tracker_store"]
    
    create --> check_type
    check_type -->|"None or 'memory'"| in_memory
    check_type -->|"'redis'"| redis
    check_type -->|"'SQL'"| sql
    check_type -->|"'mongod'"| mongo
    check_type -->|"'dynamo'"| dynamo
    check_type -->|"module.path"| custom
    custom -->|"ImportError"| fallback
    
    in_memory --> wrap
    redis --> wrap
    sql --> wrap
    mongo --> wrap
    dynamo --> wrap
    custom --> wrap
    fallback --> wrap
    wrap --> return_store
```

**Built-in types** [rasa/core/tracker_store.py:1282-1320]():
- `"memory"` or `None`: `InMemoryTrackerStore`
- `"redis"`: `RedisTrackerStore` 
- `"SQL"`: `SQLTrackerStore`
- `"mongod"`: `MongoTrackerStore`
- `"dynamo"`: `DynamoTrackerStore`

**Custom tracker stores:** Specify the full module path as the `type` [rasa/core/tracker_store.py:1322-1330]():

```yaml
tracker_store:
  type: my_module.CustomTrackerStore
  url: localhost
  custom_param: value
```

**Automatic FailSafe wrapping:** All tracker stores are automatically wrapped in `FailSafeTrackerStore` [rasa/core/tracker_store.py:1326-1330]():

```python
tracker_store = FailSafeTrackerStore(
    tracker_store, on_tracker_store_error=_on_tracker_store_error
)
```

Sources: [rasa/core/tracker_store.py:1273-1330](), [docs/docs/tracker-stores.mdx:346-398]()

### Starting the Server

To use a custom tracker store configuration:

```bash
rasa run -m models --endpoints endpoints.yml
```

This loads the tracker store configuration and makes it available to the `Agent` [rasa/core/tracker_store.py:152-157]().

Sources: [docs/docs/tracker-stores.mdx:54-58](), [docs/docs/tracker-stores.mdx:189-190]()

---

## Custom Tracker Stores

To implement a custom tracker store, extend `TrackerStore` and one of the serialization mixins [docs/docs/tracker-stores.mdx:346-358]().

### Required Implementation

```mermaid
classDiagram
    class TrackerStore {
        <<abstract>>
    }
    
    class SerializedTrackerAsText {
        +serialise_tracker(tracker)$ Text
    }
    
    class SerializedTrackerAsDict {
        +serialise_tracker(tracker)$ Dict
    }
    
    class CustomTrackerStore {
        +__init__(domain, event_broker, **kwargs)
        +save(tracker) async*
        +retrieve(sender_id) async*
        +keys() async*
    }
    
    TrackerStore <|-- CustomTrackerStore
    SerializedTrackerAsText <|-- CustomTrackerStore
```

**Required methods:**

1. **`save(tracker)`** - Persist the tracker [rasa/core/tracker_store.py:246-248]()
   ```python
   async def save(self, tracker: DialogueStateTracker) -> None:
       await self.stream_events(tracker)
       serialised = self.serialise_tracker(tracker)
       # Store serialised tracker in your storage backend
   ```

2. **`retrieve(sender_id)`** - Retrieve tracker for latest session [rasa/core/tracker_store.py:264-275]()
   ```python
   async def retrieve(self, sender_id: Text) -> Optional[DialogueStateTracker]:
       # Fetch from storage
       serialised = self._fetch_from_storage(sender_id)
       if not serialised:
           return None
       return self.deserialise_tracker(sender_id, serialised)
   ```

3. **`keys()`** - Return all conversation IDs [rasa/core/tracker_store.py:339-341]()
   ```python
   async def keys(self) -> Iterable[Text]:
       # Return list of all sender_ids in storage
       return self._fetch_all_sender_ids()
   ```

**Constructor requirements** [docs/docs/tracker-stores.mdx:350-358]():
- Must accept `domain` and `event_broker` parameters
- Must call `super().__init__(domain, event_broker, **kwargs)`
- Should accept a `host` parameter (convention)

### Example Custom Store

```python
from rasa.core.tracker_store import TrackerStore, SerializedTrackerAsText

class CustomTrackerStore(TrackerStore, SerializedTrackerAsText):
    def __init__(
        self,
        domain: Optional[Domain],
        host: Text = "localhost",
        event_broker: Optional[EventBroker] = None,
        **kwargs
    ) -> None:
        # Initialize your storage backend
        self.storage_client = MyStorageClient(host=host)
        super().__init__(domain, event_broker, **kwargs)
    
    async def save(self, tracker: DialogueStateTracker) -> None:
        await self.stream_events(tracker)
        serialised = self.serialise_tracker(tracker)
        self.storage_client.put(tracker.sender_id, serialised)
    
    async def retrieve(self, sender_id: Text) -> Optional[DialogueStateTracker]:
        serialised = self.storage_client.get(sender_id)
        if not serialised:
            return None
        return self.deserialise_tracker(sender_id, serialised)
    
    async def keys(self) -> Iterable[Text]:
        return self.storage_client.list_keys()
```

**Configuration:**
```yaml
tracker_store:
  type: my_package.CustomTrackerStore
  host: custom-storage-host
  custom_param: value
```

Sources: [docs/docs/tracker-stores.mdx:346-398](), [rasa/core/tracker_store.py:131-370]()

---

## Best Practices and Warnings

### Production Recommendations

1. **Use persistent storage:** [docs/docs/tracker-stores.mdx:19-22]()
   - `InMemoryTrackerStore` loses all data on restart
   - Use Redis, SQL, or MongoDB for production

2. **Separate Redis instances:** [docs/docs/tracker-stores.mdx:410-415]()
   - Do **not** use the same Redis instance for both tracker store and lock store
   - If Redis becomes unavailable, conversations will hang without a fallback lock store mechanism

3. **Connection pooling for SQL:** [rasa/core/tracker_store.py:986-995]()
   - Configure `POSTGRESQL_POOL_SIZE` and `POSTGRESQL_MAX_OVERFLOW` environment variables
   - Defaults: 50 connections, 100 max overflow

4. **Session expiration:** Consider using Redis `record_exp` parameter to automatically expire old conversations [rasa/core/tracker_store.py:479]()

### Event Broker Integration

**Setup event streaming** for analytics [rasa/core/tracker_store.py:316-337]():

```yaml
event_broker:
  type: kafka
  url: localhost:9092
  topic: rasa_events
  
tracker_store:
  type: redis
  url: localhost
```

The tracker store will automatically publish new events to the configured broker.

### Password Security

SQL tracker stores mask passwords in logs [rasa/core/tracker_store.py:1086]():

```python
# In logs: "postgresql://user:***@localhost:5432/db"
# Not: "postgresql://user:secret@localhost:5432/db"
```

Sources: [docs/docs/tracker-stores.mdx:19-22](), [docs/docs/tracker-stores.mdx:410-415](), [rasa/core/tracker_store.py:316-337](), [rasa/core/tracker_store.py:1086]()

---

## Testing

The test suite provides examples of tracker store usage [tests/core/test_tracker_stores.py:1-970]():

### Basic Operations

```python
# Create and save tracker
store = InMemoryTrackerStore(domain)
tracker = await store.get_or_create_tracker("user123")
tracker.update(SlotSet("cuisine", "Italian"))
await store.save(tracker)

# Retrieve tracker
retrieved = await store.retrieve("user123")
assert retrieved.get_slot("cuisine") == "Italian"
```

### Session Handling

Test that `retrieve()` returns only the latest session [tests/core/test_tracker_stores.py:617-645]():

```python
events = [
    UserUttered("Hola", {"name": "greet"}),
    SessionStarted(),  # New session starts here
    UserUttered("Ciao", {"name": "greet"}),
]
tracker = DialogueStateTracker.from_events(sender_id, events)
await tracker_store.save(tracker)

# retrieve() returns only events after SessionStarted
tracker = await tracker_store.retrieve(sender_id)
assert len(tracker.events) == 2  # SessionStarted + UserUttered("Ciao")
```

### Fail-Safe Behavior

Test fallback mechanism [tests/core/test_tracker_stores.py:469-485]():

```python
mocked_store = Mock()
mocked_store.save = Mock(side_effect=Exception())

fallback_store = InMemoryTrackerStore(domain)
on_error = Mock()

store = FailSafeTrackerStore(mocked_store, on_error, fallback_store)
await store.save(tracker)

# Error callback was invoked
on_error.assert_called_once()
# Tracker saved to fallback
fallback_store.save.assert_called_once()
```

Sources: [tests/core/test_tracker_stores.py:65-78](), [tests/core/test_tracker_stores.py:617-645](), [tests/core/test_tracker_stores.py:469-485]()

---

# Page: Lock Stores

# Lock Stores

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [data/test_endpoints/__init__.py](data/test_endpoints/__init__.py)
- [data/test_endpoints/example_endpoints.yml](data/test_endpoints/example_endpoints.yml)
- [docs/docs/lock-stores.mdx](docs/docs/lock-stores.mdx)
- [docs/docs/tracker-stores.mdx](docs/docs/tracker-stores.mdx)
- [rasa/core/lock.py](rasa/core/lock.py)
- [rasa/core/lock_store.py](rasa/core/lock_store.py)
- [rasa/core/tracker_store.py](rasa/core/tracker_store.py)
- [tests/core/test_lock_store.py](tests/core/test_lock_store.py)
- [tests/core/test_tracker_stores.py](tests/core/test_tracker_stores.py)
- [tests/integration_tests/__init__.py](tests/integration_tests/__init__.py)
- [tests/integration_tests/core/__init__.py](tests/integration_tests/core/__init__.py)
- [tests/integration_tests/core/conftest.py](tests/integration_tests/core/conftest.py)
- [tests/integration_tests/core/test_lock_store.py](tests/integration_tests/core/test_lock_store.py)
- [tests/integration_tests/core/test_tracker_store.py](tests/integration_tests/core/test_tracker_store.py)

</details>



## Purpose and Scope

Lock stores provide concurrency control for conversation processing in Rasa. They ensure that messages for the same conversation ID are processed sequentially, even when multiple Rasa servers are running in parallel. This prevents race conditions where concurrent message processing could corrupt conversation state.

This page covers the lock store system, including the ticket-based locking mechanism, available implementations, and configuration. For information about storing conversation state, see [Tracker Stores](#6.2). For the overall state management architecture, see [Tracker and Events](#6.1).

**Sources:** [rasa/core/lock_store.py:1-341](), [docs/docs/lock-stores.mdx:1-200]()

---

## System Overview

The lock store system uses a **ticket-based locking algorithm** (Lamport's bakery algorithm) to manage access to conversation IDs. When a message arrives for a conversation, the system:

1. Issues a numbered ticket for that conversation ID
2. Waits until all previously issued tickets are processed
3. Processes the message while holding the lock
4. Releases the ticket when done

This FIFO ordering ensures messages are handled in the order they arrive, even across multiple server instances.

**Key Components:**

| Component | File | Purpose |
|-----------|------|---------|
| `LockStore` | [rasa/core/lock_store.py:40-193]() | Abstract base class defining lock store interface |
| `InMemoryLockStore` | [rasa/core/lock_store.py:280-301]() | Single-process lock store using dictionary |
| `RedisLockStore` | [rasa/core/lock_store.py:195-278]() | Distributed lock store using Redis persistence |
| `TicketLock` | [rasa/core/lock.py:37-140]() | Manages ticket queue for a conversation ID |
| `Ticket` | [rasa/core/lock.py:13-35]() | Individual ticket with number and expiration time |

**Sources:** [rasa/core/lock_store.py:40-193](), [rasa/core/lock.py:1-140]()

---

## Ticket-Based Locking Mechanism

### Ticket and TicketLock Classes

The locking mechanism uses two core classes:

```mermaid
classDiagram
    class Ticket {
        +int number
        +float expires
        +has_expired() bool
        +as_dict() Dict
        +dumps() Text
        +from_dict(data) Ticket
    }
    
    class TicketLock {
        +Text conversation_id
        +Deque~Ticket~ tickets
        +int last_issued
        +Optional~int~ now_serving
        +issue_ticket(lifetime) int
        +remove_expired_tickets()
        +is_locked(ticket_number) bool
        +is_someone_waiting() bool
        +remove_ticket_for(ticket_number)
        +from_dict(data) TicketLock
        +dumps() Text
    }
    
    TicketLock "1" *-- "many" Ticket : contains
```

**Ticket Properties:**
- `number`: Sequential ticket identifier (0, 1, 2, ...)
- `expires`: Unix timestamp when ticket expires

**TicketLock Properties:**
- `last_issued`: Number of the most recently issued ticket (starts at -1)
- `now_serving`: Number of the ticket currently being served (starts at 0)
- `tickets`: Deque of active tickets, ordered by issue time

**Sources:** [rasa/core/lock.py:13-140]()

### Ticket Lifecycle

```mermaid
sequenceDiagram
    participant C as Client
    participant LS as LockStore
    participant TL as TicketLock
    participant T as Ticket
    
    Note over C,T: Issue Ticket
    C->>LS: issue_ticket(conversation_id, lifetime)
    LS->>TL: get_or_create_lock(conversation_id)
    TL->>TL: remove_expired_tickets()
    TL->>T: create Ticket(number=last_issued+1, expires)
    T-->>TL: ticket
    TL->>TL: tickets.append(ticket)
    TL-->>LS: ticket.number
    LS->>LS: save_lock(lock)
    LS-->>C: ticket_number
    
    Note over C,T: Wait for Lock
    loop Until lock acquired or expired
        C->>LS: _acquire_lock(conversation_id, ticket_number)
        LS->>TL: get_lock(conversation_id)
        TL->>TL: is_locked(ticket_number)?
        alt ticket_number == now_serving
            TL-->>LS: False (not locked)
            LS-->>C: lock acquired
        else ticket_number != now_serving
            TL-->>LS: True (locked)
            C->>C: asyncio.sleep(wait_time)
        end
    end
    
    Note over C,T: Release Lock
    C->>LS: finish_serving(conversation_id, ticket_number)
    LS->>TL: remove_ticket_for(ticket_number)
    TL->>TL: tickets.remove(ticket)
    LS->>LS: save_lock(lock)
```

**Sources:** [rasa/core/lock_store.py:71-186](), [rasa/core/lock.py:62-140]()

### Expiration and Cleanup

Tickets have configurable lifetimes to prevent deadlocks when processes crash:

- Default lifetime: `DEFAULT_LOCK_LIFETIME` from [rasa/core/constants.py]()
- Can be overridden via `TICKET_LOCK_LIFETIME` environment variable
- Expired tickets are automatically removed before operations

**Expiration Logic:**
```python
# From rasa/core/lock.py:18-19
def has_expired(self) -> bool:
    return time.time() > self.expires
```

**Sources:** [rasa/core/lock.py:18-19, 79-85](), [rasa/core/lock_store.py:19-23](), [tests/core/test_lock_store.py:66-78]()

---

## LockStore Implementations

### Class Hierarchy

```mermaid
classDiagram
    class LockStore {
        <<abstract>>
        +create(obj) LockStore$
        +create_lock(conversation_id) TicketLock$
        +get_lock(conversation_id) Optional~TicketLock~*
        +delete_lock(conversation_id)*
        +save_lock(lock)*
        +issue_ticket(conversation_id, lock_lifetime) int
        +lock(conversation_id, lock_lifetime, wait_time) AsyncGenerator
        +update_lock(conversation_id)
        +finish_serving(conversation_id, ticket_number)
        +cleanup(conversation_id, ticket_number)
    }
    
    class InMemoryLockStore {
        +Dict~Text, TicketLock~ conversation_locks
        +get_lock(conversation_id) Optional~TicketLock~
        +delete_lock(conversation_id)
        +save_lock(lock)
    }
    
    class RedisLockStore {
        +StrictRedis red
        +Text key_prefix
        +get_lock(conversation_id) Optional~TicketLock~
        +delete_lock(conversation_id)
        +save_lock(lock)
        -_set_key_prefix(key_prefix)
    }
    
    LockStore <|-- InMemoryLockStore
    LockStore <|-- RedisLockStore
```

**Sources:** [rasa/core/lock_store.py:40-301]()

### InMemoryLockStore

The `InMemoryLockStore` stores locks in a Python dictionary within a single process.

**Implementation:**
```python
# rasa/core/lock_store.py:280-301
class InMemoryLockStore(LockStore):
    def __init__(self) -> None:
        self.conversation_locks: Dict[Text, TicketLock] = {}
    
    def get_lock(self, conversation_id: Text) -> Optional[TicketLock]:
        return self.conversation_locks.get(conversation_id)
    
    def delete_lock(self, conversation_id: Text) -> None:
        deleted_lock = self.conversation_locks.pop(conversation_id, None)
    
    def save_lock(self, lock: TicketLock) -> None:
        self.conversation_locks[lock.conversation_id] = lock
```

**Use Case:** Single-server deployments or local development

**Limitations:** 
- Locks only exist in memory (lost on restart)
- Cannot coordinate across multiple Rasa server instances
- Not suitable for production deployments with replicas

**Sources:** [rasa/core/lock_store.py:280-301](), [docs/docs/lock-stores.mdx:18-34]()

### RedisLockStore

The `RedisLockStore` persists locks to Redis, enabling distributed coordination across multiple Rasa servers.

**Implementation Details:**

| Aspect | Implementation |
|--------|---------------|
| Serialization | `TicketLock.dumps()` converts to JSON string |
| Storage Key | `{key_prefix}{conversation_id}` (default prefix: `"lock:"`) |
| Connection | Uses `redis.StrictRedis` client |
| Deserialization | `TicketLock.from_dict(json.loads())` |

**Redis Key Format:**
```python
# Default: "lock:{conversation_id}"
# With custom prefix "chatbot": "chatbot:lock:{conversation_id}"
```

**Configuration Parameters:**

```python
RedisLockStore(
    host="localhost",           # Redis server hostname
    port=6379,                  # Redis server port
    db=1,                       # Redis database number
    username=None,              # Optional username for auth
    password=None,              # Optional password for auth
    use_ssl=False,              # Enable SSL/TLS
    ssl_certfile=None,          # Path to SSL certificate
    ssl_keyfile=None,           # Path to SSL key
    ssl_ca_certs=None,          # Path to CA certs
    key_prefix=None,            # Alphanumeric prefix for keys
    socket_timeout=10.0         # Connection timeout in seconds
)
```

**Key Prefix Validation:**
- Must be alphanumeric (checked by `str.isalnum()`)
- Invalid prefixes are rejected with warning
- Default: `DEFAULT_REDIS_LOCK_STORE_KEY_PREFIX = "lock:"`

**Sources:** [rasa/core/lock_store.py:195-278](), [rasa/core/lock_store.py:26](), [tests/core/test_lock_store.py:348-386]()

---

## Configuration

### Endpoint Configuration

Lock stores are configured in `endpoints.yml`:

**InMemoryLockStore (default):**
```yaml
# No configuration needed, used by default
```

**RedisLockStore:**
```yaml
lock_store:
  type: redis
  url: localhost
  port: 6379
  db: 1
  username: myuser        # optional
  password: mypassword    # optional
  key_prefix: chatbot     # optional, must be alphanumeric
  use_ssl: true           # optional
  ssl_keyfile: keyfile.key
  ssl_certfile: certfile.crt
  ssl_ca_certs: ca-bundle.ca
  socket_timeout: 10      # optional, seconds
```

**Custom Lock Store:**
```yaml
lock_store:
  type: path.to.your.module.CustomLockStore
  # ... custom parameters
```

**Sources:** [docs/docs/lock-stores.mdx:123-174](), [data/test_endpoints/example_endpoints.yml:24-36]()

### Factory Pattern

The `LockStore.create()` static method instantiates the appropriate lock store:

```mermaid
flowchart TD
    A["LockStore.create(obj)"] --> B{obj type?}
    B -->|LockStore instance| C[Return obj]
    B -->|EndpointConfig or None| D["_create_from_endpoint_config(obj)"]
    D --> E{endpoint_config.type?}
    E -->|None or 'in_memory'| F[InMemoryLockStore]
    E -->|'redis'| G["RedisLockStore(host=url, **kwargs)"]
    E -->|custom module path| H["_load_from_module_name_in_endpoint_config()"]
    H --> I[Import and instantiate custom class]
    F --> J[Return lock_store]
    G --> J
    I --> J
```

**Sources:** [rasa/core/lock_store.py:43-52, 304-341]()

### Runtime Usage

Lock stores are initialized when creating an `Agent`:

```python
# Agent initialization uses endpoints.yml configuration
# rasa/core/agent.py
lock_store = LockStore.create(lock_store_endpoint)
```

**Sources:** [rasa/core/lock_store.py:43-52]()

---

## Lock Acquisition Flow

### Context Manager Pattern

The `LockStore.lock()` method provides an async context manager for acquiring locks:

```python
# Usage pattern from message processing
async with lock_store.lock(
    conversation_id=sender_id,
    lock_lifetime=LOCK_LIFETIME,
    wait_time_in_seconds=1.0
) as lock:
    # Process message while holding lock
    await process_message(message)
# Lock automatically released on exit
```

**Implementation:**
```python
# rasa/core/lock_store.py:89-108
@asynccontextmanager
async def lock(
    self,
    conversation_id: Text,
    lock_lifetime: float = LOCK_LIFETIME,
    wait_time_in_seconds: float = 1,
) -> AsyncGenerator[TicketLock, None]:
    ticket = self.issue_ticket(conversation_id, lock_lifetime)
    try:
        yield await self._acquire_lock(
            conversation_id, ticket, wait_time_in_seconds
        )
    finally:
        self.cleanup(conversation_id, ticket)
```

**Sources:** [rasa/core/lock_store.py:89-108]()

### Lock Acquisition Algorithm

```mermaid
flowchart TD
    A["lock_store.lock(conversation_id)"] --> B["issue_ticket(conversation_id, lifetime)"]
    B --> C["get_or_create_lock(conversation_id)"]
    C --> D["lock.issue_ticket(lifetime)"]
    D --> E["Create Ticket(number, expires)"]
    E --> F["tickets.append(ticket)"]
    F --> G["save_lock(lock)"]
    G --> H["Return ticket_number"]
    
    H --> I["_acquire_lock(conversation_id, ticket, wait_time)"]
    I --> J["Loop: while True"]
    J --> K["get_lock(conversation_id)"]
    K --> L{Lock exists?}
    L -->|No| M["Raise LockError (expired)"]
    L -->|Yes| N["lock.is_locked(ticket)?"]
    N -->|No| O["Return lock (acquired!)"]
    N -->|Yes| P["Calculate items_before_this"]
    P --> Q["Log debug: waiting for N items"]
    Q --> R["asyncio.sleep(wait_time)"]
    R --> S["update_lock(conversation_id)"]
    S --> J
    
    O --> T["Process message"]
    T --> U["finally: cleanup(conversation_id, ticket)"]
    U --> V["finish_serving(conversation_id, ticket)"]
    V --> W["lock.remove_ticket_for(ticket)"]
    W --> X{Someone waiting?}
    X -->|No| Y["delete_lock(conversation_id)"]
    X -->|Yes| Z["save_lock(lock)"]
```

**Sources:** [rasa/core/lock_store.py:110-186]()

### Error Handling

**LockError Exception:**

A `LockError` is raised when a lock cannot be acquired, typically when the lock expires before the ticket is served:

```python
# rasa/core/lock_store.py:140-142
raise LockError(
    f"Could not acquire lock for conversation_id '{conversation_id}'."
)
```

This occurs when:
- Lock expires while waiting (ticket lifetime too short)
- Lock deleted due to all tickets expiring
- Redis connection issues (wrapped as `LockError`)

**Sources:** [rasa/core/lock_store.py:30-37, 140-142](), [tests/core/test_lock_store.py:253-283]()

---

## Integration with Message Processing

### Message Handling Flow

Lock stores integrate with the `Agent` class to serialize message processing:

```mermaid
sequenceDiagram
    participant Client
    participant Server as Sanic Server
    participant Agent
    participant LockStore
    participant Processor as MessageProcessor
    participant TrackerStore
    
    Client->>Server: POST /webhooks/rest/webhook
    Server->>Agent: handle_message(sender_id, text)
    
    Note over Agent,LockStore: Acquire Lock
    Agent->>LockStore: issue_ticket(sender_id, lifetime)
    LockStore-->>Agent: ticket_number
    
    loop Wait for turn
        Agent->>LockStore: _acquire_lock(sender_id, ticket)
        LockStore->>LockStore: Check if now_serving == ticket
        alt Lock acquired
            LockStore-->>Agent: lock
        else Still waiting
            LockStore->>LockStore: sleep(wait_time)
            LockStore->>LockStore: update_lock (remove expired)
        end
    end
    
    Note over Agent,TrackerStore: Process with Lock Held
    Agent->>TrackerStore: retrieve(sender_id)
    TrackerStore-->>Agent: tracker
    Agent->>Processor: handle_message(tracker, message)
    Processor-->>Agent: bot_messages
    Agent->>TrackerStore: save(tracker)
    
    Note over Agent,LockStore: Release Lock
    Agent->>LockStore: cleanup(sender_id, ticket)
    LockStore->>LockStore: finish_serving(sender_id, ticket)
    LockStore->>LockStore: delete_lock if no one waiting
    
    Agent-->>Server: responses
    Server-->>Client: JSON response
```

**Sources:** [rasa/core/lock_store.py:89-186]()

### Concurrency Guarantees

The lock store provides the following guarantees:

| Guarantee | Implementation |
|-----------|---------------|
| **FIFO Ordering** | Tickets are numbered sequentially; lower numbers served first |
| **Mutual Exclusion** | Only the ticket matching `now_serving` can proceed |
| **Progress** | Expired tickets are removed; serving advances to next ticket |
| **Distributed Coordination** | `RedisLockStore` uses atomic Redis operations for consistency |
| **Deadlock Prevention** | Ticket expiration ensures locks don't persist forever |

**Ticket Number Progression:**
```
Initial state:    last_issued = -1, now_serving = 0
After ticket 0:   last_issued = 0,  now_serving = 0  (serving)
After ticket 1:   last_issued = 1,  now_serving = 0  (waiting)
After 0 finishes: last_issued = 1,  now_serving = 1  (serving)
```

**Sources:** [rasa/core/lock.py:37-140](), [tests/core/test_lock_store.py:179-247]()

### Debug Logging

The lock store logs detailed information about lock acquisition:

```python
# When issuing ticket
logger.debug(f"Issuing ticket for conversation '{conversation_id}'.")

# When acquiring lock
logger.debug(f"Acquiring lock for conversation '{conversation_id}'.")

# When waiting
logger.debug(
    f"Failed to acquire lock for conversation ID '{conversation_id}' "
    f"because {items_before_this} other item(s) for this "
    f"conversation ID have to be finished processing first. "
    f"Retrying in {wait_time_in_seconds} seconds ..."
)

# When acquired
logger.debug(f"Acquired lock for conversation '{conversation_id}'.")

# When deleting
logger.debug(f"Deleted lock for conversation '{conversation_id}'.")
```

**Sources:** [rasa/core/lock_store.py:79, 113, 124, 129-134, 190](), [tests/core/test_lock_store.py:298-331]()

---

## Testing and Validation

### Test Coverage

Key test scenarios from the test suite:

| Test | File | Purpose |
|------|------|---------|
| `test_issue_ticket` | [tests/core/test_lock_store.py:46-64]() | Verify ticket issuing increments numbers |
| `test_remove_expired_tickets` | [tests/core/test_lock_store.py:66-78]() | Check expiration cleanup |
| `test_serve_ticket` | [tests/core/test_lock_store.py:105-137]() | Validate FIFO serving order |
| `test_lock_expiration` | [tests/core/test_lock_store.py:141-159]() | Test ticket lifetime behavior |
| `test_message_order` | [tests/core/test_lock_store.py:179-247]() | Ensure message processing order |
| `test_lock_error` | [tests/core/test_lock_store.py:253-283]() | Verify timeout raises `LockError` |
| `test_multiple_conversation_ids` | [tests/core/test_lock_store.py:161-173]() | Confirm independent conversation locks |

**Sources:** [tests/core/test_lock_store.py:1-404](), [tests/integration_tests/core/test_lock_store.py:1-195]()

### FakeRedisLockStore for Testing

Tests use a mock Redis implementation to avoid external dependencies:

```python
# tests/core/test_lock_store.py:30-44
class FakeRedisLockStore(RedisLockStore):
    def __init__(self):
        import fakeredis
        self.red = fakeredis.FakeStrictRedis()
        self.key_prefix = DEFAULT_REDIS_LOCK_STORE_KEY_PREFIX
```

**Sources:** [tests/core/test_lock_store.py:30-44]()

---

## Performance Considerations

### Lock Lifetime Tuning

The lock lifetime must balance two concerns:

1. **Too short:** Risks `LockError` if message processing exceeds lifetime
2. **Too long:** Delays recovery when processes crash without cleanup

**Configuration:**
```python
# Environment variable override
TICKET_LOCK_LIFETIME=30  # seconds

# Or in code:
async with lock_store.lock(
    conversation_id,
    lock_lifetime=30.0  # seconds
):
    ...
```

**Default Value:**
```python
# rasa/core/lock_store.py:19-23
def _get_lock_lifetime() -> int:
    return int(os.environ.get("TICKET_LOCK_LIFETIME", 0)) or DEFAULT_LOCK_LIFETIME
```

**Sources:** [rasa/core/lock_store.py:19-23](), [rasa/core/constants.py](), [tests/core/test_lock_store.py:285-296]()

### Wait Time Configuration

The `wait_time_in_seconds` parameter controls polling frequency:

- **Lower values:** More responsive, higher CPU usage
- **Higher values:** Lower CPU usage, slower to detect lock availability

Default: `1.0` second between attempts

**Sources:** [rasa/core/lock_store.py:89-143]()

---

## Common Patterns and Best Practices

### Production Deployment

**Recommended Configuration:**

| Environment | Lock Store | Rationale |
|-------------|-----------|-----------|
| Single Server | `InMemoryLockStore` | Simplest, no external dependencies |
| Multiple Replicas | `RedisLockStore` | Required for cross-server coordination |
| Local Development | `InMemoryLockStore` | Faster, easier setup |

**Important:** Do not use the same Redis instance for both lock store and tracker store. If Redis becomes unavailable, the lock store has no fallback mechanism (unlike tracker stores which fall back to `InMemoryTrackerStore`).

**Sources:** [docs/docs/tracker-stores.mdx:410-415]()

### Custom Lock Store Implementation

To implement a custom lock store:

1. **Extend `LockStore` base class:**
```python
from rasa.core.lock_store import LockStore
from rasa.core.lock import TicketLock

class CustomLockStore(LockStore):
    def get_lock(self, conversation_id: Text) -> Optional[TicketLock]:
        # Fetch from your storage
        pass
    
    def save_lock(self, lock: TicketLock) -> None:
        # Persist to your storage
        pass
    
    def delete_lock(self, conversation_id: Text) -> None:
        # Remove from your storage
        pass
```

2. **Configure in `endpoints.yml`:**
```yaml
lock_store:
  type: path.to.your.module.CustomLockStore
  # Your custom parameters
```

**Required Methods:**
- `get_lock(conversation_id)` → `Optional[TicketLock]`
- `save_lock(lock)` → `None`
- `delete_lock(conversation_id)` → `None`

**Sources:** [docs/docs/lock-stores.mdx:175-200](), [rasa/core/lock_store.py:326-341]()

---

## Architecture Summary

```mermaid
graph TB
    subgraph "Runtime Layer"
        Server["Sanic Server<br/>(rasa/server.py)"]
        Agent["Agent<br/>(rasa/core/agent.py)"]
        MP["MessageProcessor<br/>(rasa/core/processor.py)"]
    end
    
    subgraph "Lock Store Layer"
        LS["LockStore<br/>(abstract base)"]
        IMLS["InMemoryLockStore<br/>(Dict storage)"]
        RLS["RedisLockStore<br/>(Redis persistence)"]
    end
    
    subgraph "Locking Mechanism"
        TL["TicketLock<br/>(conversation_id, tickets)"]
        T["Ticket<br/>(number, expires)"]
    end
    
    subgraph "External Systems"
        Redis["Redis Server<br/>(distributed coordination)"]
    end
    
    Server -->|"handle_message(sender_id)"| Agent
    Agent -->|"lock(conversation_id)"| LS
    LS -.->|"creates/manages"| TL
    TL -->|"contains"| T
    
    LS <|--|IMLS
    LS <|--|RLS
    IMLS -->|"stores in"| Memory["conversation_locks: Dict"]
    RLS -->|"serializes to"| Redis
    
    Agent -->|"within lock context"| MP
    MP -.->|"retrieves/saves"| TS["TrackerStore<br/>(separate system)"]
    
    style LS fill:#e1f5ff
    style TL fill:#c8e6c9
    style Redis fill:#fff3e0
```

**Key Relationships:**

1. `Agent` uses `LockStore` to serialize message processing per conversation
2. `LockStore` manages `TicketLock` instances via ticket numbers
3. `TicketLock` maintains a queue of `Ticket` objects
4. `InMemoryLockStore` stores locks in process memory
5. `RedisLockStore` persists locks to Redis for distributed coordination
6. Lock acquisition is separate from tracker state management

**Sources:** [rasa/core/lock_store.py:1-341](), [rasa/core/lock.py:1-140]()

---

# Page: Deployment and Runtime

# Deployment and Runtime

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/static/spec/rasa.yml](docs/static/spec/rasa.yml)
- [rasa/cli/data.py](rasa/cli/data.py)
- [rasa/cli/interactive.py](rasa/cli/interactive.py)
- [rasa/cli/run.py](rasa/cli/run.py)
- [rasa/cli/scaffold.py](rasa/cli/scaffold.py)
- [rasa/cli/shell.py](rasa/cli/shell.py)
- [rasa/cli/train.py](rasa/cli/train.py)
- [rasa/cli/utils.py](rasa/cli/utils.py)
- [rasa/core/agent.py](rasa/core/agent.py)
- [rasa/core/processor.py](rasa/core/processor.py)
- [rasa/core/run.py](rasa/core/run.py)
- [rasa/core/test.py](rasa/core/test.py)
- [rasa/core/train.py](rasa/core/train.py)
- [rasa/core/training/interactive.py](rasa/core/training/interactive.py)
- [rasa/core/training/story_conflict.py](rasa/core/training/story_conflict.py)
- [rasa/core/training/training.py](rasa/core/training/training.py)
- [rasa/model.py](rasa/model.py)
- [rasa/server.py](rasa/server.py)
- [rasa/shared/core/trackers.py](rasa/shared/core/trackers.py)
- [tests/cli/test_utils.py](tests/cli/test_utils.py)
- [tests/conftest.py](tests/conftest.py)
- [tests/core/conftest.py](tests/core/conftest.py)
- [tests/core/test_agent.py](tests/core/test_agent.py)
- [tests/core/test_evaluation.py](tests/core/test_evaluation.py)
- [tests/core/test_examples.py](tests/core/test_examples.py)
- [tests/core/test_processor.py](tests/core/test_processor.py)
- [tests/core/test_restore.py](tests/core/test_restore.py)
- [tests/core/test_test.py](tests/core/test_test.py)
- [tests/core/training/test_interactive.py](tests/core/training/test_interactive.py)
- [tests/core/training/test_story_conflict.py](tests/core/training/test_story_conflict.py)
- [tests/shared/core/test_constants.py](tests/shared/core/test_constants.py)
- [tests/shared/core/test_trackers.py](tests/shared/core/test_trackers.py)
- [tests/test_model.py](tests/test_model.py)
- [tests/test_server.py](tests/test_server.py)

</details>



This document covers how Rasa models are deployed and executed in production environments. It explains model loading strategies, server architecture, runtime message processing, and deployment configurations.

**Scope**: This page focuses on production deployment and runtime execution. For information about training models, see [Training and Evaluation](#5). For details on state persistence, see [State Management and Persistence](#6). For input channel integrations, see [Input Channels](#7.2).

---

## Model Loading Strategies

Rasa supports three strategies for loading trained models at runtime: local file system, remote storage, and model server polling.

### Local Model Loading

The simplest deployment loads models directly from the local file system. The `get_local_model()` and `get_latest_model()` functions in [rasa/model.py:19-74]() handle model discovery.

```mermaid
graph TD
    CLI["rasa run<br/>CLI Command"] --> LoadAgent["load_agent()<br/>rasa/core/agent.py:195"]
    LoadAgent --> CheckPath{"Model Path<br/>Type?"}
    CheckPath -->|File| DirectLoad["Load model.tar.gz"]
    CheckPath -->|Directory| GetLatest["get_latest_model()<br/>Find newest .tar.gz"]
    GetLatest --> DirectLoad
    DirectLoad --> UnpackModel["MessageProcessor._load_model()<br/>Unpack and initialize"]
    UnpackModel --> GraphRunner["GraphRunner<br/>Execute predictions"]
```

**Model Discovery Logic**:
- If `model_path` is a `.tar.gz` file, load it directly
- If `model_path` is a directory, `get_latest_model()` finds the most recently modified `.tar.gz` file
- Uses `os.path.getmtime()` to determine recency [rasa/model.py:68-73]()

**Sources**: [rasa/model.py:19-74](), [rasa/core/agent.py:195-269](), [rasa/core/processor.py:123-151]()

---

### Remote Storage Loading

Models can be stored in cloud storage (S3, GCS, Azure Blob) and downloaded at startup. The `remote_storage` parameter specifies the storage URL.

| Storage Type | URL Format | Implementation |
|--------------|-----------|----------------|
| S3 | `s3://bucket-name/path/` | Uses boto3 |
| GCS | `gs://bucket-name/path/` | Uses google-cloud-storage |
| Azure | `azure://container/path/` | Uses azure-storage-blob |

The `load_agent()` function handles remote model retrieval [rasa/core/agent.py:245-251]():

```python
if remote_storage is not None:
    agent.load_model_from_remote_storage(model_path)
```

**Sources**: [rasa/core/agent.py:195-269](), [rasa/nlu/persistor.py]()

---

### Model Server Polling

For dynamic model updates, Rasa can poll a model server endpoint periodically. This enables zero-downtime model updates.

```mermaid
sequenceDiagram
    participant Agent
    participant Scheduler as "APScheduler<br/>rasa/core/jobs.py"
    participant ModelServer as "Model Server<br/>HTTP Endpoint"
    participant Processor as "MessageProcessor"

    Agent->>ModelServer: GET /model<br/>Headers: If-None-Match: {fingerprint}
    ModelServer-->>Agent: 200 OK<br/>ETag: new_fingerprint<br/>Body: model.tar.gz
    
    Agent->>Agent: _load_and_set_updated_model()
    Agent->>Processor: Load new model into memory
    
    Note over Scheduler: Schedule recurring pulls
    Scheduler->>Agent: Every N seconds
    Agent->>ModelServer: GET /model<br/>If-None-Match: {current_fingerprint}
    alt No new model
        ModelServer-->>Agent: 304 Not Modified
    else New model available
        ModelServer-->>Agent: 200 OK + new model
        Agent->>Processor: Hot-reload model
    end
```

**Configuration** [rasa/core/agent.py:39-56]():
- `wait_time_between_pulls`: Polling interval in seconds (default: 100)
- Uses HTTP `ETag` header as model fingerprint for efficient caching
- Job scheduled via `_schedule_model_pulling()` using APScheduler

**Model Server Response Headers**:
- `ETag`: Model fingerprint/version identifier
- `filename`: Name of the model file (default: `model.tar.gz`)

**Sources**: [rasa/core/agent.py:39-193](), [rasa/core/jobs.py]()

---

## Server Architecture

Rasa uses the Sanic asynchronous web framework to serve HTTP endpoints. The `create_app()` function [rasa/server.py:640-713]() initializes the application.

### Core Components

```mermaid
graph TB
    subgraph "Sanic Application"
        App["Sanic('rasa_server')<br/>rasa/server.py:651"]
        CORS["CORS Configuration<br/>configure_cors()"]
        JWT["JWT Authentication<br/>sanic-jwt Initialize"]
        Routes["API Routes<br/>@app.get/post/put"]
    end
    
    subgraph "Application Context (app.ctx)"
        Agent["Agent<br/>Model orchestration"]
        TrainingProc["active_training_processes<br/>Multiprocessing.Value"]
    end
    
    subgraph "Endpoints"
        Status["/status<br/>Model info"]
        Parse["/model/parse<br/>NLU parsing"]
        Webhooks["/webhooks/{channel}<br/>Input channels"]
        Tracker["/conversations/{id}/tracker<br/>State retrieval"]
        Messages["/conversations/{id}/messages<br/>Message injection"]
        Execute["/conversations/{id}/execute<br/>Action execution"]
    end
    
    App --> Agent
    App --> CORS
    App --> JWT
    App --> Routes
    Routes --> Status
    Routes --> Parse
    Routes --> Webhooks
    Routes --> Tracker
    Routes --> Messages
    Routes --> Execute
```

**Sources**: [rasa/server.py:640-713](), [rasa/core/run.py:99-184]()

---

### Authentication and Authorization

Rasa supports two authentication methods configured via `create_app()` parameters [rasa/server.py:640-678]():

**Token-based Authentication**:
```python
# Query parameter authentication
GET /status?token=<auth_token>
```

**JWT Authentication**:
- Configured with `jwt_secret` and `jwt_method` parameters
- Supports symmetric (HS256) and asymmetric (RS256) algorithms
- Uses `sanic-jwt` library [rasa/server.py:656-677]()

**Authorization Decorator** [rasa/server.py:193-276]():

The `@requires_auth()` decorator wraps endpoints with authentication logic:
- Checks query parameter `token` first
- Falls back to JWT validation if configured
- Supports role-based access control (admin/user roles)
- Admin role: full access
- User role: limited to own conversation

```python
@app.get("/conversations/<conversation_id>/tracker")
@requires_auth(app, auth_token)
@ensure_loaded_agent(app)
async def retrieve_tracker(request, conversation_id):
    # Endpoint implementation
```

**Sources**: [rasa/server.py:193-276](), [rasa/server.py:640-678]()

---

### Key API Endpoints

| Endpoint | Method | Purpose | Key Function |
|----------|--------|---------|--------------|
| `/` | GET | Health check | `hello()` [rasa/server.py:523-526]() |
| `/version` | GET | Rasa version info | `version()` [rasa/server.py:692-700]() |
| `/status` | GET | Model file and ID | `status()` [rasa/server.py:702-713]() |
| `/model/parse` | POST | Parse user message | Parse message via NLU |
| `/model/train` | POST | Train new model | Async training with callback |
| `/model/test/stories` | POST | Evaluate stories | Story-based testing |
| `/model/test/intents` | POST | Evaluate NLU | NLU cross-validation |
| `/conversations/{id}/tracker` | GET | Get tracker state | `retrieve_tracker()` [rasa/server.py:715-741]() |
| `/conversations/{id}/tracker/events` | POST | Append events | `append_events()` [rasa/server.py:742-777]() |
| `/conversations/{id}/messages` | POST | Add message | `add_message()` [rasa/server.py:994-1044]() |
| `/conversations/{id}/predict` | POST | Predict next action | `predict()` [rasa/server.py:974-993]() |
| `/conversations/{id}/execute` | POST | Execute action | `execute_action()` [rasa/server.py:855-915]() |

**Async Request Processing**:

The `@async_if_callback_url` decorator [rasa/server.py:529-588]() enables asynchronous processing for long-running requests like training:

```python
# Client provides callback_url
POST /model/train?callback_url=https://example.com/webhook

# Server responds immediately
204 No Content

# Result posted to callback URL when complete
POST https://example.com/webhook
Body: {training results or error}
```

**Sources**: [rasa/server.py:523-1044](), [rasa/server.py:529-619]()

---

## Runtime Message Processing

When a user message arrives, it flows through multiple components for processing and response generation.

### Message Processing Flow

```mermaid
sequenceDiagram
    participant Channel as "Input Channel"
    participant Server as "/webhooks/{channel}<br/>rasa/server.py"
    participant LockStore as "LockStore<br/>Concurrency control"
    participant Agent as "Agent<br/>rasa/core/agent.py"
    participant Processor as "MessageProcessor<br/>rasa/core/processor.py"
    participant NLU as "NLU Pipeline"
    participant Policies as "Policy Ensemble"
    participant Action as "Action Execution"
    participant TrackerStore as "TrackerStore"
    
    Channel->>Server: POST /webhooks/rest/webhook<br/>{sender, message}
    Server->>Agent: handle_message()
    
    Agent->>LockStore: lock(sender_id)
    Note over LockStore: Acquire ticket-based lock
    LockStore-->>Agent: Lock acquired
    
    Agent->>Processor: handle_message(UserMessage)
    
    Processor->>TrackerStore: get_or_create_tracker(sender_id)
    TrackerStore-->>Processor: DialogueStateTracker
    
    Processor->>Processor: _update_tracker_session()<br/>Check session expiry
    
    Processor->>NLU: parse_message(text)
    NLU-->>Processor: {intent, entities, confidence}
    
    Processor->>Processor: log_message()<br/>Update tracker with UserUttered
    
    Processor->>Processor: run_action_extract_slots()
    
    loop Prediction Loop
        Processor->>Policies: predict_next_action(tracker)
        Policies-->>Processor: action_name, confidence, policy
        
        Processor->>Action: execute(action_name)
        Action-->>Processor: events (BotUttered, SlotSet, etc.)
        
        Processor->>Processor: Update tracker with events
        
        break if action == "action_listen"
            Note over Processor: Exit loop, wait for next user input
        end
    end
    
    Processor->>TrackerStore: save(tracker)
    
    Agent->>LockStore: Release lock
    
    Processor-->>Channel: Bot responses
    Channel-->>Channel: Send to user
```

**Sources**: [rasa/core/processor.py:152-178](), [rasa/core/agent.py:366-398](), [rasa/server.py]()

---

### MessageProcessor Initialization

The `MessageProcessor` class [rasa/core/processor.py:84-122]() is the core runtime component:

```python
class MessageProcessor:
    def __init__(
        self,
        model_path: Union[Text, Path],
        tracker_store: TrackerStore,
        lock_store: LockStore,
        generator: NaturalLanguageGenerator,
        action_endpoint: Optional[EndpointConfig] = None,
        max_number_of_predictions: int = MAX_NUMBER_OF_PREDICTIONS,
        on_circuit_break: Optional[LambdaType] = None,
        http_interpreter: Optional[RasaNLUHttpInterpreter] = None,
    ) -> None:
        self.nlg = generator
        self.tracker_store = tracker_store
        self.lock_store = lock_store
        self.max_number_of_predictions = max_number_of_predictions
        self.action_endpoint = action_endpoint
        
        # Load model and extract metadata
        self.model_filename, self.model_metadata, self.graph_runner = \
            self._load_model(model_path)
        
        self.domain = self.model_metadata.domain
        self.http_interpreter = http_interpreter
```

**Key Responsibilities**:
- Parse user messages via NLU pipeline
- Manage dialogue state via `DialogueStateTracker`
- Predict next actions using policy ensemble
- Execute actions and process resulting events
- Handle session management and expiry
- Coordinate with external action server

**Sources**: [rasa/core/processor.py:84-122](), [rasa/core/processor.py:123-151]()

---

### Session Management

Sessions automatically expire after a configured timeout. The `_update_tracker_session()` method [rasa/core/processor.py:285-324]() handles session lifecycle:

```mermaid
graph TD
    UpdateSession["_update_tracker_session()"] --> CheckEvents{"tracker.applied_events()<br/>empty?"}
    CheckEvents -->|Yes| StartSession["Start new session"]
    CheckEvents -->|No| CheckExpiry{"Session expired?<br/>_has_session_expired()"}
    
    CheckExpiry -->|Yes| StartSession
    CheckExpiry -->|No| Continue["Continue existing session"]
    
    StartSession --> SetMetadata["Set SESSION_START_METADATA_SLOT<br/>if metadata provided"]
    SetMetadata --> RunAction["Run ActionSessionStart"]
    RunAction --> EmitEvents["Emit:<br/>- ActionExecuted(action_session_start)<br/>- SessionStarted()<br/>- ActionExecuted(action_listen)"]
```

**Session Configuration** (from `domain.yml`):
```yaml
session_config:
  session_expiration_time: 60  # minutes
  carry_over_slots_to_new_session: true
```

**Sources**: [rasa/core/processor.py:285-324](), [rasa/shared/core/domain.py]()

---

### Action Prediction Loop

The `_run_prediction_loop()` method [rasa/core/processor.py]() iteratively predicts and executes actions until `action_listen` is reached:

```python
async def _run_prediction_loop(
    self, output_channel: OutputChannel, tracker: DialogueStateTracker
) -> None:
    should_predict_another_action = True
    num_predicted_actions = 0
    
    while should_predict_another_action and self._should_handle_message(tracker):
        # Predict next action
        action, prediction = self.predict_next_with_tracker_if_should(tracker)
        
        # Execute action
        await self._run_action(
            action, tracker, output_channel, self.nlg, prediction
        )
        
        # Check if we should continue
        should_predict_another_action = self.should_predict_another_action(
            tracker.latest_action_name
        )
        
        num_predicted_actions += 1
        if num_predicted_actions > self.max_number_of_predictions:
            raise ActionLimitReached("Too many actions predicted")
```

**Circuit Breaker**: The `max_number_of_predictions` parameter (default: 10) prevents infinite loops [rasa/core/processor.py:81-82]().

**Sources**: [rasa/core/processor.py](), [rasa/exceptions.py]()

---

## Deployment Configurations

### Single-Server Deployment

The simplest deployment runs a single Rasa server instance with in-memory state.

**Starting the Server** [rasa/cli/run.py]():
```bash
# Using CLI
rasa run --model models/ --enable-api --port 5005

# With authentication
rasa run --model models/ --auth-token mytoken

# With JWT
rasa run --model models/ --jwt-secret mysecret --jwt-method HS256
```

**Programmatic Startup** [rasa/core/run.py:187-256]():
```python
from rasa.core.run import serve_application

serve_application(
    model_path="models/",
    enable_api=True,
    port=5005,
    auth_token="mytoken",
    cors="*"
)
```

**Default Configuration**:
- Host: `0.0.0.0` (all interfaces)
- Port: `5005`
- Tracker Store: `InMemoryTrackerStore`
- Lock Store: `InMemoryLockStore`
- Event Broker: None
- NLG: `TemplatedNaturalLanguageGenerator`

**Sources**: [rasa/cli/run.py](), [rasa/core/run.py:187-256](), [rasa/core/constants.py]()

---

### Multi-Server Deployment with Redis

For production scalability, multiple Rasa servers can share state via Redis.

```mermaid
graph TB
    subgraph "Load Balancer"
        LB[Nginx / HAProxy]
    end
    
    subgraph "Rasa Servers"
        Server1["Rasa Server 1<br/>Port 5005"]
        Server2["Rasa Server 2<br/>Port 5006"]
        Server3["Rasa Server 3<br/>Port 5007"]
    end
    
    subgraph "Shared State"
        Redis[("Redis<br/>RedisTrackerStore<br/>RedisLockStore")]
        Postgres[("PostgreSQL<br/>SQLTrackerStore<br/>(Alternative)")]
    end
    
    subgraph "External Services"
        ActionServer["Custom Action Server<br/>Port 5055"]
        Kafka["Kafka Event Broker<br/>(Optional)"]
    end
    
    LB --> Server1
    LB --> Server2
    LB --> Server3
    
    Server1 --> Redis
    Server2 --> Redis
    Server3 --> Redis
    
    Server1 -.-> Postgres
    Server2 -.-> Postgres
    Server3 -.-> Postgres
    
    Server1 --> ActionServer
    Server2 --> ActionServer
    Server3 --> ActionServer
    
    Redis --> Kafka
    Postgres --> Kafka
```

**endpoints.yml Configuration**:
```yaml
tracker_store:
  type: redis
  url: redis.example.com
  port: 6379
  db: 0
  password: ${REDIS_PASSWORD}
  record_exp: 30000  # Expiration in seconds

lock_store:
  type: redis
  url: redis.example.com
  port: 6379
  db: 1
  password: ${REDIS_PASSWORD}

action_endpoint:
  url: http://action-server:5055/webhook

event_broker:
  type: kafka
  url: kafka.example.com
  topic: rasa_events
```

**Starting with Endpoints**:
```bash
rasa run --model models/ --endpoints endpoints.yml --enable-api
```

**Sources**: [rasa/core/tracker_store.py](), [rasa/core/lock_store.py](), [rasa/core/brokers/]()

---

### Tracker Store Options

Rasa supports multiple backend stores for conversation state:

| Store Type | Class | Use Case | Configuration |
|------------|-------|----------|---------------|
| In-Memory | `InMemoryTrackerStore` | Development, testing | Default, no config needed |
| Redis | `RedisTrackerStore` | Production, multi-server | Requires Redis connection |
| SQL | `SQLTrackerStore` | Production, relational DB | PostgreSQL, SQLite, Oracle, MySQL |
| MongoDB | `MongoTrackerStore` | Production, document store | Requires MongoDB connection |
| DynamoDB | `DynamoTrackerStore` | AWS deployments | Requires AWS credentials |
| Custom | Subclass `TrackerStore` | Special requirements | Implement abstract methods |

**Failsafe Pattern** [rasa/core/tracker_store.py]():

The `FailSafeTrackerStore` wraps any tracker store with in-memory fallback:
```python
FailSafeTrackerStore(
    primary_store=SQLTrackerStore(...),
    on_error_callback=lambda error: logger.error(error)
)
```

If the primary store fails, conversation state is maintained in memory temporarily.

**Sources**: [rasa/core/tracker_store.py](), [rasa/core/lock_store.py]()

---

### Environment Configuration

Runtime behavior can be configured via environment variables:

| Variable | Default | Purpose |
|----------|---------|---------|
| `MAX_NUMBER_OF_PREDICTIONS` | 10 | Circuit breaker for action loops [rasa/core/processor.py:81]() |
| `ENV_SANIC_BACKLOG` | 100 | Sanic server backlog size [rasa/constants.py]() |
| `SANIC_WORKERS` | 1 | Number of worker processes |

**Example Production Setup**:
```bash
export MAX_NUMBER_OF_PREDICTIONS=20
export SANIC_WORKERS=4

rasa run \
    --model models/ \
    --endpoints endpoints.yml \
    --credentials credentials.yml \
    --enable-api \
    --port 5005 \
    --auth-token ${AUTH_TOKEN} \
    --cors "*"
```

**Sources**: [rasa/core/processor.py:81-82](), [rasa/constants.py](), [rasa/core/run.py]()

---

### Docker Deployment

**Dockerfile Example**:
```dockerfile
FROM rasa/rasa:3.x-full

# Copy model
COPY models /app/models

# Copy configuration
COPY endpoints.yml /app/
COPY credentials.yml /app/

# Expose port
EXPOSE 5005

# Run server
CMD ["run", \
     "--model", "/app/models", \
     "--endpoints", "/app/endpoints.yml", \
     "--credentials", "/app/credentials.yml", \
     "--enable-api", \
     "--port", "5005"]
```

**Docker Compose with Redis**:
```yaml
version: '3.8'

services:
  rasa:
    image: rasa/rasa:3.x-full
    ports:
      - "5005:5005"
    volumes:
      - ./models:/app/models
      - ./endpoints.yml:/app/endpoints.yml
    command: >
      run
      --model /app/models
      --endpoints /app/endpoints.yml
      --enable-api
    depends_on:
      - redis
      - action-server
    environment:
      - MAX_NUMBER_OF_PREDICTIONS=15

  redis:
    image: redis:7-alpine
    ports:
      - "6379:6379"

  action-server:
    build: ./actions
    ports:
      - "5055:5055"
```

**Sources**: Dockerfile patterns from Rasa documentation

---

## Server Configuration

### Application Initialization

The `configure_app()` function [rasa/core/run.py:99-184]() creates and configures the Sanic application:

```python
def configure_app(
    input_channels: Optional[List[InputChannel]] = None,
    cors: Optional[Union[Text, List[Text], None]] = None,
    auth_token: Optional[Text] = None,
    enable_api: bool = True,
    response_timeout: int = DEFAULT_RESPONSE_TIMEOUT,
    jwt_secret: Optional[Text] = None,
    jwt_private_key: Optional[Text] = None,
    jwt_method: Optional[Text] = None,
    route: Optional[Text] = "/webhooks/",
    port: int = DEFAULT_SERVER_PORT,
    endpoints: Optional[AvailableEndpoints] = None,
    # ... additional parameters
) -> Sanic:
```

**Key Configuration Options**:

| Parameter | Type | Purpose |
|-----------|------|---------|
| `input_channels` | List[InputChannel] | External messaging platforms (Slack, Facebook, etc.) |
| `cors` | str/List[str] | CORS origins for web clients |
| `auth_token` | str | Token-based authentication |
| `enable_api` | bool | Enable REST API endpoints |
| `response_timeout` | int | Maximum time for action execution (default: 60s) |
| `jwt_secret` | str | JWT secret for token validation |
| `endpoints` | AvailableEndpoints | Tracker store, action server, etc. |
| `keep_alive_timeout` | int | HTTP keep-alive timeout (default: 5s) |

**Sources**: [rasa/core/run.py:99-184](), [rasa/core/constants.py:1-17]()

---

### CORS Configuration

Cross-Origin Resource Sharing is configured via `configure_cors()` [rasa/server.py:505-517]():

```python
def configure_cors(
    app: Sanic, cors_origins: Union[Text, List[Text], None] = ""
) -> None:
    """Configure CORS origins for the given app."""
    app.config.CORS_AUTOMATIC_OPTIONS = True
    app.config.CORS_SUPPORTS_CREDENTIALS = True
    app.config.CORS_EXPOSE_HEADERS = "filename"
    
    CORS(
        app, 
        resources={r"/*": {"origins": cors_origins or ""}}, 
        automatic_options=True
    )
```

**CORS Settings**:
- Supports credentials (cookies, authorization headers)
- Exposes `filename` header for model downloads
- Automatic OPTIONS request handling

**Usage**:
```bash
# Allow all origins
rasa run --cors "*"

# Allow specific origins
rasa run --cors "https://example.com" --cors "https://app.example.com"
```

**Sources**: [rasa/server.py:505-517](), [rasa/core/run.py:99-184]()

---

### SSL/TLS Configuration

Secure connections use `create_ssl_context()` [rasa/server.py:412-441]():

```python
def create_ssl_context(
    ssl_certificate: Optional[Text],
    ssl_keyfile: Optional[Text],
    ssl_ca_file: Optional[Text] = None,
    ssl_password: Optional[Text] = None,
) -> Optional[SSLContext]:
    """Create an SSL context if a proper certificate is passed."""
    if ssl_certificate:
        import ssl
        
        ssl_context = ssl.create_default_context(
            purpose=ssl.Purpose.CLIENT_AUTH, cafile=ssl_ca_file
        )
        ssl_context.load_cert_chain(
            ssl_certificate, keyfile=ssl_keyfile, password=ssl_password
        )
        return ssl_context
    else:
        return None
```

**Starting with HTTPS**:
```bash
rasa run \
    --model models/ \
    --ssl-certificate cert.pem \
    --ssl-keyfile key.pem \
    --ssl-ca-file ca.pem
```

**Sources**: [rasa/server.py:412-441](), [rasa/core/run.py]()

---

## Performance Considerations

### Asynchronous Processing

Long-running operations like training can be processed asynchronously using the `@async_if_callback_url` decorator [rasa/server.py:529-588]():

```python
@app.post("/model/train")
@async_if_callback_url  # Enable async if callback_url provided
async def train_model(request: Request) -> HTTPResponse:
    # Training logic
    result = await train(...)
    return response.json(result)
```

**Flow**:
1. Client includes `callback_url` query parameter
2. Server returns `204 No Content` immediately
3. Training runs in background
4. Result posted to callback URL when complete

**Sources**: [rasa/server.py:529-588]()

---

### Thread Pool for CPU-Intensive Operations

The `@run_in_thread` decorator [rasa/server.py:591-618]() executes blocking operations in a separate thread:

```python
@wraps(f)
async def decorated_function(
    request: Request, *args: Any, **kwargs: Any
) -> HTTPResponse:
    def run() -> HTTPResponse:
        return asyncio.run(f(request, *args, **kwargs))
    
    with concurrent.futures.ThreadPoolExecutor() as pool:
        return await request.app.loop.run_in_executor(pool, run)
```

Applied to training and evaluation endpoints to prevent blocking the event loop.

**Sources**: [rasa/server.py:591-618]()

---

### Connection Pooling

For database-backed tracker stores, configure connection pooling:

**PostgreSQL Example** (via SQLAlchemy):
```yaml
tracker_store:
  type: sql
  dialect: postgresql
  host: localhost
  port: 5432
  db: rasa
  username: ${DB_USER}
  password: ${DB_PASSWORD}
  query:
    pool_size: 10
    max_overflow: 20
    pool_recycle: 3600
```

**Redis Connection Pooling**:
Redis connections are automatically pooled by the redis-py client [rasa/core/tracker_store.py]().

**Sources**: [rasa/core/tracker_store.py]()

---

## Monitoring and Health Checks

### Health Check Endpoints

| Endpoint | Purpose | Response |
|----------|---------|----------|
| `GET /` | Basic health check | `"Hello from Rasa: {version}"` |
| `GET /version` | Version information | `{"version": "3.x", "minimum_compatible_version": "3.x"}` |
| `GET /status` | Model and training status | `{"model_file": "...", "model_id": "...", "num_active_training_jobs": 0}` |

**Status Endpoint Implementation** [rasa/server.py:702-713]():
```python
@app.get("/status")
@requires_auth(app, auth_token)
@ensure_loaded_agent(app)
async def status(request: Request) -> HTTPResponse:
    return response.json({
        "model_file": app.ctx.agent.processor.model_filename,
        "model_id": app.ctx.agent.model_id,
        "num_active_training_jobs": app.ctx.active_training_processes.value,
    })
```

**Sources**: [rasa/server.py:520-713]()

---

### Logging Configuration

Runtime logging is configured via `configure_file_logging()` [rasa/core/utils.py]():

**Configuration Options**:
- File-based logging: `--log-file logs/rasa.log`
- Syslog integration: `--syslog-address`, `--syslog-port`, `--syslog-protocol`
- Log level control via environment: `LOG_LEVEL=DEBUG`

**Sources**: [rasa/core/utils.py](), [rasa/core/run.py:99-184]()

---

### Telemetry

Rasa collects anonymous usage statistics via the `telemetry` module. This can be disabled:

```bash
# Disable telemetry
export RASA_TELEMETRY_ENABLED=false

# Or via CLI flag
rasa run --disable-telemetry
```

**Sources**: [rasa/telemetry.py](), [rasa/core/run.py]()

---

## Summary

**Deployment Checklist**:

1. **Model Loading**: Choose local, remote storage, or model server based on update requirements
2. **State Management**: Use Redis/PostgreSQL tracker and lock stores for multi-server deployments
3. **Authentication**: Configure token-based or JWT authentication for production
4. **Scaling**: Run multiple Rasa servers behind load balancer with shared state
5. **Monitoring**: Implement health checks and log aggregation
6. **Security**: Enable SSL/TLS, configure CORS appropriately
7. **Performance**: Tune connection pools, worker processes, and circuit breakers

**Key Classes and Functions**:
- `load_agent()` [rasa/core/agent.py:195-269]() - Load model and initialize agent
- `serve_application()` [rasa/core/run.py:187-256]() - Start HTTP server
- `create_app()` [rasa/server.py:640-713]() - Create Sanic application
- `MessageProcessor` [rasa/core/processor.py:84-122]() - Handle runtime message processing
- `configure_app()` [rasa/core/run.py:99-184]() - Configure server with channels and endpoints

**Sources**: [rasa/core/agent.py](), [rasa/core/run.py](), [rasa/server.py](), [rasa/core/processor.py](), [rasa/model.py](), [rasa/cli/run.py]()

---

# Page: Server Deployment

# Server Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.mdx](CHANGELOG.mdx)
- [LICENSE.txt](LICENSE.txt)
- [NOTICE](NOTICE)
- [README.md](README.md)
- [docs/static/spec/rasa.yml](docs/static/spec/rasa.yml)
- [poetry.lock](poetry.lock)
- [pyproject.toml](pyproject.toml)
- [rasa/cli/data.py](rasa/cli/data.py)
- [rasa/cli/interactive.py](rasa/cli/interactive.py)
- [rasa/cli/run.py](rasa/cli/run.py)
- [rasa/cli/scaffold.py](rasa/cli/scaffold.py)
- [rasa/cli/shell.py](rasa/cli/shell.py)
- [rasa/cli/train.py](rasa/cli/train.py)
- [rasa/cli/utils.py](rasa/cli/utils.py)
- [rasa/core/agent.py](rasa/core/agent.py)
- [rasa/core/processor.py](rasa/core/processor.py)
- [rasa/core/run.py](rasa/core/run.py)
- [rasa/core/test.py](rasa/core/test.py)
- [rasa/core/train.py](rasa/core/train.py)
- [rasa/core/training/interactive.py](rasa/core/training/interactive.py)
- [rasa/core/training/story_conflict.py](rasa/core/training/story_conflict.py)
- [rasa/core/training/training.py](rasa/core/training/training.py)
- [rasa/model.py](rasa/model.py)
- [rasa/server.py](rasa/server.py)
- [rasa/shared/core/trackers.py](rasa/shared/core/trackers.py)
- [rasa/version.py](rasa/version.py)
- [scripts/release.py](scripts/release.py)
- [tests/cli/test_utils.py](tests/cli/test_utils.py)
- [tests/conftest.py](tests/conftest.py)
- [tests/core/conftest.py](tests/core/conftest.py)
- [tests/core/test_agent.py](tests/core/test_agent.py)
- [tests/core/test_evaluation.py](tests/core/test_evaluation.py)
- [tests/core/test_examples.py](tests/core/test_examples.py)
- [tests/core/test_processor.py](tests/core/test_processor.py)
- [tests/core/test_restore.py](tests/core/test_restore.py)
- [tests/core/test_test.py](tests/core/test_test.py)
- [tests/core/training/test_interactive.py](tests/core/training/test_interactive.py)
- [tests/core/training/test_story_conflict.py](tests/core/training/test_story_conflict.py)
- [tests/shared/core/test_constants.py](tests/shared/core/test_constants.py)
- [tests/shared/core/test_trackers.py](tests/shared/core/test_trackers.py)
- [tests/test_model.py](tests/test_model.py)
- [tests/test_server.py](tests/test_server.py)

</details>



**Purpose**: This document explains how to deploy and run Rasa servers in production environments, covering model loading strategies (local filesystem, remote storage, model servers), runtime configuration, and multi-server deployment patterns.

**Scope**: This page focuses on the HTTP server deployment mechanics and model management. For information about connecting external messaging platforms, see [Input Channels](#7.2). For training and packaging models, see [Training Pipeline](#5.1).

---

## Overview

The Rasa server is built on the **Sanic** asynchronous web framework and provides a REST API for processing conversational messages. The server can be deployed in several configurations:

| Deployment Pattern | Use Case | Model Source |
|-------------------|----------|--------------|
| **Single Server (Local)** | Development, testing | Local filesystem |
| **Single Server (Remote)** | Simple production | Cloud storage (S3, GCS, Azure) |
| **Model Server Pattern** | Continuous deployment | HTTP model server |
| **Multi-Server (Scaled)** | High availability | Shared storage + Redis coordination |

The core server components are initialized in [rasa/server.py:631-712]() via `configure_app()` and [rasa/core/run.py:84-152]() via `serve_application()`.

---

## Server Architecture

```mermaid
graph TB
    subgraph "Server Initialization"
        CLI["rasa run<br/>(CLI entry point)"]
        ServeFn["serve_application()<br/>rasa/core/run.py"]
        ConfigApp["configure_app()<br/>rasa/server.py"]
    end
    
    subgraph "Model Loading Layer"
        LoadAgent["load_agent()<br/>rasa/core/agent.py"]
        LocalLoad["get_local_model()<br/>rasa/model.py"]
        RemoteLoad["_update_model_from_server()<br/>rasa/core/agent.py"]
        PullModel["_pull_model_and_fingerprint()"]
    end
    
    subgraph "Sanic HTTP Server"
        SanicApp["Sanic Application"]
        Routes["REST API Routes<br/>/webhooks, /model/parse,<br/>/conversations, etc."]
        Middleware["Middleware<br/>CORS, JWT Auth, SSL"]
        Agent["Agent Instance<br/>(app.ctx.agent)"]
    end
    
    subgraph "Runtime Components"
        Processor["MessageProcessor"]
        TrackerStore["TrackerStore<br/>(Redis/SQL/Mongo)"]
        LockStore["LockStore<br/>(Redis/InMemory)"]
        NLG["NaturalLanguageGenerator"]
        ActionEndpoint["Action Server Endpoint"]
    end
    
    subgraph "Model Sources"
        LocalFS["Local Filesystem<br/>models/*.tar.gz"]
        S3["Remote Storage<br/>S3/GCS/Azure"]
        ModelServer["Model Server<br/>HTTP endpoint"]
    end
    
    CLI --> ServeFn
    ServeFn --> ConfigApp
    ConfigApp --> LoadAgent
    
    LoadAgent --> LocalLoad
    LoadAgent --> RemoteLoad
    RemoteLoad --> PullModel
    
    LocalLoad --> LocalFS
    RemoteLoad --> S3
    PullModel --> ModelServer
    
    ConfigApp --> SanicApp
    SanicApp --> Routes
    SanicApp --> Middleware
    SanicApp --> Agent
    
    Agent --> Processor
    Processor --> TrackerStore
    Processor --> LockStore
    Processor --> NLG
    Processor --> ActionEndpoint
```

**Sources**: [rasa/server.py:631-712](), [rasa/core/run.py:84-152](), [rasa/core/agent.py:39-95](), [rasa/model.py:19-73]()

---

## Model Loading Strategies

### Local Model Loading

The simplest deployment loads models directly from the local filesystem. Models are `.tar.gz` archives created by `rasa train`.

```mermaid
sequenceDiagram
    participant CLI as rasa run
    participant LoadAgent as load_agent()
    participant GetModel as get_local_model()
    participant Processor as MessageProcessor
    participant LoadModel as _load_model()
    participant Unpack as tarfile.open()
    
    CLI->>LoadAgent: model_path="/models"
    LoadAgent->>GetModel: Resolve model path
    
    alt Directory provided
        GetModel->>GetModel: get_latest_model()<br/>Find newest .tar.gz
    else File provided
        GetModel->>GetModel: Validate .tar.gz exists
    end
    
    GetModel-->>LoadAgent: /models/20231201-model.tar.gz
    LoadAgent->>Processor: Create MessageProcessor
    Processor->>LoadModel: Unpack model
    LoadModel->>Unpack: Extract to temp directory
    Unpack-->>LoadModel: model files
    LoadModel->>LoadModel: Load metadata + graph_runner
    LoadModel-->>Processor: model_metadata, graph_runner
    Processor-->>LoadAgent: Ready
```

**Key Functions**:
- [rasa/model.py:19-49]() - `get_local_model()`: Validates and resolves model path
- [rasa/model.py:52-73]() - `get_latest_model()`: Finds most recent model by modification time
- [rasa/core/processor.py:124-150]() - `MessageProcessor._load_model()`: Unpacks tar.gz and loads graph runner

**Configuration**:
```bash
# Load specific model file
rasa run --model /path/to/model.tar.gz

# Load latest from directory
rasa run --model /path/to/models

# Default: loads from ./models directory
rasa run
```

**Sources**: [rasa/model.py:19-73](), [rasa/core/processor.py:124-150](), [rasa/core/agent.py:223-287]()

---

### Remote Storage Loading

For cloud deployments, models can be stored in S3, Google Cloud Storage, or Azure Blob Storage. The server downloads the model on startup.

```mermaid
graph LR
    subgraph "Server Startup"
        LoadAgent["load_agent()"]
        RemoteStorage["Remote Storage URL<br/>s3://bucket/model.tar.gz"]
    end
    
    subgraph "Persistor Pattern"
        Persistor["get_persistor()<br/>rasa.nlu.persistor"]
        S3Persistor["S3Persistor"]
        GCSPersistor["GCSPersistor"]
        AzurePersistor["AzurePersistor"]
    end
    
    subgraph "Download & Cache"
        TempDir["Temporary Directory"]
        Download["fetch() method<br/>Download model"]
        LocalLoad["Load from temp path"]
    end
    
    LoadAgent -->|remote_storage param| Persistor
    Persistor --> S3Persistor
    Persistor --> GCSPersistor
    Persistor --> AzurePersistor
    
    S3Persistor --> Download
    Download --> TempDir
    TempDir --> LocalLoad
    
    RemoteStorage -.->|URL format| S3Persistor
```

**Key Components**:
- [rasa/core/agent.py:223-287]() - `load_agent()` accepts `remote_storage` parameter
- `rasa.nlu.persistor` module handles cloud storage downloads (S3Persistor, GCSPersistor, AzurePersistor)

**Configuration**:
```bash
# Command line
rasa run --remote-storage s3://my-bucket/models/model.tar.gz

# Environment variables for credentials
export AWS_ACCESS_KEY_ID=xxx
export AWS_SECRET_ACCESS_KEY=yyy
export AWS_DEFAULT_REGION=us-east-1
```

**Sources**: [rasa/core/agent.py:223-287](), [rasa/core/run.py:84-152]()

---

### Model Server Loading

The model server pattern enables continuous deployment. The server periodically polls an HTTP endpoint for new models and hot-swaps them without downtime.

```mermaid
sequenceDiagram
    participant Server as Rasa Server
    participant LoadFn as load_from_server()
    participant Update as _update_model_from_server()
    participant Pull as _pull_model_and_fingerprint()
    participant ModelServer as Model Server<br/>(HTTP endpoint)
    participant Schedule as _schedule_model_pulling()
    
    Note over Server,ModelServer: Initial Load
    Server->>LoadFn: model_server config
    LoadFn->>Update: Pull initial model
    Update->>Pull: GET with If-None-Match header
    Pull->>ModelServer: Request model (ETag: null)
    ModelServer-->>Pull: 200 OK + model.tar.gz<br/>ETag: abc123
    Pull->>Pull: Save to temp directory
    Pull-->>Update: fingerprint="abc123"
    Update->>Update: _load_and_set_updated_model()
    Update-->>LoadFn: Model loaded
    
    LoadFn->>Schedule: wait_time_between_pulls=100
    Schedule->>Schedule: Start background job
    
    Note over Server,ModelServer: Periodic Updates
    loop Every 100 seconds
        Schedule->>Update: Check for updates
        Update->>Pull: GET with If-None-Match: abc123
        Pull->>ModelServer: Request model (ETag: abc123)
        
        alt No new model
            ModelServer-->>Pull: 304 Not Modified
            Pull-->>Update: None
        else New model available
            ModelServer-->>Pull: 200 OK + new model<br/>ETag: def456
            Pull->>Pull: Save to temp directory
            Pull-->>Update: fingerprint="def456"
            Update->>Update: Hot-swap Agent.processor
        end
    end
```

**Key Functions**:
- [rasa/core/agent.py:39-55]() - `load_from_server()`: Orchestrates model server loading
- [rasa/core/agent.py:74-94]() - `_update_model_from_server()`: Pulls and applies updates
- [rasa/core/agent.py:97-133]() - `_pull_model_and_fingerprint()`: HTTP request with ETag caching

**Configuration** (`endpoints.yml`):
```yaml
models:
  url: http://model-server.example.com/models/latest
  wait_time_between_pulls: 100  # seconds
  token: "optional-auth-token"  # if model server requires auth
```

**Server Response Contract**:
- **200 OK**: Returns model.tar.gz with `ETag` header containing model fingerprint
- **304 Not Modified**: No new model available (client sends `If-None-Match: <fingerprint>`)
- **204 No Content**: No model exists yet
- **404 Not Found**: Requested tag/path not found

**Hot-Swapping Behavior**:
The server continues serving requests during model updates. The `Agent.load_model()` method at [rasa/core/agent.py:58-69]() atomically replaces the `processor` attribute, ensuring no requests are dropped.

**Sources**: [rasa/core/agent.py:39-133](), [rasa/server.py:631-712]()

---

## Server Configuration

### Basic Server Setup

The Sanic server is configured via command-line arguments and configuration files:

| Parameter | CLI Flag | Environment Variable | Default | Description |
|-----------|----------|---------------------|---------|-------------|
| **Port** | `--port` | `RASA_PORT` | 5005 | HTTP port to listen on |
| **Interface** | `--interface` | - | 0.0.0.0 | Network interface to bind |
| **Workers** | `--workers` | - | 1 | Number of Sanic workers (multi-process) |
| **Enable API** | `--enable-api` | - | True | Enable REST API endpoints |
| **CORS Origins** | `--cors` | - | `*` | Allowed CORS origins |
| **Auth Token** | `--auth-token` | - | None | Simple token authentication |
| **JWT Secret** | `--jwt-secret` | - | None | Enable JWT authentication |

**Endpoints Configuration** (`endpoints.yml`):
```yaml
action_endpoint:
  url: "http://action-server:5055/webhook"
  
tracker_store:
  type: redis
  url: redis://redis:6379
  db: 0
  username: null
  password: "${REDIS_PASSWORD}"
  
lock_store:
  type: redis
  url: redis://redis:6379
  db: 1
  
nlg:
  url: "http://nlg-server:5056/nlg"
  
models:
  url: "http://model-server:8080/models/production"
  wait_time_between_pulls: 60
```

**Key Configuration Functions**:
- [rasa/server.py:631-712]() - `configure_app()`: Sets up routes, CORS, SSL, auth
- [rasa/server.py:505-517]() - `configure_cors()`: CORS headers and credentials
- [rasa/core/run.py:84-152]() - `serve_application()`: Main server entry point

**Sources**: [rasa/server.py:505-712](), [rasa/core/run.py:84-152]()

---

### SSL/TLS Configuration

Production deployments should use HTTPS. SSL is configured using certificate files:

```bash
rasa run \
  --ssl-certificate /path/to/cert.pem \
  --ssl-keyfile /path/to/key.pem \
  --ssl-ca-file /path/to/ca-bundle.pem \
  --ssl-password "optional-key-password"
```

**Implementation**:
```mermaid
graph TB
    ConfigApp["configure_app()"]
    CreateSSL["create_ssl_context()"]
    SSLContext["ssl.SSLContext"]
    LoadCert["ssl_context.load_cert_chain()"]
    SanicRun["app.run(ssl=ssl_context)"]
    
    ConfigApp --> CreateSSL
    CreateSSL --> SSLContext
    SSLContext --> LoadCert
    LoadCert --> SanicRun
    
    Cert["cert.pem"] -.-> LoadCert
    Key["key.pem"] -.-> LoadCert
    CA["ca-bundle.pem"] -.-> SSLContext
```

The SSL context is created in [rasa/server.py:412-441]():
- Uses Python's `ssl.create_default_context()` for secure defaults
- Validates certificate chain including CA file if provided
- Supports password-protected private keys

**Sources**: [rasa/server.py:412-441](), [rasa/core/run.py:84-152]()

---

### Authentication

Rasa supports two authentication methods:

#### 1. Simple Token Authentication

A shared secret token is included in requests:

```bash
# Server startup
rasa run --auth-token "my-secret-token"

# Client request
curl http://localhost:5005/webhooks/rest/webhook \
  -H "Content-Type: application/json" \
  -d '{"sender": "user", "message": "hello"}' \
  --get --data "token=my-secret-token"
```

Implementation in [rasa/server.py:193-276]() via the `requires_auth()` decorator.

#### 2. JWT Authentication

For more sophisticated auth, configure JWT:

```bash
rasa run \
  --jwt-secret "my-jwt-secret" \
  --jwt-method HS256
```

Or use asymmetric keys:
```bash
rasa run \
  --jwt-secret /path/to/public_key.pem \
  --jwt-method RS256
```

JWT tokens are verified using the **sanic-jwt** library, initialized in [rasa/server.py:631-712](). The token must be included in the `Authorization` header:

```bash
curl http://localhost:5005/conversations/user123/predict \
  -H "Authorization: Bearer <jwt-token>" \
  -X POST
```

**JWT Payload Structure**:
```json
{
  "user": {
    "username": "user123",
    "role": "user"  // or "admin"
  },
  "exp": 1234567890  // expiration timestamp
}
```

**Role-Based Access**:
- **admin**: Full access to all endpoints and conversations
- **user**: Access only to endpoints for their own `conversation_id` (username must match)

**Sources**: [rasa/server.py:193-276](), [rasa/server.py:631-712]()

---

## Multi-Server Deployment

For production high-availability deployments, run multiple Rasa servers behind a load balancer. This requires shared state storage.

### Architecture

```mermaid
graph TB
    subgraph "Load Balancer"
        LB["Nginx / HAProxy<br/>Round-robin distribution"]
    end
    
    subgraph "Rasa Server Cluster"
        Server1["Rasa Server 1<br/>app.ctx.agent"]
        Server2["Rasa Server 2<br/>app.ctx.agent"]
        Server3["Rasa Server 3<br/>app.ctx.agent"]
    end
    
    subgraph "Shared State Layer"
        TrackerStore["Tracker Store<br/>RedisTrackerStore"]
        LockStore["Lock Store<br/>RedisLockStore"]
        EventBroker["Event Broker<br/>Kafka / RabbitMQ"]
    end
    
    subgraph "External Services"
        ActionServer["Action Server<br/>Custom business logic"]
        RedisDB["Redis<br/>State + Locks"]
        Kafka["Message Queue"]
    end
    
    LB --> Server1
    LB --> Server2
    LB --> Server3
    
    Server1 --> TrackerStore
    Server2 --> TrackerStore
    Server3 --> TrackerStore
    
    Server1 --> LockStore
    Server2 --> LockStore
    Server3 --> LockStore
    
    TrackerStore --> RedisDB
    LockStore --> RedisDB
    
    TrackerStore -.->|Stream events| EventBroker
    EventBroker --> Kafka
    
    Server1 --> ActionServer
    Server2 --> ActionServer
    Server3 --> ActionServer
```

**Sources**: [rasa/core/agent.py:223-287](), [rasa/core/processor.py:84-122]()

---

### Shared Tracker Store

**Purpose**: Persist conversation state across servers. Without this, each server maintains separate in-memory state.

**Configuration** (`endpoints.yml`):

```yaml
# Redis Tracker Store
tracker_store:
  type: redis
  url: redis://redis-host:6379
  db: 0
  password: "${REDIS_PASSWORD}"
  username: "optional-username"
  key_prefix: "tracker:"
  record_exp: 2592000  # 30 days in seconds

# SQL Tracker Store
tracker_store:
  type: sql
  dialect: postgresql
  url: postgresql://user:pass@host:5432/rasa
  db: rasa_conversations
  
# MongoDB Tracker Store
tracker_store:
  type: mongod
  url: mongodb://mongo-host:27017
  db: rasa
  username: rasa
  password: "${MONGO_PASSWORD}"
```

**Implementations**:
- `RedisTrackerStore`: [rasa/core/tracker_store.py]() - Serializes trackers to Redis strings
- `SQLTrackerStore`: [rasa/core/tracker_store.py]() - Uses SQLAlchemy ORM with event table
- `MongoTrackerStore`: [rasa/core/tracker_store.py]() - Stores events as MongoDB documents
- `DynamoTrackerStore`: [rasa/core/tracker_store.py]() - AWS DynamoDB backend

**Sources**: [rasa/core/tracker_store.py](), [rasa/core/processor.py:84-122]()

---

### Lock Store for Concurrency

**Purpose**: Prevent race conditions when multiple servers process messages from the same user simultaneously. Uses a **ticket-based FIFO queue** (Lamport's bakery algorithm).

```mermaid
sequenceDiagram
    participant User as User (same ID)
    participant LB as Load Balancer
    participant S1 as Server 1
    participant S2 as Server 2
    participant Redis as RedisLockStore
    
    User->>LB: Message 1
    LB->>S1: Route to Server 1
    User->>LB: Message 2 (concurrent)
    LB->>S2: Route to Server 2
    
    par Server 1 Processing
        S1->>Redis: issue_ticket(conversation_id)
        Redis-->>S1: ticket_number=1
        S1->>Redis: get_lock(conversation_id, ticket=1)
        Note over Redis: now_serving=1<br/>FIFO queue
        Redis-->>S1: Lock acquired
        S1->>S1: Process message 1
        S1->>Redis: Release lock<br/>now_serving=2
    and Server 2 Processing
        S2->>Redis: issue_ticket(conversation_id)
        Redis-->>S2: ticket_number=2
        S2->>Redis: get_lock(conversation_id, ticket=2)
        Note over Redis: now_serving=1<br/>Ticket 2 must wait
        Redis-->>S2: Wait...
        Note over S2: Blocks until Server 1<br/>releases lock
        Redis-->>S2: Lock acquired
        S2->>S2: Process message 2
        S2->>Redis: Release lock
    end
```

**Configuration** (`endpoints.yml`):
```yaml
lock_store:
  type: redis
  url: redis://redis-host:6379
  db: 1  # Use different DB from tracker store
  password: "${REDIS_PASSWORD}"
  key_prefix: "lock:"
```

**Key Benefit**: Ensures **FIFO ordering** of messages even with multiple servers and concurrent requests for the same conversation.

**Implementation Details**:
- [rasa/core/lock_store.py]() - Base `LockStore` interface and `TicketLock` implementation
- `InMemoryLockStore`: Single-server (no distribution)
- `RedisLockStore`: Distributed locking with Redis keys

**Sources**: [rasa/core/lock_store.py](), [rasa/core/agent.py:223-287]()

---

## Server Lifecycle

### Startup Sequence

```mermaid
sequenceDiagram
    participant CLI as rasa run
    participant RunFn as serve_application()
    participant ConfigFn as configure_app()
    participant LoadAgent as load_agent()
    participant Sanic as Sanic.run()
    participant Hooks as Sanic Listeners
    
    CLI->>RunFn: Parse CLI args
    RunFn->>ConfigFn: Create Sanic app
    ConfigFn->>ConfigFn: configure_cors()
    ConfigFn->>ConfigFn: Add routes (/webhooks, /model, /conversations)
    ConfigFn->>ConfigFn: Setup JWT auth (optional)
    
    alt No model server
        ConfigFn->>LoadAgent: Load model immediately
        LoadAgent-->>ConfigFn: Agent ready
        ConfigFn->>ConfigFn: app.ctx.agent = agent
    else Model server configured
        ConfigFn->>ConfigFn: app.ctx.agent = None
    end
    
    ConfigFn-->>RunFn: Sanic app configured
    RunFn->>Sanic: app.run(host, port, ssl)
    
    Sanic->>Hooks: Fire before_server_start
    
    alt Model server configured
        Hooks->>LoadAgent: load_from_server()
        LoadAgent->>LoadAgent: Pull initial model
        LoadAgent->>LoadAgent: Schedule periodic updates
        LoadAgent-->>Hooks: Agent ready
        Hooks->>Hooks: app.ctx.agent = agent
    end
    
    Sanic->>Hooks: Fire after_server_start
    Note over Sanic: Server accepting requests
```

**Server Listeners**:
Sanic provides hooks for application lifecycle events, used in [rasa/core/run.py:84-152]():

- `@app.before_server_start`: Initialize model from model server (if configured)
- `@app.after_server_start`: Log server ready message
- `@app.after_server_stop`: Cleanup resources (close action server sessions, etc.)

**Sources**: [rasa/core/run.py:84-152](), [rasa/server.py:631-712](), [rasa/core/agent.py:39-55]()

---

### Model Updates (Hot-Swapping)

When using a model server, the background job periodically checks for new models:

1. **Poll**: Every `wait_time_between_pulls` seconds, send `GET` request to model server
2. **Compare**: Check `ETag` header against current model fingerprint
3. **Download**: If new model available, download to temporary directory
4. **Load**: Unpack and initialize new `MessageProcessor`
5. **Swap**: Atomically replace `agent.processor` (no request interruption)

```mermaid
stateDiagram-v2
    [*] --> CheckingForUpdate: Timer fires (every N seconds)
    CheckingForUpdate --> ComparingFingerprint: HTTP GET with If-None-Match
    
    ComparingFingerprint --> NoUpdate: 304 Not Modified
    ComparingFingerprint --> DownloadingModel: 200 OK (new ETag)
    
    NoUpdate --> [*]: Wait for next check
    
    DownloadingModel --> UnpackingModel: Save tar.gz to temp dir
    UnpackingModel --> LoadingRunner: Extract model files
    LoadingRunner --> CreatingProcessor: Initialize graph runner
    CreatingProcessor --> AtomicSwap: New MessageProcessor ready
    AtomicSwap --> CleanupOld: agent.processor = new_processor
    CleanupOld --> [*]: Old processor garbage collected
```

**Thread Safety**: The swap at [rasa/core/agent.py:58-69]() is atomic at the Python object reference level. Ongoing requests continue using the old processor until completion.

**Sources**: [rasa/core/agent.py:39-95](), [rasa/core/agent.py:58-69]()

---

### Graceful Shutdown

When the server receives SIGTERM or SIGINT:

1. **Stop Accepting**: Sanic stops accepting new connections
2. **Drain**: Existing requests complete normally
3. **Cleanup Hooks**: `@app.after_server_stop` listeners execute:
   - Close action server HTTP session ([rasa/server.py:631-712]())
   - Close model server HTTP session
   - Flush event broker queues
   - Close database connections

4. **Exit**: Process terminates with exit code 0

**Timeout**: Sanic waits indefinitely for requests to complete. In production, the orchestration layer (Kubernetes, systemd) should enforce a timeout (e.g., 30 seconds grace period).

**Sources**: [rasa/core/run.py:84-152](), [rasa/server.py:631-712]()

---

## API Endpoints

The server exposes REST endpoints for conversation management. Here are the primary categories:

### Webhook Endpoints

Format: `/webhooks/<channel>/webhook`

| Channel | Path | Purpose |
|---------|------|---------|
| REST | `/webhooks/rest/webhook` | Generic HTTP input channel |
| Callback | `/webhooks/callback/webhook` | Async callback channel |
| Socket.IO | `/socket.io/` | WebSocket connections |
| Custom | `/webhooks/<channel>` | Custom input channels |

Implementation: [rasa/server.py:631-712]() via `channel.blueprint()` 

### Model Endpoints

| Endpoint | Method | Purpose | Handler |
|----------|--------|---------|---------|
| `/model/parse` | POST | Parse NLU message | [rasa/server.py]() |
| `/model/train` | POST | Train new model | [rasa/server.py]() |
| `/model/test/stories` | POST | Evaluate model | [rasa/server.py]() |
| `/model/test/intents` | POST | NLU cross-validation | [rasa/server.py]() |
| `/model/predict` | POST | Predict next action | [rasa/server.py]() |

### Conversation Management

| Endpoint | Method | Purpose |
|----------|--------|---------|
| `/conversations/<id>/messages` | POST | Send message to conversation |
| `/conversations/<id>/tracker` | GET | Retrieve tracker state |
| `/conversations/<id>/tracker/events` | POST | Append events to tracker |
| `/conversations/<id>/predict` | POST | Get next action prediction |
| `/conversations/<id>/story` | GET | Export conversation as story |

### Server Status

| Endpoint | Method | Purpose | Response |
|----------|--------|---------|----------|
| `/` | GET | Health check | `"Hello from Rasa: <version>"` |
| `/version` | GET | Version info | `{"version": "3.6.21", "minimum_compatible_version": "..."}` |
| `/status` | GET | Model status | `{"model_file": "...", "model_id": "...", "num_active_training_jobs": 0}` |

**Authentication**: All endpoints (except `/`, `/version`) respect the configured authentication method (token or JWT).

**Sources**: [rasa/server.py:520-1659](), [tests/test_server.py:164-326]()

---

## Production Deployment Checklist

### Minimum Production Configuration

```yaml
# endpoints.yml
action_endpoint:
  url: "http://action-server:5055/webhook"

tracker_store:
  type: redis
  url: "${REDIS_URL}"
  password: "${REDIS_PASSWORD}"
  
lock_store:
  type: redis
  url: "${REDIS_URL}"
  db: 1
  password: "${REDIS_PASSWORD}"

event_broker:
  type: kafka
  url: kafka:9092
  topic: rasa_events
```

```bash
# Start command
rasa run \
  --enable-api \
  --port 5005 \
  --cors "*" \
  --jwt-secret "${JWT_SECRET}" \
  --ssl-certificate /etc/ssl/cert.pem \
  --ssl-keyfile /etc/ssl/key.pem \
  --endpoints endpoints.yml \
  --credentials credentials.yml
```

### Scaling Considerations

| Component | Recommendation | Reason |
|-----------|---------------|--------|
| **Rasa Servers** | 2-10 instances behind load balancer | Horizontal scaling for high throughput |
| **Redis** | Single instance or cluster with replication | Shared state; avoid split-brain |
| **Action Server** | 2+ instances | Independent scaling; stateless |
| **Model Server** | CDN or object storage with HTTP frontend | Efficient model distribution |
| **Load Balancer** | Sticky sessions NOT required | Shared tracker store enables stateless routing |

### Monitoring

**Key Metrics** (via `/status` endpoint):
- `model_file`: Current loaded model
- `model_id`: Unique model identifier
- `fingerprint`: Model fingerprint (for update detection)

**Application Metrics**:
- Message processing latency (tracker store retrieval + prediction + action execution)
- Lock acquisition time (indicates contention)
- Model update frequency and success rate

**Infrastructure Metrics**:
- Redis connection pool usage
- HTTP connection pool to action server
- Memory usage per server (models can be 100-500MB)

**Sources**: [rasa/server.py:631-712](), [rasa/core/agent.py:223-287](), [tests/test_server.py:193-221]()

---

## Summary

Rasa server deployment involves:

1. **Model Loading**: Choose from local filesystem, remote storage, or model server patterns based on deployment complexity
2. **Server Configuration**: Configure ports, SSL, CORS, and authentication via CLI flags or `endpoints.yml`
3. **Multi-Server Setup**: Use shared Redis-based tracker and lock stores for horizontal scaling
4. **Hot-Swapping**: Model server pattern enables zero-downtime updates
5. **API Surface**: REST endpoints for webhooks, conversation management, and model operations

The server architecture prioritizes flexibility (multiple model sources), scalability (shared state stores), and reliability (graceful shutdowns, FIFO locking).

**Sources**: [rasa/server.py:1-1659](), [rasa/core/run.py:1-276](), [rasa/core/agent.py:1-287](), [rasa/model.py:1-119]()

---

# Page: Input Channels

# Input Channels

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



## Purpose and Scope

This document describes the **Input Channel** system in Rasa, which provides the integration layer between external messaging platforms (Facebook Messenger, Slack, REST APIs, etc.) and the Rasa conversation engine. Input channels handle incoming messages from users on various platforms, convert them to Rasa's internal `UserMessage` format, and route bot responses back to the appropriate platform.

For information about the HTTP server that hosts these channels, see [Server Deployment](#7.1). For details on how messages are processed after being received, see [Message Processor](#2.2).

---

## Architecture Overview

Input channels serve as adapters between external messaging platforms and Rasa's core processing pipeline. Each channel implements a standardized interface that handles platform-specific protocols while presenting a uniform API to the Rasa agent.

### System Position

```mermaid
graph TB
    subgraph "External Platforms"
        FB["Facebook Messenger"]
        Slack["Slack"]
        REST["REST Client"]
        Custom["Custom Platform"]
    end
    
    subgraph "Rasa Server (Sanic)"
        Webhooks["Webhook Endpoints<br/>/webhooks/{channel}/webhook"]
        InputChannels["Input Channel Implementations<br/>FacebookInput<br/>SlackInput<br/>RestInput<br/>CustomInput"]
    end
    
    subgraph "Core Processing"
        Agent["Agent<br/>rasa.core.agent.Agent"]
        MessageProcessor["MessageProcessor<br/>handle_message()"]
    end
    
    subgraph "Response Path"
        OutputChannels["Output Channels<br/>Platform-specific formatting"]
    end
    
    FB -->|HTTP POST| Webhooks
    Slack -->|HTTP POST| Webhooks
    REST -->|HTTP POST| Webhooks
    Custom -->|HTTP POST| Webhooks
    
    Webhooks --> InputChannels
    InputChannels -->|"UserMessage"| Agent
    Agent --> MessageProcessor
    MessageProcessor -->|"Bot responses"| OutputChannels
    OutputChannels -->|Platform API| FB
    OutputChannels -->|Platform API| Slack
    OutputChannels -->|HTTP Response| REST
    OutputChannels -->|Platform API| Custom
```

**Sources:** [rasa/server.py:60-64](), [rasa/core/run.py:40-81](), [tests/conftest.py:488-491]()

---

## Core Components

### InputChannel Base Class

The `InputChannel` class defines the interface that all channel implementations must follow. Each channel must provide methods for receiving messages and sending responses.

**Key Responsibilities:**
- Register webhook endpoints with the Sanic server
- Receive and parse platform-specific messages
- Convert messages to `UserMessage` objects
- Return `OutputChannel` instances for sending responses

### OutputChannel Base Class

Output channels handle sending messages back to users on the platform. Each input channel provides a corresponding output channel implementation.

**Key Methods:**
- `send_text_message()` - Send plain text
- `send_image_url()` - Send images
- `send_attachment()` - Send files
- `send_text_with_buttons()` - Send interactive buttons
- `send_custom_json()` - Send platform-specific payloads

### UserMessage Class

The `UserMessage` class is the standardized message format used throughout Rasa:

```
UserMessage:
  - text: str              # The message text
  - output_channel: OutputChannel  # Where to send responses
  - sender_id: str         # Unique identifier for the conversation
  - parse_data: Dict       # NLU parsing results (optional)
  - input_channel: str     # Channel name
  - message_id: str        # Unique message identifier
  - metadata: Dict         # Additional platform-specific data
```

**Sources:** [rasa/core/channels/channel.py]() (imported in [rasa/server.py:60-64]()), [rasa/core/processor.py:152-178]()

---

## Channel Registration and Initialization

### Creating Input Channels

Channels are instantiated from a credentials configuration file. The system supports specifying a single channel or loading all configured channels.

```mermaid
graph TD
    CredFile["credentials.yml<br/>Channel configurations"]
    
    CreateChannels["create_http_input_channels()<br/>rasa/core/run.py:40-60"]
    
    ReadCreds["read_config_file()<br/>Parse YAML"]
    
    CreateSingle["_create_single_channel()<br/>rasa/core/run.py:62-81"]
    
    CheckBuiltin{"Channel in<br/>BUILTIN_CHANNELS?"}
    
    FromCreds["channel.from_credentials()"]
    
    LoadClass["class_from_module_path()<br/>Load custom channel class"]
    
    Channels["List[InputChannel]"]
    
    CredFile --> CreateChannels
    CreateChannels --> ReadCreds
    ReadCreds --> CreateSingle
    CreateSingle --> CheckBuiltin
    CheckBuiltin -->|Yes| FromCreds
    CheckBuiltin -->|No| LoadClass
    FromCreds --> Channels
    LoadClass --> Channels
```

**Sources:** [rasa/core/run.py:40-81]()

### Registering Webhooks

Once instantiated, channels register their webhook endpoints with the Sanic application:

```mermaid
sequenceDiagram
    participant App as Sanic App
    participant Register as channel.register()
    participant Channels as Input Channels
    participant Blueprint as Sanic Blueprint
    
    App->>Register: Register channels at /webhooks/
    Register->>Channels: For each channel
    Channels->>Blueprint: channel.blueprint()
    Blueprint->>Blueprint: Create blueprint with routes
    Note over Blueprint: POST /webhooks/{channel}/webhook
    Blueprint-->>Register: Return blueprint
    Register->>App: app.blueprint(bp)
    App->>App: Mount webhook endpoints
```

The registration process creates URL endpoints like:
- `/webhooks/rest/webhook` - REST input channel
- `/webhooks/facebook/webhook` - Facebook Messenger
- `/webhooks/slack/webhook` - Slack

**Sources:** [tests/conftest.py:488-491](), [rasa/core/channels/facebook.py]()

---

## Built-in Input Channels

Rasa provides several pre-built input channel implementations:

| Channel Class | Platform | Key Features |
|--------------|----------|--------------|
| `RestInput` | REST API | Simple HTTP interface for testing and custom integrations |
| `FacebookInput` | Facebook Messenger | Handles Facebook webhook verification, supports rich messages and buttons |
| `SlackInput` | Slack | Supports Slack's interactive components and threading |
| `CallbackInput` | Generic Webhook | Posts responses to a configurable callback URL |
| `HangoutsInput` | Google Hangouts | Integrates with Google Chat spaces |
| `SocketIOInput` | WebSocket | Real-time bidirectional communication |

### Channel Loading

Channels are loaded from the `BUILTIN_CHANNELS` dictionary:

```python
# Conceptual structure from rasa/core/channels/__init__.py
BUILTIN_CHANNELS = {
    "facebook": FacebookInput,
    "slack": SlackInput,
    "rest": RestInput,
    "callback": CallbackInput,
    # ... other channels
}
```

**Sources:** [rasa/core/run.py:62-81]() references `BUILTIN_CHANNELS`

---

## Message Flow Through Channels

### Complete Message Processing Flow

```mermaid
sequenceDiagram
    participant User as External User
    participant Platform as Messaging Platform
    participant Webhook as Webhook Endpoint<br/>/webhooks/{channel}/webhook
    participant Channel as InputChannel
    participant OutputCh as OutputChannel
    participant Server as Sanic Server
    participant Agent as Agent
    participant Processor as MessageProcessor
    
    User->>Platform: Send message
    Platform->>Webhook: POST with platform payload
    Webhook->>Channel: Route to channel handler
    
    Note over Channel: Parse platform-specific format
    Channel->>Channel: Extract text, sender_id, metadata
    Channel->>OutputCh: Create OutputChannel instance
    Channel->>Channel: Create UserMessage object
    
    Channel->>Server: Pass UserMessage
    Server->>Agent: agent.handle_message(message)
    
    Note over Agent: Acquire conversation lock
    Agent->>Processor: processor.handle_message(message)
    
    Note over Processor: NLU parsing<br/>Action prediction<br/>Action execution
    
    Processor-->>Agent: List of bot messages
    Agent-->>Server: Return messages
    Server-->>Channel: Bot responses
    
    Channel->>OutputCh: send_text_message(text)
    Note over OutputCh: Format for platform
    OutputCh->>Platform: Platform API call
    Platform->>User: Deliver message
    
    Channel-->>Webhook: HTTP 200 OK
    Webhook-->>Platform: Acknowledge receipt
```

**Sources:** [rasa/server.py]() (webhook handling), [rasa/core/agent.py:195-240](), [rasa/core/processor.py:152-178]()

---

## REST Input Channel

The REST input channel is a special-purpose channel designed for testing, debugging, and simple integrations. Unlike platform-specific channels, it provides a generic HTTP interface.

### REST Endpoints

The REST channel exposes a webhook endpoint that accepts JSON payloads:

**Endpoint:** `POST /webhooks/rest/webhook`

**Request Format:**
```json
{
  "sender": "user_id_123",
  "message": "Hello, I want to order pizza"
}
```

**Response Format:**
```json
[
  {
    "recipient_id": "user_id_123",
    "text": "What size pizza would you like?"
  },
  {
    "recipient_id": "user_id_123",
    "text": "We have small, medium, and large.",
    "buttons": [
      {"title": "Small", "payload": "/inform{\"size\":\"small\"}"},
      {"title": "Medium", "payload": "/inform{\"size\":\"medium\"}"},
      {"title": "Large", "payload": "/inform{\"size\":\"large\"}"}
    ]
  }
]
```

### CollectingOutputChannel

The REST channel uses `CollectingOutputChannel`, which accumulates all bot responses in memory rather than sending them immediately. This allows the channel to return all responses in a single HTTP response.

**Sources:** [rasa/server.py:60-64]() imports `CollectingOutputChannel`, [rasa/core/processor.py:175-177]()

---

## Facebook Messenger Integration

The Facebook channel handles the specific requirements of the Facebook Messenger API, including webhook verification and message formatting.

### Webhook Verification

Facebook requires webhook verification on initial setup:

```mermaid
sequenceDiagram
    participant Facebook as Facebook Platform
    participant Webhook as /webhooks/facebook/webhook
    participant Channel as FacebookInput
    
    Note over Facebook: Initial webhook setup
    Facebook->>Webhook: GET with verify_token
    Webhook->>Channel: handle_get_request()
    Channel->>Channel: Validate verify_token
    alt Token valid
        Channel-->>Facebook: Return hub.challenge
        Note over Facebook: Webhook verified
    else Token invalid
        Channel-->>Facebook: 403 Forbidden
    end
```

### Message Handling

```mermaid
graph LR
    FBMessage["Facebook Message<br/>JSON payload"]
    
    Parse["Parse webhook payload"]
    
    Extract["Extract:<br/>- sender.id<br/>- message.text<br/>- attachments<br/>- quick_reply"]
    
    UserMsg["Create UserMessage"]
    
    Process["Process through Agent"]
    
    Format["Format bot responses"]
    
    SendAPI["MessengerClient.send()"]
    
    FBMessage --> Parse
    Parse --> Extract
    Extract --> UserMsg
    UserMsg --> Process
    Process --> Format
    Format --> SendAPI
```

**Key Features:**
- Signature verification using `X-Hub-Signature` header
- Support for quick replies, buttons, and generic templates
- Attachment handling (images, files, audio)
- Sender actions (typing indicators)

**Sources:** [rasa/core/channels/facebook.py]()

---

## Configuration

### Credentials File Structure

Input channels are configured in a `credentials.yml` file:

```yaml
# REST channel (no authentication)
rest:
  # No additional parameters required

# Facebook Messenger
facebook:
  verify: "your-verify-token"
  secret: "your-app-secret"
  page-access-token: "your-page-token"

# Slack
slack:
  slack_token: "xoxb-your-bot-token"
  slack_channel: "your-channel-name"
  slack_signing_secret: "your-signing-secret"

# Custom channel
your.custom.ChannelClass:
  custom_param_1: "value1"
  custom_param_2: "value2"
```

### Loading Credentials

The credentials loading process:

```mermaid
graph TD
    CredFile["credentials.yml"]
    
    ReadConfig["read_config_file()<br/>Parse YAML to dict"]
    
    SelectChannel{"--connector<br/>specified?"}
    
    SingleChannel["Load single channel<br/>from credentials"]
    
    AllChannels["Load all channels<br/>from credentials"]
    
    Instantiate["Instantiate each channel<br/>via from_credentials()"]
    
    CredFile --> ReadConfig
    ReadConfig --> SelectChannel
    SelectChannel -->|Yes| SingleChannel
    SelectChannel -->|No| AllChannels
    SingleChannel --> Instantiate
    AllChannels --> Instantiate
```

**Sources:** [rasa/core/run.py:40-81]()

---

## Creating Custom Input Channels

To create a custom input channel, extend the `InputChannel` class and implement the required methods.

### Required Implementation

A custom channel must implement:

1. **`name()`** - Return a unique identifier for the channel
2. **`blueprint(on_new_message: Callable)`** - Return a Sanic Blueprint with webhook routes
3. **`from_credentials(credentials: Dict)`** - Class method to instantiate from config

### Example Structure

```python
# Conceptual example based on channel patterns

class CustomInputChannel(InputChannel):
    """Custom input channel implementation."""
    
    @classmethod
    def name(cls) -> Text:
        """Channel identifier used in URLs."""
        return "custom"
    
    @classmethod
    def from_credentials(cls, credentials: Dict[Text, Any]) -> InputChannel:
        """Instantiate channel from credentials.yml."""
        return cls(
            api_token=credentials.get("api_token"),
            custom_param=credentials.get("custom_param")
        )
    
    def blueprint(
        self, on_new_message: Callable[[UserMessage], Awaitable[Any]]
    ) -> Blueprint:
        """Create Sanic blueprint with webhook endpoint."""
        custom_webhook = Blueprint("custom_webhook", __name__)
        
        @custom_webhook.route("/", methods=["GET"])
        async def health(request: Request) -> HTTPResponse:
            return response.json({"status": "ok"})
        
        @custom_webhook.route("/webhook", methods=["POST"])
        async def receive(request: Request) -> HTTPResponse:
            # Parse platform-specific message format
            sender_id = request.json.get("user_id")
            text = request.json.get("text")
            metadata = request.json.get("metadata", {})
            
            # Create output channel for responses
            output_channel = CustomOutputChannel(self.api_token)
            
            # Create UserMessage
            message = UserMessage(
                text=text,
                output_channel=output_channel,
                sender_id=sender_id,
                input_channel=self.name(),
                metadata=metadata
            )
            
            # Process message through Rasa
            await on_new_message(message)
            
            return response.json({"status": "success"})
        
        return custom_webhook
```

### Custom Output Channel

Typically, you'll also need to implement a custom `OutputChannel`:

```python
# Conceptual example based on OutputChannel patterns

class CustomOutputChannel(OutputChannel):
    """Custom output channel for sending responses."""
    
    @classmethod
    def name(cls) -> Text:
        return "custom"
    
    async def send_text_message(
        self, recipient_id: Text, text: Text, **kwargs: Any
    ) -> None:
        """Send text message via platform API."""
        # Make API call to your platform
        await self.send_to_platform(recipient_id, {"text": text})
    
    async def send_image_url(
        self, recipient_id: Text, image: Text, **kwargs: Any
    ) -> None:
        """Send image via platform API."""
        await self.send_to_platform(recipient_id, {"image": image})
    
    async def send_to_platform(
        self, recipient_id: Text, payload: Dict
    ) -> None:
        """Internal method to call platform API."""
        # Implementation depends on your platform's API
        pass
```

**Sources:** [rasa/core/channels/facebook.py]() (example implementation), [rasa/core/run.py:62-81]() (loading custom channels)

---

## Output Channel Query Parameter

When posting messages to webhook endpoints, clients can specify which output channel to use via the `output_channel` query parameter:

**Default Behavior:**
- `output_channel=latest` - Use the most recent input channel (default)
- `output_channel={channel_name}` - Use a specific output channel

This is particularly useful when:
- Testing channels without changing the input channel
- Sending notifications to a different channel than where the message originated
- Debugging channel-specific formatting

**Implementation:**

```mermaid
graph LR
    Request["HTTP Request<br/>?output_channel=slack"]
    
    Parse["Extract query parameter"]
    
    Check{"output_channel<br/>specified?"}
    
    UseLatest["Use latest input channel<br/>from tracker"]
    
    UseSpecified["Use specified channel"]
    
    OutputCh["OutputChannel instance"]
    
    Request --> Parse
    Parse --> Check
    Check -->|No or 'latest'| UseLatest
    Check -->|Yes| UseSpecified
    UseLatest --> OutputCh
    UseSpecified --> OutputCh
```

**Constants:**
- `OUTPUT_CHANNEL_QUERY_KEY = "output_channel"` 
- `USE_LATEST_INPUT_CHANNEL_AS_OUTPUT_CHANNEL = "latest"`

**Sources:** [rasa/server.py:99-101]()

---

## CollectingOutputChannel

The `CollectingOutputChannel` is a special output channel used primarily for testing and the REST channel. Instead of sending messages to an external platform, it collects all bot messages in memory.

### Key Characteristics

- **Stores messages** in a `messages` list attribute
- **No external API calls** - all `send_*` methods append to the list
- **Used by REST channel** to return all responses in a single HTTP response
- **Used in tests** to verify bot responses without mocking external APIs

### Message Collection

```mermaid
graph TD
    Action["Action executed"]
    
    BotResponse["Bot generates response"]
    
    SendMethod["OutputChannel.send_text_message()"]
    
    Collect["Append to messages list"]
    
    Multiple{"More actions<br/>to execute?"}
    
    Return["Return collected messages"]
    
    Action --> BotResponse
    BotResponse --> SendMethod
    SendMethod --> Collect
    Collect --> Multiple
    Multiple -->|Yes| Action
    Multiple -->|No| Return
```

**Usage in Tests:**

```python
# Conceptual example from test patterns
output_channel = CollectingOutputChannel()
await processor.handle_message(
    UserMessage("hello", output_channel=output_channel)
)

# Access collected messages
assert len(output_channel.messages) == 2
assert output_channel.messages[0]["text"] == "Hi there!"
```

**Sources:** [rasa/server.py:60-64]() (import), [rasa/core/processor.py:175-177]() (usage)

---

## Message Metadata and Tracking

Input channels can attach metadata to messages, which flows through the entire processing pipeline and can be accessed in custom actions.

### Metadata Structure

```
message.metadata: {
  "input_channel": "facebook",        # Which channel received the message
  "timestamp": 1234567890,            # When message was sent
  "platform_user_id": "fb_12345",     # Platform-specific user ID
  "platform_message_id": "msg_abc",   # Platform-specific message ID
  # Platform-specific fields...
}
```

### Message ID Tracking

Every `UserMessage` is assigned a unique `message_id` (UUID) which is logged in events:

```mermaid
graph LR
    CreateMsg["UserMessage created<br/>Generate UUID"]
    
    LogEvent["Create UserUttered event<br/>with message_id"]
    
    SaveTracker["Save to tracker"]
    
    EventBroker["Stream to EventBroker"]
    
    Analytics["Analytics/Logging systems"]
    
    CreateMsg --> LogEvent
    LogEvent --> SaveTracker
    SaveTracker --> EventBroker
    EventBroker --> Analytics
```

This enables:
- End-to-end message tracing
- Debugging conversation issues  
- Analytics and monitoring
- Duplicate message detection

**Sources:** [rasa/core/processor.py:110-118]() (message_id handling in tests)

---

## Channel Authentication and Security

Different channels implement various security mechanisms:

### Facebook Messenger

**Webhook Verification:**
- Verifies `X-Hub-Signature` header
- Uses HMAC-SHA1 with app secret
- Prevents unauthorized webhook calls

**Implementation:**
```python
# Conceptual pattern from FacebookInput
def _is_valid_signature(payload: bytes, signature: str, secret: str) -> bool:
    expected = hmac.new(
        secret.encode(), 
        payload, 
        hashlib.sha1
    ).hexdigest()
    return hmac.compare_digest(expected, signature)
```

### Slack

**Request Signing:**
- Uses timestamp and signing secret
- Protects against replay attacks
- Verifies request authenticity

### REST Channel

**No built-in authentication:**
- Should be protected by external auth (JWT, API keys)
- The Rasa server supports JWT authentication (`--jwt-secret`)
- Alternatively, use reverse proxy authentication

**Sources:** [rasa/core/channels/facebook.py]() (Facebook security)

---

## Error Handling and Resilience

### Common Error Scenarios

| Error Condition | Channel Behavior | HTTP Response |
|----------------|------------------|---------------|
| Invalid message format | Log warning, skip message | 200 OK (to prevent retries) |
| Missing sender ID | Return error | 400 Bad Request |
| Agent not loaded | Return error response | 409 Conflict |
| Processing timeout | Log error, return timeout | 408 Request Timeout |
| Output channel send failure | Log error, continue | 200 OK (message accepted) |

### Async Processing with Callback URL

Channels support asynchronous processing via callback URLs:

```mermaid
sequenceDiagram
    participant Client
    participant Webhook
    participant Processor
    participant Callback
    
    Client->>Webhook: POST /webhook?callback_url=https://...
    Webhook-->>Client: 204 No Content (immediate)
    
    Note over Webhook: Processing continues<br/>in background
    
    Webhook->>Processor: Process message async
    Processor->>Processor: Handle message
    Processor-->>Webhook: Results
    
    Webhook->>Callback: POST results to callback URL
    Callback-->>Webhook: 200 OK
```

**Benefits:**
- Prevents timeout on long-running operations
- Allows client to continue without blocking
- Results delivered when ready

**Sources:** [rasa/server.py:529-588]() (`async_if_callback_url` decorator)

---

## Integration with Server Components

### Server Startup Flow

```mermaid
graph TD
    Start["rasa run"]
    
    LoadModel["Load trained model<br/>Create Agent"]
    
    ParseCreds["Parse credentials.yml"]
    
    CreateChannels["create_http_input_channels()"]
    
    CreateApp["create_app()<br/>Initialize Sanic"]
    
    RegisterChannels["channel.register()<br/>Mount webhooks"]
    
    StartServer["Start Sanic server<br/>Listen on port"]
    
    Ready["Server ready<br/>Accept connections"]
    
    Start --> LoadModel
    LoadModel --> ParseCreds
    ParseCreds --> CreateChannels
    CreateChannels --> CreateApp
    CreateApp --> RegisterChannels
    RegisterChannels --> StartServer
    StartServer --> Ready
```

**Sources:** [rasa/core/run.py](), [rasa/server.py:640-689]() (`create_app`), [tests/conftest.py:488-505]()

---

## Testing Input Channels

### Testing Strategies

**Unit Testing:**
- Test channel instantiation from credentials
- Test message parsing and formatting
- Mock external platform APIs

**Integration Testing:**
- Test full message flow through channel
- Verify webhook responses
- Test error handling

**Example Test Pattern:**

```python
# Conceptual pattern from test files
async def test_rest_channel():
    # Create channel
    channel = RestInput()
    
    # Create test app
    app = Sanic("test")
    
    # Register channel
    channel.register([channel], app, "/webhooks/")
    
    # Test webhook
    request, response = await app.asgi_client.post(
        "/webhooks/rest/webhook",
        json={"sender": "test", "message": "hello"}
    )
    
    assert response.status == 200
    assert len(response.json) > 0  # Bot responded
```

**Sources:** [tests/test_server.py](), [tests/conftest.py:488-512]()

---

## Summary

Input channels are the bridge between external messaging platforms and Rasa's conversation engine. Key takeaways:

1. **Standardized Interface:** All channels implement `InputChannel` and provide `OutputChannel` for responses
2. **Flexible Configuration:** Channels are configured via `credentials.yml` and loaded dynamically
3. **Built-in Support:** Rasa includes channels for Facebook, Slack, REST, and other platforms
4. **Extensible:** Custom channels can be created by implementing the base interface
5. **Message Flow:** External message → Channel → UserMessage → Agent → MessageProcessor → Response → OutputChannel → Platform
6. **Security:** Each channel implements platform-specific verification and authentication
7. **Testing:** `CollectingOutputChannel` and REST channel provide testing capabilities

The input channel system enables Rasa to be deployed across any messaging platform while maintaining a consistent internal processing pipeline.

**Sources:** [rasa/core/channels/]() (all channel implementations), [rasa/core/run.py:40-81](), [rasa/server.py](), [rasa/core/processor.py]()

---

# Page: Development Infrastructure

# Development Infrastructure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/automatic-pr-update.yml](.github/workflows/automatic-pr-update.yml)
- [.github/workflows/ci-docs-tests.yml](.github/workflows/ci-docs-tests.yml)
- [.github/workflows/ci-github-actions.yml](.github/workflows/ci-github-actions.yml)
- [.github/workflows/ci-model-regression-on-schedule.yml](.github/workflows/ci-model-regression-on-schedule.yml)
- [.github/workflows/ci-model-regression.yml](.github/workflows/ci-model-regression.yml)
- [.github/workflows/continous-integration.yml](.github/workflows/continous-integration.yml)
- [.github/workflows/dependabot-batch-updater.yml](.github/workflows/dependabot-batch-updater.yml)
- [.github/workflows/documentation.yml](.github/workflows/documentation.yml)
- [.github/workflows/nightly_release.yml](.github/workflows/nightly_release.yml)
- [.github/workflows/rasa-install-cron-check.yml](.github/workflows/rasa-install-cron-check.yml)
- [.github/workflows/security-scans.yml](.github/workflows/security-scans.yml)
- [.github/workflows/spellcheck.yml](.github/workflows/spellcheck.yml)
- [CHANGELOG.mdx](CHANGELOG.mdx)
- [LICENSE.txt](LICENSE.txt)
- [Makefile](Makefile)
- [NOTICE](NOTICE)
- [README.md](README.md)
- [poetry.lock](poetry.lock)
- [pyproject.toml](pyproject.toml)
- [rasa/version.py](rasa/version.py)
- [scripts/prepare_nightly_release.py](scripts/prepare_nightly_release.py)
- [scripts/release.py](scripts/release.py)

</details>



## Purpose and Scope

This document describes the development infrastructure for Rasa Open Source, including the build system, dependency management, CI/CD pipeline, testing infrastructure, release processes, and development tooling. This covers the technical systems that enable development, testing, and deployment of Rasa, but not the runtime architecture or training systems themselves.

For information about the runtime server and deployment configurations, see [Server Deployment](#7.1). For training workflows and model evaluation, see [Training and Evaluation](#5). For the CLI commands used during development, see [Command Line Interface](#8.4).

---

## Build System and Dependencies

### Poetry-Based Dependency Management

Rasa uses Poetry for package and dependency management. The project configuration is centralized in [pyproject.toml:1-345]().

**Core Configuration Files:**

```mermaid
graph LR
    pyproject["pyproject.toml<br/>Project metadata<br/>Dependencies<br/>Tool configs"]
    poetrylock["poetry.lock<br/>Locked versions<br/>Dependency graph"]
    versionpy["rasa/version.py<br/>__version__ = '3.6.21'"]
    poetryversion[".github/poetry_version.txt<br/>Poetry version constraint"]
    
    pyproject -->|generates| poetrylock
    pyproject -->|references| versionpy
    poetryversion -->|used by| CI["CI/CD workflows"]
    poetrylock -->|used by| CI
```

**Major Dependency Groups:**

| Group | Key Packages | Configuration |
|-------|-------------|---------------|
| **Core ML** | `tensorflow`, `tensorflow-text`, `tensorflow_hub`, `scikit-learn`, `scipy`, `numpy` | Platform-specific versions ([pyproject.toml:179-207]()) |
| **NLU Optional** | `spacy`, `transformers`, `sentencepiece`, `jieba` | `extras=['full']` or individual extras ([pyproject.toml:222-227]()) |
| **Web Framework** | `sanic ~21.12`, `sanic-cors`, `sanic-jwt`, `sanic-routing` | Required ([pyproject.toml:118-122]()) |
| **Persistence** | `redis >=4.5.3`, `SQLAlchemy >=1.4.0`, `pymongo >=3.8` | Required ([pyproject.toml:97-303]()) |
| **Messaging** | `confluent-kafka >=1.9.2`, `aio-pika >=6.7.1` | Required ([pyproject.toml:149-152]()) |
| **Development** | `pytest`, `black`, `ruff`, `mypy`, `bandit`, `towncrier` | Dev dependencies ([pyproject.toml:308-344]()) |

**Platform-Specific TensorFlow Variants:**

```mermaid
graph TB
    subgraph "TensorFlow Selection"
        Platform{"Platform?"}
        
        Platform -->|"Linux x86_64"| TF_Linux["tensorflow==2.12.0"]
        Platform -->|"Linux ARM64"| TF_ARM["tensorflow-cpu-aws==2.12.0"]
        Platform -->|"macOS Intel"| TF_macOS["tensorflow==2.12.0"]
        Platform -->|"macOS M1/M2"| TF_macOS_ARM["tensorflow-macos==2.12.0"]
        Platform -->|"Windows"| TF_Win["tensorflow-intel==2.12.0"]
        
        TF_macOS_ARM -.->|"optional extras=['metal']"| TF_Metal["tensorflow-metal==0.8.0<br/>GPU acceleration"]
    end
    
    subgraph "Marker Conditions"
        TF_Linux -->|"sys_platform == 'linux'"| Markers1
        TF_ARM -->|"platform_machine in ['arm64', 'aarch64']"| Markers1
        TF_macOS_ARM -->|"sys_platform == 'darwin' and platform_machine == 'arm64'"| Markers1
        TF_Win -->|"sys_platform == 'win32'"| Markers1
    end
```

The platform-specific dependencies are defined in [pyproject.toml:250-278](). Poetry automatically selects the correct variant based on environment markers.

**Installation Targets:**

```makefile
# From Makefile:65-74
install:
    poetry run python -m pip install -U pip
    poetry install

install-full: install-mitie
    poetry install -E full
```

The `install-full` target installs all optional dependencies including spacy, transformers, and jieba.

**Sources:** [pyproject.toml:1-345](), [poetry.lock:1-575](), [Makefile:65-74]()

---

### Tool Configurations

[pyproject.toml:5-88]() configures all development tools:

**Code Formatting (Black):**
```toml
[tool.black]
line-length = 88
target-version = ["py38", "py39", "py310"]
exclude = "((.eggs | .git | .pytest_cache | build | dist))"
```

**Linting (Ruff):**
```toml
[tool.ruff]
line-length = 88
select = ["D", "E", "F", "W", "RUF"]
ignore = ["D100", "D104", "D105", "RUF001", "RUF002", "RUF003", "RUF005"]

[tool.ruff.pydocstyle]
convention = "google"
```

**Type Checking (MyPy):**
```toml
[tool.mypy]
disallow_untyped_calls = true
disallow_incomplete_defs = true
disallow_untyped_defs = true
disallow_untyped_decorators = true
warn_redundant_casts = true
warn_unused_ignores = true
```

**Testing (Pytest):**
```toml
[tool.pytest.ini_options]
markers = [
    "category_cli",
    "category_core_featurizers",
    "category_policies",
    "category_nlu_featurizers",
    "category_nlu_predictors",
    "category_full_model_training",
    "category_other_unit_tests",
    "category_performance",
    "flaky"
]
timeout = 60
asyncio_mode = "auto"
```

**Sources:** [pyproject.toml:5-88](), [pyproject.toml:240-248]()

---

## CI/CD Pipeline Architecture

### GitHub Actions Workflow Structure

```mermaid
graph TB
    subgraph "Entry Points"
        Push["Push to main/tags"]
        PR["Pull Request"]
        Schedule["Scheduled (cron)"]
    end
    
    subgraph "Main CI Workflow"
        Changes["changes job<br/>.github/workflows/continous-integration.yml:45-84<br/>Detect file changes via dorny/paths-filter"]
        
        Changes --> FilterDecision{"Files changed?"}
        
        FilterDecision -->|"backend=true"| Quality["quality job<br/>- Ruff, Black linting<br/>- MyPy type checking<br/>- Docstring validation<br/>- Bandit security scan"]
        
        FilterDecision -->|"backend=true"| TestMatrix["test job<br/>Matrix:<br/>- Python 3.8, 3.9, 3.10<br/>- Ubuntu, Windows<br/>- 8 test categories<br/>Parallel execution"]
        
        FilterDecision -->|"docs=true"| DocWait["wait_for_docs_tests<br/>Waits for separate<br/>doc workflow completion"]
        
        FilterDecision -->|"backend=true"| Integration["integration_test job<br/>Docker services:<br/>redis, postgres, mongo<br/>kafka, rabbitmq"]
    end
    
    subgraph "Test Categories"
        TestMatrix --> CLI["test-cli"]
        TestMatrix --> CoreFeat["test-core-featurizers"]
        TestMatrix --> Policies["test-policies"]
        TestMatrix --> NLUFeat["test-nlu-featurizers"]
        TestMatrix --> NLUPred["test-nlu-predictors"]
        TestMatrix --> FullModel["test-full-model-training"]
        TestMatrix --> Other["test-other-unit-tests"]
        TestMatrix --> Perf["test-performance"]
    end
    
    subgraph "Coverage"
        CLI --> Coverage["Coverage Upload<br/>CodeClimate reporting"]
        CoreFeat --> Coverage
        Policies --> Coverage
        NLUFeat --> Coverage
        NLUPred --> Coverage
        FullModel --> Coverage
        Other --> Coverage
        Perf --> Coverage
    end
    
    Push --> Changes
    PR --> Changes
```

**Workflow File:** [.github/workflows/continous-integration.yml:1-1077]()

**Concurrency Control:**

[.github/workflows/continous-integration.yml:11-13]() prevents duplicate runs:
```yaml
concurrency:
  group: continous-integration-${{ github.ref }}
  cancel-in-progress: true
```

**Change Detection:**

The `changes` job uses [.github/change_filters.yml]() to determine which tests to run:
- `backend`: Triggers when `rasa/**`, `tests/**`, `pyproject.toml`, etc. are modified
- `docker`: Triggers on `docker/**` changes
- `docs`: Triggers on `docs/**` changes

**Sources:** [.github/workflows/continous-integration.yml:1-1077]()

---

### Test Infrastructure

**Test Execution Flow:**

```mermaid
sequenceDiagram
    participant GH as GitHub Actions
    participant Setup as Setup Environment
    participant Poetry as Poetry/Cache
    participant PrepTests as Prepare Tests
    participant Pytest as pytest
    participant Coverage as Coverage
    
    GH->>Setup: actions/setup-python@...
    Setup->>Setup: Python 3.8/3.9/3.10
    
    GH->>Poetry: Read poetry version<br/>scripts/poetry-version.sh
    Poetry->>Poetry: Install Poetry via snok/install-poetry
    Poetry->>Poetry: Load cache (.venv)<br/>actions/cache@...
    
    alt Cache miss or label: clear-poetry-cache
        Poetry->>Poetry: python -m venv create .venv
        Poetry->>Poetry: poetry install-full
    end
    
    Poetry->>PrepTests: Prepare test data
    
    alt NLU tests
        PrepTests->>PrepTests: make prepare-spacy<br/>Download en_core_web_md, de_core_news_sm
        PrepTests->>PrepTests: make prepare-mitie<br/>Download MITIE model
        PrepTests->>PrepTests: make prepare-transformers<br/>Download HF models
    end
    
    PrepTests->>Pytest: make test-{category}<br/>PYTEST_MARKER="category_X and (not flaky)"
    
    Pytest->>Pytest: OMP_NUM_THREADS=1<br/>TF_CPP_MIN_LOG_LEVEL=2<br/>TRANSFORMERS_OFFLINE=1
    
    Pytest->>Pytest: pytest tests -n $(JOBS)<br/>--dist loadscope<br/>-m "$(PYTEST_MARKER)"<br/>--cov rasa
    
    Pytest->>Coverage: Store .coverage.{category}
    Coverage->>Coverage: Upload to CodeClimate
```

**Test Categories and Execution:**

| Category | Pytest Marker | Additional Setup | Make Target |
|----------|---------------|------------------|-------------|
| CLI | `category_cli and (not flaky)` | None | `test-cli` |
| Core Featurizers | `category_core_featurizers and (not flaky)` | None | `test-core-featurizers` |
| Policies | `category_policies and (not flaky)` | None | `test-policies` |
| NLU Featurizers | `category_nlu_featurizers and (not flaky)` | spacy, mitie, transformers | `test-nlu-featurizers` |
| NLU Predictors | `category_nlu_predictors and (not flaky)` | spacy, mitie | `test-nlu-predictors` |
| Full Model Training | `category_full_model_training and (not flaky)` | spacy, mitie, transformers | `test-full-model-training` |
| Other Unit Tests | `category_other_unit_tests and (not flaky)` | spacy, mitie | `test-other-unit-tests` |
| Performance | `category_performance and (not flaky)` | None | `test-performance` |
| Flaky Tests | `flaky` | spacy, mitie | `test-flaky` |

**Test Execution Configuration:**

[Makefile:141-197]() defines the test execution:
```makefile
test: clean
    OMP_NUM_THREADS=1 TF_CPP_MIN_LOG_LEVEL=2 poetry run pytest tests \
        -n $(JOBS) --dist loadscope --cov rasa \
        --ignore $(INTEGRATION_TEST_FOLDER)

test-marker: clean
    TRANSFORMERS_OFFLINE=1 OMP_NUM_THREADS=1 TF_CPP_MIN_LOG_LEVEL=2 \
        poetry run pytest tests -n $(JOBS) --dist loadscope \
        -m "$(PYTEST_MARKER)" --cov rasa \
        --ignore $(INTEGRATION_TEST_FOLDER) $(DD_ARGS)
```

Environment variables:
- `OMP_NUM_THREADS=1`: Limit OpenMP threads to avoid oversubscription
- `TF_CPP_MIN_LOG_LEVEL=2`: Suppress TensorFlow warnings
- `TRANSFORMERS_OFFLINE=1`: Use cached transformer models only
- `JOBS`: Number of parallel workers (defaults to 1, can be set via environment)
- `DD_ARGS`: Datadog tracing arguments (optional)

**Integration Testing:**

[Makefile:146-153]() runs integration tests with Docker services:
```makefile
test-integration:
    OMP_NUM_THREADS=1 TF_CPP_MIN_LOG_LEVEL=2 poetry run pytest \
        $(INTEGRATION_TEST_FOLDER) -n $(JOBS) \
        -m $(INTEGRATION_TEST_PYTEST_MARKERS) --dist loadgroup
```

Integration tests use `--dist loadgroup` to ensure tests in the same group run on the same worker (important for stateful external services).

**Sources:** [.github/workflows/continous-integration.yml:232-409](), [Makefile:141-197](), [pyproject.toml:240-248]()

---

### Model Regression Testing

**GPU-Based Regression Testing Architecture:**

```mermaid
graph TB
    subgraph "Trigger & Configuration"
        Trigger["PR with label:<br/>status:model-regression-tests<br/>OR<br/>Scheduled (weekly)"]
        Comment["PR Comment:<br/>/modeltest<br/>dataset: [...]<br/>config: [...]<br/>type: [nlu, core]"]
        
        Trigger --> ReadConfig["read_test_configuration job<br/>Parse configuration<br/>Generate matrix"]
        Comment --> ReadConfig
    end
    
    subgraph "Matrix Generation"
        ReadConfig --> DatasetRepo["Checkout dataset repo<br/>secrets.DATASET_REPOSITORY<br/>branch: main or specified"]
        DatasetRepo --> Gomplate["gomplate templating<br/>dataset_config_mapping.json<br/>→ JSON matrix"]
        Gomplate --> Matrix["Test Matrix:<br/>[{dataset, config, type, index_repetition}]"]
    end
    
    subgraph "Runner Deployment"
        Matrix --> CheckGPU{"GPU runner needed?"}
        CheckGPU -->|"Label: runner:gpu"| DeployGPU["deploy_runner_gpu job<br/>GKE cluster deployment"]
        
        DeployGPU --> TFVersion["Read TF version<br/>scripts/read_tensorflow_version.sh"]
        TFVersion --> CUDAConfig["Select CUDA/cuDNN<br/>.github/configs/tf-cuda.json"]
        CUDAConfig --> K8sDeploy["kubectl apply<br/>github-runner-$GITHUB_RUN_ID<br/>NUM_REPLICAS=min(matrix_length, 3)"]
    end
    
    subgraph "Test Execution"
        K8sDeploy --> GPUJob["model_regression_test_gpu<br/>runs-on: [self-hosted, gpu, ${{ github.run_id }}]"]
        
        GPUJob --> StartDD["Start Datadog Agent<br/>.github/scripts/start_dd_agent.sh<br/>NVML_INTERVAL_IN_SEC=1"]
        StartDD --> ValidateGPU[".github/scripts/validate_gpus.py<br/>Ensure GPUs available"]
        ValidateGPU --> Download["Download pretrained models<br/>.github/scripts/download_pretrained.py"]
        Download --> TrainTest["Train & Test:<br/>rasa train nlu/core<br/>rasa test nlu/core"]
        TrainTest --> PublishMetrics["Publish to Datadog<br/>Training/test time<br/>Performance metrics<br/>GPU utilization"]
    end
    
    subgraph "Reporting"
        PublishMetrics --> Compare["Compare vs baseline<br/>PERFORMANCE_DROP_THRESHOLD=-0.05"]
        Compare --> Report["Generate report.json<br/>Comment on PR"]
    end
```

**Configuration Format:**

Model regression tests are configured via PR comments:

```yaml
/modeltest
  dataset: [FormBot, ResponseSelector, HelpdeskBot, Hermit]
  config: ["DIET", "Sparse + BERT + DIET(seq) + ResponseSelector(t2t)"]
  type: [nlu, core]
  dataset_branch: main
```

**Matrix Generation Process:**

1. [.github/workflows/ci-model-regression.yml:46-54]() finds the comment with `body-includes: "^/modeltest"`
2. [.github/workflows/ci-model-regression.yml:96-109]() uses gomplate to transform configuration:
   ```bash
   matrix=$(gomplate \
     -d mapping=./dataset/dataset_config_mapping.json \
     -d github=https://api.github.com/repos/.../comments/... \
     -f .github/templates/model_regression_test_config_to_json.tmpl)
   ```
3. Outputs JSON array: `[{dataset, config, type, index_repetition}, ...]`

**GPU Runner Deployment:**

[.github/workflows/ci-model-regression.yml:158-240]() deploys ephemeral GPU runners:

1. Read TensorFlow version: `scripts/read_tensorflow_version.sh` parses `poetry.lock`
2. Select CUDA/cuDNN: [.github/configs/tf-cuda.json]() maps TF version → Docker image tag
3. Deploy to GKE: 
   ```yaml
   kubectl apply -f runner_deployment.yaml
   kubectl -n github-runner rollout status --timeout=15m \
       deployment/github-runner-$GITHUB_RUN_ID
   ```
4. Runners are labeled: `[self-hosted, gpu, "${{ github.run_id }}"]`

**Test Execution:**

[.github/workflows/ci-model-regression.yml:241-540]() runs tests on GPU runners:

```bash
# Environment
export LD_LIBRARY_PATH="/usr/local/cuda/extras/CUPTI/lib64:/usr/local/cuda/lib64:/usr/local/nvidia/lib:/usr/local/nvidia/lib64"

# Validate GPUs
poetry run python .github/scripts/validate_gpus.py

# Train
poetry run rasa train nlu -u "${DATASET_DIR}/${DATASET}/${TRAIN_DIR}" \
    -c "dataset/configs/${CONFIG}" --out "${DATASET_DIR}/models/${DATASET}/${CONFIG}"

# Test
poetry run rasa test nlu -u "${DATASET_DIR}/$DATASET/${TEST_DIR}" \
    -m "${DATASET_DIR}/models/$DATASET/$CONFIG" \
    --out "${{ github.workspace }}/results/$DATASET/$CONFIG"
```

**Datadog Integration:**

Tests publish metrics to Datadog:
- Training duration
- Test duration  
- Model performance (accuracy, precision, recall, F1)
- GPU utilization (via NVML every 1 second)
- Memory usage

Metrics are tagged with:
- `dataset_name`
- `config`
- `type` (nlu/core)
- `branch`
- `github_sha`
- `accelerator_type` (GPU/CPU)

**Sources:** [.github/workflows/ci-model-regression.yml:1-656](), [.github/workflows/ci-model-regression-on-schedule.yml:1-456]()

---

## Release Process

### Version Management

**Version Source of Truth:**

```mermaid
graph LR
    versionpy["rasa/version.py<br/>__version__ = '3.6.21'<br/>Single source of truth"]
    pyproject["pyproject.toml<br/>[tool.poetry]<br/>version = '3.6.21'"]
    changelog["CHANGELOG.mdx<br/>Generated by towncrier"]
    
    versionpy -->|"Written by<br/>scripts/release.py"| pyproject
    versionpy -->|"Used by<br/>rasa.__version__"| Runtime["Runtime code"]
    changelog -->|"Towncrier reads<br/>version from"| versionpy
```

[rasa/version.py:1-4]():
```python
# this file will automatically be changed,
# do not add anything but the version number here!
__version__ = "3.6.21"
```

**Semantic Versioning:**

Rasa follows [Semantic Versioning](https://semver.org/):
- **MAJOR**: Incompatible API changes or breaking changes
- **MINOR**: Backward-compatible functionality additions  
- **PATCH**: Backward-compatible bug fixes

Pre-release formats:
- Alpha: `X.Y.ZalphaW` (e.g., `3.7.0alpha1`)
- Release Candidate: `X.Y.ZrcW` (e.g., `3.7.0rc1`)

**Sources:** [rasa/version.py:1-4](), [pyproject.toml:10-23]()

---

### Release Script Workflow

```mermaid
flowchart TD
    Start["Developer runs:<br/>make release"] --> CheckDeps["Verify dependencies<br/>especially rasa-sdk version"]
    
    CheckDeps --> SelectVersion["Interactive version selection<br/>scripts/release.py<br/>- major/minor/patch<br/>- alpha/rc<br/>- explicit version"]
    
    SelectVersion --> BranchDecision{"Release type?"}
    
    BranchDecision -->|"Major/Minor"| CreateBranch["Create release branch:<br/>git checkout -b X.Y.x<br/>git push origin X.Y.x"]
    BranchDecision -->|"Patch"| CheckoutBranch["Checkout existing:<br/>git checkout X.Y.x"]
    
    CreateBranch --> UpdateSDK
    CheckoutBranch --> UpdateSDK
    
    UpdateSDK["Update pyproject.toml:<br/>rasa-sdk = '~X.Y.Z'<br/>poetry update"] --> GenerateChangelog["Generate changelog:<br/>poetry run towncrier<br/>--version X.Y.Z<br/>Collects ./changelog/*.md"]
    
    GenerateChangelog --> UpdateVersions["Update version files:<br/>- rasa/version.py<br/>- pyproject.toml"]
    
    UpdateVersions --> Commit["Git commit:<br/>'Prepare release X.Y.Z'<br/>git add rasa/version.py<br/>pyproject.toml CHANGELOG.mdx"]
    
    Commit --> CreatePR["Create PR:<br/>Against X.Y.x branch"]
    
    CreatePR --> Review["Code review"]
    Review --> Merge["Merge PR"]
    
    Merge --> Tag["Tag release:<br/>git checkout X.Y.x<br/>git pull<br/>git tag X.Y.Z -m 'next release'<br/>git push origin X.Y.Z --tags"]
    
    Tag --> GHActions["GitHub Actions triggered"]
    
    subgraph "Automated Build & Deploy"
        GHActions --> CopyKeys["Copy telemetry keys:<br/>./scripts/write_keys_file.sh<br/>RASA_TELEMETRY_WRITE_KEY<br/>RASA_EXCEPTION_WRITE_KEY"]
        CopyKeys --> BuildPython["Build Python package:<br/>poetry build"]
        BuildPython --> PublishPyPI["Publish to PyPI:<br/>GCP Artifact Registry"]
        
        GHActions --> BuildDocker["Build Docker images:<br/>docker buildx bake<br/>--platform linux/amd64,linux/arm64"]
        BuildDocker --> PublishDocker["Publish to registries:<br/>- Docker Hub<br/>- GCP Artifact Registry"]
        
        PublishPyPI --> SlackNotify["Post to Slack:<br/>#product channel"]
        PublishDocker --> SlackNotify
    end
```

**Release Script:** [scripts/release.py:1-380]()

Key functions:
- `parse_next_version()`: Parses version input (major/minor/micro/alpha/rc or explicit version)
- `generate_changelog()`: Runs towncrier to collect changelog entries from `./changelog/`
- `write_version_file()`: Updates [rasa/version.py:1-4]()
- `write_version_to_pyproject()`: Updates [pyproject.toml:10-12]()

**Towncrier Configuration:**

[pyproject.toml:29-67]() configures changelog generation:
```toml
[tool.towncrier]
package = "rasa"
filename = "CHANGELOG.mdx"
directory = "./changelog"
template = "./changelog/_template.md.jinja2"
title_format = "## [{version}] - {project_date}"
issue_format = "[#{issue}](https://github.com/rasahq/rasa/issues/{issue})"

[[tool.towncrier.type]]
directory = "removal"
name = "Deprecations and Removals"

[[tool.towncrier.type]]
directory = "feature"
name = "Features"

[[tool.towncrier.type]]
directory = "bugfix"
name = "Bugfixes"
```

Changelog entries are markdown files in subdirectories:
- `./changelog/removal/` - Deprecations and removals
- `./changelog/feature/` - New features
- `./changelog/improvement/` - Improvements
- `./changelog/bugfix/` - Bug fixes
- `./changelog/doc/` - Documentation changes
- `./changelog/misc/` - Miscellaneous internal changes

**Release Automation:**

When a tag is pushed, [.github/workflows/continous-integration.yml:1-1077]() triggers deployment jobs that:
1. Copy telemetry/exception keys via `scripts/write_keys_file.sh`
2. Build with `poetry build`
3. Publish to PyPI via GCP Artifact Registry
4. Build multi-platform Docker images
5. Publish Docker images to Docker Hub and GCP Artifact Registry
6. Post notification to Slack `#product` channel

**Sources:** [scripts/release.py:1-380](), [pyproject.toml:29-67](), [Makefile:231-232]()

---

### Nightly Builds

```mermaid
flowchart TD
    Cron["Schedule: 0 1 * * 1-5<br/>(1am weekdays)"] --> TagJob["run_script_and_tag_nightly_release"]
    
    TagJob --> GetVersion["Read version from rasa/version.py:<br/>import rasa.version<br/>__version__"]
    GetVersion --> ComposeTag["Compose nightly tag:<br/>X.Y.Z.devYYYYMMDD<br/>e.g., 3.6.21.dev20250115"]
    
    ComposeTag --> CreateTag["Create and push tag:<br/>git tag -a $TAG<br/>-m 'This is an internal development build'<br/>git push origin $TAG --tags"]
    
    CreateTag --> DeployJob["deploy job<br/>needs: run_script_and_tag_nightly_release"]
    CreateTag --> DockerJob["docker job<br/>needs: run_script_and_tag_nightly_release"]
    
    DeployJob --> ModifyPackage["scripts/prepare_nightly_release.py<br/>- name: 'rasa-nightly'<br/>- version: X.Y.Z.devYYYYMMDD<br/>- packages: [{'include': 'rasa'}]"]
    ModifyPackage --> BuildPython["poetry build"]
    BuildPython --> PublishNightly["Publish to GCP Artifact Registry:<br/>europe-west3-python.pkg.dev/rasa-releases/rasa/<br/>Package: rasa-nightly"]
    
    DockerJob --> BuildDockerNightly["docker buildx bake<br/>Multi-platform:<br/>linux/amd64, linux/arm64"]
    BuildDockerNightly --> PublishDockerDev["Publish to DEV_REGISTRY:<br/>europe-west3-docker.pkg.dev/rasa-ci-cd/rasa/<br/>Tags: X.Y.Z.devYYYYMMDD,<br/>X.Y.Z.devYYYYMMDD-full"]
```

**Nightly Schedule:** [.github/workflows/nightly_release.yml:3-6]()
```yaml
on:
  schedule:
    - cron: 0 1 * * 1-5  # 1am UTC, Monday-Friday
  workflow_dispatch:  # Also manually triggerable
```

**Tag Composition:**

[.github/workflows/nightly_release.yml:27-42]() creates nightly tags:
```bash
DATE=$(date +'%Y%m%d')
LATEST_RASA_MINOR=$(python -c "import sys; sys.path.append('rasa'); from rasa.version import __version__; print(__version__)")
GH_TAG=${LATEST_RASA_MINOR}.dev${DATE}
# Example: 3.6.21.dev20250115
```

**Package Modification:**

[scripts/prepare_nightly_release.py:34-64]() modifies package metadata:
```python
data = toml.load(pyproject_file)
data["tool"]["poetry"]["name"] = "rasa-nightly"
data["tool"]["poetry"]["version"] = str(version)  # X.Y.Z.devYYYYMMDD
data["tool"]["poetry"]["packages"] = [{"include": "rasa"}]
```

This creates a separate PyPI package `rasa-nightly` that users can install to test the latest development version:
```bash
pip install rasa-nightly
```

**Docker Images:**

Nightly Docker images are published to the dev registry:
- `europe-west3-docker.pkg.dev/rasa-ci-cd/rasa:X.Y.Z.devYYYYMMDD`
- `europe-west3-docker.pkg.dev/rasa-ci-cd/rasa:X.Y.Z.devYYYYMMDD-full`

**Sources:** [.github/workflows/nightly_release.yml:1-199](), [scripts/prepare_nightly_release.py:1-93]()

---

## Documentation Infrastructure

### Documentation Build Pipeline

```mermaid
graph TB
    subgraph "Source Files"
        MDX["docs/docs/**/*.mdx<br/>Markdown with JSX"]
        Static["docs/static/<br/>Images, OpenAPI specs"]
        Config["docs/docusaurus.config.js<br/>Site configuration"]
        Templates["docs/src/<br/>React components"]
    end
    
    subgraph "Pre-build Phase"
        Poetry["Install Python deps:<br/>poetry install"]
        Yarn["Install Node deps:<br/>cd docs && yarn install"]
        PreBuildScript["poetry run yarn pre-build<br/>Generate API docs<br/>Process templates"]
    end
    
    subgraph "Build Phase"
        Docusaurus["yarn build<br/>Docusaurus compiler<br/>Node.js 12.x"]
        Versioning["Version handling:<br/>Current + tagged versions"]
    end
    
    subgraph "Output"
        StaticSite["docs/build/<br/>Static HTML/CSS/JS<br/>Optimized bundles"]
        DocBranch["documentation branch<br/>Git repository"]
    end
    
    subgraph "Deployment"
        PushScript["./scripts/push_docs_to_branch.sh<br/>Force push to documentation branch"]
        Netlify["Netlify<br/>Listens to documentation branch<br/>Auto-deploys to docs.rasa.com"]
    end
    
    MDX --> PreBuildScript
    Static --> PreBuildScript
    Config --> PreBuildScript
    Templates --> PreBuildScript
    Poetry --> PreBuildScript
    Yarn --> PreBuildScript
    
    PreBuildScript --> Docusaurus
    Docusaurus --> Versioning
    Versioning --> StaticSite
    StaticSite --> PushScript
    PushScript --> DocBranch
    DocBranch --> Netlify
```

**Documentation Workflow:** [.github/workflows/documentation.yml:1-241]()

**Trigger Conditions:**

[.github/workflows/documentation.yml:60-99]() evaluates whether to build docs:

1. For tag builds:
   ```bash
   git describe --tags --match="3.6.[0-9]*" --abbrev=0 HEAD
   python scripts/evaluate_release_tag.py $TAG_NAME
   # Only builds if tag version >= latest tagged version
   ```

2. For `main` branch: Always builds

3. For pull requests: Preview only (if not from fork)

**Prebuild Phase:**

[.github/workflows/documentation.yml:101-189]() runs prebuild:
```yaml
- name: Install Dependencies
  run: make install install-docs

- name: Pre-build Docs
  run: make prepare-docs

- name: Push docs to documentation branch
  run: ./scripts/push_docs_to_branch.sh
```

[Makefile:216-217]():
```makefile
prepare-docs:
    cd docs/ && poetry run yarn pre-build
```

**Documentation Branch Push:**

[.github/workflows/documentation.yml:164-178]() pushes to the `documentation` branch:
```bash
eval "$(ssh-agent -s)"
echo "$GH_DOCS_WRITE_KEY" > $TMP_SSH_KEY_PATH
ssh-add $TMP_SSH_KEY_PATH

git config --global user.email "builds@github-ci.com"
git config --global user.name "GitHub CI"
git remote set-url --push origin "git@github.com:${{github.repository}}"

./scripts/push_docs_to_branch.sh
```

**Netlify Deployment:**

Netlify is configured to:
1. Watch the `documentation` branch
2. Automatically rebuild and deploy on any push
3. Serve at `docs.rasa.com`

**Pull Request Previews:**

[.github/workflows/documentation.yml:190-237]() creates preview deployments:
```makefile
preview-docs:
    cd docs/ && yarn build && yarn deploy-preview \
        --alias=${PULL_REQUEST_NUMBER} \
        --message="Preview for Pull Request #${PULL_REQUEST_NUMBER}"
```

**Documentation Commands:**

[Makefile:216-229]():
```makefile
prepare-docs:
    cd docs/ && poetry run yarn pre-build

docs: prepare-docs
    cd docs/ && yarn build

livedocs:
    cd docs/ && poetry run yarn start

test-docs: generate-pending-changelog docs
    poetry run pytest tests/docs/*

lint-docs: generate-pending-changelog docs
    cd docs/ && yarn mdx-lint
```

**Sources:** [.github/workflows/documentation.yml:1-241](), [Makefile:216-229]()

---

## Development Tools

### Code Quality Toolchain

```mermaid
graph TB
    subgraph "Formatting"
        Black["black<br/>Opinionated formatter<br/>Line length: 88<br/>Target: py38-py310"]
    end
    
    subgraph "Linting"
        Ruff["ruff<br/>Fast Python linter<br/>Rules: D, E, F, W, RUF<br/>Google docstring convention"]
        DocstringLint["lint_python_docstrings.sh<br/>Check docstring changes<br/>against target branch"]
    end
    
    subgraph "Type Checking"
        MyPy["mypy<br/>Static type checker<br/>Strict mode enabled<br/>disallow_untyped_defs"]
    end
    
    subgraph "Security Scanning"
        Bandit["bandit<br/>Security issue detection<br/>Python code scanner<br/>Config: pyproject.toml"]
        Trivy["trivy<br/>Secret detection<br/>Hardcoded credentials<br/>Always runs on PRs"]
    end
    
    Code["Python Source Code<br/>rasa/**/*.py<br/>tests/**/*.py"] --> Black
    Code --> Ruff
    Code --> DocstringLint
    Code --> MyPy
    Code --> Bandit
    Code --> Trivy
    
    Black --> FormattedCode["Formatted Code<br/>Auto-fix available"]
    Ruff --> LintReport["Lint Report<br/>Errors, Warnings"]
    DocstringLint --> DocReport["Docstring Report<br/>Changed files only"]
    MyPy --> TypeReport["Type Report<br/>Type errors"]
    Bandit --> SecurityReport["Security Report<br/>Severity: Medium-High"]
    Trivy --> SecretReport["Secret Report<br/>Blocks merge if found"]
```

**Formatting with Black:**

[pyproject.toml:5-8]() configures Black:
```toml
[tool.black]
line-length = 88
target-version = ["py38", "py39", "py310"]
exclude = "((.eggs | .git | .pytest_cache | build | dist))"
```

[Makefile:79-82]():
```makefile
formatter:
    poetry run black rasa tests
```

**Linting with Ruff:**

[pyproject.toml:85-88]() configures Ruff:
```toml
[tool.ruff]
line-length = 88
select = ["D", "E", "F", "W", "RUF"]
ignore = ["D100", "D104", "D105", "RUF001", "RUF002", "RUF003", "RUF005"]
```

Rule categories:
- **D**: Docstring conventions (pydocstyle)
- **E**: PEP 8 errors
- **F**: PyFlakes errors
- **W**: PEP 8 warnings
- **RUF**: Ruff-specific rules

[Makefile:84-93]():
```makefile
lint:
    poetry run ruff check rasa tests --ignore D
    poetry run black --check rasa tests
    make lint-docstrings

lint-docstrings:
    ./scripts/lint_python_docstrings.sh $(BRANCH)
```

**Type Checking with MyPy:**

[pyproject.toml:69-80]() configures MyPy:
```toml
[tool.mypy]
mypy_path = "./stubs"
ignore_missing_imports = true
show_error_codes = true
warn_redundant_casts = true
warn_unused_ignores = true
disallow_untyped_calls = true
disallow_incomplete_defs = true
disallow_untyped_defs = true
disallow_untyped_decorators = true
```

[Makefile:101-102]():
```makefile
types:
    poetry run mypy rasa
```

**Security Scanning with Bandit:**

[pyproject.toml:82-83]() configures Bandit:
```toml
[tool.bandit]
skips = ["B104", "B301"]
```

[Makefile:98-99]():
```makefile
lint-security:
    poetry run bandit -ll -ii -r --config pyproject.toml rasa/*
```

**Secret Detection with Trivy:**

[.github/workflows/security-scans.yml:27-73]() runs Trivy on every PR:
```yaml
- name: Run Trivy vulnerability scanner
  uses: aquasecurity/trivy-action@...
  with:
    format: 'table'
    scan-type: 'fs'
    exit-code: '1'
    scanners: 'secret'

- name: Alert on secret finding
  if: steps.trivy.outcome == 'failure'
  uses: slackapi/slack-github-action@...
  # Posts to SLACK_CODESECURITY_WEBHOOK
```

False positives can be suppressed in [trivy-secret.yaml]().

**Combined Static Checks:**

[Makefile:104]():
```makefile
static-checks: lint lint-security types
```

**Sources:** [pyproject.toml:5-88](), [Makefile:79-104](), [.github/workflows/security-scans.yml:1-132]()

---

### Pre-commit Hooks

Developers can optionally set up pre-commit hooks for automatic formatting:

[README.md:292-294]():
```bash
pip install pre-commit
pre-commit install
```

This installs a git hook that runs Black on every commit automatically.

**Sources:** [README.md:292-294]()

---

## Build Artifacts

### Python Package

**Package Structure:**

```mermaid
graph TB
    subgraph "Package Metadata"
        Name["name = 'rasa'<br/>(or 'rasa-nightly')"]
        Version["version = 'X.Y.Z'"]
        Authors["authors = ['Rasa Technologies GmbH']"]
        License["license = 'Apache-2.0'"]
    end
    
    subgraph "Package Contents"
        Code["rasa/**/*.py<br/>Source code"]
        CLI["rasa.__main__:main<br/>CLI entry point"]
        Includes["Additional files:<br/>- LICENSE.txt<br/>- README.md<br/>- default_config.yml<br/>- visualization.html<br/>- schemas/*<br/>- keys/"]
    end
    
    subgraph "Build Outputs"
        Wheel["dist/rasa-X.Y.Z-py3-none-any.whl<br/>Binary distribution"]
        SDist["dist/rasa-X.Y.Z.tar.gz<br/>Source distribution"]
    end
    
    subgraph "Publication"
        PyPI["PyPI<br/>pip install rasa"]
        GCPRegistry["GCP Artifact Registry<br/>europe-west3-python.pkg.dev"]
    end
    
    Name --> BuildCommand["poetry build"]
    Version --> BuildCommand
    Authors --> BuildCommand
    License --> BuildCommand
    Code --> BuildCommand
    CLI --> BuildCommand
    Includes --> BuildCommand
    
    BuildCommand --> Wheel
    BuildCommand --> SDist
    
    Wheel --> PyPI
    SDist --> PyPI
    Wheel --> GCPRegistry
    SDist --> GCPRegistry
```

**Package Configuration:**

[pyproject.toml:10-23]():
```toml
[tool.poetry]
name = "rasa"
version = "3.6.21"
description = "Open source machine learning framework to automate text- and voice-based conversations..."
authors = ["Rasa Technologies GmbH <hi@rasa.com>"]
maintainers = ["Tom Bocklisch <tom@rasa.com>"]
homepage = "https://rasa.com"
repository = "https://github.com/rasahq/rasa"
documentation = "https://rasa.com/docs"
license = "Apache-2.0"
```

**Included Files:**

[pyproject.toml:21]():
```toml
include = [
    "LICENSE.txt",
    "README.md",
    "rasa/shared/core/training_data/visualization.html",
    "rasa/cli/default_config.yml",
    "rasa/shared/importers/*",
    "rasa/utils/schemas/*",
    "rasa/keys"
]
```

**CLI Entry Point:**

[pyproject.toml:230-231]():
```toml
[tool.poetry.scripts]
rasa = "rasa.__main__:main"
```

This creates the `rasa` command that invokes [rasa/__main__.py]().

**Build Process:**

```bash
poetry build
# Creates:
# - dist/rasa-3.6.21-py3-none-any.whl
# - dist/rasa-3.6.21.tar.gz
```

**Telemetry Keys:**

For release builds, [scripts/write_keys_file.sh]() embeds telemetry keys:
```bash
./scripts/write_keys_file.sh
# Creates rasa/keys with:
# - RASA_TELEMETRY_WRITE_KEY
# - RASA_EXCEPTION_WRITE_KEY
```

**Sources:** [pyproject.toml:10-231]()

---

### Docker Images

**Docker Image Build System:**

```mermaid
graph TB
    subgraph "Base Layers"
        UbuntuBase["ubuntu:22.04<br/>System packages:<br/>python3.10, build-essential<br/>libpq-dev, etc."]
        
        UbuntuBase --> BasePoetry["rasa:base-poetry<br/>+ Poetry installation<br/>+ Poetry config"]
        
        BasePoetry --> BaseBuilder["rasa:base-builder<br/>+ Development dependencies<br/>+ Build tools"]
    end
    
    subgraph "Application Images"
        BaseBuilder --> Default["rasa:default<br/>+ rasa package installed<br/>+ Production dependencies<br/>ENTRYPOINT: rasa<br/>Platforms: linux/amd64, linux/arm64"]
        
        Default --> FullImage["rasa:default-full<br/>+ extras=[full]<br/>+ spacy models<br/>+ transformer models"]
    end
    
    subgraph "Specialized Images"
        Default --> SpacyEn["rasa:base-spacy-en<br/>+ en_core_web_md"]
        Default --> SpacyDe["rasa:base-spacy-de<br/>+ de_core_news_sm"]
        Default --> MitieEn["rasa:base-mitie-en<br/>+ MITIE English model"]
    end
    
    subgraph "Development Image"
        BaseBuilder --> LocalDev["rasa:localdev<br/>Alias for base-builder<br/>For local development"]
    end
```

**Build Configuration:**

Rasa uses Docker Buildx with custom bake files ([docker/docker-bake.hcl]()) for multi-platform builds.

[Makefile:234-243]():
```makefile
build-docker:
    export IMAGE_NAME=rasa && \
    docker buildx use default && \
    docker buildx bake --set default.platform=${PLATFORM} \
        -f docker/docker-bake.hcl base && \
    docker buildx bake --set default.platform=${PLATFORM} \
        -f docker/docker-bake.hcl base-poetry && \
    docker buildx bake --set default.platform=${PLATFORM} \
        -f docker/docker-bake.hcl base-builder && \
    docker buildx bake --set default.platform=${PLATFORM} \
        -f docker/docker-bake.hcl default && \
    docker tag rasa:base-builder rasa:localdev
```

**Multi-Platform Support:**

Since version 3.6.1 ([CHANGELOG.mdx:221]()), Docker images are built for:
- `linux/amd64` (x86_64)
- `linux/arm64` (ARM64/aarch64)

**Published Images:**

Release workflow publishes to:
1. **Docker Hub:**
   - `rasa/rasa:X.Y.Z`
   - `rasa/rasa:X.Y.Z-full`
   - `rasa/rasa:latest` (latest stable)

2. **GCP Artifact Registry:**
   - `europe-west3-docker.pkg.dev/rasa-releases/rasa:X.Y.Z`
   - `europe-west3-docker.pkg.dev/rasa-releases/rasa:X.Y.Z-full`

**Nightly Images:**

Nightly builds publish to dev registry:
- `europe-west3-docker.pkg.dev/rasa-ci-cd/rasa:X.Y.Z.devYYYYMMDD`
- `europe-west3-docker.pkg.dev/rasa-ci-cd/rasa:X.Y.Z.devYYYYMMDD-full`

**Sources:** [Makefile:234-243](), [CHANGELOG.mdx:221]()

---

## Environment Variables

### CI/CD Secrets

**GitHub Actions Secrets:**

| Secret | Purpose | Workflow |
|--------|---------|----------|
| `PYPI_TOKEN` | PyPI publishing (deprecated, now uses GCP) | Release |
| `DOCKERHUB_PASSWORD` | Docker Hub push access | Release |
| `GH_RELEASE_NOTES_TOKEN` | GitHub API token for release notes | Release |
| `SLACK_BOT_TOKEN` | Slack notifications | Multiple |
| `SLACK_WEBHOOK_TOKEN` | Slack webhook for release announcements | Release |
| `SLACK_ALERTS_CHANNEL_ID` | Slack channel for CI alerts | Multiple |
| `RASA_OSS_TELEMETRY_WRITE_KEY` | Segment telemetry key | Release |
| `RASA_OSS_EXCEPTION_WRITE_KEY` | Sentry exception tracking | Release |
| `DATASET_REPOSITORY` | Private dataset repository | Model regression |
| `ML_TEST_SA_PAT` | Dataset repo access token | Model regression |
| `GKE_SA_RASA_CI_CD_GPU_RASA_CI_CD` | GCP service account key (GPU cluster) | Model regression |
| `GKE_GPU_CLUSTER_RASA_CI_CD` | GKE GPU cluster name | Model regression |
| `GKE_SA_RASA_CI_GPU_PROJECT_RASA_CI_CD` | GCP project for GPU cluster | Model regression |
| `DD_API_KEY` | Datadog API key for metrics | Model regression, Tests |
| `RASA_OSS_RELEASE_ACCOUNT_KEY` | GCP service account for artifact registry | Release |
| `POETRY_CACHE_VERSION` | Cache invalidation key | All workflows |
| `NETLIFY_AUTH_TOKEN` | Netlify authentication | Documentation |
| `NETLIFY_SITE_ID` | Netlify site ID | Documentation |
| `GH_DOCS_WRITE_KEY` | SSH key for documentation branch | Documentation |

**Workflow-Level Variables:**

[.github/workflows/continous-integration.yml:31-43]():
```yaml
env:
  BOTO_CONFIG: /dev/null
  IS_TAG_BUILD: ${{ startsWith(github.event.ref, 'refs/tags') }}
  DOCKERHUB_USERNAME: tmbo
  DEFAULT_PYTHON_VERSION: "3.10"
  WAIT_TIMEOUT_SECS: 3000
  WAIT_INTERVAL_SECS: 60
```

**Test Execution Variables:**

[Makefile:142-144]():
```makefile
OMP_NUM_THREADS=1           # Limit OpenMP threads for TensorFlow
TF_CPP_MIN_LOG_LEVEL=2      # Suppress TensorFlow C++ logs
TRANSFORMERS_OFFLINE=1       # Use cached transformer models only
```

**GPU Test Variables:**

[.github/workflows/ci-model-regression.yml:248]():
```yaml
env:
  LD_LIBRARY_PATH: "/usr/local/cuda/extras/CUPTI/lib64:/usr/local/cuda/lib64:/usr/local/nvidia/lib:/usr/local/nvidia/lib64"
  ACCELERATOR_TYPE: "GPU"
```

**Sources:** [.github/workflows/continous-integration.yml:31-43](), [Makefile:142-144](), [.github/workflows/ci-model-regression.yml:246-249]()

---

## Dependency Resolution

### Poetry Lock File Management

The [poetry.lock:1-575]() file ensures reproducible installations across all environments by pinning exact versions of all direct and transitive dependencies.

**Lock File Conflicts:**

When merging branches, `poetry.lock` conflicts are common. [README.md:257-272]() documents the resolution process:

```bash
# Install poetry-merge-lock tool
pip install poetry-merge-lock

# Automatically resolve conflicts
poetry-merge-lock

# Alternatively, regenerate from scratch
poetry lock --no-update
```

**Dependency Updates:**

[.github/workflows/dependabot-batch-updater.yml:1-19]() runs weekly:
```yaml
name: Check if dependencies can be updated
on:
  schedule:
    - cron: '0 5 * * 3'  # 05:00 on Wednesday

jobs:
  update_dependencies:
    uses: RasaHQ/dependabot-batch-updater@...
    with:
      package-manager: pip
      batch-size: 5
```

This creates PRs with batches of 5 dependency updates at a time.

**Sources:** [poetry.lock:1-575](), [README.md:257-272](), [.github/workflows/dependabot-batch-updater.yml:1-19]()

---

## Summary

The Rasa development infrastructure provides a comprehensive system for building, testing, and releasing the framework:

**Key Components:**

1. **Build System**: Poetry-based dependency management with platform-specific TensorFlow variants
2. **CI/CD Pipeline**: GitHub Actions workflows for quality checks, testing, model regression, and documentation
3. **Testing**: Categorized test suite with parallel execution, integration testing, and GPU-based model regression
4. **Release Automation**: Scripts for version management, changelog generation, and multi-platform publishing
5. **Documentation**: Docusaurus-based system with automated building and Netlify deployment
6. **Development Tools**: Black, Ruff, MyPy, Bandit, and Trivy for code quality and security

**Platform Support:**

- Python 3.8, 3.9, 3.10
- Linux (x86_64, ARM64), macOS (Intel, Apple Silicon), Windows
- Multi-platform Docker images (amd64, arm64)

**Automation:**

- Nightly builds for continuous testing
- Weekly dependency updates
- Automated release process with changelog generation
- GPU-based model regression testing
- Continuous documentation deployment

All infrastructure configuration is version-controlled and reproducible across development, CI, and production environments.

**Sources:** All files referenced throughout this document

---

# Page: Build System and Dependencies

# Build System and Dependencies

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.mdx](CHANGELOG.mdx)
- [LICENSE.txt](LICENSE.txt)
- [NOTICE](NOTICE)
- [README.md](README.md)
- [poetry.lock](poetry.lock)
- [pyproject.toml](pyproject.toml)
- [rasa/version.py](rasa/version.py)
- [scripts/release.py](scripts/release.py)

</details>



This document describes the build system and dependency management for Rasa Open Source. The project uses Poetry for dependency management and packaging, with a comprehensive set of dependencies to support conversational AI capabilities across multiple platforms.

## Overview of the Build System

Rasa uses **Poetry** as its build system and dependency manager. Poetry provides:
- Deterministic dependency resolution via `poetry.lock`
- Virtual environment management
- Build and packaging capabilities
- Dependency specification with version constraints
- Support for optional dependencies (extras)

The build configuration is defined in `pyproject.toml`, which serves as the single source of truth for:
- Package metadata
- Core and optional dependencies
- Development dependencies
- Build system requirements
- Tool configurations (black, mypy, pytest, etc.)

**Build System Dependency Tree**

```mermaid
flowchart TD
    subgraph "Build Tools"
        Poetry["poetry<br/>(dependency manager)"]
        PoetryCore["poetry-core<br/>(build backend)"]
    end
    
    subgraph "pyproject.toml Configuration"
        Metadata["Package Metadata<br/>name, version, authors"]
        CoreDeps["Core Dependencies<br/>90+ packages"]
        OptionalDeps["Optional Dependencies<br/>spacy, transformers, etc."]
        DevDeps["Development Dependencies<br/>pytest, black, mypy, etc."]
        ToolConfig["Tool Configuration<br/>black, mypy, ruff, pytest"]
    end
    
    subgraph "Generated Artifacts"
        Lock["poetry.lock<br/>(resolved dependencies)"]
        Wheel["Wheel Package<br/>(.whl file)"]
        Sdist["Source Distribution<br/>(.tar.gz file)"]
    end
    
    Poetry --> Metadata
    Poetry --> CoreDeps
    Poetry --> OptionalDeps
    Poetry --> DevDeps
    
    PoetryCore --> Lock
    PoetryCore --> Wheel
    PoetryCore --> Sdist
    
    CoreDeps --> Lock
    OptionalDeps --> Lock
    DevDeps --> Lock
```

Sources:
- [pyproject.toml:1-3]()
- [pyproject.toml:10-23]()
- [README.md:111-120]()

## pyproject.toml Structure

The `pyproject.toml` file is organized into several sections:

### Build System Configuration

```toml
[build-system]
requires = ["poetry-core>=1.0.4"]
build-backend = "poetry.core.masonry.api"
```

This section declares Poetry Core as the build backend, which handles package building and distribution.

Sources:
- [pyproject.toml:1-3]()

### Package Metadata

The package metadata section defines the project identity:

| Field | Value | Description |
|-------|-------|-------------|
| `name` | `"rasa"` | Package name on PyPI |
| `version` | `"3.6.21"` | Current version (semantic versioning) |
| `description` | Machine learning framework description | Package summary |
| `authors` | Rasa Technologies GmbH | Package maintainers |
| `license` | `"Apache-2.0"` | Open source license |
| `python` | `">=3.8,<3.11"` | Python version compatibility |

The version is also duplicated in `rasa/version.py` for runtime access.

Sources:
- [pyproject.toml:10-23]()
- [rasa/version.py:1-4]()

### File Inclusion

```toml
include = [
    "LICENSE.txt",
    "README.md",
    "rasa/shared/core/training_data/visualization.html",
    "rasa/cli/default_config.yml",
    "rasa/shared/importers/*",
    "rasa/utils/schemas/*",
    "rasa/keys"
]
```

This specifies non-Python files to include in the distribution package, such as templates, schemas, and configuration files.

Sources:
- [pyproject.toml:21]()

## Release Workflow

```mermaid
flowchart TD
    subgraph "Release Preparation"
        A["Update Dependencies (SDK etc.)"] --> B["Create Release Branch (minor/major)"]
        B --> C["Run make release"]
        C --> D["Create PR against Release Branch"]
    end
    
    subgraph "Release Execution"
        D --> E["PR Merged"]
        E --> F["Tag New Release"]
        F --> G["GitHub Actions CI Triggered"]
    end
    
    subgraph "CI/CD Pipeline"
        G --> H["Run Tests"]
        H --> I["Build Package"]
        I --> J["Publish to PyPI"]
        I --> K["Build and Push Docker Images"]
        J --> L["Generate GitHub Release Notes"]
        K --> L
        L --> M["Notify Slack"]
    end
```

Sources:
- [README.md:382-414]()
- [Makefile:232-233]()
- [scripts/release.py:1-8]()
- [.github/workflows/continous-integration.yml:1-28]()

### Release Preparation

The release process begins with preparation steps:

1. **Update Dependencies**: Ensure all dependencies are up to date, especially Rasa SDK
   - For minor/major releases, first create a new Rasa SDK release
   - Once the Rasa SDK release is available on PyPI, update the dependency in `pyproject.toml`

2. **Create Release Branch**:
   - For minor releases, create a new branch: `git checkout -b X.Y.x`
   - For patches, use the existing `X.Y.x` branch

3. **Run Release Script**:
   - Execute `make release` which runs `scripts/release.py`
   - This script handles:
     - Creating a release branch if needed
     - Generating changelog entries
     - Updating version numbers
     - Pushing changes to GitHub

4. **Create Pull Request**:
   - Create a PR against the release branch
   - Get approvals and merge the PR

Sources:
- [README.md:382-399]()
- [Makefile:232-233]()
- [scripts/release.py:1-8]()

### Release Execution

After the preparation is complete:

1. **Tag the Release**:
   ```bash
   git checkout X.Y.x
   git pull origin X.Y.x
   git tag X.Y.Z -m "next release"
   git push origin X.Y.Z --tags
   ```

2. **Automated CI Process**:
   - GitHub automatically starts the CI workflow when a tag is pushed
   - The workflow builds the package and handles distribution

Sources:
- [README.md:400-408]()
- [.github/workflows/continous-integration.yml:3-9]()

## CI/CD Pipeline

The continuous integration and deployment pipeline is managed through GitHub Actions workflows.

```mermaid
flowchart TD
    subgraph "CI Trigger Events"
        A1["Push to main"] --> B
        A2["Push Tags"] --> B
        A3["Pull Requests"] --> B
    end
    
    B["CI Workflow Start"] --> C["Check File Changes"]
    
    C --> D["Quality Checks"]
    C --> E["Run Tests"]
    
    subgraph "Quality Checks"
        D --> D1["Lint Code"]
        D --> D2["Check Types"]
        D --> D3["Lint Changelog"]
    end
    
    subgraph "Test Suite"
        E --> E1["Test CLI"]
        E --> E2["Test Core Featurizers"]
        E --> E3["Test Policies"]
        E --> E4["Test NLU Featurizers"]
        E --> E5["Test NLU Predictors"]
        E --> E6["Test Model Training"]
        E --> E7["Test Other Units"]
    end
    
    D --> F["Deployment (on tags only)"]
    E --> F
    
    subgraph "Deployment"
        F --> F1["Build PyPI Package"]
        F --> F2["Build Docker Images"]
        F1 --> F3["Publish to PyPI"]
        F2 --> F4["Push to Docker Registry"]
    end
    
    F3 --> G["Post-Deployment"]
    F4 --> G
    
    subgraph "Post-Deployment"
        G --> G1["Generate GitHub Release Notes"]
        G --> G2["Notify Slack"]
    end
```

Sources:
- [.github/workflows/continous-integration.yml:1-143]()
- [.github/workflows/continous-integration.yml:232-414]()

### Testing Process

The CI workflow runs various test suites in parallel:

- **CLI Tests**: Tests for command-line interface functionality
- **Core Featurizers Tests**: Tests for core NLU featurization components
- **Policy Tests**: Tests for dialogue policy components
- **NLU Tests**: Tests for natural language understanding components
- **Model Training Tests**: End-to-end tests for full model training

Tests run on multiple platforms (Ubuntu, Windows) and Python versions (3.8, 3.9, 3.10).

Sources:
- [.github/workflows/continous-integration.yml:232-414]()
- [Makefile:141-197]()

### Deployment Process

When a tag is pushed, the CI workflow includes deployment steps:

1. **Package Building**:
   - Builds Python package using Poetry
   - Includes copying telemetry and exception keys

2. **Package Publishing**:
   - Publishes the package to PyPI
   - Authentication uses PyPI tokens stored as GitHub secrets

3. **Docker Image Building**:
   - Builds Docker images for various configurations
   - Tags images with the release version

4. **Release Notes Generation**:
   - Extracts release notes from `CHANGELOG.mdx`
   - Creates a GitHub release with the notes
   - Uses `scripts/publish_gh_release_notes.py`

5. **Notification**:
   - Notifies Slack about the new release using `scripts/ping_slack_about_package_release.sh`

Sources:
- [.github/workflows/continous-integration.yml:410-450]()
- [scripts/publish_gh_release_notes.py:1-17]()
- [scripts/ping_slack_about_package_release.sh:1-10]()

## Nightly Builds

Rasa also maintains a nightly build process that creates development versions for testing.

```mermaid
flowchart TD
    A["Scheduled Trigger (Weekdays at 1am)"] --> B["Generate Tag Name"]
    B --> C["Tag Latest main Commit"]
    C --> D["Build Package"]
    D --> E["Update Version (dev version)"]
    E --> F["Publish to PyPI"]
    D --> G["Build Docker Images"]
    G --> H["Push to Docker Registry"]
```

The nightly build process:

1. Runs on a scheduled trigger (weekdays at 1am)
2. Generates a tag in the format `X.Y.Z.devYYYYMMDD`
3. Tags the latest main commit
4. Builds and publishes the package to PyPI
5. Builds and publishes Docker images

Sources:
- [.github/workflows/nightly_release.yml:1-28]()
- [.github/workflows/nightly_release.yml:86-91]()
- [scripts/prepare_nightly_release.py:1-4]()

## Changelog Management

Rasa uses a structured changelog management process with [towncrier](https://towncrier.readthedocs.io/):

1. Developers add changelog fragments to the `changelog/` directory
2. These fragments are categorized by type (bugfix, feature, improvement, removal, doc, misc)
3. During release, `scripts/release.py` generates a new CHANGELOG.mdx section
4. The release notes are later extracted and published to GitHub releases

The `CHANGELOG.mdx` file is also part of the documentation and gets published with the docs.

Sources:
- [pyproject.toml:29-67]()
- [CHANGELOG.mdx:1-15]()
- [scripts/publish_gh_release_notes.py:1-17]()

## Docker Image Building

Rasa provides Docker images for various configurations:

1. **Base Rasa**: The standard Rasa installation
2. **Rasa with Spacy**: Includes Spacy language models
3. **Rasa with MITIE**: Includes MITIE NLP models
4. **Full Rasa**: Includes all optional dependencies

The build process is defined in the Makefile:

```bash
build-docker:
    export IMAGE_NAME=rasa && \
    docker buildx use default && \
    docker buildx bake --set default.platform=${PLATFORM} -f docker/docker-bake.hcl base && \
    docker buildx bake --set default.platform=${PLATFORM} -f docker/docker-bake.hcl base-poetry && \
    docker buildx bake --set default.platform=${PLATFORM} -f docker/docker-bake.hcl base-builder && \
    docker buildx bake --set default.platform=${PLATFORM} -f docker/docker-bake.hcl default
```

Docker images support multiple platforms:
- Linux amd64
- Linux arm64 (Apple Silicon/M1)

Sources:
- [Makefile:234-240]()
- [README.md:274-283]()

## Maintenance Policy

Rasa defines an end-of-life policy that specifies how long a given release is supported and maintained. The policy is published on the Rasa website as part of the [Product Release and Maintenance Policy](https://rasa.com/rasa-product-release-and-maintenance-policy/).

Sources:
- [README.md:337-341]()

---

# Page: CI/CD Pipeline

# CI/CD Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/automatic-pr-update.yml](.github/workflows/automatic-pr-update.yml)
- [.github/workflows/ci-docs-tests.yml](.github/workflows/ci-docs-tests.yml)
- [.github/workflows/ci-github-actions.yml](.github/workflows/ci-github-actions.yml)
- [.github/workflows/ci-model-regression-on-schedule.yml](.github/workflows/ci-model-regression-on-schedule.yml)
- [.github/workflows/ci-model-regression.yml](.github/workflows/ci-model-regression.yml)
- [.github/workflows/continous-integration.yml](.github/workflows/continous-integration.yml)
- [.github/workflows/dependabot-batch-updater.yml](.github/workflows/dependabot-batch-updater.yml)
- [.github/workflows/documentation.yml](.github/workflows/documentation.yml)
- [.github/workflows/nightly_release.yml](.github/workflows/nightly_release.yml)
- [.github/workflows/rasa-install-cron-check.yml](.github/workflows/rasa-install-cron-check.yml)
- [.github/workflows/security-scans.yml](.github/workflows/security-scans.yml)
- [.github/workflows/spellcheck.yml](.github/workflows/spellcheck.yml)
- [Makefile](Makefile)
- [scripts/prepare_nightly_release.py](scripts/prepare_nightly_release.py)

</details>



This document describes the Continuous Integration and Continuous Deployment (CI/CD) infrastructure for Rasa Open Source. It covers GitHub Actions workflows, testing strategies, model regression infrastructure, security scanning, and release automation.

For information about the build system and dependency management, see [Build System and Dependencies](#8.1). For details on the release process itself, see [Release Process](#8.3).

## Overview

The Rasa CI/CD pipeline is implemented entirely using GitHub Actions workflows located in [.github/workflows/](). The system performs several key functions:

- **Quality assurance**: Linting, type checking, security scanning, and code quality checks
- **Testing**: Unit tests, integration tests, and flaky test isolation across multiple OS/Python combinations
- **Model regression testing**: Automated ML performance validation on GPU and CPU runners
- **Documentation**: Building, previewing, and publishing documentation
- **Release automation**: Nightly builds and stable releases to PyPI and container registries

The pipeline uses a sophisticated change detection system ([.github/change_filters.yml]()) to skip unnecessary jobs when only specific files change, optimizing CI/CD execution time.

**Sources**: [.github/workflows/continous-integration.yml:1-50](), [.github/workflows/documentation.yml:1-30]()

## Main Continuous Integration Workflow

The primary CI workflow is defined in [.github/workflows/continous-integration.yml](). It runs on:
- Pushes to `main` branch
- All tags
- Pull requests

### Concurrency Control

The workflow uses GitHub Actions concurrency groups to prevent redundant runs:

```yaml
concurrency:
  group: continous-integration-${{ github.ref }}
  cancel-in-progress: true
```

This ensures only one CI run executes per branch/tag at a time, with newer runs canceling older ones.

**Sources**: [.github/workflows/continous-integration.yml:11-13]()

### Workflow Architecture

```mermaid
graph TD
    trigger["Trigger<br/>(push/PR/tag)"]
    
    changes["changes job<br/>Check file changes<br/>using paths-filter"]
    
    quality["quality job<br/>Code Quality<br/>- Lint (ruff)<br/>- Format (black)<br/>- Types (mypy)<br/>- Security (bandit)"]
    
    changelog["changelog job<br/>Validate changelog entries<br/>for releases"]
    
    test["test job<br/>Matrix: Python 3.8-3.10<br/>OS: Ubuntu, Windows<br/>8 test categories"]
    
    test_flaky["test-flaky job<br/>Isolated flaky tests<br/>Same matrix as test"]
    
    integration["integration_test job<br/>Services: Redis, Postgres, MongoDB<br/>Non-sequential tests"]
    
    broker_integration["broker_integration_test job<br/>Services: RabbitMQ, Kafka<br/>Broker-specific tests"]
    
    sequential["sequential_integration_test job<br/>Tests requiring sequential execution"]
    
    upload["upload_coverage_reports job<br/>Combine coverage<br/>Upload to CodeClimate"]
    
    wait_docs["wait_for_docs_tests job<br/>Wait for documentation<br/>workflow completion"]
    
    trigger --> changes
    trigger --> wait_docs
    trigger --> changelog
    
    changes --> quality
    changes --> test
    changes --> test_flaky
    changes --> integration
    changes --> broker_integration
    changes --> sequential
    
    test --> upload
    test_flaky --> upload
    
    quality -.->|blocks merge| merge["Merge allowed"]
    upload -.->|blocks merge| merge
    wait_docs -.->|blocks merge| merge
```

**Sources**: [.github/workflows/continous-integration.yml:44-870]()

### Change Detection Job

The `changes` job ([.github/workflows/continous-integration.yml:45-83]()) determines which files have been modified to conditionally execute downstream jobs:

```yaml
jobs:
  changes:
    name: Check for file changes
    runs-on: ubuntu-24.04
    outputs:
      backend: ${{ steps.changed-files.outputs.backend || steps.run-all.outputs.backend }}
      docker: ${{ steps.changed-files.outputs.docker || steps.run-all.outputs.docker }}
      docs: ${{ steps.changed-files.outputs.docs || steps.run-all.outputs.docs }}
```

It uses the `dorny/paths-filter` action with configuration from [.github/change_filters.yml](). Jobs can skip execution by checking `needs.changes.outputs.backend == 'true'`.

Special handling: If a PR has the label `status:all-tests-required`, all filters return `true`, forcing complete test execution.

**Sources**: [.github/workflows/continous-integration.yml:45-83]()

### Quality Checks Job

The `quality` job ([.github/workflows/continous-integration.yml:110-208]()) performs static analysis:

| Check Type | Tool | Command |
|------------|------|---------|
| Linting | ruff | `make lint` |
| Formatting | black | `black --check rasa tests` |
| Type checking | mypy | `make types` |
| Docstring linting | custom script | `make lint-docstrings` |
| Changelog validation | custom script | `make lint-changelog` |
| CLI smoke test | rasa | `poetry run rasa --help` |

The job uses Poetry for dependency management and caches the virtual environment at `.venv` to speed up subsequent runs. Cache key includes Poetry version, Python version, and `poetry.lock` hash.

**Sources**: [.github/workflows/continous-integration.yml:110-208](), [Makefile:84-104]()

## Testing Strategy

### Test Matrix Configuration

The `test` job ([.github/workflows/continous-integration.yml:232-409]()) uses a matrix strategy to run tests across multiple configurations:

```yaml
strategy:
  fail-fast: false
  matrix:
    test:
      - test-cli
      - test-core-featurizers
      - test-policies
      - test-nlu-featurizers
      - test-nlu-predictors
      - test-full-model-training
      - test-other-unit-tests
      - test-performance
    os: [ubuntu-24.04, windows-2022]
    python-version: [3.8, 3.9, "3.10"]
```

This creates **48 parallel test jobs** (8 test categories × 2 OS × 3 Python versions).

Each test category is defined in [Makefile:155-197]() and uses pytest markers to select specific test subsets. For example:
- `test-cli`: Tests marked with `category_cli and (not flaky)`
- `test-nlu-featurizers`: Tests marked with `category_nlu_featurizers and (not flaky)`, includes spaCy/MITIE/transformer setup

**Sources**: [.github/workflows/continous-integration.yml:238-251](), [Makefile:155-189]()

### DataDog Integration

Tests on Linux runners include DataDog agent for monitoring ([.github/workflows/continous-integration.yml:254-259]()):

```bash
docker run --name dd_agent -p 8126:8126 -d \
  -e "DD_API_KEY=${{ secrets.DD_API_KEY }}" \
  -e "DD_INSIDE_CI=true" \
  -e "DD_SITE=datadoghq.eu" \
  datadog/agent:latest
```

Tests use the `ddtrace` library to send performance metrics to DataDog. The test runner includes `DD_ARGS: --ddtrace --ddtrace-patch-all` to enable distributed tracing.

**Sources**: [.github/workflows/continous-integration.yml:254-259](), [.github/workflows/continous-integration.yml:374-394]()

### Windows-Specific Configuration

Windows runners require special handling:

1. **Poetry Installation**: Uses `Gr1N/setup-poetry` instead of `snok/install-poetry` ([.github/workflows/continous-integration.yml:286-290]())
2. **Virtual Environment**: Explicitly configures `virtualenvs.in-project true` due to path detection issues ([.github/workflows/continous-integration.yml:318-325]())
3. **Symlink Cleanup**: spaCy models create symlinks that break caching; these are cleaned before cache operations ([.github/workflows/continous-integration.yml:337-353]())
4. **Long Path Names**: Disables Windows long path support to test behavior on restricted systems ([.github/workflows/continous-integration.yml:363-372]())

**Sources**: [.github/workflows/continous-integration.yml:286-394]()

### Flaky Test Isolation

The `test-flaky` job ([.github/workflows/continous-integration.yml:410-567]()) runs tests marked with the `@pytest.mark.flaky` decorator in isolation. This prevents flaky tests from blocking the main test suite while still tracking their status.

These tests use the same matrix configuration as regular tests but with marker `flaky` instead of `not flaky`.

**Sources**: [.github/workflows/continous-integration.yml:410-567](), [Makefile:187-189]()

### Integration Tests

Integration tests are split into three jobs to optimize execution:

#### Non-Sequential Integration Tests

The `integration_test` job ([.github/workflows/continous-integration.yml:619-743]()) runs tests that can execute in parallel, with these services:

```yaml
services:
  redis:
    image: redis:6
  postgres:
    image: postgres:13
  mongodb:
    image: mongodb/mongodb-community-server:6.0.4-ubuntu2204
```

Test marker: `"(not sequential) and (not broker)"`

#### Broker Integration Tests

The `broker_integration_test` job ([.github/workflows/continous-integration.yml:744-843]()) specifically tests event broker integrations:

- **RabbitMQ**: Run as a GitHub Actions service container
- **Kafka/Zookeeper**: Started via docker-compose using [tests_deployment/docker-compose.kafka.yml]()

Test marker: `"broker"`

#### Sequential Integration Tests

The `sequential_integration_test` job ([.github/workflows/continous-integration.yml:845-943]()) runs tests that must execute serially due to shared state or resource conflicts.

Test marker: `"sequential"`

All integration tests use `pytest -n $(JOBS)` with `--dist loadgroup` for optimal parallelization within each job.

**Sources**: [.github/workflows/continous-integration.yml:619-943](), [Makefile:146-153]()

### Coverage Reporting

The `upload_coverage_reports` job ([.github/workflows/continous-integration.yml:568-618]()) aggregates coverage from all test jobs:

1. Downloads all coverage artifacts (named `*-coverage`)
2. Merges them using `coverage combine`
3. Generates XML report: `coverage xml`
4. Uploads to CodeClimate using `paambaati/codeclimate-action`

Coverage artifacts are stored as `.coverage.*` files and uploaded as GitHub Actions artifacts after each test job completes.

**Sources**: [.github/workflows/continous-integration.yml:568-618]()

## Model Regression Testing

Rasa includes sophisticated infrastructure for testing ML model performance to catch regressions. This system uses dedicated GPU runners and multiple datasets/configurations.

### Model Regression Workflows

```mermaid
graph TB
    subgraph "PR-Triggered (.github/workflows/ci-model-regression.yml)"
        pr_trigger["PR with label<br/>status:model-regression-tests"]
        
        read_config_pr["read_test_configuration<br/>Parse /modeltest comment<br/>Generate test matrix"]
        
        deploy_gpu_pr["deploy_runner_gpu<br/>Deploy GKE pods with GPUs<br/>Self-hosted runners"]
        
        test_gpu_pr["model_regression_test_gpu<br/>Matrix: datasets × configs × types<br/>Train and evaluate models"]
        
        test_cpu_pr["model_regression_test_cpu<br/>Same tests on CPU<br/>if no runner:gpu label"]
        
        pr_trigger --> read_config_pr
        read_config_pr --> deploy_gpu_pr
        deploy_gpu_pr --> test_gpu_pr
        read_config_pr --> test_cpu_pr
    end
    
    subgraph "Scheduled (.github/workflows/ci-model-regression-on-schedule.yml)"
        schedule["Weekly schedule<br/>cron: 1 23 * * */7"]
        
        read_config_sched["read_test_configuration<br/>Load from .github/configs/<br/>mr-test-schedule.json"]
        
        deploy_gpu_sched["deploy_runner_gpu<br/>Deploy GKE pods with GPUs"]
        
        test_gpu_sched["model_regression_test_gpu<br/>Full dataset matrix<br/>Multiple repetitions"]
        
        combine["combine_reports<br/>Merge JSON reports<br/>from all test runs"]
        
        analyze["analyse_performance<br/>Compare to previous run<br/>Detect drops > threshold"]
        
        issue["Create GitHub Issue<br/>if performance drops<br/>+ Slack notification"]
        
        schedule --> read_config_sched
        read_config_sched --> deploy_gpu_sched
        deploy_gpu_sched --> test_gpu_sched
        test_gpu_sched --> combine
        combine --> analyze
        analyze --> issue
    end
```

**Sources**: [.github/workflows/ci-model-regression.yml:1-50](), [.github/workflows/ci-model-regression-on-schedule.yml:1-50]()

### PR-Based Model Regression

The `ci-model-regression.yml` workflow ([.github/workflows/ci-model-regression.yml]()) allows developers to trigger model regression tests via PR comments.

#### Configuration via Comments

Developers add a comment starting with `/modeltest` to configure tests:

```
/modeltest
dataset: financial-demo
config: DIET(seq) + ResponseSelector(t2t)
type: nlu
```

The `read_test_configuration` job ([.github/workflows/ci-model-regression.yml:27-157]()):
1. Finds the comment using `tczekajlo/find-comment` action
2. Uses `gomplate` to parse the comment against [.github/templates/model_regression_test_config_to_json.tmpl]()
3. Generates a test matrix with dataset/config/type combinations
4. Posts a help comment showing available options

The configuration is validated against a dataset repository (private, accessed via `ML_TEST_SA_PAT` secret) containing:
- Training/test data for each dataset
- Configuration files in `dataset/configs/`
- Mapping file `dataset_config_mapping.json`

**Sources**: [.github/workflows/ci-model-regression.yml:27-157]()

### GPU Runner Deployment

When a PR has the `runner:gpu` label, the `deploy_runner_gpu` job ([.github/workflows/ci-model-regression.yml:158-239]()) provisions GPU-enabled runners:

```mermaid
graph LR
    workflow["Workflow Job"]
    
    gke["Google Kubernetes Engine<br/>Cluster: GKE_GPU_CLUSTER_RASA_CI_CD<br/>Zone: us-central1"]
    
    template["Template<br/>.github/runner/<br/>github-runner-deployment.yaml.tmpl"]
    
    rendered["Rendered Deployment<br/>runner_deployment.yaml"]
    
    deployment["Kubernetes Deployment<br/>namespace: github-runner<br/>name: github-runner-$GITHUB_RUN_ID"]
    
    runner["Self-hosted Runner<br/>Labels: [self-hosted, gpu, $GITHUB_RUN_ID]"]
    
    workflow --> template
    template -->|gomplate render| rendered
    rendered -->|kubectl apply| gke
    gke --> deployment
    deployment --> runner
    runner -->|runs| model_test["model_regression_test_gpu jobs"]
```

Key steps:
1. Determines TensorFlow version from `poetry.lock` using [scripts/read_tensorflow_version.sh]()
2. Maps TF version to compatible CUDA/cuDNN image tag using [.github/configs/tf-cuda.json]()
3. Renders Kubernetes deployment template with appropriate GPU image
4. Deploys to GKE cluster with `kubectl apply`
5. Waits for rollout: `kubectl rollout status --timeout=15m`

The deployment creates up to 3 GPU runner replicas (`NUM_REPLICAS`) based on the test matrix size.

**Sources**: [.github/workflows/ci-model-regression.yml:158-239](), [.github/workflows/ci-model-regression-on-schedule.yml:53-152]()

### GPU Test Execution

The `model_regression_test_gpu` job ([.github/workflows/ci-model-regression.yml:241-488]()) runs on the provisioned GPU runners:

```yaml
runs-on: [self-hosted, gpu, "${{ github.run_id }}"]
```

The runner label matches the specific run ID to ensure correct runner assignment.

#### Environment Setup

```bash
LD_LIBRARY_PATH: "/usr/local/cuda/extras/CUPTI/lib64:/usr/local/cuda/lib64:/usr/local/nvidia/lib:/usr/local/nvidia/lib64"
```

This ensures TensorFlow can locate CUDA libraries for GPU execution.

#### Test Execution Flow

1. **Dataset checkout**: Clones the private dataset repository to `dataset/` or `dataset_external/` depending on configuration
2. **Environment variables**: Sets `DATASET`, `CONFIG`, `DOMAIN_FILE`, `TRAIN_DIR`, `TEST_DIR` from dataset mapping
3. **DataDog agent**: Starts DataDog agent with test metadata tags
4. **GPU validation**: Runs [.github/scripts/validate_gpus.py]() to ensure GPUs are accessible
5. **Model download**: Pre-downloads transformer models using [.github/scripts/download_pretrained.py]()
6. **Training**: Executes `rasa train nlu` or `rasa train core` with `ddtrace-run` wrapper for tracing
7. **Testing**: Runs `rasa test nlu` or `rasa test core` with `ddtrace-run`
8. **Results publication**: Parses test output and publishes to DataDog using [.github/scripts/mr_publish_results.py]()

Timing information is captured using `gomplate` date functions and included in the JSON report.

**Sources**: [.github/workflows/ci-model-regression.yml:241-488](), [.github/workflows/ci-model-regression-on-schedule.yml:154-503]()

### Scheduled Model Regression

The `ci-model-regression-on-schedule.yml` workflow ([.github/workflows/ci-model-regression-on-schedule.yml]()) runs weekly to catch regressions in main branch:

**Schedule**: `cron: "1 23 * * */7"` (weekly)

Key differences from PR-triggered tests:

1. **Configuration source**: Loads from [.github/configs/mr-test-schedule.json]() instead of PR comments
2. **Full matrix**: Tests all configured dataset/config combinations
3. **Multiple repetitions**: Each test runs multiple times (via `index_repetition` in matrix)
4. **Performance comparison**: Compares results against previous week's run
5. **Automated issue creation**: Creates GitHub issues if performance drops below threshold

#### Performance Analysis

The `analyse_performance` job ([.github/workflows/ci-model-regression-on-schedule.yml:543-718]()) compares current results to the previous run:

1. Downloads the previous week's report artifact from GitHub API
2. Uses `gomplate` template [.github/templates/model_regression_test_results.tmpl]() to generate comparison
3. Checks for performance drops exceeding `PERFORMANCE_DROP_THRESHOLD: -0.05` (5% drop)
4. If drops detected, creates a GitHub issue with label `tool:model-regression-tests`
5. Sends Slack notification to the CI alerts channel

**Sources**: [.github/workflows/ci-model-regression-on-schedule.yml:543-718]()

## Security and Quality Scanning

### Security Scans Workflow

The `security-scans.yml` workflow ([.github/workflows/security-scans.yml]()) runs on all pull requests to detect security issues.

#### Secret Detection with Trivy

The `trivy` job ([.github/workflows/security-scans.yml:27-73]()) uses Aqua Security's Trivy scanner:

```yaml
- uses: aquasecurity/trivy-action@e5f43133f6e8736992c9f3c1b3296e24b37e17f2
  with:
    format: 'table'
    scan-type: 'fs'
    exit-code: '1'
    scanners: 'secret'
```

Trivy scans the entire repository for hardcoded secrets (API keys, tokens, passwords). Configuration excludes false positives via [trivy-secret.yaml]() (mentioned but not provided in files).

If secrets are detected:
1. Job fails with exit code 1
2. Slack alert sent to code security channel
3. Build is blocked from merging

**Sources**: [.github/workflows/security-scans.yml:27-73]()

#### Python Security Analysis with Bandit

The `bandit` job ([.github/workflows/security-scans.yml:76-132]()) runs Bandit static analysis:

```bash
make lint-security
# Executes: poetry run bandit -ll -ii -r --config pyproject.toml rasa/*
```

Bandit configuration is in [pyproject.toml]() (section `[tool.bandit]`). It checks for common security issues in Python code like:
- Hardcoded passwords
- SQL injection vulnerabilities
- Use of insecure functions
- Improper SSL usage

**Sources**: [.github/workflows/security-scans.yml:76-132](), [Makefile:98-99]()

### Additional Quality Checks

The main CI workflow includes several other quality gates:

#### Changelog Validation

The `changelog` job ([.github/workflows/continous-integration.yml:209-230]()) ensures release PRs include all changelog entries:

```bash
# List unexpected files in changelog/
UNEXPECTED_FILES=$(ls -A --ignore={"README.md",".gitignore","_template.md.jinja2"})
```

This job only runs on PRs with branch name starting with `prepare-release` and blocks merge if any changelog fragments remain.

**Sources**: [.github/workflows/continous-integration.yml:209-230]()

#### Docstring Linting

Part of the `quality` job, docstring linting ([.github/workflows/continous-integration.yml:171-192]()) checks docstring conventions:

```bash
git fetch origin ${{ github.base_ref }}
git fetch --unshallow origin "${{ github.ref }}"
make lint-docstrings
# Executes: ./scripts/lint_python_docstrings.sh $(BRANCH)
```

The script uses `git diff` to check only modified files against the target branch, enforcing docstring standards without requiring full repository compliance.

**Sources**: [.github/workflows/continous-integration.yml:171-192](), [Makefile:92-93]()

## Documentation Workflows

Documentation is built with Docusaurus and published to Netlify. The workflow is split between build and publish stages.

### Documentation Publishing Workflow

```mermaid
graph TB
    subgraph "Main/Tag Push"
        push["Push to main or tag"]
        
        evaluate["evaluate_release_tag<br/>Check if tag version >= latest<br/>Use pep440_version_utils"]
        
        prebuild["prebuild_docs<br/>Poetry + Yarn install<br/>make prepare-docs"]
        
        push_branch["Push to documentation branch<br/>scripts/push_docs_to_branch.sh<br/>SSH key auth"]
        
        push --> evaluate
        evaluate -->|build_docs=true| prebuild
        prebuild --> push_branch
    end
    
    subgraph "Documentation Branch"
        doc_push["Push to documentation branch"]
        
        publish["publish_docs job<br/>make publish-docs<br/>Netlify deploy"]
        
        doc_push --> publish
    end
    
    subgraph "Pull Request"
        pr["Pull Request"]
        
        changes_docs["changes job<br/>Check for docs changes"]
        
        preview["preview_docs job<br/>Build and deploy preview<br/>Netlify alias = PR number"]
        
        comment["Create PR comment<br/>with preview URL"]
        
        pr --> changes_docs
        changes_docs -->|docs=true| preview
        preview --> comment
    end
```

**Sources**: [.github/workflows/documentation.yml:1-326]()

### Documentation Pre-build

The `prebuild_docs` job ([.github/workflows/documentation.yml:101-189]()) prepares documentation for the `documentation` branch:

1. **Install dependencies**: Python via Poetry, Node via Yarn
2. **Pre-build docs**: Runs `make prepare-docs` which executes Python scripts to generate dynamic content
3. **Push to documentation branch**: Uses SSH key (`GH_DOCS_WRITE_KEY` secret) to push to `documentation` branch

The pre-build step ([docs/]() + [Makefile:216-220]()) generates:
- API reference documentation from docstrings
- Changelog from fragment files
- CLI command reference

**Sources**: [.github/workflows/documentation.yml:101-189](), [Makefile:216-220]()

### Documentation Preview

For pull requests, the `preview_docs` job ([.github/workflows/documentation.yml:190-285]()) creates Netlify preview deployments:

```bash
make preview-docs
# Builds docs and deploys to:
# https://$PULL_REQUEST_NUMBER--rasahq-docs-rasa-v2.netlify.app/docs/rasa
```

A bot comment is posted to the PR with the preview URL using the `RasaHQ/create-comment` action with `mode: "delete-previous"` to replace old comments.

**Sources**: [.github/workflows/documentation.yml:190-285](), [Makefile:225-226]()

### Documentation Publishing

The `publish_docs` job ([.github/workflows/documentation.yml:286-326]()) runs when the `documentation` branch is updated:

```bash
make publish-docs
# Builds and deploys to production Netlify site
```

This uses `NETLIFY_AUTH_TOKEN` and `NETLIFY_SITE_ID` secrets for authentication.

**Sources**: [.github/workflows/documentation.yml:286-326](), [Makefile:228-229]()

## Nightly Releases

The `nightly_release.yml` workflow ([.github/workflows/nightly_release.yml]()) automates nightly builds for testing upcoming features.

### Nightly Release Flow

```mermaid
graph TB
    schedule["Schedule<br/>cron: 0 1 * * 1-5<br/>(1am weekdays)"]
    
    manual["Manual Trigger<br/>workflow_dispatch"]
    
    tag_job["run_script_and_tag_nightly_release<br/>Compose tag name<br/>Tag main branch"]
    
    version["Generate Version<br/>YYYYMMDD format<br/>e.g., 3.6.0.dev20231215"]
    
    git_tag["Git Tag<br/>git tag -a $VERSION<br/>git push --tags"]
    
    deploy["deploy job<br/>Build and publish to PyPI"]
    
    update["Update Version<br/>prepare_nightly_release.py<br/>Modify pyproject.toml"]
    
    build["Poetry Build<br/>poetry build<br/>Creates wheel + sdist"]
    
    gcp_auth["GCP Auth<br/>Artifact Registry<br/>rasa-releases/rasa"]
    
    upload["Upload to GCP<br/>twine upload<br/>Package: rasa-nightly"]
    
    docker_job["docker job<br/>Build and push Docker image"]
    
    docker_build["Build Image<br/>4 stage build<br/>Tag: $VERSION"]
    
    docker_push["Push to Registry<br/>europe-west3-docker.pkg.dev/<br/>rasa-ci-cd/rasa"]
    
    schedule --> tag_job
    manual --> tag_job
    
    tag_job --> version
    version --> git_tag
    
    tag_job --> deploy
    tag_job --> docker_job
    
    deploy --> update
    update --> build
    build --> gcp_auth
    gcp_auth --> upload
    
    docker_job --> docker_build
    docker_build --> docker_push
```

**Sources**: [.github/workflows/nightly_release.yml:1-179]()

### Nightly Version Tagging

The `run_script_and_tag_nightly_release` job ([.github/workflows/nightly_release.yml:10-51]()):

1. Reads current version from [rasa/version.py]()
2. Appends `.dev{DATE}` format: `3.6.0.dev20231215`
3. Tags the commit: `git tag -a {VERSION} -m "This is an internal development build"`
4. Pushes tag to trigger other workflows

**Sources**: [.github/workflows/nightly_release.yml:10-51]()

### PyPI Nightly Deployment

The `deploy` job ([.github/workflows/nightly_release.yml:53-112]()):

1. **Copy telemetry keys**: Runs [scripts/write_keys_file.sh]() to embed `RASA_TELEMETRY_WRITE_KEY` and `RASA_EXCEPTION_WRITE_KEY` into the package
2. **Update version**: Runs [scripts/prepare_nightly_release.py]() to:
   - Change package name to `rasa-nightly` in [pyproject.toml]()
   - Update version to nightly format
3. **Build**: `poetry build` creates wheel and source distribution
4. **Upload**: Uses `twine` with GCP Artifact Registry credentials to publish to `rasa-releases/rasa` repository

The nightly package can be installed with: `pip install --extra-index-url https://europe-west3-python.pkg.dev/rasa-releases/rasa/simple/ rasa-nightly`

**Sources**: [.github/workflows/nightly_release.yml:53-112](), [scripts/prepare_nightly_release.py:1-104]()

### Docker Nightly Build

The `docker` job ([.github/workflows/nightly_release.yml:113-179]()):

1. **Free disk space**: Removes swap and unused Docker images to prevent space exhaustion
2. **Copy telemetry keys**: Same as PyPI deployment
3. **Build images**: Multi-stage Docker build:
   - `rasa/rasa:base-localdev` (base OS + system deps)
   - `rasa/rasa:base-builder-localdev` (base + Poetry)
   - `rasa/rasa:base-poetry` (base + Poetry configured)
   - `rasa/rasa:{VERSION}` (final image with Rasa installed)
4. **Push to registry**: Tags and pushes to `europe-west3-docker.pkg.dev/rasa-ci-cd/rasa`

The image uses build args to parameterize base image names and hashes.

**Sources**: [.github/workflows/nightly_release.yml:113-179]()

## Additional Workflows

### GitHub Actions Tests

The `ci-github-actions.yml` workflow ([.github/workflows/ci-github-actions.yml]()) tests the CI/CD scripts themselves:

```bash
make test-gh-actions
# Runs: poetry run pytest .github/tests --cov .github/scripts
```

This ensures scripts used in workflows (like version parsers, report generators) are tested.

**Sources**: [.github/workflows/ci-github-actions.yml:1-77](), [Makefile:191-192]()

### Documentation Tests

The `ci-docs-tests.yml` workflow ([.github/workflows/ci-docs-tests.yml]()) validates documentation:

1. **Swagger validation**: Validates API spec files using `swagger-cli`
2. **Doc tests**: Runs pytest on documentation examples
3. **MDX linting**: Checks Markdown/MDX syntax

Note: This workflow is currently disabled (`if: ... && false`) as docs have moved to a separate repository in newer versions.

**Sources**: [.github/workflows/ci-docs-tests.yml:1-165]()

### Spellcheck

The `spellcheck.yml` workflow ([.github/workflows/spellcheck.yml]()) uses Typo CI to catch typos in commits:

```yaml
- uses: typoci/spellcheck-action@a63b1430c8f0ceed9fd0bd0f3ad8f7466e6c695d
```

Runs on all branches except `main`.

**Sources**: [.github/workflows/spellcheck.yml:1-22]()

### Automatic PR Updates

The `automatic-pr-update.yml` workflow ([.github/workflows/automatic-pr-update.yml]()) keeps PR branches synchronized with their base branch:

```yaml
- uses: rasahq/update-pr-branch@f7012036a6d5659cfbc37f180716963511e81f95
  with:
    token: ${{ secrets.UPDATE_BRANCH_PAT }}
    required_approval_count: 0
    require_passed_checks: false
```

This ensures PRs don't fall behind the base branch, reducing merge conflicts.

**Sources**: [.github/workflows/automatic-pr-update.yml:1-23]()

### Installation Tests

The `rasa-install-cron-check.yml` workflow ([.github/workflows/rasa-install-cron-check.yml]()) runs daily to validate Rasa installation across platforms:

**Matrix**: Ubuntu (24.04, 18.04), macOS, Windows (2019, 2022) × Python (3.8, 3.9, 3.10)

Tests:
1. `pip install rasa`
2. `pip install rasa[full]`
3. `rasa --version`
4. `rasa init --no-prompt` in a new directory

Sends Slack alerts if any installation fails.

**Sources**: [.github/workflows/rasa-install-cron-check.yml:1-49]()

### Dependency Updates

The `dependabot-batch-updater.yml` workflow ([.github/workflows/dependabot-batch-updater.yml]()) runs weekly (Wednesday 5am) to batch Dependabot updates:

```yaml
- uses: RasaHQ/dependabot-batch-updater@f049cbb0bbd3754bcb5ab154a79f00cd780fc633
  with:
    repo-token: ${{ secrets.RASABOT_GITHUB_TOKEN }}
    package-manager: pip
    batch-size: 5
```

This creates a single PR with up to 5 dependency updates instead of individual Dependabot PRs.

**Sources**: [.github/workflows/dependabot-batch-updater.yml:1-19]()

## Secrets and Environment Variables

The CI/CD pipeline uses numerous GitHub secrets for authentication and configuration:

| Secret | Purpose | Used In |
|--------|---------|---------|
| `GITHUB_TOKEN` | Default Actions token | All workflows |
| `RASABOT_GITHUB_TOKEN` | Bot account PAT for creating issues/PRs | Model regression, dependency updates |
| `ML_TEST_SA_PAT` | Access to private dataset repository | Model regression |
| `DD_API_KEY` | DataDog API key for metrics | Tests, model regression |
| `DD_APP_KEY_PERF_TEST` | DataDog application key | Model regression metrics publishing |
| `CODECLIMATE_REPORTER_ID` | CodeClimate coverage reporting | Coverage upload |
| `SLACK_BOT_TOKEN` | Slack notifications | Failure alerts |
| `SLACK_ALERTS_CHANNEL_ID` | Slack channel for alerts | All notification workflows |
| `RASA_OSS_TELEMETRY_WRITE_KEY` | Segment telemetry key | Nightly releases |
| `RASA_OSS_EXCEPTION_WRITE_KEY` | Sentry error tracking key | Nightly releases |
| `NETLIFY_AUTH_TOKEN` | Netlify deployment | Documentation |
| `NETLIFY_SITE_ID` | Netlify site identifier | Documentation |
| `GH_DOCS_WRITE_KEY` | SSH key for documentation branch | Documentation pre-build |
| `GKE_RASA_CI_GPU_SA_NAME_RASA_CI_CD` | GKE service account | GPU runner deployment |
| `GKE_SA_RASA_CI_CD_GPU_RASA_CI_CD` | GKE service account credentials JSON | GPU runner deployment |
| `GKE_GPU_CLUSTER_RASA_CI_CD` | GKE cluster name | GPU runner deployment |
| `GKE_SA_RASA_CI_GPU_PROJECT_RASA_CI_CD` | GCP project ID | GPU runner deployment |
| `RASA_OSS_RELEASE_ACCOUNT_KEY` | GCP credentials for artifact registries | Nightly releases |
| `UPDATE_BRANCH_PAT` | PAT for updating PR branches | Automatic PR updater |

**Sources**: [.github/workflows/continous-integration.yml:15-29](), [.github/workflows/documentation.yml:17-22]()

## CI/CD Best Practices

### Cache Strategies

The pipeline extensively uses caching to reduce execution time:

#### Poetry Virtual Environment Cache

```yaml
- uses: actions/cache@5a3ec84eff668545956fd18022155c47e93e2684
  with:
    path: .venv
    key: ${{ runner.os }}-poetry-${{ env.POETRY_VERSION }}-${{ matrix.python-version }}-${{ hashFiles('**/poetry.lock') }}-venv-${{ secrets.POETRY_CACHE_VERSION }}-${{ env.pythonLocation }}
```

Cache key includes:
- OS (to prevent cross-platform cache issues)
- Poetry version (invalidates on Poetry upgrades)
- Python version (different Python versions need separate caches)
- `poetry.lock` hash (invalidates when dependencies change)
- Manual cache version secret (allows forced invalidation)
- `pythonLocation` (Python installation path)

#### Yarn Cache

```yaml
- uses: actions/cache@5a3ec84eff668545956fd18022155c47e93e2684
  with:
    path: docs/node_modules
    key: ${{ runner.os }}-yarn-12.x-${{ hashFiles('docs/yarn.lock') }}
```

#### Cache Clearing

PRs can force cache invalidation with labels:
- `tools:clear-poetry-cache-unit-tests`
- `tools:clear-poetry-cache-preview-docs`
- `tools:clear-poetry-cache-docs-tests`
- `tools:clear-poetry-cache-security-scans`

**Sources**: [.github/workflows/continous-integration.yml:299-306]()

### Makefile Integration

The CI/CD system heavily leverages [Makefile]() targets for consistency between local development and CI:

| Target | Purpose | CI Usage |
|--------|---------|----------|
| `make install` | Install base dependencies | Quality, tests |
| `make install-full` | Install with all extras | Tests, model regression |
| `make lint` | Run linting checks | Quality job |
| `make types` | Run mypy type checking | Quality job |
| `make test` | Run all unit tests | Not used (matrix targets used instead) |
| `make test-cli` | Test CLI components | Test matrix |
| `make test-integration` | Run integration tests | Integration test jobs |
| `make prepare-spacy` | Download spaCy models | NLU tests |
| `make prepare-mitie` | Download MITIE models | NLU tests |
| `make prepare-transformers` | Download transformer models | NLU tests |
| `make install-docs` | Install documentation dependencies | Documentation workflows |
| `make prepare-docs` | Generate dynamic documentation | Documentation pre-build |
| `make preview-docs` | Deploy Netlify preview | Documentation preview |
| `make publish-docs` | Publish to production | Documentation publishing |

This approach ensures developers can run the same checks locally that CI executes.

**Sources**: [Makefile:1-291]()

### Parallel Execution Strategy

The pipeline maximizes parallelization:

1. **Test matrix**: 48 parallel test jobs (8 categories × 2 OS × 3 Python versions)
2. **Within-job parallelization**: `pytest -n $(JOBS)` with `JOBS=2` uses 2 CPU cores per job
3. **Integration test splitting**: Separate jobs for sequential, non-sequential, and broker tests
4. **Independent workflows**: Different workflows run simultaneously (CI, docs, security scans)

This results in typical CI completion times of 20-30 minutes for full test runs, despite thousands of tests.

**Sources**: [.github/workflows/continous-integration.yml:238-251](), [Makefile:3]()

### Failure Handling

The pipeline includes several failure handling mechanisms:

1. **`fail-fast: false`**: Matrix jobs continue even if one fails, maximizing test coverage in a single run
2. **`continue-on-error: true`**: Model regression tests continue on failure (scheduled runs)
3. **Slack notifications**: Critical failures send alerts to dedicated Slack channels
4. **GitHub issue creation**: Scheduled model regression failures automatically create issues
5. **Status checks**: GitHub branch protection prevents merging when required checks fail

**Sources**: [.github/workflows/continous-integration.yml:239](), [.github/workflows/ci-model-regression-on-schedule.yml:156]()

---

# Page: Release Process

# Release Process

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/automatic-pr-update.yml](.github/workflows/automatic-pr-update.yml)
- [.github/workflows/ci-docs-tests.yml](.github/workflows/ci-docs-tests.yml)
- [.github/workflows/ci-github-actions.yml](.github/workflows/ci-github-actions.yml)
- [.github/workflows/ci-model-regression-on-schedule.yml](.github/workflows/ci-model-regression-on-schedule.yml)
- [.github/workflows/ci-model-regression.yml](.github/workflows/ci-model-regression.yml)
- [.github/workflows/continous-integration.yml](.github/workflows/continous-integration.yml)
- [.github/workflows/dependabot-batch-updater.yml](.github/workflows/dependabot-batch-updater.yml)
- [.github/workflows/documentation.yml](.github/workflows/documentation.yml)
- [.github/workflows/nightly_release.yml](.github/workflows/nightly_release.yml)
- [.github/workflows/rasa-install-cron-check.yml](.github/workflows/rasa-install-cron-check.yml)
- [.github/workflows/security-scans.yml](.github/workflows/security-scans.yml)
- [.github/workflows/spellcheck.yml](.github/workflows/spellcheck.yml)
- [CHANGELOG.mdx](CHANGELOG.mdx)
- [LICENSE.txt](LICENSE.txt)
- [Makefile](Makefile)
- [NOTICE](NOTICE)
- [README.md](README.md)
- [poetry.lock](poetry.lock)
- [pyproject.toml](pyproject.toml)
- [rasa/version.py](rasa/version.py)
- [scripts/prepare_nightly_release.py](scripts/prepare_nightly_release.py)
- [scripts/release.py](scripts/release.py)

</details>



This document describes the version management system and release workflows for Rasa Open Source, including how versions are managed, how releases are prepared and published, and how the automated CI/CD pipeline handles builds and deployments. For information about the build system and dependency management, see [Build System and Dependencies](#8.1). For details about the CI/CD testing infrastructure, see [CI/CD Pipeline](#8.2).

## Overview

Rasa follows semantic versioning (MAJOR.MINOR.PATCH) with support for pre-release versions (alpha, rc) and automated nightly builds. The release process is semi-automated through Python scripts and GitHub Actions workflows that handle version bumping, changelog generation, package building, and publishing to multiple targets (PyPI, Google Artifact Registry, Docker Hub).

## Version Management

### Version Storage

The current Rasa version is stored in two locations that must be kept in sync:

```mermaid
graph TD
    Version["Version Number<br/>e.g., 3.6.21"]
    VersionPy["rasa/version.py<br/>__version__ = '3.6.21'"]
    PyprojectToml["pyproject.toml<br/>[tool.poetry]<br/>version = '3.6.21'"]
    
    Version --> VersionPy
    Version --> PyprojectToml
    
    ReleaseScript["scripts/release.py<br/>write_version_file()<br/>write_version_to_pyproject()"]
    
    ReleaseScript --> VersionPy
    ReleaseScript --> PyprojectToml
```

**Sources:** [rasa/version.py:1-3](), [pyproject.toml:10-12](), [scripts/release.py:66-94]()

### Semantic Versioning Scheme

Rasa adheres to semantic versioning with the following increment rules:

| Version Type | When Used | Example Transition | Target Cadence |
|--------------|-----------|-------------------|----------------|
| **MAJOR** | Incompatible API changes or breaking changes | 2.x.x → 3.0.0 | Every 1-2 years |
| **MINOR** | Backward-compatible functionality additions | 3.5.x → 3.6.0 | Quarterly |
| **PATCH** | Backward-compatible bug fixes | 3.6.20 → 3.6.21 | As needed |
| **Alpha** | Early pre-release testing | 3.6.0 → 3.7.0a1 | During development |
| **RC** | Release candidate for testing | 3.7.0a1 → 3.7.0rc1 | Before major/minor |
| **Nightly** | Daily development builds | 3.6.21 → 3.6.21.dev20250113 | Daily (weekdays) |

**Sources:** [README.md:322-336](), [scripts/release.py:29]()

### Branch Strategy

```mermaid
graph LR
    main["main branch<br/>(development)"]
    RB["Release Branch<br/>X.Y.x<br/>(e.g., 3.6.x)"]
    PRB["Prepare Release Branch<br/>prepare-release-X.Y.Z"]
    Tag["Tag<br/>X.Y.Z"]
    
    main -->|"create on minor release"| RB
    RB -->|"create PR"| PRB
    PRB -->|"merge"| RB
    RB -->|"tag"| Tag
    
    main -.->|"backport fixes"| RB
```

- **`main`**: Active development branch for next minor/major version
- **`X.Y.x`**: Long-lived release branches for each minor version (e.g., `3.6.x`, `3.5.x`)
- **`prepare-release-X.Y.Z`**: Temporary branches created by release script for version bumps
- **Tags**: Git tags mark specific release versions (e.g., `3.6.21`)

**Sources:** [scripts/release.py:27-34](), [README.md:389-393]()

## Release Automation Tools

### Release Script (`scripts/release.py`)

The main release automation script handles version management and changelog generation:

```mermaid
graph TD
    Start["`make release`"]
    
    ParseArgs["parse_next_version()<br/>Determine next version"]
    
    VersionBump["Version Bump<br/>write_version_file()<br/>write_version_to_pyproject()"]
    
    Changelog["Changelog Generation<br/>generate_changelog()<br/>Uses towncrier"]
    
    Branch["Branch Creation<br/>create_commit()<br/>push_changes()"]
    
    Start --> ParseArgs
    ParseArgs --> VersionBump
    VersionBump --> Changelog
    Changelog --> Branch
    
    Branch --> PR["Open PR against<br/>release branch"]
```

**Key Functions:**
- `parse_next_version()`: Determines next version from user input or calculates increment
- `write_version_file()`: Updates `rasa/version.py`
- `write_version_to_pyproject()`: Updates `pyproject.toml`
- `generate_changelog()`: Collects changelog fragments and generates release notes
- `create_commit()`: Commits version changes
- `push_changes()`: Pushes prepare-release branch to GitHub

**Sources:** [scripts/release.py:1-338](), [Makefile:231-232]()

### Towncrier Configuration

Changelog management is automated using `towncrier`, configured in `pyproject.toml`:

| Configuration | Value | Purpose |
|---------------|-------|---------|
| `package` | rasa | Package name |
| `filename` | CHANGELOG.mdx | Output file |
| `directory` | ./changelog | Fragment directory |
| `template` | ./changelog/_template.md.jinja2 | Changelog template |
| `issue_format` | `[#{issue}](https://...)` | Link format |

**Changelog Fragment Types:**

```yaml
- removal: Deprecations and Removals
- feature: Features  
- improvement: Improvements
- bugfix: Bugfixes
- doc: Improved Documentation
- misc: Miscellaneous internal changes (not shown in changelog)
```

**Sources:** [pyproject.toml:29-67]()

## Release Workflow

### Standard Release Process

```mermaid
sequenceDiagram
    participant Dev as Developer
    participant Script as scripts/release.py
    participant Git as Git/GitHub
    participant CI as GitHub Actions
    participant PyPI as PyPI/Artifact Registry
    participant Docker as Docker Hub
    
    Note over Dev,Docker: Week Before Release
    Dev->>Dev: Review milestone<br/>Communicate on Slack
    
    Note over Dev,Docker: Release Day
    Dev->>Script: make release
    Script->>Dev: Prompt for version type
    Dev->>Script: Input: major/minor/patch
    
    Script->>Script: Calculate next version
    Script->>Script: Update rasa/version.py
    Script->>Script: Update pyproject.toml
    Script->>Script: Run towncrier<br/>Generate changelog
    Script->>Git: Create prepare-release-X.Y.Z branch
    Script->>Git: Commit and push changes
    
    Dev->>Git: Create PR to release branch
    Dev->>Git: Review and merge PR
    
    Dev->>Git: Checkout release branch
    Dev->>Git: git tag X.Y.Z
    Dev->>Git: git push --tags
    
    Git->>CI: Tag push triggers workflow
    CI->>CI: Build package (poetry build)
    CI->>PyPI: Publish to PyPI
    CI->>Docker: Build multi-arch images
    CI->>Docker: Push images to Docker Hub
    
    CI->>Dev: Slack notification (success/failure)
```

**Sources:** [README.md:381-429](), [scripts/release.py:1-338]()

### Step-by-Step Release Instructions

#### Major/Minor Release

1. **Pre-release (1 week before)**
   - Ensure milestone exists and is scheduled
   - Review assigned issues and PRs
   - Post announcement on Slack

2. **Pre-release (1 day before)**
   - Evaluate PR merge status
   - Follow up on pending fixes
   - Consider postponing if critical issues exist

3. **Release day**
   - Post morning announcement on Slack with release time
   - Ensure milestone is empty (all items merged or moved)
   - Update dependencies (especially `rasa-sdk`)
   - For minor releases: create release branch (`git checkout -b X.Y.x`)
   - Run release script:
     ```bash
     make release
     ```
   - Create PR against release branch
   - Merge PR after approval
   - Tag the release:
     ```bash
     git checkout X.Y.x
     git pull origin X.Y.x
     git tag X.Y.Z -m "next release"
     git push origin X.Y.Z --tags
     ```

4. **Post-release**
   - Verify Slack notification in `#product` channel
   - Check for alerts in `#product-engineering-alerts`
   - If no notification, investigate GitHub Actions logs

**Sources:** [README.md:343-414]()

#### Patch Release

Simplified process for bug fixes only:

1. Notify engineering team on Slack
2. Ensure bugfixes are merged to release branch (e.g., `3.6.x`)
3. Checkout release branch and run `make release`
4. Merge PR
5. Push tag from release branch

**Sources:** [README.md:416-429]()

## CI/CD Integration

### Continuous Integration Workflow

The main CI workflow (`.github/workflows/continous-integration.yml`) handles release builds when tags are pushed:

```mermaid
graph TD
    TagPush["Tag Push Event<br/>refs/tags/*"]
    
    CheckVersion["changes job<br/>Check if pre-release"]
    
    Build["Build Job<br/>poetry build"]
    
    CopyKeys["Copy Segment Keys<br/>TELEMETRY_WRITE_KEY<br/>EXCEPTION_WRITE_KEY"]
    
    PublishPyPI["deploy job<br/>Publish to PyPI"]
    
    Docker["deploy_docker_multiarch job<br/>Build multi-platform images"]
    
    SlackNotify["Slack Notification<br/>#product channel"]
    
    TagPush --> CheckVersion
    CheckVersion --> Build
    Build --> CopyKeys
    CopyKeys --> PublishPyPI
    CopyKeys --> Docker
    PublishPyPI --> SlackNotify
    Docker --> SlackNotify
```

**Key Jobs:**

1. **`changes`**: Determines if version is pre-release
2. **`deploy`**: Builds and publishes Python package
   - Uses Poetry to build wheel and sdist
   - Publishes to PyPI using API token
3. **`deploy_docker_multiarch`**: Builds Docker images
   - Multi-platform support (linux/amd64, linux/arm64)
   - Pushes to Docker Hub and GCP Artifact Registry
4. **Notifications**: Posts to Slack channels on success/failure

**Sources:** [.github/workflows/continous-integration.yml:1-990]()

### Version Detection Logic

```python
# From .github/workflows/continous-integration.yml
IS_TAG_BUILD = startsWith(github.event.ref, 'refs/tags')

# Pre-release check (lines 73-83)
CURRENT_TAG = ${GITHUB_REF#refs/tags/}
if [[ "$CURRENT_TAG" =~ ^[0-9.]+$ ]]; then
  is_pre_release_version=false  # Stable release (e.g., 3.6.21)
else
  is_pre_release_version=true   # Pre-release (e.g., 3.7.0a1)
fi
```

**Sources:** [.github/workflows/continous-integration.yml:36-83]()

## Nightly Builds

### Nightly Release Workflow

Automated nightly builds run on weekdays to test the latest `main` branch:

```mermaid
sequenceDiagram
    participant Cron as GitHub Cron
    participant Script as prepare_nightly_release.py
    participant Git as GitHub
    participant Build as Build Pipeline
    participant Registry as GCP Artifact Registry
    participant Docker as Docker Registry
    
    Note over Cron: Every weekday at 1am UTC
    Cron->>Script: Trigger nightly workflow
    
    Script->>Script: Get current version from rasa/version.py
    Script->>Script: Compose dev version<br/>e.g., 3.6.21.dev20250113
    
    Script->>Git: Tag main branch with dev version
    Script->>Build: Trigger CI on tag push
    
    Build->>Build: Update pyproject.toml<br/>name: "rasa-nightly"
    Build->>Build: Build package with Poetry
    
    Build->>Registry: Publish to GCP Artifact Registry<br/>europe-west3-python.pkg.dev
    Build->>Docker: Build and push Docker images<br/>Tagged with dev version
    
    Build-->>Cron: Success notification
```

**Nightly Version Format:**
- Base version from `rasa/version.py`: `3.6.21`
- Date suffix: `dev20250113` (YYYYMMDD)
- Final version: `3.6.21.dev20250113`

**Sources:** [.github/workflows/nightly_release.yml:1-198](), [scripts/prepare_nightly_release.py:1-92]()

### Nightly Build Script

The `prepare_nightly_release.py` script modifies the package for nightly distribution:

```python
# Key modifications from scripts/prepare_nightly_release.py

# Update pyproject.toml (lines 47-64)
data["tool"]["poetry"]["name"] = "rasa-nightly"  # Different package name
data["tool"]["poetry"]["version"] = str(version)  # Dev version
data["tool"]["poetry"]["packages"] = [{"include": "rasa"}]

# Update version.py (lines 34-44)
__version__ = "3.6.21.dev20250113"
```

**Installation:**
```bash
# Nightly builds published to GCP Artifact Registry
pip install rasa-nightly --extra-index-url https://europe-west3-python.pkg.dev/...
```

**Sources:** [scripts/prepare_nightly_release.py:1-92](), [.github/workflows/nightly_release.yml:79-112]()

## Publishing Targets

### Package Distribution

```mermaid
graph TD
    Build["poetry build<br/>Creates wheel and sdist"]
    
    PyPI["PyPI<br/>pypi.org/project/rasa<br/>pip install rasa"]
    
    GCPRelease["GCP Artifact Registry (Release)<br/>rasa-releases/rasa<br/>Stable versions"]
    
    GCPDev["GCP Artifact Registry (Dev)<br/>rasa-releases/rasa<br/>Nightly builds"]
    
    Build -->|"Tag releases"| PyPI
    Build -->|"Tag releases"| GCPRelease
    Build -->|"Nightly builds"| GCPDev
```

**Release Channels:**

| Channel | URL | Usage | Credentials |
|---------|-----|-------|-------------|
| PyPI | https://pypi.org/project/rasa | Public stable releases | `PYPI_TOKEN` secret |
| GCP Artifact Registry (Release) | europe-west3-python.pkg.dev/rasa-releases/rasa | Stable releases (mirror) | `RASA_OSS_RELEASE_ACCOUNT_KEY` |
| GCP Artifact Registry (Dev) | europe-west3-python.pkg.dev/rasa-releases/rasa | Nightly builds | `RASA_OSS_RELEASE_ACCOUNT_KEY` |

**Sources:** [.github/workflows/continous-integration.yml:815-899](), [.github/workflows/nightly_release.yml:105-112]()

### Docker Image Distribution

```mermaid
graph LR
    BuildX["docker buildx<br/>Multi-platform build"]
    
    DockerHub["Docker Hub<br/>rasa/rasa:X.Y.Z<br/>rasa/rasa:latest"]
    
    GCPRegistry["GCP Artifact Registry<br/>europe-west3-docker.pkg.dev"]
    
    BuildX -->|"Tag releases"| DockerHub
    BuildX -->|"Nightly builds"| GCPRegistry
```

**Image Variants:**

- **Base images**: `rasa:X.Y.Z`, `rasa:X.Y.Z-full`
- **Platform support**: `linux/amd64`, `linux/arm64`
- **Tags**: Version tags (e.g., `3.6.21`), `latest` (most recent stable)
- **Nightly tags**: Development version (e.g., `3.6.21.dev20250113`)

**Build Process:**
```bash
# From Makefile and docker build configuration
docker buildx bake -f docker/docker-bake.hcl base
docker buildx bake -f docker/docker-bake.hcl base-poetry
docker buildx bake -f docker/docker-bake.hcl base-builder
docker buildx bake -f docker/docker-bake.hcl default
```

**Sources:** [Makefile:234-242](), [.github/workflows/continous-integration.yml:915-1084](), [.github/workflows/nightly_release.yml:113-198]()

## Secrets and Credentials

The release process requires several GitHub Actions secrets:

| Secret | Purpose | Used In |
|--------|---------|---------|
| `PYPI_TOKEN` | Publish to PyPI | deploy job |
| `RASA_OSS_TELEMETRY_WRITE_KEY` | Segment telemetry key embedded in package | All builds |
| `RASA_OSS_EXCEPTION_WRITE_KEY` | Sentry exception tracking key | All builds |
| `RASA_OSS_RELEASE_ACCOUNT_KEY` | GCP service account for artifact registry | deploy job |
| `DOCKERHUB_PASSWORD` | Docker Hub credentials | Docker builds |
| `SLACK_WEBHOOK_TOKEN` | Post notifications to Slack | Success/failure notifications |
| `SENTRY_AUTH_TOKEN` | Notify Sentry of new releases | Post-deployment |

**Sources:** [.github/workflows/continous-integration.yml:15-29]()

## Release Validation

### Documentation Updates

After major releases, documentation must be updated:

1. **Version selection**: Update actively maintained versions list
2. **Changelog**: Ensure all changes are documented
3. **Breaking changes**: Document migration guides
4. **Compatibility matrix**: Update supported versions

**Automated Process:**
- Documentation is built and published via `.github/workflows/documentation.yml`
- Triggered on tag pushes
- Published to `documentation` branch
- Netlify automatically deploys from documentation branch

**Sources:** [.github/workflows/documentation.yml:1-282](), [README.md:377-379]()

### Post-Release Verification

After a release is published, verify:

1. **Slack notifications** appear in `#product` channel
2. **PyPI** shows the new version: https://pypi.org/project/rasa
3. **Docker Hub** contains new images: https://hub.docker.com/r/rasa/rasa
4. **GitHub Actions** workflows completed successfully
5. **No alerts** in `#product-engineering-alerts` channel

**Troubleshooting:**
- Check GitHub Actions logs for build failures
- Verify tag was pushed correctly: `git ls-remote --tags origin`
- Check credential expiration for PyPI/Docker Hub
- Review Slack webhook configuration

**Sources:** [README.md:408-414]()

## Maintenance Policy

Rasa maintains multiple release branches simultaneously:

- **Active development**: `main` branch (next minor/major version)
- **Supported releases**: Current minor version (e.g., `3.6.x`)
- **Backport policy**: Critical bug fixes backported to supported release branches
- **End of life**: Documented on website as part of Product Release and Maintenance Policy

**Sources:** [README.md:337-341]()

---

# Page: Command Line Interface

# Command Line Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.typo-ci.yml](.typo-ci.yml)
- [docs/docs/command-line-interface.mdx](docs/docs/command-line-interface.mdx)
- [docs/docs/components.mdx](docs/docs/components.mdx)
- [docs/docs/default-actions.mdx](docs/docs/default-actions.mdx)
- [docs/docs/domain.mdx](docs/docs/domain.mdx)
- [docs/docs/forms.mdx](docs/docs/forms.mdx)
- [docs/docs/generating-nlu-data.mdx](docs/docs/generating-nlu-data.mdx)
- [docs/docs/introduction.mdx](docs/docs/introduction.mdx)
- [docs/docs/migration-guide.mdx](docs/docs/migration-guide.mdx)
- [docs/docs/nlu-training-data.mdx](docs/docs/nlu-training-data.mdx)
- [docs/docs/policies.mdx](docs/docs/policies.mdx)
- [docs/docs/rasa-pro.mdx](docs/docs/rasa-pro.mdx)
- [docs/docs/training-data-format.mdx](docs/docs/training-data-format.mdx)
- [docs/sidebars.js](docs/sidebars.js)
- [rasa/cli/arguments/data.py](rasa/cli/arguments/data.py)
- [rasa/cli/arguments/default_arguments.py](rasa/cli/arguments/default_arguments.py)
- [rasa/cli/arguments/interactive.py](rasa/cli/arguments/interactive.py)
- [rasa/cli/arguments/run.py](rasa/cli/arguments/run.py)
- [rasa/cli/arguments/shell.py](rasa/cli/arguments/shell.py)
- [rasa/cli/arguments/test.py](rasa/cli/arguments/test.py)
- [rasa/cli/arguments/train.py](rasa/cli/arguments/train.py)
- [rasa/cli/arguments/x.py](rasa/cli/arguments/x.py)
- [rasa/cli/data.py](rasa/cli/data.py)
- [rasa/cli/interactive.py](rasa/cli/interactive.py)
- [rasa/cli/run.py](rasa/cli/run.py)
- [rasa/cli/scaffold.py](rasa/cli/scaffold.py)
- [rasa/cli/shell.py](rasa/cli/shell.py)
- [rasa/cli/test.py](rasa/cli/test.py)
- [rasa/cli/train.py](rasa/cli/train.py)
- [rasa/cli/utils.py](rasa/cli/utils.py)
- [rasa/core/migrate.py](rasa/core/migrate.py)
- [rasa/core/train.py](rasa/core/train.py)
- [rasa/model.py](rasa/model.py)
- [rasa/nlu/extractors/entity_synonyms.py](rasa/nlu/extractors/entity_synonyms.py)
- [rasa/nlu/test.py](rasa/nlu/test.py)
- [rasa/nlu/utils/__init__.py](rasa/nlu/utils/__init__.py)
- [rasa/utils/plotting.py](rasa/utils/plotting.py)
- [tests/cli/test_utils.py](tests/cli/test_utils.py)
- [tests/core/test_migrate.py](tests/core/test_migrate.py)
- [tests/core/test_training.py](tests/core/test_training.py)
- [tests/nlu/extractors/test_entity_synonyms.py](tests/nlu/extractors/test_entity_synonyms.py)
- [tests/nlu/test_evaluation.py](tests/nlu/test_evaluation.py)
- [tests/nlu/test_utils.py](tests/nlu/test_utils.py)
- [tests/shared/core/test_constants.py](tests/shared/core/test_constants.py)
- [tests/test_model.py](tests/test_model.py)

</details>



This document describes the Rasa command line interface (CLI), which is the primary way to interact with Rasa from the terminal. The CLI provides commands for initializing projects, training models, running servers, testing, and performing various data operations.

For API-based interaction with Rasa, see the HTTP API documentation.

## CLI Architecture

The Rasa CLI is structured as a command with multiple subcommands, each handling specific functionality.

```mermaid
flowchart TD
    subgraph "CLI Entry Point"
        A["rasa"] --> B["Command Parser"]
        B --> C["Execute Command"]
    end
    
    subgraph "Main Commands"
        C --> D["init"]
        C --> E["train"]
        C --> F["run"]
        C --> G["shell"]
        C --> H["interactive"]
        C --> I["test"]
        C --> J["data"]
        C --> K["x"]
        C --> L["visualize"]
        C --> M["export"]
        C --> N["evaluate"]
    end
    
    subgraph "Secondary Commands"
        J --> J1["convert"]
        J --> J2["split"]
        J --> J3["validate"]
        J --> J4["migrate"]
        
        E --> E1["core"]
        E --> E2["nlu"]
        
        F --> F1["actions"]
        
        H --> H1["core"]
        
        I --> I1["core"]
        I --> I2["nlu"]
    end
```

Sources:
- [rasa/__main__.py:62-79]()
- [rasa/cli/train.py:25-64]()
- [rasa/cli/data.py:28-51]()
- [rasa/cli/run.py:20-50]()
- [rasa/cli/interactive.py:28-61]()

## CLI Implementation

The Rasa CLI is implemented using Python's `argparse` module, with a hierarchical structure of subparsers for different commands.

```mermaid
classDiagram
    class CLICommand {
        +add_subparser(subparsers, parents)
        +run(args)
    }
    
    class MainProgram {
        +create_argument_parser()
        +main()
    }
    
    MainProgram --> CLICommand: registers
    
    CLICommand <|-- TrainCommand
    CLICommand <|-- RunCommand
    CLICommand <|-- ShellCommand
    CLICommand <|-- InteractiveCommand
    CLICommand <|-- DataCommand
    CLICommand <|-- TestCommand
    CLICommand <|-- ScaffoldCommand
    CLICommand <|-- VisualizeCommand
    CLICommand <|-- XCommand
    
    class SubParsersAction {
        +add_parser(name, **kwargs)
    }
    
    CLICommand --> SubParsersAction: uses
```

Sources:
- [rasa/__main__.py:39-79]()
- [rasa/cli/train.py:25-64]()
- [rasa/cli/run.py:20-50]()

## Common Command Structure

Most Rasa CLI commands follow a common structure with these components:

1. **Command Parser**: Defines the command syntax and arguments
2. **Validation Logic**: Validates inputs like file paths and configurations 
3. **Execution Logic**: Performs the actual command operation

```mermaid
sequenceDiagram
    participant User
    participant Parser as "Argument Parser"
    participant Validator as "Input Validator"
    participant Command as "Command Logic"
    
    User->>Parser: rasa <command> [options]
    Parser->>Validator: Validate inputs
    alt Valid Inputs
        Validator->>Command: Execute command
        Command->>User: Display results
    else Invalid Inputs
        Validator->>User: Display error
    end
```

Sources:
- [rasa/cli/utils.py:54-92]()
- [rasa/cli/train.py:67-121]()
- [rasa/cli/run.py:74-137]()

## Command Overview

The following table summarizes the main Rasa CLI commands:

| Command | Description | Key Options |
|---------|-------------|-------------|
| `init` | Creates a new project | `--no-prompt`, `--init-dir` |
| `train` | Trains a model | `--domain`, `--data`, `--config`, `--out` |
| `run` | Starts a Rasa server | `--model`, `--endpoints`, `--credentials` |
| `shell` | Starts an interactive shell | `--model`, `--conversation-id` |
| `interactive` | Starts interactive learning | `--model`, `--skip-visualization` |
| `test` | Tests a model | `--model`, `--stories`, `--nlu` |
| `data` | Manages training data | `validate`, `split`, `convert`, `migrate` |
| `visualize` | Visualizes stories | `--domain`, `--stories`, `--out` |
| `x` | Enterprise connection commands | `--production`, `--config-endpoint` |
| `evaluate` | Evaluates models | Various evaluation options |

Sources:
- [rasa/__main__.py:62-77]()
- [rasa/cli/scaffold.py:19-47]()
- [rasa/cli/train.py:25-64]()
- [rasa/cli/run.py:20-49]()
- [rasa/cli/data.py:28-51]()

## Key Commands in Detail

### `rasa init`

Initializes a new Rasa project with the necessary files and directories.

```mermaid
flowchart TD
    A["rasa init"] --> B{"Directory specified?"}
    B -- "Yes" --> C{"Directory exists?"}
    B -- "No" --> D["Use current directory"]
    D --> E["Create project structure"]
    C -- "Yes" --> F{"Directory empty?"}
    C -- "No" --> G["Create directory"]
    G --> E
    F -- "Yes" --> E
    F -- "No" --> H["Confirm overwrite"]
    H -- "Yes" --> E
    H -- "No" --> I["Exit"]
    E --> J["Ask to train initial model"]
    J -- "Yes" --> K["Train model"]
    J -- "No" --> L["Exit with instructions"]
    K --> M["Ask to run shell"]
    M -- "Yes" --> N["Run shell"]
    M -- "No" --> L
```

Sources:
- [rasa/cli/scaffold.py:185-238]()
- [rasa/cli/scaffold.py:49-82]()
- [rasa/cli/scaffold.py:127-133]()

### `rasa train`

Trains a new Rasa model using your NLU data and stories.

```mermaid
flowchart TD
    A["rasa train"] --> B{"Validate inputs"}
    B --> C{"Skip validation?"}
    C -- "No" --> D["Validate domain and data"]
    C -- "Yes" --> E["Skip validation"]
    D --> F["Train model"]
    E --> F
    F --> G{"Training successful?"}
    G -- "Yes" --> H["Return model path"]
    G -- "No" --> I["Exit with error"]
    
    J["rasa train core"] --> K["Train only core model"]
    L["rasa train nlu"] --> M["Train only NLU model"]
```

Sources:
- [rasa/cli/train.py:67-121]()
- [rasa/cli/train.py:134-178]()
- [rasa/cli/train.py:181-215]()

### `rasa run`

Starts a Rasa server to handle incoming messages.

```mermaid
flowchart TD
    A["rasa run"] --> B["Validate endpoints and credentials"]
    B --> C{"API enabled?"}
    C -- "Yes" --> D["Start server"]
    C -- "No" --> E{"Remote storage configured?"}
    E -- "Yes" --> D
    E -- "No" --> F{"Model server configured?"}
    F -- "Yes" --> D
    F -- "No" --> G{"Local model exists?"}
    G -- "Yes" --> D
    G -- "No" --> H["Exit with error"]
    
    I["rasa run actions"] --> J["Start action server"]
```

Sources:
- [rasa/cli/run.py:74-137]()
- [rasa/cli/run.py:52-58]()

### `rasa data`

Utilities for working with Rasa training data files.

```mermaid
flowchart TD
    A["rasa data"] --> B{"Subcommand?"}
    B -- "convert" --> C["Convert data between formats"]
    B -- "split" --> D["Split data into train/test sets"]
    B -- "validate" --> E["Validate training data"]
    B -- "migrate" --> F["Migrate domain to new format"]
    
    C --> G["Convert NLU data"]
    D --> H["Split NLU data"]
    D --> I["Split stories data"]
    E --> J["Validate domain"]
    E --> K["Validate NLU data"]
    E --> L["Validate story structure"]
```

Sources:
- [rasa/cli/data.py:28-51]()
- [rasa/cli/data.py:54-73]()
- [rasa/cli/data.py:76-109]()
- [rasa/cli/data.py:111-146]()
- [rasa/cli/data.py:258-269]()

### `rasa shell`

Loads your trained model and lets you talk to your assistant on the command line.

```mermaid
flowchart TD
    A["rasa shell"] --> B["Get local model"]
    B --> C{"Model exists?"}
    C -- "No" --> D["Exit with error"]
    C -- "Yes" --> E["Check model metadata"]
    E --> F{"Has assistant ID?"}
    F -- "No" --> G["Exit with error"]
    F -- "Yes" --> H{"Model type?"}
    H -- "NLU" --> I["Run NLU shell"]
    H -- "Core/Full" --> J["Run full shell"]
    
    K["rasa shell nlu"] --> L["Only NLU processing"]
```

Sources:
- [rasa/cli/shell.py:19-62]()
- [rasa/cli/shell.py:64-101]()
- [rasa/cli/shell.py:103-142]()

### `rasa interactive`

Starts an interactive learning session to create new training data by chatting.

```mermaid
flowchart TD
    A["rasa interactive"] --> B{"Model provided?"}
    B -- "Yes" --> C["Load provided model"]
    B -- "No" --> D["Train initial model"]
    C --> E{"Model valid?"}
    E -- "No" --> F["Exit with error"]
    E -- "Yes" --> G["Start interactive session"]
    D --> G
    
    H["rasa interactive core"] --> I["Core-only interactive mode"]
```

Sources:
- [rasa/cli/interactive.py:28-61]()
- [rasa/cli/interactive.py:63-101]()
- [rasa/cli/interactive.py:113-139]()

### `rasa test`

Tests a trained Rasa model on test data sets.

```mermaid
flowchart TD
    A["rasa test"] --> B["Run NLU and Core tests"]
    
    C["rasa test nlu"] --> D["Test NLU model"]
    D --> E{"Cross validation?"}
    E -- "Yes" --> F["Run cross validation"]
    E -- "No" --> G["Standard NLU testing"]
    
    H["rasa test core"] --> I["Test Core model"]
    I --> J{"Generate plots?"}
    J -- "Yes" --> K["Create evaluation plots"]
    J -- "No" --> L["Skip visualization"]
```

Sources:
- [tests/cli/test_rasa_test.py:21-156]()
- [tests/cli/test_rasa_test.py:272-326]()

## CLI Utilities

Rasa's CLI includes several utility functions for common operations:

### Path Validation

The CLI validates file paths to ensure they exist, with options to use default paths when not specified.

```python
def get_validated_path(
    current: Optional[Union["Path", Text]],
    parameter: Text,
    default: Optional[Union["Path", Text]] = None,
    none_is_valid: bool = False,
) -> Optional[Union["Path", Text]]:
    """Checks whether a file path or its default value is valid and returns it."""
```

Sources:
- [rasa/cli/utils.py:54-92]()

### Configuration Validation

The CLI ensures that configuration files contain all required parameters.

```python
def get_validated_config(
    config: Optional[Union[Text, "Path"]],
    mandatory_keys: List[Text],
    default_config: Text = DEFAULT_CONFIG_PATH,
) -> Text:
    """Validates config and returns path to validated config file."""
```

Sources:
- [rasa/cli/utils.py:201-212]()
- [rasa/cli/utils.py:116-146]()

### Model Management

The CLI includes utilities to find and load models.

```python
def get_latest_model(model_path: Text = DEFAULT_MODELS_PATH) -> Optional[Text]:
    """Get the latest model from a path."""
```

```python
def get_local_model(model_path: Text = DEFAULT_MODELS_PATH) -> Text:
    """Returns verified path to local model archive."""
```

Sources:
- [rasa/model.py:19-73]()

## CLI Environment Configuration

The Rasa CLI behavior can be influenced by several environment variables:

| Environment Variable | Description | Default Value |
|----------------------|-------------|--------------|
| `LOG_LEVEL` | Logging level for Rasa | `INFO` |
| `LOG_LEVEL_LIBRARIES` | Logging level for libraries | `ERROR` |
| `LOG_LEVEL_MATPLOTLIB` | Logging level for matplotlib | Same as `LOG_LEVEL_LIBRARIES` |
| `LOG_LEVEL_KAFKA` | Logging level for Kafka | Same as `LOG_LEVEL_LIBRARIES` |
| `LOG_LEVEL_RABBITMQ` | Logging level for RabbitMQ | Same as `LOG_LEVEL_LIBRARIES` |
| `FORCE_JSON_LOGGING` | Forces JSON logging format | Not set |

Sources:
- [rasa/utils/common.py:166-204]()
- [rasa/utils/common.py:225-257]()
- [rasa/utils/log_utils.py:15-139]()

## Plugin System

The Rasa CLI supports a plugin system that allows extensions to modify CLI behavior.

```mermaid
flowchart TD
    A["Plugin Manager"] --> B["Register Hooks"]
    B --> C["Discover Plugins"]
    C --> D["Initialize Plugins"]
    
    E["CLI Commands"] --> F["Call Plugin Hooks"]
    F --> G["Execute Plugin Extensions"]
    
    subgraph "Plugin Hooks"
        H["refine_cli"]
        I["handle_space_args"]
        J["init_telemetry"]
        K["Other hooks"]
    end
```

Sources:
- [rasa/plugin.py:21-160]()
- [rasa/__main__.py:75-77]()
- [rasa/cli/train.py:238-240]()

## Summary

The Rasa CLI provides a comprehensive set of commands for working with Rasa projects, from initialization to training, testing, and deployment. The CLI is designed to be extensible through plugins and supports configuration through environment variables and command-line options.

Many commands have subcommands that provide more specific functionality, and most commands share common options for logging, configuration, and model management.

---

# Page: Documentation

# Documentation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/automatic-pr-update.yml](.github/workflows/automatic-pr-update.yml)
- [.github/workflows/ci-docs-tests.yml](.github/workflows/ci-docs-tests.yml)
- [.github/workflows/ci-github-actions.yml](.github/workflows/ci-github-actions.yml)
- [.github/workflows/ci-model-regression-on-schedule.yml](.github/workflows/ci-model-regression-on-schedule.yml)
- [.github/workflows/ci-model-regression.yml](.github/workflows/ci-model-regression.yml)
- [.github/workflows/continous-integration.yml](.github/workflows/continous-integration.yml)
- [.github/workflows/dependabot-batch-updater.yml](.github/workflows/dependabot-batch-updater.yml)
- [.github/workflows/documentation.yml](.github/workflows/documentation.yml)
- [.github/workflows/nightly_release.yml](.github/workflows/nightly_release.yml)
- [.github/workflows/rasa-install-cron-check.yml](.github/workflows/rasa-install-cron-check.yml)
- [.github/workflows/security-scans.yml](.github/workflows/security-scans.yml)
- [.github/workflows/spellcheck.yml](.github/workflows/spellcheck.yml)
- [.typo-ci.yml](.typo-ci.yml)
- [Makefile](Makefile)
- [docs/docs/command-line-interface.mdx](docs/docs/command-line-interface.mdx)
- [docs/docs/components.mdx](docs/docs/components.mdx)
- [docs/docs/default-actions.mdx](docs/docs/default-actions.mdx)
- [docs/docs/domain.mdx](docs/docs/domain.mdx)
- [docs/docs/forms.mdx](docs/docs/forms.mdx)
- [docs/docs/generating-nlu-data.mdx](docs/docs/generating-nlu-data.mdx)
- [docs/docs/introduction.mdx](docs/docs/introduction.mdx)
- [docs/docs/migration-guide.mdx](docs/docs/migration-guide.mdx)
- [docs/docs/nlu-training-data.mdx](docs/docs/nlu-training-data.mdx)
- [docs/docs/policies.mdx](docs/docs/policies.mdx)
- [docs/docs/rasa-pro.mdx](docs/docs/rasa-pro.mdx)
- [docs/docs/training-data-format.mdx](docs/docs/training-data-format.mdx)
- [docs/sidebars.js](docs/sidebars.js)
- [rasa/nlu/extractors/entity_synonyms.py](rasa/nlu/extractors/entity_synonyms.py)
- [scripts/prepare_nightly_release.py](scripts/prepare_nightly_release.py)
- [tests/nlu/extractors/test_entity_synonyms.py](tests/nlu/extractors/test_entity_synonyms.py)

</details>



This page describes the documentation system used in the Rasa project, including its architecture, build process, tools, and contribution workflows.

## Overview

The Rasa documentation system consists of a modern documentation platform built with Docusaurus 2.0. Documentation content is written in MDX (Markdown with JSX) format, which allows embedding React components within Markdown content for enhanced interactivity. The system provides a comprehensive framework for creating, maintaining, and publishing technical documentation about the Rasa conversational AI framework.

For information about the actual content of Rasa documentation, see the [Concepts](#6) section of the wiki.

## Documentation Architecture

```mermaid
flowchart TD
    subgraph "Content Sources"
        MDX["MDX Files\n(docs/*.mdx)"]
        YAML["YAML Examples\n(Training Data)"]
        CODE["Code Examples\n(Python)"]
        CLI["CLI Commands\n(rasa --help)"]
    end
    
    subgraph "Build System"
        SCRIPTS["Pre-build Scripts\n(package.json)"]
        PLUGINS["Custom Plugins\n(program_output.js)"]
        DOCUSAURUS["Docusaurus Engine\n(docusaurus.config.js)"]
    end
    
    subgraph "Output"
        STATIC["Static Website\n(HTML/CSS/JS)"]
        SEARCH["Search Index\n(Algolia)"]
        VERSIONED["Versioned Docs\n(2.x, 3.x)"]
    end
    
    MDX --> SCRIPTS
    YAML --> SCRIPTS
    CODE --> SCRIPTS
    CLI --> SCRIPTS
    
    SCRIPTS --> DOCUSAURUS
    PLUGINS --> DOCUSAURUS
    
    DOCUSAURUS --> STATIC
    DOCUSAURUS --> SEARCH
    DOCUSAURUS --> VERSIONED
```

Sources: `docs/package.json`, `docs/docusaurus.config.js`, `docs/plugins/program_output.js`

## Documentation Build Process

The documentation build process is orchestrated by scripts defined in `package.json` and involves multiple stages:

### Pre-build Stage

Before Docusaurus processes the content, several preparatory scripts run:

1. **Copy MD Files**: `yarn copy-md-files` copies Markdown files from various locations
2. **Compile Variables**: `yarn variables` processes variable references
3. **Program Outputs**: `yarn program-outputs` executes CLI commands and captures outputs
4. **Include Sources**: `yarn included-sources` includes code snippets from the codebase
5. **API Documentation**: `yarn autodoc` generates API documentation from docstrings
6. **Telemetry Reference**: `yarn telemetry` compiles telemetry information

### Build and Deployment Stage

```mermaid
sequenceDiagram
    participant Dev as "Developer"
    participant Scripts as "Build Scripts"
    participant Docusaurus as "Docusaurus"
    participant Netlify as "Netlify"

    Dev->>Scripts: yarn pre-build
    Scripts->>Scripts: Process all sources
    
    Dev->>Docusaurus: yarn build
    Docusaurus->>Docusaurus: Transform MDX to HTML/JS
    Docusaurus->>Docusaurus: Apply plugins & theme
    Docusaurus->>Docusaurus: Bundle assets
    
    Dev->>Netlify: yarn deploy
    Netlify->>Netlify: Publish to production
```

Sources: `docs/package.json`, `docs/plugins/program_output.js`, `docs/docusaurus.config.js`

## Documentation Structure

Rasa's documentation is organized into several main sections, defined in `sidebars.js`:

| Section | Description | Key Files |
|---------|-------------|-----------|
| Introduction | Overview of Rasa | `introduction.mdx` |
| Installation | Setup instructions | `installation/*.mdx` |
| Building Assistants | Core concepts and patterns | `*.mdx` |
| Deploying Assistants | Deployment guides | `deploy/*.mdx` |
| Monitoring | Analytics and telemetry | `monitoring/*.mdx` |
| Concepts | Key components explained | `components.mdx`, `policies.mdx`, etc. |
| APIs | API reference | `http-api.mdx` |
| Reference | Technical reference | `reference/*.mdx` |
| Change Log | Version changes | `migration-guide.mdx`, `changelog.mdx` |

Sources: `docs/sidebars.js`

## From Natural Language to Code Implementation

Rasa's documentation bridges the gap between conversational AI concepts and their technical implementations:

```mermaid
flowchart LR
    subgraph "Natural Language Concepts"
        INTENT["Intent Recognition"]
        ENTITY["Entity Extraction"]
        SLOT["Slot Filling"]
        RESPONSE["Response Generation"]
    end
    
    subgraph "Code Implementation"
        NLU["NLU Pipeline\nDIETClassifier\nEntitySynonymMapper"]
        DOMAIN["Domain Definition\nslots, responses"]
        POLICY["Policies\nTEDPolicy\nRulePolicy"]
        ACTION["Action Execution\nDefaultAction"]
    end
    
    INTENT --> NLU
    ENTITY --> NLU
    SLOT --> DOMAIN
    RESPONSE --> ACTION
    
    NLU --> POLICY
    DOMAIN --> POLICY
    POLICY --> ACTION
    DOMAIN --> ACTION
```

Sources: `docs/docs/domain.mdx`, `docs/docs/policies.mdx`, `docs/docs/components.mdx`, `rasa/nlu/extractors/entity_synonyms.py`, `docs/docs/default-actions.mdx`

## Documentation File Format

Documentation files are written in MDX format with YAML frontmatter metadata:

```yaml
---
id: documentation          # Unique identifier
sidebar_label: Documentation  # Label in sidebar
title: Documentation       # Page title (browser tab)
abstract: Guide to the Rasa documentation system  # Summary at top of page
---
```

Example from `docs/docs/migration-guide.mdx`:

```
---
id: migration-guide
sidebar_label: Version Migration Guide
title: Version Migration Guide
description: |
  Information about changes between major versions of chatbot framework Rasa Core
  and how you can migrate from one version to another.
---
```

Sources: `docs/docs/migration-guide.mdx`, `docs/docs/policies.mdx`, `docs/docs/components.mdx`

## Custom Documentation Features

### Program Output Plugin

One of the key custom features is the `program_output.js` plugin that allows embedding CLI command outputs directly in documentation. When you write:

```
```text [rasa --help]
```
```

The plugin executes `rasa --help` during the build process and replaces the placeholder with the actual command output.

The plugin works by:
1. Scanning MDX files for the specific syntax pattern
2. Executing the specified command
3. Capturing the command output
4. Replacing the placeholder with the captured output

Sources: `docs/plugins/program_output.js`

### Other Custom Components

The documentation uses custom React components from `@rasahq/docusaurus-theme-tabula` for enhanced functionality:

- Tabs for presenting alternative options
- Collapsible sections
- Code snippet highlighting
- Callouts and admonitions

Sources: `docs/docusaurus.config.js`, `docs/package.json`

## Documentation Quality Assurance

Several tools ensure documentation quality:

1. **Typo-CI**: Configured in `.typo-ci.yml`, checks for spelling errors with language-specific dictionaries and configurable exclusions
2. **remark-lint**: Validates Markdown formatting
3. **remark-validate-links**: Ensures links are valid
4. **mdx-lint**: Checks MDX syntax

Sources: `.typo-ci.yml`, `docs/package.json`

## Documentation Versioning

Rasa maintains documentation for multiple versions:

```mermaid
flowchart TD
    CURRENT["Current/Main\n(Unreleased)"]
    V3["Version 3.x\n(/versioned_docs/version-3.x)"]
    V2["Version 2.x\n(/versioned_docs/version-2.x)"]
    LEGACY["Legacy 1.x\n(external site)"]
    
    CURRENT --> V3
    V3 --> V2
    V2 --> LEGACY
```

When a new version is released, the current documentation is frozen and becomes the documentation for that version. The versioning is managed through Docusaurus's versioning feature, which creates separate directories for each version.

Sources: `docs/docusaurus.config.js`

## Contributing to Documentation

### Setting Up the Documentation Environment

To contribute to Rasa documentation:

1. Clone the repository
2. Install dependencies:
   ```bash
   cd docs
   yarn install
   ```
3. Run pre-build scripts:
   ```bash
   yarn pre-build
   ```
4. Start the development server:
   ```bash
   yarn develop
   ```

This will start a local development server at http://localhost:3000 where you can preview your changes.

Sources: `docs/package.json`

### Documentation Build Commands

Key commands for working with the documentation:

| Command | Description |
|---------|-------------|
| `yarn pre-build` | Run all pre-processing scripts |
| `yarn start` | Start local development server |
| `yarn build` | Build production documentation |
| `yarn deploy` | Deploy to production |
| `yarn clean` | Clean generated files |
| `yarn mdx-lint` | Check MDX formatting |

Sources: `docs/package.json`

### Documentation Workflow

The typical workflow for documentation changes:

1. Create a branch for your changes
2. Make edits to the relevant MDX files
3. Preview changes locally using `yarn start`
4. Submit a pull request
5. Address review feedback

## Best Practices for Documentation Contributors

When contributing to Rasa documentation:

1. **Follow the Format**: Use the established MDX structure with proper frontmatter
2. **Be Precise**: Use clear, technical language appropriate for developers
3. **Include Examples**: Provide working code examples that users can copy
4. **Use Diagrams**: Illustrate complex concepts with diagrams
5. **Cross-Reference**: Link to related documentation where appropriate
6. **Stay Current**: Update documentation when APIs or behaviors change

For entity examples in NLU documentation, follow the pattern used in `docs/docs/nlu-training-data.mdx`.

Sources: `docs/docs/migration-guide.mdx`, `docs/docs/generating-nlu-data.mdx`, `docs/docs/nlu-training-data.mdx`

## Conclusion

Rasa's documentation system is a sophisticated setup designed to provide comprehensive, accessible information about the framework. By understanding its architecture and tooling, contributors can effectively maintain and improve the documentation. The combination of Docusaurus, custom plugins, and automated build processes ensures that documentation remains accurate, accessible, and up-to-date.