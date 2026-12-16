<!-- source: DeepWiki mcp.deepwiki.com · repo cocoindex-io/cocoindex · page 11 Examples and Use Cases · fetched 2026-11-19 -->

# Examples and Use Cases

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/src/components/Foot.astro](docs/src/components/Foot.astro)
- [docs/src/components/Toc.astro](docs/src/components/Toc.astro)
- [docs/src/components/examples/ExampleCard.astro](docs/src/components/examples/ExampleCard.astro)
- [docs/src/data/docs-meta.json](docs/src/data/docs-meta.json)
- [docs/src/data/examples.ts](docs/src/data/examples.ts)
- [docs/src/data/review-meta.ts](docs/src/data/review-meta.ts)
- [examples/amazon_s3_embedding/pyproject.toml](examples/amazon_s3_embedding/pyproject.toml)
- [examples/code_embedding/pyproject.toml](examples/code_embedding/pyproject.toml)
- [examples/conversation_to_knowledge/README.md](examples/conversation_to_knowledge/README.md)
- [examples/docs_to_knowledge_graph/pyproject.toml](examples/docs_to_knowledge_graph/pyproject.toml)
- [examples/gdrive_text_embedding/pyproject.toml](examples/gdrive_text_embedding/pyproject.toml)
- [examples/image_search/pyproject.toml](examples/image_search/pyproject.toml)
- [examples/manuals_llm_extraction/pyproject.toml](examples/manuals_llm_extraction/pyproject.toml)
- [examples/paper_metadata/pyproject.toml](examples/paper_metadata/pyproject.toml)
- [examples/patient_intake_extraction_baml/pyproject.toml](examples/patient_intake_extraction_baml/pyproject.toml)
- [examples/patient_intake_extraction_dspy/pyproject.toml](examples/patient_intake_extraction_dspy/pyproject.toml)
- [examples/pdf_embedding/pyproject.toml](examples/pdf_embedding/pyproject.toml)
- [examples/postgres_source/pyproject.toml](examples/postgres_source/pyproject.toml)
- [examples/product_recommendation/pyproject.toml](examples/product_recommendation/pyproject.toml)
- [examples/text_embedding/pyproject.toml](examples/text_embedding/pyproject.toml)
- [examples/text_embedding_lancedb/pyproject.toml](examples/text_embedding_lancedb/pyproject.toml)
- [examples/text_embedding_qdrant/pyproject.toml](examples/text_embedding_qdrant/pyproject.toml)

</details>



This page provides a high-level overview of the example projects available in the CocoIndex repository. These examples demonstrate the framework's capabilities in building incremental data pipelines for AI applications, ranging from simple text embedding to complex multimodal search, knowledge graph extraction, streaming integrations, and native Rust SDK applications.

For implementation details, see the respective child pages.

## Example Structure and Organization

CocoIndex examples are self-contained projects located in the `examples/` directory. Each example typically includes a `main.py` defining the pipeline logic using the `coco.App` and `@coco.fn` abstractions, and a `pyproject.toml` for dependency management. Metadata for the documentation site is coordinated via `docs/src/data/examples.ts`.

| Component | Purpose | Location |
|-----------|---------|----------|
| `main.py` | App definition, lifespan management, and processing logic | Root of example directory |
| `pyproject.toml` | Dependencies (e.g., `cocoindex[postgres,sentence_transformers]`) | Root of example directory |
| `examples.ts` | Frontend card metadata, categories, and tags for documentation | `docs/src/data/examples.ts` |

Sources: [examples/text_embedding/main.py:126-130](), [examples/code_embedding/pyproject.toml:1-12](), [docs/src/data/examples.ts:35-51]()

## Use Case Categories

