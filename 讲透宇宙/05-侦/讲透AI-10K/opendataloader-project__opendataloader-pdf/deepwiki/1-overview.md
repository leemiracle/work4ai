<!-- source: DeepWiki mcp.deepwiki.com · repo opendataloader-project/opendataloader-pdf · page 1 Overview · fetched 2026-11-19 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [java/opendataloader-pdf-core/src/main/java/org/opendataloader/pdf/api/Config.java](java/opendataloader-pdf-core/src/main/java/org/opendataloader/pdf/api/Config.java)
- [java/opendataloader-pdf-core/src/main/java/org/opendataloader/pdf/processors/DocumentProcessor.java](java/opendataloader-pdf-core/src/main/java/org/opendataloader/pdf/processors/DocumentProcessor.java)
- [node/opendataloader-pdf/src/cli.ts](node/opendataloader-pdf/src/cli.ts)
- [node/opendataloader-pdf/src/index.ts](node/opendataloader-pdf/src/index.ts)
- [python/opendataloader-pdf/src/opendataloader_pdf/__init__.py](python/opendataloader-pdf/src/opendataloader_pdf/__init__.py)
- [python/opendataloader-pdf/src/opendataloader_pdf/wrapper.py](python/opendataloader-pdf/src/opendataloader_pdf/wrapper.py)

</details>



OpenDataLoader PDF is an open-source, multi-language PDF processing system designed to convert complex documents into AI-ready structured data (Markdown, JSON, HTML). It addresses critical challenges in RAG (Retrieval-Augmented Generation) pipelines, including multi-column reading order, table extraction, and AI safety. The system features a deterministic Java core with high-level wrappers for Python and Node.js, and an optional "Hybrid Mode" that routes complex pages to AI backends for state-of-the-art accuracy [README.md:1-40]().

## Core System Architecture

The repository follows a layered architecture. The core logic is implemented in Java, providing high performance and deep PDF structure analysis via the `veraPDF` library [java/opendataloader-pdf-core/src/main/java/org/opendataloader/pdf/processors/DocumentProcessor.java:33-53](). This core is then exposed via a CLI, which is invoked by the Python and Node.js SDKs using subprocess execution [python/opendataloader-pdf/src/opendataloader_pdf/wrapper.py:92-117](), [node/opendataloader-pdf/src/index.ts:27-51]().

### Architectural Layers and Components

```mermaid
graph TD
    subgraph "Language Interface Space"
        PY["python/opendataloader-pdf"]
        JS["node/opendataloader-pdf/src/index.ts"]
        PY_WRAP["wrapper.py"]
        JS_CLI["cli.ts"]
    end

    subgraph "Code Entity Space (Java Core)"
        CLI_JAR["opendataloader-pdf-cli.jar"]
        CORE["org.opendataloader.pdf.processors.DocumentProcessor"]
        CONFIG["org.opendataloader.pdf.api.Config"]
        
        CLI_JAR -- "instantiates" --> CONFIG
        CLI_JAR -- "calls" --> CORE
        CORE -- "reads" --> CONFIG
    end

    subgraph "Hybrid AI Space"
        HYB_SRV["opendataloader-pdf-hybrid (FastAPI)"]
        DOCLING["Docling / EasyOCR / SmolVLM"]
    end

    PY_WRAP -- "subprocess.run(java -jar)" --> CLI_JAR
    JS_CLI -- "child_process.spawn(java -jar)" --> CLI_JAR
    JS_CLI -- "calls" --> JS_INDEX["index.ts: _runForCli"]
    
    CORE -- "routes via Triage" --> HYB_SRV
    HYB_SRV -- "uses" --> DOCLING

    style CORE stroke-dasharray: 5 5
```
**Sources:** [java/opendataloader-pdf-core/src/main/java/org/opendataloader/pdf/processors/DocumentProcessor.java:76-158](), [python/opendataloader-pdf/src/opendataloader_pdf/wrapper.py:79-117](), [node/opendataloader-pdf/src/index.ts:152-186](), [node/opendataloader-pdf/src/cli.ts:54-83]()

## Document Processing Pipeline

The system processes documents through a series of specialized stages: extraction, sanitization, and generation. It transforms raw PDF drawing instructions into a semantic object tree (`IObject`) [java/opendataloader-pdf-core/src/main/java/org/opendataloader/pdf/processors/DocumentProcessor.java:141-158]().

### Data Flow and Transformation

