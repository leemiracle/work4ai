<!-- source: DeepWiki mcp.deepwiki.com · repo llmware-ai/llmware · page 7 Use Cases · fetched 2026-11-13 -->

# Use Cases

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/Notebooks/NoteBook_Examples/agent_multistep_analysis_nb.ipynb](examples/Notebooks/NoteBook_Examples/agent_multistep_analysis_nb.ipynb)
- [examples/Notebooks/NoteBook_Examples/agent_with_custom_tables_example.ipynb](examples/Notebooks/NoteBook_Examples/agent_with_custom_tables_example.ipynb)
- [examples/Notebooks/NoteBook_Examples/ner_retrieval.ipynb](examples/Notebooks/NoteBook_Examples/ner_retrieval.ipynb)
- [examples/Notebooks/NoteBook_Examples/not_found_extract_with_lookup.ipynb](examples/Notebooks/NoteBook_Examples/not_found_extract_with_lookup.ipynb)
- [examples/Notebooks/NoteBook_Examples/sentiment_analysis.ipynb](examples/Notebooks/NoteBook_Examples/sentiment_analysis.ipynb)
- [examples/Notebooks/NoteBook_Examples/slim_extract_multiquery_nb.ipynb](examples/Notebooks/NoteBook_Examples/slim_extract_multiquery_nb.ipynb)
- [examples/Notebooks/NoteBook_Examples/whispercpp_nb.ipynb](examples/Notebooks/NoteBook_Examples/whispercpp_nb.ipynb)
- [examples/README.md](examples/README.md)

</details>



This page demonstrates practical applications and deployment patterns for llmware across different scenarios. It shows how the core components work together to solve real-world problems, from document analysis to multi-step agent workflows.

