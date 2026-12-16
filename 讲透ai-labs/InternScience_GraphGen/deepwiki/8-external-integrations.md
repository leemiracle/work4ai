<!-- source: DeepWiki mcp.deepwiki.com · repo InternScience/GraphGen · page 8 External Integrations · fetched 2026-11-19 -->

# External Integrations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/sync-config.yml](.github/sync-config.yml)
- [.github/workflows/push-to-hf.yml](.github/workflows/push-to-hf.yml)
- [.github/workflows/push-to-ms.yml](.github/workflows/push-to-ms.yml)
- [.github/workflows/sync-demo.yml](.github/workflows/sync-demo.yml)
- [README.md](README.md)
- [requirements.txt](requirements.txt)
- [webui/app.py](webui/app.py)
- [webui/base.py](webui/base.py)
- [webui/i18n.py](webui/i18n.py)
- [webui/translation.json](webui/translation.json)

</details>



This document describes GraphGen's integrations with external systems, including data source connectors (databases and search engines), fine-tuning framework compatibility, and deployment platforms. External integrations enable GraphGen to ingest data from diverse sources and export generated QA pairs in formats compatible with popular fine-tuning frameworks.

**Related Pages**:
- For LLM backend integrations (OpenAI, Ollama, etc.), see page 5.1
- For storage backends (Kuzu, RocksDB, etc.), see page 3.3
- For detailed fine-tuning integration, see page 8.1
- For deployment workflows and CI/CD, see page 8.2
- For database and search connector implementations, see page 8.3

## Overview of Integration Categories

GraphGen supports three primary categories of external integrations:

| Category | Purpose | Key Components | Details |
|----------|---------|----------------|---------|
| **Database & Search Connectors** | Retrieve specialized data from bioinformatics databases and web search | `UniProtSearcher`, `NCBISearcher`, `RNACentralSearcher`, `BingSearcher`, `GoogleSearcher`, `WikipediaSearcher` | See page 8.3 |
| **Fine-Tuning Frameworks** | Export QA pairs in formats compatible with SFT frameworks | `convert_to_alpaca_format()`, `convert_to_sharegpt_format()`, `convert_to_chatml_format()` | See page 8.1 |
| **Deployment Platforms** | Distribute GraphGen via multiple channels | GitHub Actions workflows, Docker, PyPI | See page 8.2 |

## Integration Architecture Overview

GraphGen's external integration architecture connects three distinct layers: data ingestion, output formatting, and deployment automation. Each layer interfaces with external systems through well-defined abstractions.

**System Integration Overview Diagram**:

```mermaid
graph TB
    subgraph Input["Data Source Layer"]
        Files["File Readers<br/>CSV, JSON, PDF, TXT"]
        DBs["Database Searchers<br/>UniProt, NCBI, RNAcentral"]
        Search["Web Searchers<br/>Bing, Google, Wikipedia"]
    end
    
    subgraph Core["GraphGen Pipeline"]
        ReadOp["read operator<br/>graphgen/operators/source/read.py"]
        Pipeline["Processing Pipeline<br/>chunk → build_kg → partition → generate"]
        GenOp["generate operator<br/>graphgen/operators/map_batch/generate.py"]
    end
    
    subgraph Output["Output Layer"]
        Formats["Format Converters<br/>graphgen/utils/format_converter.py"]
        Files_out["Output Files<br/>Alpaca, ShareGPT, ChatML"]
    end
    
    subgraph Frameworks["Fine-Tuning Frameworks"]
        LF["LLaMA-Factory<br/>hiyouga/LLaMA-Factory"]
        XT["xtuner<br/>InternLM/xtuner"]
    end
    
    subgraph Deploy["Deployment Platforms"]
        GHA["GitHub Actions<br/>.github/workflows/"]
        HF["Hugging Face Spaces<br/>chenzihong/GraphGen"]
        MS["ModelScope Studios<br/>chenzihong/GraphGen"]
        Docker["Docker Image<br/>port 7860"]
        PyPI["PyPI Package<br/>graphg"]
    end
    
    Files --> ReadOp
    DBs --> ReadOp
    Search --> ReadOp
    
    ReadOp --> Pipeline
    Pipeline --> GenOp
    
    GenOp --> Formats
    Formats --> Files_out
    
    Files_out --> LF
    Files_out --> XT
    
    GHA --> HF
    GHA --> MS
    GHA --> Docker
    GHA --> PyPI
```

This architecture provides modularity at each integration point, enabling independent updates to data sources, output formats, and deployment targets without affecting core pipeline logic.

**Sources**: README.md:91-93, webui/app.py:84-172, Diagram 1 and Diagram 2 from high-level architecture

## Database and Search Connectors

GraphGen integrates with external databases and search engines to retrieve specialized domain data for knowledge graph construction. The system supports six primary data sources across three categories: bioinformatics databases, web search engines, and knowledge graphs.

