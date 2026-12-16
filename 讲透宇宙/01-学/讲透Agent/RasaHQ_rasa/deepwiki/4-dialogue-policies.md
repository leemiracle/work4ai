<!-- source: DeepWiki mcp.deepwiki.com · repo RasaHQ/rasa · page 4 Dialogue Policies · fetched 2026-11-13 -->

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

