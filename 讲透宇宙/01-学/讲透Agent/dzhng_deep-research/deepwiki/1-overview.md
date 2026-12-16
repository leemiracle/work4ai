<!-- source: DeepWiki mcp.deepwiki.com · repo dzhng/deep-research · page 1 Overview · fetched 2026-11-13 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



This document provides an introduction to the Deep Research system, covering its purpose, key features, and high-level architecture. The Deep Research system is an AI-powered research assistant that performs iterative, comprehensive research on any topic by combining web search, content extraction, and large language models.

For detailed information about the core research engine implementation, see [Core Architecture](#2). For AI model configuration and provider management, see [AI Integration](#3). For deployment and environment setup, see [System Configuration](#5) and [Deployment Options](#6).

## Purpose and Capabilities

The Deep Research system is designed to automate comprehensive research by combining multiple AI technologies into a unified research workflow. The system takes a user query and systematically explores the topic through iterative web searches, content analysis, and intelligent query refinement.

Key capabilities include:

| Feature | Description | Configuration |
|---------|-------------|---------------|
| Iterative Research | Performs recursive research cycles based on findings | Configurable depth parameter (1-5) |
| Query Generation | AI-powered generation of targeted search queries | Uses OpenAI o3-mini or Fireworks DeepSeek R1 |
| Web Content Extraction | Structured web scraping and content processing | Firecrawl API integration |
| Concurrent Processing | Parallel execution of searches and analysis | Configurable concurrency limits |
| Report Generation | Comprehensive markdown reports with sources | Outputs `report.md` and `answer.md` files |

## System Architecture Overview

```mermaid
graph TB
    subgraph "Entry Points"
        CLI["CLI Interface<br/>src/run.ts"]
        API["HTTP API<br/>src/api.ts"] 
        Docker["Docker Container<br/>docker-compose.yml"]
    end
    
    subgraph "Core Research Components"
        DeepResearch["DeepResearch Class<br/>src/deep-research.ts<br/>performResearch()"]
        Feedback["QueryFeedback<br/>src/feedback.ts<br/>generateFollowUp()"]
        Prompt["SystemPrompts<br/>src/prompt.ts<br/>RESEARCH_QUERIES"]
    end
    
    subgraph "AI Integration Layer" 
        Providers["AIProviders<br/>src/ai/providers.ts<br/>generateCompletion()"]
        TextSplitter["TextSplitter<br/>src/ai/text-splitter.ts<br/>splitText()"]
    end
    
    subgraph "External Services"
        Firecrawl["Firecrawl API<br/>search() & scrape()"]
        OpenAI["OpenAI API<br/>o3-mini model"]
        Fireworks["Fireworks AI<br/>DeepSeek R1 model"]
    end
    
    CLI --> DeepResearch
    API --> DeepResearch
    Docker --> CLI
    
    DeepResearch --> Feedback
    DeepResearch --> Providers
    DeepResearch --> Firecrawl
    
    Feedback --> Providers
    Providers --> TextSplitter
    Providers --> OpenAI
    Providers --> Fireworks
    Providers --> Prompt
```

**System Architecture Overview**

Sources: [README.md:1-209](), [src/run.ts](), [src/api.ts](), [src/deep-research.ts](), [src/feedback.ts](), [src/prompt.ts](), [src/ai/providers.ts](), [src/ai/text-splitter.ts]()

## Core Research Workflow

The system implements an iterative research process that combines AI-generated queries with web scraping and content analysis. The process is controlled by two key parameters: `breadth` (number of queries per iteration, 3-10) and `depth` (number of recursive iterations, 1-5).

```mermaid
flowchart TB
    subgraph "Input Processing"
        UserQuery["User Query Input"]
        Parameters["Breadth & Depth<br/>Parameters"]
        FollowUp["generateFollowUp()<br/>src/feedback.ts"]
    end
    
    subgraph "Research Iteration Loop"
        QueryGen["generateQueries()<br/>RESEARCH_QUERIES prompt<br/>src/prompt.ts"]
        FirecrawlSearch["firecrawl.search()<br/>Concurrent execution"]
        ProcessResults["processResults()<br/>Extract learnings"]
        DepthCheck{"depth > 0?<br/>Iteration control"}
    end
    
    subgraph "Output Generation"
        ReportSynthesis["generateReport()<br/>SYNTHESIS_PROMPTS"]
        MarkdownOutput["report.md<br/>answer.md"]
    end
    
    UserQuery --> QueryGen
    Parameters --> QueryGen
    FollowUp --> QueryGen
    
    QueryGen --> FirecrawlSearch
    FirecrawlSearch --> ProcessResults
    ProcessResults --> DepthCheck
    
    DepthCheck -->|"Yes"| QueryGen
    DepthCheck -->|"No"| ReportSynthesis
    
    ReportSynthesis --> MarkdownOutput
```

**Research Process Flow with Code Entities**

Sources: [README.md:178-201](), [src/deep-research.ts](), [src/feedback.ts](), [src/prompt.ts]()

## Technology Stack and Integrations

The Deep Research system integrates multiple AI providers and external services to deliver comprehensive research capabilities:

### AI Model Support

| Provider | Model | Configuration | Use Case |
|----------|-------|---------------|----------|
| OpenAI | o3-mini | `OPENAI_KEY` environment variable | Default AI processing |
| Fireworks AI | DeepSeek R1 | `FIREWORKS_KEY` environment variable | Alternative high-performance AI |
| Custom OpenAI-Compatible | Configurable | `OPENAI_ENDPOINT`, `CUSTOM_MODEL` | Local or third-party AI services |

### External Service Integrations

| Service | Purpose | Configuration |
|---------|---------|---------------|
| Firecrawl API | Web search and content extraction | `FIRECRAWL_KEY`, optional `FIRECRAWL_BASE_URL` |
| Node.js Runtime | Application execution | Version 22 (specified in `.nvmrc`) |
| Docker | Containerized deployment | `docker-compose.yml` configuration |

### Execution Modes

The system supports multiple execution modes to accommodate different deployment scenarios:

- **Development CLI**: `npm start` - Interactive command-line interface
- **HTTP API Server**: `npm run api` - RESTful API endpoints  
- **Docker Container**: `npm run docker` - Containerized execution
- **Vercel Deployment**: Serverless function deployment

Sources: [README.md:77-177](), [.nvmrc](), [docker-compose.yml](), [src/api.ts](), [src/run.ts]()

## Output and Report Generation

The system generates comprehensive research reports in markdown format, with two primary output modes:

1. **Detailed Report** (`report.md`) - Complete research findings with sources and analysis
2. **Concise Answer** (`answer.md`) - Focused response to the original query

The report generation process uses AI synthesis to compile findings from all research iterations into structured, readable documents with proper source attribution.

For detailed API endpoint specifications and request/response formats, see [API Reference](#7). For comprehensive deployment instructions and environment configuration, see [Deployment Options](#6) and [System Configuration](#5).

Sources: [README.md:149-151](), [README.md:197-201]()

---

