<!-- source: DeepWiki mcp.deepwiki.com · repo google-research/language · page 2 Core Language Models · fetched 2026-11-24 -->

# Core Language Models

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [language/canine/config_utils.py](language/canine/config_utils.py)
- [language/canine/local_attention.py](language/canine/local_attention.py)
- [language/canine/modeling.py](language/canine/modeling.py)
- [language/canine/modeling_test.py](language/canine/modeling_test.py)
- [language/canine/special_codepoints.py](language/canine/special_codepoints.py)
- [language/canine/tensor_contracts.py](language/canine/tensor_contracts.py)
- [language/canine/tensor_contracts_test.py](language/canine/tensor_contracts_test.py)
- [language/canine/tydiqa/char_splitter.py](language/canine/tydiqa/char_splitter.py)
- [language/canine/tydiqa/data.py](language/canine/tydiqa/data.py)
- [language/canine/tydiqa/preproc.py](language/canine/tydiqa/preproc.py)
- [language/canine/tydiqa/preproc_test.py](language/canine/tydiqa/preproc_test.py)
- [language/mentionmemory/modules/mention_losses.py](language/mentionmemory/modules/mention_losses.py)
- [language/mentionmemory/tasks/mention_based_entity_qa_task.py](language/mentionmemory/tasks/mention_based_entity_qa_task.py)
- [language/mentionmemory/tasks/mention_based_entity_qa_task_test.py](language/mentionmemory/tasks/mention_based_entity_qa_task_test.py)
- [language/mentionmemory/tasks/mention_memory_task.py](language/mentionmemory/tasks/mention_memory_task.py)
- [language/mentionmemory/tasks/mention_memory_task_test.py](language/mentionmemory/tasks/mention_memory_task_test.py)
- [language/mentionmemory/tasks/readtwice_task.py](language/mentionmemory/tasks/readtwice_task.py)
- [language/mentionmemory/tasks/relation_classifier_task.py](language/mentionmemory/tasks/relation_classifier_task.py)
- [language/mentionmemory/tasks/text_classifier.py](language/mentionmemory/tasks/text_classifier.py)
- [language/mentionmemory/utils/mention_utils.py](language/mentionmemory/utils/mention_utils.py)
- [language/mentionmemory/utils/metric_utils.py](language/mentionmemory/utils/metric_utils.py)
- [language/multiberts/2m_vs_1m.ipynb](language/multiberts/2m_vs_1m.ipynb)
- [language/multiberts/README.md](language/multiberts/README.md)
- [language/multiberts/coref.ipynb](language/multiberts/coref.ipynb)
- [language/multiberts/multi_vs_original.ipynb](language/multiberts/multi_vs_original.ipynb)
- [language/multiberts/multibootstrap.py](language/multiberts/multibootstrap.py)
- [language/qresp/README.md](language/qresp/README.md)
- [language/totto/baseline_preprocessing/preprocess_data_main.py](language/totto/baseline_preprocessing/preprocess_data_main.py)
- [language/totto/baseline_preprocessing/preprocess_utils.py](language/totto/baseline_preprocessing/preprocess_utils.py)

</details>



## Purpose and Scope

This document provides an overview of the foundational language models in the repository. These models serve as the backbone for various natural language processing tasks and applications. This section focuses on three key model architectures:

1. **CANINE** - A character-aware neural network that processes text at the character level
2. **MentionMemory** - An entity-aware encoder with memory augmentation capabilities
3. **MultiBERTs** - A collection of BERT models with different random seeds for statistical robustness analysis

