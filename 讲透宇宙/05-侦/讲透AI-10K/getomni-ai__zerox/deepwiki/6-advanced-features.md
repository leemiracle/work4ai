<!-- source: DeepWiki mcp.deepwiki.com · repo getomni-ai/zerox · page 6 Advanced Features · fetched 2026-11-19 -->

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

