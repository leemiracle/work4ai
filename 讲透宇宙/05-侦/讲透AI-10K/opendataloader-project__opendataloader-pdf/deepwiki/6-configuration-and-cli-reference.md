<!-- source: DeepWiki mcp.deepwiki.com · repo opendataloader-project/opendataloader-pdf · page 6 Configuration and CLI Reference · fetched 2026-11-19 -->

# Configuration and CLI Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [java/opendataloader-pdf-core/src/main/java/org/opendataloader/pdf/api/Config.java](java/opendataloader-pdf-core/src/main/java/org/opendataloader/pdf/api/Config.java)
- [java/opendataloader-pdf-core/src/main/java/org/opendataloader/pdf/processors/DocumentProcessor.java](java/opendataloader-pdf-core/src/main/java/org/opendataloader/pdf/processors/DocumentProcessor.java)
- [node/opendataloader-pdf/src/cli-options.generated.ts](node/opendataloader-pdf/src/cli-options.generated.ts)
- [node/opendataloader-pdf/src/convert-options.generated.ts](node/opendataloader-pdf/src/convert-options.generated.ts)
- [options.json](options.json)
- [python/opendataloader-pdf/src/opendataloader_pdf/cli_options_generated.py](python/opendataloader-pdf/src/opendataloader_pdf/cli_options_generated.py)
- [python/opendataloader-pdf/src/opendataloader_pdf/convert_generated.py](python/opendataloader-pdf/src/opendataloader_pdf/convert_generated.py)

</details>



This page provides a comprehensive reference for the configuration system of OpenDataLoader PDF. It details the CLI options, the internal `Config` object, and the automated pipeline that ensures configuration parity across Java, Python, and Node.js.

The system uses a "Single Source of Truth" model where all configuration options are defined once and then propagated throughout the multi-language ecosystem.

## High-Level Configuration Architecture

The configuration lifecycle starts in the Java core and is exported to a machine-readable format to drive the generation of wrappers and documentation.

### The Single Source of Truth
The `options.json` file serves as the central repository for all configurable parameters [options.json:1-204](). It defines the name, type, default value, and description for every flag.

### Configuration Flow
The following diagram illustrates how configuration flows from the Java core to the various language wrappers and documentation sites.

**Configuration Synchronization Pipeline**
```mermaid
graph TD
    subgraph "Java Core (Source)"
        CLIOptions["CLIOptions.java"]
        ConfigClass["Config.java"]
    end

    subgraph "Intermediate"
        OptionsJSON["options.json"]
    end

    subgraph "Generated Wrappers"
        PyOptions["cli_options_generated.py"]
        PyConvert["convert_generated.py"]
        NodeOptions["convert-options.generated.ts"]
    end

    subgraph "Documentation"
        CLIDoc["cli-options-reference.mdx"]
        PyDoc["python-convert-options.mdx"]
        NodeDoc["node-convert-options.mdx"]
    end

    CLIOptions -- "npm run sync" --> OptionsJSON
    OptionsJSON -- "generate-options.mjs" --> PyOptions
    OptionsJSON -- "generate-options.mjs" --> PyConvert
    OptionsJSON -- "generate-options.mjs" --> NodeOptions
    OptionsJSON -- "generate-options.mjs" --> CLIDoc
    OptionsJSON -- "generate-options.mjs" --> PyDoc
    OptionsJSON -- "generate-options.mjs" --> NodeDoc
```
**Sources:** [java/opendataloader-pdf-api/src/main/java/org/opendataloader/pdf/api/Config.java:32-132](), [options.json:1-204](), [python/opendataloader-pdf/src/opendataloader_pdf/cli_options_generated.py:11-210](), [node/opendataloader-pdf/src/cli-options.generated.ts:9-41]()

---

## CLI Options and Config API

The `Config` class in the `opendataloader-pdf-api` module is the primary configuration entity used by the `DocumentProcessor` [java/opendataloader-pdf-core/src/main/java/org/opendataloader/pdf/processors/DocumentProcessor.java:128-141](). These options are exposed via the CLI and wrapped by the Python and Node.js APIs.

