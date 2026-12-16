<!-- source: DeepWiki mcp.deepwiki.com · repo QwenLM/Qwen3-Embedding · page 4 Data Infrastructure · fetched 2026-11-18 -->

# Data Infrastructure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitattributes](.gitattributes)
- [evaluation/README.md](evaluation/README.md)

</details>



This document covers the data management strategy and infrastructure for the Qwen3-Embedding repository, including Git LFS configuration for handling large evaluation datasets, storage organization patterns, and the relationship between data management and evaluation workflows. For information about the actual evaluation framework and benchmarks, see [Evaluation Framework](#3). For details about specific datasets and examples, see [Dataset Architecture and Organization](#4.2) and [BelebeleRetrieval Dataset Examples](#4.3).

## Git LFS Configuration System

The repository uses Git Large File Storage (LFS) to efficiently manage large evaluation datasets. This system prevents repository bloat while maintaining version control for substantial JSON and JSONL files containing test corpora, queries, and relevance judgments.

### LFS Filter Configuration

The core LFS configuration is defined in [.gitattributes:1-2](), which automatically routes specific file types through the LFS system:

```
*.json filter=lfs diff=lfs merge=lfs -text
*.jsonl filter=lfs diff=lfs merge=lfs -text
```

This configuration ensures that all JSON and JSONL files are stored as LFS objects rather than direct repository content, enabling efficient handling of evaluation datasets that can range from 18KB to 400KB per file.

### LFS Processing Pipeline

```mermaid
graph TB
    A["Repository Clone"] --> B["LFS Pointer Files"]
    B --> C["git lfs pull"]
    C --> D["Actual Dataset Files"]
    
    E["Dataset Commit"] --> F[".gitattributes Filter"]
    F --> G["LFS Server Upload"]
    G --> H["SHA-256 Hash Storage"]
    
    I["evaluation/mtebdata/"] --> J["*.json Files"]
    I --> K["*.jsonl Files"]
    J --> F
    K --> F
    
    D --> L["Evaluation Scripts"]
    L --> M["run_mteb.sh"]
    L --> N["run_mteb_reranking.sh"]
```

Sources: [.gitattributes:1-2]()

## Data Storage Architecture

The repository organizes evaluation data across multiple directory structures, each serving specific purposes in the evaluation pipeline.

### Evaluation Results Organization

Evaluation outputs follow a standardized directory hierarchy as defined in the evaluation workflow:

```mermaid
graph TD
    A["results/"] --> B["${model_name}/"]
    B --> C["${model_name}/"]
    C --> D["no_revision_available/"]
    
    B2["${reranking_model_name}/"] --> C2["no_model_name_available/"]
    C2 --> D2["no_revision_available/"]
    
    A --> B2
    
    D --> E["Task JSON Files"]
    D2 --> F["Reranking Results"]
    
    G["${retrieval_path}"] --> H["results/${embedding_model_name}"]
    H --> B2
```

The `results` directory structure accommodates both embedding and reranking model outputs, with reranking evaluations depending on retrieval results from embedding models as specified in [evaluation/README.md:20-23]().

Sources: [evaluation/README.md:12](), [evaluation/README.md:24]()

### Dataset Storage Patterns

Large evaluation datasets are organized within the `evaluation/mtebdata/` directory structure, with LFS management ensuring efficient storage and retrieval:

```mermaid
graph LR
    A["evaluation/mtebdata/"] --> B["BelebeleRetrieval/"]
    B --> C["Language Pair Directories"]
    
    C --> D["test_corpus.json"]
    C --> E["test_queries.jsonl"] 
    C --> F["test_relevant_docs.json"]
    
    G[".gitattributes"] --> H["LFS Filter Processing"]
    H --> D
    H --> E
    H --> F
    
    I["Git Repository"] --> J["LFS Pointers"]
    J --> K["LFS Server"]
    K --> L["Actual File Content"]
```

Sources: [.gitattributes:1-2]()

## Evaluation Data Organization

The evaluation system processes data through a structured pipeline that integrates with the Git LFS infrastructure to handle large multilingual datasets efficiently.

### Benchmark Data Flow

```mermaid
graph TB
    A["Benchmark Selection"] --> B["MTEB(eng, v2)"]
    A --> C["MTEB(cmn, v1)"]
    A --> D["MTEB(Code, v1)"]
    A --> E["MTEB(Multilingual, v2)"]
    
    F["run_mteb.sh"] --> G["${model_path}"]
    F --> H["${model_name}"]
    F --> I["${benchmark_name}"]
    
    B --> J["Dataset Loading"]
    C --> J
    D --> J
    E --> J
    
    J --> K["LFS File Retrieval"]
    K --> L["evaluation/mtebdata/"]
    
    M["Evaluation Execution"] --> N["results/${model_name}/${model_name}/no_revision_available/"]
    
    G --> M
    H --> M
    I --> M
    L --> M
```

The evaluation scripts in [evaluation/README.md:6]() coordinate between model processing and dataset access, with LFS ensuring that large datasets are available when needed without impacting repository performance.

Sources: [evaluation/README.md:6](), [evaluation/README.md:11]()

### Reranking Data Dependencies

Reranking evaluations require specific data flow patterns that depend on embedding model results:

```mermaid
graph TD
    A["run_mteb.sh Execution"] --> B["Embedding Results Generation"]
    B --> C["results/${embedding_model_name}/"]
    
    D["run_mteb_reranking.sh"] --> E["${retrieval_path}"]
    E --> C
    
    F["${model_path}"] --> D
    G["${model_name}"] --> D
    H["${benchmark}"] --> D
    
    D --> I["Reranking Evaluation"]
    I --> J["results/${model_name}/no_model_name_available/no_revision_available/"]
    
    K["LFS Dataset Access"] --> L["evaluation/mtebdata/"]
    L --> A
    L --> I
```

The reranking workflow defined in [evaluation/README.md:16]() explicitly depends on retrieval results from embedding models, creating a data dependency chain that the infrastructure must support.

Sources: [evaluation/README.md:16](), [evaluation/README.md:20-23]()

## Data Management Strategy

The repository implements a comprehensive data management strategy that balances storage efficiency with evaluation performance requirements.

### LFS Integration Benefits

The Git LFS configuration provides several key advantages for managing evaluation datasets:

| Benefit | Implementation | Impact |
|---------|----------------|--------|
| Repository Efficiency | Pointer files instead of large datasets | Faster clones and reduced repository size |
| Version Control | SHA-256 hash tracking | Complete dataset versioning |
| Selective Download | On-demand file retrieval | Reduced bandwidth for partial evaluations |
| Storage Deduplication | Content-based addressing | Efficient storage of similar datasets |

### File Type Management

The [.gitattributes:1-2]() configuration specifically targets JSON and JSONL files, which represent the primary data formats used throughout the evaluation infrastructure:

- **JSON files**: Store structured test corpora and relevance judgments
- **JSONL files**: Contain query collections in line-delimited format
- **LFS filters**: Automatically route these files through Git LFS without manual intervention

### Summary Script Integration

The data infrastructure supports result aggregation through standardized paths that the `summary.py` script can process:

```bash
python3 summary.py results/${embedding_model_name}/${embedding_model_name}/no_version_available benchmark_name
python3 summary.py results/${reranking_model_name}/no_model_name/no_version_available benchmark_name
```

This integration ensures that the data storage patterns align with analysis workflows defined in [evaluation/README.md:27-29]().

Sources: [.gitattributes:1-2](), [evaluation/README.md:27-29]()

---

