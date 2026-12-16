<!-- source: DeepWiki mcp.deepwiki.com · repo getomni-ai/zerox · page 2 Architecture · fetched 2026-11-19 -->

# Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [node-zerox/scripts/install-dependencies.js](node-zerox/scripts/install-dependencies.js)
- [node-zerox/src/handleWarnings.ts](node-zerox/src/handleWarnings.ts)
- [node-zerox/src/index.ts](node-zerox/src/index.ts)
- [node-zerox/src/types.ts](node-zerox/src/types.ts)
- [node-zerox/src/utils/file.ts](node-zerox/src/utils/file.ts)
- [node-zerox/src/utils/image.ts](node-zerox/src/utils/image.ts)
- [package-lock.json](package-lock.json)
- [package.json](package.json)

</details>



This document describes the high-level architecture of Zerox, a document OCR and extraction system that leverages Large Language Models with vision capabilities. It explains the core system components, processing pipeline, and how different parts interact to convert documents to markdown or extract structured data.

For details about the document processing pipeline, see [Document Processing Pipeline](#2.1). For information about LLM provider integration, see [LLM Provider Integration](#2.2).

## 1. System Overview

```mermaid
flowchart TD
    User["User/Client"] -->|"Uses"| NodeSDK["Node.js SDK"]
    User -->|"Uses"| PythonSDK["Python SDK"]
    
    NodeSDK -->|"Processes"| Document["Input Document"]
    PythonSDK -->|"Processes"| Document
    
    Document -->|"Converted to"| Images["Images"]
    Images -->|"Analyzed by"| LLM["Vision LLM"]
    
    NodeSDK -->|"Configures"| LLM
    PythonSDK -->|"Configures"| LLM
    
    LLM -->|"Generates"| Markdown["Markdown Content"]
    LLM -->|"Extracts"| JSON["Structured Data"]
    
    Markdown -->|"Returned to"| User
    JSON -->|"Returned to"| User
```

Zerox is a document processing system with two primary functions:
1. **OCR (Optical Character Recognition)** - Converting document images to markdown text
2. **Structured Data Extraction** - Extracting specific data points into JSON format based on a schema

The system consists of a Node.js SDK and a Python SDK, both implementing similar functionality with different technology stacks. This architecture enables Zerox to process various document formats (PDFs, images, Office documents) using vision-capable Large Language Models from multiple providers.

Sources:
- [node-zerox/src/index.ts:45-618]()
- [README.md:1-522]()

## 2. Core Components

### 2.1 Document Processing Pipeline

```mermaid
flowchart LR
    Input["Input Document"] --> FileDownload["Download File"]
    FileDownload --> FileType{"File Type?"}
    
    FileType -->|"PDF"| PDFToImages["Convert PDF to Images"]
    FileType -->|"Image"| ProcessImage["Process Image Directly"]
    FileType -->|"Excel"| ExtractStructured["Extract Structured Data"]
    FileType -->|"Other"| ConvertToPDF["Convert to PDF"] --> PDFToImages
    
    ProcessImage --> CleanupImage["Cleanup Image"]
    PDFToImages --> CleanupImage
    
    CleanupImage --> ProcessingMode{"Processing Mode?"}
    
    ProcessingMode -->|"OCR Mode"| OCR["OCR Processing"]
    ProcessingMode -->|"Extraction Mode"| DataExtraction["Structured Data Extraction"]
    ProcessingMode -->|"Hybrid Mode"| HybridExtraction["Hybrid Extraction"]
    
    OCR --> Results["Results"]
    DataExtraction --> Results
    HybridExtraction --> Results
```

The document processing pipeline handles the transformation of input files through several stages:

1. **File Acquisition**: Downloads files from URLs or accesses local files
2. **File Type Detection**: Identifies file format and determines appropriate processing path
3. **Format Conversion**: 
   - Converts non-PDF documents to PDF using LibreOffice
   - Converts PDFs to images using pdf2pic/GraphicsMagick
   - Processes Excel files directly without image conversion
4. **Image Processing**:
   - Compresses images to meet size constraints
   - Corrects orientation using Tesseract.js
   - Trims edges to focus on content
   - Splits tall images into more manageable sections
5. **LLM Processing**: Sends processed images to LLM for OCR or data extraction

Sources:
- [node-zerox/src/utils/file.ts:32-368]()
- [node-zerox/src/utils/image.ts:17-231]()
- [node-zerox/src/index.ts:149-234]()

### 2.2 LLM Provider Integration

```mermaid
graph TD
    subgraph "Core System"
        CreateModel["createModel() Factory"]
        ModelInterface["ModelInterface"]
    end
    
    CreateModel -->|"instantiates"| ModelInterface
    
    ModelInterface -->|"implements"| OpenAIImpl["OpenAI Implementation"]
    ModelInterface -->|"implements"| AzureImpl["Azure Implementation"]
    ModelInterface -->|"implements"| BedrockImpl["AWS Bedrock Implementation"]
    ModelInterface -->|"implements"| GoogleImpl["Google Implementation"]
    
    OpenAIImpl -->|"calls"| OpenAIAPI["OpenAI API"]
    AzureImpl -->|"calls"| AzureAPI["Azure OpenAI API"]
    BedrockImpl -->|"calls"| BedrockAPI["AWS Bedrock API"]
    GoogleImpl -->|"calls"| GoogleAPI["Google Gemini API"]
    
    subgraph "Python Integration"
        PyZerox["Python zerox()"]
        LiteLLM["LiteLLM Library"]
        PyZerox -->|"uses"| LiteLLM
        LiteLLM -->|"abstracts"| OpenAIAPI
        LiteLLM -->|"abstracts"| AzureAPI
        LiteLLM -->|"abstracts"| BedrockAPI
        LiteLLM -->|"abstracts"| GoogleAPI
    end
```

Zerox implements a provider-agnostic architecture that supports multiple LLM providers:

1. **Model Interface**: Common interface that standardizes communication with different LLM providers
   ```typescript
   interface ModelInterface {
     getCompletion(
       mode: OperationMode,
       params: CompletionArgs | ExtractionArgs
     ): Promise<CompletionResponse | ExtractionResponse>;
   }
   ```

2. **Factory Pattern**: The `createModel` function creates the appropriate model implementation based on provider selection

3. **Provider Support**:
   - **OpenAI**: GPT-4o, GPT-4o-mini, GPT-4.1, GPT-4.1-mini
   - **Azure OpenAI**: Same models as OpenAI, hosted on Azure
   - **AWS Bedrock**: Claude 3 Haiku, Sonnet, and Opus models
   - **Google**: Gemini 1.5 (Flash, Flash-8B, Pro) and 2.0 models

4. **Implementation Differences**:
   - **Node.js SDK**: Direct implementation of provider-specific clients
   - **Python SDK**: Uses LiteLLM as an abstraction layer

Sources:
- [node-zerox/src/types.ts:250-255]()
- [node-zerox/src/index.ts:244-249]()
- [node-zerox/src/index.ts:367-372]()
- [node-zerox/src/types.ts:81-108]()
- [package.json:15-36]()

### 2.3 Processing Modes

```mermaid
flowchart TD
    subgraph "Operation Modes"
        direction LR
        OCRMode["OCR Mode"] 
        ExtractionMode["Extraction Mode"]
        HybridMode["Hybrid Mode"]
    end
    
    ExtractionMode -->|"requires"| Schema["JSON Schema"]
    HybridMode -->|"requires"| Schema
    HybridMode -->|"combines"| OCRMode
    HybridMode -->|"combines"| ExtractionMode
    
    OCRMode -->|"produces"| Markdown["Markdown Content"]
    ExtractionMode -->|"produces"| JSON["Structured JSON Data"]
    HybridMode -->|"produces"| JSON
```

Zerox offers three distinct processing modes:

1. **OCR Mode** (default):
   - Converts document images to markdown text
   - Preserves formatting, tables, lists, and other structural elements
   - Can maintain consistent formatting across pages with the `maintainFormat` option

2. **Extraction Mode** (enabled with `schema` parameter):
   - Extracts structured data according to a user-defined JSON schema
   - Can extract from entire document or on a per-page basis using `extractPerPage`
   - Uses direct image analysis when `directImageExtraction` or `extractOnly` is enabled

3. **Hybrid Mode** (enabled with `enableHybridExtraction`):
   - Combines OCR text and original images
   - Provides both textual and visual context to the LLM
   - Improves extraction accuracy for complex documents

Sources:
- [node-zerox/src/types.ts:111-114]()
- [node-zerox/src/index.ts:251-359]()
- [node-zerox/src/index.ts:362-534]()

## 3. Execution Flow

```mermaid
sequenceDiagram
    actor User
    participant zerox as "zerox() Function"
    participant FileUtils as "File Utilities"
    participant ImageUtils as "Image Utilities"
    participant Model as "Model Interface"
    participant LLM as "LLM Provider"
    
    User->>zerox: Call with options
    
    zerox->>FileUtils: Download file
    FileUtils-->>zerox: Local file path
    
    alt Is structured data file (Excel)
        zerox->>FileUtils: Extract structured content
        FileUtils-->>zerox: Page content
    else Is PDF or convertible to PDF
        zerox->>FileUtils: Convert to PDF if needed
        FileUtils-->>zerox: PDF file
        zerox->>FileUtils: Convert PDF to images
        FileUtils-->>zerox: Image paths
        
        zerox->>ImageUtils: Process images
        ImageUtils-->>zerox: Optimized images
        
        alt OCR Mode
            zerox->>Model: Process image(s) for OCR
            Model->>LLM: Vision API call
            LLM-->>Model: Markdown content
            Model-->>zerox: Processed content
        else Extraction Mode
            zerox->>Model: Process image(s) with schema
            Model->>LLM: Vision API call with schema
            LLM-->>Model: Structured data
            Model-->>zerox: Extracted data
        else Hybrid Mode
            zerox->>Model: Process with images and text
            Model->>LLM: Vision + text API call
            LLM-->>Model: Structured data
            Model-->>zerox: Enhanced extracted data
        end
    end
    
    zerox-->>User: Complete result
```

The execution flow of Zerox follows this sequence:

1. **Initialization**: Parse and validate input parameters
2. **File Processing**: Download, convert, and prepare document
3. **Image Generation**: Convert document to optimized images
4. **LLM Processing**: 
   - For OCR: Send images to LLM for markdown conversion
   - For Extraction: Send images and schema to LLM for data extraction
   - For Hybrid: Send both images and OCR text with schema
5. **Result Aggregation**: Combine page results and extracted data
6. **Cleanup**: Remove temporary files (if `cleanup` is true)

Sources:
- [node-zerox/src/index.ts:45-618]()

## 4. Performance Optimizations

Zerox implements several performance optimizations:

### 4.1 Concurrent Processing

```mermaid
flowchart LR
    Input["Document Pages"] --> Limiter["pLimit Concurrency Control"]
    Limiter --> Worker1["Page 1 Processing"]
    Limiter --> Worker2["Page 2 Processing"]
    Limiter --> Worker3["Page 3 Processing"]
    Limiter --> WorkerN["Page N Processing"]
    
    Worker1 --> Results["Aggregated Results"]
    Worker2 --> Results
    Worker3 --> Results
    WorkerN --> Results
```

By default, Zerox processes pages concurrently:
- Uses `pLimit` to control maximum concurrency (default: 10)
- Each page is processed independently
- Results are aggregated after all pages are processed

Sources:
- [node-zerox/src/index.ts:348-357]()
- [package.json:28]()

### 4.2 Sequential Processing for Format Maintenance

```mermaid
sequenceDiagram
    participant zerox as "zerox()"
    participant LLM as "LLM"
    
    Note over zerox,LLM: maintainFormat = true
    
    zerox->>LLM: Process Page 1
    LLM-->>zerox: Page 1 Content
    
    zerox->>LLM: Process Page 2 (with Page 1 context)
    LLM-->>zerox: Page 2 Content
    
    zerox->>LLM: Process Page 3 (with Page 2 context)
    LLM-->>zerox: Page 3 Content
```

When `maintainFormat` is enabled:
- Pages are processed sequentially
- Each page receives the previous page's output as context
- Helps maintain consistent styling for tables and other formatting
- Particularly useful for documents with content spanning multiple pages

Sources:
- [node-zerox/src/index.ts:338-346]()
- [README.md:135-142]()

### 4.3 Error Handling and Retries

```mermaid
flowchart TD
    Process["Process Page"] --> Success{"Success?"}
    Success -->|"Yes"| Store["Store Result"]
    Success -->|"No"| RetryCheck{"Retry < maxRetries?"}
    
    RetryCheck -->|"Yes"| Increment["Increment Retry Counter"] --> Process
    RetryCheck -->|"No"| ErrorMode{"errorMode?"}
    
    ErrorMode -->|"THROW"| Exception["Throw Exception"]
    ErrorMode -->|"IGNORE"| ErrorPage["Create Error Page"] --> Store
```

Zerox implements robust error handling:
- Configurable retry system with `maxRetries` parameter (default: 1)
- Two error modes: `THROW` (stops processing) or `IGNORE` (continues processing)
- Detailed error information included in page metadata
- Success/failure statistics in the output summary

Sources:
- [node-zerox/src/index.ts:266-291]() 
- [node-zerox/src/index.ts:319-333]()
- [node-zerox/src/types.ts:169-172]()

## 5. SDK Implementations

### 5.1 Node.js SDK 

The Node.js SDK is the primary implementation of Zerox, implemented in TypeScript with these components:

| Component | Purpose |
|-----------|---------|
| `zerox()` function | Main entry point that orchestrates the processing pipeline |
| `createModel()` factory | Creates provider-specific model implementations |
| `ModelInterface` | Common interface for all LLM provider implementations |
| File utilities | Handle file operations (download, conversion, etc.) |
| Image utilities | Process and optimize images |
| Provider implementations | Implement provider-specific API communication |

External dependencies:
- GraphicsMagick and Ghostscript for PDF processing
- LibreOffice for document format conversion
- Tesseract.js for OCR and orientation detection
- Sharp for image manipulation

Sources:
- [node-zerox/src/index.ts:45-618]()
- [node-zerox/scripts/install-dependencies.js:1-110]()
- [package.json:16-36]()

### 5.2 Python SDK

The Python SDK provides similar functionality to the Node.js SDK but with different implementation:

- Uses `LiteLLM` library for unified model provider access
- Async-first design using Python's async/await
- Simpler API with fewer configuration options
- Uses poppler for PDF to image conversion

The Python SDK is ideal for Python-based workflows and applications, while the Node.js SDK offers more configuration options and features.

Sources:
- [README.md:28-47]()
- [README.md:283-423]()

## 6. External Dependencies

Zerox relies on several external tools and libraries:

| Dependency | Purpose | Used By |
|------------|---------|---------|
| GraphicsMagick | PDF to image conversion | Node.js SDK |
| Ghostscript | PDF processing | Node.js SDK |
| LibreOffice | Document format conversion | Node.js SDK |
| Poppler | PDF utilities | Both SDKs |
| Tesseract.js | OCR for orientation detection | Node.js SDK |
| Sharp | Image processing | Node.js SDK |
| LiteLLM | Model provider abstraction | Python SDK |
| OpenAI API | LLM services | Both SDKs |
| Azure OpenAI API | LLM services | Both SDKs |
| AWS Bedrock API | LLM services | Both SDKs |
| Google Gemini API | LLM services | Both SDKs |

Sources:
- [node-zerox/scripts/install-dependencies.js:1-110]()
- [package.json:16-36]()
- [README.md:59-67]()
- [README.md:287-289]()

## 7. Configuration and Usage

The architecture of Zerox is designed for flexible configuration:

```mermaid
flowchart LR
    Options["User Configuration"] --> ZeroxFunction["zerox() Function"]
    
    subgraph "Configuration Categories"
        FileOptions["File Handling Options"]
        ProcessingOptions["Processing Options"]
        ModelOptions["Model Options"]
        ExtractionOptions["Extraction Options"]
        PerformanceOptions["Performance Options"]
    end
    
    ZeroxFunction --> FileOptions
    ZeroxFunction --> ProcessingOptions
    ZeroxFunction --> ModelOptions
    ZeroxFunction --> ExtractionOptions
    ZeroxFunction --> PerformanceOptions
    
    FileOptions --> Pipeline["Processing Pipeline"]
    ProcessingOptions --> Pipeline
    ModelOptions --> ModelInterface["Model Interface"]
    ExtractionOptions --> ExtractionLogic["Extraction Logic"]
    PerformanceOptions --> Execution["Execution Control"]
    
    Pipeline --> Results["Results"]
    ModelInterface --> Results
    ExtractionLogic --> Results
    Execution --> Results
```

Key configuration categories:

1. **File Handling**: Control file acquisition and processing
   - `filePath`, `outputDir`, `tempDir`
   - `cleanup`, `pagesToConvertAsImages`

2. **Processing Options**: Control how documents are processed
   - `correctOrientation`, `trimEdges`
   - `directImageExtraction`, `enableHybridExtraction`
   - `maintainFormat`, `maxImageSize` 

3. **Model Options**: Configure LLM provider and model
   - `modelProvider`, `model`, `credentials`
   - `llmParams`, `prompt`

4. **Extraction Options**: Configure structured data extraction
   - `schema`, `extractPerPage`
   - `extractionPrompt`, `extractOnly`

5. **Performance Options**: Control execution behavior
   - `concurrency`, `maxRetries`
   - `errorMode`

Sources:
- [node-zerox/src/types.ts:4-42]()
- [README.md:98-132]()

This flexible architecture allows Zerox to be adapted to a wide range of document processing needs, from simple OCR to complex structured data extraction.

---

