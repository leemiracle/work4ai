<!-- source: DeepWiki mcp.deepwiki.com · repo togethercomputer/open_deep_research · page 3 System Architecture · fetched 2026-12-02 -->

# System Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



This document provides a technical overview of the Open Deep Research system architecture, outlining its core components, workflows, and interaction patterns. It describes how the system's modules fit together to create a comprehensive research workflow powered by LLMs. 

For instructions on installing and configuring the system, see [Getting Started](#2). For details on using the benchmark system for evaluating LLM performance, see [Benchmark System](#4).

## High-Level Architecture Overview

The Together Open Deep Research system is built around a modular, extensible architecture that enables complex, multi-stage research workflows. The system follows an agent-based design pattern, where specialized components handle different aspects of the research process, from planning to output generation.

```mermaid
graph TD
    subgraph "Research System Core"
        Config["ConfigLoader<br>open_deep_researcher_config.yaml"]
        Main["MainResearchOrchestrator<br>together_open_deep_research.py"]
        WebApp["WebInterface<br>webapp.py"]
        
        Config --> Main
        WebApp --> Main
    end
    
    subgraph "Research Pipeline"
        Planning["ResearchPlanner"]
        Search["InformationGatherer<br>tavily_search"]
        Evaluation["SourceVerifier"]
        Synthesis["ContentGenerator"]
        
        Main --> Planning
        Planning --> Search
        Search --> Evaluation
        Evaluation --> Synthesis
        Evaluation -->|"Insufficient info"| Search
    end
    
    subgraph "Output Generation"
        ReportGen["ReportFormatter"]
        PDF["PDFGenerator<br>pandoc/pdfLaTeX"]
        HTML["HTMLGenerator<br>pandoc"]
        Podcast["PodcastGenerator"]
        
        Synthesis --> ReportGen
        ReportGen --> PDF
        ReportGen --> HTML
        ReportGen --> Podcast
    end
    
    subgraph "External Services"
        TogetherAPI["Together API<br>LLM Access"]
        TavilyAPI["Tavily API<br>Search Engine"]
        HuggingFaceAPI["HuggingFace API<br>Models"]
    end
    
    Main --> TogetherAPI
    Search --> TavilyAPI
    Main --> HuggingFaceAPI
```

Sources: [README.md:18-27]()

## Core Components

The system consists of several key components that work together to form the research pipeline:

| Component | Description | Implementation |
|-----------|-------------|----------------|
| Main Orchestrator | Controls the overall research flow and coordinates between components | `together_open_deep_research.py` |
| Configuration Manager | Loads and validates system configuration | YAML configuration files in `configs/` |
| Research Planner | Plans research strategy using multi-hop reasoning | LLM-powered planning module |
| Information Gatherer | Retrieves relevant information from external sources | Tavily search integration |
| Source Verifier | Evaluates and validates information sources | LLM-based validation logic |
| Content Generator | Synthesizes gathered information into coherent output | LLM-powered content generation |
| Report Formatter | Formats content into various output formats | Uses pandoc and other tools |
| Web Interface | Provides browser-based access to the research system | Implemented in `webapp.py` |

### Configuration System

The configuration system uses YAML files to define the behavior of the research pipeline. The primary configuration file is `open_deep_researcher_config.yaml`, which contains settings for:

- LLM model selection and parameters
- Search engine configuration
- Output formatting options
- Self-reflection parameters

```mermaid
classDiagram
    class ConfigLoader {
        +load_config(file_path)
        +validate_config()
    }
    
    class ResearchConfig {
        +model_settings
        +search_settings
        +output_settings
        +reflection_settings
    }
    
    class ModelConfig {
        +provider
        +model_name
        +temperature
        +max_tokens
    }
    
    class SearchConfig {
        +engine
        +max_results
        +search_depth
    }
    
    ConfigLoader --> ResearchConfig : creates
    ResearchConfig --> ModelConfig : contains
    ResearchConfig --> SearchConfig : contains
```

Sources: [README.md:74-80](), [README.md:100-106]()

## Research Workflow

The research workflow follows a multi-stage process with self-reflection capabilities to ensure high-quality outputs. The workflow consists of:

1. **Research Planning**: Uses LLM to break down research questions and plan approach
2. **Information Gathering**: Queries external sources via search APIs
3. **Source Verification**: Evaluates the quality and relevance of retrieved information
4. **Content Synthesis**: Combines verified information into comprehensive research content
5. **Output Generation**: Formats research results into desired output formats

```mermaid
flowchart LR
    Start["Research Request"] --> LoadConfig["Load Configuration"]
    LoadConfig --> Plan["ResearchPlanner<br>(Multi-hop reasoning)"]
    Plan --> Search["InformationGatherer<br>(Web Search via Tavily)"]
    Search --> Evaluate["SourceVerifier<br>(Citation validation)"]
    Evaluate -->|"Information sufficient"| Generate["ContentGenerator<br>(Report creation)"]
    Evaluate -->|"Information insufficient"| Search
    Generate --> Format["ReportFormatter<br>(Output generation)"]
    Format --> OutputPDF["PDF Output"]
    Format --> OutputHTML["HTML Output"]
    Format --> OutputPodcast["Podcast Output"]
    
    subgraph "Self-reflection stages"
        Plan
        Evaluate
        Generate
    end
```

Sources: [README.md:20-20](), [README.md:24-26]()

### Information Gathering Process

The information gathering process is a key component that differentiates this system from simple LLM-based summarization tools. It leverages external search APIs (primarily Tavily) to gather relevant, up-to-date information.

```mermaid
sequenceDiagram
    participant ResearchPlanner
    participant SearchManager as "InformationGatherer"
    participant TavilyAPI as "Tavily Search API"
    participant SourceVerifier
    
    ResearchPlanner->>SearchManager: Generate search queries
    SearchManager->>TavilyAPI: Execute search query
    TavilyAPI-->>SearchManager: Return search results
    SearchManager->>SourceVerifier: Provide retrieved information
    SourceVerifier->>SourceVerifier: Evaluate information quality
    alt Information sufficient
        SourceVerifier->>ContentGenerator: Proceed to content generation
    else Information insufficient
        SourceVerifier->>SearchManager: Request additional information
        SearchManager->>ResearchPlanner: Refine search strategy
    end
```

Sources: [README.md:24-24]()

## User Interfaces

The system provides two primary user interfaces:

1. **Command Line Interface**: Implemented directly in the main script, allowing execution with various parameters and options
2. **Web Interface**: Provides a browser-based interface using Gradio

### Command Line Interface

The command line interface allows users to:
- Specify a custom configuration file
- Select output formats (PDF, HTML, podcast)
- Add visual table of contents
- Configure other runtime parameters

```mermaid
graph LR
    User["User"] --> CLI["Command Line Interface<br>together_open_deep_research.py"]
    CLI --> ConfigParser["Config Parser"]
    ConfigParser --> ArgumentProcessor["Argument Processor"]
    ArgumentProcessor --> ResearchOrchestrator["Research Orchestrator"]
    ResearchOrchestrator --> OutputGenerator["Output Generator"]
    
    subgraph "CLI Options"
        ConfigOption["--config"]
        PDFOption["--write-pdf"]
        HTMLOption["--write-html"]
        PodcastOption["--write-podcast"]
        TOCOption["--add-toc-image"]
    end
    
    ConfigOption --> CLI
    PDFOption --> CLI
    HTMLOption --> CLI
    PodcastOption --> CLI
    TOCOption --> CLI
```

Sources: [README.md:83-92](), [README.md:100-106]()

### Web Interface

The web interface provides a user-friendly way to interact with the research system through a browser.

```mermaid
graph TD
    User["User"] --> WebUI["Web UI<br>webapp.py"]
    WebUI --> RequestHandler["Request Handler"]
    RequestHandler --> ConfigManager["Configuration Manager"]
    ConfigManager --> ResearchOrchestrator["Research Orchestrator"]
    ResearchOrchestrator --> ResponseFormatter["Response Formatter"]
    ResponseFormatter --> WebUI
```

Sources: [README.md:94-98]()

## External Dependencies Integration

The system relies on several external services and tools:

```mermaid
graph TD
    subgraph "External LLM Services"
        TogetherAPI["Together API<br>LLM Access"]
        HuggingFaceAPI["HuggingFace API<br>Models"]
    end
    
    subgraph "Information Services"
        TavilyAPI["Tavily API<br>Search Engine"]
    end
    
    subgraph "Document Generation Tools"
        Pandoc["Pandoc<br>Document Conversion"]
        PDFLaTeX["pdfLaTeX<br>PDF Generation"]
    end
    
    ResearchSystem["Research System"] --> TogetherAPI
    ResearchSystem --> HuggingFaceAPI
    ResearchSystem --> TavilyAPI
    ResearchSystem --> Pandoc
    ResearchSystem --> PDFLaTeX
```

Sources: [README.md:31-54](), [README.md:74-80]()

### API Integration

The system integrates with external APIs through dedicated client modules:

1. **Together API**: Provides access to advanced LLMs for the core reasoning components
2. **Tavily API**: Powers the search functionality for information gathering
3. **HuggingFace API**: Enables access to additional models as needed

```mermaid
classDiagram
    class APIClient {
        +authenticate()
        +execute_request()
        +handle_response()
    }
    
    class TogetherClient {
        +generate_text()
        +stream_response()
    }
    
    class TavilyClient {
        +search()
        +process_results()
    }
    
    class HuggingFaceClient {
        +access_model()
        +generate_embedding()
    }
    
    APIClient <|-- TogetherClient
    APIClient <|-- TavilyClient
    APIClient <|-- HuggingFaceClient
```

Sources: [README.md:74-80]()

## System Integration Architecture

This diagram illustrates how the various components integrate to form the complete system:

```mermaid
graph TD
    subgraph "User Interfaces"
        CLI["Command Line Interface"]
        WebApp["Web Interface<br>webapp.py"]
    end
    
    subgraph "Configuration"
        ConfigYAML["YAML Configuration<br>open_deep_researcher_config.yaml"]
        EnvVars["Environment Variables<br>API Keys"]
    end
    
    subgraph "Core System"
        Orchestrator["Research Orchestrator<br>together_open_deep_research.py"]
        
        subgraph "Research Pipeline"
            Planner["Research Planner"]
            Searcher["Information Gatherer"]
            Verifier["Source Verifier"]
            Generator["Content Generator"]
        end
    end
    
    subgraph "Output System"
        Formatter["Report Formatter"]
        PDFGen["PDF Generator"]
        HTMLGen["HTML Generator"]
        PodcastGen["Podcast Generator"]
    end
    
    subgraph "External Services"
        TogetherAPI["Together API"]
        TavilyAPI["Tavily API"]
        HuggingFaceAPI["HuggingFace API"]
    end
    
    CLI --> Orchestrator
    WebApp --> Orchestrator
    ConfigYAML --> Orchestrator
    EnvVars --> Orchestrator
    
    Orchestrator --> Planner
    Planner --> Searcher
    Searcher --> Verifier
    Verifier --> Generator
    Generator --> Formatter
    
    Formatter --> PDFGen
    Formatter --> HTMLGen
    Formatter --> PodcastGen
    
    Orchestrator --> TogetherAPI
    Searcher --> TavilyAPI
    Orchestrator --> HuggingFaceAPI
```

Sources: [README.md:18-27](), [README.md:83-106]()

## Data Flow

The following diagram illustrates the data flow through the system from user request to final output:

```mermaid
flowchart LR
    subgraph "User Input"
        Research["Research Query"]
        Config["Configuration Options"]
    end
    
    subgraph "Processing"
        Planning["Research Planning"]
        Searching["Information Gathering"]
        Evaluation["Source Verification"]
        Synthesis["Content Generation"]
    end
    
    subgraph "Output Generation"
        Formatting["Format Conversion"]
        Outputs["Final Outputs"]
    end
    
    Research --> Planning
    Config --> Planning
    Planning --> Searching
    Searching --> Evaluation
    Evaluation -->|"Feedback Loop"| Searching
    Evaluation --> Synthesis
    Synthesis --> Formatting
    Formatting --> Outputs
```

Sources: [README.md:20-27]()

## Conclusion

The Together Open Deep Research system implements a sophisticated, modular architecture that enables comprehensive research capabilities through a combination of LLM agents, external information sources, and structured workflows. The system's design emphasizes:

1. **Modularity**: Clear separation of concerns between components
2. **Extensibility**: Easy to extend with new capabilities or modify existing ones
3. **Quality Control**: Multiple self-reflection stages ensure reliable outputs
4. **Multiple Output Formats**: Flexible presentation of research results

This architecture allows the system to handle complex research tasks that require multi-hop reasoning and comprehensive information gathering, going beyond what simpler LLM-based systems can achieve.

For more detailed information about specific components, please refer to [Core Components](#3.1) and [Research Workflow](#3.2).

---

