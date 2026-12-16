# Page: Overview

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

# Page: Getting Started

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

# Page: Installation

# Installation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [README.md](README.md)

</details>



This document provides detailed instructions for installing the Open Deep Research system and its dependencies. It covers the prerequisites, environment setup, API configuration, and verification of the installation. For information about system configuration after installation, see [Configuration](#2.2). For examples of running the system, see [Usage Examples](#2.3).

## System Requirements

The Open Deep Research system requires several components to function properly:

### Diagram: Installation Components to Runtime Operations

```mermaid
flowchart LR
    subgraph "Installation Components"
        Python["Python 3.12+"]
        Pandoc["Pandoc"]
        LaTeX["pdfLaTeX"]
        TogetherKey["TOGETHER_API_KEY"]
        TavilyKey["TAVILY_API_KEY"]
        HFKey["HUGGINGFACE_TOKEN"]
    end
    
    subgraph "Runtime Operations"
        Research["Research Process<br>(together_open_deep_research.py)"]
        PDFGen["PDF Generation<br>(Pandoc + pdfLaTeX)"]
        LLMOps["LLM Operations<br>(Together API)"]
        Search["Web Search<br>(Tavily API)"]
        Models["Model Access<br>(HuggingFace)"]
    end
    
    Python --> Research
    Pandoc --> PDFGen
    LaTeX --> PDFGen
    TogetherKey --> LLMOps
    TavilyKey --> Search
    HFKey --> Models
    
    Research --> LLMOps
    Research --> Search
    Research --> Models
    Research --> PDFGen
```

Sources: [README.md:29-80]()

### Required Tools

The following table lists the required tools and their installation instructions for different operating systems:

| Tool | macOS | Ubuntu/Debian | Windows |
|------|-------|---------------|---------|
| Python 3.12+ | Download from python.org or use brew | `sudo apt-get install python3.12` | Download installer from python.org |
| Pandoc | `brew install pandoc` | `sudo apt-get install pandoc` | Download installer from pandoc.org |
| pdfLaTeX | `brew install basictex` | `sudo apt-get install texlive-xetex` | Download MiKTeX |

Sources: [README.md:31-54]()

## Installation Architecture

The following diagram shows how the installed components relate to the system files and external services:

```mermaid
graph TD
    subgraph "Installation Requirements"
        Python["Python 3.12+"]
        Tools["Document Tools<br>(Pandoc & pdfLaTeX)"]
        VEnv["Virtual Environment<br>(.venv/)"]
        PyDeps["Python Dependencies<br>(pyproject.toml)"]
        APIKeys["API Keys<br>(Environment Variables)"]
    end
    
    subgraph "System Files"
        MainScript["src/together_open_deep_research.py<br>(Main Entry Point)"]
        WebApp["src/webapp.py<br>(Web Interface)"]
        Config["configs/open_deep_researcher_config.yaml<br>(System Configuration)"]
    end
    
    subgraph "External Services"
        TogetherAPI["Together API<br>(TOGETHER_API_KEY)"]
        TavilyAPI["Tavily API<br>(TAVILY_API_KEY)"]
        HFAPI["HuggingFace API<br>(HUGGINGFACE_TOKEN)"]
    end
    
    Python --> MainScript
    Python --> WebApp
    Tools --> MainScript
    VEnv --> PyDeps
    PyDeps --> MainScript
    PyDeps --> WebApp
    APIKeys --> TogetherAPI
    APIKeys --> TavilyAPI
    APIKeys --> HFAPI
    Config --> MainScript
    Config --> WebApp
    
    MainScript --> TogetherAPI
    MainScript --> TavilyAPI
    MainScript --> HFAPI
    WebApp --> MainScript
```

Sources: [README.md:29-80]()

## Installation Process

Follow these steps to install the Open Deep Research system:

```mermaid
flowchart TD
    Start(["Start Installation"]) --> InstallPython["Install Python 3.12+"]
    InstallPython --> InstallTools["Install Required Tools<br>(Pandoc & pdfLaTeX)"]
    InstallTools --> InstallUV["Install UV<br>(Package Manager)"]
    InstallUV --> CreateVenv["Create Virtual Environment<br>uv venv --python=3.12"]
    CreateVenv --> ActivateVenv["Activate Virtual Environment<br>source .venv/bin/activate"]
    ActivateVenv --> InstallDeps["Install Dependencies<br>uv pip install -r pyproject.toml"]
    InstallDeps --> ConfigAPI["Configure API Keys<br>(Together, Tavily, HuggingFace)"]
    ConfigAPI --> VerifyInstall["Verify Installation<br>(Run Basic Query)"]
    VerifyInstall --> End(["Installation Complete"])
```

Sources: [README.md:57-72]()

### 1. Install Prerequisites

Before proceeding, ensure you have installed:
- Python 3.12 or higher
- Pandoc and pdfLaTeX as outlined in the table above

### 2. Clone the Repository

```bash
git clone https://github.com/togethercomputer/open_deep_research.git
cd open_deep_research
```

### 3. Set Up the Environment

The project uses `uv` (a faster alternative to pip) for managing dependencies:

```bash
# Install uv
curl -LsSf https://astral.sh/uv/install.sh | sh

# Create and activate virtual environment
uv venv --python=3.12
source .venv/bin/activate  # On Windows use: .venv\Scripts\activate

# Install project dependencies
uv pip install -r pyproject.toml
uv lock --check
```

For advanced usage including langgraph evaluations, install the extended dependencies:

```bash
uv pip install -e ".[with-open-deep-research]"
```

Sources: [README.md:57-72]()

### 4. Configure API Keys

Set up the required API keys as environment variables:

```bash
export TOGETHER_API_KEY=your_key_here
export TAVILY_API_KEY=your_key_here
export HUGGINGFACE_TOKEN=your_token_here
```

On Windows, use the `set` command instead of `export`.

Sources: [README.md:74-80]()

## Verifying Installation

To verify that your installation is working correctly:

1. Set the Python path to include the src directory:
   ```bash
   export PYTHONPATH=$PYTHONPATH:$(pwd)/src
   ```

2. Run a basic test query:
   ```bash
   python src/together_open_deep_research.py --config configs/open_deep_researcher_config.yaml
   ```

3. You should see the system begin processing a default query. If errors occur, check that:
   - All dependencies are installed correctly
   - API keys are set properly
   - Python path includes the src directory

Sources: [README.md:82-98]()

## Common Installation Issues

### Missing LaTeX Components

When generating PDF outputs, you might encounter errors if specific LaTeX packages are missing. Install additional components as needed:

- macOS: `sudo tlmgr install collection-fontsrecommended`
- Ubuntu: `sudo apt-get install texlive-fonts-recommended`
- Windows: Use the MiKTeX Package Manager to install missing packages

### API Key Configuration

If you receive authentication errors, double-check that your environment variables are set correctly. For persistent configuration, consider adding these to your shell profile (~/.bashrc, ~/.zshrc) or using a .env file (requires additional setup).

### Python Path Issues

If you encounter import errors when running the system, make sure your PYTHONPATH environment variable is correctly set to include the src directory:

```bash
# From the repository root directory
export PYTHONPATH=$PYTHONPATH:$(pwd)/src
```

## Next Steps

After successful installation:

- Proceed to [Configuration](#2.2) to customize the system settings
- Check out [Usage Examples](#2.3) for practical ways to use the system
- Review the [System Architecture](#3) for a deeper understanding of how components work together

---

# Page: Configuration

# Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



This document explains how to configure the Together Open Deep Research system, including setting up required API keys, understanding the configuration file structure, and using command-line options. For information about running the system after configuration, see [Usage Examples](#2.3).

## API Keys

The system requires several API keys to access external services. These must be set as environment variables before running the system:

```bash
export TOGETHER_API_KEY=your_key_here
export TAVILY_API_KEY=your_key_here
export HUGGINGFACE_TOKEN=your_token_here
```

| API Key | Purpose |
|---------|---------|
| TOGETHER_API_KEY | Access to Together AI's language models for research workflow |
| TAVILY_API_KEY | Powers the search functionality for information gathering |
| HUGGINGFACE_TOKEN | Access to additional models from HuggingFace |

Sources: [README.md:76-80]()

## Configuration File

The system uses a YAML configuration file to define its behavior. The default configuration file is located at `configs/open_deep_researcher_config.yaml`. This configuration file controls various aspects of the research process, including model selection, search parameters, and output formatting.

### Using a Custom Configuration File

You can specify a different configuration file using the `--config` command-line option:

```bash
python src/together_open_deep_research.py --config path/to/your/config.yaml
```

Sources: [README.md:91](), [README.md:106]()

## Command-Line Options

The system supports several command-line options that can be used when running the main script:

| Option | Description |
|--------|-------------|
| `--write-pdf` | Generate a PDF document of the report |
| `--write-html` | Create an HTML version of the report |
| `--write-podcast` | Create a Podcast of the entire article |
| `--add-toc-image` | Add a visual table of contents image |
| `--config PATH` | Specify a custom configuration file |

Example usage:

```bash
python src/together_open_deep_research.py --config configs/open_deep_researcher_config.yaml --write-pdf --write-html
```

Sources: [README.md:102-106]()

## Configuration Architecture

### Configuration Flow

The following diagram illustrates how configuration integrates with the system components:

```mermaid
graph TD
    A["configs/open_deep_researcher_config.yaml"] --> B["src/together_open_deep_research.py"]
    A --> C["src/webapp.py"]
    D["Environment Variables (API Keys)"] --> B
    D --> C
    E["Command Line Options"] --> B
    
    B --> F["Research Workflow"]
    C --> F
    F --> G["Output Generation"]
    E -- "--write-pdf, --write-html, etc." --> G
```

Sources: System Architecture Overview diagrams, [README.md:91-98]()

### Configuration to Code Mapping

This diagram shows how configuration options map to specific code components:

```mermaid
flowchart TD
    A["configs/open_deep_researcher_config.yaml"]
    B["Environment Variables"]
    C["Command Line Arguments"]
    
    D["together_open_deep_research.py"]
    E["webapp.py"]
    
    F["Planning Module"]
    G["Search Module"]
    H["Evaluation Module"]
    I["Synthesis Module"]
    
    J["PDF Generator"]
    K["HTML Generator"]
    L["Podcast Generator"]
    M["TOC Image Generator"]
    
    A --> D
    A --> E
    B -- "TOGETHER_API_KEY" --> F
    B -- "TOGETHER_API_KEY" --> H
    B -- "TOGETHER_API_KEY" --> I
    B -- "TAVILY_API_KEY" --> G
    B -- "HUGGINGFACE_TOKEN" --> F
    
    C -- "--write-pdf" --> J
    C -- "--write-html" --> K
    C -- "--write-podcast" --> L
    C -- "--add-toc-image" --> M
    C -- "--config" --> D
    
    D --> F
    D --> G
    D --> H
    D --> I
    D --> J
    D --> K
    D --> L
    D --> M
```

Sources: System Architecture Overview diagrams, [README.md:76-80](), [README.md:102-106]()

## Web Application Configuration

The system includes a web application that can be run using:

```bash
python src/webapp.py
```

The web application uses the same configuration file and environment variables as the command-line interface, but does not accept command-line options for output formats. These options are likely presented in the web interface instead.

Sources: [README.md:96-98](), System Architecture Overview diagrams

## Required External Tools

In addition to the Python dependencies, the system requires the following external tools for generating various output formats:

| Tool | Purpose |
|------|---------|
| Pandoc | Document conversion for generating different output formats |
| pdfLaTeX | PDF generation from LaTeX files |

Installation instructions for these tools are platform-dependent:

| Tool | macOS | Ubuntu/Debian | Windows |
|------|-------|--------------|---------|
| Pandoc | `brew install pandoc` | `sudo apt-get install pandoc` | [Download installer](https://pandoc.org/installing.html) |
| pdfLaTeX | `brew install basictex` | `sudo apt-get install texlive-xetex` | [Download MiKTeX](https://miktex.org/download) |

Sources: [README.md:33-54]()

---

# Page: Usage Examples

# Usage Examples

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



This document provides practical examples of using the Together Open Deep Research system for various research scenarios. It demonstrates how to use both the command-line interface and web application, along with customization options for different research needs. For installation instructions, see [Installation](#2.1), and for configuration details, see [Configuration](#2.2).

## Basic Usage

The Open Deep Research system can be used through either a command-line interface or a web application.

### Command-Line Interface

The basic command to run a research task is:

```bash
export PYTHONPATH=$PYTHONPATH:$(pwd)/src
python src/together_open_deep_research.py --config configs/open_deep_researcher_config.yaml
```

This command runs the research workflow with the default configuration. When executed, the system will prompt you to enter your research question.

Sources: [README.md:87-91]()

### Web Application Interface

For users who prefer a graphical interface, the system provides a Gradio-based web application:

```bash
python src/webapp.py
```

After running this command, the web interface will be accessible through your browser. The interface allows you to enter your research question and see the results in real-time.

Sources: [README.md:96-98]()

## Output Format Options

The system supports multiple output formats that can be specified via command-line options:

| Option | Description |
|--------|-------------|
| `--write-pdf` | Generates a PDF document of the research report |
| `--write-html` | Creates an HTML version of the report |
| `--write-podcast` | Creates a podcast version of the report |
| `--add-toc-image` | Adds a visual table of contents image to the report |

Example command for generating all output formats:

```bash
python src/together_open_deep_research.py --config configs/open_deep_researcher_config.yaml --write-pdf --write-html --write-podcast --add-toc-image
```

Sources: [README.md:102-106]()

## Research Workflow Visualization

The following diagram illustrates the typical research workflow when using the system:

### Research Process Flow

```mermaid
flowchart TD
    A["User Input"] --> B["Research Question"]
    B --> C["together_open_deep_research.py"]
    
    subgraph "Research Process"
        C --> D["Planning Phase"]
        D --> E["Search Phase"]
        E --> F["Evaluation Phase"]
        F --> G["Synthesis Phase"]
        G --> H["Report Generation"]
    end
    
    H --> I["Output Generation"]
    
    subgraph "Output Formats"
        I --> J["PDF Report"]
        I --> K["HTML Report"]
        I --> L["Podcast Audio"]
    end
```

Sources: [README.md:20-27]()

## Example Research Scenarios

### Scenario 1: Academic Literature Review

For conducting an academic literature review on a specific topic:

```bash
python src/together_open_deep_research.py --config configs/open_deep_researcher_config.yaml --write-pdf
```

Research question example: "What are the latest developments in quantum computing algorithms for optimization problems?"

### Scenario 2: Market Analysis

For market analysis research with multiple output formats:

```bash
python src/together_open_deep_research.py --config configs/open_deep_researcher_config.yaml --write-pdf --write-html
```

Research question example: "What is the current state and future projections of the electric vehicle market in Europe?"

### Scenario 3: Technical Documentation

For creating technical documentation with a podcast version:

```bash
python src/together_open_deep_research.py --config configs/open_deep_researcher_config.yaml --write-html --write-podcast
```

Research question example: "How do modern containerization technologies compare in terms of security features?"

## System Component Interaction

The following diagram shows how system components interact during the research process:

### Component Interaction Flow

```mermaid
sequenceDiagram
    participant User
    participant CLI as "together_open_deep_research.py"
    participant Config as "open_deep_researcher_config.yaml"
    participant Plan as "Planning Module"
    participant Search as "Search Module (Tavily API)"
    participant Eval as "Evaluation Module"
    participant Gen as "Report Generator"
    participant Output as "Output Formatters"

    User->>CLI: Run with parameters
    CLI->>Config: Load configuration
    CLI->>User: Prompt for research question
    User->>CLI: Input research question
    
    CLI->>Plan: Initialize planning
    Plan->>Plan: Develop research strategy
    Plan->>Search: Execute search queries
    Search->>Search: Gather information
    Search->>Eval: Pass search results
    Eval->>Eval: Evaluate information quality
    
    alt Information insufficient
        Eval->>Search: Request additional information
        Search->>Eval: Return new information
    end
    
    Eval->>Gen: Pass verified information
    Gen->>Gen: Synthesize research report
    Gen->>Output: Pass report content
    
    par Output Generation
        Output->>Output: Generate PDF (if requested)
        Output->>Output: Generate HTML (if requested)
        Output->>Output: Generate Podcast (if requested)
    end
    
    Output->>CLI: Return formatted outputs
    CLI->>User: Present research results
```

Sources: [README.md:20-27](), [README.md:87-106]()

## Custom Configuration Examples

The system allows customization through configuration files. Here are examples of using custom configurations for specific research needs:

### Using a Custom Configuration File

```bash
python src/together_open_deep_research.py --config path/to/custom_config.yaml
```

### Example Configuration Customizations

For specialized research areas, you might want to modify the following aspects in your custom configuration file:

1. Model selection for different research domains
2. Search parameters for specialized topics
3. Output formatting preferences

## Web Application Usage Guide

The web application provides an intuitive interface for conducting research. The following diagram illustrates the user flow in the web application:

### Web Application User Flow

```mermaid
flowchart LR
    A["Access webapp.py"] --> B["Web Interface Loads"]
    B --> C["Enter Research Question"]
    C --> D["Configure Output Options"]
    D --> E["Start Research Process"]
    
    subgraph "Background Process"
        E --> F["Research Planning"]
        F --> G["Information Gathering"]
        G --> H["Information Evaluation"]
        H --> I["Report Generation"]
    end
    
    I --> J["View Results in Browser"]
    J --> K["Download Outputs"]
    
    subgraph "Output Options"
        K --> L["PDF Download"]
        K --> M["HTML Export"]
        K --> N["Podcast Audio"]
    end
```

Sources: [README.md:96-98]()

## Troubleshooting Common Issues

| Issue | Solution |
|-------|----------|
| Missing API keys | Ensure all required environment variables are set as described in [Configuration](#2.2) |
| PDF generation fails | Verify that pandoc and pdfLaTeX are properly installed |
| Search yields insufficient results | Try reformulating your research question to be more specific |
| Process takes too long | Consider breaking down complex research questions into smaller sub-questions |

## Advanced Usage: Combining with Other Tools

The Open Deep Research system can be integrated with other tools in your workflow. For example:

1. Using version control to track changes in research over time
2. Scheduling regular research updates with cron jobs
3. Integrating outputs with document management systems

By understanding these usage examples, you should be able to effectively leverage the Open Deep Research system for a wide range of research scenarios.

---

# Page: System Architecture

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

# Page: Core Components

# Core Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



## Purpose and Scope

This document provides a detailed explanation of the core components that make up the Together Open Deep Research system. It covers the main architectural elements, their functions, and how they interact to form a complete research workflow. For information about the research workflow process itself, see [Research Workflow](#3.2), and for details on output formats, see [Output Formats](#3.3).

## Core Components Overview

The Together Open Deep Research system is built around several key components that work together to enable AI-powered comprehensive research. These components form a modular architecture that allows for flexibility and extensibility.

```mermaid
graph TD
    subgraph "Core Components"
        TogetherOpenDeepResearch["together_open_deep_research.py<br>(Main Controller)"]
        Config["Configuration<br>(open_deep_researcher_config.yaml)"]
        WebApp["webapp.py<br>(Web Interface)"]
        
        subgraph "Research Engine Components"
            Planning["Planning Module"]
            Search["Search Module"]
            Evaluation["Information Evaluation"]
            Synthesis["Content Synthesis"]
        end
        
        subgraph "Output Generators"
            PDFGenerator["PDF Generator"]
            HTMLGenerator["HTML Generator"]
            PodcastGenerator["Podcast Generator"]
        end
    end
    
    subgraph "External Services"
        TogetherAPI["Together API"]
        TavilyAPI["Tavily API"]
        HuggingFaceAPI["HuggingFace API"]
    end
    
    Config --> TogetherOpenDeepResearch
    WebApp --> TogetherOpenDeepResearch
    
    TogetherOpenDeepResearch --> Planning
    TogetherOpenDeepResearch --> Search
    TogetherOpenDeepResearch --> Evaluation
    TogetherOpenDeepResearch --> Synthesis
    
    TogetherOpenDeepResearch --> PDFGenerator
    TogetherOpenDeepResearch --> HTMLGenerator
    TogetherOpenDeepResearch --> PodcastGenerator
    
    TogetherOpenDeepResearch --> TogetherAPI
    Search --> TavilyAPI
    TogetherOpenDeepResearch --> HuggingFaceAPI
```

Sources: [README.md:18-27]()

## Main Controller

The main controller is implemented in `together_open_deep_research.py` and serves as the central orchestrator of the entire research process. It coordinates all aspects of the research workflow, from initialization to output generation.

Key responsibilities:
- Loading and validating configuration
- Initializing the research workflow components
- Coordinating the research steps (planning, searching, evaluation, synthesis)
- Managing API interactions
- Generating and formatting research outputs

The main controller can be invoked directly via command line or through the web interface, with various output options available through command-line arguments.

```mermaid
flowchart TD
    subgraph "together_open_deep_research.py"
        Main["main()"]
        LoadConfig["Load Configuration"]
        InitComponents["Initialize Components"]
        ExecuteWorkflow["Execute Research Workflow"]
        GenerateOutput["Generate Output"]
    end
    
    Main --> LoadConfig
    LoadConfig --> InitComponents
    InitComponents --> ExecuteWorkflow
    ExecuteWorkflow --> GenerateOutput
    
    subgraph "CLI Arguments"
        ConfigArg["--config"]
        PDFArg["--write-pdf"]
        HTMLArg["--write-html"] 
        PodcastArg["--write-podcast"]
        TOCImageArg["--add-toc-image"]
    end
    
    ConfigArg --> LoadConfig
    PDFArg --> GenerateOutput
    HTMLArg --> GenerateOutput
    PodcastArg --> GenerateOutput
    TOCImageArg --> GenerateOutput
```

Sources: [README.md:84-107]()

## Configuration System

The configuration system uses YAML files to define parameters for the research workflow. The primary configuration file is `open_deep_researcher_config.yaml`, which contains settings for:

- LLM models and parameters
- API endpoints and authentication
- Research workflow settings
- Output formatting options

Configuration can be specified through the command-line interface using the `--config` parameter, with the default configuration file being `configs/open_deep_researcher_config.yaml`.

| Configuration Section | Purpose | Examples |
|----------------------|---------|----------|
| API Settings | API keys and endpoints | Together API, Tavily API |
| LLM Parameters | Model selection and parameters | Model name, temperature, max tokens |
| Research Settings | Parameters for research workflow | Research depth, citation requirements |
| Output Settings | Output format configurations | PDF options, HTML styling |

Sources: [README.md:75-80](), [README.md:106]()

## Web Interface

The web interface is implemented in `webapp.py` and provides a user-friendly alternative to the command-line interface. It offers a graphical interface for submitting research requests and viewing results.

```mermaid
flowchart LR
    subgraph "webapp.py"
        GradioInterface["Gradio Interface"]
        ResearchHandler["Research Handler"]
    end
    
    User["User"] --> GradioInterface
    GradioInterface --> ResearchHandler
    ResearchHandler --> MainController["together_open_deep_research.py"]
    MainController --> ResearchResult["Research Result"]
    ResearchResult --> GradioInterface
    GradioInterface --> User
```

Sources: [README.md:94-98]()

## Research Engine Components

The research engine consists of four main components that work together to conduct comprehensive research:

### Planning Module

The planning module creates a research strategy using multi-hop reasoning. It:
- Analyzes the research question
- Breaks down complex topics into manageable subtopics
- Determines the information needed
- Creates a structured plan for gathering information

### Search Module

The search module gathers information from the web using the Tavily API. It:
- Formulates effective search queries based on the research plan
- Retrieves relevant information from the web
- Processes and structures search results for evaluation

### Information Evaluation

The information evaluation component verifies and assesses the quality of information sources. It:
- Validates information accuracy
- Assesses source credibility
- Identifies gaps in the gathered information
- Determines when additional searches are needed

### Content Synthesis

The content synthesis component creates a cohesive research report. It:
- Integrates information from multiple sources
- Structures content in a logical manner
- Generates well-cited, comprehensive reports
- Applies proper formatting based on output requirements

```mermaid
sequenceDiagram
    participant Main as "Main Controller"
    participant Plan as "Planning Module"
    participant Search as "Search Module"
    participant Eval as "Information Evaluation"
    participant Synth as "Content Synthesis"
    participant Tavily as "Tavily API"
    participant Together as "Together API"
    
    Main->>Plan: Initialize research with query
    Plan->>Together: Generate research plan
    Together-->>Plan: Return structured plan
    Plan->>Main: Return research plan
    
    Main->>Search: Execute searches based on plan
    Search->>Tavily: Send search queries
    Tavily-->>Search: Return search results
    Search->>Main: Return structured search results
    
    Main->>Eval: Evaluate information quality
    Eval->>Together: Verify information quality
    Together-->>Eval: Return evaluation results
    Eval->>Main: Return verified information or request additional searches
    
    alt Information insufficient
        Main->>Search: Request additional information
        Search->>Tavily: Send refined queries
        Tavily-->>Search: Return additional results
        Search->>Main: Return additional information
        Main->>Eval: Re-evaluate with new information
        Eval->>Main: Return updated evaluation
    end
    
    Main->>Synth: Generate comprehensive report
    Synth->>Together: Generate structured content
    Together-->>Synth: Return synthesized report
    Synth->>Main: Return final research report
```

Sources: [README.md:20-27]()

## Output Generation

The system can generate research reports in multiple formats:

### PDF Generator
Converts the research report into a professionally formatted PDF document using Pandoc and pdfLaTeX.

### HTML Generator
Creates an HTML version of the report for web viewing.

### Podcast Generator
Transforms the textual report into audio format for listening.

Additional options include the ability to add a visual table of contents image to enhance navigation through the research report.

```mermaid
flowchart TD
    subgraph "Output Generation"
        Report["Research Report"]
        
        Report --> PDFGen["PDF Generator<br>(Pandoc + pdfLaTeX)"]
        Report --> HTMLGen["HTML Generator"]
        Report --> PodcastGen["Podcast Generator"]
        
        PDFGen --> PDFFile["PDF Document"]
        HTMLGen --> HTMLFile["HTML Document"]
        PodcastGen --> AudioFile["Audio File"]
    end
    
    PDFFile --> EndUser["End User"]
    HTMLFile --> EndUser
    AudioFile --> EndUser
```

Sources: [README.md:102-105]()

## External API Integration

The system integrates with several external APIs to provide its functionality:

### Together API
Used for accessing large language models that power the research planning, evaluation, and synthesis processes.

### Tavily API
Powers the search capabilities, enabling the system to gather information from the web.

### HuggingFace API
Provides access to additional models that may be used in the research process.

```mermaid
flowchart LR
    subgraph "External API Integration"
        TogetherAPI["Together API<br>(LLM Access)"]
        TavilyAPI["Tavily API<br>(Web Search)"]
        HuggingFaceAPI["HuggingFace API<br>(Additional Models)"]
    end
    
    subgraph "System Components"
        Planning --> TogetherAPI
        Evaluation --> TogetherAPI
        Synthesis --> TogetherAPI
        Search --> TavilyAPI
        Main["Main Controller"] --> HuggingFaceAPI
    end
```

Sources: [README.md:75-80]()

## Code-to-Component Mapping

The following diagram maps the core conceptual components to their implementation in the codebase:

```mermaid
graph TD
    subgraph "Code Files"
        MainScript["together_open_deep_research.py"]
        WebAppFile["webapp.py"]
        ConfigFile["open_deep_researcher_config.yaml"]
    end
    
    subgraph "Conceptual Components"
        MainController["Main Controller"]
        WebInterface["Web Interface"]
        ConfigSystem["Configuration System"]
        
        PlanningModule["Planning Module"]
        SearchModule["Search Module"]
        EvaluationModule["Information Evaluation"]
        SynthesisModule["Content Synthesis"]
        
        PDFGen["PDF Generator"]
        HTMLGen["HTML Generator"]
        PodcastGen["Podcast Generator"]
    end
    
    MainScript --> MainController
    MainScript --> PlanningModule
    MainScript --> SearchModule
    MainScript --> EvaluationModule
    MainScript --> SynthesisModule
    MainScript --> PDFGen
    MainScript --> HTMLGen
    MainScript --> PodcastGen
    
    WebAppFile --> WebInterface
    ConfigFile --> ConfigSystem
```

Sources: [README.md:84-107]()

## Prerequisites and Dependencies

The core components rely on several external tools and libraries to function properly:

| Dependency | Purpose | Installation |
|------------|---------|-------------|
| Python 3.12+ | Runtime environment | System package manager |
| Pandoc | Document conversion | `brew install pandoc` (macOS)<br>`sudo apt-get install pandoc` (Ubuntu/Debian) |
| pdfLaTeX | PDF generation | `brew install basictex` (macOS)<br>`sudo apt-get install texlive-xetex` (Ubuntu/Debian) |
| Together API | LLM access | Requires API key |
| Tavily API | Web search | Requires API key |
| HuggingFace API | Model access | Requires token |

Sources: [README.md:31-54](), [README.md:75-80]()

## Component Interaction Flow

The following diagram illustrates how the core components interact during a typical research workflow:

```mermaid
sequenceDiagram
    participant User
    participant Interface as "User Interface (CLI/Web)"
    participant Main as "Main Controller"
    participant Config as "Configuration System"
    participant Research as "Research Engine"
    participant External as "External APIs"
    participant Output as "Output Generators"
    
    User->>Interface: Submit research request
    Interface->>Main: Initialize research
    Main->>Config: Load configuration
    Config-->>Main: Return configuration
    
    Main->>Research: Start research workflow
    Research->>External: Make API calls
    External-->>Research: Return results
    Research-->>Main: Return research report
    
    Main->>Output: Generate output formats
    Output-->>Main: Return formatted outputs
    Main-->>Interface: Return research results
    Interface-->>User: Present research results
```

Sources: [README.md:84-107]()

---

# Page: Research Workflow

# Research Workflow

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



This document details the research workflow implemented in Together Open Deep Research, explaining the multi-stage process that mimics human research methodology. It covers planning, searching, evaluating information, and synthesizing content. For information about the system's core components, see [Core Components](#3.1), and for details on output generation, see [Output Formats](#3.3).

## Introduction

The research workflow is the central engine of the Open Deep Research system, providing a structured methodology for investigating complex topics through a multi-hop reasoning approach. As described in the repository overview:

> Together Open Deep Research is an agentic LLM workflow that delivers in-depth research on complex topics requiring multi-hop reasoning. It enhances traditional web search by producing comprehensive, well-cited content that mimics the human research process - planning, searching, evaluating information, and iterating until completion.

This workflow transforms a simple research query into a comprehensive, well-cited report through a series of interconnected stages.

Sources: [README.md:18-20]()

## Workflow Stages Overview

The research workflow consists of four primary stages that operate sequentially but with iterative feedback loops:

### Workflow Process Diagram

```mermaid
flowchart TD
    Start["Research Request"] --> Planning["Planning Phase"]
    Planning --> Search["Search Phase"]
    Search --> Evaluation["Evaluation Phase"]
    Evaluation -->|"Information insufficient"| Search
    Evaluation -->|"Information sufficient"| Synthesis["Synthesis Phase"]
    Synthesis --> Output["Research Output"]
    
    subgraph "Self-reflection loops"
        Planning -->|"Refine plan"| Planning
        Evaluation -->|"Assess quality"| Evaluation
        Synthesis -->|"Improve organization"| Synthesis
    end
```

Sources: [README.md:20-26]()

### Key Stages and Responsibilities

| Stage | Purpose | Key Functions | Outputs |
|-------|---------|--------------|---------|
| **Planning** | Develop research strategy | Topic analysis, sub-question generation | Research plan with questions |
| **Search** | Gather information | Web search execution via Tavily API | Raw information corpus |
| **Evaluation** | Verify information quality | Source validation, information assessment | Verified information set |
| **Synthesis** | Create cohesive content | Content organization, citation integration | Structured research report |

Sources: [README.md:24-26]()

## Workflow Implementation Architecture

The research workflow is implemented primarily in the main script file and configured through YAML configuration files.

### System Architecture Diagram

```mermaid
graph TD
    subgraph "Research Workflow Implementation"
        ConfigFile["open_deep_researcher_config.yaml"] --> MainScript["together_open_deep_research.py"]
        MainScript --> PlanningModule["Planning Module"]
        MainScript --> SearchModule["Search Module"]
        MainScript --> EvaluationModule["Evaluation Module"]
        MainScript --> SynthesisModule["Synthesis Module"]
    end
    
    subgraph "External Services"
        TogetherAPI["Together API"]
        TavilyAPI["Tavily API"]
    end
    
    PlanningModule --> TogetherAPI
    SearchModule --> TavilyAPI
    EvaluationModule --> TogetherAPI
    SynthesisModule --> TogetherAPI
    
    subgraph "Output Generation"
        SynthesisModule --> ReportGen["Report Generator"]
        ReportGen --> OutputPDF["PDF Output"]
        ReportGen --> OutputHTML["HTML Output"]
        ReportGen --> OutputPodcast["Podcast Output"]
    end
```

Sources: [README.md:82-92]()

## Planning Phase

The planning phase is the first step in the research workflow. During this phase, the system:

1. Analyzes the research topic to understand its scope and complexity
2. Develops a structured research plan using multi-hop reasoning
3. Identifies key subtopics and questions that need to be addressed
4. Determines the initial search queries to gather relevant information

This phase leverages the LLM's reasoning capabilities to break down complex topics into manageable components, similar to how a human researcher would approach a new subject.

### Planning Process

```mermaid
sequenceDiagram
    participant User
    participant MainScript as "together_open_deep_research.py"
    participant PlanningModule as "Planning Module"
    participant TogetherAPI as "Together API (LLM)"
    
    User->>MainScript: Submit research topic
    MainScript->>PlanningModule: Initialize planning
    PlanningModule->>TogetherAPI: Request topic analysis
    TogetherAPI-->>PlanningModule: Return initial analysis
    
    loop Self-reflection
        PlanningModule->>TogetherAPI: Evaluate plan quality
        TogetherAPI-->>PlanningModule: Suggest improvements
        PlanningModule->>PlanningModule: Refine plan
    end
    
    PlanningModule-->>MainScript: Return finalized research plan
```

Sources: [README.md:20-25]()

## Search Phase

The search phase gathers information from the web based on the research plan developed in the planning phase. During this stage, the system:

1. Formulates specific search queries based on the research plan
2. Executes these queries using the Tavily API
3. Processes and stores the search results for evaluation
4. Adapts search strategies based on the quality of results

### Search Integration

```mermaid
sequenceDiagram
    participant MainScript as "together_open_deep_research.py"
    participant SearchModule as "Search Module"
    participant TavilyAPI as "Tavily API"
    
    MainScript->>SearchModule: Provide research questions
    
    loop For each research question
        SearchModule->>SearchModule: Formulate search query
        SearchModule->>TavilyAPI: Execute search query
        TavilyAPI-->>SearchModule: Return search results
        SearchModule->>SearchModule: Process results
    end
    
    SearchModule-->>MainScript: Return collected information
```

Sources: [README.md:78-79](), [README.md:102-107]()

## Evaluation Phase

The evaluation phase assesses the quality, relevance, and accuracy of the information gathered during the search phase. This phase:

1. Verifies the credibility of sources
2. Cross-references information across multiple sources
3. Identifies gaps in the gathered information
4. Determines whether additional search iterations are needed

Source verification is a critical aspect of this phase, ensuring that the final research output is well-cited and reliable.

### Information Evaluation Process

```mermaid
flowchart TD
    Start["Receive search results"] --> SourceCheck["Verify source credibility"]
    SourceCheck --> InfoAssess["Assess information quality"]
    InfoAssess --> GapAnalysis["Identify information gaps"]
    
    GapAnalysis -->|"Gaps found"| FormulateQuery["Formulate new search queries"]
    FormulateQuery --> SearchAgain["Return to Search Phase"]
    
    GapAnalysis -->|"No significant gaps"| Validate["Validate information consistency"]
    Validate --> ForwardInfo["Forward verified information to Synthesis"]
```

Sources: [README.md:24-26]()

## Synthesis Phase

The synthesis phase organizes and integrates the verified information into a cohesive research report. This phase:

1. Structures the information according to the research plan
2. Develops a logical flow of ideas and arguments
3. Ensures proper citation of all sources
4. Generates the final research output in the specified format(s)

### Content Synthesis Process

```mermaid
sequenceDiagram
    participant MainScript as "together_open_deep_research.py"
    participant SynthModule as "Synthesis Module"
    participant TogetherAPI as "Together API (LLM)"
    participant ReportGen as "Report Generator"
    
    MainScript->>SynthModule: Provide verified information
    
    SynthModule->>SynthModule: Organize information structure
    SynthModule->>TogetherAPI: Request content generation
    TogetherAPI-->>SynthModule: Return draft content
    
    loop Self-reflection
        SynthModule->>TogetherAPI: Evaluate content quality
        TogetherAPI-->>SynthModule: Suggest improvements
        SynthModule->>SynthModule: Refine content
    end
    
    SynthModule->>ReportGen: Forward final content
    ReportGen->>ReportGen: Format according to specifications
    ReportGen-->>MainScript: Return formatted report
```

Sources: [README.md:24-26](), [README.md:102-106]()

## Self-reflection and Iteration Mechanisms

A distinguishing feature of the research workflow is its ability to perform self-reflection at each phase and iterate as needed to improve output quality. This capability is implemented through:

1. Quality assessment mechanisms at each phase
2. Decision points for additional iterations
3. Feedback loops between phases

### Multi-stage Process Flow

```mermaid
flowchart TD
    subgraph "Research Workflow"
        direction LR
        Planning["Planning"]
        Search["Search"]
        Evaluation["Evaluation"]
        Synthesis["Synthesis"]
        
        Planning --> Search
        Search --> Evaluation
        Evaluation -->|"If needed"| Search
        Evaluation --> Synthesis
    end
    
    subgraph "Self-reflection Loops"
        direction TB
        PlanReflect["Plan Reflection"]
        SearchReflect["Search Reflection"]
        EvalReflect["Evaluation Reflection"]
        SynthReflect["Synthesis Reflection"]
        
        Planning <--> PlanReflect
        Search <--> SearchReflect
        Evaluation <--> EvalReflect
        Synthesis <--> SynthReflect
    end
```

Sources: [README.md:20-26]()

## End-to-End Research Process

The complete research workflow integrates all phases into a cohesive process that transforms a research question into a comprehensive report:

### Complete Workflow Sequence

```mermaid
sequenceDiagram
    participant User
    participant Main as "together_open_deep_research.py"
    participant Planning as "Planning Module"
    participant Search as "Search Module"
    participant Evaluation as "Evaluation Module"
    participant Synthesis as "Synthesis Module"
    participant LLM as "Together API"
    participant WebSearch as "Tavily API"
    participant OutputGen as "Report Generator"
    
    User->>Main: Submit research request
    Main->>Planning: Initialize research
    Planning->>LLM: Request research plan
    LLM-->>Planning: Return initial plan
    
    loop Planning reflection
        Planning->>LLM: Evaluate plan quality
        LLM-->>Planning: Suggest improvements
        Planning->>Planning: Refine plan
    end
    
    Planning->>Search: Provide search directives
    
    loop Information gathering
        Search->>WebSearch: Execute search queries
        WebSearch-->>Search: Return search results
        Search->>Evaluation: Submit results for evaluation
        
        Evaluation->>LLM: Verify information quality
        LLM-->>Evaluation: Return verification results
        
        alt Information insufficient
            Evaluation->>Search: Request additional searches
        else Information sufficient
            Evaluation->>Synthesis: Forward verified information
        end
    end
    
    loop Content organization
        Synthesis->>LLM: Generate organized content
        LLM-->>Synthesis: Return draft content
        Synthesis->>Synthesis: Assess quality
    end
    
    Synthesis->>OutputGen: Provide final content
    OutputGen->>OutputGen: Format according to specifications
    OutputGen->>Main: Return formatted output
    Main->>User: Deliver research report
```

Sources: [README.md:20-26](), [README.md:82-106]()

## Integration with System Components

The research workflow integrates with several other components of the Open Deep Research system:

### Component Integration Table

| Component | Integration Point | Purpose |
|-----------|-------------------|---------|
| **Configuration System** | `open_deep_researcher_config.yaml` | Configures workflow parameters and API settings |
| **Together API** | All workflow phases | Provides LLM capabilities for reasoning and content generation |
| **Tavily API** | Search phase | Executes web searches to gather information |
| **Command-line Interface** | Main script | Provides user access to the workflow |
| **Web Application** | `webapp.py` | Offers browser-based interface to the workflow |
| **Output Generator** | Synthesis phase output | Transforms research content into various formats |

Sources: [README.md:82-92](), [README.md:94-106]()

## Configuration Options

The research workflow can be customized through the configuration file:

### Key Configuration Parameters

| Parameter | Description | Default | Location |
|-----------|-------------|---------|----------|
| LLM Model | Model used for reasoning and generation | (varies) | Configuration YAML |
| Search Parameters | Settings for Tavily search API | (varies) | Configuration YAML |
| Output Formats | Enabled output formats (PDF, HTML, podcast) | None | Command-line options |
| Self-reflection Depth | Number of reflection iterations | (varies) | Configuration YAML |

Sources: [README.md:90-92](), [README.md:102-106]()

## Summary

The Research Workflow is the core process that powers the Together Open Deep Research system. By implementing a multi-stage approach with self-reflection capabilities, it mimics human research methodology to produce comprehensive, well-cited content on complex topics. The workflow integrates planning, searching, evaluation, and synthesis phases with iterative refinement loops to ensure quality outputs.

For detailed information on how the research is formatted and presented, see [Output Formats](#3.3).

Sources: [README.md:18-26]()

---

# Page: Output Formats

# Output Formats

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



## Purpose

This document describes the output format capabilities of the Open Deep Research system, detailing the PDF, HTML, and podcast output mechanisms, as well as the optional visual table of contents feature. These formats provide multiple ways to consume research reports generated by the system.

For information about the research workflow that produces the content for these outputs, see [Research Workflow](#3.2).

## Supported Output Formats

The Open Deep Research system supports several output formats, each activated by a specific command-line flag:

| Format | Command-line Flag | Description | Required Dependencies |
|--------|-------------------|-------------|----------------------|
| PDF | `--write-pdf` | Formal research document with structured layout | Pandoc, pdfLaTeX |
| HTML | `--write-html` | Web-compatible version of the research report | Pandoc |
| Podcast | `--write-podcast` | Audio narration of the research content | Text-to-speech system |
| Visual TOC | `--add-toc-image` | Graphical representation of report structure | Image generation library |

Sources: [README.md:102-105]()

## Output Generation Architecture

The following diagram illustrates how research content is transformed into various output formats:

```mermaid
graph TD
    ResearchContent["research_content"] --> OutputManager["OutputManager"]
    CLIOptions["command_line_options"] --> OutputManager
    
    OutputManager --> PDFGenerator["PDFGenerator"]
    OutputManager --> HTMLGenerator["HTMLGenerator"]
    OutputManager --> PodcastGenerator["PodcastGenerator"]
    OutputManager --> TOCGenerator["TOCImageGenerator"]
    
    PDFGenerator --> PandocPDF["pandoc_converter"]
    PandocPDF --> LaTeXDoc["latex_document"]
    LaTeXDoc --> PDFLaTeXProc["pdflatex_processor"]
    PDFLaTeXProc --> PDFOutput["research_report.pdf"]
    
    HTMLGenerator --> PandocHTML["pandoc_converter"]
    PandocHTML --> HTMLOutput["research_report.html"]
    
    PodcastGenerator --> TextPrep["text_preprocessor"]
    TextPrep --> TTSEngine["tts_engine"]
    TTSEngine --> AudioEncoder["audio_encoder"]
    AudioEncoder --> PodcastOutput["research_podcast.mp3"]
    
    TOCGenerator --> StructureParser["structure_parser"]
    StructureParser --> ImageRenderer["image_renderer"]
    ImageRenderer --> TOCOutput["toc_image.png"]
```

Sources: [README.md:102-106]()

## Output Format Generation Process Flow

The process flow for generating different output formats:

```mermaid
sequenceDiagram
    participant MainScript as "together_open_deep_research.py"
    participant ArgParser as "ArgumentParser"
    participant ResearchEngine as "ResearchEngine"
    participant OutputFormatter as "OutputFormatter"
    participant ExternalTools as "ExternalTools"
    
    MainScript->>ArgParser: "parse_args()"
    ArgParser-->>MainScript: "args (containing output flags)"
    
    MainScript->>ResearchEngine: "execute_research(topic)"
    ResearchEngine-->>MainScript: "research_content"
    
    alt args.write_pdf == True
        MainScript->>OutputFormatter: "format_for_pdf(research_content)"
        OutputFormatter->>ExternalTools: "invoke_pandoc_and_pdflatex()"
        ExternalTools-->>OutputFormatter: "pdf_file_path"
        OutputFormatter-->>MainScript: "pdf_output_path"
    end
    
    alt args.write_html == True
        MainScript->>OutputFormatter: "format_for_html(research_content)"
        OutputFormatter->>ExternalTools: "invoke_pandoc_html()"
        ExternalTools-->>OutputFormatter: "html_document"
        OutputFormatter-->>MainScript: "html_output_path"
    end
    
    alt args.write_podcast == True
        MainScript->>OutputFormatter: "format_for_podcast(research_content)"
        OutputFormatter->>ExternalTools: "invoke_tts_engine()"
        ExternalTools-->>OutputFormatter: "audio_file_path"
        OutputFormatter-->>MainScript: "podcast_output_path"
    end
    
    alt args.add_toc_image == True
        MainScript->>OutputFormatter: "generate_toc_image(research_content)"
        OutputFormatter->>ExternalTools: "render_toc_image()"
        ExternalTools-->>OutputFormatter: "image_file_path"
        OutputFormatter-->>MainScript: "toc_image_path"
    end
```

Sources: [README.md:91-92](), [README.md:102-105]()

## PDF Generation

The PDF generation process uses Pandoc to convert research content to LaTeX format, then uses pdfLaTeX to create the final document:

```mermaid
graph TD
    ResearchContent["research_content"] --> MarkdownFormatter["markdown_formatter"]
    MarkdownFormatter --> FormattedMD["formatted_markdown"]
    FormattedMD --> PandocProcess["pandoc_process"]
    PandocProcess --> LaTeXDocument["research_report.tex"]
    LaTeXDocument --> PDFLaTeXProcess["pdflatex_process"]
    PDFLaTeXProcess --> PDFOutput["research_report.pdf"]
```

### PDF Dependencies

The system requires these external tools for PDF generation:

| Tool | Purpose | Installation Instructions |
|------|---------|---------------------------|
| Pandoc | Document format conversion | macOS: `brew install pandoc`<br>Ubuntu: `sudo apt-get install pandoc`<br>Windows: Download installer |
| pdfLaTeX | PDF generation from LaTeX | macOS: `brew install basictex`<br>Ubuntu: `sudo apt-get install texlive-xetex`<br>Windows: Download MiKTeX |

Sources: [README.md:43-52]()

## HTML Generation

The HTML generation process converts research content to a web-friendly format:

```mermaid
graph TD
    ResearchContent["research_content"] --> MarkdownFormatter["markdown_formatter"]
    MarkdownFormatter --> FormattedMD["formatted_markdown"]
    FormattedMD --> PandocHTMLProcess["pandoc_html_process"]
    PandocHTMLProcess --> HTMLDocument["research_report.html"]
```

The HTML output contains the complete research report including citations and references, optimized for browser viewing.

Sources: [README.md:104]()

## Podcast Generation

The podcast generation feature transforms written research into audio format:

```mermaid
graph TD
    ResearchContent["research_content"] --> TextPreprocessor["text_preprocessor"]
    TextPreprocessor --> FormattedText["speech_optimized_text"]
    FormattedText --> TTSEngine["text_to_speech_engine"]
    TTSEngine --> RawAudio["raw_audio_data"]
    RawAudio --> AudioEncoder["audio_encoder"]
    AudioEncoder --> PodcastFile["research_podcast.mp3"]
```

This feature provides an accessible alternative for consuming research reports through listening rather than reading.

Sources: [README.md:105]()

## Visual Table of Contents Generation

When the `--add-toc-image` flag is specified, the system generates a graphical representation of the report structure:

```mermaid
graph TD
    ResearchContent["research_content"] --> StructureExtractor["document_structure_extractor"]
    StructureExtractor --> TOCData["toc_structure_data"]
    TOCData --> ImageRenderer["image_renderer"]
    ImageRenderer --> TOCImage["toc_image.png"]
```

The visual TOC provides an at-a-glance overview of the report's organization and content structure.

Sources: [README.md:106]()

## Command-Line Usage

To generate research reports in different formats, use the following command-line options:

```bash
python src/together_open_deep_research.py --config configs/open_deep_researcher_config.yaml [OUTPUT_OPTIONS]
```

Where `[OUTPUT_OPTIONS]` can include any combination of:
- `--write-pdf`: Generate a PDF document
- `--write-html`: Create an HTML version
- `--write-podcast`: Create a podcast audio file
- `--add-toc-image`: Add a visual table of contents

Multiple formats can be generated in a single run by combining these options.

Sources: [README.md:91-106]()

## Integration with Main Research System

The following diagram shows how output generation integrates with the overall research system:

```mermaid
graph TD
    MainScript["together_open_deep_research.py"] --> ConfigLoader["ConfigLoader"]
    MainScript --> ArgParser["ArgumentParser"]
    ArgParser --> OutputFlags["output_flags"]
    
    ConfigLoader --> ResearchEngine["ResearchEngine"]
    ResearchEngine --> Planner["ResearchPlanner"]
    Planner --> Searcher["SearchModule"]
    Searcher --> Evaluator["InfoEvaluator"]
    Evaluator --> Synthesizer["ContentSynthesizer"]
    
    Synthesizer --> ResearchOutput["research_output"]
    ResearchOutput --> OutputManager["OutputManager"]
    OutputFlags --> OutputManager
    
    OutputManager --> PDFGenerator["PDFGenerator"]
    OutputManager --> HTMLGenerator["HTMLGenerator"]
    OutputManager --> PodcastGenerator["PodcastGenerator"]
    OutputManager --> TOCGenerator["TOCImageGenerator"]
    
    PDFGenerator --> FileSystem["FileSystem"]
    HTMLGenerator --> FileSystem
    PodcastGenerator --> FileSystem
    TOCGenerator --> FileSystem
```

The output generation components are activated based on the command-line flags and process the research content produced by the main research workflow.

Sources: [README.md:91-106]()

---

# Page: Benchmark System

# Benchmark System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [benchmark/README.md](benchmark/README.md)

</details>



This documentation covers the benchmark system included in the Open Deep Research repository. The benchmark system is designed to evaluate and compare the performance of different Language Model (LLM) configurations and research agents across standardized datasets. For information about the core research system, see [System Architecture](#3).

## System Purpose

The benchmark system provides a structured framework to:

1. Evaluate various LLM configurations against research-oriented tasks
2. Compare performance of different agent implementations 
3. Generate standardized metrics for objective comparison
4. Support reproducible evaluations of research capabilities

## Benchmark System Architecture

The benchmark system consists of several core components that work together to execute tests and analyze results.

```mermaid
graph TD
    subgraph "benchmark_system"
        scoring["scoring.py<br>(Benchmark Runner)"]
        summary["summary.py<br>(Results Aggregator)"]
        
        subgraph "agent_configurations"
            base_llm_configs["benchmark_configs/base_llm_*.yaml<br>(LLM Model Configs)"]
            langchain_configs["benchmark_configs/langchain_*.yaml<br>(Research Agent Configs)"]
        end
        
        subgraph "baseline_implementations"
            baselines["baselines/*.py<br>(Reference Implementations)"]
        end
        
        datasets["Benchmark Datasets<br>(e.g., together-search-bench)"]
        
        base_llm_configs --> scoring
        langchain_configs --> scoring
        baselines --> scoring
        datasets --> scoring
        scoring --> results["Results Storage"]
        results --> summary
        summary --> metrics["Performance Metrics"]
    end
    
    subgraph "external_services"
        together_api["Together AI API<br>(LLM Access)"]
        tavily_api["Tavily Search API<br>(Information Retrieval)"]
    end
    
    scoring --> together_api
    scoring --> tavily_api
```

Sources: [benchmark/README.md:1-19]()

## Benchmark Workflow

The benchmark system follows a structured workflow from configuration to results analysis:

```mermaid
flowchart LR
    config["Load Agent Configuration<br>(YAML Config File)"] --> dataset["Load Benchmark Dataset<br>(e.g., together-search-bench)"]
    dataset --> parallel["Initialize Parallel Workers<br>(--max-workers)"]
    parallel --> process["Process Benchmark Examples<br>(scoring.py)"]
    process --> store["Store Individual Results"]
    store --> summarize["Aggregate Results<br>(summary.py)"]
    summarize --> metrics["Generate Performance Metrics"]
    
    subgraph "For Each Test Example"
        process --> call["Make API Calls<br>(LLM/Search)"]
        call --> evaluate["Evaluate Response Quality"]
        evaluate --> record["Record Metrics"]
    end
```

Sources: [benchmark/README.md:3-11]()

## Configuration Options

The benchmark system is highly configurable through command-line parameters and configuration files.

### Command-Line Options

| Option | Description | Example |
|--------|-------------|---------|
| `--datasets` | Benchmark dataset to use | `together-search-bench` |
| `--limit` | Number of examples to process | `100` |
| `--agent-config` | Path to LLM configuration file | `../configs/base_llm_config.yaml` |
| `--max-workers` | Number of parallel workers | `10` |

Sources: [benchmark/README.md:14-18]()

### Agent Configurations

The system supports different types of agent configurations:

1. **Base LLM Configurations** - Simple prompting of language models without complex agents
2. **LangChain Deep Researcher Configurations** - Research-oriented agents using the LangChain framework

```mermaid
classDiagram
    class BenchmarkConfig {
        model_name: String
        model_provider: String
        temperature: Float
        max_tokens: Integer
        agent_type: String
        prompt_template: String
    }
    
    class BaseLLMConfig {
        simple_prompt: Bool
        system_message: String
    }
    
    class LangchainConfig {
        use_planner: Bool
        use_search: Bool
        research_depth: Integer
        custom_instructions: String
    }
    
    BenchmarkConfig <|-- BaseLLMConfig
    BenchmarkConfig <|-- LangchainConfig
```

Sources: [benchmark/README.md:20]()

## Running Benchmarks

The benchmarking process involves two main steps: running the benchmark tests and summarizing the results.

### Execution Process

1. Set the Python path to include the source directory:
   ```bash
   export PYTHONPATH=$PYTHONPATH:$(pwd)/../src
   ```

2. Run the benchmark with desired configuration:
   ```bash
   python scoring.py --datasets together-search-bench --agent-config ../configs/base_llm_config.yaml --max-workers 10
   ```

3. Generate a summary of the results:
   ```bash
   python summary.py
   ```

Sources: [benchmark/README.md:3-11]()

### Special Considerations

When running benchmarks with LangChain's Open-Deep-Research, the system replaces standard instructions with research-oriented instructions to ensure appropriate behavior:

Original instructions containing phrases like "Rules: The answer is usually very short" are replaced with "You must perform in-depth research to answer the question".

This modification is necessary because the default instructions would otherwise cause the research planner to avoid generating detailed research reports.

Sources: [benchmark/README.md:20]()

## Results and Metrics

The benchmark system generates standardized metrics that allow for objective comparison between different configurations:

```mermaid
graph TD
    subgraph "benchmark_results"
        raw["Raw Response Data"]
        metrics["Performance Metrics"]
        comparisons["Cross-Configuration Comparisons"]
    end
    
    subgraph "metrics_categories"
        accuracy["Response Accuracy"]
        completeness["Information Completeness"]
        relevance["Information Relevance"]
        efficiency["Processing Efficiency"]
    end
    
    raw --> metrics
    metrics --> comparisons
    
    metrics --> accuracy
    metrics --> completeness
    metrics --> relevance
    metrics --> efficiency
```

Sources: [benchmark/README.md:10-11]()

## Integration with Core System

The benchmark system complements the core Open Deep Research system by providing quantitative evaluation capabilities:

```mermaid
graph TD
    subgraph "open_deep_research_ecosystem"
        core["Core Research System<br>(Research Pipeline)"]
        benchmark["Benchmark System<br>(Evaluation Framework)"]
        configs["Configuration Files<br>(YAML)"]
    end
    
    configs --> core
    configs --> benchmark
    
    subgraph "shared_components"
        llm_access["LLM API Integration"]
        search_access["Search API Integration"]
    end
    
    core --> llm_access
    core --> search_access
    benchmark --> llm_access
    benchmark --> search_access
    
    benchmark --> insights["Performance Insights"]
    insights --> core
```

Sources: [benchmark/README.md:1-20]()

## Summary

The benchmark system provides a comprehensive framework for evaluating LLM and agent performance on research tasks. Through standardized datasets, configurable agents, and structured evaluation metrics, it enables objective comparison between different approaches to deep research capabilities.

The system's modular design allows for testing various configurations while maintaining consistency in evaluation methodology, making it a valuable tool for ongoing development and optimization of research agents.

---

# Page: Benchmark Architecture

# Benchmark Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [benchmark/README.md](benchmark/README.md)

</details>



## Purpose and Scope

This document describes the architecture of the benchmarking system within the Open Deep Research repository. The benchmark system provides a standardized framework for evaluating and comparing the performance of different LLM-based research agents. 

For information about specific agent configurations used in benchmarking, see [Agent Configurations](#4.2). For details on baseline implementations, see [Baseline Implementations](#4.3).

## System Overview

The benchmark system consists of several interconnected components that work together to execute evaluation scenarios, collect performance metrics, and generate summary reports.

**Benchmark Architecture Diagram**

```mermaid
graph TD
    subgraph "Benchmark System"
        scoring["scoring.py<br>(Benchmark Runner)"]
        summary["summary.py<br>(Results Aggregator)"]
        
        configs["Agent Configurations<br>(/configs/*.yaml)"]
        datasets["Benchmark Datasets<br>(e.g., together-search-bench)"]
        results["Results Storage"]
        
        scoring --> |"Writes results"| results
        configs --> scoring
        datasets --> scoring
        results --> summary
    end
    
    subgraph "External Services"
        TogetherAPI["Together AI API<br>(LLM Access)"]
        TavilyAPI["Tavily Search API<br>(Information Retrieval)"]
    end
    
    scoring --> TogetherAPI
    scoring --> TavilyAPI
```

Sources: [benchmark/README.md:1-19]()

## Benchmark Workflow

The benchmark system follows a structured workflow from configuration to results analysis.

**Benchmark Execution Flow**

```mermaid
flowchart LR
    Config["Agent Configuration<br>(YAML files)"] --> |"Loaded by"| Runner["Benchmark Runner<br>(scoring.py)"]
    Dataset["Benchmark Dataset<br>(together-search-bench)"] --> |"Processed by"| Runner
    Runner --> |"Parallel execution<br>(--max-workers)"| Workers["Worker Processes"]
    Workers --> |"Execute benchmarks"| Results["Results Data"]
    Results --> |"Analyzed by"| Summary["Results Summarizer<br>(summary.py)"]
    Summary --> Report["Benchmark Report"]
```

Sources: [benchmark/README.md:3-12]()

## Component Details

### Benchmark Runner (scoring.py)

The benchmark runner is the central component of the benchmarking system. It:

1. Loads the specified agent configuration
2. Processes benchmark datasets
3. Distributes benchmark tasks to worker processes
4. Collects and stores results

The runner accepts several command-line parameters:

| Parameter | Description | Example |
|-----------|-------------|---------|
| --datasets | Benchmark dataset to use | together-search-bench |
| --limit | Number of examples to process | 100 |
| --agent-config | Path to LLM configuration file | ../configs/base_llm_config.yaml |
| --max-workers | Number of parallel workers | 10 |

Sources: [benchmark/README.md:8-8](), [benchmark/README.md:14-18]()

### Results Summarizer (summary.py)

The results summarizer aggregates and analyzes the output from benchmark runs to produce comprehensive performance reports.

```mermaid
flowchart LR
    ResultsFiles["Benchmark Results Files"] --> |"Input to"| summarizer["summary.py"]
    summarizer --> MetricsCalc["Metrics Calculation"]
    summarizer --> Comparison["Agent Comparison"]
    MetricsCalc --> |"Generates"| Report["Summary Report"]
    Comparison --> |"Included in"| Report
```

Sources: [benchmark/README.md:10-11]()

### Agent Configurations

Agent configurations define the parameters, models, and behaviors for the LLM agents being benchmarked. These configurations are specified in YAML files.

**Agent Configuration Flow**

```mermaid
flowchart TD
    ConfigFile["Configuration File<br>(YAML)"] --> |"Parsed by"| Runner["scoring.py"]
    
    subgraph "Configuration Components"
        ModelParams["Model Parameters"]
        SearchParams["Search Parameters"]
        OutputParams["Output Parameters"]
    end
    
    ConfigFile --> ModelParams
    ConfigFile --> SearchParams
    ConfigFile --> OutputParams
```

Sources: [benchmark/README.md:8-8](), [benchmark/README.md:17-17]()

### Benchmark Datasets

The benchmark system supports various evaluation datasets, with "together-search-bench" being explicitly mentioned in the documentation.

Sources: [benchmark/README.md:8-8](), [benchmark/README.md:15-15]()

## Benchmark Execution Process

The benchmarking process involves several steps:

1. **Setup**: Set the Python path to include the source directory
2. **Execution**: Run the scoring.py script with appropriate parameters
3. **Result Analysis**: Generate a summary report using summary.py

```mermaid
sequenceDiagram
    participant User
    participant Runner as scoring.py
    participant Workers as Worker Processes
    participant API as External APIs
    participant Summarizer as summary.py
    
    User->>Runner: Execute with parameters
    Runner->>Runner: Load configuration
    Runner->>Runner: Load benchmark dataset
    Runner->>Workers: Create parallel workers
    
    loop For each benchmark task
        Workers->>API: Make API calls (Together AI, Tavily)
        API-->>Workers: Return results
        Workers->>Workers: Evaluate response
        Workers->>Runner: Report results
    end
    
    Runner->>Runner: Store results
    User->>Summarizer: Execute summary.py
    Summarizer->>Summarizer: Load result data
    Summarizer->>Summarizer: Calculate metrics
    Summarizer->>User: Return summary report
```

**Example execution commands:**

```bash
# Set Python path
export PYTHONPATH=$PYTHONPATH:$(pwd)/../src

# Run benchmarks
python scoring.py --datasets together-search-bench --agent-config ../configs/base_llm_config.yaml --max-workers 10

# Summarize results
python summary.py
```

Sources: [benchmark/README.md:3-12]()

## Integration with External Services

The benchmark system integrates with external services to perform its evaluation tasks:

**External Service Integration**

```mermaid
graph TD
    subgraph "Benchmark System"
        scoring["scoring.py"]
    end
    
    subgraph "External Services"
        TogetherAPI["Together AI API"]
        TavilyAPI["Tavily Search API"]
    end
    
    scoring -->|"LLM inference requests"| TogetherAPI
    scoring -->|"Search queries"| TavilyAPI
    
    TogetherAPI -->|"Model responses"| scoring
    TavilyAPI -->|"Search results"| scoring
```

Sources: [benchmark/README.md:20-20]()

## Special Considerations

For LangChain's Open-Deep-Research benchmarks, the system replaces the default instructions with "You must perform in-depth research to answer the question" instead of the shorter instruction format used in other contexts. This modification ensures proper generation of research reports.

Sources: [benchmark/README.md:20-20]()

---

# Page: Agent Configurations

# Agent Configurations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [benchmark/benchmark_configs/base_llm_config_ds_v3.yaml](benchmark/benchmark_configs/base_llm_config_ds_v3.yaml)
- [benchmark/benchmark_configs/base_llm_config_llama4_m.yaml](benchmark/benchmark_configs/base_llm_config_llama4_m.yaml)
- [benchmark/benchmark_configs/base_llm_config_qwen2p5.yaml](benchmark/benchmark_configs/base_llm_config_qwen2p5.yaml)
- [benchmark/benchmark_configs/langchain_deep_researcher_ds_v3.yaml](benchmark/benchmark_configs/langchain_deep_researcher_ds_v3.yaml)
- [benchmark/benchmark_configs/langchain_deep_researcher_llama4_m.yaml](benchmark/benchmark_configs/langchain_deep_researcher_llama4_m.yaml)

</details>



## Purpose and Scope

This document describes the agent configurations used in the Open Deep Research benchmark system. These configurations define the different agents that can be evaluated using the benchmark framework. The document covers the types of agent configurations, their structure, and how they are used in the benchmark process.

For information about the overall benchmark architecture, see [Benchmark Architecture](#4.1). For details on baseline implementations, see [Baseline Implementations](#4.3).

## Agent Configuration Types

The benchmark system supports several types of agent configurations, each with distinct capabilities and parameters. These configurations are defined in YAML files stored in the `benchmark/benchmark_configs/` directory.

### Overview of Agent Types

```mermaid
graph TD
    AgentConfig["Agent Configuration"]
    BaseLLM["Base LLM Agent"]
    LangchainDR["Langchain Deep Researcher Agent"]
    
    AgentConfig --> BaseLLM
    AgentConfig --> LangchainDR
    
    BaseLLM --> ModelBaseLLM["Model Parameter<br>- LLM to use for all tasks"]
    
    LangchainDR --> SearchAPI["Search API<br>- Search engine to use"]
    LangchainDR --> PlannerConfig["Planner Configuration<br>- Provider & Model"]
    LangchainDR --> WriterConfig["Writer Configuration<br>- Provider & Model"]
    LangchainDR --> SearchDepth["Max Search Depth<br>- Recursive search limit"]
```

Sources: [benchmark/benchmark_configs/base_llm_config_ds_v3.yaml:1-3](), [benchmark/benchmark_configs/langchain_deep_researcher_ds_v3.yaml:1-8]()

## Configuration File Structure

Agent configurations follow a consistent YAML structure with the `agent` as the root key. Each configuration file defines an agent type and its associated parameters.

### Base LLM Configuration

The simplest agent type is the `base_llm` which directly uses a specific LLM model without additional components:

```yaml
agent:
  type: base_llm
  model: "together_ai/meta-llama/Llama-4-Maverick-17B-128E-Instruct-FP8"
```

Sources: [benchmark/benchmark_configs/base_llm_config_llama4_m.yaml:1-3]()

### Langchain Deep Researcher Configuration

The `langchain_deep_researcher` agent type defines a more complex research agent with separate planner and writer models, along with search capabilities:

```yaml
agent:
  type: langchain_deep_researcher
  search_api: "tavily"
  planner_provider: "together"
  planner_model: "deepseek-ai/DeepSeek-V3"
  writer_provider: "together"
  writer_model: "deepseek-ai/DeepSeek-V3"
  max_search_depth: 2
```

Sources: [benchmark/benchmark_configs/langchain_deep_researcher_ds_v3.yaml:1-8]()

## Configuration Parameters

### Common Parameters

| Parameter | Description |
|-----------|-------------|
| `type`    | Defines the agent type (e.g., `base_llm`, `langchain_deep_researcher`) |

### Base LLM Parameters

| Parameter | Description |
|-----------|-------------|
| `model`   | The LLM model to use, specified with provider and model name |

### Langchain Deep Researcher Parameters

| Parameter | Description |
|-----------|-------------|
| `search_api` | The search engine API to use (e.g., "tavily") |
| `planner_provider` | The provider for the planner model (e.g., "together") |
| `planner_model` | The model used for planning the research strategy |
| `writer_provider` | The provider for the writer model (e.g., "together") |
| `writer_model` | The model used for writing the research report |
| `max_search_depth` | The maximum depth for recursive search operations |

Sources: [benchmark/benchmark_configs/base_llm_config_ds_v3.yaml:1-3](), [benchmark/benchmark_configs/langchain_deep_researcher_ds_v3.yaml:1-8]()

## Available Agent Configurations

### Base LLM Configurations

```mermaid
graph TD
    BaseLLM["Base LLM Configurations"]
    DeepSeekV3["DeepSeek-V3<br>base_llm_config_ds_v3.yaml"]
    Llama4M["Llama-4-Maverick-17B<br>base_llm_config_llama4_m.yaml"]
    Qwen2["Qwen2.5-72B<br>base_llm_config_qwen2p5.yaml"]
    
    BaseLLM --> DeepSeekV3
    BaseLLM --> Llama4M
    BaseLLM --> Qwen2
```

The repository includes the following base LLM configurations:

1. **DeepSeek-V3** - `base_llm_config_ds_v3.yaml`
   - Model: `together_ai/deepseek-ai/DeepSeek-V3`

2. **Llama-4-Maverick** - `base_llm_config_llama4_m.yaml`
   - Model: `together_ai/meta-llama/Llama-4-Maverick-17B-128E-Instruct-FP8`

3. **Qwen2.5** - `base_llm_config_qwen2p5.yaml`
   - Model: `together_ai/Qwen/Qwen2.5-72B-Instruct-Turbo`

Sources: [benchmark/benchmark_configs/base_llm_config_ds_v3.yaml:1-3](), [benchmark/benchmark_configs/base_llm_config_llama4_m.yaml:1-3](), [benchmark/benchmark_configs/base_llm_config_qwen2p5.yaml:1-3]()

### Langchain Deep Researcher Configurations

```mermaid
graph TD
    LangchainDR["Langchain Deep Researcher<br>Configurations"]
    
    DeepSeekDR["DeepSeek-V3 Researcher<br>langchain_deep_researcher_ds_v3.yaml"]
    Llama4DR["Llama-4-Maverick Researcher<br>langchain_deep_researcher_llama4_m.yaml"]
    
    LangchainDR --> DeepSeekDR
    LangchainDR --> Llama4DR
    
    DeepSeekDR --> DeepSeekComponents["Components:<br>- Tavily Search<br>- DeepSeek-V3 Planner<br>- DeepSeek-V3 Writer<br>- Max Depth: 2"]
    
    Llama4DR --> Llama4Components["Components:<br>- Tavily Search<br>- Llama-4-Maverick Planner<br>- Llama-4-Maverick Writer<br>- Max Depth: 2"]
```

The repository includes the following Langchain Deep Researcher configurations:

1. **DeepSeek-V3 Researcher** - `langchain_deep_researcher_ds_v3.yaml`
   - Search API: `tavily`
   - Planner model: `deepseek-ai/DeepSeek-V3`
   - Writer model: `deepseek-ai/DeepSeek-V3`
   - Max search depth: 2

2. **Llama-4-Maverick Researcher** - `langchain_deep_researcher_llama4_m.yaml`
   - Search API: `tavily`
   - Planner model: `meta-llama/Llama-4-Maverick-17B-128E-Instruct-FP8`
   - Writer model: `meta-llama/Llama-4-Maverick-17B-128E-Instruct-FP8`
   - Max search depth: 2

Sources: [benchmark/benchmark_configs/langchain_deep_researcher_ds_v3.yaml:1-8](), [benchmark/benchmark_configs/langchain_deep_researcher_llama4_m.yaml:1-8]()

## Integration with Benchmark System

The agent configurations are utilized by the benchmark runner to initialize and evaluate different agent types within the benchmark process.

```mermaid
flowchart TD
    subgraph "Benchmark System Flow"
        Config["Agent Configuration<br>YAML File"]
        Runner["Benchmark Runner<br>scoring.py"]
        Agent["Initialized Agent Instance"]
        Results["Benchmark Results"]
        
        Config -->|"Load Configuration"| Runner
        Runner -->|"Initialize Agent"| Agent
        Agent -->|"Execute Tasks"| Runner
        Runner -->|"Generate"| Results
    end
```

Sources: [benchmark/benchmark_configs/base_llm_config_ds_v3.yaml:1-3](), [benchmark/benchmark_configs/langchain_deep_researcher_ds_v3.yaml:1-8]()

## Creating Custom Agent Configurations

To create a custom agent configuration:

1. Create a new YAML file in the `benchmark/benchmark_configs/` directory
2. Define the agent type and required parameters based on the agent type
3. Follow the structure of existing configurations for the same agent type
4. Save the file with a descriptive name, typically following the pattern `<agent_type>_config_<model_identifier>.yaml`

Example template for a custom Langchain Deep Researcher configuration:

```yaml
agent:
  type: langchain_deep_researcher
  search_api: "<search_api_name>"
  planner_provider: "<provider_name>"
  planner_model: "<model_name>"
  writer_provider: "<provider_name>"
  writer_model: "<model_name>"
  max_search_depth: <depth_value>
```

Sources: [benchmark/benchmark_configs/langchain_deep_researcher_ds_v3.yaml:1-8]()

---

# Page: Baseline Implementations

# Baseline Implementations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [benchmark/baselines/__init__.py](benchmark/baselines/__init__.py)
- [benchmark/baselines/smolagents_baseline.py](benchmark/baselines/smolagents_baseline.py)

</details>



## Purpose and Scope

This document describes the baseline implementations used in the Open Deep Research benchmark system. Baselines serve as reference points for comparison when evaluating the performance of different agent configurations. They provide standardized implementations that help contextualize benchmark results.

For information about the broader benchmark architecture, see [Benchmark Architecture](#4.1). For details on agent configurations that can be compared against these baselines, see [Agent Configurations](#4.2).

## Overview of Baselines

The benchmark system includes baseline implementations that provide foundational capabilities for comparison. These baselines implement standard approaches to research tasks using established tools and methodologies.

```mermaid
graph TD
    subgraph "Benchmark System"
        BenchmarkRunner["scoring.py<br>(Benchmark Runner)"]
        BenchmarkConfig["Benchmark Configurations"]
        
        subgraph "Baseline Implementations"
            SmolAgents["SmolAgents Baseline<br>(smolagents_baseline.py)"]
        end
        
        SmolAgents -->|"provides baseline<br>performance" | BenchmarkRunner
        BenchmarkConfig -->|"configures" | BenchmarkRunner
    end
    
    subgraph "External Services"
        TogetherAPI["Together API<br>(LLM Access)"]
        TavilyAPI["Tavily API<br>(Search Engine)"]
    end
    
    SmolAgents -->|"utilizes" | TogetherAPI
    SmolAgents -->|"utilizes" | TavilyAPI
```

Sources: [benchmark/baselines/smolagents_baseline.py:1-54]()

## SmolAgents Baseline

The primary baseline implementation uses the SmolAgents framework integrated with Tavily search capabilities. This baseline demonstrates a simple yet effective approach to research tasks using LLM agents with web search tools.

### Implementation Details

The SmolAgents baseline is implemented in `smolagents_baseline.py` and consists of the following key components:

```mermaid
classDiagram
    class SmolAgentsTavilySearchTool {
        +name: string
        +description: string
        +inputs: dict
        +output_type: string
        +max_results: int
        +include_raw: bool
        +__init__(max_results, include_raw)
        +forward(query) string
    }
    
    class Tool {
        <<external>>
    }
    
    class tavily_search {
        <<function>>
    }
    
    Tool <|-- SmolAgentsTavilySearchTool
    SmolAgentsTavilySearchTool --> tavily_search: calls
```

Sources: [benchmark/baselines/smolagents_baseline.py:8-41]()

### SmolAgentsTavilySearchTool

The `SmolAgentsTavilySearchTool` class extends the `Tool` class from the SmolAgents library and provides web search functionality through the Tavily API:

1. **Tool Definition**: The tool is defined with name "tavily_web_search" and a description that explains its functionality.
2. **Input Configuration**: It accepts a single input, "query", which is the search query to perform.
3. **Initialization**: The constructor allows specifying the maximum number of results to return and whether to include raw data.
4. **Search Implementation**: The `forward` method performs the actual search, processes the results, and formats them for the agent's consumption.

Sources: [benchmark/baselines/smolagents_baseline.py:8-41]()

### Usage Example

The file includes an example that demonstrates how to use the SmolAgents baseline:

```mermaid
sequenceDiagram
    participant User
    participant CodeAgent as "CodeAgent"
    participant SearchTool as "SmolAgentsTavilySearchTool"
    participant TavilyAPI as "Tavily API"
    participant LLM as "LLama-3.3-70B-Instruct-Turbo"
    
    User->>CodeAgent: run(query)
    CodeAgent->>LLM: Request reasoning
    LLM-->>CodeAgent: Decision to search
    CodeAgent->>SearchTool: forward(query)
    SearchTool->>TavilyAPI: tavily_search(query)
    TavilyAPI-->>SearchTool: search results
    SearchTool-->>CodeAgent: formatted results
    CodeAgent->>LLM: Process results
    LLM-->>CodeAgent: Generate response
    CodeAgent-->>User: final response
```

The example demonstrates:
1. Creating a `LiteLLMModel` instance using the Together AI API to access the Llama-3.3-70B model
2. Initializing a `CodeAgent` with the `SmolAgentsTavilySearchTool`
3. Running the agent with a sample research question

Sources: [benchmark/baselines/smolagents_baseline.py:44-54]()

## Configuring and Running Baselines

### Requirements

To use the SmolAgents baseline, you need:

1. The SmolAgents library installed
2. A valid Tavily API key set as the `TAVILY_API_KEY` environment variable
3. A valid Together API key set as the `TOGETHER_API_KEY` environment variable

The baseline will raise a `ValueError` if the required Tavily API key is not set.

### Integration with Benchmark System

The baseline is designed to be integrated with the broader benchmark system:

```mermaid
graph TD
    subgraph "Using Baselines in Benchmarks"
        BenchmarkRunner["Benchmark Runner<br>(scoring.py)"]
        BenchmarkSummary["Benchmark Summary<br>(summary.py)"]
        
        BenchmarkConfigs["Agent Configurations<br>(benchmark_configs/*.yaml)"]
        
        Baseline["SmolAgents Baseline<br>(benchmark/baselines/smolagents_baseline.py)"]
        
        BenchmarkConfigs -->|"configure" | BenchmarkRunner
        Baseline -->|"evaluated by" | BenchmarkRunner
        BenchmarkRunner -->|"results" | BenchmarkSummary
    end
```

When running the benchmark system, the SmolAgents baseline serves as a reference point for comparing the performance of other agent configurations.

Sources: [benchmark/baselines/smolagents_baseline.py:1-54]()

## Extending Baseline Implementations

To create additional baselines for the benchmark system:

1. Create a new file in the `benchmark/baselines/` directory
2. Implement a class that provides the necessary functionality
3. Ensure it conforms to the interface expected by the benchmark runner
4. Add an import to `benchmark/baselines/__init__.py` to make it available to the benchmark system

New baselines should provide clear, well-defined behavior to serve as effective comparison points for evaluating other agent configurations.

Sources: [benchmark/baselines/__init__.py:1](), [benchmark/baselines/smolagents_baseline.py:1-54]()

## Summary

The baseline implementations in the Open Deep Research repository provide standard reference points for comparing and evaluating different agent configurations. The SmolAgents baseline demonstrates a straightforward approach to research tasks using LLM agents with web search capabilities, serving as a foundation for benchmark evaluations.

Key features of the current baseline implementation include:
- Integration with the SmolAgents framework
- Web search capabilities via the Tavily API
- Standardized formatting of search results
- Example usage with the Llama-3.3-70B model

These baselines help establish performance benchmarks that provide context for evaluating more complex agent configurations in the benchmark system.

---

# Page: API Reference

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

# Page: Command-line Interface

# Command-line Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



This document provides comprehensive documentation of the Open Deep Research system's command-line interface (CLI), including usage patterns, available options, and integration with system components. The CLI serves as the primary method for running research tasks directly from the terminal.

For information about the web-based interface, see [Web Application](#5.2).

## Overview

The Open Deep Research system provides a command-line interface through its main script, `together_open_deep_research.py`. This interface allows users to initiate deep research tasks with various configuration options and output formats.

```mermaid
flowchart LR
    subgraph "CLI Interface Flow"
        User["User"] -->|"Executes"| CMD["Command with options"]
        CMD --> Script["together_open_deep_research.py"]
        Script -->|"Loads"| Config["Configuration File"]
        Script -->|"Executes"| Research["Research Workflow"]
        Research -->|"Produces"| Output["Research Report"]
        Output -->|"Formats to"| Formats["PDF/HTML/Podcast"]
    end
```

Sources: [README.md:84-89]()

## Basic Usage

To use the Open Deep Research command-line interface, ensure your environment is properly set up and required API keys are configured.

### Environment Setup

Before running the CLI, ensure that:

1. The Python environment is activated
2. The PYTHONPATH is set correctly
3. Required API keys are configured

```bash
# Set Python path
export PYTHONPATH=$PYTHONPATH:$(pwd)/src

# Configure API keys
export TOGETHER_API_KEY=your_key_here
export TAVILY_API_KEY=your_key_here
export HUGGINGFACE_TOKEN=your_token_here
```

### Basic Command Structure

The basic command to run the deep research system is:

```bash
python src/together_open_deep_research.py --config CONFIG_PATH [OPTIONS]
```

Where:
- `CONFIG_PATH` is the path to your configuration file
- `[OPTIONS]` are additional command-line options (detailed below)

### Example Usage

```bash
# Run with default configuration
python src/together_open_deep_research.py --config configs/open_deep_researcher_config.yaml

# Generate a PDF report
python src/together_open_deep_research.py --config configs/open_deep_researcher_config.yaml --write-pdf

# Generate multiple output formats
python src/together_open_deep_research.py --config configs/open_deep_researcher_config.yaml --write-pdf --write-html --write-podcast
```

Sources: [README.md:84-92](), [README.md:100-106]()

## Command-line Options

The CLI provides several options to customize the research process and output formats:

| Option | Description | Default |
|--------|-------------|---------|
| `--config PATH` | Specify a custom configuration file | `configs/open_deep_researcher_config.yaml` |
| `--write-pdf` | Generate a PDF document of the report | Not enabled by default |
| `--write-html` | Create an HTML version of the report | Not enabled by default |
| `--write-podcast` | Create a podcast of the entire article | Not enabled by default |
| `--add-toc-image` | Add a visual table of contents image | Not enabled by default |

### Option Relationships to System Components

```mermaid
flowchart TD
    subgraph "CLI Options"
        Config["--config PATH"]
        WritePDF["--write-pdf"]
        WriteHTML["--write-html"]
        WritePodcast["--write-podcast"]
        AddTocImg["--add-toc-image"]
    end
    
    subgraph "System Components"
        ConfigLoader["ConfigurationLoader"]
        ResearchEngine["ResearchEngine"]
        OutputGenerator["OutputGenerator"]
        PDFGenerator["PDFGenerator<br>(uses pandoc/pdfLaTeX)"]
        HTMLGenerator["HTMLGenerator"]
        PodcastGenerator["PodcastGenerator"]
        TOCImageGen["TOCImageGenerator"]
    end
    
    Config --> ConfigLoader
    ConfigLoader --> ResearchEngine
    ResearchEngine --> OutputGenerator
    
    WritePDF --> PDFGenerator
    WriteHTML --> HTMLGenerator
    WritePodcast --> PodcastGenerator
    AddTocImg --> TOCImageGen
    
    OutputGenerator --> PDFGenerator
    OutputGenerator --> HTMLGenerator
    OutputGenerator --> PodcastGenerator
    OutputGenerator --> TOCImageGen
```

Sources: [README.md:100-106]()

## Configuration

The command-line interface relies on a configuration file to customize the research workflow. By default, this is located at `configs/open_deep_researcher_config.yaml`.

### Configuration File Structure

The configuration file specifies:
- LLM model parameters
- Search settings
- Research process configuration
- Output formatting preferences

The `--config` parameter allows you to specify an alternative configuration file path.

```mermaid
flowchart LR
    subgraph "CLI to Configuration Relationship"
        CLI["CLI Interface"] -->|"--config parameter"| Config["Configuration File"]
        Config -->|"Defines"| Models["LLM Models"]
        Config -->|"Sets"| Search["Search Parameters"]
        Config -->|"Controls"| Research["Research Process"]
        Config -->|"Configures"| Output["Output Formats"]
    end
```

Sources: [README.md:100-106]()

## Output Formats

The CLI supports generating research output in multiple formats through specific command-line options:

### PDF Output

When using the `--write-pdf` option, the system generates a formatted PDF document of the research report. This requires pandoc and pdfLaTeX to be installed on your system.

### HTML Output

The `--write-html` option creates an HTML version of the report, which can be viewed in any web browser.

### Podcast Output

The `--write-podcast` option creates an audio version of the research report as a podcast.

### Table of Contents Image

The `--add-toc-image` option adds a visual representation of the table of contents to the generated output.

```mermaid
flowchart TD
    subgraph "Output Generation Flow"
        CLI["CLI Interface"] -->|"Parse options"| Options["Output Options"]
        Options --> PDFOpt["--write-pdf"]
        Options --> HTMLOpt["--write-html"]
        Options --> PodcastOpt["--write-podcast"]
        Options --> TOCOpt["--add-toc-image"]
        
        PDFOpt -->|"If enabled"| PDFGen["PDF Generation Process"]
        HTMLOpt -->|"If enabled"| HTMLGen["HTML Generation Process"]
        PodcastOpt -->|"If enabled"| PodcastGen["Podcast Generation Process"]
        TOCOpt -->|"If enabled"| TOCGen["TOC Image Generation"]
        
        PDFGen --> PDFOutput["PDF Output File"]
        HTMLGen --> HTMLOutput["HTML Output File"]
        PodcastGen --> PodcastOutput["Audio Output File"]
        TOCGen --> TOCOutput["TOC Image Included in Outputs"]
    end
```

Sources: [README.md:100-106]()

## Integration with Research Workflow

The CLI serves as the entry point to the research workflow, controlling how the system processes research requests and generates outputs.

```mermaid
sequenceDiagram
    participant User
    participant CLI as "CLI Interface"
    participant Config as "Configuration Module"
    participant Workflow as "Research Workflow"
    participant SearchAPI as "Tavily Search API"
    participant LLM as "Together API (LLM)"
    participant OutputGen as "Output Generator"
    
    User->>CLI: Execute script with options
    CLI->>Config: Load configuration file
    CLI->>Workflow: Initialize research process
    
    Workflow->>LLM: Planning stage
    LLM-->>Workflow: Research plan
    
    loop Information gathering
        Workflow->>SearchAPI: Search for information
        SearchAPI-->>Workflow: Search results
        Workflow->>LLM: Evaluate information
        LLM-->>Workflow: Evaluation results
    end
    
    Workflow->>LLM: Generate research content
    LLM-->>Workflow: Research content
    
    Workflow->>OutputGen: Generate outputs
    
    alt PDF Output
        OutputGen->>OutputGen: Create PDF
    end
    
    alt HTML Output
        OutputGen->>OutputGen: Create HTML
    end
    
    alt Podcast Output
        OutputGen->>OutputGen: Create Podcast
    end
    
    OutputGen-->>CLI: Return formatted outputs
    CLI-->>User: Present research results
```

Sources: [README.md:84-92](), [README.md:100-106]()

## Error Handling

The CLI provides error messages when:
- Required API keys are missing
- The configuration file is not found or improperly formatted
- There are issues with external dependencies
- The research process encounters errors

## Related Interfaces

While the CLI is the primary interface for scripting and automation, the Open Deep Research system also provides a web interface. For information about the web interface, see [Web Application](#5.2).

---

# Page: Web Application

# Web Application

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



This document provides detailed technical information about the web application interface for the Together Open Deep Research system. The web application offers a user-friendly alternative to the command-line interface (for information about the CLI, see [Command-line Interface](#5.1)) while providing access to the same core research functionality.

## 1. Overview

The web application provides a browser-based graphical user interface for the Open Deep Research system, allowing users to submit research requests, configure options, and view generated reports without using command-line tools. It serves as a frontend to the same underlying research workflow used by the CLI.

Sources: [README.md:94-98]()

## 2. System Architecture

The web application acts as an intermediary layer between users and the core research system, handling user input, configuration management, and result presentation.

### 2.1 Position in System Architecture

```mermaid
graph TD
    subgraph "User Interfaces"
        WebApp["webapp.py<br>Web Application"]
        CLI["Command Line Interface"]
    end
    
    subgraph "Core System"
        MainScript["together_open_deep_research.py<br>Main Research Script"]
        Config["Configuration Files"]
    end
    
    subgraph "External Services"
        LLM["LLM Services<br>(Together AI)"]
        Search["Search Services<br>(Tavily)"]
    end
    
    User --> WebApp
    WebApp --> MainScript
    Config --> WebApp
    Config --> MainScript
    MainScript --> LLM
    MainScript --> Search
    CLI --> MainScript
```

Sources: [README.md:94-98]()

### 2.2 User Interaction Flow

```mermaid
sequenceDiagram
    participant User
    participant WebApp as "webapp.py"
    participant MainScript as "together_open_deep_research.py"
    participant APIs as "External APIs"
    
    User->>WebApp: Submit research request
    WebApp->>WebApp: Load configuration
    WebApp->>MainScript: Initialize research workflow
    MainScript->>APIs: Make API calls
    APIs-->>MainScript: Return data
    MainScript->>MainScript: Generate research report
    MainScript-->>WebApp: Return formatted output
    WebApp-->>User: Display/save research report
```

Sources: [README.md:94-98]()

## 3. Setup and Launching

### 3.1 Prerequisites

Before running the web application, ensure you have:

1. Installed all required dependencies as outlined in the main installation section
2. Set up the necessary API keys for Together AI, Tavily, and HuggingFace
3. Installed the document generation tools (Pandoc and pdfLaTeX) if you plan to generate PDF reports

### 3.2 Launching the Web Application

To start the web application server:

```bash
# Set Python path (if not already set)
export PYTHONPATH=$PYTHONPATH:$(pwd)/src

# Launch the web application
python src/webapp.py
```

Once launched, the web application can be accessed via a web browser at the URL displayed in the console (typically http://localhost:7860/).

Sources: [README.md:94-98]()

## 4. Web Interface Components

The web application is built using Gradio, a Python library for creating browser-based interfaces for machine learning models and workflows.

```mermaid
graph TD
    subgraph "Web Application Interface"
        Input["Research Request Input"]
        Options["Configuration Options"]
        SubmitButton["Submit Button"]
        OutputDisplay["Research Results Display"]
        DownloadOptions["Download Options<br>(PDF/HTML/Podcast)"]
    end
    
    Input --> SubmitButton
    Options --> SubmitButton
    SubmitButton --> |"Processes Request"| OutputDisplay
    OutputDisplay --> DownloadOptions
```

Sources: [README.md:94-98](), [README.md:100-106]()

## 5. Configuration Options

The web application supports the same configuration options available in the command-line interface:

| Option | Description |
|--------|-------------|
| Write PDF | Generate a PDF document of the report |
| Write HTML | Create an HTML version of the report |
| Write Podcast | Create a podcast version of the report |
| Add TOC Image | Add a visual table of contents image |
| Configuration File | Specify a custom configuration file path |

These options can be selected through the web interface before submitting a research request.

Sources: [README.md:100-106]()

## 6. Research Workflow

The web application initiates the same research workflow as the command-line interface, following these steps:

```mermaid
flowchart LR
    Start["User Submits<br>Research Request"] --> Config["Load Configuration"]
    Config --> Plan["Research Planning"]
    Plan --> Search["Information Gathering"]
    Search --> Evaluate["Information Evaluation"]
    Evaluate --> |"If information insufficient"| Search
    Evaluate --> Generate["Report Generation"]
    Generate --> Format["Output Formatting"]
    Format --> End["Display Results<br>to User"]
```

Sources: [README.md:94-98]()

## 7. Output Handling

The web application can display research results directly in the browser and provide options to download reports in various formats:

| Output Format | Description | Requirements |
|---------------|-------------|--------------|
| Web Display | Displays the research report directly in the browser | None |
| PDF | Downloadable PDF document with proper formatting | Pandoc and pdfLaTeX |
| HTML | Downloadable HTML file that can be viewed in any browser | Pandoc |
| Podcast | Audio version of the research report | Text-to-speech capability |

Sources: [README.md:100-106]()

## 8. Technical Implementation

The web application is implemented in the `webapp.py` file, which uses Gradio to create the interface and connects to the main research script (`together_open_deep_research.py`) to process research requests.

```mermaid
graph TD
    subgraph "webapp.py Components"
        GradioInterface["Gradio Interface"]
        ConfigLoader["Configuration Loader"]
        MainScriptConnector["Main Script Connector"]
        OutputRenderer["Output Renderer"]
    end
    
    subgraph "External Components"
        MainScript["together_open_deep_research.py"]
        ConfigFiles["Configuration Files"]
    end
    
    GradioInterface --> ConfigLoader
    ConfigLoader --> ConfigFiles
    GradioInterface --> MainScriptConnector
    MainScriptConnector --> MainScript
    MainScript --> OutputRenderer
    OutputRenderer --> GradioInterface
```

Sources: [README.md:94-98]()

## 9. Limitations and Considerations

When using the web application, be aware of these considerations:

1. The web interface runs locally and is not designed for production deployment without additional security measures
2. Resource-intensive research requests may take significant time to process
3. Output generation (especially PDF and podcast creation) requires additional system dependencies
4. The same disclaimers regarding LLM-generated content apply to results from the web interface

Sources: [README.md:108-117]()

## 10. Troubleshooting

If you encounter issues with the web application:

1. Ensure all required API keys are correctly set as environment variables
2. Verify that Gradio is properly installed
3. Check that the system path is correctly set to include the source directory
4. Confirm that all document generation dependencies are correctly installed if using output format options

Sources: [README.md:94-98]()

---

# Page: License and Legal

# License and Legal

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE](LICENSE)

</details>



This document provides information about the licensing and legal considerations for the Open Deep Research project. It outlines the project's license terms, implications for users and contributors, and related legal requirements. For information about system usage and setup, please refer to [Getting Started](#2).

## Project License

The Open Deep Research project is released under the MIT License, a permissive open source license that allows for broad usage while requiring minimal conditions.

```mermaid
graph TD
    subgraph "MIT License Core Components"
        Copyright["Copyright © 2025 Together"]
        Permissions["Permissions Granted"]
        Conditions["Conditions Required"]
        Limitations["Limitations"]
    end
    
    Permissions --> P1["Commercial Use"]
    Permissions --> P2["Modification"]
    Permissions --> P3["Distribution"]
    Permissions --> P4["Private Use"]
    
    Conditions --> C1["License and Copyright Notice Must Be Included"]
    
    Limitations --> L1["No Liability"]
    Limitations --> L2["No Warranty"]
```

Sources: [LICENSE:1-21]()

### License Details

The MIT License as applied to the Open Deep Research project grants the following permissions and specifies the following conditions:

| Permissions | Conditions | Limitations |
|-------------|------------|-------------|
| ✅ Use commercially | ⚠️ License and copyright notice must be included | ❌ No liability |
| ✅ Modify | | ❌ No warranty |
| ✅ Distribute | | |
| ✅ Sublicense | | |
| ✅ Private use | | |

The full license text can be found in the [LICENSE:1-21]() file at the root of the repository.

Sources: [LICENSE:1-21]()

## License Coverage in Codebase

The MIT License applies to all original components of the Open Deep Research project. The copyright holder is specified as "Together" with a copyright year of 2025.

```mermaid
flowchart LR
    subgraph "License Coverage"
        CRS["together_open_deep_research.py<br>(Core Research System)"]
        Web["webapp.py<br>(Web Application)"]
        Bench["scoring.py/summary.py<br>(Benchmark System)"]
        Config["Configuration Files<br>(YAML)"]
        Docs["Documentation"]
    end
    
    License["MIT License<br>Copyright © 2025 Together"] --> CRS
    License --> Web
    License --> Bench
    License --> Config
    License --> Docs
```

Sources: [LICENSE:3]()

## Third-Party Dependencies and API Services

The Open Deep Research project utilizes several external dependencies and services that have their own licensing terms and usage requirements. Users must comply with these terms when using the system.

### External Services Integration

```mermaid
graph TD
    Project["Open Deep Research<br>(MIT License)"]
    
    subgraph "External API Services"
        Together["Together API<br>(Requires API Key)"]
        Tavily["Tavily API<br>(Requires API Key)"]
        HuggingFace["HuggingFace API<br>(Requires API Key)"]
    end
    
    subgraph "Document Generation Tools"
        Pandoc["Pandoc<br>(GPL License)"]
        PDFLaTeX["pdfLaTeX<br>(LPPL License)"]
    end
    
    Project --> Together
    Project --> Tavily
    Project --> HuggingFace
    Project --> Pandoc
    Project --> PDFLaTeX
    
    Together --> ToST["Together Terms of Service"]
    Tavily --> ToSV["Tavily Terms of Service"]
    HuggingFace --> ToSH["HuggingFace Terms of Service"]
```

Sources: Repository system architecture overview

### Legal Considerations for API Usage

When using the Open Deep Research system, users must:

1. Obtain their own API keys for Together AI, Tavily, and other services
2. Comply with each service's terms of use, data policies, and rate limits
3. Ensure their usage of these APIs complies with applicable laws and regulations

## User Compliance Requirements

To comply with the MIT License when using the Open Deep Research project, users must:

| Requirement | Description |
|-------------|-------------|
| Include License Text | The full MIT License text and copyright notice must be included in all copies or substantial portions of the software |
| Attribution | The original copyright notice must be preserved |
| No Warranty | Acknowledge that the software is provided "as is" without warranty |
| No Liability | Understand that authors or copyright holders are not liable for any damages arising from the use of the software |

## Contribution Licensing

All contributions to the Open Deep Research project are presumed to be made under the same MIT License terms. Contributors implicitly agree that their work may be distributed under the project's license.

```mermaid
sequenceDiagram
    participant Contributor
    participant Project as "Open Deep Research Repository"
    participant User
    
    Contributor->>Project: Submits contribution
    Note over Contributor,Project: Contribution implicitly licensed under MIT
    Project->>User: Distributes software including contribution
    Note over Project,User: All code received under MIT License terms
```

Sources: Standard open source contribution practices

## Disclaimer

This document provides a general overview of the licensing terms for the Open Deep Research project and is not legal advice. For specific legal questions regarding the use of this software, please consult with a qualified legal professional.

The software is provided "as is", without warranty of any kind, express or implied, including but not limited to the warranties of merchantability, fitness for a particular purpose, and noninfringement. In no event shall the authors or copyright holders be liable for any claim, damages, or other liability, whether in an action of contract, tort, or otherwise, arising from, out of, or in connection with the software or the use or other dealings in the software.

Sources: [LICENSE:15-21]()