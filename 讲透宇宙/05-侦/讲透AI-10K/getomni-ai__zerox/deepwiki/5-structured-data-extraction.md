<!-- source: DeepWiki mcp.deepwiki.com · repo getomni-ai/zerox · page 5 Structured Data Extraction · fetched 2026-11-19 -->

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

