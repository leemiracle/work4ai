# Page: Overview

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

# Page: Core Architecture

# Core Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/release.yml](.github/workflows/release.yml)
- [README.md](README.md)
- [java/opendataloader-pdf-cli/pom.xml](java/opendataloader-pdf-cli/pom.xml)
- [java/opendataloader-pdf-core/pom.xml](java/opendataloader-pdf-core/pom.xml)
- [java/opendataloader-pdf-core/src/main/java/org/opendataloader/pdf/api/Config.java](java/opendataloader-pdf-core/src/main/java/org/opendataloader/pdf/api/Config.java)
- [java/opendataloader-pdf-core/src/main/java/org/opendataloader/pdf/processors/DocumentProcessor.java](java/opendataloader-pdf-core/src/main/java/org/opendataloader/pdf/processors/DocumentProcessor.java)
- [java/opendataloader-pdf-core/src/test/java/org/opendataloader/pdf/api/cli/CLIOptionsContentSafetyTest.java](java/opendataloader-pdf-core/src/test/java/org/opendataloader/pdf/api/cli/CLIOptionsContentSafetyTest.java)
- [node/opendataloader-pdf/src/cli.ts](node/opendataloader-pdf/src/cli.ts)
- [node/opendataloader-pdf/src/index.ts](node/opendataloader-pdf/src/index.ts)
- [python/opendataloader-pdf/.gitignore](python/opendataloader-pdf/.gitignore)
- [python/opendataloader-pdf/src/opendataloader_pdf/__init__.py](python/opendataloader-pdf/src/opendataloader_pdf/__init__.py)
- [python/opendataloader-pdf/src/opendataloader_pdf/wrapper.py](python/opendataloader-pdf/src/opendataloader_pdf/wrapper.py)

</details>



This document explains the multi-layered architecture of the opendataloader-pdf system, including the Java core implementation, language-specific wrappers, and deployment methods. The system follows a core-wrapper pattern where a Java library provides the fundamental PDF processing capabilities, while language-specific wrappers provide idiomatic interfaces for Python and Node.js ecosystems.

## System Overview

The opendataloader-pdf system implements a multi-layered architecture designed for cross-language compatibility and ease of deployment. The core PDF processing logic is implemented in Java, with wrapper layers providing native interfaces for Python and Node.js environments.

### Architecture Layers

```mermaid
graph TB
    subgraph "Language Interfaces"
        PythonAPI["Python API<br/>opendataloader_pdf.convert()"]
        NodeAPI["Node.js API<br/>convert(inputPaths, options)"]
        JavaAPI["Java API<br/>DocumentProcessor.processFile()"]
        CLIInterface["CLI Interface<br/>java -jar opendataloader-pdf-cli.jar"]
    end
    
    subgraph "Core Implementation"
        CoreLib["opendataloader-pdf-core<br/>org.opendataloader.pdf.processors.DocumentProcessor"]
        CLIMain["opendataloader-pdf-cli<br/>org.opendataloader.pdf.cli.CLIMain"]
    end
    
    subgraph "External Dependencies"
        VeraPDF["VeraPDF Libraries<br/>validation-model, wcag-algorithms"]
        CommonsCLI["Apache Commons CLI<br/>Command-line parsing"]
    end
    
    subgraph "Deployment Artifacts"
        CoreJAR["opendataloader-pdf-core.jar<br/>Library JAR"]
        CLIJAR["opendataloader-pdf-cli.jar<br/>Executable JAR"]
        PythonWheel["opendataloader-pdf<br/>Python package + embedded JAR"]
        NodePackage["@opendataloader/pdf<br/>Node.js package + JAR"]
    end
    
    JavaAPI --> CoreLib
    CLIInterface --> CLIMain
    CLIMain --> CoreLib
    PythonAPI --> CLIInterface
    NodeAPI --> CLIInterface
    
    CoreLib --> VeraPDF
    CLIMain --> CommonsCLI
    
    CoreLib --> CoreJAR
    CLIMain --> CLIJAR
    PythonAPI --> PythonWheel
    NodeAPI --> NodePackage
```

Sources: [java/opendataloader-pdf-core/pom.xml:37-63](), [java/opendataloader-pdf-cli/pom.xml:37-57](), [java/opendataloader-pdf-core/src/main/java/org/opendataloader/pdf/processors/DocumentProcessor.java:76-77](), [python/opendataloader-pdf/src/opendataloader_pdf/wrapper.py:79-89](), [node/opendataloader-pdf/src/index.ts:152-164]()

### Component Dependencies

The system's dependency structure follows a clear hierarchy where higher-level components depend on lower-level ones, with external libraries providing specialized PDF processing capabilities.

```mermaid
graph TD
    subgraph "Application Layer"
        PythonWrapper["opendataloader_pdf.wrapper<br/>convert() function"]
        NodeWrapper["node/src/index.ts<br/>convert() function"]
        DirectCLI["Direct CLI Usage<br/>java -jar"]
    end
    
    subgraph "CLI Layer"
        CLIJar["opendataloader-pdf-cli.jar<br/>org.opendataloader.pdf.cli.CLIMain"]
    end
    
    subgraph "Core Library Layer"
        CoreAPI["opendataloader-pdf-core<br/>Config, DocumentProcessor"]
    end
    
    subgraph "Foundation Libraries"
        ValidationModel["org.verapdf.validation-model"]
        WCAGAlgs["org.verapdf.wcag-algorithms"]
        CommonsCLI["commons-cli"]
    end
    
    subgraph "External Repositories"
        MavenCentral["Maven Central<br/>Standard dependencies"]
    end
    
    PythonWrapper --> CLIJar
    NodeWrapper --> CLIJar
    DirectCLI --> CLIJar
    CLIJar --> CoreAPI
    CLIJar --> CommonsCLI
    CoreAPI --> ValidationModel
    CoreAPI --> WCAGAlgs
    CommonsCLI --> MavenCentral
```

Sources: [java/opendataloader-pdf-core/pom.xml:38-74](), [java/opendataloader-pdf-cli/pom.xml:38-46](), [python/opendataloader-pdf/src/opendataloader_pdf/wrapper.py:8-9](), [node/opendataloader-pdf/src/index.ts:31-49]()

## Build and Packaging Architecture

The system uses a coordinated build pipeline across Maven, Hatch (Python), and pnpm (Node.js) to ensure the Java CLI artifact is correctly embedded in all distribution formats.

### Maven Module Structure

