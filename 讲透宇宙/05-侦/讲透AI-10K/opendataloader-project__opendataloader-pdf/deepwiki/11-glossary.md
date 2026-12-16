<!-- source: DeepWiki mcp.deepwiki.com · repo opendataloader-project/opendataloader-pdf · page 11 Glossary · fetched 2026-11-19 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docs/hybrid/hybrid-mode-design.md](docs/hybrid/hybrid-mode-design.md)
- [java/opendataloader-pdf-core/src/main/java/org/opendataloader/pdf/hybrid/ElementMetadata.java](java/opendataloader-pdf-core/src/main/java/org/opendataloader/pdf/hybrid/ElementMetadata.java)
- [java/opendataloader-pdf-core/src/main/java/org/opendataloader/pdf/hybrid/HancomAISchemaTransformer.java](java/opendataloader-pdf-core/src/main/java/org/opendataloader/pdf/hybrid/HancomAISchemaTransformer.java)
- [java/opendataloader-pdf-core/src/main/java/org/opendataloader/pdf/hybrid/HybridSchemaTransformer.java](java/opendataloader-pdf-core/src/main/java/org/opendataloader/pdf/hybrid/HybridSchemaTransformer.java)
- [java/opendataloader-pdf-core/src/main/java/org/opendataloader/pdf/json/serializers/SemanticTextNodeSerializer.java](java/opendataloader-pdf-core/src/main/java/org/opendataloader/pdf/json/serializers/SemanticTextNodeSerializer.java)
- [java/opendataloader-pdf-core/src/main/java/org/opendataloader/pdf/processors/AutoTaggingProcessor.java](java/opendataloader-pdf-core/src/main/java/org/opendataloader/pdf/processors/AutoTaggingProcessor.java)
- [java/opendataloader-pdf-core/src/main/java/org/opendataloader/pdf/processors/HybridDocumentProcessor.java](java/opendataloader-pdf-core/src/main/java/org/opendataloader/pdf/processors/HybridDocumentProcessor.java)
- [java/opendataloader-pdf-core/src/test/java/org/opendataloader/pdf/HybridBackendFailureIntegrationTest.java](java/opendataloader-pdf-core/src/test/java/org/opendataloader/pdf/HybridBackendFailureIntegrationTest.java)
- [java/opendataloader-pdf-core/src/test/java/org/opendataloader/pdf/hybrid/ElementMetadataTest.java](java/opendataloader-pdf-core/src/test/java/org/opendataloader/pdf/hybrid/ElementMetadataTest.java)
- [java/opendataloader-pdf-core/src/test/java/org/opendataloader/pdf/hybrid/HancomAISchemaTransformerTest.java](java/opendataloader-pdf-core/src/test/java/org/opendataloader/pdf/hybrid/HancomAISchemaTransformerTest.java)
- [java/opendataloader-pdf-core/src/test/java/org/opendataloader/pdf/json/serializers/ElementMetadataSerializerTest.java](java/opendataloader-pdf-core/src/test/java/org/opendataloader/pdf/json/serializers/ElementMetadataSerializerTest.java)
- [java/opendataloader-pdf-core/src/test/java/org/opendataloader/pdf/processors/HybridDocumentProcessorTest.java](java/opendataloader-pdf-core/src/test/java/org/opendataloader/pdf/processors/HybridDocumentProcessorTest.java)
- [java/pom.xml](java/pom.xml)
- [node/opendataloader-pdf/src/cli-options.generated.ts](node/opendataloader-pdf/src/cli-options.generated.ts)
- [node/opendataloader-pdf/src/cli.ts](node/opendataloader-pdf/src/cli.ts)
- [node/opendataloader-pdf/src/convert-options.generated.ts](node/opendataloader-pdf/src/convert-options.generated.ts)
- [node/opendataloader-pdf/src/index.ts](node/opendataloader-pdf/src/index.ts)
- [options.json](options.json)
- [python/opendataloader-pdf/src/opendataloader_pdf/__init__.py](python/opendataloader-pdf/src/opendataloader_pdf/__init__.py)
- [python/opendataloader-pdf/src/opendataloader_pdf/cli_options_generated.py](python/opendataloader-pdf/src/opendataloader_pdf/cli_options_generated.py)
- [python/opendataloader-pdf/src/opendataloader_pdf/convert_generated.py](python/opendataloader-pdf/src/opendataloader_pdf/convert_generated.py)
- [python/opendataloader-pdf/src/opendataloader_pdf/wrapper.py](python/opendataloader-pdf/src/opendataloader_pdf/wrapper.py)

