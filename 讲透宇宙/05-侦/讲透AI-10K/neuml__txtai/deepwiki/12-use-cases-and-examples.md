<!-- source: DeepWiki mcp.deepwiki.com · repo neuml/txtai · page 12 Use Cases and Examples · fetched 2026-11-19 -->

# Use Cases and Examples

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.pre-commit-config.yaml](.pre-commit-config.yaml)
- [.pylintrc](.pylintrc)
- [LICENSE](LICENSE)
- [examples/baseball.py](examples/baseball.py)
- [examples/images.py](examples/images.py)
- [examples/similarity.py](examples/similarity.py)
- [examples/wiki.py](examples/wiki.py)
- [examples/workflows.py](examples/workflows.py)
- [pyproject.toml](pyproject.toml)
- [src/python/txtai/embeddings/index/__init__.py](src/python/txtai/embeddings/index/__init__.py)
- [src/python/txtai/models/pooling/__init__.py](src/python/txtai/models/pooling/__init__.py)

</details>



This page provides practical examples and implementation patterns for common txtai use cases. It demonstrates how to combine the core components (Embeddings, Pipelines, Workflows, and Agents) to build real-world AI applications. Each section includes code patterns with references to working examples in the repository.

For detailed configuration of individual components, see:
- [Embeddings Database Deep Dive](#3) for vector search configuration
- [LLM and RAG Pipelines](#4) for text generation details
- [Workflow System](#6) for task orchestration patterns
- [Agent System](#7) for autonomous problem solving

Over 70 [example notebooks](https://github.com/neuml/txtai/tree/master/examples) demonstrate these patterns in depth. This page highlights the most common patterns and their implementations.

---

## Use Case Architecture

The following diagram bridges the high-level use cases to the specific code entities that implement them.

### System Mapping Diagram
```mermaid
graph TB
    subgraph "Use Cases"
        UC1["Semantic Search<br/>Find similar content"]
        UC2["Question Answering<br/>Extract information"]
        UC3["RAG Applications<br/>Grounded generation"]
        UC4["Data Processing<br/>Transform & extract"]
        UC5["Autonomous Agents<br/>Multi-step reasoning"]
    end
    
    subgraph "Code Entity Space"
        Embeddings["txtai.embeddings.Embeddings"]
        LLM["txtai.pipeline.LLM"]
        RAG["txtai.pipeline.RAG"]
        Workflow["txtai.workflow.Workflow"]
        Agent["txtai.agent.Agent"]
        
        subgraph "Supporting Logic"
            Pipelines["txtai.pipeline.base.Pipeline"]
            Tasks["txtai.workflow.task.base.Task"]
            Tools["txtai.agent.tool.base.Tool"]
        end
    end
    
    UC1 --> Embeddings
    UC2 --> Embeddings
    UC2 --> Pipelines
    UC3 --> RAG
    UC3 --> Embeddings
    UC3 --> LLM
    UC4 --> Workflow
    UC4 --> Pipelines
    UC4 --> Tasks
    UC5 --> Agent
    UC5 --> Tools
    Agent --> Embeddings
    Agent --> Workflow
    Agent --> Pipelines
    RAG --> Embeddings
    RAG --> LLM
    Workflow --> Pipelines
```
**Sources:** [src/python/txtai/embeddings/base.py:25-50](), [src/python/txtai/pipeline/llm/llm.py:12-30](), [src/python/txtai/workflow/base.py:15-35](), [src/python/txtai/agent/base.py:18-40]()

---

## Semantic Search Examples

Semantic search finds similar content using vector embeddings rather than keyword matching. The `Embeddings` class provides the core functionality for indexing and querying.

### Implementation Pattern: Similarity vs. Search
The framework provides two primary ways to find similarity: immediate comparison via `similarity()` or persistent indexing via `index()`.

[examples/similarity.py:20-54]() demonstrates a basic similarity search:
```python
from txtai.embeddings import Embeddings

# Create embeddings model
embeddings = Embeddings({"path": "sentence-transformers/nli-mpnet-base-v2"})

# Get index of best section that matches query without persistent indexing
uid = embeddings.similarity(query, data)[0][0]
```

For large datasets, the persistent indexing pattern is used. [examples/baseball.py:114-130]() shows how to index structured statistics:
```python
def index(self):
    # Build data dictionary and transform to vectors
    vectors = {f'{row["yearID"]}{row["playerID"]}': self.transform(row) for _, row in self.stats.iterrows()}
    
    # Initialize and index
    embeddings = Embeddings({"transform": Stats.transform})
    embeddings.index((uid, vectors[uid], None) for uid in vectors)
    return embeddings
```

For details, see [Semantic Search](#12.1).

**Sources:** [examples/similarity.py:20-54](), [examples/baseball.py:114-130](), [src/python/txtai/embeddings/base.py:465-515]()

---

## RAG Application Patterns

Retrieval Augmented Generation (RAG) constrains LLM outputs using a knowledge base as context. The `RAG` pipeline combines embeddings search with LLM generation.

### RAG Component Interaction
```mermaid
graph LR
    User["User Query"] --> RAG_Pipe["txtai.pipeline.RAG"]
    RAG_Pipe --> Search["Embeddings.search()"]
    Search --> Context["Context Builder"]
    Context --> LLM_Gen["LLM Pipeline"]
    LLM_Gen --> Answer["Grounded Answer"]
```

The built-in `RAG` pipeline class automates the retrieval, prompting, and generation stages. It can be configured with various LLM backends including Hugging Face, llama.cpp, and LiteLLM.

For details, see [RAG Applications](#12.2).

**Sources:** [src/python/txtai/pipeline/llm/rag.py:14-45](), [src/python/txtai/pipeline/llm/llm.py:12-50]()

---

## Workflow Examples

Workflows chain pipelines together for deterministic data processing. The `Workflow` class executes a sequence of `Task` objects, supporting streaming and batch processing.

### Workflow Orchestration
[examples/workflows.py:104-144]() shows how a workflow is integrated into a Streamlit application:
```python
def build(self, name, config):
    # Create application from YAML config
    self.application = txtai.app.Application(config)

def run(self, data):
    # Process workflow results via streaming generator
    for result in self.application.workflow(self.name, data):
        st.write(result)
```

Common patterns include:
- **Transcription Workflows:** Combining `Transcription` and `Summary` pipelines. [examples/wiki.py:25-50]() shows a similar pattern using the `Summary` pipeline to process Wikipedia extracts.
- **Data Transformation:** Using `Textractor` to convert documents to text before indexing.

For details, see [Workflow Automation](#12.3).

**Sources:** [examples/workflows.py:104-144](), [examples/wiki.py:25-50](), [src/python/txtai/workflow/base.py:75-120]()

---

## Agent Examples

Agents autonomously solve problems by selecting and executing tools. The `Agent` class iteratively plans, executes, and evaluates until the goal is achieved.

### Agent-Tool Relationship
```mermaid
graph TD
    Agent["txtai.agent.Agent"] --> Plan["Execution Loop"]
    Plan --> ToolChoice["Tool Selection"]
    ToolChoice --> ETool["EmbeddingsTool"]
    ToolChoice --> PTool["PipelineTool"]
    ToolChoice --> WTool["WorkflowTool"]
    ETool --> Embeddings["txtai.Embeddings"]
    PTool --> Pipeline["txtai.Pipeline"]
    WTool --> Workflow["txtai.Workflow"]
```

Agents bridge the gap between deterministic workflows and flexible reasoning. They use a `ProcessFactory` to manage sub-processes and a `PipelineModel` to interface with the underlying LLM.

For details, see [Agent Applications](#12.4).

**Sources:** [src/python/txtai/agent/base.py:18-60](), [src/python/txtai/agent/factory.py:5-20]()

---

## Quick Reference

For specific use case details, see the following sub-pages:

- **[Semantic Search](#12.1)** — Examples of building semantic search applications with embeddings, including hybrid search, SQL filtering, and multimodal search (e.g., [examples/images.py]()).
- **[RAG Applications](#12.2)** — Examples of building RAG pipelines for question answering, graph-based RAG, and citation extraction.
- **[Workflow Automation](#12.3)** — Examples of data processing workflows, task automation, and scheduled execution.
- **[Agent Applications](#12.4)** — Examples of building autonomous agents for complex tasks, multi-agent collaboration, and tool integration.

**Sources:** [examples/images.py:19-52](), [examples/workflows.py:63-144](), [examples/similarity.py:15-54]()

---

