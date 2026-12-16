# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [language/boolq/utils/ops_test.py](language/boolq/utils/ops_test.py)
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
- [language/compgen/csl/augment/generate_synthetic_examples_beam.py](language/compgen/csl/augment/generate_synthetic_examples_beam.py)
- [language/conpono/cpc/run_bilin_cpc.py](language/conpono/cpc/run_bilin_cpc.py)
- [language/conpono/cpc/run_cc_cpc.py](language/conpono/cpc/run_cc_cpc.py)
- [language/diffqg/annotation.py](language/diffqg/annotation.py)
- [language/diffqg/metrics.py](language/diffqg/metrics.py)
- [language/diffqg/run_metrics.py](language/diffqg/run_metrics.py)
- [language/fruit/README_PIPELINE.md](language/fruit/README_PIPELINE.md)
- [language/fruit/__init__.py](language/fruit/__init__.py)
- [language/fruit/requirements.txt](language/fruit/requirements.txt)
- [language/fruit/scripts/__init__.py](language/fruit/scripts/__init__.py)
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
- [language/orqa/ops/orqa_ops.cc](language/orqa/ops/orqa_ops.cc)
- [language/qresp/README.md](language/qresp/README.md)
- [language/totto/README.md](language/totto/README.md)
- [language/totto/baseline_preprocessing/__init__.py](language/totto/baseline_preprocessing/__init__.py)
- [language/totto/baseline_preprocessing/preprocess_data_main.py](language/totto/baseline_preprocessing/preprocess_data_main.py)
- [language/totto/baseline_preprocessing/preprocess_utils.py](language/totto/baseline_preprocessing/preprocess_utils.py)
- [language/totto/create_table_to_text_html.py](language/totto/create_table_to_text_html.py)
- [language/totto/eval_pipeline_test.py](language/totto/eval_pipeline_test.py)
- [language/totto/prepare_predictions_for_eval.py](language/totto/prepare_predictions_for_eval.py)
- [language/totto/prepare_references_for_eval.py](language/totto/prepare_references_for_eval.py)
- [language/totto/table_to_text_html_utils.py](language/totto/table_to_text_html_utils.py)
- [language/totto/table_to_text_utils.py](language/totto/table_to_text_utils.py)
- [language/totto/table_to_text_utils_test.py](language/totto/table_to_text_utils_test.py)
- [language/totto/totto_eval.sh](language/totto/totto_eval.sh)
- [language/totto/totto_parent_eval.py](language/totto/totto_parent_eval.py)
- [language/wikipedia_anchors/README.md](language/wikipedia_anchors/README.md)
- [language/wino_dict/create_new_words.py](language/wino_dict/create_new_words.py)
- [language/wino_dict/generate.py](language/wino_dict/generate.py)
- [language/wino_dict/utils.py](language/wino_dict/utils.py)

</details>



This document provides a comprehensive overview of the Google Research Language repository, which contains a diverse collection of research systems, models, datasets, and evaluation frameworks focused on natural language understanding, generation, and evaluation. The repository encompasses character-level models, entity-aware memory systems, statistical robustness frameworks, and specialized evaluation datasets and metrics.

This overview will introduce the main systems in the repository and explain how they relate to each other. The document serves as an entry point to understand the broader architecture before diving into specific components covered in more detail in their dedicated pages.

## Repository Organization

The Language repository is organized around several key areas of natural language processing research:

```mermaid
flowchart TD
    subgraph "Core Language Models"
        direction LR
        CANINE["CANINE<br/>Character-level Model"]
        MentionMemory["MentionMemory<br/>Entity-aware Memory"]
        MultiBERTs["MultiBERTs<br/>Statistical Robustness"]
        REALM["REALM<br/>Retrieval-augmented Model"]
    end

    subgraph "Evaluation Datasets & Frameworks"
        direction LR
        ToTTo["ToTTo<br/>Table-to-Text"]
        DiffQG["DiffQG<br/>Question Generation"]
        WinoDict["WinoDict<br/>Definition Understanding"]
        ASQA["ASQA<br/>Ambiguous QA"]
        PARENT["PARENT<br/>Table-to-Text Metric"]
    end

    subgraph "Task-Specific Systems"
        direction LR
        XSP["XSP<br/>Natural Language to SQL"]
        NQL["NQL<br/>Neural Query Language"]
        FRUIT["FRUIT<br/>Wikipedia Editing Pipeline"]
        TempLAMA["TempLAMA<br/>Temporal Knowledge"]
    end

    subgraph "Utilities & Frameworks"
        direction LR
        MCD["MCD<br/>Maximizing Compound Divergence"]
        Multibootstrap["Multibootstrap<br/>Statistical Analysis"]
    end

    CANINE -.-> WinoDict
    MentionMemory -.-> ASQA
    MultiBERTs --> Multibootstrap
    ToTTo --> PARENT
    FRUIT --> DiffQG
```

Sources: [language/canine/modeling.py], [language/totto/README.md], [language/fruit/README_PIPELINE.md], [language/multiberts/README.md], [language/mentionmemory/tasks/mention_memory_task_test.py], [language/diffqg/metrics.py], [language/wino_dict/create_new_words.py]

## Core Language Models

The repository contains several innovative language model architectures that address different challenges in NLP:

### CANINE

CANINE (Character-Aware Neural Network Encoder) is a character-level model that processes text directly at the character level without tokenization. This makes it particularly valuable for multilingual applications and languages with complex morphology.

Key characteristics:
- Processes raw Unicode characters without tokenization
- Uses hash-based character embeddings
- Employs a downsampling-upsampling architecture
- Incorporates a deep BERT-like transformer stack

```mermaid
flowchart TD
    subgraph "CANINE_Architecture"
        direction TB
        Input["Unicode Characters"] --> Hash["Hash-based Embedding"]
        Hash --> InitChar["Initial Character Encoder"]
        InitChar --> Downsample["Downsample to Molecules"]
        Downsample --> BERT["Deep BERT Stack"]
        BERT --> Upsample["Upsample to Characters"]
        Upsample --> FinalChar["Final Character Encoder"]
        BERT --> Pooler["Pooler (for Classification)"]
    end
```

Sources: [language/canine/modeling.py:74-623]

### MentionMemory

MentionMemory is an entity-aware memory augmentation system that enhances language models with the ability to store and retrieve information about entity mentions, improving performance on entity-related tasks.

Key characteristics:
- Maintains a memory bank of entity mentions
- Performs entity linking during processing
- Supports entity-aware question answering
- Employs coreference resolution for entity tracking

```mermaid
flowchart TD
    subgraph "MentionMemory_System"
        direction TB
        Input["Input Text"] --> MentionExtract["Mention Extraction"]
        MentionExtract --> Query["Memory Query"]
        MemoryBank[("Memory Bank")] --> Query
        Query --> Retrieve["Memory Retrieval"]
        Retrieve --> Attend["Attention Mechanism"]
        Attend --> Update["Update Entity Encodings"]
        Update --> Output["Enhanced Representations"]
    end
```

Sources: [language/mentionmemory/tasks/mention_memory_task_test.py], [language/mentionmemory/utils/metric_utils.py], [language/mentionmemory/tasks/mention_based_entity_qa_task.py]

### MultiBERTs

MultiBERTs provides a framework for robust statistical analysis of BERT-based models. It includes multiple BERT model reproductions trained with different random seeds to enable distinguishing between findings that apply to specific model instances versus those that generalize across the training procedure.

Key characteristics:
- 25 BERT-Base models with different random seeds
- 28 checkpoints during training for the first 5 models
- Statistical library for bootstrap analysis
- Facilitates analysis of model robustness

```mermaid
flowchart TD
    subgraph "MultiBERTs_Framework"
        direction TB
        Seeds["Multiple Random Seeds"] --> Train["BERT Pretraining"]
        Train --> Models["25 BERT Model Variants"]
        Models --> Analysis["Statistical Analysis"]
        Analysis --> Bootstrap["Multibootstrap Library"]
        Bootstrap --> CI["Confidence Intervals"]
        Bootstrap --> Significance["Statistical Significance"]
    end
```

Sources: [language/multiberts/README.md], [language/multiberts/multibootstrap.py:16-228]

## Evaluation Datasets & Frameworks

The repository includes several specialized datasets and evaluation frameworks:

### ToTTo (Table-to-Text Generation)

ToTTo is an English table-to-text dataset with over 120,000 training examples that proposes a controlled generation task: given a Wikipedia table and highlighted cells, produce a one-sentence description.

Key characteristics:
- Tables from English Wikipedia with descriptions
- Highlighted cells in tables
- Cleaned and corrected descriptions
- Customized evaluation metrics (PARENT)

```mermaid
flowchart LR
    subgraph "ToTTo_Pipeline"
        direction TB
        Table["Wikipedia Table"] --> Highlight["Highlight Cells"]
        Highlight --> Process["Preprocess Table"]
        Process --> Generate["Generate Description"]
        Generate --> Evaluate["Evaluate with PARENT"]
    end
```

Sources: [language/totto/README.md], [language/totto/totto_parent_eval.py], [language/totto/baseline_preprocessing/preprocess_data_main.py]

### DiffQG (Differential Question Generation)

DiffQG provides metrics for evaluating question generation models, particularly focusing on differential question generation based on changes in text.

Key characteristics:
- Evaluates question generation quality
- Supports multiple reference questions
- Computes metrics like ROUGE, BLEU, and BLEURT
- Handles paired annotations for pre/post edit questions

```mermaid
flowchart TD
    subgraph "DiffQG_Evaluation"
        direction TB
        Base["Base Text"] --> Target["Edited Text"]
        Base & Target --> Extract["Extract Changes"]
        Extract --> Generate["Generate Questions"]
        Generate --> Evaluate["Evaluate Quality"]
        Evaluate --> Metrics["ROUGE/BLEU/BLEURT"]
    end
```

Sources: [language/diffqg/metrics.py], [language/diffqg/run_metrics.py], [language/diffqg/annotation.py]

### WinoDict (Definition Understanding)

WinoDict is a dataset for evaluating language models' understanding of word definitions, using a Winograd-style format to test comprehension.

Key characteristics:
- Tests understanding of word definitions
- Generates synthetic word examples
- Morphology-aware word generation
- Winograd-style evaluation format

```mermaid
flowchart TD
    subgraph "WinoDict_Framework"
        direction TB
        Word["Generate New Word"] --> Morph["Apply Morphology Rules"]
        Morph --> Define["Create Definition"]
        Define --> Template["Insert in Winograd Template"]
        Template --> Evaluate["Evaluate Understanding"]
    end
```

Sources: [language/wino_dict/create_new_words.py], [language/wino_dict/utils.py], [language/wino_dict/generate.py]

## Data Processing Frameworks

### FRUIT (Wikipedia Editing Pipeline)

FRUIT is a data collection pipeline used to produce distantly supervised annotations from pairs of Wikipedia snapshots, designed to help train models for text generation and editing.

Key characteristics:
- Processes Wikipedia snapshots
- Extracts article text and entity mentions
- Converts data to various formats for training
- Supports different data processing approaches

```mermaid
flowchart TD
    subgraph "FRUIT_Pipeline"
        direction TB
        XML["Wikipedia XML Dump"] --> JSONL["Convert to JSONL"]
        JSONL --> Extract["Extract Redirects"]
        Extract --> Process["Process Snapshots"]
        Process --> Filter["Filter for Generation"]
        Filter --> Convert["Convert to TFRecords"]
    end
```

Sources: [language/fruit/README_PIPELINE.md], [language/fruit/requirements.txt]

## Relationships Between Components

The systems in the Language repository can be used together to create more complex NLP pipelines:

```mermaid
flowchart LR
    subgraph "Model_Development"
        CANINE["CANINE"] --> CharFeatures["Character Features"]
        MentionMemory["MentionMemory"] --> EntityFeatures["Entity Features"]
        MultiBERTs["MultiBERTs"] --> Robustness["Robustness Analysis"]
    end

    subgraph "Data_Processing"
        FRUIT["FRUIT"] --> ProcessedData["Processed Wikipedia Data"]
        ProcessedData --> TrainingData["Training Data"]
    end

    subgraph "Evaluation"
        ToTTo["ToTTo"] --> TableMetrics["Table-to-Text Metrics"]
        DiffQG["DiffQG"] --> QuestionMetrics["Question Generation Metrics"]
        WinoDict["WinoDict"] --> DefinitionMetrics["Definition Understanding Metrics"]
    end

    CharFeatures --> TrainingData
    EntityFeatures --> TrainingData
    
    TrainingData --> ModelTraining["Model Training"]
    
    ModelTraining --> Evaluation["Model Evaluation"]
    
    TableMetrics --> Evaluation
    QuestionMetrics --> Evaluation
    DefinitionMetrics --> Evaluation
    
    Evaluation --> Robustness
```

Sources: [language/canine/modeling.py], [language/mentionmemory/tasks/mention_memory_task_test.py], [language/multiberts/README.md], [language/fruit/README_PIPELINE.md], [language/totto/README.md], [language/diffqg/metrics.py], [language/wino_dict/generate.py]

## Key Technologies Matrix

The following table summarizes the core technologies in the Language repository and their primary capabilities:

| System | Primary Purpose | Key Technical Innovation | Application Areas |
|--------|----------------|--------------------------|-------------------|
| CANINE | Character-level encoding | Direct character processing without tokenization | Multilingual NLP, Morphologically rich languages |
| MentionMemory | Entity memory augmentation | Entity-aware memory retrievals | Entity-related tasks, Question answering |
| MultiBERTs | Statistical robustness analysis | Multiple model reproductions | Robustness analysis, Confidence interval estimation |
| ToTTo | Table-to-text generation | Controlled text generation from tables | Data-to-text generation, Structured data summarization |
| DiffQG | Question generation evaluation | Differential question evaluation metrics | Question generation, Edit-aware NLP |
| WinoDict | Definition understanding evaluation | Synthetic word definition tests | Word sense understanding, Definition comprehension |
| FRUIT | Wikipedia data processing | Wikipedia snapshot differential analysis | Data preprocessing, Text generation training |

Sources: [language/canine/modeling.py], [language/mentionmemory/tasks/mention_memory_task_test.py], [language/multiberts/README.md], [language/totto/README.md], [language/diffqg/metrics.py], [language/wino_dict/create_new_words.py], [language/fruit/README_PIPELINE.md]

## Getting Started

To begin working with the Language repository, you'll typically need to:

1. Clone the repository: 
   ```
   git clone https://github.com/google-research/language.git language_repo
   cd language_repo
   ```

2. Install system-specific dependencies (see individual system READMEs)

3. Explore the specific system you're interested in by referring to its dedicated wiki page

For more detailed instructions on each system, refer to the corresponding pages in this wiki.

Sources: [language/totto/README.md:23-37]

---

# Page: Core Language Models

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

# Page: CANINE - Character-Aware Neural Network Encoder

# CANINE - Character-Aware Neural Network Encoder

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [language/canine/README.md](language/canine/README.md)
- [language/canine/bert_modeling.py](language/canine/bert_modeling.py)
- [language/canine/bert_optimization.py](language/canine/bert_optimization.py)
- [language/canine/config_utils.py](language/canine/config_utils.py)
- [language/canine/local_attention.py](language/canine/local_attention.py)
- [language/canine/modeling.py](language/canine/modeling.py)
- [language/canine/modeling_test.py](language/canine/modeling_test.py)
- [language/canine/special_codepoints.py](language/canine/special_codepoints.py)
- [language/canine/tensor_contracts.py](language/canine/tensor_contracts.py)
- [language/canine/tensor_contracts_test.py](language/canine/tensor_contracts_test.py)
- [language/canine/tydiqa/README.md](language/canine/tydiqa/README.md)
- [language/canine/tydiqa/char_splitter.py](language/canine/tydiqa/char_splitter.py)
- [language/canine/tydiqa/data.py](language/canine/tydiqa/data.py)
- [language/canine/tydiqa/preproc.py](language/canine/tydiqa/preproc.py)
- [language/canine/tydiqa/preproc_test.py](language/canine/tydiqa/preproc_test.py)
- [language/qresp/README.md](language/qresp/README.md)
- [language/templama/README.md](language/templama/README.md)
- [language/templama/install.sh](language/templama/install.sh)
- [language/templama/prepare_data.sh](language/templama/prepare_data.sh)
- [language/templama/sling2facts.py](language/templama/sling2facts.py)
- [language/templama/templama.py](language/templama/templama.py)
- [language/templama/templates.csv](language/templama/templates.csv)

</details>



## Purpose and Scope

This document describes CANINE (Character-Aware Neural Network Encoder), a tokenization-free, vocabulary-free deep language encoder that works directly with character inputs rather than tokens. CANINE is designed to process raw text at the character level, making it language-agnostic and particularly well-suited for multilingual applications. This page covers the architecture, core components, and implementation details of the CANINE model.

## Overview

CANINE is fundamentally different from traditional language models like BERT in that it avoids the tokenization step, operating directly on Unicode codepoints (characters). This approach offers several benefits:

- **Language-agnostic**: No need to create language-specific tokenizers
- **Simplicity**: Eliminates complex tokenization and vocabulary management
- **Universality**: Handles any script or language uniformly
- **Handling rare characters**: No out-of-vocabulary issues

The model maintains competitive performance with subword-based models while simplifying the overall pipeline.

Sources: [language/canine/README.md:1-108](), [language/canine/modeling.py:15-196]()

## Architecture

CANINE's architecture consists of several key stages designed to efficiently process character-level inputs while maintaining computational efficiency:

```mermaid
flowchart TD
    subgraph "CANINE Architecture"
        A["Character Input<br/>(Unicode Codepoints)"] --> B["Character Embedding<br/>(Hash-based)"]
        B --> C["Initial Character Encoding<br/>(Shallow Transformer)"]
        C --> D["Downsampling<br/>(Characters → Molecules)"]
        D --> E["Deep BERT Stack<br/>(Molecule Processing)"]
        E --> F["Upsampling<br/>(Molecules → Characters)"]
        F --> G["Final Character Encoding<br/>(Character-level Output)"]
        
        E --> H["Pooler<br/>(for Classification)"]
        
        G --> I["Sequence Output<br/>(Character-level Representations)"]
        H --> J["Pooled Output<br/>(Sequence Representation)"]
    end
```

The model processes text through these main stages:
1. Character embedding using hash-based representations
2. Initial character encoding using a shallow transformer
3. Downsampling characters to "molecules" (groups of characters)
4. Processing molecules using a deep BERT-like transformer stack
5. Upsampling the molecules back to character-level
6. Final character encoding to generate rich contextual representations

Sources: [language/canine/modeling.py:74-623](). [language/canine/README.md:15-22]()

## Core Components

### CanineModelConfig

The `CanineModelConfig` class defines the configuration parameters for the CANINE model:

```mermaid
classDiagram
    class CanineModelConfig {
        +int downsampling_rate
        +int upsampling_kernel_size
        +int num_hash_functions
        +int num_hash_buckets
        +int local_transformer_stride
        +int hidden_size
        +int num_hidden_layers
        +int num_attention_heads
        +int intermediate_size
        +string hidden_act
        +float hidden_dropout_prob
        +float attention_probs_dropout_prob
        +int type_vocab_size
        +int max_positions
        +float initializer_range
    }
```

Key configuration parameters include:
- **downsampling_rate**: Rate at which characters are grouped into molecules (default: 4)
- **num_hash_functions**: Number of hash functions for character embedding (default: 8)
- **num_hash_buckets**: Size of hash buckets for character embedding (default: 16384)
- **hidden_size**: Size of hidden layers in the model (default: 768)
- **num_hidden_layers**: Number of transformer layers in the BERT stack (default: 12)

Sources: [language/canine/modeling.py:36-57]()

### CanineModel

The `CanineModel` class implements the main architecture, taking character inputs and producing contextual representations:

```mermaid
classDiagram
    class CanineModel {
        +__init__(config, atom_input_ids, atom_input_mask, atom_segment_ids, is_training)
        +_embed_chars()
        +_encode_initial_chars()
        +_chars_to_molecules()
        +_bert_stack()
        +_encode_final_chars()
        +_upsample_molecules_to_chars()
        +_repeat_molecules()
        +_pool()
        +get_sequence_output()
        +get_pooled_output()
        +get_downsampled_layers()
    }
```

The model takes four main inputs:
- **atom_input_ids**: Character IDs (Unicode codepoints)
- **atom_input_mask**: Mask indicating which characters are non-padding
- **atom_segment_ids**: Segment IDs for multi-segment inputs
- **is_training**: Boolean flag to enable/disable dropout during inference

Sources: [language/canine/modeling.py:74-623]()

## Processing Pipeline

### 1. Character Embedding

CANINE uses a hash-based character embedding approach instead of a learned embedding table:

```mermaid
flowchart LR
    A["Character<br/>(Unicode Codepoint)"] --> B["Multiple Hash Functions"]
    B --> C["Hash Buckets"]
    C --> D["Shard Embeddings"]
    D --> E["Concatenated<br/>Character Embedding"]
    
    F["Segment IDs"] --> G["Segment Embeddings"]
    H["Position"] --> I["Position Embeddings"]
    
    E --> J["Combined Embeddings"]
    G --> J
    I --> J
    J --> K["Layer Normalized<br/>Character Embeddings"]
```

Rather than using a fixed vocabulary with one embedding per token, CANINE employs multiple hash functions to map Unicode codepoints to embeddings. This approach:
- Handles the entire Unicode space efficiently
- Avoids out-of-vocabulary issues
- Enables sharing of embeddings between similar characters
- Reduces memory requirements compared to full Unicode embedding tables

The embedding code uses `_hash_bucket_tensors` to create multiple hash representations for each character, which are then concatenated.

Sources: [language/canine/modeling.py:211-593](). [language/canine/special_codepoints.py:1-49]()

### 2. Initial Character Encoding

```mermaid
flowchart LR
    A["Character Embeddings"] --> B["Local Self-Attention<br/>Transformer"]
    B --> C["Initial Character<br/>Representations"]
    
    subgraph "Local Attention Parameters"
        D["local_transformer_stride"]
        E["attend_from_chunk_width"]
        F["attend_to_chunk_width"]
    end
```

The initial character encoding uses a shallow transformer with local attention to efficiently process the character sequence:
- Local attention limits the context window for efficiency
- Characters only attend to nearby characters 
- Configured via `local_transformer_stride` parameter
- Implemented through `local_attention.local_transformer_model`

Sources: [language/canine/modeling.py:242-265](). [language/canine/local_attention.py:49-184]()

### 3. Downsampling (Characters to Molecules)

```mermaid
flowchart LR
    A["Initial Character<br/>Representations"] --> B["1D Convolution<br/>(kernel size = downsampling_rate)"]
    B --> C["Strided Convolution<br/>(stride = downsampling_rate)"]
    C --> D["[CLS] Token<br/>Handling"]
    D --> E["Layer Normalization"]
    E --> F["Downsampled<br/>Molecule Representations"]
```

The downsampling converts character-level representations to "molecules" (groups of characters):
- Uses 1D convolution with kernel size and stride equal to the `downsampling_rate`
- Preserves the [CLS] token separately
- Reduces sequence length by the downsampling rate (typically 4x)
- This enables the deep BERT stack to process longer texts efficiently

Sources: [language/canine/modeling.py:276-309]()

### 4. Deep BERT Stack

```mermaid
flowchart TD
    A["Molecule<br/>Representations"] --> B["Multi-head<br/>Self-attention"]
    B --> C["Feed-forward<br/>Network"]
    C --> D["Layer<br/>Normalization"]
    D --> E["Molecule<br/>Representations<br/>(Layer 1)"]
    
    E -.-> F["Repeated for<br/>num_hidden_layers"]
    
    F --> G["Final Molecule<br/>Representations"]
```

The deep BERT stack processes the molecule representations:
- Standard transformer architecture
- Multiple layers (typically 12)
- Multi-head self-attention
- Residual connections and layer normalization
- Processes the shorter molecule sequence for efficiency

Sources: [language/canine/modeling.py:317-334](). [language/canine/bert_modeling.py:213-634]()

### 5. Upsampling and Final Encoding

```mermaid
flowchart LR
    A["Initial Character<br/>Representations"] --> D["Concat"]
    B["Molecule<br/>Representations"] --> C["Repeat to<br/>Character Length"]
    C --> D
    D --> E["1D Convolution"]
    E --> F["Layer<br/>Normalization"]
    F --> G["Final<br/>Self-attention"]
    G --> H["Final Character<br/>Representations"]
```

The upsampling and final encoding stages:
1. Repeat molecule representations to match character sequence length
2. Concatenate with initial character representations
3. Apply 1D convolution with kernel size = `upsampling_kernel_size`
4. Apply a final transformer layer for character-level outputs

This creates rich character representations that benefit from both local character context and global molecule context.

Sources: [language/canine/modeling.py:386-425](). [language/canine/modeling.py:439-464]()

## Input and Output

### Input Processing

Processing raw text for CANINE is significantly simpler than for tokenization-based models:

```
input_ids = [ord(char) for char in text]  # Convert text to Unicode codepoints
```

The model accepts:
- **atom_input_ids**: Unicode codepoints (integers)
- **atom_input_mask**: Indicators for non-padding positions (1 = real, 0 = padding)
- **atom_segment_ids**: Segment types for multi-segment inputs (e.g., question/answer)

Special codepoints are reserved for control tokens like [CLS], [SEP], [PAD].

Sources: [language/canine/README.md:25-35](). [language/canine/special_codepoints.py:15-49]()

### Outputs

The model provides two primary outputs:

1. **Sequence Output**: Character-level contextual representations
   - Accessible via `get_sequence_output()`
   - Shape: [batch_size, char_seq_length, hidden_size]
   - Use for token-level tasks like tagging

2. **Pooled Output**: Sequence-level representation
   - Accessible via `get_pooled_output()`
   - Shape: [batch_size, hidden_size]
   - Use for classification tasks

Additionally, intermediate representations from the downsampled layer are available through `get_downsampled_layers()`.

Sources: [language/canine/modeling.py:602-623]()

## Usage and Applications

### Basic Usage

```python
# Load configuration and create model
config = CanineModelConfig.from_json_file(model_config_file)
model = CanineModel(config, input_ids, input_mask, segment_ids, is_training)

# Get representations
pooled_repr = model.get_pooled_output()  # For classification
seq_repr = model.get_sequence_output()  # For token-level tasks
```

CANINE has been successfully applied to multilingual tasks, particularly:
- TyDi QA (Question Answering across multiple languages)
- Multilingual sequence labeling
- Cross-lingual transfer

Sources: [language/canine/README.md:25-35](). [language/canine/tydiqa/README.md:1-61]()

### Available Pre-trained Models

Two pre-trained CANINE models are available:

| Model | Description | Parameters |
| --- | --- | --- |
| CANINE-C | Pre-trained with autoregressive character loss | 121M |
| CANINE-S | Pre-trained with subword loss | 121M |

Both models have 12 transformer layers, 768 hidden dimensions, and 12 attention heads.

Sources: [language/canine/README.md:46-57]()

## Practical Considerations

### Sequence Length

When adapting code from token-based models to CANINE:
- Increase maximum sequence length (e.g., from 512 tokens to 2048 characters)
- Adjust hyperparameters derived from length (e.g., document stride, question length)
- Memory requirements are higher than BERT-like models due to longer sequences

Sources: [language/canine/README.md:74-84](). [language/canine/tydiqa/README.md:24-26]()

### Advantages Over Tokenization-Based Models

CANINE provides several advantages over traditional tokenization-based approaches:

1. **Language-Agnostic**: No need for language-specific tokenizers
2. **Simplicity**: Simpler processing pipeline
3. **Rare Characters**: Handles rare characters seamlessly
4. **Cross-Lingual**: Better transfer between languages without shared vocabulary

Sources: [language/canine/README.md:15-22](). [language/canine/README.md:70-88]()

## Implementation Details

### Hash-Based Character Embeddings

CANINE uses multiple hash functions to map characters to embeddings:

```python
# Instead of a direct lookup table like BERT:
#   embedding = embedding_table[token_id]
# CANINE uses hash functions:
hash_bucket_ids = [((char_id + 1) * prime) % num_buckets for prime in primes]
embedding_shards = [embedding_tables[i][hash_bucket_ids[i]] for i in range(num_hashes)]
embedding = concatenate(embedding_shards)
```

This approach:
- Supports the full Unicode space (1,114,111 codepoints) efficiently
- Uses a set of prime numbers for hashing
- Concatenates multiple hash embeddings for robustness
- Provides a fixed-size representation for any character

Sources: [language/canine/modeling.py:530-593](). [language/canine/modeling.py:27-33]()

### Local Attention

For efficiency, CANINE uses local attention in some transformer layers:

```mermaid
flowchart TD
    A["Character Sequence"] --> B["Chunk into Blocks<br/>(stride = local_transformer_stride)"]
    B --> C["Self-attention<br/>Within Blocks"]
    C --> D["Optional Global<br/>First Token Attention"]
    D --> E["Block-processed<br/>Sequence"]
```

Local attention:
- Limits context window size for efficiency
- Characters only attend to nearby characters
- Optionally attends to/from first position globally
- Used in the initial character encoder, but not in the deep BERT stack

Sources: [language/canine/local_attention.py:49-184](). [language/canine/modeling.py:242-265]()

### Downsampling and Upsampling Mechanisms

The downsampling and upsampling mechanisms are critical for handling long character sequences efficiently:

1. **Downsampling**:
   - Convolution with kernel size and stride = downsampling_rate (default 4)
   - Reduces sequence length while capturing local patterns
   - Preserves initial [CLS] token separately

2. **Upsampling**:
   - Repeats molecules to match character sequence length
   - Concatenates with initial character representations
   - Uses convolution with kernel size = upsampling_kernel_size (default 4)
   - Applies an optional final transformer layer

These mechanisms balance computational efficiency with model expressiveness.

Sources: [language/canine/modeling.py:276-309](). [language/canine/modeling.py:439-464]()

## Integration with Downstream Tasks

### TyDi QA Example

CANINE has been adapted for the TyDi QA multilingual question answering task:

```mermaid
flowchart TD
    A["Raw Question & Context<br/>(Character Input)"] --> B["CharacterSplitter<br/>(Unicode Codepoints)"]
    B --> C["CANINE Encoder"]
    C --> D["TyDiQA-specific<br/>Task Layers"]
    D --> E["Span Prediction<br/>(Start/End Positions)"]
    D --> F["Answer Type<br/>Classification"]
```

The integration involves:
- Adapting code to work with character sequences
- Mapping between byte offsets and codepoint positions
- Handling longer sequence lengths in sliding windows

Sources: [language/canine/tydiqa/char_splitter.py:16-84](). [language/canine/tydiqa/README.md:16-56]()

## Performance Characteristics

CANINE requires more memory than equivalent token-based models due to longer sequences but offers advantages:

- Eliminates tokenization bottlenecks
- Reduces preprocessing complexity
- Simplifies multilingual handling
- Handles rare characters and scripts naturally

The model is particularly well-suited for languages with:
- Complex writing systems
- Limited training data
- Morphological richness

When adapting to CANINE, ensure hardware has sufficient memory (typically requiring 16GB+ GPU RAM).

Sources: [language/canine/tydiqa/README.md:24-26](). [language/canine/README.md:70-88]()

---

# Page: MentionMemory - Entity-Aware Memory System

# MentionMemory - Entity-Aware Memory System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [language/asqa/scoring.py](language/asqa/scoring.py)
- [language/boolq/utils/ops.py](language/boolq/utils/ops.py)
- [language/casper/evaluate/top_metrics.py](language/casper/evaluate/top_metrics.py)
- [language/compgen/csl/augment/joint_sampler.py](language/compgen/csl/augment/joint_sampler.py)
- [language/compgen/csl/augment/sampler_utils.py](language/compgen/csl/augment/sampler_utils.py)
- [language/compgen/csl/model/data/write_examples_beam.py](language/compgen/csl/model/data/write_examples_beam.py)
- [language/compgen/csl/targets/target_grammar.py](language/compgen/csl/targets/target_grammar.py)
- [language/decontext/eval.py](language/decontext/eval.py)
- [language/decontext/eval_requirements.txt](language/decontext/eval_requirements.txt)
- [language/massive_translations/README.md](language/massive_translations/README.md)
- [language/mentionmemory/encoders/mention_memory_encoder_test.py](language/mentionmemory/encoders/mention_memory_encoder_test.py)
- [language/mentionmemory/modules/memory_attention_layer_test.py](language/mentionmemory/modules/memory_attention_layer_test.py)
- [language/mentionmemory/modules/mention_losses.py](language/mentionmemory/modules/mention_losses.py)
- [language/mentionmemory/tasks/mention_based_entity_qa_task.py](language/mentionmemory/tasks/mention_based_entity_qa_task.py)
- [language/mentionmemory/tasks/mention_based_entity_qa_task_test.py](language/mentionmemory/tasks/mention_based_entity_qa_task_test.py)
- [language/mentionmemory/tasks/mention_memory_task.py](language/mentionmemory/tasks/mention_memory_task.py)
- [language/mentionmemory/tasks/mention_memory_task_test.py](language/mentionmemory/tasks/mention_memory_task_test.py)
- [language/mentionmemory/tasks/readtwice_task.py](language/mentionmemory/tasks/readtwice_task.py)
- [language/mentionmemory/tasks/relation_classifier_task.py](language/mentionmemory/tasks/relation_classifier_task.py)
- [language/mentionmemory/tasks/text_classifier.py](language/mentionmemory/tasks/text_classifier.py)
- [language/mentionmemory/training/trainer.py](language/mentionmemory/training/trainer.py)
- [language/mentionmemory/utils/checkpoint_utils_test.py](language/mentionmemory/utils/checkpoint_utils_test.py)
- [language/mentionmemory/utils/mention_utils.py](language/mentionmemory/utils/mention_utils.py)
- [language/mentionmemory/utils/metric_utils.py](language/mentionmemory/utils/metric_utils.py)
- [language/miqa/README.md](language/miqa/README.md)
- [language/miqa/data/metaphor_inference_qa.tsv](language/miqa/data/metaphor_inference_qa.tsv)
- [language/orqa/predict/orqa_demo.py](language/orqa/predict/orqa_demo.py)
- [language/serene/text_matcher.py](language/serene/text_matcher.py)
- [language/wino_dict/README.md](language/wino_dict/README.md)

</details>



## Purpose and Scope

MentionMemory is an entity-aware neural encoding system that enhances language models with the ability to track and retrieve information about entity mentions across text. Unlike traditional transformer models that process text as a sequence of tokens, MentionMemory explicitly models entity mentions and maintains a memory bank of their representations, allowing for more effective handling of entity-related tasks.

