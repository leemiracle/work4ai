<!-- source: DeepWiki mcp.deepwiki.com · repo deepchecks/deepchecks · page 5 NLP Module · fetched 2026-11-28 -->

# NLP Module

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [deepchecks/nlp/context.py](deepchecks/nlp/context.py)
- [deepchecks/nlp/datasets/__init__.py](deepchecks/nlp/datasets/__init__.py)
- [deepchecks/nlp/datasets/classification/just_dance_comment_analysis.py](deepchecks/nlp/datasets/classification/just_dance_comment_analysis.py)
- [deepchecks/nlp/datasets/classification/tweet_emotion.py](deepchecks/nlp/datasets/classification/tweet_emotion.py)
- [deepchecks/nlp/datasets/token_classification/__init__.py](deepchecks/nlp/datasets/token_classification/__init__.py)
- [deepchecks/nlp/datasets/token_classification/scierc_ner.py](deepchecks/nlp/datasets/token_classification/scierc_ner.py)
- [deepchecks/nlp/input_validations.py](deepchecks/nlp/input_validations.py)
- [deepchecks/nlp/text_data.py](deepchecks/nlp/text_data.py)
- [deepchecks/nlp/utils/text_properties.py](deepchecks/nlp/utils/text_properties.py)
- [deepchecks/nlp/utils/text_properties_models.py](deepchecks/nlp/utils/text_properties_models.py)
- [deepchecks/tabular/checks/model_evaluation/boosting_overfit.py](deepchecks/tabular/checks/model_evaluation/boosting_overfit.py)
- [deepchecks/utils/builtin_datasets_utils.py](deepchecks/utils/builtin_datasets_utils.py)
- [deepchecks/utils/gpu_utils.py](deepchecks/utils/gpu_utils.py)
- [docs/source/checks/nlp/train_test_validation/plot_property_drift.py](docs/source/checks/nlp/train_test_validation/plot_property_drift.py)
- [docs/source/nlp/usage_guides/nlp_properties.rst](docs/source/nlp/usage_guides/nlp_properties.rst)
- [requirements/nlp-prop-requirements.txt](requirements/nlp-prop-requirements.txt)
- [tests/nlp/checks/data_integrity/under_annotated_segments_test.py](tests/nlp/checks/data_integrity/under_annotated_segments_test.py)
- [tests/nlp/checks/train_test_validation/property_drift_test.py](tests/nlp/checks/train_test_validation/property_drift_test.py)
- [tests/nlp/conftest.py](tests/nlp/conftest.py)
- [tests/nlp/test_datasets.py](tests/nlp/test_datasets.py)
- [tests/nlp/test_text_data.py](tests/nlp/test_text_data.py)
- [tests/nlp/utils/test_properties.py](tests/nlp/utils/test_properties.py)
- [tests/tabular/checks/model_evaluation/boosting_overfit_test.py](tests/tabular/checks/model_evaluation/boosting_overfit_test.py)

</details>



The Natural Language Processing (NLP) Module in Deepchecks provides functionality for validating and testing NLP datasets and models. It enables users to perform various checks on text data for different NLP tasks and model evaluation stages. This page covers the core components, architecture, and functionality of the NLP module.

For information on specific NLP checks and their usage, see [Data Integrity](5.3), [Train-Test Validation](5.2), and [Model Evaluation](1) pages.

## Module Architecture

```mermaid
graph TD
    subgraph "NLP Module Core Components"
        A["TextData"] --> B["Text Properties"]
        A --> C["Text Embeddings"]
        A --> D["Metadata"]
        
        E["NLP Context"] --> A
        E --> F["Model Interface"]
        
        G["TaskType"] --> A
        G --> E
    end
    
    subgraph "Check System"
        H["BaseCheck"] --> I["SingleDatasetCheck"]
        H --> J["TrainTestCheck"]
        I & J --> K["NLP Checks"]
        K --> L["PropertyDrift"]
        K --> M["UnderAnnotatedSegments"]
        K --> N["Other NLP Checks..."]
    end
    
    E --> K
```

The NLP module architecture consists of data container classes (`TextData`), processing utilities (properties, embeddings), and context management (`NLP Context`) that integrate with Deepchecks' check system.

Sources: [deepchecks/nlp/text_data.py](deepchecks/nlp/text_data.py), [deepchecks/nlp/context.py](deepchecks/nlp/context.py)

## TextData Class

The `TextData` class is the foundational data container for the NLP module, serving as the primary interface for storing and processing text data and related metadata.

```mermaid
classDiagram
    class TextData {
        +text : np.ndarray
        +label : Optional[TTextLabel]
        +task_type : TaskType
        +name : Optional[str]
        +_tokenized_text : Optional[Sequence[Sequence[str]]]
        +_properties : Optional[pd.DataFrame]
        +_embeddings : Optional[np.ndarray]
        +_metadata : Optional[pd.DataFrame]
        +calculate_builtin_properties()
        +calculate_builtin_embeddings()
        +set_properties()
        +set_embeddings()
        +set_metadata()
        +copy()
        +sample()
        +has_label()
    }
```

