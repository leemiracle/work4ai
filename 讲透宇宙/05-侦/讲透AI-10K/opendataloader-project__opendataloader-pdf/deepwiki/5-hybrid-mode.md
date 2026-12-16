<!-- source: DeepWiki mcp.deepwiki.com · repo opendataloader-project/opendataloader-pdf · page 5 Hybrid Mode · fetched 2026-11-19 -->

# Hybrid Mode

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/hybrid/hybrid-mode-design.md](docs/hybrid/hybrid-mode-design.md)
- [java/opendataloader-pdf-core/src/main/java/org/opendataloader/pdf/hybrid/HybridClientFactory.java](java/opendataloader-pdf-core/src/main/java/org/opendataloader/pdf/hybrid/HybridClientFactory.java)
- [java/opendataloader-pdf-core/src/main/java/org/opendataloader/pdf/hybrid/HybridConfig.java](java/opendataloader-pdf-core/src/main/java/org/opendataloader/pdf/hybrid/HybridConfig.java)
- [java/opendataloader-pdf-core/src/main/java/org/opendataloader/pdf/hybrid/OcrWordInfo.java](java/opendataloader-pdf-core/src/main/java/org/opendataloader/pdf/hybrid/OcrWordInfo.java)
- [java/opendataloader-pdf-core/src/main/java/org/opendataloader/pdf/hybrid/TextSimilarity.java](java/opendataloader-pdf-core/src/main/java/org/opendataloader/pdf/hybrid/TextSimilarity.java)
- [java/opendataloader-pdf-core/src/main/java/org/opendataloader/pdf/processors/HybridDocumentProcessor.java](java/opendataloader-pdf-core/src/main/java/org/opendataloader/pdf/processors/HybridDocumentProcessor.java)
- [java/opendataloader-pdf-core/src/test/java/org/opendataloader/pdf/HybridBackendFailureIntegrationTest.java](java/opendataloader-pdf-core/src/test/java/org/opendataloader/pdf/HybridBackendFailureIntegrationTest.java)
- [java/opendataloader-pdf-core/src/test/java/org/opendataloader/pdf/hybrid/DiskPageImageCacheTest.java](java/opendataloader-pdf-core/src/test/java/org/opendataloader/pdf/hybrid/DiskPageImageCacheTest.java)
- [java/opendataloader-pdf-core/src/test/java/org/opendataloader/pdf/hybrid/OcrStrategyTest.java](java/opendataloader-pdf-core/src/test/java/org/opendataloader/pdf/hybrid/OcrStrategyTest.java)
- [java/opendataloader-pdf-core/src/test/java/org/opendataloader/pdf/hybrid/TextSimilarityTest.java](java/opendataloader-pdf-core/src/test/java/org/opendataloader/pdf/hybrid/TextSimilarityTest.java)
- [java/opendataloader-pdf-core/src/test/java/org/opendataloader/pdf/processors/HybridDocumentProcessorTest.java](java/opendataloader-pdf-core/src/test/java/org/opendataloader/pdf/processors/HybridDocumentProcessorTest.java)

</details>



Hybrid Mode is a dual-path architectural extension of OpenDataLoader PDF that combines deterministic, high-speed Java heuristics with state-of-the-art AI models. By intelligently routing document pages based on their structural complexity, the system achieves a significant accuracy boost—improving table extraction (TEDS) from 0.49 to 0.93—while maintaining performance for simple text-based pages [docs/hybrid/hybrid-mode-design.md:5-7]().

## High-Level Architecture

The hybrid system operates as a "triage-and-route" pipeline. Instead of a monolithic approach where every page is sent to an expensive AI model, the system analyzes page signals to decide between the local **JAVA Path** and the remote **BACKEND Path** [java/opendataloader-pdf-core/src/main/java/org/opendataloader/pdf/processors/HybridDocumentProcessor.java:79-89]().

### System Component Interaction
The following diagram illustrates how the core Java entities interact with the external AI backends via the `HybridDocumentProcessor`.

**Hybrid Routing and Entity Mapping**
```mermaid
graph TD
    subgraph "Java Core (Code Entity Space)"
        A["TriageProcessor"] -- "triageAllPages()" --> B{"TriageDecision"}
        B -- "JAVA" --> C["Java processors"]
        B -- "BACKEND" --> D["HybridDocumentProcessor"]
        D -- "HybridRequest" --> E["HybridClient"]
        F["Result Merger"] -- "Combines" --> C
        F -- "Combines" --> G["HybridSchemaTransformer"]
    end

    subgraph "Hybrid Backend (External Space)"
        E -- "POST /v1/convert/file" --> H["FastAPI / AI API"]
        H --> I["AI Processor (Docling/Hancom)"]
        I -- "JSON Response" --> G
    end

    style A stroke-width:2px
    style D stroke-width:2px
```
Sources: [java/opendataloader-pdf-core/src/main/java/org/opendataloader/pdf/processors/HybridDocumentProcessor.java:76-90](), [docs/hybrid/hybrid-mode-design.md:58-104]()

