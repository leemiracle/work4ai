<!-- source: DeepWiki mcp.deepwiki.com · repo cert-ee/cuckoo3 · page 8 External Integrations · fetched 2026-11-16 -->

# External Integrations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [common/cuckoo/common/data/cwd/elasticsearch/analysesmapping.json](common/cuckoo/common/data/cwd/elasticsearch/analysesmapping.json)
- [common/cuckoo/common/data/cwd/elasticsearch/eventsmapping.json](common/cuckoo/common/data/cwd/elasticsearch/eventsmapping.json)
- [common/cuckoo/common/data/cwd/elasticsearch/tasksmapping.json](common/cuckoo/common/data/cwd/elasticsearch/tasksmapping.json)
- [common/cuckoo/common/elastic.py](common/cuckoo/common/elastic.py)
- [common/cuckoo/common/intelmq.py](common/cuckoo/common/intelmq.py)
- [processing/cuckoo/processing/config.py](processing/cuckoo/processing/config.py)
- [processing/cuckoo/processing/data/conftemplates/misp.yaml.jinja2](processing/cuckoo/processing/data/conftemplates/misp.yaml.jinja2)
- [processing/cuckoo/processing/post/intelmq.py](processing/cuckoo/processing/post/intelmq.py)
- [processing/cuckoo/processing/post/misp.py](processing/cuckoo/processing/post/misp.py)
- [processing/cuckoo/processing/pre/intelmq.py](processing/cuckoo/processing/pre/intelmq.py)
- [processing/cuckoo/processing/pre/mhr.py](processing/cuckoo/processing/pre/mhr.py)
- [processing/cuckoo/processing/pre/misp.py](processing/cuckoo/processing/pre/misp.py)
- [processing/cuckoo/processing/reporting/intelmq.py](processing/cuckoo/processing/reporting/intelmq.py)
- [processing/cuckoo/processing/reporting/misp.py](processing/cuckoo/processing/reporting/misp.py)

</details>



This document covers Cuckoo3's integrations with external platforms and services that enhance analysis capabilities through threat intelligence, search functionality, and additional malware scanning. These integrations provide contextual information before analysis (pre-processing), enrichment after analysis (post-processing), and automated sharing of results (reporting).