### Key Features

- **Multiple Task Support**: Supports both text classification (single-label and multi-label) and token classification tasks
- **Text Storage**: Stores raw text and optionally tokenized text for token classification
- **Properties System**: Integrates with the text properties system to calculate and store various text properties
- **Embeddings System**: Supports text embeddings for vector representations of text
- **Metadata Management**: Allows storing and utilizing metadata associated with text samples

### Initialization Examples

```python
# Text classification example
text_data = TextData(
    raw_text=['I think therefore I am', 'I am therefore I think'],
    label=['positive', 'neutral'],
    task_type='text_classification'
)

# Token classification example
text_data = TextData(
    tokenized_text=[['Mary', 'had', 'a', 'little', 'lamb'], 
                    ['Mary', 'lives', 'in', 'London']],
    label=[['B-PER', 'O', 'O', 'O', 'O'], 
           ['B-PER', 'O', 'O', 'B-GEO']],
    task_type='token_classification'
)
```

Sources: [deepchecks/nlp/text_data.py:39-180](deepchecks/nlp/text_data.py:39-180)

## Text Properties System

The Text Properties system extracts and manages measurable attributes from text data, enabling analysis and validation.

```mermaid
graph LR
    subgraph "Text Properties Flow"
        A["TextData"] --> B["calculate_builtin_properties()"]
        B --> C["Property Functions"]
        C --> D["Language Detection"]
        C --> E["Sentiment Analysis"]
        C --> F["Toxicity Classification"]
        C --> G["Text Statistics"]
        B --> H["Properties DataFrame"]
        H --> I["Use in Checks"]
    end
```

### Built-in Properties

The NLP module provides numerous built-in properties that can be calculated for text data:

| Property Name | Type | Description | Default | English Only |
|--------------|------|-------------|---------|---------------|
| Text Length | numeric | Number of characters in the text | Yes | No |
| Average Word Length | numeric | Average number of characters in a word | Yes | No |
| Max Word Length | numeric | Maximum number of characters in a word | Yes | No |
| % Special Characters | numeric | Percentage of special characters | Yes | No |
| % Punctuation | numeric | Percentage of punctuation characters | Yes | No |
| Language | categorical | Language of the text | Yes | No |
| Sentiment | numeric | Sentiment score from -1 (negative) to 1 (positive) | Yes | Yes |
| Subjectivity | numeric | Subjectivity score from 0 (objective) to 1 (subjective) | Yes | Yes |
| Toxicity | numeric | Toxicity measurement from 0 to 1 | Yes | Yes |
| Fluency | numeric | Fluency measurement from 0 to 1 | Yes | Yes |
| Formality | numeric | Formality measurement from 0 to 1 | Yes | Yes |
| Lexical Density | numeric | Ratio of unique words in text | Yes | No |
| Reading Ease | numeric | Flesch reading-ease score | Yes | Yes |
| Average Words Per Sentence | numeric | Average word count per sentence | Yes | No |

*And more non-default properties like URLs Count, Email Addresses Count, etc.*

### Usage Example

```python
# Calculate default properties
text_data.calculate_builtin_properties()

# Calculate specific properties
text_data.calculate_builtin_properties(
    include_properties=['Text Length', 'Language', 'Sentiment']
)

# Include long calculation properties (may take time)
text_data.calculate_builtin_properties(
    include_long_calculation_properties=True
)
```

Sources: [deepchecks/nlp/utils/text_properties.py:11-622](deepchecks/nlp/utils/text_properties.py:11-622), [deepchecks/nlp/text_data.py:411-486](deepchecks/nlp/text_data.py:411-486)

## Text Embeddings System

Text embeddings provide vector representations of text data that can be used for similarity calculations and advanced analysis.

### Built-in Embeddings

The NLP module supports calculating embeddings using:

1. **MiniLM** (default): Sentence transformers model that generates 384-dimensional embeddings
2. **OpenAI**: Ada model that generates embeddings (requires API key)

### Usage Example

```python
# Calculate embeddings using default model (miniLM)
text_data.calculate_builtin_embeddings()

# Calculate using OpenAI (requires API key)
text_data.calculate_builtin_embeddings(model='open_ai')

# Set custom embeddings
text_data.set_embeddings(my_custom_embeddings)
```

Sources: [deepchecks/nlp/text_data.py:298-343](deepchecks/nlp/text_data.py:298-343)

## NLP Context

The `Context` class manages the relationship between datasets, models, and checks, providing a unified interface for running checks on NLP data.

```mermaid
classDiagram
    class Context {
        +train_dataset : TextData
        +test_dataset : Optional[TextData]
        +model : Optional[model]
        +task_type : TaskType
        +model_classes : List
        +observed_classes : List
        +with_display : bool
        +random_state : int
        +assert_task_type()
        +get_scorers()
    }
    
    Context --> TextData : manages
    Context --> "TaskType" : validates
```

### Key Features

