<!-- source: DeepWiki mcp.deepwiki.com · repo togethercomputer/open_deep_research · page 1 Overview · fetched 2026-12-02 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [assets/logo_full.png](assets/logo_full.png)

</details>



This wiki page introduces the Together Open Deep Research repository, an agentic LLM workflow system designed to deliver in-depth research on complex topics that require multi-hop reasoning. The system enhances traditional web search by producing comprehensive, well-cited content that mimics the human research process through planning, searching, evaluating information, and synthesizing reports.

For configuration details, see [Configuration](#2.2). For information on running the system, see [Usage Examples](#2.3).

## What is Open Deep Research?

Together Open Deep Research is an AI-powered research system that helps users generate thorough, well-cited content on complex topics. It goes beyond simple keyword-based searches by conducting a multi-stage research process similar to how humans investigate topics.

The system uses advanced large language models (LLMs) to plan research strategies, gather information from the web, evaluate source credibility, and synthesize comprehensive reports with proper citations. Results can be generated in multiple formats including PDF documents, HTML pages, and even podcast scripts.

Sources: [README.md:18-20]()

## System Architecture Overview

### High-Level Architecture

```mermaid
graph TD
    subgraph "Core Research System"
        Config["Configuration<br>(open_deep_researcher_config.yaml)"] --> Main
        Main["Main Entry Point<br>(together_open_deep_research.py)"] --> OutputGen
        WebApp["Web Interface<br>(webapp.py)"] --> Main
        
        subgraph "Research Workflow"
            Main --> Planning["Planning<br>(Multi-hop reasoning)"]
            Main --> Search["Search<br>(Web information gathering)"]
            Main --> Evaluation["Information Evaluation<br>(Source verification)"]
            Main --> Synthesis["Content Synthesis<br>(Report generation)"]
        end
        
        subgraph "Output Generation"
            OutputGen["Report Generator"]
            OutputGen --> PDF["PDF Output"]
            OutputGen --> HTML["HTML Output"]
            OutputGen --> Podcast["Podcast Output"]
        end
    end
    
    subgraph "External Services"
        TogetherAPI["Together API<br>(LLM Access)"]
        TavilyAPI["Tavily API<br>(Search Engine)"]
        HuggingFaceAPI["HuggingFace API<br>(Models)"]
    end
    
    Main --> TogetherAPI
    Search --> TavilyAPI
    Main --> HuggingFaceAPI
```

Sources: [README.md:20-27]()

### Research Workflow Process

```mermaid
flowchart LR
    Start(["Research Request"]) --> Config["Load Configuration"]
    Config --> Plan["Research Planning<br>(Multi-hop reasoning)"]
    Plan --> Search["Information Gathering<br>(Web Search via Tavily)"]
    Search --> Evaluate["Information Evaluation<br>(Source Verification)"]
    Evaluate -->|"If information insufficient"| Search
    Evaluate --> Generate["Report Generation"]
    Generate --> Format["Output Formatting<br>(PDF/HTML/Podcast)"]
    Format --> End(["Final Research Report"])
    
    subgraph "Self-reflection stages"
        Plan
        Evaluate
        Generate
    end
```

Sources: [README.md:22-26]()

## Key Features

| Feature | Description |
|---------|-------------|
| Comprehensive Research Reports | Generates long-form, well-cited content on complex topics |
| Multi-Stage Process | Uses multiple self-reflection stages for quality information gathering |
| Source Verification | Provides citations for all information sources |
| Extensible Architecture | Designed with a flexible foundation for community extension |
| Multiple Output Formats | Supports PDF, HTML, and podcast output formats |

Sources: [README.md:22-27]()

## Components and Interfaces

### Core Components

```mermaid
graph TD
    subgraph "Main System Components"
        Main["together_open_deep_research.py<br>(Main script)"]
        Config["open_deep_researcher_config.yaml<br>(Configuration file)"]
        WebApp["webapp.py<br>(Gradio web interface)"]
        
        Config --> Main
        Main <--> WebApp
    end
    
    subgraph "External Dependencies"
        LLM["Together API<br>(Language models)"]
        Search["Tavily API<br>(Search functionality)"]
        HF["HuggingFace<br>(Models repository)"]
        Tools["Document Tools<br>(Pandoc, pdfLaTeX)"]
    end
    
    Main --> LLM
    Main --> Search
    Main --> HF
    Main --> Tools
```

Sources: [README.md:29-46](), [README.md:84-98]()

### User Interaction Flow

```mermaid
sequenceDiagram
    participant User
    participant CLI as "CLI Interface"
    participant WebApp as "Web Interface"
    participant Workflow as "Research Workflow"
    participant APIs as "External APIs"
    participant ReportGen as "Report Generator"
    
    alt Command Line Usage
        User->>CLI: Executes script with parameters
        CLI->>Workflow: Initializes with config
        Workflow->>APIs: Makes API calls
        APIs-->>Workflow: Returns data
        Workflow->>ReportGen: Generates report
        ReportGen-->>CLI: Returns formatted output
        CLI-->>User: Displays/saves output
    else Web Interface Usage
        User->>WebApp: Submits research request
        WebApp->>Workflow: Initializes with config
        Workflow->>APIs: Makes API calls
        APIs-->>Workflow: Returns data
        Workflow->>ReportGen: Generates report
        ReportGen-->>WebApp: Returns formatted output
        WebApp-->>User: Displays/saves output
    end
```

Sources: [README.md:82-106]()

## System Requirements

### Prerequisites

| Component | Purpose |
|-----------|---------|
| Python 3.12+ | Runtime environment |
| Pandoc | Document format conversion |
| pdfLaTeX | PDF generation |
| Together API Key | LLM access |
| Tavily API Key | Search functionality |
| HuggingFace Token | Model access |

Sources: [README.md:31-53](), [README.md:74-79]()

### Command Line Options

| Option | Description |
|--------|-------------|
| `--write-pdf` | Generate a PDF document of the report |
| `--write-html` | Create an HTML version of the report |
| `--write-podcast` | Create a podcast of the entire article |
| `--add-toc-image` | Add a visual table of contents image |
| `--config PATH` | Specify a custom configuration file |

Sources: [README.md:100-106]()

## Limitations and Disclaimer

As an LLM-based system, this tool may occasionally:

- Generate hallucinations or fabricate information that appears plausible
- Contain biases present in its training data
- Misinterpret complex queries or provide incomplete analyses
- Present outdated information

Always verify important information from generated reports with primary sources.

Sources: [README.md:108-117]()

---

