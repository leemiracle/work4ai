<!-- source: DeepWiki mcp.deepwiki.com · repo StarTrail-org/PixelRAG · page 3 Embedding and Indexing Pipeline · fetched 2026-11-13 -->

# Embedding and Indexing Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [embed/src/pixelrag_embed/chunk.py](embed/src/pixelrag_embed/chunk.py)
- [index/src/pixelrag_index/pipelines.py](index/src/pixelrag_index/pipelines.py)
- [tests/test_incremental_rerun.py](tests/test_incremental_rerun.py)
- [tests/test_local_image_orientation.py](tests/test_local_image_orientation.py)

</details>



This page provides a high-level overview of how rendered screenshot tiles are processed into searchable vector indexes within PixelRAG. It covers the end-to-end orchestration handled by `pixelrag_index.pipelines.build` [index/src/pixelrag_index/pipelines.py:88-92](), linking to child pages for detailed technical dives into chunking, embedding, indexing, document sources, and distributed monitoring.

## Overview of the Pipeline

The embedding and indexing pipeline takes visual outputs from the rendering phase (screenshot tiles) and transforms them into a searchable vector database. This entails chunking large tiles, embedding them with a vision-language model, aggregating them into a FAISS IVF/IVFPQ index or Qdrant collection, and monitoring distributed builds.

```mermaid
graph TD
    A["Document Sources\n" + "pixelrag_index.sources"] --> B["Render & Chunk\n" + "pixelrag_embed.chunk"]
    B --> C["Embedding Generation\n" + "pixelrag_embed"]
    C --> D["FAISS / Qdrant Index\n" + "pixelrag_index.pipelines"]
    D --> E["Distributed Monitoring\n" + "pixelrag-monitor"]

    subgraph "Natural Language Space"
        A
        E
    end

    subgraph "Code Entity Space"
        B
        C
        D
    end
```
Sources: [index/src/pixelrag_index/pipelines.py:88-92](), [embed/src/pixelrag_embed/chunk.py:2-10]()

## 3.1. Tile Chunking and Embedding

After documents are rendered into large screenshot tiles (e.g., up to 8192px), they are split into manageable segments via `pixelrag_embed.chunk.chunk_article` [embed/src/pixelrag_embed/chunk.py:67-77](). Standard web tiles are split into 1024px-tall strips [embed/src/pixelrag_embed/chunk.py:49-50](), while wider sources like PDFs use a 2D grid layout [embed/src/pixelrag_embed/chunk.py:7-9](). 

Chunks are subsequently passed to the `Qwen3-VL-Embedding-2B` model to produce `float16` vector representations [embed/src/pixelrag_embed/embed.py:27-41](). For a comprehensive breakdown of CPU/MPS/GPU backends, multi-GPU scaling, and `.npz` storage formats, see [Tile Chunking and Embedding](#3.1).

```mermaid
graph TD
    A["tile_0000.png" + "index/src/pixelrag_index/pipelines.py"] --> B["chunk_article()" + "embed/src/pixelrag_embed/chunk.py"]
    B --> C["chunk_0000_00.png" + "embed/src/pixelrag_embed/chunk.py"]
    C --> D["Qwen3VLForConditionalGeneration" + "embed/src/pixelrag_embed/embed.py"]
    D --> E["float16 Vector" + "embed/src/pixelrag_embed/embed.py"]

    subgraph "Entity Mapping"
        B
        D
    end
```
Sources: [index/src/pixelrag_index/pipelines.py:127-136](), [embed/src/pixelrag_embed/chunk.py:142-182](), [embed/src/pixelrag_embed/embed.py:27-41]()

## 3.2. FAISS Index Construction

Once embeddings are written to disk, `pixelrag build-index` and `pixelrag index` aggregate them into a searchable index [index/src/pixelrag_index/pipelines.py:88-92](). The orchestration logic in `pipelines.py` manages incremental builds, checks for stale tile directories via `_needs_render` [index/src/pixelrag_index/pipelines.py:17-31](), and automatically tunes `nlist` parameters for FAISS IVF indexes.

Alternatively, PixelRAG supports a Qdrant backend for cloud-native vector storage. For details on configuration schemas in `pixelrag.yaml` and index build stages, see [FAISS Index Construction](#3.2).

Sources: [index/src/pixelrag_index/pipelines.py:17-62](), [index/src/pixelrag_index/pipelines.py:88-92]()

## 3.3. Document Sources

PixelRAG ingests content through pluggable source adapters located under `index/src/pixelrag_index/sources/`. These include `LocalSource` for markdown, text, HTML, and images (with automatic department path derivation) [index/src/pixelrag_index/pipelines.py:65-86](), `WebSource` for URL lists, `PdfSource`, and `KiwixSource` for ZIM archive extraction.

For details on source configuration parameters and adapter implementations, see [Document Sources](#3.3).

Sources: [index/src/pixelrag_index/pipelines.py:65-86](), [index/src/pixelrag_index/pipelines.py:95-100]()

## 3.4. Distributed Build Monitoring

To oversee large-scale cluster index construction, the `pixelrag-monitor` dashboard tracks shard coordination via `S3ShardCoordinator`. It reports sliding-window throughput, monitors disk capacities, and runs Gemini-based visual tile quality validations.

For a full overview of dashboard metrics and health checks, see [Distributed Build Monitoring](#3.4).

Sources: [embed/src/pixelrag_embed/chunk.py:11-26]()

---