For detailed implementation guides on specific components, see [Core Components](#3). For model-specific applications, see [Models](#4). For production deployment considerations, see [Deployment Patterns](#7.3).

## Document Analysis and RAG Applications

llmware provides comprehensive support for Retrieval Augmented Generation (RAG) workflows, enabling document analysis, question-answering, and knowledge extraction from various document types.

### Contract and Legal Document Analysis

The platform excels at analyzing complex legal documents through its parsing and retrieval capabilities. The `Library` class manages document collections while specialized models extract structured information.

```mermaid
graph TD
    subgraph "Document Ingestion"
        PDF["PDF/DOCX Files"] --> Parser["Parser.parse_one()"]
        Parser --> Library["Library.add_files()"]
        Library --> TextDB["text_collection DB"]
    end
    
    subgraph "Knowledge Extraction"
        Library --> EmbeddingHandler["EmbeddingHandler.install_new_embedding()"]
        EmbeddingHandler --> VectorDB["vector_db"]
        TextDB --> Query["Query.text_query()"]
        VectorDB --> Query
    end
    
    subgraph "Analysis Models"
        Query --> Prompt["Prompt.add_source_query_results()"]
        Prompt --> BLINGModel["ModelCatalog.load_model('bling-phi-3')"]
        Prompt --> DRAGONModel["ModelCatalog.load_model('dragon-yi-6b')"]
    end
    
    subgraph "Output"
        BLINGModel --> ContractAnalysis["Contract Analysis Results"]
        DRAGONModel --> MSAProcessing["MSA Processing Results"]
    end
```

**Contract Analysis Workflow**
- Load documents via `Library.add_files()` with automatic parsing
- Create embeddings using `EmbeddingHandler.install_new_embedding()`
- Query relevant sections with `Query.text_query()` or `Query.semantic_query()`
- Apply BLING models for CPU-based analysis of contract terms
- Extract structured data like dates, parties, obligations

**Master Service Agreement (MSA) Processing**
- Use DRAGON models for complex legal document analysis
- Process multi-page agreements with contextual understanding
- Extract key terms, renewal dates, and compliance requirements

Sources: [examples/README.md:11-19](), [examples/RAG/contract_analysis_on_laptop_with_bling_models.py](), [examples/RAG/msa_processing.py]()

### Financial Document Analysis

Financial documents require specialized extraction and analysis capabilities, often combining multiple data sources and validation steps.

```mermaid
graph LR
    subgraph "Financial Sources"
        EarningsCall["Earnings Transcripts"]
        NewsArticle["Financial News"]
        SEC["SEC Filings"]
    end
    
    subgraph "Processing Pipeline"
        EarningsCall --> SLIMSentiment["slim-sentiment-tool"]
        NewsArticle --> SLIMExtract["slim-extract-tool"]
        SEC --> SLIMNER["slim-ner-tool"]
    end
    
    subgraph "Validation and Enrichment"
        SLIMExtract --> WikiParser["WikiParser.add_wiki_topic()"]
        SLIMNER --> CompanyLookup["External Company Data"]
        SLIMSentiment --> TrendAnalysis["Sentiment Trends"]
    end
```

**Earnings Analysis Pattern**
- Process earnings transcripts with `LLMfx.load_work()` for batch analysis
- Apply `slim-sentiment-tool` to assess market sentiment
- Extract financial metrics with `slim-extract-tool`
- Validate company information through `WikiParser` lookups

Sources: [examples/Notebooks/NoteBook_Examples/sentiment_analysis.ipynb:120-135](), [examples/Notebooks/NoteBook_Examples/not_found_extract_with_lookup.ipynb:141-211]()

## Multi-Step Agent Workflows

The `LLMfx` agent framework orchestrates complex multi-step analysis workflows using SLIM models for structured function calling.

### Research and Analysis Agents

Agent workflows combine multiple analytical tools to conduct comprehensive research and generate detailed reports.

```mermaid
graph TD
    subgraph "Agent Initialization"
        LLMfxAgent["LLMfx()"] --> LoadTools["agent.load_tool_list(['sentiment', 'emotions', 'topic', 'tags', 'ner'])"]
        LoadTools --> LoadWork["agent.load_work(search_results)"]
    end
    
    subgraph "Processing Loop"
        LoadWork --> Sentiment["agent.sentiment()"]
        Sentiment --> IncrementWork["agent.increment_work_iteration()"]
        IncrementWork --> MoreWork{More Work?}
        MoreWork -->|Yes| Sentiment
        MoreWork -->|No| FollowUp["agent.follow_up_list(key='sentiment', value='negative')"]
    end
    
    subgraph "Deep Analysis"
        FollowUp --> MultiTool["agent.exec_multitool_function_call(['tags', 'emotions', 'topics', 'ner'])"]
        MultiTool --> Answer["agent.answer('What is a brief summary?', key='summary')"]
        Answer --> Report["agent.show_report()"]
    end
```

**Multi-Step Analysis Pattern**
1. Initialize `LLMfx` agent with required tools
2. Load research materials via `agent.load_work()`
3. Execute primary analysis (e.g., sentiment classification)
4. Filter results using `agent.follow_up_list()` with specific criteria
5. Perform deep analysis on filtered items
6. Generate comprehensive reports with `agent.show_report()`

**Research Workflow Example**
- Query document library for relevant passages
- Apply sentiment analysis to identify negative assessments
- Run detailed analysis (emotions, topics, entities) on negative items
- Generate summaries and compile final report

Sources: [examples/Notebooks/NoteBook_Examples/agent_multistep_analysis_nb.ipynb:91-163]()

### Natural Language Database Queries

Agents can translate natural language queries into SQL statements and execute them against structured data.

```mermaid
graph LR
    subgraph "Data Preparation"
        CSV["CSV Files"] --> CustomTable["CustomTable(db='sqlite', table_name='customer_table')"]
        JSON["JSON/JSONL Files"] --> CustomTable
        CustomTable --> ValidateCSV["custom_table.validate_csv()"]
        ValidateCSV --> LoadData["custom_table.load_csv()"]
        LoadData --> InsertRows["custom_table.insert_rows()"]
    end
    
    subgraph "Query Processing"
        NLQuery["Natural Language Query"] --> SQLAgent["LLMfx.load_tool('sql')"]
        SQLAgent --> QueryCustomTable["agent.query_custom_table(query, db=db, table=table_name)"]
        QueryCustomTable --> SQLGeneration["slim-sql-tool generates SQL"]
        SQLGeneration --> DatabaseExecution["Execute SQL on database"]
        DatabaseExecution --> Results["Structured Results"]
    end
```

**SQL Generation Workflow**
- Create `CustomTable` instance with database configuration
- Load and validate data from CSV/JSON sources
- Initialize agent with `slim-sql-tool`
- Process natural language queries via `agent.query_custom_table()`
- Generate and execute SQL statements automatically
- Return structured query results

**Query Examples**
- "Which customers have VIP status?" → `SELECT customer_name FROM customer_table WHERE vip_customer = 'yes'`
- "What is the highest annual spend?" → `SELECT MAX(annual_spend) FROM customer_table`

Sources: [examples/Notebooks/NoteBook_Examples/agent_with_custom_tables_example.ipynb:179-225]()

## Voice and Multimedia Processing

llmware integrates voice-to-text capabilities through WhisperCPP models, enabling multimedia content analysis.

### Voice-to-Text Analysis

The platform supports real-time and batch transcription of audio files with configurable language and output settings.

```mermaid
graph TD
    subgraph "Audio Input"
        WAVFiles["WAV Audio Files"]
        StreamingAudio["Streaming Audio"]
    end
    
    subgraph "WhisperCPP Configuration"
        GGUFConfigs["GGUFConfigs.set_config()"] --> WhisperVerbose["whisper_cpp_verbose: OFF/ON"]
        GGUFConfigs --> WhisperLanguage["whisper_language: 'en'/'es'/'fr'"]
        GGUFConfigs --> RealtimeDisplay["whisper_cpp_realtime_display: True"]
        GGUFConfigs --> RemoveSegments["whisper_remove_segment_markers: True"]
    end
    
    subgraph "Processing"
        WAVFiles --> ModelCatalog["ModelCatalog.load_model('whisper-cpp-base-english')"]
        StreamingAudio --> ModelCatalog
        WhisperVerbose --> ModelCatalog
        WhisperLanguage --> ModelCatalog
        ModelCatalog --> Inference["model.inference(audio_file_path)"]
        Inference --> Transcription["Text Transcription"]
    end
```

**Voice Processing Workflow**
- Configure WhisperCPP parameters via `GGUFConfigs.set_config()`
- Load audio model with `ModelCatalog.load_model("whisper-cpp-base-english")`
- Process audio files through `model.inference(file_path)`
- Extract transcription with usage metrics (duration, segments, language)

**Sample Audio Categories**
- Famous movie quotes and speeches
- Historical speeches and presentations  
- Earnings calls and business communications
- Educational content and demonstrations

Sources: [examples/Notebooks/NoteBook_Examples/whispercpp_nb.ipynb:187-221]()

## Named Entity Recognition and Enrichment

Agents can extract entities from text and enrich them with external knowledge sources.

### Entity Extraction with External Lookup

This pattern demonstrates extracting named entities and automatically enriching them with additional context.

```mermaid
graph LR
    subgraph "Entity Extraction"
        InputText["Input Text"] --> LLMfxNER["LLMfx.load_tool('ner')"]
        LLMfxNER --> NERProcessing["agent.ner()"]
        NERProcessing --> EntityDict["{'people': ['Miko Marks'], 'place': [], 'company': [], 'misc': []}"]
    end
    
    subgraph "External Enrichment"
        EntityDict --> ExtractEntities["Extract non-empty entity lists"]
        ExtractEntities --> WikiLookup["WikiParser.add_wiki_topic(entity, target_results=1)"]
        WikiLookup --> WikiInfo["Wikipedia article summary"]
        WikiInfo --> EnrichedContext["Enriched entity context"]
    end
```

**NER Enrichment Workflow**
- Extract entities using `slim-ner-tool` through `agent.ner()`
- Filter non-empty entity categories (people, places, companies, misc)
- Lookup entities in Wikipedia via `WikiParser.add_wiki_topic()`
- Combine original text with enriched entity information
- Generate comprehensive context for downstream analysis

Sources: [examples/Notebooks/NoteBook_Examples/ner_retrieval.ipynb:350-399]()

## Information Extraction with Fallback

Complex extraction scenarios require fallback mechanisms when information isn't directly available.

### Multi-Source Extraction Pattern

```mermaid
graph TD
    subgraph "Primary Extraction"
        PrimaryText["Primary Document"] --> SLIMExtract["slim-extract-tool"]
        SLIMExtract --> TargetKey["Extract target information"]
        TargetKey --> Found{Information Found?}
    end
    
    subgraph "Fallback Process"
        Found -->|No| ExtractCompany["Extract company name"]
        ExtractCompany --> WikiLookup["WikiParser.add_wiki_topic(company_name)"]
        WikiLookup --> SecondaryText["Wikipedia article text"]
        SecondaryText --> SecondaryExtract["slim-extract-tool on secondary source"]
        SecondaryExtract --> FinalResult["Found information"]
    end
    
    Found -->|Yes| DirectResult["Direct result"]
```

**Fallback Extraction Workflow**
- Attempt direct extraction from primary source
- If target information not found, extract related entities (company names)
- Use entities to query external knowledge sources
- Re-run extraction on enriched content
- Return combined results with source attribution

This pattern ensures robust information extraction even when primary sources are incomplete.

Sources: [examples/Notebooks/NoteBook_Examples/not_found_extract_with_lookup.ipynb:141-211]()

## Multi-Query Extraction

Structured data extraction often requires multiple specific queries against the same content.

### Batch Query Processing

```mermaid
graph LR
    subgraph "Query Setup"
        TextSamples["Text to Analyze"] --> QueryList["queries_list = ['consultant specialty', 'Consultant name', 'Consultant location', 'Consultant Advice']"]
        ModelLoad["ModelCatalog.load_model('slim-extract-tool')"] --> BatchProcessor["Batch Processing Loop"]
    end
    
    subgraph "Processing Loop"
        QueryList --> BatchProcessor
        TextSamples --> BatchProcessor
        BatchProcessor --> FunctionCall["model.function_call(sample, function='extract', params=[query])"]
        FunctionCall --> UpdateDict["output_dict.update(response['llm_response'])"]
        UpdateDict --> NextQuery{More Queries?}
        NextQuery -->|Yes| FunctionCall
        NextQuery -->|No| FinalOutput["Consolidated Output Dictionary"]
    end
```

**Multi-Query Pattern**
- Define list of specific extraction targets
- Load `slim-extract-tool` with consistent parameters
- Iterate through text samples and query combinations
- Accumulate results in consolidated dictionary
- Generate structured output for downstream processing

This approach enables comprehensive data extraction with minimal code while maintaining consistency across multiple query types.

Sources: [examples/Notebooks/NoteBook_Examples/slim_extract_multiquery_nb.ipynb:147-163]()

---

