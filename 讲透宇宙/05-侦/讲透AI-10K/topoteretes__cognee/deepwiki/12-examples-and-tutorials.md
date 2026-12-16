<!-- source: DeepWiki mcp.deepwiki.com · repo topoteretes/cognee · page 12 Examples and Tutorials · fetched 2026-11-19 -->

# Examples and Tutorials

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cognee/memify_pipelines/consolidate_entity_descriptions.py](cognee/memify_pipelines/consolidate_entity_descriptions.py)
- [cognee/tests/unit/api/v1/cognify/test_chunk_attachment.py](cognee/tests/unit/api/v1/cognify/test_chunk_attachment.py)
- [cognee/tests/unit/api/v1/cognify/test_removed_temporal_cognify.py](cognee/tests/unit/api/v1/cognify/test_removed_temporal_cognify.py)
- [examples/guides/consolidate_entity_descriptions_example.py](examples/guides/consolidate_entity_descriptions_example.py)
- [examples/guides/custom_data_models.py](examples/guides/custom_data_models.py)
- [examples/guides/custom_graph_model.py](examples/guides/custom_graph_model.py)
- [examples/guides/custom_prompts.py](examples/guides/custom_prompts.py)
- [examples/guides/custom_tasks_and_pipelines.py](examples/guides/custom_tasks_and_pipelines.py)
- [examples/guides/graph_visualization.py](examples/guides/graph_visualization.py)
- [examples/guides/importance_weight.py](examples/guides/importance_weight.py)
- [examples/guides/improve_quickstart.py](examples/guides/improve_quickstart.py)
- [examples/guides/low_level_llm.py](examples/guides/low_level_llm.py)
- [examples/guides/ontology_quickstart.py](examples/guides/ontology_quickstart.py)
- [examples/guides/recall_core.py](examples/guides/recall_core.py)
- [examples/guides/s3_storage.py](examples/guides/s3_storage.py)
- [examples/guides/temporal_recall.py](examples/guides/temporal_recall.py)

</details>



This page provides an overview of Cognee's example and tutorial material, detailing how the `examples/` directory is structured across guides, advanced guides, and demonstration scripts [examples/README.md:3-5](). These runnable modules serve both as user documentation and as part of the SDK test corpus [examples/README.md:3-5](). 

**Scope**: This is a parent page focusing on high-level navigation. For detailed technical instructions, refer to the child pages linked below.

---

## Core Workflow Overview

The Cognee processing pipeline consists of asynchronous operations managed by the v1.0 memory API (`remember`, `recall`, `improve`, and `forget`) and low-level routines (`add`, `cognify`, `search`) [examples/README.md:13-17]().

### Diagram: Natural Language to Code Entity Space
This diagram maps high-level user intents to concrete Python functions, tasks, and database interfaces in the codebase.

```mermaid
graph TD
    subgraph "Natural Language Space"
        UserReq[""Process my documents""]
        Query[""Who is Alice?""]
        MemReq[""Remember this fact""]
        ImproveReq[""Enrich my knowledge""]
    end

    subgraph "Code Entity Space"
        Remember["cognee.remember()<br/>[cognee/__init__.py]()"]
        Recall["cognee.recall()<br/>[cognee/__init__.py]()"]
        Improve["cognee.improve()<br/>[cognee/__init__.py]()"]
        
        TaskIngest["ingest_data<br/>[cognee/tasks/ingestion/ingest_data.py]()"]
        TaskStorage["add_data_points<br/>[cognee/tasks/storage/add_data_points.py:34]()"]
        TaskSummarize["summarize_text<br/>[cognee/tasks/summarization/summarize_text.py]()"]
        
        RelDB["SQLAlchemyAdapter<br/>[cognee/infrastructure/databases/relational/sqlalchemy/SQLAlchemyAdapter.py]()"]
        GraphDB["GraphDBInterface<br/>[cognee/infrastructure/databases/graph/GraphDBInterface.py]()"]
        VectorDB["VectorDBInterface<br/>[cognee/infrastructure/databases/vector/VectorDBInterface.py]()"]
    end

    UserReq --> Remember
    MemReq --> Remember
    Remember --> TaskIngest
    TaskIngest --> RelDB
    
    ImproveReq --> Improve
    Improve --> TaskSummarize
    Improve --> TaskStorage
    
    TaskStorage --> GraphDB
    TaskStorage --> VectorDB
```
**Sources**: [cognee/__init__.py](), [examples/README.md:13-17](), [cognee/tasks/storage/add_data_points.py:34]()

---

## 12.1 Basic Usage Examples

Simple examples demonstrate the minimal setup required to process data using Cognee's primary memory API. 
- **Memory API**: The canonical `remember` → `recall` flow for text ingestion [examples/README.md:13-17]().
- **Custom Prompts**: Guiding extraction by providing custom instructions during the `remember` phase [examples/guides/custom_prompts.py:15-20]().
- **Importance Weighting**: Influencing retrieval ranking via `importance_weight` parameters [examples/guides/importance_weight.py:20-36]().
- **Custom Data Models**: Storing custom `DataPoint` subclasses directly using storage tasks [examples/guides/custom_data_models.py:21-44]().