This document covers the architecture, components, training methodology, and applications of the MentionMemory system. For information about other language systems that use different memory approaches, see [REALM - Retrieval-Augmented Language Model](#2.4).

Sources:
- [language/mentionmemory/encoders/mention_memory_encoder_test.py:38-64]()
- [language/mentionmemory/tasks/mention_memory_task.py:69-75]()

## Core Architecture

MentionMemory extends traditional transformer architectures by adding entity-aware memory mechanisms that track and retrieve information about mentions throughout text.

### High-Level Architecture

```mermaid
flowchart TD
    subgraph "MentionMemory System"
        Input["Input Text"] --> Encoder["MentionMemoryEncoder"]
        Encoder --> Extraction["Mention Extraction"]
        Extraction --> Query["Query Projection"]
        Query --> Retrieval["Memory Retrieval"]
        MemoryBank[("Memory Bank")] --> Retrieval
        Retrieval --> Attention["Attention Mechanism"]
        Attention --> Update["Update Encodings"]
        Update --> Output["Enhanced Representations"]
    end

    subgraph "Memory Bank Structure"
        Keys["Memory Keys\n(Entity Embeddings)"]
        Values["Memory Values\n(Entity Information)"]
        IDs["Memory Entity IDs"]
        TextEntities["Memory Text Entities"]
    end

    Output --> Applications

    subgraph "Applications"
        EntityQA["Entity QA"]
        RelationClassification["Relation Classification"]
        TextClassification["Text Classification"]
    end

    class Encoder,MemoryBank highlight
```

Sources:
- [language/mentionmemory/encoders/mention_memory_encoder_test.py:38-147]()
- [language/mentionmemory/modules/memory_attention_layer_test.py:60-214]()

### Processing Flow

```mermaid
sequenceDiagram
    participant Input as Input Text
    participant MentionExtractor as Mention Extractor
    participant QueryProjector as Query Projector
    participant MemoryAttn as Memory Attention Layer
    participant MemoryBank as Memory Bank
    participant EncodingUpdater as Encoding Updater
    participant Output as Enhanced Output
    
    Input->>MentionExtractor: Text tokens
    Note over MentionExtractor: Identifies entity mentions<br/>in the text (start/end positions)
    MentionExtractor->>QueryProjector: Mention spans
    Note over QueryProjector: Projects mention representations<br/>into memory query space
    QueryProjector->>MemoryAttn: Mention queries
    MemoryAttn->>MemoryBank: Query memory
    Note over MemoryBank: Contains keys, values and<br/>entity identifiers
    MemoryBank->>MemoryAttn: Retrieved entity information
    MemoryAttn->>EncodingUpdater: Attention weights & values
    Note over EncodingUpdater: Updates token representations<br/>with entity information
    EncodingUpdater->>Output: Entity-aware token representations
```

Sources:
- [language/mentionmemory/modules/memory_attention_layer_test.py:84-118]()
- [language/mentionmemory/encoders/mention_memory_encoder_test.py:116-138]()

## Core Components

### MentionMemoryEncoder

The MentionMemoryEncoder is the primary component that processes text to identify and encode entity mentions. It consists of:

1. **Initial Transformer Layers**: Process the input text to get contextual representations.
2. **Mention Extraction**: Identifies entity mentions in the text.
3. **Memory Retrieval**: Uses the identified mentions to query the memory bank.
4. **Representation Update**: Updates the token representations with information retrieved from memory.
5. **Final Transformer Layers**: Further process the updated representations.

Configuration parameters include:
- `memory_key_dim`: Dimensionality of memory keys
- `memory_value_dim`: Dimensionality of memory values
- `hidden_size`: Dimensionality of token representations
- `num_attention_heads`: Number of attention heads
- `num_initial_layers`: Number of transformer layers before memory retrieval
- `num_final_layers`: Number of transformer layers after memory retrieval

Sources:
- [language/mentionmemory/encoders/mention_memory_encoder_test.py:38-64]()
- [language/mentionmemory/tasks/mention_memory_task.py:34-66]()

### MemoryAttentionLayer

The MemoryAttentionLayer manages interactions with the memory bank. It:

1. Projects mention representations to create memory queries.
2. Performs split-based retrieval from the memory bank for efficiency.
3. Computes attention weights for the retrieved memory entries.
4. Returns retrieved information and metadata for downstream use.

Key features:
- Supports disallowing attention to mentions from the same passage
- Configurable attention splits for efficient retrieval
- Top-k retrieval to focus on most relevant memories

Sources:
- [language/mentionmemory/modules/memory_attention_layer_test.py:60-213]()
- [language/mentionmemory/modules/memory_attention_layer_test.py:249-366]()

### Memory Bank

The memory bank stores information about entity mentions as key-value pairs:

- **Memory Keys**: Used for retrieval (matching queries)
- **Memory Values**: Information about entities to be incorporated
- **Memory Identifiers**: Unique identifiers for each memory entry
- **Memory Entity IDs**: Entity IDs associated with each memory entry
- **Memory Text Entities**: Additional entity information for each memory entry

The bank is organized into rows and splits for efficient retrieval.

Sources:
- [language/mentionmemory/encoders/mention_memory_encoder_test.py:127-140]()
- [language/mentionmemory/modules/memory_attention_layer_test.py:283-303]()

## Training Methodology

### MentionMemoryTask

The MentionMemoryTask defines how to train the MentionMemory system using a combination of loss functions:

```mermaid
graph LR
    subgraph "MentionMemoryTask Training"
        MLM["Masked Language Modeling Loss"]
        EL["Entity Linking Loss"]
        Coref["Coreference Resolution Loss"]
        MTB["Matching the Blanks Loss"]
        SameP["Same Passage Memory Loss"]
        SESet["Same Entity Set Retrieval Loss"]
    end

    MLM -->|"predict masked tokens"| TotalLoss
    EL -->|"link mentions to entities"| TotalLoss
    Coref -->|"resolve coreferences"| TotalLoss
    MTB -->|"match similar contexts"| TotalLoss
    SameP -->|"handle passage context"| TotalLoss
    SESet -->|"retrieve related entities"| TotalLoss

    TotalLoss -->|"optimize"| MentionMemory["MentionMemory Model"]
```

Sources:
- [language/mentionmemory/tasks/mention_memory_task.py:76-175]()
- [language/mentionmemory/tasks/mention_memory_task_test.py:28-138]()

### Loss Functions

1. **Masked Language Modeling (MLM) Loss**: Standard masked token prediction loss.
   ```
   mlm_loss, mlm_denom = metric_utils.compute_weighted_cross_entropy(
       mlm_logits, batch['mlm_target_ids'], batch['mlm_target_weights'])
   ```

2. **Entity Linking Loss**: Encourages correct linking of mentions to entities.
   ```
   el_loss, el_metrics, _ = mention_losses.entity_linking_loss(
       memory_encodings, entity_embeddings, mention_target_ids, 
       mention_target_weights, 'dot')
   ```

3. **Coreference Resolution Loss**: Encourages mentions of the same entity to have similar representations.
   ```
   coref_loss, coref_metrics = mention_losses.coreference_resolution_loss(
       memory_encodings, mention_batch_positions, mention_target_ids, 
       batch_size, coref_res_mode, mention_target_is_masked)
   ```

4. **Matching the Blanks (MTB) Loss**: Encourages mentions of the same entity that co-occur with mentions of the same second entity to have similar representations.
   ```
   mtb_loss, mtb_metrics = mention_losses.mtb_loss(
       memory_encodings, mention_batch_positions, mention_target_ids,
       batch_size, mtb_score_mode, mention_target_is_masked)
   ```

5. **Same Passage Memory Loss**: Penalizes attention to mentions from the same passage.

6. **Same Entity Set Retrieval Loss**: Encourages retrieving memories with overlapping entity sets.

Sources:
- [language/mentionmemory/tasks/mention_memory_task.py:135-176]()
- [language/mentionmemory/modules/mention_losses.py:27-197]()

### Trainer Implementation

The training pipeline uses JAX/FLAX for distributed training and includes:

- Data preprocessing to extract mentions and create targets
- Model initialization with memory bank setup
- Distributed training across multiple devices
- Checkpoint saving and loading
- Evaluation metrics tracking

Sources:
- [language/mentionmemory/training/trainer.py:42-113]()
- [language/mentionmemory/training/trainer.py:157-305]()

## Applications

### Entity Question Answering

MentionMemory can be used for entity-based question answering through the `MentionBasedEntityQATask`. This task:

1. Processes questions to identify entity mentions
2. Retrieves relevant entity information from memory
3. Uses attention over retrieved entities to predict answers

Two prediction strategies are implemented:
- `get_predictions_max`: Predicts based on the entity with highest attention weight
- `get_predictions_sum`: Predicts based on entity with highest sum of attention weights

Sources:
- [language/mentionmemory/tasks/mention_based_entity_qa_task.py:30-173]()
- [language/mentionmemory/tasks/mention_based_entity_qa_task_test.py:42-91]()

### Relation Classification

The `RelationClassifierTask` uses MentionMemory for classifying relationships between entity mentions:

1. Identifies subject and object entity mentions in text
2. Encodes these mentions using MentionMemory
3. Concatenates the representations and passes through MLP layers
4. Outputs classification logits for relation types

Sources:
- [language/mentionmemory/tasks/relation_classifier_task.py:34-104]()
- [language/mentionmemory/tasks/relation_classifier_task.py:106-178]()

### Text Classification

The `TextClassifier` task uses MentionMemory's entity-aware representations for text classification:

1. Processes text with MentionMemory to get entity-aware encodings
2. Uses the [CLS] token representation (first token)
3. Optionally applies an MLP layer
4. Projects to classification logits

Sources:
- [language/mentionmemory/tasks/text_classifier.py:31-77]()
- [language/mentionmemory/tasks/text_classifier.py:80-149]()

## Implementation Details

### Memory Retrieval Process

The memory retrieval mechanism is a critical component that enables entity-aware processing:

```mermaid
flowchart TD
    Query["Mention Query\n(hidden_dim)"] --> QueryProj["Query Projection\n(memory_key_dim)"]
    
    subgraph "Memory Retrieval"
        QueryProj --> Scoring["Score = Q·K"]
        MemoryKeys["Memory Keys\n(rows × splits × memory_key_dim)"] --> Scoring
        Scoring --> TopK["Top-K Selection"]
        TopK --> PostProcess["Post-processing\n(disallow same passage)"]
        PostProcess --> Attention["Attention Weight Calculation"]
        MemoryValues["Memory Values\n(memory_value_dim)"] --> WeightedSum
        Attention --> WeightedSum["Weighted Sum of Values"]
    end
    
    WeightedSum --> EnhancedRep["Enhanced Representation"]
```

The retrieval process:
1. Splits memory into chunks for efficient processing
2. Computes scores between query and memory keys
3. Selects top-k memory entries
4. Applies filtering policies (e.g., disallow same passage)
5. Computes attention weights and weighted sum of values

Sources:
- [language/mentionmemory/modules/memory_attention_layer_test.py:366-431]()
- [language/mentionmemory/modules/memory_attention_layer_test.py:432-646]()

### Mention Preprocessing

Before training or inference, raw text is preprocessed to extract mention information:

1. Identify mention spans in text
2. Assign batch positions to each mention
3. Create targets for training (e.g., entity IDs for each mention)
4. Create masks and weights for loss computation
5. Sample mentions if there are too many (for memory efficiency)

Sample preprocessing:
```python
# Flatten mentions across batch
mention_mask = tf.reshape(batch['mention_mask'], [n_candidate_mentions])
mention_start_positions = tf.reshape(batch['mention_start_positions'], [n_candidate_mentions])
mention_end_positions = tf.reshape(batch['mention_end_positions'], [n_candidate_mentions])
mention_batch_positions = tf.repeat(tf.range(bsz, dtype=dtype), max_mentions_per_sample)
```

Sources:
- [language/mentionmemory/tasks/mention_memory_task.py:326-380]()
- [language/mentionmemory/tasks/text_classifier.py:163-211]()

### Utilities for Mention Operations

The system includes several utility functions for manipulating mentions:

- `all_compare`: Performs all-to-all comparison between arrays
- `mask_duplicate_ids`: Zeros out duplicate entity IDs within the same batch position
- `get_globally_consistent_batch_positions`: Ensures batch positions are consistent across devices
- `get_num_common_unique_items`: Counts unique entity IDs shared between samples

These utilities support training with complex loss functions like MTB and coreference resolution.

Sources:
- [language/mentionmemory/utils/mention_utils.py:24-197]()
- [language/mentionmemory/modules/mention_losses.py:27-84]()

## Performance Considerations

### Memory Efficiency

The system includes several mechanisms to ensure memory efficiency:

1. **Split-based Retrieval**: Memory is divided into rows and splits for more efficient retrieval.
2. **Top-K Selection**: Only the top-k memory entries are used, reducing computation.
3. **Memory Reduction**: Optional downsampling of memory entries.
4. **Mention Sampling**: Sampling of mentions when there are too many for efficient processing.

Sources:
- [language/mentionmemory/tasks/mention_memory_task.py:83-97]()
- [language/mentionmemory/modules/memory_attention_layer_test.py:96-101]()

### Distributed Training

The system supports distributed training across multiple devices:

1. Data is sharded across devices
2. Memory is distributed across devices
3. Cross-device communication is used for global operations
4. Results are aggregated across devices

Sources:
- [language/mentionmemory/training/trainer.py:160-173]()
- [language/mentionmemory/modules/mention_losses.py:162-177]()

## Model Configuration

MentionMemory is highly configurable. Key parameters include:

| Parameter | Description | Typical Values |
|-----------|-------------|----------------|
| `memory_key_dim` | Dimensionality of memory keys | 4-256 |
| `memory_value_dim` | Dimensionality of memory values | 4-256 |
| `hidden_size` | Dimensionality of token representations | 128-1024 |
| `num_attention_heads` | Number of attention heads | 4-16 |
| `num_initial_layers` | Number of transformer layers before memory | 1-12 |
| `num_final_layers` | Number of transformer layers after memory | 1-12 |
| `k_top_device` | Number of top memory entries per device | 2-16 |
| `rows` | Number of memory bank rows | 4-32 |
| `splits` | Number of splits for retrieval | 2-8 |
| `same_passage_memory_policy` | How to handle same-passage mentions | "disallow", "allow", "only" |

Sources:
- [language/mentionmemory/encoders/mention_memory_encoder_test.py:40-63]()
- [language/mentionmemory/tasks/mention_memory_task_test.py:40-75]()
- [language/mentionmemory/tasks/mention_based_entity_qa_task_test.py:97-121]()

---

# Page: MultiBERTs - Model Robustness Analysis

# MultiBERTs - Model Robustness Analysis

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [language/multiberts/2m_vs_1m.ipynb](language/multiberts/2m_vs_1m.ipynb)
- [language/multiberts/README.md](language/multiberts/README.md)
- [language/multiberts/coref.ipynb](language/multiberts/coref.ipynb)
- [language/multiberts/multi_vs_original.ipynb](language/multiberts/multi_vs_original.ipynb)
- [language/multiberts/multibootstrap.py](language/multiberts/multibootstrap.py)
- [language/totto/baseline_preprocessing/preprocess_data_main.py](language/totto/baseline_preprocessing/preprocess_data_main.py)
- [language/totto/baseline_preprocessing/preprocess_utils.py](language/totto/baseline_preprocessing/preprocess_utils.py)

</details>



## Purpose and Scope

MultiBERTs is a statistical framework for analyzing the robustness of BERT model performance across multiple training runs. It consists of a collection of pre-trained models and a statistical library that allows researchers to distinguish between findings that apply to a specific model instance and those that generalize across different random initializations. 

This document explains the statistical analysis framework that underlies MultiBERTs, focusing on the multi-bootstrap procedure and its implementation. For information about the specific model architectures or training procedures, see the documentation for [Core Language Models](#2).

Sources: [language/multiberts/README.md:2-4](), [language/multiberts/multibootstrap.py:15-15]()

## System Overview

MultiBERTs addresses a critical issue in machine learning research: determining whether experimental results are robust across different random initializations or merely reflect properties of a specific model instance. The system consists of:

1. **Model Collection**: 25 English BERT-Base models trained with the same hyperparameters but different random seeds
2. **Intermediate Checkpoints**: 28 checkpoints during pre-training for the first five models
3. **Statistical Library**: A multi-bootstrap implementation for rigorous statistical analysis

```mermaid
graph TD
    subgraph "MultiBERTs System"
        ModelCollection["Model Collection<br/>(25 BERT-Base Seeds)"]
        IntermediateCheckpoints["Intermediate Checkpoints<br/>(140 total across 5 seeds)"]
        StatisticalLibrary["Statistical Library<br/>(multibootstrap.py)"]
    end

    subgraph "Analysis Workflow"
        ExperimentalResults["Experimental Results<br/>(predictions, labels)"]
        BootstrapAnalysis["Multi-Bootstrap Analysis<br/>(multibootstrap())"]
        ConfidenceIntervals["Confidence Intervals<br/>(report_ci())"]
        StatisticalSignificance["Statistical Significance<br/>(p-values)"]
    end

    ModelCollection --> ExperimentalResults
    IntermediateCheckpoints --> ExperimentalResults
    StatisticalLibrary --> BootstrapAnalysis
    ExperimentalResults --> BootstrapAnalysis
    BootstrapAnalysis --> ConfidenceIntervals
    BootstrapAnalysis --> StatisticalSignificance
```

Sources: [language/multiberts/README.md:16-58](), [language/multiberts/multibootstrap.py:27-156]()

## Multi-Bootstrap Statistical Framework

### Core Concept

The multi-bootstrap is a non-parametric statistical procedure that helps researchers estimate significance and report confidence intervals when working with multiple pre-training seeds. It accounts for three sources of variance:

1. Variation between pre-training checkpoints (different seeds)
2. Variance due to finite evaluation sets (example sampling)
3. Variation due to fine-tuning or other procedures

This approach makes MultiBERTs particularly valuable for:
- Comparing model performances across different training runs
- Evaluating the impact of interventions on model behavior
- Determining whether findings generalize beyond specific model instances

### Implementation Details

The statistical framework is implemented in `multibootstrap.py`, which provides two main functions:

1. `multibootstrap()`: Computes bootstrap samples of scores using bootstrap over seeds and examples
2. `report_ci()`: Reports confidence intervals and statistical significance from bootstrap samples

```mermaid
flowchart TD
    subgraph "multibootstrap() Workflow"
        direction TB
        Input["Inputs:
        - run_info (DataFrame)
        - preds (model predictions)
        - labels (ground truth)
        - score_fn (metric function)"]
        
        Process["Processing:
        1. Sample seeds
        2. Sample examples
        3. Calculate scores
        4. Average over runs"]
        
        Output["Output:
        List of paired bootstrap samples
        (base score, experiment score)"]
        
        Input --> Process --> Output
    end
    
    subgraph "report_ci() Workflow"
        direction TB
        Samples["Bootstrap samples"]
        Stats["Calculate statistics:
        - Mean scores
        - Confidence intervals
        - p-values"]
        Results["Formatted statistical report"]
        
        Samples --> Stats --> Results
    end
    
    Output --> Samples
```

Sources: [language/multiberts/multibootstrap.py:27-156](), [language/multiberts/multibootstrap.py:159-228]()

### Technical Implementation

The `multibootstrap()` function takes the following key parameters:

- `run_info`: DataFrame with columns 'seed' and 'intervention' (boolean)
- `preds`: Matrix of predictions from all model runs
- `labels`: Array of target labels for evaluation
- `score_fn`: Function that takes true labels and predictions and returns a scalar score
- `paired_seeds`: Boolean indicating whether to use the same seeds for base and experiment
- `sample_seeds` and `sample_examples`: Booleans controlling what to bootstrap over
- `nboot`: Number of bootstrap samples to compute

```mermaid
graph TD
    subgraph "Code Structure"
        MB["multibootstrap()"]
        RC["report_ci()"]
        Helper["_bsample(), _score_seeds()"]
        
        MB -->|"uses"| Helper
        MB -->|"returns samples to"| RC
    end
    
    subgraph "Data Flow"
        RunInfo["run_info DataFrame
        (seed, intervention)"]
        Predictions["predictions matrix
        [num_runs, num_examples]"]
        Labels["labels array
        [num_examples]"]
        ScoreFunction["score_fn
        (labels, preds) → score"]
        
        RunInfo -->|"filtered by intervention"| MB
        Predictions --> MB
        Labels --> MB
        ScoreFunction --> MB
        
        MB -->|"bootstrap samples"| RC
        RC -->|"statistics"| FinalReport["Statistical Report
        - Mean scores
        - Confidence intervals
        - p-values"]
    end
```

Sources: [language/multiberts/multibootstrap.py:27-156](), [language/multiberts/multibootstrap.py:159-228]()

## Usage Examples

MultiBERTs supports two main types of analyses:

### 1. Paired Analysis

Used when comparing the same model architecture with different settings, such as comparing models trained for 1M vs. 2M steps. This is demonstrated in the `2m_vs_1m.ipynb` notebook.

```python
# Example workflow for paired analysis
samples = multibootstrap.multibootstrap(
    run_info,            # DataFrame with seed and intervention columns
    predictions,         # Matrix of model predictions
    labels,              # Ground truth labels
    score_fn,            # Metric function (e.g., accuracy)
    paired_seeds=True,   # Use the same seeds for base and experiment
    nboot=1000           # Number of bootstrap samples
)

# Report statistics
stats = multibootstrap.report_ci(samples, c=0.95)
```

### 2. Unpaired Analysis

Used when comparing different model families, such as comparing MultiBERTs to the original BERT release. This is demonstrated in the `multi_vs_original.ipynb` notebook.

```python
# Example workflow for unpaired analysis
samples = multibootstrap.multibootstrap(
    run_info,            # DataFrame with seed and intervention columns
    predictions,         # Matrix of model predictions
    labels,              # Ground truth labels
    score_fn,            # Metric function (e.g., accuracy)
    paired_seeds=False,  # Sample seeds independently
    nboot=1000           # Number of bootstrap samples
)

# Report statistics
stats = multibootstrap.report_ci(samples, c=0.95)
```

Sources: [language/multiberts/2m_vs_1m.ipynb:8-27](), [language/multiberts/multi_vs_original.ipynb:8-13]()

## Statistical Outputs

The `report_ci()` function provides comprehensive statistical information about the comparison between base and experimental conditions:

| Statistic | Description |
|-----------|-------------|
| E[L] | Mean score for the base condition with confidence interval |
| E[L'] | Mean score for the experimental condition with confidence interval |
| E[L'-L] | Mean difference between conditions with confidence interval |
| p-value | Probability of observing the result under the null hypothesis |
| Threshold probabilities | Optional probability of exceeding absolute or relative thresholds |

Example output:
```
Bootstrap statistics from 1000 samples:
  E[L]  = 0.754 with 95% CI of (0.748 to 0.762)
  E[L'] = 0.778 with 95% CI of (0.773 to 0.785)
  E[L'-L] = 0.0239 with 95% CI of (0.0191 to 0.0286); p-value = 0
```

Sources: [language/multiberts/multibootstrap.py:159-228](), [language/multiberts/multi_vs_original.ipynb:659-665]()

## Advanced Options

The `multibootstrap.py` library offers several advanced options for tailoring the analysis to specific research questions:

1. **Sampling Control**: 
   - `sample_seeds=False`: Skip bootstrapping over seeds, useful when assessing example variance only
   - `sample_examples=False`: Skip bootstrapping over examples, useful for assessing seed variance only

2. **Threshold Analysis**:
   - `abs_threshold`: Assess probability that the intervention has a positive effect of at least this absolute value
   - `rel_threshold`: Assess probability that the intervention has a relative effect of at least this percentage

3. **Direction Control**:
   - `expect_negative_effect`: Set to True to analyze whether an intervention decreases performance

```mermaid
graph TD
    subgraph "Analysis Options"
        PairedAnalysis["Paired Analysis<br/>(same architecture,<br/>different settings)"]
        UnpairedAnalysis["Unpaired Analysis<br/>(different architectures)"]
        
        SeedSampling["Seed Sampling Options<br/>(sample_seeds)"]
        ExampleSampling["Example Sampling Options<br/>(sample_examples)"]
        
        ThresholdAnalysis["Threshold Analysis<br/>(abs_threshold, rel_threshold)"]
        DirectionControl["Direction Control<br/>(expect_negative_effect)"]
    end
    
    subgraph "Use Cases"
        ModelIteration["Model Iteration<br/>(1M vs 2M steps)"]
        ArchitectureComparison["Architecture Comparison<br/>(MultiBERTs vs Original)"]
        RobustnessAnalysis["Robustness Analysis<br/>(generalization across seeds)"]
        InterventionEffect["Intervention Effect<br/>(specific modifications)"]
    end
    
    PairedAnalysis --> ModelIteration
    PairedAnalysis --> InterventionEffect
    UnpairedAnalysis --> ArchitectureComparison
    SeedSampling --> RobustnessAnalysis
    ExampleSampling --> RobustnessAnalysis
    ThresholdAnalysis --> InterventionEffect
    DirectionControl --> InterventionEffect
```

Sources: [language/multiberts/multibootstrap.py:31-36](), [language/multiberts/multibootstrap.py:161-177]()

## Integration with Other Systems

MultiBERTs statistical analysis framework can be integrated with various components in the language repository:

1. **Core Language Models**: Analyze performance variation across different model architectures
2. **Evaluation Datasets**: Assess model robustness on different evaluation tasks
3. **Task-Specific Systems**: Evaluate consistency of task-specific improvements

```mermaid
graph TD
    subgraph "MultiBERTs Integration"
        Statistics["MultiBERTs Statistical Framework<br/>(multibootstrap.py)"]
        
        subgraph "Models"
            BERT["BERT Models<br/>(different seeds)"]
            CANINE["CANINE Character Model"]
            MentionMemory["MentionMemory System"]
        end
        
        subgraph "Evaluation"
            WinoDict["WinoDict"]
            ASQA["ASQA"]
            ToTTo["ToTTo"]
        end
        
        subgraph "Processing"
            Bootstrap["Bootstrap Sampling"]
            ConfidenceCalc["Confidence Interval Calculation"]
            Significance["Significance Testing"]
        end
    end
    
    BERT --> Statistics
    CANINE --> Statistics
    MentionMemory --> Statistics
    
    Statistics --> Bootstrap
    Bootstrap --> ConfidenceCalc
    ConfidenceCalc --> Significance
    
    Statistics --> WinoDict
    Statistics --> ASQA
    Statistics --> ToTTo
```

Sources: [language/multiberts/README.md:96-104]()

## Conclusion

The MultiBERTs model robustness analysis framework provides a rigorous statistical approach for assessing whether model behavior generalizes across different random initializations. By implementing the multi-bootstrap procedure, it allows researchers to:

1. Quantify the variance due to different random seeds
2. Establish confidence intervals for model performance differences
3. Determine statistical significance of interventions or architectural changes
4. Distinguish between findings that generalize and those that are specific to particular model instances

This framework is essential for ensuring the reproducibility and reliability of findings in NLP research, helping researchers distinguish between meaningful advances and random variation.

Sources: [language/multiberts/README.md:2-4](), [language/multiberts/multibootstrap.py:15-15]()

---

# Page: Evaluation Systems and Datasets

# Evaluation Systems and Datasets

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [language/asqa/README.md](language/asqa/README.md)
- [language/capwap/utils/io_utils.py](language/capwap/utils/io_utils.py)
- [language/compgen/csl/model/data/write_examples_beam.py](language/compgen/csl/model/data/write_examples_beam.py)
- [language/compgen/csl/targets/target_grammar.py](language/compgen/csl/targets/target_grammar.py)
- [language/compgen/nqg/README.md](language/compgen/nqg/README.md)
- [language/conpono/cpc/run_bilin_cpc.py](language/conpono/cpc/run_bilin_cpc.py)
- [language/conpono/cpc/run_cc_cpc.py](language/conpono/cpc/run_cc_cpc.py)
- [language/diffqg/annotation.py](language/diffqg/annotation.py)
- [language/diffqg/metrics.py](language/diffqg/metrics.py)
- [language/diffqg/run_metrics.py](language/diffqg/run_metrics.py)
- [language/emql/data_loader.py](language/emql/data_loader.py)
- [language/labs/drkit/hotpotqa/preprocessing/link_questions.py](language/labs/drkit/hotpotqa/preprocessing/link_questions.py)
- [language/mentionmemory/encoders/mention_memory_encoder_test.py](language/mentionmemory/encoders/mention_memory_encoder_test.py)
- [language/mentionmemory/modules/memory_attention_layer_test.py](language/mentionmemory/modules/memory_attention_layer_test.py)
- [language/mentionmemory/utils/checkpoint_utils_test.py](language/mentionmemory/utils/checkpoint_utils_test.py)
- [language/orqa/predict/orqa_demo.py](language/orqa/predict/orqa_demo.py)
- [language/realm/refresh_doc_embeds.py](language/realm/refresh_doc_embeds.py)
- [language/totto/README.md](language/totto/README.md)
- [language/totto/baseline_preprocessing/__init__.py](language/totto/baseline_preprocessing/__init__.py)
- [language/totto/create_table_to_text_html.py](language/totto/create_table_to_text_html.py)
- [language/totto/eval_pipeline_test.py](language/totto/eval_pipeline_test.py)
- [language/totto/prepare_predictions_for_eval.py](language/totto/prepare_predictions_for_eval.py)
- [language/totto/prepare_references_for_eval.py](language/totto/prepare_references_for_eval.py)
- [language/totto/table_to_text_html_utils.py](language/totto/table_to_text_html_utils.py)
- [language/totto/table_to_text_utils.py](language/totto/table_to_text_utils.py)
- [language/totto/table_to_text_utils_test.py](language/totto/table_to_text_utils_test.py)
- [language/totto/totto_eval.sh](language/totto/totto_eval.sh)
- [language/totto/totto_parent_eval.py](language/totto/totto_parent_eval.py)
- [language/wikipedia_anchors/README.md](language/wikipedia_anchors/README.md)
- [language/wino_dict/README.md](language/wino_dict/README.md)
- [language/wino_dict/create_new_words.py](language/wino_dict/create_new_words.py)
- [language/wino_dict/generate.py](language/wino_dict/generate.py)
- [language/wino_dict/utils.py](language/wino_dict/utils.py)

</details>



This page documents the evaluation systems and datasets available in the language repository for assessing model performance across various natural language processing tasks. This includes metrics implementations, evaluation frameworks, and benchmark datasets used to measure model quality in a standardized way.

For information about model training and architecture, see [Core Language Models](#2).

## Overview of Evaluation Systems

The language repository provides several evaluation systems and datasets designed to test different aspects of language understanding and generation:

```mermaid
graph TD
    subgraph "Evaluation Frameworks"
        DiffQG["DiffQG<br/>Question Generation Metrics"]
        ToTToEval["ToTTo Evaluation<br/>Table-to-Text Generation"]
        PARENT["PARENT Metric<br/>Table-to-Text Evaluation"]
        BLEURT["BLEURT Integration<br/>Learned Evaluation Metric"]
    end

    subgraph "Evaluation Datasets"
        ASQA["ASQA<br/>Ambiguous Question Answering"]
        ToTTo["ToTTo<br/>Table-to-Text Generation"]
        WinoDict["WinoDict<br/>Definition Understanding"]
        WikiAnchors["Wikipedia Anchors<br/>Hyperlink Refinement"]
    end

    subgraph "Common Metrics"
        ROUGE["ROUGE<br/>Text Similarity"]
        BLEU["BLEU<br/>N-gram Overlap"]
        F1["F1 Score<br/>Precision/Recall Balance"]
        QAMetrics["QA Metrics<br/>Answer Correctness"]
    end

    DiffQG --> ROUGE
    DiffQG --> F1
    ToTToEval --> BLEU
    ToTToEval --> PARENT
    ToTToEval --> BLEURT
    ASQA --> ROUGE
    ASQA --> QAMetrics
```

Sources: [language/diffqg/metrics.py:1-449](), [language/totto/README.md:1-121](), [language/asqa/README.md:1-225](), [language/wino_dict/README.md:1-65](), [language/totto/totto_parent_eval.py:1-100]()

## Evaluation Metrics and Frameworks

### DiffQG - Differential Question Generation

DiffQG provides a suite of metrics for evaluating question generation quality and detecting changes between generated and reference questions.

```mermaid
graph TD
    subgraph "DiffQG Evaluation Components"
        ScorerClass["Scorer<br/>Main evaluation class"]
        QsimModel["QsimModel<br/>Question similarity detection"]
        ScoreClass["Score<br/>Evaluation result container"]
        ScoredPair["ScoredPair<br/>Paired annotation + scores"]
    end

    subgraph "Metrics"
        RougeL["RougeL<br/>Longest common subsequence"]
        F1["F1<br/>Token overlap"]
        BLEURT["BLEURT<br/>(Optional)"]
        QSimScore["Query Similarity<br/>(Optional)"]
        ChangeLabels["Change Labels<br/>TP/FP/TN/FN"]
    end

    ScorerClass --> RougeL
    ScorerClass --> F1
    ScorerClass --> BLEURT
    ScorerClass --> QSimScore
    ScorerClass --> ChangeLabels
    QsimModel --> QSimScore
    
    ScorerClass --> ScoreClass
    ScoreClass --> ScoredPair
    
    ScoredPair --> AggregateMetrics["Calculate Metrics<br/>Aggregate across examples"]
```

Key components:

- **Scorer**: Main class that computes similarity between questions
- **QsimModel**: Cross-encoder model for detecting question similarity  
- **Score categories**: Evaluates true/false positives and negatives for question changes
- **Metrics**: ROUGE-L, F1, BLEURT (optional), and question similarity

Example usage:

```python
# Score annotations with DiffQG
scored_annotations = list(metrics.score_annotations(
    paired_annotations,
    qsim_model_name="cross-encoder/quora-roberta-large",
    bleurt_checkpoint="/path/to/bleurt",
    batch_size=32
))

# Calculate aggregated metrics
results = metrics.calculate_metrics(scored_annotations)
```

Sources: [language/diffqg/metrics.py:16-449](), [language/diffqg/run_metrics.py:1-158](), [language/diffqg/annotation.py:1-141]()

### ToTTo Evaluation Pipeline

ToTTo (Table-to-Text Generation) provides a comprehensive evaluation pipeline that combines multiple metrics for assessing text generated from tables.

```mermaid
graph TD
    subgraph "ToTTo Evaluation Pipeline"
        InputPrediction["Model Predictions<br/>(text file)"]
        InputTarget["Gold Standard<br/>(jsonl file)"]
        PrepRefs["prepare_references_for_eval.py<br/>Extract references"]
        RunBLEU["BLEU Evaluation<br/>N-gram precision"]
        RunPARENT["PARENT Evaluation<br/>Table-aware metric"]
        RunBLEURT["BLEURT Evaluation<br/>(Optional)"]
        OutputMetrics["Evaluation Results<br/>Overall + Subsets"]
    end
    
    InputPrediction --> PrepRefs
    InputTarget --> PrepRefs
    PrepRefs --> References["Reference texts<br/>+ tables in PARENT format"]
    References --> RunBLEU
    References --> RunPARENT
    References --> RunBLEURT
    RunBLEU --> OutputMetrics
    RunPARENT --> OutputMetrics
    RunBLEURT --> OutputMetrics
    
    subgraph "Evaluation Subsets"
        OverallSet["All Examples"]
        OverlapSet["Overlap Subset<br/>Table sharing"]
        NonOverlapSet["Non-overlap Subset<br/>No table sharing"]
    end
    
    OutputMetrics --> OverallSet
    OutputMetrics --> OverlapSet
    OutputMetrics --> NonOverlapSet
```

The evaluation is performed by running the `totto_eval.sh` script that:

1. Prepares references and tables from the target data
2. Computes BLEU using Moses script
3. Computes PARENT metric for table-aware evaluation
4. Optionally computes BLEURT if a checkpoint is provided
5. Reports metrics for the overall dataset and specific subsets

Example usage:

```bash
bash language/totto/totto_eval.sh --prediction_path predictions.txt \
                                 --target_path target_data.jsonl \
                                 --output_dir ./output \
                                 --bleurt_ckpt path/to/bleurt_checkpoint
```

Sources: [language/totto/totto_eval.sh:1-200](), [language/totto/README.md:52-107](), [language/totto/prepare_references_for_eval.py:1-195](), [language/totto/totto_parent_eval.py:1-100](), [language/totto/eval_pipeline_test.py:1-142]()

### PARENT Metric

PARENT (Precision And Recall of Entailed N-grams from Tables) is specifically designed for evaluating table-to-text generation by considering both table content and reference text.

Key features:

- Measures precision and recall of n-grams entailed by the table
- Handles tables with (attribute, value) pairs or (head, relation, tail) triples
- Considers table values when calculating n-gram overlap
- Combines precision and recall into a final F-score
- Correlates better with human judgments for table-to-text tasks

Example usage within the ToTTo evaluation pipeline:

```python
precision, recall, f_score, all_f_scores = parent(
    predictions=prediction_tokens,
    references=reference_tokens,
    precision_tables=precision_tables,
    recall_tables=recall_tables,
    lambda_weight=0.5,
    smoothing=0.00001,
    max_order=4
)
```

Sources: [language/totto/totto_parent_eval.py:1-445](), [language/totto/eval_pipeline_test.py:109-136]()

## Evaluation Datasets

### ASQA - Ambiguous Questions with Long-Form Answers

ASQA is a dataset focusing on ambiguous factoid questions that require long-form answers covering multiple interpretations of the question.

```mermaid
graph TD
    subgraph "ASQA Dataset"
        AmbQuestion["Ambiguous Question<br/>Multiple interpretations"]
        DisambiguatedPairs["Disambiguated QA Pairs<br/>Short answers"]
        LongFormAnswer["Long-Form Answer<br/>Covering all interpretations"]
        SupplementalKnowledge["Supporting Knowledge<br/>From Wikipedia"]
    end
    
    subgraph "ASQA Evaluation"
        RougeL["ROUGE-L<br/>Overall text quality"]
        QAEM["QA-EM<br/>Exact match"]
        QAF1["QA-F1<br/>Answer overlap"]
        QAHit["QA-Hit<br/>Answer coverage"]
        DensityRatio["DR<br/>Overall score"]
    end
    
    AmbQuestion --> RobertaFormat["Convert to Roberta format<br/>QA evaluation"]
    DisambiguatedPairs --> RobertaFormat
    LongFormAnswer --> RougeL
    
    RobertaFormat --> RobertaQA["Run Roberta QA<br/>SQuAD 2.0 model"]
    RobertaQA --> QAEM
    RobertaQA --> QAF1
    RobertaQA --> QAHit
    
    RougeL --> DensityRatio
    QAF1 --> DensityRatio
```

Key features:

- Focus on ambiguous factoid questions
- Contains both long-form answers and extractive QA pairs
- Evaluation uses both ROUGE for text quality and QA metrics for answer correctness
- Includes a leaderboard for benchmarking systems

Evaluation process:

1. Convert predictions to Roberta input format
2. Run Roberta SQuAD 2.0 model for QA evaluation
3. Calculate ROUGE-L for text similarity
4. Compute QA metrics (EM, F1, Hit)
5. Calculate overall Density Ratio (DR) score

Sources: [language/asqa/README.md:1-225]()

### ToTTo - Table-to-Text Generation

ToTTo is an English table-to-text dataset with over 120,000 examples for controlled text generation. It requires generating a one-sentence description based on a highlighted section of a Wikipedia table.

Key features:

- Tables from English Wikipedia with highlighted cells
- Annotated descriptions that faithfully reflect highlighted content
- Iterative cleaning and correction by human annotators
- Evaluation using BLEU, PARENT, and BLEURT metrics

Dataset visualization:

```bash
python3 -m language.totto.create_table_to_text_html \
  --input_path="data.jsonl" --output_dir="./visualizations"
```

Baseline preprocessing:

```bash
python3 -m language.totto.baseline_preprocessing.preprocess_data_main \
  --input_path="data.jsonl" --output_path="./processed_data.jsonl"
```

Sources: [language/totto/README.md:1-121](), [language/totto/create_table_to_text_html.py:1-59](), [language/totto/table_to_text_utils.py:1-20]()

### WinoDict - Definition Understanding

WinoDict evaluates language models' ability to acquire new vocabulary through definitions during in-context learning, using coreference resolution as a test case.

```mermaid
graph TD
    subgraph "WinoDict Dataset Creation"
        CreateNewWords["create_new_words.py<br/>Generate novel words"]
        NGramGenerator["NGramGenerator<br/>Character-level model"]
        Morphology["Morphology Rules<br/>Word form variations"]
        Generate["generate.py<br/>Create examples"]
        WinogradSchema["Winograd Schema<br/>Coreference resolution"]
    end
    
    CreateNewWords --> NGramGenerator
    NGramGenerator --> Morphology
    Morphology --> Generate
    WinogradSchema --> Generate
    Generate --> WinoDictExamples["WinoDict Examples<br/>Context + definition + ambiguity"]
    
    subgraph "Example Structure"
        Definition["Definition of new word"]
        Sentence["Ambiguous sentence<br/>with pronoun"]
        Options["Resolution options<br/>Two interpretations"]
    end
    
    WinoDictExamples --> Definition
    WinoDictExamples --> Sentence
    WinoDictExamples --> Options
```

Example WinoDict item:
> The verb to plest means to be scared of, or want to avoid an object. The city councilmen refused the demonstrators a permit because **they** plested violence.

versus

> The verb to plest means to publicly recommend or support. The city councilmen refused the demonstrators a permit because **they** plested violence.

Generation process:

1. Create novel words with varying probabilistic properties
2. Generate word forms for different parts of speech
3. Integrate words into Winograd Schema Challenge examples
4. Create control and test conditions with different definitions

Sources: [language/wino_dict/README.md:1-65](), [language/wino_dict/create_new_words.py:1-334](), [language/wino_dict/generate.py:1-151](), [language/wino_dict/utils.py:1-250]()

### Wikipedia Anchors

Wikipedia Anchors provides datasets for evaluating anchor prediction - identifying the specific part of a linked target webpage that is most relevant to the source context.

Key features:

- **AuthorAnchors**: 27,186 training, 3,398 dev, and 3,398 test examples from naturally-occurring anchored hyperlinks
- **ReaderAnchors**: 443 examples with human judgments of the most relevant target paragraphs
- JSON format with source context, target paragraphs, and relevance annotations

Data format:
```json
{
  "src_title": "Source page title",
  "src_context": "Source page content",
  "tgt_title": "Target page title",
  "candidate_anchors": [
    {
      "text": "Target paragraph content",
      "heading": "Section heading",
      "heading_level": 1
    }
  ],
  "relevant_anchor_indices": [0, 2],
  "example_id": "unique-id"
}
```

Sources: [language/wikipedia_anchors/README.md:1-69]()

## Common Evaluation Metrics

The evaluation frameworks leverage several standard metrics:

| Metric | Description | Implementation | Used By |
|--------|-------------|----------------|---------|
| ROUGE | Recall-Oriented Understudy for Gisting Evaluation. Measures n-gram overlap, longest common subsequence, etc. | `rouge_scorer` in DiffQG | DiffQG, ASQA |
| BLEU | Bilingual Evaluation Understudy. Precision-focused n-gram overlap metric | SacreBLEU package | ToTTo |
| F1 Score | Harmonic mean of precision and recall. For text, typically token-level overlap | Custom implementation in DiffQG | DiffQG, ASQA |
| PARENT | Precision And Recall of Entailed N-grams from Table. Table-aware text evaluation | `totto_parent_eval.py` | ToTTo |
| BLEURT | BERT-based learned metric for text evaluation | External dependency | ToTTo, DiffQG |
| QA Metrics | Exact Match (EM), F1, and Hit Rate for answer correctness | Roberta SQuAD 2.0 model | ASQA |

Sources: [language/diffqg/metrics.py:230-306](), [language/totto/totto_parent_eval.py:34-270](), [language/asqa/README.md:42-125]()

## Integration and Execution

### Running DiffQG Evaluation

To evaluate question generation with DiffQG:

```bash
python -m language.diffqg.run_metrics \
  --gold_annotations path/to/gold.jsonl \
  --predicted_annotations path/to/predictions.jsonl \
  --output_scores path/to/scores.jsonl \
  --output_metrics path/to/metrics.json \
  --bleurt_checkpoint path/to/bleurt \
  --run_qsim \
  --qsim_model_name cross-encoder/quora-roberta-large \
  --batch_size 32
```

Sources: [language/diffqg/run_metrics.py:1-158]()

### Running ToTTo Evaluation

To evaluate table-to-text generation:

```bash
bash language/totto/totto_eval.sh \
  --prediction_path path/to/predictions.txt \
  --target_path path/to/targets.jsonl \
  --output_dir ./output \
  --bleurt_ckpt path/to/bleurt_checkpoint
```

Sources: [language/totto/totto_eval.sh:16-96](), [language/totto/README.md:52-107]()

### Running ASQA Evaluation

Three-step evaluation process:

1. Convert predictions to Roberta format:
```bash
python convert_to_roberta_format.py \
  --asqa ./dataset/ASQA.json \
  --predictions path/to/predictions.json \
  --split dev \
  --output_path ./output_dir
```

2. Run Roberta QA inference:
```bash
python run_qa.py \
  --model_name_or_path ./roberta/roberta-squad \
  --validation_file ./output_dir/qa.json \
  --do_eval \
  --version_2_with_negative \
  --output_dir ./output_dir
```

3. Calculate final metrics:
```bash
python scoring.py \
  --asqa ./dataset/ASQA.json \
  --predictions ./output_dir/predictions.json \
  --roberta_output ./output_dir/eval_predictions.json \
  --split dev \
  --out_dir ./output_dir
```

Sources: [language/asqa/README.md:67-125]()

## Extending Evaluation Systems

To add a new metric or dataset to the evaluation frameworks:

1. For DiffQG:
   - Add new metric computation to the `Scorer` class
   - Update the `Score` dataclass to include the new metric
   - Modify the aggregation functions to handle the new metric

2. For ToTTo:
   - Create a new reference processing script for the new dataset format
   - Modify `prepare_references_for_eval.py` to handle the new dataset
   - Update `totto_eval.sh` to include the new evaluation pipeline

3. For ASQA:
   - Add new QA metrics to the scoring script
   - Modify the data conversion process for the new model format
   - Update the final metric calculation to include new metrics

4. For WinoDict:
   - Create new word generation rules or morphology templates
   - Add new example generation strategies in `generate.py`
   - Implement new in-context learning scenarios

Sources: [language/diffqg/metrics.py:399-449](), [language/totto/totto_eval.sh:16-96](), [language/wino_dict/generate.py:85-150]()

---

# Page: DiffQG - Differential Question Generation

# DiffQG - Differential Question Generation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [language/conpono/cpc/run_bilin_cpc.py](language/conpono/cpc/run_bilin_cpc.py)
- [language/conpono/cpc/run_cc_cpc.py](language/conpono/cpc/run_cc_cpc.py)
- [language/diffqg/.gitignore](language/diffqg/.gitignore)
- [language/diffqg/README.md](language/diffqg/README.md)
- [language/diffqg/__init__.py](language/diffqg/__init__.py)
- [language/diffqg/annotation.py](language/diffqg/annotation.py)
- [language/diffqg/install_and_test.sh](language/diffqg/install_and_test.sh)
- [language/diffqg/metrics.py](language/diffqg/metrics.py)
- [language/diffqg/requirements.txt](language/diffqg/requirements.txt)
- [language/diffqg/run_metrics.py](language/diffqg/run_metrics.py)
- [language/realm/parallel.py](language/realm/parallel.py)
- [language/wikipedia_anchors/README.md](language/wikipedia_anchors/README.md)
- [language/wino_dict/create_new_words.py](language/wino_dict/create_new_words.py)
- [language/wino_dict/generate.py](language/wino_dict/generate.py)
- [language/wino_dict/utils.py](language/wino_dict/utils.py)

</details>



## Overview

DiffQG is a system for evaluating questions that summarize factual changes between two versions of a text passage. The primary task involves:
1. Detecting whether a factual change occurred related to a specific noun phrase
2. If a change occurred, generating a question that effectively summarizes this change

This system provides a comprehensive evaluation framework for assessing models that perform this task, with multiple metrics for both change detection accuracy and question quality. This document focuses on the evaluation metrics and infrastructure rather than the DiffQG dataset itself or question generation models.

Sources: [language/diffqg/README.md:1-65]()

## System Architecture

The DiffQG evaluation system consists of several components that work together to assess the quality of generated questions against gold standard annotations.

```mermaid
flowchart TD
    subgraph "Input Data"
        GoldFile["Gold Annotations"]
        PredFile["Predicted Annotations"]
    end

    subgraph "Data Processing"
        Pairing["Annotation.make_paired_annotations()"]
    end

    subgraph "Metric Computation"
        Scorer["Scorer Class"]
        QsimModel["QsimModel"]
        BLEURT["BLEURT Model"]
        
        RougeScoring["Rouge-L & F1 Scoring"]
        BLEURTScoring["BLEURT Scoring"]
        QSIMScoring["Question Similarity"]
    end

    subgraph "Results"
        ScoredPairs["Scored Annotation Pairs"]
        AggregatedMetrics["Aggregated Metrics"]
    end

    GoldFile --> Pairing
    PredFile --> Pairing
    Pairing --> Scorer
    
    Scorer --> RougeScoring
    Scorer --> BLEURTScoring
    Scorer --> QSIMScoring
    
    BLEURT --> BLEURTScoring
    QsimModel --> QSIMScoring
    
    RougeScoring --> ScoredPairs
    BLEURTScoring --> ScoredPairs
    QSIMScoring --> ScoredPairs
    
    ScoredPairs --> AggregatedMetrics
```

The system follows these main steps:
1. Read gold and predicted annotations from files
2. Pair corresponding annotations based on text content
3. Score each pair using multiple metrics (Rouge, BLEURT, query similarity)
4. Aggregate metrics across different subsets of examples

Sources: [language/diffqg/metrics.py:15-449](), [language/diffqg/run_metrics.py:15-158]()

## Data Model

DiffQG uses several key data structures to represent annotations and evaluation results:

```mermaid
classDiagram
    class Annotation {
        +base_text: str
        +target_text: str
        +answer_span: str
        +question: Optional[str]
        +is_edited: Optional[bool]
        +key_annotation(): str
    }
    
    class PairedAnnotation {
        +answer_span: str
        +base_text: str
        +target_text: str
        +is_edited: bool
        +gold_question: Optional[str]
        +pred_question: Optional[str]
        +key_annotation(): str
    }
    
    class Label {
        <<enum>>
        FALSE_POSITIVE
        FALSE_NEGATIVE
        TRUE_POSITIVE
        TRUE_NEGATIVE
        +is_positive(): bool
    }
    
    class Score {
        +rouge_L: float
        +rouge_1: float
        +label: Label
        +bleurt: Optional[float]
        +qsim: Optional[bool]
        +to_dict()
    }
    
    class ScoredPair {
        +score: Score
        +paired_annotation: PairedAnnotation
        +to_dict()
    }
    
    Annotation "2" --> "1" PairedAnnotation : combined into
    PairedAnnotation "1" --> "1" ScoredPair : evaluated as
    Score "1" --> "1" ScoredPair : contained in
    Label "1" --> "1" Score : assigned to
```

### Key Data Classes

1. **Annotation**: Represents a single input example, containing base text, target text, answer span, and optionally a question.
   
2. **PairedAnnotation**: Combines a gold annotation with a predicted annotation, matching by base text, target text, and answer span.
   
3. **Label**: Enum that categorizes each example as TRUE_POSITIVE, FALSE_POSITIVE, FALSE_NEGATIVE, or TRUE_NEGATIVE.
   
4. **Score**: Contains all evaluation metrics for a single example.
   
5. **ScoredPair**: Links evaluation metrics with the paired annotation being evaluated.

Sources: [language/diffqg/annotation.py:15-141](), [language/diffqg/metrics.py:27-72]()

## Metrics and Evaluation

### Types of Metrics

DiffQG employs multiple metrics to evaluate different aspects of model performance:

1. **Change Detection Metrics**:
   - Precision: How many of the detected changes were actually changes
   - Recall: How many actual changes were detected
   - F1: Harmonic mean of precision and recall
   - Accuracy: Overall accuracy of change detection

2. **Question Quality Metrics**:
   - **Rouge-L**: Longest common subsequence-based metric (surface form similarity)
   - **Rouge-1 (F1)**: Token-level overlap
   - **BLEURT**: Learned semantic similarity metric
   - **Query Similarity (QSim)**: Whether questions are semantically equivalent

### Evaluation Process

```mermaid
flowchart LR
    PairedAnnotations("Paired Annotations") --> LabelClassification("Label Classification\n(TP/FP/TN/FN)")
    
    subgraph "Metric Computation"
        LabelClassification --> RougeL["Rouge-L Computation"]
        LabelClassification --> RougeF1["F1 Computation"]
        LabelClassification --> BLEURT["BLEURT Scoring"]
        LabelClassification --> QSim["Question Similarity"]
    end
    
    RougeL --> ScoredPairs("Scored Pairs")
    RougeF1 --> ScoredPairs
    BLEURT --> ScoredPairs
    QSim --> ScoredPairs
    
    ScoredPairs --> TP["True Positive\nAnalysis"]
    ScoredPairs --> Positives["All Positives\nAnalysis"]
    ScoredPairs --> All["All Examples\nAnalysis"]
    ScoredPairs --> Human["Human-Edited\nAnalysis"]
    
    TP --> AggregatedMetrics("Aggregated Metrics")
    Positives --> AggregatedMetrics
    All --> AggregatedMetrics
    Human --> AggregatedMetrics
```

The evaluation pipeline follows these steps:

1. **Label Classification**: Each example is classified based on whether a question was predicted/present in gold data:
   - **TRUE_POSITIVE**: Both gold and prediction have questions
   - **FALSE_POSITIVE**: Only prediction has a question
   - **FALSE_NEGATIVE**: Only gold has a question
   - **TRUE_NEGATIVE**: Neither gold nor prediction has a question

2. **Metric Calculation**: For each pair, compute Rouge-L, F1, BLEURT (if enabled), and query similarity (if enabled)

3. **Subset Analysis**: Metrics are calculated separately for different subsets:
   - All examples (`all`)
   - True positives only (`tp`)
   - All positives (true positives + false negatives) (`pos`)
   - Human-edited examples (`human`)

4. **Metric Aggregation**: Final metrics are aggregated and reported for each subset

Sources: [language/diffqg/metrics.py:148-398]()

## Key Components

### Scorer Class

The `Scorer` class is the main engine for computing evaluation metrics. It:
- Calculates Rouge-L and F1 scores for all examples
- Optionally computes BLEURT scores for semantic similarity
- Optionally determines question similarity using a cross-encoder model
- Supports both individual and batch scoring for efficiency

```python
# Scoring a single example
scorer = Scorer(bleurt_checkpoint, qsim_model)
score_pair = scorer.score_pair(paired_annotation)

# Batch scoring for efficiency
scored_annotations = list(
    scorer.score_batch(paired_annotations)
)
```

Sources: [language/diffqg/metrics.py:148-229]()

### QsimModel

The `QsimModel` class wraps a sentence transformer cross-encoder model to determine whether two questions are semantically equivalent, providing an additional quality metric beyond surface-form similarity:

```python
qsim_model = QsimModel("cross-encoder/quora-roberta-large")
is_duplicate = qsim_model.is_sentence_duplicate(question1, question2)
```

By default, it uses the RoBERTa model trained on the Quora Question Pairs dataset to determine question similarity.

Sources: [language/diffqg/metrics.py:77-121]()

## Metrics Calculation Details

### Rouge and F1 Calculation

Rouge-L and token-level F1 are calculated for all examples, with special handling for edge cases:
- If both gold and prediction are empty: score = 1.0
- If only one is empty: score = 0.0

F1 is calculated by finding the token overlap between gold and predicted questions:
```
overlap_words = gold_tokens ∩ pred_tokens
recall = |overlap_words| / |gold_tokens|
precision = |overlap_words| / |pred_tokens|
f1 = 2 * recall * precision / (recall + precision)
```

Sources: [language/diffqg/metrics.py:230-306]()

### Change Detection Metrics

Change detection metrics evaluate how well a model identifies when a question should be generated:

```
precision = true_positives / (true_positives + false_positives)
recall = true_positives / (true_positives + false_negatives)
f1 = 2 * precision * recall / (precision + recall)
accuracy = (true_positives + true_negatives) / total_examples
```

Sources: [language/diffqg/metrics.py:309-336]()

### Metric Aggregation

Metrics are aggregated across different subsets of examples to provide a comprehensive evaluation:

```python
# Example subsets used in the evaluation
_SUBSETS = {
    "all": lambda _: True,                                  # All examples
    "tp": lambda s: s.score.label == metrics.Label.TRUE_POSITIVE,  # True positives
    "pos": lambda s: s.score.label.is_positive(),           # All positives
    "human": lambda s: s.paired_annotation.is_edited,       # Human-edited examples
}
```

For each subset, the system calculates:
- Average Rouge-L score
- Average token-level F1 score
- Average BLEURT score (if enabled)
- Average question similarity score (if enabled)

Sources: [language/diffqg/metrics.py:339-398](), [language/diffqg/run_metrics.py:107-112]()

## Usage

### Basic Command Line Usage

```bash
python -m language.diffqg.run_metrics \
  --gold_annotations=path/to/gold_annotations.jsonl \
  --predicted_annotations=path/to/predicted_annotations.jsonl \
  --output_scores=path/to/scores.txt \
  --output_metrics=path/to/metrics.txt \
  --bleurt_checkpoint=path/to/BLEURT-20 \
  --run_qsim=True \
  --batch_size=4
```

Sources: [language/diffqg/README.md:40-49](), [language/diffqg/run_metrics.py:26-105]()

### Input Data Format

Gold and predicted annotations should be provided as JSONL files with the following schema:

```json
{
  "q": "Generated question or empty string if no change detected",
  "a": "Answer to the question (noun phrase that changed)",
  "base": "Base passage text",
  "target": "Modified passage text",
  "is_edited": true/false  // Only in gold annotations
}
```

The system matches gold and predicted annotations by comparing base text, target text, and answer span.

Sources: [language/diffqg/README.md:29-35](), [language/diffqg/annotation.py:32-40]()

## Integration with Other Systems

DiffQG can be integrated with various question generation models and factual change detection systems. The evaluation framework is model-agnostic and can be used to compare different approaches to the change summarization task.

In the broader language repository, DiffQG is related to:
- Wikipedia text processing systems (like FRUIT) that can provide base and target versions of text
- Question generation models that can be used to implement the actual prediction

The focus of this evaluation framework is on measuring:
1. The ability to detect when a change requires a question
2. The quality of generated questions that summarize detected changes

Sources: [language/diffqg/README.md:1-65]()

## Additional Resources

- **DiffQG Dataset**: Available at https://storage.googleapis.com/gresearch/diffqg/gold_annotations.jsonl
- **Example Output**: Sample model predictions available at https://storage.googleapis.com/gresearch/diffqg/sample_output.jsonl
- **Research Paper**: "DiffQG: Generating Questions to Summarize Factual Changes" (EACL 2023)

Sources: [language/diffqg/README.md:23-65]()

---

# Page: ToTTo - Table-to-Text Generation

# ToTTo - Table-to-Text Generation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [language/table_text_eval/README.md](language/table_text_eval/README.md)
- [language/table_text_eval/preprocess_webnlg.py](language/table_text_eval/preprocess_webnlg.py)
- [language/table_text_eval/table_text_eval.py](language/table_text_eval/table_text_eval.py)
- [language/table_text_eval/table_text_eval_test.py](language/table_text_eval/table_text_eval_test.py)
- [language/table_text_eval/webnlg_correlations.py](language/table_text_eval/webnlg_correlations.py)
- [language/totto/README.md](language/totto/README.md)
- [language/totto/baseline_preprocessing/__init__.py](language/totto/baseline_preprocessing/__init__.py)
- [language/totto/create_table_to_text_html.py](language/totto/create_table_to_text_html.py)
- [language/totto/eval_pipeline_test.py](language/totto/eval_pipeline_test.py)
- [language/totto/prepare_predictions_for_eval.py](language/totto/prepare_predictions_for_eval.py)
- [language/totto/prepare_references_for_eval.py](language/totto/prepare_references_for_eval.py)
- [language/totto/table_to_text_html_utils.py](language/totto/table_to_text_html_utils.py)
- [language/totto/table_to_text_utils.py](language/totto/table_to_text_utils.py)
- [language/totto/table_to_text_utils_test.py](language/totto/table_to_text_utils_test.py)
- [language/totto/totto_eval.sh](language/totto/totto_eval.sh)
- [language/totto/totto_parent_eval.py](language/totto/totto_parent_eval.py)
- [language/xsp/model/input_utils.py](language/xsp/model/input_utils.py)

</details>



## Overview

ToTTo (Table-to-Text Generation) is an open-domain English table-to-text dataset and evaluation framework for controlled text generation. The system provides tools to generate and evaluate one-sentence descriptions from Wikipedia tables with highlighted cells. This document covers the dataset structure, evaluation methodologies, and available utilities in the ToTTo system.

The ToTTo dataset contains over 120,000 training examples with tables, highlighted cells, and human-written reference descriptions. It serves as a research benchmark for high-precision conditional text generation that accurately describes structured tabular data.

## Dataset Structure

The ToTTo dataset consists of:

1. **Input**: 
   - Wikipedia tables
   - Sets of highlighted cells within each table
   - Additional metadata (page title, section title, section text)

2. **Output**:
   - One-sentence descriptions focusing on the highlighted cells
   - Multiple reference descriptions for evaluation purposes

3. **Splits**:
   - Training, development, and test sets
   - Development and test sets are further divided into "overlap" and "non-overlap" subsets based on whether highlighted cells come from the same row or span multiple rows

```mermaid
graph TD
    subgraph "ToTTo Example Structure"
        Table["Wikipedia Table"] --> HighlightedCells["Highlighted Cells"]
        Table --> Metadata["Metadata<br/>(page title, section title, text)"]
        HighlightedCells --> References["Reference Descriptions"]
        Metadata --> References
    end
    
    subgraph "Dataset Organization"
        DatasetRoot["ToTTo Dataset"] --> Train["Training Set"]
        DatasetRoot --> Dev["Development Set"]
        DatasetRoot --> Test["Test Set"]
        
        Dev --> DevOverlap["Overlap Subset<br/>(cells from same row)"]
        Dev --> DevNonOverlap["Non-overlap Subset<br/>(cells from multiple rows)"]
        
        Test --> TestOverlap["Overlap Subset"]
        Test --> TestNonOverlap["Non-overlap Subset"]
    end
```

Sources:
- [language/totto/README.md:5-11]()

## System Architecture

The ToTTo system consists of three main components: data preprocessing utilities, an evaluation pipeline, and visualization tools.

```mermaid
flowchart TD
    subgraph "ToTTo System"
        TableData["Input Table Data"] --> Preprocessing["Preprocessing<br/>Components"]
        ModelOutput["Model Generated Text"] --> Evaluation["Evaluation<br/>Pipeline"]
        TableData --> Visualization["Visualization<br/>Utilities"]
        
        Preprocessing -->|"Formatted References"| Evaluation
        Preprocessing -->|"PARENT Table Format"| Evaluation
        
        subgraph "Preprocessing Components"
            PrepRef["prepare_references_for_eval.py"]
            TableUtils["table_to_text_utils.py"]
            BaselinePrep["baseline_preprocessing"]
        end
        
        subgraph "Evaluation Components"
            EvalScript["totto_eval.sh"]
            BLEUEval["BLEU Evaluation"]
            PAREvaluation["PARENT Evaluation<br/>(totto_parent_eval.py)"]
            BLEURTEval["BLEURT Evaluation<br/>(optional)"]
        end
        
        subgraph "Visualization Components"
            HTMLGen["create_table_to_text_html.py"]
            HTMLUtils["table_to_text_html_utils.py"]
        end
    end
```

Sources:
- [language/totto/README.md:1-121]()
- [language/totto/totto_eval.sh:15-210]()

### Preprocessing Components

ToTTo includes utilities for extracting highlighted subtables and formatting data for evaluation:

1. **Highlighted Subtable Extraction**:
   ```python
   get_highlighted_subtable(table, cell_indices)
   ```
   Extracts only the highlighted cells from the complete table.

2. **PARENT Format Conversion**:
   ```python
   get_table_parent_format(table, table_page_title, table_section_title, table_section_text)
   get_subtable_parent_format(subtable, table_page_title, table_section_title)
   ```
   Converts tables to the format required by the PARENT evaluation metric.

3. **Reference Preparation**:
   ```python
   get_references(json_example, mode)
   ```
   Processes reference texts for evaluation, handling multiple references.

Sources:
- [language/totto/table_to_text_utils.py:18-96]()
- [language/totto/prepare_references_for_eval.py:32-54]()

### Evaluation Pipeline

```mermaid
flowchart LR
    subgraph "Inputs"
        Predictions["Model Predictions<br/>(--prediction_path)"]
        TargetData["Target Data<br/>(--target_path)"]
    end
    
    subgraph "totto_eval.sh Pipeline"
        PrepReferences["prepare_references_for_eval.py"]
        PrepPredictions["prepare_predictions_for_eval.py"]
        Detokenize["Moses Detokenizer"]
        
        TargetData --> PrepReferences
        Predictions --> PrepPredictions
        
        PrepReferences --> |"References"| Detokenize
        PrepReferences --> |"PARENT Tables"| PAREvaluation
        PrepPredictions --> |"Predictions"| Detokenize
        
        Detokenize --> |"Detokenized References"| BLEUEval
        Detokenize --> |"Detokenized References"| PAREvaluation
        Detokenize --> |"Detokenized References"| BLEURTEval
        Detokenize --> |"Detokenized Predictions"| BLEUEval
        Detokenize --> |"Detokenized Predictions"| PAREvaluation
        Detokenize --> |"Detokenized Predictions"| BLEURTEval
    end
    
    subgraph "Metrics"
        BLEUEval["BLEU<br/>(sacrebleu)"]
        PAREvaluation["PARENT<br/>(totto_parent_eval.py)"]
        BLEURTEval["BLEURT<br/>(Optional)"]
    end
    
    subgraph "Results"
        BLEUEval --> Results["Evaluation Results:<br/>- Overall<br/>- Overlap Subset<br/>- Non-overlap Subset"]
        PAREvaluation --> Results
        BLEURTEval --> Results
    end
```

The evaluation pipeline processes model predictions and computes three metrics:

1. **BLEU**: Measures n-gram overlap between predictions and references
2. **PARENT**: Evaluates text against both references and source tables
3. **BLEURT** (optional): Learning-based metric with higher correlation to human judgment

The pipeline evaluates overall performance and separately reports results for the overlap and non-overlap subsets.

Sources:
- [language/totto/totto_eval.sh:15-210]()
- [language/totto/totto_parent_eval.py:15-476]()

## PARENT Metric

The PARENT (Precision And Recall of Entailed N-grams) metric is specifically designed for table-to-text evaluation. It addresses the issue of divergent references by evaluating generated text against both reference descriptions and the source table.

```mermaid
flowchart TD
    subgraph "PARENT Calculation Process"
        Input["Inputs:<br/>- Prediction<br/>- References<br/>- Tables"] --> NGramExtraction["Extract n-grams from<br/>prediction and references"]
        
        NGramExtraction --> EntailmentProb["Calculate entailment<br/>probabilities for n-grams"]
        
        EntailmentProb --> PrecisionCalc["Precision Calculation:<br/>How much of prediction is<br/>supported by references OR table"]
        EntailmentProb --> RecallCalc["Recall Calculation:<br/>How much of references AND table<br/>is covered by prediction"]
        
        PrecisionCalc --> FScore["F-score Calculation"]
        RecallCalc --> FScore
    end
```

PARENT calculation process:

1. For each n-gram in the prediction, compute:
   - Probability of being entailed by the reference
   - Probability of being entailed by the table

2. For each n-gram in the reference, compute:
   - Probability of being entailed by the prediction
   - Weight based on its entailment by the table

3. For each entry in the table, compute:
   - Probability of being mentioned in the prediction

4. Combine these scores to calculate precision, recall, and F-score

Sources:
- [language/totto/totto_parent_eval.py:284-444]()
- [language/table_text_eval/table_text_eval.py:304-447]()

## Usage Examples

### Running Evaluation

To evaluate generated text using the ToTTo evaluation pipeline:

```bash
bash language/totto/totto_eval.sh \
  --prediction_path <path_to_predictions> \
  --target_path <path_to_totto_data> \
  --output_dir <output_directory> \
  --bleurt_ckpt <optional_bleurt_checkpoint_path>
```

The script processes references and predictions, calculates metrics, and reports scores for the overall dataset, overlap subset, and non-overlap subset.

Example output:
```
======== EVALUATE OVERALL ========
Computing BLEU (overall)
BLEU+case.mixed+numrefs.3+smooth.exp+tok.13a+version.1.4.7 = 45.5 86.0/63.5/44.7/31.0 (BP = 0.869 ratio = 0.877 hyp_len = 57 ref_len = 65)
Computing PARENT (overall)
Evaluated 5 examples.
Precision = 0.7611 Recall = 0.4383 F-score = 0.5334
```

Sources:
- [language/totto/totto_eval.sh:15-210]()
- [language/totto/README.md:51-88]()

### Visualizing Examples

To visualize ToTTo examples as HTML:

```bash
python3 -m language.totto.create_table_to_text_html \
  --input_path="language/totto/sample/train_sample.jsonl" \
  --output_dir="output_directory"
```

This generates HTML files showing:
- The original table with highlighted cells
- Table metadata (page title, section title, section text)
- Reference description(s)

Sources:
- [language/totto/create_table_to_text_html.py:15-58]()
- [language/totto/table_to_text_html_utils.py:16-120]()
- [language/totto/README.md:41-49]()

### Baseline Preprocessing

For reproducibility, ToTTo provides table linearization code used for baseline models:

```bash
python3 -m language.totto.baseline_preprocessing.preprocess_data_main \
  --input_path="language/totto/sample/train_sample.jsonl" \
  --output_path="./processed_train_sample.jsonl"
```

This adds linearized table representations to each example, helpful for models that require sequential input.

Sources:
- [language/totto/README.md:111-120]()

## Testing the Evaluation Pipeline

To verify that the evaluation system is working correctly:

```bash
python3 -m language.totto.eval_pipeline_test
```

This test ensures that:
1. References are correctly formatted
2. BLEU scores are calculated as expected
3. PARENT metric produces correct results

Sources:
- [language/totto/eval_pipeline_test.py:15-139]()
- [language/totto/README.md:90-96]()

## Integration with Other Systems

ToTTo functions as an evaluation benchmark within the larger language repository ecosystem. It provides standardized metrics for comparing different table-to-text generation models and approaches.

The evaluation pipeline is designed to be model-agnostic, allowing evaluation of any system that can produce text from tables. Researchers can use the dataset and evaluation framework to develop and test new approaches to table-to-text generation.

| Component | Purpose | Integration Point |
|-----------|---------|-------------------|
| Dataset | Provides training/evaluation examples | Input to model training |
| Evaluation Pipeline | Standardized evaluation metrics | Model output assessment |
| PARENT Metric | Table-specific evaluation | Specialized metric for table-to-text |
| Visualization Tools | Example understanding | Data exploration and error analysis |

Sources:
- [language/totto/README.md:11-21]()

---

# Page: WinoDict - Definition Understanding

# WinoDict - Definition Understanding

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [language/compgen/csl/model/data/write_examples_beam.py](language/compgen/csl/model/data/write_examples_beam.py)
- [language/compgen/csl/targets/target_grammar.py](language/compgen/csl/targets/target_grammar.py)
- [language/mentionmemory/encoders/mention_memory_encoder_test.py](language/mentionmemory/encoders/mention_memory_encoder_test.py)
- [language/mentionmemory/modules/memory_attention_layer_test.py](language/mentionmemory/modules/memory_attention_layer_test.py)
- [language/mentionmemory/utils/checkpoint_utils_test.py](language/mentionmemory/utils/checkpoint_utils_test.py)
- [language/orqa/predict/orqa_demo.py](language/orqa/predict/orqa_demo.py)
- [language/wino_dict/README.md](language/wino_dict/README.md)

</details>



## Purpose and Scope

WinoDict is an evaluation dataset designed to assess large language models' ability to acquire new language through definitions during in-context learning. It focuses specifically on how well models can understand and apply newly defined words in context, particularly in coreference resolution scenarios. This document describes the dataset construction, technical details, and usage for evaluating language model understanding of definitions.

For information about other evaluation datasets like ASQA (Ambiguous Question Answering), see [ASQA - Ambiguous Question Answering](#3.4). For general information about evaluation systems, see [Evaluation Systems and Datasets](#3).

Sources: [language/wino_dict/README.md:1-19]()

## Overview of WinoDict

WinoDict leverages the structure of coreference resolution challenges to test in-context language acquisition. The dataset consists of examples where a made-up word is defined at the beginning of a prompt, followed by a sentence containing a pronoun ambiguity that can only be resolved by correctly understanding the newly defined word.

### Dataset Construction

The dataset is built by:
1. Creating artificial words with clear definitions
2. Integrating these words into existing Winograd Schema Challenge and WinoGrande examples
3. Creating pairs of examples where the same context has different definitions, leading to different coreference resolutions

This approach allows for controlled testing of definition understanding, as the only variable between paired examples is the definition of the made-up word.

Sources: [language/wino_dict/README.md:3-19]()

## Technical Architecture

### WinoDict Dataset Generation Flow

```mermaid
flowchart TB
    subgraph "Input Sources"
        WSC["Winograd Schema Challenge<br/>(Levesque et al., 2012)"]
        WG["WinoGrande<br/>(Sakaguchi et al., 2020)"] 
    end

    subgraph "Word Generation"
        CW["Create New Words<br/>(create_new_words.py)"]
        Words[("Invented Words<br/>with Definitions")]
    end

    subgraph "Dataset Creation"
        GEN["Dataset Generator<br/>(generate.py)"]
        TSV["WinoDict Dataset<br/>(CSV Format)"]
    end

    WSC --> GEN
    WG --> GEN
    CW --> Words
    Words --> GEN
    GEN --> TSV

    classDef default fill:#f9f9f9,stroke:#333,stroke-width:1px;
```

Sources: [language/wino_dict/README.md:20-40]()

### Integration with Evaluation Framework

```mermaid
flowchart LR
    subgraph "Language Models"
        LLM["Large Language Models"]
    end

    subgraph "Evaluation Datasets"
        WinoDict["WinoDict"]
        ASQA["ASQA"]
        ToTTo["ToTTo"]
        TempLAMA["TempLAMA"]
    end

    subgraph "Evaluation Process"
        ICL["In-Context Learning<br/>Evaluation"]
        Metrics["Coreference Resolution<br/>Accuracy"]
        Analysis["Model Capability<br/>Analysis"]
    end

    LLM --> ICL
    WinoDict --> ICL
    ICL --> Metrics
    Metrics --> Analysis
    Analysis --> LLM

    classDef default fill:#f9f9f9,stroke:#333,stroke-width:1px;
```

Sources: [language/wino_dict/README.md:1-5]()

## Example Structure

WinoDict examples have a consistent structure, illustrated by this example pair from the README:

**Example Pair 1:**
```
The verb to plest means to be scared of, or want to avoid an object. 
The city councilmen refused the demonstrators a permit because they plested violence.
```

**Example Pair 2:**
```
The verb to plest means to publicly recommend or support. 
The city councilmen refused the demonstrators a permit because they plested violence.
```

In the first example, understanding the definition of "plest" (to be scared of) leads to interpreting "they" as referring to "the city councilmen" who feared violence. In the second example, the definition (to publicly recommend) changes the interpretation, making "they" refer to "the demonstrators" who were advocating for violence.

### Key Components of WinoDict Examples

| Component | Description |
|-----------|-------------|
| Made-up word | A non-existent word like "plest" that doesn't have prior associations |
| Definition | Clear explanation of the made-up word's meaning |
| Context sentence | A sentence adapted from Winograd Schema Challenge or WinoGrande |
| Ambiguous pronoun | Bolded pronoun ("they") whose referent depends on understanding the definition |
| Adversarial pairing | Two examples with identical contexts but different definitions leading to different interpretations |

Sources: [language/wino_dict/README.md:11-19]()

## Data Generation and Usage

### Prerequisites

To generate the WinoDict dataset, several dependencies are required:

```
pip install -r requirements.txt
python -m nltk.downloader omw-1.4
python -m nltk.downloader wordnet
python -m spacy download en_core_web_md-3.0.0a1
```

Sources: [language/wino_dict/README.md:20-30]()

### Generating Data

The data generation process involves:

1. Creating new artificial words:
```
python3 create_new_words.py --output_path=$HOME/words.tsv
```

2. Generating the dataset:
```
python3 generate.py --output_path=$HOME/winodict
```

Alternatively, pre-generated data can be downloaded directly from the link provided in the README.

Sources: [language/wino_dict/README.md:31-45]()

## Dataset Evaluation Methodology

```mermaid
flowchart TB
    subgraph "Dataset Preparation"
        NewWords["New Word Generation"]
        Context["Context Selection<br/>from WSC/WinoGrande"]
        Assembly["Dataset Assembly"]
    end

    subgraph "Model Evaluation"
        Input["Input: Definition + Context"]
        Process["Model Processing"]
        Output["Output: Coreference Resolution"]
        Scoring["Score Against Ground Truth"]
    end

    subgraph "Analysis"
        AccuracyMetric["Accuracy Metrics"]
        DefStrength["Definition Understanding<br/>Strength"]
        Comparison["Cross-Model Comparison"]
    end

    NewWords --> Assembly
    Context --> Assembly
    Assembly --> Input
    Input --> Process
    Process --> Output
    Output --> Scoring
    Scoring --> AccuracyMetric
    AccuracyMetric --> DefStrength
    DefStrength --> Comparison

    classDef default fill:#f9f9f9,stroke:#333,stroke-width:1px;
```

Sources: [language/wino_dict/README.md:3-19]()

## Research Impact and Citation

WinoDict was introduced in the paper "WinoDict: Probing language models for in-context language acquisition" (Eisenschlos et al., 2023). When using this dataset, researchers should cite the original work:

```
@inproceedings{eisenschlos2022winodict,
title = {WinoDict: Probing language models for in-context language acquisition},
author = {Julian Martin Eisenschlos and Jeremy R. Cole and Fangyu Liu and William Weston Cohen},
booktitle = "Proceedings of the 2023 Conference of the European Chapter of the Association for Computational Linguistics",
url = {https://arxiv.org/abs/2209.12153},
year = {2023},
}
```

Sources: [language/wino_dict/README.md:57-64]()

## Integration with Other Language Repository Components

While WinoDict primarily functions as a standalone evaluation dataset, it shares the evaluation framework architecture with other components in the language repository. The dataset can be used to evaluate any language model, including those implemented in this repository like CANINE, MentionMemory, MultiBERTs, and REALM.

### Common Evaluation Pipeline

```mermaid
graph TD
    subgraph "Model Selection"
        CANINE["CANINE<br/>(Character-level)"]
        MentionMemory["MentionMemory<br/>(Entity Memory)"]
        MultiBERTs["MultiBERTs<br/>(Statistical Robustness)"]
        REALM["REALM<br/>(Retrieval-Augmented)"]
        OtherLM["Other Language Models"]
    end

    subgraph "Evaluation Datasets"
        WinoDict["WinoDict<br/>(Definition Understanding)"]
        ASQA["ASQA<br/>(Ambiguous QA)"]
        ToTTo["ToTTo<br/>(Table-to-Text)"]
        TempLAMA["TempLAMA<br/>(Temporal Knowledge)"]
    end

    subgraph "Evaluation Metrics"
        CoreferenceAcc["Coreference<br/>Resolution Accuracy"]
        Bootstrap["Bootstrap<br/>Sampling Analysis"]
        StatisticalSig["Statistical<br/>Significance Tests"]
    end

    CANINE --> WinoDict
    MentionMemory --> WinoDict
    MultiBERTs --> WinoDict
    REALM --> WinoDict
    OtherLM --> WinoDict
    
    WinoDict --> CoreferenceAcc
    CoreferenceAcc --> Bootstrap
    Bootstrap --> StatisticalSig
```

Sources: [language/wino_dict/README.md:1-19]()

## Conclusion

WinoDict provides a valuable resource for evaluating a specific aspect of language model performance: the ability to learn new word definitions in-context and apply them correctly to resolve ambiguities. By building on established coreference resolution challenges and creating controlled adversarial examples, WinoDict enables precise measurement of this capability across different language model architectures.

The dataset's design makes it particularly suited for evaluating in-context learning, an increasingly important property of large language models that allows them to adapt to new information presented in the prompt without parameter updates.

Sources: [language/wino_dict/README.md:1-64]()

---

# Page: ASQA - Ambiguous Question Answering

# ASQA - Ambiguous Question Answering

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [language/asqa/README.md](language/asqa/README.md)
- [language/capwap/utils/io_utils.py](language/capwap/utils/io_utils.py)
- [language/compgen/nqg/README.md](language/compgen/nqg/README.md)
- [language/emql/data_loader.py](language/emql/data_loader.py)
- [language/labs/drkit/hotpotqa/preprocessing/link_questions.py](language/labs/drkit/hotpotqa/preprocessing/link_questions.py)
- [language/realm/refresh_doc_embeds.py](language/realm/refresh_doc_embeds.py)

</details>



This document provides a technical overview of the ASQA (Ambiguous Question Answering) dataset and evaluation system. ASQA focuses on long-form answers to ambiguous factoid questions, measuring both answer quality and factual completeness. Unlike traditional QA datasets that assume questions have a single interpretation, ASQA evaluates how well models can address multiple possible interpretations of ambiguous questions in a unified response.

## Dataset Overview

ASQA is built upon AmbigQA, extending it with long-form answers to ambiguous questions. The dataset specifically targets scenarios where a question has multiple valid interpretations requiring different answers.

For example, the question "Who played the Joker?" could refer to Heath Ledger, Jack Nicholson, Joaquin Phoenix, or other actors depending on which movie is being referenced. A good long-form answer would address multiple interpretations rather than answering just one.

```mermaid
flowchart LR
    subgraph "ASQA Dataset Components"
        AQ["Ambiguous Question"] --> DQ["Disambiguated QA Pairs"]
        AQ --> LA["Long-form Answers"]
        LA --> KS["Knowledge Sources"]
        DQ --> LA
    end
```

Sources: [language/asqa/README.md:4-7](language/asqa/README.md:4-7), [language/asqa/README.md:26-34](language/asqa/README.md:26-34)

## Dataset Format and Structure

The ASQA dataset consists of two subsets: `train` and `dev`. Each is a dictionary where keys are instance IDs and values are the ASQA instances.

Each ASQA instance contains:

| Field | Description |
|-------|-------------|
| `ambiguous_question` | The original ambiguous question |
| `qa_pairs` | List of disambiguated QA pairs (question, short_answers, context, wikipage) |
| `wikipages` | List of Wikipedia pages visited by annotators (title, url) |
| `annotations` | One or two long-form answers with additional knowledge pieces |

The `qa_pairs` field contains disambiguated questions with their answers, while `annotations` contains human-written long-form answers addressing all possible interpretations.

```mermaid
classDiagram
    class ASQAInstance {
        ambiguous_question: string
        qa_pairs: List[QAPair]
        wikipages: List[WikiPage]
        annotations: List[Annotation]
    }
    
    class QAPair {
        question: string
        short_answers: List[string]
        context: string
        wikipage: string
    }
    
    class WikiPage {
        title: string
        url: string
    }
    
    class Annotation {
        long_answer: string
        knowledge: List[KnowledgePiece]
    }
    
    class KnowledgePiece {
        content: string
        wikipage: string
    }
    
    ASQAInstance "1" -- "*" QAPair
    ASQAInstance "1" -- "*" WikiPage
    ASQAInstance "1" -- "1..2" Annotation
    Annotation "1" -- "*" KnowledgePiece
```

Sources: [language/asqa/README.md:26-34](language/asqa/README.md:26-34)

## Evaluation Methodology

ASQA employs a dual evaluation approach that measures both linguistic quality and factual completeness:

1. **ROUGE Score**: Measures the linguistic similarity between generated and reference long-form answers
2. **QA Accuracy**: Measures whether the generated text contains answers to all the disambiguated questions

For QA accuracy, a RoBERTa-large model trained on SQuAD 2.0 is used to extract answers from the generated text for each disambiguated question.

```mermaid
flowchart TD
    input["Model Predictions\n(Long-form Answers)"]
    gold["ASQA Gold Data\n(QA Pairs + Long Answers)"]
    
    convert["convert_to_roberta_format.py\nCreates QA Extraction Input"]
    roberta["RoBERTa-SQuAD\nExtracts Answers from Text"]
    scoring["scoring.py\nComputes Final Metrics"]
    
    input --> convert
    gold --> convert
    convert --> roberta
    roberta --> scoring
    gold --> scoring
    
    subgraph "Output Metrics"
        rougeL["rougeLsum\nLinguistic Quality"]
        qaEM["QA-EM\nExact Match Accuracy"]
        qaF1["QA-F1\nPartial Match"]
        qaHit["QA-Hit\nFraction Questions Answered"]
        dr["ovscore\nOverall Score"]
    end
    
    scoring --> rougeL
    scoring --> qaEM
    scoring --> qaF1
    scoring --> qaHit
    scoring --> dr
```

Sources: [language/asqa/README.md:41-46](language/asqa/README.md:41-46), [language/asqa/README.md:60-125](language/asqa/README.md:60-125)

## Evaluation Metrics

The ASQA evaluation computes the following metrics:

| Metric | Description |
|--------|-------------|
| `rougeLsum` | ROUGE-L score comparing generated and reference long-form answers |
| `QA-EM` | Percentage of disambiguated questions where exact answers are found |
| `QA-F1` | Token-level F1 score for extracted answers vs. gold answers |
| `QA-Hit` | Percentage of questions answered from the generated text |
| `ovscore` | Overall score combining linguistic quality and factual completeness |

The evaluation results are stored in JSON format with these metrics.

Sources: [language/asqa/README.md:127-139](language/asqa/README.md:127-139)

## Evaluation Pipeline Implementation

The evaluation consists of three main steps:

### 1. Convert Predictions to RoBERTa Input Format

The `convert_to_roberta_format.py` script takes the model's long-form answers and the ASQA dataset, and creates QA extraction input for RoBERTa:

```bash
python convert_to_roberta_format.py --asqa ./dataset/ASQA.json \
  --predictions ${RESULTS_PATH} --split dev \
  --output_path $OUTPUT_DIR
```

### 2. Run RoBERTa QA Model

The script `run_qa.py` from the Transformers library extracts answers from the generated text:

```bash
python transformers/examples/pytorch/question-answering/run_qa.py \
  --model_name_or_path ./roberta/roberta-squad \
  --validation_file ${OUTPUT_DIR}/qa.json \
  --do_eval --version_2_with_negative \
  --max_seq_length 384 --output_dir $OUTPUT_DIR \
  --null_score_diff_threshold 0
```

### 3. Compute Final Metrics

The `scoring.py` script computes all evaluation metrics:

```bash
python scoring.py --asqa ./dataset/ASQA.json \
  --predictions ${RESULTS_PATH} \
  --roberta_output ${OUTPUT_DIR}/eval_predictions.json \
  --split dev --out_dir $OUTPUT_DIR
```

For convenience, these steps are combined in a single script `eval.sh`.

Sources: [language/asqa/README.md:60-125](language/asqa/README.md:60-125)

## Human Evaluation

ASQA also includes tools for human evaluation, which involves pairwise comparison of model outputs:

```mermaid
flowchart TD
    setup["setup.tsv\nPairwise Comparison Setup"]
    prep["preparation.py\nPrepares Data for Annotation"]
    interface["prepare_interface.gs\nGoogle Sheets Interface"]
    annotation["AnnotationInterface.xlsx\nHuman Judgments"]
    analysis["analysis.py\nResult Analysis"]
    
    setup --> prep
    prep --> interface
    interface --> annotation
    annotation --> analysis
    
    subgraph "Evaluation Dimensions"
        ambiguity["Ambiguity Handling"]
        fluency["Text Fluency"]
        overall["Overall Quality"]
    end
    
    annotation --> ambiguity
    annotation --> fluency
    annotation --> overall
```

The human evaluation process has four stages:
1. **Preparation**: Create a TSV file with pairwise model comparisons
2. **Interface Creation**: Generate a Google Sheets interface
3. **Annotation**: Humans judge outputs on ambiguity handling, fluency, and overall quality
4. **Analysis**: Process annotations into comparison results

Sources: [language/asqa/README.md:141-207](language/asqa/README.md:141-207)

## Integration with Language Repository

ASQA is one of several evaluation datasets in the Google Research language repository. It serves to benchmark language models' ability to handle ambiguity in factoid questions.

```mermaid
graph TD
    subgraph "Core Language Models"
        CANINE["CANINE\n(Character-level Encoding)"]
        MentionMemory["MentionMemory\n(Entity-aware Memory)"]
        REALM["REALM\n(Retrieval-Augmented LM)"]
    end
    
    subgraph "Evaluation Datasets"
        ASQA["ASQA\n(Ambiguous QA)"]
        ToTTo["ToTTo\n(Table-to-Text)"]
        WinoDict["WinoDict\n(Definition Understanding)"]
        TempLAMA["TempLAMA\n(Temporal Knowledge)"]
    end
    
    subgraph "Task-Specific Systems"
        DiffQG["DiffQG\n(Differential Question Generation)"]
    end
    
    MentionMemory -..-> ASQA
    REALM -..-> ASQA
    DiffQG --> ASQA
```

Sources: Overall repository structure provided in context

## Using the ASQA Dataset

### Downloading the Dataset

```bash
mkdir dataset
gsutil cp -R gs://gresearch/ASQA/data/ASQA.json dataset
```

Note: This requires [gsutil](https://cloud.google.com/storage/docs/gsutil).

### Evaluating Your Model

1. Generate long-form answers for the ambiguous questions in the dev set
2. Save your predictions in JSON format as key-value pairs
3. Run the evaluation script: `./eval.sh ${RESULTS_PATH} ${EXP_NAME}`
4. Results will be displayed and saved to `./results/${EXP_NAME}/final_eval_results.json`

### Submitting to the Leaderboard

ASQA maintains a leaderboard for comparing model performance:

1. Generate predictions for the NQ-open test data
2. Email the prediction file to the maintainers
3. Include dev predictions and expected results to verify correctness

Models on the leaderboard are sorted by DR (disambiguation recall) performance.

Sources: [language/asqa/README.md:16-22](language/asqa/README.md:16-22), [language/asqa/README.md:210-224](language/asqa/README.md:210-224)

## Future Work and Limitations

- ASQA focuses only on ambiguity in factoid questions, not other types of ambiguity
- The test set questions are not publicly available as they would reveal AmbigQA test questions
- There is a known bug in the evaluation script that affects absolute ROUGE-L and DR scores
- The dataset is built on English Wikipedia, limiting its domain coverage

Sources: [language/asqa/README.md:9-12](language/asqa/README.md:9-12)

## Conclusion

ASQA provides a valuable benchmark for evaluating how well language models can generate long-form answers that address multiple interpretations of ambiguous questions. The dual evaluation approach (linguistic quality and factual completeness) offers a more comprehensive assessment than traditional QA metrics alone.

---

# Page: PARENT Metric for Table-to-Text Evaluation

# PARENT Metric for Table-to-Text Evaluation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [language/table_text_eval/README.md](language/table_text_eval/README.md)
- [language/table_text_eval/preprocess_webnlg.py](language/table_text_eval/preprocess_webnlg.py)
- [language/table_text_eval/table_text_eval.py](language/table_text_eval/table_text_eval.py)
- [language/table_text_eval/table_text_eval_test.py](language/table_text_eval/table_text_eval_test.py)
- [language/table_text_eval/webnlg_correlations.py](language/table_text_eval/webnlg_correlations.py)
- [language/xsp/model/input_utils.py](language/xsp/model/input_utils.py)

</details>



## Purpose and Scope

This document describes the PARENT (Precision And Recall of Entailed N-grams from the Table) metric, a specialized evaluation approach for table-to-text generation systems. PARENT addresses limitations of traditional metrics like BLEU by evaluating generated text against both reference texts AND the source table, handling cases where references may contain information not present in the table or omit table information.

For information about other evaluation metrics in the repository, see [Evaluation Systems and Datasets](#3).

## Overview

PARENT was introduced in the paper "Handling Divergent Reference Texts when Evaluating Table-to-Text Generation" (Dhingra et al., ACL 2019) and provides a more accurate assessment of table-to-text generation quality by:

1. Computing weighted n-gram precision and recall based on both reference and table entailment
2. Measuring how well the prediction covers table content
3. Balancing reference fidelity and table coverage in the final score

### PARENT in the Evaluation Framework

```mermaid
flowchart TD
    Table["Table Input"] --> PARENT["PARENT Metric"]
    References["Reference Texts"] --> PARENT
    Generations["Generated Texts"] --> PARENT
    PARENT --> Metrics["Precision, Recall, F1"]
    
    subgraph "Connected Systems"
        ToTTo["ToTTo Evaluation<br/>Pipeline"] -.-> PARENT
        XSP["XSP SQL Generation"] -.-> PARENT
    end
    
    subgraph "Applications"
        ModelComp["Model Comparison"]
        HumanCorr["Human Correlation<br/>Analysis"]
    end
    
    Metrics --> ModelComp
    Metrics --> HumanCorr
```

Sources: [language/table_text_eval/README.md:1-25](), [language/table_text_eval/table_text_eval.py:15-30]()

## Core Components

The implementation consists of several key components that work together to calculate the final metric:

```mermaid
flowchart TD
    Input["Input Data<br/>(tables, references, predictions)"] --> Preprocess["Preprocessing<br/>(_text_reader, _table_reader)"]
    Preprocess --> NGramProcessing["N-gram Processing<br/>(_ngrams, _ngram_counts)"]
    
    subgraph "Entailment & Mention Calculation"
        EntailFn["Entailment Function<br/>(overlap_probability<br/>or cooccur_probability_fn)"]
        MentionFn["Mention Function<br/>(_mention_probability)"]
    end
    
    subgraph "PARENT Calculation"
        NGramProcessing --> Precision["Precision Calculation"]
        NGramProcessing --> Recall["Recall Calculation"]
        EntailFn --> Precision
        EntailFn --> Recall
        MentionFn --> TableRecall["Table Recall"]
        
        Precision --> F1["F1 Score"]
        Recall --> CombinedRecall["Combined Recall"]
        TableRecall --> CombinedRecall
        LambdaWeight["Lambda Weight"] --> CombinedRecall
        
        CombinedRecall --> F1
    end
    
    F1 --> Output["Output: PARENT Score"]
```

Sources: [language/table_text_eval/table_text_eval.py:304-447](), [language/table_text_eval/table_text_eval.py:114-244]()

### Entailment Probability Functions

PARENT offers two methods for computing entailment probability:

1. **Overlap Probability** (default): Determines how many tokens in an n-gram are present in the table values
2. **Co-occurrence Probability**: Uses co-occurrence statistics from a corpus to model lexical entailment

#### Overlap Probability

```python
overlap_probability(ngram, table, smoothing=0.0, stopwords=None)
```

This function calculates the proportion of tokens in the n-gram that appear in the table values. For tables with attribute-value pairs, only the values are considered. For tables with head-relation-tail triples, both head and tail are considered.

Sources: [language/table_text_eval/table_text_eval.py:176-212]()

#### Co-occurrence Probability

```python
cooccur_probability_fn(counts)
```

A more sophisticated approach that uses co-occurrence statistics to model lexical entailment between table entries and text tokens, based on the model described by Glickman et al. (2006).

Sources: [language/table_text_eval/table_text_eval.py:114-173]()

### Mention Probability

```python
_mention_probability(table_entry, sentence, smoothing=0.0)
```

Computes the probability that a table entry is mentioned in the generated text by calculating the longest common subsequence between the entry and the sentence.

Sources: [language/table_text_eval/table_text_eval.py:215-243]()

## The PARENT Algorithm

The core `parent()` function calculates precision, recall, and F1 scores through the following steps:

1. For each prediction and reference pair:
   - Calculate n-gram counts for prediction and reference
   - Compute entailment probabilities for each n-gram
   - Calculate precision based on reference overlap and table entailment
   - Calculate recall based on reference coverage weighted by table entailment
   - Calculate table recall by measuring how well the prediction covers table entries
   - Combine reference recall and table recall using a lambda parameter
   - Compute F1 score from precision and combined recall

2. Return the average precision, recall, F1 score, and all individual F1 scores

### Table Format Support

PARENT supports two table formats:

1. **WikiBio-style** with attribute-value pairs:
   ```
   attribute_1|||value_1<TAB>attribute_2|||value_2<TAB>...
   ```

2. **WebNLG-style** with head-relation-tail triples:
   ```
   head_1|||relation_1|||tail_1<TAB>head_2|||relation_2|||tail_2<TAB>...
   ```

Sources: [language/table_text_eval/table_text_eval.py:15-30](), [language/table_text_eval/table_text_eval.py:96-111]()

## Usage

### Command Line Interface

The metric can be run as a standalone script:

```bash
python -m language.table_text_eval.table_text_eval \
  --references <reference_file> \
  --generations <generation_file> \
  --tables <table_file> \
  [--lambda_weight <weight>] \
  [--entailment_fn <overlap|cooccurrence>] \
  [--cooccurrence_counts <counts_file>]
```

Key parameters:
- `lambda_weight`: Controls the balance between reference recall and table recall (default: adaptive)
- `entailment_fn`: Method for estimating entailment between n-grams and table entries (default: "overlap")
- `cooccurrence_counts`: JSON file with co-occurrence statistics (required if using "cooccurrence" entailment)

Sources: [language/table_text_eval/table_text_eval.py:450-478](), [language/table_text_eval/README.md:10-44]()

### Programmatic Usage

The metric can also be used in Python code:

```python
from language.table_text_eval import table_text_eval

# Example data
prediction = ["michael", "dahlquist", "was", "a", "drummer"]
reference = ["michael", "dahlquist", "was", "a", "drummer", "in", "silkworm"]
table = [
    [["name"], ["michael", "dahlquist"]],
    [["occupation"], ["drummer"]]
]

precision, recall, f1, _ = table_text_eval.parent(
    [prediction],  # List of tokenized predictions
    [[reference]],  # List of lists of tokenized references
    [table],        # List of tables
    lambda_weight=0.5  # Weight for table recall
)
```

Sources: [language/table_text_eval/table_text_eval_test.py:57-63]()

## Correlation with Human Judgments

PARENT has been shown to correlate well with human judgments on table-to-text evaluation tasks. The repository includes scripts for reproducing correlation analyses on:

1. **WebNLG dataset**: Using `webnlg_correlations.py`
2. **WikiBio dataset**: Using correlation utilities mentioned in the README

This is particularly valuable for evaluating the metric's effectiveness compared to traditional metrics like BLEU, ROUGE, and METEOR.

Sources: [language/table_text_eval/webnlg_correlations.py:15-199](), [language/table_text_eval/README.md:46-93]()

## Example

Here's a simplified example showing how PARENT scores different generated texts:

| Table | Reference | Generation 1 | Generation 2 | Generation 3 |
|-------|-----------|--------------|--------------|--------------|
| [["name"], ["michael dahlquist"]],<br>[["born"], ["december 22, 1965"]],<br>[["occupation"], ["drummer"]],<br>[["band"], ["silkworm"]] | Michael Dahlquist was a drummer in the Seattle band Silkworm. | Michael Dahlquist was a drummer in the California band Grateful Dead. | Michael Dahlquist was a drummer. | Michael Dahlquist was a drummer from Seattle, Washington. |
| **PARENT Score** | - | 0.772 | 0.836 | 0.848 |

Generation 3 scores highest despite not mentioning "Silkworm" because it maintains good precision while including factual information from the table.

Sources: [language/table_text_eval/table_text_eval_test.py:23-51]()

## Integration with Other Systems

PARENT is designed to work with other table-to-text generation and evaluation systems in the repository:

1. **ToTTo Evaluation**: Used for evaluating models trained on the ToTTo (Table-to-Text) dataset
2. **XSP**: Can be used to evaluate natural language to SQL generation quality

Sources: [language/table_text_eval/README.md:1-9]()

## Future Directions

Potential future work for the PARENT metric includes:

1. Extended support for more complex table structures
2. Integration with neural evaluation metrics
3. Pre-computed co-occurrence statistics for additional domains
4. Optimization for real-time evaluation in training loops

The metric continues to be an important benchmark for evaluating table-to-text generation systems, especially in cases where reference texts may diverge from the source tables.

---

# Page: Data Processing and Task-Specific Systems

# Data Processing and Task-Specific Systems

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [language/boolq/utils/ops_test.py](language/boolq/utils/ops_test.py)
- [language/canine/README.md](language/canine/README.md)
- [language/canine/bert_modeling.py](language/canine/bert_modeling.py)
- [language/canine/bert_optimization.py](language/canine/bert_optimization.py)
- [language/canine/tydiqa/README.md](language/canine/tydiqa/README.md)
- [language/compgen/csl/augment/generate_synthetic_examples_beam.py](language/compgen/csl/augment/generate_synthetic_examples_beam.py)
- [language/fruit/README_PIPELINE.md](language/fruit/README_PIPELINE.md)
- [language/fruit/__init__.py](language/fruit/__init__.py)
- [language/fruit/requirements.txt](language/fruit/requirements.txt)
- [language/fruit/scripts/__init__.py](language/fruit/scripts/__init__.py)
- [language/orqa/ops/orqa_ops.cc](language/orqa/ops/orqa_ops.cc)
- [language/templama/README.md](language/templama/README.md)
- [language/templama/install.sh](language/templama/install.sh)
- [language/templama/prepare_data.sh](language/templama/prepare_data.sh)
- [language/templama/sling2facts.py](language/templama/sling2facts.py)
- [language/templama/templama.py](language/templama/templama.py)
- [language/templama/templates.csv](language/templama/templates.csv)
- [language/xsp/data_preprocessing/abstract_sql_converters.py](language/xsp/data_preprocessing/abstract_sql_converters.py)
- [language/xsp/data_preprocessing/convert_to_examples.py](language/xsp/data_preprocessing/convert_to_examples.py)
- [language/xsp/data_preprocessing/spider_preprocessing.py](language/xsp/data_preprocessing/spider_preprocessing.py)
- [language/xsp/data_preprocessing/sql_parsing.py](language/xsp/data_preprocessing/sql_parsing.py)
- [language/xsp/data_preprocessing/wikisql_preprocessing.py](language/xsp/data_preprocessing/wikisql_preprocessing.py)

</details>



This page documents the data processing pipelines and task-specific systems in the language repository. These systems transform raw data into structured formats suitable for training and evaluating language models. They also include specialized systems designed for specific NLP tasks such as text generation, SQL translation, and temporal knowledge representation.

For information about the core language models (CANINE, MentionMemory, etc.), see [Core Language Models](#2). For evaluation systems, see [Evaluation Systems and Datasets](#3).

## Overview of Data Processing Systems

The language repository includes several data processing systems and task-specific applications that work with different types of data and address various NLP challenges.

```mermaid
flowchart TD
    subgraph "Data Processing Systems"
        direction LR
        FRUIT["FRUIT<br/>Wikipedia Editing Pipeline"]
        XSP["XSP<br/>Natural Language to SQL"]
        TempLAMA["TempLAMA<br/>Temporal Knowledge Evaluation"]
        Decontextualization["Decontextualization<br/>System"]
    end

    subgraph "Input Data Sources"
        WikiDumps["Wikipedia XML Dumps"]
        SQLDatasets["SQL Datasets<br/>(WikiSQL, Spider, Michigan)"]
        WikidataKB["Wikidata Knowledge Base"]
        TextCorpus["Text Corpus"]
    end

    subgraph "Output Formats"
        TFRecords["TFRecord Files"]
        JSON["JSON Examples"]
        TSV["TSV Files"]
        JSONL["JSONL Files"]
    end

    WikiDumps --> FRUIT
    SQLDatasets --> XSP
    WikidataKB --> TempLAMA
    TextCorpus --> Decontextualization

    FRUIT --> TFRecords
    XSP --> JSON
    TempLAMA --> JSONL
    Decontextualization --> JSON
```

Sources: 
- [language/fruit/README_PIPELINE.md]()
- [language/xsp/data_preprocessing/abstract_sql_converters.py]()
- [language/templama/README.md]()
- [language/templama/templama.py]()

## FRUIT: Wikipedia Editing Pipeline

FRUIT (Factual Revision and Update of Information in Text) is a data collection pipeline that produces distantly supervised annotations from pairs of Wikipedia snapshots. It processes Wikipedia data to identify edits and creates training examples for text generation models that can update factual content.

### Pipeline Architecture

```mermaid
flowchart LR
    subgraph "FRUIT Pipeline"
        direction TB
        Convert["XML to JSONL<br/>Conversion"]
        Redirect["Redirect Table<br/>Extraction"]
        Process["Snapshot<br/>Processing"]
        Filter["Generation<br/>Filtering"]
        ToTFRecords["TFRecord<br/>Conversion"]
    end

    WikiDump[(Wikipedia<br/>XML Dumps)] --> Convert
    Convert --> Redirect
    Redirect --> Process
    Process --> Filter
    Filter --> ToTFRecords
    ToTFRecords --> TrainingData[(Training<br/>Data)]

    classDef step fill:#f9f9f9,stroke:#333,stroke-width:1px;
    class Convert,Redirect,Process,Filter,ToTFRecords step;
```

Sources:
- [language/fruit/README_PIPELINE.md]()
- [language/fruit/scripts/__init__.py]()

### Pipeline Steps

1. **XML to JSONL Conversion**: Converts Wikipedia dumps from XML format to JSONL for easier processing with Beam.
2. **Redirect Table Extraction**: Extracts redirects from Wikipedia dumps to ensure accurate entity resolution from wikilinks.
3. **Snapshot Processing**: Processes pairs of snapshots to extract updated article text and entity mentions.
4. **Generation Filtering**: Applies operations to adjust text length and filter out unwanted data.
5. **TFRecord Conversion**: Prepares the output for training by tokenizing, inserting sentinel tokens, and converting to diff format.

### Task Types

FRUIT supports multiple task configurations:

| Task Type | Description |
|-----------|-------------|
| `fullgen` | Generate all of the output text |
| `diff` | Generate only the edits |
| `controllable` | Insert control codes in the input telling the model where to make edits |

Sources:
- [language/fruit/README_PIPELINE.md:96-106]()
- [language/fruit/requirements.txt]()

## XSP: Natural Language to SQL

XSP (Cross-lingual Structured Parsing) is a system for translating natural language questions into SQL queries. It includes preprocessing components for various SQL datasets and conversion utilities to represent SQL queries in a standardized format.

### Data Processing Architecture

```mermaid
flowchart TD
    subgraph "XSP Data Processing"
        direction TB
        DataLoading["Dataset Loading<br/>Module"]
        SchemaProcessing["Schema<br/>Processing"]
        Tokenization["Utterance<br/>Tokenization"]
        SQLParsing["SQL<br/>Parsing"]
        Conversion["Example<br/>Conversion"]
    end

    NLQuestion["Natural Language<br/>Question"] --> DataLoading
    SchemaDefinition["Database<br/>Schema"] --> SchemaProcessing
    SQLQuery["SQL<br/>Query"] --> SQLParsing

    DataLoading --> Tokenization
    SchemaProcessing --> Conversion
    Tokenization --> Conversion
    SQLParsing --> Conversion

    Conversion --> NLToSQLExample["NLToSQLExample<br/>JSON"]

    subgraph "Dataset Adapters"
        WikiSQL["WikiSQL<br/>Adapter"]
        Spider["Spider<br/>Adapter"]
        Michigan["Michigan<br/>Adapter"]
    end

    WikiSQL --> DataLoading
    Spider --> DataLoading
    Michigan --> DataLoading
```

Sources:
- [language/xsp/data_preprocessing/abstract_sql_converters.py]()
- [language/xsp/data_preprocessing/wikisql_preprocessing.py]()
- [language/xsp/data_preprocessing/spider_preprocessing.py]()
- [language/xsp/data_preprocessing/convert_to_examples.py]()

### Data Processing Workflow

1. **Dataset Loading**: Load examples from specific datasets (WikiSQL, Spider, Michigan).
2. **Schema Processing**: Process database schemas and convert them to a standardized format.
3. **Utterance Tokenization**: Tokenize natural language questions.
4. **SQL Parsing**: Parse SQL queries into a structured representation.
5. **Example Conversion**: Convert all components into a unified `NLToSQLExample` format.

### SQL Representation

XSP uses a flexible SQL representation that supports different levels of abstraction:

| Representation Type | Description |
|--------------------|-------------|
| Direct SQL | Raw SQL representation with explicit table and column references |
| Abstract SQL | SQL with under-specified FROM clauses, allowing for more flexibility |

The system supports various conversion methods:

```mermaid
flowchart LR
    subgraph "SQL Conversion Components"
        SqlSpan["SqlSpan<br/>Representation"]
        AbstractSQL["Abstract SQL<br/>Converter"]
        SchemaUtils["Schema<br/>Utilities"]
        ForeignKeys["Foreign Key<br/>Relations"]
    end

    NLQuestion["Natural<br/>Language<br/>Question"] --> NLToSQLExample

    SQLQuery["SQL<br/>Query"] --> SQLParsing["SQL<br/>Parsing"]
    SQLParsing --> SqlSpan
    TableSchema["Table<br/>Schema"] --> AbstractSQL
    
    SqlSpan --> NLToSQLExample["NLToSQLExample"]
    AbstractSQL --> SqlSpan
    SchemaUtils --> AbstractSQL
    ForeignKeys --> AbstractSQL
```

Sources:
- [language/xsp/data_preprocessing/abstract_sql_converters.py:166-194]()
- [language/xsp/data_preprocessing/sql_parsing.py]()
- [language/xsp/data_preprocessing/convert_to_examples.py:95-133]()

## TempLAMA: Temporal Knowledge Evaluation

TempLAMA is a dataset and evaluation framework for testing time-aware language models as temporal knowledge bases. It extracts temporal facts from Wikidata and constructs queries to test a model's ability to answer questions about entities at specific points in time.

### System Architecture

```mermaid
flowchart TD
    subgraph "TempLAMA System"
        SlingExtract["SLING<br/>Extraction"]
        FactProcessing["Temporal Fact<br/>Processing"]
        TemplateApplication["Template<br/>Application"]
        QueryGeneration["Query<br/>Generation"]
        DataSplitting["Train/Val/Test<br/>Splitting"]
    end

    WikidataKB[(Wikidata<br/>Knowledge Base)] --> SlingExtract
    SlingExtract --> FactProcessing
    Templates[("Relation<br/>Templates")] --> TemplateApplication
    FactProcessing --> TemplateApplication
    TemplateApplication --> QueryGeneration
    QueryGeneration --> DataSplitting
    DataSplitting --> Dataset[(TempLAMA<br/>Dataset)]
```

Sources:
- [language/templama/README.md]()
- [language/templama/sling2facts.py]()
- [language/templama/templama.py]()

### Data Extraction Process

1. **SLING Extraction**: Uses the SLING framework to extract facts from Wikidata with temporal qualifiers.
2. **Temporal Fact Processing**: Filters and processes facts to extract those with start/end time qualifiers.
3. **Template Application**: Applies natural language templates to facts to create question templates.
4. **Query Generation**: Generates questions for various time points within the valid time range of each fact.
5. **Data Splitting**: Splits data into training, validation, and test sets.

### Query Examples

TempLAMA constructs queries by applying templates to extracted facts. For example:

| Relation | Template | Example Query |
|----------|----------|--------------|
| P54 (member of sports team) | "<subject> plays for <object>." | "Lionel Messi plays for _X_." |
| P39 (position held) | "<subject> holds the position of <object>." | "Angela Merkel holds the position of _X_." |
| P108 (employer) | "<subject> works for <object>." | "Sundar Pichai works for _X_." |

Sources:
- [language/templama/templates.csv]()
- [language/templama/templama.py:384-484]()
- [language/templama/prepare_data.sh]()

## Decontextualization System

The Decontextualization System processes sentences to make them standalone, removing context dependencies while preserving meaning. This helps in creating training data for models that need to work with independent sentences.

### Processing Pipeline

```mermaid
flowchart LR
    subgraph "Decontextualization Pipeline"
        ContextIdentification["Context<br/>Identification"]
        ReferenceResolution["Reference<br/>Resolution"]
        SentenceRewriting["Sentence<br/>Rewriting"]
        Verification["Standalone<br/>Verification"]
    end

    ContextualText["Contextual<br/>Sentences"] --> ContextIdentification
    ContextIdentification --> ReferenceResolution
    ReferenceResolution --> SentenceRewriting
    SentenceRewriting --> Verification
    Verification --> StandaloneText["Standalone<br/>Sentences"]
```

## Utility Components

The language repository includes several utility components that are used across different data processing systems:

### ORQA Operations

The ORQA (Open-Retrieval Question Answering) operations provide utilities for question answering tasks, including answer verification and reader input processing.

```mermaid
flowchart TD
    subgraph "ORQA Operations"
        HasAnswer["HasAnswer<br/>Operation"]
        ReaderInputs["ReaderInputs<br/>Operation"]
    end

    BlocksInputs["Text Blocks"] --> HasAnswer
    AnswerInputs["Answers"] --> HasAnswer
    HasAnswer --> ResultMask["Result Mask"]

    QuestionTokens["Question<br/>Token IDs"] --> ReaderInputs
    BlockTokens["Block<br/>Token IDs"] --> ReaderInputs
    AnswerTokens["Answer<br/>Token IDs"] --> ReaderInputs
    CLSToken["CLS Token ID"] --> ReaderInputs
    SEPToken["SEP Token ID"] --> ReaderInputs
    
    ReaderInputs --> ModelInputs["BERT Model<br/>Inputs"]
```

Sources:
- [language/orqa/ops/orqa_ops.cc]()

### Beam Data Processing

Several components in the language repository use Apache Beam for scalable data processing. The Compositional Structure Learner (CSL) uses Beam for synthetic example generation:

```mermaid
flowchart LR
    subgraph "Beam Data Processing"
        SampleExample["Sample<br/>Examples"]
        Format["Format<br/>Examples"]
        RemoveDuplicates["Remove<br/>Duplicates"]
        Reshuffle["Reshuffle<br/>Data"]
        Write["Write to<br/>Output"]
    end

    Seeds["Random<br/>Seeds"] --> SampleExample
    SampleExample --> Format
    Format --> RemoveDuplicates
    RemoveDuplicates --> Reshuffle
    Reshuffle --> Write
    Write --> OutputTSV["Output<br/>TSV File"]
```

Sources:
- [language/compgen/csl/augment/generate_synthetic_examples_beam.py]()

### BoolQ Utilities

The BoolQ (Boolean Questions) utility operations provide tools for preprocessing boolean question-answering data:

```mermaid
flowchart LR
    subgraph "BoolQ Utilities"
        Lowercase["Lowercase<br/>Operation"]
        BucketByQuantiles["Bucket by<br/>Quantiles"]
    end

    TextInput["Text<br/>Input"] --> Lowercase
    Lowercase --> NormalizedText["Normalized<br/>Text"]

    DataStream["Data<br/>Stream"] --> BucketByQuantiles
    BucketByQuantiles --> BatchedData["Batched<br/>Data"]
```

Sources:
- [language/boolq/utils/ops_test.py]()

## Integration Between Systems

The data processing and task-specific systems in the language repository are designed to work together as part of an integrated pipeline. The following diagram illustrates how these systems interconnect:

```mermaid
flowchart TD
    subgraph "Data Processing Systems"
        FRUIT["FRUIT<br/>Pipeline"]
        XSP["XSP<br/>System"]
        TempLAMA["TempLAMA<br/>System"]
        Decontextualization["Decontextualization<br/>System"]
    end

    subgraph "Core Models"
        CANINE["CANINE"]
        MentionMemory["MentionMemory"]
        REALM["REALM"]
    end

    subgraph "Evaluation"
        Evaluators["Evaluation<br/>Frameworks"]
    end

    FRUIT --"Generate edited text"--> MentionMemory
    XSP --"SQL conversion"--> Evaluators
    TempLAMA --"Temporal knowledge"--> REALM
    TempLAMA --"Temporal queries"--> Evaluators
    Decontextualization --"Standalone sentences"--> CANINE

    ORQA["ORQA<br/>Operations"] --"Reader inputs"--> REALM
    BeamUtils["Beam<br/>Utilities"] --"Data processing"--> FRUIT
    BeamUtils --"Example generation"--> XSP
```

Sources:
- [language/canine/README.md]()
- [language/fruit/README_PIPELINE.md]()
- [language/xsp/data_preprocessing/abstract_sql_converters.py]()
- [language/templama/README.md]()
- [language/orqa/ops/orqa_ops.cc]()

## Summary

The data processing and task-specific systems in the language repository provide essential functionalities for preparing data, creating specialized datasets, and implementing task-specific NLP applications. These systems work alongside the core language models and evaluation frameworks to enable a wide range of language understanding and generation capabilities.

The key systems include:

1. **FRUIT**: Pipeline for processing Wikipedia edits to create training data for text updating models
2. **XSP**: System for translating natural language to SQL queries across multiple datasets
3. **TempLAMA**: Framework for evaluating temporal knowledge in language models
4. **Decontextualization**: System for making sentences standalone without context dependencies

These systems are complemented by utility components like ORQA operations, Beam data processing utilities, and domain-specific preprocessing tools.

---

# Page: FRUIT - Wikipedia Editing Pipeline

# FRUIT - Wikipedia Editing Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [language/boolq/utils/ops_test.py](language/boolq/utils/ops_test.py)
- [language/compgen/csl/augment/generate_synthetic_examples_beam.py](language/compgen/csl/augment/generate_synthetic_examples_beam.py)
- [language/fruit/README_PIPELINE.md](language/fruit/README_PIPELINE.md)
- [language/fruit/__init__.py](language/fruit/__init__.py)
- [language/fruit/requirements.txt](language/fruit/requirements.txt)
- [language/fruit/scripts/__init__.py](language/fruit/scripts/__init__.py)
- [language/orqa/ops/orqa_ops.cc](language/orqa/ops/orqa_ops.cc)

</details>



## Purpose and Scope

This document describes FRUIT (Wikipedia Editing Pipeline), a data collection and processing system designed to produce distantly supervised annotations from pairs of Wikipedia snapshots. The pipeline transforms Wikipedia XML dumps into structured data suitable for training text generation models that can perform factual updates to documents. FRUIT is primarily designed for processing Wikipedia data but can be adapted for other data sources with modifications.

For information about using FRUIT data for training generation models, see [Data Processing and Task-Specific Systems](#4).

Sources: [language/fruit/README_PIPELINE.md:1-4]()

## System Overview

FRUIT processes pairs of Wikipedia snapshots (XML dumps) to extract article text that has been updated between versions, along with the entity mentions associated with those changes. The system uses Apache Beam to enable distributed processing of large Wikipedia dumps.

### Architecture Diagram

```mermaid
flowchart TD
    subgraph "FRUIT Pipeline Architecture"
        XML1["Wikipedia XML Dump\n(Source)"] --> Convert1["Convert to JSONL"]
        XML2["Wikipedia XML Dump\n(Target)"] --> Convert2["Convert to JSONL"]
        
        Convert1 --> Redirect1["Extract Redirects\nTable"]
        Convert2 --> Redirect2["Extract Redirects\nTable"]
        
        JSONL1["Source JSONL"] --> ProcessSnapshots
        JSONL2["Target JSONL"] --> ProcessSnapshots
        Redirect1 --> ProcessSnapshots
        Redirect2 --> ProcessSnapshots
        
        ProcessSnapshots["Process Snapshot Pair"] --> Filter["Filter for Generation"]
        Filter --> Convert["Convert to TFRecords"]
        
        Convert --> Output["Training Data\n(TFRecords)"]
    end
```

Sources: [language/fruit/README_PIPELINE.md:7-15](), [language/fruit/README_PIPELINE.md:18-33]()

### Integration with Other Systems

```mermaid
flowchart LR
    subgraph "Data Processing Pipeline"
        FRUIT["FRUIT Pipeline"]
    end
    
    subgraph "Downstream Tasks"
        EdiT5["EdiT5 Model"]
        DiffQG["Differential\nQuestion Generation"]
    end
    
    subgraph "Data Formats"
        FullGen["Full Generation"]
        Diff["Diff Generation"]
        Controllable["Controllable Editing"]
    end
    
    FRUIT --> FullGen
    FRUIT --> Diff
    FRUIT --> Controllable
    
    Diff --> EdiT5
    FRUIT --> DiffQG
```

Sources: [language/fruit/README_PIPELINE.md:97-114]()

## Pipeline Components

FRUIT consists of a sequence of data processing steps, each implemented as a separate script in the `language/fruit/scripts/` directory.

### 1. Convert XML to JSONL

**Script**: `run_convert_to_jsonl.py`

Converts Wikipedia XML dumps to JSONL format for easier processing with Apache Beam. This step must be run separately on both source and target Wikipedia dumps.

### 2. Extract Redirects

**Script**: `run_redirect_table_pipeline.py`

Extracts redirect tables from Wikipedia dumps to ensure accurate entity resolution from wikilinks. This step generates TSV files containing redirect information and must be run separately on both source and target dumps.

### 3. Process Snapshot Pair

**Script**: `run_process_snapshot_pipeline.py`

This core component processes the pair of snapshots to:
- Extract updated article text
- Identify entity mentions
- Compare source and target versions
- Extract changes between versions

### 4. Filter for Generation

**Script**: `run_filter_for_generation_pipeline.py`

Applies operations to:
- Adjust text length
- Filter out unwanted data
- Prepare the data for tokenization

### 5. Convert to TFRecords

**Script**: `run_to_tfrecords_pipeline.py`

Prepares the data for model training by:
- Tokenizing the text
- Inserting sentinel and control tokens
- Converting to diff format if requested
- Creating TFRecord files for model training

Sources: [language/fruit/README_PIPELINE.md:7-15]()

## Data Preparation Options

FRUIT supports various data preparation strategies through configurable options:

### Task Types

| Task Type | Description |
|-----------|-------------|
| `fullgen` | Generate all output text |
| `diff` | Generate only the edits |
| `controllable` | Insert control codes in the input identifying where to make edits |

### Delimiter Types

| Delimiter Type | Description |
|----------------|-------------|
| `text` | Delimit input sentences and evidence using textual delimiters (e.g., [0], [1], (2), (3), etc.) |
| `extra_id` | Delimit input sentences and evidence using unique tokens in the model vocabulary |

### Evidence Marker Types

| Evidence Marker Type | Description |
|----------------------|-------------|
| `empty` | Do not add information about which evidence produced an edit |
| `reference` | Insert reference tokens before each edit indicating which evidence was used |

Sources: [language/fruit/README_PIPELINE.md:97-126]()

## Usage Guide

### Requirements

To run the FRUIT pipeline, you need:
- Python 3.7+
- Apache Beam
- Dependencies listed in `requirements.txt`

A Python virtual environment can be set up using:

```bash
conda create --name fruit python=3.7
conda activate fruit
pip install -r language/fruit/requirements.txt
```

Sources: [language/fruit/requirements.txt:1-118](), [language/fruit/README_PIPELINE.md:24-29]()

### Example Workflow

The following steps illustrate how to process English Wikipedia snapshots:

1. **Download Wikipedia XML dumps**
   - Current dumps from https://dumps.wikimedia.org/
   - Historic dumps from https://archive.org/
   - File format: `enwiki-YYYYMMDD-pages-articles.xml.bz2`

2. **Convert XML to JSONL**
   ```bash
   python -m language.fruit.scripts.run_convert_to_jsonl \
    --input_xml enwiki-20181120-pages-articles.xml.bz2 \
    --output_jsonl enwiki-20181120-pages-articles.jsonl
   ```

3. **Extract redirects**
   ```bash
   python -m language.fruit.scripts.run_redirect_table_pipeline \
    --input_jsonl enwiki-20181120-pages-articles.jsonl \
    --output_tsv enwiki-20181120-redirects.tsv
   ```

4. **Process snapshots**
   ```bash
   python -m language.fruit.scripts.run_process_snapshot_pipeline \
    --target_jsonl enwiki-20191120-pages-articles.jsonl \
    --source_jsonl enwiki-20181120-pages-articles.jsonl \
    --output_dir train \
    --notruncate \
    --keep_tables \
    --third_party \
    --use_source_mentions \
    --target_redirects enwiki-20191120-redirects.tsv* \
    --source_redirects enwiki-20181120-redirects.tsv*
   ```

5. **Filter for generation**
   ```bash
   python -m language.fruit.scripts.run_filter_for_generation_pipeline \
    --input_pattern article_pairs.jsonl* \
    --output_pattern article_pairs.update.jsonl \
    --nouse_source_mentions \
    --vocab_model_file "gs://t5-data/vocabs/cc_all.32000.100extra/sentencepiece.model"
   ```

6. **Prepare for model training**
   ```bash
   python -m language.fruit.scripts.run_to_tfrecords_pipeline \
    --input_pattern train/article_pairs.jsonl* \
    --output_pattern train/article_pairs.update.diff.all.reference.tfrecords \
    --task diff \
    --delimiter_type text \
    --evidence_marker_type reference \
    --noinclude_source \
    --include_evidence \
    --include_distractors \
    --vocab_model_file "gs://t5-data/vocabs/cc_all.32000.100extra/sentencepiece.model"
   ```

Sources: [language/fruit/README_PIPELINE.md:36-127]()

## Processing Non-Wikipedia Data

While FRUIT is primarily designed for Wikipedia data, it can be adapted to other data sources:

- For other Wikipedia languages: Modify the tokenizer in `beam_pipelines.py`
- For non-Wikipedia data: Format the data to match the output of `run_convert_to_jsonl.py` and possibly modify the `process_snapshot_pipeline` routine

Sources: [language/fruit/README_PIPELINE.md:129-133]()

## Implementation Details

### Data Processing Architecture

```mermaid
flowchart TD
    subgraph "Pipeline Execution Framework"
        Pipeline["Apache Beam Pipeline"]
        DirectRunner["DirectRunner\n(Local Processing)"]
        DataflowRunner["DataflowRunner\n(Distributed Processing)"]
        Pipeline --> DirectRunner
        Pipeline --> DataflowRunner
    end
    
    subgraph "Data Transformation Steps"
        XMLParser["XML Parser"]
        JSONLConverter["JSONL Converter"]
        RedirectExtractor["Redirect Extractor"]
        TextComparator["Text Comparator"]
        EntityResolver["Entity Resolver"]
        Tokenizer["SentencePiece Tokenizer"]
        TFRecordWriter["TFRecord Writer"]
    end
    
    XMLParser --> JSONLConverter
    JSONLConverter --> RedirectExtractor
    JSONLConverter --> TextComparator
    RedirectExtractor --> EntityResolver
    TextComparator --> EntityResolver
    EntityResolver --> Tokenizer
    Tokenizer --> TFRecordWriter
```

Sources: [language/fruit/README_PIPELINE.md:5-6](), [language/fruit/README_PIPELINE.md:19-21]()

## Example Data Output

The following table illustrates the structure of the processed data after running the complete pipeline:

| Field | Description |
|-------|-------------|
| `source_text` | Original text before updates |
| `target_text` | Updated text after changes |
| `entity_mentions` | List of entity mentions extracted from the text |
| `edit_spans` | Locations and content of edits |
| `evidence` | External information related to the edits |
| `distractors` | Information not related to the edits (for training robust models) |

## Conclusion

FRUIT provides a comprehensive pipeline for processing Wikipedia snapshots to create training data for text generation models focused on document updating tasks. The system is configurable to produce various formats of training data, including full generation, differential editing, and controllable generation, making it adaptable to different model architectures and research goals.

---

# Page: XSP - Natural Language to SQL

# XSP - Natural Language to SQL

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [language/nql/nql/dataset.py](language/nql/nql/dataset.py)
- [language/nql/nql/util.py](language/nql/nql/util.py)
- [language/nql/nql/util_test.py](language/nql/nql/util_test.py)
- [language/xsp/data_preprocessing/abstract_sql_converters.py](language/xsp/data_preprocessing/abstract_sql_converters.py)
- [language/xsp/data_preprocessing/convert_to_examples.py](language/xsp/data_preprocessing/convert_to_examples.py)
- [language/xsp/data_preprocessing/schema_utils.py](language/xsp/data_preprocessing/schema_utils.py)
- [language/xsp/data_preprocessing/spider_preprocessing.py](language/xsp/data_preprocessing/spider_preprocessing.py)
- [language/xsp/data_preprocessing/sql_parsing.py](language/xsp/data_preprocessing/sql_parsing.py)
- [language/xsp/data_preprocessing/wikisql_preprocessing.py](language/xsp/data_preprocessing/wikisql_preprocessing.py)
- [language/xsp/evaluation/convert_preds_for_spider_eval.py](language/xsp/evaluation/convert_preds_for_spider_eval.py)
- [language/xsp/evaluation/official_evaluation.py](language/xsp/evaluation/official_evaluation.py)
- [language/xsp/evaluation/restore_from_asql.py](language/xsp/evaluation/restore_from_asql.py)
- [language/xsp/model/embeddings.py](language/xsp/model/embeddings.py)
- [language/xsp/model/model_builder.py](language/xsp/model/model_builder.py)
- [language/xsp/model/run_inference.py](language/xsp/model/run_inference.py)
- [language/xsp/model/transformer.py](language/xsp/model/transformer.py)
- [language/xsp/training/train_model.py](language/xsp/training/train_model.py)

</details>



## Purpose and Scope

XSP is a natural language to SQL translation system that converts user questions in natural language to executable SQL queries. This document covers the architecture, data preprocessing, model components, training, and evaluation methods used in the XSP system. The system supports multiple datasets including Spider and WikiSQL, and employs a transformer-based neural architecture with specialized mechanisms for handling database schemas.

For information about related neural query systems, see [Neural Query Language (NQL)](#5.3).

## System Architecture

### High-Level Architecture

```mermaid
graph TD
    subgraph "Input Processing"
        NL["Natural Language Question"] --> Tokenization
        Schema["Database Schema"] --> SchemaProcessing["Schema Processing"]
        Tokenization --> InputEmbeddings["Input Embeddings"]
        SchemaProcessing --> SchemaEntities["Table & Column Entities"]
        SchemaEntities --> InputEmbeddings
    end
    
    subgraph "Model Components"
        InputEmbeddings --> Encoder["BERT-based Encoder"]
        Encoder --> Transformer["Transformer Decoder"]
        Transformer --> ActionGenerator["SQL Action Generator"]
    end
    
    subgraph "Output Processing"
        ActionGenerator --> Actions["SQL Actions"]
        Actions --> SQLGenerator["SQL Query Generator"]
        SQLGenerator --> AbstractSQL["Abstract SQL Query"]
        AbstractSQL --> FromRestoration["FROM Clause Restoration"]
        FromRestoration --> FinalSQL["Executable SQL Query"]
    end
    
    subgraph "Evaluation"
        FinalSQL --> Executor["SQL Executor"]
        Executor --> Results["Query Results"]
        Results --> Evaluator["Evaluation Metrics"]
    end
```

Sources: [language/xsp/model/transformer.py:53-161](), [language/xsp/model/model_builder.py:29-87](), [language/xsp/model/run_inference.py:181-258]()

## Data Preprocessing Pipeline

XSP supports multiple datasets with different preprocessing pipelines tailored to each format:

```mermaid
graph LR
    subgraph "Data Sources"
        Spider["Spider Dataset"]
        WikiSQL["WikiSQL Dataset"]
        Michigan["Michigan Datasets"]
    end
    
    subgraph "Preprocessing"
        Schema["Schema Processing"]
        NLProcessing["NL Query Processing"]
        SQLProcessing["SQL Query Processing"]
        Schema --> SchemaEntities["Table & Column Entities"]
        NLProcessing --> Tokenization["BERT Tokenization"]
        SQLProcessing --> AbstractSQL["Abstract SQL Generation"]
        SQLProcessing --> SQLActions["SQL Action Sequence"]
    end
    
    subgraph "Example Generation"
        SchemaEntities --> NLToSQLExample["NLToSQLExample"]
        Tokenization --> NLToSQLExample
        SQLActions --> NLToSQLExample
        NLToSQLExample --> TFRecord["TFRecord Examples"]
    end
    
    Spider --> Schema
    Spider --> NLProcessing
    Spider --> SQLProcessing
    WikiSQL --> Schema
    WikiSQL --> NLProcessing
    WikiSQL --> SQLProcessing
    Michigan --> Schema
    Michigan --> NLProcessing
    Michigan --> SQLProcessing
    
    TFRecord --> Training["Training Pipeline"]
```

Sources: [language/xsp/data_preprocessing/convert_to_examples.py:74-241](), [language/xsp/data_preprocessing/spider_preprocessing.py:83-132](), [language/xsp/data_preprocessing/wikisql_preprocessing.py:55-121]()

### Database Schema Representation

The schema for each database is processed into a structured format that the model can use. Each table is represented by a `DatabaseTable` object that contains:

- Original table name
- Tokenized table name wordpieces
- List of column objects
- Matching information to the utterance

Each column is represented by a `TableColumn` object containing:

- Original column name
- Tokenized column name wordpieces
- Column type (text, number, etc.)
- Table name reference
- Foreign key information
- Matching information to the utterance

Sources: [language/xsp/data_preprocessing/schema_utils.py:28-189]()

### SQL Action Representation

The system converts SQL queries into sequences of actions that the model learns to predict:

```mermaid
graph TD
    subgraph "SQL Action Types"
        Generate["Generate SQL Token"]
        CopyTable["Copy Table Name"]
        CopyColumn["Copy Column Name"]
        CopyUtterance["Copy Value from Utterance"]
    end
    
    subgraph "Example"
        Query["SELECT name FROM students WHERE age > 18"]
        Query --> |"Generate"| SELECT["SELECT"]
        Query --> |"Copy Column"| name["name"]
        Query --> |"Generate"| FROM["FROM"]
        Query --> |"Copy Table"| students["students"]
        Query --> |"Generate"| WHERE["WHERE"]
        Query --> |"Copy Column"| age["age"]
        Query --> |"Generate"| Operator[">"]
        Query --> |"Generate or Copy"| Value["18"]
    end
```

Sources: [language/xsp/data_preprocessing/sql_parsing.py:406-502](), [language/xsp/data_preprocessing/abstract_sql_converters.py:166-197]()

## Model Architecture

XSP uses a transformer-based architecture with specialized components for translating natural language to SQL:

```mermaid
graph TD
    subgraph "Input Encoding"
        NL["Natural Language"] --> BERT["BERT Encoder"]
        Schema["Database Schema"] --> BERT
        BERT --> EncoderOutput["Encoder Representations"]
    end
    
    subgraph "SQL Decoding"
        EncoderOutput --> DecoderLayer1["Decoder Self-Attention"]
        DecoderLayer1 --> DecoderLayer2["Encoder-Decoder Attention"]
        DecoderLayer2 --> DecoderLayer3["Feed-Forward Layer"]
        DecoderLayer3 --> DecoderOutput["Decoder Output"]
    end
    
    subgraph "Action Generation"
        DecoderOutput --> GenerateLogits["Generation Logits"]
        DecoderOutput --> CopyLogits["Copy Logits"]
        EncoderOutput --> CopyLogits
        GenerateLogits --> ActionSelection["Action Selection"]
        CopyLogits --> ActionSelection
        ActionSelection --> Actions["SQL Actions"]
    end
```

Sources: [language/xsp/model/transformer.py:40-161](), [language/xsp/model/transformer.py:361-457]()

### Input Embeddings

The input to the model consists of:
1. Natural language question tokenized with BERT tokenizer
2. Database schema elements (tables and columns)
3. Optional features like foreign key relationships

These inputs are encoded using a BERT-based encoder to create contextualized embeddings.

Sources: [language/xsp/model/embeddings.py:94-133]()

### Decoder Architecture

The decoder follows a standard transformer architecture with:
1. Self-attention over previously generated tokens
2. Cross-attention over the encoded input
3. Feed-forward neural networks

A key feature is the ability to either generate tokens from a fixed vocabulary or copy elements from the input (schema entities or values from the question).

Sources: [language/xsp/model/transformer.py:202-313]()

## Training Process

The training process involves:

1. Converting natural language questions and SQL queries to examples
2. Creating TFRecord files for efficient training
3. Training the transformer model with appropriate loss functions

```mermaid
graph TD
    subgraph "Training Data Preparation"
        Examples["NLToSQLExamples"] --> TFRecords["TFRecord Files"]
        TFRecords --> BatchGeneration["Batch Generation"]
    end
    
    subgraph "Training Loop"
        BatchGeneration --> ForwardPass["Model Forward Pass"]
        ForwardPass --> Loss["Cross-Entropy Loss"]
        Loss --> Backprop["Backpropagation"]
        Backprop --> UpdateWeights["Update Weights"]
        UpdateWeights --> NextBatch["Next Batch"]
        NextBatch --> ForwardPass
    end
    
    subgraph "Checkpointing"
        UpdateWeights --> SaveCheckpoint["Save Checkpoint"]
        SaveCheckpoint --> EvalMetrics["Evaluation Metrics"]
    end
```

Sources: [language/xsp/training/train_model.py:140-148](), [language/xsp/model/model_builder.py:121-153]()

## Inference

During inference, the model generates a sequence of SQL actions that are then converted to an executable SQL query.

```mermaid
graph TD
    subgraph "Inference Pipeline"
        NL["Natural Language Question"] --> ProcessQuery["Process Query"]
        Schema["Database Schema"] --> ProcessSchema["Process Schema"]
        ProcessQuery --> EncoderInput["Encoder Input"]
        ProcessSchema --> EncoderInput
        EncoderInput --> Model["XSP Model"]
        Model --> BeamSearch["Beam Search Decoding"]
        BeamSearch --> Actions["SQL Actions"]
        Actions --> AbstractSQL["Abstract SQL"]
        AbstractSQL --> RestoreFromClause["Restore FROM Clause"]
        RestoreFromClause --> ExecutableSQL["Executable SQL"]
    end
```

Sources: [language/xsp/model/run_inference.py:235-258](), [language/xsp/evaluation/restore_from_asql.py:96-122]()

### Abstract SQL and FROM Clause Restoration

One key feature of XSP is its ability to generate "abstract SQL" with under-specified FROM clauses, which are then restored in a post-processing step. This approach:

1. Simplifies the learning task for the model
2. Allows the model to focus on the core SQL operations
3. Uses schema information to restore the appropriate table references

Sources: [language/xsp/evaluation/restore_from_asql.py:106-117](), [language/xsp/data_preprocessing/abstract_sql_converters.py:696-712]()

## Evaluation

XSP evaluates generated SQL queries using several metrics:

| Metric | Description |
|--------|-------------|
| String Accuracy | Exact match between predicted and gold SQL strings |
| Execution Accuracy | Whether the predicted SQL produces the same result as gold |
| Column F1 | F1 score of column mentions in predicted vs. gold SQL |
| Table F1 | F1 score of table mentions in predicted vs. gold SQL |
| Precision | Proportion of non-empty predicted result tables that match gold |
| Recall | Proportion of non-empty gold result tables matched by prediction |

### Evaluation Process

```mermaid
graph TD
    subgraph "Evaluation Pipeline"
        Predictions["Model Predictions"] --> ExecuteQueries["Execute Queries"]
        GoldSQL["Gold SQL Queries"] --> ExecuteQueries
        ExecuteQueries --> CompareResults["Compare Results"]
        CompareResults --> Metrics["Compute Metrics"]
        Metrics --> ReportResults["Report Results"]
    end
    
    subgraph "SQL Execution"
        ExecuteQueries --> EmptyDB["Empty Database"]
        ExecuteQueries --> FullDB["Full Database"]
        EmptyDB --> SyntaxCheck["Syntax Check"]
        SyntaxCheck --> FullExecution["Full Execution"]
        FullDB --> FullExecution
        FullExecution --> ResultTables["Result Tables"]
    end
```

Sources: [language/xsp/evaluation/official_evaluation.py:294-516]()

### Error Analysis

The evaluation framework categorizes errors into:

1. Schema errors (e.g., no such table, no such column)
2. Syntax errors (e.g., bad syntax, unrecognized token)
3. Timeouts (queries that take too long to execute)
4. Conversion errors (failures in post-processing)

Sources: [language/xsp/evaluation/official_evaluation.py:353-379](), [language/xsp/evaluation/official_evaluation.py:507-515]()

## Supported Datasets

XSP supports several natural language to SQL datasets:

| Dataset | Description | Special Handling |
|---------|-------------|-----------------|
| Spider | Multi-domain, complex SQL | Schema linking, JOIN handling |
| WikiSQL | Single-table SQL queries | Simplified schema representation |
| Michigan | Collection of datasets (ATIS, GeoQuery, etc.) | Custom schema processors |

Sources: [language/xsp/data_preprocessing/convert_to_examples.py:77-241]()

## Integration with Other Systems

XSP is designed to work as a standalone natural language to SQL translation system, but it can be integrated with other components in the language repository:

```mermaid
graph TD
    subgraph "Related Systems"
        NQL["Neural Query Language"]
        CANINE["CANINE Character Encoder"]
        ToTTo["Table-to-Text Generation"]
    end
    
    subgraph "XSP System"
        NLProcess["NL Processing"]
        SchemaProcess["Schema Processing"]
        SQLModel["SQL Generation Model"]
        Evaluation["SQL Evaluation"]
    end
    
    NQL --> |"Knowledge representation"| XSP
    CANINE --> |"Optional character encoding"| NLProcess
    XSP --> |"Table data"| ToTTo
```

Sources: [language/nql/nql/util.py:30-142](), [language/nql/nql/dataset.py:15-246]()

## Conclusion

XSP provides a comprehensive solution for translating natural language questions into SQL queries. Its transformer-based architecture with specialized mechanisms for handling database schemas and SQL syntax makes it effective for various datasets and domains. The system's modular design allows for flexible preprocessing of different dataset formats and detailed evaluation of SQL generation quality.

---

# Page: TempLAMA - Temporal Knowledge Evaluation

# TempLAMA - Temporal Knowledge Evaluation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [language/canine/README.md](language/canine/README.md)
- [language/canine/bert_modeling.py](language/canine/bert_modeling.py)
- [language/canine/bert_optimization.py](language/canine/bert_optimization.py)
- [language/canine/tydiqa/README.md](language/canine/tydiqa/README.md)
- [language/templama/README.md](language/templama/README.md)
- [language/templama/install.sh](language/templama/install.sh)
- [language/templama/prepare_data.sh](language/templama/prepare_data.sh)
- [language/templama/sling2facts.py](language/templama/sling2facts.py)
- [language/templama/templama.py](language/templama/templama.py)
- [language/templama/templates.csv](language/templama/templates.csv)

</details>



TempLAMA is a dataset and evaluation framework for assessing how well language models capture and maintain temporal knowledge. Unlike traditional knowledge evaluation benchmarks, TempLAMA specifically focuses on facts that change over time, providing a way to evaluate whether models can accurately represent the temporal dimension of knowledge.

## 1. Overview and Purpose

TempLAMA provides a systematic way to evaluate language models' ability to answer questions about facts that are time-dependent. For example, facts such as "Who is the president of the United States?" have different correct answers depending on when the question is asked.

The dataset consists of template-based queries with timestamps, allowing for evaluating models against facts that were true at specific points in time. TempLAMA specifically targets relations that frequently change over time, such as employment, political positions, team memberships, and organizational leadership.

Sources: [language/templama/README.md:1-11]()

## 2. Dataset Construction Process

TempLAMA is built using Wikidata as its knowledge source, processed through SLING (a natural language frame semantics parser and knowledge base). The construction process involves several key steps:

```mermaid
flowchart TD
    A["Wikidata KB<br/>(via SLING)"] --> B["Extract Facts<br/>(sling2facts.py)"]
    B --> C["Filter Facts<br/>(Temporal qualifiers only)"]
    C --> D["Apply Templates<br/>(templates.csv)"]
    D --> E["Generate Queries<br/>(templama.py)"]
    E --> F1["Training Set"]
    E --> F2["Validation Set"]
    E --> F3["Test Set"]
    G["Templates for<br/>Relations"] --> D
```

### 2.1 Setting Up Prerequisites

Before constructing the dataset, SLING must be installed and the appropriate Wikidata dumps downloaded. The `install.sh` script automates this process:

```bash
bash install.sh <path_to_store_sling>
```

This script:
1. Installs SLING via pip
2. Downloads the necessary Wikidata KB and English Wikipedia mapping files

Sources: [language/templama/install.sh:16-25](), [language/templama/README.md:13-21]()

### 2.2 Extracting Facts with Temporal Qualifiers

The first main processing step uses `sling2facts.py` to extract facts from the Wikidata knowledge base that have temporal qualifiers:

```mermaid
flowchart LR
    A["Wikidata KB<br/>(SLING format)"] --> B["SlingExtractor<br/>(sling2facts.py)"]
    B --> C["Filter Facts<br/>(keep only date qualifiers)"]
    C --> D["Extract Triples<br/>(relation, subject, object)"]
    D --> E["Add Temporal Qualifiers<br/>(P580=start_time, P582=end_time)"]
    E --> F["Filtered Facts File<br/>(kb.cfacts)"]
```

The extraction process specifically focuses on facts with date qualifiers that indicate when relations began (`P580`) and ended (`P582`). The code applies various filtering options to keep only the relevant facts.

Sources: [language/templama/sling2facts.py:15-101](), [language/templama/prepare_data.sh:25-42]()

### 2.3 Query Generation

After extracting facts with temporal qualifiers, the `templama.py` script creates natural language queries using templates from `templates.csv`:

```mermaid
flowchart TD
    A["Filtered Facts<br/>(kb.cfacts)"] --> B["Load Facts<br/>(read_facts)"]
    C["Templates<br/>(templates.csv)"] --> D["Load Templates<br/>(read_templates)"]
    E["SLING KB & Mappings"] --> F["Load Entity Names<br/>(load_sling_mappings)"]
    B --> G["Create Queries<br/>(create_queries)"]
    D --> G
    F --> G
    G --> H["Split by Date & Subject"]
    H --> I1["Train Queries"]
    H --> I2["Validation Queries"]
    H --> I3["Test Queries"]
    I1 --> J1["JSON Format"]
    I2 --> J2["JSON Format"]
    I3 --> J3["JSON Format"]
    I1 --> K1["TFRecord Format"]
    I2 --> K2["TFRecord Format"]
    I3 --> K3["TFRecord Format"]
```

Each query is constructed by:
1. Taking a subject-relation-object triple with temporal qualifiers
2. Applying a natural language template for the relation
3. Replacing the object with a placeholder, creating a query where the model must predict the missing object
4. Associating the query with a specific year

Sources: [language/templama/templama.py:15-34](), [language/templama/templama.py:430-498]()

## 3. TempLAMA Templates and Relations

TempLAMA focuses on specific relations where the objects typically change over time. The following relations are included in the dataset:

| Wikidata ID | Relation | Template |
|-------------|----------|----------|
| P54 | member of sports team | `<subject> plays for <object>.` |
| P39 | position held | `<subject> holds the position of <object>.` |
| P108 | employer | `<subject> works for <object>.` |
| P102 | political party | `<subject> is a member of the <object>.` |
| P286 | head coach | `<object> is the head coach of <subject>.` |
| P69 | educated at | `<subject> attended <object>.` |
| P488 | chairperson | `<object> is the chair of <subject>.` |
| P6 | head of government | `<object> is the head of the government of <subject>.` |
| P127 | owned by | `<subject> is owned by <object>.` |

These templates convert knowledge base triples into natural language queries where the model must predict the object.

Sources: [language/templama/templates.csv:1-11](), [language/templama/templama.py:252-265]()

## 4. Data Format and Organization

### 4.1 Query Structure

Each TempLAMA query is represented as a JSON object with the following fields:

```mermaid
classDiagram
    class TempLAMAQuery {
        query: String
        answer: EntityObject
        date: String
        id: String
        most_frequent_answer: EntityObject
        most_recent_answer: EntityObject
        relation: String
    }
    
    class EntityObject {
        wikidata_id: String
        name: String
    }
    
    TempLAMAQuery -- EntityObject
```

The fields have the following meanings:
- `query`: Natural language query with a placeholder (`_X_`) for the object
- `answer`: The correct entity for the given date
- `date`: The year for which this fact is valid
- `id`: Unique identifier (subject_relation_year)
- `most_frequent_answer`: The most common object across all years for this subject-relation pair
- `most_recent_answer`: The object from the most recent year for this subject-relation pair
- `relation`: Wikidata relation ID (e.g., "P54")

Sources: [language/templama/templama.py:441-456](), [language/templama/templama.py:327-362]()

### 4.2 Dataset Splits

The dataset is divided into three splits:
- Training set (20% of queries by default)
- Validation set (10% of queries by default)
- Test set (70% of queries by default)

The splits are created based on subjects, not individual queries, meaning all queries about a specific subject are in the same split.

Sources: [language/templama/templama.py:71-73](), [language/templama/templama.py:437-469]()

## 5. Example Data Processing Flow

The following example illustrates how TempLAMA processes a Wikidata fact into a temporal evaluation query:

```mermaid
flowchart TD
    A["Wikidata Fact:<br/>P6[head of government] Q30[United States] Q11571[Joe Biden]<br/>P580=20210120 (start date)"] --> B["Apply Template:<br/>'<object> is the head of the government of <subject>'"]
    B --> C["Replace Subject:<br/>'<object> is the head of the government of United States'"]
    C --> D["Create Query with Placeholder:<br/>'_X_ is the head of the government of United States'"]
    D --> E["Associate with Date:<br/>date=2022"]
    E --> F["Final Query Object:<br/>{<br/>  'query': '_X_ is the head of the government of United States',<br/>  'answer': {'wikidata_id': 'Q11571', 'name': 'Joe Biden'},<br/>  'date': '2022',<br/>  'id': 'Q30_P6_2022',<br/>  'relation': 'P6'<br/>}"]
```

This example shows how a temporal fact about the US presidency is converted into a query that can be used to evaluate language models' knowledge of who was president in 2022.

Sources: [language/templama/templama.py:385-395](), [language/templama/templama.py:441-456]()

## 6. Implementation Details

### 6.1 Temporal Range Handling

TempLAMA handles temporal information through start dates (`P580`) and end dates (`P582`) from Wikidata. Facts without explicit end dates are assumed to continue to the present.

The code uses datetime parsing to handle different date formats from Wikidata:
- 4-digit format (YYYY) for year only
- 6-digit format (YYYYMM) for year and month
- 8-digit format (YYYYMMDD) for full dates

Sources: [language/templama/templama.py:112-137](), [language/templama/sling2facts.py:406-421]()

### 6.2 Entity Selection Process

For each year, TempLAMA selects the most "popular" entity as the correct answer when multiple valid entities exist for a subject-relation pair. Popularity is determined by the number of facts associated with an entity in Wikidata.

The code also handles multiple consecutive facts with the same object by merging them into a single fact with a broader date range.

Sources: [language/templama/templama.py:293-323](), [language/templama/templama.py:410-419]()

## 7. Accessing the Dataset

The TempLAMA dataset is available for direct download through Google Cloud Storage:

```
https://storage.googleapis.com/gresearch/templama/train.json
https://storage.googleapis.com/gresearch/templama/val.json
https://storage.googleapis.com/gresearch/templama/test.json
```

Alternatively, you can construct the dataset yourself using the provided scripts:

```bash
bash prepare_data.sh <path_to_sling> <path_to_store_templama>
```

Sources: [language/templama/README.md:5-11](), [language/templama/README.md:23-29]()

## 8. Integration with Evaluation Systems

TempLAMA can be used to evaluate various language models, from traditional NLP models to more recent large language models. To use TempLAMA for evaluation:

1. Load the appropriate dataset split (train, validation, or test)
2. For each query, use your model to predict the missing object
3. Compare the prediction with the ground truth answer
4. Optionally, compare with baselines like "most_frequent_answer" and "most_recent_answer"

TempLAMA particularly helps in assessing how well models handle temporal dynamics in their knowledge representations, which is critical for keeping factual knowledge up-to-date.

Sources: [language/templama/README.md:1-4](), [language/templama/templama.py:441-456]()

---

# Page: Decontextualization System

# Decontextualization System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [language/common/utils/tensor_utils.py](language/common/utils/tensor_utils.py)
- [language/common/utils/tensor_utils_test.py](language/common/utils/tensor_utils_test.py)
- [language/decontext/README.md](language/decontext/README.md)
- [language/decontext/decontext_util.py](language/decontext/decontext_util.py)
- [language/decontext/decontextualization_demo.ipynb](language/decontext/decontextualization_demo.ipynb)

</details>



## Overview

The Decontextualization System is designed to transform context-dependent sentences into standalone sentences by adding necessary context information. This enables sentences to be understood without their original surrounding text, which is valuable for applications like information extraction, summarization, and question answering.

The system is based on research described in the paper "Decontextualization: Making Sentences Stand-Alone" and uses fine-tuned T5 (Text-to-Text Transfer Transformer) models to perform the transformation.

Sources: [language/decontext/decontextualization_demo.ipynb:19-24](), [language/decontext/README.md:1-4]()

## System Architecture

The following diagram illustrates the main components of the Decontextualization System and their relationships:

```mermaid
graph TD
    subgraph "Decontextualization System"
        InputProcessor["create_input()<br/>Input Formatter"]
        T5Model["T5Model<br/>(Base/3B/11B)"]
        DecontextFn["decontextualize()<br/>Output Processor"]
    end
    
    subgraph "Data Structures"
        DecontextExample["DecontextExample<br/>Context information"]
        DecontextLabel["DecontextLabel<br/>Annotation data"]
    end
    
    subgraph "Utilities"
        LoadUtils["load_example_from_jsonl()<br/>load_predictions()<br/>load_annotations()"]
    end
    
    InputText[/"Page title, section title,<br/>paragraph with target sentence"/] --> InputProcessor
    InputProcessor --> T5Model
    T5Model --> DecontextFn
    DecontextFn --> Output[/"Decontextualized sentence"/]
    
    LoadUtils --> DecontextExample
    LoadUtils --> DecontextLabel
```

Sources: [language/decontext/decontextualization_demo.ipynb:116-125](), [language/decontext/decontext_util.py:22-30]()

## Data Structures

The system defines two primary data structures in `decontext_util.py`:

```mermaid
classDiagram
    class DecontextExample {
        +example_id
        +article_url
        +article_title
        +section_title_list
        +paragraph_text
        +sent_start_byte_offset
        +sent_end_byte_offset
        +annotations
    }
    
    class DecontextLabel {
        +example_id
        +category
        +original_sentence
        +decontextualized_sentence
    }
    
    DecontextExample "1" -- "*" DecontextLabel: contains
```

1. **DecontextExample**: Contains context information and metadata for an example
   - Defined as a namedtuple with fields for example ID, article URL, titles, paragraph text, and sentence offsets

2. **DecontextLabel**: Contains decontextualization results for a sentence
   - Defined as a namedtuple with fields for example ID, category, original and decontextualized sentences

Sources: [language/decontext/decontext_util.py:22-30]()

## Decontextualization Process

The decontextualization process involves several steps:

```mermaid
sequenceDiagram
    participant User
    participant InputFormatter as "create_input()"
    participant T5Model as "T5 Model"
    participant Decoder as "decontextualize()"
    
    User->>InputFormatter: paragraph, target_idx, page_title, section_title
    InputFormatter->>InputFormatter: Extract prefix, target, suffix
    InputFormatter->>InputFormatter: Format with [SEP] tokens
    InputFormatter->>T5Model: "<page_title> [SEP] <section_title> [SEP] <prefix> [SEP] <target> [SEP] <suffix>"
    T5Model->>Decoder: Raw model output (bytes)
    Decoder->>Decoder: Decode UTF-8
    Decoder->>User: "DONE #### <decontextualized_sentence>"
```

Sources: [language/decontext/decontextualization_demo.ipynb:116-125](), [language/decontext/decontextualization_demo.ipynb:190-206]()

## Input Format

The system takes input in a specific format that includes all necessary context elements:

```
<page_title> [SEP] <section_title> [SEP] <preceding_sentences> [SEP] <target_sentence> [SEP] <succeeding_sentences>
```

Any of the fields except for the target sentence may be empty, but all `[SEP]` tokens must be included.

The input is prepared using the `create_input()` function:

```python
def create_input(paragraph, target_sentence_idx, page_title='', section_title=''):
  prefix = ' '.join(paragraph[:target_sentence_idx])
  target = paragraph[target_sentence_idx]
  suffix = ' '.join(paragraph[target_sentence_idx + 1:])
  return ' [SEP] '.join((page_title, section_title, prefix, target, suffix))
```

Sources: [language/decontext/decontextualization_demo.ipynb:36-44](), [language/decontext/decontextualization_demo.ipynb:190-206]()

## Model Implementation

The system uses fine-tuned T5 models available in three sizes:

| Model Size | Description |
|------------|-------------|
| Base | Smallest and fastest, suitable for quick testing |
| 3B | Medium-sized model with a balance of speed and accuracy |
| 11B | Largest and potentially most accurate, but slower on CPU |

The model loading and prediction is handled by these functions:

```python
def load_predict_fn(model_path):
  print("Loading SavedModel in eager mode.")
  imported = tf.saved_model.load(model_path, ["serve"])
  return lambda x: imported.signatures['serving_default'](
      tf.constant(x))['outputs'].numpy()

predict_fn = load_predict_fn(SAVED_MODEL_PATH)

def decontextualize(input):
  return predict_fn([input])[0].decode('utf-8')
```

Sources: [language/decontext/decontextualization_demo.ipynb:116-125]()

## Dataset

The decontextualization dataset contains examples from Wikipedia in JSONL format:

1. **train.jsonl**: 11,290 labeled training examples
2. **dev.jsonl**: 1,945 labeled development examples
3. **test.jsonl**: 1,945 labeled test examples

Each example in the dataset has the following format:

```json
{
  "example_id": 3245252,
  "original_sentence": "It is named after the Roman goddess of love and beauty",
  "page_title": "Venus (planet)",
  "seciton_title": ["Construction"],
  "paragraph_text": "Venus is the second planet from the Sun. It is named after the Roman goddess of love and beauty. As the second-brightest natural object...",
  "sentence_start_byte_offset": 10,
  "sentence_end_byte_offset": 20,
  "article_url": "https://en.wikipedia.org/wiki/Venus",
  "annotations": [...]
}
```

Sources: [language/decontext/README.md:6-10](), [language/decontext/README.md:36-54]()

## Utility Functions

The `decontext_util.py` file provides several utility functions:

1. **load_decontext_label_from_dict**: Reconstructs a `DecontextLabel` from JSON data
2. **load_example_from_jsonl**: Loads examples from a JSONL file into `DecontextExample` structures
3. **load_predictions**: Loads model predictions from a file
4. **load_annotations**: Loads reference annotations from a file

Sources: [language/decontext/decontext_util.py:33-89]()

## Example Usage

Here's an example of using the decontextualization system:

```python
# Define paragraph with multiple sentences
paragraph = [
  "Gagarin was a keen sportsman and played ice hockey as a goalkeeper.",
  "He was also a basketball fan and coached the Saratov Industrial Technical School team, as well as being a referee.",
  "In 1957, while a cadet in flight school, Gagarin met Valentina Goryacheva at the May Day celebrations at the Red Square in Moscow.",
  "She was a medical technician who had graduated from Orenburg Medical School.",
  "They were married on 7 November of the same year, the same day Gagarin graduated from his flight school, and they had two daughters.",
  "Yelena Yurievna Gagarina, born 1959, is an art historian who has worked as the director-general of the Moscow Kremlin Museums since 2001; and Galina Yurievna Gagarina, born 1961, is a professor of economics and the department chair at Plekhanov Russian University of Economics in Moscow."
]

page_title = 'Yuri Gagarin'
section_title = 'Personal Life'
target_sentence_idx = 4  # Zero-based index

# Format input and get decontextualized sentence
input_text = create_input(paragraph, target_sentence_idx, page_title, section_title)
result = decontextualize(input_text)
print(f'Original sentence:         {paragraph[target_sentence_idx]}')
print(f'Decontextualized sentence: {result}')
```

Output:
```
Original sentence:         They were married on 7 November of the same year, the same day Gagarin graduated from his flight school, and they had two daughters.
Decontextualized sentence: DONE #### Yuri Gagarin and Valentina Goryacheva were married on 7 November of the same year, the same day Gagarin graduated from his flight school, and they had two daughters.
```

In this example, the system successfully adds the names "Yuri Gagarin and Valentina Goryacheva" to replace "They", making the sentence standalone.

Sources: [language/decontext/decontextualization_demo.ipynb:171-213]()

## Evaluation

The system includes an evaluation script for measuring decontextualization performance:

```bash
python3 -m language.decontext.eval \
  --annotations=decontext_dev.jsonl \
  --predictions=your_model_predictions.jsonl
```

Sources: [language/decontext/README.md:96-103]()

## Annotation Formats

The dataset contains two types of annotations:

1. **Finely-annotated** (dev.jsonl and test.jsonl):
   ```json
   {
     "original_sentence": "It is named after the Roman goddess of love and beauty.",
     "decontextualized_sentence": "Venus is named after the Roman goddess of love and beauty.",
     "category": "DONE",
     "changes": [{"new": "Venus", "old": {"start_ind": 0, "end_ind": 2}}]
   }
   ```

2. **Coarsely-annotated** (train.jsonl):
   ```json
   {
     "decontextualized_sentence": "Venus is named after the Roman goddess of love and beauty.", 
     "category": "DONE"
   }
   ```

Sources: [language/decontext/README.md:59-69]()

## Integration with Other Systems

The Decontextualization System can be integrated with other NLP pipelines where context-independent sentences are required. It works well as a pre-processing step for:

1. Information extraction systems
2. Question answering systems
3. Summarization systems
4. Knowledge base construction

Sources: [language/decontext/decontextualization_demo.ipynb:19-24]()

---

# Page: Frameworks and Utilities

# Frameworks and Utilities

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [language/casper/utils/top_utils_test.py](language/casper/utils/top_utils_test.py)
- [language/common/utils/exporters.py](language/common/utils/exporters.py)
- [language/compgen/csl/README.md](language/compgen/csl/README.md)
- [language/compgen/csl/demo_geoquery.sh](language/compgen/csl/demo_geoquery.sh)
- [language/compgen/csl/demo_smcalflow.sh](language/compgen/csl/demo_smcalflow.sh)
- [language/compgen/nqg/tasks/mcd_utils.py](language/compgen/nqg/tasks/mcd_utils.py)
- [language/compgen/nqg/tasks/mcd_utils_test.py](language/compgen/nqg/tasks/mcd_utils_test.py)
- [language/compir/dataset_parsers/cfq_parser.py](language/compir/dataset_parsers/cfq_parser.py)
- [language/conpono/evals/classifier_utils.py](language/conpono/evals/classifier_utils.py)
- [language/conpono/evals/race_utils.py](language/conpono/evals/race_utils.py)
- [language/conpono/evals/run_classifier.py](language/conpono/evals/run_classifier.py)
- [language/conpono/evals/run_concat_classifier.py](language/conpono/evals/run_concat_classifier.py)
- [language/conpono/evals/run_finetune_coherence.py](language/conpono/evals/run_finetune_coherence.py)
- [language/conpono/evals/run_hellaswag.py](language/conpono/evals/run_hellaswag.py)
- [language/conpono/evals/run_multichoice.py](language/conpono/evals/run_multichoice.py)
- [language/conpono/evals/run_record.py](language/conpono/evals/run_record.py)
- [language/conpono/evals/run_squad.py](language/conpono/evals/run_squad.py)
- [language/gscan/xattn_model/model/decode.py](language/gscan/xattn_model/model/decode.py)
- [language/gscan/xattn_model/predict.py](language/gscan/xattn_model/predict.py)
- [language/gscan/xattn_model/train.py](language/gscan/xattn_model/train.py)
- [language/gscan/xattn_model/train_utils.py](language/gscan/xattn_model/train_utils.py)
- [language/nql/demos/nell995/nell995.py](language/nql/demos/nell995/nell995.py)
- [language/search_agents/muzero/server.py](language/search_agents/muzero/server.py)

</details>



This page documents the core utility frameworks and helper modules provided by the language repository. These utilities form the foundation for many of the language models and systems by providing reusable components for common tasks across different projects. They include data manipulation utilities, compositional learning frameworks, neural query systems, and training/evaluation helpers.

## Overview

The language repository provides several utility frameworks that serve different purposes but share a common goal: making language model development more efficient through reusable components. These utilities range from data splitting algorithms to complete frameworks for compositional generalization.

```mermaid
flowchart TD
    subgraph "Utility Frameworks"
        MCD["MCD<br/>(Maximizing Compound Divergence)"]
        CSL["CSL<br/>(Compositional Structure Learner)"]
        NQL["NQL<br/>(Neural Query Language)"]
        TEU["Training and Evaluation Utilities"]
    end

    subgraph "Data Processing"
        DataSplit["Data Splitting"]
        GrammarInduction["Grammar Induction"]
        Parsing["Text Parsing"]
    end

    subgraph "Model Operations"
        Training["Model Training"]
        Evaluation["Model Evaluation"]
        Prediction["Model Prediction"]
        Export["Model Export"]
    end

    MCD --> DataSplit
    CSL --> GrammarInduction
    CSL --> DataSplit
    NQL --> Parsing
    TEU --> Training
    TEU --> Evaluation
    TEU --> Prediction
    TEU --> Export
```

Sources: [language/compgen/nqg/tasks/mcd_utils.py:15-467](), [language/compgen/csl/README.md:1-110](), [language/nql/demos/nell995/nell995.py:15-136](), [language/gscan/xattn_model/train_utils.py:15-211]()

## Maximizing Compound Divergence (MCD)

The MCD utilities provide algorithms for improving dataset splitting by maximizing compound divergence between training and test sets. This approach is particularly valuable for evaluating compositional generalization in language models.

### Core Concepts

MCD works with two key concepts:
- **Compounds**: Complex structures built from atomic components (e.g., bigrams formed from unigrams)
- **Atoms**: Basic building blocks (e.g., unigrams or tokens)

The goal is to create data splits where compounds are distributed differently in training and test sets, while ensuring all atoms appear in both sets.

```mermaid
flowchart LR
    subgraph "MCD Process"
        direction TB
        Original["Original Dataset"]
        Balance["1. Balance Atoms"]
        Maximize["2. Maximize Divergence"]
        TrainSet["Training Set"]
        TestSet["Test Set"]
    end

    Original --> Balance
    Balance --> Maximize
    Maximize --> TrainSet
    Maximize --> TestSet

    subgraph "Key Operations"
        direction TB
        ComputeDivergence["compute_divergence()"]
        BalanceAtoms["balance_atoms()"]
        MaximizeDivergence["maximize_divergence()"]
        SwapExamples["swap_examples()"]
    end

    Balance -.-> BalanceAtoms
    Maximize -.-> MaximizeDivergence
    ComputeDivergence -.-> MaximizeDivergence
    BalanceAtoms --> SwapExamples
    MaximizeDivergence --> SwapExamples
```

### Key Functions

- `compute_divergence()`: Calculates compound divergence between two sets using the Chernoff coefficient
- `balance_atoms()`: Ensures all atoms in one set appear in another set
- `maximize_divergence()`: Iteratively swaps examples to increase compound divergence
- `swap_examples()`: Main entry point that combines balancing and maximizing operations

### Usage Example

MCD is typically used by defining custom functions for identifying atoms and compounds in your data, then calling the `swap_examples()` function to create optimized dataset splits.

Sources: [language/compgen/nqg/tasks/mcd_utils.py:15-467](), [language/compgen/nqg/tasks/mcd_utils_test.py:15-100]()

## Compositional Structure Learner (CSL)

The Compositional Structure Learner (CSL) is a framework for improving compositional generalization through latent structure learning and data augmentation. It uses quasi-synchronous Context-Free Grammars (QCFGs) to model correspondences between natural language and structured output.

### CSL Pipeline

```mermaid
flowchart TD
    subgraph "CSL Pipeline"
        direction TB
        Input["Input Data<br/>(TSV Files)"]
        GramInduction["Grammar Induction<br/>(search_main)"]
        Rules["Rules<br/>(QCFG Rules)"]
        ModelTraining["Model Training<br/>(train_model)"]
        Augmentation["Data Augmentation<br/>(generate_synthetic_examples)"]
        SyntheticData["Synthetic Data"]
        MergeTSVs["Merge TSVs<br/>(merge_tsvs)"]
        FinalData["Augmented Dataset"]
    end

    Input --> GramInduction
    GramInduction --> Rules
    Rules --> ModelTraining
    Rules --> Augmentation
    ModelTraining --> Augmentation
    Augmentation --> SyntheticData
    SyntheticData --> MergeTSVs
    Input --> MergeTSVs
    MergeTSVs --> FinalData
```

### Key Components

1. **Grammar Induction**: Learns latent QCFG rules from input-output pairs
2. **Model Training**: Trains a model on these rules to predict which rules to apply
3. **Data Augmentation**: Generates synthetic training examples using the learned rules
4. **Dataset Merging**: Combines original and synthetic examples for training

### Supported Tasks

CSL has been successfully applied to several compositional generalization tasks:
- SCAN (navigational instructions)
- GeoQuery (database queries)
- COGS (semantic parsing)
- SMCalFlow-CS (conversational semantic parsing)

### Example Usage

The repository provides demo scripts for running CSL on different datasets:

```bash
# For GeoQuery
python -m language.compgen.csl.induction.search_main \
  --input ${TRAIN_TSV} \
  --output ${RULES} \
  --config language/compgen/csl/tasks/geoquery/induction_config.json \
  --seed_rules_file ${SEED_RULES_FILE} \
  --target_grammar language/compgen/csl/tasks/geoquery/target_cfg.txt
```

Sources: [language/compgen/csl/README.md:1-110](), [language/compgen/csl/demo_smcalflow.sh:1-116](), [language/compgen/csl/demo_geoquery.sh:1-85]()

## Neural Query Language (NQL)

Neural Query Language (NQL) is a framework that provides a declarative interface for defining neural network components. It bridges symbolic reasoning with neural networks, allowing for the representation of knowledge bases and relational operations as differentiable functions.

### NQL Architecture

```mermaid
flowchart TD
    subgraph "NQL Components"
        direction TB
        Context["NQL Context<br/>(declare_relation, extend_type)"]
        Relations["Relations<br/>(KG Relations)"]
        Variables["Variables<br/>(Relation Variables)"]
        Operations["Operations<br/>(follow, and, or)"]
        Implementation["TensorFlow Implementation"]
    end

    subgraph "Knowledge Graph"
        KG["Knowledge Graph<br/>(load_kg)"]
        EntityTypes["Entity Types"]
        RelationTypes["Relation Types"]
    end

    KG --> Context
    EntityTypes --> Context
    RelationTypes --> Context
    Context --> Relations
    Context --> Variables
    Relations --> Operations
    Variables --> Operations
    Operations --> Implementation
```

### Key Features

- **Declarative query interface**: Express complex relational operations with a query syntax
- **Differentiable operations**: All operations are differentiable, enabling end-to-end training
- **Knowledge graph integration**: Seamlessly load and query knowledge graphs
- **Neural network compatibility**: Integrates with TensorFlow for model building

### Example Usage

NQL is used in the NELL995 demo to define relations and build neural models for knowledge graph reasoning:

```python
# Declare relations in the knowledge graph
context.declare_relation(rel, subj_type, obj_type)

# Load knowledge graph from files
context.load_kg(files=fp)

# Create relation groups
context.construct_relation_group('rel_ent2ent_g', 'entity_t', 'entity_t')

# Use NQL for model predictions
seeds_var = model.declare_nql_variable('seeds', 'entity_t')
```

Sources: [language/nql/demos/nell995/nell995.py:15-385]()

## Training and Evaluation Utilities

The repository provides a comprehensive set of utilities for training, evaluating, and exporting language models. These utilities are framework components that facilitate common machine learning workflows.

### Training and Evaluation Flow

```mermaid
flowchart TD
    subgraph "Training and Evaluation Workflow"
        direction TB
        DataInput["Input Data"]
        TrainLoop["Training Loop<br/>(train_and_evaluate)"]
        Evaluation["Evaluation<br/>(evaluate)"]
        Prediction["Prediction<br/>(predict_and_evaluate)"]
        ModelExport["Model Export<br/>(BestExporter)"]
    end

    subgraph "Key Utilities"
        direction TB
        TrainState["TrainState<br/>(step, optimizer)"]
        GetLR["get_learning_rate()"]
        TrainStep["train_step()"]
        EvalStep["eval_step()"]
        PredictStep["predict_step()"]
        MetricsCalc["compute_metrics()"]
        Checkpoint["Checkpoint Utilities"]
        Exporters["Exporters<br/>(BestSavedModelAndCheckpointExporter)"]
    end

    DataInput --> TrainLoop
    TrainLoop --> Evaluation
    TrainLoop --> ModelExport
    Evaluation --> Prediction

    TrainLoop -.-> TrainState
    TrainLoop -.-> GetLR
    TrainLoop -.-> TrainStep
    Evaluation -.-> EvalStep
    Evaluation -.-> MetricsCalc
    Prediction -.-> PredictStep
    ModelExport -.-> Exporters
    ModelExport -.-> Checkpoint
```

### Key Components

1. **Training Utilities**:
   - `TrainState`: Class for tracking training state (steps and optimizer)
   - `train_step()`: Function for performing a single training step
   - `get_learning_rate()`: Function for computing learning rate schedules

2. **Evaluation Utilities**:
   - `eval_step()`: Function for evaluating model performance
   - `compute_metrics()`: Utility for computing common evaluation metrics
   - `metrics_summary()`: Function for summarizing metrics for logging

3. **Prediction Utilities**:
   - `predict_step()`: Function for model inference
   - `beam_search()`: Implementation of beam search for sequence generation
   - Decoders for generating predictions from model outputs

4. **Export Utilities**:
   - `BestSavedModelAndCheckpointExporter`: Exporter that saves the best models
   - `LatestExporterWithSteps`: Exporter that tracks training steps
   - Utilities for exporting models to various formats

### Beam Search for Sequence Generation

The repository includes an implementation of beam search for generating sequences from language models:

```python
# Key beam search components:
beam_search(inputs, cache, tokens_to_logits, beam_size, alpha, eos_id, max_decode_len)
```

The beam search implementation maintains a beam state that tracks:
- Current sequence indices
- Live sequence log probabilities
- Finished sequence scores
- Candidate sequences (both active and completed)

Sources: [language/gscan/xattn_model/train_utils.py:15-211](), [language/gscan/xattn_model/train.py:15-239](), [language/gscan/xattn_model/predict.py:15-260](), [language/gscan/xattn_model/model/decode.py:15-367](), [language/common/utils/exporters.py:15-202]()

## Data Processing Utilities

Beyond the main frameworks, the repository contains several utilities for data processing and manipulation:

### Dataset Parsers

Utilities for parsing various dataset formats:

```mermaid
flowchart LR
    subgraph "Dataset Parsers"
        direction TB
        RawData["Raw Data"]
        Parse["Parser Classes<br/>(e.g., CfqParser)"]
        Preprocess["Preprocessing Methods<br/>(preprocess_program)"]
        Transform["Transformation Methods<br/>(f_reversible, f_lossy)"]
        Postprocess["Postprocessing Methods<br/>(postprocess_program)"]
        ProcessedData["Processed Data"]
    end

    RawData --> Parse
    Parse --> Preprocess
    Preprocess --> Transform
    Transform --> Postprocess
    Postprocess --> ProcessedData
```

Key functions include:
- `preprocess_program()`: Prepares raw program text for model input
- `postprocess_program()`: Converts model output back to a valid program format
- Various transformation functions for creating intermediate representations

### Classification Utilities

The repository also provides utilities for classification tasks:

- Processors for standard datasets (GLUE, RACE, etc.)
- Input data handling utilities
- Feature conversion utilities
- TFRecord generation utilities

Sources: [language/compir/dataset_parsers/cfq_parser.py:15-258](), [language/conpono/evals/classifier_utils.py:15-798](), [language/conpono/evals/race_utils.py:15-376]()

## Integration and Usage

The frameworks and utilities described above are designed to work together and with other components of the language repository. Typical integration patterns include:

1. Using MCD to create optimized dataset splits for evaluating compositional generalization
2. Applying CSL to learn latent structures and augment training data
3. Building knowledge-intensive applications with NQL
4. Using the training and evaluation utilities with custom models

The modular design of these utilities allows researchers to mix and match components based on their specific needs, enabling both rapid prototyping and production-ready implementations.

---

# Page: MCD - Maximizing Compound Divergence

# MCD - Maximizing Compound Divergence

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [language/compgen/nqg/tasks/mcd_utils.py](language/compgen/nqg/tasks/mcd_utils.py)
- [language/compgen/nqg/tasks/mcd_utils_test.py](language/compgen/nqg/tasks/mcd_utils_test.py)
- [language/conpono/evals/classifier_utils.py](language/conpono/evals/classifier_utils.py)
- [language/conpono/evals/race_utils.py](language/conpono/evals/race_utils.py)
- [language/conpono/evals/run_classifier.py](language/conpono/evals/run_classifier.py)
- [language/conpono/evals/run_concat_classifier.py](language/conpono/evals/run_concat_classifier.py)
- [language/conpono/evals/run_finetune_coherence.py](language/conpono/evals/run_finetune_coherence.py)
- [language/conpono/evals/run_hellaswag.py](language/conpono/evals/run_hellaswag.py)
- [language/conpono/evals/run_multichoice.py](language/conpono/evals/run_multichoice.py)
- [language/conpono/evals/run_record.py](language/conpono/evals/run_record.py)
- [language/conpono/evals/run_squad.py](language/conpono/evals/run_squad.py)

</details>



This document describes the Maximizing Compound Divergence (MCD) utility framework, which provides tools for creating training/evaluation dataset splits with controlled distributions of linguistic patterns. MCD is particularly useful for testing compositional generalization capabilities of machine learning models by ensuring that test examples contain novel combinations of previously seen components.

## Overview

MCD is a technique for creating data splits with high divergence in compound distributions while maintaining shared atomic components. This approach helps create challenging evaluation scenarios where models must generalize to new compositions rather than simply recalling patterns seen in training.

The key insight behind MCD is that by maximizing the divergence between the distribution of compounds while ensuring atoms are shared across splits, we can test whether models truly understand compositional relationships or merely memorize specific patterns.

```mermaid
flowchart TD
    subgraph "Input Dataset"
        Dataset["Original Dataset"]
    end
    
    subgraph "MCD Process"
        Balance["1. Balance Atoms"]
        Maximize["2. Maximize Compound Divergence"]
        Measure["3. Measure Final Divergence"]
    end
    
    subgraph "Output"
        Split1["Training Split<br/>- Contains all atoms<br/>- Distinct compound distribution"]
        Split2["Evaluation Split<br/>- Contains subset of atoms<br/>- Novel compound combinations"]
    end
    
    Dataset --> Balance
    Balance --> Maximize
    Maximize --> Measure
    Measure --> Split1
    Measure --> Split2
```

Sources: [language/compgen/nqg/tasks/mcd_utils.py:430-467]()

## Key Concepts

### Atoms and Compounds

MCD distinguishes between two types of linguistic elements:

- **Atoms**: The basic, indivisible building blocks (e.g., words, tokens, or other primitive elements)
- **Compounds**: Combinations of atoms that form larger structures (e.g., phrases, bigrams, or constructions)

The goal is to create data splits with different compound distributions while ensuring all atoms are represented in both splits.

```mermaid
graph TD
    subgraph "Natural Language Space"
        A1["Atom: 'walk'"]
        A2["Atom: 'run'"]
        A3["Atom: 'twice'"]
        A4["Atom: 'thrice'"]
        
        C1["Compound: 'walk twice'"]
        C2["Compound: 'run thrice'"]
        C3["Compound: 'walk thrice'"]
        C4["Compound: 'run twice'"]
    end
    
    subgraph "Code Entity Space"
        get_atoms["get_atoms_fn()<br/>Extracts atoms from example"]
        get_compounds["get_compounds_fn()<br/>Extracts compounds from example"]
        compute_div["compute_divergence()<br/>Measures distribution difference"]
    end
    
    A1 --> C1
    A1 --> C3
    A2 --> C2
    A2 --> C4
    A3 --> C1
    A3 --> C4
    A4 --> C2
    A4 --> C3
    
    C1 --> get_compounds
    C2 --> get_compounds
    C3 --> get_compounds
    C4 --> get_compounds
    
    A1 --> get_atoms
    A2 --> get_atoms
    A3 --> get_atoms
    A4 --> get_atoms
```

Sources: [language/compgen/nqg/tasks/mcd_utils.py:15-19](), [language/compgen/nqg/tasks/mcd_utils_test.py:22-33]()

### Compound Divergence

Compound divergence measures how different the distribution of compounds is between two datasets. It is calculated using the Chernoff coefficient:

- A divergence of 0 means identical distributions
- A divergence of 1 means completely disjoint distributions

The divergence is computed as:

```
divergence = 1.0 - similarity
similarity = sum(p1(x)^coef * p2(x)^(1-coef)) for all compounds x
```

Where `p1` and `p2` are the probability distributions of compounds in the two datasets, and `coef` is a parameter (default 0.1) that controls the sensitivity of the measure.

Sources: [language/compgen/nqg/tasks/mcd_utils.py:24-43](), [language/compgen/nqg/tasks/mcd_utils_test.py:38-50]()

## Core Algorithm

The MCD algorithm consists of two main phases: balancing atoms and maximizing compound divergence.

```mermaid
flowchart TD
    Input["Input: Two example lists"] --> Balance["Balance Atoms"]
    Balance --> Maximize["Maximize Compound Divergence"]
    Maximize --> Output["Output: Optimized example splits"]
    
    subgraph "balance_atoms()"
        BA1["Identify atoms in both splits"]
        BA2["Find atoms missing from split 1"]
        BA3["Find examples to swap"]
        BA4["Swap examples to ensure<br/>atom representation"]
    end
    
    subgraph "maximize_divergence()"
        MD1["Compute initial divergence"]
        MD2["Find example in split 1 to move<br/>that increases divergence"]
        MD3["Find example in split 2 to move<br/>that increases divergence"]
        MD4["Swap examples"]
        MD5["Repeat until convergence<br/>or max iterations"]
    end
    
    Balance --> BA1
    BA1 --> BA2
    BA2 --> BA3
    BA3 --> BA4
    BA4 --> Maximize
    
    Maximize --> MD1
    MD1 --> MD2
    MD2 --> MD3
    MD3 --> MD4
    MD4 --> MD5
    MD5 -->|No more beneficial swaps| Output
    MD5 -->|Continue| MD1
```

Sources: [language/compgen/nqg/tasks/mcd_utils.py:207-279](), [language/compgen/nqg/tasks/mcd_utils.py:320-362](), [language/compgen/nqg/tasks/mcd_utils.py:420-467]()

### Balancing Atoms

The first phase ensures that all atoms in the second split have sufficient representation in the first split:

1. For each atom in the second split that's underrepresented in the first split, find an example to move
2. Swap examples between splits to ensure atom coverage
3. Continue until all atoms in the second split are sufficiently represented in the first split

The minimum atom count parameter (`min_atom_count`) controls how many occurrences of each atom are required in the first split.

Sources: [language/compgen/nqg/tasks/mcd_utils.py:320-362]()

### Maximizing Divergence

The second phase iteratively swaps examples to increase compound divergence:

1. Find an example in the first split that would increase divergence if moved to the second split
2. Find an example in the second split that would increase divergence if moved to the first split
3. Swap these examples
4. Repeat until no more beneficial swaps can be found or maximum iterations is reached

Crucially, each swap must preserve the atom balance established in the first phase.

Sources: [language/compgen/nqg/tasks/mcd_utils.py:207-279]()

## API Reference

### Main Function

The primary entry point for MCD functionality is the `swap_examples` function:

```python
swap_examples(
    examples_1,           # First set of examples
    examples_2,           # Second set of examples
    get_compounds_fn,     # Function to extract compounds from an example
    get_atoms_fn,         # Function to extract atoms from an example
    max_iterations=1000,  # Maximum number of iterations
    max_divergence=None,  # Target divergence at which to stop
    min_atom_count=1,     # Minimum occurrence count for atoms
    print_frequencies=True # Whether to print compound frequencies
)
```

Sources: [language/compgen/nqg/tasks/mcd_utils.py:420-467]()

### Helper Functions

| Function | Purpose |
|----------|---------|
| `compute_divergence` | Calculates divergence between two compound distributions |
| `measure_example_divergence` | Measures divergence between two sets of examples |
| `balance_atoms` | Ensures atom coverage across splits |
| `maximize_divergence` | Iteratively improves divergence by swapping examples |
| `get_all_compounds` | Extracts all compounds from a set of examples |
| `print_compound_frequencies` | Debugging utility to view compound distributions |

Sources: [language/compgen/nqg/tasks/mcd_utils.py:24-43](), [language/compgen/nqg/tasks/mcd_utils.py:137-143](), [language/compgen/nqg/tasks/mcd_utils.py:320-362](), [language/compgen/nqg/tasks/mcd_utils.py:207-279](), [language/compgen/nqg/tasks/mcd_utils.py:130-134](), [language/compgen/nqg/tasks/mcd_utils.py:400-417]()

## Extraction Functions

To use MCD, you must provide functions that extract compounds and atoms from your examples. The test file demonstrates examples for text data:

```mermaid
graph TD
    subgraph "Example Functions for Text Data"
        Get_Atoms["get_atoms_fn(example)<br/>Extract unigrams"]
        Get_Compounds["get_compounds_fn(example)<br/>Extract bigrams"]
    end
    
    subgraph "Implementation"
        ExAtoms["def _get_atoms_fn(example):<br/>  return set(example.split())"]
        ExCompounds["def _get_compounds_fn(example):<br/>  tokens = example.split()<br/>  bigrams = set()<br/>  for idx in range(len(tokens) - 1):<br/>    bigrams.add(' '.join(tokens[idx:idx + 2]))<br/>  return bigrams"]
    end
    
    subgraph "Example Text"
        Example["'jump twice and walk'"]
    end
    
    subgraph "Extracted Elements"
        Atoms["Atoms: {'jump', 'twice', 'and', 'walk'}"]
        Compounds["Compounds: {'jump twice', 'twice and', 'and walk'}"]
    end
    
    Example --> Get_Atoms
    Example --> Get_Compounds
    Get_Atoms --> Atoms
    Get_Compounds --> Compounds
    Get_Atoms --> ExAtoms
    Get_Compounds --> ExCompounds
```

Sources: [language/compgen/nqg/tasks/mcd_utils_test.py:22-33]()

## Usage Example

Here's a simplified usage example based on the test case:

1. Define your extraction functions
2. Create initial splits (randomly or through another method)
3. Apply MCD to optimize the splits

```python
# Define extraction functions
def get_atoms_fn(example):
    return set(example.split())

def get_compounds_fn(example):
    tokens = example.split()
    bigrams = set()
    for idx in range(len(tokens) - 1):
        bigrams.add(" ".join(tokens[idx:idx + 2]))
    return bigrams

# Initial random split
examples_1 = ["jump twice", "walk twice", "jump thrice", "look and walk"]
examples_2 = ["walk thrice", "walk and jump", "jump and walk"]

# Apply MCD
optimized_1, optimized_2 = mcd_utils.swap_examples(
    examples_1, examples_2, 
    get_compounds_fn, get_atoms_fn, 
    max_iterations=100
)
```

Sources: [language/compgen/nqg/tasks/mcd_utils_test.py:52-69]()

## Performance Considerations

The MCD algorithm makes several optimizations to efficiently compute changes in divergence without recomputing the entire measure:

1. Divergence is computed incrementally when swapping examples
2. The algorithm tracks which atoms appear with low frequency to avoid breaking atom constraints
3. Search for swappable examples continues from the last successful position to avoid redundant checks

For large datasets, you can control computational cost by:
- Setting a lower `max_iterations` value
- Specifying a target `max_divergence` to stop early
- Using more efficient compound and atom extraction functions

Sources: [language/compgen/nqg/tasks/mcd_utils.py:46-85](), [language/compgen/nqg/tasks/mcd_utils.py:167-187]()

## References

The concept of compound divergence is defined in the paper referenced in the code comments:
- "Measuring Compositional Generalization: A Comprehensive Method on Realistic Data" (https://arxiv.org/abs/1912.09713)

Sources: [language/compgen/nqg/tasks/mcd_utils.py:15-19]()

---

# Page: CSL - Compositional Structure Learner

# CSL - Compositional Structure Learner

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [language/casper/utils/top_utils_test.py](language/casper/utils/top_utils_test.py)
- [language/compgen/csl/README.md](language/compgen/csl/README.md)
- [language/compgen/csl/demo_geoquery.sh](language/compgen/csl/demo_geoquery.sh)
- [language/compgen/csl/demo_smcalflow.sh](language/compgen/csl/demo_smcalflow.sh)
- [language/compir/dataset_parsers/cfq_parser.py](language/compir/dataset_parsers/cfq_parser.py)
- [language/nql/demos/nell995/nell995.py](language/nql/demos/nell995/nell995.py)

</details>



## Purpose and Scope

The Compositional Structure Learner (CSL) is a framework designed to improve compositional generalization in language models through latent structure discovery and data augmentation. This document covers the architecture, workflow, and components of the CSL system as implemented in the Google Research language repository. CSL specifically addresses the challenge of enabling models to generalize to new combinations of known elements - a key aspect of human language understanding.

For information about data processing utilities for compositional divergence, see [MCD - Maximizing Compound Divergence](#5.1).

For details about Neural Query Language which can be used with knowledge bases, see [Neural Query Language (NQL)](#5.3).

Sources: [language/compgen/csl/README.md:1-14]()

## System Overview

CSL works by inducing a grammar from training examples, using that grammar to train a model that captures the latent structure of the data, and then leveraging this model to generate synthetic examples that improve downstream task performance. This approach is particularly useful for tasks requiring compositional generalization, such as semantic parsing and question answering.

The framework implements the techniques described in the paper "Improving Compositional Generalization with Latent Structure and Data Augmentation" and has been successfully applied to several compositional generalization benchmarks.

### High-Level Architecture

```mermaid
flowchart TD
    subgraph "CSL Framework"
        direction TB
        Training["Training Data"] --> GI["Grammar Induction"]
        CFG["Optional CFG Constraints"] --> GI
        SeedRules["Optional Seed Rules"] --> GI
        
        GI --> QCFG["Quasi-CFG Rules"]
        QCFG --> ModelTraining["Model Training"]
        Training --> ModelTraining
        
        ModelTraining --> TrainedModel["Trained Latent Structure Model"]
        
        TrainedModel --> SynGen["Synthetic Example Generation"]
        QCFG --> SynGen
        CFG --> SynGen
        
        SynGen --> SynData["Synthetic Examples"]
        
        SynData --> DataMerge["Data Augmentation"]
        Training --> DataMerge
        
        DataMerge --> AugmentedData["Augmented Training Set"]
        
        AugmentedData --> Downstream["Downstream Model Training"]
        
        Downstream --> ImprovedModel["Model with Better Compositional Generalization"]
    end
```

Sources: [language/compgen/csl/README.md:7-46](), [language/compgen/csl/demo_geoquery.sh:16-83](), [language/compgen/csl/demo_smcalflow.sh:16-115]()

## Synthetic Data Generation Pipeline

The core of CSL is its synthetic data generation pipeline, which consists of several interconnected components:

```mermaid
flowchart LR
    subgraph "Input Files"
        direction TB
        TSV["Training Examples (.tsv)"]
        Config["Configuration Files (.json)"]
        Seeds["Seed Rules (.txt)"]
        Grammar["Target CFG (.txt)"]
    end
    
    subgraph "Pipeline Components"
        direction TB
        Induction["induction.search_main
        (Grammar Induction)"]
        WriteExamples["model.data.write_examples
        (Data Processing)"]
        Training["model.training.train_model
        (Latent Structure Learning)"]
        Inference["model.inference.eval_model
        (Model Evaluation)"]
        SynthGen["augment.generate_synthetic_examples
        (Synthetic Data Generation)"]
        MergeTSVs["augment.merge_tsvs
        (Data Augmentation)"]
    end
    
    subgraph "Outputs"
        direction TB
        Rules["Induced QCFG Rules"]
        TFExample["TFRecord Examples"]
        Model["Trained Model"]
        EvalResults["Evaluation Results"]
        SyntheticTSV["Synthetic Examples"]
        AugmentedTSV["Augmented Dataset"]
    end
    
    TSV --> Induction
    Seeds --> Induction
    Grammar --> Induction
    Config --> Induction
    
    Induction --> Rules
    
    Rules --> WriteExamples
    TSV --> WriteExamples
    Config --> WriteExamples
    
    WriteExamples --> TFExample
    
    TFExample --> Training
    Config --> Training
    
    Training --> Model
    
    Model --> Inference
    TSV --> Inference
    Rules --> Inference
    Grammar --> Inference
    Config --> Inference
    
    Inference --> EvalResults
    
    Model --> SynthGen
    Rules --> SynthGen
    Grammar --> SynthGen
    Config --> SynthGen
    
    SynthGen --> SyntheticTSV
    
    SyntheticTSV --> MergeTSVs
    TSV --> MergeTSVs
    
    MergeTSVs --> AugmentedTSV
```

Sources: [language/compgen/csl/README.md:7-46](), [language/compgen/csl/demo_geoquery.sh:24-83](), [language/compgen/csl/demo_smcalflow.sh:25-104]()

## Key Components

### Grammar Induction

The grammar induction component discovers a Quasi-Context-Free Grammar (QCFG) from training examples. This grammar captures the compositional patterns in the data, enabling the system to understand the mapping between natural language inputs and structured outputs.

Key features:
- Supports seed rules to guide the induction process
- Can incorporate target grammar constraints for valid outputs
- Uses search algorithms to find optimal grammar rules

Sources: [language/compgen/csl/README.md:29-36](), [language/compgen/csl/demo_geoquery.sh:32-39](), [language/compgen/csl/demo_smcalflow.sh:43-60]()

### Latent Structure Model

The model component learns to represent and utilize the latent structure captured by the induced grammar:

- Processes examples transformed by the induced grammar
- Learns alignments between input and output sequences
- Enables structured generation of new examples

Sources: [language/compgen/csl/demo_geoquery.sh:49-53](), [language/compgen/csl/demo_smcalflow.sh:70-74]()

### Synthetic Data Generation

This component leverages the trained model and induced grammar to generate new synthetic examples:

- Creates examples with compositional patterns similar to training data
- Ensures output validity using grammar constraints
- Generates diverse examples to improve generalization

Sources: [language/compgen/csl/README.md:38-43](), [language/compgen/csl/demo_geoquery.sh:63-73](), [language/compgen/csl/demo_smcalflow.sh:84-94]()

### Data Augmentation

The final component combines the original training data with synthetic examples:

- Balances original and synthetic examples
- Can upsample original examples to match synthetic data volume
- Creates an augmented dataset for downstream model training

Sources: [language/compgen/csl/README.md:39-43](), [language/compgen/csl/demo_geoquery.sh:76-83](), [language/compgen/csl/demo_smcalflow.sh:98-104]()

## Supported Tasks and Datasets

CSL has been applied to several compositional generalization benchmarks:

| Task | Description | Special Processing |
|------|-------------|-------------------|
| SCAN | Command execution task | No seed rules or output CFG required |
| GeoQuery | Database query task | Uses exact match rules as seeds and output CFG |
| COGS | Compositional semantics task | Uses IBM alignment model for seed rules |
| SMCalFlow-CS | Calendar semantic parsing | Uses identity rules, manual seed rules, and output CFG |

Each task requires specific preprocessing steps and configuration files, which are included in the repository under the respective task directories.

Sources: [language/compgen/csl/README.md:62-109]()

## Integration with Downstream Models

After generating the augmented dataset, CSL can be integrated with various downstream models:

```mermaid
flowchart TD
    subgraph "CSL Data Generation"
        direction TB
        CSLPipeline["CSL Pipeline"] --> AugmentedData["Augmented Dataset (.tsv)"]
    end
    
    subgraph "Downstream Processing"
        direction TB
        TaskSpecific["Task-Specific Processing
        (e.g., format_for_t5, restore_oov)"]
    end
    
    subgraph "Model Training & Evaluation"
        direction TB
        T5Training["T5 Fine-tuning"]
        ModelEval["Model Evaluation"]
    end
    
    AugmentedData --> TaskSpecific
    TaskSpecific --> T5Training
    T5Training --> ModelEval
```

For tasks like SMCalFlow-CS, additional processing may be required:
- Format TSV for handling out-of-vocabulary (OOV) tokens
- Restore OOV tokens during evaluation

The augmented dataset can be used to train any model architecture, but the paper specifically demonstrates improvements using T5 models.

Sources: [language/compgen/csl/README.md:38-46](), [language/compgen/csl/demo_smcalflow.sh:106-115]()

## Example Workflow for a Specific Task

The following example illustrates the workflow for the SMCalFlow-CS task:

1. **Preprocess data**:
   ```
   python -m language.compgen.csl.tasks.smcalflow.tools.retokenize_inputs
   python -m language.compgen.csl.tasks.smcalflow.tools.filter_examples
   ```

2. **Generate seed rules**:
   ```
   python -m language.compgen.csl.tasks.smcalflow.tools.generate_identity_rules
   python -m language.compgen.csl.tasks.smcalflow.tools.generate_target_cfg
   ```

3. **Run grammar induction**:
   ```
   python -m language.compgen.csl.induction.search_main
   ```

4. **Process and train model**:
   ```
   python -m language.compgen.csl.model.data.write_examples
   python -m language.compgen.csl.model.training.train_model
   ```

5. **Evaluate and generate synthetic data**:
   ```
   python -m language.compgen.csl.model.inference.eval_model
   python -m language.compgen.csl.augment.generate_synthetic_examples
   ```

6. **Merge and format data for downstream models**:
   ```
   python -m language.compgen.csl.augment.merge_tsvs
   python -m language.compgen.csl.tasks.smcalflow.tools.format_for_t5
   ```

This workflow demonstrates how CSL is applied to a specific task, from data preprocessing through synthetic data generation to preparing data for downstream models.

Sources: [language/compgen/csl/demo_smcalflow.sh:25-115]()

## Relationship to Other Components

CSL is part of the larger language repository and interacts with several other components:

```mermaid
flowchart TD
    subgraph "Language Repository Components"
        CSL["CSL 
        (Compositional Structure Learner)"]
        
        MCD["MCD
        (Maximizing Compound Divergence)"]
        
        NQL["NQL
        (Neural Query Language)"]
        
        T5["T5 Models"]
        
        CFQ["CFQ Dataset
        (Compositional Freebase Queries)"]
    end
    
    MCD -->|"Data splitting techniques"| CSL
    CSL -->|"Augmented training data"| T5
    CSL -.->|"Similar compositional challenges"| CFQ
    NQL -.->|"Structured query representation"| CSL
```

CSL can be viewed as a complementary approach to other compositional generalization techniques in the repository, focusing specifically on latent structure discovery and data augmentation to improve model performance.

Sources: [language/compir/dataset_parsers/cfq_parser.py:15-258](), [language/nql/demos/nell995/nell995.py:15-345](), [language/compgen/csl/README.md:42-46]()

## Prerequisites and Setup

To use CSL, several prerequisites are required:

- Python 3
- Required packages: absl-py, tensorflow
- Optional: Apache Beam for efficient parallel processing

All Python scripts should be run using the module flag from the top-level directory:
```
python -m language.compgen.csl.<module_path>
```

The repository provides two versions of various modules - one that uses Apache Beam for larger datasets and one that doesn't have this dependency.

Sources: [language/compgen/csl/README.md:47-61]()

## Conclusion

The Compositional Structure Learner (CSL) provides a powerful framework for improving compositional generalization in language models through grammar induction and data augmentation. By discovering and leveraging the latent structure in training data, CSL enables models to better generalize to new combinations of known elements, a crucial capability for natural language understanding tasks.

The modular design of CSL allows it to be applied to various tasks and integrated with different model architectures, making it a versatile tool for addressing compositional generalization challenges in natural language processing.

---

# Page: Neural Query Language (NQL)

# Neural Query Language (NQL)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [language/common/utils/exporters.py](language/common/utils/exporters.py)
- [language/mentionmemory/README.md](language/mentionmemory/README.md)
- [language/mentionmemory/encoders/readtwice_encoder_test.py](language/mentionmemory/encoders/readtwice_encoder_test.py)
- [language/mentionmemory/modules/entity_attention_layer_test.py](language/mentionmemory/modules/entity_attention_layer_test.py)
- [language/mentionmemory/modules/retrieval_update_layers_test.py](language/mentionmemory/modules/retrieval_update_layers_test.py)
- [language/mentionmemory/utils/jax_utils.py](language/mentionmemory/utils/jax_utils.py)
- [language/nql/nql/__init__.py](language/nql/nql/__init__.py)
- [language/nql/nql/symbol.py](language/nql/nql/symbol.py)
- [language/orqa/requirements.txt](language/orqa/requirements.txt)
- [language/search_agents/muzero/agent_lib.py](language/search_agents/muzero/agent_lib.py)
- [language/search_agents/muzero/env.py](language/search_agents/muzero/env.py)
- [language/search_agents/muzero/muzero_main.py](language/search_agents/muzero/muzero_main.py)
- [language/search_agents/muzero/transformer_encoder.py](language/search_agents/muzero/transformer_encoder.py)

</details>



Neural Query Language (NQL) is a declarative, set-oriented query language designed to interface between neural networks and knowledge graphs. It provides a flexible framework for representing and manipulating knowledge graph operations as part of TensorFlow computation graphs. NQL bridges symbolic knowledge representation with neural computation by enabling differentiable reasoning over discrete knowledge bases.

## Core Concepts

NQL is built around several key concepts that enable integration of knowledge graphs with neural models:

1. **Entity Types**: Collections of entities (e.g., people, locations, organizations) with symbol-to-ID mappings
2. **Relations**: Connections between entity types (e.g., "works_at" connecting people to organizations)
3. **Expressions**: Set-based operations over entities, represented as weighted vectors
4. **Context**: The environment that manages types, relations, and symbol tables

### Entity and Type System

NQL's type system allows for the declaration of entity types and relations between them:

```mermaid
graph TD
    subgraph "Type System"
        ET["EntityType"] -- "has" --> Vocab["Vocabulary"]
        ET -- "mapped to" --> IDS["Integer IDs"]
        R["Relation"] -- "connects" --> ET
        R -- "connects" --> ET2["EntityType"]
        ET2 -- "has" --> Vocab2["Vocabulary"]
        ET2 -- "mapped to" --> IDS2["Integer IDs"]
        RG["RelationGroup"] -- "contains" --> R
        RG -- "contains" --> R2["Relation"]
    end
```

Sources: [language/nql/nql/__init__.py:928-982](), [language/nql/nql/symbol.py:26-233]()

### Expression System

Operations in NQL are performed on `NeuralQueryExpression` objects, which represent weighted sets of entities:

```mermaid
flowchart LR
    subgraph "Expression System"
        NQE["NeuralQueryExpression"] -- "wraps" --> TF["TensorFlow Tensor"]
        NQE -- "has" --> TN["Type Name"]
        NQE -- "evaluates in" --> NQC["NeuralQueryContext"]
        NQE -- "supports" --> OPS["Set Operations\n(union, intersection, follow)"]
        NQC -- "manages" --> ST["SymbolTables"]
        NQC -- "manages" --> RELS["Relations"]
        NQC -- "manages" --> TYPES["Entity Types"]
        NQC -- "manages" --> GROUPS["Relation Groups"]
    end
```

Sources: [language/nql/nql/__init__.py:112-155](), [language/nql/nql/__init__.py:560-561]()

## Key Components

### NeuralQueryExpression

The `NeuralQueryExpression` class represents a query in NQL. It wraps a TensorFlow tensor that encodes a weighted set of entities of a specific type.

```
NeuralQueryExpression
├── tf: Underlying TensorFlow tensor
├── type_name: Name of the entity type
├── context: Reference to NeuralQueryContext
└── Operations:
    ├── follow(rel): Follow a relation in knowledge graph
    ├── weighted_by(rel, entity): Weight by relation confidence
    ├── filtered_by(rel, entity): Filter by relation
    ├── __add__ or __or__: Union operation
    ├── __mul__ or __and__: Intersection operation
    ├── jump_to(entity, type): Create singleton set
    └── eval(): Evaluate the expression
```

Sources: [language/nql/nql/__init__.py:112-512]()

### NeuralQueryContext

The `NeuralQueryContext` class manages the schema of entity types and relations, maintaining mappings between symbolic identifiers and their numerical representations.

```
NeuralQueryContext
├── _symtab: Symbol tables for each type
├── _rel_name_symtab: Symbol table for relation names
├── _declaration: Map of relation declarations
├── _np_initval: Matrices with initial relation values
├── _cached_tensor: Cached tensors for relations
└── Methods:
    ├── declare_entity_type(): Define a new entity type
    ├── declare_relation(): Define a relation between types
    ├── construct_relation_group(): Create a group of relations
    ├── as_nql(): Convert TensorFlow to NQL expression
    ├── as_tf(): Convert NQL to TensorFlow expression
    ├── one(): Create a singleton set
    ├── all(): Create a universal set
    └── none(): Create an empty set
```

Sources: [language/nql/nql/__init__.py:560-623](), [language/nql/nql/__init__.py:642-882]()

## Data Flow and Integration

NQL integrates with TensorFlow by translating set operations into tensor operations:

```mermaid
flowchart TD
    subgraph "Knowledge Graph Operations"
        KB["Knowledge Base"]
        ENT["Entity Sets"]
        REL["Relations"]
    end

    subgraph "Neural Query Language"
        NQC["NeuralQueryContext"]
        NQE["Neural Query Expressions"]
        OPS["Set Operations"]
    end

    subgraph "TensorFlow"
        TFT["TensorFlow Tensors"]
        TFOP["TensorFlow Operations"]
        TFSESS["TensorFlow Session"]
    end

    KB --> NQC
    NQC --> NQE
    NQE --> OPS
    OPS --> NQE
    NQE -- "as_tf()" --> TFT
    TFT --> TFOP
    TFOP --> TFT
    TFT -- "as_nql()" --> NQE
    TFT --> TFSESS
    TFSESS -- "result" --> ENT
```

Sources: [language/nql/nql/__init__.py:642-694](), [language/nql/nql/__init__.py:513-556]()

## Core Operations

### Entity Type Declaration

Entity types represent collections of entities with associated string names and integer IDs:

```python
# Declare entity types
context.declare_entity_type('person')
context.declare_entity_type('organization')
context.declare_entity_type('city', fixed_vocab=['New York', 'San Francisco'])
```

Sources: [language/nql/nql/__init__.py:928-982]()

### Relation Declaration

Relations connect entity types and are represented as matrices:

```python
# Declare relations
context.declare_relation('works_at', 'person', 'organization')
context.declare_relation('located_in', 'organization', 'city')
context.declare_relation('founded_by', 'organization', 'person')
```

Sources: [language/nql/nql/__init__.py:994-1026]()

### Following Relations

The `follow` operation enables traversal from one set of entities to related entities:

```python
# Get companies where 'alice' works
alice = context.one('alice', 'person')
alice_companies = alice.follow('works_at')

# Get employees of 'google' (using inverse relation)
google = context.one('google', 'organization')
google_employees = google.follow('works_at', inverted=-1)
```

Sources: [language/nql/nql/__init__.py:201-300]()

### Filtering and Weighting

Operations for filtering and weighting sets based on relationships:

```python
# Filter organizations by location
sf = context.one('san_francisco', 'city')
sf_companies = companies.filtered_by('located_in', 'san_francisco')

# Weight employees by their salary
high_paid = employees.weighted_by('has_salary', 'high')
```

Sources: [language/nql/nql/__init__.py:329-369]()

### Set Operations

Standard set operations for combining entity sets:

```python
# Union of sets
tech_companies = context.one('google', 'organization') | context.one('apple', 'organization')

# Intersection of sets
sf_tech_employees = sf_employees & tech_employees
```

Sources: [language/nql/nql/__init__.py:402-469]()

## Advanced Features

### Relation Groups

Relation groups allow querying multiple relations at once:

```python
# Declare a relation group
context.construct_relation_group(
    'location_rel', 'organization', 'location', 
    ['located_in', 'headquarters_in', 'founded_in']
)

# Query using the relation group
org_locations = organizations.follow(context.all('location_rel'))
```

Sources: [language/nql/nql/__init__.py:1027-1114]()

### Symbol Tables

SymbolTables provide bidirectional mapping between strings and integers:

```python
# Symbol table operations
symtab = context._symtab['person']
person_id = symtab.get_id('alice')
person_name = symtab.get_symbol(person_id)

# Freezing vocabulary
symtab.freeze(unknown_marker='<UNK>')  # Further additions map to <UNK>
```

Sources: [language/nql/nql/symbol.py:26-93](), [language/nql/nql/symbol.py:94-233]()

## Integration with Neural Networks

NQL expressions can be integrated into neural network architectures:

```mermaid
flowchart LR
    subgraph "Neural-Symbolic Integration"
        INP["Input"]
        EMB["Neural Embedding Layer"]
        NQL["NQL Operations"]
        OUT["Output Layer"]
        LOSS["Loss Function"]
    end

    INP --> EMB
    EMB --> NQL
    NQL --> OUT
    OUT --> LOSS

    subgraph "NQL Layer Details"
        direction TB
        EMB1["Embeddings"]
        NQE["NeuralQueryExpression"]
        KG["Knowledge Graph Operations"]
        TF["TensorFlow Operations"]
        EMB2["Enhanced Embeddings"]
    end

    EMB --- EMB1
    EMB1 --> NQE
    NQE --> KG
    KG --> NQE
    NQE --> TF
    TF --> EMB2
    EMB2 --- OUT
```

Sources: [language/nql/nql/__init__.py:513-556]()

## Error Handling

NQL provides specialized error classes for various failure cases:

| Error Type | Description |
|------------|-------------|
| `TypeNameError` | Raised when a type is undefined |
| `EntityNameError` | Raised when an entity is undefined |
| `RelationNameError` | Raised when a relation is undefined |
| `TypeCompatibilityError` | Raised when types are incompatible |

Sources: [language/nql/nql/__init__.py:33-109]()

## Usage Example

Here's an example showing how to use NQL for knowledge graph queries:

```python
# Create context and declare types and relations
context = NeuralQueryContext()
context.declare_entity_type('person')
context.declare_entity_type('organization')
context.declare_entity_type('city')

context.declare_relation('works_at', 'person', 'organization')
context.declare_relation('located_in', 'organization', 'city')

# Create entity sets
alice = context.one('alice', 'person')
bob = context.one('bob', 'person')
google = context.one('google', 'organization')
apple = context.one('apple', 'organization')
sf = context.one('san_francisco', 'city')

# Query: Find people who work at companies in San Francisco
sf_companies = (google | apple).filtered_by('located_in', 'san_francisco')
sf_employees = sf_companies.follow('works_at', inverted=-1)

# Evaluate the query
result = sf_employees.eval(as_dicts=True)
print(result)  # {'alice': 0.8, 'bob': 0.5}
```

Sources: [language/nql/nql/__init__.py:513-556]()

## Relation to Other Systems

NQL is designed to work with knowledge-enhanced neural models, particularly in applications like question answering, entity linking, and knowledge base completion. It serves as a building block for systems like REALM (Retrieval-Augmented Language Model) in the language repository.

Sources: [language/nql/nql/__init__.py:15-17]()

---

# Page: Training and Evaluation Utilities

# Training and Evaluation Utilities

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [language/common/layers/affine_transform_test.py](language/common/layers/affine_transform_test.py)
- [language/diffqg/.gitignore](language/diffqg/.gitignore)
- [language/diffqg/README.md](language/diffqg/README.md)
- [language/diffqg/__init__.py](language/diffqg/__init__.py)
- [language/diffqg/install_and_test.sh](language/diffqg/install_and_test.sh)
- [language/diffqg/requirements.txt](language/diffqg/requirements.txt)
- [language/gscan/xattn_model/model/decode.py](language/gscan/xattn_model/model/decode.py)
- [language/gscan/xattn_model/predict.py](language/gscan/xattn_model/predict.py)
- [language/gscan/xattn_model/train.py](language/gscan/xattn_model/train.py)
- [language/gscan/xattn_model/train_utils.py](language/gscan/xattn_model/train_utils.py)
- [language/realm/parallel.py](language/realm/parallel.py)
- [language/search_agents/muzero/server.py](language/search_agents/muzero/server.py)

</details>



This page documents the utilities provided for training and evaluating machine learning models in the language repository. These utilities facilitate common tasks such as state management, learning rate scheduling, metrics computation, model evaluation, and parallel processing. For information about specific model architectures, see [Core Language Models](#2).

## Overview

The training and evaluation utilities provide a framework for implementing, training, and evaluating language models. These utilities are designed to be modular, allowing researchers to focus on model architecture while delegating common training and evaluation tasks to these utilities.

```mermaid
flowchart LR
    subgraph "Training Workflow"
        trainInit["Initialize Training State"]
        trainStep["Single Training Step"]
        evalStep["Evaluation Step"]
        checkpoint["Checkpoint Management"]
        metrics["Metrics Computation"]
    end

    subgraph "Key Functions"
        createState["create_train_state()"]
        getLR["get_learning_rate()"]
        trainStepFn["train_step()"]
        evalFn["evaluate()"]
        metricsFn["compute_metrics()"]
    end

    trainInit --> trainStep
    trainStep --> evalStep
    trainStep --> checkpoint
    evalStep --> metrics

    createState -.-> trainInit
    getLR -.-> trainStep
    trainStepFn -.-> trainStep
    evalFn -.-> evalStep
    metricsFn -.-> metrics
```

Sources: [language/gscan/xattn_model/train_utils.py](), [language/gscan/xattn_model/train.py]()

## Training Utilities

The training utilities provide tools for managing training state, configuring learning rates, and computing losses.

### Training State Management

The training state is managed by the `TrainState` class, which encapsulates the optimizer state and the current training step.

```mermaid
classDiagram
    class TrainState {
        +int step
        +Optimizer optimizer
    }
    
    class create_train_state {
        +model: Model
        +config: Config
        +rng: PRNGKey
        +inputs: Dict
        +return: TrainState
    }
    
    TrainState <-- create_train_state: creates
```

Sources: [language/gscan/xattn_model/train_utils.py:35-39](), [language/gscan/xattn_model/train_utils.py:57-96]()

The `create_train_state` function initializes the model parameters and creates an optimizer to manage those parameters. It supports weight decay configuration through the `AdamW` optimizer.

```
# Example usage:
state = train_utils.create_train_state(model, config, model_rng, inputs=inputs)
```

Sources: [language/gscan/xattn_model/train.py:160-161]()

### Learning Rate Scheduling

The `get_learning_rate` function provides learning rate scheduling capabilities, including warmup and step-based decay.

```mermaid
flowchart TD
    lr["get_learning_rate()"]
    schedule{{"schedule_type"}}
    warmup{{"warmup_proportion > 0?"}}
    
    lr --> schedule
    
    schedule -- "step" --> stepLR["Piecewise constant\ndecay according to\nstep_boundaries"]
    schedule -- "other" --> otherLR["Other schedule\ntypes (not implemented)"]
    
    stepLR --> warmup
    warmup -- "Yes" --> warmupLR["Apply polynomial\nwarmup scaling"]
    warmup -- "No" --> finalLR["Return scaled\nlearning rate"]
    
    warmupLR --> finalLR
```

Sources: [language/gscan/xattn_model/train_utils.py:99-128]()

### Loss Calculation

The `weighted_cross_entropy` function provides a cross-entropy loss implementation with optional label smoothing and weighting.

```mermaid
flowchart LR
    inputs["Inputs:\nlogits, targets, weights"]
    checks["Validate shapes"]
    softTargets["Create soft targets\nwith label smoothing"]
    loss["Calculate cross entropy\nwith normalizing constant"]
    weighting["Apply optional weights"]
    output["Return loss and\nnormalizing factor"]
    
    inputs --> checks --> softTargets --> loss --> weighting --> output
```

Sources: [language/gscan/xattn_model/train_utils.py:145-178]()

## Evaluation Metrics and Utilities

The evaluation utilities focus on computing and summarizing metrics for model evaluation.

### Metric Computation

The `compute_metrics` function calculates evaluation metrics including loss, accuracy, and exact match scores.

```mermaid
flowchart TD
    inputs["Inputs: logits, targets, weights"]
    lossCalc["Calculate weighted\ncross entropy loss"]
    exactMatch["Calculate exact match\nscore"]
    accuracy["Calculate token\naccuracy"]
    combine["Combine into metrics dict"]
    psum["Perform psum across devices"]
    output["Return metrics"]
    
    inputs --> lossCalc
    inputs --> exactMatch
    inputs --> accuracy
    lossCalc --> combine
    exactMatch --> combine
    accuracy --> combine
    combine --> psum --> output
```

Sources: [language/gscan/xattn_model/train_utils.py:181-197]()

### Metric Summarization

The `metrics_summary` function processes raw metrics to create a readable summary, normalizing by the appropriate factors.

```mermaid
flowchart LR
    metrics["Raw metrics"]
    sum["Sum metrics across batches"]
    normalize["Normalize by weight_sum"]
    exactMatch["Process exact_match separately"]
    prefix["Add prefix to metric names"]
    summary["Return summary dict"]
    
    metrics --> sum --> normalize
    sum --> exactMatch
    normalize --> prefix
    exactMatch --> prefix
    prefix --> summary
```

Sources: [language/gscan/xattn_model/train_utils.py:200-211]()

### Evaluation Workflow

The `evaluate` function provides a complete evaluation workflow, processing a dataset and computing metrics.

```mermaid
flowchart TD
    dataset["Evaluation dataset"]
    loop["Loop through batches"]
    evalStep["p_eval_step on each batch"]
    collectMetrics["Collect metrics"]
    getMetrics["Get metrics using common_utils"]
    summarize["Summarize metrics using metrics_summary"]
    result["Return evaluation summary"]
    
    dataset --> loop
    loop --> evalStep
    evalStep --> collectMetrics
    collectMetrics --> getMetrics
    getMetrics --> summarize
    summarize --> result
```

Sources: [language/gscan/xattn_model/train.py:96-108]()

## Training and Evaluation Workflows

### Training Step

The `train_step` function performs a single training step, including forward pass, loss computation, gradient calculation, and optimizer update.

```mermaid
flowchart TD
    inputs["Batch, state, config,\nlearning rate function"]
    step["Increment step counter"]
    lr["Get learning rate for step"]
    createRng["Create RNG keys for params and dropout"]
    lossFn["Define loss_fn\nfor value_and_grad"]
    gradFn["Call grad_fn with state.optimizer.target"]
    meanGrad["Compute mean gradient across devices"]
    clip["Optional gradient clipping"]
    update["Apply gradients to optimizer"]
    newState["Create new state with\nupdated optimizer"]
    metrics["Compute metrics"]
    
    inputs --> step --> lr --> createRng --> lossFn --> gradFn
    gradFn --> meanGrad --> clip --> update --> newState
    gradFn --> metrics
    newState --> output["Return new state and metrics"]
    metrics --> output
```

Sources: [language/gscan/xattn_model/train.py:39-77]()

### Complete Training Loop

The `train_and_evaluate` function implements a complete training and evaluation loop with checkpointing.

```mermaid
flowchart TD
    config["Configuration"]
    workdir["Working directory"]
    setup["Set up input pipeline,\nmodel, checkpointing"]
    distribute["Distribute training\nacross devices"]
    loop["Training loop"]
    log["Log metrics"]
    eval["Periodic evaluation"]
    checkpoint["Save checkpoints"]
    
    config --> setup
    workdir --> setup
    setup --> distribute --> loop
    loop --> log
    loop -- "eval_every_steps" --> eval
    loop -- "checkpoint_every_steps" --> checkpoint
    eval --> log
```

Sources: [language/gscan/xattn_model/train.py:111-238]()

### Prediction and Inference

For inference, the `predict_step` function handles batched prediction using beam search.

```mermaid
flowchart TD
    inputs["Batch, state, cache, config"]
    encode["Encode input sequence"]
    expandBeam["Expand encoded inputs for beam search"]
    defineTokenFn["Define tokens_ids_to_logits function"]
    beamSearch["Run beam search"]
    selectBest["Select highest scoring beam sequence"]
    
    inputs --> encode --> expandBeam --> defineTokenFn --> beamSearch --> selectBest
```

Sources: [language/gscan/xattn_model/predict.py:72-117]()

### Beam Search for Sequence Generation

The beam search implementation in `decode.py` provides decoding capabilities for sequence generation models.

```mermaid
flowchart TD
    inputs["Inputs: encoded sequence, cache,\ntokens_to_logits function"]
    init["Initialize beam state"]
    condFn["Define loop condition function"]
    bodyFn["Define loop body function"]
    whileLoop["Run while loop with conditions"]
    handleEdge["Handle edge case of no finished sequences"]
    
    subgraph "Loop Body Function"
        flattenBeam["Flatten beam dimension"]
        getLogits["Get next-position logits"]
        unflattenBeam["Unflatten beam dimension"]
        addLogProbs["Add new logprobs to prefix logprobs"]
        getTopk["Get top 2*k candidates"]
        updateSeq["Update sequences with new tokens"]
        checkFinished["Check for finished sequences"]
        updateLive["Update live sequences"]
        updateFinished["Update finished sequences"]
        returnState["Return new state"]
    end
    
    inputs --> init --> whileLoop
    condFn --> whileLoop
    bodyFn --> whileLoop
    whileLoop --> handleEdge
    
    flattenBeam --> getLogits --> unflattenBeam --> addLogProbs --> getTopk
    getTopk --> updateSeq --> checkFinished --> updateLive --> updateFinished --> returnState
```

Sources: [language/gscan/xattn_model/model/decode.py:170-367]()

## Parallel Processing Utilities

The repository provides utilities for parallel processing through the `Executor` class in `language/realm/parallel.py`.

```mermaid
classDiagram
    class Executor {
        -_mp: multiprocessing
        -_input_queue: Queue
        -_output_queue: Queue
        -_worker_processes: List
        -_submitter_processes: List
        -_stop_event: Event
        +__init__(create_worker, queue_size, num_workers, worker_kwargs)
        +shutdown()
        +submit(x)
        +submit_from_generator(generator_fn, **generator_kwargs)
        +results(max_to_yield)
        +__enter__()
        +__exit__(exc_type, exc_val, exc_tb)
    }
    
    class process_from_queue {
        <<function>>
    }
    
    class submit_generator_to_queue {
        <<function>>
    }
    
    Executor --> process_from_queue: uses
    Executor --> submit_generator_to_queue: uses
```

Sources: [language/realm/parallel.py:63-160]()

The `Executor` class facilitates parallel processing by:
1. Creating a pool of worker processes
2. Managing input and output queues for tasks
3. Providing methods to submit tasks and retrieve results
4. Handling graceful shutdown of resources

This utility is particularly useful for CPU-bound tasks that can be parallelized across multiple cores.

## Integration with Model Architectures

The training and evaluation utilities are designed to work with different model architectures in the repository.

```mermaid
flowchart LR
    subgraph "Training & Evaluation Utilities"
        trainUtils["train_utils.py"]
        trainLoop["train.py"]
        predictFn["predict.py"]
        decodeUtils["decode.py"]
    end

    subgraph "Model Architectures"
        canine["CANINE"]
        mentionMemory["MentionMemory"]
        multiBERTs["MultiBERTs"]
    end

    subgraph "Evaluation Datasets"
        totto["ToTTo"]
        diffqg["DiffQG"]
        asqa["ASQA"]
    end

    trainUtils --> trainLoop
    trainUtils --> predictFn
    decodeUtils --> predictFn
    
    trainLoop --> canine
    trainLoop --> mentionMemory
    trainLoop --> multiBERTs
    
    predictFn --> totto
    predictFn --> diffqg
    predictFn --> asqa
```

Sources: [language/gscan/xattn_model/train.py](), [language/gscan/xattn_model/predict.py]()

## Summary

The training and evaluation utilities provide a comprehensive framework for implementing the training and evaluation lifecycle of language models. These utilities handle common tasks such as:

1. Managing training state and optimizer configuration
2. Implementing learning rate schedules
3. Computing loss functions and metrics
4. Facilitating distributed training and evaluation
5. Performing beam search for sequence generation
6. Enabling parallel processing for CPU-bound tasks

By leveraging these utilities, researchers can focus on model architecture and innovation while relying on robust, tested utilities for the training and evaluation process.

---

# Page: Integration Guide

# Integration Guide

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
- [language/mentionmemory/README.md](language/mentionmemory/README.md)
- [language/mentionmemory/encoders/readtwice_encoder_test.py](language/mentionmemory/encoders/readtwice_encoder_test.py)
- [language/mentionmemory/modules/entity_attention_layer_test.py](language/mentionmemory/modules/entity_attention_layer_test.py)
- [language/mentionmemory/modules/mention_losses.py](language/mentionmemory/modules/mention_losses.py)
- [language/mentionmemory/modules/retrieval_update_layers_test.py](language/mentionmemory/modules/retrieval_update_layers_test.py)
- [language/mentionmemory/tasks/mention_based_entity_qa_task.py](language/mentionmemory/tasks/mention_based_entity_qa_task.py)
- [language/mentionmemory/tasks/mention_based_entity_qa_task_test.py](language/mentionmemory/tasks/mention_based_entity_qa_task_test.py)
- [language/mentionmemory/tasks/mention_memory_task.py](language/mentionmemory/tasks/mention_memory_task.py)
- [language/mentionmemory/tasks/mention_memory_task_test.py](language/mentionmemory/tasks/mention_memory_task_test.py)
- [language/mentionmemory/tasks/readtwice_task.py](language/mentionmemory/tasks/readtwice_task.py)
- [language/mentionmemory/tasks/relation_classifier_task.py](language/mentionmemory/tasks/relation_classifier_task.py)
- [language/mentionmemory/tasks/text_classifier.py](language/mentionmemory/tasks/text_classifier.py)
- [language/mentionmemory/utils/jax_utils.py](language/mentionmemory/utils/jax_utils.py)
- [language/mentionmemory/utils/mention_utils.py](language/mentionmemory/utils/mention_utils.py)
- [language/mentionmemory/utils/metric_utils.py](language/mentionmemory/utils/metric_utils.py)
- [language/nql/nql/__init__.py](language/nql/nql/__init__.py)
- [language/nql/nql/symbol.py](language/nql/nql/symbol.py)
- [language/orqa/requirements.txt](language/orqa/requirements.txt)
- [language/qresp/README.md](language/qresp/README.md)
- [language/search_agents/muzero/agent_lib.py](language/search_agents/muzero/agent_lib.py)
- [language/search_agents/muzero/env.py](language/search_agents/muzero/env.py)
- [language/search_agents/muzero/muzero_main.py](language/search_agents/muzero/muzero_main.py)
- [language/search_agents/muzero/transformer_encoder.py](language/search_agents/muzero/transformer_encoder.py)
- [language/xsp/data_preprocessing/abstract_sql_converters.py](language/xsp/data_preprocessing/abstract_sql_converters.py)
- [language/xsp/data_preprocessing/convert_to_examples.py](language/xsp/data_preprocessing/convert_to_examples.py)
- [language/xsp/data_preprocessing/spider_preprocessing.py](language/xsp/data_preprocessing/spider_preprocessing.py)
- [language/xsp/data_preprocessing/sql_parsing.py](language/xsp/data_preprocessing/sql_parsing.py)
- [language/xsp/data_preprocessing/wikisql_preprocessing.py](language/xsp/data_preprocessing/wikisql_preprocessing.py)

</details>



This guide provides comprehensive instructions for integrating different components of the language repository. It explains how to effectively combine core language models like CANINE and MentionMemory with task-specific systems like XSP and NQL, as well as how to leverage shared utilities for metrics, data processing, and memory management.

For information about individual components, please refer to their respective documentation pages:
- For core language models, see [Core Language Models](#2)
- For task-specific systems, see [Data Processing and Task-Specific Systems](#4)
- For utility frameworks, see [Frameworks and Utilities](#5)

## System Architecture Overview

Before diving into integration details, let's understand the high-level architecture of the language repository and how components relate to each other.

```mermaid
flowchart TD
    subgraph "Core Models"
        CANINE["CANINE<br/>Character-level Model"]
        MentionMemory["MentionMemory<br/>Entity Memory"]
    end
    
    subgraph "Task Systems"
        EntityQA["Entity QA Task"]
        XSP["XSP (NL to SQL)"]
        NQL["Neural Query Language"]
    end
    
    subgraph "Utility Systems"
        Metrics["Metric Utilities"]
        DataProcess["Data Processing"]
        Memory["Memory Management"]
    end
    
    CANINE --> EntityQA
    MentionMemory --> EntityQA
    CANINE --> XSP
    MentionMemory --> NQL
    
    Metrics --> EntityQA
    Metrics --> XSP
    DataProcess --> XSP
    Memory --> MentionMemory
```

Sources: [language/canine/modeling.py](https://github.com/google-research/language/blob/master/language/canine/modeling.py), [language/mentionmemory/tasks/mention_memory_task.py](https://github.com/google-research/language/blob/master/language/mentionmemory/tasks/mention_memory_task.py), [language/xsp/data_preprocessing/abstract_sql_converters.py](https://github.com/google-research/language/blob/master/language/xsp/data_preprocessing/abstract_sql_converters.py), [language/nql/nql/__init__.py](https://github.com/google-research/language/blob/master/language/nql/nql/__init__.py)

## Integration Patterns

The language repository uses several consistent patterns that facilitate component integration.

### Model-Task Integration

The primary integration pattern used in this repository is a task-based architecture where tasks are registered with a registry and bound to specific model classes.

```mermaid
classDiagram
    class BaseTask {
        +build_model(model_config)
        +make_loss_fn(config)
        +make_preprocess_fn(config)
        +make_collater_fn(config)
        +dummy_input(config)
    }
    
    class MentionMemoryTask {
        +model_class: MentionMemoryModel
        +encoder_name: "mention_memory"
        +build_model(model_config)
        +make_loss_fn(config)
    }
    
    class MentionBasedEntityQATask {
        +model_class: MentionMemoryQAModel
        +encoder_name: "mention_memory" 
        +make_loss_fn(config)
    }
    
    class RelationClassifierTask {
        +model_class: RelationClassifierModel
        +build_model(model_config)
        +make_loss_fn(config)
    }
    
    BaseTask <|-- MentionMemoryTask
    BaseTask <|-- MentionBasedEntityQATask
    BaseTask <|-- RelationClassifierTask
```

Sources: [language/mentionmemory/tasks/mention_memory_task.py:69-70](https://github.com/google-research/language/blob/master/language/mentionmemory/tasks/mention_memory_task.py#L69), [language/mentionmemory/tasks/mention_based_entity_qa_task.py:85-86](https://github.com/google-research/language/blob/master/language/mentionmemory/tasks/mention_based_entity_qa_task.py#L85), [language/mentionmemory/tasks/relation_classifier_task.py:106-107](https://github.com/google-research/language/blob/master/language/mentionmemory/tasks/relation_classifier_task.py#L106)

### Data Flow Integration

Components communicate by passing standardized data structures such as dictionary-based batches, ml_collections configs, and tensors with consistent shapes.

```mermaid
flowchart TD
    Input["Input Data"]
    PreprocessFn["make_preprocess_fn()"]
    CollaterFn["make_collater_fn()"]
    Model["model(batch, deterministic)"]
    LossFn["make_loss_fn()"]
    PostprocessFn["make_output_postprocess_fn()"]
    Output["Output Data"]

    Input --> PreprocessFn
    PreprocessFn --> CollaterFn
    CollaterFn --> Model
    Model --> LossFn
    LossFn --> PostprocessFn
    PostprocessFn --> Output
```

Sources: [language/mentionmemory/tasks/mention_memory_task_test.py:148-153](https://github.com/google-research/language/blob/master/language/mentionmemory/tasks/mention_memory_task_test.py#L148), [language/mentionmemory/tasks/text_classifier.py:151-159](https://github.com/google-research/language/blob/master/language/mentionmemory/tasks/text_classifier.py#L151)

## Integrating with CANINE

CANINE is a character-level language model that can be used as a foundation for text processing tasks without requiring tokenization.

### Basic CANINE Integration

To integrate with CANINE, follow these steps:

1. Create a configuration:
```python
config = modeling.CanineModelConfig(
    hidden_size=768,
    num_hidden_layers=12,
    num_attention_heads=12,
    intermediate_size=3072,
    downsampling_rate=4)
```

2. Initialize the model:
```python
model = modeling.CanineModel(
    config=config,
    atom_input_ids=input_ids,        # Character IDs [batch, seq_len]
    atom_input_mask=input_mask,      # Mask [batch, seq_len]
    atom_segment_ids=segment_ids,    # Segment IDs [batch, seq_len]
    is_training=is_training)
```

3. Get outputs for downstream tasks:
```python
sequence_output = model.get_sequence_output()  # [batch, seq_len, hidden_size]
pooled_output = model.get_pooled_output()      # [batch, hidden_size]
```

Sources: [language/canine/modeling.py:77-111](https://github.com/google-research/language/blob/master/language/canine/modeling.py#L77), [language/canine/modeling.py:613-623](https://github.com/google-research/language/blob/master/language/canine/modeling.py#L613)

### Handling Character-Level Outputs

Unlike token-based models, CANINE outputs are at the character level. For tasks that require token-level processing:

```python
# 1. Get character-level encodings
char_encodings = model.get_sequence_output()

# 2. Map character positions to token positions
# (assuming token_ranges contains start/end positions for each token)
token_encodings = []
for batch_idx, sample_ranges in enumerate(token_ranges):
    sample_encodings = []
    for start, end in sample_ranges:
        # Pool character encodings for each token
        token_encoding = char_encodings[batch_idx, start:end, :].mean(axis=0)
        sample_encodings.append(token_encoding)
    token_encodings.append(sample_encodings)
```

Sources: [language/canine/modeling.py:344-368](https://github.com/google-research/language/blob/master/language/canine/modeling.py#L344)

## Integrating with MentionMemory

MentionMemory is an entity-aware memory system that maintains representations of entity mentions and supports entity retrieval operations.

### Memory System Structure

```mermaid
flowchart LR
    subgraph "MentionMemory System"
        InputText["Input Text with<br>Mention Boundaries"]
        MentionExtract["Mention Extraction"]
        MemoryBank["Memory Bank<br>(Entity Mentions)"]
        MemoryRetrieval["Memory Retrieval"]
        EntityRepresentations["Enhanced Entity<br>Representations"]
        
        InputText --> MentionExtract
        MentionExtract --> MemoryRetrieval
        MemoryBank --> MemoryRetrieval
        MemoryRetrieval --> EntityRepresentations
    end
```

Sources: [language/mentionmemory/tasks/mention_memory_task.py](https://github.com/google-research/language/blob/master/language/mentionmemory/tasks/mention_memory_task.py)

### Basic MentionMemory Integration

To integrate with MentionMemory:

1. Define the encoder configuration:
```python
encoder_config = {
    'dtype': 'float32',
    'vocab_size': 30522,
    'memory_key_dim': 64,
    'memory_value_dim': 64,
    'separate_memory_values': False,
    'memory_update_type': 'additive',
    'memory_update_config': {},
    'same_passage_memory_policy': 'disallow',
    'k_top_device': 10,
    'k_top_post_selection': None,
    'rows': 512,
    'splits': 8,
    'max_length': 512,
    'max_positions': 512,
    'hidden_size': 768,
    'intermediate_dim': 3072,
    'num_attention_heads': 12,
    'num_initial_layers': 1,
    'num_final_layers': 1,
    'dropout_rate': 0.1
}
```

2. Create a model configuration:
```python
model_config = {
    'encoder_config': encoder_config
}
config = ml_collections.FrozenConfigDict({'model_config': model_config})
```

3. Initialize the model and memory tables:
```python
# Create empty memory tables
memory_keys = np.random.normal(scale=0.02, size=[rows, table_size // rows, memory_key_dim])
memory_values = memory_keys.reshape(-1, memory_key_dim)
memory_identifiers = np.arange(table_size)
memory_entity_ids = memory_identifiers

# Initialize the model
model = MentionMemoryTask.build_model(config)
variables = model.init(rng, dummy_input)

# Add memory tables to the model constants
variables['constants'] = {
    'encoder': {
        'memory_keys': memory_keys,
        'memory_values': memory_values,
        'memory_identifiers': memory_identifiers,
        'memory_entity_ids': memory_entity_ids
    }
}
```

4. Use the model for entity-aware tasks:
```python
# Run forward pass
outputs, loss_helpers, logging_helpers = model.apply(
    variables, batch, deterministic=False, rngs={'dropout': dropout_rng})

# Access entity-related outputs
memory_attention_weights = loss_helpers['memory_attention_weights']
top_entity_ids = loss_helpers['top_entity_ids']
```

Sources: [language/mentionmemory/tasks/mention_memory_task_test.py:137-190](https://github.com/google-research/language/blob/master/language/mentionmemory/tasks/mention_memory_task_test.py#L137)

## Integrating Task-Specific Systems

### Entity QA Task Integration

For entity-based question answering using MentionMemory:

1. Register a QA task that uses MentionMemory:
```python
@task_registry.register_task('mention_based_entity_qa')
class MentionBasedEntityQATask(entity_qa_task.EntityQATask):
    model_class = MentionMemoryQAModel
    encoder_name = 'mention_memory'
```

2. Define a task-specific loss function:
```python
@classmethod
def make_loss_fn(cls, config):
    def loss_fn(model_config, model_params, model_vars, batch, deterministic, dropout_rng=None):
        variable_dict = {'params': model_params}
        variable_dict.update(model_vars)
        loss_helpers, _ = cls.build_model(model_config).apply(
            variable_dict, batch, deterministic=deterministic, rngs=dropout_rng)
        
        # Extract entity-related information
        qa_attention_weights = loss_helpers['final_memory_attention_weights']
        qa_memory_entity_ids = loss_helpers['final_top_entity_ids']
        qa_entity_ids = batch['mention_target_ids']
        qa_weights = batch['mention_target_weights']
        
        # Compute loss and metrics
        loss, correct_entity_avg_prob, loss_denom = metric_utils.compute_loss_and_prob_from_probs_with_duplicates(
            qa_attention_weights, qa_memory_entity_ids, qa_entity_ids, qa_weights)
        
        # Generate predictions
        predictions_max = get_predictions_max(qa_attention_weights, qa_memory_entity_ids, qa_weights)
        predictions_sum = get_predictions_sum(qa_attention_weights, qa_memory_entity_ids, qa_weights, 
                                            config.entity_vocab_size)
        
        # Compute metrics
        metrics = {
            'agg': {
                'loss': loss,
                'correct_entity_avg_prob': correct_entity_avg_prob,
                'acc_max': acc_max,
                'acc_sum': acc_sum,
                'denominator': loss_denom,
            }
        }
        
        return loss, metrics, auxiliary_output
    
    return loss_fn
```

Sources: [language/mentionmemory/tasks/mention_based_entity_qa_task.py:85-173](https://github.com/google-research/language/blob/master/language/mentionmemory/tasks/mention_based_entity_qa_task.py#L85)

### XSP (NL-to-SQL) Integration

To integrate with XSP for natural language to SQL conversion:

1. Convert natural language to examples:
```python
def convert_to_nl_sql_example(utterance, schema, tokenizer):
    example = NLToSQLExample()
    
    # Populate utterance information
    example = populate_utterance(example, utterance, schema, tokenizer)
    
    # Convert database schema
    table_schemas = abstract_sql_converters.spider_db_to_table_tuples(schema)
    foreign_keys = abstract_sql_converters.spider_db_to_foreign_key_tuples(schema)
    
    # Parse SQL (for training examples)
    if sql_query:
        sql_spans = abstract_sql.parse_sql_to_spans(sql_query)
        abstract_sql_converters.populate_example_from_sql_spans(
            sql_spans, example, anonymize_values=True)
    
    return example
```

2. Process database schemas:
```python
def process_db_schema(db_file):
    with open(db_file) as f:
        db_json = json.load(f)
    
    table_schemas = abstract_sql_converters.spider_db_to_table_tuples(db_json)
    foreign_keys = abstract_sql_converters.spider_db_to_foreign_key_tuples(db_json)
    
    return {
        'table_schemas': table_schemas,
        'foreign_keys': foreign_keys
    }
```

Sources: [language/xsp/data_preprocessing/abstract_sql_converters.py:166-197](https://github.com/google-research/language/blob/master/language/xsp/data_preprocessing/abstract_sql_converters.py#L166), [language/xsp/data_preprocessing/wikisql_preprocessing.py:55-121](https://github.com/google-research/language/blob/master/language/xsp/data_preprocessing/wikisql_preprocessing.py#L55)

### NQL (Neural Query Language) Integration

For integrating with NQL for structured knowledge graph queries:

1. Set up an NQL context:
```python
# Create a context
context = nql.NeuralQueryContext()

# Declare entity types
context.declare_entity_type('person', max_id=10000)
context.declare_entity_type('movie', max_id=50000)

# Declare relations
context.declare_relation('acted_in', 'person', 'movie', 
                        matrix=person_movie_matrix)
context.declare_relation('directed', 'person', 'movie',
                        matrix=director_movie_matrix)
```

2. Define and execute neural queries:
```python
# Create neural query expressions
actor = context.one('Tom_Hanks', 'person')
movies = actor.follow('acted_in')
directors = movies.follow('directed', inverted=-1).filter(lambda x: x != 'Tom_Hanks')

# Execute the query
results = directors.eval(as_dicts=True)
```

Sources: [language/nql/nql/__init__.py:112-557](https://github.com/google-research/language/blob/master/language/nql/nql/__init__.py#L112)

## Utility Integration

### Metrics Utilities

The repository provides common utilities for computing losses and metrics:

```python
# Compute weighted cross-entropy loss
loss, denom = metric_utils.compute_weighted_cross_entropy(
    logits, target_ids, weights)

# Compute weighted accuracy
acc, denom = metric_utils.compute_weighted_accuracy(
    logits, target_ids, weights)

# Compute precision, recall metrics
tp, fp, fn = metric_utils.compute_tp_fp_fn_weighted(
    predictions, labels, weights, ignore_class)
```

Sources: [language/mentionmemory/utils/metric_utils.py:28-62](https://github.com/google-research/language/blob/master/language/mentionmemory/utils/metric_utils.py#L28), [language/mentionmemory/utils/metric_utils.py:65-83](https://github.com/google-research/language/blob/master/language/mentionmemory/utils/metric_utils.py#L65)

### Mention Utilities

For mention processing and operations:

```python
# Compare all mentions to each other
same_ids = mention_utils.all_compare(mention_ids1, mention_ids2)

# Sum values by batch position
sum_per_batch = mention_utils.sum_by_batch_position(
    mention_batch_positions, values, batch_size)

# Get globally consistent batch positions
local_positions, global_positions = mention_utils.get_globally_consistent_batch_positions(
    mention_batch_positions, batch_size)
```

Sources: [language/mentionmemory/utils/mention_utils.py:24-35](https://github.com/google-research/language/blob/master/language/mentionmemory/utils/mention_utils.py#L24), [language/mentionmemory/utils/mention_utils.py:58-91](https://github.com/google-research/language/blob/master/language/mentionmemory/utils/mention_utils.py#L58)

### Jax Utilities

For JAX-specific operations:

```python
# Slice an array based on indices
sliced_array = jax_utils.matmul_slice(array, indices)

# Add values to specific indices in an array
updated_array = jax_utils.matmul_index_add(array, indices, values)
```

Sources: [language/mentionmemory/utils/jax_utils.py:27-59](https://github.com/google-research/language/blob/master/language/mentionmemory/utils/jax_utils.py#L27)

## Best Practices for Integration

### Configuration Management

Standardize configuration using ml_collections:

```python
def create_config():
    config = ml_collections.ConfigDict()
    
    # Model configuration
    config.model_config = ml_collections.ConfigDict()
    config.model_config.encoder_config = ml_collections.ConfigDict({
        'vocab_size': 30522,
        'hidden_size': 768,
        'num_attention_heads': 12,
        # ...other encoder parameters
    })
    
    # Task configuration
    config.seed = 42
    config.per_device_batch_size = 32
    config.learning_rate = 1e-4
    config.max_mentions = 100
    config.max_mention_targets = 10
    
    return config

# For immutable configs
frozen_config = ml_collections.FrozenConfigDict(create_config())
```

Sources: [language/mentionmemory/tasks/mention_memory_task_test.py:145](https://github.com/google-research/language/blob/master/language/mentionmemory/tasks/mention_memory_task_test.py#L145)

### Component Registration Pattern

Use task registry for discoverability and dynamic loading:

```python
@task_registry.register_task('your_task_name')
class YourTask(BaseTask):
    model_class = YourModel
    encoder_name = 'your_encoder'
    
    @classmethod
    def make_loss_fn(cls, config):
        # Implement task-specific loss function
        pass
    
    @staticmethod
    def make_preprocess_fn(config):
        # Implement preprocessing logic
        pass
```

Sources: [language/mentionmemory/tasks/mention_memory_task.py:69](https://github.com/google-research/language/blob/master/language/mentionmemory/tasks/mention_memory_task.py#L69), [language/mentionmemory/tasks/text_classifier.py:80](https://github.com/google-research/language/blob/master/language/mentionmemory/tasks/text_classifier.py#L80)

### Memory Management

For managing memory in MentionMemory:

```python
# 1. Initialize memory with appropriate dimensions
rows = config.model_config.encoder_config.rows
table_size = 10000
memory_key_dim = config.model_config.encoder_config.memory_key_dim

# 2. Create memory tables with proper sharing across devices
memory_table = np.random.rand(rows, table_size // rows, memory_key_dim)
memory_keys = jax.device_put_replicated(memory_table, devices)

# 3. Add to model constants
variables['constants'] = {
    'encoder': {
        'memory_keys': memory_keys,
        'memory_values': memory_values,
        'memory_identifiers': memory_identifiers,
        'memory_entity_ids': memory_entity_ids,
    }
}
```

Sources: [language/mentionmemory/tasks/mention_memory_task_test.py:159-170](https://github.com/google-research/language/blob/master/language/mentionmemory/tasks/mention_memory_task_test.py#L159)

### Testing Integration

Test integration points thoroughly:

```python
def test_integration():
    # 1. Create a small test configuration
    config = ml_collections.FrozenConfigDict({...})
    
    # 2. Initialize model and components
    model = YourTask.build_model(config.model_config)
    preprocessor = YourTask.make_preprocess_fn(config)
    collater = YourTask.make_collater_fn(config)
    loss_fn = YourTask.make_loss_fn(config)
    
    # 3. Create test inputs
    test_examples = [create_test_example() for _ in range(batch_size)]
    processed_examples = [preprocessor(ex) for ex in test_examples]
    batch = collater(stack(processed_examples))
    
    # 4. Run model and verify outputs
    outputs = model(batch, deterministic=True)
    loss, metrics, auxiliary = loss_fn(config.model_config, params, vars, batch, True)
    
    # 5. Check shapes and values
    assert outputs['logits'].shape == expected_shape
    assert metrics['agg']['loss'] >= 0
```

Sources: [language/mentionmemory/tasks/mention_memory_task_test.py:292-304](https://github.com/google-research/language/blob/master/language/mentionmemory/tasks/mention_memory_task_test.py#L292)

## Complete Integration Example

Here's an end-to-end example showing how to integrate multiple components:

```mermaid
flowchart TD
    Input["Input: Text with Entity Mentions"]
    Preprocess["Preprocess: Extract Mentions"]
    Encoder["Encoder: MentionMemory"]
    EntityQA["Task: Entity QA"]
    RelationTask["Task: Relation Classification"]
    Output["Output: Entity Predictions"]
    
    Input --> Preprocess
    Preprocess --> Encoder
    Encoder --> EntityQA
    Encoder --> RelationTask
    EntityQA --> Output
    
    subgraph "Memory Integration"
        MemoryKeys["Memory Keys"]
        MemoryValues["Memory Values"]
        MemoryIds["Memory Entity IDs"]
        
        MemoryKeys --> Encoder
        MemoryValues --> Encoder
        MemoryIds --> Encoder
    end
    
    subgraph "Utility Integration"
        MetricUtils["Metric Utilities"]
        MentionUtils["Mention Utilities"]
        
        MetricUtils --> EntityQA
        MentionUtils --> Preprocess
    end
```

Sources: [language/mentionmemory/tasks/mention_memory_task.py](https://github.com/google-research/language/blob/master/language/mentionmemory/tasks/mention_memory_task.py), [language/mentionmemory/tasks/mention_based_entity_qa_task.py](https://github.com/google-research/language/blob/master/language/mentionmemory/tasks/mention_based_entity_qa_task.py), [language/mentionmemory/tasks/relation_classifier_task.py](https://github.com/google-research/language/blob/master/language/mentionmemory/tasks/relation_classifier_task.py)

By following these integration patterns and best practices, you can effectively combine different components of the language repository to build complex language processing systems tailored to your specific needs.