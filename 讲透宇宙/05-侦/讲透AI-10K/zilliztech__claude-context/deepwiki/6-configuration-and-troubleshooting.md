<!-- source: DeepWiki mcp.deepwiki.com · repo zilliztech/claude-context · page 6 Configuration and Troubleshooting · fetched 2026-11-19 -->

# Configuration and Troubleshooting

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.env.example](.env.example)
- [docs/README.md](docs/README.md)
- [docs/getting-started/environment-variables.md](docs/getting-started/environment-variables.md)
- [docs/getting-started/quick-start.md](docs/getting-started/quick-start.md)
- [docs/troubleshooting/faq.md](docs/troubleshooting/faq.md)

</details>



This page provides an overview of configuration options and troubleshooting procedures for Claude Context across all deployment scenarios. It covers the configuration lifecycle from environment variables to runtime initialization, common troubleshooting workflows, and debugging techniques.

For detailed reference information on specific topics, see:
- **Environment Variables and Configuration** — Complete reference of all configuration variables: [Environment Variables and Configuration](#6.1)
- **Deployment Topologies** — Different deployment patterns and their trade-offs: [Deployment Topologies](#6.2)
- **FAQ and Common Issues** — Frequently asked questions and solutions: [FAQ and Common Issues](#6.3)

## Configuration Overview

Claude Context uses environment variables as the primary configuration mechanism across all packages. Configuration flows from environment variables through package-specific configuration managers to the core library components. To simplify setup across multiple MCP clients, a global configuration file is supported at `~/.context/.env` [[docs/getting-started/environment-variables.md:3-11]]().

### Configuration Architecture

The following diagram maps the flow from user-defined configuration sources to the internal code entities that consume them.

"Natural Language to Code Entity Space: Configuration Flow"
```mermaid
graph TB
    subgraph "Configuration_Sources"
        EnvVars["Environment Variables<br/>(process.env)"]
        GlobalEnv["~/.context/.env<br/>(Global Config File)"]
        MCPConfig["MCP Client Config Files<br/>(e.g., cursor.json, claude_desktop_config.json)"]
    end
    
    subgraph "MCP_Server_Package"
        MCPConfigMgr["packages/mcp/src/config.ts<br/>loadConfig()"]
    end
    
    subgraph "VS_Code_Extension_Package"
        VSCodeConfigMgr["packages/vscode-extension/src/config/ConfigManager.ts<br/>getConfig()"]
    end
    
    subgraph "Core_Library"
        Context["packages/core/src/context.ts<br/>class Context"]
        
        EmbeddingFactory["Embedding Providers<br/>(packages/core/src/embedding/)"]
        OpenAI["openai-embedding.ts"]
        Voyage["voyageai-embedding.ts"]
        Gemini["gemini-embedding.ts"]
        Ollama["ollama-embedding.ts"]
        
        VectorDBFactory["Vector Database<br/>(packages/core/src/vector-index/)"]
        Milvus["milvus-vector-db.ts"]
    end
    
    EnvVars --> MCPConfigMgr
    GlobalEnv --> MCPConfigMgr
    MCPConfig --> MCPConfigMgr
    
    EnvVars --> VSCodeConfigMgr
    
    MCPConfigMgr --> Context
    VSCodeConfigMgr --> Context
    
    Context --> EmbeddingFactory
    EmbeddingFactory --> OpenAI
    EmbeddingFactory --> Voyage
    EmbeddingFactory --> Gemini
    EmbeddingFactory --> Ollama
    
    Context --> VectorDBFactory
    VectorDBFactory --> Milvus
```
**Sources:** [[docs/getting-started/environment-variables.md:3-17]](), [[.env.example:1-8]](), [[docs/getting-started/environment-variables.md:33-41]](), [[docs/README.md:14-17]]()

### Configuration Priority
When multiple configuration sources are present, the system resolves them in the following order:
1. **Process Environment Variables** (highest priority) [[docs/getting-started/environment-variables.md:14]]()
2. **Global Configuration File** (`~/.context/.env`) [[docs/getting-started/environment-variables.md:15]]()
3. **Default Values** (lowest priority) [[docs/getting-started/environment-variables.md:16]]()

## Required vs Optional Configuration

### Minimal Configuration
The absolute minimum configuration required depends on your chosen `EMBEDDING_PROVIDER`.

| Variable | Required For | Default |
|----------|--------------|---------|
| `EMBEDDING_PROVIDER` | All | `OpenAI` [[docs/getting-started/environment-variables.md:23]]() |
| `OPENAI_API_KEY` | OpenAI | Required [[docs/getting-started/environment-variables.md:25]]() |
| `MILVUS_TOKEN` | Zilliz Cloud | Recommended [[docs/getting-started/environment-variables.md:48]]() |
| `MILVUS_ADDRESS` | Local Milvus | Required if no token [[docs/getting-started/environment-variables.md:49]]() |

**Sources:** [[docs/getting-started/environment-variables.md:18-50]](), [[.env.example:13-70]]()

### Advanced Tuning
For high-performance or specialized environments, the following variables can be adjusted:

| Variable | Description | Default |
|----------|-------------|---------|
| `EMBEDDING_BATCH_SIZE` | Chunks processed per API call | `100` [[docs/getting-started/environment-variables.md:63]]() |
| `HYBRID_MODE` | Enable BM25 + Dense vector search | `true` [[docs/getting-started/environment-variables.md:62]]() |
| `SPLITTER_TYPE` | `ast` or `langchain` | `ast` [[docs/getting-started/environment-variables.md:64]]() |
| `CUSTOM_EXTENSIONS` | Comma-separated list (e.g., `.vue,.svelte`) | None [[docs/getting-started/environment-variables.md:83-85]]() |
| `CUSTOM_IGNORE_PATTERNS`| Additional ignore patterns | None [[docs/getting-started/environment-variables.md:87-89]]() |
| `CODE_CHUNKS_COLLECTION_NAME_OVERRIDE` | Custom prefix for collections | None [[docs/getting-started/environment-variables.md:67]]() |

**Sources:** [[docs/getting-started/environment-variables.md:59-67]](), [[.env.example:19-21]](), [[.env.example:73-92]]()

## Common Deployment Patterns

### Pattern 1: Cloud-Managed (Standard)
Uses managed services for both embeddings and vector storage.
```bash
EMBEDDING_PROVIDER=OpenAI
OPENAI_API_KEY=sk-...
MILVUS_TOKEN=your-zilliz-api-key
```
**Sources:** [[docs/getting-started/environment-variables.md:73-83]](), [[docs/getting-started/quick-start.md:17-25]]()

### Pattern 2: Fully Local
Uses Ollama for local embeddings and a local Milvus instance.
```bash
EMBEDDING_PROVIDER=Ollama
EMBEDDING_MODEL=nomic-embed-text
OLLAMA_HOST=http://localhost:11434
MILVUS_ADDRESS=localhost:19530
```
**Sources:** [[docs/troubleshooting/faq.md:17-32]](), [[docs/getting-started/environment-variables.md:51-56]]()

## Troubleshooting Workflow

### Diagnostic Decision Tree
The following diagram outlines the logical flow for diagnosing common system failures.

"Code Entity Space: Troubleshooting and Diagnostics"
```mermaid
flowchart TD
    Start([Issue Detected]) --> Category{Issue Category}
    
    Category -->|Indexing Fails| CheckFiles[Check File Rules<br/>docs/dive-deep/file-inclusion-rules.md]
    Category -->|No Search Results| CheckSearch[Check Search Logic<br/>packages/core/src/context.ts]
    Category -->|Status Stale| CheckSnapshot[Check Snapshot Metadata<br/>get_indexing_status]

    CheckFiles --> CheckIgnore{Is file ignored?}
    CheckIgnore -->|Yes| ModifyIgnore[Adjust CUSTOM_IGNORE_PATTERNS]
    CheckIgnore -->|No| CheckEmbed[Check Embedding Provider API]

    CheckSearch --> CheckHybrid{HYBRID_MODE enabled?}
    CheckHybrid -->|Yes| CheckMilvus[Verify Milvus Collection State]
    CheckHybrid -->|No| EnableHybrid[Set HYBRID_MODE=true]

    CheckSnapshot -->|0 Files| ClearIdx[Run clear_index & re-index]
    CheckSnapshot -->|Low Progress| Wait[Wait for Phase Transition]
```
**Sources:** [[docs/troubleshooting/faq.md:50-76]](), [[docs/getting-started/environment-variables.md:62-67]](), [[.env.example:91-92]]()

### Quick Fixes
*   **Progress Indicators:** `get_indexing_status` is phase-based. It may jump to 10% quickly once setup is complete [[docs/troubleshooting/faq.md:50-62]]().
*   **Stale Metadata:** If `get_indexing_status` shows 0 files for a completed codebase, run `clear_index` and re-index to refresh snapshot metadata [[docs/troubleshooting/faq.md:64-76]]().
*   **API Key Validation:** Ensure keys are correctly set in `~/.context/.env` to avoid per-client configuration errors [[docs/getting-started/environment-variables.md:3-11]]().
*   **Batch Size Issues:** If hitting rate limits, decrease `EMBEDDING_BATCH_SIZE` (e.g., to `50`) [[.env.example:19-21]]().
*   **File Inclusion:** Final indexed files are determined by `(Supported Extensions) - (Ignore Patterns)`. Use `CUSTOM_EXTENSIONS` to add niche file types [[docs/troubleshooting/faq.md:3-15]]().
*   **Collection Limits:** Adjust `MILVUS_COLLECTION_LIMIT_CHECK_TIMEOUT_MS` if gRPC pre-checks time out on slow connections [[docs/getting-started/environment-variables.md:50]]().

**Sources:** [[docs/troubleshooting/faq.md:1-76]](), [[docs/getting-started/environment-variables.md:50-67]](), [[.env.example:19-21]]()

## Next Steps

For detailed deep-dives into configuration and specific error resolutions, refer to the child pages:

- **[Environment Variables and Configuration](#6.1)** — Detailed list of every supported variable and its effect.
- **[Deployment Topologies](#6.2)** — Architecture diagrams and setup guides for Cloud, Local, and Hybrid modes.
- **[FAQ and Common Issues](#6.3)** — Solutions for specific error messages like "Collection limit reached" or "Authentication failed".

---