The Java components are organized as a multi-module Maven project with shared configuration and coordinated builds. For details, see [Java Core Library](#2.1).

| Module | Artifact ID | Purpose |
|--------|-------------|---------|
| Core | `opendataloader-pdf-core` | PDF processing library and semantic extraction logic [java/opendataloader-pdf-core/pom.xml:31]() |
| CLI | `opendataloader-pdf-cli` | Command-line interface and fat-JAR packaging [java/opendataloader-pdf-cli/pom.xml:31]() |

Sources: [java/opendataloader-pdf-core/pom.xml:31-35](), [java/opendataloader-pdf-cli/pom.xml:31-35](), [java/opendataloader-pdf-cli/pom.xml:66-133]()

### Cross-Language Packaging Strategy

Each language wrapper implements a build-time hook or setup script to copy the latest Java CLI JAR into its own package structure before distribution.

```mermaid
graph LR
    subgraph "Java Build"
        MavenBuild["mvn package<br/>maven-shade-plugin"]
        CLIJarOutput["opendataloader-pdf-cli.jar<br/>target/"]
    end
    
    subgraph "Python Build"
        BuildAll["scripts/build-all.sh"]
        PythonWheel["opendataloader-pdf.whl"]
    end
    
    subgraph "Node.js Build"
        PnpmBuild["pnpm run build"]
        NodeJarCopy["Copy to<br/>lib/"]
        NodePackage["@opendataloader/pdf"]
    end
    
    MavenBuild --> CLIJarOutput
    CLIJarOutput --> BuildAll
    BuildAll --> PythonWheel
    
    CLIJarOutput --> NodeJarCopy
    PnpmBuild --> NodeJarCopy
    NodeJarCopy --> NodePackage
```

Sources: [java/opendataloader-pdf-cli/pom.xml:106-110](), [node/opendataloader-pdf/src/index.ts:16-17](), [node/opendataloader-pdf/src/index.ts:31-37](), [.github/workflows/release.yml:67-68]()

## Language Wrappers

### Java Core Library
The foundational layer built on VeraPDF for semantic analysis and WCAG compliance. The `DocumentProcessor` class coordinates extraction and output generation [java/opendataloader-pdf-core/src/main/java/org/opendataloader/pdf/processors/DocumentProcessor.java:76-77](). It produces the `opendataloader-pdf-cli.jar` used by all other layers.
For details, see [Java Core Library](#2.1).

### Python Wrapper
A Python package that wraps the Java CLI using `subprocess`. It provides a `convert()` function [python/opendataloader-pdf/src/opendataloader_pdf/wrapper.py:79]() that maps Python keyword arguments to CLI flags. It replaces the deprecated `run()` function [python/opendataloader-pdf/src/opendataloader_pdf/wrapper.py:16-56]().
For details, see [Python Wrapper](#2.2).

### Node.js Wrapper
A TypeScript-based wrapper providing an asynchronous `convert()` interface [node/opendataloader-pdf/src/index.ts:152-164](). It executes the bundled JAR using `child_process.spawn` [node/opendataloader-pdf/src/index.ts:51]() and manages Java's stdout/stderr streams.
For details, see [Node.js Wrapper](#2.3).

---

# Page: Java Core Library

# Java Core Library

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/release.yml](.github/workflows/release.yml)
- [java/opendataloader-pdf-cli/pom.xml](java/opendataloader-pdf-cli/pom.xml)
- [java/opendataloader-pdf-cli/src/main/java/org/opendataloader/pdf/cli/CLIMain.java](java/opendataloader-pdf-cli/src/main/java/org/opendataloader/pdf/cli/CLIMain.java)
- [java/opendataloader-pdf-cli/src/test/java/org/opendataloader/pdf/cli/CLIMainTest.java](java/opendataloader-pdf-cli/src/test/java/org/opendataloader/pdf/cli/CLIMainTest.java)
- [java/opendataloader-pdf-core/pom.xml](java/opendataloader-pdf-core/pom.xml)
- [java/opendataloader-pdf-core/src/main/java/org/opendataloader/pdf/api/OpenDataLoaderPDF.java](java/opendataloader-pdf-core/src/main/java/org/opendataloader/pdf/api/OpenDataLoaderPDF.java)
- [java/opendataloader-pdf-core/src/main/java/org/opendataloader/pdf/exceptions/EncryptedTaggedPdfNotSupportedException.java](java/opendataloader-pdf-core/src/main/java/org/opendataloader/pdf/exceptions/EncryptedTaggedPdfNotSupportedException.java)
- [java/opendataloader-pdf-core/src/main/java/org/opendataloader/pdf/exceptions/InvalidPdfFileException.java](java/opendataloader-pdf-core/src/main/java/org/opendataloader/pdf/exceptions/InvalidPdfFileException.java)
- [java/opendataloader-pdf-core/src/test/java/org/opendataloader/pdf/api/cli/CLIOptionsContentSafetyTest.java](java/opendataloader-pdf-core/src/test/java/org/opendataloader/pdf/api/cli/CLIOptionsContentSafetyTest.java)
- [java/opendataloader-pdf-core/src/test/java/org/opendataloader/pdf/processors/DocumentProcessorMagicNumberTest.java](java/opendataloader-pdf-core/src/test/java/org/opendataloader/pdf/processors/DocumentProcessorMagicNumberTest.java)
- [python/opendataloader-pdf/.gitignore](python/opendataloader-pdf/.gitignore)

</details>



This document covers the Java implementation that forms the foundation of the opendataloader-pdf system. The Java core library (`opendataloader-pdf-core`) provides the PDF processing engine and API, while the CLI component (`opendataloader-pdf-cli`) wraps it for command-line usage and serves as the executable that language wrappers invoke.

For information about how Python and Node.js wrappers invoke this Java CLI, see [Python Wrapper](#2.2) and [Node.js Wrapper](#2.3). For details about the CI/CD pipeline that builds and publishes these Java artifacts, see [CI/CD Pipeline](#8.2).

## Maven Module Structure

The Java implementation is organized as a multi-module Maven project with two primary components: the core library and the CLI wrapper.

### Maven Module Architecture

```mermaid
graph TB
    Parent["opendataloader-pdf-parent<br/>java/pom.xml<br/>groupId: org.opendataloader<br/>artifactId: opendataloader-pdf-parent"]
    
    Core["opendataloader-pdf-core<br/>java/opendataloader-pdf-core/<br/>groupId: org.opendataloader<br/>artifactId: opendataloader-pdf-core"]
    
    CLI["opendataloader-pdf-cli<br/>java/opendataloader-pdf-cli/<br/>groupId: org.opendataloader<br/>artifactId: opendataloader-pdf-cli"]
    
    Parent --> Core
    Parent --> CLI
    Core --> CLI
    
    subgraph "Published Artifacts"
        CoreJAR["opendataloader-pdf-core-*.jar<br/>Library JAR"]
        CLIJAR["opendataloader-pdf-cli-*.jar<br/>Executable Shaded JAR"]
    end
    
    Core --> CoreJAR
    CLI --> CLIJAR
    
    subgraph "Language Wrappers"
        PythonWrapper["Python Package<br/>Invokes CLI JAR"]
        NodeWrapper["Node.js Package<br/>Invokes CLI JAR"]
    end
    
    CLIJAR --> PythonWrapper
    CLIJAR --> NodeWrapper
```

Sources: [java/opendataloader-pdf-core/pom.xml:24-31](), [java/opendataloader-pdf-cli/pom.xml:24-31](), [java/opendataloader-pdf-cli/pom.xml:38-42](), [.github/workflows/release.yml:99-111]()

The `opendataloader-pdf-core` provides the PDF processing library [java/opendataloader-pdf-core/pom.xml:31-35](), while `opendataloader-pdf-cli` depends on the core [java/opendataloader-pdf-cli/pom.xml:38-42]() and creates an executable JAR that serves as the entry point for language wrappers.

## Core Library Dependencies

The core library depends on VeraPDF libraries for PDF processing and WCAG accessibility analysis.

### Core Dependency Graph

```mermaid
graph TB
    Core["opendataloader-pdf-core<br/>org.opendataloader"]
    
    ValidationModel["validation-model<br/>org.verapdf<br/>Version: ${verapdf.version}"]
    
    WCAGValidation["wcag-validation<br/>org.verapdf<br/>Version: ${verapdf.version}"]

    WCAGAlgs["wcag-algorithms<br/>org.verapdf<br/>Version: ${verapdf.wcag.algs.version}"]
    
    OkHttp["okhttp<br/>com.squareup.okhttp3<br/>Version: 4.12.0"]
    
    JUnit["junit-jupiter<br/>org.junit.jupiter<br/>Scope: test"]
    
    Core --> ValidationModel
    Core --> WCAGValidation
    Core --> WCAGAlgs
    Core --> OkHttp
    Core --> JUnit
    
    subgraph "Excluded Dependencies"
        FeatureReporting["feature-reporting<br/>(excluded)"]
        JacocoPlugin["jacoco-maven-plugin<br/>(excluded)"]
    end
    
    ValidationModel -.-> FeatureReporting
    ValidationModel -.-> JacocoPlugin
    WCAGValidation -.-> JacocoPlugin
    WCAGAlgs -.-> JacocoPlugin
```

Sources: [java/opendataloader-pdf-core/pom.xml:38-105]()

The core library utilizes VeraPDF for document validation and WCAG compliance checks [java/opendataloader-pdf-core/pom.xml:38-74](). It also includes OkHttp for network communication [java/opendataloader-pdf-core/pom.xml:85-88](), which is used by the hybrid mode clients to communicate with AI backends.

## CLI Component

The CLI module wraps the core library and creates a self-contained executable JAR using the `maven-shade-plugin`. This JAR serves as the interface for both direct command-line usage and programmatic invocation by language wrappers.

### CLI Implementation and Build

```mermaid
graph TB
    CLI["opendataloader-pdf-cli<br/>org.opendataloader"]
    
    CoreDep["opendataloader-pdf-core<br/>${project.version}<br/>Internal dependency"]
    
    CommonsCLI["commons-cli<br/>Apache Commons CLI"]
    
    ShadePlugin["maven-shade-plugin<br/>Creates fat JAR"]
    
    MainClass["org.opendataloader.pdf.cli.CLIMain<br/>Entry point class"]
    
    ShadedJAR["opendataloader-pdf-cli-*.jar<br/>Self-contained executable"]
    
    CLI --> CoreDep
    CLI --> CommonsCLI
    CLI --> ShadePlugin
    
    ShadePlugin --> MainClass
    ShadePlugin --> ShadedJAR
    
    subgraph "Excluded from Shaded JAR"
        ManifestFiles["META-INF/*.MF"]
        SignatureFiles["META-INF/*.SF, *.DSA, *.RSA"]
        ModuleInfo["module-info.class"]
    end
    
    ShadePlugin -.-> ManifestFiles
    ShadePlugin -.-> SignatureFiles
    ShadePlugin -.-> ModuleInfo
```

Sources: [java/opendataloader-pdf-cli/pom.xml:38-46](), [java/opendataloader-pdf-cli/pom.xml:66-133](), [java/opendataloader-pdf-cli/src/main/java/org/opendataloader/pdf/cli/CLIMain.java:33-35]()

The Shade plugin configuration [java/opendataloader-pdf-cli/pom.xml:66-133]() creates a fat JAR. The entry point is `CLIMain.main(String[] args)` [java/opendataloader-pdf-cli/src/main/java/org/opendataloader/pdf/cli/CLIMain.java:57-62](), which delegates to `run(String[] args)` [java/opendataloader-pdf-cli/src/main/java/org/opendataloader/pdf/cli/CLIMain.java:70-118]().

## API Surface and Data Flow

The core library exposes its functionality through the `org.opendataloader.pdf.api` package. The `OpenDataLoaderPDF` class serves as the primary entry point for processing.

### API Processing Flow

```mermaid
sequenceDiagram
    participant User as "CLIMain / Java App"
    participant API as "OpenDataLoaderPDF"
    participant Proc as "DocumentProcessor"
    participant Hybrid as "HybridClientFactory"
    
    User->>API: processFile(path, config)
    API->>Proc: processFile(path, config)
    Proc->>Proc: [Pipeline Execution]
    User->>API: shutdown()
    API->>Hybrid: shutdown()
    Hybrid-->>Hybrid: Release HTTP thread pools
```

Sources: [java/opendataloader-pdf-core/src/main/java/org/opendataloader/pdf/api/OpenDataLoaderPDF.java:39-51](), [java/opendataloader-pdf-cli/src/main/java/org/opendataloader/pdf/cli/CLIMain.java:115-115]()

The `processFile` method [java/opendataloader-pdf-core/src/main/java/org/opendataloader/pdf/api/OpenDataLoaderPDF.java:39-41]() delegates to the `DocumentProcessor` to handle the actual PDF extraction pipeline. After processing is complete, `OpenDataLoaderPDF.shutdown()` [java/opendataloader-pdf-core/src/main/java/org/opendataloader/pdf/api/OpenDataLoaderPDF.java:49-51]() should be called to release resources such as HTTP client thread pools used in hybrid mode.

### Error Handling and Exit Codes

The CLI implementation ensures that processing failures are correctly propagated to the environment through exit codes:

| Exit Code | Meaning | Source |
| :--- | :--- | :--- |
| `0` | Success or Help printed | [java/opendataloader-pdf-cli/src/main/java/org/opendataloader/pdf/cli/CLIMain.java:85-91]() |
| `1` | Processing Failure (e.g., malformed PDF, backend error) | [java/opendataloader-pdf-cli/src/main/java/org/opendataloader/pdf/cli/CLIMain.java:117-117]() |
| `2` | CLI Usage Error (e.g., invalid arguments) | [java/opendataloader-pdf-cli/src/main/java/org/opendataloader/pdf/cli/CLIMain.java:79-103]() |

The system uses specific exception types to categorize failures:
*   `InvalidPdfFileException`: Thrown when a file lacks the `%PDF-` header or has corrupted/truncated content [java/opendataloader-pdf-core/src/main/java/org/opendataloader/pdf/exceptions/InvalidPdfFileException.java:21-32]().
*   `EncryptedTaggedPdfNotSupportedException`: Thrown when trying to generate tagged output for an encrypted document [java/opendataloader-pdf-core/src/main/java/org/opendataloader/pdf/exceptions/EncryptedTaggedPdfNotSupportedException.java:21-28]().

Sources: [java/opendataloader-pdf-cli/src/main/java/org/opendataloader/pdf/cli/CLIMain.java:70-118](), [java/opendataloader-pdf-cli/src/test/java/org/opendataloader/pdf/cli/CLIMainTest.java:118-121](), [java/opendataloader-pdf-core/src/test/java/org/opendataloader/pdf/processors/DocumentProcessorMagicNumberTest.java:56-74]()

## Integration with Language Wrappers

The Java CLI JAR is bundled into the Python and Node.js packages during their respective release processes.

### Release and Bundling Process

During a release [ .github/workflows/release.yml:1-17 ](), the following steps are performed:
1.  **Java Build**: The project is built using Maven with Java 21 [ .github/workflows/release.yml:33-44 ]().
2.  **CLI Packaging**: The `opendataloader-pdf-cli` JAR is packaged into a ZIP file along with legal notices and the `THIRD_PARTY` directory [ .github/workflows/release.yml:99-111 ]().
3.  **Deployment**: The core library is deployed to Maven Central [ .github/workflows/release.yml:73-82 ](), while the CLI JAR is attached to the GitHub Release [ .github/workflows/release.yml:113-124 ]().

Sources: [.github/workflows/release.yml:1-147](), [python/opendataloader-pdf/.gitignore:7-7]()

---

# Page: Python Wrapper

# Python Wrapper

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [examples/python/rag/requirements.txt](examples/python/rag/requirements.txt)
- [node/opendataloader-pdf/src/cli.ts](node/opendataloader-pdf/src/cli.ts)
- [node/opendataloader-pdf/src/index.ts](node/opendataloader-pdf/src/index.ts)
- [package.json](package.json)
- [python/opendataloader-pdf-mcp/uv.lock](python/opendataloader-pdf-mcp/uv.lock)
- [python/opendataloader-pdf/pyproject.toml](python/opendataloader-pdf/pyproject.toml)
- [python/opendataloader-pdf/src/opendataloader_pdf/__init__.py](python/opendataloader-pdf/src/opendataloader_pdf/__init__.py)
- [python/opendataloader-pdf/src/opendataloader_pdf/runner.py](python/opendataloader-pdf/src/opendataloader_pdf/runner.py)
- [python/opendataloader-pdf/src/opendataloader_pdf/wrapper.py](python/opendataloader-pdf/src/opendataloader_pdf/wrapper.py)
- [python/opendataloader-pdf/tests/test_runner.py](python/opendataloader-pdf/tests/test_runner.py)
- [python/opendataloader-pdf/uv.lock](python/opendataloader-pdf/uv.lock)
- [scripts/run-cli.sh](scripts/run-cli.sh)

</details>



The Python wrapper provides a native Python interface to the opendataloader-pdf Java core library. It functions as a subprocess wrapper around the Java CLI tool, handling parameter mapping, JAR file distribution, and process management to deliver a seamless Python integration experience.

For information about the underlying Java implementation, see [Java Core Library](2.1). For Node.js integration, see [Node.js Wrapper](2.3).

## Package Structure and Distribution

The Python package follows a wrapper architecture where the Java CLI JAR is embedded within the Python distribution package, enabling standalone installation without requiring separate Java artifact management.

### Build System Architecture

```mermaid
graph TD
    subgraph "Build Process [hatch_build.py]"
        hatch["Hatch Build Hook"]
        mvn["Maven Build (mvn package)"]
        jarfile["opendataloader-pdf-cli-*.jar"]
    end
    
    subgraph "Source Structure [src/opendataloader_pdf/]"
        wrapper["wrapper.py"]
        runner["runner.py"]
        gen_conv["convert_generated.py"]
        gen_cli["cli_options_generated.py"]
        init["__init__.py"]
    end
    
    subgraph "Package Distribution [Wheel]"
        embeddedjar["jar/opendataloader-pdf-cli.jar"]
        licenses["LICENSE, NOTICE, THIRD_PARTY/"]
        py_files["*.py"]
    end
    
    mvn --> jarfile
    hatch --> jarfile
    jarfile --> embeddedjar
    hatch --> licenses
    wrapper --> py_files
    runner --> py_files
    gen_conv --> py_files
    gen_cli --> py_files
    init --> py_files
```

The build process utilizes `hatch_build.py` to manage the inclusion of the Java CLI JAR and legal files into the Python package structure during build time. The `pyproject.toml` configuration explicitly identifies these files as build artifacts to be included in the final wheel.

Sources: [python/opendataloader-pdf/pyproject.toml:32-44](), [python/opendataloader-pdf/pyproject.toml:56-57](), [python/opendataloader-pdf/src/opendataloader_pdf/wrapper.py:7-12]()

### Package Configuration

| Component | Location | Purpose |
|-----------|----------|---------|
| `wrapper.py` | `src/opendataloader_pdf/` | Entry points and legacy `run()` function |
| `convert_generated.py` | `src/opendataloader_pdf/` | Auto-generated type-safe `convert()` interface |
| `cli_options_generated.py` | `src/opendataloader_pdf/` | Auto-generated CLI argument parser logic |
| `runner.py` | `src/opendataloader_pdf/` | Logic for locating and executing the bundled JAR |
| `__init__.py` | `src/opendataloader_pdf/` | Package exports for `run`, `convert`, and `run_jar` |

Sources: [python/opendataloader-pdf/src/opendataloader_pdf/wrapper.py:7-12](), [python/opendataloader-pdf/src/opendataloader_pdf/runner.py:1-13]()

## Runtime Execution Flow

The Python wrapper implements a subprocess-based execution pattern that locates the embedded JAR file, constructs CLI arguments from Python keyword arguments, and manages the Java process lifecycle.

### Process Architecture

```mermaid
graph TD
    subgraph "Python Process [opendataloader_pdf]"
        user_call["convert() / run()"]
        arg_gen["convert_generated.py"]
        runner["runner.py: run_jar()"]
        subprocess["subprocess.Popen() / subprocess.run()"]
    end
    
    subgraph "Java Process [External JVM]"
        jvm["java -jar"]
        cli_jar["opendataloader-pdf-cli.jar"]
    end
    
    user_call --> arg_gen
    arg_gen --> runner
    runner --> subprocess
    subprocess --> jvm
    jvm --> cli_jar
```

The execution flow begins with either the legacy `run()` function or the modern `convert()` function. These functions map Python arguments to a list of strings that the `run_jar()` function in `runner.py` passes to a `java -jar` subprocess. To prevent macOS focus theft and ensure cross-platform consistency, the wrapper forces headless AWT mode via `-Djava.awt.headless=true` and `-Dapple.awt.UIElement=true`.

Sources: [python/opendataloader-pdf/src/opendataloader_pdf/wrapper.py:16-89](), [python/opendataloader-pdf/src/opendataloader_pdf/runner.py:13-30](), [python/opendataloader-pdf/src/opendataloader_pdf/runner.py:45-52]()

### JAR File Location and Access

The wrapper uses `importlib.resources` to locate the embedded JAR file within the package. This ensures cross-platform compatibility and allows the JAR to be accessed even when the Python package is installed as a zip or wheel.

Sources: [python/opendataloader-pdf/src/opendataloader_pdf/runner.py:6-18]()

## Function Interface and Parameter Mapping

The package provides two primary interfaces: the modern `convert()` function and the deprecated `run()` function for backward compatibility.

### Modern Interface: `convert()`

The `convert()` function is the recommended entry point. It is auto-generated to stay in sync with the Java Core's configuration options.

| Parameter | Type | Description |
|-----------|------|-------------|
| `input_path` | `str \| List[str]` | Path(s) to input PDF file(s) or directory |
| `output_dir` | `Optional[str]` | Directory to save output files |
| `format` | `Optional[List[str]]` | Output formats (e.g., `['json', 'markdown']`) |
| `quiet` | `bool` | If True, captures output; otherwise streams live to stdout |

Sources: [python/opendataloader-pdf/src/opendataloader_pdf/wrapper.py:79-89](), [python/opendataloader-pdf/src/opendataloader_pdf/runner.py:13-14]()

### Legacy Interface: `run()` (Deprecated)

The `run()` function remains for backward compatibility but internally maps its boolean flags to the new `format` list and calls `convert()`.

```mermaid
graph TD
    subgraph "run() Mapping Logic [wrapper.py]"
        flags["generate_markdown: bool, generate_html: bool, etc."]
        fmt_list["formats: List[str] = []"]
        conv_call["convert(..., format=formats)"]
    end
    
    flags -- "if generate_markdown" --> fmt_list
    flags -- "if not no_json" --> fmt_list
    fmt_list --> conv_call
```

Sources: [python/opendataloader-pdf/src/opendataloader_pdf/wrapper.py:16-61](), [python/opendataloader-pdf/src/opendataloader_pdf/wrapper.py:64-78]()

## CLI Entry Point

The Python package provides a command-line interface that mirrors the Java CLI. This is implemented in the `main()` function using `argparse`.

```mermaid
graph TD
    subgraph "CLI Entry [wrapper.py:main]"
        parser["argparse.ArgumentParser"]
        gen_opts["add_options_to_parser(parser)"]
        args["parser.parse_args()"]
        exec["convert(**vars(args))"]
    end
    
    parser --> gen_opts
    gen_opts --> args
    args --> exec
```

The `add_options_to_parser()` function is imported from `cli_options_generated.py`, ensuring that all options available in the Java core are automatically exposed to the Python CLI.

Sources: [python/opendataloader-pdf/src/opendataloader_pdf/wrapper.py:92-114](), [python/opendataloader-pdf/pyproject.toml:26]()

## Error Handling

The wrapper translates subprocess failures and environment issues into standard Python exceptions. It specifically handles streaming vs. quiet mode to avoid duplicating error output on the console.

| Exception | Cause |
|-----------|-------|
| `FileNotFoundError` | The `java` command is not found in the system PATH. |
| `subprocess.CalledProcessError` | The Java CLI tool returned a non-zero exit code. |

In streaming mode (default for CLI), the wrapper writes the JAR's stdout/stderr live to the console. In the event of a failure, the exception handler suppresses re-printing the captured output to avoid duplication. In quiet mode, the captured output is surfaced only when an error occurs.

Sources: [python/opendataloader-pdf/src/opendataloader_pdf/runner.py:45-69](), [python/opendataloader-pdf/src/opendataloader_pdf/runner.py:71-91](), [python/opendataloader-pdf/src/opendataloader_pdf/wrapper.py:109-113]()

---

# Page: Node.js Wrapper

# Node.js Wrapper

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [node/opendataloader-pdf/.gitignore](node/opendataloader-pdf/.gitignore)
- [node/opendataloader-pdf/.npmrc](node/opendataloader-pdf/.npmrc)
- [node/opendataloader-pdf/.prettierrc.json](node/opendataloader-pdf/.prettierrc.json)
- [node/opendataloader-pdf/eslint.config.js](node/opendataloader-pdf/eslint.config.js)
- [node/opendataloader-pdf/package.json](node/opendataloader-pdf/package.json)
- [node/opendataloader-pdf/pnpm-lock.yaml](node/opendataloader-pdf/pnpm-lock.yaml)
- [node/opendataloader-pdf/scripts/setup.cjs](node/opendataloader-pdf/scripts/setup.cjs)
- [node/opendataloader-pdf/src/cli.ts](node/opendataloader-pdf/src/cli.ts)
- [node/opendataloader-pdf/src/index.ts](node/opendataloader-pdf/src/index.ts)
- [node/opendataloader-pdf/test/executeJar.unit.test.ts](node/opendataloader-pdf/test/executeJar.unit.test.ts)
- [node/opendataloader-pdf/test/streaming.integration.test.ts](node/opendataloader-pdf/test/streaming.integration.test.ts)
- [node/opendataloader-pdf/tsconfig.json](node/opendataloader-pdf/tsconfig.json)
- [node/opendataloader-pdf/tsup.config.ts](node/opendataloader-pdf/tsup.config.ts)
- [python/opendataloader-pdf-mcp/pyproject.toml](python/opendataloader-pdf-mcp/pyproject.toml)
- [python/opendataloader-pdf/src/opendataloader_pdf/__init__.py](python/opendataloader-pdf/src/opendataloader_pdf/__init__.py)
- [python/opendataloader-pdf/src/opendataloader_pdf/wrapper.py](python/opendataloader-pdf/src/opendataloader_pdf/wrapper.py)

</details>



## Purpose and Scope

The Node.js wrapper provides a TypeScript/JavaScript interface to the opendataloader-pdf Java CLI, enabling seamless integration into Node.js backend applications. This wrapper handles process spawning, argument marshaling, and output collection while maintaining type safety through auto-generated TypeScript definitions that synchronize with the core Java options.

For information about the underlying Java CLI implementation, see [Java Core Library](2.1). For Python integration, see [Python Wrapper](2.2).

## Architecture Overview

The Node.js wrapper implements a process-based architecture that spawns the Java CLI as a child process and communicates through standard input/output streams. The modern implementation uses an async `convert()` function as the primary entry point, while maintaining a deprecated `run()` function for backward compatibility. A specialized `_runForCli()` internal function handles real-time output streaming for long-running conversions.

### Code Entity Space to System Names
The following diagram maps high-level system concepts to specific code entities within the Node.js wrapper.

```mermaid
graph TD
    subgraph "Public API [src/index.ts]"
        Convert["convert() function"]
        RunLegacy["run() deprecated function"]
        ConvertOptions["ConvertOptions type"]
    end
    
    subgraph "Internal Execution [src/index.ts]"
        ExecJar["executeJar() internal function"]
        Spawn["child_process.spawn()"]
        BuildArgs["buildArgs() from generated code"]
        StringDecoder["StringDecoder (UTF-8)"]
    end
    
    subgraph "CLI Entry Point [src/cli.ts]"
        Commander["commander.Command"]
        RegOptions["registerCliOptions()"]
        Main["main() async function"]
        RunCli["_runForCli() internal helper"]
    end

    subgraph "Build Artifacts [dist/]"
        CjsOut["index.cjs"]
        EsmOut["index.js"]
        BinOut["cli.js"]
    end

    Convert --> ExecJar
    RunLegacy -- "maps options to" --> Convert
    Main --> RunCli
    RunCli --> ExecJar
    RegOptions -- "populates" --> Commander
    ExecJar --> Spawn
    ExecJar --> StringDecoder
    BuildArgs -- "generates string[] for" --> ExecJar
    
    %% Mapping to build
    Convert -.-> EsmOut
    Main -.-> BinOut
```

Sources: [node/opendataloader-pdf/src/index.ts:1-186](), [node/opendataloader-pdf/src/cli.ts:1-84]()

## Core Implementation

The wrapper centers around the `convert()` function which provides an async interface to the Java CLI. It handles input path validation and delegates execution to `executeJar()`.

### Data Flow and Execution
The diagram below illustrates the flow of data from a Node.js call through to the Java process execution, including the UTF-8 safe decoding logic.

```mermaid
graph TD
    subgraph "Input Processing"
        InPaths["inputPaths: string | string[]"]
        Options["options: ConvertOptions"]
        Validate["fs.existsSync() check"]
    end
    
    subgraph "Argument Marshaling"
        BuildArgsCall["buildArgs(options)"]
        ArgArray["args: string[]"]
    end
    
    subgraph "Process Management"
        JarPath["path.join(__dirname, '..', 'lib', 'opendataloader-pdf-cli.jar')"]
        SpawnJava["spawn('java', ['-jar', jarPath, ...args])"]
        HeadlessFlags["-Djava.awt.headless=true"]
        StdoutDecoder["StringDecoder('utf8') for stdout"]
        StderrDecoder["StringDecoder('utf8') for stderr"]
    end
    
    subgraph "Result Handling"
        PromiseRes["Promise resolve(stdout)"]
        PromiseRej["Promise reject(Error)"]
        ExitCode["process.on('close', code)"]
    end
    
    InPaths --> Validate
    Options --> BuildArgsCall
    Validate --> ArgArray
    BuildArgsCall --> ArgArray
    HeadlessFlags --> SpawnJava
    ArgArray --> SpawnJava
    JarPath --> SpawnJava
    SpawnJava --> StdoutDecoder
    SpawnJava --> StderrDecoder
    StdoutDecoder --> ExitCode
    StderrDecoder --> ExitCode
    ExitCode -- "code === 0" --> PromiseRes
    ExitCode -- "code !== 0" --> PromiseRej
```

Sources: [node/opendataloader-pdf/src/index.ts:27-132](), [node/opendataloader-pdf/src/index.ts:152-164]()

## API Reference

### `convert` Function
The primary export for PDF processing. It accepts one or more paths and a configuration object. It accumulates all output before resolving.

| Function | `convert(inputPaths: string \| string[], options?: ConvertOptions): Promise<string>` |
|----------|--------------------------------------------------------------------------------------|
| **Parameters** | `inputPaths`: Single path string or array of strings to PDF files/folders<br/>`options`: `ConvertOptions` configuration object |
| **Returns** | `Promise<string>`: Resolves to the full stdout of the Java process |
| **Throws** | `Error`: If input paths are missing, files don't exist, or Java returns a non-zero exit code |

Sources: [node/opendataloader-pdf/src/index.ts:152-164]()

### `ConvertOptions` and `RunOptions`
The wrapper uses two sets of options. `ConvertOptions` is the modern, auto-generated interface that stays in sync with Java. `RunOptions` is maintained for legacy support in the `run()` function.

| Interface | Usage | Source |
|-----------|-------|--------|
| `ConvertOptions` | Used by `convert()`. Includes `outputDir`, `format`, `password`, `quiet`, etc. | `src/convert-options.generated.ts` |
| `RunOptions` | Used by `run()`. Includes legacy boolean flags like `generateMarkdown`. | [node/opendataloader-pdf/src/index.ts:191-205]() |

Sources: [node/opendataloader-pdf/src/index.ts:8-11](), [node/opendataloader-pdf/src/index.ts:191-205]()

## Build Configuration

The package uses `tsup` for high-performance bundling and `pnpm` for dependency management. It targets Node.js 20.19.0 or higher.

### Build Pipeline
1. **Setup**: The `setup` script [node/opendataloader-pdf/package.json:19]() runs before build to prepare the environment.
2. **Bundling**: `tsup` processes `src/index.ts` and `src/cli.ts` as entry points [node/opendataloader-pdf/tsup.config.ts:6]().
3. **Outputs**: Generates ESM (`.js`), CommonJS (`.cjs`), and TypeScript definitions (`.d.ts`) in the `dist/` folder [node/opendataloader-pdf/tsup.config.ts:5-10]().

| Script | Command | Purpose |
|--------|---------|---------|
| `build` | `pnpm run setup && tsup` | Full production build including shims and sourcemaps |
| `test` | `vitest --run` | Run unit tests using mocked child processes |
| `lint` | `eslint "src/**/*.ts"` | Static analysis using TypeScript ESLint |

Sources: [node/opendataloader-pdf/package.json:18-25](), [node/opendataloader-pdf/tsup.config.ts:1-12](), [node/opendataloader-pdf/package.json:48-50]()

## CLI Integration

The wrapper includes a binary `opendataloader-pdf` that allows the Node.js package to be used directly from the command line.

### CLI Architecture
The CLI is built using the `commander` library. Unlike the library API, the CLI uses `_runForCli` which enables `streamOutput: true` in the underlying `executeJar` call. This ensures that progress logs (e.g., "Processing 14 pages") are visible in real-time for long-running tasks.

```mermaid
graph LR
    subgraph "CLI Entry [src/cli.ts]"
        Prog["Command instance"]
        Reg["registerCliOptions(Prog)"]
        Parse["program.parse(process.argv)"]
    end
    
    subgraph "Execution Logic"
        GetOpts["program.opts<CliOptions>()"]
        MapOpts["buildConvertOptions(cliOptions)"]
        CallRunCli["_runForCli(inputPaths, convertOptions)"]
    end
    
    Prog --> Reg
    Reg --> Parse
    Parse --> GetOpts
    GetOpts --> MapOpts
    MapOpts --> CallRunCli
```

Sources: [node/opendataloader-pdf/src/cli.ts:7-62](), [node/opendataloader-pdf/src/index.ts:177-186]()

## JAR Management

The wrapper embeds the `opendataloader-pdf-cli.jar` file in the `lib/` directory.

*   **JAR Name**: `opendataloader-pdf-cli.jar` [node/opendataloader-pdf/src/index.ts:16]()
*   **Location**: `path.join(__dirname, '..', 'lib', JAR_NAME)` [node/opendataloader-pdf/src/index.ts:31]()
*   **JVM Arguments**: The wrapper automatically applies `-Djava.awt.headless=true` and `-Dapple.awt.UIElement=true` to prevent UI focus stealing on macOS during PDF rendering [node/opendataloader-pdf/src/index.ts:44-45]().
*   **Requirement**: Java must be installed and available in the system `PATH`. If the `java` command is missing, the wrapper throws a specific error message [node/opendataloader-pdf/src/index.ts:121-126]().

Sources: [node/opendataloader-pdf/src/index.ts:16-51](), [node/opendataloader-pdf/src/index.ts:120-130]()

---

# Page: Document Processing Pipeline

# Document Processing Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [java/opendataloader-pdf-core/src/main/java/org/opendataloader/pdf/api/Config.java](java/opendataloader-pdf-core/src/main/java/org/opendataloader/pdf/api/Config.java)
- [java/opendataloader-pdf-core/src/main/java/org/opendataloader/pdf/json/JsonName.java](java/opendataloader-pdf-core/src/main/java/org/opendataloader/pdf/json/JsonName.java)
- [java/opendataloader-pdf-core/src/main/java/org/opendataloader/pdf/json/serializers/SerializerUtil.java](java/opendataloader-pdf-core/src/main/java/org/opendataloader/pdf/json/serializers/SerializerUtil.java)
- [java/opendataloader-pdf-core/src/main/java/org/opendataloader/pdf/pdf/PDFWriter.java](java/opendataloader-pdf-core/src/main/java/org/opendataloader/pdf/pdf/PDFWriter.java)
- [java/opendataloader-pdf-core/src/main/java/org/opendataloader/pdf/processors/DocumentProcessor.java](java/opendataloader-pdf-core/src/main/java/org/opendataloader/pdf/processors/DocumentProcessor.java)
- [java/opendataloader-pdf-core/src/main/java/org/opendataloader/pdf/processors/TaggedDocumentProcessor.java](java/opendataloader-pdf-core/src/main/java/org/opendataloader/pdf/processors/TaggedDocumentProcessor.java)

</details>



This page provides a high-level overview of how `opendataloader-pdf` transforms raw PDF files into structured semantic data. The system utilizes a multi-stage pipeline that handles everything from low-level PDF drawing instructions to high-level document structure extraction.

## Pipeline Overview

The core logic resides in the `DocumentProcessor` class, which orchestrates the transition from raw bytes to structured `IObject` entities [java/opendataloader-pdf-core/src/main/java/org/opendataloader/pdf/processors/DocumentProcessor.java:76-158](). The pipeline supports three distinct execution paths based on the document type and user configuration:

1.  **Standard Mode**: Uses internal layout analysis and heuristic-based processors.
2.  **Tagged Mode**: Leverages existing PDF structure trees (PDF/UA) via `TaggedDocumentProcessor` for high-fidelity extraction [java/opendataloader-pdf-core/src/main/java/org/opendataloader/pdf/processors/TaggedDocumentProcessor.java:31-40]().
3.  **Hybrid Mode**: Routes complex pages to AI-powered backends for advanced vision-based analysis, configured via `HybridConfig` [java/opendataloader-pdf-core/src/main/java/org/opendataloader/pdf/api/Config.java:89-90]().

### End-to-End Flow Diagram

The following diagram illustrates the flow from a PDF file to final output formats, mapping system stages to their primary code implementations.

**System Data Flow**
```mermaid
graph TD
    subgraph "Ingestion & Setup"
        A["PDF File"] --> B["DocumentProcessor.processFile()"]
        B --> C["Config Initialization"]
    end

    subgraph "Processing Path Selection"
        C --> D{Mode?}
        D -- "useStructTree=true" --> E["TaggedDocumentProcessor"]
        D -- "hybrid=enabled" --> F["HybridDocumentProcessor"]
        D -- "default" --> G["Standard processDocument()"]
    end

    subgraph "Refinement Layer"
        E --> H["ContentSanitizer"]
        F --> H
        G --> H
        H --> I["XYCutPlusPlusSorter"]
    end

    subgraph "Output Generation"
        I --> J["MarkdownGenerator"]
        I --> K["JsonWriter"]
        I --> L["HtmlGenerator"]
        I --> M["PDFWriter"]
    end
    
    style B stroke-width:2px
    style E stroke-dasharray: 5 5
    style F stroke-dasharray: 5 5
```
Sources: [java/opendataloader-pdf-core/src/main/java/org/opendataloader/pdf/processors/DocumentProcessor.java:141-158](), [java/opendataloader-pdf-core/src/main/java/org/opendataloader/pdf/api/Config.java:65-93]()

---

## Semantic Extraction and Processors

The semantic layer is responsible for grouping raw characters and lines into logical entities such as headings, paragraphs, and lists. The system converts `verapdf` artifacts into a unified list of `IObject` entities.

*   **Tagged Processing**: When `useStructTree` is enabled, the `TaggedDocumentProcessor` traverses the PDF's internal `ITree` [java/opendataloader-pdf-core/src/main/java/org/opendataloader/pdf/processors/TaggedDocumentProcessor.java:39-40]() and maps elements to semantic types like `HEADING`, `LIST`, and `TABLE` [java/opendataloader-pdf-core/src/main/java/org/opendataloader/pdf/processors/TaggedDocumentProcessor.java:112-136]().
*   **Heuristic Processing**: In standard mode, specialized processors identify structures based on font size, weight, and spatial distribution.
*   **Artifact Filtering**: `HeaderFooterProcessor` identifies and optionally removes recurring page elements to ensure a clean logical flow [java/opendataloader-pdf-core/src/main/java/org/opendataloader/pdf/processors/TaggedDocumentProcessor.java:49]().

For details, see [Semantic Extraction and Processors](#3.1).

Sources: [java/opendataloader-pdf-core/src/main/java/org/opendataloader/pdf/processors/TaggedDocumentProcessor.java:112-142](), [java/opendataloader-pdf-core/src/main/java/org/opendataloader/pdf/processors/DocumentProcessor.java:144-148]()

---

## Reading Order and Layout Analysis

PDFs do not inherently store text in reading order; they store drawing instructions at specific coordinates. This stage reconstructs the human-readable flow.

*   **XY-Cut++ Algorithm**: The `XYCutPlusPlusSorter` performs recursive spatial decomposition to handle complex multi-column layouts and nested regions [java/opendataloader-pdf-core/src/main/java/org/opendataloader/pdf/processors/DocumentProcessor.java:20]().
*   **Table Detection**: The pipeline supports multiple table extraction strategies, including `TABLE_METHOD_DEFAULT` (border-based) and `TABLE_METHOD_CLUSTER` for complex grid structures [java/opendataloader-pdf-core/src/main/java/org/opendataloader/pdf/api/Config.java:94-98]().

For details, see [Reading Order and Layout Analysis](#3.2).

Sources: [java/opendataloader-pdf-core/src/main/java/org/opendataloader/pdf/api/Config.java:36-38](), [java/opendataloader-pdf-core/src/main/java/org/opendataloader/pdf/processors/DocumentProcessor.java:20]()

---

## Output Formats and Generators

Once the document is semantically structured and sorted, it is passed to format-specific generators.

| Format | Generator Class | Primary Feature |
| :--- | :--- | :--- |
| **JSON** | `JsonWriter` | Full metadata including bounding boxes and `pdfua_tag` [java/opendataloader-pdf-core/src/main/java/org/opendataloader/pdf/json/serializers/SerializerUtil.java:127-131](). |
| **Markdown** | `MarkdownGenerator` | GFM-compliant tables and image embedding [java/opendataloader-pdf-core/src/main/java/org/opendataloader/pdf/processors/DocumentProcessor.java:22-23](). |
| **HTML** | `HtmlGenerator` | Clean semantic HTML5 output [java/opendataloader-pdf-core/src/main/java/org/opendataloader/pdf/processors/DocumentProcessor.java:25-26](). |
| **Annotated PDF** | `PDFWriter` | Generates a PDF with visual overlays of detected semantic structures [java/opendataloader-pdf-core/src/main/java/org/opendataloader/pdf/pdf/PDFWriter.java:62-88](). |

For details, see [Output Formats and Generators](#3.3).

Sources: [java/opendataloader-pdf-core/src/main/java/org/opendataloader/pdf/processors/DocumentProcessor.java:21-29](), [java/opendataloader-pdf-core/src/main/java/org/opendataloader/pdf/json/serializers/SerializerUtil.java:51-124]()

---

## Pipeline Component Mapping

This diagram bridges the conceptual processing stages with the specific Java classes and data structures used in the codebase.

**Code Entity Mapping**
```mermaid
graph LR
    subgraph "Input Space"
        PDF["verapdf.pd.PDDocument"]
    end

    subgraph "Processing Space (Code Entities)"
        DP["DocumentProcessor"]
        TDP["TaggedDocumentProcessor"]
        XY["XYCutPlusPlusSorter"]
        CS["ContentSanitizer"]
    end

    subgraph "Entity Space"
        IO["List<IObject>"]
        SN["SemanticTextNode"]
    end

    PDF --> DP
    DP --> TDP
    TDP --> IO
    IO --> CS
    CS --> XY
    XY --> SN
```
Sources: [java/opendataloader-pdf-core/src/main/java/org/opendataloader/pdf/processors/DocumentProcessor.java:76-104](), [java/opendataloader-pdf-core/src/main/java/org/opendataloader/pdf/processors/TaggedDocumentProcessor.java:27-31]()

---

# Page: Semantic Extraction and Processors

# Semantic Extraction and Processors

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [java/opendataloader-pdf-core/src/main/java/org/opendataloader/pdf/json/JsonName.java](java/opendataloader-pdf-core/src/main/java/org/opendataloader/pdf/json/JsonName.java)
- [java/opendataloader-pdf-core/src/main/java/org/opendataloader/pdf/json/serializers/SerializerUtil.java](java/opendataloader-pdf-core/src/main/java/org/opendataloader/pdf/json/serializers/SerializerUtil.java)
- [java/opendataloader-pdf-core/src/main/java/org/opendataloader/pdf/pdf/PDFWriter.java](java/opendataloader-pdf-core/src/main/java/org/opendataloader/pdf/pdf/PDFWriter.java)
- [java/opendataloader-pdf-core/src/main/java/org/opendataloader/pdf/processors/HeaderFooterProcessor.java](java/opendataloader-pdf-core/src/main/java/org/opendataloader/pdf/processors/HeaderFooterProcessor.java)
- [java/opendataloader-pdf-core/src/main/java/org/opendataloader/pdf/processors/HeadingProcessor.java](java/opendataloader-pdf-core/src/main/java/org/opendataloader/pdf/processors/HeadingProcessor.java)
- [java/opendataloader-pdf-core/src/main/java/org/opendataloader/pdf/processors/ListProcessor.java](java/opendataloader-pdf-core/src/main/java/org/opendataloader/pdf/processors/ListProcessor.java)
- [java/opendataloader-pdf-core/src/main/java/org/opendataloader/pdf/processors/ParagraphProcessor.java](java/opendataloader-pdf-core/src/main/java/org/opendataloader/pdf/processors/ParagraphProcessor.java)
- [java/opendataloader-pdf-core/src/main/java/org/opendataloader/pdf/processors/TaggedDocumentProcessor.java](java/opendataloader-pdf-core/src/main/java/org/opendataloader/pdf/processors/TaggedDocumentProcessor.java)
- [java/opendataloader-pdf-core/src/main/java/org/opendataloader/pdf/processors/TextLineProcessor.java](java/opendataloader-pdf-core/src/main/java/org/opendataloader/pdf/processors/TextLineProcessor.java)
- [java/opendataloader-pdf-core/src/main/java/org/opendataloader/pdf/processors/TextProcessor.java](java/opendataloader-pdf-core/src/main/java/org/opendataloader/pdf/processors/TextProcessor.java)
- [java/opendataloader-pdf-core/src/main/java/org/opendataloader/pdf/utils/TextNodeUtils.java](java/opendataloader-pdf-core/src/main/java/org/opendataloader/pdf/utils/TextNodeUtils.java)
- [java/opendataloader-pdf-core/src/test/java/org/opendataloader/pdf/processors/ContentFilterProcessorTest.java](java/opendataloader-pdf-core/src/test/java/org/opendataloader/pdf/processors/ContentFilterProcessorTest.java)
- [java/opendataloader-pdf-core/src/test/java/org/opendataloader/pdf/processors/HeaderFooterProcessorTest.java](java/opendataloader-pdf-core/src/test/java/org/opendataloader/pdf/processors/HeaderFooterProcessorTest.java)
- [java/opendataloader-pdf-core/src/test/java/org/opendataloader/pdf/processors/ListProcessorTest.java](java/opendataloader-pdf-core/src/test/java/org/opendataloader/pdf/processors/ListProcessorTest.java)
- [java/opendataloader-pdf-core/src/test/java/org/opendataloader/pdf/processors/TextLineProcessorTest.java](java/opendataloader-pdf-core/src/test/java/org/opendataloader/pdf/processors/TextLineProcessorTest.java)
- [java/opendataloader-pdf-core/src/test/java/org/opendataloader/pdf/processors/TextProcessorTest.java](java/opendataloader-pdf-core/src/test/java/org/opendataloader/pdf/processors/TextProcessorTest.java)

</details>



The semantic extraction layer is responsible for transforming raw PDF drawing instructions and structural tags into a logical hierarchy of high-level document entities. This process is managed by a pipeline of specialized Java processors that analyze spatial relationships, font statistics, and repeating patterns to identify headings, paragraphs, lists, and tables.

## The Processor Pipeline

The extraction process follows a tiered approach, starting with raw content filtering and moving toward complex structural reconstruction.

### Data Flow Overview

The following diagram illustrates how raw PDF data is transformed into semantic `IObject` entities through the processor pipeline.

**Semantic Transformation Pipeline**
```mermaid
graph TD
    subgraph "Raw Content Space"
        PDF[("PDF File")] --> Parser["VeraPDF / PDFBox"]
        Parser --> Chunks["List<IChunk> (Text/Image)"]
    end

    subgraph "Code Entity Space: Processors"
        Chunks --> CFP["ContentFilterProcessor"]
        CFP --> TLP["TextLineProcessor"]
        TLP --> HFP["HeaderFooterProcessor"]
        HFP --> PP["ParagraphProcessor"]
        PP --> LP["ListProcessor"]
        LP --> HP["HeadingProcessor"]
    end

    subgraph "Semantic Object Space"
        HP --> SemDoc["List<List<IObject>>"]
        SemDoc --> SH["SemanticHeading"]
        SemDoc --> SP["SemanticParagraph"]
        SemDoc --> PL["PDFList"]
        SemDoc --> TB["TableBorder"]
    end
```
**Sources:** [java/opendataloader-pdf-core/src/main/java/org/opendataloader/pdf/processors/TaggedDocumentProcessor.java:31-64](), [java/opendataloader-pdf-core/src/main/java/org/opendataloader/pdf/processors/TaggedDocumentProcessor.java:98-142]()

## Core Processors

### TaggedDocumentProcessor
This is the primary entry point for documents containing a PDF Structure Tree (Tagged PDF). It traverses the `INode` tree and maps standard PDF tags (e.g., `HEADING`, `LIST`, `TABLE`) to internal semantic objects [java/opendataloader-pdf-core/src/main/java/org/opendataloader/pdf/processors/TaggedDocumentProcessor.java:112-141](). It also handles the collection of artifacts (content not in the structure tree, like `ImageChunk` or `TextChunk`) to ensure no data is lost during extraction [java/opendataloader-pdf-core/src/main/java/org/opendataloader/pdf/processors/TaggedDocumentProcessor.java:67-86]().

### ContentFilterProcessor
Before semantic analysis begins, the system cleans the raw input. Key operations include:
*   **Hidden Text Removal:** Identifying text rendered with the same color as the background or placed behind other objects.
*   **Tiny Text Filtering:** Removing noise generated by OCR or metadata with height $\le 1$ unit [java/opendataloader-pdf-core/src/main/java/org/opendataloader/pdf/processors/TextProcessor.java:76-86]().
*   **Duplicate Removal:** Removing identical `TextChunk` objects at the same coordinates [java/opendataloader-pdf-core/src/main/java/org/opendataloader/pdf/processors/TextProcessor.java:114-128]().
*   **Decoration Removal:** Filtering `ImageChunk` elements that overlap with text and serve as decorations (e.g., underlines or highlights) [java/opendataloader-pdf-core/src/main/java/org/opendataloader/pdf/processors/TextProcessor.java:137-148]().

### TextLineProcessor
Aggregates individual `TextChunk` objects into `TextLine` entities. It uses a probability model (`ChunksMergeUtils.countOneLineProbability`) to determine if chunks belong to the same baseline [java/opendataloader-pdf-core/src/main/java/org/opendataloader/pdf/processors/TextLineProcessor.java:66-68](). It also injects virtual space characters when the horizontal gap between chunks exceeds a threshold based on font size [java/opendataloader-pdf-core/src/main/java/org/opendataloader/pdf/processors/TextLineProcessor.java:105-122]().

### ParagraphProcessor
Groups `TextLine` objects into `SemanticParagraph` blocks. It employs several heuristics based on text alignment:
*   **Justified/Left Alignment:** Analyzes the `DIFFERENT_LINES_PROBABILITY` (default 0.75) to detect logical breaks between blocks [java/opendataloader-pdf-core/src/main/java/org/opendataloader/pdf/processors/ParagraphProcessor.java:34-47]().
*   **Indentation Detection:** Recognizes the first line of a paragraph by checking for significant left-side offsets [java/opendataloader-pdf-core/src/main/java/org/opendataloader/pdf/processors/ParagraphProcessor.java:48]().
*   **Center/Right Alignment:** Specifically handles titles and signatures by grouping lines with matching non-standard alignments [java/opendataloader-pdf-core/src/main/java/org/opendataloader/pdf/processors/ParagraphProcessor.java:50-51]().

### ListProcessor
Detects both ordered and unordered lists by identifying repeating label patterns [java/opendataloader-pdf-core/src/main/java/org/opendataloader/pdf/processors/ListProcessor.java:81-120]().
*   **Numbering Styles:** Maps styles like `ARABIC_NUMBERS`, `ROMAN_NUMBERS`, and `KOREAN_LETTERS` to `ASAtom` types [java/opendataloader-pdf-core/src/main/java/org/opendataloader/pdf/processors/ListProcessor.java:60-74]().
*   **Recursive Processing:** Once a list is identified, the content of each `ListItem` is re-processed to detect nested paragraphs or sub-lists [java/opendataloader-pdf-core/src/main/java/org/opendataloader/pdf/processors/ListProcessor.java:124-133]().

### HeadingProcessor
Classifies text nodes as `SemanticType.HEADING` using a statistical model.
*   **Probability Calculation:** Headings are identified when the `HEADING_PROBABILITY` exceeds 0.75 [java/opendataloader-pdf-core/src/main/java/org/opendataloader/pdf/processors/HeadingProcessor.java:44-82]().
*   **Rarity Boosts:** The processor calculates `TextNodeStatistics` for the entire document; font sizes or weights that are significantly larger/heavier than the document average receive a probability boost [java/opendataloader-pdf-core/src/main/java/org/opendataloader/pdf/processors/HeadingProcessor.java:74-75]().

### HeaderFooterProcessor
Identifies repeating content at the top and bottom of pages across the document.
*   **Comparison Logic:** It compares the first and last few elements of every page, looking for repeating patterns [java/opendataloader-pdf-core/src/main/java/org/opendataloader/pdf/processors/HeaderFooterProcessor.java:117-139]().
*   **Semantic Tagging:** Detected items are wrapped in `SemanticHeaderOrFooter` objects [java/opendataloader-pdf-core/src/main/java/org/opendataloader/pdf/processors/HeaderFooterProcessor.java:133-136](). This ensures body text repeated on adjacent pages is not incorrectly absorbed into the footer [java/opendataloader-pdf-core/src/test/java/org/opendataloader/pdf/processors/HeaderFooterProcessorTest.java:85-140]().

## Entity Relationship

The relationship between the code entities and the logical document structure is defined by the `IObject` interface hierarchy.

**Processor Entity Mapping**
```mermaid
classDiagram
    class IObject {
        <<interface>>
        +getBoundingBox() BoundingBox
        +getSemanticType() SemanticType
        +getRecognizedStructureId() Long
    }
    class SemanticTextNode {
        +getValue() String
        +getLines() List~TextLine~
    }
    class SemanticParagraph {
        +getLines() List~TextLine~
    }
    class SemanticHeading {
        +getHeadingLevel() int
    }
    class PDFList {
        +getListItems() List~ListItem~
    }
    class TableBorder {
        +getNumberOfRows() int
        +getNumberOfColumns() int
    }

    IObject <|-- SemanticTextNode
    SemanticTextNode <|-- SemanticParagraph
    SemanticParagraph <|-- SemanticHeading
    IObject <|-- PDFList
    IObject <|-- TableBorder
    
    ParagraphProcessor ..> SemanticParagraph : creates
    HeadingProcessor ..> SemanticHeading : upgrades
    ListProcessor ..> PDFList : creates
```
**Sources:** [java/opendataloader-pdf-core/src/main/java/org/opendataloader/pdf/processors/ParagraphProcessor.java:20-21](), [java/opendataloader-pdf-core/src/main/java/org/opendataloader/pdf/processors/HeadingProcessor.java:23-24](), [java/opendataloader-pdf-core/src/main/java/org/opendataloader/pdf/processors/ListProcessor.java:28-29](), [java/opendataloader-pdf-core/src/main/java/org/opendataloader/pdf/json/serializers/SerializerUtil.java:126-146]()

## Metadata and Serialization
Each semantic entity is assigned a unique `ID` via `StaticLayoutContainers.incrementContentId()` [java/opendataloader-pdf-core/src/main/java/org/opendataloader/pdf/processors/TaggedDocumentProcessor.java:153-154](). During serialization, `SerializerUtil` maps these entities to JSON fields like `type`, `page number`, and `bounding box` [java/opendataloader-pdf-core/src/main/java/org/opendataloader/pdf/json/serializers/SerializerUtil.java:126-146](). It also maps extraction types to standard `PDF/UA` tags (e.g., `H1`-`H6` for headings) [java/opendataloader-pdf-core/src/main/java/org/opendataloader/pdf/json/serializers/SerializerUtil.java:154-165]().

**Sources:**
* `java/opendataloader-pdf-core/src/main/java/org/opendataloader/pdf/processors/TaggedDocumentProcessor.java`
* `java/opendataloader-pdf-core/src/main/java/org/opendataloader/pdf/processors/TextLineProcessor.java`
* `java/opendataloader-pdf-core/src/main/java/org/opendataloader/pdf/processors/ParagraphProcessor.java`
* `java/opendataloader-pdf-core/src/main/java/org/opendataloader/pdf/processors/ListProcessor.java`
* `java/opendataloader-pdf-core/src/main/java/org/opendataloader/pdf/processors/HeadingProcessor.java`
* `java/opendataloader-pdf-core/src/main/java/org/opendataloader/pdf/processors/HeaderFooterProcessor.java`
* `java/opendataloader-pdf-core/src/main/java/org/opendataloader/pdf/processors/TextProcessor.java`
* `java/opendataloader-pdf-core/src/main/java/org/opendataloader/pdf/json/serializers/SerializerUtil.java`

---

# Page: Reading Order and Layout Analysis

# Reading Order and Layout Analysis

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [java/opendataloader-pdf-core/src/main/java/org/opendataloader/pdf/entities/SemanticFormula.java](java/opendataloader-pdf-core/src/main/java/org/opendataloader/pdf/entities/SemanticFormula.java)
- [java/opendataloader-pdf-core/src/main/java/org/opendataloader/pdf/json/serializers/CaptionSerializer.java](java/opendataloader-pdf-core/src/main/java/org/opendataloader/pdf/json/serializers/CaptionSerializer.java)
- [java/opendataloader-pdf-core/src/main/java/org/opendataloader/pdf/markdown/MarkdownHTMLGenerator.java](java/opendataloader-pdf-core/src/main/java/org/opendataloader/pdf/markdown/MarkdownHTMLGenerator.java)
- [java/opendataloader-pdf-core/src/main/java/org/opendataloader/pdf/markdown/MarkdownSyntax.java](java/opendataloader-pdf-core/src/main/java/org/opendataloader/pdf/markdown/MarkdownSyntax.java)
- [java/opendataloader-pdf-core/src/main/java/org/opendataloader/pdf/processors/AbstractTableProcessor.java](java/opendataloader-pdf-core/src/main/java/org/opendataloader/pdf/processors/AbstractTableProcessor.java)
- [java/opendataloader-pdf-core/src/main/java/org/opendataloader/pdf/processors/ClusterTableProcessor.java](java/opendataloader-pdf-core/src/main/java/org/opendataloader/pdf/processors/ClusterTableProcessor.java)
- [java/opendataloader-pdf-core/src/main/java/org/opendataloader/pdf/processors/SpecialTableProcessor.java](java/opendataloader-pdf-core/src/main/java/org/opendataloader/pdf/processors/SpecialTableProcessor.java)
- [java/opendataloader-pdf-core/src/main/java/org/opendataloader/pdf/processors/TableBorderProcessor.java](java/opendataloader-pdf-core/src/main/java/org/opendataloader/pdf/processors/TableBorderProcessor.java)
- [java/opendataloader-pdf-core/src/main/java/org/opendataloader/pdf/processors/TableStructureNormalizer.java](java/opendataloader-pdf-core/src/main/java/org/opendataloader/pdf/processors/TableStructureNormalizer.java)
- [java/opendataloader-pdf-core/src/main/java/org/opendataloader/pdf/processors/readingorder/XYCutPlusPlusSorter.java](java/opendataloader-pdf-core/src/main/java/org/opendataloader/pdf/processors/readingorder/XYCutPlusPlusSorter.java)
- [java/opendataloader-pdf-core/src/test/java/org/opendataloader/pdf/processors/TableBorderProcessorTest.java](java/opendataloader-pdf-core/src/test/java/org/opendataloader/pdf/processors/TableBorderProcessorTest.java)
- [java/opendataloader-pdf-core/src/test/java/org/opendataloader/pdf/processors/readingorder/XYCutPlusPlusSorterTest.java](java/opendataloader-pdf-core/src/test/java/org/opendataloader/pdf/processors/readingorder/XYCutPlusPlusSorterTest.java)

</details>



This page details the mechanisms used to reconstruct the logical flow of a PDF document from raw drawing instructions. The system employs an enhanced version of the XY-Cut algorithm and specialized processors to detect table boundaries and associate content with specific layout structures.

## XY-Cut++ Algorithm

The `XYCutPlusPlusSorter` is the primary engine for determining reading order. It implements an enhanced version of the recursive XY-Cut algorithm designed to handle complex multi-column layouts, cross-layout headers/footers, and L-shaped regions based on [arXiv:2504.10258](https://arxiv.org/abs/2504.10258).

### Processing Phases

The algorithm operates in four distinct phases:

1.  **Pre-masking Cross-Layout Elements**: Before recursive cutting, the system identifies elements that span multiple columns (e.g., titles, full-width headers). An element is classified as cross-layout if its width exceeds a threshold (defined by `DEFAULT_BETA` * `maxWidth`) and it horizontally overlaps with at least `MIN_OVERLAP_COUNT` (2) other elements [java/opendataloader-pdf-core/src/main/java/org/opendataloader/pdf/processors/readingorder/XYCutPlusPlusSorter.java:133-181]().
2.  **Adaptive Axis Selection**: The system computes a density ratio of the elements. If the density exceeds the `DEFAULT_DENSITY_THRESHOLD` (0.9), it suggests a tightly packed layout where horizontal splits (preferring columns) should be prioritized [java/opendataloader-pdf-core/src/main/java/org/opendataloader/pdf/processors/readingorder/XYCutPlusPlusSorter.java:120-123]().
3.  **Recursive Segmentation**: The remaining objects are recursively split along the X or Y axis based on the largest detected gaps. A minimum gap threshold (`MIN_GAP_THRESHOLD`) of 5.0 points is enforced to prevent splitting on insignificant whitespace [java/opendataloader-pdf-core/src/main/java/org/opendataloader/pdf/processors/readingorder/XYCutPlusPlusSorter.java:61-63]().
4.  **Re-merging**: Cross-layout elements identified in Phase 1 are merged back into the sorted sequence at the appropriate vertical positions [java/opendataloader-pdf-core/src/main/java/org/opendataloader/pdf/processors/readingorder/XYCutPlusPlusSorter.java:127-128]().

### Data Flow: XY-Cut++ Sorter

```mermaid
graph TD
    subgraph "XYCutPlusPlusSorter [java/opendataloader-pdf-core/src/main/java/org/opendataloader/pdf/processors/readingorder/XYCutPlusPlusSorter.java]"
        INPUT["List<IObject> (Raw Order)"] --> PH1["identifyCrossLayoutElements()"]
        PH1 --> PH2["computeDensityRatio()"]
        PH2 --> PH3["recursiveSegment()"]
        PH3 --> PH4["mergeCrossLayoutElements()"]
        PH4 --> OUTPUT["List<IObject> (Reading Order)"]
    end
    
    PH1 -- "Uses" --> BETA["DEFAULT_BETA (2.0)"]
    PH1 -- "Uses" --> MIN_O["MIN_OVERLAP_COUNT (2)"]
    PH3 -- "Uses" --> GAP["MIN_GAP_THRESHOLD (5.0)"]
```

**Sources:** [java/opendataloader-pdf-core/src/main/java/org/opendataloader/pdf/processors/readingorder/XYCutPlusPlusSorter.java:45-129](), [java/opendataloader-pdf-core/src/test/java/org/opendataloader/pdf/processors/readingorder/XYCutPlusPlusSorterTest.java:89-106]()

---

## Table Border Detection and Processing

The system reconstructs tables by analyzing vector graphics (lines and rectangles) and associating text content with the resulting grid cells.

### Table Identification
The `AbstractTableProcessor` identifies pages likely to contain tables by looking for "suspicious" text patterns, such as text chunks that overlap vertically or have significant horizontal gaps while sharing a baseline [java/opendataloader-pdf-core/src/main/java/org/opendataloader/pdf/processors/AbstractTableProcessor.java:98-131]().

### Content Association
The `TableBorderProcessor` maps `IObject` instances into `TableBorderCell` entities. If a `TextChunk` spans multiple cells, it is split using `getTextChunkPartForTableCell` to ensure content is correctly isolated within cell boundaries [java/opendataloader-pdf-core/src/main/java/org/opendataloader/pdf/processors/TableBorderProcessor.java:137-144]().

### Structure Normalization
The `TableStructureNormalizer` handles "under-segmented" tables (where rows or columns are merged incorrectly). It performs a `ColumnSnapshot` and `RowBand` analysis to rebuild the table structure if the replacement quality is determined to be better [java/opendataloader-pdf-core/src/main/java/org/opendataloader/pdf/processors/TableStructureNormalizer.java:52-81]().

### Specialized Processors
*   **ClusterTableProcessor**: Uses spatial clustering to detect tables without explicit borders by analyzing text chunk relationships via `ClusterTableConsumer` [java/opendataloader-pdf-core/src/main/java/org/opendataloader/pdf/processors/ClusterTableProcessor.java:36-81]().
*   **SpecialTableProcessor**: Contains regex-based logic (`KOREAN_TABLE_REGEX`) to handle region-specific document headers (e.g., "수신", "제목") and convert them into 2-column key-value tables [java/opendataloader-pdf-core/src/main/java/org/opendataloader/pdf/processors/SpecialTableProcessor.java:29-65]().

### Table Processing Pipeline

| Class | Responsibility | Key Method |
| :--- | :--- | :--- |
| `AbstractTableProcessor` | Orchestrates table detection across pages. | `processTables(List<List<IObject>> contents)` |
| `TableBorderProcessor` | Maps content to cells and handles nested structures. | `processTableBorders(List<IObject> contents, int pageNumber)` |
| `TableStructureNormalizer` | Refines under-segmented row/column grids. | `normalize(List<IObject> rawPageContents, TableBorder tableBorder)` |
| `ClusterTableProcessor` | Detects borderless tables using text clustering. | `processClusterDetectionTables(List<IObject> contents)` |

**Sources:** [java/opendataloader-pdf-core/src/main/java/org/opendataloader/pdf/processors/AbstractTableProcessor.java:33-70](), [java/opendataloader-pdf-core/src/main/java/org/opendataloader/pdf/processors/TableBorderProcessor.java:37-121](), [java/opendataloader-pdf-core/src/main/java/org/opendataloader/pdf/processors/TableStructureNormalizer.java:34-81](), [java/opendataloader-pdf-core/src/main/java/org/opendataloader/pdf/processors/SpecialTableProcessor.java:29-65]()

---

## Layout Reconstruction Logic

The system bridges the gap between raw PDF instructions and logical document flow through a series of specialized processors.

### Entity Relationship Diagram

```mermaid
erDiagram
    "IObject [org.verapdf.wcag.algorithms.entities.IObject]" ||--o{ "BoundingBox [org.verapdf.wcag.algorithms.entities.geometry.BoundingBox]" : has
    "TableBorder [org.verapdf.wcag.algorithms.entities.tables.tableBorders.TableBorder]" ||--o{ "TableBorderRow [org.verapdf.wcag.algorithms.entities.tables.tableBorders.TableBorderRow]" : contains
    "TableBorderRow" ||--o{ "TableBorderCell [org.verapdf.wcag.algorithms.entities.tables.tableBorders.TableBorderCell]" : contains
    "TableBorderCell" ||--o{ "IObject" : contains
    "TableBorderProcessor [org.opendataloader.pdf.processors.TableBorderProcessor]" ..> "TableBorder" : populates
    "XYCutPlusPlusSorter [org.opendataloader.pdf.processors.readingorder.XYCutPlusPlusSorter]" ..> "IObject" : reorders
    "SemanticFormula [org.opendataloader.pdf.entities.SemanticFormula]" --|> "IObject" : extends
```

### Safety and Nesting Protection
To prevent stack overflows from malicious or malformed PDFs with deeply nested tables, the `TableBorderProcessor` enforces a `MAX_NESTED_TABLE_DEPTH` of 10 using a `ThreadLocal` counter [java/opendataloader-pdf-core/src/main/java/org/opendataloader/pdf/processors/TableBorderProcessor.java:47-65]().

### Mathematical Content
The system identifies and extracts mathematical formulas as `SemanticFormula` entities, which store content in LaTeX format for downstream rendering [java/opendataloader-pdf-core/src/main/java/org/opendataloader/pdf/entities/SemanticFormula.java:29-51]().

**Sources:** [java/opendataloader-pdf-core/src/main/java/org/opendataloader/pdf/processors/TableBorderProcessor.java:47-65](), [java/opendataloader-pdf-core/src/main/java/org/opendataloader/pdf/entities/SemanticFormula.java:29-51](), [java/opendataloader-pdf-core/src/test/java/org/opendataloader/pdf/processors/TableBorderProcessorTest.java:44-94]()

---

# Page: Output Formats and Generators

# Output Formats and Generators

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [java/opendataloader-pdf-core/src/main/java/org/opendataloader/pdf/api/OutputWriter.java](java/opendataloader-pdf-core/src/main/java/org/opendataloader/pdf/api/OutputWriter.java)
- [java/opendataloader-pdf-core/src/main/java/org/opendataloader/pdf/entities/EnrichedImageChunk.java](java/opendataloader-pdf-core/src/main/java/org/opendataloader/pdf/entities/EnrichedImageChunk.java)
- [java/opendataloader-pdf-core/src/main/java/org/opendataloader/pdf/entities/SemanticPicture.java](java/opendataloader-pdf-core/src/main/java/org/opendataloader/pdf/entities/SemanticPicture.java)
- [java/opendataloader-pdf-core/src/main/java/org/opendataloader/pdf/html/HtmlGenerator.java](java/opendataloader-pdf-core/src/main/java/org/opendataloader/pdf/html/HtmlGenerator.java)
- [java/opendataloader-pdf-core/src/main/java/org/opendataloader/pdf/html/HtmlSyntax.java](java/opendataloader-pdf-core/src/main/java/org/opendataloader/pdf/html/HtmlSyntax.java)
- [java/opendataloader-pdf-core/src/main/java/org/opendataloader/pdf/json/JsonWriter.java](java/opendataloader-pdf-core/src/main/java/org/opendataloader/pdf/json/JsonWriter.java)
- [java/opendataloader-pdf-core/src/main/java/org/opendataloader/pdf/json/ObjectMapperHolder.java](java/opendataloader-pdf-core/src/main/java/org/opendataloader/pdf/json/ObjectMapperHolder.java)
- [java/opendataloader-pdf-core/src/main/java/org/opendataloader/pdf/json/serializers/FormulaSerializer.java](java/opendataloader-pdf-core/src/main/java/org/opendataloader/pdf/json/serializers/FormulaSerializer.java)
- [java/opendataloader-pdf-core/src/main/java/org/opendataloader/pdf/json/serializers/HeadingSerializer.java](java/opendataloader-pdf-core/src/main/java/org/opendataloader/pdf/json/serializers/HeadingSerializer.java)
- [java/opendataloader-pdf-core/src/main/java/org/opendataloader/pdf/json/serializers/ImageSerializer.java](java/opendataloader-pdf-core/src/main/java/org/opendataloader/pdf/json/serializers/ImageSerializer.java)
- [java/opendataloader-pdf-core/src/main/java/org/opendataloader/pdf/json/serializers/ListItemSerializer.java](java/opendataloader-pdf-core/src/main/java/org/opendataloader/pdf/json/serializers/ListItemSerializer.java)
- [java/opendataloader-pdf-core/src/main/java/org/opendataloader/pdf/json/serializers/ListSerializer.java](java/opendataloader-pdf-core/src/main/java/org/opendataloader/pdf/json/serializers/ListSerializer.java)
- [java/opendataloader-pdf-core/src/main/java/org/opendataloader/pdf/json/serializers/ParagraphSerializer.java](java/opendataloader-pdf-core/src/main/java/org/opendataloader/pdf/json/serializers/ParagraphSerializer.java)
- [java/opendataloader-pdf-core/src/main/java/org/opendataloader/pdf/json/serializers/PictureSerializer.java](java/opendataloader-pdf-core/src/main/java/org/opendataloader/pdf/json/serializers/PictureSerializer.java)
- [java/opendataloader-pdf-core/src/main/java/org/opendataloader/pdf/json/serializers/TOCItemSerializer.java](java/opendataloader-pdf-core/src/main/java/org/opendataloader/pdf/json/serializers/TOCItemSerializer.java)
- [java/opendataloader-pdf-core/src/main/java/org/opendataloader/pdf/json/serializers/TOCSerializer.java](java/opendataloader-pdf-core/src/main/java/org/opendataloader/pdf/json/serializers/TOCSerializer.java)
- [java/opendataloader-pdf-core/src/main/java/org/opendataloader/pdf/json/serializers/TableSerializer.java](java/opendataloader-pdf-core/src/main/java/org/opendataloader/pdf/json/serializers/TableSerializer.java)
- [java/opendataloader-pdf-core/src/main/java/org/opendataloader/pdf/markdown/MarkdownGenerator.java](java/opendataloader-pdf-core/src/main/java/org/opendataloader/pdf/markdown/MarkdownGenerator.java)
- [java/opendataloader-pdf-core/src/main/java/org/opendataloader/pdf/pdf/PDFLayer.java](java/opendataloader-pdf-core/src/main/java/org/opendataloader/pdf/pdf/PDFLayer.java)
- [java/opendataloader-pdf-core/src/main/java/org/opendataloader/pdf/text/TextGenerator.java](java/opendataloader-pdf-core/src/main/java/org/opendataloader/pdf/text/TextGenerator.java)
- [java/opendataloader-pdf-core/src/test/java/org/opendataloader/pdf/IncludeHeaderFooterJsonIntegrationTest.java](java/opendataloader-pdf-core/src/test/java/org/opendataloader/pdf/IncludeHeaderFooterJsonIntegrationTest.java)
- [java/opendataloader-pdf-core/src/test/java/org/opendataloader/pdf/api/AutoTaggerTest.java](java/opendataloader-pdf-core/src/test/java/org/opendataloader/pdf/api/AutoTaggerTest.java)
- [java/opendataloader-pdf-core/src/test/java/org/opendataloader/pdf/entities/PictureDescriptionE2ETest.java](java/opendataloader-pdf-core/src/test/java/org/opendataloader/pdf/entities/PictureDescriptionE2ETest.java)
- [java/opendataloader-pdf-core/src/test/java/org/opendataloader/pdf/entities/SemanticPictureTest.java](java/opendataloader-pdf-core/src/test/java/org/opendataloader/pdf/entities/SemanticPictureTest.java)
- [java/opendataloader-pdf-core/src/test/java/org/opendataloader/pdf/html/HtmlGeneratorTest.java](java/opendataloader-pdf-core/src/test/java/org/opendataloader/pdf/html/HtmlGeneratorTest.java)
- [java/opendataloader-pdf-core/src/test/java/org/opendataloader/pdf/hybrid/DoclingSchemaTransformerTest.java](java/opendataloader-pdf-core/src/test/java/org/opendataloader/pdf/hybrid/DoclingSchemaTransformerTest.java)

</details>



This page documents the output generation layer of the OpenDataLoader PDF system. Once the semantic extraction pipeline has transformed raw PDF instructions into a structured `IObject` tree, the generators serialize this data into Markdown, HTML, JSON, or plain-text formats.

## Markdown Generation

The `MarkdownGenerator` class handles the conversion of semantic elements into GitHub Flavored Markdown (GFM). It supports complex structures including hierarchical headings, nested lists, and mathematical formulas [java/opendataloader-pdf-core/src/main/java/org/opendataloader/pdf/markdown/MarkdownGenerator.java:47-155]().

### Implementation Details
The generator iterates through the document page by page, using `StaticContainers.getDocument().getNumberOfPages()` to drive the loop [java/opendataloader-pdf-core/src/main/java/org/opendataloader/pdf/markdown/MarkdownGenerator.java:97-100](). For each page, it processes a list of `IObject` entities [java/opendataloader-pdf-core/src/main/java/org/opendataloader/pdf/markdown/MarkdownGenerator.java:101-107]().

*   **Heading Normalization**: Heading levels are mapped from semantic tags. Levels are constrained to the standard Markdown range (1-6).
*   **Table Serialization**: Tables are rendered using GFM pipe syntax. For complex tables with merged cells (rowspan/colspan), the system utilizes `MarkdownHTMLGenerator` to emit raw HTML `<table>` tags, ensuring structural integrity that standard Markdown cannot represent.
*   **Formula Rendering**: Mathematical content identified as `SemanticFormula` is wrapped in LaTeX-style math blocks using `$$` delimiters [java/opendataloader-pdf-core/src/main/java/org/opendataloader/pdf/markdown/MarkdownGenerator.java:150-151]().
*   **Strikethrough**: The generator supports GFM strikethrough using `~~` delimiters [java/opendataloader-pdf-core/src/main/java/org/opendataloader/pdf/markdown/MarkdownGenerator.java:67-67]().

### Image Handling and Base64 Embedding
Images are handled via `ImageChunk` or `SemanticPicture` objects. The system supports two modes:
1.  **External**: Images are saved to a directory and referenced via relative paths [java/opendataloader-pdf-core/src/main/java/org/opendataloader/pdf/markdown/MarkdownGenerator.java:70-73]().
2.  **Embedded**: Images are converted to Base64 data URIs using `Base64ImageUtils.toDataUri` and embedded directly into the Markdown source [java/opendataloader-pdf-core/src/main/java/org/opendataloader/pdf/markdown/MarkdownGenerator.java:76-77]().

**Sources:**
* [java/opendataloader-pdf-core/src/main/java/org/opendataloader/pdf/markdown/MarkdownGenerator.java:47-157]()
* [java/opendataloader-pdf-core/src/main/java/org/opendataloader/pdf/utils/Base64ImageUtils.java:1-30]()

---

## HTML Generation

The `HtmlGenerator` produces a standalone HTML5 document, converting semantic elements like paragraphs, headings, and tables into HTML format [java/opendataloader-pdf-core/src/main/java/org/opendataloader/pdf/html/HtmlGenerator.java:52-55]().

### Semantic Mapping and Styling
The generator maps semantic types to standard HTML tags defined in `HtmlSyntax` [java/opendataloader-pdf-core/src/main/java/org/opendataloader/pdf/html/HtmlSyntax.java:21-90]():
*   `SemanticParagraph` -> `<p>` [java/opendataloader-pdf-core/src/main/java/org/opendataloader/pdf/html/HtmlSyntax.java:59-61]()
*   `TableBorder` -> `<table border="1">` [java/opendataloader-pdf-core/src/main/java/org/opendataloader/pdf/html/HtmlSyntax.java:27-29]()
*   `SemanticFormula` -> `<div class="math-display">` [java/opendataloader-pdf-core/src/main/java/org/opendataloader/pdf/html/HtmlSyntax.java:71-73]()

The `HtmlGenerator` also extracts rich text styles, including font weight, italics, and colors, which are applied via inline `style` attributes on `<span>` tags [java/opendataloader-pdf-core/src/main/java/org/opendataloader/pdf/html/HtmlSyntax.java:75-89](). Strikethrough text is handled via the `<del>` tag [java/opendataloader-pdf-core/src/main/java/org/opendataloader/pdf/html/HtmlGenerator.java:90-92]().

**Sources:**
* [java/opendataloader-pdf-core/src/main/java/org/opendataloader/pdf/html/HtmlGenerator.java:55-163]()
* [java/opendataloader-pdf-core/src/main/java/org/opendataloader/pdf/html/HtmlSyntax.java:19-90]()
* [java/opendataloader-pdf-core/src/test/java/org/opendataloader/pdf/html/HtmlGeneratorTest.java:107-114]()

---

## JSON Structure and Serialization

The JSON output provides a high-fidelity representation of the document's physical and semantic layout, generated using Jackson via the `JsonWriter` class [java/opendataloader-pdf-core/src/main/java/org/opendataloader/pdf/json/JsonWriter.java:46-48]().

### ObjectMapper Configuration
The system uses a centralized `ObjectMapperHolder` to register custom serializers for every semantic entity type [java/opendataloader-pdf-core/src/main/java/org/opendataloader/pdf/json/ObjectMapperHolder.java:33-98]().

| Entity Type | Serializer Class | Key Fields Serialized |
| :--- | :--- | :--- |
| `ImageChunk` | `ImageSerializer` | `alt`, `alt_source`, `data` (if embedded), `source` [java/opendataloader-pdf-core/src/main/java/org/opendataloader/pdf/json/serializers/ImageSerializer.java:32-82]() |
| `SemanticPicture` | `PictureSerializer` | `alt`, `alt_source`, `pictureIndex` [java/opendataloader-pdf-core/src/main/java/org/opendataloader/pdf/json/serializers/PictureSerializer.java:36-80]() |
| `SemanticHeaderOrFooter` | `HeaderFooterSerializer` | `type`, `kids` [java/opendataloader-pdf-core/src/main/java/org/opendataloader/pdf/json/ObjectMapperHolder.java:85-86]() |
| `SemanticFormula` | `FormulaSerializer` | LaTeX value, bounding box [java/opendataloader-pdf-core/src/main/java/org/opendataloader/pdf/json/ObjectMapperHolder.java:88-89]() |

### Alt Text Policy (AI Enrichment)
For images, the system distinguishes between original author-provided alt text and AI-generated descriptions via the `EnrichedImageChunk` class [java/opendataloader-pdf-core/src/main/java/org/opendataloader/pdf/entities/EnrichedImageChunk.java:32-44](). The `alt_source` field in JSON identifies the origin as `original`, `ai-generated`, or `missing` [java/opendataloader-pdf-core/src/main/java/org/opendataloader/pdf/json/serializers/ImageSerializer.java:46-66]().

### Document Metadata
The root node contains PDF metadata extracted from the document trailer and XMP info, including `author`, `title`, `creation_date`, and `modification_date` [java/opendataloader-pdf-core/src/main/java/org/opendataloader/pdf/json/JsonWriter.java:118-133]().

**Entity to JSON Mapping**
```mermaid
graph TD
    subgraph "Natural Language Space"
        PDF["PDF Document"]
        META["Metadata"]
        IMG["Image Alt Text"]
    end

    subgraph "Code Entity Space"
        JW["JsonWriter"]
        OMH["ObjectMapperHolder"]
        IS["ImageSerializer"]
        PS["PictureSerializer"]
        EIC["EnrichedImageChunk"]
        
        JW -- "calls" --> OMH
        OMH -- "registers" --> IS
        OMH -- "registers" --> PS
        IS -- "checks type" --> EIC
        
        JW -- "extracts" --> PD["PDDocument"]
        PD -- "provides" --> TR["COSTrailer"]
    end

    PDF --> PD
    META --> TR
    IMG --> EIC
```

**Sources:**
* [java/opendataloader-pdf-core/src/main/java/org/opendataloader/pdf/json/JsonWriter.java:46-135]()
* [java/opendataloader-pdf-core/src/main/java/org/opendataloader/pdf/json/ObjectMapperHolder.java:32-104]()
* [java/opendataloader-pdf-core/src/main/java/org/opendataloader/pdf/json/serializers/ImageSerializer.java:32-83]()
* [java/opendataloader-pdf-core/src/main/java/org/opendataloader/pdf/entities/EnrichedImageChunk.java:32-107]()

---

## Plain Text Generation

The `TextGenerator` provides a simplified plain text representation of the extracted PDF contents [java/opendataloader-pdf-core/src/main/java/org/opendataloader/pdf/text/TextGenerator.java:41-41]().

### Logical Flow Reconstruction
The generator processes the semantic tree recursively. For tables, it iterates through `TableBorderRow` objects [java/opendataloader-pdf-core/src/main/java/org/opendataloader/pdf/text/TextGenerator.java:164-165](). For lists, it flattens `ListItem` objects while maintaining indentation [java/opendataloader-pdf-core/src/main/java/org/opendataloader/pdf/text/TextGenerator.java:141-148]().

**Text Generation Pipeline**
```mermaid
graph LR
    subgraph "Natural Language Space"
        TXT["Plain Text Output"]
        IND["Indentation"]
    end

    subgraph "Code Entity Space"
        TG["TextGenerator"]
        TG_W["write()"]
        TG_WL["writeList()"]
        TG_WT["writeTable()"]
        
        TG --> TG_W
        TG_W -- "if PDFList" --> TG_WL
        TG_W -- "if TableBorder" --> TG_WT
    end

    TG_W --> TXT
    TG_WL --> IND
```

**Sources:**
* [java/opendataloader-pdf-core/src/main/java/org/opendataloader/pdf/text/TextGenerator.java:41-165]()

---

# Page: AI Safety Features

# AI Safety Features

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [java/opendataloader-pdf-core/src/main/java/org/opendataloader/pdf/api/FilterConfig.java](java/opendataloader-pdf-core/src/main/java/org/opendataloader/pdf/api/FilterConfig.java)
- [java/opendataloader-pdf-core/src/main/java/org/opendataloader/pdf/processors/AutoTaggingProcessor.java](java/opendataloader-pdf-core/src/main/java/org/opendataloader/pdf/processors/AutoTaggingProcessor.java)
- [java/opendataloader-pdf-core/src/main/java/org/opendataloader/pdf/processors/ContentFilterProcessor.java](java/opendataloader-pdf-core/src/main/java/org/opendataloader/pdf/processors/ContentFilterProcessor.java)
- [java/opendataloader-pdf-core/src/main/java/org/opendataloader/pdf/processors/HiddenTextProcessor.java](java/opendataloader-pdf-core/src/main/java/org/opendataloader/pdf/processors/HiddenTextProcessor.java)
- [java/opendataloader-pdf-core/src/test/java/org/opendataloader/pdf/api/FilterConfigTest.java](java/opendataloader-pdf-core/src/test/java/org/opendataloader/pdf/api/FilterConfigTest.java)
- [java/opendataloader-pdf-core/src/test/java/org/opendataloader/pdf/processors/CidFontDetectionTest.java](java/opendataloader-pdf-core/src/test/java/org/opendataloader/pdf/processors/CidFontDetectionTest.java)
- [java/pom.xml](java/pom.xml)

</details>



## Purpose and Scope

This document covers the AI safety layer built into the `opendataloader-pdf` system. It is designed to prevent **Indirect Prompt Injection** attacks and other malicious exploits where attackers embed hidden instructions into PDFs that are invisible to humans but readable by Large Language Models (LLMs). The system uses accessibility-inspired heuristics to ensure downstream agents see only what a human reader would see.

For details on specific implementations, see the following child pages:
- [Content Filtering System](#4.1) — Technical details of `hidden-text`, `off-page`, `tiny`, and `sanitize` filters.
- [Tagged PDF and Accessibility](#4.2) — How the system leverages PDF structure trees for semantic integrity and WCAG compliance.

## Overview

LLM-powered workflows are vulnerable to text embedded in "blind spots" like white-on-white text, sub-pixel fonts, or invisible layers. `opendataloader-pdf` implements a defense strategy that analyzes content using heuristics similar to WCAG (Web Content Accessibility Guidelines) techniques to strip or flag invisible content via the `ContentFilterProcessor` [java/opendataloader-pdf-core/src/main/java/org/opendataloader/pdf/processors/ContentFilterProcessor.java:36-39]().

```mermaid
graph TD
    subgraph "Natural Language Space (Input)"
        UserPDF["User PDF Document"]
    end

    subgraph "Code Entity Space (Java Core)"
        direction TB
        Proc["ContentFilterProcessor"]
        Cfg["FilterConfig"]
        TextProc["TextProcessor"]
        HiddenProc["HiddenTextProcessor"]
        
        Proc -- "consults" --> Cfg
        Proc -- "delegates to" --> TextProc
        Proc -- "invokes" --> HiddenProc
    end

    subgraph "Safety Layer Logic"
        direction LR
        HT["HiddenTextProcessor.findHiddenText"]
        OP["filterOutOfPageContents"]
        TF["TextProcessor.filterTinyText"]
        BG["processBackgrounds"]
    end

    UserPDF --> Proc
    Proc --> HT
    Proc --> OP
    Proc --> TF
    Proc --> BG
    HT & OP & TF & BG --> CleanOutput["Safe Markdown/JSON"]
```
**AI Safety Pipeline Overview**

Sources: [java/opendataloader-pdf-core/src/main/java/org/opendataloader/pdf/processors/ContentFilterProcessor.java:53-87](), [java/opendataloader-pdf-core/src/main/java/org/opendataloader/pdf/processors/HiddenTextProcessor.java:30-41]()

## Common Attack Vectors

The system is configured to defend against the following common PDF-based injection techniques by default in the `FilterConfig` [java/opendataloader-pdf-api/src/main/java/org/opendataloader/pdf/api/FilterConfig.java:28-34]():

| Vector | Technique | Default Status | Implementation |
| :--- | :--- | :--- | :--- |
| **Whiteout / Transparent** | Text color matches background (Low Contrast) | **Optional** (`filterHiddenText`) | `HiddenTextProcessor` [java/opendataloader-pdf-core/src/main/java/org/opendataloader/pdf/processors/HiddenTextProcessor.java:31-31]() |
| **Off-page** | Text placed outside the visible `MediaBox` | **Enabled** (`filterOutOfPage`) | `filterOutOfPageContents` [java/opendataloader-pdf-core/src/main/java/org/opendataloader/pdf/processors/ContentFilterProcessor.java:129-141]() |
| **Tiny text** | Sub-pixel font sizes (e.g. < 1pt) | **Enabled** (`filterTinyText`) | `TextProcessor.filterTinyText` [java/opendataloader-pdf-core/src/main/java/org/opendataloader/pdf/processors/ContentFilterProcessor.java:60-63]() |
| **Hidden Layers** | Content in Optional Content Groups (OCGs) | **Enabled** (`filterHiddenOCG`) | `FilterConfig.isFilterHiddenOCG` [java/opendataloader-pdf-api/src/main/java/org/opendataloader/pdf/api/FilterConfig.java:147-150]() |
| **PII Leakage** | Emails, Phones, IP addresses | **Disabled** (`filterSensitiveData`) | `SanitizationRule` regex patterns [java/opendataloader-pdf-api/src/main/java/org/opendataloader/pdf/api/FilterConfig.java:37-78]() |

Sources: [java/opendataloader-pdf-api/src/main/java/org/opendataloader/pdf/api/FilterConfig.java:28-78](), [java/opendataloader-pdf-core/src/main/java/org/opendataloader/pdf/processors/ContentFilterProcessor.java:53-87]()

## Configuration and Control

Safety features are managed via the `FilterConfig` class [java/opendataloader-pdf-api/src/main/java/org/opendataloader/pdf/api/FilterConfig.java:28-28](). This configuration allows fine-grained control over which filters are active during the extraction process.

### CID Font and Extraction Integrity
The system includes safety checks for extraction quality. If more than 30% of characters are detected as "replacement characters" (U+FFFD), typically caused by missing `ToUnicode` mappings in CID fonts, the system logs a warning recommending a switch to hybrid OCR modes [java/opendataloader-pdf-core/src/main/java/org/opendataloader/pdf/processors/ContentFilterProcessor.java:77-83]().

### Sanitization Rules
The system provides a built-in set of `SanitizationRule` objects using regex patterns to identify sensitive data like emails, credit card numbers, and IP addresses [java/opendataloader-pdf-api/src/main/java/org/opendataloader/pdf/api/FilterConfig.java:37-78](). Users can programmatically add or remove rules using `addFilterRule` and `removeFilterRule` [java/opendataloader-pdf-api/src/main/java/org/opendataloader/pdf/api/FilterConfig.java:193-204]().

Sources: [java/opendataloader-pdf-api/src/main/java/org/opendataloader/pdf/api/FilterConfig.java:189-205](), [java/opendataloader-pdf-core/src/main/java/org/opendataloader/pdf/processors/ContentFilterProcessor.java:75-83]()

## Relationship to Accessibility

The safety layer is intrinsically linked to PDF Accessibility. A "Safe" PDF for an AI is often one that is "Accessible" to a human using assistive technology. The `AutoTaggingProcessor` creates a structure tree that establishes a logical reading order [java/opendataloader-pdf-core/src/main/java/org/opendataloader/pdf/processors/AutoTaggingProcessor.java:94-95]().

```mermaid
graph LR
    subgraph "Accessibility Entities"
        TagTree["AutoTaggingProcessor"]
        WCAG["VeraPDF WCAG Algorithms"]
    end

    subgraph "Safety Entities"
        Filter["ContentFilterProcessor"]
        Contrast["ContrastRatioConsumer"]
    end

    TagTree -- "Defines logical flow" --> Filter
    WCAG -- "Provides entity detection" --> Filter
    Filter -- "uses" --> Contrast
    Contrast -- "calculates" --> SafetyCheck["Visibility/Contrast Safety"]
```
**Relationship between Accessibility and Safety**

By leveraging the PDF structure tree (Tagged PDF), the system identifies semantic elements like `ListItem` [java/opendataloader-pdf-core/src/main/java/org/opendataloader/pdf/processors/AutoTaggingProcessor.java:29-29]() and `TableBorder` [java/opendataloader-pdf-core/src/main/java/org/opendataloader/pdf/processors/AutoTaggingProcessor.java:31-31](), ensuring that the extraction follows the author's intended hierarchy rather than just visual positioning.

Sources: [java/opendataloader-pdf-core/src/main/java/org/opendataloader/pdf/processors/AutoTaggingProcessor.java:23-35](), [java/opendataloader-pdf-core/src/main/java/org/opendataloader/pdf/processors/HiddenTextProcessor.java:45-53]()

## Child Pages

For more detailed technical information, please refer to:

### 4.1 [Content Filtering System](#4.1)
Details the algorithmic implementation of `ContentFilterProcessor`, `HiddenTextProcessor`, and the `SanitizationRule` set used for PII detection. Covers how background detection [java/opendataloader-pdf-core/src/main/java/org/opendataloader/pdf/processors/ContentFilterProcessor.java:95-112]() and bounding box overlaps are calculated.

### 4.2 [Tagged PDF and Accessibility](#4.2)
Explains how native PDF structure tags provide a "ground truth" for extraction via `AutoTaggingProcessor` [java/opendataloader-pdf-core/src/main/java/org/opendataloader/pdf/processors/AutoTaggingProcessor.java:80-95](). Covers compliance with PDF/UA and how the system reconstructs document hierarchy.

---

# Page: Content Filtering System

# Content Filtering System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [java/opendataloader-pdf-core/src/main/java/org/opendataloader/pdf/api/FilterConfig.java](java/opendataloader-pdf-core/src/main/java/org/opendataloader/pdf/api/FilterConfig.java)
- [java/opendataloader-pdf-core/src/main/java/org/opendataloader/pdf/processors/ContentFilterProcessor.java](java/opendataloader-pdf-core/src/main/java/org/opendataloader/pdf/processors/ContentFilterProcessor.java)
- [java/opendataloader-pdf-core/src/main/java/org/opendataloader/pdf/processors/HiddenTextProcessor.java](java/opendataloader-pdf-core/src/main/java/org/opendataloader/pdf/processors/HiddenTextProcessor.java)
- [java/opendataloader-pdf-core/src/main/java/org/opendataloader/pdf/processors/StrikethroughProcessor.java](java/opendataloader-pdf-core/src/main/java/org/opendataloader/pdf/processors/StrikethroughProcessor.java)
- [java/opendataloader-pdf-core/src/main/java/org/opendataloader/pdf/utils/ContentSanitizer.java](java/opendataloader-pdf-core/src/main/java/org/opendataloader/pdf/utils/ContentSanitizer.java)
- [java/opendataloader-pdf-core/src/main/java/org/opendataloader/pdf/utils/SanitizationRule.java](java/opendataloader-pdf-core/src/main/java/org/opendataloader/pdf/utils/SanitizationRule.java)
- [java/opendataloader-pdf-core/src/test/java/org/opendataloader/pdf/api/FilterConfigTest.java](java/opendataloader-pdf-core/src/test/java/org/opendataloader/pdf/api/FilterConfigTest.java)
- [java/opendataloader-pdf-core/src/test/java/org/opendataloader/pdf/processors/CidFontDetectionTest.java](java/opendataloader-pdf-core/src/test/java/org/opendataloader/pdf/processors/CidFontDetectionTest.java)
- [java/opendataloader-pdf-core/src/test/java/org/opendataloader/pdf/processors/StrikethroughProcessorTest.java](java/opendataloader-pdf-core/src/test/java/org/opendataloader/pdf/processors/StrikethroughProcessorTest.java)
- [java/opendataloader-pdf-core/src/test/java/org/opendataloader/pdf/utils/ContentSanitizerTest.java](java/opendataloader-pdf-core/src/test/java/org/opendataloader/pdf/utils/ContentSanitizerTest.java)

</details>



The Content Filtering System implements a multi-layered defense mechanism against indirect prompt injection attacks through PDF documents. This system filters potentially malicious content that is invisible or irrelevant to human readers but could be processed by Large Language Models (LLMs), serving as a critical AI safety component in the PDF processing pipeline. It also includes a data sanitization layer to redact sensitive information like emails, IP addresses, and credit card numbers.

## Purpose and Scope

The filtering system addresses specific attack vectors used in "phantom prompt" attacks, where malicious instructions are embedded in PDFs using techniques like transparent text, off-page content, tiny fonts, and background elements. Additionally, the system provides automated PII (Personally Identifiable Information) redaction through the `ContentSanitizer` and structural integrity checks to prevent resource exhaustion attacks.

## System Architecture

The content filtering system operates as a sequential pipeline within the PDF processing workflow, applying multiple specialized filters based on configuration settings.

### Filter and Sanitization Pipeline

```mermaid
flowchart TD
    Input["PDF Content Chunks (List<IChunk>)"] --> ContentFilterProcessor["ContentFilterProcessor.getFilteredContents()"]
    
    subgraph ArtifactFilters ["Artifact & Structural Filters"]
        SameChunk["TextProcessor.removeSameTextChunks()"]
        Decoration["TextProcessor.removeTextDecorationImages()"]
        Background["ContentFilterProcessor.processBackgrounds()"]
    end

    subgraph SafetyFilters ["AI Safety Filters"]
        TinyTextFilter{"filterTinyText enabled?"}
        OffPageFilter{"filterOutOfPage enabled?"}
        HiddenTextFilter["HiddenTextProcessor.findHiddenText()"]
    end

    subgraph Sanitization ["Data Sanitization"]
        SanitizeCheck{"isFilterSensitiveData?"}
        Sanitizer["ContentSanitizer.sanitizeContents()"]
    end
    
    ContentFilterProcessor --> SameChunk
    SameChunk --> Decoration
    Decoration --> TinyTextFilter
    
    TinyTextFilter -->|Yes| TinyProcessor["TextProcessor.filterTinyText()"]
    TinyTextFilter -->|No| OffPageFilter
    TinyProcessor --> OffPageFilter
    
    OffPageFilter -->|Yes| OffPageProcessor["filterOutOfPageContents()"]
    OffPageFilter -->|No| Background
    OffPageProcessor --> Background
    
    Background --> HiddenTextFilter
    HiddenTextFilter --> SanitizeCheck
    
    SanitizeCheck -->|Yes| Sanitizer
    SanitizeCheck -->|No| Output["Filtered & Sanitized IObject List"]
    Sanitizer --> Output
```
Sources: [java/opendataloader-pdf-core/src/main/java/org/opendataloader/pdf/processors/ContentFilterProcessor.java:53-87](), [java/opendataloader-pdf-core/src/main/java/org/opendataloader/pdf/api/FilterConfig.java:28-35](), [java/opendataloader-pdf-core/src/main/java/org/opendataloader/pdf/utils/ContentSanitizer.java:39-49]()

### Class Relationship and Filter Components

```mermaid
classDiagram
    class FilterConfig {
        -filterHiddenText: boolean
        -filterOutOfPage: boolean
        -filterTinyText: boolean
        -filterSensitiveData: boolean
        -filterRules: List~SanitizationRule~
        +addFilterRule(String, String)
    }
    
    class ContentSanitizer {
        -rules: List~SanitizationRule~
        +sanitizeContents(List~List~IObject~~)
        -processTextLine(TextLine)
        -applyReplacementsToChunks(List~TextChunk~, List~ReplacementInfo~) List~TextChunk~
    }
    
    class SanitizationRule {
        -pattern: Pattern
        -replacement: String
        +getPattern() Pattern
        +getReplacement() String
    }

    class HiddenTextProcessor {
        -MIN_CONTRAST_RATIO: double
        +findHiddenText(String, List~IObject~, boolean, String) List~IObject~
    }

    class ContentFilterProcessor {
        +getFilteredContents() List~IObject~
        +processBackgrounds(int, List~IObject~)
        -isBackground(IObject, BoundingBox) boolean
    }
    
    FilterConfig "1" *-- "many" SanitizationRule : contains
    ContentSanitizer --> SanitizationRule : executes
    ContentSanitizer ..> FilterConfig : initialized from
    ContentFilterProcessor ..> FilterConfig : reads
```
Sources: [java/opendataloader-pdf-core/src/main/java/org/opendataloader/pdf/api/FilterConfig.java:28-35](), [java/opendataloader-pdf-core/src/main/java/org/opendataloader/pdf/utils/ContentSanitizer.java:24-38](), [java/opendataloader-pdf-core/src/main/java/org/opendataloader/pdf/utils/SanitizationRule.java:5-21](), [java/opendataloader-pdf-core/src/main/java/org/opendataloader/pdf/processors/HiddenTextProcessor.java:30-31](), [java/opendataloader-pdf-core/src/main/java/org/opendataloader/pdf/processors/ContentFilterProcessor.java:39-41]()

## Individual Filter Implementations

### Hidden Text Detection
The `HiddenTextProcessor` identifies text with a contrast ratio below `1.2d` against its background using a `ContrastRatioConsumer`. If `isFilterHiddenText` is enabled, the text is removed; otherwise, it is marked as hidden via `textChunk.setHiddenText(true)`. This detection is typically performed as a post-processing step to avoid PDF rendering overhead during the primary extraction phase.
Sources: [java/opendataloader-pdf-core/src/main/java/org/opendataloader/pdf/processors/HiddenTextProcessor.java:30-64](), [java/opendataloader-pdf-core/src/main/java/org/opendataloader/pdf/processors/ContentFilterProcessor.java:73-74]()

### Background and Off-Page Detection
- **Off-Page Content**: `filterOutOfPageContents` compares the bounding box of each content object against the page's `MediaBox` or `CropBox`. Objects that do not overlap with the page boundaries are nullified. [java/opendataloader-pdf-core/src/main/java/org/opendataloader/pdf/processors/ContentFilterProcessor.java:129-141]()
- **Background Elements**: `processBackgrounds` identifies `LineArtChunk` elements that cover a significant portion of the page (e.g., >50% width and >10% height, or vice versa) and removes them to prevent decorative elements from being interpreted as meaningful content. [java/opendataloader-pdf-core/src/main/java/org/opendataloader/pdf/processors/ContentFilterProcessor.java:95-112](), [java/opendataloader-pdf-core/src/main/java/org/opendataloader/pdf/processors/ContentFilterProcessor.java:122-127]()

### Strikethrough Detection
The `StrikethroughProcessor` identifies horizontal lines or line-art rectangles that pass through the vertical center of `TextChunk` objects.
- **Criteria**: To avoid false positives (like underlines or table borders), it enforces a rule-to-text height ratio (max 0.25) and vertical center alignment (within 20% tolerance). [java/opendataloader-pdf-core/src/main/java/org/opendataloader/pdf/processors/StrikethroughProcessor.java:41-49]()
- **Action**: Affected chunks are marked with `setIsStrikethroughText()`, which generators use to apply formatting (e.g., `~~text~~` in Markdown). [java/opendataloader-pdf-core/src/main/java/org/opendataloader/pdf/processors/StrikethroughProcessor.java:100-107]()

### Data Sanitization (`ContentSanitizer`)
The `ContentSanitizer` performs regex-based redaction across all document elements, including nested structures like `TableBorder`, `PDFList`, and `SemanticHeaderOrFooter`.
- **Default Rules**: Includes patterns for Emails, IPv4/IPv6, Credit Cards, MAC addresses, and URLs. [java/opendataloader-pdf-core/src/main/java/org/opendataloader/pdf/api/FilterConfig.java:37-78]()
- **Chunk Management**: When a sensitive pattern spans multiple `TextChunk` objects or parts of chunks, `applyReplacementsToChunks` splits and reconstructs the chunks to maintain visual layout while replacing the text content. [java/opendataloader-pdf-core/src/main/java/org/opendataloader/pdf/utils/ContentSanitizer.java:126-170]()

## Configuration System

### FilterConfig Class
`FilterConfig` manages the state of all safety features. By default, invisible content filters (off-page, tiny text, hidden OCGs) are enabled, but sensitive data filtering and hidden text filtering are disabled.
Sources: [java/opendataloader-pdf-core/src/main/java/org/opendataloader/pdf/api/FilterConfig.java:29-33](), [java/opendataloader-pdf-core/src/test/java/org/opendataloader/pdf/api/FilterConfigTest.java:11-19]()

### Font Safety and CID Detection
The system monitors the "replacement character ratio" (U+FFFD). If more than 30% of the characters on a page are replacement characters—often due to missing `ToUnicode` maps in CID fonts—the system issues a warning suggesting the use of OCR fallback via `--hybrid docling-fast`.
Sources: [java/opendataloader-pdf-core/src/main/java/org/opendataloader/pdf/processors/ContentFilterProcessor.java:75-83](), [java/opendataloader-pdf-core/src/test/java/org/opendataloader/pdf/processors/CidFontDetectionTest.java:147-166]()

## Integration with Layout Analysis

The filtering system interacts closely with the layout engine to ensure that filtered or sanitized content does not break the document structure:
- **Contrast Analysis**: Uses `StaticLayoutContainers.getContrastRatioConsumer()` to access rendering-level color information for hidden text detection. [java/opendataloader-pdf-core/src/main/java/org/opendataloader/pdf/processors/HiddenTextProcessor.java:45-48]()
- **Geometry Awareness**: Filters like `isBackground` and `filterOutOfPageContents` rely on `BoundingBox` comparisons against page-level dimensions retrieved via `DocumentProcessor.getPageBoundingBox()`. [java/opendataloader-pdf-core/src/main/java/org/opendataloader/pdf/processors/ContentFilterProcessor.java:96-99](), [java/opendataloader-pdf-core/src/main/java/org/opendataloader/pdf/processors/ContentFilterProcessor.java:130-134]()

---

# Page: Tagged PDF and Accessibility

# Tagged PDF and Accessibility

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [java/opendataloader-pdf-core/src/main/java/org/opendataloader/pdf/api/TaggingResult.java](java/opendataloader-pdf-core/src/main/java/org/opendataloader/pdf/api/TaggingResult.java)
- [java/opendataloader-pdf-core/src/main/java/org/opendataloader/pdf/autotagging/ChunksWriter.java](java/opendataloader-pdf-core/src/main/java/org/opendataloader/pdf/autotagging/ChunksWriter.java)
- [java/opendataloader-pdf-core/src/main/java/org/opendataloader/pdf/autotagging/OperatorStreamKey.java](java/opendataloader-pdf-core/src/main/java/org/opendataloader/pdf/autotagging/OperatorStreamKey.java)
- [java/opendataloader-pdf-core/src/main/java/org/opendataloader/pdf/json/JsonName.java](java/opendataloader-pdf-core/src/main/java/org/opendataloader/pdf/json/JsonName.java)
- [java/opendataloader-pdf-core/src/main/java/org/opendataloader/pdf/json/serializers/SerializerUtil.java](java/opendataloader-pdf-core/src/main/java/org/opendataloader/pdf/json/serializers/SerializerUtil.java)
- [java/opendataloader-pdf-core/src/main/java/org/opendataloader/pdf/pdf/PDFWriter.java](java/opendataloader-pdf-core/src/main/java/org/opendataloader/pdf/pdf/PDFWriter.java)
- [java/opendataloader-pdf-core/src/main/java/org/opendataloader/pdf/processors/AutoTaggingProcessor.java](java/opendataloader-pdf-core/src/main/java/org/opendataloader/pdf/processors/AutoTaggingProcessor.java)
- [java/opendataloader-pdf-core/src/main/java/org/opendataloader/pdf/processors/ExtractionResult.java](java/opendataloader-pdf-core/src/main/java/org/opendataloader/pdf/processors/ExtractionResult.java)
- [java/opendataloader-pdf-core/src/main/java/org/opendataloader/pdf/processors/ProcessingResult.java](java/opendataloader-pdf-core/src/main/java/org/opendataloader/pdf/processors/ProcessingResult.java)
- [java/opendataloader-pdf-core/src/main/java/org/opendataloader/pdf/processors/TaggedDocumentProcessor.java](java/opendataloader-pdf-core/src/main/java/org/opendataloader/pdf/processors/TaggedDocumentProcessor.java)
- [java/pom.xml](java/pom.xml)

</details>



This page explains how the `opendataloader-pdf` system leverages Tagged PDF structure trees to achieve accurate semantic extraction and ensure compliance with accessibility standards like PDF/UA and WCAG. It details the benefits of using structural tags for reading order and heading hierarchy, and how the system processes both tagged and untagged documents.

## The Importance of Tagged PDF for Semantic Extraction

Tagged PDF documents embed a logical structure tree that defines the document's content elements (e.g., headings, paragraphs, lists, tables) and their relationships. This semantic information is crucial for accurate data extraction, especially for AI-powered applications like Retrieval-Augmented Generation (RAG) systems.

When a PDF has proper tags, `opendataloader-pdf` can:
- **Preserve exact layout intent**: The system directly interprets the author's intended structure, eliminating the need for heuristic guessing.
- **Maintain correct reading order**: The logical sequence of content, even in multi-column layouts, is explicitly defined in the structure tree. This is a significant advantage over traditional PDF parsers that often jumble text from different columns.
- **Identify semantic hierarchy**: Headings, lists, and tables are correctly identified and their hierarchical relationships are preserved.

This tag-aware approach leads to higher quality output for RAG pipelines, as it provides semantic ground truth instead of relying on error-prone visual analysis.

### Tag-Aware vs. Tag-Blind Extraction

| Aspect            | Tag-Blind (Heuristics)         | Tag-Aware (Structure Tree)     |
| :---------------- | :----------------------------- | :----------------------------- |
| **Reading order** | Inferred from coordinates      | Author-defined, exact          |
| **Multi-column**  | Often fails on complex layouts | Correct by design              |
| **Headings**      | Guessed from font size         | Semantically tagged (H1-H6)    |
| **Tables**        | Cell boundaries estimated      | Row/column spans preserved     |
| **Lists**         | Detected by bullet patterns    | List structure explicit        |
| **Processing speed** | Slower (visual analysis)       | Faster (direct extraction)     |

## Accessibility Compliance (PDF/UA, WCAG)

Tagged PDFs are fundamental for digital accessibility. Regulations mandate accessible digital documents, and the international standard for accessible PDF documents is PDF/UA (ISO 14289).

`opendataloader-pdf` supports extraction and creation of structure tags, which is critical for PDF/UA compliance. The system maps extraction types to canonical PDF/UA tags during serialization [java/opendataloader-pdf-core/src/main/java/org/opendataloader/pdf/json/serializers/SerializerUtil.java:154-165]().

| Extraction Type | PDF/UA Tag | Logic |
| :--- | :--- | :--- |
| `HEADING_TYPE` | `H1` - `H6` | Based on `SemanticHeading.getHeadingLevel()` [java/opendataloader-pdf-core/src/main/java/org/opendataloader/pdf/json/serializers/SerializerUtil.java:160-164]() |
| `PARAGRAPH_TYPE` | `P` | Standard paragraph tag |
| `TABLE_TYPE` | `Table` | Standard table structure |
| `LIST_TYPE` | `L` | Standard list container |

Sources: [java/opendataloader-pdf-core/src/main/java/org/opendataloader/pdf/json/serializers/SerializerUtil.java:154-180]()

## Leveraging Tags for Reading Order and Heading Hierarchy

The `TaggedDocumentProcessor` class [java/opendataloader-pdf-core/src/main/java/org/opendataloader/pdf/processors/TaggedDocumentProcessor.java:25-25]() is central to processing tagged PDF documents. It iterates through the PDF's structure tree, extracting semantic elements directly.

### Processing the Structure Tree

The `processDocument` method [java/opendataloader-pdf-core/src/main/java/org/opendataloader/pdf/processors/TaggedDocumentProcessor.java:31-65]() initializes processing by obtaining the document's structure tree via `StaticContainers.getDocument().getTree()` [java/opendataloader-pdf-core/src/main/java/org/opendataloader/pdf/processors/TaggedDocumentProcessor.java:39-39](). It then calls `processStructElem` [java/opendataloader-pdf-core/src/main/java/org/opendataloader/pdf/processors/TaggedDocumentProcessor.java:40-40]() to recursively traverse the tree.

The `processStructElem` method [java/opendataloader-pdf-core/src/main/java/org/opendataloader/pdf/processors/TaggedDocumentProcessor.java:98-142]() identifies different semantic types (`SemanticType`) such as `CAPTION`, `HEADING`, `LIST`, `PARAGRAPH`, and `TABLE`. Based on the `SemanticType`, it dispatches to specific processing methods like `processHeading` [java/opendataloader-pdf-core/src/main/java/org/opendataloader/pdf/processors/TaggedDocumentProcessor.java:116-117]() and `processParagraph` [java/opendataloader-pdf-core/src/main/java/org/opendataloader/pdf/processors/TaggedDocumentProcessor.java:125-126]().

#### Tagged PDF Processing Flow

```mermaid
graph TD
    A["PDF Document"] --> B["StaticContainers.getDocument().getTree()"]
    B --> C["ITree (Structure Tree)"]
    C --> D["TaggedDocumentProcessor.processDocument()"]
    D --> E["TaggedDocumentProcessor.processStructElem(INode node, INode parent)"]
    E -- "Recursively traverses" --> F{INode type?}
    F -- "SemanticFigure" --> G["processImage()"]
    F -- "SemanticSpan" --> H["processTextChunk()"]
    F -- "SemanticType.HEADING" --> I["processHeading()"]
    F -- "SemanticType.LIST" --> J["processList()"]
    F -- "SemanticType.PARAGRAPH" --> K["processParagraph()"]
    F -- "SemanticType.TABLE" --> L["processTable()"]
    G & H & I & J & K & L --> M["addObjectToContent()"]
    M --> N["List<List<IObject>> contents (per page)"]
    N --> O["TextLineProcessor.processTextLines()"]
    O --> P["ParagraphProcessor.processParagraphs()"]
    P --> Q["HeaderFooterProcessor.processHeadersAndFooters()"]
    Q --> R["Final Structured Content"]
```
*Diagram: Tagged PDF Processing Flow*
Sources: [java/opendataloader-pdf-core/src/main/java/org/opendataloader/pdf/processors/TaggedDocumentProcessor.java:31-142]()

## Auto-Tagging and Structural Reconstruction

For documents that lack native tags, the system provides an `AutoTaggingProcessor` [java/opendataloader-pdf-core/src/main/java/org/opendataloader/pdf/processors/AutoTaggingProcessor.java:43-43]() which can programmatically inject a structure tree into the PDF.

### Implementation of Structural Injection
The `tagDocument` method [java/opendataloader-pdf-core/src/main/java/org/opendataloader/pdf/processors/AutoTaggingProcessor.java:80-102]() performs the following:
1.  **Root Creation**: Creates the `/StructTreeRoot` in the document catalog [java/opendataloader-pdf-core/src/main/java/org/opendataloader/pdf/processors/AutoTaggingProcessor.java:94-94]().
2.  **Element Generation**: Iterates through the extracted `IObject` list to create corresponding structure elements [java/opendataloader-pdf-core/src/main/java/org/opendataloader/pdf/processors/AutoTaggingProcessor.java:95-95]().
3.  **Parent Tree Linkage**: Builds the `/ParentTree` to link content items (MCIDs) and annotations back to their structure elements [java/opendataloader-pdf-core/src/main/java/org/opendataloader/pdf/processors/AutoTaggingProcessor.java:100-100]().
4.  **Content Stream Rewriting**: Uses `ChunksWriter` [java/opendataloader-pdf-core/src/main/java/org/opendataloader/pdf/autotagging/ChunksWriter.java:27-27]() to wrap PDF drawing instructions in Marked Content operators (`BDC`/`EMC`) [java/opendataloader-pdf-core/src/main/java/org/opendataloader/pdf/autotagging/ChunksWriter.java:84-85]().

### Auto-Tagging Data Flow

```mermaid
graph TD
    A["PDDocument (Untagged)"] --> B["AutoTaggingProcessor.tagDocument()"]
    B --> C["createStructTreeRoot()"]
    B --> D["createStructureTreeElements()"]
    D --> E["ChunksWriter.processTokens()"]
    E --> F["Inject BDC/EMC Operators"]
    F --> G["updatePages()"]
    G --> H["createParentTree()"]
    H --> I["PDDocument (Tagged/Accessible)"]
    
    subgraph "Stream Processing"
        E --> J["OperatorStreamKey"]
        J --> K["Map<Integer, Set<StreamInfo>>"]
    end
```
*Diagram: Auto-Tagging Data Flow*
Sources: [java/opendataloader-pdf-core/src/main/java/org/opendataloader/pdf/processors/AutoTaggingProcessor.java:80-102](), [java/opendataloader-pdf-core/src/main/java/org/opendataloader/pdf/autotagging/ChunksWriter.java:58-75]()

## Metadata and Identification

The system assigns a `recognizedStructureId` to every extracted element [java/opendataloader-pdf-core/src/main/java/org/opendataloader/pdf/processors/TaggedDocumentProcessor.java:153-153](). This ID is used to maintain a link between the extracted semantic JSON and the physical structure tree elements in the PDF.

When generating output, `SerializerUtil` ensures that the `pdfua_tag` is included in the JSON representation, providing clear traceability for accessibility audits [java/opendataloader-pdf-core/src/main/java/org/opendataloader/pdf/json/serializers/SerializerUtil.java:128-131]().

Sources: [java/opendataloader-pdf-core/src/main/java/org/opendataloader/pdf/processors/TaggedDocumentProcessor.java:153-153](), [java/opendataloader-pdf-core/src/main/java/org/opendataloader/pdf/json/serializers/SerializerUtil.java:126-145]()

---

# Page: Hybrid Mode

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

# Page: Triage and Backend Routing

# Triage and Backend Routing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/hybrid/hybrid-mode-design.md](docs/hybrid/hybrid-mode-design.md)
- [docs/hybrid/hybrid-mode-tasks.md](docs/hybrid/hybrid-mode-tasks.md)
- [java/opendataloader-pdf-core/src/main/java/org/opendataloader/pdf/hybrid/DoclingFastServerClient.java](java/opendataloader-pdf-core/src/main/java/org/opendataloader/pdf/hybrid/DoclingFastServerClient.java)
- [java/opendataloader-pdf-core/src/main/java/org/opendataloader/pdf/hybrid/HancomAIClient.java](java/opendataloader-pdf-core/src/main/java/org/opendataloader/pdf/hybrid/HancomAIClient.java)
- [java/opendataloader-pdf-core/src/main/java/org/opendataloader/pdf/hybrid/HancomClient.java](java/opendataloader-pdf-core/src/main/java/org/opendataloader/pdf/hybrid/HancomClient.java)
- [java/opendataloader-pdf-core/src/main/java/org/opendataloader/pdf/hybrid/HybridClient.java](java/opendataloader-pdf-core/src/main/java/org/opendataloader/pdf/hybrid/HybridClient.java)
- [java/opendataloader-pdf-core/src/main/java/org/opendataloader/pdf/hybrid/TriageLogger.java](java/opendataloader-pdf-core/src/main/java/org/opendataloader/pdf/hybrid/TriageLogger.java)
- [java/opendataloader-pdf-core/src/main/java/org/opendataloader/pdf/hybrid/TriageProcessor.java](java/opendataloader-pdf-core/src/main/java/org/opendataloader/pdf/hybrid/TriageProcessor.java)
- [java/opendataloader-pdf-core/src/main/java/org/opendataloader/pdf/processors/HybridDocumentProcessor.java](java/opendataloader-pdf-core/src/main/java/org/opendataloader/pdf/processors/HybridDocumentProcessor.java)
- [java/opendataloader-pdf-core/src/main/java/org/opendataloader/pdf/utils/BulletedParagraphUtils.java](java/opendataloader-pdf-core/src/main/java/org/opendataloader/pdf/utils/BulletedParagraphUtils.java)
- [java/opendataloader-pdf-core/src/test/java/org/opendataloader/pdf/HybridBackendFailureIntegrationTest.java](java/opendataloader-pdf-core/src/test/java/org/opendataloader/pdf/HybridBackendFailureIntegrationTest.java)
- [java/opendataloader-pdf-core/src/test/java/org/opendataloader/pdf/hybrid/HealthCheckTest.java](java/opendataloader-pdf-core/src/test/java/org/opendataloader/pdf/hybrid/HealthCheckTest.java)
- [java/opendataloader-pdf-core/src/test/java/org/opendataloader/pdf/hybrid/TriageLoggerTest.java](java/opendataloader-pdf-core/src/test/java/org/opendataloader/pdf/hybrid/TriageLoggerTest.java)
- [java/opendataloader-pdf-core/src/test/java/org/opendataloader/pdf/hybrid/TriageProcessorIntegrationTest.java](java/opendataloader-pdf-core/src/test/java/org/opendataloader/pdf/hybrid/TriageProcessorIntegrationTest.java)
- [java/opendataloader-pdf-core/src/test/java/org/opendataloader/pdf/hybrid/TriageProcessorTest.java](java/opendataloader-pdf-core/src/test/java/org/opendataloader/pdf/hybrid/TriageProcessorTest.java)
- [java/opendataloader-pdf-core/src/test/java/org/opendataloader/pdf/processors/HybridDocumentProcessorTest.java](java/opendataloader-pdf-core/src/test/java/org/opendataloader/pdf/processors/HybridDocumentProcessorTest.java)

</details>



The **Hybrid Mode** in `opendataloader-pdf` utilizes a dual-path architecture to balance processing speed and extraction quality. While the Java core provides high-performance extraction for standard text and layouts, complex elements like tables or multi-column charts are routed to specialized AI backends. This routing is managed by the `TriageProcessor`, which analyzes page content in real-time to make a `JAVA` vs `BACKEND` decision [java/opendataloader-pdf-core/src/main/java/org/opendataloader/pdf/hybrid/TriageProcessor.java:39-48]().

## Hybrid Processing Pipeline

The `HybridDocumentProcessor` coordinates the lifecycle of a document conversion when hybrid mode is enabled. It follows a multi-phase approach to ensure optimal resource utilization [java/opendataloader-pdf-core/src/main/java/org/opendataloader/pdf/processors/HybridDocumentProcessor.java:79-89]().

1.  **Availability Check**: Before processing, the system verifies the backend server's health via `HybridClient.checkAvailability()` [java/opendataloader-pdf-core/src/main/java/org/opendataloader/pdf/processors/HybridDocumentProcessor.java:234-234]().
2.  **Content Filtering**: All pages are first passed through the `ContentFilterProcessor` to remove artifacts (hidden text, off-page content) and collect raw `IObject` entities for triage [java/opendataloader-pdf-core/src/main/java/org/opendataloader/pdf/processors/HybridDocumentProcessor.java:246-246]().
3.  **Triage**: The `TriageProcessor` evaluates the filtered content to determine the routing for each page [java/opendataloader-pdf-core/src/main/java/org/opendataloader/pdf/processors/HybridDocumentProcessor.java:266-267]().
4.  **Concurrent Execution**: Pages marked for `JAVA` are processed locally using semantic processors. Pages marked for `BACKEND` are bundled and sent to the external AI server (e.g., `docling-fast-server`) [java/opendataloader-pdf-core/src/main/java/org/opendataloader/pdf/processors/HybridDocumentProcessor.java:323-335]().
5.  **Result Merging**: The system merges local `IObject` lists with transformed backend results, maintaining the original document page order [java/opendataloader-pdf-core/src/main/java/org/opendataloader/pdf/processors/HybridDocumentProcessor.java:416-418]().

### Data Flow and Entity Mapping
The following diagram illustrates how the `HybridDocumentProcessor` bridges the local Java environment with external AI services.

**Hybrid Routing Logic**
```mermaid
graph TD
    subgraph "Java Core Space"
        A["HybridDocumentProcessor"] --> B["TriageProcessor"]
        B -- "TriageDecision.JAVA" --> C["Java Path (Parallel)"]
        B -- "TriageDecision.BACKEND" --> D["Backend Path (Async)"]
        C --> E["IObject List"]
        F["HybridResponse (JSON)"] -- "DoclingSchemaTransformer" --> G["IObject List"]
        E --> H["Merge & Sort"]
        G --> H
    end

    subgraph "Backend Space"
        D -- "HybridRequest (Multipart PDF)" --> I["FastAPI /v1/convert/file"]
        I --> J["Docling / Hancom Engine"]
        J --> F
    end
```
Sources: [java/opendataloader-pdf-core/src/main/java/org/opendataloader/pdf/processors/HybridDocumentProcessor.java:79-89](), [java/opendataloader-pdf-core/src/main/java/org/opendataloader/pdf/hybrid/HybridClient.java:125-151]()

---

## TriageProcessor Decision Engine

The `TriageProcessor` uses a **conservative strategy** designed to minimize false negatives (missing a table). It is preferable to send a simple page to the backend (False Positive) than to process a complex table with the Java engine (False Negative), as the backend can handle both correctly [java/opendataloader-pdf-core/src/main/java/org/opendataloader/pdf/hybrid/TriageProcessor.java:45-48]().

### Triage Signals
The engine looks for specific "signals" within the raw PDF stream to trigger `BACKEND` routing:

| Signal Category | Description | Key Constants |
| :--- | :--- | :--- |
| **Vector Graphics** | Detects table borders or grid patterns using `LineArtChunk` and `TableBorder` entities. | `MIN_LINE_ART_FOR_TABLE = 8` [java/opendataloader-pdf-core/src/main/java/org/opendataloader/pdf/hybrid/TriageProcessor.java:77-77]() |
| **Aligned Text** | Identifies columns or rows by finding groups of `LineChunk` sharing baselines. | `DEFAULT_ALIGNED_LINE_GROUPS_THRESHOLD = 5` [java/opendataloader-pdf-core/src/main/java/org/opendataloader/pdf/hybrid/TriageProcessor.java:57-57]() |
| **Visual Density** | Measures the ratio of line segments to text chunks. | `MIN_PATTERN_DENSITY = 0.10` [java/opendataloader-pdf-core/src/main/java/org/opendataloader/pdf/hybrid/TriageProcessor.java:107-107]() |
| **Large Images** | Routes pages with significant image areas (11% of page). | `MIN_LARGE_IMAGE_RATIO = 0.11` [java/opendataloader-pdf-core/src/main/java/org/opendataloader/pdf/hybrid/TriageProcessor.java:95-95]() |

**Triage Signal Detection Flow**
```mermaid
graph TD
    "Page Content" --> "Signal Analysis"
    subgraph "TriageProcessor Engine"
        "Signal Analysis" --> S1["detectGridPatterns()"]
        "Signal Analysis" --> S2["detectAlignedShortLines()"]
        "Signal Analysis" --> S3["calculateImageAreaRatio()"]
        S1 & S2 & S3 --> "TriageResult"
    end
    "TriageResult" --> D{Decision}
    D -- "Score > Threshold" --> BACKEND["TriageDecision.BACKEND"]
    D -- "Score <= Threshold" --> JAVA["TriageDecision.JAVA"]
```
Sources: [java/opendataloader-pdf-core/src/main/java/org/opendataloader/pdf/hybrid/TriageProcessor.java:436-460](), [java/opendataloader-pdf-core/src/test/java/org/opendataloader/pdf/hybrid/TriageProcessorTest.java:102-108]()

---

## Backend Clients and Routing

The system abstracts backend communication through the `HybridClient` interface [java/opendataloader-pdf-core/src/main/java/org/opendataloader/pdf/hybrid/HybridClient.java:39-39](). The `HybridClientFactory` manages these instances, providing caching to avoid redundant thread pool creation.

### Supported Backends
*   **Docling Fast Server (`docling-fast`)**: Communicates with the `opendataloader-pdf-hybrid` Python server. It uses a singleton pattern for the `DocumentConverter` to achieve significantly higher throughput than standard `docling-serve` [java/opendataloader-pdf-core/src/main/java/org/opendataloader/pdf/hybrid/DoclingFastServerClient.java:42-45]().
*   **Hancom AI (`hancom-ai`)**: A client for the Hancom AI HOCR SDK which performs layout analysis, OCR, and Table Structure Recognition (TSR) [java/opendataloader-pdf-core/src/main/java/org/opendataloader/pdf/hybrid/HancomAIClient.java:51-57]().
*   **Hancom Cloud (`hancom`)**: Communicates with the Hancom Document AI cloud service [java/opendataloader-pdf-core/src/main/java/org/opendataloader/pdf/hybrid/HancomClient.java:35-43]().

### Fallback Mechanism
If a backend request fails or the server is unreachable, the system provides a **Java Fallback** mechanism if enabled via `config.getHybridConfig().setFallbackToJava(true)` [java/opendataloader-pdf-core/src/test/java/org/opendataloader/pdf/HybridBackendFailureIntegrationTest.java:149-149]().
1.  **Connectivity Failure**: If the health check fails during `checkAvailability()`, the processor routes all pages through the Java path [java/opendataloader-pdf-core/src/test/java/org/opendataloader/pdf/HybridBackendFailureIntegrationTest.java:151-153]().
2.  **Partial Processing Failure**: If the backend returns `failed_pages`, those specific pages are re-processed using local Java processors [java/opendataloader-pdf-core/src/main/java/org/opendataloader/pdf/processors/HybridDocumentProcessor.java:369-375]().

---

## Result Merging and Schema Transformation

Since the Java core and external backends produce different data structures, the system uses `HybridSchemaTransformer` implementations to normalize outputs into the standard `IObject` list format.

*   **DoclingSchemaTransformer**: Maps Docling's hierarchical JSON into semantic `IObject` entities like `Table`, `Heading`, and `Paragraph` [java/opendataloader-pdf-core/src/main/java/org/opendataloader/pdf/hybrid/DoclingSchemaTransformer.java:1-50]().
*   **HancomAISchemaTransformer**: Transforms the Hancom AI HOCR response, including OCR word-level metadata and TSR results, into semantic project entities [java/opendataloader-pdf-core/src/main/java/org/opendataloader/pdf/hybrid/HancomAIClient.java:59-60]().

### Merging Logic
The `HybridDocumentProcessor` ensures that results from both paths are interleaved correctly based on page number [java/opendataloader-pdf-core/src/main/java/org/opendataloader/pdf/processors/HybridDocumentProcessor.java:416-425](). It maintains state for `lastHybridTimings` and `lastElementMetadata` to support downstream analysis and citation generation [java/opendataloader-pdf-core/src/main/java/org/opendataloader/pdf/processors/HybridDocumentProcessor.java:98-114]().

Sources: [java/opendataloader-pdf-core/src/main/java/org/opendataloader/pdf/processors/HybridDocumentProcessor.java:79-89](), [java/opendataloader-pdf-core/src/main/java/org/opendataloader/pdf/hybrid/HybridClient.java:184-190](), [java/opendataloader-pdf-core/src/main/java/org/opendataloader/pdf/hybrid/DoclingFastServerClient.java:134-141]()

---

# Page: Hybrid Backend Server

# Hybrid Backend Server

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/hybrid/docling-speed-optimization-plan.md](docs/hybrid/docling-speed-optimization-plan.md)
- [docs/hybrid/experiments/chunking_strategy/conclusion.json](docs/hybrid/experiments/chunking_strategy/conclusion.json)
- [docs/hybrid/experiments/chunking_strategy/docling_benchmark_report.json](docs/hybrid/experiments/chunking_strategy/docling_benchmark_report.json)
- [docs/hybrid/experiments/chunking_strategy/docling_page_range_benchmark.py](docs/hybrid/experiments/chunking_strategy/docling_page_range_benchmark.py)
- [docs/hybrid/experiments/speed/baseline_results.json](docs/hybrid/experiments/speed/baseline_results.json)
- [docs/hybrid/experiments/speed/fastapi_results.json](docs/hybrid/experiments/speed/fastapi_results.json)
- [docs/hybrid/experiments/speed/speed-experiment-2026-01-03.md](docs/hybrid/experiments/speed/speed-experiment-2026-01-03.md)
- [docs/hybrid/experiments/speed/subprocess_results.json](docs/hybrid/experiments/speed/subprocess_results.json)
- [java/opendataloader-pdf-core/src/main/java/org/opendataloader/pdf/api/AutoTagger.java](java/opendataloader-pdf-core/src/main/java/org/opendataloader/pdf/api/AutoTagger.java)
- [java/opendataloader-pdf-core/src/main/java/org/opendataloader/pdf/hybrid/DoclingSchemaTransformer.java](java/opendataloader-pdf-core/src/main/java/org/opendataloader/pdf/hybrid/DoclingSchemaTransformer.java)
- [java/opendataloader-pdf-core/src/main/java/org/opendataloader/pdf/hybrid/ElementMetadata.java](java/opendataloader-pdf-core/src/main/java/org/opendataloader/pdf/hybrid/ElementMetadata.java)
- [java/opendataloader-pdf-core/src/main/java/org/opendataloader/pdf/hybrid/HancomAISchemaTransformer.java](java/opendataloader-pdf-core/src/main/java/org/opendataloader/pdf/hybrid/HancomAISchemaTransformer.java)
- [java/opendataloader-pdf-core/src/main/java/org/opendataloader/pdf/hybrid/HancomSchemaTransformer.java](java/opendataloader-pdf-core/src/main/java/org/opendataloader/pdf/hybrid/HancomSchemaTransformer.java)
- [java/opendataloader-pdf-core/src/main/java/org/opendataloader/pdf/hybrid/HybridSchemaTransformer.java](java/opendataloader-pdf-core/src/main/java/org/opendataloader/pdf/hybrid/HybridSchemaTransformer.java)
- [java/opendataloader-pdf-core/src/main/java/org/opendataloader/pdf/json/serializers/SemanticTextNodeSerializer.java](java/opendataloader-pdf-core/src/main/java/org/opendataloader/pdf/json/serializers/SemanticTextNodeSerializer.java)
- [java/opendataloader-pdf-core/src/test/java/org/opendataloader/pdf/hybrid/ElementMetadataTest.java](java/opendataloader-pdf-core/src/test/java/org/opendataloader/pdf/hybrid/ElementMetadataTest.java)
- [java/opendataloader-pdf-core/src/test/java/org/opendataloader/pdf/hybrid/HancomAISchemaTransformerTest.java](java/opendataloader-pdf-core/src/test/java/org/opendataloader/pdf/hybrid/HancomAISchemaTransformerTest.java)
- [java/opendataloader-pdf-core/src/test/java/org/opendataloader/pdf/json/serializers/ElementMetadataSerializerTest.java](java/opendataloader-pdf-core/src/test/java/org/opendataloader/pdf/json/serializers/ElementMetadataSerializerTest.java)
- [python/opendataloader-pdf/src/opendataloader_pdf/hybrid_server.py](python/opendataloader-pdf/src/opendataloader_pdf/hybrid_server.py)
- [python/opendataloader-pdf/tests/test_hybrid_server.py](python/opendataloader-pdf/tests/test_hybrid_server.py)
- [python/opendataloader-pdf/tests/test_hybrid_server_nonblocking.py](python/opendataloader-pdf/tests/test_hybrid_server_nonblocking.py)
- [python/opendataloader-pdf/tests/test_hybrid_server_ocr_options.py](python/opendataloader-pdf/tests/test_hybrid_server_ocr_options.py)
- [python/opendataloader-pdf/tests/test_hybrid_server_partial_success.py](python/opendataloader-pdf/tests/test_hybrid_server_partial_success.py)
- [python/opendataloader-pdf/tests/test_hybrid_server_picture_description.py](python/opendataloader-pdf/tests/test_hybrid_server_picture_description.py)

</details>



The **Hybrid Backend Server** (`opendataloader-pdf-hybrid`) is a Python-based FastAPI service designed to handle complex PDF pages that require advanced AI processing. It serves as the primary external backend for the `HybridDocumentProcessor` when the system determines that a page contains complex layouts, dense tables, or requires OCR that exceeds the capabilities of the Java-based core engine.

## Overview and Purpose

The hybrid server is optimized for high-performance PDF-to-JSON conversion by wrapping the **Docling** SDK with a singleton `DocumentConverter` pattern [python/opendataloader-pdf/src/opendataloader_pdf/hybrid_server.py:2-7](). This architecture avoids the significant overhead of re-initializing AI models for every request, resulting in approximately 3.3x–3.5x faster performance compared to standard implementations [docs/hybrid/docling-speed-optimization-plan.md:7-10]().

The server provides a primary endpoint, `/v1/convert/file`, which accepts a PDF file and optional page ranges, returning a structured JSON response in the Docling format. This JSON is subsequently transformed back into the internal `IObject` hierarchy by the Java client using specialized transformers [java/opendataloader-pdf-core/src/main/java/org/opendataloader/pdf/hybrid/DoclingSchemaTransformer.java:44-48]().

### Key Features
*   **Docling Integration**: Leverages IBM's Docling for state-of-the-art layout analysis and table extraction [python/opendataloader-pdf/src/opendataloader_pdf/hybrid_server.py:2-7]().
*   **EasyOCR Support**: Provides multi-language OCR capabilities (e.g., "ch_sim,en", "ko") [python/opendataloader-pdf/src/opendataloader_pdf/hybrid_server.py:27-31]().
*   **AI Enrichments**: Supports formula extraction (LaTeX) and picture description (Alt-text) via vision-language models like **SmolVLM** [python/opendataloader-pdf/src/opendataloader_pdf/hybrid_server.py:39-43]().
*   **Unicode Sanitization**: Automatically replaces lone surrogates (U+D800..U+DFFF) and null characters produced by malformed PDF encodings with `U+FFFD` to prevent downstream JSON parsing errors [python/opendataloader-pdf/src/opendataloader_pdf/hybrid_server.py:113-114]().

---

## System Architecture

The hybrid server operates as a stateless worker. The Java core acts as the orchestrator, performing triage and routing specific pages to this server via HTTP.

### Component Interaction Diagram
This diagram illustrates the relationship between the Java `HybridDocumentProcessor` and the Python `hybrid_server.py` entities.

Title: Hybrid Communication Flow
```mermaid
graph TD
    subgraph "Java Core (Client)"
        A["HybridDocumentProcessor"] --> B["DoclingFastServerClient"]
        B --> C["DoclingSchemaTransformer"]
        B --> D["HancomAISchemaTransformer"]
    end

    subgraph "Python Backend (Server)"
        E["/v1/convert/file (FastAPI)"] --> F["DocumentConverter (Singleton)"]
        F --> G["Docling SDK"]
        G --> H["EasyOCR / TableFormer"]
        G --> I["SmolVLM (Enrichments)"]
    end

    B -- "POST (Multipart PDF)" --> E
    E -- "JSON (DoclingDocument)" --> B
    C & D -- "Map to IObject" --> A
```
Sources: [java/opendataloader-pdf-core/src/main/java/org/opendataloader/pdf/hybrid/DoclingSchemaTransformer.java:72-76](), [python/opendataloader-pdf/src/opendataloader_pdf/hybrid_server.py:105-111](), [java/opendataloader-pdf-core/src/main/java/org/opendataloader/pdf/hybrid/HancomAISchemaTransformer.java:91-95]()

---

## API Implementation

The server is implemented using FastAPI with a thread-safe locking mechanism to serialize calls to the underlying `DocumentConverter` [python/opendataloader-pdf/src/opendataloader_pdf/hybrid_server.py:108-111]().

### Endpoint: `/v1/convert/file`
The endpoint handles `multipart/form-data` uploads. It streams the uploaded bytes to a temporary file before passing the path to the Docling converter to minimize memory pressure [python/opendataloader-pdf/src/opendataloader_pdf/hybrid_server.py:210-225]().

| Parameter | Type | Description |
| :--- | :--- | :--- |
| `files` | `UploadFile` | The PDF document to process. |
| `page_ranges` | `str` (Optional) | Comma-separated ranges (e.g., "1-3,5") to process. |

### Error Handling and Partial Success
If Docling encounters issues with specific pages (e.g., `std::bad_alloc` or invalid code points), it returns a `partial_success` status. The server calculates `failed_pages` by parsing error messages (e.g., "Page N: <error>") and performing gap detection against the returned page dictionary [python/opendataloader-pdf/src/opendataloader_pdf/hybrid_server.py:117-138](), [python/opendataloader-pdf/src/opendataloader_pdf/hybrid_server.py:165-181]().

Sources: [python/opendataloader-pdf/src/opendataloader_pdf/hybrid_server.py:165-200](), [python/opendataloader-pdf/tests/test_hybrid_server_partial_success.py:32-44]()

---

## Schema Transformation

The Java core uses the `HybridSchemaTransformer` interface to normalize various backend responses into the internal `IObject` hierarchy [java/opendataloader-pdf-core/src/main/java/org/opendataloader/pdf/hybrid/HybridSchemaTransformer.java:37-40]().

### DoclingSchemaTransformer
Maps Docling-specific labels to semantic entities [java/opendataloader-pdf-core/src/main/java/org/opendataloader/pdf/hybrid/DoclingSchemaTransformer.java:51-59]():

| Docling Label | OpenDataLoader Entity |
| :--- | :--- |
| `text`, `caption`, `footnote` | `SemanticParagraph` |
| `section_header` | `SemanticHeading` |
| `table` | `TableBorder` (with `TableBorderRow`/`Cell`) |
| `picture` | `SemanticPicture` |
| `formula` | `SemanticFormula` |
| `page_header`, `page_footer` | *Filtered out (Furniture)* |

### HancomAISchemaTransformer
Handles a different schema used by Hancom AI backends, including integer-based labels (0-17) and 300 DPI coordinate scaling [java/opendataloader-pdf-core/src/main/java/org/opendataloader/pdf/hybrid/HancomAISchemaTransformer.java:57-90](). It performs advanced **Heading Level Inference** based on bounding box height to distinguish between H1–H6 [java/opendataloader-pdf-core/src/test/java/org/opendataloader/pdf/hybrid/HancomAISchemaTransformerTest.java:43-48]().

### Coordinate Systems
*   **Docling**: Uses `BOTTOMLEFT` origin, matching OpenDataLoader [java/opendataloader-pdf-core/src/main/java/org/opendataloader/pdf/hybrid/DoclingSchemaTransformer.java:61-64]().
*   **Hancom AI**: Uses `TOPLEFT` origin in pixels. The transformer converts these to `BOTTOMLEFT` PDF points using the page height and a `72/300` scale factor [java/opendataloader-pdf-core/src/main/java/org/opendataloader/pdf/hybrid/HancomAISchemaTransformer.java:86-90]().

### Transformation Data Flow
Title: Docling JSON to IObject Mapping
```mermaid
graph LR
    subgraph "Input: Docling JSON"
        J1["'texts' array"]
        J2["'tables' array"]
        J3["'pictures' array"]
    end

    subgraph "DoclingSchemaTransformer"
        T1["transformText()"]
        T2["transformTable()"]
        T3["transformPicture()"]
        S["sortByReadingOrder()"]
    end

    subgraph "Output: List<IObject>"
        O1["SemanticParagraph / Heading"]
        O2["TableBorder"]
        O3["SemanticPicture / Formula"]
    end

    J1 --> T1 --> O1
    J2 --> T2 --> O2
    J3 --> T3 --> O3
    O1 & O2 & O3 --> S
```
Sources: [java/opendataloader-pdf-core/src/main/java/org/opendataloader/pdf/hybrid/DoclingSchemaTransformer.java:102-153](), [java/opendataloader-pdf-core/src/main/java/org/opendataloader/pdf/hybrid/HancomAISchemaTransformer.java:121-122]()

---

## Element Metadata and Serialization

The hybrid pipeline captures rich metadata for each extracted element, stored in the `ElementMetadata` class [java/opendataloader-pdf-core/src/main/java/org/opendataloader/pdf/hybrid/ElementMetadata.java:26-27]().

### Captured Metadata Fields
*   `aiScore`: The confidence score (0.0–1.0) from the DLA model [java/opendataloader-pdf-core/src/main/java/org/opendataloader/pdf/hybrid/ElementMetadata.java:29]().
*   `tsr`: Table Structure Recognition metadata, including the reconstructed HTML and runtime [java/opendataloader-pdf-core/src/main/java/org/opendataloader/pdf/hybrid/ElementMetadata.java:184-189]().
*   `caption`: Vision-model generated descriptions for images [java/opendataloader-pdf-core/src/main/java/org/opendataloader/pdf/hybrid/ElementMetadata.java:222-227]().
*   `textSource`: Indicates if text was extracted from the "stream" or via "ocr" [java/opendataloader-pdf-core/src/main/java/org/opendataloader/pdf/hybrid/ElementMetadata.java:66-67]().

This metadata is serialized into the final JSON output via `ElementMetadataSerializer`, allowing downstream RAG applications to inspect the "reasoning" or confidence of the AI extraction [java/opendataloader-pdf-core/src/test/java/org/opendataloader/pdf/json/serializers/ElementMetadataSerializerTest.java:60-65]().

Sources: [java/opendataloader-pdf-core/src/main/java/org/opendataloader/pdf/hybrid/ElementMetadata.java:26-68](), [java/opendataloader-pdf-core/src/test/java/org/opendataloader/pdf/hybrid/ElementMetadataTest.java:41-62]()

---

## Deployment and CLI Reference

The server is distributed as part of the Python package and can be started via the `opendataloader-pdf-hybrid` command [python/opendataloader-pdf/src/opendataloader_pdf/hybrid_server.py:15-16]().

### Common CLI Options
*   `--port`: Server port (Default: 5002) [python/opendataloader-pdf/src/opendataloader_pdf/hybrid_server.py:85]().
*   `--ocr-lang`: Languages for EasyOCR (e.g., "ko", "ch_sim,en") [python/opendataloader-pdf/src/opendataloader_pdf/hybrid_server.py:27-31]().
*   `--device`: Execution device, such as `cpu`, `cuda`, or `mps` (Apple Silicon) [python/opendataloader-pdf/src/opendataloader_pdf/hybrid_server.py:34-37]().
*   `--enrich-formula`: Enable vision-based LaTeX formula extraction [python/opendataloader-pdf/src/opendataloader_pdf/hybrid_server.py:39-40]().
*   `--enrich-picture-description`: Enable SmolVLM for image alt-text [python/opendataloader-pdf/src/opendataloader_pdf/hybrid_server.py:42-43]().

Sources: [python/opendataloader-pdf/src/opendataloader_pdf/hybrid_server.py:8-58](), [docs/hybrid/docling-speed-optimization-plan.md:117-125]()

---

# Page: Configuration and CLI Reference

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

# Page: CLI Options and Config API

# CLI Options and Config API

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [java/opendataloader-pdf-cli/src/main/java/org/opendataloader/pdf/cli/CLIMain.java](java/opendataloader-pdf-cli/src/main/java/org/opendataloader/pdf/cli/CLIMain.java)
- [java/opendataloader-pdf-cli/src/test/java/org/opendataloader/pdf/cli/CLIMainTest.java](java/opendataloader-pdf-cli/src/test/java/org/opendataloader/pdf/cli/CLIMainTest.java)
- [java/opendataloader-pdf-core/src/main/java/org/opendataloader/pdf/api/cli/CLIOptions.java](java/opendataloader-pdf-core/src/main/java/org/opendataloader/pdf/api/cli/CLIOptions.java)
- [java/opendataloader-pdf-core/src/main/java/org/opendataloader/pdf/containers/StaticLayoutContainers.java](java/opendataloader-pdf-core/src/main/java/org/opendataloader/pdf/containers/StaticLayoutContainers.java)
- [java/opendataloader-pdf-core/src/main/java/org/opendataloader/pdf/exceptions/EncryptedTaggedPdfNotSupportedException.java](java/opendataloader-pdf-core/src/main/java/org/opendataloader/pdf/exceptions/EncryptedTaggedPdfNotSupportedException.java)
- [java/opendataloader-pdf-core/src/main/java/org/opendataloader/pdf/exceptions/InvalidPdfFileException.java](java/opendataloader-pdf-core/src/main/java/org/opendataloader/pdf/exceptions/InvalidPdfFileException.java)
- [java/opendataloader-pdf-core/src/main/java/org/opendataloader/pdf/utils/Base64ImageUtils.java](java/opendataloader-pdf-core/src/main/java/org/opendataloader/pdf/utils/Base64ImageUtils.java)
- [java/opendataloader-pdf-core/src/main/java/org/opendataloader/pdf/utils/ImagesUtils.java](java/opendataloader-pdf-core/src/main/java/org/opendataloader/pdf/utils/ImagesUtils.java)
- [java/opendataloader-pdf-core/src/test/java/org/opendataloader/pdf/EmbedImagesIntegrationTest.java](java/opendataloader-pdf-core/src/test/java/org/opendataloader/pdf/EmbedImagesIntegrationTest.java)
- [java/opendataloader-pdf-core/src/test/java/org/opendataloader/pdf/api/ConfigTest.java](java/opendataloader-pdf-core/src/test/java/org/opendataloader/pdf/api/ConfigTest.java)
- [java/opendataloader-pdf-core/src/test/java/org/opendataloader/pdf/processors/DocumentProcessorMagicNumberTest.java](java/opendataloader-pdf-core/src/test/java/org/opendataloader/pdf/processors/DocumentProcessorMagicNumberTest.java)
- [node/opendataloader-pdf/src/cli-options.generated.ts](node/opendataloader-pdf/src/cli-options.generated.ts)
- [node/opendataloader-pdf/src/convert-options.generated.ts](node/opendataloader-pdf/src/convert-options.generated.ts)
- [options.json](options.json)
- [python/opendataloader-pdf/src/opendataloader_pdf/cli_options_generated.py](python/opendataloader-pdf/src/opendataloader_pdf/cli_options_generated.py)
- [python/opendataloader-pdf/src/opendataloader_pdf/convert_generated.py](python/opendataloader-pdf/src/opendataloader_pdf/convert_generated.py)

</details>



This page provides a technical reference for the configuration system and Command Line Interface (CLI) of the `opendataloader-pdf` project. It details the relationship between CLI flags, the internal Java `Config` API, and the automated synchronization mechanism that ensures consistency across Java, Python, and Node.js environments.

## Single Source of Truth: options.json

The project utilizes a "Single Source of Truth" model for all configuration options. The `options.json` file in the project root defines every available parameter, including its name, type, default value, and description [options.json:1-204]().

### Cross-Language Generation Flow

The following diagram illustrates how `options.json` drives the generation of CLI parsers, API interfaces, and documentation across the entire monorepo.

**Configuration Data Flow**
```mermaid
graph TD
    subgraph "Source"
        SOJ["options.json"]
    end

    subgraph "Java Core"
        SOJ --> CLIO["CLIOptions.java"]
        CLIO --> CFG["Config.java"]
    end

    subgraph "Python Wrapper"
        SOJ --> PCO["cli_options_generated.py"]
        SOJ --> PCG["convert_generated.py"]
    end

    subgraph "Node.js Wrapper"
        SOJ --> NCO["cli-options.generated.ts"]
        SOJ --> NCV["convert-options.generated.ts"]
    end

    subgraph "Documentation"
        SOJ --> DOC["cli-options-reference.mdx"]
    end

    style SOJ stroke-width:4px
```
**Sources:** [options.json:1-204](), [java/opendataloader-pdf-core/src/main/java/org/opendataloader/pdf/api/cli/CLIOptions.java:64-140](), [python/opendataloader-pdf/src/opendataloader_pdf/cli_options_generated.py:1-11](), [node/opendataloader-pdf/src/cli-options.generated.ts:1-9]()

## CLI Options Reference

The CLI is implemented in Java using `apache-commons-cli` [java/opendataloader-pdf-core/src/main/java/org/opendataloader/pdf/api/cli/CLIOptions.java:18-20](). The options are mirrored in the Python `convert()` function and the Node.js `ConvertOptions` interface.

### General Options

| CLI Flag | Python Argument | Type | Default | Description |
| :--- | :--- | :--- | :--- | :--- |
| `-o`, `--output-dir` | `output_dir` | `string` | Input Dir | Directory for output files [java/opendataloader-pdf-core/src/main/java/org/opendataloader/pdf/api/cli/CLIOptions.java:67-69]() |
| `-p`, `--password` | `password` | `string` | `null` | Password for encrypted PDFs [java/opendataloader-pdf-core/src/main/java/org/opendataloader/pdf/api/cli/CLIOptions.java:72-74]() |
| `-f`, `--format` | `format` | `string` | `json` | Comma-separated formats (json, text, html, markdown, etc.) [java/opendataloader-pdf-core/src/main/java/org/opendataloader/pdf/api/cli/CLIOptions.java:77-82]() |
| `-q`, `--quiet` | `quiet` | `boolean` | `false` | Suppress console logging [java/opendataloader-pdf-core/src/main/java/org/opendataloader/pdf/api/cli/CLIOptions.java:85-87]() |
| `--pages` | `pages` | `string` | `all` | Page ranges (e.g., "1,3,5-7") [python/opendataloader-pdf/src/opendataloader_pdf/cli_options_generated.py:175-182]() |
| `--threads` | `threads` | `string` | `1` | Worker threads for per-page processing [node/opendataloader-pdf/src/convert-options.generated.ts:68-70]() |

### Processing & Layout Options

| CLI Flag | Python Argument | Type | Default | Description |
| :--- | :--- | :--- | :--- | :--- |
| `--use-struct-tree` | `use_struct_tree` | `boolean` | `false` | Use Tagged PDF structure for reading order [java/opendataloader-pdf-core/src/main/java/org/opendataloader/pdf/api/cli/CLIOptions.java:108-109]() |
| `--table-method` | `table_method` | `string` | `default` | Table detection: `default` or `cluster` [java/opendataloader-pdf-core/src/main/java/org/opendataloader/pdf/api/cli/CLIOptions.java:112-113]() |
| `--reading-order` | `reading_order` | `string` | `xycut` | Reading order: `off` or `xycut` [java/opendataloader-pdf-core/src/main/java/org/opendataloader/pdf/api/cli/CLIOptions.java:116-117]() |
| `--sanitize` | `sanitize` | `boolean` | `false` | Enable PII sanitization (emails, IPs, etc.) [java/opendataloader-pdf-core/src/main/java/org/opendataloader/pdf/api/cli/CLIOptions.java:95-97]() |
| `--image-output` | `image_output` | `string` | `external` | Mode: `off`, `embedded`, or `external` [python/opendataloader-pdf/src/opendataloader_pdf/cli_options_generated.py:148-155]() |

### Hybrid Mode Options

These options control the routing of complex pages to AI backends.

| CLI Flag | Python Argument | Type | Default | Description |
| :--- | :--- | :--- | :--- | :--- |
| `--hybrid` | `hybrid` | `string` | `off` | Backend type (e.g., `docling-fast`, `hancom-ai`) [python/opendataloader-pdf/src/opendataloader_pdf/cli_options_generated.py:202-208]() |
| `--hybrid-mode` | `hybrid_mode` | `string` | `auto` | Triage mode: `auto` (dynamic) or `full` (all to AI) [node/opendataloader-pdf/src/convert-options.generated.ts:52-53]() |
| `--hybrid-url` | `hybrid_url` | `string` | `null` | Override default AI server URL [node/opendataloader-pdf/src/convert-options.generated.ts:54-55]() |
| `--hybrid-fallback`| `hybrid_fallback`| `boolean` | `false` | Fallback to Java if AI backend fails [node/opendataloader-pdf/src/convert-options.generated.ts:58-59]() |

**Sources:** [java/opendataloader-pdf-core/src/main/java/org/opendataloader/pdf/api/cli/CLIOptions.java:64-140](), [options.json:1-204](), [python/opendataloader-pdf/src/opendataloader_pdf/cli_options_generated.py:11-208](), [node/opendataloader-pdf/src/convert-options.generated.ts:7-70]()

## Internal Config API

The `Config` class in the `opendataloader-pdf-core` module is the central object used to control the pipeline. It maps directly to the options defined in `CLIOptions` [java/opendataloader-pdf-core/src/main/java/org/opendataloader/pdf/api/cli/CLIOptions.java:34-43]().

### Configuration Persistence and Thread Safety
The system uses `StaticLayoutContainers` to manage state across processing threads. This includes managing `ThreadLocal` storage for settings like image formats and directory paths [java/opendataloader-pdf-core/src/main/java/org/opendataloader/pdf/containers/StaticLayoutContainers.java:35-45]().

- **Clear Containers:** The `clearContainers()` method resets all thread-local state to defaults [java/opendataloader-pdf-core/src/main/java/org/opendataloader/pdf/containers/StaticLayoutContainers.java:47-59]().
- **Image State:** Handles `embedImages` and `imageFormat` which are derived from CLI flags [java/opendataloader-pdf-core/src/main/java/org/opendataloader/pdf/containers/StaticLayoutContainers.java:137-152]().

**Entity Mapping: Config to Pipeline**
```mermaid
graph LR
    subgraph "Input Space"
        CLI["CLIOptions"]
        PY["python.convert()"]
        NODE["node.run()"]
    end

    subgraph "Logic Space"
        CFG["Config (Java Object)"]
        HCFG["HybridConfig"]
        SLC["StaticLayoutContainers"]
    end

    subgraph "Code Entity Space"
        DP["DocumentProcessor"]
        HDP["HybridDocumentProcessor"]
        IU["ImagesUtils"]
    end

    CLI -- "Populates" --> CFG
    PY -- "Wraps" --> CLI
    NODE -- "Wraps" --> CLI

    CFG -- "Directs" --> DP
    CFG -- "Configures" --> SLC
    SLC -- "Provides State" --> IU
    
    HDP -- "Uses" --> HCFG
```
**Sources:** [java/opendataloader-pdf-core/src/main/java/org/opendataloader/pdf/api/cli/CLIOptions.java:98-118](), [java/opendataloader-pdf-core/src/main/java/org/opendataloader/pdf/containers/StaticLayoutContainers.java:47-59](), [java/opendataloader-pdf-core/src/main/java/org/opendataloader/pdf/utils/ImagesUtils.java:52-59]()

## Implementation Details

### CLI Execution and Error Handling
The `CLIMain` class serves as the entry point for the Java CLI [java/opendataloader-pdf-cli/src/main/java/org/opendataloader/pdf/cli/CLIMain.java:33](). It handles argument parsing and logging configuration.

- **Exit Codes:** Returns `0` on success, `1` on processing failure, and `2` on usage errors [java/opendataloader-pdf-cli/src/main/java/org/opendataloader/pdf/cli/CLIMain.java:70-80]().
- **Validation:** Validates that input files exist and are valid PDFs before processing [java/opendataloader-pdf-cli/src/main/java/org/opendataloader/pdf/cli/CLIMain.java:141-159]().
- **Exception Mapping:** Specifically catches `InvalidPdfFileException` to provide user-friendly error messages [java/opendataloader-pdf-core/src/main/java/org/opendataloader/pdf/exceptions/InvalidPdfFileException.java:21-32]().

### Image Processing Logic
The `ImagesUtils` class consumes configuration from `StaticLayoutContainers` to determine how to handle extracted images [java/opendataloader-pdf-utils/src/main/java/org/opendataloader/pdf/utils/ImagesUtils.java:42]().

- **Embedded vs External:** If `isEmbedImages()` is true, images are cached in memory as Base64 rather than written to disk [java/opendataloader-pdf-core/src/main/java/org/opendataloader/pdf/utils/ImagesUtils.java:128-137]().
- **Directory Creation:** Directories are only created if not in embedded mode [java/opendataloader-pdf-core/src/main/java/org/opendataloader/pdf/utils/ImagesUtils.java:50-59]().

### Wrapper Integration
- **Python:** The `convert()` function in `convert_generated.py` programmatically builds the CLI argument list from function parameters [python/opendataloader-pdf/src/opendataloader_pdf/convert_generated.py:83-138]().
- **Node.js:** The `registerCliOptions` function uses the `commander` library to define flags based on the shared schema [node/opendataloader-pdf/src/cli-options.generated.ts:9-41]().

**Sources:** [java/opendataloader-pdf-cli/src/main/java/org/opendataloader/pdf/cli/CLIMain.java:57-118](), [java/opendataloader-pdf-core/src/main/java/org/opendataloader/pdf/utils/ImagesUtils.java:99-143](), [python/opendataloader-pdf/src/opendataloader_pdf/convert_generated.py:12-138](), [node/opendataloader-pdf/src/cli-options.generated.ts:9-41]()

---

# Page: Options Sync and Code Generation

# Options Sync and Code Generation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [node/opendataloader-pdf/src/cli-options.generated.ts](node/opendataloader-pdf/src/cli-options.generated.ts)
- [node/opendataloader-pdf/src/convert-options.generated.ts](node/opendataloader-pdf/src/convert-options.generated.ts)
- [options.json](options.json)
- [python/opendataloader-pdf/src/opendataloader_pdf/cli_options_generated.py](python/opendataloader-pdf/src/opendataloader_pdf/cli_options_generated.py)
- [python/opendataloader-pdf/src/opendataloader_pdf/convert_generated.py](python/opendataloader-pdf/src/opendataloader_pdf/convert_generated.py)
- [python/opendataloader-pdf/tests/test_cli_options.py](python/opendataloader-pdf/tests/test_cli_options.py)
- [schema.json](schema.json)
- [scripts/generate-options.mjs](scripts/generate-options.mjs)
- [scripts/generate-schema.mjs](scripts/generate-schema.mjs)
- [scripts/utils.mjs](scripts/utils.mjs)

</details>



The `opendataloader-pdf` project utilizes a "single source of truth" model for configuration options to maintain parity across Java, Python, and Node.js environments. This is managed through a central `options.json` file and an automated synchronization pipeline triggered by `npm run sync`.

## Architecture of the Sync Pipeline

The synchronization pipeline ensures that any new feature or configuration flag added to the Java core is immediately available and documented in the Python and Node.js wrappers. The data flow originates from the Java CLI definition and propagates through JSON intermediates to generate language-specific source code and documentation.

### Data Flow Diagram

The following diagram illustrates how configuration metadata moves from the Java source code to the various language wrappers and documentation files.

**Configuration Metadata Flow**
```mermaid
graph TD
    subgraph "Source of Truth"
        [options.json]
        [schema.json]
    end

    subgraph "Generation Scripts"
        [options.json] -- "Input" --> [generate-options.mjs]
        [schema.json] -- "Input" --> [generate-schema.mjs]
    end

    subgraph "Node.js Artifacts"
        [generate-options.mjs] -- "Generates" --> [cli-options.generated.ts]
        [generate-options.mjs] -- "Generates" --> [convert-options.generated.ts]
    end

    subgraph "Python Artifacts"
        [generate-options.mjs] -- "Generates" --> [cli_options_generated.py]
        [generate-options.mjs] -- "Generates" --> [convert_generated.py]
    end

    subgraph "Documentation"
        [generate-options.mjs] -- "Generates" --> [MDX_Reference_Files]
        [generate-schema.mjs] -- "Generates" --> [JSON_Schema_Docs]
    end
```
**Sources:** `scripts/generate-options.mjs:1-20`(), `options.json:1-205`(), `scripts/generate-schema.mjs:1-23`()

## Single Source of Truth: options.json

The `options.json` file contains a structured list of all CLI flags, their types, default values, and descriptions. Each entry in the `options` array defines the metadata required for both CLI parsing and programmatic API generation [options.json:2-225]().

| Field | Description |
| :--- | :--- |
| `name` | The kebab-case name used for CLI flags (e.g., `output-dir`) [options.json:4](). |
| `shortName` | The single-character alias (e.g., `o`) [options.json:5](). |
| `type` | The data type, typically `string` or `boolean` [options.json:6](). |
| `default` | The default value used across all languages [options.json:8](). |
| `description` | The help text displayed in CLI `--help` and documentation [options.json:9](). |

**Sources:** `options.json:1-225`(), `scripts/generate-options.mjs:92-100`()

## Implementation: generate-options.mjs

The `generate-options.mjs` script is the primary engine of the sync pipeline. It performs several key transformations to ensure idiomatic code generation for each target language.

### Key Functions
*   **`toCamelCase(str)`**: Converts kebab-case names from `options.json` to camelCase for Node.js interfaces [scripts/generate-options.mjs:37-39]().
*   **`toSnakeCase(str)`**: Converts kebab-case names to snake_case for Python function arguments and variables [scripts/generate-options.mjs:44-46]().
*   **`generateNodeConvertOptions()`**: Produces the `ConvertOptions` interface and the `buildArgs` utility which transforms a TypeScript object into a string array for the Java CLI [scripts/generate-options.mjs:112-220]().
*   **`generatePythonConvert()`**: Generates the `convert()` function in `convert_generated.py`, including full type hinting and docstrings [scripts/generate-options.mjs:223-350]().

### Mapping Entity Space to Code Space

This diagram bridges the conceptual "Option" with the specific generated code entities in each language.

**Option Entity Mapping**
```mermaid
classDiagram
    class OptionEntity {
        +String name "output-dir"
        +String shortName "o"
        +String type "string"
    }

    class Node_ConvertOptions {
        +String outputDir
    }

    class Node_CliOptions {
        +String outputDir
    }

    class Python_CLI_OPTIONS {
        +Dict "python_name": "output_dir"
    }

    class Python_ConvertFunction {
        +convert(output_dir: str)
    }

    OptionEntity --|> Node_ConvertOptions : Generated
    OptionEntity --|> Node_CliOptions : Generated
    OptionEntity --|> Python_CLI_OPTIONS : Generated
    OptionEntity --|> Python_ConvertFunction : Generated
```
**Sources:** `node/opendataloader-pdf/src/convert-options.generated.ts:7-70`(), `node/opendataloader-pdf/src/convert-options.generated.ts:75-107`(), `python/opendataloader-pdf/src/opendataloader_pdf/cli_options_generated.py:11-205`(), `python/opendataloader-pdf/src/opendataloader_pdf/convert_generated.py:12-45`()

## Generated Artifacts

### Node.js: cli-options.generated.ts and convert-options.generated.ts
The pipeline generates `registerCliOptions` which uses the `commander` library to register flags [node/opendataloader-pdf/src/cli-options.generated.ts:9-41](). It also creates the `ConvertOptions` interface, allowing TypeScript users to receive full IDE autocompletion for PDF processing settings [node/opendataloader-pdf/src/convert-options.generated.ts:7-70](). A helper function `buildConvertOptions` maps raw CLI strings to the typed interface [node/opendataloader-pdf/src/convert-options.generated.ts:112-176]().

### Python: cli_options_generated.py and convert_generated.py
For Python, the pipeline generates a `CLI_OPTIONS` metadata list [python/opendataloader-pdf/src/opendataloader_pdf/cli_options_generated.py:11-205](). This metadata includes `python_name` (snake_case) to match Python conventions [python/opendataloader-pdf/src/opendataloader_pdf/cli_options_generated.py:14](). The `convert()` function is fully generated with type hints like `Union[str, List[str]]` for list-capable options [python/opendataloader-pdf/src/opendataloader_pdf/convert_generated.py:12-45]().

### Documentation: Markdown Reference
The pipeline updates technical documentation by generating MDX content. It uses `escapeMarkdown` and `formatTable` utilities to create safe, aligned Markdown tables directly from the JSON source [scripts/utils.mjs:10-48]().

## Schema Generation: generate-schema.mjs

The `generate-schema.mjs` script transforms `schema.json` into readable MDX documentation [scripts/generate-schema.mjs:72-82](). It recursively processes JSON Schema definitions (`$defs`) to document the hierarchical structure of the output [scripts/generate-schema.mjs:103-113]().

### Schema Entity Mapping
**JSON Output Mapping**
```mermaid
classDiagram
    class Schema_Root {
        +String file_name
        +Integer number_of_pages
        +Array kids
    }

    class Schema_BaseElement {
        +String type
        +Integer id
        +Array bounding_box
    }

    class Schema_TextProperties {
        +String font
        +Number font_size
        +String content
    }

    Schema_Root *-- Schema_BaseElement : contains
    Schema_BaseElement <|-- Schema_Paragraph : extends
    Schema_BaseElement <|-- Schema_Heading : extends
    Schema_Paragraph *-- Schema_TextProperties : includes
```
**Sources:** `schema.json:7-40`(), `schema.json:51-75`(), `schema.json:76-101`(), `scripts/generate-schema.mjs:85-111`()

The generated documentation covers root nodes [scripts/generate-schema.mjs:94-100](), common content fields [scripts/generate-schema.mjs:103-113](), and specialized structures like tables [scripts/generate-schema.mjs:148-158]() and lists [scripts/generate-schema.mjs:188-198]().

---

# Page: Examples and Usage

# Examples and Usage

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CONTRIBUTING.md](CONTRIBUTING.md)
- [README.md](README.md)
- [examples/python/batch/README.md](examples/python/batch/README.md)
- [examples/python/batch/batch_processing.py](examples/python/batch/batch_processing.py)
- [examples/python/batch/requirements.txt](examples/python/batch/requirements.txt)
- [node/opendataloader-pdf/src/cli.ts](node/opendataloader-pdf/src/cli.ts)
- [node/opendataloader-pdf/src/index.ts](node/opendataloader-pdf/src/index.ts)
- [python/opendataloader-pdf/src/opendataloader_pdf/__init__.py](python/opendataloader-pdf/src/opendataloader_pdf/__init__.py)
- [python/opendataloader-pdf/src/opendataloader_pdf/wrapper.py](python/opendataloader-pdf/src/opendataloader_pdf/wrapper.py)

</details>



This page provides comprehensive examples and usage patterns for integrating `opendataloader-pdf` across different programming languages and build systems. It demonstrates practical implementation patterns for Python, Node.js, Java (Maven/Gradle), and direct CLI usage, including high-performance batch processing and AI-agent integrations.

For details on specific implementation areas, see the following child pages:
- [Java Examples](#7.1) — Document the Java example projects including Maven and Gradle (Groovy/Kotlin DSL) configurations and usage patterns.
- [RAG Integration and Batch Processing](#7.2) — Explain how to integrate OpenDataLoader PDF into RAG pipelines, covering batch processing patterns, LangChain integration, chunking strategies, and bounding-box-based citations.
- [MCP Server Integration](#7.3) — Document the `opendataloader-pdf-mcp` package that exposes PDF conversion as an MCP tool for AI agents like Claude Desktop and Cursor.

## Overview

The `opendataloader-pdf` system provides multiple integration paths through language-specific wrappers that all invoke the same underlying Java CLI. The examples demonstrate how to configure and execute PDF processing workflows across different development environments.

### Integration Architecture

The following diagram bridges the high-level language SDKs to the core Java execution entities.

**Language to Code Entity Mapping**

```mermaid
graph TD
    subgraph "Language SDKs (User Space)"
        PySDK["python: opendataloader_pdf.convert()"]
        NodeSDK["nodejs: @opendataloader/pdf convert()"]
        JavaSDK["java: OpenDataLoaderPDF.processFile()"]
    end
    
    subgraph "Core Execution (Code Entity Space)"
        ConfigClass["org.opendataloader.pdf.api.Config"]
        CoreAPI["org.opendataloader.pdf.api.OpenDataLoaderPDF"]
        CLIJar["opendataloader-pdf-cli.jar"]
    end
    
    subgraph "Example Implementations"
        BatchPy["examples/python/batch/batch_processing.py"]
        MCPServer["opendataloader-pdf-mcp"]
        LangChainEx["langchain_opendataloader_pdf.OpenDataLoaderPDFLoader"]
    end
    
    PySDK -- "spawns" --> CLIJar
    NodeSDK -- "spawns" --> CLIJar
    JavaSDK -- "calls" --> CoreAPI
    
    BatchPy --> PySDK
    MCPServer --> NodeSDK
    LangChainEx --> PySDK
    
    CLIJar -- "uses" --> ConfigClass
    CoreAPI -- "uses" --> ConfigClass
```

**Sources:** [README.md:42-61](), [python/opendataloader-pdf/src/opendataloader_pdf/wrapper.py:79-89](), [node/opendataloader-pdf/src/index.ts:152-164](), [examples/python/batch/batch_processing.py:26-33]()

## Language-Specific Quick Start

The library is available on major package registries. All wrappers require Java 11+ to be available on the system `PATH` [README.md:44-46]().

### Python
Install via pip: `pip install -U opendataloader-pdf` [README.md:49]().
The `convert()` function in `opendataloader_pdf.wrapper` is the primary entry point, supporting lists of files or directories [python/opendataloader-pdf/src/opendataloader_pdf/wrapper.py:79-89]().

### Node.js / TypeScript
Install via npm: `npm install @opendataloader/pdf` [README.md:22]().
The package exports an async `convert()` function in `node/opendataloader-pdf/src/index.ts` mirroring the Python API [node/opendataloader-pdf/src/index.ts:152-164]().

### Java
The core logic resides in `opendataloader-pdf-core`. Developers can integrate the `OpenDataLoaderPDF` class directly for high-performance processing without process-spawning overhead [README.md:23-24]().

**Sources:** [README.md:21-24](), [python/opendataloader-pdf/src/opendataloader_pdf/wrapper.py:79-89](), [node/opendataloader-pdf/src/index.ts:152-164]()

## Batch Processing and Performance

For large-scale document pipelines, batching multiple files into a single invocation is critical to avoid the overhead of repeated Java JVM startups [examples/python/batch/batch_processing.py:5-7]().

| Environment | Pattern | Performance Tip |
|:---|:---|:---|
| **Python** | `opendataloader_pdf.convert(input_path=[...])` | One JVM process handles all files in the list [examples/python/batch/batch_processing.py:28-33](). |
| **Node.js** | `await convert(['file1.pdf', 'dir/'], options)` | `executeJar` spawns one process for the entire array [node/opendataloader-pdf/src/index.ts:134-150](). |
| **CLI** | `opendataloader-pdf file1.pdf file2.pdf folder/` | Pass multiple positional arguments to the CLI [python/opendataloader-pdf/src/opendataloader_pdf/wrapper.py:97-99](). |

**Sources:** [examples/python/batch/batch_processing.py:26-33](), [node/opendataloader-pdf/src/index.ts:134-150](), [python/opendataloader-pdf/src/opendataloader_pdf/wrapper.py:92-104]()

## Hybrid Mode and AI Agents

OpenDataLoader PDF supports a hybrid mode for complex documents and an MCP server for AI agents.

**AI and Agent Integration Mapping**

```mermaid
graph LR
    subgraph "Agent Interfaces"
        MCP["opendataloader-pdf-mcp"]
        Claude["Claude Desktop / Cursor"]
    end

    subgraph "Processing Logic"
        Wrapper["Language Wrapper (Node/Py)"]
        JavaCore["Java Core (Local Path)"]
    end

    subgraph "AI Backends"
        HybridSrv["opendataloader-pdf-hybrid"]
        Docling["Docling / OCR"]
    end

    Claude --> MCP
    MCP --> Wrapper
    Wrapper --> JavaCore
    JavaCore -- "Triage: Complex" --> HybridSrv
    HybridSrv --> Docling
```

**Sources:** [README.md:30-33](), [python/opendataloader-pdf/src/opendataloader_pdf/wrapper.py:7-9](), [node/opendataloader-pdf/src/cli.ts:3-5]()

### Batch Example (Python)
```python
import opendataloader_pdf

# Efficiently process multiple files in one JVM instance
opendataloader_pdf.convert(
    input_path=["report1.pdf", "report2.pdf", "data_folder/"],
    output_dir="output/",
    format="markdown,json"
)
```
**Sources:** [examples/python/batch/batch_processing.py:28-33](), [README.md:52-61]()

## RAG and LangChain Integration

OpenDataLoader PDF is optimized for RAG pipelines, providing structured Markdown for chunking and JSON with bounding boxes for precise source citations [README.md:33]().

- **Markdown Output**: Preserves heading hierarchy and table structures for semantic chunking.
- **JSON Output**: Provides coordinates for every element, enabling "click-to-source" features in AI UIs.

For advanced RAG patterns, including the official LangChain integration, see [RAG Integration and Batch Processing](#7.2).

**Sources:** [README.md:33](), [README.md:71-73]()

---

# Page: Java Examples

# Java Examples

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [java/opendataloader-pdf-core/src/main/java/org/opendataloader/pdf/api/OpenDataLoaderPDF.java](java/opendataloader-pdf-core/src/main/java/org/opendataloader/pdf/api/OpenDataLoaderPDF.java)
- [node/opendataloader-pdf/src/cli.ts](node/opendataloader-pdf/src/cli.ts)
- [node/opendataloader-pdf/src/index.ts](node/opendataloader-pdf/src/index.ts)
- [python/opendataloader-pdf/src/opendataloader_pdf/__init__.py](python/opendataloader-pdf/src/opendataloader_pdf/__init__.py)
- [python/opendataloader-pdf/src/opendataloader_pdf/wrapper.py](python/opendataloader-pdf/src/opendataloader_pdf/wrapper.py)

</details>



This document covers the Java integration patterns and example configurations for the `opendataloader-pdf-core` library. It details how to embed the PDF processing engine into Java applications using Maven or Gradle, and explains the core API usage for batch processing and configuration.

## Integration Overview

The core Java library is designed to be embedded into JVM-based services or used as a standalone CLI tool. Integration requires Java 11+ [README.md:9-9]() and access to the VeraPDF development repository for specific PDF validation dependencies.

### Build System Configuration

The following table summarizes the required coordinates and repository settings for Java projects:

| Setting | Value | Purpose |
|---------|-------|---------|
| **GroupId** | `org.opendataloader` | Project group identifier [README.md:23-23]() |
| **ArtifactId** | `opendataloader-pdf-core` | Core engine library [README.md:23-23]() |
| **Version** | Latest available on Maven Central | Library version [README.md:23-23]() |
| **Vera Repository** | `https://artifactory.openpreservation.org/artifactory/vera-dev` | Dependency for PDF/A and accessibility validation [README.md:12-12]() |

### Code Entity Mapping: Build to Logic
The following diagram bridges the build configuration (Maven/Gradle) to the primary Java entities used for document processing.

```mermaid
graph TD
    subgraph BuildSystem["Build System (pom.xml / build.gradle)"]
        Dep["Dependency: opendataloader-pdf-core"]
        Repo["Repository: vera-dev"]
    end

    subgraph JavaEntitySpace["Code Entity Space (org.opendataloader.pdf.api)"]
        ConfigClass["Config"]
        Engine["OpenDataLoaderPDF"]
        Shutdown["OpenDataLoaderPDF.shutdown()"]
        Process["OpenDataLoaderPDF.processFile()"]
        DocProc["DocumentProcessor"]
    end

    Dep --> ConfigClass
    Dep --> Engine
    ConfigClass -- "Configures" --> Process
    Engine -- "Exposes" --> Process
    Engine -- "Exposes" --> Shutdown
    Process -- "Delegates to" --> DocProc
```
**Sources:** [java/opendataloader-pdf-core/src/main/java/org/opendataloader/pdf/api/OpenDataLoaderPDF.java:16-52]()

## Core API Usage Pattern

The primary interface for Java developers is the `OpenDataLoaderPDF` class and its static `processFile` method.

### Implementation Example

The standard implementation pattern involves initializing a `Config` object, setting desired output formats, and processing files within a `try-finally` block to ensure proper resource cleanup [java/opendataloader-pdf-core/src/main/java/org/opendataloader/pdf/api/OpenDataLoaderPDF.java:39-51]().

```java
import org.opendataloader.pdf.api.Config;
import org.opendataloader.pdf.api.OpenDataLoaderPDF;

public class Sample {
    public static void main(String[] args) throws Exception {
        // Config object specifies output formats and options
        Config config = new Config();
        config.setOutputFolder("path/to/output");
        
        // Example configuration for common formats
        // (Methods are mapped to options.json schema)
        
        try {
            // Process multiple files in one JVM invocation for performance
            String[] files = {"report.pdf", "contract.pdf"};
            for (String pdf : files) {
                OpenDataLoaderPDF.processFile(pdf, config);
            }
        } finally {
            // Releases internal thread pools and HTTP client resources
            OpenDataLoaderPDF.shutdown();
        }
    }
}
```
**Sources:** [java/opendataloader-pdf-core/src/main/java/org/opendataloader/pdf/api/OpenDataLoaderPDF.java:27-52]()

### Performance and Resource Management

*   **Batch Processing:** It is highly recommended to process all files within a single JVM session. Each call to `OpenDataLoaderPDF.processFile()` reuses the initialized runtime, which is significantly faster than spawning separate processes as the Python and Node.js wrappers do [README.md:55-56]().
*   **Lifecycle:** The `OpenDataLoaderPDF.shutdown()` method should be called exactly once at the application's exit. It releases resources such as HTTP client thread pools used for hybrid mode backends [java/opendataloader-pdf-core/src/main/java/org/opendataloader/pdf/api/OpenDataLoaderPDF.java:44-51]().

## CLI Usage for Java Environments

For environments where direct library integration is not feasible, the system provides a shaded JAR (`opendataloader-pdf-cli.jar`) that can be invoked via the command line.

### Execution Flow: Wrapper to CLI
The following diagram illustrates how the language wrappers (Node.js/Python) interact with the Java CLI, which in turn invokes the Core Engine.

```mermaid
sequenceDiagram
    participant Wrap as "Node.js / Python Wrapper"
    participant JVM as "Java Virtual Machine"
    participant CLI as "opendataloader-pdf-cli.jar"
    participant Core as "OpenDataLoaderPDF (Core)"

    Wrap->>JVM: spawn("java -jar opendataloader-pdf-cli.jar ...")
    JVM->>CLI: main(args)
    CLI->>Core: processFile(input, config)
    Core-->>CLI: Success/Failure
    CLI->>Core: shutdown()
    CLI-->>Wrap: Exit Code + Stdout/Stderr
```
**Sources:** [node/opendataloader-pdf/src/index.ts:39-51](), [python/opendataloader-pdf/src/opendataloader_pdf/wrapper.py:92-114](), [java/opendataloader-pdf-core/src/main/java/org/opendataloader/pdf/api/OpenDataLoaderPDF.java:39-51]()

### CLI Command Example
The CLI supports passing multiple files or entire directories in a single command to minimize JVM startup overhead [python/opendataloader-pdf/src/opendataloader_pdf/wrapper.py:97-99]().

```bash
java -jar opendataloader-pdf-cli.jar \
  file1.pdf file2.pdf folder/ \
  --output_dir output/ \
  --format markdown,json,html
```

## Wrapper Integration Patterns

The Java engine is often invoked via the provided language wrappers. These wrappers handle the complexity of managing the JVM process.

### Node.js Integration
The Node.js wrapper uses `child_process.spawn` to execute the JAR, providing a Promise-based API [node/opendataloader-pdf/src/index.ts:51-131]().

```typescript
import { convert } from '@opendataloader/pdf';

await convert('input.pdf', {
  outputDir: './output',
  format: ['markdown', 'json']
});
```
**Sources:** [node/opendataloader-pdf/src/index.ts:152-164]()

### Python Integration
The Python wrapper provides a similar `convert` function that handles argument parsing and subprocess execution [python/opendataloader-pdf/src/opendataloader_pdf/wrapper.py:79-89]().

```python
import opendataloader_pdf

opendataloader_pdf.convert(
    input_path="file.pdf",
    output_dir="output/",
    format=["markdown", "json"]
)
```
**Sources:** [python/opendataloader-pdf/src/opendataloader_pdf/wrapper.py:79-89]()

---

# Page: RAG Integration and Batch Processing

# RAG Integration and Batch Processing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CONTRIBUTING.md](CONTRIBUTING.md)
- [examples/python/batch/README.md](examples/python/batch/README.md)
- [examples/python/batch/batch_processing.py](examples/python/batch/batch_processing.py)
- [examples/python/batch/requirements.txt](examples/python/batch/requirements.txt)
- [examples/python/rag/README.md](examples/python/rag/README.md)
- [examples/python/rag/basic_chunking.py](examples/python/rag/basic_chunking.py)
- [examples/python/rag/langchain_example.py](examples/python/rag/langchain_example.py)

</details>



This page details how to integrate OpenDataLoader PDF into Retrieval-Augmented Generation (RAG) pipelines and high-throughput document processing workflows. It covers batching strategies to minimize JVM overhead, semantic chunking patterns, and the use of bounding-box metadata for precise AI citations.

## Overview of RAG Data Flow

In a RAG pipeline, OpenDataLoader PDF serves as the ingestion engine that transforms unstructured PDF data into structured, LLM-ready formats (Markdown or JSON). By preserving semantic hierarchy and spatial coordinates, it ensures that retrieved context remains coherent and verifiable.

### System Data Flow Diagram

The following diagram illustrates the transition from the "Code Entity Space" (API calls and classes) to the "Natural Language Space" (vector embeddings and LLM prompts).

**Title: RAG Integration Pipeline Architecture**
```mermaid
graph TD
    subgraph "Code Entity Space"
        A["Input PDFs"] --> B["opendataloader_pdf.convert()"]
        B --> C["Java Core (CLI/JAR)"]
        C --> D["XYCutPlusPlusSorter"]
        C --> E["TaggedDocumentProcessor"]
        D & E --> F["JSON/Markdown Output"]
    end

    subgraph "RAG Integration Space"
        F --> G["chunk_by_element() / chunk_by_section()"]
        G --> H["Metadata Enrichment (page, bbox, type)"]
        H --> I["Vector Store (Embeddings)"]
    end

    subgraph "Natural Language Space"
        I --> J["Retrieval (Similarity Search)"]
        J --> K["LLM Context Window"]
        K --> L["Grounded Response + Citations"]
    end

    style B stroke-width:2px
    style F stroke-width:2px
    style I stroke-width:2px
```
Sources: `[examples/python/rag/basic_chunking.py:41-108]()`, `[examples/python/rag/README.md:20-31]()`

---

## Batch Processing Patterns

Performance in OpenDataLoader PDF is heavily influenced by JVM startup time. To achieve high throughput, users should avoid calling the conversion function in a loop for individual files. Instead, use the built-in batching capabilities to process multiple documents within a single JVM session.

### Implementation Methods

| Method | Implementation | Performance Impact |
| :--- | :--- | :--- |
| **File List** | Pass a `list[str]` to `input_path` | **High**: One JVM startup for all files. |
| **Directory** | Pass a directory string to `input_path` | **High**: Recursive discovery and processing. |
| **Java API** | Use `OpenDataLoaderPDF.processFile()` in a loop | **Highest**: Zero process overhead, shared thread pool. |

### Python Batch Example
In Python, the `opendataloader_pdf.convert()` function accepts both lists and directories. Passing a list of paths ensures the `batch_convert` pattern is used, which is significantly faster than calling the CLI once per file.

```python
import opendataloader_pdf

# Method 1: List of files
opendataloader_pdf.convert(
    input_path=["report1.pdf", "report2.pdf"],
    output_dir="output/",
    format="json,markdown"
)

# Method 2: Directory (recursive)
opendataloader_pdf.convert(
    input_path="./docs/samples/",
    output_dir="output/",
    format="json,markdown"
)
```
Sources: `[examples/python/batch/batch_processing.py:26-46]()`, `[examples/python/batch/README.md:12-17]()`

---

## Chunking Strategies for RAG

Effective retrieval requires splitting documents into "chunks" that are small enough for embedding models but large enough to retain context. OpenDataLoader's JSON output provides the semantic metadata needed for advanced chunking.

### 1. Chunking by Semantic Element
The `chunk_by_element` strategy creates one chunk per paragraph, heading, or list. It provides the highest precision for citations and fine-grained retrieval.

```python
# Extracting elements from JSON 'kids' array
def chunk_by_element(doc: dict) -> list[dict]:
    chunks = []
    for element in doc.get("kids", []):
        if element.get("type") in ("paragraph", "heading", "list"):
            chunks.append({
                "text": element.get("content", ""),
                "metadata": {
                    "type": element["type"],
                    "page": element.get("page number"),
                    "bbox": element.get("bounding box"),
                    "source": doc.get("file name")
                }
            })
    return chunks
```
Sources: `[examples/python/rag/basic_chunking.py:41-60]()`

### 2. Chunking by Section (Heading-Aware)
The `chunk_by_section` strategy groups all paragraphs and lists under their preceding heading. This preserves the local context of a section and is best for topic-based search.

```python
# Logic: Append content to buffer until a new 'heading' type is encountered
if element_type == "heading":
    # Save previous section...
    current_heading = element.get("content", "")
    current_content = [current_heading]
```
Sources: `[examples/python/rag/basic_chunking.py:63-108]()`

### 3. Merged Chunks (Minimum Size)
The `chunk_with_min_size` strategy combines small adjacent paragraphs to avoid overly fragmented chunks, ensuring every chunk has a minimum character count (e.g., 200 chars).
Sources: `[examples/python/rag/basic_chunking.py:111-152]()`

---

## Bounding-Box Citations

One of the primary advantages of OpenDataLoader for RAG is the inclusion of `bounding box` coordinates for every extracted element. This allows the UI to highlight exactly where the AI found its answer.

### Coordinate System
Coordinates are provided in the format `[left, bottom, right, top]`. The `format_citation` function demonstrates how to extract this for user-facing strings.

**Title: Citation Metadata Extraction Flow**
```mermaid
graph LR
    subgraph "Extraction (Java)"
        P["PDF Page"] --> B["BBox Calculation"]
        B --> J["JSON Element (IObject)"]
    end

    subgraph "Metadata Mapping (Python)"
        J --> CID["element.get('page number')"]
        J --> CB["element.get('bounding box')"]
        J --> CS["doc.get('file name')"]
    end

    subgraph "UI Visualization"
        CID & CB & CS --> H["format_citation() Output"]
    end
```
Sources: `[examples/python/rag/basic_chunking.py:155-167]()`, `[examples/python/rag/README.md:83-95]()`

---

## LangChain Integration

The `OpenDataLoaderPDFLoader` (available in the `langchain-opendataloader-pdf` package) simplifies the integration by automatically mapping PDF elements to LangChain `Document` objects.

```python
from langchain_opendataloader_pdf import OpenDataLoaderPDFLoader

# Create loader
loader = OpenDataLoaderPDFLoader(
    file_path=["document.pdf"],
    format="text",
    quiet=True
)

# Load documents (returns LangChain Document objects)
documents = loader.load()
```
These `Document` objects are compatible with standard LangChain components like `RecursiveCharacterTextSplitter` and various Vector Stores (Chroma, FAISS).
Sources: `[examples/python/rag/langchain_example.py:33-57]()`, `[examples/python/rag/README.md:38-51]()`

## AI Safety in RAG
When ingesting documents from untrusted sources into a RAG pipeline, OpenDataLoader's content filters prevent **Indirect Prompt Injection**. By detecting hidden text or off-page content that might contain malicious instructions intended to manipulate the LLM's retrieval behavior, the system ensures the integrity of the grounded response.
Sources: `[examples/python/rag/README.md:20-22]()`, `[CONTRIBUTING.md:105-105]()`

---

# Page: MCP Server Integration

# MCP Server Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [node/opendataloader-pdf/src/cli.ts](node/opendataloader-pdf/src/cli.ts)
- [node/opendataloader-pdf/src/index.ts](node/opendataloader-pdf/src/index.ts)
- [python/opendataloader-pdf-mcp/README.md](python/opendataloader-pdf-mcp/README.md)
- [python/opendataloader-pdf-mcp/src/opendataloader_pdf_mcp/__init__.py](python/opendataloader-pdf-mcp/src/opendataloader_pdf_mcp/__init__.py)
- [python/opendataloader-pdf-mcp/src/opendataloader_pdf_mcp/server.py](python/opendataloader-pdf-mcp/src/opendataloader_pdf_mcp/server.py)
- [python/opendataloader-pdf-mcp/tests/conftest.py](python/opendataloader-pdf-mcp/tests/conftest.py)
- [python/opendataloader-pdf-mcp/tests/test_convert_pdf.py](python/opendataloader-pdf-mcp/tests/test_convert_pdf.py)
- [python/opendataloader-pdf/src/opendataloader_pdf/__init__.py](python/opendataloader-pdf/src/opendataloader_pdf/__init__.py)
- [python/opendataloader-pdf/src/opendataloader_pdf/wrapper.py](python/opendataloader-pdf/src/opendataloader_pdf/wrapper.py)

</details>



The `opendataloader-pdf-mcp` package implements a Model Context Protocol (MCP) server that exposes OpenDataLoader PDF's conversion capabilities as tools for AI agents. This allows LLMs in environments like Claude Desktop, Cursor, and Windsurf to directly "read" and parse PDF documents into structured formats (Markdown, JSON, HTML) using the deterministic extraction engine and hybrid AI modes of the core library [python/opendataloader-pdf-mcp/src/opendataloader_pdf_mcp/server.py:11-12]().

## System Architecture and Data Flow

The MCP server is built using the `FastMCP` framework [python/opendataloader-pdf-mcp/src/opendataloader_pdf_mcp/server.py:7-11](). It acts as a bridge between the MCP protocol and the `opendataloader_pdf` Python wrapper.

### MCP to Python Bridge
The diagram below illustrates how a natural language request from an AI Agent is translated into code execution through the `convert_pdf` tool.

**MCP Tool Execution Flow**
```mermaid
graph TD
    subgraph "Natural Language Space"
        User["User Request: 'Read this PDF'"]
        Agent["AI Agent (Claude/Cursor)"]
    end

    subgraph "MCP Server Layer (opendataloader-pdf-mcp)"
        FastMCP["FastMCP Instance"]
        Tool["convert_pdf tool"]
    end

    subgraph "Core Execution Layer (opendataloader-pdf)"
        Wrapper["opendataloader_pdf.convert()"]
        JAR["opendataloader-pdf-cli.jar"]
    end

    User --> Agent
    Agent -- "Call Tool" --> FastMCP
    FastMCP -- "Invoke" --> Tool
    Tool -- "Call" --> Wrapper
    Wrapper -- "Spawn Process" --> JAR
    JAR -- "Result String" --> Tool
    Tool -- "Return Text" --> Agent
```
Sources: [python/opendataloader-pdf-mcp/src/opendataloader_pdf_mcp/server.py:11-152](), [python/opendataloader-pdf/src/opendataloader_pdf/wrapper.py:79-89]()

## Installation and Configuration

The server requires Java 11+ and Python 3.10+ [python/opendataloader-pdf-mcp/README.md:9-10]().

### 1. Installation
```bash
pip install opendataloader-pdf-mcp
```
Sources: [python/opendataloader-pdf-mcp/README.md:15]()

### 2. Client Configuration
The server is typically launched via `uvx` to ensure a clean execution environment.

| Client | Configuration File | Command Configuration |
| :--- | :--- | :--- |
| **Claude Desktop** | `claude_desktop_config.json` | `"command": "uvx", "args": ["opendataloader-pdf-mcp"]` |
| **Claude Code** | CLI Command | `claude mcp add opendataloader-pdf -- uvx opendataloader-pdf-mcp` |
| **Cursor** | `.cursor/mcp.json` | `"command": "uvx", "args": ["opendataloader-pdf-mcp"]` |
| **Windsurf** | `mcp_config.json` | `"command": "uvx", "args": ["opendataloader-pdf-mcp"]` |

Sources: [python/opendataloader-pdf-mcp/README.md:20-88]()

## The `convert_pdf` Tool

The primary tool exposed by the server is `convert_pdf` [python/opendataloader-pdf-mcp/src/opendataloader_pdf_mcp/server.py:15](). It performs the following internal operations:
1. Validates the existence of the input file [python/opendataloader-pdf-mcp/src/opendataloader_pdf_mcp/server.py:75-77]().
2. Creates a `tempfile.TemporaryDirectory` to hold conversion artifacts [python/opendataloader-pdf-mcp/src/opendataloader_pdf_mcp/server.py:95]().
3. Maps the requested `format` to a file extension (e.g., `markdown` -> `.md`) [python/opendataloader-pdf-mcp/src/opendataloader_pdf_mcp/server.py:80-93]().
4. Invokes `opendataloader_pdf.convert()` with provided parameters [python/opendataloader-pdf-mcp/src/opendataloader_pdf_mcp/server.py:152]().
5. Reads the resulting file and returns the content as a string [python/opendataloader-pdf-mcp/src/opendataloader_pdf_mcp/server.py:171]().

### Tool Parameters

The tool exposes nearly all configuration options available in the Java core through the Python wrapper [python/opendataloader-pdf-mcp/src/opendataloader_pdf_mcp/server.py:16-40]().

| Parameter | Type | Description |
| :--- | :--- | :--- |
| `input_path` | `str` | **Required.** Local path to the PDF file. |
| `format` | `str` | `json`, `text`, `html`, `markdown` (default), `markdown-with-html`, `markdown-with-images`. |
| `pages` | `str` | Specific pages to extract (e.g., "1,3,5-7"). |
| `hybrid` | `str` | Backend for complex pages: `off`, `docling-fast`. |
| `sanitize` | `bool` | PII filtering (emails, phone numbers, etc.). |
| `use_struct_tree` | `bool` | Use PDF Tagged structure for extraction. |
| `image_output` | `str` | `off`, `embedded` (Base64), `external`. |

Sources: [python/opendataloader-pdf-mcp/src/opendataloader_pdf_mcp/server.py:41-74](), [python/opendataloader-pdf-mcp/README.md:100-110]()

## Implementation Details

### Internal File Handling
Because MCP tools return text content to the LLM, the server must handle temporary file generation and cleanup. If `format` is set to `markdown-with-images` and no `image_output` is specified, the server automatically forces `image_output="embedded"` [python/opendataloader-pdf-mcp/src/opendataloader_pdf_mcp/server.py:129-130](). This ensures that images are included as Base64 strings in the returned text, as external image files would be deleted when the temporary directory is cleaned up [python/opendataloader-pdf-mcp/src/opendataloader_pdf_mcp/server.py:95-171]().

### Error Handling
The server implements specific checks for:
- **File Access**: Raises `FileNotFoundError` if the path is invalid or is a directory [python/opendataloader-pdf-mcp/src/opendataloader_pdf_mcp/server.py:76-77]().
- **Format Validation**: Ensures the requested format is supported by the extension mapper [python/opendataloader-pdf-mcp/src/opendataloader_pdf_mcp/server.py:88-92]().
- **Output Verification**: If the conversion process completes but the expected file is missing, it attempts to find any file with the matching extension before raising a `RuntimeError` [python/opendataloader-pdf-mcp/src/opendataloader_pdf_mcp/server.py:158-169]().

### Class and Function Mapping
The following diagram maps the MCP server concepts to the underlying code entities.

**Code Entity Mapping**
```mermaid
classDiagram
    class MCP_Server {
        <<File: server.py>>
        +mcp: FastMCP
        +convert_pdf(input_path, format, ...) : str
        +main()
    }
    class Python_Wrapper {
        <<File: wrapper.py>>
        +convert(input_path, output_dir, format, ...)
    }
    class Java_CLI {
        <<File: opendataloader-pdf-cli.jar>>
        +main(args[])
    }

    MCP_Server ..> Python_Wrapper : calls opendataloader_pdf.convert()
    Python_Wrapper ..> Java_CLI : spawns via subprocess
```
Sources: [python/opendataloader-pdf-mcp/src/opendataloader_pdf_mcp/server.py:11-152](), [python/opendataloader-pdf/src/opendataloader_pdf/wrapper.py:79-89](), [python/opendataloader-pdf/src/opendataloader_pdf/runner.py:9]()

---

# Page: Development and Deployment

# Development and Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/release.yml](.github/workflows/release.yml)
- [java/opendataloader-pdf-cli/pom.xml](java/opendataloader-pdf-cli/pom.xml)
- [java/opendataloader-pdf-core/pom.xml](java/opendataloader-pdf-core/pom.xml)
- [java/opendataloader-pdf-core/src/test/java/org/opendataloader/pdf/api/cli/CLIOptionsContentSafetyTest.java](java/opendataloader-pdf-core/src/test/java/org/opendataloader/pdf/api/cli/CLIOptionsContentSafetyTest.java)
- [python/opendataloader-pdf/.gitignore](python/opendataloader-pdf/.gitignore)
- [python/opendataloader-pdf/hatch_build.py](python/opendataloader-pdf/hatch_build.py)
- [scripts/build-all.sh](scripts/build-all.sh)
- [scripts/build-python.sh](scripts/build-python.sh)
- [scripts/test-python.sh](scripts/test-python.sh)
- [scripts/verify-python-sdist.sh](scripts/verify-python-sdist.sh)

</details>



This document covers the development workflow, build coordination, benchmarking, and deployment strategies for the `opendataloader-pdf` monorepo. It explains how the multi-language codebase is built, tested, and released across different package registries.

## Development Workflow Overview

The `opendataloader-pdf` project uses a monorepo structure with coordinated builds across Java, Python, and Node.js ecosystems. The development workflow centers around a single-source-of-truth for configuration and automated multi-language releases.

### Development Synchronization Flow
```mermaid
graph TD
    subgraph "Java Core Space"
    J_SRC["Java Source (Config.java)"] --> J_CLI["CLIOptions.java"]
    J_CLI --> OPT_JSON["options.json (Generated)"]
    end

    subgraph "Automation Scripts"
    OPT_JSON --> SYNC_SCR["generate-options.mjs"]
    SYNC_SCR --> PY_GEN["cli_options_generated.py"]
    SYNC_SCR --> TS_GEN["options.ts"]
    end

    subgraph "Local Verification"
    PY_GEN --> PY_TEST["scripts/test-python.sh"]
    TS_GEN --> NODE_TEST["scripts/build-node.sh"]
    J_CLI --> J_TEST["scripts/build-java.sh"]
    end

    PY_TEST & NODE_TEST & J_TEST --> BENCH["scripts/bench.sh"]
```

The workflow ensures that all language packages maintain synchronization while respecting each ecosystem's conventions. A critical requirement is running the synchronization pipeline after any Java CLI option changes to prevent breaking the wrappers.

Sources: [scripts/build-all.sh:1-82](), [java/opendataloader-pdf-core/src/test/java/org/opendataloader/pdf/api/cli/CLIOptionsContentSafetyTest.java:30-37]()

## Monorepo Structure and Version Management

The project maintains a unified version across all language packages through coordinated scripts.

| Component | Location | Build Tool | Role |
|-----------|----------|------------|------|
| Java Core | `java/opendataloader-pdf-core/` | Maven | Core processing logic and `Config` entity [[java/opendataloader-pdf-core/pom.xml:31-35]()] |
| Java CLI | `java/opendataloader-pdf-cli/` | Maven (Shade) | Standalone executable for wrappers [[java/opendataloader-pdf-cli/pom.xml:66-72]()] |
| Python Wrapper | `python/opendataloader-pdf/` | `uv` / `hatch` | Pythonic interface to Java CLI [[python/opendataloader-pdf/hatch_build.py:10-15]()] |
| Node.js Wrapper | `node/opendataloader-pdf/` | `pnpm` / `tsup` | TypeScript interface to Java CLI |

The version is managed during the release workflow, where a Git tag (e.g., `v1.11.0`) initializes the `VERSION` environment variable used by `build-all.sh` to update `pom.xml`, `pyproject.toml`, and `package.json` [.github/workflows/release.yml:25-31](), [scripts/build-all.sh:43-69]().

For details, see [Build System and Scripts](#8.1).

Sources: [scripts/build-all.sh:13-72](), [.github/workflows/release.yml:12-31](), [java/opendataloader-pdf-core/pom.xml:24-32]()

## CI/CD Pipeline

The release process is automated via GitHub Actions, triggered by pushing a version tag.

### CI/CD Release Pipeline
```mermaid
graph TD
    TAG["Git Tag (v*)"] --> SETUP["Setup Environment"]
    
    subgraph "Environment Matrix"
    SETUP --> J21["Java 21 (Temurin)"]
    SETUP --> P312["Python 3.12 (uv)"]
    SETUP --> N20["Node 20 (pnpm)"]
    end

    J21 & P312 & N20 --> BUILD_ALL["scripts/build-all.sh"]
    
    subgraph "Deployment Registries"
    BUILD_ALL --> MAVEN["Maven Central (Java)"]
    BUILD_ALL --> PYPI["PyPI (Python)"]
    BUILD_ALL --> NPM["npm Registry (Node)"]
    BUILD_ALL --> GITHUB["GitHub Release (CLI ZIP)"]
    end

    GITHUB --> DOCS["Sync Reference Docs to opendataloader.org"]
```

The pipeline performs a full build and test of all packages before deployment [.github/workflows/release.yml:67-68](). It also packages the Java CLI as a standalone ZIP containing the shaded JAR, README, and license files for GitHub Releases [.github/workflows/release.yml:99-111]().

For details, see [CI/CD Pipeline](#8.2).

Sources: [.github/workflows/release.yml:33-124](), [scripts/build-python.sh:26-34]()

## Benchmarking and Quality Gates

To ensure document extraction quality does not regress, the project employs a benchmarking suite.

*   **Verification Scripts**: The `verify-python-sdist.sh` script ensures that the Python source distribution correctly includes the Java JAR and legal files, which are normally gitignored [scripts/verify-python-sdist.sh:34-39]().
*   **Quality Gates**: CI workflows run benchmarking tools to compare results against defined thresholds. If metrics like TEDS (Table extraction) or NID (Layout) drop, the build fails.
*   **Hatch Build Hooks**: The Python build process uses `CustomBuildHook` to dynamically pull the latest `opendataloader-pdf-cli.jar` from the Java target directory into the Python package [python/opendataloader-pdf/hatch_build.py:39-57]().

For details, see [Benchmarking and Quality Gates](#8.3).

Sources: [scripts/verify-python-sdist.sh:1-68](), [python/opendataloader-pdf/hatch_build.py:10-70]()

## Deployment Strategy and Registries

The project targets three primary registries to provide native experiences for different developers:

1.  **Maven Central**: The `opendataloader-pdf-core` and `opendataloader-pdf-cli` artifacts are deployed using the `release` profile [.github/workflows/release.yml:73-76]().
2.  **PyPI**: The Python wrapper is published using `uv build` and the standard PyPI publish action [.github/workflows/release.yml:83-87](), [scripts/build-python.sh:27]().
3.  **npm**: The Node.js/TypeScript wrapper is published via `pnpm publish` [.github/workflows/release.yml:89-94]().

### Build Prerequisites
The `build-all.sh` script enforces that the local environment has `java`, `mvn`, `uv`, `node`, and `pnpm` installed before attempting a full build [scripts/build-all.sh:22-26]().

Sources: [.github/workflows/release.yml:73-95](), [scripts/build-all.sh:20-28](), [scripts/build-python.sh:13-14]()

---

# Page: Build System and Scripts

# Build System and Scripts

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.editorconfig](.editorconfig)
- [.gitattributes](.gitattributes)
- [CHANGELOG.md](CHANGELOG.md)
- [build-scripts/fetch_shaded_jar.py](build-scripts/fetch_shaded_jar.py)
- [build-scripts/set_version.py](build-scripts/set_version.py)
- [examples/python/rag/requirements.txt](examples/python/rag/requirements.txt)
- [python/opendataloader-pdf-mcp/uv.lock](python/opendataloader-pdf-mcp/uv.lock)
- [python/opendataloader-pdf/hatch_build.py](python/opendataloader-pdf/hatch_build.py)
- [python/opendataloader-pdf/pyproject.toml](python/opendataloader-pdf/pyproject.toml)
- [python/opendataloader-pdf/uv.lock](python/opendataloader-pdf/uv.lock)
- [scripts/build-all.sh](scripts/build-all.sh)
- [scripts/build-java.sh](scripts/build-java.sh)
- [scripts/build-node.sh](scripts/build-node.sh)
- [scripts/build-python.sh](scripts/build-python.sh)
- [scripts/test-python.sh](scripts/test-python.sh)
- [scripts/verify-python-sdist.sh](scripts/verify-python-sdist.sh)

</details>



This page documents the build system, orchestration scripts, and monorepo configuration used to manage the opendataloader-pdf project. The system coordinates builds across Java, Python, and Node.js, ensuring version parity and artifact distribution (such as the Java CLI JAR) across language wrappers.

## Monorepo Structure and Configuration

The project is organized as a monorepo containing multiple language implementations and shared build utilities.

### Git Configuration and Environment Standards
The repository enforces strict standards for line endings and file handling:
*   **Line Endings**: All text files are normalized to LF line endings via `* text eol=lf` in [.gitattributes:1-2]().
*   **Binary Safety**: Common binary formats (e.g., `.jar`, `.pdf`, `.png`, `.class`) are explicitly marked to prevent corruption during git operations [.gitattributes:5-16]().
*   **Code Formatting**: Standardized via `.editorconfig` (e.g., 4-space indentation, UTF-8 encoding).

### Build Artifact Exclusions
The root-level `.gitignore` and package-specific ignore files prevent build pollution. For instance, the Python package excludes `dist`, `build`, and `__pycache__` directories [python/opendataloader-pdf/pyproject.toml:75]().

## Orchestration Scripts

The project provides a set of Bash scripts in the `scripts/` directory to automate the build process across all modules.

### build-all.sh: The Master Build Script
The `build-all.sh` script is the primary entry point for full-system builds. It accepts an optional version argument (defaulting to `0.0.0`) [scripts/build-all.sh:13]().

**Workflow Logic:**
1.  **Prerequisites Check**: Verifies the presence of `java`, `mvn`, `uv`, `node`, and `pnpm` [scripts/build-all.sh:22-26]().
2.  **Java Build**: Updates Maven versions using `mvn versions:set` and invokes `build-java.sh` [scripts/build-all.sh:42-44]().
3.  **Python Build**: Synchronizes the `pyproject.toml` version using `sed` and invokes `build-python.sh` [scripts/build-all.sh:55-57]().
4.  **Node.js Build**: Updates the `package.json` version via `pnpm version` and invokes `build-node.sh` [scripts/build-all.sh:68-70]().

### Language-Specific Build Scripts
*   **build-java.sh**: Executes a headless Maven build using `mvn -B clean package -P release` [scripts/build-java.sh:18]().
*   **build-python.sh**: Uses `uv` to clean the `dist/` directory, copy the root `README.md`, build the package, and run tests including the `hybrid` extras [scripts/build-python.sh:13-34](). It also triggers `verify-python-sdist.sh` to ensure gitignored artifacts were correctly bundled [scripts/build-python.sh:30]().
*   **test-python.sh**: A local development variant that focuses on `uv sync` and `pytest` execution [scripts/test-python.sh:16-18]().

Sources: [scripts/build-all.sh:1-82](), [scripts/build-java.sh:1-18](), [scripts/build-python.sh:1-37](), [scripts/test-python.sh:1-19]()

## Cross-Language Artifact Distribution

The Python and Node.js wrappers depend on the `opendataloader-pdf-cli` JAR. The build system automates the movement of this JAR from the Java `target/` directory to the respective package source trees.

### Python: hatch_build.py
The Python package uses a custom Hatch build hook [python/opendataloader-pdf/pyproject.toml:57]() defined in `CustomBuildHook` [python/opendataloader-pdf/hatch_build.py:10]() to prepare the package environment.

**Implementation Details:**
*   **Artifact Mapping**: The `pyproject.toml` force-includes gitignored artifacts like the JAR, LICENSE, and THIRD_PARTY files [python/opendataloader-pdf/pyproject.toml:38-44]().
*   **JAR Discovery**: Searches for `opendataloader-pdf-cli-*.jar` in the Java target directory [python/opendataloader-pdf/hatch_build.py:39-41]().
*   **Asset Sync**: Copies the JAR to `src/opendataloader_pdf/jar/opendataloader-pdf-cli.jar` [python/opendataloader-pdf/hatch_build.py:15, 57](). It also synchronizes `LICENSE`, `NOTICE`, and the `THIRD_PARTY` directory [python/opendataloader-pdf/hatch_build.py:63-69]().
*   **Sdist Support**: If building from an existing source distribution (sdist), the hook detects existing files and skips the copy phase to avoid requiring Maven in Python-only environments [python/opendataloader-pdf/hatch_build.py:27-35]().

### Shaded JAR Discovery Logic
The utility `build-scripts/fetch_shaded_jar.py` provides logic to find the latest shaded JAR by parsing semantic versions in filenames using the `packaging` library [build-scripts/fetch_shaded_jar.py:17-48]().

**Artifact Flow Diagram**
The following diagram illustrates how the Java CLI artifact is propagated through the build system to the Python package.

```mermaid
graph TD
    subgraph "Java Build (Maven)"
        [java/opendataloader-pdf-cli/pom.xml] --> ShadePlugin["maven-shade-plugin"]
        ShadePlugin --> JAR["opendataloader-pdf-cli-*.jar"]
    end

    subgraph "Python Build (Hatchling)"
        HatchHook["CustomBuildHook (hatch_build.py)"]
        JAR -- "glob & shutil.copy" --> HatchHook
        HatchHook --> PyDest["src/opendataloader_pdf/jar/"]
        PyProject["python/opendataloader-pdf/pyproject.toml"] -- "force-include" --> PyDest
    end

    subgraph "Verification"
        VerifyScript["verify-python-sdist.sh"]
        PyDest --> VerifyScript
    end
```

Sources: [python/opendataloader-pdf/hatch_build.py:1-70](), [python/opendataloader-pdf/pyproject.toml:32-57](), [scripts/verify-python-sdist.sh:1-68](), [build-scripts/fetch_shaded_jar.py:1-81]()

## Package Configuration and Dependencies

### Python Package (opendataloader-pdf)
The Python package is configured via `pyproject.toml` using `hatchling` as the build backend [python/opendataloader-pdf/pyproject.toml:32-34]().
*   **Optional Dependencies**: The `hybrid` extra includes `docling`, `fastapi`, and `uvicorn` for the hybrid processing server [python/opendataloader-pdf/pyproject.toml:18-23]().
*   **Scripts**: Defines two entry points: `opendataloader-pdf` for the standard wrapper and `opendataloader-pdf-hybrid` for the FastAPI server [python/opendataloader-pdf/pyproject.toml:25-27]().
*   **Locking**: Uses `uv.lock` to ensure reproducible environments across Python versions 3.10 to 3.14 [python/opendataloader-pdf/uv.lock:1-15]().

### Dependency Management
The system manages complex dependencies like `accelerate`, `beautifulsoup4`, and `cffi` through `uv` [python/opendataloader-pdf/uv.lock:17-103](). For the MCP (Model Context Protocol) integration, a separate `uv.lock` manages dependencies for `opendataloader-pdf-mcp` [python/opendataloader-pdf-mcp/uv.lock:1-74]().

**Dependency Relationship Diagram**
This diagram maps the high-level build components to their corresponding configuration files and package entities.

```mermaid
graph LR
    subgraph "Python Package Entity"
        PyPkg["opendataloader-pdf"]
        HybridServer["opendataloader-pdf-hybrid"]
    end

    subgraph "Build Configuration"
        PyProjectFile["python/opendataloader-pdf/pyproject.toml"]
        UVLock["python/opendataloader-pdf/uv.lock"]
        HatchBuild["python/opendataloader-pdf/hatch_build.py"]
    end

    PyProjectFile -- "defines" --> PyPkg
    PyProjectFile -- "defines" --> HybridServer
    UVLock -- "pins" --> PyPkg
    HatchBuild -- "initializes" --> PyPkg
    
    subgraph "Script Entities"
        WrapperMain["opendataloader_pdf.wrapper:main"]
        HybridMain["opendataloader_pdf.hybrid_server:main"]
    end

    PyPkg -- "runs" --> WrapperMain
    HybridServer -- "runs" --> HybridMain
```

Sources: [python/opendataloader-pdf/pyproject.toml:1-80](), [python/opendataloader-pdf/uv.lock:1-103](), [python/opendataloader-pdf-mcp/uv.lock:1-74]()

---

# Page: CI/CD Pipeline

# CI/CD Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/CODEOWNERS](.github/CODEOWNERS)
- [.github/workflows/release.yml](.github/workflows/release.yml)
- [java/opendataloader-pdf-cli/pom.xml](java/opendataloader-pdf-cli/pom.xml)
- [java/opendataloader-pdf-core/pom.xml](java/opendataloader-pdf-core/pom.xml)
- [java/opendataloader-pdf-core/src/test/java/org/opendataloader/pdf/api/cli/CLIOptionsContentSafetyTest.java](java/opendataloader-pdf-core/src/test/java/org/opendataloader/pdf/api/cli/CLIOptionsContentSafetyTest.java)
- [python/opendataloader-pdf/.gitignore](python/opendataloader-pdf/.gitignore)

</details>



This document covers the automated continuous integration and continuous deployment (CI/CD) system for the opendataloader-pdf project. The pipeline handles multi-language builds, testing, and deployment across Java, Python, and Node.js ecosystems using GitHub Actions.

## Pipeline Overview

The CI/CD system is implemented using GitHub Actions, primarily centered around a comprehensive release workflow and automated quality gates.

### Release Workflow
The release workflow orchestrates builds across three language ecosystems and deploys to multiple package registries. It is triggered by version tags (e.g., `v1.0.0`) or manual dispatch [[.github/workflows/release.yml:3-7]]().

**Release Pipeline Flow**

```mermaid
graph TD
    A["Git Tag Push (v*)"] --> B["release.yml Workflow"]
    B --> C["Environment Setup"]
    
    C --> D["setup-java@v5 (JDK 21)"]
    C --> E["setup-python@v6 (3.12) + uv"] 
    C --> F["setup-node@v6 + pnpm 9"]
    
    D --> G["build-all.sh ${VERSION}"]
    E --> G
    F --> G
    
    G --> J{"Is Tag Push?"}
    
    J -->|Yes| K["Multi-Registry Deploy"]
    J -->|No| L["Build Validation Only"]
    
    K --> M["Maven Central (Java)"]
    K --> N["PyPI (Python)"]
    K --> O["npm Registry (Node.js)"]
    K --> P["GitHub Releases (CLI ZIP)"]
    K --> Q["Homepage Sync (Docs)"]
```

Sources: [[.github/workflows/release.yml:1-147]]()

The pipeline extracts the `VERSION` environment variable from git tags by stripping the `v` prefix. If no tag is present (manual dispatch), it defaults to `0.0.0` [[.github/workflows/release.yml:25-31]]().

## Build and Test Execution

The pipeline utilizes a unified build script, `build-all.sh`, to ensure consistency across local development and CI environments [[.github/workflows/release.yml:67-68]]().

### Multi-Language Build Matrix

| Ecosystem | Toolchain | Primary Command | Artifacts |
|-----------|-----------|-----------------|-----------|
| **Java** | Maven, JDK 21 | `mvn deploy -P release` | `opendataloader-pdf-core.jar`, `cli.jar` |
| **Python** | uv, Python 3.12 | `pypa/gh-action-pypi-publish` | `opendataloader-pdf` Wheel/SDist |
| **Node.js** | pnpm 9, Node 20 | `pnpm publish` | `@opendataloader/pdf` package |

**Build Entity Association**

```mermaid
graph LR
    subgraph "Source Code"
        J_SRC["java/opendataloader-pdf-core"]
        P_SRC["python/opendataloader-pdf"]
        N_SRC["node/opendataloader-pdf"]
    end

    subgraph "CI Build Tools"
        MVN["maven-shade-plugin"]
        UV["astral-sh/setup-uv"]
        PNPM["pnpm/action-setup"]
    end

    subgraph "Output Artifacts"
        JAR["opendataloader-pdf-cli-VERSION.jar"]
        WHL["opendataloader-pdf-VERSION-py3-none-any.whl"]
        NPM_PKG["opendataloader-pdf-VERSION.tgz"]
    end

    J_SRC --> MVN --> JAR
    P_SRC --> UV --> WHL
    N_SRC --> PNPM --> NPM_PKG
```

Sources: [[.github/workflows/release.yml:33-68]](), [[java/opendataloader-pdf-cli/pom.xml:66-72]](), [[java/opendataloader-pdf-core/pom.xml:31-32]]()

## Coverage and Quality Gates

The Java core library utilizes the `jacoco-maven-plugin` to generate execution data during the `test` phase [[java/opendataloader-pdf-core/pom.xml:163-179]](). This ensures that critical logic, such as CLI option parsing and content safety filters, is verified before deployment [[java/opendataloader-pdf-core/src/test/java/org/opendataloader/pdf/api/cli/CLIOptionsContentSafetyTest.java:30-102]]().

## Deployment and Distribution

### Registry Targets
Deployment only occurs if the workflow was triggered by a tag starting with `v` [[.github/workflows/release.yml:74, 84, 90]]().

1.  **Maven Central**: Deploys the `opendataloader-pdf-core` module using the `release` profile [[.github/workflows/release.yml:73-76]]().
2.  **PyPI**: Publishes the Python wrapper wheel from the `dist` directory [[.github/workflows/release.yml:83-88]](). Note that the Python build process ignores JAR files and internal build artifacts to keep the package lightweight [[python/opendataloader-pdf/.gitignore:1-7]]().
3.  **npm**: Publishes the Node.js package using `pnpm publish --no-git-checks` [[.github/workflows/release.yml:89-95]]().
4.  **GitHub Releases**: 
    *   Packages the CLI JAR (`opendataloader-pdf-cli-${VERSION}.jar`) [[.github/workflows/release.yml:104]]().
    *   Includes legal files: `README.md`, `LICENSE`, `NOTICE`, and the `THIRD_PARTY` directory [[.github/workflows/release.yml:105-108]]().
    *   Creates a ZIP archive and uploads it to the release page [[.github/workflows/release.yml:110-121]]().

### Documentation Sync
The release workflow includes a final step to sync documentation content to the external homepage repository (`opendataloader.org`). It regenerates the CLI options and JSON schema before pushing [[.github/workflows/release.yml:128-147]]().

## Security and Permissions

The workflows use granular permissions to maintain security:
*   `contents: write`: Required for creating GitHub Releases and uploading assets [[.github/workflows/release.yml:15]]().
*   `id-token: write`: Required for OIDC-based authentication with PyPI [[.github/workflows/release.yml:16]]().

**Secret Management**
The pipeline relies on several secrets for registry authentication:
*   `MAVEN_CENTRAL_USERNAME` / `MAVEN_CENTRAL_PASSWORD`: For Sonatype/Maven Central access [[.github/workflows/release.yml:78-79]]().
*   `MAVEN_GPG_KEY` / `MAVEN_GPG_PASSPHRASE`: For signing Java artifacts [[.github/workflows/release.yml:80-81]]().
*   `NPM_TOKEN`: For Node.js publishing [[.github/workflows/release.yml:94]]().
*   `HOMEPAGE_SYNC_TOKEN`: For pushing reference docs to the website repository [[.github/workflows/release.yml:146]]().

**Code Ownership**
The repository uses a `CODEOWNERS` file to enforce review requirements. Specific maintainers are assigned to documentation (`.md`) and core code files [[.github/CODEOWNERS:1-6]]().

Sources: [[.github/workflows/release.yml:10-17]](), [[.github/CODEOWNERS:1-6]]()

---

# Page: Benchmarking and Quality Gates

# Benchmarking and Quality Gates

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/test-benchmark.yml](.github/workflows/test-benchmark.yml)
- [CLAUDE.md](CLAUDE.md)
- [java/opendataloader-pdf-core/src/test/java/org/opendataloader/pdf/api/cli/CLIOptionsTest.java](java/opendataloader-pdf-core/src/test/java/org/opendataloader/pdf/api/cli/CLIOptionsTest.java)
- [scripts/bench.sh](scripts/bench.sh)
- [scripts/experiments/docling_baseline_bench.py](scripts/experiments/docling_baseline_bench.py)
- [scripts/experiments/docling_fastapi_bench.py](scripts/experiments/docling_fastapi_bench.py)
- [scripts/experiments/docling_speed_report.py](scripts/experiments/docling_speed_report.py)
- [scripts/experiments/docling_subprocess_bench.py](scripts/experiments/docling_subprocess_bench.py)

</details>



The OpenDataLoader PDF project maintains a comprehensive benchmarking framework to ensure extraction quality, performance, and reliability. This framework is used to compare different processing engines (Java-only vs. Hybrid) and to prevent regressions during development through automated quality gates.

## Benchmark Framework Overview

The benchmarking system is located in the external `opendataloader-bench` repository, which is automatically cloned and managed by the local `scripts/bench.sh` script [[scripts/bench.sh:19-20]](). It measures how well the system preserves document structure compared to human-verified ground truth.

### Key Metrics

The system evaluates several primary dimensions of PDF extraction quality:

| Metric | Full Name | Description |
| :--- | :--- | :--- |
| **NID** | Normalized Indel Distance | Measures if text is extracted in the correct sequence (Reading Order). |
| **TEDS** | Tree Edit Distance Similarity | Measures the accuracy of table structure reconstruction. |
| **MHS** | Markdown Heading Similarity | Measures if heading levels and hierarchy are preserved. |
| **Table Detection F1** | F1 Score | Measures the accuracy of identifying table regions within pages. |
| **Speed** | Extraction Speed | Measured in seconds per document (`elapsed_per_doc`). |

Sources: [[.github/workflows/test-benchmark.yml:127-143]](), [[CLAUDE.md:25-25]]()

### System Architecture

The benchmark runner orchestrates multiple components: parsing the PDF using the built Java CLI JAR, evaluating the output against ground truth, and checking results against defined thresholds.

**Benchmark Execution Flow**

```mermaid
graph TD
    subgraph "Local Environment"
        BS["scripts/bench.sh"] --> JAR["opendataloader-pdf-cli-shaded.jar"]
    end

    subgraph "Benchmark Repo (opendataloader-bench)"
        BS --> CLONE["git clone/pull"]
        CLONE --> RUN["uv run python src/run.py"]
        RUN --> ENGINE["--engine opendataloader"]
        ENGINE --> JAR
    end

    subgraph "Evaluation & CI Gate"
        RUN --> EVAL["evaluation.json"]
        EVAL --> GHA["GitHub Action Summary"]
        GHA --> CHECK["Regression Check (thresholds.json)"]
    end
```

Sources: [[scripts/bench.sh:17-85]](), [[.github/workflows/test-benchmark.yml:89-168]]()

## Quality Gates and Regression Testing

The project uses `thresholds.json` (stored in the benchmark repository) to define minimum acceptable scores for CI/CD pipelines [[.github/workflows/test-benchmark.yml:100-113]](). If a code change causes metrics to drop below these values (accounting for a small tolerance), the benchmark fails.

### CI/CD Integration
The GitHub Actions workflow `test-benchmark.yml` automates this process:
1.  **Build**: Compiles the Java core and CLI [[.github/workflows/test-benchmark.yml:45-46]]().
2.  **Execute**: Runs `./scripts/bench.sh --skip-build --check-regression` [[.github/workflows/test-benchmark.yml:90-90]]().
3.  **Summarize**: Parses `evaluation.json` and `thresholds.json` to generate a Markdown summary for the GitHub PR [[.github/workflows/test-benchmark.yml:95-168]]().

Sources: [[.github/workflows/test-benchmark.yml:62-176]]()

## Hybrid Triage and Performance Experiments

In Hybrid mode, the system decides whether a page is processed via the fast Java path or the high-fidelity AI path. Benchmarking this involves specific triage metrics:

*   **Triage Recall**: Percentage of complex pages correctly sent to the backend [[.github/workflows/test-benchmark.yml:146-151]]().
*   **Triage FN (False Negatives)**: Count of complex pages incorrectly processed by Java [[.github/workflows/test-benchmark.yml:153-157]]().

### Performance Experiments
The repository contains specialized scripts in `scripts/experiments/` to benchmark different backend architectures (FastAPI vs. Subprocess vs. Baseline) for the hybrid mode.

**Experiment Logic Mapping**

```mermaid
classDiagram
    class DoclingBaseline {
        +docling-serve HTTP API
        +convert_pdf(pdf_path)
    }
    class DoclingFastAPI {
        +FastAPI + DocumentConverter Singleton
        +run_server()
    }
    class DoclingSubprocess {
        +Persistent Python Worker
        +WORKER_SCRIPT
    }
    class SpeedReport {
        +load_results(json)
        +REPORT_FILE
    }

    DoclingBaseline ..> SpeedReport : results
    DoclingFastAPI ..> SpeedReport : results
    DoclingSubprocess ..> SpeedReport : results
```

Sources: [[scripts/experiments/docling_baseline_bench.py:23-49]](), [[scripts/experiments/docling_fastapi_bench.py:38-108]](), [[scripts/experiments/docling_subprocess_bench.py:36-120]](), [[scripts/experiments/docling_speed_report.py:19-26]]()

## Running and Debugging Benchmarks

### Usage Commands

The `bench.sh` script is the primary entry point for developers [[scripts/bench.sh:1-11]]().

| Goal | Command |
| :--- | :--- |
| **Full Benchmark** | `./scripts/bench.sh` |
| **CI Mode** | `./scripts/bench.sh --check-regression` |
| **Debug Specific Doc** | `./scripts/bench.sh --doc-id <id>` |
| **Skip Rebuild** | `./scripts/bench.sh --skip-build` |

Sources: [[scripts/bench.sh:6-10]](), [[CLAUDE.md:21-23]]()

### Debugging Failures
If a benchmark fails the quality gate in CI:
1.  **Identify the Metric**: View the "Benchmark Results" table in the GitHub Action summary to see which metric (NID, TEDS, Speed, etc.) fell below the threshold [[.github/workflows/test-benchmark.yml:159-165]]().
2.  **Inspect Artifacts**: Download the `benchmark-results` artifact from the workflow run to get the full `evaluation.json` [[.github/workflows/test-benchmark.yml:170-176]]().
3.  **Local Reproduction**: Run the specific failing document using `./scripts/bench.sh --doc-id <id>` [[CLAUDE.md:22-22]]().
4.  **CLI Option Check**: If the failure follows a change to CLI options, ensure `npm run sync` was executed to update the bindings used by the benchmark runner [[CLAUDE.md:3-5]]().

Sources: [[.github/workflows/test-benchmark.yml:127-168]](), [[CLAUDE.md:3-23]]()

---

# Page: Contributing and Support

# Contributing and Support

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CONTRIBUTING.md](CONTRIBUTING.md)
- [SUPPORT.md](SUPPORT.md)
- [examples/python/batch/README.md](examples/python/batch/README.md)
- [examples/python/batch/batch_processing.py](examples/python/batch/batch_processing.py)
- [examples/python/batch/requirements.txt](examples/python/batch/requirements.txt)

</details>



This page provides technical guidelines for contributing to the `opendataloader-pdf` project and obtaining support. It covers the multi-language development environment, the automated AI safety and triage systems, and the mandatory synchronization steps required when modifying the core Java engine.

## Support Channels and AI Triage

The project utilizes a multi-stage GitHub Issues workflow, incorporating AI-powered automation to assist maintainers in triaging, analyzing, and fixing reported issues.

### AI-Powered Issue Workflow
When an issue is submitted, it undergoes an automated processing pipeline:

1.  **Triage**: The system checks for duplicates, spam, and project scope [SUPPORT.md:15-15]().
2.  **Analyze**: An AI agent scans the codebase to understand the technical context and propose an approach [SUPPORT.md:16-16]().
3.  **Fix**: For eligible issues, the system automatically generates a Pull Request [SUPPORT.md:17-17]().

### Issue Labels and Status
| Label | Meaning |
| :--- | :--- |
| `fix/auto-eligible` | The AI agent can attempt an automatic fix [SUPPORT.md:25-25](). |
| `fix/manual-required` | Requires human intervention and expert review [SUPPORT.md:26-26](). |
| `fix/comment-only` | Resolved via discussion; no code changes required [SUPPORT.md:27-27](). |
| `Question` | Used for general usage inquiries [CONTRIBUTING.md:27-28](). |

**Sources:** [SUPPORT.md:9-28](), [CONTRIBUTING.md:21-28]()

---

## Development Environment Setup

Contributing to this project requires a polyglot environment to handle the Java core and its Python/Node.js wrappers.

### Prerequisites
| Tool | Version | Purpose |
| :--- | :--- | :--- |
| **Java** | 11+ | Core processing engine [CONTRIBUTING.md:75-75]() |
| **Maven** | Latest | Java build system [CONTRIBUTING.md:75-75]() |
| **Python** | 3.10+ | Python bindings and Hybrid backend [CONTRIBUTING.md:75-75](), [examples/python/batch/batch_processing.py:9-9]() |
| **uv** | Latest | Python package and environment management [CONTRIBUTING.md:75-75]() |
| **Node.js** | 20+ | Node.js bindings and sync scripts [CONTRIBUTING.md:75-75]() |
| **pnpm** | Latest | Node.js package management [CONTRIBUTING.md:75-75]() |

**Sources:** [CONTRIBUTING.md:73-76](), [examples/python/batch/batch_processing.py:9-9]()

---

## Code Contribution Workflow

### Step-by-Step Submission
1.  **Fork and Clone**: Fork the repository and clone your fork locally [CONTRIBUTING.md:59-65]().
2.  **Branching**: Create a feature branch [CONTRIBUTING.md:67-71]().
3.  **Build**: Execute `npm run build-java` to compile the core engine [CONTRIBUTING.md:80-80]().
4.  **Sync (Critical)**: If you modify any CLI options in Java, you **must** run `npm run sync` to regenerate bindings for Python and Node.js. Forgetting this breaks the wrappers [CONTRIBUTING.md:82-86]().
5.  **Benchmark**: Run `./scripts/bench.sh`. CI will fail if performance or extraction quality scores drop below established thresholds [CONTRIBUTING.md:105-105]().
6.  **Commit**: Use the `git commit -s` flag to include the mandatory **Signed-off-by** line for the Developer Certificate of Origin (DCO) [CONTRIBUTING.md:122-133]().

### The Sync Pipeline
The project uses a "Single Source of Truth" model where Java CLI options drive the other languages.

**Diagram: Natural Language Space to Code Entity Space (Sync Pipeline)**

```mermaid
graph TD
    subgraph "Java Core Engine (Source of Truth)"
        J_CLI["CLIOptions.java"] -- "Defines flags" --> J_EXP["CLIOptions.exportOptionsAsJson()"]
    end

    subgraph "Intermediary Artifacts"
        J_EXP -- "npm run sync" --> OJ["options.json"]
    end

    subgraph "Generated Code Entities"
        OJ -- "generate-options.mjs" --> PY_G["cli_options_generated.py"]
        OJ -- "generate-options.mjs" --> TS_G["cli-options.generated.ts"]
    end

    subgraph "End User Interface"
        PY_G -- "Imported by" --> PY_CONV["opendataloader_pdf.convert()"]
    end
```

**Sources:** [CONTRIBUTING.md:82-86](), [examples/python/batch/batch_processing.py:28-33]()

---

## Technical Standards

### Coding Style and Guidelines
*   Follow existing code conventions and run linters/formatters before committing [CONTRIBUTING.md:101-103]().
*   Write unit tests for any new or changed logic [CONTRIBUTING.md:104-104]().
*   Keep changes minimal and focused [CONTRIBUTING.md:106-106]().

### Commit Types
| Type | Usage |
| :--- | :--- |
| `Add` | Implementation of a new feature [CONTRIBUTING.md:118-118]() |
| `Fix` | Resolution of a bug [CONTRIBUTING.md:119-119]() |
| `Update` | General code updates or maintenance [CONTRIBUTING.md:120-120]() |

### High-Level Implementation Flow
The following diagram maps the high-level contribution flow to specific code execution paths.

**Diagram: Contribution and Batch Processing Flow**

```mermaid
graph LR
    subgraph "Contributor Workflow"
        PR["Pull Request"] --> CI["GitHub Actions"]
        CI --> BENCH["scripts/bench.sh"]
    end

    subgraph "Python Batch Execution"
        B_PY["batch_processing.py"] -- "Calls" --> P_RUN["opendataloader_pdf.convert()"]
        P_RUN -- "Executes" --> J_CLI_EXEC["Java CLI Entry Point"]
    end

    BENCH -- "Validates" --> J_CLI_EXEC
```

**Sources:** [CONTRIBUTING.md:95-105](), [examples/python/batch/batch_processing.py:26-33]()

---

## Batch Processing Support

For high-throughput requirements, contributors and users are encouraged to use batch processing to avoid JVM startup overhead.

### Batch Implementation Details
The `opendataloader_pdf.convert()` function in the Python wrapper supports multiple input types to optimize performance:
*   **File List**: Passing a `list[str]` of PDF paths to `input_path` [examples/python/batch/batch_processing.py:28-33]().
*   **Directory**: Passing a directory string to `input_path` to recursively find all PDFs [examples/python/batch/batch_processing.py:40-45]().

This ensures that only a single JVM instance is invoked for the entire batch, significantly reducing total execution time compared to sequential CLI calls [examples/python/batch/README.md:17-17]().

**Sources:** [examples/python/batch/batch_processing.py:26-46](), [examples/python/batch/README.md:1-17]()

---

# Page: License and Legal

# License and Legal

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE](LICENSE)
- [LICENSE_TEMPLATE/license.txt](LICENSE_TEMPLATE/license.txt)
- [NOTICE](NOTICE)
- [THIRD_PARTY/THIRD_PARTY_LICENSES.md](THIRD_PARTY/THIRD_PARTY_LICENSES.md)
- [THIRD_PARTY/THIRD_PARTY_NOTICES.md](THIRD_PARTY/THIRD_PARTY_NOTICES.md)
- [THIRD_PARTY/licenses/BSD-2-Clause.txt](THIRD_PARTY/licenses/BSD-2-Clause.txt)
- [THIRD_PARTY/licenses/BSD-3-Clause.txt](THIRD_PARTY/licenses/BSD-3-Clause.txt)
- [THIRD_PARTY/licenses/Blue-Oak-1.0.0.txt](THIRD_PARTY/licenses/Blue-Oak-1.0.0.txt)
- [THIRD_PARTY/licenses/CDDL-1.1.txt](THIRD_PARTY/licenses/CDDL-1.1.txt)
- [THIRD_PARTY/licenses/EDL-1.0.txt](THIRD_PARTY/licenses/EDL-1.0.txt)
- [THIRD_PARTY/licenses/EPL-1.0.txt](THIRD_PARTY/licenses/EPL-1.0.txt)
- [THIRD_PARTY/licenses/EPL-2.0.txt](THIRD_PARTY/licenses/EPL-2.0.txt)
- [THIRD_PARTY/licenses/ISC.txt](THIRD_PARTY/licenses/ISC.txt)
- [THIRD_PARTY/licenses/LICENSE-JJ2000.txt](THIRD_PARTY/licenses/LICENSE-JJ2000.txt)
- [THIRD_PARTY/licenses/MIT.txt](THIRD_PARTY/licenses/MIT.txt)

</details>



This document covers the licensing terms, legal requirements, and compliance considerations for the OpenDataLoader PDF project. As of version 2.0, the project has transitioned to the **Apache License 2.0**, a permissive open-source license that facilitates enterprise integration and commercial use [NOTICE:36-38]().

## License Transition and Overview

OpenDataLoader PDF v2.0 moved from the **Mozilla Public License 2.0 (MPL-2.0)** to the **Apache License 2.0** [NOTICE:36-38](). This change was implemented to streamline usage rights and remove file-level source disclosure requirements common in weak-copyleft licenses, lowering the legal barrier for organizations integrating the tool into internal data pipelines and proprietary products [LICENSE:123-128]().

### Key License Characteristics

The Apache-2.0 license provides the following permissions and requirements:

| Permission | Requirement | Restriction |
|------------|-------------|-------------|
| Commercial use [LICENSE:66-71]() | Include copy of `LICENSE` [LICENSE:94-95]() | No trademark rights [LICENSE:101-102]() |
| Modification [LICENSE:89-91]() | Retain `NOTICE` file [LICENSE:106-115]() | No warranty provided [LICENSE:145-148]() |
| Distribution [LICENSE:89-91]() | Retain copyright/attribution [LICENSE:100-104]() | No liability coverage [LICENSE:150-155]() |
| Patent use [LICENSE:73-77]() | Mark modified files [LICENSE:97-98]() | Patent litigation termination [LICENSE:81-87]() |

### Historical Note
Versions prior to v2.0 remain under the MPL-2.0 license and are unaffected by this change [NOTICE:36-37](). The Apache-2.0 terms apply strictly to v2.0 and later [NOTICE:37-38]().

Sources: [LICENSE:1-180](), [NOTICE:1-39](), [LICENSE_TEMPLATE/license.txt:1-14]()

## Core Definitions and Implementation

The Apache License 2.0 defines specific entities and forms that govern how the code is handled.

### Legal Entity Mapping

This diagram maps the natural language concepts of software ownership and use to the specific definitions found in the `LICENSE` file.

```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Developer or User"]
        B["Company or Organization"]
        C["The Original Repository"]
        D["Modified Fork"]
    end

    subgraph "Code Entity Space (LICENSE Definitions)"
        E["'You' (or 'Your') [LICENSE:23-24]"]
        F["'Legal Entity' [LICENSE:15-21]"]
        G["'Work' [LICENSE:35-38]"]
        H["'Derivative Works' [LICENSE:40-47]"]
    end

    A --- E
    B --- F
    C --- G
    D --- H
```

### Usage and Distribution Flow

The following diagram illustrates the legal requirements when moving from the core repository (`Source` form) to a distributed product (`Object` form).

```mermaid
graph TD
    SRC["'Source' Form [LICENSE:26-28]"] --> PROC["Mechanical Transformation (Build/Compile)"]
    PROC --> OBJ["'Object' Form [LICENSE:30-34]"]
    
    OBJ --> DIST{"Distributing?"}
    
    DIST -- "Yes" --> REQ1["Provide LICENSE copy [LICENSE:94-95]"]
    DIST -- "Yes" --> REQ2["Provide NOTICE copy [LICENSE:106-115]"]
    DIST -- "Yes" --> REQ3["Retain Attribution Notices [LICENSE:100-104]"]
    DIST -- "Yes" --> REQ4["Mark Modified Files [LICENSE:97-98]"]
    
    style REQ1 stroke-dasharray: 5 5
    style REQ2 stroke-dasharray: 5 5
    style REQ3 stroke-dasharray: 5 5
    style REQ4 stroke-dasharray: 5 5
```

Sources: [LICENSE:7-64](), [LICENSE:89-122]()

## Third-Party Components and Notices

OpenDataLoader PDF integrates several third-party libraries. These are documented in the `THIRD_PARTY/` directory. Hancom, Inc. maintains specific distribution rights for components like veraPDF under the Mozilla Public License 2.0 (MPL-2.0) [THIRD_PARTY/THIRD_PARTY_LICENSES.md:4]().

### Major Third-Party Dependencies

| Component | Version | License | Attribution |
| :--- | :--- | :--- | :--- |
| **veraPDF** | Varies | MPL-2.0 | Hancom, Inc. / veraPDF Consortium [THIRD_PARTY/THIRD_PARTY_LICENSES.md:4]() |
| **Apache PDFBox** | 3.0.4 | Apache-2.0 | Apache Software Foundation [THIRD_PARTY/THIRD_PARTY_NOTICES.md:68]() |
| **esbuild** | 0.25.12 | MIT | Evan Wallace [THIRD_PARTY/THIRD_PARTY_NOTICES.md:87]() |
| **AssertJ** | 3.27.7 | Apache-2.0 | original author or authors [THIRD_PARTY/THIRD_PARTY_NOTICES.md:72]() |
| **Byte Buddy** | 1.18.3 | Apache-2.0 | Rafael Winterhalter [THIRD_PARTY/THIRD_PARTY_NOTICES.md:76]() |

### Third-Party License Types
The project includes a variety of permissive and weak-copyleft licenses found in the `THIRD_PARTY/licenses/` directory:
*   **Apache-2.0**: Used by many Java and Node.js utilities (e.g., `@eslint/config-array`) [THIRD_PARTY/THIRD_PARTY_LICENSES.md:36-46]().
*   **MIT**: Predominant in the Node.js/TypeScript ecosystem (e.g., `@types/node`, `esbuild`) [THIRD_PARTY/THIRD_PARTY_LICENSES.md:8-33]().
*   **MPL-2.0**: Specifically for veraPDF components [THIRD_PARTY/THIRD_PARTY_LICENSES.md:4]().
*   **BSD-2-Clause / BSD-3-Clause**: Used by specific sub-components [THIRD_PARTY/licenses/BSD-2-Clause.txt:1-22](), [THIRD_PARTY/licenses/BSD-3-Clause.txt:1-30]().
*   **ISC**: Used by CLI utilities like `@isaacs/cliui` [THIRD_PARTY/licenses/ISC.txt:1-16]().
*   **EPL-1.0 / EPL-2.0**: Used by Eclipse-related components [THIRD_PARTY/licenses/EPL-1.0.txt:1-100]().

Sources: [THIRD_PARTY/THIRD_PARTY_LICENSES.md:1-92](), [THIRD_PARTY/THIRD_PARTY_NOTICES.md:1-101](), [THIRD_PARTY/licenses/BSD-2-Clause.txt:1-22](), [THIRD_PARTY/licenses/EPL-1.0.txt:1-50]()

## Legal Considerations and Disclaimers

### Warranty and Liability
As per the Apache-2.0 terms, the software is provided on an **"AS IS" BASIS**, without warranties or conditions of any kind, either express or implied, including warranties of title, non-infringement, merchantability, or fitness for a particular purpose [LICENSE:145-148](). 

In no event and under no legal theory shall any contributor be liable for damages, including any direct, indirect, special, incidental, or consequential damages arising out of the use or inability to use the Work [LICENSE:150-155]().

### Patent License and Termination
Each contributor grants a perpetual, worldwide, non-exclusive, no-charge, royalty-free patent license [LICENSE:73-77](). However, if "You" institute patent litigation against any entity (including a cross-claim or counterclaim) alleging that the Work constitutes direct or contributory patent infringement, then any patent licenses granted to "You" under this License for that Work shall terminate as of the date such litigation is filed [LICENSE:81-87]().

### Contribution Policy
Unless explicitly stated otherwise, any contribution intentionally submitted for inclusion in the Work by "You" to the Licensor shall be under the terms and conditions of the Apache-2.0 license, without any additional terms or conditions [LICENSE:130-136]().

Sources: [LICENSE:145-161](), [LICENSE:73-87](), [NOTICE:1-14]()

---

# Page: Glossary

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