</details>



This page provides a comprehensive reference for terms, jargon, and domain-specific concepts used throughout the OpenDataLoader PDF codebase. It serves as a technical bridge for onboarding engineers to understand how abstract document concepts map to concrete Java, Python, and Node.js implementations.

## Core Concepts & Domain Terms

### 1. Hybrid Mode
A dual-path processing architecture that optimizes for both speed and accuracy. It uses a **Triage** mechanism to decide whether a page should be processed by the local Java engine or sent to an external AI-powered backend (e.g., Docling, Hancom AI) for complex element extraction like borderless tables or OCR [java/opendataloader-pdf-core/src/main/java/org/opendataloader/pdf/processors/HybridDocumentProcessor.java:77-89]().

*   **Triage**: The decision engine that analyzes page complexity signals (e.g., presence of tables, scanned images) to determine `JAVA` vs `BACKEND` routing [java/opendataloader-pdf-core/src/main/java/org/opendataloader/pdf/hybrid/TriageProcessor.java:38-40]().
*   **Backend Path**: Routing pages to an external server via `HybridClient` [java/opendataloader-pdf-core/src/main/java/org/opendataloader/pdf/processors/HybridDocumentProcessor.java:84-84]().
*   **Java Path**: Processing simple text pages locally using rule-based extraction [java/opendataloader-pdf-core/src/main/java/org/opendataloader/pdf/processors/HybridDocumentProcessor.java:83-83]().

### 2. Reading Order (XY-Cut++)
A layout analysis algorithm used to determine the logical flow of text in a document, particularly critical for multi-column layouts.

*   **XY-Cut++**: An enhanced version of the recursive XY-cut algorithm used as the default reading order algorithm [options.json:108-109]().
*   **Deterministic**: The algorithm is rule-based and produces consistent output for the same input, crucial for RAG pipelines [README.md:28-30]().

### 3. AI Safety & Content Filtering
A layer designed to protect downstream LLMs from "Indirect Prompt Injection" by removing hidden or suspicious content.

*   **Hidden Text**: Text with transparent color, zero-sized fonts, or placed behind other objects.
*   **Off-Page Content**: Elements rendered outside the visible crop box of the PDF [python/opendataloader-pdf/src/opendataloader_pdf/cli_options_generated.py:55-55]().
*   **Sanitization**: The process of replacing sensitive data like PII (emails, IPs, credit cards) with placeholders [node/opendataloader-pdf/src/cli-options.generated.ts:15-15]().

### 4. Tagged PDF & Auto-Tagging
Metadata embedded within a PDF (often for accessibility/WCAG compliance) that explicitly defines the document's logical structure.

*   **StructTree**: The internal PDF dictionary representing the hierarchy of tags [java/opendataloader-pdf-core/src/main/java/org/opendataloader/pdf/processors/AutoTaggingProcessor.java:94-95]().
*   **Auto-Tagging**: The process of generating a Tagged PDF from an untagged source by reconstructing the structure tree [java/opendataloader-pdf-core/src/main/java/org/opendataloader/pdf/processors/AutoTaggingProcessor.java:80-102]().
*   **Well-Tagged PDF (WTPDF)**: A specification for high-quality tagged PDFs that OpenDataLoader complies with [README.md:40-40]().

---

## Technical Mapping: Concepts to Code

The following diagrams illustrate how high-level system behaviors and configurations map to specific classes and files within the repository.

### Diagram: Hybrid Processing Pipeline
This diagram shows how a document moves from raw input to structured output, identifying the key Java classes responsible for each transformation in hybrid mode.

```mermaid
graph TD
    subgraph "Ingestion_Phase"
        A["Input_PDF"] --> B["HybridDocumentProcessor"]
        B -- "Config" --> C["HybridConfig"]
    end

    subgraph "Analysis_Phase"
        B --> D["TriageProcessor"]
        D -- "Decision: JAVA" --> E["Java_Pipeline"]
        D -- "Decision: BACKEND" --> F["HybridClient"]
    end

    subgraph "Transformation_Phase"
        F -- "JSON_Response" --> G["HybridSchemaTransformer"]
        G -- "Implementation" --> H["DoclingSchemaTransformer"]
        G -- "Implementation" --> I["HancomAISchemaTransformer"]
    end

    subgraph "Merge_and_Output"
        E --> J["Result_Merger"]
        H --> J
        I --> J
        J --> K["Markdown/JSON/HTML_Generators"]
    end

    style B font-weight:bold
    style D font-weight:bold
    style G font-weight:bold
    style H font-style:italic
    style I font-style:italic
```
**Sources**: [java/opendataloader-pdf-core/src/main/java/org/opendataloader/pdf/processors/HybridDocumentProcessor.java:80-89](), [java/opendataloader-pdf-core/src/main/java/org/opendataloader/pdf/hybrid/HancomAISchemaTransformer.java:91-91](), [java/opendataloader-pdf-core/src/main/java/org/opendataloader/pdf/hybrid/HybridClient.java:27-31]()

