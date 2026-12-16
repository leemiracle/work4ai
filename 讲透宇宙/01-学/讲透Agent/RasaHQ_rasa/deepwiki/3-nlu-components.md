<!-- source: DeepWiki mcp.deepwiki.com · repo RasaHQ/rasa · page 3 NLU Components · fetched 2026-11-13 -->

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