- **Dataset Management**: Manages train and test datasets
- **Model Integration**: Integrates with models for prediction and evaluation
- **Task Type Validation**: Ensures datasets and models are compatible
- **Scorers Provision**: Provides appropriate scoring metrics based on the task

### Context Creation Flow

```mermaid
flowchart TD
    A["Initialize Context"] --> B["Validate Datasets"]
    B --> C{"Both Train & Test?"}
    C -->|Yes| D["Validate Compatibility"]
    C -->|No| E["Single Dataset Mode"]
    D --> F["Infer Task Type"]
    E --> F
    F --> G["Create Context Object"]
    G --> H["Validate Model"]
    H --> I["Configure Scorers"]
```

Sources: [deepchecks/nlp/context.py:200-783](deepchecks/nlp/context.py:200-783)

## Task Types

The NLP module supports different task types through the `TaskType` enumeration:

1. **TEXT_CLASSIFICATION**: For single-label and multi-label text classification tasks
   - Single label: Each sample has one label
   - Multi-label: Each sample can have multiple labels

2. **TOKEN_CLASSIFICATION**: For tasks like Named Entity Recognition (NER)
   - Each token in the text has its own label
   - Uses formats like IOB tagging (Inside-Outside-Beginning)

3. **OTHER**: For custom or specialized task types

Task types determine input validation, appropriate metrics, and check behavior.

Sources: [deepchecks/nlp/input_validations.py:68-114](deepchecks/nlp/input_validations.py:68-114)

## Properties Models and Dependencies

The NLP module uses various models and libraries to calculate text properties:

```mermaid
graph TD
    subgraph "Property Calculation Models"
        A["TextBlob"] --> B["Sentiment & Subjectivity"]
        C["FastText"] --> D["Language Detection"]
        E["RoBERTa-Toxicity"] --> F["Toxicity"]
        G["Parrot-Fluency"] --> H["Fluency"]
        I["RoBERTa-Formality"] --> J["Formality"]
        K["NLTK"] --> L["Various Text Statistics"]
    end
```

### Model Caching and Performance

- Supports ONNX optimized models for GPU acceleration
- Provides model caching options to improve performance
- Implements batch processing for efficient property calculation
- Handles language-specific property calculations

Sources: [deepchecks/nlp/utils/text_properties_models.py:28-239](deepchecks/nlp/utils/text_properties_models.py:28-239)

## Check Execution Flow

```mermaid
sequenceDiagram
    participant User
    participant Check as NLP Check
    participant Context as NLP Context
    participant TextData
    participant Properties
    participant Model
    
    User->>Check: run(train_dataset, test_dataset, model)
    Check->>Context: initialize(train_dataset, test_dataset, model)
    Context->>TextData: validate
    alt Properties needed
        Check->>TextData: get_properties()
        opt Properties not yet calculated
            TextData->>Properties: calculate_builtin_properties()
        end
        TextData-->>Check: properties
    end
    
    alt Model evaluation needed
        Check->>Context: get_predictions()
        Context->>Model: predict(data)
        Model-->>Context: predictions
        Context-->>Check: predictions
    end
    
    Check->>Check: compute metrics/validations
    Check-->>User: return CheckResult
```

## Built-in Datasets

The NLP module includes several built-in datasets for experimentation and testing:

1. **Tweet Emotion**: Text classification dataset with emotion labels and metadata
2. **Just Dance Comment Analysis**: Multilabel classification for YouTube comments
3. **SciERC NER**: Token classification dataset for scientific named entities

These datasets include pre-calculated properties, embeddings, and model predictions.

Sources: [deepchecks/nlp/datasets/classification/tweet_emotion.py:11-269](deepchecks/nlp/datasets/classification/tweet_emotion.py:11-269)

## Key Checks

The NLP module provides various checks for validating NLP data and models:

### Data Integrity Checks

- **UnderAnnotatedPropertySegments**: Identifies segments with low annotation rates based on properties
- **UnderAnnotatedMetaDataSegments**: Identifies segments with low annotation rates based on metadata

### Train-Test Validation Checks

- **PropertyDrift**: Detects drift in text properties between train and test datasets
- **MetadataDrift**: Detects drift in metadata between train and test datasets

These checks help ensure data quality and identify potential issues in model training and evaluation.

Sources: [tests/nlp/checks/data_integrity/under_annotated_segments_test.py:11-179](tests/nlp/checks/data_integrity/under_annotated_segments_test.py:11-179), [tests/nlp/checks/train_test_validation/property_drift_test.py:11-194](tests/nlp/checks/train_test_validation/property_drift_test.py:11-194)

## Integration with Core Deepchecks

The NLP module integrates with the core Deepchecks framework through:

- Extending base check classes for NLP-specific functionality
- Leveraging the condition system for pass/fail criteria
- Using the common visualization system for results display
- Implementing the suite concept for running multiple checks

This integration provides a consistent user experience across different data domains.

Sources: [deepchecks/nlp/context.py:200-783](deepchecks/nlp/context.py:200-783)

---