### Diagram: Cross-Language Options Synchronization
OpenDataLoader uses `options.json` as a single source of truth to ensure the CLI and API options remain consistent across Java, Python, and Node.js.

```mermaid
graph LR
    subgraph "Source_of_Truth"
        A["options.json"]
    end

    subgraph "Python_Generation"
        A -- "generate-options.mjs" --> B["cli_options_generated.py"]
        A -- "generate-options.mjs" --> C["convert_generated.py"]
    end

    subgraph "NodeJS_Generation"
        A -- "generate-options.mjs" --> D["cli-options.generated.ts"]
        A -- "generate-options.mjs" --> E["convert-options.generated.ts"]
    end

    subgraph "Java_Consumption"
        A -- "Resource" --> F["Config.java"]
    end

    style A font-weight:bold
    style B font-style:italic
    style D font-style:italic
```
**Sources**: [options.json:1-3](), [python/opendataloader-pdf/src/opendataloader_pdf/cli_options_generated.py:1-2](), [node/opendataloader-pdf/src/cli-options.generated.ts:1-2](), [python/opendataloader-pdf/src/opendataloader_pdf/convert_generated.py:1-2]()

---

## Glossary Table

| Term | Definition | Code Pointer |
| :--- | :--- | :--- |
| **Bounding Box** | Coordinates `[left, top, right, bottom]` in pixels (backend) or PDF points (core). | `org.verapdf.wcag.algorithms.entities.geometry.BoundingBox` |
| **IObject** | The base interface for extracted semantic entities (Paragraphs, Tables, Figures). | `org.verapdf.wcag.algorithms.entities.IObject` |
| **Docling** | An AI-based PDF parsing engine supported as a hybrid backend. | [node/opendataloader-pdf/src/convert-options.generated.ts:50-50]() |
| **Hancom AI** | A specialized hybrid backend with high-accuracy DLA (Document Layout Analysis). | [java/opendataloader-pdf-core/src/main/java/org/opendataloader/pdf/hybrid/HancomAISchemaTransformer.java:55-62]() |
| **DLA Label** | Integer codes (0-17) used by Hancom AI to classify regions (e.g., 0=DocTitle, 9=Table). | [java/opendataloader-pdf-core/src/main/java/org/opendataloader/pdf/hybrid/HancomAISchemaTransformer.java:98-119]() |
| **TSR** | Table Structure Recognition; AI module for identifying rows/cells in borderless tables. | [java/opendataloader-pdf-core/src/main/java/org/opendataloader/pdf/hybrid/HancomAISchemaTransformer.java:60-60]() |
| **VeraPDF** | The core PDF validation and processing library OpenDataLoader is built upon. | [java/pom.xml:61-62]() |
| **Tagged PDF** | A PDF with a logical structure tree (`/StructTreeRoot`) for accessibility. | [java/opendataloader-pdf-core/src/main/java/org/opendataloader/pdf/processors/AutoTaggingProcessor.java:74-79]() |
| **Hybrid Fallback** | Opt-in mechanism to use the Java pipeline if the AI backend fails. | [python/opendataloader-pdf/src/opendataloader_pdf/convert_generated.py:76-76]() |
| **Triage Decision** | The result of the routing engine (`JAVA` or `BACKEND`). | [java/opendataloader-pdf-core/src/main/java/org/opendataloader/pdf/hybrid/TriageProcessor.java:39-39]() |

**Sources**: [java/opendataloader-pdf-core/src/main/java/org/opendataloader/pdf/processors/HybridDocumentProcessor.java:90-110](), [java/opendataloader-pdf-core/src/main/java/org/opendataloader/pdf/hybrid/HancomAISchemaTransformer.java:98-119](), [options.json:172-211]()