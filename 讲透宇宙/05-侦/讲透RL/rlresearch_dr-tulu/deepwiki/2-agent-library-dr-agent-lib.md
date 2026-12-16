<!-- source: DeepWiki mcp.deepwiki.com · repo rlresearch/dr-tulu · page 2 Agent Library (dr-agent-lib) · fetched 2026-11-13 -->

# Agent Library (dr-agent-lib)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [agent/README.md](agent/README.md)
- [agent/pyproject.toml](agent/pyproject.toml)
- [agent/scripts/auto_search.sh](agent/scripts/auto_search.sh)
- [agent/workflows/auto_search_sft-oai.yaml](agent/workflows/auto_search_sft-oai.yaml)

</details>



## Purpose and Scope

The Agent Library (`dr-agent-lib`) is a Python framework for building and evaluating deep research agents that perform complex information retrieval tasks using tool-calling capabilities. It provides the inference infrastructure for the DR-Tulu system, enabling models to interact with external tools (web search, browsing, code execution) through a unified MCP (Model Context Protocol) backend.

This page provides an architectural overview of the agent library's components and their interactions. For detailed information on specific subsystems, see:
- Installation and setup procedures: [Installation and Configuration](#2.1)
- Workflow and agent implementation details: [Workflows and Agents](#2.2)
- Tool system architecture: [MCP Backend and Tool System](#2.3)
- Dataset loading and management: [Dataset Management](#2.4)
- Evaluation procedures and metrics: [Evaluation Framework](#2.5)

The agent library serves three primary use cases:
1. **Development**: Building and testing new agent workflows and tool integrations
2. **Evaluation**: Running systematic benchmarks across multiple datasets
3. **Deployment**: Serving interactive research agents in production

**Sources:** [agent/README.md:1-9]()

## System Architecture

The agent library follows a multi-layer architecture with clear separation between infrastructure services, workflow orchestration, and agent execution.

```mermaid
graph TB
    subgraph "Infrastructure Layer"
        VLLM["vLLM Servers<br/>(Ports 30001-30003)"]
        MCP["MCP Server<br/>(Port 8000)<br/>dr_agent.mcp_backend.main"]
        Cache["Disk Cache<br/>(.cache-hostname/)"]
    end
    
    subgraph "Configuration Layer"
        YAML["YAML Config Files<br/>(workflows/*.yaml)"]
        ENV["Environment Variables<br/>(API Keys)"]
        CLI["CLI Arguments<br/>(--config-overrides)"]
    end
    
    subgraph "Workflow Layer"
        BaseWorkflow["BaseWorkflow<br/>(dr_agent.workflows.base)"]
        AutoSearch["auto_search_sft.py<br/>AutoReasonSearchWorkflow"]
        LaunchChat["launch_chat.py<br/>Interactive Interface"]
    end
    
    subgraph "Agent Layer"
        SearchAgent["SearchAgent<br/>Query Generation"]
        BrowseAgent["BrowseAgent<br/>Content Extraction"]
        AnswerAgent["AnswerAgent<br/>Response Synthesis"]
    end
    
    subgraph "Tool Layer"
        ToolProxy["ToolProxy<br/>(dr_agent.tools.proxy)"]
        SearchTool["SearchTool<br/>(serper/semantic_scholar)"]
        BrowseTool["BrowseTool<br/>(jina/crawl4ai)"]
        SnippetTool["SnippetTool<br/>(Content Extraction)"]
    end
    
    subgraph "Dataset Layer"
        LoadDataset["load_dataset.py<br/>Unified Interface"]
        Benchmarks["11+ Benchmark Datasets<br/>(HuggingFace/Local)"]
    end
    
    subgraph "Evaluation Layer"
        EvaluatePy["evaluate.py<br/>Metric Computation"]
        Metrics["RACE/FACT/F1/EM/Coverage"]
    end
    
    YAML --> BaseWorkflow
    ENV --> BaseWorkflow
    CLI --> BaseWorkflow
    
    BaseWorkflow --> AutoSearch
    BaseWorkflow --> LaunchChat
    
    AutoSearch --> SearchAgent
    AutoSearch --> BrowseAgent
    AutoSearch --> AnswerAgent
    
    SearchAgent --> ToolProxy
    BrowseAgent --> ToolProxy
    
    ToolProxy --> MCP
    MCP --> SearchTool
    MCP --> BrowseTool
    MCP --> SnippetTool
    
    SearchTool --> Cache
    BrowseTool --> Cache
    
    SearchAgent --> VLLM
    BrowseAgent --> VLLM
    AnswerAgent --> VLLM
    
    LoadDataset --> Benchmarks
    LoadDataset --> AutoSearch
    
    AutoSearch --> EvaluatePy
    EvaluatePy --> Metrics
```

**Key architectural principles:**

1. **Service-Oriented**: Infrastructure services (vLLM, MCP) run independently and are shared across workflows
2. **Configuration-Driven**: YAML files define workflow behavior with runtime overrides via CLI/environment
3. **Modular Agent Design**: Specialized agents (Search, Browse, Answer) compose to solve complex tasks
4. **Unified Tool Interface**: MCP server provides consistent API for all external tool calls
5. **Extensible Evaluation**: Standardized dataset loading and metric computation enable easy benchmark addition

**Sources:** [agent/README.md:3-9](), [agent/README.md:36-62](), [agent/scripts/auto_search.sh:1-9]()

## Core Components

### Infrastructure Services

The agent library depends on two critical services that must be running before workflow execution:

| Service | Component | Default Port | Purpose |
|---------|-----------|--------------|---------|
| MCP Server | `dr_agent.mcp_backend.main` | 8000 | Unified tool backend for search, browse, and snippet operations |
| vLLM Server (Search) | `vllm serve` | 30001 | Inference server for search agent (e.g., DR-Tulu-8B) |
| vLLM Server (Browse) | `vllm serve` | 30002-30003 | Optional inference server for browse agent (e.g., Qwen3-8B) |

The MCP server is launched with:
```bash
MCP_CACHE_DIR=".cache-$(hostname)" python -m dr_agent.mcp_backend.main --port 8000
```

This creates a hostname-specific cache directory to avoid conflicts in shared environments. The cache stores tool call results using `diskcache` for efficient reuse across runs.

vLLM servers are launched with model-specific configurations:
```bash
CUDA_VISIBLE_DEVICES=0 vllm serve rl-research/DR-Tulu-8B --dtype auto --port 30001 --max-model-len 40960
```

The `launch_chat.py` script includes automatic service discovery and launching capabilities, checking for service availability and starting them if needed.

**Sources:** [agent/README.md:36-50](), [agent/README.md:64-111]()

### Workflow System

The workflow system provides the orchestration layer for agent execution, handling configuration management, dataset loading, parallel execution, and result serialization.

```mermaid
graph TB
    subgraph "Workflow Execution Flow"
        Entry["Entry Point<br/>(auto_search_sft.py<br/>generate-dataset)"]
        Config["Configuration Merge<br/>BaseWorkflow.__init__"]
        Dataset["Dataset Loading<br/>load_dataset()"]
        Parallel["Parallel Execution<br/>BaseWorkflow.map()"]
        Process["Process Single Example<br/>AutoReasonSearchWorkflow.run()"]
        Output["Output Serialization<br/>EvalOutput → JSONL"]
    end
    
    subgraph "Agent Orchestration"
        SearchPhase["Search Phase<br/>SearchAgent.run()"]
        BrowsePhase["Browse Phase<br/>BrowseAgent.run()"]
        AnswerPhase["Answer Phase<br/>AnswerAgent.run()"]
    end
    
    Entry --> Config
    Config --> Dataset
    Dataset --> Parallel
    Parallel --> Process
    
    Process --> SearchPhase
    SearchPhase --> BrowsePhase
    BrowsePhase --> AnswerPhase
    AnswerPhase --> Output
    
    Output -.->|Next Example| Parallel
```

**BaseWorkflow** (`dr_agent.workflows.base`):
- Abstract base class providing common functionality for all workflows
- Configuration merging: YAML defaults → CLI overrides → environment variables
- Parallel execution with semaphore-based concurrency control
- Dataset sharding for multi-worker distributed evaluation
- Automatic result merging from multiple workers

**AutoReasonSearchWorkflow** (`workflows/auto_search_sft.py`):
- Concrete implementation for search-based research tasks
- Orchestrates SearchAgent, BrowseAgent, and AnswerAgent in sequence
- Processes tool call history into structured citations
- Generates bibliography from search results and browsed pages

The workflow can be invoked via command-line:
```bash
python workflows/auto_search_sft.py \
    generate-dataset healthbench \
    --num-examples final_run \
    --max-concurrent 20 \
    --config workflows/auto_search_sft.yaml \
    --config-overrides "use_browse_agent=true,search_agent_max_tool_calls=10"
```

**Sources:** [agent/scripts/auto_search.sh:20-33]()

### Agent Types

The library defines three specialized agent types, each responsible for a distinct phase of the research process:

| Agent | Model | Max Tool Calls | Primary Function |
|-------|-------|----------------|------------------|
| **SearchAgent** | DR-Tulu-8B (configurable) | 10 (default) | Generate search queries and reason over results |
| **BrowseAgent** | Qwen3-8B (configurable) | 5-10 | Fetch and summarize web page content |
| **AnswerAgent** | DR-Tulu-8B (configurable) | 0 | Synthesize final response from search history |

**SearchAgent workflow:**
1. Receives research question as initial prompt
2. Generates tool calls (search queries) using the configured LLM
3. Executes tool calls via MCP server's `ToolProxy`
4. Processes tool results and continues reasoning
5. Repeats until max tool calls reached or agent signals completion
6. Returns search history and preliminary answer

**BrowseAgent workflow:**
1. Receives URLs from SearchAgent's results
2. Issues browse tool calls to MCP server
3. Receives cleaned, formatted webpage content
4. Summarizes content using LLM
5. Returns summarized information to SearchAgent

**AnswerAgent workflow:**
1. Receives complete search history with tool results
2. Synthesizes final answer without additional tool calls
3. Formats response according to task requirements
4. Returns structured output with citations

Each agent uses a tool-calling format defined by `tool_parser` (e.g., `v20250824`) that specifies how the LLM should structure tool call requests and how results are formatted back into the conversation.

**Sources:** [agent/workflows/auto_search_sft-oai.yaml:1-25]()

## Configuration System

The agent library uses a three-tier configuration hierarchy, allowing flexible override of defaults:

```mermaid
graph LR
    YAML["YAML Base Config<br/>workflows/*.yaml<br/>(Lowest Priority)"]
    CLI["CLI Overrides<br/>--config-overrides<br/>(Medium Priority)"]
    ENV["Environment Variables<br/>OPENAI_API_KEY, etc.<br/>(Highest Priority)"]
    
    Final["Final Configuration<br/>BaseWorkflow"]
    
    YAML --> Final
    CLI --> Final
    ENV --> Final
```

### Configuration Files

YAML configuration files define default parameters for workflow execution. Example structure from `workflows/auto_search_sft-oai.yaml`:

```yaml
tool_parser: "v20250824"

# Search Agent Configuration
search_agent_model_name: "gpt-4.1-2025-04-14"
search_agent_api_key: ${oc.env:OPENAI_API_KEY}
search_agent_max_tokens: 32000
search_agent_temperature: 1
search_agent_max_tool_calls: 5

# Browse Agent Configuration
use_browse_agent: false
browse_agent_model_name: "gpt-4.1-2025-04-14"
browse_agent_max_tokens: 32000

# Tool Configuration
number_documents_to_search: 10
search_timeout: 60
browse_tool_name: "jina"
browse_timeout: 60
browse_max_pages_to_fetch: 10
browse_context_char_length: 6000
```

### CLI Override Syntax

Parameters can be overridden at runtime using the `--config-overrides` flag:
```bash
--config-overrides "use_browse_agent=true,search_agent_max_tool_calls=10,browse_tool_name=jina"
```

### Environment Variables

Sensitive credentials are injected via environment variables:
- `S2_API_KEY`: Semantic Scholar API key
- `SERPER_API_KEY`: SERPER search API key
- `JINA_API_KEY`: JINA reader API key
- `OPENAI_API_KEY`: OpenAI API key (if using OpenAI models)

The configuration system uses OmegaConf for variable interpolation, allowing YAML files to reference environment variables with `${oc.env:VAR_NAME}` syntax.

**Sources:** [agent/README.md:23-32](), [agent/workflows/auto_search_sft-oai.yaml:1-25]()

## Tool System Architecture

The tool system provides a unified interface for agent-environment interactions through the MCP backend.

```mermaid
graph TB
    subgraph "Agent Space"
        Agent["Agent<br/>(SearchAgent/BrowseAgent)"]
        ToolCall["Tool Call Request<br/>(JSON format)"]
    end
    
    subgraph "Proxy Layer"
        ToolProxy["ToolProxy<br/>dr_agent.tools.proxy"]
        RequestQueue["Async Request Queue"]
    end
    
    subgraph "MCP Server (Port 8000)"
        MCPMain["FastMCP Server<br/>dr_agent.mcp_backend.main"]
        ToolRegistry["Tool Registry<br/>(@mcp.tool decorators)"]
        CacheLayer["Disk Cache<br/>(diskcache)"]
    end
    
    subgraph "Tool Implementations"
        SerperSearch["serper_search<br/>(Google Search)"]
        S2Search["semantic_scholar_search<br/>(Academic Papers)"]
        JinaBrowse["jina_browse<br/>(Web Page Reader)"]
        Crawl4AI["crawl4ai_browse<br/>(Local Crawler)"]
        GetSnippet["get_snippet_from_url<br/>(Content Extraction)"]
    end
    
    subgraph "External APIs"
        SERPER["SERPER API<br/>(serper.dev)"]
        S2API["Semantic Scholar API<br/>(semanticscholar.org)"]
        JINAAPI["JINA Reader API<br/>(jina.ai/reader)"]
    end
    
    Agent --> ToolCall
    ToolCall --> ToolProxy
    ToolProxy --> RequestQueue
    RequestQueue --> MCPMain
    
    MCPMain --> ToolRegistry
    ToolRegistry --> CacheLayer
    CacheLayer --> SerperSearch
    CacheLayer --> S2Search
    CacheLayer --> JinaBrowse
    CacheLayer --> Crawl4AI
    CacheLayer --> GetSnippet
    
    SerperSearch --> SERPER
    S2Search --> S2API
    JinaBrowse --> JINAAPI
    
    SERPER -.->|Results| CacheLayer
    S2API -.->|Results| CacheLayer
    JINAAPI -.->|Results| CacheLayer
    
    CacheLayer -.->|Formatted Results| ToolProxy
    ToolProxy -.->|Tool Response| Agent
```

### Tool Categories

**Search Tools:**
- `serper_search`: Google search via SERPER API, returns titles, URLs, snippets
- `semantic_scholar_search`: Academic paper search, returns papers with abstracts and citations

**Browse Tools:**
- `jina_browse`: Cloud-based webpage reader, converts HTML to clean markdown
- `crawl4ai_browse`: Local webpage crawler using Playwright, more control but requires setup

**Snippet Tools:**
- `get_snippet_from_url`: Extract specific content sections from URLs without full page fetch

### Caching Strategy

All tool calls are cached using `diskcache` with the following key structure:
- Search calls: Hashed query + search parameters
- Browse calls: URL + tool name + configuration
- Cache invalidation: Manual via cache directory deletion

Cache hits avoid API calls and reduce latency, critical for RL training where the same prompts may be sampled multiple times.

**Sources:** [agent/README.md:5-7](), [agent/pyproject.toml:30-55]()

## Dataset Management

The agent library provides a unified interface for loading and processing diverse benchmark datasets.

### Supported Datasets

| Dataset | Type | Examples | Metric | Source |
|---------|------|----------|--------|--------|
| **healthbench** | Long-form QA | ~100 | RACE, FACT | HuggingFace |
| **researchqa** | Long-form QA | 150 | Coverage, RACE | HuggingFace |
| **genetic_diseases_qa** | Domain-specific | ~50 | RACE, FACT | Local |
| **sqav2** (SQA-CS-V2) | Long-form QA | ~200 | RACE | HuggingFace |
| **deep_research_bench** | Long-form QA | ~200 | RACE | HuggingFace |
| **simpleqa** | Short-form QA | 4,326 | Exact Match, F1 | HuggingFace |
| **2wiki** | Multi-hop QA | ~13k | F1, Exact Match | HuggingFace |
| **webwalker** | Web navigation | Variable | Task completion | Custom |
| **dsqa** | Short-form QA | Variable | F1 | Custom |

### Loading Interface

The `load_dataset.py` module provides a standardized interface:

```python
from dr_agent.evaluation.data.load_dataset import load_dataset, DatasetConfig

config = DatasetConfig(
    name="healthbench",
    num_examples="final_run",  # or specific integer
    subset="default"
)

dataset = load_dataset(config)
# Returns list of dicts with keys: 'example_id', 'question', 'context', etc.
```

### Dataset Sharding

For multi-worker evaluation, datasets are automatically sharded:
- Worker ID and total workers specified via CLI
- `_shard_dataset_for_worker()` distributes examples evenly
- `_try_merge_worker_results()` combines JSONL outputs from all workers

**Sources:** [agent/README.md:130-136]()

## Execution Model

### Batch Evaluation

Batch evaluation processes entire datasets using the workflow system:

```bash
bash scripts/auto_search.sh
```

This script:
1. Launches MCP server (if not running)
2. Launches vLLM servers (if not running)
3. Iterates over benchmark datasets
4. Invokes `auto_search_sft.py generate-dataset` for each
5. Runs `evaluate.py` to compute metrics
6. Saves results to `eval_output/`

The workflow supports:
- **Concurrency control**: `--max-concurrent` limits parallel execution
- **Caching**: `--use-cache` enables result reuse
- **Resumption**: JSONL output allows interrupted runs to resume
- **Multi-worker**: `--worker-id` and `--num-workers` for distributed processing

### Interactive Execution

The `launch_chat.py` script provides an interactive chat interface:

```bash
uv run --extra vllm python scripts/launch_chat.py --model rl-research/DR-Tulu-8B
```

Features:
- **Auto-service launching**: Automatically checks and starts MCP/vLLM servers
- **Verbose mode**: `--verbose` shows detailed tool call information
- **GPU selection**: `--gpu-id` specifies which GPU to use
- **Custom configs**: `--config` specifies alternative YAML files

The interactive mode uses a slightly different prompt optimized for conversational use (stored in `dr_agent/shared_prompts/unified_tool_calling_cli.yaml`).

**Sources:** [agent/README.md:64-127](), [agent/scripts/auto_search.sh:1-34]()

## Output Format

### EvalOutput Structure

All workflow executions produce standardized JSONL output:

```python
@dataclass
class EvalOutput:
    example_id: str              # Unique identifier from dataset
    final_response: str          # Agent's answer
    full_traces: List[dict]      # Complete tool call history
    metadata: dict               # Additional info (timestamps, model, etc.)
```

### JSONL Schema

Each line in the output file contains:
```json
{
  "example_id": "healthbench_001",
  "final_response": "Based on the search results...",
  "full_traces": [
    {
      "role": "user",
      "content": "What are the symptoms of..."
    },
    {
      "role": "assistant",
      "tool_calls": [
        {
          "name": "serper_search",
          "arguments": {"query": "..."}
        }
      ]
    },
    {
      "role": "tool",
      "content": "Search results: ..."
    }
  ],
  "metadata": {
    "model": "DR-Tulu-8B",
    "timestamp": "2025-01-15T10:30:00",
    "num_tool_calls": 5
  }
}
```

This format enables:
- **Incremental saving**: Results written immediately after each example
- **Easy parsing**: Standard JSONL for downstream processing
- **Debugging**: Full trace information preserved for analysis
- **Metric computation**: `evaluate.py` reads JSONL and computes benchmark-specific metrics

**Sources:** [agent/scripts/auto_search.sh:20-33]()

## Dependencies

The agent library is distributed as a Python package with the following key dependencies:

| Category | Dependencies | Purpose |
|----------|-------------|---------|
| **Core** | `pydantic`, `omegaconf`, `pyyaml` | Configuration management and validation |
| **MCP** | `fastmcp` | Tool server implementation |
| **Caching** | `diskcache`, `tinydb` | Result caching and persistence |
| **HTTP** | `requests`, `aiohttp` | Synchronous and async HTTP requests |
| **LLM** | `litellm`, `cohere`, `transformers` | Multi-provider LLM client support |
| **Parsing** | `beautifulsoup4`, `lxml`, `pdfplumber` | Content extraction and cleaning |
| **Crawling** | `crawl4ai` | Local web page crawling |
| **ML** | `datasets`, `blobfile` | HuggingFace dataset loading |
| **Optional** | `vllm` | Local model serving (install with `--extra vllm`) |

Installation:
```bash
# Basic installation
uv pip install -e .

# With vLLM support
uv pip install -e ".[vllm]"

# From PyPI
uv pip install dr-agent
```

**Sources:** [agent/pyproject.toml:30-69](), [agent/README.md:14-19]()

---

