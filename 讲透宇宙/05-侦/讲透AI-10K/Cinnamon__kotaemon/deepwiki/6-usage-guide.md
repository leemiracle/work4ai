<!-- source: DeepWiki mcp.deepwiki.com · repo Cinnamon/kotaemon · page 6 Usage Guide · fetched 2026-11-19 -->

# Usage Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/auto-bump-and-release.yaml](.github/workflows/auto-bump-and-release.yaml)
- [README.md](README.md)
- [doc_env_reqs.txt](doc_env_reqs.txt)
- [docs/development/index.md](docs/development/index.md)
- [docs/images/chat-demo.gif](docs/images/chat-demo.gif)
- [docs/images/index-embedding.png](docs/images/index-embedding.png)
- [docs/images/llm-default.png](docs/images/llm-default.png)
- [docs/images/retrieval-setting.png](docs/images/retrieval-setting.png)
- [docs/index.md](docs/index.md)
- [docs/local_model.md](docs/local_model.md)
- [docs/usage.md](docs/usage.md)
- [libs/ktem/ktem/pages/help.py](libs/ktem/ktem/pages/help.py)
- [mkdocs.yml](mkdocs.yml)

</details>



This guide provides practical instructions for using kotaemon effectively, covering common workflows from initial setup through advanced features. For installation instructions, see the main [README.md](). For developer-focused information about extending the system, see [Extension and Customization](#2.4).

## Quick Start Workflow

The typical kotaemon workflow involves three main phases: model configuration, document processing, and question answering. Here's the complete end-to-end process:

```mermaid
flowchart TD
    A["User"] --> B["Configure Models"]
    B --> C["Upload Documents"] 
    C --> D["Index Documents"]
    D --> E["Ask Questions"]
    E --> F["Review Responses"]
    F --> G["Manage Conversations"]
    
    B --> B1["LLM Setup"]
    B --> B2["Embedding Setup"]
    B --> B3["Optional: Reranking"]
    
    C --> C1["File Upload"]
    C --> C2["URL Import"]
    C --> C3["Text Input"]
    
    D --> D1["FileIndex"]
    D --> D2["GraphRAG"]
    D --> D3["LightRAG"]
    
    E --> E1["Simple QA"]
    E --> E2["Agent-based"]
    E --> E3["Multi-modal"]
```

Sources: [README.md:87-177](), [docs/usage.md:1-158]()

## Model Configuration

### Setting Up Language Models

Model configuration is handled through both the UI and configuration files. The system supports multiple providers through a unified interface:

```mermaid
flowchart LR
    UI["Resources Tab"] --> LLMMan["LLMManager"]
    ENV[".env File"] --> FS["flowsettings.py"]
    FS --> LLMMan
    
    LLMMan --> OpenAI["OpenAI"]
    LLMMan --> Azure["Azure OpenAI"]
    LLMMan --> Local["Local Models"]
    LLMMan --> Other["Other APIs"]
    
    Local --> Ollama["Ollama Server"]
    Local --> GGUF["llama-cpp-python"]
    
    UI --> EmbMan["EmbeddingManager"]
    EmbMan --> OpenAIEmb["OpenAI Embeddings"]
    EmbMan --> LocalEmb["Local Embeddings"]
```

**Via UI (Recommended):**
1. Navigate to `Resources` tab
2. Select `LLMs` sub-tab
3. Click `Add` to configure new models
4. Set model name, provider, and specifications
5. Mark as default if desired
6. Repeat for embedding models in `Embedding Models` sub-tab

**Via Configuration File:**
Models can be pre-configured in [.env]() file:

| Provider | Required Variables | Example Values |
|----------|-------------------|----------------|
| OpenAI | `OPENAI_API_KEY`, `OPENAI_CHAT_MODEL` | `gpt-3.5-turbo` |
| Azure | `AZURE_OPENAI_ENDPOINT`, `AZURE_OPENAI_API_KEY` | Enterprise endpoint |
| Local | `LOCAL_MODEL` | Path to GGUF file |

Sources: [docs/usage.md:1-107](), [libs/ktem/ktem/pages/help.py:34-120](), [flowsettings.py]()

### Local Model Setup

For privacy-focused deployments, local models can be configured through several methods:

**Ollama (Recommended):**
```bash
ollama pull llama3.1:8b
ollama pull nomic-embed-text
```

Configure in UI with:
- API Key: `ollama`
- Base URL: `http://localhost:11434/v1/`
- Model: `llama3.1:8b`

**GGUF Models:**
```bash
LOCAL_MODEL=<path/to/model.gguf> python scripts/serve_local.py
```

Sources: [docs/local_model.md:1-78](), [README.md:320-354]()

## Document Management

### Document Processing Pipeline

The document processing system supports multiple file formats and indexing strategies:

```mermaid
flowchart TD
    Upload["File Upload"] --> Readers["DocumentReaders"]
    URLImport["URL Import"] --> Readers
    TextInput["Direct Text"] --> Readers
    
    Readers --> PDFReader["PDFReader"]
    Readers --> DoclingReader["DoclingReader"] 
    Readers --> HTMLReader["HTMLReader"]
    
    PDFReader --> Splitters["TextSplitters"]
    DoclingReader --> Splitters
    HTMLReader --> Splitters
    
    Splitters --> Embeddings["EmbeddingGeneration"]
    Embeddings --> IndexTypes["IndexTypes"]
    
    IndexTypes --> FileIndex["FileIndex"]
    IndexTypes --> GraphRAG["GraphRAG"]
    IndexTypes --> LightRAG["LightRAG"]
    IndexTypes --> NanoGraphRAG["NanoGraphRAG"]
    
    FileIndex --> VectorStore["VectorStore"]
    FileIndex --> DocStore["DocumentStore"]
    GraphRAG --> KnowledgeGraph["KnowledgeGraph"]
```

### Upload and Indexing Workflow

1. **Navigate to File Index Tab**
   - Use drag-and-drop or file selector
   - Supported formats: PDF, DOCX, HTML, XLSX, and more

2. **Configure Processing Options**
   - File loader selection in `Settings → Retrieval Settings`
   - Multimodal options: Azure Document Intelligence, Adobe PDF Extract, Docling

3. **Monitor Processing**
   - Processing status displayed in UI
   - Files appear in file list when complete
   - Indexing happens automatically

4. **Organize Documents**
   - Create collections (private/public)
   - Delete unwanted files
   - Manage access permissions

Sources: [docs/usage.md:109-122](), [README.md:232-240]()

### Advanced Document Processing

**Multimodal Document Parsing:**
Enable OCR, table parsing, and figure extraction through:
- Azure Document Intelligence (API-based)
- Adobe PDF Extract (API-based)  
- Docling (local, open-source)

Configuration in [flowsettings.py:KH_REASONINGS_USE_MULTIMODAL]().

**GraphRAG Setup:**
For knowledge graph-based retrieval:

```bash
# NanoGraphRAG (Recommended)
pip install nano-graphrag
USE_NANO_GRAPHRAG=true python app.py

# LightRAG
pip install git+https://github.com/HKUDS/LightRAG.git
USE_LIGHTRAG=true python app.py
```

Sources: [README.md:181-225]()

## Chat and Question Answering

### Chat Interface Overview

The chat interface consists of three main regions optimized for document-based QA:

```mermaid
flowchart LR
    ChatUI["Chat Interface"] --> ConvPanel["Conversation Panel"]
    ChatUI --> ChatPanel["Chat Panel"]
    ChatUI --> InfoPanel["Information Panel"]
    
    ConvPanel --> ConvMgmt["Conversation Management"]
    ConvPanel --> IndexSelect["Index Selection"]
    
    ChatPanel --> MessageInput["Message Input"]
    ChatPanel --> StreamResp["Streaming Responses"]
    
    InfoPanel --> Citations["Citations"]
    InfoPanel --> Evidence["Evidence"]
    InfoPanel --> Scores["Relevance Scores"]
    InfoPanel --> PDFViewer["PDF Viewer"]
```

### Question Answering Workflow

**Basic QA Process:**
1. Select conversation or create new one
2. Choose document scope:
   - `Disabled`: No document context
   - `Search All`: All indexed files
   - `Select`: Choose specific files
3. Enter question in chat panel
4. Review response with citations
5. Examine evidence and scores in information panel

**Understanding Response Quality:**
The system provides multiple relevance scores:

| Score Type | Description | Quality Ranking |
|------------|-------------|-----------------|
| Answer Confidence | LLM's confidence in response | High reliability |
| LLM Relevant Score | LLM-judged relevance | Best quality |
| Reranking Score | Cohere reranking model | Good quality |
| Vector Score | Embedding similarity | Basic quality |

Sources: [docs/usage.md:123-158]()

### Advanced Reasoning Pipelines

The system supports multiple reasoning approaches configurable in [flowsettings.py:KH_REASONINGS]():

**Available Pipelines:**
- `FullQAPipeline`: Standard RAG with hybrid retrieval
- `FullDecomposeQAPipeline`: Multi-step question decomposition
- `ReactAgentPipeline`: Reasoning + Acting agent
- `RewooAgentPipeline`: Reasoning Without Observation agent

**Pipeline Selection:**
Configure active pipelines in [flowsettings.py]() or through settings UI:

```python
KH_REASONINGS = [
    "ktem.reasoning.simple.FullQAPipeline",
    "ktem.reasoning.simple.FullDecomposeQAPipeline", 
    "ktem.reasoning.react.ReactAgentPipeline",
    "ktem.reasoning.rewoo.RewooAgentPipeline",
]
```

Sources: [flowsettings.py:269-275](), [libs/ktem/ktem/reasoning/]()

## Advanced Features

### GraphRAG Implementation

For complex knowledge discovery, kotaemon supports multiple GraphRAG implementations:

```mermaid
flowchart TD
    GraphRAG["GraphRAG Features"] --> MSGraphRAG["MS GraphRAG"]
    GraphRAG --> LightRAG["LightRAG"]
    GraphRAG --> NanoGraphRAG["NanoGraphRAG"]
    
    MSGraphRAG --> OpenAIReq["Requires OpenAI/Ollama"]
    MSGraphRAG --> CustomSettings["settings.yaml.example"]
    
    LightRAG --> AutoLLM["Auto LLM Detection"]
    LightRAG --> LightSetup["Simple Setup"]
    
    NanoGraphRAG --> Recommended["Recommended"]
    NanoGraphRAG --> Integration["Seamless Integration"]
    
    Setup["Setup Process"] --> EnvVar["Environment Variables"]
    Setup --> PipInstall["pip install"]
    Setup --> Launch["Launch kotaemon"]
```

**Setup Instructions:**

For NanoGraphRAG (recommended):
```bash
pip install nano-graphrag
USE_NANO_GRAPHRAG=true python app.py
```

For LightRAG:
```bash
pip install git+https://github.com/HKUDS/LightRAG.git
USE_LIGHTRAG=true python app.py
```

The system automatically detects default LLM and embedding models from Resources settings.

Sources: [README.md:181-225]()

### Storage Backend Configuration

Configure storage backends in [flowsettings.py]():

```python
# Document store (full-text search)
KH_DOCSTORE = (Elasticsearch | LanceDB | SimpleFileDocumentStore)

# Vector store (embeddings)  
KH_VECTORSTORE = (ChromaDB | LanceDB | InMemory | Milvus | Qdrant)
```

**Hybrid Retrieval:**
The default pipeline combines:
- Vector similarity search (embeddings)
- Full-text search (keywords)
- Reranking for optimal relevance

Sources: [flowsettings.py:260-264]()

## Troubleshooting

### Common Issues and Solutions

**Model Connection Issues:**
- Verify API keys in Resources tab
- Check base URLs for local models
- Ensure local model servers are running
- For Docker: use `host.docker.internal` instead of `localhost`

**Document Processing Failures:**
- Check file format support
- Verify sufficient disk space in `./ktem_app_data`
- For large files, increase processing timeout
- Enable verbose logging for detailed errors

**Performance Issues:**
- Use appropriate model sizes for available memory
- Configure chunk sizes in retrieval settings
- Consider using reranking for better quality vs speed tradeoffs
- Monitor vector store performance metrics

**GraphRAG Setup Issues:**
- Install correct dependencies: `pip uninstall hnswlib chroma-hnswlib && pip install chroma-hnswlib`
- Verify environment variables are set
- Check LLM and embedding model availability
- Review logs for initialization errors

Sources: [README.md:192-194](), [docs/local_model.md:6-8]()

### Configuration Backup and Migration

**Backup Application Data:**
The `./ktem_app_data` folder contains all application state:
- User configurations
- Indexed documents
- Conversation history
- Model settings

Copy this folder to transfer installations between machines.

**Configuration Files:**
- [flowsettings.py](): Core application configuration
- [.env](): Environment variables and API keys
- Database files in `ktem_app_data/`

Sources: [README.md:243-249]()

### Getting Help

For additional support:
- Check the in-app Help page via [HelpPage]() class
- Review GitHub issues and documentation
- Access live demos for feature comparison
- Submit bug reports with detailed logs

The [HelpPage]() component automatically fetches the latest documentation and changelogs from the repository.

Sources: [libs/ktem/ktem/pages/help.py:34-120](), [README.md:17-20]()