### Key Configuration Categories
- **Output Control:** Formats (`json`, `markdown`, `html`, `pdf`, `text`, `tagged-pdf`), output directory, and specific page ranges [java/opendataloader-pdf-api/src/main/java/org/opendataloader/pdf/api/Config.java:66-86]().
- **Extraction Logic:** Reading order algorithms (`xycut`, `off`), table detection methods (`default`, `cluster`), and Tagged PDF (`use-struct-tree`) usage [java/opendataloader-pdf-api/src/main/java/org/opendataloader/pdf/api/Config.java:35-38, 73, 78-79, 94-98]().
- **AI Safety:** Content safety filters (managed via `FilterConfig`) and sensitive data sanitization [java/opendataloader-pdf-api/src/main/java/org/opendataloader/pdf/api/Config.java:88, 139-142]().
- **Hybrid Mode:** AI backend routing (`hybrid`), triage modes (`hybrid-mode`), and fallback settings [java/opendataloader-pdf-api/src/main/java/org/opendataloader/pdf/api/Config.java:41-61, 89-90]().
- **Performance:** Multi-threaded page processing via the `threads` option [node/opendataloader-pdf/src/convert-options.generated.ts:68-69]().

For a full list of every flag, its type, and default value, see **[CLI Options and Config API](#6.1)**.

**Sources:** [java/opendataloader-pdf-api/src/main/java/org/opendataloader/pdf/api/Config.java:32-132](), [options.json:1-210](), [node/opendataloader-pdf/src/convert-options.generated.ts:7-70]()

---

## Options Sync and Code Generation

To maintain consistency across Java, Python, and Node.js, the project utilizes an automated synchronization pipeline. This prevents "configuration drift" where one language wrapper supports features that another does not.

### The `npm run sync` Pipeline
The pipeline is orchestrated via Node.js scripts and ensures that `options.json` correctly populates the language wrappers:
1. **Export:** The Java CLI tool exports the current state of options into `options.json`.
2. **Generate Options:** `generate-options.mjs` reads `options.json` and writes language-specific source files:
    - **Python:** `cli_options_generated.py` defines metadata [python/opendataloader-pdf/src/opendataloader_pdf/cli_options_generated.py:11-210]() and `convert_generated.py` provides the `convert()` function [python/opendataloader-pdf/src/opendataloader_pdf/convert_generated.py:12-45]().
    - **Node.js:** `convert-options.generated.ts` defines the `ConvertOptions` interface [node/opendataloader-pdf/src/convert-options.generated.ts:7-70]() and `cli-options.generated.ts` registers them with the CLI [node/opendataloader-pdf/src/cli-options.generated.ts:9-41]().
3. **Generate Schema:** `generate-schema.mjs` produces a JSON schema for validation.

**Code Entity Mapping**
```mermaid
classDiagram
    class Config {
        +String readingOrder
        +String tableMethod
        +boolean useStructTree
        +HybridConfig hybridConfig
    }
    class ConvertOptions {
        +readingOrder?: string
        +tableMethod?: string
        +useStructTree?: boolean
    }
    class Python_convert {
        +reading_order: str
        +table_method: str
        +use_struct_tree: bool
    }
    Config --|> ConvertOptions : "Generates TS Interface"
    Config --|> Python_convert : "Generates Python Function"
```
**Sources:** [java/opendataloader-pdf-api/src/main/java/org/opendataloader/pdf/api/Config.java:32-93](), [python/opendataloader-pdf/src/opendataloader_pdf/convert_generated.py:12-45](), [node/opendataloader-pdf/src/convert-options.generated.ts:7-70]()

For a detailed explanation of the generation scripts and how to run the pipeline, see **[Options Sync and Code Generation](#6.2)**.

---

## Child Pages
- **[CLI Options and Config API](#6.1)**: Detailed reference of all available parameters and the Java `Config` class API.
- **[Options Sync and Code Generation](#6.2)**: Technical guide to the `npm run sync` pipeline and the `options.json` schema.

---

