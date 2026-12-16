<!-- source: DeepWiki mcp.deepwiki.com · repo RasaHQ/rasa · page 1 Overview · fetched 2026-11-13 -->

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

