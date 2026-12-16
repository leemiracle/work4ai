<!-- source: DeepWiki mcp.deepwiki.com · repo Graphify-Labs/graphify · page 1 Graphify Overview · fetched 2026-11-19 -->

# Graphify Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ARCHITECTURE.md](ARCHITECTURE.md)
- [CHANGELOG.md](CHANGELOG.md)
- [README.md](README.md)
- [docs/how-it-works.md](docs/how-it-works.md)
- [docs/node-summaries-rfc.md](docs/node-summaries-rfc.md)
- [graphify/__main__.py](graphify/__main__.py)
- [graphify/cpp_resolution.py](graphify/cpp_resolution.py)
- [pyproject.toml](pyproject.toml)
- [tests/test_confidence_score_output.py](tests/test_confidence_score_output.py)
- [tests/test_cpp_alias_member_resolution.py](tests/test_cpp_alias_member_resolution.py)
- [tests/test_cpp_anonymous_namespace_receivers.py](tests/test_cpp_anonymous_namespace_receivers.py)
- [tests/test_cpp_forward_receiver_completion.py](tests/test_cpp_forward_receiver_completion.py)
- [tests/test_cpp_incremental_type_resolution.py](tests/test_cpp_incremental_type_resolution.py)
- [tests/test_cpp_inherited_member_resolution.py](tests/test_cpp_inherited_member_resolution.py)
- [tests/test_edge_also_seen.py](tests/test_edge_also_seen.py)
- [tests/test_path_type_member.py](tests/test_path_type_member.py)
- [uv.lock](uv.lock)

</details>



Graphify is a technical tool designed to bridge the gap between "Natural Language Space" (how developers and AI assistants think, query, and prompt) and "Code Entity Space" (the actual files, classes, methods, functions, and relational edges in a codebase) [pyproject.toml:5-13](), [README.md:29-34](). It transforms any folder containing source code, documentation, papers, images, or audio/video into a queryable, persistent knowledge graph [README.md:29-34]().

By combining deterministic AST parsing (`tree-sitter`) for code structures with semantic LLM extraction for documentation and binary assets, Graphify enables AI coding assistants to reason about complex architectures, trace execution flows, and reduce redundant context token overhead [README.md:31-38](), [docs/how-it-works.md:5-16](). Minimum Python requirement is version 3.11 [pyproject.toml:13]().

Sources: [pyproject.toml:5-13](), [README.md:29-34](), [docs/how-it-works.md:5-16]()

## Core Extraction Pipeline

Graphify processes corpora through a multi-stage pipeline managed by core modules such as `graphify.detect`, `graphify.extract`, `graphify.build`, and `graphify.cluster`. Because this parent page provides a high-level summary, detailed breakdowns of pipeline stages are covered in subsequent child sections.

### Pipeline Stage Architecture

```mermaid
graph TD
    subgraph Ingestion_And_Detection ["Ingestion & Detection Layer"]
        A["Filesystem / URLs"] --> B["detect.detect_files()"]
    end

    subgraph Extraction_Layer ["Multi-Pass Extraction"]
        B --> C["extract.extract()"]
        B --> D["llm.extract_semantic()"]
        B --> E["transcribe.transcribe()"]
    end

    subgraph Assembly_And_Analysis ["Assembly & Analysis Layer"]
        C --> F["build.build_from_json()"]
        D --> F
        E --> F
        F --> G["cluster.partition_graph()"]
        G --> H["analyze.analyze_graph()"]
    end

    subgraph Export_Layer ["Export & Serving Layer"]
        H --> I["export.to_json()"]
        H --> J["serve.serve_http()"]
        H --> K["report.generate_report()"]
    end

    B -.-> Manifest["manifest.json"]
    F -.-> GraphJSON["graph.json"]
```

Sources: [docs/how-it-works.md:5-23](), [graphify/__main__.py:28-141]()

## Bridging Natural Language Space to Code Entity Space

Graphify connects natural language prompts from developers and AI agents directly to concrete code symbols (`classes`, `methods`, `files`) using the Model Context Protocol (MCP) query engine (`graphify.serve`) and the underlying NetworkX graph structure (`graph.json`) [README.md:36-40](), [tests/test_path_type_member.py:21-30]().

### Natural Language to Code Entity Mapping

```mermaid
graph LR
    subgraph Natural_Language_Space ["Natural Language Space"]
        User["DeveloperPromptQuery"]
        Agent["AIAssistant"]
    end

    subgraph MCP_Execution_Layer ["MCP Execution Layer"]
        MCP["serve.serve()"]
        PathEngine["serve._shortest_path_text()"]
    end

    subgraph Code_Entity_Space ["Code Entity Space"]
        JSONGraph["graph.json"]
        NodeClass["NodeClassMethod"]
        NodeEdge["EdgeCallsDispatchesTo"]
        SourceFiles["SourceCodeFiles"]
    end

    User --> Agent
    Agent -->|"/graphify query / path"| MCP
    MCP --> PathEngine
    PathEngine -->|Loads graph| JSONGraph
    JSONGraph --> NodeClass
    JSONGraph --> NodeEdge
    SourceFiles -.-> NodeClass
    NodeClass & NodeEdge --> MCP
    MCP --> Agent
    Agent --> User
```

Sources: [graphify/__main__.py:130-141](), [tests/test_path_type_member.py:21-30](), [tests/test_confidence_score_output.py:23-29]()

## Key Concepts

- **Structural vs. Semantic Extraction:** Code files are parsed deterministically via `tree-sitter` (supporting ~40 languages) to extract exact AST nodes, imports, and call relationships labeled as `EXTRACTED` [docs/how-it-works.md:7-11](). Non-code documents, PDFs, images, and transcripts are processed via semantic subagents or LLM backends, yielding `INFERRED` edges with confidence scores [docs/how-it-works.md:15-22](), [tests/test_confidence_score_output.py:37-49]().
- **Community Detection:** Using the Leiden or Louvain algorithms in `cluster.py`, Graphify partitions nodes into tightly connected communities representing architectural modules without requiring vector database embeddings [docs/how-it-works.md:26-30]().
- **Core Output Artifacts:** Runs generate artifacts under `graphify-out/`, including `graph.json` (complete serialized NetworkX graph), `graph.html` (interactive force-directed browser visualization), and `GRAPH_REPORT.md` (high-level highlights, god nodes, and surprising connections) [README.md:63-74](), [docs/how-it-works.md:83-102]().

Sources: [README.md:63-74](), [docs/how-it-works.md:7-30](), [docs/how-it-works.md:83-102]()

## Navigating the Wiki

This page provides a high-level overview. For implementation details and comprehensive technical documentation, refer to the child pages:

- **[Getting Started & Installation](#1.1):** How to install Graphify via `uv` or `pipx`, configure projects, run extractions, and interpret `graphify-out/` artifacts.
- **[Agent Skill Integration](#1.2):** How Graphify integrates with AI coding assistants using `SKILL.md` runbooks, platform-specific skill bundles, and PreToolUse hook mechanisms.

Sources: [README.md:50-77](), [graphify/__main__.py:32-129]()

---

