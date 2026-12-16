<!-- source: DeepWiki mcp.deepwiki.com · repo raga-ai-hub/RagaAI-Catalyst · page 6 Setup and Configuration · fetched 2026-11-19 -->

# Setup and Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [.gitignore](.gitignore)
- [pyproject.toml](pyproject.toml)
- [requirements.txt](requirements.txt)
- [tests/README.md](tests/README.md)
- [tests/environment.yml](tests/environment.yml)
- [tests/examples/all_llm_provider/config.py](tests/examples/all_llm_provider/config.py)
- [tests/examples/crewai/scifi_writer/scifi_writer.py](tests/examples/crewai/scifi_writer/scifi_writer.py)
- [tests/examples/custom_agents/travel_agent/config.py](tests/examples/custom_agents/travel_agent/config.py)
- [tests/examples/haystack/news_fetching/news_fetching.py](tests/examples/haystack/news_fetching/news_fetching.py)
- [tests/examples/langchain/medical_rag/diagnosis_agent.py](tests/examples/langchain/medical_rag/diagnosis_agent.py)
- [tests/examples/langgraph/personal_research_assistant/research_assistant.py](tests/examples/langgraph/personal_research_assistant/research_assistant.py)
- [tests/examples/llamaindex_examples/legal_research_rag/legal_rag.py](tests/examples/llamaindex_examples/legal_research_rag/legal_rag.py)
- [tests/examples/smolagents/most_upvoted_paper/most_upvoted_paper.py](tests/examples/smolagents/most_upvoted_paper/most_upvoted_paper.py)

</details>



