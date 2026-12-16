<!-- source: DeepWiki mcp.deepwiki.com · repo google-research/language · page 1 Overview · fetched 2026-11-24 -->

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

