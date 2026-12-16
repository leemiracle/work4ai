<!-- source: DeepWiki mcp.deepwiki.com · repo google-research/language · page 4 Data Processing and Task-Specific Systems · fetched 2026-11-24 -->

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

