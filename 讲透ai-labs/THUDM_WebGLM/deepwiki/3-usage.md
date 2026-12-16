<!-- source: DeepWiki mcp.deepwiki.com · repo THUDM/WebGLM · page 3 Usage · fetched 2026-11-19 -->

# Usage

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [README_zh.md](README_zh.md)
- [arguments.py](arguments.py)

</details>



This page provides comprehensive instructions for using the WebGLM system. It covers both the command-line interface and web service options, along with the configuration parameters and environment setup required to run WebGLM effectively. For installation instructions, see [Installation and Setup](#1.2).

## WebGLM Usage Overview

WebGLM is a web-enhanced question answering system that integrates web search capabilities with a pre-trained language model. The system can be used through two primary interfaces:

1. Command Line Interface (CLI) - For terminal-based interaction
2. Web Service - For browser-based interaction through a user interface

### System Architecture from Usage Perspective

The following diagram illustrates the main components that users interact with when using WebGLM:

```mermaid
graph TD
    subgraph "User Interface Layer"
        CLI["cli_demo.py<br>(Command Line Interface)"]
        Web["web_demo.py<br>(Web Service)"]
    end
    
    subgraph "Core WebGLM System"
        WebGLM["WebGLM Class<br>(High-level QA System)"]
        ReferenceRetriever["ReferenceRetriever Class<br>(Web Content Retrieval)"]
        Generator["Generator Class<br>(Text Generation)"]
    end
    
    subgraph "Search Components"
        SearcherInterface["SearcherInterface<br>(Abstract Search API)"]
        SerpAPISearcher["SerpAPISearcher Class<br>(SerpAPI Implementation)"]
        BingSearcher["BingSearcher Class<br>(Bing Implementation)"]
    end
    
    CLI --> WebGLM
    Web --> WebGLM
    
    WebGLM --> ReferenceRetriever
    WebGLM --> Generator
    
    ReferenceRetriever --> SearcherInterface
    SearcherInterface <-- "implements" --> SerpAPISearcher
    SearcherInterface <-- "implements" --> BingSearcher
```

Sources: [README.md:48-66]()

## Environment Setup Required for Usage

Before using WebGLM, you need to set up certain environment variables and API keys:

1. **SerpAPI Key** - Required if using SerpAPI for web searches
2. **Retriever Checkpoint** - Need to be downloaded and its path set as an environment variable

### Prepare SerpAPI Key

For web searching capabilities, WebGLM uses either SerpAPI or Bing. If using SerpAPI:

```bash
export SERPAPI_KEY="YOUR_KEY"
```

If you prefer not to use SerpAPI, you can use Bing search by adding the `--searcher bing` flag when running WebGLM.

Sources: [README.md:89-99]()

### Prepare Retriever Checkpoint

After downloading the retriever checkpoint (see [Installation and Setup](#1.2)), set the environment variable:

```bash
export WEBGLM_RETRIEVER_CKPT=./download/retriever-pretrained-checkpoint
```

Sources: [README.md:100-102]()

## Command Line Interface

WebGLM's CLI provides a terminal-based interface for interacting with the system. The basic command syntax is:

```bash
python cli_demo.py [options]
```

### CLI Options

The following table shows the main command-line options available:

| Option | Description | Default |
|--------|-------------|---------|
| `-w, --webglm_ckpt_path` | Path to WebGLM checkpoint | `THUDM/WebGLM` |
| `-r, --retriever_ckpt_path` | Path to retriever checkpoint | `$WEBGLM_RETRIEVER_CKPT` |
| `-d, --device` | Device to run the model | `cuda` |
| `-b, --filter_max_batch_size` | Max batch size for retriever | `50` |
| `-s, --serpapi_key` | SerpAPI key | `$SERPAPI_KEY` |
| `--searcher` | Search engine to use (serpapi or bing) | `serpapi` |

Sources: [arguments.py:3-16](), [README.md:124-141]()

### Command Line Examples

The following examples demonstrate common usage patterns for the CLI:

**Using WebGLM-10B model (default):**
```bash
python cli_demo.py
```

**Using WebGLM-2B model:**
```bash
python cli_demo.py -w THUDM/WebGLM-2B
```

**Using Bing search instead of SerpAPI:**
```bash
python cli_demo.py --searcher bing
```

**Combining options:**
```bash
python cli_demo.py -w THUDM/WebGLM-2B --searcher bing -d cuda:0
```

Sources: [README.md:124-141]()

### CLI Interaction Flow

The following diagram illustrates the interaction flow when using the CLI:

```mermaid
sequenceDiagram
    actor User
    participant CLI as "cli_demo.py"
    participant System as "WebGLM System"
    participant Searcher as "SearcherInterface"
    participant LLM as "Generator Model"
    
    User->>CLI: "python cli_demo.py [options]"
    CLI->>System: "Initialize WebGLM"
    System->>Searcher: "Configure search engine"
    System->>LLM: "Load language model"
    Note over System: "System ready for queries"
    
    User->>CLI: "Enter question"
    CLI->>System: "Process question"
    System->>Searcher: "search(query)"
    Searcher-->>System: "Return search results"
    System->>LLM: "Generate response with context"
    LLM-->>System: "Return generated text"
    System-->>CLI: "Format response"
    CLI-->>User: "Display answer"
```

Sources: [README.md:124-141]()

## Web Service

WebGLM can also be run as a web service, providing a browser-based interface. The command syntax is similar to the CLI:

```bash
python web_demo.py [options]
```

### Web Service Options

The web service accepts the same command-line options as the CLI. The most common usage is:

```bash
python web_demo.py -w THUDM/WebGLM-2B --searcher bing
```

This starts a web server that you can access through your browser.

Sources: [README.md:143-150]()

### Web Service Architecture

The following diagram illustrates the connection between command-line arguments and system components when starting the web service:

```mermaid
graph TD
    subgraph "Command Line Arguments" 
        WebGLMCkpt["-w, --webglm_ckpt_path"]
        RetrieverCkpt["-r, --retriever_ckpt_path"]
        Device["-d, --device"]
        BatchSize["-b, --filter_max_batch_size"]
        SerpAPIKey["-s, --serpapi_key"]
        Searcher["--searcher"]
    end
    
    subgraph "System Components"
        WebDemo["web_demo.py"]
        WebGLM["WebGLM Class"]
        ReferenceRetriever["ReferenceRetriever Class"]
        FilterComponent["ReferenceFilter Class"]
        SearchComponent["SerpAPISearcher/BingSearcher"]
    end
    
    WebGLMCkpt --> WebGLM
    RetrieverCkpt --> ReferenceRetriever
    Device --> WebGLM
    BatchSize --> FilterComponent
    SerpAPIKey --> SearchComponent
    Searcher --> SearchComponent
    
    WebDemo --> WebGLM
```

Sources: [arguments.py:3-16](), [README.md:143-150]()

## Common Usage Patterns

WebGLM can answer a wide variety of questions, including:

1. **Factual questions** - Questions about facts, events, or general knowledge
2. **Opinion-based questions** - Questions seeking perspectives on topics
3. **Technical questions** - Questions about technology, science, or specialized fields
4. **Advice-seeking questions** - Questions asking for suggestions or recommendations

### Example Usage Flow

```mermaid
graph TD
    Start["Start WebGLM<br>(CLI or Web)"] --> Query["Enter Query/Question"]
    Query --> Search["System searches web<br>for relevant information"]
    Search --> Generate["System generates answer<br>using retrieved context"]
    Generate --> Display["System displays answer<br>with cited sources"]
    Display --> NextQuery["Ask another question<br>or exit"]
    NextQuery --> |"New question"| Query
    NextQuery --> |"Exit"| End["End session"]
```

Sources: [README.md:198-254]()

## Troubleshooting

Here are some common issues and their solutions:

| Issue | Solution |
|-------|----------|
| Missing SerpAPI key | Set the `SERPAPI_KEY` environment variable or use `--searcher bing` |
| Missing retriever checkpoint | Download the checkpoint and set `WEBGLM_RETRIEVER_CKPT` |
| Insufficient memory | Use WebGLM-2B model instead of WebGLM-10B |
| Slow performance | Use a smaller batch size with `-b` option |

Sources: [README.md:89-102](), [arguments.py:3-16]()

## Advanced Command Line Arguments

For more advanced use cases, WebGLM supports additional arguments for evaluation and benchmarking:

| Option | Description |
|--------|-------------|
| `-t, --task` | Evaluate task (nq_open, web_questions, triviaqa) |
| `-p, --evaluate_task_data_path` | Data path for evaluation task |

Sources: [arguments.py:18-24]()

For information about training WebGLM components, see [Training](#4).

---

