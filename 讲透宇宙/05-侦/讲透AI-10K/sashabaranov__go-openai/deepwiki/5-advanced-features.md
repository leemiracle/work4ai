<!-- source: DeepWiki mcp.deepwiki.com · repo sashabaranov/go-openai · page 5 Advanced Features · fetched 2026-11-19 -->

# Advanced Features

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [api_integration_test.go](api_integration_test.go)
- [chat.go](chat.go)
- [internal/test/checks/checks.go](internal/test/checks/checks.go)
- [jsonschema/json.go](jsonschema/json.go)
- [jsonschema/json_test.go](jsonschema/json_test.go)
- [run.go](run.go)
- [run_test.go](run_test.go)
- [thread.go](thread.go)
- [thread_test.go](thread_test.go)

</details>



This page documents the advanced capabilities of the go-openai library that extend beyond basic API functionality. These features enable more sophisticated interactions with AI models, including programmatic function calling, structured data outputs, the Assistants API ecosystem, and model fine-tuning. For information about basic client configuration, see [Client Configuration](#2), and for core API usage, refer to [Core APIs](#3).

## Function Calling

Function calling enables models to request specific structured information from your application by "calling" developer-defined functions. This creates a powerful way to integrate AI capabilities with external tools, databases, or APIs.

### JSON Schema Support

The go-openai library provides a dedicated `jsonschema` package for describing function parameters using JSON Schema. This package simplifies the creation of function definitions without requiring manual JSON formatting.

```mermaid
graph TD
    subgraph "Function Calling Architecture"
        Client["Client"]
        ChatRequest["ChatCompletionRequest"]
        FunctionDef["FunctionDefinition"]
        Schema["jsonschema.Definition"]
        Response["ChatCompletionResponse"]
        FunctionCall["FunctionCall"]
    end
    
    Client -->|"sends"| ChatRequest
    FunctionDef -->|"included in"| ChatRequest
    Schema -->|"defines parameters for"| FunctionDef
    ChatRequest -->|"receives"| Response
    Response -->|"may contain"| FunctionCall
    FunctionCall -->|"contains args to call"| Client
```

Sources: [jsonschema/json.go:1-166](), [api_integration_test.go:91-110]()

### Function Definition Structure

Functions are defined using the `FunctionDefinition` struct, which includes:

| Field | Type | Description |
|-------|------|-------------|
| Name | string | Name of the function to be called |
| Description | string | Description of what the function does |
| Parameters | jsonschema.Definition | JSON Schema defining the parameters |
| Strict | bool | Whether parameter validation should be strict |

A function definition can be created either using the `jsonschema` package or by providing a custom JSON schema:

```mermaid
sequenceDiagram
    participant App as "Your Application"
    participant Client as "go-openai Client"
    participant OpenAI as "OpenAI API"
    
    App->>Client: Define function with jsonschema
    App->>Client: Create ChatCompletionRequest
    Client->>OpenAI: Send request with functions
    OpenAI->>Client: Response with function_call
    Client->>App: Return function call arguments
    App->>App: Execute function with arguments
    App->>Client: Send function result in follow-up
```

Sources: [README.md:593-647](), [api_integration_test.go:91-110]()

### Example Usage

Here's how function calling is implemented in the integration tests:

1. Define a weather function schema using the `jsonschema` package
2. Include the function definition in your `ChatCompletionRequest`
3. Process the function call in the response

The library provides tools to handle both the JSON schema definition and the response parsing.

Sources: [api_integration_test.go:91-110](), [README.md:593-647]()

## Structured Outputs (JSON Mode)

Structured outputs allow you to receive model responses in a specific JSON format based on a provided schema. This ensures responses can be reliably parsed into Go structs, making it easier to build robust applications.

```mermaid
graph TD
    subgraph "Structured Output Flow"
        GoStruct["Go Struct"]
        Schema["JSON Schema"]
        Request["ChatCompletionRequest"]
        Response["ChatCompletionResponse"]
        ParsedResult["Parsed Result"]
    end
    
    GoStruct -->|"GenerateSchemaForType()"| Schema
    Schema -->|"included in"| Request
    Request -->|"sent to API"| Response
    Response -->|"Unmarshal()"| ParsedResult
    ParsedResult -->|"type-safe access"| GoStruct
```

Sources: [README.md:749-808](), [api_integration_test.go:183-238](), [jsonschema/json.go:69-166]()

### Implementation

The go-openai library provides two approaches for structured outputs:

1. **JSONSchema Response Format**: Using the `ResponseFormat` field with type `ChatCompletionResponseFormatTypeJSONSchema`
2. **Function Calling for Structure**: Using the `Tools` and `ToolChoice` fields to force structured outputs

Both methods leverage the `jsonschema` package to generate schemas from Go structs.

```mermaid
flowchart LR
    subgraph "Structured Output Methods"
        direction LR
        A["Method 1: JSONSchema\nResponse Format"] -->|"Suitable for\ndirect responses"| C["Parsed\nJSON Result"]
        B["Method 2: Function Calling\nfor Structure"] -->|"More control over\noutput format"| C
    end
```

Sources: [api_integration_test.go:183-238](), [api_integration_test.go:240-314]()

### Schema Generation

The library provides a utility function to generate JSON schemas from Go structs:

```go
schema, err := jsonschema.GenerateSchemaForType(yourStruct)
```

This allows you to define your expected response structure as a Go struct and automatically generate the corresponding JSON schema.

Sources: [jsonschema/json.go:69-71](), [api_integration_test.go:200-201]()

## Assistants API

The Assistants API provides a higher-level interface for building AI assistants with persistent state and capabilities. It's built on top of the chat completions API but adds concepts like assistants, threads, messages, and runs.

```mermaid
graph TD
    subgraph "Assistants API Ecosystem"
        Client["Client"]
        Assistant["Assistant"]
        Thread["Thread"]
        Message["Message"]
        Run["Run"]
        RunStep["RunStep"]
        Tool["Tool"]
    end
    
    Client -->|"creates"| Assistant
    Client -->|"creates"| Thread
    Thread -->|"contains"| Message
    Client -->|"adds"| Message
    Thread -->|"executes"| Run
    Run -->|"has"| RunStep
    Assistant -->|"uses"| Tool
    Run -->|"executes"| Tool
```

Sources: [README.md:6-12]()

### Components

The Assistants API consists of several interrelated components:

| Component | Description |
|-----------|-------------|
| Assistant | An AI assistant with specific capabilities and instructions |
| Thread | A conversation session that persists across interactions |
| Message | An individual message in a thread from either user or assistant |
| Run | An execution of an assistant on a specific thread |
| RunStep | Individual steps taken during a run (e.g., tool calls) |
| Tool | A capability provided to the assistant (function, retrieval, etc.) |

The go-openai library provides methods for managing each of these components, allowing for creating, retrieving, updating, and deleting assistants, threads, messages, and runs.

Sources: [README.md:6-12]()

## Fine-Tuning

Fine-tuning allows you to customize OpenAI models with your own data to improve performance on specific tasks. The go-openai library provides a comprehensive interface for managing fine-tuning jobs.

```mermaid
flowchart TD
    subgraph "Fine-Tuning Process"
        A["Prepare Training Data"] --> B["Upload File"]
        B --> C["Create Fine-Tuning Job"]
        C --> D["Monitor Job Status"]
        D --> E["Use Fine-Tuned Model"]
    end
```

Sources: [README.md:676-744]()

### Implementation

The fine-tuning process involves several steps:

1. **Prepare Training Data**: Create a JSONL file with prompts and completions or messages for chat models
2. **Upload File**: Use the `CreateFile` method to upload training data
3. **Create Fine-Tuning Job**: Use the `CreateFineTuningJob` method with the file ID
4. **Monitor Job Status**: Check job status with `RetrieveFineTuningJob`
5. **Use Fine-Tuned Model**: Once complete, use the model ID in completion requests

```mermaid
sequenceDiagram
    participant App as "Your Application"
    participant Client as "go-openai Client"
    participant Files as "Files API"
    participant FineTuning as "Fine-Tuning API"
    
    App->>App: Prepare JSONL training file
    App->>Client: CreateFile()
    Client->>Files: Upload file
    Files->>Client: Return file ID
    App->>Client: CreateFineTuningJob(fileID)
    Client->>FineTuning: Create job
    FineTuning->>Client: Return job ID
    App->>Client: RetrieveFineTuningJob(jobID)
    Client->>FineTuning: Get job status
    FineTuning->>Client: Return job status
    Note over App,FineTuning: When status is "succeeded"
    App->>Client: Use fine-tuned model in requests
```

Sources: [README.md:676-744]()

### Data Format

Fine-tuning requires properly formatted training data. For chat models, each line in the JSONL file must contain a JSON object with a `messages` array. For completion models, each line must contain `prompt` and `completion` fields.

The library handles the submission and monitoring of fine-tuning jobs but relies on correctly formatted training data.

Sources: [README.md:690-698]()

## JSON Schema for Request Validation

The `jsonschema` package provides a way to define, generate, and validate JSON schemas for both function calling and structured outputs.

```mermaid
classDiagram
    class Definition {
        +Type DataType
        +Description string
        +Enum []string
        +Properties map[string]Definition
        +Required []string
        +Items *Definition
        +AdditionalProperties any
        +MarshalJSON() ([]byte, error)
        +Unmarshal(content string, v any) error
    }
    
    class DataType {
        <<enumeration>>
        Object
        Number
        Integer
        String
        Array
        Null
        Boolean
    }
    
    Definition --> DataType
    Definition --> Definition : Items, Properties
```

Sources: [jsonschema/json.go:15-51](), [jsonschema/json_test.go:11-379]()

### Schema Generation from Go Structs

The library provides a convenient function to generate JSON schemas directly from Go structs:

```go
schema, err := jsonschema.GenerateSchemaForType(myStruct)
```

This enables automatic schema generation based on struct fields and tags:

| Tag | Description |
|-----|-------------|
| json | Field name in JSON |
| description | Field description |
| enum | Comma-separated list of allowed values |
| required | Whether the field is required ("true"/"false") |
| nullable | Whether the field can be null ("true"/"false") |

Sources: [jsonschema/json.go:69-166](), [jsonschema/json_test.go:185-362]()

## Integration with Error Handling

When using advanced features, proper error handling becomes critical. The library provides specialized error types for different API errors.

```mermaid
graph TD
    subgraph "Error Handling Flow"
        Request["API Request"]
        Response["API Response"]
        APIError["APIError"]
        ErrorCode["Error Code"]
        HTTPStatus["HTTP Status"]
        ErrorMsg["Error Message"]
    end
    
    Request --> Response
    Response -->|"error occurs"| APIError
    APIError -->|"contains"| ErrorCode
    APIError -->|"contains"| HTTPStatus
    APIError -->|"contains"| ErrorMsg
```

For handling errors with advanced features, you can use the `APIError` type:

```go
e := &openai.APIError{}
if errors.As(err, &e) {
  switch e.HTTPStatusCode {
    case 401:
      // invalid auth or key
    case 429:
      // rate limiting or engine overload
    case 500:
      // OpenAI server error
  }
}
```

Sources: [README.md:653-670](), [api_integration_test.go:148-181]()

## Conclusion

The advanced features in the go-openai library provide powerful tools for building sophisticated AI applications. By leveraging function calling, structured outputs, the Assistants API, and fine-tuning, developers can create more integrated, reliable, and customized AI experiences.

These features represent the cutting edge of the OpenAI API capabilities, all accessible through a consistent and type-safe Go interface.

---

