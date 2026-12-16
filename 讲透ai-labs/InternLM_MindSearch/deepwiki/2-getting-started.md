<!-- source: DeepWiki mcp.deepwiki.com · repo InternLM/MindSearch · page 2 Getting Started · fetched 2026-11-19 -->

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [requirements.txt](requirements.txt)

</details>



This guide provides comprehensive instructions for setting up and running MindSearch, a framework that mimics human minds in performing web searches using AI agents. You'll learn how to install, configure, and deploy MindSearch with various language models and search engines.

For detailed information about the system architecture, see [Architecture](#1.1). For specific configuration options, see [Configuration](#2.2).

## System Requirements

MindSearch requires Python 3.8+ and has several dependencies, including FastAPI, language model libraries, and search engine integrations. If using the React frontend, Node.js and npm are also required.

```mermaid
graph TD
    subgraph "System Requirements"
        Python["Python 3.8+"]
        Deps["Python Dependencies"]
        Node["Node.js & npm"]
        subgraph "Optional Requirements"
            APIKeys["Search Engine API Keys"]
            DockerEnv["Docker Environment"]
        end
    end
    
    Python --> Deps
    Deps --> LLM["Language Model Access"]
    Deps --> WebSearch["Web Search Libraries"]
    Node --> ReactFrontend["React Frontend"]
```

Sources: [requirements.txt:1-17]()

## Installation Process

### 1. Clone Repository and Install Dependencies

Begin by cloning the MindSearch repository and installing the required dependencies:

```bash
git clone https://github.com/InternLM/MindSearch
cd MindSearch
pip install -r requirements.txt
```

The installation includes key dependencies such as:
- `lagent`: For LLM agent functionality
- `fastapi`: For the backend server
- Search engine libraries (e.g., `duckduckgo_search`)
- Frontend libraries (e.g., `gradio`, `streamlit`)

Sources: [README.md:29-33](), [requirements.txt:1-17]()

### 2. Environment Setup

MindSearch requires configuration through environment variables. Rename the provided example file and customize it:

```bash
mv .env.example .env
# Edit the .env file with your configuration
```

The `.env` file should include:
- API keys for search engines
- Model configurations
- Other environment-specific settings

Sources: [README.md:37-42]()

## Configuration

### Language Model Configuration

MindSearch supports multiple language models with different configurations:

| Model Format | Description | Requirements |
|--------------|-------------|--------------|
| `internlm_server` | InternLM2.5-7b-chat with local server | Local InternLM server |
| `gpt4` | OpenAI's GPT-4 model | OpenAI API key |
| Others | Custom model formats | See `mindsearch/agent/models.py` |

### Search Engine Configuration

Multiple search engines are supported:

| Search Engine | API Key Environment Variable |
|---------------|------------------------------|
| DuckDuckGoSearch | No API key required |
| BingSearch | `WEB_SEARCH_API_KEY` |
| BraveSearch | `WEB_SEARCH_API_KEY` |
| GoogleSearch (Serper) | `WEB_SEARCH_API_KEY` |
| TencentSearch | `TENCENT_SEARCH_SECRET_ID` and `TENCENT_SEARCH_SECRET_KEY` |

```mermaid
graph LR
    subgraph "Configuration Components"
        ENV["Environment Variables (.env)"]
        ENV --> ModelConfig["Language Model Configuration"]
        ENV --> SearchConfig["Search Engine Configuration"]
        ENV --> SystemConfig["System Configuration"]
    end
    
    subgraph "Language Models"
        ModelConfig --> InternLM["internlm_server"]
        ModelConfig --> GPT4["gpt4"]
        ModelConfig --> CustomModels["Custom Models"]
    end
    
    subgraph "Search Engines"
        SearchConfig --> DDG["DuckDuckGoSearch"]
        SearchConfig --> Bing["BingSearch"]
        SearchConfig --> Brave["BraveSearch"]
        SearchConfig --> Google["GoogleSearch"]
        SearchConfig --> Tencent["TencentSearch"]
    end
```

Sources: [README.md:52-64](), [README.md:110-128]()

## Running MindSearch

### Setting Up the Backend

Start the FastAPI server with your desired configuration:

```bash
python -m mindsearch.app --lang en --model_format internlm_server --search_engine DuckDuckGoSearch --asy
```

Key parameters:
- `--lang`: Language mode (`en` for English, `cn` for Chinese)
- `--model_format`: LLM format (e.g., `internlm_server`, `gpt4`)
- `--search_engine`: Web search provider
- `--asy`: Enable asynchronous agent mode

```mermaid
flowchart TD
    Start["Start Backend"] --> Config["Configure Backend Parameters"]
    Config --> ModelSelect["Select Language Model"]
    Config --> SearchSelect["Select Search Engine"]
    Config --> LangSelect["Select Language"]
    Config --> AsyncSelect["Enable/Disable Asynchronous Mode"]
    ModelSelect & SearchSelect & LangSelect & AsyncSelect --> Launch["Launch FastAPI Server"]
    Launch --> Ready["Backend Ready"]
```

Sources: [README.md:46-66]()

### Setting Up Frontends

MindSearch offers multiple frontend options:

#### 1. React Frontend

```bash
# Configure backend URL for Vite proxy
HOST="127.0.0.1"  # modify as needed
PORT=8002
sed -i -r "s/target:\s*\"\"/target: \"${HOST}:${PORT}\"/" frontend/React/vite.config.ts

# Install dependencies and start
cd frontend/React
npm install
npm start
```

#### 2. Gradio Frontend

```bash
python frontend/mindsearch_gradio.py
```

#### 3. Streamlit Frontend

```bash
streamlit run frontend/mindsearch_streamlit.py
```

#### 4. Terminal Interface (for debugging)

```bash
python -m mindsearch.terminal
```

```mermaid
graph TD
    Backend["mindsearch.app\nFastAPI Backend"]
    
    subgraph "Frontend Options"
        React["React Frontend\n(npm start)"]
        Gradio["Gradio Frontend\n(mindsearch_gradio.py)"]
        Streamlit["Streamlit Frontend\n(mindsearch_streamlit.py)"]
        Terminal["Terminal Interface\n(mindsearch.terminal)"]
    end
    
    Backend --> React
    Backend --> Gradio
    Backend --> Streamlit
    Backend --> Terminal
```

Sources: [README.md:67-108](), [README.md:142-144]()

## System Workflow

The MindSearch system follows this general workflow for processing queries:

```mermaid
sequenceDiagram
    participant User
    participant Frontend as "Frontend Interface"
    participant Backend as "mindsearch.app"
    participant Agent as "MindSearch Agent"
    participant LLM as "Language Model"
    participant Search as "Web Search Engine"
    
    User->>Frontend: Submit Query
    Frontend->>Backend: Send HTTP Request
    Backend->>Agent: Process Query
    
    loop Search Process
        Agent->>LLM: Generate Search Strategy
        LLM-->>Agent: Search Strategy
        Agent->>Search: Execute Web Search
        Search-->>Agent: Search Results
        Agent->>LLM: Process Results
        LLM-->>Agent: Updated Understanding
    end
    
    Agent->>Backend: Return Final Answer
    Backend->>Frontend: Stream Response (SSE)
    Frontend->>User: Display Results
```

## Direct Backend Usage

For users who prefer to interact with the backend directly without a frontend:

```bash
python backend_example.py
```

This script demonstrates how to send queries to the backend and process responses programmatically.

Sources: [README.md:132-138]()

## Next Steps

Once you have MindSearch set up and running, you can:

1. Explore different language models and search engines by modifying the configuration
2. Try different frontend interfaces to find the one that best fits your needs
3. Check out [Quick Start Examples](#2.3) for sample queries and use cases

For troubleshooting common issues, refer to the [Troubleshooting](#7) section.

---