```mermaid
sequenceDiagram
    participant Input as PDF File
    participant Proc as DocumentProcessor::processFile
    participant Extract as DocumentProcessor::extractContents
    participant AI as Hybrid Mode (External)
    participant Filter as ContentSanitizer
    participant Output as Generators (MD/JSON/HTML)

    Input->>Proc: File Path + Config
    Proc->>Extract: Start Phase 1
    
    alt Config.HYBRID_OFF
        Extract->>Extract: Local Java Processing
    else Config.HYBRID_DOCLING
        Extract->>AI: Route to Hybrid Backend
    end
    
    Extract->>Filter: Sanitization (Hidden Text/Tiny Text)
    Filter-->>Proc: ExtractionResult (IObject list)
    
    Proc->>Output: Start Phase 2 (generateOutputs)
    Output->>Output: MarkdownGenerator / JsonWriter
    Output-->>Input: Output Files (.md, .json, .html)
```
**Sources:** [java/opendataloader-pdf-core/src/main/java/org/opendataloader/pdf/processors/DocumentProcessor.java:141-163](), [java/opendataloader-pdf-api/src/main/java/org/opendataloader/pdf/api/Config.java:41-55](), [README.md:11-13]()

## Key Features

### 1. Hybrid AI Mode
OpenDataLoader intelligently routes pages based on complexity. Simple text pages are processed locally using the Java engine for speed (0.015s/page), while pages with complex borderless tables or scanned content are sent to the `opendataloader-pdf-hybrid` backend [README.md:11-32]().
*   **Backends**: Supports `docling`, `hancom`, `azure`, and `google` [java/opendataloader-pdf-api/src/main/java/org/opendataloader/pdf/api/Config.java:41-55]().
*   **Triage**: Can be set to `auto` (dynamic decision) or `full` (send all pages to AI) [java/opendataloader-pdf-api/src/main/java/org/opendataloader/pdf/api/Config.java:57-62]().

### 2. Reading Order (XY-Cut++)
Unlike standard parsers that read left-to-right across the whole page, OpenDataLoader uses the `XYCutPlusPlusSorter` to handle multi-column layouts and scientific papers correctly [java/opendataloader-pdf-core/src/main/java/org/opendataloader/pdf/processors/DocumentProcessor.java:20](). This behavior is configurable via `Config.setReadingOrder()` [java/opendataloader-pdf-api/src/main/java/org/opendataloader/pdf/api/Config.java:37-40]().

### 3. AI Safety & Content Filtering
The system includes a `ContentSanitizer` to protect against indirect prompt injection by filtering content that might mislead an LLM [java/opendataloader-pdf-core/src/main/java/org/opendataloader/pdf/processors/DocumentProcessor.java:30]().
*   **Rules**: Filters include `hidden_text`, `tiny_text`, and `off_page_text`.
*   **Configuration**: Managed via the `FilterConfig` class [java/opendataloader-pdf-api/src/main/java/org/opendataloader/pdf/api/Config.java:88]().

### 4. Tagged PDF & Accessibility
OpenDataLoader is the first open-source tool to generate Tagged PDFs end-to-end, facilitating PDF/UA compliance [README.md:35-40](). It can also leverage existing structure trees (`useStructTree`) to improve extraction accuracy for already-tagged documents [java/opendataloader-pdf-api/src/main/java/org/opendataloader/pdf/api/Config.java:73]().

## Available Interfaces

The system maintains cross-language consistency through a shared configuration model.

| Interface | Primary Entry Point | Implementation |
| :--- | :--- | :--- |
| **CLI** | `opendataloader-pdf` | `opendataloader_pdf.wrapper:main` [python/opendataloader-pdf/src/opendataloader_pdf/wrapper.py:92]() |
| **Python** | `opendataloader_pdf.convert()` | `opendataloader_pdf.convert_generated:convert` [python/opendataloader-pdf/src/opendataloader_pdf/wrapper.py:8]() |
| **Node.js** | `convert()` | `index.ts:convert` [node/opendataloader-pdf/src/index.ts:152]() |
| **Java** | `DocumentProcessor.processFile()` | `DocumentProcessor.java` [java/opendataloader-pdf-core/src/main/java/org/opendataloader/pdf/processors/DocumentProcessor.java:128]() |

## Requirements
*   **Java**: 11 or higher (Required for the core processing engine) [README.md:9]()
*   **Python**: 3.10+ (For Python SDK and Hybrid Backend) [README.md:44]()
*   **Node.js**: Support for ES Modules (For Node.js SDK) [node/opendataloader-pdf/src/index.ts:13]()

**Sources:** [README.md:1-14](), [java/opendataloader-pdf-api/src/main/java/org/opendataloader/pdf/api/Config.java:16-132](), [python/opendataloader-pdf/src/opendataloader_pdf/wrapper.py:1-117](), [node/opendataloader-pdf/src/index.ts:1-164]()

---