**Supported Data Sources**:

| Category | Source | Implementation Class | API Requirement |
|----------|--------|---------------------|-----------------|
| **Bioinformatics** | UniProt | `UniProtSearcher` | None (public API) |
| | NCBI | `NCBISearcher` | Optional (higher limits) |
| | RNAcentral | `RNACentralSearcher` | None (public API) |
| **Web Search** | Bing | `BingSearcher` | Required |
| | Google | `GoogleSearcher` | Required |
| **Knowledge Graphs** | Wikipedia | `WikipediaSearcher` | None (public API) |

### Integration Pattern

All searcher classes follow a common pattern:

1. Accept search query parameters (gene names, keywords, etc.)
2. Query external API endpoints
3. Parse API responses into structured data
4. Return `Chunk` objects with normalized schema (`text_content`, `source_id`)
5. Implement rate limiting and error handling

**Example Configuration**:

```yaml
nodes:
  - id: read_bioinformatics_data
    op_name: read
    type: source
    dependencies: []
    params:
      searcher_type: ncbi  # or: uniprot, rnacentral, bing, google, wikipedia
      query: "BRCA1 gene function"
      max_results: 10
```

For detailed implementation specifications, API configurations, and usage examples, see page 8.3.

**Sources**: README.md:73-80, README.md:91-93

## Fine-Tuning Framework Integration

GraphGen generates QA pairs in formats compatible with popular fine-tuning frameworks. The output formatting layer converts internal QA representations to framework-specific schemas.

**Output Format Conversion Pipeline**:

```mermaid
graph LR
    GenOutput["generate operator output<br/>QAPair objects"]
    Converter["format_converter.py<br/>convert_to_*_format()"]
    
    Alpaca["Alpaca JSON<br/>{instruction, input, output}"]
    ShareGPT["ShareGPT JSON<br/>{conversations: [...]}"]
    ChatML["ChatML JSON<br/>{messages: [...]}"]
    
    LF["LLaMA-Factory"]
    XT["xtuner"]
    
    GenOutput --> Converter
    Converter --> Alpaca
    Converter --> ShareGPT
    Converter --> ChatML
    
    Alpaca --> LF
    ShareGPT --> LF
    ChatML --> LF
    
    Alpaca --> XT
    ShareGPT --> XT
    ChatML --> XT
```

### Supported Output Formats

GraphGen supports three primary output formats:

| Format | Schema | Primary Use Case | Implementation |
|--------|--------|------------------|----------------|
| **Alpaca** | `{instruction, input, output}` | Instruction-following tasks | `convert_to_alpaca_format()` |
| **ShareGPT** | `{conversations: [{from, value}]}` | Multi-turn conversations | `convert_to_sharegpt_format()` |
| **ChatML** | `{messages: [{role, content}]}` | OpenAI-compatible training | `convert_to_chatml_format()` |

All converter functions are located in `graphgen/utils/format_converter.py` and accept GraphGen's internal `QAPair` dictionary format.

### Framework Integration