For information about task-specific systems that build on these core models, see [Task-Specific Systems](#4).

## Overview of Core Language Models

The core language models in this repository provide different approaches to text representation, addressing specific challenges in language understanding.

```mermaid
graph TD
    subgraph "Core Language Models Architecture"
        CANINE["CANINE<br/>(Character-level Processing)"]
        MentionMemory["MentionMemory<br/>(Entity-aware Processing)"]
        MultiBERTs["MultiBERTs<br/>(Statistical Robustness)"]
        
        CANINE --> |"No tokenization<br/>needed"| CharFeatures["Character-level<br/>Features"]
        MentionMemory --> |"Entity-aware<br/>representations"| EntityFeatures["Entity-enhanced<br/>Features"]
        MultiBERTs --> |"Multiple seeds<br/>for analysis"| RobustFeatures["Statistically Robust<br/>Features"]
        
        CharFeatures --> Applications
        EntityFeatures --> Applications
        RobustFeatures --> Applications
        
        Applications["Downstream Applications<br/>(QA, Classification, etc.)"]
    end
```

Sources:
- [language/canine/modeling.py]()
- [language/mentionmemory/tasks/mention_memory_task.py]()
- [language/multiberts/README.md]()

## CANINE: Character-Aware Neural Network Encoder

CANINE is a character-level transformer model that processes text directly at the character level without tokenization. This makes it particularly effective for multilingual applications and languages with complex morphology.

### Architecture and Processing Flow

CANINE uses a novel approach that processes character sequences efficiently by:
1. Embedding characters using a hash-based approach
2. Initial encoding with a shallow transformer
3. Downsampling characters to "molecules" (compressed representations)
4. Processing molecules with a deep transformer stack
5. Upsampling back to characters for final output

```mermaid
graph TD
    subgraph "CANINE Architecture"
        Input["Character Input<br/>(Unicode Codepoints)"] --> HashEmbed["Hash-based<br/>Character Embeddings"]
        HashEmbed --> InitialEncoder["Initial Character<br/>Encoder (Transformer)"]
        InitialEncoder --> Downsampling["Downsampling<br/>(chars → molecules)"]
        Downsampling --> DeepBERT["Deep BERT Stack<br/>(process molecules)"]
        DeepBERT --> Upsampling["Upsampling<br/>(molecules → chars)"]
        Upsampling --> FinalEncoder["Final Character<br/>Encoder"]
        
        DeepBERT --> Pooler["CLS Pooler<br/>(for classification)"]
        
        FinalEncoder --> SequenceOutput["Sequence Output<br/>(per-character)"]
        Pooler --> PooledOutput["Pooled Output<br/>(whole sequence)"]
    end
```

Sources:
- [language/canine/modeling.py:74-83]()
- [language/canine/modeling.py:211-221]()
- [language/canine/modeling.py:242-264]()
- [language/canine/modeling.py:276-309]()
- [language/canine/modeling.py:386-425]()

### Key Components

#### Character Embedding
CANINE uses a hash-based embedding approach instead of a traditional lookup table, which allows it to handle any Unicode character without an explicit vocabulary.

```python
def _embed_chars(self, codepoints, segment_ids):
    # Hash-based character embedding
    embed_seq = self._embed_hash_buckets(
        ids=codepoints,
        embedding_size=self.config.hidden_size,
        num_hashes=self.config.num_hash_functions,
        num_buckets=self.config.num_hash_buckets,
        initializer_range=self.config.initializer_range)
    # Add position and segment embeddings
    return bert_modeling.embedding_postprocessor(
        input_tensor=embed_seq,
        use_token_type=True,
        token_type_ids=segment_ids,
        token_type_vocab_size=self.config.type_vocab_size,
        token_type_embedding_name="segment_embeddings",
        use_position_embeddings=True,
        position_embedding_name="char_position_embeddings",
        initializer_range=self.config.initializer_range,
        max_position_embeddings=self.config.max_positions,
        dropout_prob=dropout_prob)
```

Sources:
- [language/canine/modeling.py:198-234]()
- [language/canine/modeling.py:554-593]()

#### Downsampling and Upsampling
The model efficiently handles long character sequences through downsampling and upsampling operations:

```mermaid
graph LR
    subgraph "CANINE Downsampling/Upsampling"
        CharSeq["Character Sequence<br/>(e.g., length 128)"] --> Conv1d["Conv1D<br/>(kernel_size=downsampling_rate<br/>stride=downsampling_rate)"]
        Conv1d --> MoleculeSeq["Molecule Sequence<br/>(length 128/rate)"]
        MoleculeSeq --> DeepProcessing["Deep BERT<br/>Processing"]
        DeepProcessing --> ProcessedMol["Processed<br/>Molecules"]
        
        ProcessedMol ---> Repeat["Repeat Each<br/>Molecule"]
        Repeat --> RepeatedMol["Repeated Molecules<br/>(restored length)"]
        RepeatedMol --> UpConv["Conv1D<br/>(kernel_size=upsampling_kernel_size<br/>stride=1)"]
        UpConv --> CharOutput["Character-level<br/>Output"]
    end
```

Sources:
- [language/canine/modeling.py:276-309]()
- [language/canine/modeling.py:439-464]()

### Configuration Options

CANINE offers several configuration options to control its behavior:

| Parameter | Description | Default |
|-----------|-------------|---------|
| `downsampling_rate` | Factor by which to compress the sequence | 4 |
| `upsampling_kernel_size` | Size of kernel for upsampling convolution | 4 |
| `num_hash_functions` | Number of hash functions for character embedding | 8 |
| `num_hash_buckets` | Number of hash buckets for character embedding | 16384 |
| `hidden_size` | Size of hidden layers | 768 |
| `num_hidden_layers` | Number of transformer layers in BERT stack | 12 |
| `num_attention_heads` | Number of attention heads | 12 |

Sources:
- [language/canine/modeling.py:36-57]()

## MentionMemory: Entity-Aware Memory System

MentionMemory extends transformer-based language models with the ability to recognize, encode, and retrieve entity mentions. It maintains a memory of entity representations that can be accessed during processing.

### Architecture Overview

The MentionMemory system consists of:
1. A transformer-based text encoder
2. Entity mention extraction
3. Memory retrieval components
4. Entity-aware loss functions

```mermaid
graph TD
    subgraph "MentionMemory Architecture"
        Input["Input Text<br/>(with mention markers)"] --> Encoder["MentionMemoryEncoder"]
        Encoder --> MentionExtraction["Mention<br/>Extraction"]
        MentionExtraction --> QueryProjection["Query<br/>Projection"]
        QueryProjection --> MemoryRetrieval["Memory<br/>Retrieval"]
        
        MemoryBank[("Memory Bank<br/>(entity representations)")] --> MemoryRetrieval
        
        MemoryRetrieval --> EnhancedEncodings["Enhanced<br/>Representations"]
        
        EnhancedEncodings --> |"MLM"| MLMTask["Masked Language<br/>Modeling"]
        EnhancedEncodings --> |"Entity Linking"| ELTask["Entity<br/>Linking"]
        EnhancedEncodings --> |"Coreference"| CorefTask["Coreference<br/>Resolution"]
        EnhancedEncodings --> |"MTB"| MTBTask["Matching<br/>The Blanks"]
    end
```

Sources:
- [language/mentionmemory/tasks/mention_memory_task.py]()
- [language/mentionmemory/tasks/mention_based_entity_qa_task.py]()
- [language/mentionmemory/modules/mention_losses.py]()

### Key Training Objectives

MentionMemory is trained with multiple objectives:

1. **Masked Language Modeling (MLM)**: Standard masked token prediction
2. **Entity Linking**: Encouraging the model to retrieve the correct entity from memory
3. **Coreference Resolution**: Learning to identify different mentions of the same entity
4. **Matching The Blanks (MTB)**: Improving entity representations through context matching

```mermaid
graph TD
    subgraph "MentionMemory Training Objectives"
        InputText["Input Text"] --> Encoder["MentionMemory<br/>Encoder"]
        Encoder --> Losses["Combined<br/>Losses"]
        
        MLM["MLM Loss<br/>(token prediction)"] --> Losses
        EntityLinking["Entity Linking<br/>(memory retrieval)"] --> Losses
        Coref["Coreference<br/>(same entity detection)"] --> Losses
        MTB["MTB<br/>(context similarity)"] --> Losses
        SamePassage["Same Passage<br/>(retrieval penalty)"] --> Losses
        
        Losses --> |"Backprop"| Update["Update<br/>Parameters"]
    end
```

Sources:
- [language/mentionmemory/tasks/mention_memory_task.py:77-175]()
- [language/mentionmemory/modules/mention_losses.py:27-197]()

### Memory Mechanism

One of the key innovations in MentionMemory is its memory storage and retrieval mechanism:

```python
# Retrieval from memory is done through attention calculations
memory_attention_weights = jnp.einsum('bmh,mkh->bmk', mention_memory_keys, memory_keys)
```

The system maintains several types of memory components:
- Memory keys: Used for lookup/retrieval
- Memory values: Stored entity information
- Memory identifiers: Unique identifiers for entities
- Memory entity IDs: Entity identifiers for linking

The model supports different memory update strategies and can be configured with various memory sizes and dimensions.

Sources:
- [language/mentionmemory/tasks/mention_memory_task_test.py:145-183]()
- [language/mentionmemory/tasks/mention_based_entity_qa_task.py:30-62]()

## MultiBERTs: Model Robustness Analysis

MultiBERTs is not a single model but a collection of BERT models and statistical tools to support robust research. It helps distinguish findings that apply to a specific model instance from those that generalize across model architectures.

### Model Collection

MultiBERTs provides:
- 25 BERT-Base models trained with the same hyperparameters but different random seeds
- 140 checkpoints (28 checkpoints from different training stages for the first 5 models)
- Statistical analysis tools

```mermaid
graph TD
    subgraph "MultiBERTs Framework"
        Pretraining["BERT Pretraining<br/>(25 random seeds)"] --> CheckpointCollection["Checkpoint<br/>Collection"]
        
        CheckpointCollection --> |"Multiple finetuning<br/>runs"| Evaluations["Task<br/>Evaluations"]
        
        Evaluations --> BootstrapAnalysis["Multi-Bootstrap<br/>Analysis"]
        
        BootstrapAnalysis --> Findings["Robust<br/>Research Findings"]
    end
```

Sources:
- [language/multiberts/README.md:1-23]()
- [language/multiberts/multibootstrap.py:15-26]()

### Multi-Bootstrap Analysis

The repository includes a statistical framework called "multi-bootstrap" that can account for multiple sources of variance:

1. Variation between pretraining checkpoints
2. Variance due to a finite evaluation set
3. Variation due to fine-tuning procedure

```mermaid
flowchart TD
    subgraph "Multi-Bootstrap Analysis"
        PretTrainData["Pretraining Data"] --> |"different seeds"| Seeds["Multiple<br/>BERT Seeds"]
        
        Seeds --> |"finetune"| Finetune["Multiple<br/>Finetuning Runs"]
        
        Finetune --> Predictions["Predictions on<br/>Evaluation Data"]
        
        Predictions --> |"bootstrap analysis"| Bootstrap["Multi-Bootstrap<br/>Sampling"]
        
        Bootstrap --> Stats["Statistical<br/>Analysis"]
        
        Stats --> |"p-values<br/>confidence intervals"| Results["Robust<br/>Conclusions"]
    end
```

The approach supports:
- Paired analysis for interventions on the same checkpoints
- Unpaired analysis for comparing different model families
- Computation of confidence intervals and p-values

Sources:
- [language/multiberts/multibootstrap.py:27-156]()
- [language/multiberts/2m_vs_1m.ipynb]()
- [language/multiberts/multi_vs_original.ipynb]()

### Example Usage

MultiBERTs can be used to analyze questions like:
1. Does additional pretraining improve model performance?
2. Is a specific debiasing intervention effective across model instances?
3. How much variation in performance is due to random initialization vs. evaluation set sampling?

The statistical framework provides functions for bootstrap sampling and reporting confidence intervals:

```python
def multibootstrap(run_info, preds, labels, score_fn, 
                   paired_seeds=False, sample_seeds=True,
                   sample_examples=True, nboot=500):
    # Compute bootstrap samples of score_fn
    # Returns List[Tuple[float, float]] of bootstrap samples
    
def report_ci(samples, c=0.95, abs_threshold=None, rel_threshold=None):
    # Report confidence intervals and statistical tests
    # Returns statistics as dict
```

Sources:
- [language/multiberts/multibootstrap.py:27-60]()
- [language/multiberts/multibootstrap.py:159-228]()

## Comparison of Core Models

The following table summarizes the key differences between the core language models:

| Model | Representation Level | Key Innovation | Main Advantage |
|-------|---------------------|----------------|----------------|
| CANINE | Character-level | Hash-based embeddings<br>Downsampling/upsampling | No tokenization needed<br>Language-agnostic |
| MentionMemory | Entity-aware | Memory bank for entities<br>Entity retrieval | Better handling of entities<br>Long-range dependencies |
| MultiBERTs | Multiple instances | Statistical framework<br>25 random seeds | Robust analysis<br>Distinguish model vs. architecture effects |

Sources:
- [language/canine/modeling.py]()
- [language/mentionmemory/tasks/mention_memory_task.py]()
- [language/multiberts/README.md]()

## Integration Between Models

While each core model has its unique architecture and strengths, they share common interfaces that allow them to be used in similar downstream applications:

```mermaid
graph LR
    subgraph "Core Models Integration Flow"
        Input["Input Text"] --> ModelChoice{"Choose Model"}
        
        ModelChoice -->|"Character-level<br/>processing"| CANINE["CANINE"]
        ModelChoice -->|"Entity-aware<br/>processing"| MentionMemory["MentionMemory"]
        ModelChoice -->|"Statistical<br/>robustness"| MultiBERTs["MultiBERTs"]
        
        CANINE --> Representations["Text<br/>Representations"]
        MentionMemory --> Representations
        MultiBERTs --> Representations
        
        Representations --> Applications["Downstream<br/>Applications"]
    end
```

The models can be used interchangeably in many downstream applications through their common interfaces:
- All models provide sequence and pooled outputs
- They support similar tokenization/encoding pipelines
- The evaluation frameworks can be applied across models

Sources:
- [language/canine/modeling.py:601-623]()
- [language/mentionmemory/tasks/mention_memory_task.py]()
- [language/multiberts/README.md]()

---