## Triage Logic and Routing

The `TriageProcessor` serves as the gatekeeper, using a conservative strategy to minimize false negatives (missed tables or OCR needs). It analyzes signals such as the presence of vector graphics, lack of selectable text, or potential table structures to generate a `TriageResult` [java/opendataloader-pdf-core/src/main/java/org/opendataloader/pdf/hybrid/TriageProcessor.java:38-40]().

*   **JAVA Path**: Handles simple text pages using standard processors like `ParagraphProcessor` and `TableBorderProcessor` [docs/hybrid/hybrid-mode-design.md:81-87]().
*   **BACKEND Path**: Routes pages to AI services for OCR, formula extraction, and complex/borderless table detection [java/opendataloader-pdf-core/src/main/java/org/opendataloader/pdf/processors/HybridDocumentProcessor.java:84]().

For details on the decision engine and result merging, see **[Triage and Backend Routing](#5.1)**.

## Hybrid Backend Server

The system supports multiple backends through the `HybridClientFactory` [java/opendataloader-pdf-core/src/main/java/org/opendataloader/pdf/hybrid/HybridClientFactory.java:43-59](). The primary backend is a Python FastAPI server integrating the **Docling** engine, but the architecture also supports **Hancom Document AI** and future integrations like Azure or Google Document AI [java/opendataloader-pdf-core/src/main/java/org/opendataloader/pdf/hybrid/HybridConfig.java:32-43]().

### Backend Capabilities
| Feature | Implementation |
|:---|:---|
| **OCR** | Supports `auto`, `force`, or `off` strategies via `HybridConfig` [java/opendataloader-pdf-core/src/main/java/org/opendataloader/pdf/hybrid/HybridConfig.java:62-70](). |
| **Fail-fast** | Backend failures throw `IOException` by default unless `fallbackToJava` is enabled [java/opendataloader-pdf-core/src/test/java/org/opendataloader/pdf/HybridBackendFailureIntegrationTest.java:42-49](). |
| **Caching** | Supports `memory` or `disk` caching for page images during processing [java/opendataloader-pdf-core/src/main/java/org/opendataloader/pdf/hybrid/HybridConfig.java:71-72](). |

For details on the FastAPI server and model integration, see **[Hybrid Backend Server](#5.2)**.

## Schema Transformation

Because different AI backends use proprietary schemas, the system employs specialized `HybridSchemaTransformer` implementations [java/opendataloader-pdf-core/src/main/java/org/opendataloader/pdf/hybrid/HybridSchemaTransformer.java:34](). These components, such as `DoclingSchemaTransformer` and `HancomAISchemaTransformer`, map external JSON outputs into the unified OpenDataLoader `IObject` entities [java/opendataloader-pdf-core/src/main/java/org/opendataloader/pdf/processors/HybridDocumentProcessor.java:23-34]().

**Entity Space Mapping**
```mermaid
graph LR
    subgraph "External JSON"
        DS["Docling/Hancom JSON"]
    end

    subgraph "Internal Schema (Java)"
        ST["HybridSchemaTransformer"]
        IO["IObject (Semantic Entity)"]
        OW["OcrWordInfo"]
    end

    DS -- "transform()" --> ST
    ST -- "Instantiates" --> IO
    ST -- "Extracts" --> OW
```
Sources: [java/opendataloader-pdf-core/src/main/java/org/opendataloader/pdf/hybrid/HybridSchemaTransformer.java:34](), [java/opendataloader-pdf-core/src/main/java/org/opendataloader/pdf/hybrid/OcrWordInfo.java:27-30]()

## Performance vs. Accuracy Trade-off

Hybrid mode is a configurable trade-off controlled via the `--hybrid` CLI flag [docs/hybrid/hybrid-mode-design.md:12](). It significantly increases table accuracy while introducing a dependency on an external AI server and increasing per-page latency [docs/hybrid/hybrid-mode-design.md:110-115]().

| Metric | Java-only (Local) | Hybrid (Docling) |
|:---|:---|:---|
| **Speed** | ~0.05s / page | ~0.43s / page |
| **Table Accuracy** | 0.49 (TEDS) | 0.93 (TEDS) |
| **Dependencies** | JVM only | JVM + AI Backend |

Sources: [docs/hybrid/hybrid-mode-design.md:10-16](), [java/opendataloader-pdf-core/src/main/java/org/opendataloader/pdf/hybrid/HybridConfig.java:24-30]()

---