**LLaMA-Factory** (https://github.com/hiyouga/LLaMA-Factory):
- Supports 100+ models (Qwen, LLaMA, Mistral, Gemma, etc.)
- Accepts all three format types
- Integration via `data/dataset_info.json` configuration

**xtuner** (https://github.com/InternLM/xtuner):
- Specialized for InternLM series models
- Supports Alpaca and ShareGPT formats
- Integration via Python config files

For detailed integration workflows, format specifications, and configuration examples, see page 8.1.

**Sources**: README.md:61, webui/app.py:167-170

## Deployment Platforms

GraphGen distributes through four primary channels: Hugging Face Spaces, ModelScope Studios, Docker containers, and PyPI package registry. Deployment automation is managed through GitHub Actions workflows.

**Deployment Pipeline Overview**:

```mermaid
graph TB
    Main["main branch<br/>github.com/open-sciencelab/GraphGen"]
    Demo["demo branch<br/>Curated subset"]
    
    SyncWF["sync-demo.yml<br/>.github/workflows/sync-demo.yml"]
    SyncCfg["sync-config.yml<br/>.github/sync-config.yml"]
    
    HFWF["push-to-hf.yml"]
    MSWF["push-to-ms.yml"]
    
    HF["Hugging Face Spaces<br/>huggingface.co/spaces/<br/>chenzihong/GraphGen"]
    MS["ModelScope Studios<br/>modelscope.cn/studios/<br/>chenzihong/GraphGen"]
    Docker["Docker Image<br/>Port 7860"]
    PyPI["PyPI Package<br/>pip install graphg"]
    
    Main -->|"push event"| SyncWF
    SyncWF --> SyncCfg
    SyncCfg --> Demo
    
    Demo -->|"trigger"| HFWF
    Demo -->|"trigger"| MSWF
    
    HFWF --> HF
    MSWF --> MS
    
    Main -.->|"manual"| Docker
    Main -.->|"manual"| PyPI
```

### Deployment Channels

| Channel | URL/Package | Access Method | Update Strategy |
|---------|-------------|---------------|-----------------|
| **Hugging Face Spaces** | `huggingface.co/spaces/chenzihong/GraphGen` | Web browser | Auto-sync via GitHub Actions |
| **ModelScope Studios** | `modelscope.cn/studios/chenzihong/GraphGen` | Web browser | Auto-sync via GitHub Actions |
| **Docker** | `docker pull graphgen:latest` | Container runtime | Manual build/push |
| **PyPI** | `pip install graphg` | Python package manager | Manual release |

### CI/CD Workflow Architecture

**sync-demo.yml** workflow:
- Triggered on push to `main` branch
- Reads file mappings from `.github/sync-config.yml`
- Updates `demo` branch with curated subset of files
- Relocates `webui/app.py` to root as `app.py` (required by Spaces/Studios)

**push-to-hf.yml** workflow:
- Triggered on push to `demo` branch
- Uses `HF_TOKEN` GitHub secret for authentication
- Syncs demo branch to Hugging Face Space repository via rsync

**push-to-ms.yml** workflow:
- Triggered on push to `demo` branch
- Uses `MS_TOKEN` GitHub secret for authentication
- Syncs demo branch to ModelScope Studio repository via rsync

### Example: Demo Branch Sync Configuration

[.github/sync-config.yml:1-17]() defines the file mapping:

```yaml
sync:
  - source: graphgen/
    dest: graphgen/
  - source: webui/
    dest: webui/
  - source: webui/app.py
    dest: app.py
  - source: requirements.txt
    dest: requirements.txt
```

### Docker and PyPI Deployment

**Docker**:
- Build: `docker build -t graphgen .`
- Run: `docker run -p 7860:7860 graphgen`
- Entry point: `python -m webui.app`

**PyPI**:
- Installation: `pip install graphg`
- CLI command: `graphg --output_dir cache`
- Package name: `graphg` (module: `graphgen`)

For detailed workflow specifications, deployment configurations, and troubleshooting guides, see page 8.2.

**Sources**: README.md:130, README.md:170-186, README.md:301-309, .github/workflows/sync-demo.yml:1-97, .github/workflows/push-to-hf.yml:1-51, .github/workflows/push-to-ms.yml:1-51

## External API Configuration

External integrations require API credentials configured via environment variables:

### Database and Search APIs

```bash
# Web Search (optional)
BING_SEARCH_API_KEY=your_bing_api_key
GOOGLE_SEARCH_API_KEY=your_google_api_key
GOOGLE_SEARCH_ENGINE_ID=your_cse_id

# NCBI (optional, for higher rate limits)
NCBI_API_KEY=your_ncbi_api_key
NCBI_EMAIL=your_email@example.com
```

### Deployment Platform Secrets

GitHub Actions workflows require repository secrets:

| Secret Name | Purpose | Scope |
|-------------|---------|-------|
| `HF_TOKEN` | Hugging Face write access | Repository secret |
| `MS_TOKEN` | ModelScope access token | Repository secret |

**Setting Secrets**: Repository Settings → Secrets and variables → Actions → New repository secret

### Security Considerations

- **API Key Storage**: Store API keys in environment variables or secrets management systems (e.g., GitHub Secrets, AWS Secrets Manager)
- **Rate Limiting**: Implement client-side rate limiting to avoid API quota exhaustion
- **Token Rotation**: Regularly rotate API keys and deployment tokens
- **Least Privilege**: Use read-only tokens where possible (e.g., public API searches)
- **Audit Logging**: Monitor API usage through provider dashboards

**Sources**: README.md:191-256, .env.example (referenced but not provided)

## Integration Testing and Validation

When integrating with external systems, GraphGen implements several validation mechanisms:

### Data Source Validation

- **API Connectivity**: Test API endpoints before data retrieval operations
- **Response Parsing**: Validate API response structure matches expected schema
- **Error Handling**: Graceful degradation when external services are unavailable
- **Retry Logic**: Exponential backoff for transient failures

### Output Format Validation

- **Schema Validation**: Ensure generated JSON conforms to target format schemas
- **Field Completeness**: Verify all required fields are populated
- **Content Sanitization**: Escape special characters in JSON strings
- **Deduplication**: Remove duplicate QA pairs before format conversion

### Deployment Verification

- **Workflow Status**: Monitor GitHub Actions workflow execution logs
- **Platform Health**: Check deployment status on Hugging Face/ModelScope after sync
- **Functional Testing**: Manual testing of deployed demos after updates
- **Rollback Capability**: Demo branch can be reverted if sync introduces issues

**Sources**: General software engineering best practices applied in GraphGen

---