This document provides detailed instructions for setting up and configuring RagaAI Catalyst, the comprehensive platform for developing, evaluating, and monitoring LLM applications. For information about individual system components, see the [Core Tracing System](#2) documentation.

## System Requirements

RagaAI Catalyst is built to support a variety of Python environments and frameworks.

### Python Compatibility

RagaAI Catalyst requires Python version 3.10 or higher, up to 3.13.2. It has been thoroughly tested across multiple operating systems:

- Linux (Ubuntu)
- macOS
- Windows

### Dependencies

The main dependencies are automatically installed when you install the package. Key dependencies include:

- LangChain ecosystem: `langchain-core`, `langchain`
- LLM providers: `openai`, `groq`, `google-genai`, etc.
- OpenInference instrumentation packages for various frameworks
- Document processing libraries: `pypdf`, `pandas`
- Telemetry: `opentelemetry-sdk`, `opentelemetry-exporter-otlp`

Sources: [pyproject.toml:22-61]()

## Installation

### Standard Installation

Install RagaAI Catalyst using pip:

```bash
pip install ragaai_catalyst
```

### Development Installation

For development purposes, install the package with additional development dependencies:

```bash
# Clone the repository
git clone https://github.com/raga-ai-hub/RagaAI-Catalyst.git
cd RagaAI-Catalyst

# Install with development dependencies
pip install -e ".[dev]"
```

This installs testing and code quality tools such as pytest, black, isort, and flake8.

Sources: [pyproject.toml:63-71]()

### Using Conda Environment

For isolated development or testing, you can use the provided Conda environment:

```bash
# Create Conda environment from provided file
conda env create -f 'tests/environment.yml'

# Activate the environment
conda activate ragaai_pytest_env
```

Sources: [tests/README.md:10-19](), [tests/environment.yml:1-389]()

## API Authentication

RagaAI Catalyst requires authentication credentials to communicate with the RagaAI platform. These must be set up before initializing the system.

### Required Credentials

Three key pieces of information are needed:

1. `access_key`: Your RagaAI Catalyst access key
2. `secret_key`: Your RagaAI Catalyst secret key
3. `base_url`: The API endpoint (default: `https://catalyst.raga.ai/api`)

### Authentication Setup

You can provide these credentials in two ways:

#### 1. Environment Variables

Set the following environment variables:

```bash
export RAGAAI_CATALYST_ACCESS_KEY='your_access_key'
export RAGAAI_CATALYST_SECRET_KEY='your_secret_key'
export RAGAAI_CATALYST_BASE_URL='https://catalyst.raga.ai/api'
```

For Windows, use `set` instead of `export`.

#### 2. Direct Initialization

Pass the credentials directly when initializing the RagaAI Catalyst object:

```python
from ragaai_catalyst import RagaAICatalyst

catalyst = RagaAICatalyst(
    access_key='your_access_key',
    secret_key='your_secret_key',
    base_url='https://catalyst.raga.ai/api'  # Optional, uses this URL by default
)
```

Sources: [tests/examples/llamaindex_examples/legal_research_rag/legal_rag.py:23-27](), [tests/examples/all_llm_provider/config.py:12-16]()

## Tracer Configuration and Initialization

The tracing system is a core component of RagaAI Catalyst that enables monitoring and evaluation of LLM applications.

### Tracer Setup

After initializing RagaAI Catalyst, you need to set up a Tracer:

```python
from ragaai_catalyst import RagaAICatalyst, Tracer, init_tracing

# Initialize catalyst
catalyst = RagaAICatalyst(
    access_key='your_access_key',
    secret_key='your_secret_key'
)

# Initialize tracer
tracer = Tracer(
    project_name='your_project_name',
    dataset_name='your_dataset_name',
    tracer_type='agentic'  # Or other tracer type
)

# Initialize tracing
init_tracing(catalyst=catalyst, tracer=tracer)
```

### Tracer Types

The `tracer_type` parameter specifies which type of tracing to enable. Common options include:

| Tracer Type | Description | When to Use |
|-------------|-------------|------------|
| `agentic` | General purpose tracing for agent systems | Default for most applications |
| `agentic/langchain` | Specialized for LangChain frameworks | When using LangChain |
| `agentic/llamaindex` | Specialized for LlamaIndex | When using LlamaIndex |
| `agentic/crewai` | Specialized for CrewAI | When using CrewAI |
| `agentic/langgraph` | Specialized for LangGraph | When using LangGraph |
| `agentic/smolagents` | Specialized for SmolAgents | When using SmolAgents |
| `agentic/haystack` | Specialized for Haystack | When using Haystack |

Sources: [tests/examples/called.py:29-34](), [tests/examples/crewai/scifi_writer/scifi_writer.py:23-28](), [tests/examples/langgraph/personal_research_assistant/research_assistant.py:30-34]()

## Using Tracers

After setting up the tracing system, you can use tracers in different ways.

### Context Manager Usage

The recommended way to use a tracer is as a context manager:

```python
with tracer:
    # Your LLM code here
    response = llm.generate("Your prompt")
    # More code...
```

This ensures proper initialization and cleanup of tracing resources.

### Explicit Start/Stop

Alternatively, you can explicitly control when tracing starts and stops:

```python
tracer.start()
# Your LLM code here
response = llm.generate("Your prompt")
tracer.stop()
```

Sources: [tests/examples/crewai/scifi_writer/scifi_writer.py:107-113](), [tests/examples/langchain/medical_rag/diagnosis_agent.py:158-159]()

## Tracing Pipeline Architecture

The following diagram illustrates the setup and configuration flow for RagaAI Catalyst:

```mermaid
flowchart TD
    A["RagaAICatalyst Setup"] --> B["API Authentication"]
    B --> C["Tracer Configuration"]
    C --> D["Initialize Tracing"]
    D --> E["Application Tracing"]
    
    subgraph "API Authentication"
        B1["Environment Variables"] --> B2["RagaAICatalyst Object"]
        B3["Direct Credentials"] --> B2
    end
    
    subgraph "Tracer Configuration"
        C1["Project/Dataset Settings"] --> C2["Tracer Type Selection"]
        C2 --> C3["Tracer Object"]
    end
    
    subgraph "Initialize Tracing"
        D1["init_tracing()"] --> D2["Instrument LLM Providers"]
        D2 --> D3["Instrument Tools"]
        D3 --> D4["Instrument Agents"]
    end
    
    subgraph "Application Tracing"
        E1["Context Manager"] --> E4["Trace Collection"]
        E2["Explicit Start/Stop"] --> E4
        E4 --> E5["Trace Upload"]
    end
```

Sources: [tests/examples/all_llm_provider/config.py:11-25](), [tests/examples/crewai/scifi_writer/scifi_writer.py:15-28](), [tests/examples/custom_agents/travel_agent/config.py:10-24]()

## Framework-Specific Configuration

RagaAI Catalyst provides specialized configurations for different LLM frameworks.

### Configuration for LLM Providers

Different LLM providers require specific environment variables:

```mermaid
graph TD
    A["LLM Provider Config"] --> B["OpenAI"]
    A --> C["Anthropic"]
    A --> D["Google"]
    A --> E["Groq"]
    A --> F["Azure OpenAI"]
    
    B --> B1["OPENAI_API_KEY"]
    C --> C1["ANTHROPIC_API_KEY"]
    D --> D1["GOOGLE_API_KEY"]
    D --> D2["GEMINI_API_KEY"]
    E --> E1["GROQ_API_KEY"]
    F --> F1["AZURE_OPENAI_ENDPOINT"]
    F --> F2["AZURE_OPENAI_API_KEY"]
    F --> F3["AZURE_OPENAI_API_VERSION"]
```

### Framework Integration Flow

The following diagram shows how RagaAI Catalyst integrates with different frameworks through its tracer initialization process:

```mermaid
graph TD
    A["RagaAICatalyst"] --> B["init_tracing()"]
    B --> C["Tracer Object"]
    
    C --> D["LangChain Integration"]
    C --> E["LlamaIndex Integration"]
    C --> F["CrewAI Integration"]
    C --> G["LangGraph Integration"]
    C --> H["SmolAgents Integration"]
    C --> I["Haystack Integration"]
    
    D --> D1["trace_llm() Decorator"]
    D --> D2["trace_agent() Decorator"]
    D --> D3["trace_tool() Decorator"]
    
    E --> E1["LlamaIndex Callback Handlers"]
    
    F --> F1["CrewAI Agent Tracing"]
    F --> F2["CrewAI Task Tracing"]
    
    G --> G1["LangGraph Node Tracing"]
    G --> G2["LangGraph Edge Tracing"]
    
    H --> H1["SmolAgents Instrumentation"]
    
    I --> I1["Haystack Pipeline Tracing"]
    I --> I2["Haystack Component Tracing"]
```

Sources: [tests/README.md:20-57](), [tests/examples/llamaindex_examples/legal_research_rag/legal_rag.py:35](), [tests/examples/smolagents/most_upvoted_paper/most_upvoted_paper.py:41](), [tests/examples/haystack/news_fetching/news_fetching.py:37]()

## Environment Variable Configuration

RagaAI Catalyst uses various environment variables for configuration. Here's a complete list of commonly used variables:

| Category | Environment Variable | Description | Required |
|----------|---------------------|-------------|----------|
| **RagaAI Catalyst** | `RAGAAI_CATALYST_ACCESS_KEY` | Access key for RagaAI API | Yes |
| | `RAGAAI_CATALYST_SECRET_KEY` | Secret key for RagaAI API | Yes |
| | `RAGAAI_CATALYST_BASE_URL` | API endpoint URL | No (default: https://catalyst.raga.ai/api) |
| | `RAGAAI_PROJECT_NAME` | Project name for trace data | Yes |
| | `RAGAAI_DATASET_NAME` | Dataset name for trace data | Yes |
| **OpenAI** | `OPENAI_API_KEY` | API key for OpenAI | For OpenAI models |
| **Anthropic** | `ANTHROPIC_API_KEY` | API key for Anthropic | For Anthropic models |
| **Google** | `GOOGLE_API_KEY` | API key for Google AI | For Google models |
| | `GEMINI_API_KEY` | API key for Gemini models | For Gemini models |
| **Groq** | `GROQ_API_KEY` | API key for Groq | For Groq models |
| **Azure** | `AZURE_OPENAI_ENDPOINT` | Endpoint URL for Azure OpenAI | For Azure models |
| | `AZURE_OPENAI_API_KEY` | API key for Azure OpenAI | For Azure models |
| | `AZURE_OPENAI_API_VERSION` | API version for Azure OpenAI | For Azure models |
| **Google Vertex AI** | `PROJECT_NAME` | Google Cloud project name | For Vertex AI |
| | `LOCATION` | Google Cloud location | For Vertex AI |
| **Search Tools** | `TAVILY_API_KEY` | API key for Tavily search | For search tools |
| | `SERPERDEV_API_KEY` | API key for SerperDev search | For search tools |

Sources: [tests/README.md:20-57](), [.github/workflows/ci.yml:73-89]()

## Development Configuration

For contributors and developers working on RagaAI Catalyst, additional configuration is available.

### Code Style and Quality Tools

RagaAI Catalyst uses several tools for code quality:

- **Black**: Code formatting with a line length of 88 characters
- **isort**: Import sorting with Black compatibility
- **mypy**: Static type checking with strict settings
- **flake8**: Linting and code style checking
- **pytest**: Testing framework with coverage reporting

These tools can be configured via their respective configuration sections in `pyproject.toml`.

Sources: [pyproject.toml:79-107](), [.github/workflows/ci.yml:10-37]()

### Testing Configuration

The test suite uses pytest and requires proper environment setup:

```bash
# Run tests
pytest tests/ -v

# Run tests with coverage report
pytest tests/ -v --cov=ragaai_catalyst
```

Sources: [.github/workflows/ci.yml:71-99](), [tests/README.md:60-70]()

## Troubleshooting

Here are some common issues and their solutions:

1. **Authentication Errors**:
   - Verify that your access key and secret key are correct
   - Check that the base URL is properly configured

2. **Missing Environment Variables**:
   - Ensure all required environment variables are set
   - For testing, follow the setup in `tests/README.md`

3. **Installation Issues**:
   - Make sure you're using a compatible Python version (3.10-3.13.2)
   - Try upgrading pip before installation: `pip install --upgrade pip`

4. **Framework Integration Problems**:
   - Verify you're using compatible versions of frameworks
   - Ensure the correct tracer type is selected for your framework

Sources: [tests/README.md:20-57](), [.github/workflows/ci.yml:51-70]()