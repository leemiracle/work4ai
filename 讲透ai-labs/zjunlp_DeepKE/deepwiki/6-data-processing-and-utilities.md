<!-- source: DeepWiki mcp.deepwiki.com · repo zjunlp/DeepKE · page 6 Data Processing and Utilities · fetched 2026-11-19 -->

# Data Processing and Utilities

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [example/llm/InstructKGC/data/EE/sample.json](example/llm/InstructKGC/data/EE/sample.json)
- [example/llm/InstructKGC/data/NER/sample.json](example/llm/InstructKGC/data/NER/sample.json)
- [example/llm/InstructKGC/data/NER/schema.json](example/llm/InstructKGC/data/NER/schema.json)
- [example/llm/InstructKGC/data/RE/sample.json](example/llm/InstructKGC/data/RE/sample.json)
- [example/llm/InstructKGC/data/RE/schema.json](example/llm/InstructKGC/data/RE/schema.json)
- [example/llm/InstructKGC/kg2instruction/convert.py](example/llm/InstructKGC/kg2instruction/convert.py)
- [example/llm/InstructKGC/kg2instruction/convert_test.py](example/llm/InstructKGC/kg2instruction/convert_test.py)
- [example/ner/prepare-data/README.md](example/ner/prepare-data/README.md)
- [example/ner/prepare-data/README_CN.md](example/ner/prepare-data/README_CN.md)
- [example/ner/prepare-data/pics/en_input_data_format.png](example/ner/prepare-data/pics/en_input_data_format.png)
- [example/ner/prepare-data/pics/en_output_data_format.png](example/ner/prepare-data/pics/en_output_data_format.png)
- [example/ner/prepare-data/prepare_weaksupervised_data.py](example/ner/prepare-data/prepare_weaksupervised_data.py)
- [example/re/few-shot/DA/DA.py](example/re/few-shot/DA/DA.py)
- [example/re/few-shot/DA/README.md](example/re/few-shot/DA/README.md)
- [example/re/few-shot/DA/merge_dataset.py](example/re/few-shot/DA/merge_dataset.py)

</details>



