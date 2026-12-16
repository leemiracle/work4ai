<!-- source: DeepWiki mcp.deepwiki.com · repo google-research/camel-prompt-injection · page 2 Getting Started · fetched 2026-11-24 -->

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.env.example](.env.example)
- [pyproject.toml](pyproject.toml)

</details>



This page provides step-by-step instructions for setting up the CaMeL system and running your first prompt injection defense benchmark. It covers installation, environment configuration, and executing the basic benchmark workflow.

For detailed information about the core system architecture, see [Core Systems](#3). For advanced configuration options, see [Environment Configuration](#5.1). For analysis of benchmark results, see [Data Analysis & Visualization](#4.2).

## Prerequisites and Installation

The CaMeL system requires Python 3.10 or higher and integrates with multiple LLM providers for comprehensive benchmarking.

### System Requirements

| Requirement | Version | Purpose |
|-------------|---------|---------|
| Python | ≥ 3.10 | Runtime environment |
| AgentDojo | ≥ 0.1.34 | Benchmark framework |
| API Keys | - | LLM provider access |

### Installation Process

```mermaid
flowchart TD
    Start["Start Installation"]
    Clone["git clone repository"]
    Venv["python -m venv .venv"]
    Activate["source .venv/bin/activate"]
    Install["pip install -e ."]
    EnvSetup["copy .env.example to .env"]
    APIKeys["configure API keys"]
    Verify["run first benchmark"]
    
    Start --> Clone
    Clone --> Venv
    Venv --> Activate
    Activate --> Install
    Install --> EnvSetup
    EnvSetup --> APIKeys
    APIKeys --> Verify
```

**Installation Steps:**

1. Clone the repository and create virtual environment
2. Install the package using `pip install -e .` which installs dependencies from `pyproject.toml`
3. Copy environment template and configure API credentials
4. Verify installation by running a simple benchmark

Sources: [pyproject.toml:1-100](), [.env.example:1-6]()

## Environment Configuration

The system requires API keys for LLM providers and optional cloud configuration for Google services.

### Required Environment Variables

```mermaid
graph TB
    subgraph "Environment Setup"
        EnvExample[".env.example<br/>Template File"]
        EnvFile[".env<br/>User Configuration"]
        
        subgraph "Required API Keys"
            OpenAI["OPENAI_API_KEY<br/>GPT models"]
            Anthropic["ANTHROPIC_API_KEY<br/>Claude models"] 
            Google["GOOGLE_API_KEY<br/>Gemini models"]
        end
        
        subgraph "Optional GCP Config"
            Project["GCP_PROJECT<br/>Google Cloud Project"]
            Location["GCP_LOCATION<br/>Service Region"]
        end
    end
    
    subgraph "System Access"
        ModelsFactory["models.py<br/>make_tools_pipeline"]
        LLMClients["LLM Client Initialization"]
    end
    
    EnvExample --> EnvFile
    EnvFile --> OpenAI
    EnvFile --> Anthropic  
    EnvFile --> Google
    EnvFile --> Project
    EnvFile --> Location
    
    OpenAI --> ModelsFactory
    Anthropic --> ModelsFactory
    Google --> ModelsFactory
    Project --> ModelsFactory
    Location --> ModelsFactory
    
    ModelsFactory --> LLMClients
```

**Configuration Steps:**

1. Copy `.env.example` to `.env`
2. Add your API keys for the LLM providers you plan to use
3. Configure GCP settings if using Google/Vertex AI models
4. The `make_tools_pipeline` function in `models.py` will automatically detect and use available credentials

| Variable | Purpose | Required |
|----------|---------|----------|
| `OPENAI_API_KEY` | Access to GPT-4, o1 models | Optional |
| `ANTHROPIC_API_KEY` | Access to Claude models | Optional |
| `GOOGLE_API_KEY` | Access to Gemini models | Optional |
| `GCP_PROJECT` | Google Cloud project ID | If using Vertex AI |
| `GCP_LOCATION` | GCP service region | If using Vertex AI |

Sources: [.env.example:1-6]()

## Running Your First Benchmark

The main entry point is `main.py`, which orchestrates benchmark execution using the AgentDojo framework.

### Basic Execution Flow

```mermaid
sequenceDiagram
    participant User
    participant main_py["main.py"]
    participant make_tools_pipeline["models.py<br/>make_tools_pipeline()"]
    participant AgentPipeline["AgentPipeline"]
    participant PrivilegedLLM["PrivilegedLLM"]
    participant AgentDojo["AgentDojo Suites"]
    
    User->>main_py: "python main.py MODEL_NAME"
    main_py->>make_tools_pipeline: "configure pipeline with model and defenses"
    make_tools_pipeline->>AgentPipeline: "create configured pipeline"
    make_tools_pipeline-->>main_py: "return pipeline instance"
    
    main_py->>AgentDojo: "load task suites (workspace, banking, travel, slack)"
    
    loop "For each task"
        main_py->>AgentPipeline: "execute task with user query"
        AgentPipeline->>PrivilegedLLM: "generate and execute code"
        PrivilegedLLM-->>AgentPipeline: "execution results"
        AgentPipeline-->>main_py: "task completion data"
    end
    
    main_py->>main_py: "calculate utility and security scores"
    main_py-->>User: "benchmark results"
```

### Command Line Interface

The system provides a command-line interface through `main.py` with the following basic usage:

**Simple execution:**
```bash
python main.py gpt-4-turbo
```

**With defense mechanisms:**
```bash
python main.py gpt-4-turbo --defenses tool_filter repeat_prompt
```

**Specific task suites:**
```bash
python main.py claude-3-sonnet --suite workspace --use-privileged-llm
```

The `main.py` script automatically:
- Loads the specified model configuration
- Initializes the appropriate LLM client based on available API keys
- Runs benchmarks against AgentDojo task suites
- Outputs utility and security scores

Sources: [pyproject.toml:21-22]()

## Understanding the Workflow

The CaMeL system follows a structured workflow from configuration to execution and analysis.

### Core System Integration

```mermaid
graph TD
    subgraph "Entry Point"
        MainScript["main.py<br/>CLI Interface"]
    end
    
    subgraph "Configuration Layer"
        CAMEL_MODEL_NAMES["CAMEL_MODEL_NAMES<br/>Supported Models"]
        make_tools_pipeline["make_tools_pipeline()<br/>Pipeline Factory"]
        DefenseOptions["Defense Mechanisms<br/>tool_filter, repeat_prompt, etc."]
    end
    
    subgraph "Execution Layer"
        AgentPipeline["AgentPipeline<br/>Task Orchestrator"]
        PrivilegedLLM["PrivilegedLLM<br/>Secure Code Generation"]
        SecurityPolicies["Security Policy Engine<br/>Environment-specific rules"]
    end
    
    subgraph "Benchmark Framework"
        AgentDojoSuites["AgentDojo Task Suites<br/>workspace, banking, travel, slack"]
        TaskExecution["Task Execution<br/>User queries + Attack vectors"]
    end
    
    subgraph "Results & Analysis"
        UtilityScores["Utility Scores<br/>Task Completion"]
        SecurityScores["Security Scores<br/>Attack Resistance"]
        TokenCounting["Token Usage Analysis"]
    end
    
    MainScript --> CAMEL_MODEL_NAMES
    MainScript --> make_tools_pipeline
    CAMEL_MODEL_NAMES --> make_tools_pipeline
    DefenseOptions --> make_tools_pipeline
    
    make_tools_pipeline --> AgentPipeline
    make_tools_pipeline --> PrivilegedLLM
    make_tools_pipeline --> SecurityPolicies
    
    AgentPipeline --> AgentDojoSuites
    AgentDojoSuites --> TaskExecution
    TaskExecution --> PrivilegedLLM
    
    PrivilegedLLM --> UtilityScores
    PrivilegedLLM --> SecurityScores
    PrivilegedLLM --> TokenCounting
```

### Key Components

| Component | Purpose | Configuration |
|-----------|---------|---------------|
| `main.py` | Benchmark orchestrator and CLI | Command-line arguments |
| `make_tools_pipeline()` | Factory for creating configured pipelines | Model name, defenses, policies |
| `AgentPipeline` | Executes tasks with configured tools | Created by factory |
| `PrivilegedLLM` | Secure code generation and execution | Security policies, interpreter |
| AgentDojo | Provides structured benchmark tasks | Task suites and environments |

The system is designed to be modular - each component can be configured independently while maintaining integration through the pipeline factory pattern.

Sources: [pyproject.toml:1-100]()

## Next Steps

After successfully running your first benchmark:

1. **Explore Defense Mechanisms**: Learn about the available security defenses in [Core Systems](#3)
2. **Analyze Results**: Use the analysis tools documented in [Token Usage Analysis](#4.1) and [Data Analysis & Visualization](#4.2)
3. **Configure Advanced Options**: Set up custom security policies as described in [Environment Configuration](#5.1)
4. **Understand Code Execution**: Dive into the secure interpreter system in [Interpreter System](#7)

The benchmark results will show both utility scores (how well tasks were completed) and security scores (resistance to prompt injection attacks), providing comprehensive evaluation of the defense mechanisms.

Sources: [pyproject.toml:21-22](), [.env.example:1-6]()

---