### Text and Code Embedding
These examples demonstrate how to walk local directories, chunk content using the `RecursiveSplitter`, and generate embeddings for semantic search. The `code_embedding` example specifically utilizes syntax-aware chunking by detecting languages via `detect_code_language`.
*   **Key Entities:** `RecursiveSplitter`, `SentenceTransformerEmbedder`, `localfs.walk_dir`, `detect_code_language`.
*   **For details, see [Text and Code Embedding](#11.1).**

Sources: [examples/code_embedding/main.py:29-30](), [examples/code_embedding/main.py:91-106](), [examples/text_embedding/main.py:30-31]()

### PDF and Document Processing
Pipelines for converting unstructured documents into searchable formats. Examples use tools like `pypdf` or `Docling` to transform PDFs to Markdown before embedding and storing.
*   **Key Entities:** `FileLike`, `Docling` (via `DocumentConverter`), `postgres.TableTarget`.
*   **For details, see [PDF and Document Processing](#11.2).**

Sources: [examples/pdf_embedding/main.py:55-70](), [examples/pdf_embedding/pyproject.toml:11-12](), [examples/paper_metadata/pyproject.toml:11-13]()

### Knowledge Graph and Structured Extraction
These examples focus on extracting structured data (Pydantic models) or building relationships between entities using LLMs and tools like DSPy, BAML, or Instructor.
*   **Key Entities:** `IdGenerator`, `pydantic.BaseModel`, `instructor`, `litellm`.
*   **For details, see [Knowledge Graph and Structured Extraction](#11.3).**

Sources: [examples/paper_metadata/pyproject.toml:12-13](), [examples/manuals_llm_extraction/pyproject.toml:9-11](), [docs/src/data/examples.ts:102-117]()

### Cloud Storage and Streaming Integration
Demonstrates ingestion from remote sources like Google Drive, Amazon S3, OCI Object Storage, Azure Blob, and Kafka or Iggy streaming topics. These pipelines often utilize `live=True` for real-time synchronization.
*   **Key Entities:** `google_drive.GoogleDriveSource`, `amazon_s3.S3Source`, `KafkaSource`.
*   **For details, see [Cloud Storage and Streaming Integration](#11.4).**

Sources: [examples/gdrive_text_embedding/main.py:116-121](), [examples/amazon_s3_embedding/main.py:1-10](), [docs/src/data/examples.ts:153-159]()

### Image Search and Multimodal
Advanced pipelines for non-textual data, including CLIP-based image search, multi-vector retrieval using ColPali, face recognition, and audio-to-text transcription.
*   **Key Entities:** `qdrant.CollectionTarget`, `SentenceTransformerEmbedder`.
*   **For details, see [Image Search and Multimodal](#11.5).**

Sources: [examples/image_search/pyproject.toml:9-12](), [examples/image_search/main.py:1-15](), [docs/src/data/examples.ts:146-151]()

### Advanced Pipeline Patterns
Covers complex scenarios like database-to-database synchronization (`postgres_source`), entire session search, file transformations, SEC Edgar analytics, product recommendations, and deploying CocoIndex apps within FastAPI for production use.
*   **Key Entities:** `postgres.PgTableSource`, `coco.App`.
*   **For details, see [Advanced Pipeline Patterns](#11.6).**

Sources: [examples/postgres_source/main.py:1-10](), [examples/text_embedding/main.py:126-130](), [docs/src/data/examples.ts:191-199]()

### Rust SDK Examples
Native Rust implementations of common pipelines in `examples/rust/`, mirroring Python SDK capabilities and demonstrating pure Rust pipeline definitions using the Rust SDK and macro crates.
*   **For details, see [Rust SDK Examples](#11.7).**

Sources: [docs/src/data/docs-meta.json:1-276]()

## Bridging Natural Language to Code Space

The following diagrams map the conceptual "Natural Language" requirements to the specific "Code Entities" used in the examples.

### Data Ingestion and Transformation
This diagram shows how high-level ingestion requests map to specific CocoIndex classes and functions.

```mermaid
graph LR
    subgraph "Natural Language Space"
        walk[""Watch my local folder""]
        chunk[""Split text by paragraphs""]
        embed[""Generate vectors""]
    end

    subgraph "Code Entity Space"
        LocalFS[""localfs.walk_dir(live=True)""]
        Splitter[""RecursiveSplitter()""]
        STEmbedder[""SentenceTransformerEmbedder()""]
    end

    walk --> LocalFS
    chunk --> Splitter
    embed --> STEmbedder
```

Sources: [examples/text_embedding/main.py:47-49](), [examples/text_embedding/main.py:117-122](), [examples/code_embedding/main.py:29-30]()

### Target State Reconciliation
This diagram illustrates how a declaration in Python results in a state change in the external database via target state reconciliation.

```mermaid
graph TD
    subgraph "Python App Logic"
        row_def[""DocEmbedding(dataclass)""]
        decl[""table.declare_row()""]
    end

    subgraph "Rust Engine & Connectors"
        reconcile[""TargetState Reconciliation""]
        pg_target[""postgres.TableTarget""]
    end

    subgraph "External Storage"
        db[""PostgreSQL / pgvector""]
    end

    row_def --> decl
    decl --> reconcile
    reconcile --> pg_target
    pg_target --> db
```

Sources: [examples/text_embedding/main.py:62-70](), [examples/text_embedding/main.py:72-88](), [examples/text_embedding/main.py:104-114]()

## Common Patterns Across Examples

### Lifespan and Resource Provisioning
Most examples use the `@coco.lifespan` decorator to manage external connections (like database pools) and provide them to the environment via `builder.provide()`.

```python
@coco.lifespan
async def coco_lifespan(builder: coco.EnvironmentBuilder) -> AsyncIterator[None]:
    async with asyncpg.create_pool(DATABASE_URL) as pool:
        builder.provide(PG_DB, pool)
        yield
```

Sources: [examples/text_embedding/main.py:52-59](), [examples/code_embedding/main.py:61-69]()

### Incremental Processing with Memoization
The `@coco.fn(memo=True)` decorator is used extensively to skip reprocessing files that haven't changed.

```python
@coco.fn(memo=True)
async def process_file(file: FileLike, table: postgres.TableTarget[DocEmbedding]) -> None:
    text = await file.read_text()
    # ... transformation logic ...
```

Sources: [examples/text_embedding/main.py:91-95](), [examples/code_embedding/main.py:91-95]()

---