This page documents the data processing utilities and workflows in the DeepKE framework. These utilities enable tasks like data format conversion, augmentation, and preparation that support knowledge extraction tasks. For information about specific knowledge extraction components like NER, RE, or Triple Extraction, see the corresponding pages ([Named Entity Recognition](#5.1), [Relation Extraction](#5.2), and [Triple Extraction](#5.4)).

## Data Processing Workflows

DeepKE provides several data processing workflows that transform raw text into suitable formats for knowledge extraction models. These include weak supervision for entity recognition, data augmentation for few-shot learning, and instruction generation for LLM-based knowledge extraction.

```mermaid
flowchart TD
    subgraph "Input Data Sources"
        RawText["Raw Text"]
        EntityDict["Entity Dictionary"]
        RelationData["Relation Examples"]
        NERData["NER Data"]
        IESchema["Information Extraction Schema"]
    end
    
    subgraph "Data Processing Tools"
        WeakSup["Dictionary-based Weak Supervision"]
        DataAug["Data Augmentation"]
        InstConv["Instruction Conversion"]
    end
    
    subgraph "Output Formats"
        BIOFormat["BIO-formatted Data"]
        AugmentedData["Augmented Training Data"]
        Instructions["LLM Instructions"]
    end
    
    RawText --> WeakSup
    EntityDict --> WeakSup
    WeakSup --> BIOFormat
    
    RelationData --> DataAug
    DataAug --> AugmentedData
    
    NERData --> InstConv
    RelationData --> InstConv
    IESchema --> InstConv
    InstConv --> Instructions
```

Sources: 
- [example/ner/prepare-data/prepare_weaksupervised_data.py]()
- [example/re/few-shot/DA/DA.py]()
- [example/llm/InstructKGC/kg2instruction/convert.py]()

## Dictionary-based Weak Supervision for NER

For Named Entity Recognition (NER), DeepKE provides a weak supervision approach that automatically generates labeled data from raw text using entity dictionaries. This approach is especially useful when manually labeled data is scarce.

### Process Overview

The weak supervision tool uses Jieba for Chinese or simple tokenization for English, combined with entity dictionaries to assign BIO (Beginning-Inside-Outside) tags to tokens.

```mermaid
flowchart LR
    RawText["Raw Text"] --> Tokenization
    EntityDict["Entity Dictionary\n(CSV Format)"] --> AddToJieba["Add Entities to Jieba"]
    AddToJieba --> Tokenization["Tokenization/Segmentation"]
    Tokenization --> POSTagging["POS Tagging"]
    POSTagging --> BIOTagging["BIO Tagging"]
    BIOTagging --> DataSplit["Train/Dev/Test Split"]
    DataSplit --> Output["BIO-formatted Files"]
```

Sources: 
- [example/ner/prepare-data/prepare_weaksupervised_data.py]()
- [example/ner/prepare-data/README.md]()

### Entity Dictionary Format

The entity dictionary is a CSV file with two columns:
1. Entity text
2. Entity type 

Example:

| Entity | Label |
|--------|-------|
| Washington | LOC |
| Google | ORG |
| Einstein | PER |

### Usage

The weak supervision tool can be run with the following command:

```bash
python prepare_weaksupervised_data.py --language [cn|en] --dict_dir vocab_dict.csv
```

Key parameters:
- `--language`: Choose between Chinese (`cn`) or English (`en`)
- `--source_dir`: Directory containing raw text files (default: `source_data`)
- `--dict_dir`: Path to entity dictionary CSV file
- `--train_rate`, `--dev_rate`, `--test_rate`: Distribution of output data (default: 0.8:0.1:0.1)

### Output Format

The tool generates three files:
- `example_{language}_train.txt`
- `example_{language}_dev.txt`
- `example_{language}_test.txt`

Each follows the BIO tagging format:

```
Apple O
Inc. O
is O
a O
company O
from O
Cupertino B-LOC
, O
California B-LOC
. O

```

Sources: 
- [example/ner/prepare-data/prepare_weaksupervised_data.py]()
- [example/ner/prepare-data/README.md]()
- [example/ner/prepare-data/README_CN.md]()

## Data Augmentation for Few-Shot Learning

DeepKE provides data augmentation tools to address the challenge of limited training data in few-shot learning scenarios. These tools are particularly useful for relation extraction tasks with limited annotated examples.

### Augmentation Methods

```mermaid
flowchart TD
    Input["Input Data"] --> Language{"Language?"}
    Language -->|English| EnMethods["English DA Methods"]
    Language -->|Chinese| CnMethods["Chinese DA Methods"]
    
    subgraph "English Methods (nlpaug)"
        Word2Vec["Word2Vec\nSubstitution"]
        TFIDF["TF-IDF\nSubstitution"]
        BERTCtx["BERT Context\nEmbedding"]
        RoBERTaCtx["RoBERTa Context\nEmbedding"]
        RandomSwap["Random Word\nSwapping"]
        WordNet["WordNet\nSynonym"]
    end
    
    subgraph "Chinese Methods (nlpcda)"
        Synonym["Synonym\nReplacement"]
    end
    
    EnMethods --> Word2Vec & TFIDF & BERTCtx & RoBERTaCtx & RandomSwap & WordNet
    CnMethods --> Synonym
    
    subgraph "Augmentation Locations"
        Sent1["Context Part 1"]
        Ent1["Entity 1"]
        Sent2["Context Part 2"]
        Ent2["Entity 2"]
        Sent3["Context Part 3"]
    end
    
    Word2Vec & TFIDF & BERTCtx & RoBERTaCtx & RandomSwap & WordNet & Synonym --> Sent1 & Ent1 & Sent2 & Ent2 & Sent3
    
    Sent1 & Ent1 & Sent2 & Ent2 & Sent3 --> Merge["Merge Components"]
    Merge --> Filter["Filter Duplicates"]
    Filter --> Output["Augmented Dataset"]
```

Sources:
- [example/re/few-shot/DA/DA.py]()
- [example/re/few-shot/DA/README.md]()

### Implementation Details

The data augmentation pipeline:
1. Splits each input example into parts (context and entities)
2. Applies augmentation to selected parts
3. Merges parts back into complete examples
4. Filters out duplicates using `merge_dataset.py`

For English, augmentation is implemented using the `nlpaug` library, while Chinese augmentation uses `nlpcda`.

### Usage

To apply data augmentation:

```bash
python DA.py -i train.txt -o aug -d word_embedding_bert -mn bert-base-uncased -l sent1 sent2 sent3
```

Key parameters:
- `-i/--input_file`: Path to the input training file
- `-o/--output_dir`: Directory for storing augmented data
- `-l/--locations`: Which parts to augment (sent1, sent2, sent3, ent1, ent2)
- `-d/--DAmethod`: Augmentation method to use
- `-mn/--model_name`: Model name for contextualized embedding methods
- `-cr/--change_rate`: Text modification rate (for Chinese)

To merge and filter datasets:

```bash
python merge_dataset.py -i train.txt aug/aug.txt -o aug/merge.txt
```

Sources:
- [example/re/few-shot/DA/DA.py]()
- [example/re/few-shot/DA/merge_dataset.py]()
- [example/re/few-shot/DA/README.md]()

## Data Conversion for Instruction-based Knowledge Extraction

DeepKE provides utilities to convert standard knowledge extraction datasets into instruction formats suitable for large language models (LLMs). This enables users to apply instruction-tuned LLMs for knowledge extraction tasks.

### Conversion Process

```mermaid
flowchart TD
    Input["Input Dataset"] --> SchemaExtract["Schema Extraction"]
    SchemaFile["Schema File\n(Optional)"] --> SchemaLoad["Schema Loading"]
    SchemaExtract --> SchemaOrLoad{"Schema\nSource?"}
    SchemaLoad --> SchemaOrLoad
    SchemaOrLoad --> SchemaNegative["Negative Schema Sampling"]
    
    Input --> TaskSelection["Task Selection\n(NER/RE/EE/EET/EEA)"]
    
    TaskSelection --> ConverterSelection["Converter Selection"]
    SchemaNegative --> ConverterSelection
    
    Input --> InstanceProcessing["Instance Processing"]
    InstanceProcessing --> NegativeSampling["Instance Negative Sampling"]
    NegativeSampling --> RandomSort["Optional Random Sorting"]
    
    RandomSort --> FormatSelection["Instruction Format Selection"]
    ConverterSelection --> FormatSelection
    
    FormatSelection --> Output["Output Instructions"]
```

Sources:
- [example/llm/InstructKGC/kg2instruction/convert.py]()
- [example/llm/InstructKGC/kg2instruction/convert_test.py]()

### Supported Tasks

The conversion utilities support multiple knowledge extraction tasks:

| Task | Description | Input Example Format | Output Format |
|------|-------------|---------------------|---------------|
| NER  | Named Entity Recognition | `{"text": "...", "entity": [{"entity": "...", "entity_type": "..."}]}` | Instruction + entities list |
| RE   | Relation Extraction | `{"text": "...", "relation": [{"head": "...", "relation": "...", "tail": "..."}]}` | Instruction + relations list |
| EE   | Event Extraction | `{"text": "...", "event": [{"event_trigger": "...", "event_type": "...", "arguments": [{"argument": "...", "role": "..."}]}]}` | Instruction + events list |
| EET  | Event Extraction (Trigger) | Same as EE | Instruction + event triggers |
| EEA  | Event Extraction (Arguments) | Same as EE | Instruction + event arguments |

### Schema Files

Schema files define the types of entities, relations, and events for extraction. Example structure:

```
NER schema:
["Person", "Organization", "Location"]
[]
{}

RE schema:
[]
["founder", "CEO", "birthPlace", "worksFor", ...]
{}

EE schema:
["Acquisition", "Merger", "Bankruptcy", ...]
["acquirer", "acquired", "date", ...]
{"Acquisition": ["acquirer", "acquired", "date", ...], ...}
```

### Usage

```bash
python kg2instruction/convert.py \
    --src_path data/NER/sample.json \
    --tgt_path data/NER/processed.json \
    --schema_path data/NER/schema.json \
    --language zh \
    --task NER \
    --sample -1 \
    --neg_ratio 1 \
    --neg_schema 1 \
    --random_sort
```

Key parameters:
- `--src_path`: Source dataset path
- `--tgt_path`: Output path
- `--schema_path`: Schema definition
- `--language`: Language (zh/en)
- `--task`: Task type (NER/RE/EE/EET/EEA)
- `--sample`: Instruction format (-1 for random)
- `--neg_ratio`: Ratio of negative samples
- `--neg_schema`: Ratio of negative schema elements
- `--random_sort`: Whether to randomly sort schema elements

Sources:
- [example/llm/InstructKGC/kg2instruction/convert.py]()
- [example/llm/InstructKGC/kg2instruction/convert_test.py]()
- [example/llm/InstructKGC/data/RE/schema.json]()
- [example/llm/InstructKGC/data/NER/schema.json]()

## Data Formats and Utilities

DeepKE supports various data formats for different knowledge extraction tasks. Here's an overview of the key formats and utilities for handling them.

### Standard Data Formats

```mermaid
flowchart TD
    subgraph "NER Data Format"
        NERInput["Input: Raw Text"]
        NEROutput["Output: Entity List"]
        NERInput --> NERProcess["NER Processing"]
        NERProcess --> NEROutput
        NERFormat["Format:\n{\n  text: str,\n  entity: [{\n    entity: str,\n    entity_type: str\n  }]\n}"]
    end
    
    subgraph "RE Data Format"
        REInput["Input: Text with Entities"]
        REOutput["Output: Relation List"]
        REInput --> REProcess["RE Processing"]
        REProcess --> REOutput
        REFormat["Format:\n{\n  text: str,\n  relation: [{\n    head: str,\n    relation: str,\n    tail: str\n  }]\n}"]
    end
    
    subgraph "EE Data Format"
        EEInput["Input: Event Text"]
        EEOutput["Output: Event List"]
        EEInput --> EEProcess["EE Processing"]
        EEProcess --> EEOutput
        EEFormat["Format:\n{\n  text: str,\n  event: [{\n    event_trigger: str,\n    event_type: str,\n    arguments: [{\n      argument: str,\n      role: str\n    }]\n  }]\n}"]
    end
```

Sources:
- [example/llm/InstructKGC/data/NER/sample.json]()
- [example/llm/InstructKGC/data/RE/sample.json]()
- [example/llm/InstructKGC/data/EE/sample.json]()

### Utility Functions

The codebase includes several utility functions for data processing:

1. **stable_hash** - Creates consistent hashes for text inputs to generate stable IDs
2. **get_schema** - Extracts schema information from datasets
3. **get_positive_type_role** - Extracts positive entity/relation types from annotations
4. **random sorting functions** - Sort entities/relations randomly for diverse instruction generation:
   - `ent_sort` - Sorts entities by type and position
   - `rel_sort` - Sorts relations by type and entity positions
   - `ee_sort` - Sorts events by type and arguments
   - `eet_sort` - Sorts event triggers

These utilities are used across different data processing components to ensure consistent handling of knowledge extraction data formats.

Sources:
- [example/llm/InstructKGC/kg2instruction/convert.py]()

## Integration with DeepKE Components

The data processing utilities are integrated with other DeepKE components, particularly the knowledge extraction modules for NER, RE, and event extraction.

```mermaid
flowchart LR
    subgraph "Data Processing"
        WeakSup["Weak Supervision"]
        DataAug["Data Augmentation"]
        InstConv["Instruction Conversion"]
    end
    
    subgraph "Knowledge Extraction"
        NER["Named Entity Recognition"]
        RE["Relation Extraction"]
        EE["Event Extraction"]
        LLM["LLM-based Extraction"]
    end
    
    WeakSup --> NER
    DataAug --> RE
    InstConv --> LLM
    
    BIOData["BIO-formatted Data"] --> WeakSup
    WeakSup --> NERData["NER Training Data"]
    NERData --> NER
    
    REData["RE Examples"] --> DataAug
    DataAug --> AugmentedRE["Augmented RE Data"]
    AugmentedRE --> RE
    
    KEData["Knowledge Extraction Data"] --> InstConv
    InstConv --> Instructions["LLM Instructions"]
    Instructions --> LLM
    
    Schema["Schema Definitions"] --> InstConv
    Schema --> NER & RE & EE
```

Sources:
- Repository architecture diagrams
- [example/ner/prepare-data/prepare_weaksupervised_data.py]()
- [example/re/few-shot/DA/DA.py]()
- [example/llm/InstructKGC/kg2instruction/convert.py]()

## Summary

DeepKE provides a comprehensive set of data processing utilities that support various knowledge extraction tasks:

1. **Dictionary-based Weak Supervision** - Automatically generates NER training data from raw text using entity dictionaries
2. **Data Augmentation** - Expands limited training data for few-shot learning scenarios
3. **Instruction Conversion** - Transforms standard knowledge extraction datasets into instruction formats for LLMs
4. **Schema Management** - Defines and handles entity types, relation types, and event structures

These utilities allow users to adapt DeepKE to different domains and scenarios, particularly when labeled data is scarce or when integrating with large language models for knowledge extraction.

---

