<!-- source: DeepWiki mcp.deepwiki.com · repo dzhng/deep-research · page 4 External Services · fetched 2026-11-13 -->

# External Services

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.env.example](.env.example)
- [README.md](README.md)

</details>



This document details the external services that the Deep Research system relies on to function, including web search capabilities and Large Language Model (LLM) integrations. It covers service configuration, usage patterns, and integration points within the system architecture.

For information about AI model integration specifics, see [AI Integration](#3).
For information about system configuration, see [System Configuration](#5).

## 1. External Service Overview

Deep Research depends on two primary external services:

1. **Firecrawl API**: Provides web search functionality and content extraction capabilities
2. **LLM Providers**: AI services that power query generation, content analysis, and report creation
   - OpenAI API
   - Fireworks API (for DeepSeek R1 model)
   - Custom/Self-hosted providers

These services work together to enable the iterative research process, with web search providing content that LLMs analyze and process to generate insights.

```mermaid
graph TD
    subgraph "Deep Research System"
        DR["deepResearch()"]
        GS["generateSerpQueries()"]
        PS["processSerpResult()"]
        WR["writeFinalReport()"]
        WA["writeFinalAnswer()"]
    end

    subgraph "External Services"
        FC["FirecrawlApp"]
        LLM["LLM Providers"]
    end

    DR --> GS
    GS --> LLM
    DR --> FC
    FC --> PS
    PS --> LLM
    DR --> WR
    DR --> WA
    WR --> LLM
    WA --> LLM

    style Deep Research System fill:none,stroke:#333
    style External Services fill:none,stroke:#333
```

Sources: [src/deep-research.ts:1-37]()(README.md:81-82)()

## 2. Firecrawl API Integration

Firecrawl provides the core web search and content extraction capabilities used by the Deep Research system. It fetches web content based on search queries generated from the research process.

### 2.1 Configuration and Initialization

The Firecrawl API client is initialized with an API key and optional base URL for self-hosted instances:

```mermaid
graph LR
    ENV["Environment Variables"] --> FC_CONFIG["FirecrawlApp Configuration"]
    FC_CONFIG --> FC["FirecrawlApp Instance"]
    FC --> SEARCH["search() Method"]
    
    SEARCH --> |"Query, Options"| FIRECRAWL_API["Firecrawl API"]
    FIRECRAWL_API --> |"SearchResponse"| DEEP_RESEARCH
```

Sources: [src/deep-research.ts:30-37]()(.env.example:1-4)()

### 2.2 Usage in Research Process

Firecrawl is primarily used in the `deepResearch` function to execute search queries and retrieve web content. The system configures search parameters including timeout settings, result limits, and content format preferences.

```mermaid
sequenceDiagram
    participant DR as "deepResearch()"
    participant FC as "firecrawl"
    participant FC_API as "Firecrawl API"
    participant PR as "processSerpResult()"
    
    DR->>FC: search(serpQuery.query, options)
    FC->>FC_API: HTTP Request
    FC_API-->>FC: SearchResponse
    FC-->>DR: Search Results
    DR->>PR: Process results
    Note over PR: Extract learnings & follow-up questions
```

Sources: [src/deep-research.ts:219-237]()

### 2.3 Search Configuration Options

When performing searches through Firecrawl, the system configures several parameters:

```javascript
// Search parameters
timeout: 15000,       // 15-second timeout
limit: 5,             // Limit to 5 results
scrapeOptions: { formats: ['markdown'] }  // Request markdown format
```

Sources: [src/deep-research.ts:222-226]()

## 3. LLM Provider Integration

The Deep Research system integrates with multiple LLM providers to power various aspects of the research process, including query generation, content analysis, and report creation.

### 3.1 Supported Providers

The system supports several LLM providers:

1. **OpenAI API**: Default provider (o3-mini model)
2. **Fireworks API**: Used for the DeepSeek R1 model
3. **Custom/Self-hosted**: Support for custom endpoints and models

```mermaid
graph TD
    subgraph "Provider Selection"
        getModel["getModel()"]
    end
    
    subgraph "Environment Variables"
        OPENAI_KEY["OPENAI_KEY"]
        FIREWORKS_KEY["FIREWORKS_KEY"]
        CUSTOM_ENDPOINT["OPENAI_ENDPOINT + CUSTOM_MODEL"]
    end
    
    subgraph "AI Tasks"
        GEN["Generate SERP Queries"]
        PROC["Process Results"]
        REP["Generate Reports"]
    end
    
    OPENAI_KEY --> getModel
    FIREWORKS_KEY --> getModel
    CUSTOM_ENDPOINT --> getModel
    
    getModel --> GEN
    getModel --> PROC
    getModel --> REP
```

Sources: [src/deep-research.ts:51-52, 97-98, 133-134, 161-162]()(.env.example:6-14)()

### 3.2 LLM Usage Patterns

The system uses LLMs for three primary functions:

1. **Query Generation**: Creating targeted search queries based on the research goals
2. **Result Processing**: Analyzing search results to extract learnings and identify follow-up questions
3. **Report Generation**: Creating comprehensive reports or direct answers based on aggregated findings

```mermaid
flowchart TD
    subgraph "LLM Tasks"
        direction TB
        GQ["generateSerpQueries()\nCreates search queries"]
        PR["processSerpResult()\nExtracts learnings"]
        WR["writeFinalReport()\nGenerates comprehensive report"]
        WA["writeFinalAnswer()\nGenerates concise answer"]
    end
    
    subgraph "LLM Provider"
        GM["getModel()"]
        GO["generateObject()"]
    end
    
    GQ --> GM --> GO
    PR --> GM --> GO
    WR --> GM --> GO
    WA --> GM --> GO
```

Sources: [src/deep-research.ts:40-79, 81-118, 120-147, 149-174]()

## 4. Service Integration Architecture

The Deep Research system connects external services through a structured integration architecture designed for reliability and parallelism.

### 4.1 Data Flow Between Services

```mermaid
graph TD
    subgraph "User Interface"
        UI["CLI / API"]
    end
    
    subgraph "Deep Research Engine"
        DR["deepResearch()"]
        GS["generateSerpQueries()"]
        PS["processSerpResult()"]
        WR["writeFinalReport()"]
    end
    
    subgraph "LLM Services"
        GM["getModel()"]
        TP["trimPrompt()"]
        GO["generateObject()"]
    end
    
    subgraph "Web Search"
        FC["firecrawl.search()"]
    end
    
    UI --> |"query, breadth, depth"| DR
    DR --> GS
    GS --> |"model, prompt"| GM --> GO --> |"SERP queries"| GS
    GS --> |"queries"| DR
    DR --> |"query"| FC
    FC --> |"results"| DR
    DR --> |"results"| PS
    PS --> |"model, prompt"| GM --> GO --> |"learnings, follow-up"| PS
    PS --> |"learnings"| DR
    DR --> |"learnings"| WR
    WR --> |"model, prompt"| GM --> GO --> |"report"| WR
    WR --> |"report"| UI
```

Sources: [src/deep-research.ts:176-294]()

### 4.2 Concurrency and Parallel Processing

The system uses parallel processing to execute multiple searches concurrently, improving efficiency:

```mermaid
graph LR
    DR["deepResearch()"]
    PL["pLimit(ConcurrencyLimit)"]
    Q1["Query 1"]
    Q2["Query 2"]
    Q3["Query 3"]
    
    DR --> PL
    PL --> Q1
    PL --> Q2
    PL --> Q3
    
    Q1 --> FC["firecrawl.search()"]
    Q2 --> FC
    Q3 --> FC
```

The concurrency limit can be configured through the `FIRECRAWL_CONCURRENCY` environment variable (default: 2).

Sources: [src/deep-research.ts:30, 216-288]()(.env.example:4)()

## 5. Configuration Guide

All external services are configured through environment variables, typically set in a `.env.local` file.

### 5.1 Firecrawl Configuration

```
FIRECRAWL_KEY="your_firecrawl_key"
FIRECRAWL_BASE_URL="http://localhost:3002"  # Optional for self-hosted
FIRECRAWL_CONCURRENCY="2"                   # Optional, default is 2
```

Sources: [.env.example:1-4]()(README.md:98-100)()

### 5.2 LLM Provider Configuration

#### OpenAI Configuration
```
OPENAI_KEY="your_openai_key"
CONTEXT_SIZE="128000"                       # Optional context window size
```

#### Fireworks Configuration (for DeepSeek R1)
```
FIREWORKS_KEY="your_fireworks_key"
```

#### Custom Provider Configuration
```
OPENAI_ENDPOINT="http://localhost:11434/v1" # Custom endpoint
CUSTOM_MODEL="llama3.1"                     # Custom model name
```

Sources: [.env.example:6-14]()(README.md:102-107, 162-176)()

## 6. Performance Considerations

### 6.1 Rate Limiting

The free tier of Firecrawl imposes rate limits that may cause errors during research. Consider these strategies:

1. For free tier: Reduce concurrency to 1 (slower but more reliable)
2. For paid tier or self-hosted: Increase concurrency for better performance

### 6.2 Timeout Handling

Search requests have a 15-second timeout to prevent hanging on slow responses. The system handles timeouts gracefully, logging errors and continuing with available results.

```mermaid
flowchart TD
    S["Search Request"]
    T{"Timeout (15s)"}
    E["Error Handler"]
    C["Continue with available results"]
    
    S --> T
    T -->|"Yes"| E
    E --> C
    T -->|"No"| C
```

Sources: [src/deep-research.ts:222-224, 275-285]()

## 7. Usage Patterns

The external services are primarily used in these key operations:

1. **Research Initialization**: Setting up the research context
2. **Query Generation**: Using LLMs to create targeted search queries
3. **Web Search**: Fetching content via Firecrawl
4. **Content Analysis**: Using LLMs to extract insights from content
5. **Report Generation**: Creating the final output

These operations occur in an iterative cycle driven by the depth parameter, progressively refining the research.

Sources: [src/deep-research.ts:176-294]()(README.md:11-66)()

---

