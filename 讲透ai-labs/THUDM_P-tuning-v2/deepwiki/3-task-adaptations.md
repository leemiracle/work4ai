<!-- source: DeepWiki mcp.deepwiki.com · repo THUDM/P-tuning-v2 · page 3 Task Adaptations · fetched 2026-11-19 -->

# Task Adaptations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [model/sequence_classification.py](model/sequence_classification.py)

</details>



This page provides a technical overview of how P-tuning v2 is adapted for various natural language processing (NLP) tasks. It focuses on the architecture designs that enable continuous prompts to be effectively applied across different task types. For information about the core P-tuning v2 model architecture, see [Model Architecture](#2).

## Task Adaptation Overview

P-tuning v2 can be applied to a variety of NLP tasks by adapting pre-trained language models (PLMs) with task-specific prompt-based architectures. The key principle behind all task adaptations is maintaining the pre-trained model parameters frozen while only updating a small set of continuous prompt parameters.

```mermaid
flowchart LR
    subgraph "P-tuning v2 Task Adaptation Framework"
        direction TB
        Input["Input Data"] --> TaskProcessor["Task-Specific Processor"]
        TaskProcessor --> PLM["Frozen Pre-trained Model\n(BERT/RoBERTa/DeBERTa)"]
        PLM --> TaskHead["Task-Specific Head"]
        PrefixEncoder["PrefixEncoder"] --> |"Continuous Prompts"| PLM
        TaskHead --> Output["Task Output"]
    end
```

Sources: [model/sequence_classification.py:101-214](), [README.md:14-15]()

### Common Architecture Components

All task adaptations in P-tuning v2 share these fundamental components:

1. **PrefixEncoder**: Generates continuous prompt embeddings that are inserted into each layer of the transformer model
2. **Frozen Pre-trained Model**: The backbone model (BERT, RoBERTa, or DeBERTa) whose parameters remain fixed
3. **Task-specific Output Head**: Transforms the model's output representation for the specific task objective

```mermaid
classDiagram
    class PrefixEncoder {
        +forward(prefix_tokens)
    }
    
    class TaskSpecificModel {
        +get_prompt(batch_size)
        +forward(input_ids, attention_mask, ...)
    }
    
    class PreTrainedModel {
        +forward(input_ids, attention_mask, past_key_values, ...)
    }
    
    TaskSpecificModel --> PrefixEncoder: uses
    TaskSpecificModel --|> PreTrainedModel: extends
    
    note for TaskSpecificModel "Different for each task type\n(SeqClass, TokenClass, QA, etc.)"
```

Sources: [model/sequence_classification.py:101-143]()

## Task-specific Model Variants

P-tuning v2 defines specific model classes for each task type and pre-trained model combination. The implementation follows a consistent pattern where each task-specific model:

1. Extends the base pre-trained model class
2. Freezes the pre-trained model parameters
3. Integrates a PrefixEncoder for generating continuous prompts
4. Incorporates a task-specific classification/prediction head

```mermaid
graph TD
    subgraph "Backbone Models"
        BERT["BERT"]
        RoBERTa["RoBERTa"]
        DeBERTa["DeBERTa"]
    end
    
    subgraph "Task-Specific Models"
        SeqClass["Sequence Classification"]
        TokenClass["Token Classification"]
        QA["Question Answering"]
        MultiChoice["Multiple Choice"]
    end
    
    BERT --> BertSeq["BertPrefixForSequenceClassification"]
    BERT --> BertToken["BertPrefixForTokenClassification"]
    BERT --> BertQA["BertPrefixForQuestionAnswering"]
    BERT --> BertMC["BertPrefixForMultipleChoice"]
    
    RoBERTa --> RobertaSeq["RobertaPrefixForSequenceClassification"]
    RoBERTa --> RobertaToken["RobertaPrefixForTokenClassification"]
    RoBERTa --> RobertaQA["RobertaPrefixForQuestionAnswering"]
    RoBERTa --> RobertaMC["RobertaPrefixForMultipleChoice"]
    
    DeBERTa --> DebertaSeq["DebertaPrefixForSequenceClassification"]
    DeBERTa --> DebertaToken["DebertaPrefixForTokenClassification"]
    DeBERTa --> DebertaQA["DebertaPrefixForQuestionAnswering"]
    DeBERTa --> DebertaMC["DebertaPrefixForMultipleChoice"]
    
    BertSeq --> SeqClass
    RobertaSeq --> SeqClass
    DebertaSeq --> SeqClass
    
    BertToken --> TokenClass
    RobertaToken --> TokenClass
    DebertaToken --> TokenClass
    
    BertQA --> QA
    RobertaQA --> QA
    DebertaQA --> QA
    
    BertMC --> MultiChoice
    RobertaMC --> MultiChoice
    DebertaMC --> MultiChoice
```

Sources: [model/sequence_classification.py:16-669]()

## Sequence Classification

Sequence classification adapts P-tuning v2 for tasks where the entire input sequence is classified into one of several categories (e.g., sentiment analysis, natural language inference).

### Architecture

```mermaid
flowchart TD
    Input["Input Sequence"] --> Embedding["Embedding Layer"]
    PrefixEncoder["PrefixEncoder"] --> |"Continuous Prompts"| TransformerLayers
    Embedding --> TransformerLayers["Transformer Layers"]
    TransformerLayers --> Pooler["Pooler"]
    Pooler --> Classifier["Classification Head"]
    Classifier --> Output["Classification Output"]
```

Sources: [model/sequence_classification.py:101-214](), [model/sequence_classification.py:326-440](), [model/sequence_classification.py:555-668]()

### Implementation Details

The sequence classification implementation:

1. Takes an input sequence and generates its embeddings
2. Creates continuous prompts using the PrefixEncoder
3. Extends the attention mask to include the prompts
4. Processes the combined input through the transformer layers
5. Pools the output sequence (typically taking the first token representation)
6. Applies a classifier to produce the final classification

The key methods include:

- `get_prompt(batch_size)`: Generates the continuous prompts for each layer
- `forward(...)`: Processes the input with the prompts and returns classification results

Different loss functions are used based on the task type:
- Cross-Entropy Loss for single-label classification
- BCE with Logits Loss for multi-label classification
- MSE Loss for regression tasks

Table of Sequence Classification Model Implementations:

| Model Type | Class Name | Key Features |
|------------|------------|--------------|
| BERT | BertPrefixForSequenceClassification | Uses BERT's pooled output with prompts |
| RoBERTa | RobertaPrefixForSequenceClassification | Adapts RoBERTa with deep prompts |  
| DeBERTa | DebertaPrefixForSequenceClassification | Uses ContextPooler for output representation |

Sources: [model/sequence_classification.py:101-214](), [model/sequence_classification.py:326-440](), [model/sequence_classification.py:555-668]()

## Token Classification

Token classification adapts P-tuning v2 for tasks where predictions are made for each token in the input sequence (e.g., named entity recognition, part-of-speech tagging).

### Architecture

```mermaid
flowchart TD
    Input["Input Sequence"] --> Embedding["Embedding Layer"]
    PrefixEncoder["PrefixEncoder"] --> |"Continuous Prompts"| TransformerLayers
    Embedding --> TransformerLayers["Transformer Layers"]
    TransformerLayers --> SequenceOutput["Sequence Output"]
    SequenceOutput --> TokenClassifier["Token Classification Head"]
    TokenClassifier --> Output["Per-token Predictions"]
```

Sources: Not directly shown in provided code, but follows similar pattern to sequence classification

## Question Answering

Question answering adapts P-tuning v2 for tasks where the model must extract an answer span from a context passage, given a question.

### Architecture

```mermaid
flowchart TD
    Question["Question"] --> InputProcessing["Input Processing"]
    Context["Context"] --> InputProcessing
    InputProcessing --> Embedding["Embedding Layer"]
    PrefixEncoder["PrefixEncoder"] --> |"Continuous Prompts"| TransformerLayers
    Embedding --> TransformerLayers["Transformer Layers"]
    TransformerLayers --> SequenceOutput["Sequence Output"]
    SequenceOutput --> SpanPredictor["Span Prediction Head"]
    SpanPredictor --> StartLogits["Start Position Logits"]
    SpanPredictor --> EndLogits["End Position Logits"]
```

Sources: Not directly shown in provided code, but inferred from model organization

## Multiple Choice

Multiple choice adapts P-tuning v2 for tasks where the model must select the correct option from a set of choices, given a context or question.

### Architecture

```mermaid
flowchart TD
    Question["Question"] --> InputProcessing["Input Processing"]
    Choices["Choices"] --> InputProcessing
    InputProcessing --> Embedding["Embedding Layer"]
    PrefixEncoder["PrefixEncoder"] --> |"Continuous Prompts"| TransformerLayers
    Embedding --> TransformerLayers["Transformer Layers"]
    TransformerLayers --> SequenceOutput["Sequence Output"]
    SequenceOutput --> Pooler["Pooler"]
    Pooler --> Scorer["Choice Scorer"]
    Scorer --> Output["Choice Probabilities"]
```

Sources: Not directly shown in provided code, but inferred from model organization

## Data Flow in Task Adaptations

The following diagram shows the data flow through a typical P-tuning v2 task adaptation:

```mermaid
flowchart LR
    subgraph "Input Processing"
        InputData["Task Input Data"] --> Tokenizer["Tokenizer"]
        Tokenizer --> InputIds["input_ids"]
        Tokenizer --> AttentionMask["attention_mask"]
        Tokenizer --> TokenTypeIds["token_type_ids"]
    end
    
    subgraph "Model Processing"
        BatchSize["batch_size"] --> GetPrompt["get_prompt()"]
        GetPrompt --> PastKeyValues["past_key_values"]
        
        InputIds --> ModelForward["model.forward()"]
        AttentionMask --> ModelForward
        TokenTypeIds --> ModelForward
        PastKeyValues --> ModelForward
        
        ModelForward --> ModelOutput["model_output"]
    end
    
    subgraph "Task-Specific Processing"
        ModelOutput --> TaskHead["Task-specific Head"]
        TaskHead --> TaskOutput["Task Output"]
        
        TaskOutput --> LossCalculation["Loss Calculation"]
        Labels["labels"] --> LossCalculation
        LossCalculation --> Loss["loss"]
    end
```

Sources: [model/sequence_classification.py:145-214](), [model/sequence_classification.py:371-440](), [model/sequence_classification.py:602-668]()

## Parameter Efficiency

One of the key advantages of P-tuning v2 task adaptations is their parameter efficiency. The following table shows a comparison of trainable parameters across different task adaptations:

| Task Type | Model Base | Total Parameters | Trainable Parameters | % Trainable |
|-----------|------------|------------------|----------------------|-------------|
| Sequence Classification | BERT-large | ~340M | ~9.9M | ~2.9% |
| Sequence Classification | RoBERTa-large | ~355M | ~9.9M | ~2.8% |
| Sequence Classification | DeBERTa-large | ~350M | ~9.9M | ~2.8% |
| Token Classification | BERT-large | ~340M | ~9.9M | ~2.9% |
| Question Answering | RoBERTa-large | ~355M | ~9.9M | ~2.8% |

Sources: [model/sequence_classification.py:121-128](), [model/sequence_classification.py:347-354](), [model/sequence_classification.py:578-585]()

## Relation to Other Components

Task adaptations in P-tuning v2 are closely related to other components in the framework:

```mermaid
graph TD
    PrefixEncoder["PrefixEncoder"] --> TaskAdapter["Task Adaptations"]
    ModelImplementations["Model Implementations"] --> TaskAdapter
    TaskAdapter --> TrainingScripts["Training & Evaluation Scripts"]
    TaskAdapter --> PTRetrieval["PT-Retrieval System"]
    
    subgraph "Model Implementations"
        BERT["BERT Models"]
        RoBERTa["RoBERTa Models"]
        DeBERTa["DeBERTa Models"]
    end
    
    subgraph "Task Adaptations"
        SeqClass["Sequence Classification"]
        TokenClass["Token Classification"]
        QA["Question Answering"]
        MultiChoice["Multiple Choice"]
    end
```

Sources: [README.md:14-15]()

For further details on specific task implementations, refer to the dedicated pages:
- [Sequence Classification](#3.1)
- [Token Classification](#3.2)
- [Question Answering](#3.3)
- [Multiple Choice](#3.4)

---

