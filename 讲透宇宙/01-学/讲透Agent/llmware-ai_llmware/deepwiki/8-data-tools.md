<!-- source: DeepWiki mcp.deepwiki.com · repo llmware-ai/llmware · page 8 Data Tools · fetched 2026-11-13 -->

# Data Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/Models/using-whisper-cpp-sample-files.py](examples/Models/using-whisper-cpp-sample-files.py)
- [llmware/dataset_tools.py](llmware/dataset_tools.py)
- [llmware/gguf_configs.py](llmware/gguf_configs.py)
- [llmware/graph.py](llmware/graph.py)
- [llmware/setup.py](llmware/setup.py)
- [llmware/status.py](llmware/status.py)
- [llmware/web_services.py](llmware/web_services.py)

</details>



Data Tools provide utilities for data preparation, setup, and dataset generation within the llmware framework. These tools enable users to download sample data, create training datasets from document libraries, integrate with external web services, and track processing status. For information about document parsing and text processing, see [Document Processing](#5). For model training and fine-tuning workflows, see [Models](#4).

## Overview

The Data Tools ecosystem consists of several interconnected components that support the entire data pipeline from acquisition to model-ready datasets:

```mermaid
graph TB
    subgraph "Data Acquisition"
        Setup["Setup<br/>Sample File Downloads"]
        WebServices["Web Services<br/>External Data Sources"]
    end
    
    subgraph "Data Processing"
        Library["Library<br/>Document Collection"]
        Graph["Graph<br/>NLP Analytics"]
        Status["Status<br/>Progress Tracking"]
    end
    
    subgraph "Dataset Generation"
        Datasets["Datasets<br/>Training Data Creation"]
        DatasetTypes["Dataset Types<br/>Text, Dialog, Visual"]
    end
    
    subgraph "External Sources"
        S3Bucket["AWS S3 Bucket<br/>llmware-sample-files"]
        Wikipedia["Wikipedia API"]
        YahooFinance["Yahoo Finance API"]
        WebSites["Website Scraping"]
    end
    
    Setup --> S3Bucket
    WebServices --> Wikipedia
    WebServices --> YahooFinance
    WebServices --> WebSites
    
    Setup --> Library
    WebServices --> Library
    Library --> Graph
    Library --> Datasets
    
    Graph --> Status
    Datasets --> Status
    
    Datasets --> DatasetTypes
```

Sources: [llmware/setup.py:1-180](), [llmware/dataset_tools.py:1-50](), [llmware/web_services.py:1-50](), [llmware/status.py:1-50](), [llmware/graph.py:1-50]()

## Setup Utilities

The `Setup` class provides methods for downloading and organizing sample data files from external sources.

### Sample File Management

```mermaid
graph LR
    subgraph "Setup Methods"
        LoadSampleFiles["load_sample_files()"]
        LoadVoiceFiles["load_voice_sample_files()"]
        LoadSelectedFiles["load_selected_sample_files()"]
    end
    
    subgraph "Sample Categories"
        AgreementsLarge["AgreementsLarge<br/>~80 contracts"]
        Agreements["Agreements<br/>~15 employment"]
        UNResolutions["UN-Resolutions-500<br/>500 UN docs"]
        Invoices["Invoices<br/>~40 invoice samples"]
        FinDocs["FinDocs<br/>~15 financial reports"]
        SmallLibrary["SmallLibrary<br/>~10 mixed docs"]
        VoiceFiles["Voice Files<br/>WAV samples"]
    end
    
    subgraph "Storage"
        LLMWarePath["llmware_path/sample_files/"]
        CloudBucket["CloudBucketManager<br/>S3 Downloads"]
    end
    
    LoadSampleFiles --> AgreementsLarge
    LoadSampleFiles --> Agreements
    LoadSampleFiles --> UNResolutions
    LoadSampleFiles --> Invoices
    LoadSampleFiles --> FinDocs
    LoadSampleFiles --> SmallLibrary
    
    LoadVoiceFiles --> VoiceFiles
    
    LoadSampleFiles --> CloudBucket
    LoadVoiceFiles --> CloudBucket
    LoadSelectedFiles --> CloudBucket
    
    CloudBucket --> LLMWarePath
```

Sources: [llmware/setup.py:74-103](), [llmware/setup.py:106-144](), [llmware/setup.py:147-179]()

### Key Setup Operations

| Method | Purpose | Configuration |
|--------|---------|---------------|
| `load_sample_files()` | Downloads document samples | `over_write` parameter |
| `load_voice_sample_files()` | Downloads audio samples | `small_only`, `over_write` |
| `load_selected_sample_files()` | Downloads specific folder | `sample_folder` parameter |

The setup process integrates with `CloudBucketManager` for S3 operations and automatically creates the required directory structure under `LLMWareConfig.get_llmware_path()`.

Sources: [llmware/setup.py:36-180]()

## Web Services Integration

The web services module provides connectors to external data sources for enriching document collections and creating datasets.

### Web Service Components

```mermaid
graph TB
    subgraph "Web Services Classes"
        WikiKB["WikiKnowledgeBase<br/>Wikipedia API"]
        YFinance["YFinance<br/>Yahoo Finance API"]
        WebParser["WebSiteParser<br/>HTML Scraping"]
    end
    
    subgraph "Wikipedia Operations"
        GetArticle["get_article(article_name)"]
        SearchWiki["search_wikipedia(query)"]
        WikiAPI["wikipedia.org/w/api.php"]
    end
    
    subgraph "Finance Operations"
        GetCompany["get_company_summary(ticker)"]
        GetFinancial["get_financial_summary(ticker)"]
        GetStock["get_stock_summary(ticker)"]
        YFinanceAPI["yfinance.Ticker()"]
    end
    
    subgraph "Web Scraping Operations"
        ParseHTML["website_main_processor()"]
        ImageHandler["image_handler()"]
        LinkHandler["link_handler()"]
        BeautifulSoup["BeautifulSoup + lxml"]
    end
    
    WikiKB --> GetArticle
    WikiKB --> SearchWiki
    GetArticle --> WikiAPI
    SearchWiki --> WikiAPI
    
    YFinance --> GetCompany
    YFinance --> GetFinancial
    YFinance --> GetStock
    GetCompany --> YFinanceAPI
    GetFinancial --> YFinanceAPI
    GetStock --> YFinanceAPI
    
    WebParser --> ParseHTML
    WebParser --> ImageHandler
    WebParser --> LinkHandler
    ParseHTML --> BeautifulSoup
    ImageHandler --> BeautifulSoup
    LinkHandler --> BeautifulSoup
```

Sources: [llmware/web_services.py:32-107](), [llmware/web_services.py:109-337](), [llmware/web_services.py:339-863]()

### Wikipedia Knowledge Base

The `WikiKnowledgeBase` class provides structured access to Wikipedia content:

- **Article Retrieval**: `get_article()` method returns title, summary, and full text
- **Search Functionality**: `search_wikipedia()` method returns paginated search results
- **Error Handling**: Graceful handling of missing articles and connection issues

Sources: [llmware/web_services.py:36-106]()

### Yahoo Finance Integration

The `YFinance` class extracts financial data with predefined key sets:

- **Company Summary**: Basic company information and business details
- **Financial Summary**: Revenue, EBITDA, margins, and growth metrics  
- **Stock Summary**: Price data, ratios, and trading metrics
- **Risk Summary**: Governance risk scores and assessments

Sources: [llmware/web_services.py:113-336]()

## Dataset Generation

The `Datasets` class provides comprehensive tools for creating model-ready training datasets from library content and external sources.

### Dataset Types and Architecture

```mermaid
graph TB
    subgraph "Dataset Builder Methods"
        BuildTextDS["build_text_ds()<br/>Unsupervised text chunks"]
        BuildHeadlineTopic["build_gen_ds_headline_topic_prompter()<br/>Headline-text pairs"]
        BuildHeadlineXSum["build_gen_ds_headline_text_xsum()<br/>Summarization pairs"]
        BuildDialogDS["build_gen_dialog_ds()<br/>Conversation turns"]
        BuildPromptHistory["build_gen_ds_from_prompt_history()<br/>AI interaction logs"]
        BuildVisualDS["build_visual_ds_image_labels()<br/>Image-text pairs"]
        BuildTextCompletion["build_gen_ds_targeted_text_completion()<br/>Completion tasks"]
    end
    
    subgraph "Prompt Wrappers"
        HumanBot["human_bot<br/><human>: / <bot>:"]
        Alpaca["alpaca<br/>Instruction/Response"]
        ChatGPT["chat_gpt<br/>System/User/Assistant"]
        Dict["dict<br/>Raw dictionary format"]
    end
    
    subgraph "Data Sources"
        CollectionRetrieval["CollectionRetrieval<br/>Library queries"]
        PromptState["PromptState<br/>AI interaction logs"]
        LibraryContent["Library text/tables/images"]
    end
    
    subgraph "Output Structure"
        TrainingSamples["training_samples_*.jsonl"]
        ValidationSamples["validation_samples_*.jsonl"]
        TestingSamples["testing_samples_*.jsonl"]
        ManifestJSON["manifest.json<br/>Dataset metadata"]
    end
    
    BuildTextDS --> HumanBot
    BuildHeadlineTopic --> HumanBot
    BuildHeadlineXSum --> Alpaca
    BuildDialogDS --> ChatGPT
    BuildPromptHistory --> Dict
    
    BuildTextDS --> CollectionRetrieval
    BuildDialogDS --> CollectionRetrieval
    BuildPromptHistory --> PromptState
    
    BuildTextDS --> TrainingSamples
    BuildTextDS --> ValidationSamples
    BuildTextDS --> TestingSamples
    BuildTextDS --> ManifestJSON
```

Sources: [llmware/dataset_tools.py:114-172](), [llmware/dataset_tools.py:391-604](), [llmware/dataset_tools.py:606-768]()

### Dataset Configuration

| Parameter | Type | Purpose | Default |
|-----------|------|---------|---------|
| `validation_split` | float | Validation data percentage | 0.1 |
| `testing_split` | float | Testing data percentage | 0.1 |
| `file_batch_size` | int | Samples per file | 50000 |
| `text_sample_max_len` | int | Character limit | 512 |
| `ds_id_mode` | str | ID generation method | "uuid" |

Sources: [llmware/dataset_tools.py:38-89]()

### Prompt Template Wrappers

The dataset generation system supports multiple prompt template formats:

```python
# Alpaca format structure
{
    "intro_blurb": "Below is an instruction that describes a task...",
    "user_separator": " ### Instruction: ",
    "response_separator": " ### Response: ",
    "end_of_text_separator": "<|endoftext|>"
}

# Human-Bot format structure  
{
    "user_separator": "<human>: ",
    "response_separator": "\n<bot>: ",
    "end_of_text_separator": "<|endoftext|>"
}

# ChatGPT format structure
[
    {"role": "system", "content": "system_instruction"},
    {"role": "user", "content": "user_message"}, 
    {"role": "assistant", "content": "assistant_response"}
]
```

Sources: [llmware/dataset_tools.py:93-105](), [llmware/dataset_tools.py:259-276](), [llmware/dataset_tools.py:278-308](), [llmware/dataset_tools.py:310-341]()

## Status Tracking and Monitoring

The `Status` class provides real-time monitoring of long-running operations like parsing and embedding.

### Status Architecture

```mermaid
graph LR
    subgraph "Status Operations"
        StatusClass["Status(account_name)"]
        PDFStatus["get_pdf_parsing_status()"]
        OfficeStatus["get_office_parsing_status()"]
        EmbedStatus["get_embedding_status()"]
        NewEmbedStatus["new_embedding_status()"]
        IncrementStatus["increment_embedding_status()"]
    end
    
    subgraph "Database Layer"
        CollectionWriter["CollectionWriter('status')"]
        CollectionRetrieval["CollectionRetrieval('status')"]
        StatusSchema["LLMWareTableSchema.get_status_schema()"]
    end
    
    subgraph "Status Structure"
        StatusKey["status_key<br/>library_operation_jobid"]
        StatusSummary["summary<br/>'X of Y blocks'"]
        StatusTiming["start_time / end_time"]
        StatusProgress["current / total / units"]
    end
    
    StatusClass --> PDFStatus
    StatusClass --> OfficeStatus
    StatusClass --> EmbedStatus
    StatusClass --> NewEmbedStatus
    StatusClass --> IncrementStatus
    
    PDFStatus --> CollectionRetrieval
    EmbedStatus --> CollectionRetrieval
    NewEmbedStatus --> CollectionWriter
    IncrementStatus --> CollectionWriter
    
    CollectionWriter --> StatusSchema
    CollectionRetrieval --> StatusSchema
    
    StatusSchema --> StatusKey
    StatusSchema --> StatusSummary
    StatusSchema --> StatusTiming
    StatusSchema --> StatusProgress
```

Sources: [llmware/status.py:28-156]()

### Status Key Generation

Status operations use standardized key patterns for tracking:

- PDF Parsing: `{library_name}_pdf_parser_{job_id}`
- Office Parsing: `{library_name}_office_parser_{job_id}`  
- Embedding: `{library_name}_embedding_{embedding_model}`

Sources: [llmware/status.py:64-84](), [llmware/status.py:151-155]()

## Graph Analytics and NLP Tools

The `Graph` class provides advanced NLP analytics and knowledge graph generation capabilities.

### Graph Processing Pipeline

```mermaid
graph TB
    subgraph "Graph Build Process"
        BOWBuilder["bow_builder()<br/>Bag-of-Words generation"]
        MCWBuilder["mcw_builder()<br/>Most Common Words"]
        GraphBuilder["build_graph_raw()<br/>Co-occurrence matrix"]
        BGTextPackage["bg_text_package()<br/>Text export"]
    end
    
    subgraph "C Library Integration"
        TextExtractHandler["text_extract_main_handler<br/>C function"]
        GraphHandler["graph_builder<br/>C function"]
        ModUtility["_mod_utility<br/>Graph C modules"]
    end
    
    subgraph "File Outputs"
        BOWFiles["bow*.txt<br/>Token sequences"]
        MCWFile["most_common_words.txt"]
        VocabLookup["vocab_lookup.json"]
        TokenLookup["token_lookup.json"]
        BigramsFile["bigrams.txt"]
        BGFile["bg.txt<br/>Co-occurrence matrix"]
        ManifestFile["manifest.json<br/>Graph metadata"]
    end
    
    subgraph "Analytics Products"
        KnowledgeGraph["retrieve_knowledge_graph()<br/>Context relationships"]
        MCWCounts["retrieve_mcw_counts()<br/>Frequency data"]
        BigramPairs["retrieve_bigrams()<br/>Word pairs"]
        GraphExport["export_graph_to_visualize()<br/>Node/edge data"]
    end
    
    BOWBuilder --> TextExtractHandler
    MCWBuilder --> BOWFiles
    GraphBuilder --> GraphHandler
    
    TextExtractHandler --> ModUtility
    GraphHandler --> ModUtility
    
    BOWBuilder --> BOWFiles
    MCWBuilder --> MCWFile
    MCWBuilder --> VocabLookup
    MCWBuilder --> TokenLookup
    MCWBuilder --> BigramsFile
    GraphBuilder --> BGFile
    
    BGFile --> KnowledgeGraph
    MCWFile --> MCWCounts
    BigramsFile --> BigramPairs
    KnowledgeGraph --> GraphExport
    
    BOWBuilder --> ManifestFile
    MCWBuilder --> ManifestFile
    GraphBuilder --> ManifestFile
```

Sources: [llmware/graph.py:132-212](), [llmware/graph.py:214-294](), [llmware/graph.py:296-470](), [llmware/graph.py:472-581]()

### Graph Configuration Parameters

| Parameter | Default | Purpose |
|-----------|---------|---------|
| `vocab_len_max` | 50000 | Maximum vocabulary size |
| `targets_len_max` | 5000 | Maximum target words |
| `context_len_max` | 10000 | Maximum context window |
| `bow_max` | 10000000 | Max BOW file size |
| `bigram_count` | 100 | Number of bigrams to extract |

Sources: [llmware/graph.py:48-58]()

## Configuration and Integration

Data Tools integrate with the broader llmware configuration system through several key configuration points:

### Configuration Dependencies

```mermaid
graph LR
    subgraph "Configuration Classes"
        LLMWareConfig["LLMWareConfig<br/>Global settings"]
        GGUFConfigs["GGUFConfigs<br/>Model settings"]
        LLMWareTableSchema["LLMWareTableSchema<br/>Database schemas"]
    end
    
    subgraph "Storage Paths"
        LLMWarePath["get_llmware_path()<br/>Base workspace"]
        TmpPath["get_tmp_path()<br/>Temporary files"]
        DatasetPath["library.dataset_path<br/>Dataset storage"]
        NLPPath["library.nlp_path<br/>Graph analytics"]
    end
    
    subgraph "Database Configuration"
        ActiveDB["get_active_db()<br/>Database type"]
        DBUriString["get_db_uri_string()<br/>Connection string"]
        SampleBucket["llmware_sample_files_bucket"]
    end
    
    LLMWareConfig --> LLMWarePath
    LLMWareConfig --> TmpPath
    LLMWareConfig --> ActiveDB
    LLMWareConfig --> DBUriString
    LLMWareConfig --> SampleBucket
    
    LLMWareTableSchema --> ActiveDB
    GGUFConfigs --> LLMWareConfig
```

Sources: [llmware/setup.py:79-95](), [llmware/dataset_tools.py:54-64](), [llmware/status.py:52-58](), [llmware/graph.py:225-246]()

The Data Tools ecosystem provides a comprehensive foundation for data acquisition, processing, and preparation within llmware, enabling seamless transitions from raw data sources to model-ready training datasets while maintaining full observability through status tracking and analytics.

---

