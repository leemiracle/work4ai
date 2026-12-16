<!-- source: DeepWiki mcp.deepwiki.com · repo getomni-ai/zerox · page 3 Node.js SDK · fetched 2026-11-19 -->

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

