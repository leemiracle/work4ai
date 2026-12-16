<!-- source: DeepWiki mcp.deepwiki.com · repo togethercomputer/open_deep_research · page 5 API Reference · fetched 2026-12-02 -->

# API Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



This document provides a comprehensive reference for the interfaces exposed by the Open Deep Research system. It covers the command-line interface (CLI), web application, and external API integrations. For information about the system's internal architecture and components, see [System Architecture](#3).

## Command-Line Interface

The primary way to interact with the Open Deep Research system is through its command-line interface provided by the `together_open_deep_research.py` script.

### Basic Usage

```bash
# Set Python path
export PYTHONPATH=$PYTHONPATH:$(pwd)/src

# Run with default options
python src/together_open_deep_research.py --config configs/open_deep_researcher_config.yaml
```

### CLI Parameters

| Parameter | Description | Default |
|-----------|-------------|---------|
| `--config PATH` | Path to configuration file | `configs/open_deep_researcher_config.yaml` |
| `--write-pdf` | Generate a PDF document of the report | False |
| `--write-html` | Create an HTML version of the report | False |
| `--write-podcast` | Create a Podcast of the entire article | False |
| `--add-toc-image` | Add a visual table of contents image | False |

### CLI Workflow Diagram

The following diagram illustrates how the command-line interface connects to the underlying research system:

```mermaid
flowchart TD
    User[/"User"/] --> |"Executes"| CLI["together_open_deep_research.py"]
    CLI --> |"Loads"| Config["open_deep_researcher_config.yaml"]
    CLI --> |"Processes flags"| Flags["CLI Flags"]
    CLI --> |"Initiates"| ResearchFlow["Research Workflow"]
    
    subgraph "Research Workflow Components"
        ResearchFlow --> Planning["Planning Module"]
        ResearchFlow --> Search["Search Module"]
        ResearchFlow --> Evaluation["Information Evaluation"]
        ResearchFlow --> Synthesis["Content Synthesis"]
    end
    
    subgraph "External Services"
        Planning --> TogetherAPI["Together API"]
        Search --> TavilyAPI["Tavily API"]
        Evaluation --> TogetherAPI
        Synthesis --> TogetherAPI
        Synthesis --> HuggingFaceAPI["HuggingFace API"]
    end
    
    ResearchFlow --> |"Generates"| Results["Research Results"]
    
    subgraph "Output Generation"
        Results --> |"--write-pdf"| PDFOutput["PDF Output"]
        Results --> |"--write-html"| HTMLOutput["HTML Output"]
        Results --> |"--write-podcast"| PodcastOutput["Podcast Output"]
        Results --> |"--add-toc-image"| TOCImage["TOC Image"]
    end
```

Sources: [README.md:82-107]()

## Web Application Interface

The system also provides a web-based interface through the `webapp.py` script, which allows users to interact with the research system through a browser.

### Starting the Web Application

```bash
python src/webapp.py
```

### Web Application Workflow Diagram

The following diagram illustrates the web application interface and its connection to the underlying research system:

```mermaid
flowchart TD
    User[/"User"/] --> |"Accesses"| WebApp["webapp.py"]
    WebApp --> |"Displays"| UI["Web Interface"]
    User --> |"Inputs via"| UI
    WebApp --> |"Initiates"| ResearchFlow["Research Workflow"]
    
    subgraph "Research Workflow Components"
        ResearchFlow --> Planning["Planning Module"]
        ResearchFlow --> Search["Search Module"]
        ResearchFlow --> Evaluation["Information Evaluation"]
        ResearchFlow --> Synthesis["Content Synthesis"]
    end
    
    subgraph "External Services"
        Planning --> TogetherAPI["Together API"]
        Search --> TavilyAPI["Tavily API"]
        Evaluation --> TogetherAPI
        Synthesis --> TogetherAPI
        Synthesis --> HuggingFaceAPI["HuggingFace API"]
    end
    
    ResearchFlow --> |"Generates"| Results["Research Results"]
    Results --> |"Displays in"| UI
```

Sources: [README.md:94-98]()

## External API Configuration

The system requires the following API keys to be set as environment variables before use:

| API | Environment Variable | Purpose |
|-----|---------------------|---------|
| Together API | `TOGETHER_API_KEY` | Access to large language models for planning, evaluation, and synthesis |
| Tavily API | `TAVILY_API_KEY` | Web search functionality for information gathering |
| HuggingFace | `HUGGINGFACE_TOKEN` | Access to additional machine learning models |

### Setting Up API Keys

```bash
export TOGETHER_API_KEY=your_key_here
export TAVILY_API_KEY=your_key_here
export HUGGINGFACE_TOKEN=your_token_here
```

Sources: [README.md:74-80]()

### System-API Integration Architecture

The following diagram illustrates how the Open Deep Research system integrates with external APIs:

```mermaid
graph TD
    subgraph "User Interfaces"
        CLI["together_open_deep_research.py"]
        WebApp["webapp.py"]
    end
    
    subgraph "Core Research System"
        ResearchSystem["Research Workflow"]
        Planning["Planning Module"]
        Search["Search Module"]
        Evaluation["Evaluation Module"]
        Synthesis["Synthesis Module"]
        OutputGen["Output Generator"]
    end
    
    subgraph "External APIs"
        TogetherAPI["Together API (TOGETHER_API_KEY)"]
        TavilyAPI["Tavily API (TAVILY_API_KEY)"]
        HuggingFaceAPI["HuggingFace API (HUGGINGFACE_TOKEN)"]
    end
    
    subgraph "Output Formats"
        PDF["PDF Output (Pandoc/pdfLaTeX)"]
        HTML["HTML Output"]
        Podcast["Podcast Output"]
        TOCImage["Table of Contents Image"]
    end
    
    CLI --> ResearchSystem
    WebApp --> ResearchSystem
    
    ResearchSystem --> Planning
    ResearchSystem --> Search
    ResearchSystem --> Evaluation
    ResearchSystem --> Synthesis
    ResearchSystem --> OutputGen
    
    Planning --> TogetherAPI
    Search --> TavilyAPI
    Evaluation --> TogetherAPI
    Synthesis --> TogetherAPI
    Synthesis --> HuggingFaceAPI
    
    OutputGen --> PDF
    OutputGen --> HTML
    OutputGen --> Podcast
    OutputGen --> TOCImage
```

Sources: [README.md:74-80](), [README.md:100-107]()

## Configuration File Reference

The system's behavior is controlled through YAML configuration files. The default configuration is located at `configs/open_deep_researcher_config.yaml`.

### Using Custom Configuration

To use a custom configuration file:

```bash
python src/together_open_deep_research.py --config path/to/your/custom_config.yaml
```

### Configuration and Command Line Arguments Interaction

```mermaid
flowchart TD
    User[/"User"/] --> |"Executes"| CLI["together_open_deep_research.py"]
    User --> |"Creates/Modifies"| ConfigFile["Configuration File (.yaml)"]
    CLI --> |"--config"| ConfigFile
    CLI --> |"Parses"| CLIArgs["Command Line Arguments"]
    
    subgraph "Configuration Components"
        ConfigFile --> ModelConfig["Model Configuration"]
        ConfigFile --> WorkflowConfig["Workflow Configuration"]
        ConfigFile --> OutputConfig["Output Configuration"]
        ConfigFile --> APIConfig["API Configuration"]
    end
    
    subgraph "CLI Arguments"
        CLIArgs --> OutputFlags["Output Format Flags"]
        CLIArgs --> TOCFlag["Table of Contents Flag"]
    end
    
    ModelConfig --> ResearchSystem["Research System"]
    WorkflowConfig --> ResearchSystem
    OutputConfig --> ResearchSystem
    APIConfig --> ResearchSystem
    OutputFlags --> ResearchSystem
    TOCFlag --> ResearchSystem
```

Sources: [README.md:82-107]()

## Tool Dependencies

The system depends on external tools for generating certain output formats:

| Tool | Purpose | Installation (macOS) | Installation (Ubuntu/Debian) | Installation (Windows) |
|------|---------|---------------------|----------------------------|------------------------|
| Pandoc | Document conversion | `brew install pandoc` | `sudo apt-get install pandoc` | [Download installer](https://pandoc.org/installing.html) |
| pdfLaTeX | PDF generation | `brew install basictex` | `sudo apt-get install texlive-xetex` | [Download MiKTeX](https://miktex.org/download) |

Sources: [README.md:31-54]()

## System Integration Path

The following diagram shows how the different components of the API connect to form the complete Open Deep Research system:

```mermaid
flowchart LR
    subgraph "User Entry Points"
        CLI["together_open_deep_research.py"]
        WebApp["webapp.py"]
    end
    
    subgraph "Configuration"
        Config["open_deep_researcher_config.yaml"]
        EnvVars["Environment Variables<br>TOGETHER_API_KEY<br>TAVILY_API_KEY<br>HUGGINGFACE_TOKEN"]
    end
    
    subgraph "Research Process"
        Process["Research Workflow<br>(Multi-stage process)"]
    end
    
    subgraph "External Dependencies"
        TogetherAPI["Together API"]
        TavilyAPI["Tavily API"]
        HuggingFaceAPI["HuggingFace API"]
        Tools["Document Tools<br>Pandoc & pdfLaTeX"]
    end
    
    subgraph "Output Generation"
        OutputGen["Output Generator"]
        Formats["Output Formats<br>PDF, HTML, Podcast, TOC Image"]
    end
    
    CLI --> Config
    CLI --> EnvVars
    WebApp --> Config
    WebApp --> EnvVars
    
    Config --> Process
    EnvVars --> Process
    
    Process --> TogetherAPI
    Process --> TavilyAPI
    Process --> HuggingFaceAPI
    
    Process --> OutputGen
    OutputGen --> Tools
    OutputGen --> Formats
```

Sources: [README.md:20-27](), [README.md:74-107]()

This API Reference provides an overview of the interfaces available in the Open Deep Research system. For more detailed information about using specific components, please refer to the [Usage Examples](#2.3) section.

---

