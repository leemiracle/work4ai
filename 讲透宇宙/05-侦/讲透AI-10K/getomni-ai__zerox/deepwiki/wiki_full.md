# Page: Overview

# Overview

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



Zerox is an OCR (Optical Character Recognition) and document extraction system designed to process various document formats by leveraging Large Language Models (LLMs) with vision capabilities. It provides both Node.js and Python SDKs, enabling developers to convert documents to markdown or extract structured data according to predefined schemas.

For detailed information about the architectural design, see [Architecture](#2). For SDK-specific implementation details, see [Node.js SDK](#3) or [Python SDK](#4).

## Purpose and Capabilities

Zerox serves as a bridge between document formats and AI models, addressing the challenge of extracting meaningful content from visually complex documents. The system:

1. Processes various document formats (PDF, images, Office documents)
2. Converts documents to images for visual processing
3. Uses vision-capable LLMs to extract text content as markdown
4. Optionally extracts structured data using schema-based extraction
5. Supports multiple LLM providers (OpenAI, Azure, AWS Bedrock, Google)

## System Architecture Diagram

```mermaid
graph TD
    subgraph "User Interface"
        User["Client Application"]
    end
    
    subgraph "SDK Layer"
        NodeSDK["zerox() function\n(node-zerox/src/index.ts)"]
        PythonSDK["zerox() function\n(py_zerox/pyzerox/core/zerox.py)"]
        User -->|"Node.js"| NodeSDK
        User -->|"Python"| PythonSDK
    end
    
    subgraph "Document Processing"
        FileHandler["File Processing\n(downloadFile, convertFileToPdf)"]
        ImageProcessor["Image Processing\n(cleanupImage, compressImage)"]
        
        NodeSDK --> FileHandler
        PythonSDK --> FileHandler
        FileHandler --> ImageProcessor
    end
    
    subgraph "LLM Integration"
        ModelFactory["createModel()\n(factory pattern)"]
        ModelInterface["ModelInterface\n(provider abstraction)"]
        LLMProviders["LLM Providers\n(OpenAI, Azure, Bedrock, Google)"]
        
        NodeSDK --> ModelFactory
        ModelFactory -->|"creates"| ModelInterface
        ModelInterface -->|"calls"| LLMProviders
        PythonSDK -->|"via LiteLLM"| LLMProviders
    end
    
    subgraph "Output Processing"
        Markdown["Markdown Content"]
        StructuredData["JSON Structured Data"]
        
        LLMProviders -->|"OCR mode"| Markdown
        LLMProviders -->|"Extraction mode"| StructuredData
    end
```

Sources: `node-zerox/src/index.ts`, `package.json`, `README.md`

## Document Processing Pipeline

```mermaid
flowchart LR
    Input["Input Document"] --> FileDownload["downloadFile()"]
    FileDownload --> FileType{{"File Type?"}}
    
    FileType -->|"PDF"| PDFToImages["convertPdfToImages()"]
    FileType -->|"Image"| ProcessImage["Process Image Directly"]
    FileType -->|"Excel"| ExtractStructuredData["extractPagesFromStructuredDataFile()"]
    FileType -->|"Other"| ConvertToPDF["convertFileToPdf()"] --> PDFToImages
    
    ProcessImage --> CleanupImage["cleanupImage()"]
    PDFToImages --> CleanupImage
    
    CleanupImage --> ProcessingMode{{"OperationMode?"}}
    
    ProcessingMode -->|"OCR Mode"| OCR["OCR Processing"]
    ProcessingMode -->|"Extraction Mode"| DataExtraction["Data Extraction"]
    ProcessingMode -->|"Hybrid Mode"| HybridExtraction["Hybrid Extraction"]
    
    OCR --> LLM["LLM API Call"]
    DataExtraction --> LLM
    HybridExtraction --> LLM
    
    LLM --> OutputFormat{{"Output Format?"}}
    OutputFormat -->|"Markdown"| MarkdownOutput["Markdown Result"]
    OutputFormat -->|"JSON"| JSONOutput["Structured Data Result"]
```

Sources: `node-zerox/src/index.ts:45-618`, `node-zerox/src/utils/file.ts`, `node-zerox/src/utils/image.ts`

## Core Components

### 1. Entry Points

The main entry point for both SDKs is the `zerox()` function, which accepts configuration options and returns processed results:

```typescript
// Node.js SDK
const result = await zerox({
  filePath: "path/to/document.pdf",
  credentials: { apiKey: "your-api-key" },
  model: "gpt-4o-mini"
});

// Python SDK (async)
result = await zerox(
  file_path="path/to/document.pdf",
  model="gpt-4o-mini"
)
```

Sources: `node-zerox/src/index.ts:45-618`, `README.md:69-95`

### 2. File Processing

The system handles various file types through a flexible processing pipeline:

| File Type | Processing Method | Implementation |
|-----------|-------------------|----------------|
| PDF | Convert to images | `convertPdfToImages()` |
| Images | Direct processing | `cleanupImage()` |
| Excel | Extract as structured HTML | `extractPagesFromStructuredDataFile()` |
| Other formats | Convert to PDF first | `convertFileToPdf()` |

Sources: `node-zerox/src/utils/file.ts:122-199`, `node-zerox/src/index.ts:165-210`

### 3. LLM Provider Integration

Zerox implements a provider-agnostic architecture through a common interface:

```mermaid
graph TD
    subgraph "Core System"
        ModelFactory["createModel()\n(node-zerox/src/index.ts)"]
        ModelInterface["ModelInterface\n(node-zerox/src/types.ts)"]
    end
    
    ModelFactory -->|"creates"| ProviderModels["Provider-specific Models"]
    
    subgraph "Provider Implementations"
        OpenAIModel["OpenAIModel"]
        AzureModel["AzureModel"]
        BedrockModel["BedrockModel"]
        GoogleModel["GoogleModel"]
    end
    
    ProviderModels --- OpenAIModel
    ProviderModels --- AzureModel
    ProviderModels --- BedrockModel
    ProviderModels --- GoogleModel
    
    OpenAIModel -->|"implements"| ModelInterface
    AzureModel -->|"implements"| ModelInterface
    BedrockModel -->|"implements"| ModelInterface
    GoogleModel -->|"implements"| ModelInterface
    
    OpenAIModel -->|"calls"| OpenAIAPI["OpenAI API"]
    AzureModel -->|"calls"| AzureAPI["Azure OpenAI API"]
    BedrockModel -->|"calls"| BedrockAPI["AWS Bedrock API"]
    GoogleModel -->|"calls"| GoogleAPI["Google Gemini API"]
    
    subgraph "Python Integration"
        PyZerox["PyZerox"]
        LiteLLMLib["LiteLLM Library"]
    end
    
    PyZerox -->|"uses"| LiteLLMLib
    LiteLLMLib -->|"abstracts"| APIServices["All LLM APIs"]
    
    APIServices --- OpenAIAPI
    APIServices --- AzureAPI
    APIServices --- BedrockAPI
    APIServices --- GoogleAPI
```

Sources: `node-zerox/src/index.ts:244-249`, `node-zerox/src/types.ts:250-255`, `README.md:208-280`

## Key Features

### 1. OCR Processing Modes

Zerox provides two processing modes for OCR:

- **Concurrent Processing** (default): Processes pages in parallel for faster completion
- **Format Maintenance**: Processes pages sequentially, passing prior page context to maintain consistent formatting across pages

Sources: `node-zerox/src/index.ts:338-358`, `README.md:135-142`

### 2. Structured Data Extraction

The system can extract data according to predefined JSON schemas:

- Full-document extraction
- Per-page extraction using the `extractPerPage` option
- Hybrid extraction combining both image and text data

Sources: `node-zerox/src/index.ts:366-533`, `README.md:196-204`

### 3. Multi-provider Support

Zerox supports multiple LLM providers with their respective models:

| Provider | Models | Configuration |
|----------|--------|---------------|
| OpenAI | GPT-4o, GPT-4o-mini, GPT-4.1, GPT-4.1-mini | `modelProvider: ModelProvider.OPENAI` |
| Azure OpenAI | Same as OpenAI | `modelProvider: ModelProvider.AZURE` |
| AWS Bedrock | Claude 3 Haiku, Sonnet, Opus | `modelProvider: ModelProvider.BEDROCK` |
| Google | Gemini 1.5/2.0 models | `modelProvider: ModelProvider.GOOGLE` |

Sources: `node-zerox/src/types.ts:81-109`, `README.md:208-280`

### 4. Supported File Types

Zerox can process a wide range of document formats:

- Images (PNG, JPG, JPEG, HEIC)
- PDF documents
- Office documents (DOC, DOCX, XLS, XLSX, PPT, PPTX)
- Text formats (TXT, RTF, HTML)

The system uses GraphicsMagick, Ghostscript, LibreOffice, and Poppler for document conversion.

Sources: `node-zerox/scripts/install-dependencies.js`, `README.md:485-513`

## System Requirements

Zerox requires several external dependencies, which are automatically installed during package setup:

- **GraphicsMagick**: For image manipulation
- **Ghostscript**: For PDF processing
- **LibreOffice**: For document format conversion
- **Poppler**: Additional PDF utilities

The Node.js SDK also requires platform-specific dependencies:
- On Linux: `apt-get install ghostscript graphicsmagick libreoffice poppler-utils`
- On macOS: `brew install ghostscript graphicsmagick libreoffice poppler`

Sources: `node-zerox/scripts/install-dependencies.js:28-106`, `README.md:59-67`

## Conclusion

Zerox provides a comprehensive solution for document OCR and data extraction using vision-capable LLMs. Its flexible architecture supports various document formats and LLM providers, making it suitable for a wide range of document processing applications.

For more specific implementation details and advanced features, please refer to the sections on [Document Processing Pipeline](#2.1), [LLM Provider Integration](#2.2), [Node.js SDK](#3), [Python SDK](#4), and [Structured Data Extraction](#5).

---

# Page: Architecture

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

# Page: Document Processing Pipeline

# Document Processing Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [node-zerox/scripts/install-dependencies.js](node-zerox/scripts/install-dependencies.js)
- [node-zerox/src/constants.ts](node-zerox/src/constants.ts)
- [node-zerox/src/index.ts](node-zerox/src/index.ts)
- [node-zerox/src/types.ts](node-zerox/src/types.ts)
- [node-zerox/src/utils/common.ts](node-zerox/src/utils/common.ts)
- [node-zerox/src/utils/file.ts](node-zerox/src/utils/file.ts)
- [node-zerox/src/utils/image.ts](node-zerox/src/utils/image.ts)
- [package-lock.json](package-lock.json)
- [package.json](package.json)
- [py_zerox/pyzerox/constants/prompts.py](py_zerox/pyzerox/constants/prompts.py)

</details>



This page details the document processing pipeline of the Zerox system, covering how files are processed from initial input through various transformation stages to either OCR (Optical Character Recognition) or structured data extraction. For information about model provider integration, see [LLM Provider Integration](#2.2).

## Overview

The Document Processing Pipeline is a core component of Zerox that handles the intake, processing, and extraction of information from various document formats. The pipeline is designed to support multiple input file types, processing modes, and output formats to meet diverse document processing needs.

```mermaid
flowchart TD
    Input["Input Document"] --> FileDownload["Download File"]
    FileDownload --> FileType{"File Type?"}
    
    FileType -->|"PDF"| PDFToImages["Convert PDF to Images"]
    FileType -->|"Image"| ProcessImage["Process Image Directly"]
    FileType -->|"Excel"| ExtractStructuredData["Extract Structured Data"]
    FileType -->|"Other"| ConvertToPDF["Convert to PDF"] --> PDFToImages
    
    ProcessImage --> CleanupImage["Cleanup Image"]
    PDFToImages --> CleanupImage
    
    CleanupImage --> ProcessingMode{"Processing Mode?"}
    
    ProcessingMode -->|"OCR Mode"| OCR["OCR Processing"]
    ProcessingMode -->|"Extraction Mode"| DataExtraction["Data Extraction"]
    ProcessingMode -->|"Hybrid Mode"| HybridExtraction["Hybrid Extraction"]
    
    OCR --> LLM["LLM API Call"]
    DataExtraction --> LLM
    HybridExtraction --> LLM
    
    LLM --> OutputFormat{"Output Format?"}
    OutputFormat -->|"Markdown"| MarkdownOutput["Markdown Result"]
    OutputFormat -->|"JSON"| JSONOutput["Structured Data Result"]
```

Sources: [node-zerox/src/index.ts:45-618](), [node-zerox/src/utils/file.ts:32-368]()

## File Intake and Conversion

The pipeline starts with file intake, where documents are either downloaded from a URL or accessed from a local path.

### File Download and Type Detection

All document processing begins with the `downloadFile` function, which handles both local file paths and remote URLs. The function determines the file type based on MIME type or file extension.

```mermaid
flowchart TD
    start["Start"] --> isURL{"Is URL?"}
    
    isURL -->|"Yes"| downloadURL["Download from URL"]
    isURL -->|"No"| copyLocal["Copy local file"]
    
    downloadURL --> detectMime["Detect MIME type"]
    copyLocal --> detectMime
    
    detectMime --> getExtension["Get file extension"]
    getExtension --> returnPath["Return file path and extension"]
```

Sources: [node-zerox/src/utils/file.ts:32-86](), [node-zerox/src/index.ts:149-155]()

### File Type Processing

Based on the file type, the pipeline processes documents differently:

1. **Structured Data Files** (Excel): Directly extract content without image conversion
2. **Images** (PNG, JPG, JPEG): Process directly
3. **HEIC Images**: Convert to JPEG first
4. **PDF**: Convert to images for processing
5. **Other Formats**: Convert to PDF first, then to images

```mermaid
flowchart TD
    Input["Input Document"] --> checkStructured{"isStructuredDataFile()?"}
    
    checkStructured -->|"Yes (Excel)"| extractData["extractPagesFromStructuredDataFile()"]
    checkStructured -->|"No"| checkType{"File Type?"}
    
    checkType -->|"PDF"| checkCFB{"checkIsCFBFile()?"}
    checkType -->|"PNG/JPG/JPEG"| directProcess["Process Directly"]
    checkType -->|"HEIC"| convertHEIC["convertHeicToJpeg()"]
    checkType -->|"Other"| convertToPDF["convertFileToPdf()"]
    
    checkCFB -->|"Yes"| convertToPDF
    checkCFB -->|"No"| pdfToImages["convertPdfToImages()"]
    
    convertToPDF --> pdfToImages
    convertHEIC --> directProcess
    
    extractData --> outputPages["Pages with Content"]
    directProcess --> imageProcessing["Image Processing"]
    pdfToImages --> imageProcessing
```

Sources: [node-zerox/src/index.ts:165-210](), [node-zerox/src/utils/file.ts:87-203]()

## Image Processing and Optimization

Before sending images to LLMs, the pipeline performs several optimization steps to improve OCR accuracy.

### Image Cleanup

The `cleanupImage` function applies various transformations to optimize images:

1. **Edge Trimming**: Removes excess white space around content
2. **Orientation Correction**: Uses Tesseract to determine optimal image orientation
3. **Image Splitting**: Splits tall images into multiple parts for better processing

```mermaid
flowchart TD
    imageBuffer["Image Buffer"] --> cleanupImage["cleanupImage()"]
    
    cleanupImage --> trimEdges{"trimEdges?"}
    
    trimEdges -->|"Yes"| doTrim["sharp().trim()"]
    trimEdges -->|"No"| skipTrim["Skip Trimming"]
    
    doTrim --> correctOrientation{"correctOrientation?"}
    skipTrim --> correctOrientation
    
    correctOrientation -->|"Yes"| determineRotation["determineOptimalRotation()"]
    correctOrientation -->|"No"| skipRotation["Skip Rotation"]
    
    determineRotation --> rotateImage["Rotate Image"]
    rotateImage --> splitImage["splitTallImage()"]
    skipRotation --> splitImage
    
    splitImage --> checkAspectRatio{"Aspect Ratio > THRESHOLD?"}
    checkAspectRatio -->|"Yes"| splitTall["Split into Multiple Images"]
    checkAspectRatio -->|"No"| returnSingle["Return Single Image"]
    
    splitTall --> returnBuffers["Return Array of Buffers"]
    returnSingle --> returnBuffers
```

Sources: [node-zerox/src/utils/image.ts:17-232](), [node-zerox/src/index.ts:258-263]()

### Image Compression

For large images, the pipeline can compress them to optimize processing speed and meet size limitations of LLM APIs:

```mermaid
flowchart TD
    start["Large Image"] --> checkSize{"Size > maxImageSize?"}
    
    checkSize -->|"Yes"| compress["compressImage()"]
    checkSize -->|"No"| skip["Skip Compression"]
    
    compress --> quality["Set Initial Quality (90)"]
    quality --> compressLoop["Compress with sharp()"]
    
    compressLoop --> checkCompressed{"Size < Target?"}
    checkCompressed -->|"No"| reduceQuality["Reduce Quality"] --> compressLoop
    checkCompressed -->|"Yes"| returnCompressed["Return Compressed Image"]
    
    skip --> returnOriginal["Return Original Image"]
```

Sources: [node-zerox/src/utils/image.ts:78-114](), [node-zerox/src/index.ts:212-232]()

## Processing Modes

The Zerox pipeline supports three distinct processing modes, each suitable for different use cases:

### OCR Mode

Converts document images to markdown text, maintaining formatting and structure:

```mermaid
flowchart LR
    images["Document Images"] --> cleanup["cleanupImage()"]
    cleanup --> modelInstance["LLM Model Instance"]
    modelInstance --> getCompletion["getCompletion(OperationMode.OCR)"]
    getCompletion --> processResponse["CompletionProcessor.process()"]
    processResponse --> markdownOutput["Markdown Output"]
```

Sources: [node-zerox/src/index.ts:251-358]()

### Extraction Mode

Extracts structured data according to a provided JSON schema:

```mermaid
flowchart LR
    input["Document or Images"] --> schema["JSON Schema"]
    schema --> splitSchema["splitSchema()"]
    splitSchema --> extractionModel["LLM Model Instance"]
    extractionModel --> getCompletion["getCompletion(OperationMode.EXTRACTION)"]
    getCompletion --> processResponse["CompletionProcessor.process()"]
    processResponse --> structuredData["Structured JSON Data"]
```

Sources: [node-zerox/src/index.ts:366-534]()

### Hybrid Mode

Combines both image data and OCR text to improve extraction accuracy:

```mermaid
flowchart LR
    images["Document Images"] --> ocrProcess["OCR Processing"]
    ocrProcess --> textContent["Extracted Text"]
    
    images --> hybridInput["Create Hybrid Input"]
    textContent --> hybridInput
    
    hybridInput --> extractionModel["LLM Model Instance"]
    extractionModel --> getCompletion["getCompletion(OperationMode.EXTRACTION)"]
    getCompletion --> structuredData["Structured JSON Data"]
```

Sources: [node-zerox/src/index.ts:438-467]()

## Schema-Based Extraction

The pipeline supports two approaches to schema-based extraction:

### Per-Page Extraction

Extracts specified fields from each page individually, useful for documents with repeating structures:

```mermaid
flowchart TD
    schema["Schema Definition"] --> splitSchema["splitSchema()"]
    splitSchema --> perPageSchema["Per-Page Schema"]
    
    perPageSchema --> processEachPage["Process Each Page Individually"]
    processEachPage --> combineResults["Combine Results"] --> finalOutput["Final Output"]
```

Sources: [node-zerox/src/utils/common.ts:85-121](), [node-zerox/src/index.ts:437-453]()

### Full-Document Extraction

Processes the entire document at once to extract data that spans multiple pages:

```mermaid
flowchart TD
    schema["Schema Definition"] --> splitSchema["splitSchema()"]
    splitSchema --> fullDocSchema["Full Document Schema"]
    
    fullDocSchema --> combinePages["Combine All Pages"]
    combinePages --> processFullDoc["Process Entire Document"]
    processFullDoc --> finalOutput["Final Output"]
```

Sources: [node-zerox/src/utils/common.ts:85-121](), [node-zerox/src/index.ts:454-517]()

## Code Integration Architecture

This diagram shows how the different components of the Zerox codebase interact within the document processing pipeline:

```mermaid
flowchart TD
    Client["Client Application"] -->|"Calls"| zeroxFunction["zerox() Function"]
    
    zeroxFunction -->|"Downloads"| downloadFile["downloadFile()"]
    zeroxFunction -->|"Checks"| isStructured["isStructuredDataFile()"]
    
    downloadFile --> localPath["Local File Path"]
    
    isStructured -->|"True"| extractStructured["extractPagesFromStructuredDataFile()"]
    isStructured -->|"False"| fileTypeCheck{"File Type?"}
    
    fileTypeCheck -->|"PDF"| pdfToImages["convertPdfToImages()"]
    fileTypeCheck -->|"Image"| directImage["Direct Image Processing"]
    fileTypeCheck -->|"Other"| convertToPdf["convertFileToPdf()"]
    
    convertToPdf --> pdfToImages
    
    pdfToImages --> imageCleanup["cleanupImage()"]
    directImage --> imageCleanup
    
    imageCleanup --> processMode{"Processing Mode?"}
    
    processMode -->|"OCR"| modelOCR["model.getCompletion(OperationMode.OCR)"]
    processMode -->|"Extraction"| schema["splitSchema()"]
    processMode -->|"Hybrid"| hybridInput["Combine Text and Images"]
    
    schema --> modelExtract["model.getCompletion(OperationMode.EXTRACTION)"]
    hybridInput --> modelExtract
    
    extractStructured --> returnPages["Pages with Content"]
    modelOCR --> completionProcess["CompletionProcessor.process()"]
    modelExtract --> extractionProcess["CompletionProcessor.process()"]
    
    completionProcess --> returnResult["Return ZeroxOutput"]
    extractionProcess --> returnResult
    returnPages --> returnResult
```

Sources: [node-zerox/src/index.ts:45-618](), [node-zerox/src/types.ts:4-274]()

## Processing Flow

This sequence diagram illustrates the processing flow from client request to final output:

```mermaid
sequenceDiagram
    participant Client as "Client"
    participant Zerox as "zerox()"
    participant FileUtils as "File Utilities"
    participant ImageUtils as "Image Utilities"
    participant ModelInterface as "LLM Model Interface"
    
    Client->>Zerox: Call with ZeroxArgs
    Zerox->>FileUtils: downloadFile()
    FileUtils-->>Zerox: Return local file path
    
    alt Structured Data File
        Zerox->>FileUtils: extractPagesFromStructuredDataFile()
        FileUtils-->>Zerox: Return pages with content
    else PDF or convertible to PDF
        Zerox->>FileUtils: convertPdfToImages()
        FileUtils-->>Zerox: Return image paths
        Zerox->>ImageUtils: cleanupImage() for each image
        ImageUtils-->>Zerox: Return processed image buffers
    else Image file
        Zerox->>ImageUtils: cleanupImage()
        ImageUtils-->>Zerox: Return processed image buffer
    end
    
    alt OCR Mode
        Zerox->>ModelInterface: getCompletion(OperationMode.OCR)
        ModelInterface-->>Zerox: Return markdown content
    else Extraction Mode
        Zerox->>Zerox: splitSchema()
        Zerox->>ModelInterface: getCompletion(OperationMode.EXTRACTION)
        ModelInterface-->>Zerox: Return extracted data
    end
    
    Zerox-->>Client: Return ZeroxOutput
```

Sources: [node-zerox/src/index.ts:45-618]()

## Configuration Options

The document processing pipeline can be configured with numerous options, including:

| Parameter | Type | Description |
|-----------|------|-------------|
| `filePath` | string | Path to the document file (local or URL) |
| `cleanup` | boolean | Whether to clean up temporary files after processing |
| `correctOrientation` | boolean | Whether to detect and correct image orientation |
| `trimEdges` | boolean | Whether to trim excess white space from images |
| `extractOnly` | boolean | Skip OCR and only perform extraction |
| `directImageExtraction` | boolean | Pass images directly to LLMs without OCR |
| `enableHybridExtraction` | boolean | Use both image and OCR text for extraction |
| `schema` | object | JSON schema for structured data extraction |
| `extractPerPage` | string[] | Fields to extract per page rather than full document |
| `maintainFormat` | boolean | Maintain consistent formatting across pages |
| `maxImageSize` | number | Maximum image size in MB before compression |

Sources: [node-zerox/src/types.ts:4-42]()

## Dependencies and External Tools

The document processing pipeline relies on several external tools and libraries:

```mermaid
flowchart TD
    zerox["Zerox Pipeline"] --> pdf2pic["pdf2pic"]
    zerox --> poppler["Poppler"]
    zerox --> tesseract["Tesseract.js"]
    zerox --> sharp["Sharp"]
    zerox --> libreoffice["LibreOffice"]
    zerox --> xlsx["xlsx"]
    
    pdf2pic -->|"PDF to Image"| ImageProcessing["Image Processing"]
    poppler -->|"PDF Info/Conversion"| ImageProcessing
    tesseract -->|"Orientation Detection"| ImageProcessing
    sharp -->|"Image Manipulation"| ImageProcessing
    libreoffice -->|"Document Conversion"| DocumentConversion["Document Conversion"]
    xlsx -->|"Excel Processing"| StructuredDataProcessing["Structured Data Processing"]
```

Sources: [node-zerox/scripts/install-dependencies.js:1-110](), [package.json:16-36]()

## Error Handling

The pipeline includes robust error handling with two primary modes:

1. **IGNORE mode**: Processes continue with errors logged (default)
2. **THROW mode**: Errors are thrown immediately, stopping processing

Each page processed has a status field indicating success or failure, allowing clients to handle errors appropriately.

Sources: [node-zerox/src/index.ts:321-333](), [node-zerox/src/types.ts:169-172]()

---

# Page: LLM Provider Integration

# LLM Provider Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [node-zerox/src/models/azure.ts](node-zerox/src/models/azure.ts)
- [node-zerox/src/models/bedrock.ts](node-zerox/src/models/bedrock.ts)
- [node-zerox/src/models/google.ts](node-zerox/src/models/google.ts)
- [node-zerox/src/models/index.ts](node-zerox/src/models/index.ts)
- [node-zerox/src/models/openAI.ts](node-zerox/src/models/openAI.ts)
- [node-zerox/src/utils/index.ts](node-zerox/src/utils/index.ts)
- [node-zerox/src/utils/model.ts](node-zerox/src/utils/model.ts)
- [node-zerox/src/utils/tesseract.ts](node-zerox/src/utils/tesseract.ts)

</details>



This document details how Zerox integrates with various Large Language Model (LLM) providers, enabling document OCR and structured data extraction across multiple vision-capable AI models. The integration architecture allows Zerox to support OpenAI, Azure OpenAI, AWS Bedrock, and Google Gemini models through a unified interface.

For information on using the model integrations with the Node.js SDK, see [Node.js SDK](#3). For Python SDK integration, see [Python SDK](#4) and [Using LiteLLM Integration](#4.2).

## Provider Integration Architecture

Zerox implements a provider-agnostic architecture that abstracts away the differences between LLM providers while maintaining their unique capabilities. This design follows a factory pattern with a common interface that all model implementations adhere to.

### Model Interface Hierarchy

```mermaid
classDiagram
    class "ModelInterface" {
        <<interface>>
        +getCompletion(mode, params): Promise~Response~
    }
    
    class "createModel()" {
        <<factory function>>
        +createModel(args): ModelInterface
    }
    
    class "OpenAIModel" {
        -apiKey: string
        -model: string
        -llmParams?: Partial~OpenAILLMParams~
        +constructor(credentials, model, llmParams?)
        +getCompletion(mode, params): Promise~Response~
        -handleOCR(params): Promise~CompletionResponse~
        -handleExtraction(params): Promise~ExtractionResponse~
        -createMessageContent(args): Promise~any~
    }
    
    class "AzureModel" {
        -client: AzureOpenAI
        -llmParams?: Partial~AzureLLMParams~
        +constructor(credentials, model, llmParams?)
        +getCompletion(mode, params): Promise~Response~
        -handleOCR(params): Promise~CompletionResponse~
        -handleExtraction(params): Promise~ExtractionResponse~
        -createMessageContent(args): Promise~any~
    }
    
    class "BedrockModel" {
        -client: BedrockRuntimeClient
        -model: string
        -llmParams?: Partial~BedrockLLMParams~
        +constructor(credentials, model, llmParams?)
        +getCompletion(mode, params): Promise~Response~
        -handleOCR(params): Promise~CompletionResponse~
        -handleExtraction(params): Promise~ExtractionResponse~
        -createMessageContent(args): Promise~any~
    }
    
    class "GoogleModel" {
        -client: GoogleGenerativeAI
        -model: string
        -llmParams?: Partial~GoogleLLMParams~
        +constructor(credentials, model, llmParams?)
        +getCompletion(mode, params): Promise~Response~
        -handleOCR(params): Promise~CompletionResponse~
        -handleExtraction(params): Promise~ExtractionResponse~
        -createMessageContent(args): Promise~any~
    }
    
    "ModelInterface" <|.. "OpenAIModel" : implements
    "ModelInterface" <|.. "AzureModel" : implements
    "ModelInterface" <|.. "BedrockModel" : implements
    "ModelInterface" <|.. "GoogleModel" : implements
    "createModel()" --> "ModelInterface" : returns
```

Sources:
- [node-zerox/src/models/index.ts:48-80]()
- [node-zerox/src/models/openAI.ts:22-36]()
- [node-zerox/src/models/azure.ts:22-38]()
- [node-zerox/src/models/bedrock.ts:25-47]()
- [node-zerox/src/models/google.ts:21-34]()

## Model Creation Process

The model creation process follows these steps:

1. The client provides credentials, model name, and provider information
2. The `createModel` factory function validates the credentials for the specified provider
3. The factory instantiates the appropriate model class with validated parameters
4. The model is ready to process requests through the common interface

```mermaid
flowchart TD
    A["Client Code"] -->|"Calls with credentials, model name, provider"| B["createModel()"]
    B -->|"Validates parameters"| C{"Provider Type?"}
    C -->|"OpenAI"| D["new OpenAIModel()"]
    C -->|"Azure"| E["new AzureModel()"]
    C -->|"Bedrock"| F["new BedrockModel()"]
    C -->|"Google"| G["new GoogleModel()"]
    D --> H["Returns ModelInterface implementation"]
    E --> H
    F --> H
    G --> H
    H -->|"Used for document processing"| I["getCompletion()"]
```

Sources:
- [node-zerox/src/models/index.ts:48-80]()
- [node-zerox/src/utils/model.ts:92-119]()

## Provider Authentication Requirements

Each provider requires specific credentials:

| Provider | Required Credentials | SDK Client |
|----------|---------------------|------------|
| OpenAI   | `apiKey`            | Custom Axios implementation |
| Azure    | `apiKey`, `endpoint` | AzureOpenAI |
| AWS Bedrock | `region`, optional `accessKeyId`, `secretAccessKey`, `sessionToken` | BedrockRuntimeClient |
| Google   | `apiKey`            | GoogleGenerativeAI |

The factory function uses type guards to validate that the correct credentials are provided for each provider:

```typescript
// Sample of credential validation
const isAzureCredentials = (
  credentials: any
): credentials is AzureCredentials => {
  return (
    credentials &&
    typeof credentials.endpoint === "string" &&
    typeof credentials.apiKey === "string"
  );
};
```

Sources:
- [node-zerox/src/models/index.ts:17-46]()
- [node-zerox/src/models/openAI.ts:26-35]()
- [node-zerox/src/models/azure.ts:26-37]()
- [node-zerox/src/models/bedrock.ts:30-46]()
- [node-zerox/src/models/google.ts:26-33]()

## Common Interface Implementation

All model implementations follow the same interface with two primary operation modes:

1. **OCR Mode**: Converts document images to text with formatting preserved
2. **Extraction Mode**: Extracts structured data from documents according to a specified schema

```mermaid
sequenceDiagram
    participant Client
    participant ModelInterface
    participant ProviderImplementation
    participant LLMService as "External LLM Service"
    
    Client->>ModelInterface: getCompletion(mode, params)
    ModelInterface->>ProviderImplementation: handleOCR() or handleExtraction()
    ProviderImplementation->>ProviderImplementation: createMessageContent()
    ProviderImplementation->>LLMService: Send provider-specific request
    LLMService-->>ProviderImplementation: Response
    ProviderImplementation-->>ModelInterface: Formatted response
    ModelInterface-->>Client: StandardizedResponse
```

Sources:
- [node-zerox/src/models/openAI.ts:37-53]()
- [node-zerox/src/models/azure.ts:40-56]()
- [node-zerox/src/models/bedrock.ts:49-65]()
- [node-zerox/src/models/google.ts:36-52]()

## Provider-Specific Request Formatting

Each provider requires different formatting for inputs, particularly for image processing:

### Image Handling Comparison

| Provider | Image Format | Client Library | Unique Features |
|----------|-------------|----------------|----------------|
| OpenAI   | Base64-encoded with data URL prefix | Axios direct API calls | Uses `image_url` format |
| Azure    | Base64-encoded with data URL prefix | AzureOpenAI SDK | Same format as OpenAI |
| AWS Bedrock | Base64-encoded without URL prefix | AWS SDK | Uses Anthropic's Claude model format |
| Google   | Base64-encoded without URL prefix | Google Generative AI SDK | Uses `inlineData` format |

Each model implementation includes a private `createMessageContent` method that handles the provider-specific formatting of text and images:

```typescript
// Example from Google's implementation
private async createMessageContent({
  input,
  options,
}: MessageContentArgs): Promise<any> {
  // Process images into Google's expected format
  // ...
  return [...images, { text }];
}
```

Sources:
- [node-zerox/src/models/openAI.ts:55-91]()
- [node-zerox/src/models/azure.ts:58-94]()
- [node-zerox/src/models/bedrock.ts:67-105]()
- [node-zerox/src/models/google.ts:54-90]()

## OCR Implementation

Each provider handles OCR (converting document images to text) with slight variations:

```mermaid
flowchart LR
    subgraph "Common Process Flow"
        A["Create system prompt"] --> B["Add consistency context if needed"]
        B --> C["Process images"]
        C --> D["Call LLM API"]
        D --> E["Process response"]
    end
    
    subgraph "Provider Differences"
        O["OpenAI/Azure: Uses chat completions API"]
        G["Google: Uses generateContent API"]
        B["Bedrock: Uses InvokeModelCommand with Anthropic format"]
    end
```

All providers follow a similar pattern for OCR but with provider-specific API calls:

1. Set up system prompt (default or custom)
2. Add consistency context if maintaining format across pages
3. Process and add images to the request
4. Call provider API
5. Format response with token usage information

Sources:
- [node-zerox/src/models/openAI.ts:93-157]()
- [node-zerox/src/models/azure.ts:96-149]()
- [node-zerox/src/models/bedrock.ts:107-165]()
- [node-zerox/src/models/google.ts:92-139]()

## Structured Data Extraction Implementation

For schema-based extraction, each provider implementation:

1. Formats the schema for the provider's expected format
2. Creates a prompt for extraction
3. Processes input (text and/or images)
4. Calls the provider's API with the appropriate parameters
5. Parses and returns the structured data

```mermaid
flowchart TD
    A["Extract JSON Function"] --> B{"Provider Type"}
    
    B -->|"OpenAI/Azure"| C["Use response_format with json_schema"]
    B -->|"Google"| D["Use generationConfig with responseSchema"]
    B -->|"Bedrock"| E["Use tools with input_schema"]
    
    C --> F["Process Response"]
    D --> F
    E --> F
    
    F --> G["Return Structured Data"]
```

Each provider has a different approach to specifying schema-based extraction:

- **OpenAI/Azure**: Uses `response_format.json_schema`
- **Google**: Uses `generationConfig.responseSchema`
- **AWS Bedrock**: Uses a `tools` array with `input_schema`

Sources:
- [node-zerox/src/models/openAI.ts:159-215]()
- [node-zerox/src/models/azure.ts:151-196]()
- [node-zerox/src/models/bedrock.ts:167-219]()
- [node-zerox/src/models/google.ts:141-180]()

## LLM Parameters Configuration

Each provider supports different configuration parameters for controlling the LLM generation process. The system includes validation and default values for each provider:

```typescript
const providerDefaultParams: Record<ModelProvider | string, LLMParams> = {
  [ModelProvider.AZURE]: {
    frequencyPenalty: 0,
    logprobs: false,
    maxTokens: 4000,
    presencePenalty: 0,
    temperature: 0,
    topP: 1,
  },
  [ModelProvider.BEDROCK]: {
    maxTokens: 4000,
    temperature: 0,
    topP: 1,
  },
  [ModelProvider.GOOGLE]: {
    frequencyPenalty: 0,
    maxOutputTokens: 4000,
    presencePenalty: 0,
    temperature: 0,
    topP: 1,
  },
  [ModelProvider.OPENAI]: {
    frequencyPenalty: 0,
    logprobs: false,
    maxTokens: 4000,
    presencePenalty: 0,
    temperature: 0,
    topP: 1,
  },
};
```

The `validateLLMParams` function validates user-provided parameters against the allowed parameters for each provider.

Sources:
- [node-zerox/src/utils/model.ts:61-89]()
- [node-zerox/src/utils/model.ts:92-119]()

## Response Processing

All provider implementations return a standardized response format that is processed by the `CompletionProcessor` class:

- For OCR mode: `CompletionResponse` with content, input tokens, and output tokens
- For extraction mode: `ExtractionResponse` with extracted data, input tokens, and output tokens

```typescript
// Example of response processing
static process<T extends OperationMode>(
  mode: T,
  response: CompletionResponse | ExtractionResponse
): T extends OperationMode.EXTRACTION
  ? ProcessedExtractionResponse
  : ProcessedCompletionResponse {
  // Process and format response based on operation mode
}
```

Sources:
- [node-zerox/src/utils/model.ts:26-59]()

## Provider-Specific Error Handling

Each provider implementation includes error handling for API-specific errors:

```typescript
try {
  // Provider-specific API call
} catch (err) {
  console.error("Error in Provider completion", err);
  throw err;
}
```

This generic error handling allows clients to handle provider-specific errors in a consistent way.

Sources:
- [node-zerox/src/models/openAI.ts:153-156]()
- [node-zerox/src/models/azure.ts:145-148]()
- [node-zerox/src/models/bedrock.ts:161-164]()
- [node-zerox/src/models/google.ts:135-138]()

## Key Integration Considerations

When integrating with different LLM providers, the following considerations are addressed:

1. **Authentication**: Each provider has different authentication requirements
2. **Image Processing**: Different providers have different image formatting requirements
3. **Request Structure**: Each provider has a unique API structure
4. **Schema Support**: Different approaches to schema-based extraction
5. **Parameter Support**: Different sets of available parameters
6. **Response Format**: Different response structures that need to be standardized

The provider integration architecture ensures that these differences are abstracted away from the client code, allowing for a consistent interface regardless of the provider being used.

---

# Page: Node.js SDK

# Node.js SDK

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



The Node.js SDK is Zerox's JavaScript implementation for document OCR and structured data extraction. This SDK processes documents like PDFs, images, and office files using vision-capable Large Language Models (LLMs) to generate markdown representations or extract structured data according to user-defined schemas.

For information about the Python implementation, see [Python SDK](#4).

## Installation and Dependencies

```bash
npm install zerox
```

The SDK requires several system dependencies for document processing:

```bash
# On Linux
sudo apt-get update
sudo apt-get install -y graphicsmagick ghostscript libreoffice poppler-utils
```

The package includes a postinstall script that attempts to automatically install these dependencies where possible.

Sources: [node-zerox/scripts/install-dependencies.js:1-109](), [package.json:8-12]()

## Architecture Overview

The Node.js SDK is built around the main `zerox` function which orchestrates the entire document processing pipeline, from file handling to model integration and result processing.

```mermaid
flowchart TD
    subgraph "Client Application"
        ClientApp["Application Code"]
    end

    subgraph "Zerox Node.js SDK"
        ZeroxFunction["zerox() function"]
        FileProcessing["File Processing"]
        ImageProcessing["Image Processing"]
        ModelFactory["createModel() Factory"]
        ModelInterface["ModelInterface"]
        ResultProcessing["Result Processing"]
    end

    subgraph "External Services"
        LLMProviders["LLM Providers (OpenAI, Azure, Bedrock, Google)"]
    end

    ClientApp -->|"Calls with config"| ZeroxFunction
    ZeroxFunction -->|"Handles files"| FileProcessing
    FileProcessing -->|"Converts to images"| ImageProcessing
    ZeroxFunction -->|"Creates model"| ModelFactory
    ModelFactory -->|"Instantiates"| ModelInterface
    ModelInterface -->|"Calls APIs"| LLMProviders
    LLMProviders -->|"Returns results"| ModelInterface
    ModelInterface -->|"Provides data"| ResultProcessing
    ImageProcessing -->|"Provides images"| ModelInterface
    ResultProcessing -->|"Returns to client"| ClientApp
```

Sources: [node-zerox/src/index.ts:45-618](), [node-zerox/src/types.ts:4-42]()

## Core Components

### Main Entry Point

The `zerox` function acts as the main entry point, accepting configuration options and returning processed results.

```mermaid
classDiagram
    class "zerox()" {
        +Process document
        +Handle file conversion
        +Manage image processing
        +Coordinate LLM requests
        +Process results
    }
    
    class "ZeroxArgs" {
        +filePath: string
        +credentials: ModelCredentials
        +model?: ModelOptions
        +modelProvider?: ModelProvider
        +schema?: Record~string, unknown~
        +...other options
    }
    
    class "ZeroxOutput" {
        +pages: Page[]
        +extracted: Record~string, unknown~
        +completionTime: number
        +inputTokens: number
        +outputTokens: number
        +summary: Summary
    }
    
    "zerox()" ..> "ZeroxArgs" : accepts
    "zerox()" ..> "ZeroxOutput" : returns
```

Sources: [node-zerox/src/index.ts:45-618](), [node-zerox/src/types.ts:4-53]()

### Document Processing Pipeline

The SDK processes documents through a well-defined sequence of operations:

```mermaid
flowchart TD
    Start["zerox() function call"] --> Download["Download/copy file"]
    Download --> FileType{"Determine file type"}
    
    FileType -->|"Excel/structured data"| StructuredData["Extract structured data directly"]
    FileType -->|"PDF"| PDFToImages["Convert PDF to images"]
    FileType -->|"Image format"| DirectImage["Use image directly"]
    FileType -->|"Other formats"| ConvertToPDF["Convert to PDF"] --> PDFToImages
    
    PDFToImages --> Cleanup["Clean up images"]
    DirectImage --> Cleanup
    
    Cleanup --> ProcessingMode{"Processing mode?"}
    
    ProcessingMode -->|"OCR mode"| OCR["Process with LLM for markdown"]
    ProcessingMode -->|"Extraction mode"| Extract["Extract structured data"]
    ProcessingMode -->|"Hybrid mode"| Hybrid["Hybrid extraction"]
    
    OCR --> Format["Format results"]
    Extract --> Format
    Hybrid --> Format
    StructuredData --> Format
    
    Format --> Return["Return results"]
```

Sources: [node-zerox/src/index.ts:139-198](), [node-zerox/src/utils/file.ts:32-368]()

### Model Integration

The SDK integrates with various LLM providers through a provider-agnostic architecture:

```mermaid
classDiagram
    class "ModelInterface" {
        <<interface>>
        +getCompletion(mode, params): Promise~CompletionResponse~
    }
    
    class "createModel()" {
        +Create appropriate model instance
    }
    
    class "AzureModel" {
        +getCompletion()
    }
    
    class "OpenAIModel" {
        +getCompletion()
    }
    
    class "BedrockModel" {
        +getCompletion()
    }
    
    class "GoogleModel" {
        +getCompletion()
    }
    
    "createModel()" ..> "ModelInterface" : creates
    "ModelInterface" <|.. "OpenAIModel" : implements
    "ModelInterface" <|.. "AzureModel" : implements
    "ModelInterface" <|.. "BedrockModel" : implements
    "ModelInterface" <|.. "GoogleModel" : implements
```

Sources: [node-zerox/src/index.ts:244-249](), [node-zerox/src/types.ts:250-255]()

## Basic Usage

To use the Node.js SDK, import the `zerox` function and call it with your configuration:

```typescript
import { zerox } from "zerox";

// With URL
const result = await zerox({
  filePath: "https://example.com/document.pdf",
  credentials: {
    apiKey: process.env.OPENAI_API_KEY,
  },
});

// With local file
const result = await zerox({
  filePath: "./document.pdf",
  credentials: {
    apiKey: process.env.OPENAI_API_KEY,
  },
});
```

The function returns a promise that resolves to a `ZeroxOutput` object containing the processed pages, any extracted data, and processing metadata.

Sources: [README.md:70-94]()

## Configuration Options

The SDK supports numerous configuration options to customize document processing:

| Option | Type | Default | Description |
|--------|------|---------|-------------|
| `filePath` | `string` | Required | URL or local path to the document |
| `credentials` | `ModelCredentials` | Required | API keys for the LLM provider |
| `model` | `ModelOptions \| string` | `OPENAI_GPT_4O` | LLM model to use |
| `modelProvider` | `ModelProvider \| string` | `OPENAI` | Provider (OPENAI, AZURE, BEDROCK, GOOGLE) |
| `concurrency` | `number` | `10` | Number of pages to process concurrently |
| `maxRetries` | `number` | `1` | Number of retries for failed requests |
| `maintainFormat` | `boolean` | `false` | Maintain consistent formatting across pages |
| `schema` | `Record<string, unknown>` | `undefined` | Schema for structured data extraction |
| `directImageExtraction` | `boolean` | `false` | Skip OCR and extract directly from images |
| `enableHybridExtraction` | `boolean` | `false` | Use both text and images for extraction |
| `extractOnly` | `boolean` | `false` | Only perform extraction, skip OCR |
| `extractPerPage` | `string[]` | `undefined` | Extract specific fields per page |
| `correctOrientation` | `boolean` | `true` | Attempt to correct image orientation |
| `trimEdges` | `boolean` | `true` | Remove excess whitespace from images |
| `pagesToConvertAsImages` | `number \| number[]` | `-1` | Specific pages to process (-1 for all) |
| `maxImageSize` | `number` | `15` | Maximum image size in MB |

For provider-specific credentials:

```typescript
// OpenAI
credentials: {
  apiKey: "your-openai-key"
}

// Azure OpenAI
credentials: {
  apiKey: "your-azure-key",
  endpoint: "your-azure-endpoint"
}

// AWS Bedrock
credentials: {
  accessKeyId: "your-aws-access-key",
  secretAccessKey: "your-aws-secret-key",
  region: "your-aws-region"
}

// Google Gemini
credentials: {
  apiKey: "your-gemini-key"
}
```

Sources: [node-zerox/src/types.ts:4-42](), [README.md:98-132]()

## Supported LLM Models

The SDK supports multiple LLM providers and models:

| Provider | Models |
|----------|--------|
| OpenAI | `gpt-4o`, `gpt-4o-mini`, `gpt-4.1`, `gpt-4.1-mini` |
| Azure OpenAI | Same as OpenAI (using Azure deployment) |
| AWS Bedrock | Claude 3 Haiku, Sonnet, and Opus (various versions) |
| Google | Gemini 1.5 (Flash, Flash-8B, Pro), Gemini 2.0 (Flash, Flash-Lite) |

```typescript
import { zerox, ModelOptions, ModelProvider } from "zerox";

// Using OpenAI
const result = await zerox({
  filePath: "path/to/file.pdf",
  modelProvider: ModelProvider.OPENAI,
  model: ModelOptions.OPENAI_GPT_4O,
  credentials: { apiKey: "your-api-key" }
});

// Using AWS Bedrock
const bedrockResult = await zerox({
  filePath: "path/to/file.pdf",
  modelProvider: ModelProvider.BEDROCK,
  model: ModelOptions.BEDROCK_CLAUDE_3_SONNET_2024_10,
  credentials: {
    accessKeyId: "your-access-key",
    secretAccessKey: "your-secret-key",
    region: "your-region"
  }
});
```

Sources: [node-zerox/src/types.ts:81-102](), [README.md:218-280]()

## Structured Data Extraction

The SDK can extract structured data from documents using a JSON Schema:

```typescript
import { zerox } from "zerox";

const result = await zerox({
  filePath: "path/to/invoice.pdf",
  credentials: { apiKey: "your-api-key" },
  schema: {
    type: "object",
    properties: {
      invoiceNumber: { type: "string" },
      date: { type: "string" },
      amount: { type: "number" },
      vendor: { type: "string" }
    }
  }
});

// Access extracted data
console.log(result.extracted);
```

For per-page extraction:

```typescript
const result = await zerox({
  filePath: "path/to/document.pdf",
  credentials: { apiKey: "your-api-key" },
  schema: {
    type: "object",
    properties: {
      title: { type: "string" },
      content: { type: "string" }
    }
  },
  extractPerPage: ["title"] // Extract title on each page
});
```

Sources: [node-zerox/src/index.ts:366-534](), [README.md:196-204]()

## Advanced Features

### Hybrid Extraction

Hybrid extraction uses both OCR text and the original images for better accuracy:

```typescript
const result = await zerox({
  filePath: "path/to/file.pdf",
  credentials: { apiKey: "your-api-key" },
  enableHybridExtraction: true,
  schema: {
    type: "object",
    properties: {
      // schema properties
    }
  }
});
```

### Direct Image Extraction

Bypass OCR and extract directly from images:

```typescript
const result = await zerox({
  filePath: "path/to/file.pdf",
  credentials: { apiKey: "your-api-key" },
  directImageExtraction: true,
  schema: {
    type: "object",
    properties: {
      // schema properties
    }
  }
});
```

### Format Maintenance

For documents with complex formatting or tables spanning multiple pages:

```typescript
const result = await zerox({
  filePath: "path/to/file.pdf",
  credentials: { apiKey: "your-api-key" },
  maintainFormat: true
});
```

This option processes pages sequentially, passing previous page content as context for the next page.

Sources: [node-zerox/src/index.ts:338-358](), [README.md:135-141]()

## Supported File Types

The SDK supports various document formats, automatically converting them to images for processing:

| Category | Formats |
|----------|---------|
| Documents | PDF, DOC, DOCX, ODT, RTF, TXT, HTML |
| Spreadsheets | XLS, XLSX, ODS, CSV, TSV |
| Presentations | PPT, PPTX, ODP |
| Images | PNG, JPG, JPEG, HEIC |

For non-PDF formats, the SDK uses LibreOffice for conversion to PDF as an intermediate step.

Sources: [README.md:484-513](), [node-zerox/src/utils/file.ts:123-144]()

## Response Format

The `zerox` function returns a structured response:

```typescript
{
  completionTime: 3521, // Processing time in milliseconds
  fileName: 'document_name',
  inputTokens: 12500, // Total input tokens used
  outputTokens: 850, // Total output tokens generated
  pages: [
    {
      page: 1,
      content: '# Document Title\n\nThis is the first page content...',
      contentLength: 450,
      status: 'SUCCESS'
    },
    // More page objects...
  ],
  extracted: {
    // Extracted structured data (if schema provided)
    title: 'Document Title',
    date: '2023-08-15',
    // Other extracted fields...
  },
  summary: {
    totalPages: 5,
    ocr: {
      successful: 5,
      failed: 0
    },
    extracted: {
      successful: 1,
      failed: 0
    }
  }
}
```

Sources: [node-zerox/src/types.ts:44-53](), [README.md:146-193]()

## Error Handling

The SDK provides two error handling modes:

```typescript
import { zerox, ErrorMode } from "zerox";

// Continue processing despite errors in individual pages
const result = await zerox({
  filePath: "path/to/file.pdf",
  credentials: { apiKey: "your-api-key" },
  errorMode: ErrorMode.IGNORE // Default
});

// Stop processing and throw error when encountering issues
const result = await zerox({
  filePath: "path/to/file.pdf",
  credentials: { apiKey: "your-api-key" },
  errorMode: ErrorMode.THROW
});
```

Sources: [node-zerox/src/types.ts:169-172](), [node-zerox/src/index.ts:321-331]()

## Performance Considerations

When using the Node.js SDK, consider:

1. **Image Quality**: Higher DPI images (controlled via `imageDensity`) provide better accuracy but use more tokens
2. **Concurrency**: Higher `concurrency` values process more pages simultaneously but use more system resources
3. **Image Size**: The `maxImageSize` option compresses large images to reduce token usage
4. **Model Selection**: Smaller models (like `gpt-4o-mini`) are faster but may have lower accuracy

For documents with many pages, consider processing specific pages with `pagesToConvertAsImages` to reduce costs.

Sources: [node-zerox/src/index.ts:348-357](), [node-zerox/src/utils/image.ts:78-114]()

---

# Page: Configuration Options

# Configuration Options

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [node-zerox/src/handleWarnings.ts](node-zerox/src/handleWarnings.ts)
- [node-zerox/src/index.ts](node-zerox/src/index.ts)
- [node-zerox/src/types.ts](node-zerox/src/types.ts)
- [node-zerox/src/utils/model.ts](node-zerox/src/utils/model.ts)

</details>



This page details all available configuration options for the Node.js SDK of Zerox, which is a document OCR and extraction system that leverages Large Language Models with vision capabilities. For Python SDK configuration options, please see [Python SDK Configuration Options](#4.1).

Zerox's Node.js SDK provides a wide range of configuration options that control everything from basic file handling to advanced extraction features and model selection. This documentation provides a comprehensive reference for these options.

## Configuration Overview

The Node.js implementation of Zerox accepts configuration through a single options object passed to the `zerox()` function. These options control the behavior of the document processing pipeline, model selection, image processing, and data extraction.

```mermaid
flowchart TD
    subgraph "ZeroxArgs Configuration Categories"
        GC["General Configuration"]
        MC["Model Configuration"]
        IPC["Image Processing Configuration"]
        OCRC["OCR Configuration"]
        EC["Extraction Configuration"]
    end
    
    subgraph "System Components"
        GC --> FileHandling["File Handling"]
        GC --> ErrorHandling["Error Handling"]
        
        MC --> ModelInterface["ModelInterface"]
        
        IPC --> PDFConversion["PDF to Image Conversion"]
        IPC --> ImageProcessing["Image Processing"]
        
        OCRC --> OCRPipeline["OCR Pipeline"]
        
        EC --> ExtractionPipeline["Extraction Pipeline"]
    end
```

Sources: [node-zerox/src/types.ts:4-42](), [node-zerox/src/index.ts:45-78]()

## General Configuration Options

These options control basic behaviors like file handling, concurrency, and error management.

| Option | Type | Default | Description |
|--------|------|---------|-------------|
| `filePath` | `string` | *Required* | Path to the file to process (can be URL or local path) |
| `outputDir` | `string` | `undefined` | Directory to save combined markdown result |
| `tempDir` | `string` | `os.tmpdir()` | Directory for temporary files |
| `cleanup` | `boolean` | `true` | Whether to remove temporary files after processing |
| `concurrency` | `number` | `10` | Number of pages to process concurrently |
| `maxRetries` | `number` | `1` | Number of retries for failed page processing |
| `errorMode` | `ErrorMode` | `ErrorMode.IGNORE` | How to handle errors (`IGNORE` or `THROW`) |

The `concurrency` option controls parallel processing, which can significantly impact performance. When `maintainFormat` is enabled, pages are processed sequentially regardless of this setting.

The `errorMode` option determines whether errors cause the entire process to fail (`THROW`) or allow it to continue with other pages (`IGNORE`).

```mermaid
flowchart LR
    ZeroxFunc["zerox()"] --> Args["ZeroxArgs"]
    Args --> FilePath["filePath
    Local path or URL"]
    Args --> Concurrency["concurrency
    Parallel processing"]
    Args --> ErrorMode["errorMode
    IGNORE or THROW"]
    Args --> MaxRetries["maxRetries
    Retry attempts"]
    Args --> TempDir["tempDir
    Temporary storage"]
    Args --> Cleanup["cleanup
    Remove temp files"]
    
    Concurrency --> ProcessLimit["pLimit(concurrency)"]
    ErrorMode --> ErrorHandling["Error handling logic"]
    TempDir --> TempStorage["Temporary directory"]
    
    ProcessLimit --> ParallelRequests["Parallel LLM requests"]
    ErrorHandling --> RetryLogic["runRetries() function"]
    MaxRetries --> RetryLogic
```

Sources: [node-zerox/src/index.ts:45-78](), [node-zerox/src/index.ts:345-358](), [node-zerox/src/types.ts:4-42](), [node-zerox/src/types.ts:169-172]()

## Model Configuration Options

These options control which Large Language Model is used and how it's configured.

| Option | Type | Default | Description |
|--------|------|---------|-------------|
| `model` | `ModelOptions \| string` | `ModelOptions.OPENAI_GPT_4O` | Model to use |
| `modelProvider` | `ModelProvider \| string` | `ModelProvider.OPENAI` | Provider for the model |
| `credentials` | `ModelCredentials` | `{ apiKey: "" }` | API credentials for the model |
| `openaiAPIKey` | `string` | `""` | OpenAI API key (deprecated, use `credentials`) |
| `llmParams` | `Partial<LLMParams>` | `{}` | Parameters for the LLM |
| `customModelFunction` | `function` | `undefined` | Custom function for model interaction |

The `model` option accepts either a predefined `ModelOptions` enum value or a custom string for any other model. The supported model options include:

### Supported Model Options

```mermaid
flowchart TD
    subgraph "ModelOptions Enum"
        subgraph "OpenAI Models"
            OPENAI_GPT_4O["OPENAI_GPT_4O (default)"]
            OPENAI_GPT_4O_MINI["OPENAI_GPT_4O_MINI"]
            OPENAI_GPT_4_1["OPENAI_GPT_4_1"]
            OPENAI_GPT_4_1_MINI["OPENAI_GPT_4_1_MINI"]
        end
        
        subgraph "Bedrock Claude Models"
            BEDROCK_CLAUDE_3_HAIKU_2024_03["BEDROCK_CLAUDE_3_HAIKU_2024_03"]
            BEDROCK_CLAUDE_3_HAIKU_2024_10["BEDROCK_CLAUDE_3_HAIKU_2024_10"]
            BEDROCK_CLAUDE_3_SONNET_2024_02["BEDROCK_CLAUDE_3_SONNET_2024_02"]
            BEDROCK_CLAUDE_3_SONNET_2024_06["BEDROCK_CLAUDE_3_SONNET_2024_06"]
            BEDROCK_CLAUDE_3_SONNET_2024_10["BEDROCK_CLAUDE_3_SONNET_2024_10"]
            BEDROCK_CLAUDE_3_OPUS_2024_02["BEDROCK_CLAUDE_3_OPUS_2024_02"]
        end
        
        subgraph "Google Gemini Models"
            GOOGLE_GEMINI_1_5_FLASH["GOOGLE_GEMINI_1_5_FLASH"]
            GOOGLE_GEMINI_1_5_FLASH_8B["GOOGLE_GEMINI_1_5_FLASH_8B"]
            GOOGLE_GEMINI_1_5_PRO["GOOGLE_GEMINI_1_5_PRO"]
            GOOGLE_GEMINI_2_FLASH["GOOGLE_GEMINI_2_FLASH"]
            GOOGLE_GEMINI_2_FLASH_LITE["GOOGLE_GEMINI_2_FLASH_LITE"]
        end
    end
```

Sources: [node-zerox/src/types.ts:81-102]()

### Model Provider Options

The `modelProvider` option can be one of the following:

- `ModelProvider.OPENAI` (default): OpenAI API
- `ModelProvider.AZURE`: Azure OpenAI API
- `ModelProvider.BEDROCK`: AWS Bedrock API
- `ModelProvider.GOOGLE`: Google Gemini API

Each provider requires different `credentials`:

| Provider | Required Credentials |
|----------|----------------------|
| `OPENAI` | `{ apiKey: string }` |
| `AZURE` | `{ apiKey: string, endpoint: string }` |
| `BEDROCK` | `{ accessKeyId?: string, secretAccessKey?: string, region: string, sessionToken?: string }` |
| `GOOGLE` | `{ apiKey: string }` |

Sources: [node-zerox/src/types.ts:55-79](), [node-zerox/src/types.ts:104-109]()

### LLM Parameters

Each model provider supports different LLM parameters through the `llmParams` option:

| Parameter | Type | Default | Providers | Description |
|-----------|------|---------|-----------|-------------|
| `temperature` | `number` | `0` | All | Controls randomness (0-2) |
| `topP` | `number` | `1` | All | Controls diversity via nucleus sampling |
| `frequencyPenalty` | `number` | `0` | OpenAI, Azure, Google | Penalizes repeated tokens |
| `presencePenalty` | `number` | `0` | OpenAI, Azure, Google | Penalizes tokens that have already appeared |
| `maxTokens` | `number` | `4000` | OpenAI, Azure, Bedrock | Maximum tokens to generate |
| `maxOutputTokens` | `number` | `4000` | Google | Maximum tokens to generate (Google version) |
| `logprobs` | `boolean` | `false` | OpenAI, Azure | Whether to return logprobs |

Sources: [node-zerox/src/utils/model.ts:61-90](), [node-zerox/src/types.ts:199-229]()

## Image Processing Configuration Options

These options control how documents are converted to images and how those images are processed.

| Option | Type | Default | Description |
|--------|------|---------|-------------|
| `correctOrientation` | `boolean` | `true` | Whether to detect and correct image orientation |
| `trimEdges` | `boolean` | `true` | Whether to trim image edges |
| `imageDensity` | `number` | `undefined` | DPI for PDF to image conversion |
| `imageHeight` | `number` | `undefined` | Maximum height for converted images |
| `maxImageSize` | `number` | `15` | Maximum image size in MB (for compression) |
| `maxTesseractWorkers` | `number` | `-1` | Maximum number of Tesseract OCR workers |
| `pagesToConvertAsImages` | `number \| number[]` | `-1` | Specific pages to convert (all pages if -1) |

The `correctOrientation` and `trimEdges` options help improve image quality for better OCR results. When `correctOrientation` is enabled, Zerox uses Tesseract OCR to detect and correct the orientation of document images.

The `maxTesseractWorkers` option controls how many Tesseract workers can run concurrently. The default `-1` means Zerox will automatically determine the number of workers based on available resources.

The `pagesToConvertAsImages` option allows processing only specific pages of a multi-page document, which can save time when you only need information from certain pages.

```mermaid
flowchart TD
    subgraph "Image Processing Pipeline"
        FileInput["Input File"] --> FileType{File Type?}
        
        FileType -->|PDF| PDFToImages["convertPdfToImages()"]
        FileType -->|Image| DirectImage["Direct Image Processing"]
        FileType -->|Other| ConvertToPDF["convertFileToPdf()"] --> PDFToImages
        
        PDFToImages --> ImageArray["Array of Image Paths"]
        DirectImage --> ImageArray
        
        ImageArray --> CompressImages["compressImage() if maxImageSize > 0"]
        CompressImages --> ImagePrep["Image Preparation"]
        
        ImagePrep --> Orientation["correctOrientation if enabled"]
        ImagePrep --> EdgeTrim["trimEdges if enabled"]
        
        Orientation --> ProcessedImages["Processed Images"]
        EdgeTrim --> ProcessedImages
    end
```

Sources: [node-zerox/src/index.ts:169-242](), [node-zerox/src/index.ts:258-264]()

## OCR Configuration Options

These options control how the OCR (text extraction) process works.

| Option | Type | Default | Description |
|--------|------|---------|-------------|
| `prompt` | `string` | `undefined` | Custom prompt for OCR processing |
| `maintainFormat` | `boolean` | `false` | Whether to maintain format across pages |

The `prompt` option allows you to provide custom instructions to the LLM for OCR processing. This can be useful for specialized documents or to control the formatting of the extracted text.

The `maintainFormat` option changes how Zerox processes pages. When enabled, pages are processed sequentially, with each page's output used as context for the next page. This helps maintain consistent formatting across pages, especially for tables that span multiple pages.

```mermaid
flowchart LR
    subgraph "OCR Processing Flow"
        subgraph "Standard Mode (maintainFormat=false)"
            Images1["Image 1"] --> |Concurrent| LLM1["LLM Request 1"]
            Images2["Image 2"] --> |Concurrent| LLM2["LLM Request 2"]
            Images3["Image 3"] --> |Concurrent| LLM3["LLM Request 3"]
            
            LLM1 --> MD1["Markdown 1"]
            LLM2 --> MD2["Markdown 2"]
            LLM3 --> MD3["Markdown 3"]
        end
        
        subgraph "Maintain Format Mode (maintainFormat=true)"
            ImgA["Image 1"] --> |Sequential| LLMA["LLM Request 1"]
            LLMA --> MDA["Markdown 1"]
            
            MDA --> |Context for| LLMB["LLM Request 2"]
            ImgB["Image 2"] --> LLMB
            LLMB --> MDB["Markdown 2"]
            
            MDB --> |Context for| LLMC["LLM Request 3"]
            ImgC["Image 3"] --> LLMC
            LLMC --> MDC["Markdown 3"]
        end
    end
```

Sources: [node-zerox/src/index.ts:338-358](), [node-zerox/src/index.ts:281-291]()

## Extraction Configuration Options

These options control how structured data is extracted from documents.

| Option | Type | Default | Description |
|--------|------|---------|-------------|
| `extractOnly` | `boolean` | `false` | Skip OCR and only extract structured data |
| `directImageExtraction` | `boolean` | `false` | Extract data directly from images instead of OCR text |
| `enableHybridExtraction` | `boolean` | `false` | Use both image and text for extraction |
| `schema` | `Record<string, unknown>` | `undefined` | Schema defining data to extract |
| `extractPerPage` | `string[]` | `undefined` | Fields to extract per page |
| `extractionPrompt` | `string` | `undefined` | Custom prompt for extraction |
| `extractionModel` | `ModelOptions \| string` | `model` | Model to use for extraction |
| `extractionModelProvider` | `ModelProvider \| string` | `modelProvider` | Provider for extraction model |
| `extractionCredentials` | `ModelCredentials` | `credentials` | API credentials for extraction model |
| `extractionLlmParams` | `Partial<LLMParams>` | `llmParams` | Parameters for extraction LLM |

The `schema` option is required when using extraction features. It follows the [JSON Schema standard](https://json-schema.org/) and defines the structure of the data to extract.

The `extractPerPage` option allows you to specify which fields from the schema should be extracted on a per-page basis, rather than from the entire document.

The extraction-specific model options (`extractionModel`, `extractionModelProvider`, etc.) allow you to use a different model for data extraction than for OCR. This can be useful when you want to use a more specialized or cost-effective model for structured data extraction.

```mermaid
flowchart TD
    subgraph "Extraction Processing Modes"
        Start["Document Input"] --> ExtractionMode{Extraction Mode?}
        
        ExtractionMode -->|Standard Extraction| ExtractFromOCR["Extract from OCR Text"]
        ExtractionMode -->|Direct Image Extraction| ExtractFromImages["Extract Directly from Images"]
        ExtractionMode -->|Hybrid Extraction| CombineInputs["Combine Image and Text Inputs"]
        
        ExtractFromOCR --> |Use OCR Text| LLMExtraction["LLM Extraction"]
        ExtractFromImages --> |Use Images| LLMExtraction
        CombineInputs --> |Use Both| LLMExtraction
        
        LLMExtraction --> SchemaValidation["Schema Validation"]
        SchemaValidation --> StructuredData["Structured Data Output"]
    end
```

Sources: [node-zerox/src/index.ts:362-533](), [node-zerox/src/index.ts:95-123]()

## Configuration Validation and Defaults

Zerox validates configuration options and applies defaults automatically. Some key validations include:

1. Credentials must be provided
2. File path must be provided
3. Hybrid extraction cannot be used with direct image extraction or extract-only mode
4. Schema is required for extraction modes
5. Maintain format is only supported in OCR mode

Invalid configurations will throw errors before processing begins.

```typescript
// Example validation checks from the source code
if (Object.values(credentials).every((credential) => !credential)) {
  throw new Error("Missing credentials");
}
if (!filePath || !filePath.length) {
  throw new Error("Missing file path");
}
if (enableHybridExtraction && (directImageExtraction || extractOnly)) {
  throw new Error(
    "Hybrid extraction cannot be used in direct image extraction or extract-only mode"
  );
}
if (enableHybridExtraction && !schema) {
  throw new Error("Schema is required when hybrid extraction is enabled");
}
if (extractOnly && !schema) {
  throw new Error("Schema is required for extraction mode");
}
if (extractOnly && maintainFormat) {
  throw new Error("Maintain format is only supported in OCR mode");
}
```

Sources: [node-zerox/src/index.ts:101-121]()

## Configuration Examples

### Basic OCR Configuration

```typescript
import { zerox } from "zerox";

const result = await zerox({
  filePath: "https://example.com/document.pdf",
  credentials: {
    apiKey: process.env.OPENAI_API_KEY,
  },
});
```

### Advanced OCR Configuration with Format Maintenance

```typescript
import { zerox } from "zerox";

const result = await zerox({
  filePath: "https://example.com/document.pdf",
  credentials: {
    apiKey: process.env.OPENAI_API_KEY,
  },
  maintainFormat: true,
  maxRetries: 3,
  concurrency: 5,
  prompt: "Convert this document to markdown, paying special attention to tables.",
  outputDir: "./output",
});
```

### Structured Data Extraction Configuration

```typescript
import { zerox } from "zerox";
import { ModelOptions, ModelProvider } from "zerox/node-zerox/dist/types";

const result = await zerox({
  filePath: "https://example.com/invoice.pdf",
  credentials: {
    apiKey: process.env.OPENAI_API_KEY,
  },
  extractOnly: true,
  schema: {
    type: "object",
    properties: {
      invoiceNumber: { type: "string" },
      date: { type: "string" },
      amount: { type: "number" },
      vendor: { type: "string" },
    },
    required: ["invoiceNumber", "amount"],
  },
});
```

### Using Different Model Providers

```typescript
import { zerox } from "zerox";
import { ModelOptions, ModelProvider } from "zerox/node-zerox/dist/types";

// Azure OpenAI
const azureResult = await zerox({
  filePath: "https://example.com/document.pdf",
  modelProvider: ModelProvider.AZURE,
  model: ModelOptions.OPENAI_GPT_4O,
  credentials: {
    apiKey: process.env.AZURE_API_KEY,
    endpoint: process.env.AZURE_ENDPOINT,
  },
});

// AWS Bedrock
const bedrockResult = await zerox({
  filePath: "https://example.com/document.pdf",
  modelProvider: ModelProvider.BEDROCK,
  model: ModelOptions.BEDROCK_CLAUDE_3_SONNET_2024_10,
  credentials: {
    accessKeyId: process.env.AWS_ACCESS_KEY_ID,
    secretAccessKey: process.env.AWS_SECRET_ACCESS_KEY,
    region: process.env.AWS_REGION,
  },
});

// Google Gemini
const geminiResult = await zerox({
  filePath: "https://example.com/document.pdf",
  modelProvider: ModelProvider.GOOGLE,
  model: ModelOptions.GOOGLE_GEMINI_1_5_PRO,
  credentials: {
    apiKey: process.env.GEMINI_API_KEY,
  },
});
```

Sources: [README.md:235-280]()

## Next Steps

For specific examples of how to use these configuration options in practice, see [Node.js SDK Examples](#3.2). For information about structured data extraction capabilities, see [Structured Data Extraction](#5).

---

# Page: Examples

# Examples

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [assets/cs101.md](assets/cs101.md)
- [assets/cs101.pdf](assets/cs101.pdf)
- [assets/heroImage.png](assets/heroImage.png)
- [examples/node/azure.ts](examples/node/azure.ts)
- [examples/node/bedrock.ts](examples/node/bedrock.ts)
- [examples/node/google.ts](examples/node/google.ts)
- [examples/node/openai.ts](examples/node/openai.ts)
- [node-zerox/src/handleWarnings.ts](node-zerox/src/handleWarnings.ts)

</details>



This page provides practical examples of using the Node.js SDK for Zerox, demonstrating different configurations, LLM providers, and extraction scenarios. For information about the Python SDK examples, see [Python SDK](#4). For structured data extraction concepts, see [Structured Data Extraction](#5).

## Basic Usage Examples

The following examples demonstrate the fundamental ways to use the Zerox Node.js SDK, starting with the most common configuration patterns.

### Processing Documents from URLs

The simplest way to use Zerox is with a document URL and your OpenAI API key:

```javascript
import { zerox } from "zerox";

const result = await zerox({
  filePath: "https://omni-demo-data.s3.amazonaws.com/test/cs101.pdf",
  credentials: {
    apiKey: process.env.OPENAI_API_KEY,
  },
});
```

Sources: [README.md:70-81]()

### Processing Local Documents

You can also process local files by providing the full path:

```javascript
import { zerox } from "zerox";
import path from "path";

const result = await zerox({
  filePath: path.resolve(__dirname, "./cs101.pdf"),
  credentials: {
    apiKey: process.env.OPENAI_API_KEY,
  },
});
```

Sources: [README.md:85-95]()

## Provider-Specific Examples

Zerox supports multiple LLM providers including OpenAI, Azure OpenAI, AWS Bedrock, and Google Gemini. Below are examples showing how to configure each provider.

### Provider Integration Diagram

```mermaid
flowchart TD
    Client["Client Application"]
    Client -->|"zerox({...})"| ZeroxFunction["zerox() function"]
    
    ZeroxFunction -->|"modelProvider: ModelProvider.OPENAI"| OpenAI["OpenAI Models"]
    ZeroxFunction -->|"modelProvider: ModelProvider.AZURE"| Azure["Azure OpenAI Models"]
    ZeroxFunction -->|"modelProvider: ModelProvider.BEDROCK"| Bedrock["AWS Bedrock Models"]
    ZeroxFunction -->|"modelProvider: ModelProvider.GOOGLE"| Google["Google Gemini Models"]
    
    OpenAI -->|"model: ModelOptions.OPENAI_GPT_4O"| OpenAIService["OpenAI API"]
    Azure -->|"model: ModelOptions.OPENAI_GPT_4O"| AzureService["Azure OpenAI API"]
    Bedrock -->|"model: ModelOptions.BEDROCK_CLAUDE_3_SONNET_2024_10"| BedrockService["AWS Bedrock API"]
    Google -->|"model: ModelOptions.GOOGLE_GEMINI_1_5_PRO"| GoogleService["Google Gemini API"]
```

Sources: [README.md:207-280]()

### OpenAI Example

```javascript
import { zerox } from "zerox";
import { ModelOptions, ModelProvider } from "zerox/node-zerox/dist/types";

const result = await zerox({
  filePath: "path/to/file.pdf",
  modelProvider: ModelProvider.OPENAI,
  model: ModelOptions.OPENAI_GPT_4O,
  credentials: {
    apiKey: process.env.OPENAI_API_KEY,
  },
});
```

Sources: [README.md:238-246](), [examples/node/openai.ts:1-56]()

### Azure OpenAI Example

```javascript
import { zerox } from "zerox";
import { ModelOptions, ModelProvider } from "zerox/node-zerox/dist/types";

const result = await zerox({
  filePath: "path/to/file.pdf",
  modelProvider: ModelProvider.AZURE,
  model: ModelOptions.OPENAI_GPT_4O,
  credentials: {
    apiKey: process.env.AZURE_API_KEY,
    endpoint: process.env.AZURE_ENDPOINT,
  },
});
```

Sources: [README.md:248-257](), [examples/node/azure.ts:1-57]()

### AWS Bedrock Example

```javascript
import { zerox } from "zerox";
import { ModelOptions, ModelProvider } from "zerox/node-zerox/dist/types";

const result = await zerox({
  filePath: "path/to/file.pdf",
  modelProvider: ModelProvider.BEDROCK,
  model: ModelOptions.BEDROCK_CLAUDE_3_SONNET_2024_10,
  credentials: {
    accessKeyId: process.env.AWS_ACCESS_KEY_ID,
    secretAccessKey: process.env.AWS_SECRET_ACCESS_KEY,
    region: process.env.AWS_REGION,
  },
});
```

Sources: [README.md:259-269](), [examples/node/bedrock.ts:1-58]()

### Google Gemini Example

```javascript
import { zerox } from "zerox";
import { ModelOptions, ModelProvider } from "zerox/node-zerox/dist/types";

const result = await zerox({
  filePath: "path/to/file.pdf",
  modelProvider: ModelProvider.GOOGLE,
  model: ModelOptions.GOOGLE_GEMINI_1_5_PRO,
  credentials: {
    apiKey: process.env.GEMINI_API_KEY,
  },
});
```

Sources: [README.md:271-279](), [examples/node/google.ts:1-56]()

## Structured Data Extraction Examples

One of Zerox's key features is the ability to extract structured data from documents using JSON Schema. The following examples demonstrate how to configure and use this feature.

### Data Extraction Flow Diagram

```mermaid
flowchart TD
    Document["Document (PDF, Image, etc.)"]
    Document --> Zerox["zerox({...})"]
    
    Zerox -->|"extractOnly: false"| OCRMode["OCR Mode (Default)"]
    Zerox -->|"extractOnly: true"| ExtractMode["Extract Mode"]
    
    OCRMode --> MarkdownResult["Markdown Result"]
    ExtractMode --> SchemaDefinition["JSON Schema Definition"]
    
    SchemaDefinition --> LLMExtraction["LLM Schema-Based Extraction"]
    LLMExtraction --> StructuredData["Structured JSON Data"]
    
    subgraph "Schema Components"
        SchemaProps["Schema Properties"]
        SchemaTypes["Data Types"]
        Required["Required Fields"]
    end
    
    SchemaDefinition --> SchemaProps
    SchemaDefinition --> SchemaTypes
    SchemaDefinition --> Required
```

Sources: [README.md:196-205](), [examples/node/openai.ts:8-50](), [examples/node/azure.ts:8-50](), [examples/node/bedrock.ts:8-50](), [examples/node/google.ts:8-50]()

### Basic Schema Extraction Example

This example shows how to extract structured data from a property report:

```javascript
import { zerox } from "zerox";
import { ModelOptions, ModelProvider } from "zerox/node-zerox/dist/types";

// Define the schema for property report data extraction
const schema = {
  type: "object",
  properties: {
    commercial_office: {
      type: "object",
      properties: {
        average: { type: "string" },
        median: { type: "string" },
      },
      required: ["average", "median"],
    },
    transactions_by_quarter: {
      type: "array",
      items: {
        type: "object",
        properties: {
          quarter: { type: "string" },
          transactions: { type: "integer" },
        },
        required: ["quarter", "transactions"],
      },
    },
    year: { type: "integer" },
  },
  required: ["commercial_office", "transactions_by_quarter", "year"],
};

const result = await zerox({
  credentials: {
    apiKey: process.env.OPENAI_API_KEY,
  },
  extractOnly: true, // Skip OCR, only perform extraction
  filePath: "https://omni-demo-data.s3.amazonaws.com/test/property_report.png",
  model: ModelOptions.OPENAI_GPT_4O,
  modelProvider: ModelProvider.OPENAI,
  schema,
});

console.log("Extracted data:", result.extracted);
```

Sources: [examples/node/openai.ts:1-56](), [README.md:196-205]()

### Sample Extraction Output

Here's what the extraction output might look like:

```javascript
{
  commercial_office: {
    average: "$250,000",
    median: "$225,000"
  },
  transactions_by_quarter: [
    { quarter: "Q1", transactions: 120 },
    { quarter: "Q2", transactions: 145 },
    { quarter: "Q3", transactions: 110 },
    { quarter: "Q4", transactions: 130 }
  ],
  year: 2023
}
```

## Advanced Usage Examples

This section covers more complex usage scenarios for Zerox.

### Extracting Data Per Page

You can extract structured data on a per-page basis instead of from the entire document:

```javascript
const result = await zerox({
  credentials: {
    apiKey: process.env.OPENAI_API_KEY,
  },
  extractOnly: true,
  extractPerPage: true, // Extract data per page instead of the entire document
  filePath: "path/to/multipage_document.pdf",
  model: ModelOptions.OPENAI_GPT_4O,
  modelProvider: ModelProvider.OPENAI,
  schema,
});

// Result will have extracted data for each page
console.log("Page 1 data:", result.pages[0].extracted);
console.log("Page 2 data:", result.pages[1].extracted);
```

Sources: [README.md:203]()

### Maintaining Format Across Pages

For documents with tables or formats that cross page boundaries, you can enable the `maintainFormat` option:

```javascript
const result = await zerox({
  credentials: {
    apiKey: process.env.OPENAI_API_KEY,
  },
  filePath: "path/to/document_with_tables.pdf",
  maintainFormat: true, // Help maintain consistent formatting across pages
  model: ModelOptions.OPENAI_GPT_4O,
  modelProvider: ModelProvider.OPENAI,
});
```

Sources: [README.md:135-141]()

### Request Flow with Maintain Format

```mermaid
sequenceDiagram
    participant Client as "Client Application"
    participant Zerox as "zerox() function"
    participant LLM as "LLM Provider"
    
    Client->>Zerox: "zerox({maintainFormat: true})"
    Note over Zerox: Process document into page images
    
    Zerox->>LLM: "Request #1 (page_1_image)"
    LLM-->>Zerox: "page_1_markdown"
    
    Zerox->>LLM: "Request #2 (page_1_markdown + page_2_image)"
    Note over LLM: Uses previous page context
    LLM-->>Zerox: "page_2_markdown"
    
    Zerox->>LLM: "Request #3 (page_2_markdown + page_3_image)"
    Note over LLM: Uses previous page context
    LLM-->>Zerox: "page_3_markdown"
    
    Zerox-->>Client: "Combined markdown result"
```

Sources: [README.md:135-141]()

### Direct Image Extraction

You can extract data directly from document images instead of using the OCR markdown intermediate step:

```javascript
const result = await zerox({
  credentials: {
    apiKey: process.env.OPENAI_API_KEY,
  },
  directImageExtraction: true, // Skip markdown generation
  extractOnly: true,
  filePath: "path/to/document.pdf",
  model: ModelOptions.OPENAI_GPT_4O,
  modelProvider: ModelProvider.OPENAI,
  schema,
});
```

Sources: [README.md:113]()

### Using Different Models for OCR and Extraction

You can use different models for OCR and data extraction:

```javascript
const result = await zerox({
  credentials: {
    apiKey: process.env.OPENAI_API_KEY,
  },
  extractionModel: ModelOptions.OPENAI_GPT_4O_MINI, // Smaller model for extraction
  extractionModelProvider: ModelProvider.OPENAI,
  filePath: "path/to/document.pdf",
  model: ModelOptions.OPENAI_GPT_4O, // Larger model for OCR
  modelProvider: ModelProvider.OPENAI,
  schema,
});
```

Sources: [README.md:204]()

### Controlling Page Selection

If you only need to process specific pages of a document:

```javascript
const result = await zerox({
  credentials: {
    apiKey: process.env.OPENAI_API_KEY,
  },
  filePath: "path/to/large_document.pdf",
  model: ModelOptions.OPENAI_GPT_4O,
  modelProvider: ModelProvider.OPENAI,
  pagesToConvertAsImages: [1, 3, 5], // Only process pages 1, 3, and 5
});
```

Sources: [README.md:127]()

## Sample Result Structure

This is the structure of the result returned by the `zerox()` function:

```javascript
{
  completionTime: 10038, // Time taken in milliseconds
  fileName: 'invoice_36258',
  inputTokens: 25543,
  outputTokens: 210,
  pages: [
    {
      page: 1,
      content: '# INVOICE # 36258\n...', // Markdown content
      contentLength: 747,
    }
  ],
  extracted: null, // When using extractOnly, contains structured data
  summary: {
    totalPages: 1,
    ocr: {
      failed: 0,
      successful: 1,
    },
    extracted: null,
  },
}
```

Sources: [README.md:145-193]()

---

# Page: Python SDK

# Python SDK

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [node-zerox/src/handleWarnings.ts](node-zerox/src/handleWarnings.ts)
- [poetry.lock](poetry.lock)
- [py_zerox/pyzerox/core/zerox.py](py_zerox/pyzerox/core/zerox.py)
- [py_zerox/pyzerox/processor/pdf.py](py_zerox/pyzerox/processor/pdf.py)
- [pyproject.toml](pyproject.toml)
- [setup.cfg](setup.cfg)
- [setup.py](setup.py)

</details>



The Python SDK for Zerox provides a powerful, flexible interface for OCR (Optical Character Recognition) and document processing using vision-capable Large Language Models. This document covers the installation, configuration, usage, and key features of the Python implementation of Zerox. For information about the Node.js implementation, see [Node.js SDK](#3).

## Overview

The Python SDK (`py-zerox`) enables you to convert various document formats to markdown by leveraging vision models from providers like OpenAI, Azure OpenAI, AWS Bedrock, Google Gemini, and others. The SDK follows a straightforward processing pipeline:

1. It takes an input file (PDF, image, etc.)
2. Converts the file to a series of images
3. Passes each image to a vision-capable LLM, requesting markdown output
4. Aggregates the responses and returns a structured result

```mermaid
flowchart TB
    subgraph "Python SDK Core Components"
        PyZerox["zerox function\n(py_zerox/pyzerox/core/zerox.py)"]
        PDFProcessor["PDF Processor\n(convert_pdf_to_images)"]
        ImageProc["Image Processing\n(process_page)"]
        LiteLLM["LiteLLM Integration\n(litellmmodel)"]
    end

    InputDoc["Input Document\n(PDF, Image)"] --> PyZerox
    PyZerox --> PDFProcessor
    PDFProcessor --> ImageProc
    ImageProc --> LiteLLM
    LiteLLM --> ModelProviders
    
    subgraph "Model Providers"
        ModelProviders["Multiple LLM Providers"]
        OpenAI["OpenAI"]
        Azure["Azure OpenAI"]
        Bedrock["AWS Bedrock"]
        Google["Google Gemini"]
        Vertex["Vertex AI"]
    end
    
    ModelProviders --- OpenAI
    ModelProviders --- Azure
    ModelProviders --- Bedrock
    ModelProviders --- Google
    ModelProviders --- Vertex
    
    LiteLLM --> Result["Markdown Result\n(ZeroxOutput)"]
```

Sources: [README.md:281-300](), [py_zerox/pyzerox/core/zerox.py:1-39]()

## Installation

### Prerequisites

The Python SDK requires:

1. **Python 3.11 or higher** - Required by the package dependencies
2. **Poppler** - Required for PDF to image conversion

#### Installing Poppler

PDF processing functionality requires the Poppler library to be installed on your system:

- **Ubuntu/Debian**: `sudo apt-get install poppler-utils`
- **macOS**: `brew install poppler`
- **Windows**: Download from [poppler for Windows](https://github.com/oschwartz10612/poppler-windows/releases/)

### Package Installation

Install the package from PyPI:

```bash
pip install py-zerox
```

Sources: [README.md:286-290](), [pyproject.toml:1-34](), [setup.cfg:1-33]()

## Core Architecture

The Python SDK implements an asynchronous processing pipeline for document conversion and LLM processing:

```mermaid
flowchart TD
    Client["Python Client"] -->|"async call"| ZeroxFunc["zerox()\n(async function)"]
    
    ZeroxFunc -->|"1. Download"| Download["download_file()"]
    Download --> LocalFile["Local File Path"]
    
    ZeroxFunc -->|"2. Convert"| PDFConv["convert_pdf_to_images()"]
    LocalFile --> PDFConv
    PDFConv --> Images["Image Files"]
    
    subgraph "Processing Strategy" 
        ZeroxFunc -->|"3. Check mode"| ProcessMode{"maintain_format?"}
        ProcessMode -->|"true (sequential)"| Sequential["process_page()"]
        ProcessMode -->|"false (parallel)"| Parallel["process_pages_in_batches()"]
    end
    
    Images --> Sequential
    Images --> Parallel
    
    Sequential --> VisionModel["Vision Model\n(litellmmodel)"]
    Parallel --> VisionModel
    
    VisionModel -->|"API calls"| LiteLLM["LiteLLM\n(Provider Abstraction)"]
    LiteLLM --> Models["LLM Providers\n(OpenAI, Azure, etc.)"]
    
    Models --> Markdown["Markdown Content"]
    Markdown --> ZeroxOutput["ZeroxOutput Result"]
    ZeroxOutput --> Client
```

Sources: [py_zerox/pyzerox/core/zerox.py:26-202](), [py_zerox/pyzerox/processor/pdf.py:1-108]()

### Main Function and Parameters

The primary function in the Python SDK is `zerox()`, an asynchronous function that orchestrates the entire document processing pipeline:

```python
async def zerox(
    cleanup: bool = True,
    concurrency: int = 10,
    file_path: Optional[str] = "",
    maintain_format: bool = False,
    model: str = "gpt-4o-mini",
    output_dir: Optional[str] = None,
    temp_dir: Optional[str] = None,
    custom_system_prompt: Optional[str] = None,
    select_pages: Optional[Union[int, Iterable[int]]] = None,
    **kwargs
) -> ZeroxOutput:
    # Implementation details...
```

Sources: [py_zerox/pyzerox/core/zerox.py:26-39](), [README.md:383-397]()

## Usage

### Basic Example

Here's a simple example of using the Python SDK:

```python
from pyzerox import zerox
import os
import asyncio

# Set up your OpenAI API key
os.environ["OPENAI_API_KEY"] = "your-api-key"

# Define main async entrypoint
async def main():
    file_path = "path/to/document.pdf"  # Can be local file or URL
    result = await zerox(file_path=file_path, model="gpt-4o-mini")
    return result

# Run the async function
result = asyncio.run(main())

# Print the markdown result
print(result)
```

Sources: [README.md:299-379]()

### Configuration Options

The Python SDK supports the following configuration options:

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `cleanup` | bool | `True` | Whether to clean up temporary files after processing |
| `concurrency` | int | `10` | Number of concurrent processes to run |
| `file_path` | str | `""` | Path or URL to the document file |
| `image_density` | int | `300` | DPI for image conversion |
| `image_height` | tuple | `(None, 1024)` | Size limits for converted images |
| `maintain_format` | bool | `False` | Whether to maintain format across pages |
| `model` | str | `"gpt-4o-mini"` | Model to use for OCR |
| `output_dir` | Optional[str] | `None` | Directory to save output markdown file |
| `temp_dir` | Optional[str] | `None` | Directory for temporary files |
| `custom_system_prompt` | Optional[str] | `None` | Custom system prompt for the LLM |
| `select_pages` | Optional[Union[int, Iterable[int]]] | `None` | Specific pages to process |

Sources: [README.md:383-423](), [py_zerox/pyzerox/core/zerox.py:26-39]()

## Model Provider Support

The Python SDK uses LiteLLM to integrate with multiple model providers:

```mermaid
flowchart LR
    subgraph "Python SDK"
        PyZerox["zerox()"]
        Litellm["litellmmodel Class"]
    end
    
    PyZerox --> Litellm
    
    Litellm -->|"Unified API"| Providers["Model Providers"]
    
    subgraph "Provider Configuration"
        OpenAI["OpenAI\nmodel='gpt-4o-mini'\nOPENAI_API_KEY"]
        Azure["Azure OpenAI\nmodel='azure/gpt-4o-mini'\nAZURE_API_KEY, AZURE_API_BASE"]
        Bedrock["AWS Bedrock\nmodel='claude-3-opus-20240229'\nANTHROPIC_API_KEY"]
        Google["Google Gemini\nmodel='gemini/gpt-4o-mini'\nGEMINI_API_KEY"]
        Vertex["Vertex AI\nmodel='vertex_ai/gemini-1.5-flash-001'\nVertex Credentials"]
    end
    
    Providers --- OpenAI
    Providers --- Azure
    Providers --- Bedrock
    Providers --- Google
    Providers --- Vertex
```

Sources: [README.md:319-394]()

To configure different model providers, you set the appropriate environment variables and specify the correct model name format:

### OpenAI

```python
model = "gpt-4o-mini"
os.environ["OPENAI_API_KEY"] = "your-api-key"
```

### Azure OpenAI

```python
model = "azure/gpt-4o-mini"  # Format: azure/<deployment_name>
os.environ["AZURE_API_KEY"] = "your-azure-api-key"
os.environ["AZURE_API_BASE"] = "https://example-endpoint.openai.azure.com"
os.environ["AZURE_API_VERSION"] = "2023-05-15"
```

### Google Gemini

```python
model = "gemini/gpt-4o-mini"  # Format: gemini/<model_name>
os.environ["GEMINI_API_KEY"] = "your-gemini-api-key"
```

### Anthropic Claude

```python
model = "claude-3-opus-20240229"
os.environ["ANTHROPIC_API_KEY"] = "your-anthropic-api-key"
```

Sources: [README.md:319-359]()

## Advanced Features

### Custom System Prompts

You can override the default system prompt used by the LLM:

```python
custom_system_prompt = "For the below PDF page, convert all content to markdown, highlighting any tables..."
result = await zerox(file_path=file_path, model=model, custom_system_prompt=custom_system_prompt)
```

Sources: [README.md:315-316](), [py_zerox/pyzerox/core/zerox.py:35-83]()

### Page Selection

Process only specific pages from a document:

```python
# Process a single page
select_pages = 5

# Process multiple specific pages
select_pages = [1, 3, 5, 7]

result = await zerox(file_path=file_path, model=model, select_pages=select_pages)
```

Sources: [README.md:363-366](), [py_zerox/pyzerox/core/zerox.py:85-95]()

### Maintaining Format

Enable format consistency across pages, which is particularly useful for documents with tables spanning multiple pages:

```python
result = await zerox(file_path=file_path, model=model, maintain_format=True)
```

When `maintain_format` is enabled, each page is processed sequentially and the output of the previous page is provided as context for the next page.

Sources: [README.md:407-408](), [py_zerox/pyzerox/core/zerox.py:138-150]()

## Output Structure

The SDK returns a `ZeroxOutput` object containing the processing results and metadata:

```python
class ZeroxOutput:
    completion_time: float  # Processing time in milliseconds
    file_name: str  # Base name of the processed file
    input_tokens: int  # Total number of input tokens used
    output_tokens: int  # Total number of output tokens generated
    pages: List[Page]  # List of Page objects with content
```

Each `Page` object contains:
- `content`: The markdown content for the page
- `content_length`: Length of the content
- `page`: The page number

Sources: [README.md:429-482](), [py_zerox/pyzerox/core/zerox.py:181-202]()

### Example Output

```python
ZeroxOutput(
    completion_time=9432.975,
    file_name='cs101',
    input_tokens=36877,
    output_tokens=515,
    pages=[
        Page(
            content='| Type    | Description                          | Wrapper Class |\n' +
                    '|---------|--------------------------------------|---------------|\n' +
                    '| byte    | 8-bit signed 2s complement integer   | Byte          |\n' +
                    '| short   | 16-bit signed 2s complement integer  | Short         |\n' +
                    # ... additional content
            content_length=2333,
            page=1
        )
    ]
)
```

Sources: [README.md:429-482]()

## Comparison with Node.js SDK

The Python SDK shares many features with the Node.js SDK but has some key differences:

| Feature | Python SDK | Node.js SDK |
|---------|-----------|-------------|
| PDF Processing | ✓ (requires poppler) | ✓ (requires graphicsmagick) |
| Image Processing | ✓ | ✓ |
| OpenAI Support | ✓ | ✓ |
| Azure OpenAI Support | ✓ | ✓ |
| AWS Bedrock Support | ✓ | ✓ |
| Google Gemini Support | ✓ | ✓ |
| Vertex AI Support | ✓ | ✗ |
| Data Extraction | ✗ | ✓ (`schema`) |
| Per-page Extraction | ✗ | ✓ (`extractPerPage`) |
| Custom System Prompts | ✓ (`custom_system_prompt`) | ✗ |
| Maintain Format Option | ✓ (`maintain_format`) | ✓ (`maintainFormat`) |
| Async API | ✓ | ✓ |
| Concurrent Processing | ✓ (`concurrency`) | ✓ (`concurrency`) |
| Temp Directory Management | ✓ (`temp_dir`) | ✓ (`tempDir`) |
| Page Selection | ✓ (`select_pages`) | ✓ (`pagesToConvertAsImages`) |
| Orientation Correction | ✗ | ✓ (`correctOrientation`) |
| Edge Trimming | ✗ | ✓ (`trimEdges`) |

Sources: [README.md:28-47]()

## Implementation Details

The Python SDK implementation follows a clear separation of concerns:

```mermaid
classDiagram
    class zerox {
        +async zerox(parameters) ZeroxOutput
    }
    
    class PDFProcessor {
        +convert_pdf_to_images()
        +process_page()
        +process_pages_in_batches()
        +create_selected_pages_pdf()
    }
    
    class litellmmodel {
        +system_prompt
        +completion()
    }
    
    class ZeroxOutput {
        +completion_time: float
        +file_name: str
        +input_tokens: int
        +output_tokens: int
        +pages: List[Page]
    }
    
    class Page {
        +content: str
        +content_length: int
        +page: int
    }
    
    zerox --> PDFProcessor: uses
    zerox --> litellmmodel: creates and uses
    zerox --> ZeroxOutput: returns
    ZeroxOutput o-- Page: contains
```

The main processing flow in the implementation:

1. Download the file if it's a URL
2. Create a subset PDF if specific pages are requested
3. Convert the PDF to images
4. Process images either sequentially (with `maintain_format=True`) or in parallel batches
5. Aggregate results and return a `ZeroxOutput` object

Sources: [py_zerox/pyzerox/core/zerox.py:67-202](), [py_zerox/pyzerox/processor/pdf.py:1-108]()

---

# Page: Configuration Options

# Configuration Options

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [node-zerox/src/handleWarnings.ts](node-zerox/src/handleWarnings.ts)
- [py_zerox/pyzerox/core/zerox.py](py_zerox/pyzerox/core/zerox.py)
- [py_zerox/pyzerox/processor/pdf.py](py_zerox/pyzerox/processor/pdf.py)

</details>



This document details all configuration options available in the Python SDK for Zerox. These options allow you to customize how Zerox processes documents, handles images, interacts with LLM providers, and manages system resources. For information about Node.js SDK configuration options, see [Configuration Options](#3.1).

## Core Configuration Parameters

The Python SDK exposes numerous configuration parameters through the `zerox()` function. These parameters control every aspect of the document processing pipeline, from file handling to model selection.

```mermaid
flowchart TD
    subgraph "Zerox Configuration Structure"
        Config["Zerox Configuration"]
        FileHandling["File Handling Options"]
        ProcessingControl["Processing Control Options"]
        ModelConfig["Model Configuration"]
        OutputConfig["Output Configuration"]
        
        Config --> FileHandling
        Config --> ProcessingControl
        Config --> ModelConfig
        Config --> OutputConfig
        
        FileHandling --> FilePath["file_path"]
        FileHandling --> TempDir["temp_dir"]
        FileHandling --> Cleanup["cleanup"]
        
        ProcessingControl --> Concurrency["concurrency"]
        ProcessingControl --> MaintainFormat["maintain_format"]
        ProcessingControl --> SelectPages["select_pages"]
        
        ModelConfig --> Model["model"]
        ModelConfig --> CustomSystemPrompt["custom_system_prompt"]
        ModelConfig --> ExtraArgs["**kwargs"]
        
        OutputConfig --> OutputDir["output_dir"]
    end
```

Sources: [py_zerox/pyzerox/core/zerox.py:26-65]()

The table below lists all the primary configuration parameters available in the `zerox()` function:

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `cleanup` | bool | `True` | Whether to clean up temporary files after processing |
| `concurrency` | int | `10` | The number of concurrent processes to run |
| `file_path` | str | `""` | The path or URL to the PDF file to process |
| `image_density` | int | `300` | DPI for image conversion |
| `image_height` | tuple | `(None, 2048)` | Maximum height for converted images |
| `maintain_format` | bool | `False` | Whether to maintain the format from the previous page |
| `model` | str | `"gpt-4o-mini"` | The model to use for generating completions |
| `output_dir` | str | `None` | The directory to save the markdown output |
| `temp_dir` | str | `None` | The directory to store temporary files |
| `custom_system_prompt` | str | `None` | The system prompt to use for the model |
| `select_pages` | int or Iterable[int] | `None` | Pages to process |

Sources: [py_zerox/pyzerox/core/zerox.py:26-39](), [README.md:380-423]()

## File Handling Parameters

### file_path

The `file_path` parameter accepts either a local file path or a URL to the document to be processed. This is a required parameter.

```python
file_path = "https://omni-demo-data.s3.amazonaws.com/test/cs101.pdf"  # URL
# OR
file_path = "/path/to/local/document.pdf"  # Local path
```

### temp_dir

The `temp_dir` parameter specifies the directory where temporary files will be stored during processing. If not provided, the system's temporary directory will be used.

- If the specified directory already exists, its contents will be deleted before Zerox uses it
- If not specified, a temporary directory is created automatically and cleaned up afterward

```python
temp_dir = "/path/to/custom/temp/directory"
```

### cleanup

The `cleanup` parameter controls whether temporary files are removed after processing is complete. Defaults to `True`.

```python
cleanup = False  # Keep temporary files after processing
```

Sources: [py_zerox/pyzerox/core/zerox.py:44-57](), [py_zerox/pyzerox/core/zerox.py:101-116]()

## Processing Control Parameters

### concurrency

The `concurrency` parameter controls how many pages are processed simultaneously. A higher value can improve processing speed but may consume more system resources.

```python
concurrency = 5  # Process 5 pages concurrently
```

### maintain_format

When `maintain_format` is set to `True`, Zerox attempts to maintain consistent formatting across pages by providing the processed output of previous pages as context for processing the current page. This option is particularly useful for documents with tables or complex layouts that span multiple pages.

```python
maintain_format = True  # For documents with tables that span multiple pages
```

Note: When `maintain_format` is `True`, pages are processed sequentially rather than concurrently, which can significantly increase processing time.

### select_pages

The `select_pages` parameter allows you to process only specific pages from a document instead of the entire document. It accepts either a single page number or an iterable of page numbers.

```python
select_pages = 1  # Process only the first page
# OR
select_pages = [1, 3, 5]  # Process pages 1, 3, and 5
```

Note: When both `maintain_format` and `select_pages` are provided, a warning is issued as these options may not work optimally together.

Sources: [py_zerox/pyzerox/core/zerox.py:46-47](), [py_zerox/pyzerox/core/zerox.py:50-51](), [py_zerox/pyzerox/core/zerox.py:60-61](), [py_zerox/pyzerox/core/zerox.py:86-96]()

## Model Configuration

```mermaid
flowchart LR
    subgraph "Model Provider Configuration"
        ZeroxFunction["zerox()"]
        
        ZeroxFunction --> ModelSelection["model parameter"]
        ZeroxFunction --> AdditionalArgs["**kwargs"]
        
        ModelSelection --> LiteLLM["LiteLLM Integration"]
        AdditionalArgs --> LiteLLM
        
        LiteLLM --> OpenAI["OpenAI Models"]
        LiteLLM --> Azure["Azure OpenAI"]
        LiteLLM --> Gemini["Google Gemini"]
        LiteLLM --> Anthropic["Anthropic Claude"]
        LiteLLM --> VertexAI["Google Vertex AI"]
        
        subgraph "Environment Variables"
            OpenAI --> OpenAIEnv["OPENAI_API_KEY"]
            Azure --> AzureEnv["AZURE_API_KEY\nAZURE_API_BASE\nAZURE_API_VERSION"]
            Gemini --> GeminiEnv["GEMINI_API_KEY"]
            Anthropic --> AnthropicEnv["ANTHROPIC_API_KEY"]
            VertexAI --> VertexEnv["(Credentials JSON)"]
        end
    end
```

Sources: [py_zerox/pyzerox/core/zerox.py:78-83](), [README.md:302-358]()

### model

The `model` parameter specifies which Large Language Model (LLM) to use for processing document images. Zerox uses the LiteLLM library to support multiple model providers, and the model name should follow LiteLLM's model naming convention.

```python
model = "gpt-4o-mini"  # Use OpenAI's GPT-4o mini model
```

### Supported Model Providers

Zerox supports various model providers through the LiteLLM integration. Each provider requires specific environment variables or configuration:

#### OpenAI

```python
model = "gpt-4o-mini"  # OpenAI model
os.environ["OPENAI_API_KEY"] = "your-api-key"
```

#### Azure OpenAI

```python
model = "azure/gpt-4o-mini"  # Format: "azure/<your_deployment_name>"
os.environ["AZURE_API_KEY"] = "your-azure-api-key"
os.environ["AZURE_API_BASE"] = "https://example-endpoint.openai.azure.com"
os.environ["AZURE_API_VERSION"] = "2023-05-15"
```

#### Google Gemini

```python
model = "gemini/gemini-1.5-pro"  # Format: "gemini/<gemini_model>"
os.environ['GEMINI_API_KEY'] = "your-gemini-api-key"
```

#### Anthropic Claude

```python
model = "claude-3-opus-20240229"
os.environ["ANTHROPIC_API_KEY"] = "your-anthropic-api-key"
```

#### Google Vertex AI

```python
model = "vertex_ai/gemini-1.5-flash-001"  # Format: "vertex_ai/<model_name>"

# Option 1: Use gcloud auth
# Run: gcloud auth application-default login

# Option 2: Use service account credentials
with open('path/to/vertex_ai_service_account.json', 'r') as file:
    vertex_credentials = json.load(file)
vertex_credentials_json = json.dumps(vertex_credentials)

kwargs = {"vertex_credentials": vertex_credentials_json}
```

### custom_system_prompt

The `custom_system_prompt` parameter allows you to override the default system prompt used by Zerox. This can be useful when you want to customize how the model processes and formats the document.

```python
custom_system_prompt = "For the below PDF page, extract all table data and format it as markdown tables."
```

Note: When a custom system prompt is provided, Zerox will display a warning to remind you that you're overriding the default behavior.

### Additional Model Parameters (**kwargs)

The `**kwargs` parameter allows you to pass additional arguments directly to LiteLLM's completion method. These can include model-specific parameters like temperature, max tokens, etc.

```python
kwargs = {
    "temperature": 0.2,
    "max_tokens": 4000,
    "timeout": 120
}
```

Sources: [py_zerox/pyzerox/core/zerox.py:52-59](), [py_zerox/pyzerox/core/zerox.py:63-64](), [README.md:318-358]()

## PDF and Image Processing Parameters

### image_density

The `image_density` parameter controls the DPI (dots per inch) used when converting PDFs to images. Higher values produce better quality images but result in larger file sizes.

```python
image_density = 300  # 300 DPI
```

### image_height

The `image_height` parameter controls the maximum height of the images generated from the PDF. It accepts a tuple of `(width, height)` where width can be `None` to maintain the aspect ratio.

```python
image_height = (None, 2048)  # Maximum height of 2048 pixels, width adjusted to maintain aspect ratio
```

Sources: [py_zerox/pyzerox/core/zerox.py:30-31](), [py_zerox/pyzerox/processor/pdf.py:14-31]()

## Output Configuration

### output_dir

The `output_dir` parameter specifies the directory where the processed markdown output will be saved. If not provided, no file will be written to disk.

```python
output_dir = "./output_directory"
```

When an output directory is specified, Zerox writes the aggregated markdown content to a file named after the input document (with the extension changed to `.md`).

Sources: [py_zerox/pyzerox/core/zerox.py:34](), [py_zerox/pyzerox/core/zerox.py:98-99](), [py_zerox/pyzerox/core/zerox.py:169-172]()

## Complete Configuration Example

Here's a complete example showing multiple configuration options:

```python
from pyzerox import zerox
import os
import json
import asyncio

# Configure model and provider
model = "azure/gpt-4o-mini"
os.environ["AZURE_API_KEY"] = "your-azure-api-key"
os.environ["AZURE_API_BASE"] = "https://example-endpoint.openai.azure.com"
os.environ["AZURE_API_VERSION"] = "2023-05-15"

# Additional model parameters
kwargs = {
    "temperature": 0.2,
    "timeout": 120
}

async def main():
    file_path = "https://omni-demo-data.s3.amazonaws.com/test/cs101.pdf"
    
    # Process only pages 1, 3, and 5
    select_pages = [1, 3, 5]
    
    # Configure output and processing options
    output_dir = "./output_test"
    temp_dir = "./temp_files"
    
    # Set custom system prompt
    custom_system_prompt = "Extract all tabular data and format as markdown tables."
    
    # Configure processing parameters
    result = await zerox(
        file_path=file_path,
        model=model,
        output_dir=output_dir,
        temp_dir=temp_dir,
        custom_system_prompt=custom_system_prompt,
        select_pages=select_pages,
        cleanup=True,
        concurrency=5,
        maintain_format=False,
        image_density=300,
        **kwargs
    )
    
    return result

# Run the main function
result = asyncio.run(main())
print(result)
```

Sources: [README.md:301-378](), [py_zerox/pyzerox/core/zerox.py:26-39]()

## Configuration Considerations and Best Practices

When configuring the Python SDK, consider the following best practices:

1. **Resource management**:
   - Setting `cleanup=False` can be useful for debugging but may consume significant disk space
   - The `concurrency` parameter should be balanced based on available system resources

2. **Document formatting**:
   - For documents with tables that span multiple pages, set `maintain_format=True`
   - For documents with complex layouts, a higher `image_density` may improve recognition quality

3. **Model selection**:
   - Models with better vision capabilities (like GPT-4o or Claude 3 Opus) provide better OCR results
   - Smaller models process faster but may have lower accuracy

4. **Security considerations**:
   - Avoid hardcoding API keys in your code; use environment variables or secure credential storage
   - When processing sensitive documents, ensure the `temp_dir` is in a secure location

Sources: [py_zerox/pyzerox/core/zerox.py:86-116](), [README.md:381-423]()

---

# Page: Using LiteLLM Integration

# Using LiteLLM Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [node-zerox/src/handleWarnings.ts](node-zerox/src/handleWarnings.ts)
- [py_zerox/pyzerox/constants/messages.py](py_zerox/pyzerox/constants/messages.py)
- [py_zerox/pyzerox/core/types.py](py_zerox/pyzerox/core/types.py)
- [py_zerox/pyzerox/core/zerox.py](py_zerox/pyzerox/core/zerox.py)
- [py_zerox/pyzerox/processor/__init__.py](py_zerox/pyzerox/processor/__init__.py)
- [py_zerox/pyzerox/processor/pdf.py](py_zerox/pyzerox/processor/pdf.py)
- [py_zerox/pyzerox/processor/utils.py](py_zerox/pyzerox/processor/utils.py)

</details>



This document explains how the Python SDK of Zerox integrates with LiteLLM to support multiple model providers for document OCR and extraction. LiteLLM provides a unified interface to various LLM providers, allowing Zerox to work with different vision models seamlessly.

For information about the full Python SDK configuration options, see [Configuration Options](#4.1).

## What is LiteLLM?

LiteLLM is an open-source library that provides a unified interface to various LLM providers, including OpenAI, Azure OpenAI, Google Gemini, Anthropic Claude, and AWS Bedrock. In Zerox, LiteLLM serves as an abstraction layer that simplifies the process of working with different vision models.

**Diagram: LiteLLM Integration Architecture**

```mermaid
flowchart TD
    subgraph "Zerox Python SDK"
        zerox_func["zerox() function"]
        litellm_model["litellmmodel class"]
    end
    
    subgraph "Model Providers"
        openai["OpenAI API"]
        azure["Azure OpenAI API"]
        bedrock["AWS Bedrock API"]
        gemini["Google Gemini API"]
        vertex["Vertex AI API"]
        claude["Anthropic Claude API"]
    end
    
    LiteLLM["LiteLLM Library"]
    
    zerox_func -->|"Creates"| litellm_model
    litellm_model -->|"Uses"| LiteLLM
    
    LiteLLM -->|"Routes requests to"| openai
    LiteLLM -->|"Routes requests to"| azure
    LiteLLM -->|"Routes requests to"| bedrock
    LiteLLM -->|"Routes requests to"| gemini
    LiteLLM -->|"Routes requests to"| vertex
    LiteLLM -->|"Routes requests to"| claude
```

Sources: [py_zerox/pyzerox/core/zerox.py:78-79](), [README.md:517-518]()

## Setting Up Model Provider Credentials

When using the Python SDK with LiteLLM, you need to set up the appropriate environment variables for your chosen model provider. LiteLLM handles the authentication and API calls to the respective providers based on these credentials.

### Environment Variables by Provider

| Provider | Required Environment Variables | Model Format |
|----------|-------------------------------|--------------|
| OpenAI | `OPENAI_API_KEY` | `gpt-4o`, `gpt-4o-mini` |
| Azure OpenAI | `AZURE_API_KEY`, `AZURE_API_BASE`, `AZURE_API_VERSION` | `azure/deployment-name` |
| Google Gemini | `GEMINI_API_KEY` | `gemini/gemini-1.5-pro` |
| AWS Bedrock | AWS credentials via `aws configure` or env vars | `claude-3-opus-20240229` |
| Vertex AI | GCP credentials via service account | `vertex_ai/gemini-1.5-flash-001` |
| Anthropic | `ANTHROPIC_API_KEY` | `claude-3-opus-20240229` |

Sources: [README.md:318-357](), [py_zerox/pyzerox/constants/messages.py:4-7]()

## How LiteLLM is Used in Zerox

The Python SDK creates a `litellmmodel` instance to handle interactions with the selected model provider. This abstraction layer allows Zerox to work with different vision models without changing its core logic.

**Diagram: LiteLLM Integration Flow**

```mermaid
sequenceDiagram
    participant User
    participant "zerox()" as ZeroxFunc
    participant PDFProcessor
    participant "litellmmodel" as LiteLLMModel
    participant "LiteLLM Library" as LiteLLM
    participant "Model Provider API" as ModelAPI

    User->>ZeroxFunc: Call with file_path, model, credentials
    ZeroxFunc->>ZeroxFunc: Process arguments
    ZeroxFunc->>LiteLLMModel: Create model interface (model=model, **kwargs)
    
    Note over LiteLLMModel: Set system_prompt if custom_system_prompt provided
    
    ZeroxFunc->>PDFProcessor: Convert PDF to images
    
    loop For each image
        ZeroxFunc->>LiteLLMModel: completion(image_path, maintain_format, prior_page)
        LiteLLMModel->>LiteLLM: Make API call
        LiteLLM->>ModelAPI: Send request to provider
        ModelAPI->>LiteLLM: Return completion
        LiteLLM->>LiteLLMModel: Process response
        LiteLLMModel->>ZeroxFunc: Return formatted markdown
    end
    
    ZeroxFunc->>User: Return ZeroxOutput with results
```

Sources: [py_zerox/pyzerox/core/zerox.py:78-79](), [py_zerox/pyzerox/processor/pdf.py:62-67]()

## Using Different Model Providers

### OpenAI

```python
import os
from pyzerox import zerox
import asyncio

# Set environment variables
os.environ["OPENAI_API_KEY"] = "your-api-key"

async def main():
    result = await zerox(
        file_path="path/to/document.pdf",
        model="gpt-4o-mini",  # OpenAI model
    )
    return result

# Run the function
result = asyncio.run(main())
```

### Azure OpenAI

```python
import os
from pyzerox import zerox
import asyncio

# Set environment variables
os.environ["AZURE_API_KEY"] = "your-azure-api-key"
os.environ["AZURE_API_BASE"] = "https://example-endpoint.openai.azure.com"
os.environ["AZURE_API_VERSION"] = "2023-05-15"

async def main():
    result = await zerox(
        file_path="path/to/document.pdf",
        model="azure/gpt-4o-mini",  # Format: azure/deployment-name
    )
    return result

# Run the function
result = asyncio.run(main())
```

### AWS Bedrock

```python
import os
from pyzerox import zerox
import asyncio

# AWS credentials are typically set via aws configure
# or using environment variables:
os.environ["AWS_ACCESS_KEY_ID"] = "your-access-key"
os.environ["AWS_SECRET_ACCESS_KEY"] = "your-secret-key"
os.environ["AWS_REGION"] = "your-region"

async def main():
    result = await zerox(
        file_path="path/to/document.pdf",
        model="claude-3-opus-20240229",  # Claude model on Bedrock
    )
    return result

# Run the function
result = asyncio.run(main())
```

### Google Gemini

```python
import os
from pyzerox import zerox
import asyncio

# Set environment variables
os.environ["GEMINI_API_KEY"] = "your-gemini-api-key"

async def main():
    result = await zerox(
        file_path="path/to/document.pdf",
        model="gemini/gemini-1.5-pro",  # Format: gemini/model-name
    )
    return result

# Run the function
result = asyncio.run(main())
```

Sources: [README.md:302-357]()

## Passing Additional Parameters to LiteLLM

The `zerox` function accepts additional parameters via `**kwargs` that are passed directly to the LiteLLM completion method. This allows you to customize the behavior of the underlying LLM API calls.

**Diagram: Parameter Flow Through Zerox to LiteLLM**

```mermaid
flowchart LR
    User["User Code"] -->|"Call with Parameters"| ZeroxFunc["zerox() function"]
    
    subgraph "User Parameters"
        file_path["file_path"]
        model["model"]
        custom_params["**kwargs (custom parameters)"]
    end
    
    subgraph "Zerox Processing"
        create_model["Create litellmmodel"]
        process_images["Process Images"]
    end
    
    ZeroxFunc -->|"Create Model"| create_model
    create_model -->|"Pass **kwargs"| litellm_model["litellmmodel"]
    ZeroxFunc -->|"Process Document"| process_images
    process_images -->|"Call Completion"| completion["model.completion()"]
    
    litellm_model -->|"Used by"| completion
    completion -->|"Makes API call via"| LiteLLM["LiteLLM Library"]
    LiteLLM -->|"Routes to appropriate"| Provider["Model Provider API"]
```

Sources: [py_zerox/pyzerox/core/zerox.py:38-63](), [py_zerox/pyzerox/processor/pdf.py:36-78]()

### Example with Additional Parameters

```python
import os
from pyzerox import zerox
import asyncio

os.environ["OPENAI_API_KEY"] = "your-api-key"

async def main():
    result = await zerox(
        file_path="path/to/document.pdf",
        model="gpt-4o-mini",
        # Additional parameters passed to LiteLLM
        temperature=0.7,
        max_tokens=4000,
        timeout=120
    )
    return result

# Run the function
result = asyncio.run(main())
```

## Custom System Prompts

You can provide a custom system prompt to override the default system prompt used by Zerox. This is useful for specialized tasks or when you need to provide specific instructions to the model.

```python
import os
from pyzerox import zerox
import asyncio

os.environ["OPENAI_API_KEY"] = "your-api-key"

async def main():
    custom_prompt = """
    For the following document page, extract all text and convert it to markdown format.
    Pay special attention to tables, lists, and headings.
    Preserve the original structure as much as possible.
    """
    
    result = await zerox(
        file_path="path/to/document.pdf",
        model="gpt-4o-mini",
        custom_system_prompt=custom_prompt
    )
    return result

# Run the function
result = asyncio.run(main())
```

Sources: [py_zerox/pyzerox/core/zerox.py:81-83](), [py_zerox/pyzerox/constants/messages.py:18-20]()

## Using Vertex AI with Service Account

For Vertex AI integration, you need to provide Google Cloud credentials, which can be passed as a parameter to the `zerox` function.

```python
import os
import json
from pyzerox import zerox
import asyncio

# Load service account credentials
with open('path/to/vertex_ai_service_account.json', 'r') as file:
    vertex_credentials = json.load(file)

# Convert to JSON string
vertex_credentials_json = json.dumps(vertex_credentials)

async def main():
    result = await zerox(
        file_path="path/to/document.pdf",
        model="vertex_ai/gemini-1.5-flash-001",
        vertex_credentials=vertex_credentials_json
    )
    return result

# Run the function
result = asyncio.run(main())
```

Sources: [README.md:339-357]()

## Error Handling

When using LiteLLM integration, you might encounter various errors related to missing credentials, model access, or API limitations. The Python SDK provides informative error messages to help diagnose these issues.

| Error Type | Description | Resolution |
|------------|-------------|------------|
| Missing Environment Variables | Required credentials are not set | Set the appropriate environment variables for your model provider |
| Model Access Error | The provided model cannot be accessed | Verify your API keys and model availability |
| Non-200 Response | The model API returned an error | Check the error message and provider documentation |
| Completion Error | Error during the completion request | Check provider API status and your request parameters |

Sources: [py_zerox/pyzerox/constants/messages.py:4-54]()

## Performance Considerations

When using LiteLLM integration with Zerox, consider these performance aspects:

1. **Concurrency**: The `concurrency` parameter controls how many pages are processed simultaneously. Higher values may improve throughput but could lead to rate limiting.

2. **Model Selection**: Different models have different performance characteristics and pricing. Less powerful models like `gpt-4o-mini` are faster and cheaper but may produce lower quality results.

3. **Maintain Format**: Setting `maintain_format=True` makes requests run sequentially, which is slower but helps maintain consistent formatting across pages.

4. **Page Selection**: Using the `select_pages` parameter to process only specific pages can reduce processing time and costs.

Sources: [py_zerox/pyzerox/core/zerox.py:25-65](), [py_zerox/pyzerox/processor/pdf.py:81-108]()

## Supported Models

Zerox's Python SDK, through LiteLLM integration, supports a wide range of vision models from different providers:

| Provider | Supported Models |
|----------|------------------|
| OpenAI | GPT-4o, GPT-4o-mini, GPT-4.1, GPT-4.1-mini |
| Azure OpenAI | GPT-4o, GPT-4o-mini, GPT-4.1, GPT-4.1-mini (via deployments) |
| AWS Bedrock | Claude 3 Haiku, Claude 3 Sonnet, Claude 3 Opus |
| Google Gemini | Gemini 1.5 (Flash, Flash-8B, Pro), Gemini 2.0 (Flash, Flash-Lite) |
| Vertex AI | Gemini models via Google Cloud |
| Anthropic | Claude 3 models |

Sources: [README.md:207-232]()

---

# Page: Structured Data Extraction

# Structured Data Extraction

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [assets/cs101.md](assets/cs101.md)
- [assets/cs101.pdf](assets/cs101.pdf)
- [assets/heroImage.png](assets/heroImage.png)
- [examples/node/azure.ts](examples/node/azure.ts)
- [examples/node/bedrock.ts](examples/node/bedrock.ts)
- [examples/node/google.ts](examples/node/google.ts)
- [examples/node/openai.ts](examples/node/openai.ts)
- [node-zerox/src/handleWarnings.ts](node-zerox/src/handleWarnings.ts)
- [node-zerox/src/index.ts](node-zerox/src/index.ts)
- [node-zerox/src/types.ts](node-zerox/src/types.ts)

</details>



## Overview

Zerox provides robust capabilities for extracting structured data from documents based on predefined schemas. This functionality allows you to pull specific information from documents in a structured format instead of getting the full markdown conversion. This page explains how to use the schema-based extraction capabilities to extract structured data from various document types.

This page focuses specifically on the structured data extraction functionality. For information about basic OCR functionality, see [Document Processing Pipeline](#2.1).

Sources: [node-zerox/src/index.ts:362-534](). [README.md:196-204]()

## Extraction Concepts

Structured data extraction in Zerox uses JSON Schema to define the structure of data you want to extract from documents. The extraction process can operate in different modes:

- **Standard Extraction**: Extract data from the entire document at once
- **Per-Page Extraction**: Extract specific data fields from individual pages
- **Direct Image Extraction**: Extract data directly from document images instead of converted text
- **Hybrid Extraction**: Use both image and text data for extraction

### Extraction Flow Diagram

```mermaid
flowchart TB
    subgraph "Input"
        Document["Document File"]
    end
    
    subgraph "Processing"
        Convert["Convert to Images"]
        Schema["JSON Schema\nDefinition"]
        LLM["LLM Processing"]
        Mode{"Extraction Mode"}
    end
    
    subgraph "Output"
        Results["Structured Data\n(JSON)"]
    end
    
    Document --> Convert
    Schema --> Mode
    
    Convert --> Mode
    Mode -->|"Standard\nExtraction"| LLM
    Mode -->|"Per-Page\nExtraction"| LLM
    Mode -->|"Direct Image\nExtraction"| LLM
    Mode -->|"Hybrid\nExtraction"| LLM
    
    LLM --> Results
```

Sources: [node-zerox/src/index.ts:362-518](). [node-zerox/src/types.ts:39-40]()

## Schema Definition

The schema follows the [JSON Schema standard](https://json-schema.org/understanding-json-schema/) and defines the structure of data to be extracted. It's passed as the `schema` parameter to the `zerox` function.

### Schema Components

```mermaid
classDiagram
    class Schema {
        "type": "object"
        "properties": Object
        "required": Array~string~
    }
    
    class Property {
        "type": string
        "description": string
    }
    
    class ObjectProperty {
        "type": "object"
        "properties": Object
        "required": Array~string~
    }
    
    class ArrayProperty {
        "type": "array"
        "items": Object
    }
    
    Schema --> Property: contains
    Schema --> ObjectProperty: contains
    Schema --> ArrayProperty: contains
```

Sources: [examples/node/openai.ts:10-35](). [examples/node/bedrock.ts:10-35](). [examples/node/azure.ts:10-35](). [examples/node/google.ts:10-35]()

## Extraction Process

When you provide a schema parameter to the `zerox` function, the system automatically performs the following steps:

1. Splits the schema into "full document schema" and "per-page schema" components (if `extractPerPage` is provided)
2. Processes the document according to the specified mode (direct image, hybrid, or text-based)
3. Creates extraction tasks for the relevant content
4. Calls the LLM with the content and schema to extract the structured data
5. Merges and formats the extraction results

### Extraction Pipeline

```mermaid
flowchart LR
    Input["Input Document"] --> FileProcess["File Processing"]
    FileProcess --> ModeSelect{"Extraction Mode?"}
    
    ModeSelect -->|"Standard"| FullDoc["Process Full Document"]
    ModeSelect -->|"Per-Page"| Pages["Process Individual Pages"]
    
    Schema["JSON Schema"] --> SchemaSplit["Schema Splitting"]
    SchemaSplit --> FullSchema["Full Doc Schema"]
    SchemaSplit --> PageSchema["Per-Page Schema"]
    
    FullSchema --> FullDoc
    PageSchema --> Pages
    
    FullDoc --> LLM["LLM API Call"]
    Pages --> LLM
    
    LLM --> ResultsProcess["Process Results"]
    ResultsProcess --> MergeResults["Merge Extraction Results"]
    MergeResults --> Output["Final Structured Data"]
```

Sources: [node-zerox/src/index.ts:374-533](). [node-zerox/src/utils.ts:25]()

## Configuration Options

Zerox provides several configuration options specifically for structured data extraction:

| Option | Type | Description |
|--------|------|-------------|
| `schema` | Object | JSON Schema definition for extraction |
| `extractOnly` | Boolean | Set to `true` to only extract structured data (skip OCR) |
| `extractPerPage` | String[] | Fields to extract per page instead of full document |
| `directImageExtraction` | Boolean | Extract directly from images instead of markdown |
| `enableHybridExtraction` | Boolean | Use both image and text for extraction |
| `extractionPrompt` | String | Custom prompt for extraction |
| `extractionModel` | String | Specific model to use for extraction |
| `extractionModelProvider` | String | Provider to use for extraction |
| `extractionCredentials` | Object | Credentials for extraction provider |
| `extractionLlmParams` | Object | Additional parameters for extraction model |

Sources: [node-zerox/src/types.ts:4-42](). [node-zerox/src/index.ts:45-78]()

## Usage Examples

### Basic Extraction

To perform basic structured data extraction, define a schema and call `zerox` with the `schema` parameter:

```javascript
const schema = {
  type: "object",
  properties: {
    title: { type: "string" },
    date: { type: "string" },
    amount: { type: "number" }
  },
  required: ["title", "amount"]
};

const result = await zerox({
  filePath: "path/to/document.pdf",
  credentials: { apiKey: process.env.OPENAI_API_KEY },
  schema: schema
});

console.log(result.extracted); // Access extracted data
```

### Extract-Only Mode

To skip OCR processing and only extract structured data:

```javascript
const result = await zerox({
  filePath: "path/to/document.pdf",
  credentials: { apiKey: process.env.OPENAI_API_KEY },
  schema: schema,
  extractOnly: true
});
```

Sources: [examples/node/openai.ts:37-49](). [examples/node/azure.ts:37-49](). [examples/node/bedrock.ts:37-49](). [examples/node/google.ts:37-49]()

## Advanced Extraction Features

### Per-Page Extraction

The `extractPerPage` option allows you to extract specific fields from individual pages rather than the entire document. This is useful when different pages contain different types of information:

```javascript
const result = await zerox({
  filePath: "path/to/document.pdf",
  credentials: { apiKey: process.env.OPENAI_API_KEY },
  schema: schema,
  extractPerPage: ["field1", "field2"]
});
```

### Direct Image Extraction

The `directImageExtraction` option allows extraction directly from document images instead of first converting to markdown:

```javascript
const result = await zerox({
  filePath: "path/to/document.pdf",
  credentials: { apiKey: process.env.OPENAI_API_KEY },
  schema: schema,
  directImageExtraction: true
});
```

### Hybrid Extraction

The `enableHybridExtraction` option uses both image and text data for extraction, which can improve accuracy for complex documents:

```javascript
const result = await zerox({
  filePath: "path/to/document.pdf",
  credentials: { apiKey: process.env.OPENAI_API_KEY },
  schema: schema,
  enableHybridExtraction: true
});
```

Sources: [node-zerox/src/index.ts:108-115](). [node-zerox/src/index.ts:438-472]()

## Using Different Model Providers

Zerox supports using different model providers for extraction. You can specify a different model and provider specifically for extraction:

```javascript
const result = await zerox({
  filePath: "path/to/document.pdf",
  // Main OCR configuration
  credentials: { apiKey: process.env.OPENAI_API_KEY },
  model: ModelOptions.OPENAI_GPT_4O,
  modelProvider: ModelProvider.OPENAI,
  
  // Extraction-specific configuration
  schema: schema,
  extractionModel: ModelOptions.BEDROCK_CLAUDE_3_HAIKU_2024_03,
  extractionModelProvider: ModelProvider.BEDROCK,
  extractionCredentials: {
    accessKeyId: process.env.AWS_ACCESS_KEY_ID,
    region: process.env.AWS_REGION,
    secretAccessKey: process.env.AWS_SECRET_ACCESS_KEY
  }
});
```

Sources: [node-zerox/src/index.ts:96-99](). [node-zerox/src/types.ts:18-21]()

## Extraction Result Format

The extraction results are returned in the `extracted` property of the `ZeroxOutput` object:

```javascript
{
  completionTime: 1200,
  fileName: 'document',
  inputTokens: 3500,
  outputTokens: 150,
  pages: [...], // OCR results (if not extractOnly)
  extracted: {
    // Your extracted data according to schema
    field1: "value1",
    field2: 123,
    field3: {
      nestedField: "value"
    }
  },
  summary: {
    totalPages: 3,
    ocr: { successful: 3, failed: 0 },
    extracted: { successful: 1, failed: 0 }
  }
}
```

For per-page extraction, results include page numbers:

```javascript
{
  // ... other output properties
  extracted: {
    field1: [
      { page: 1, value: "Page 1 Value" },
      { page: 2, value: "Page 2 Value" }
    ],
    field2: [
      { page: 1, value: 100 }
    ]
  }
}
```

Sources: [node-zerox/src/index.ts:582-612](). [node-zerox/src/types.ts:44-53]()

## Complex Schema Example

Here's an example of a more complex schema for extracting property report data:

```javascript
const schema = {
  type: "object",
  properties: {
    commercial_office: {
      type: "object",
      properties: {
        average: { type: "string" },
        median: { type: "string" },
      },
      required: ["average", "median"],
    },
    transactions_by_quarter: {
      type: "array",
      items: {
        type: "object",
        properties: {
          quarter: { type: "string" },
          transactions: { type: "integer" },
        },
        required: ["quarter", "transactions"],
      },
    },
    year: { type: "integer" },
  },
  required: ["commercial_office", "transactions_by_quarter", "year"],
};
```

Sources: [examples/node/openai.ts:10-35](). [examples/node/azure.ts:10-35](). [examples/node/bedrock.ts:10-35](). [examples/node/google.ts:10-35]()

## Implementation Details

Under the hood, the extraction functionality works by:

1. Creating an instance of the appropriate model using the `createModel` factory function
2. Preparing the data according to the extraction mode (full document, per-page, direct image, or hybrid)
3. Making LLM API calls with the appropriate content and schema
4. Processing and combining the extraction results

The `splitSchema` function separates the schema into full document and per-page components based on the `extractPerPage` parameter.

```mermaid
sequenceDiagram
    participant User as "Client Code"
    participant Zerox as "zerox function"
    participant Util as "Utility Functions"
    participant Model as "Model Interface"
    participant LLM as "LLM Provider"
    
    User->>Zerox: Call with schema
    Zerox->>Util: splitSchema(schema, extractPerPage)
    Util-->>Zerox: fullDocSchema, perPageSchema
    
    Zerox->>Model: createModel(credentials, params)
    Model-->>Zerox: modelInstance
    
    alt Per-Page Extraction
        loop For each page
            Zerox->>Model: getCompletion(EXTRACTION, inputs[i])
            Model->>LLM: API Call
            LLM-->>Model: Raw Response
            Model-->>Zerox: Processed Response
        end
    else Full Document Extraction
        Zerox->>Model: getCompletion(EXTRACTION, input)
        Model->>LLM: API Call
        LLM-->>Model: Raw Response
        Model-->>Zerox: Processed Response
    end
    
    Zerox->>Zerox: Merge Results
    Zerox-->>User: ZeroxOutput with extracted data
```

Sources: [node-zerox/src/index.ts:374-533](). [node-zerox/src/utils.ts:25]()

## Limitations and Requirements

- Schema is required for extraction mode (`extractOnly: true`)
- Hybrid extraction cannot be used with direct image extraction or extract-only mode
- Hybrid extraction requires a schema
- Maintain format is not supported in extraction mode

Sources: [node-zerox/src/index.ts:108-121]()

---

# Page: Advanced Features

# Advanced Features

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



This document covers the advanced capabilities of the Zerox OCR system beyond basic document processing. Here we explore specialized extraction methods, performance optimization techniques, and configuration options that enable more sophisticated document processing workflows. For basic usage and setup information, see [Overview](#1) and [Architecture](#2).

## 1. Direct Image Extraction

Direct image extraction allows Zerox to extract structured data directly from document images without first converting them to markdown text. This approach can improve accuracy and performance in cases where the visual layout of the document contains important information.

```mermaid
flowchart LR
    subgraph "DirectImageExtractionFlow"
        A["Input Document"] --> B["convertFileToPdf"]
        B --> C["convertPdfToImages"]
        C --> D["ImagePaths[]"]
        D --> E["dataExtraction"]
        E --> F["extractionModelInstance.getCompletion"]
        F --> G["Extracted JSON"]
    end
```

Sources: [node-zerox/src/index.ts:439-442](), [node-zerox/src/index.ts:123]()

### Configuration

To enable direct image extraction, set the `directImageExtraction` parameter to `true` when calling the `zerox` function:

```javascript
const result = await zerox({
  filePath: "path/to/document.pdf",
  directImageExtraction: true,
  schema: {
    // Your extraction schema
  },
  credentials: {
    apiKey: "your-api-key"
  }
});
```

Direct image extraction is automatically enabled when `extractOnly` is set to `true`.

### Use Cases

- Documents with complex layouts or tables where visual context is important
- Forms where field positions carry meaning
- Documents where OCR text conversion might lose structural information

## 2. Hybrid Extraction

Hybrid extraction combines both the visual information from document images with the textual content extracted through OCR. This approach leverages the strengths of both methods to achieve more accurate and comprehensive data extraction.

```mermaid
flowchart TD
    subgraph "HybridExtractionProcess"
        A["Document"] --> B["convertPdfToImages"]
        A --> C["OCR Processing"]
        
        B --> |"imagePaths[]"| D["HybridInput Object"]
        C --> |"pages[].content"| D
        
        D --> E["extractionModelInstance.getCompletion"]
        E --> F["Structured Data Result"]
    end
```

Sources: [node-zerox/src/index.ts:442-445](), [node-zerox/src/index.ts:459-467]()

### Implementation

Hybrid extraction creates a composite input for the LLM that contains both the image paths and the OCR-extracted text. This is implemented through the `HybridInput` type that combines these data sources:

```mermaid
classDiagram
    class "HybridInput" {
        +string[] imagePaths
        +string text
    }
```

Sources: [node-zerox/src/types.ts:194-197]()

### Configuration

To enable hybrid extraction, set the `enableHybridExtraction` parameter to `true`:

```javascript
const result = await zerox({
  filePath: "path/to/document.pdf",
  enableHybridExtraction: true,
  schema: {
    // Your extraction schema
  },
  credentials: {
    apiKey: "your-api-key"
  }
});
```

**Note**: Hybrid extraction requires a schema and cannot be used with direct image extraction or extract-only mode.

Sources: [node-zerox/src/index.ts:108-113]()

## 3. Per-Page Extraction

Zerox supports extracting structured data on a per-page basis rather than from the entire document at once. This is particularly useful for documents where each page contains distinct information that should be processed separately.

```mermaid
flowchart LR
    subgraph "PerPageExtraction"
        A["Document"] --> B["Split Schema"]
        B --> C["perPageSchema"]
        B --> D["fullDocSchema"]
        
        E["Document Pages"] --> |"For each page"| F["processExtraction"]
        C --> F
        F --> G["Extracted Page Data"]
        
        G --> H["Merge Results"]
        H --> I["Final Structured Data"]
    end
```

Sources: [node-zerox/src/index.ts:374-378](), [node-zerox/src/index.ts:380-435]()

### Configuration

To extract data per page, provide an array of field names in the `extractPerPage` parameter:

```javascript
const result = await zerox({
  filePath: "path/to/document.pdf",
  schema: {
    properties: {
      lineItems: { type: "array" },
      invoiceNumber: { type: "string" },
      date: { type: "string" },
      total: { type: "number" }
    }
  },
  extractPerPage: ["lineItems"], // Extract line items per page
  credentials: {
    apiKey: "your-api-key"
  }
});
```

This will extract the specified fields from each page separately, while extracting other fields from the entire document.

Sources: [node-zerox/src/index.ts:437-454]()

## 4. Format Maintenance Across Pages

The `maintainFormat` option helps preserve consistent formatting across multi-page documents, particularly useful for documents with tables or structured content that spans multiple pages.

```mermaid
sequenceDiagram
    participant "Page 1" as P1
    participant "Page 2" as P2
    participant "Page 3" as P3
    participant "zerox" as Z
    participant "LLM" as L
    
    Z->>P1: Process first page
    Z->>L: Request with page 1 image
    L-->>Z: Return markdown for page 1
    
    Z->>P2: Process second page
    Z->>L: Request with page 2 image AND page 1 markdown
    Note right of L: Uses prior page markdown as context
    L-->>Z: Return markdown for page 2 that matches page 1 style
    
    Z->>P3: Process third page
    Z->>L: Request with page 3 image AND page 2 markdown
    L-->>Z: Return markdown for page 3
```

Sources: [node-zerox/src/index.ts:338-346](), [README.md:137-141]()

### How It Works

When `maintainFormat` is enabled, Zerox processes pages sequentially rather than concurrently. The output of each page is passed as context to the next page, helping the LLM maintain consistent formatting:

1. First page is processed normally
2. For subsequent pages, the output of the previous page is included as context
3. This forces the LLM to maintain the same formatting style across pages

### Performance Considerations

Enabling `maintainFormat` increases processing time as pages must be processed sequentially rather than in parallel. This option is recommended only when formatting consistency is critical, such as with complex tables spanning multiple pages.

```javascript
const result = await zerox({
  filePath: "path/to/document.pdf",
  maintainFormat: true,
  credentials: {
    apiKey: "your-api-key"
  }
});
```

## 5. Advanced Image Processing

Zerox includes several advanced image processing features to improve OCR accuracy and handle challenging document formats.

### Image Orientation Correction

Zerox can automatically detect and correct image orientation using Tesseract's orientation detection capabilities:

```mermaid
flowchart LR
    A["Image"] --> B["determineOptimalRotation"]
    B --> C["Tesseract Scheduler"]
    C --> D["orientation_degrees"]
    D --> E["image.rotate()"]
    E --> F["Correctly Oriented Image"]
```

Sources: [node-zerox/src/utils/image.ts:51-70]()

### Image Compression

For large documents, Zerox can automatically compress images to a specified maximum size while preserving quality:

```mermaid
flowchart TD
    A["Image Buffer"] --> B["Check Size"]
    B --> C{"Size > MaxSize?"}
    C -->|"Yes"| D["Compress with Sharp"]
    C -->|"No"| E["Use Original"]
    D --> F["Reduce Quality"]
    F --> G{"Size > MaxSize?"}
    G -->|"Yes"| F
    G -->|"No"| H["Return Compressed Image"]
    E --> H
```

Sources: [node-zerox/src/utils/image.ts:78-114]()

### Tall Image Splitting

Zerox automatically detects and splits excessively tall images into manageable chunks for better LLM processing:

```mermaid
flowchart TD
    A["Image"] --> B["Check Aspect Ratio"]
    B --> C{"aspectRatio > THRESHOLD?"}
    C -->|"No"| D["Use Original"]
    C -->|"Yes"| E["Analyze Empty Spaces"]
    E --> F["Determine Split Points"]
    F --> G["Split Image into Sections"]
    G --> H["Return Image Sections"]
    D --> I["Return Single Image"]
    H --> J["Process Each Section"]
    I --> J
```

Sources: [node-zerox/src/utils/image.ts:116-231]()

### Configuration

These image processing features can be controlled with the following parameters:

```javascript
const result = await zerox({
  filePath: "path/to/document.pdf",
  correctOrientation: true, // Default: true
  maxImageSize: 15, // Maximum image size in MB, default: 15
  trimEdges: true, // Trim whitespace around content, default: true
  maxTesseractWorkers: 4, // Control number of Tesseract workers
  credentials: {
    apiKey: "your-api-key"
  }
});
```

## 6. Multi-Provider Model Support

Zerox supports multiple LLM providers for both OCR and extraction tasks, allowing you to choose the best model for your specific needs.

```mermaid
flowchart LR
    subgraph "ModelProviderArchitecture"
        Z["zerox()"] --> CF["createModel Factory"]
        CF --> MP{"modelProvider"}
        MP -->|"OPENAI"| OM["OpenAIModel"]
        MP -->|"AZURE"| AM["AzureModel"]
        MP -->|"BEDROCK"| BM["BedrockModel"]
        MP -->|"GOOGLE"| GM["GoogleModel"]
        
        OM --> OC["OpenAI API"]
        AM --> AC["Azure OpenAI API"]
        BM --> BC["AWS Bedrock API"] 
        GM --> GC["Google Gemini API"]
    end
```

Sources: [node-zerox/src/index.ts:244-249](), [node-zerox/src/index.ts:367-372]()

### Model Configuration

Zerox allows you to use different models for OCR and extraction tasks:

```javascript
const result = await zerox({
  filePath: "path/to/document.pdf",
  
  // OCR model configuration
  modelProvider: ModelProvider.OPENAI,
  model: ModelOptions.OPENAI_GPT_4O,
  credentials: {
    apiKey: "your-openai-api-key"
  },
  
  // Extraction model configuration (can be different)
  extractionModelProvider: ModelProvider.BEDROCK,
  extractionModel: ModelOptions.BEDROCK_CLAUDE_3_SONNET_2024_10,
  extractionCredentials: {
    accessKeyId: "your-aws-access-key",
    secretAccessKey: "your-aws-secret-key",
    region: "us-east-1"
  },
  
  schema: {
    // Your extraction schema
  }
});
```

### Supported Models

Zerox supports multiple models across different providers:

| Provider | Models |
|----------|--------|
| OpenAI | GPT-4o, GPT-4o-mini, GPT-4.1, GPT-4.1-mini |
| Azure OpenAI | Same as OpenAI (deployed on Azure) |
| AWS Bedrock | Claude 3 Haiku, Claude 3 Sonnet, Claude 3 Opus |
| Google | Gemini 1.5 (Flash, Flash-8B, Pro), Gemini 2.0 (Flash, Flash-Lite) |

Sources: [node-zerox/src/types.ts:81-102](), [README.md:210-232]()

## 7. Customizing Extraction Behavior

Zerox provides several options to customize the extraction process for specific document types or data requirements.

### Error Handling Modes

You can control how Zerox handles errors during processing:

```javascript
const result = await zerox({
  filePath: "path/to/document.pdf",
  errorMode: ErrorMode.THROW, // Stop on first error
  // Alternative: ErrorMode.IGNORE - Continue processing other pages
  credentials: {
    apiKey: "your-api-key"
  }
});
```

Sources: [node-zerox/src/index.ts:321-323](), [node-zerox/src/types.ts:169-172]()

### Controlling Concurrency

For performance optimization, you can adjust the number of pages processed concurrently:

```javascript
const result = await zerox({
  filePath: "path/to/document.pdf",
  concurrency: 5, // Process 5 pages at a time
  credentials: {
    apiKey: "your-api-key"
  }
});
```

Sources: [node-zerox/src/index.ts:348-357]()

### Selecting Specific Pages

You can process only specific pages from a document:

```javascript
const result = await zerox({
  filePath: "path/to/document.pdf",
  pagesToConvertAsImages: [1, 3, 5], // Only process pages 1, 3, and 5
  credentials: {
    apiKey: "your-api-key"
  }
});
```

Sources: [node-zerox/src/index.ts:194-202]()

## 8. Handling Structured Data Files

Zerox includes special handling for structured data files like Excel spreadsheets.

```mermaid
flowchart TD
    A["Input File"] --> B{"isStructuredDataFile?"}
    B -->|"Yes (Excel)"| C["extractPagesFromStructuredDataFile"]
    B -->|"No"| D["Convert to Images"]
    
    C --> E["convertExcelToHtml"]
    E --> F["HTML Representation"]
    F --> G["Create Pages"]
    
    D --> H["Process with OCR"]
    
    G --> I["Return Pages"]
    H --> I
```

Sources: [node-zerox/src/index.ts:165-166](), [node-zerox/src/utils/file.ts:202-268]()

### Excel Processing

For Excel files, Zerox converts each sheet to HTML table representation:

1. The file is read using the `xlsx` library
2. Each sheet is converted to an HTML table
3. Tables maintain structure without requiring image conversion
4. Each sheet becomes a separate page in the output

This approach preserves the tabular structure of spreadsheets more accurately than image-based OCR.

Sources: [node-zerox/src/utils/file.ts:355-362](), [node-zerox/src/utils/file.ts:366-368]()

## 9. Custom File Type Support

Zerox supports a wide range of file types through its document conversion pipeline.

### File Type Detection and Conversion

Zerox intelligently handles different file types through a multi-stage conversion process:

```mermaid
flowchart TD
    A["Input File"] --> B["downloadFile"]
    B --> C["File Type Detection"]
    C --> D{"File Type?"}
    
    D -->|"PDF"| E["Direct PDF Processing"]
    D -->|"Image (.jpg, .png)"| F["Direct Image Processing"]
    D -->|"HEIC"| G["convertHeicToJpeg"]
    D -->|"Excel"| H["extractPagesFromStructuredDataFile"]
    D -->|"Other (doc, ppt, etc.)"| I["convertFileToPdf"]
    
    E --> J["convertPdfToImages"]
    F --> K["Image Processing"]
    G --> K
    I --> J
    
    J --> L["Image Preparation"]
    K --> L
    H --> M["Return Pages"]
    
    L --> N["Process with LLM"]
    N --> M
```

Sources: [node-zerox/src/index.ts:169-233](), [node-zerox/src/utils/file.ts:122-144](), [README.md:488-513]()

### Converting Office Documents

Zerox uses LibreOffice for converting various document formats to PDF:

- Word documents (.doc, .docx)
- PowerPoint presentations (.ppt, .pptx)
- Text formats (.rtf, .txt)
- And many more

The conversion is handled automatically, making it easy to process virtually any document format.

Sources: [node-zerox/scripts/install-dependencies.js:68-84]()

## 10. Advanced Configuration Reference

Below is a comprehensive reference of all advanced configuration options available in Zerox:

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `directImageExtraction` | boolean | false | Extract data directly from images instead of markdown |
| `enableHybridExtraction` | boolean | false | Use both image and text data for extraction |
| `extractOnly` | boolean | false | Only perform data extraction (no OCR to markdown) |
| `extractPerPage` | string[] | undefined | Fields to extract per page instead of full document |
| `maintainFormat` | boolean | false | Maintain consistent formatting across pages |
| `maxImageSize` | number | 15 | Maximum image size in MB for compression |
| `maxRetries` | number | 1 | Number of retries for failed requests |
| `maxTesseractWorkers` | number | -1 | Maximum number of Tesseract workers (-1 = auto) |
| `correctOrientation` | boolean | true | Detect and correct image orientation |
| `trimEdges` | boolean | true | Trim whitespace around document content |
| `errorMode` | ErrorMode | IGNORE | How to handle errors (THROW or IGNORE) |
| `concurrency` | number | 10 | Number of pages to process concurrently |
| `pagesToConvertAsImages` | number \| number[] | -1 | Specific pages to process (-1 = all pages) |

Sources: [node-zerox/src/index.ts:45-77](), [node-zerox/src/types.ts:4-42]()

---

# Page: Testing and Performance

# Testing and Performance

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.editorconfig](.editorconfig)
- [jest.config.js](jest.config.js)
- [node-zerox/tests/README.md](node-zerox/tests/README.md)
- [node-zerox/tests/data/1-pages.pdf](node-zerox/tests/data/1-pages.pdf)
- [node-zerox/tests/index.ts](node-zerox/tests/index.ts)
- [node-zerox/tests/performance.test.ts](node-zerox/tests/performance.test.ts)
- [node-zerox/tests/utils.ts](node-zerox/tests/utils.ts)
- [shared/inputs/0001.png](shared/inputs/0001.png)
- [shared/inputs/0002.pdf](shared/inputs/0002.pdf)
- [shared/outputs/0001.md](shared/outputs/0001.md)
- [shared/outputs/0002.md](shared/outputs/0002.md)
- [shared/test.json](shared/test.json)

</details>



This document covers the testing framework and performance measurement capabilities of the Zerox document OCR and extraction system. It explains how functional tests verify extraction accuracy and how performance tests measure processing efficiency with different configurations.

For information about setting up the development environment, see [Development](#8).

## Test Framework Overview

Zerox includes comprehensive test infrastructure for verifying both functional accuracy and performance characteristics of the OCR system. The testing framework evaluates the system's ability to correctly extract text from various document formats and measures processing efficiency under different configurations.

### Test System Architecture

```mermaid
flowchart TD
    TestJson["shared/test.json"]
    TestInputs["Test Documents (shared/inputs)"]
    IndexTs["node-zerox/tests/index.ts"]
    UtilsTs["node-zerox/tests/utils.ts"]
    ZeroxFunc["zerox() Function"]
    OutputDir["Results Output Directory"]
    
    TestJson -->|"Provides expectedKeywords"| IndexTs
    TestInputs -->|"Provides document files"| IndexTs
    IndexTs -->|"Calls zerox with filePath, model"| ZeroxFunc
    IndexTs -->|"Passes ocrResult.pages & expectedKeywords"| UtilsTs
    UtilsTs -->|"Returns keywordCounts"| IndexTs
    ZeroxFunc -->|"Returns {pages with content}"| IndexTs
    IndexTs -->|"Writes output.json"| OutputDir
```

The key components of the test framework include:

- `shared/test.json`: Contains test definitions with document references and expected extraction results
- `node-zerox/tests/index.ts`: The main test runner that orchestrates test execution
- `node-zerox/tests/utils.ts`: Includes helper functions like `compareKeywords` for verification
- `node-zerox/tests/performance.test.ts`: Specialized tests for measuring processing performance

Sources: `node-zerox/tests/index.ts`, `node-zerox/tests/utils.ts`, `shared/test.json`, `node-zerox/tests/README.md`

## Test Data Structure

The test data is organized in a JSON file that maps test document files to expected keywords that should appear in the extracted text.

### Expected Keywords Format

The `shared/test.json` file defines the test inputs and expected outputs:

```json
[
  {
    "file": "0001.png",
    "expectedKeywords": [
      [
        "Department of the Treasury",
        "Internal Revenue Service",
        "U.S. Individual Income Tax Return",
        "2023",
        "OMB No. 1545-0074",
        "JOSEPH R",
        "BIDEN JR",
        ...
      ]
    ]
  },
  {
    "file": "0002.pdf",
    "expectedKeywords": [
      [
        "Deloitte",
        "Quality System Audit for BioTech Innovations (Pty) Ltd",
        "02 October 2024",
        ...
      ]
    ]
  }
]
```

Each test entry includes:
- `file`: Filename in the `shared/inputs` directory
- `expectedKeywords`: A nested array structure where each inner array represents keywords for a single page of the document

Sources: `shared/test.json`

## Functional Testing

The functional testing approach in Zerox verifies OCR accuracy by comparing extracted text against expected keywords.

### Keyword Verification Process

```mermaid
flowchart TB
    TestMain["Test Main (node-zerox/tests/index.ts)"]
    TestJson["shared/test.json"]
    InputDir["shared/inputs/*.pdf,*.png"]
    ZeroxFunc["zerox({filePath, model, ...})"]
    CompareFunc["compareKeywords(pages, expectedKeywords)"]
    Results["Test Results"]
    OutputJson["output.json"]
    
    TestJson -->|"1. Read testInputs"| TestMain
    InputDir -->|"2. Get filePath"| TestMain
    TestMain -->|"3. Call"| ZeroxFunc
    ZeroxFunc -->|"4. Return {pages, summary}"| TestMain
    TestMain -->|"5. Pass results & expected"| CompareFunc
    CompareFunc -->|"6. Return keywordCounts"| TestMain
    TestMain -->|"7. Calculate metrics"| Results
    Results -->|"8. Write to"| OutputJson
```

The functional test process follows these steps:

1. Read test definitions from `shared/test.json`
2. For each test document, call the `zerox` function with appropriate parameters
3. Pass the OCR result pages and expected keywords to the `compareKeywords` function
4. Calculate accuracy metrics based on found vs. missing keywords
5. Output results to the console and to a JSON file

The `compareKeywords` function in `node-zerox/tests/utils.ts` is central to the verification process:

```typescript
export const compareKeywords = (
  pages: Page[],
  expectedKeywords: string[][]
) => {
  const keywordCounts: {
    keywordsFound: string[];
    keywordsMissing: string[];
    page: number;
    totalKeywords: number;
  }[] = [];

  for (let i = 0; i < expectedKeywords.length; i++) {
    const page = pages[i];
    const keywords = expectedKeywords[i];
    const keywordsFound: string[] = [];
    const keywordsMissing: string[] = [];

    if (page && keywords && page.content !== undefined) {
      const pageContent = page.content.toLowerCase();

      keywords.forEach((keyword) => {
        if (pageContent.includes(keyword.toLowerCase())) {
          keywordsFound.push(keyword);
        } else {
          keywordsMissing.push(keyword);
        }
      });
    }

    keywordCounts.push({
      keywordsFound,
      keywordsMissing,
      page: i + 1,
      totalKeywords: keywords.length,
    });
  }

  return keywordCounts;
};
```

The function compares each expected keyword against the extracted text content using simple string inclusion checks, creating a record of which keywords were found and which were missed.

Sources: `node-zerox/tests/utils.ts`, `node-zerox/tests/index.ts`

### Accuracy Metrics

The test framework calculates several accuracy metrics:

| Metric | Description | Calculation |
|--------|-------------|-------------|
| Keywords Found | Number of expected keywords found in OCR text | Count of matching keywords |
| Keywords Missing | Number of expected keywords not found | Count of non-matching keywords |
| Accuracy Percentage | Overall extraction accuracy | `(Keywords Found / Total Keywords) × 100%` |

The overall accuracy is calculated across all test documents:

```typescript
const totalKeywordsFound = filteredResults.reduce(
  (sum, result) =>
    sum +
    (result?.keywordCounts?.reduce(
      (s, page) => s + (page.keywordsFound?.length ?? 0),
      0
    ) ?? 0),
  0
);
const totalKeywordsMissing = filteredResults.reduce(
  /* Similar calculation for missing keywords */
);
const totalKeywords = totalKeywordsFound + totalKeywordsMissing;
const overallAccuracy =
  totalKeywords > 0
    ? ((totalKeywordsFound / totalKeywords) * 100).toFixed(2) + "%"
    : "N/A";
```

Sources: `node-zerox/tests/index.ts`

## Performance Testing

The performance testing framework measures how efficiently Zerox processes documents with different configurations.

### Performance Test Implementation

```mermaid
flowchart TD
    PerformanceTest["node-zerox/tests/performance.test.ts"]
    TestCases["Test Cases (pages, concurrency)"]
    MockOpenAI["MockOpenAIModel"]
    RunTest["runPerformanceTest(pages, concurrency)"]
    ZeroxCall["zerox({cleanup, concurrency, filePath, model})"]
    Timer["console.time/timeEnd"]
    Metrics["Performance Metrics"]
    ComparisonTable["Results Comparison Table"]
    
    PerformanceTest -->|"Defines"| TestCases
    PerformanceTest -->|"Mocks"| MockOpenAI
    TestCases -->|"Each case calls"| RunTest
    RunTest -->|"Starts"| Timer
    RunTest -->|"Calls"| ZeroxCall
    MockOpenAI -->|"Returns mock responses"| ZeroxCall
    ZeroxCall -->|"Processes document"| Metrics
    Timer -->|"Records duration"| Metrics
    RunTest -->|"Calculates avgTimePerPage"| Metrics
    Metrics -->|"Populated into"| ComparisonTable
```

The performance tests use Jest to mock the OpenAI model, allowing for controlled timing measurements without actual API calls:

```typescript
// Mock implementation in node-zerox/tests/performance.test.ts
jest.mock("../src/models/openAI", () => {
  return {
    __esModule: true,
    default: class MockOpenAIModel {
      async getCompletion() {
        await new Promise((resolve) => setTimeout(resolve, MOCK_OPENAI_TIME));
        return {
          content:
            "# Mocked Content\n\nThis is a mocked response for testing purposes.",
          inputTokens: 100,
          outputTokens: 50,
        };
      }
    },
  };
});
```

The performance tests examine a matrix of document sizes and concurrency settings:

```typescript
const testCases = [
  { pages: 1, concurrency: 20 },
  { pages: 10, concurrency: 20 },
  { pages: 20, concurrency: 20 },
  // Additional test cases with varying page counts and concurrency
  { pages: 100, concurrency: 50 },
];
```

For each test case, the system processes a document with the specified number of pages and concurrency level, then measures the time taken.

Sources: `node-zerox/tests/performance.test.ts`

### Performance Metrics

The performance tests collect and analyze several key metrics:

| Metric | Description | Calculation |
|--------|-------------|-------------|
| Total Duration | Processing time for the document (ms) | `endTime - startTime` |
| Average Time per Page | Time per page (ms) | `duration / numPages` |
| Success Rate | Percentage of pages successfully processed | `(successful / totalPages) * 100` |

These metrics are stored for each test case and then compiled into a comparison table to evaluate the impact of different configurations.

Sources: `node-zerox/tests/performance.test.ts`

### Concurrency Impact Analysis

A key focus of the performance testing is understanding how concurrency settings affect processing speed:

```typescript
// Create performance comparison table showing impact of concurrency
const comparisonTable = Array.from(new Set(testCases.map((tc) => tc.pages)))
  .sort((a, b) => a - b)
  .map((pages) => {
    const c20 = allResults.find(
      (r) => r.numPages === pages && r.concurrency === 20
    );
    const c50 = allResults.find(
      (r) => r.numPages === pages && r.concurrency === 50
    );
    return {
      Pages: pages,
      "Time (concurrency=20) (s)": c20
        ? (c20.duration / 1000).toFixed(2)
        : "N/A",
      "Time (concurrency=50) (s)": c50
        ? (c50.duration / 1000).toFixed(2)
        : "N/A",
      Improvement:
        c20 && c50
          ? `${((1 - c50.duration / c20.duration) * 100).toFixed(1)}%`
          : "N/A",
    };
  });
```

The output compares processing times between different concurrency levels and calculates the percentage improvement, helping to identify optimal settings for different document sizes.

Sources: `node-zerox/tests/performance.test.ts`

## Running Tests

### Test Execution Commands

Tests can be run using npm scripts defined in the package.json:

| Test Type | Command | Description |
|-----------|---------|-------------|
| Functional Tests | `npm run test` | Runs OCR on test files and compares results against expected keywords |
| Performance Tests | `npm run test:performance` | Measures processing time with different document sizes and concurrency levels |

Sources: `node-zerox/tests/README.md`

### Requirements

To run the functional tests, you need:

1. An OpenAI API key in a `.env` file within the `node-zerox` directory:
   ```
   OPENAI_API_KEY=your_api_key_here
   ```

2. Test documents in the `shared/inputs` directory (these are included in the repository)

The performance tests do not require an actual API key since they use mocked responses.

Sources: `node-zerox/tests/README.md`, `node-zerox/tests/index.ts`

### Adding New Tests

To add a new test case:

1. Add the test document to `shared/inputs/` (e.g., `0005.pdf`)
2. Update `shared/test.json` with the document details:
   ```json
   {
     "file": "your_file.ext",
     "expectedKeywords": [
       ["keyword1_page1", "keyword2_page1"],
       ["keyword1_page2", "keyword2_page2"]
     ]
   }
   ```
3. Run the test script with `npm run test` to verify extraction

Sources: `node-zerox/tests/README.md`, `shared/test.json`

## Performance Considerations

Based on the performance testing framework, several factors affect Zerox's processing efficiency:

### Concurrency Optimization

Concurrency is a key factor in performance optimization:

- Higher concurrency typically improves throughput up to a hardware-dependent limit
- The optimal concurrency level varies based on document size and complexity
- The default concurrency level should be adjusted based on available system resources

### Document Characteristics Impact

Document properties significantly affect processing performance:

| Factor | Impact |
|--------|--------|
| Number of Pages | Processing time scales approximately linearly with page count |
| Image Quality | Higher quality images result in more accurate and often faster extraction |
| Document Complexity | Complex layouts or tables may require more processing time |
| File Format | Different formats (PDF, PNG, etc.) may have different preprocessing overhead |

### Model Selection Considerations

The choice of LLM model affects both accuracy and performance:

- More powerful models typically provide better extraction accuracy but may have longer response times
- Performance tests help identify the optimal model for specific document types and requirements

Sources: `node-zerox/tests/performance.test.ts`

## Test Output Interpretation

When running the test suite, the system generates detailed output showing accuracy metrics for each test document:

```
-------------------------------------------------------------
Test complete in 42.32 seconds
Overall accuracy: 91.24%
Pages tested: 36
-------------------------------------------------------------
┌─────────┬──────────────┬───────────────┬─────────────────┬─────────────┐
│ (index) │   fileName   │ keywordsFound │ keywordsMissing │ percentage  │
├─────────┼──────────────┼───────────────┼─────────────────┼─────────────┤
│    0    │  '0001.png'  │      67       │        3        │  '95.71%'   │
│    1    │  '0002.pdf'  │      23       │        1        │  '95.83%'   │
│    2    │  '0003.pdf'  │      45       │        4        │  '91.84%'   │
│    3    │  '0004.pdf'  │      58       │        7        │  '89.23%'   │
└─────────┴──────────────┴───────────────┴─────────────────┴─────────────┘
-------------------------------------------------------------
Full test results are available in /path/to/results
-------------------------------------------------------------
```

For performance tests, the output includes a comparison table showing how different concurrency settings affect processing time:

```
=== FINAL PERFORMANCE COMPARISON ===
┌─────────┬───────┬────────────────────────┬────────────────────────┬─────────────┐
│ (index) │ Pages │ Time (concurrency=20)  │ Time (concurrency=50)  │ Improvement │
├─────────┼───────┼────────────────────────┼────────────────────────┼─────────────┤
│    0    │   1   │        '0.86 s'        │        '0.45 s'        │   '47.7%'   │
│    1    │  10   │        '4.21 s'        │        '2.31 s'        │   '45.1%'   │
│    2    │  20   │        '8.39 s'        │        '4.83 s'        │   '42.4%'   │
│    3    │  50   │       '19.78 s'        │       '10.23 s'        │   '48.3%'   │
│    4    │  100  │       '38.53 s'        │       '20.95 s'        │   '45.6%'   │
└─────────┴───────┴────────────────────────┴────────────────────────┴─────────────┘
```

More detailed test results are saved as JSON files in the results directory, enabling further analysis of specific tests.

Sources: `node-zerox/tests/index.ts`, `node-zerox/tests/performance.test.ts`

---

# Page: Development

# Development

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.editorconfig](.editorconfig)
- [.gitignore](.gitignore)
- [.npmignore](.npmignore)
- [.pre-commit-config.yaml](.pre-commit-config.yaml)
- [commitlint.config.js](commitlint.config.js)
- [node-zerox/tests/index.ts](node-zerox/tests/index.ts)
- [node-zerox/tests/performance.test.ts](node-zerox/tests/performance.test.ts)
- [node-zerox/tests/utils.ts](node-zerox/tests/utils.ts)
- [shared/inputs/0001.png](shared/inputs/0001.png)
- [shared/inputs/0002.pdf](shared/inputs/0002.pdf)
- [shared/outputs/0001.md](shared/outputs/0001.md)
- [shared/outputs/0002.md](shared/outputs/0002.md)

</details>



This page provides guidelines for contributing to the zerox project, covering development environment setup, coding conventions, testing procedures, and contribution workflows. For information about using the zerox APIs, refer to [Node.js SDK](#3) and [Python SDK](#4).

## Setting Up Your Development Environment

To contribute to zerox, you'll need to set up development environments for both the Node.js and Python components of the project.

### Prerequisites

- Node.js (14.x or later recommended)
- Python 3.8 or later
- Git

### Clone and Setup

1. Clone the repository:
   ```bash
   git clone https://github.com/getomni-ai/zerox.git
   cd zerox
   ```

2. Install Node.js dependencies:
   ```bash
   cd node-zerox
   npm install
   ```

3. Install Python dependencies:
   ```bash
   cd ../py_zerox
   pip install -e .
   ```

4. Install pre-commit hooks:
   ```bash
   pip install pre-commit
   pre-commit install
   ```

Sources: [.gitignore](), [.npmignore]()

## Project Structure

The zerox repository is organized into several key components:

```mermaid
flowchart TD
    subgraph "Repository Structure"
        root["zerox/"]
        node["node-zerox/"]
        py["py_zerox/"]
        shared["shared/"]
        assets["assets/"]
        
        root --> node
        root --> py
        root --> shared
        root --> assets
        
        node --> node_src["src/: Source code"]
        node --> node_dist["dist/: Compiled output"]
        node --> node_tests["tests/: Test files"]
        
        py --> py_src["pyzerox/: Source code"]
        py --> py_tests["tests/: Test files"]
        
        shared --> inputs["inputs/: Test documents"]
        shared --> outputs["outputs/: Reference outputs"]
    end
```

### Key Components

- **node-zerox/**: Main Node.js implementation
  - **src/**: TypeScript source files
  - **dist/**: Compiled JavaScript output
  - **tests/**: Test files and testing utilities

- **py_zerox/**: Python implementation
  - **pyzerox/**: Source code
  - **tests/**: Test files

- **shared/**: Shared resources between Node.js and Python implementations
  - **inputs/**: Test document files
  - **outputs/**: Reference output files

Sources: [.gitignore](), [.npmignore]()

## Development Workflow

### Code Integration Flow

```mermaid
flowchart LR
    subgraph "Development Workflow"
        clone["Clone Repository"]
        branch["Create Branch"]
        dev["Make Changes"]
        test["Run Tests"]
        lint["Run Linters"]
        commit["Commit Changes"]
        pr["Submit Pull Request"]
        review["Code Review"]
        merge["Merge"]
        
        clone --> branch
        branch --> dev
        dev --> test
        test --> lint
        lint --> commit
        commit --> pr
        pr --> review
        review --> merge
    end
```

### Branch Strategy

- Use feature branches for new features
- Use fix branches for bug fixes
- Branch names should be descriptive and follow the pattern: `type/description`
  - Examples: `feature/azure-support`, `fix/pdf-conversion-error`

Sources: [commitlint.config.js]()

## Coding Conventions

### General Guidelines

Code styling is enforced via EditorConfig settings and pre-commit hooks.

```mermaid
flowchart TD
    subgraph "Coding Standards Enforcement"
        code["Write Code"]
        precommit["Pre-commit Hooks"]
        lint["Code Linting"]
        format["Code Formatting"]
        commit["Commit"]
        
        code --> precommit
        precommit --> lint
        precommit --> format
        lint --> commit
        format --> commit
    end
```

### File Formatting

| File Type | Indent Style | Indent Size | Line Endings | Trailing Whitespace |
|-----------|--------------|-------------|--------------|---------------------|
| Python    | Space        | 4           | LF           | Trim                |
| JS/TS     | Space        | 2           | LF           | Trim                |
| YAML/YML  | Space        | 2           | LF           | Trim                |
| JSON      | Space        | 2           | LF           | Trim                |
| Markdown  | Space        | 2           | LF           | Trim                |

Sources: [.editorconfig]()

### Python-Specific Guidelines

- Code is formatted using Black with a line length of 100
- Linting is performed using Ruff

Sources: [.pre-commit-config.yaml]()

### Commit Message Guidelines

The project uses conventional commits format with commitlint for enforcement:

```
<type>(<scope>): <description>

[optional body]

[optional footer]
```

Types include:
- `feat`: New feature
- `fix`: Bug fix
- `docs`: Documentation changes
- `style`: Code style changes (formatting, etc.)
- `refactor`: Code changes that neither fix bugs nor add features
- `test`: Adding or updating tests
- `chore`: Changes to the build process or auxiliary tools

Examples:
- `feat(nodejs): add support for Azure OpenAI`
- `fix(python): resolve PDF conversion issue`

Sources: [commitlint.config.js]()

## Testing

Testing is crucial for ensuring code quality and preventing regressions. Both the Node.js and Python implementations have dedicated testing frameworks.

### Testing Structure

```mermaid
flowchart TD
    subgraph "Testing Architecture"
        test_input["Test Input Documents"]
        test_framework["Test Framework"]
        test_run["Test Runner"]
        test_results["Test Results"]
        
        test_input --> test_framework
        test_framework --> test_run
        test_run --> test_results
        
        subgraph "Unit Tests"
            unit_utils["Utility Functions"]
            unit_parsing["Document Parsing"]
            unit_models["Model Integration"]
        end
        
        subgraph "Integration Tests"
            int_e2e["End-to-End Flow"]
            int_apis["API Integration"]
        end
        
        subgraph "Performance Tests"
            perf_concurrency["Concurrency Tests"]
            perf_large_docs["Large Document Tests"]
        end
        
        test_framework --> unit_utils
        test_framework --> unit_parsing
        test_framework --> unit_models
        test_framework --> int_e2e
        test_framework --> int_apis
        test_framework --> perf_concurrency
        test_framework --> perf_large_docs
    end
```

### Running Tests

#### Node.js Tests

```bash
cd node-zerox
npm test
```

For performance tests specifically:

```bash
npm run test:performance
```

#### Python Tests

```bash
cd py_zerox
pytest
```

### Writing Tests

Tests should be added for:
- New features
- Bug fixes
- Edge cases

When writing tests, use the existing test utilities and fixtures where possible.

Sources: [node-zerox/tests/performance.test.ts](), [node-zerox/tests/index.ts](), [node-zerox/tests/utils.ts]()

## Performance Testing

The project includes specific performance testing capabilities to evaluate throughput and scaling characteristics of the OCR and extraction functionality.

### Performance Testing Framework

The Node.js implementation includes a performance testing framework that:
- Measures processing time per page
- Tests varying concurrency settings
- Compares performance across different batch sizes

The performance test framework can operate with real LLM API calls or with mocked responses for faster development cycles.

### Running Performance Tests

Performance tests can be run with:

```bash
cd node-zerox
npm run test:performance
```

Sample output from performance tests shows processing times and efficiency improvements with increased concurrency:

| Pages | Time (concurrency=20) (s) | Time (concurrency=50) (s) | Improvement |
|-------|---------------------------|---------------------------|-------------|
| 1     | 0.05                      | 0.03                      | 40.0%       |
| 10    | 0.25                      | 0.15                      | 40.0%       |
| 20    | 0.42                      | 0.26                      | 38.1%       |
| 50    | 1.05                      | 0.65                      | 38.1%       |
| 100   | 2.10                      | 1.30                      | 38.1%       |

Sources: [node-zerox/tests/performance.test.ts:76-89](), [node-zerox/tests/performance.test.ts:110-137]()

## Code Structure and Organization

### Node.js SDK Architecture

```mermaid
flowchart TD
    subgraph "Node.js SDK Structure"
        index["index.ts: Main entry point"]
        types["types.ts: Type definitions"]
        
        subgraph "Models"
            model_interface["modelInterface.ts"]
            create_model["createModel.ts: Factory"]
            openai["openAI.ts"]
            azure["azure.ts"]
            bedrock["bedrock.ts"]
            google["google.ts"]
        end
        
        subgraph "Utils"
            file_utils["fileUtils.ts"]
            image_utils["imageUtils.ts"]
            pdf_utils["pdfUtils.ts"]
            extraction["extraction.ts"]
        end
        
        index --> model_interface
        index --> file_utils
        index --> image_utils
        index --> extraction
        
        create_model --> openai
        create_model --> azure
        create_model --> bedrock
        create_model --> google
        
        model_interface --> create_model
    end
```

### Python SDK Architecture

```mermaid
flowchart TD
    subgraph "Python SDK Structure"
        py_zerox["zerox.py: Main entry point"]
        py_types["types.py: Type definitions"]
        
        subgraph "Core"
            pdf_processor["pdf_processor.py"]
            image_processor["image_processor.py"]
            extraction["extraction.py"]
        end
        
        subgraph "Models"
            litellm["litellm_integration.py"]
            model_manager["model_manager.py"]
        end
        
        py_zerox --> pdf_processor
        py_zerox --> image_processor
        py_zerox --> extraction
        py_zerox --> litellm
        
        litellm --> model_manager
    end
```

Sources: [node-zerox/tests/performance.test.ts](), [node-zerox/tests/index.ts]()

## Pre-commit Hooks

The project uses pre-commit hooks to enforce code quality and consistency. The hooks perform various checks before allowing commits:

### Configured Hooks

- **General Checks**:
  - Checking for large files
  - Preventing direct commits to protected branches
  - Validating TOML, YAML, JSON, and XML files
  - Fixing end-of-file issues
  - Removing trailing whitespace
  - Normalizing line endings

- **Python-Specific Checks**:
  - Running Black code formatter (line length: 100)
  - Running Ruff linter with auto-fix capability

### Installing Pre-commit Hooks

```bash
pip install pre-commit
pre-commit install
```

### Running Hooks Manually

```bash
pre-commit run --all-files
```

Sources: [.pre-commit-config.yaml]()

## Continuous Integration

The project uses continuous integration to automatically test changes:

```mermaid
flowchart LR
    subgraph "CI Pipeline"
        pr["Pull Request"]
        lint["Lint Code"]
        test["Run Tests"]
        build["Build Packages"]
        deploy["Deploy Packages"]
        
        pr --> lint
        lint --> test
        test --> build
        build --> deploy
    end
```

## Contributing Guidelines

### How to Contribute

1. Fork the repository
2. Create a new branch for your feature or fix
3. Make your changes
4. Run the tests to ensure they pass
5. Submit a pull request

### Pull Request Process

1. Ensure your code follows the project's coding conventions
2. Update any relevant documentation
3. Include tests for your changes
4. Link to any related issues
5. Wait for code review and address feedback

### Issue Reporting

When reporting issues:
- Provide a clear description of the problem
- Include steps to reproduce
- Mention your environment (OS, Node.js version, Python version)
- Include relevant logs or screenshots

Sources: [.gitignore](), [.npmignore](), [.pre-commit-config.yaml](), [commitlint.config.js]()