For details, see [Basic Usage Examples](#12.1).

**Sources**: [examples/README.md:13-17](), [examples/guides/custom_prompts.py:15-20](), [examples/guides/importance_weight.py:20-36]()

---

## 12.2 Multi-Database Setup Tutorial

Cognee's architecture supports multiple backends. This tutorial covers switching between database providers using environment configuration and adapter bindings:
- **Graph Backends**: Neo4j, AWS Neptune Analytics, and default Kùzu or NetworkX engines [examples/README.md:89-98]().
- **Vector Backends**: PGVector and LanceDB integration.
- **Local LLMs**: Running local memory stacks using Ollama [examples/README.md:99]().

For details, see [Multi-Database Setup Tutorial](#12.2).

**Sources**: [examples/README.md:89-99]()

---

## 12.3 Advanced Search Patterns

Explore sophisticated retrieval strategies and agentic memory features:
- **Temporal Recall**: Time-bounded queries using `SearchType.TEMPORAL` [examples/guides/recall_core.py:12-35]().
- **Custom Graph Models**: Defining domain-specific `DataPoint` subclasses with typed edges and index fields [examples/guides/custom_graph_model.py:25-56]().
- **Truth Subspace**: Reranking search results based on session learnings and preference alignment.

For details, see [Advanced Search Patterns](#12.3).

**Sources**: [examples/README.md:52-60](), [examples/guides/custom_graph_model.py:25-56]()

---

## 12.4 Graph Visualization

Cognee provides `visualize_graph` to inspect knowledge graphs as interactive HTML files [examples/guides/graph_visualization.py:1-12]().
- **Seeding Modes**: Highest-degree nodes (default), query-nearest vector hits, or full-graph rendering [examples/guides/graph_visualization.py:3-12]().
- **Enrichment Verification**: Comparing graph structures before and after entity consolidation pipelines [examples/guides/consolidate_entity_descriptions_example.py:32-51]().

For details, see [Graph Visualization](#12.4).

**Sources**: [examples/guides/graph_visualization.py:1-12](), [examples/guides/consolidate_entity_descriptions_example.py:32-51]()

---

## 12.5 Custom Pipeline Tutorial

Learn how to author custom `Task` objects and compose them into custom workflows using `cognee.run_custom_pipeline` [examples/guides/custom_tasks_and_pipelines.py:1-5]().

### Diagram: Pipeline Execution Space
This diagram maps custom pipeline tasks to their corresponding execution structures.

```mermaid
graph TD
    subgraph "Pipeline Orchestration Space"
        CustomPipeReq[""Execute custom task workflow""]
        CustomPipe["run_custom_pipeline()<br/>[cognee/modules/pipelines/engine/run_custom_pipeline.py]()"]
        TaskObj["Task<br/>[cognee/modules/pipelines/tasks/task.py:15]()"]
    end

    subgraph "Custom Task Code Entities"
        Extract["extract_people()<br/>[examples/guides/custom_tasks_and_pipelines.py:59]()"]
        AddDP["add_data_points()<br/>[cognee/tasks/storage/add_data_points.py:34]()"]
    end

    CustomPipeReq --> CustomPipe
    CustomPipe --> TaskObj
    TaskObj --> Extract
    Extract --> AddDP
```

For details, see [Custom Pipeline Tutorial](#12.5).

**Sources**: [examples/guides/custom_tasks_and_pipelines.py:1-94](), [cognee/tasks/storage/add_data_points.py:34]()

---

## 12.6 MCP Client Integration Examples

Cognee integrates with the Model Context Protocol (MCP) to provide persistent memory to IDEs and chat clients:
- **Claude Desktop & Cursor**: Configuring transport modes and connection settings.
- **Agent Memory Decorators**: Wrapping agents via `@cognee.agent_memory` [examples/README.md:39]().

For details, see [MCP Client Integration Examples](#12.6).

**Sources**: [examples/README.md:39]()

---

## 12.7 Evaluation Framework

Cognee includes an evaluation suite for benchmarking retrieval accuracy and answer quality:
- **BEAM Benchmark**: Evaluating retrieval pipelines against standard corpora.
- **DeepEval Integration**: Automated evaluation of generated answers.
- **Feedback Loops**: Contradiction detection and feedback weight adjustments [examples/README.md:25]().

For details, see [Evaluation Framework](#12.7).

**Sources**: [examples/README.md:25]()

---

## 12.8 Ontology Integration

Ground graph extraction in formal schemas using OWL ontologies [examples/guides/ontology_quickstart.py:1-10]().
- **RDFLib Resolver**: Using `RDFLibOntologyResolver` to parse `.owl` files [examples/guides/ontology_quickstart.py:32]().
- **Config-Driven Extraction**: Passing an `ontology_config` structure to `remember()` to enforce entity constraints [examples/guides/ontology_quickstart.py:30-36]().

For details, see [Ontology Integration](#12.8).

**Sources**: [examples/guides/ontology_quickstart.py:1-36]()

---

## 12.9 Interactive Notebooks

Cognee includes Jupyter notebooks and companion scripts for interactive experimentation:
- **Notebooks Directory**: Walkthroughs for memory APIs, multimedia processing, and session management located in `notebooks/`.
- **Advanced Guides**: Scripts demonstrating scripted sessions, hybrid vector recall, and persistence layers [examples/README.md:24]().

For details, see [Interactive Notebooks](#12.9).

**Sources**: [examples/README.md:24]()

---

