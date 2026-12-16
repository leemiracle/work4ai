<!-- source: DeepWiki mcp.deepwiki.com · repo togethercomputer/open_deep_research · page 2 Getting Started · fetched 2026-12-02 -->

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [README.md](README.md)

</details>



This page provides instructions for setting up and running the Open Deep Research system on your local machine. You will learn how to install prerequisites, configure API keys, and execute the system using either the command-line interface or the web application.

For detailed information about configuration options, refer to [Configuration](#2.2). For practical examples of how to use the system, see [Usage Examples](#2.3).

## System Requirements

Before setting up Open Deep Research, ensure your system meets the following requirements:

- Python 3.12 or higher
- Sufficient disk space for dependencies (approximately 1GB)
- Internet connection for API access
- Required API keys (Together AI, Tavily, HuggingFace)

### Document Generation Tools

The system requires the following tools for generating output documents:

| Tool | Purpose |
|------|---------|
| Pandoc | Document conversion between formats |
| pdfLaTeX | PDF generation from LaTeX source |

Sources: [README.md:33-53]()

## Installation Process

The following diagram outlines the installation process for the Open Deep Research system:

```mermaid
flowchart TD
    A["Install Prerequisites"] --> B["Set Up Environment"]
    B --> C["Install Dependencies"]
    C --> D["Configure API Keys"]
    D --> E["Verify Installation"]
    
    subgraph "Prerequisites"
        A1["Install Python 3.12+"]
        A2["Install Pandoc"]
        A3["Install pdfLaTeX"]
    end
    
    A --> A1
    A --> A2
    A --> A3
```

Sources: [README.md:29-53]()

### Installing Prerequisites

Install the required external tools based on your operating system:

| Tool | macOS | Ubuntu/Debian | Windows |
|------|-------|---------------|---------|
| Pandoc | `brew install pandoc` | `sudo apt-get install pandoc` | Download installer from pandoc.org |
| pdfLaTeX | `brew install basictex` | `sudo apt-get install texlive-xetex` | Download MiKTeX |

Sources: [README.md:35-53]()

### Setting Up the Environment

To set up your Python environment, follow these steps:

```bash
# Install uv (faster alternative to pip)
curl -LsSf https://astral.sh/uv/install.sh | sh

# Create and activate virtual environment
uv venv --python=3.12
source .venv/bin/activate  # On Windows, use: .venv\Scripts\activate

# Install project dependencies
uv pip install -r pyproject.toml
uv lock --check

# Optional: install with open-deep-research package (for langgraph evals)
uv pip install -e ".[with-open-deep-research]"
```

Sources: [README.md:58-72]()

## Configuration Setup

### API Keys

The system requires the following API keys to function properly:

```mermaid
graph TD
    subgraph "Required API Keys"
        Together["TOGETHER_API_KEY<br>For LLM access"]
        Tavily["TAVILY_API_KEY<br>For web search capabilities"]
        HuggingFace["HUGGINGFACE_TOKEN<br>For accessing models"]
    end
    
    Config["together_open_deep_research.py"] --> Together
    Config --> Tavily
    Config --> HuggingFace
```

Set up your API keys as environment variables:

```bash
export TOGETHER_API_KEY=your_key_here
export TAVILY_API_KEY=your_key_here
export HUGGINGFACE_TOKEN=your_token_here
```

On Windows, use `set` instead of `export`.

Sources: [README.md:74-80]()

### Configuration File

The system uses a YAML configuration file to control its behavior. The default configuration file is located at `configs/open_deep_researcher_config.yaml`. You can specify a custom configuration file using the `--config` option when running the system.

## Running the System

The Open Deep Research system can be run in two ways: using the command-line interface or the web application.

```mermaid
flowchart LR
    Start["Start"] --> Method{"Choose method"}
    Method -->|"Command-line"| CLI["together_open_deep_research.py"]
    Method -->|"Web interface"| Web["webapp.py"]
    
    CLI --> Options["Command Options:<br>--write-pdf<br>--write-html<br>--write-podcast<br>--add-toc-image<br>--config PATH"]
    Web --> Browser["Access via web browser"]
    
    Options --> Results["Research Results"]
    Browser --> Results
```

Sources: [README.md:84-107]()

### Command-Line Interface

To run the system via the command line:

```bash
# Set Python path
export PYTHONPATH=$PYTHONPATH:$(pwd)/src

# Run with default options
python src/together_open_deep_research.py --config configs/open_deep_researcher_config.yaml
```

#### Available Options

The command-line interface supports several options:

| Option | Description |
|--------|-------------|
| `--write-pdf` | Generate a PDF document of the report |
| `--write-html` | Create an HTML version of the report |
| `--write-podcast` | Create a podcast of the entire article |
| `--add-toc-image` | Add a visual table of contents image |
| `--config PATH` | Specify a custom configuration file |

Sources: [README.md:86-107]()

### Web Application

To run the system using the web interface:

```bash
# Ensure Python path is set
export PYTHONPATH=$PYTHONPATH:$(pwd)/src

# Launch the web app
python src/webapp.py
```

After running this command, access the web interface through your browser. The interface allows you to enter research queries and configure output options without using the command line.

## System Component Overview

The following diagram shows the key components involved when using the Open Deep Research system:

```mermaid
graph TD
    subgraph "User Interfaces"
        CLI["together_open_deep_research.py"]
        WebApp["webapp.py"]
    end
    
    subgraph "Configuration"
        Config["open_deep_researcher_config.yaml"]
    end
    
    subgraph "External Services"
        Together["Together API"]
        Tavily["Tavily Search API"]
        HF["HuggingFace API"]
    end
    
    subgraph "Output Formats"
        PDF["PDF Output"]
        HTML["HTML Output"]
        Podcast["Podcast Output"]
    end
    
    CLI --> Config
    WebApp --> Config
    Config --> Together
    Config --> Tavily
    Config --> HF
    CLI --> PDF
    CLI --> HTML
    CLI --> Podcast
    WebApp --> PDF
    WebApp --> HTML
    WebApp --> Podcast
```

Sources: [README.md:84-107]()

## Workflow Overview

This diagram illustrates the basic workflow of using the Open Deep Research system:

```mermaid
sequenceDiagram
    participant User
    participant System as "Open Deep Research"
    participant APIs as "External APIs"
    
    User->>System: Install prerequisites
    User->>System: Configure API keys
    User->>System: Submit research topic
    System->>APIs: Request information
    APIs->>System: Return search results
    System->>System: Process and synthesize information
    System->>User: Generate research report
```

## Troubleshooting

If you encounter issues during installation or execution:

1. Verify that all prerequisites are correctly installed
2. Ensure API keys are properly set as environment variables
3. Check that the Python version is 3.12 or higher
4. Confirm internet connectivity for API access
5. Review the `.gitignore` file for potential file conflicts

Sources: [.gitignore:1-21]()

## Next Steps

After successfully setting up and running the system, refer to the following resources for more advanced usage:

- [Configuration](#2.2) for detailed configuration options
- [Usage Examples](#2.3) for practical examples
- [System Architecture](#3) for understanding the system's components
- [API Reference](#5) for programmatic interaction with the system

---

