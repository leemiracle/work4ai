<!-- source: DeepWiki mcp.deepwiki.com · repo getomni-ai/zerox · page 1 Overview · fetched 2026-11-19 -->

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