For core system configuration, see [Configuration](#5). For processing pipeline details, see [Processing Pipeline Deep Dive](#6).

## Integration Architecture Overview

Cuckoo3 integrates with external services at three key stages in the analysis workflow:

```mermaid
graph TB
    subgraph "Pre-Processing"
        Pre_MISP["MISPInfoGather"]
        Pre_IntelMQ["IntelMQInfoGather"] 
        Pre_MHR["MHRInfoGather"]
        Pre_VT["VirusTotal"]
        Pre_IRMA["IRMA"]
    end
    
    subgraph "Analysis Engine"
        Core["Core Analysis"]
        Results["Analysis Results"]
    end
    
    subgraph "Post-Processing" 
        Post_MISP["MispInfoGather"]
        Post_IntelMQ["IntelMQInfoGather"]
        Elastic_Index["ElasticSearch Indexing"]
    end
    
    subgraph "Reporting"
        MISP_Report["MISP Reporter"]
        IntelMQ_Report["IntelMQ Reporter"]
    end
    
    subgraph "External Systems"
        MISP_Sys["MISP Platform"]
        IntelMQ_Sys["IntelMQ Platform"]
        Elastic_Sys["Elasticsearch"]
        MHR_Sys["MHR Service"]
        VT_Sys["VirusTotal"]
        IRMA_Sys["IRMA Platform"]
    end
    
    Pre_MISP --> Core
    Pre_IntelMQ --> Core
    Pre_MHR --> Core
    Pre_VT --> Core
    Pre_IRMA --> Core
    
    Core --> Results
    Results --> Post_MISP
    Results --> Post_IntelMQ
    Results --> Elastic_Index
    
    Results --> MISP_Report
    Results --> IntelMQ_Report
    
    Pre_MISP <--> MISP_Sys
    Post_MISP <--> MISP_Sys
    MISP_Report --> MISP_Sys
    
    Pre_IntelMQ <--> IntelMQ_Sys
    Post_IntelMQ <--> IntelMQ_Sys
    IntelMQ_Report --> IntelMQ_Sys
    
    Elastic_Index --> Elastic_Sys
    Pre_MHR --> MHR_Sys
    Pre_VT --> VT_Sys
    Pre_IRMA --> IRMA_Sys
```

Sources: [processing/cuckoo/processing/config.py:79-257](), [processing/cuckoo/processing/pre/misp.py:11-93](), [processing/cuckoo/processing/post/misp.py:11-157](), [processing/cuckoo/processing/reporting/misp.py:15-167]()

## Elasticsearch Integration

Elasticsearch serves as the primary search and analytics backend for Cuckoo3, providing advanced querying capabilities and data visualization support.

### Core Components

The Elasticsearch integration centers around the `_ESManager` class which handles connection management, index creation, and data operations:

```mermaid
graph TB
    subgraph "Elasticsearch Manager"
        ESManager["_ESManager"]
        ESManager --> Configure["configure()"]
        ESManager --> Verify["verify()"]
        ESManager --> CreateIndices["create_missing_indices()"]
    end
    
    subgraph "Index Operations"
        IndexAnalysis["index_analysis()"]
        IndexTask["index_task()"] 
        IndexEvents["index_events()"]
        UpdateAnalysis["update_analysis()"]
    end
    
    subgraph "Search Operations"
        SearchQuery["_SearchQueryParser"]
        SearchRunner["_SearchQueryRunner"]
        SearchTracker["_SearchResultTracker"]
    end
    
    subgraph "Elasticsearch Indices"
        AnalysesIndex["analyses"]
        TasksIndex["tasks"] 
        EventsIndex["events"]
    end
    
    Configure --> IndexAnalysis
    Configure --> IndexTask
    Configure --> IndexEvents
    
    IndexAnalysis --> AnalysesIndex
    IndexTask --> TasksIndex
    IndexEvents --> EventsIndex
    
    SearchQuery --> SearchRunner
    SearchRunner --> SearchTracker
    SearchRunner --> AnalysesIndex
    SearchRunner --> TasksIndex
    SearchRunner --> EventsIndex
```

Sources: [common/cuckoo/common/elastic.py:37-164](), [common/cuckoo/common/elastic.py:166-328](), [common/cuckoo/common/elastic.py:391-928]()

### Index Structure

Cuckoo3 maintains three primary Elasticsearch indices with specific data mappings:

| Index | Purpose | Key Fields |
|-------|---------|------------|
| `analyses` | Analysis metadata and results | `analysis_id`, `category`, `submitted`, `target`, `signatures`, `tags`, `families`, `ttps` |
| `tasks` | Task execution details | `task_id`, `analysis_id`, `score`, `machine`, `signatures`, `tags` |
| `events` | Behavioral events and IOCs | `analysis_id`, `task_id`, `type`, `subtype`, `values` |

Sources: [common/cuckoo/common/data/cwd/elasticsearch/analysesmapping.json:1-96](), [common/cuckoo/common/data/cwd/elasticsearch/tasksmapping.json:1-45](), [common/cuckoo/common/data/cwd/elasticsearch/eventsmapping.json:1-25]()

### Search Query Processing

The search system supports complex queries with field-specific filtering:

```mermaid
graph LR
    QueryInput["User Query String"]
    QueryParser["_SearchQueryParser"]
    QueryRunner["_SearchQueryRunner"] 
    ResultTracker["_SearchResultTracker"]
    
    QueryInput --> QueryParser
    QueryParser --> ParseFilters["parse filters"]
    ParseFilters --> GuessPatterns["guess hash patterns"]
    
    QueryParser --> QueryRunner
    QueryRunner --> InitialQuery["execute initial query"]
    QueryRunner --> SecondaryQueries["execute secondary queries"]
    
    InitialQuery --> ResultTracker
    SecondaryQueries --> ResultTracker
    ResultTracker --> FinalResults["formatted results"]
```

Sources: [common/cuckoo/common/elastic.py:391-546](), [common/cuckoo/common/elastic.py:650-928]()

## Threat Intelligence Platforms

### MISP Integration

MISP (Malware Information Sharing Platform) integration provides threat intelligence lookup and automated event creation:

```mermaid
graph TB
    subgraph "MISP Processing Flow"
        PreMISP["MISPInfoGather (Pre)"]
        PostMISP["MispInfoGather (Post)"]
        MISPReport["MISP Reporter"]
    end
    
    subgraph "MISP Operations"
        FindFile["find_file_*()"]
        FindURL["find_url()"]
        FindIP["find_ip_dst()"]
        FindDomain["find_domain()"]
        CreateEvent["create_event()"]
    end
    
    subgraph "MISP Client"
        MispClient["MispClient"]
        NewEvent["NewMispEvent"]
    end
    
    PreMISP --> FindFile
    PreMISP --> FindURL
    PostMISP --> FindIP
    PostMISP --> FindDomain
    PostMISP --> FindURL
    
    MISPReport --> NewEvent
    NewEvent --> CreateEvent
    
    FindFile --> MispClient
    FindURL --> MispClient
    FindIP --> MispClient
    FindDomain --> MispClient
    CreateEvent --> MispClient
```

Sources: [processing/cuckoo/processing/pre/misp.py:11-93](), [processing/cuckoo/processing/post/misp.py:11-157](), [processing/cuckoo/processing/reporting/misp.py:15-167]()

### IntelMQ Integration

IntelMQ provides structured threat intelligence feeds through Elasticsearch queries:

```mermaid
graph TB
    subgraph "IntelMQ Components"
        IntelMQElastic["IntelMQElastic"]
        IntelMQEventMaker["IntelMQEventMaker"]
    end
    
    subgraph "Query Operations"
        FindIP["find_ip()"]
        FindDomain["find_domain()"] 
        FindURL["find_url()"]
        FindHashes["find_file_*()"]
    end
    
    subgraph "Event Creation"
        AddDstIP["add_dst_ip()"]
        AddDstDomain["add_dst_domain()"]
        AddDstURL["add_dst_url()"]
        AddMalwareFile["add_malware_file()"]
        Submit["submit()"]
    end
    
    IntelMQElastic --> FindIP
    IntelMQElastic --> FindDomain
    IntelMQElastic --> FindURL
    IntelMQElastic --> FindHashes
    
    IntelMQEventMaker --> AddDstIP
    IntelMQEventMaker --> AddDstDomain
    IntelMQEventMaker --> AddDstURL
    IntelMQEventMaker --> AddMalwareFile
    IntelMQEventMaker --> Submit
```

Sources: [common/cuckoo/common/intelmq.py:156-255](), [common/cuckoo/common/intelmq.py:69-154](), [processing/cuckoo/processing/pre/intelmq.py:11-71]()

## File Reputation Services

### MHR (Malware Hash Repository)

MHR provides antivirus detection rates for file hashes:

| Configuration | Purpose |
|---------------|---------|
| `url` | MHR API endpoint |
| `min_suspicious` | Threshold for suspicious classification |
| `min_malicious` | Threshold for malicious classification |
| `user`, `password` | HTTP Basic Auth credentials |

Sources: [processing/cuckoo/processing/pre/mhr.py:16-96](), [processing/cuckoo/processing/config.py:100-108]()

### VirusTotal Integration

VirusTotal provides commercial malware scanning and reputation services:

| Configuration | Purpose |
|---------------|---------|
| `key` | VirusTotal API key |
| `min_suspicious` | Detection threshold for suspicious |
| `min_malicious` | Detection threshold for malicious |

Sources: [processing/cuckoo/processing/config.py:79-87]()

### IRMA Integration

IRMA (Incident Response & Malware Analysis) provides distributed antivirus scanning:

| Configuration | Purpose |
|---------------|---------|
| `url` | IRMA API endpoint |
| `scan` | Enable active scanning |
| `force` | Force rescan of known files |
| `probes` | Specific antivirus engines to use |

Sources: [processing/cuckoo/processing/config.py:88-99]()

## Configuration Structure

All external integrations are configured through YAML files in the processing configuration:

```mermaid
graph TB
    subgraph "Configuration Files"
        ESConfig["elasticsearch.yaml"]
        MISPConfig["misp.yaml"]
        IntelMQConfig["intelmq.yaml"]
        MHRConfig["mhr.yaml"]
        VTConfig["virustotal.yaml"]
        IRMAConfig["irma.yaml"]
        SuricataConfig["suricata.yaml"]
    end
    
    subgraph "Configuration Loader"
        TypeLoaders["typeloaders"]
        ConfigValidation["Configuration Validation"]
    end
    
    subgraph "Integration Types"
        Processing["Processing Modules"]
        Reporting["Reporting Modules"]
        SearchBackend["Search Backend"]
    end
    
    ESConfig --> TypeLoaders
    MISPConfig --> TypeLoaders
    IntelMQConfig --> TypeLoaders
    MHRConfig --> TypeLoaders
    VTConfig --> TypeLoaders
    IRMAConfig --> TypeLoaders
    SuricataConfig --> TypeLoaders
    
    TypeLoaders --> ConfigValidation
    ConfigValidation --> Processing
    ConfigValidation --> Reporting
    ConfigValidation --> SearchBackend
```

Sources: [processing/cuckoo/processing/config.py:22-257](), [processing/cuckoo/processing/data/conftemplates/misp.yaml.jinja2:1-125]()

## Integration Data Flow

External integrations follow a consistent pattern for data enrichment and sharing:

```mermaid
sequenceDiagram
    participant Analysis as "Analysis Engine"
    participant PreProc as "Pre-Processing"
    participant ExtSys as "External Systems"
    participant PostProc as "Post-Processing" 
    participant Reporting as "Reporting"
    
    Analysis->>PreProc: Submit target for analysis
    PreProc->>ExtSys: Query known IOCs (MISP, IntelMQ, MHR)
    ExtSys->>PreProc: Return threat intelligence
    PreProc->>Analysis: Provide context for analysis
    
    Analysis->>Analysis: Execute dynamic analysis
    Analysis->>PostProc: Analysis complete
    
    PostProc->>ExtSys: Query behavioral IOCs (MISP, IntelMQ)
    ExtSys->>PostProc: Return additional context
    PostProc->>ExtSys: Index results (Elasticsearch)
    
    PostProc->>Reporting: Trigger reporting
    Reporting->>ExtSys: Create events/alerts (MISP, IntelMQ)
```

Sources: [processing/cuckoo/processing/pre/misp.py:76-93](), [processing/cuckoo/processing/post/misp.py:126-157](), [processing/cuckoo/processing/reporting/misp.py:122-167]()

The external integrations system enhances Cuckoo3's analysis capabilities by providing contextual threat intelligence, advanced search functionality, and automated sharing of analysis results with security platforms.

---

