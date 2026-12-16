<!-- source: DeepWiki mcp.deepwiki.com · repo anthropics/courses · page 2 API Fundamentals · fetched 2026-11-19 -->

# API Fundamentals

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [anthropic_api_fundamentals/README.md](anthropic_api_fundamentals/README.md)
- [real_world_prompting/README.md](real_world_prompting/README.md)

</details>



## Purpose and Scope

API Fundamentals covers the essential technical aspects of working with Claude models via the Anthropic API and SDK. This documentation serves as the foundational knowledge for interacting with Claude programmatically, covering authentication, message structure, model selection, parameter configuration, streaming capabilities, and vision functionality.

This is the recommended first course in the Anthropic educational curriculum before proceeding to more advanced topics like prompt engineering techniques. For information about specific prompt engineering methods, see [Prompt Engineering Techniques](#3).

Sources: [README.md:3-5](), [anthropic_api_fundamentals/README.md:1-9]()

## API Components Overview

```mermaid
graph TD
    subgraph "API_Fundamentals"
        A["Authentication"] 
        B["Messages_Format"]
        C["Model_Selection"]
        D["Parameter_Settings"]
        E["Streaming"]
        F["Vision_Capabilities"]
    end

    subgraph "Client_Side"
        G["API_Key"]
        H["Request_Construction"]
        I["Response_Handling"]
    end

    subgraph "Claude_Models"
        J["Claude_3_Opus"]
        K["Claude_3_Sonnet"]
        L["Claude_3_Haiku"]
    end

    G --> A
    H --> B
    H --> C
    H --> D
    I --> E
    I --> F

    A --> J
    A --> K
    A --> L
    
    B --> J
    B --> K
    B --> L
    
    C --> |"selects"| J
    C --> |"selects"| K
    C --> |"selects"| L
    
    D --> J
    D --> K
    D --> L
    
    E <--> J
    E <--> K
    E <--> L
    
    F --> J
    F --> K
    F --> L
```

The diagram above illustrates the main components of the Anthropic API covered in the API Fundamentals course and how they interact with Claude models.

Sources: [anthropic_api_fundamentals/README.md:2-9]()

## Authentication and Setup

Authentication with the Anthropic API requires an API key that must be properly configured for use with the SDK. The API key serves as the credential for all requests to Claude models.

### Getting Started Flow

```mermaid
sequenceDiagram
    participant D as "Developer"
    participant A as "Anthropic_Console"
    participant S as "SDK_Configuration"
    participant C as "Claude_API"
    
    D->>A: Sign up/Login
    A->>D: Create API key
    D->>S: Configure API key
    Note over S: Environment variable or<br/>direct configuration
    S->>C: Authenticate requests
    C->>D: Return authentication status
```

This sequence diagram shows the process for setting up authentication with the Anthropic API.

For detailed instructions on obtaining an API key and setting up the SDK, see [Authentication and Setup](#2.1).

Sources: [anthropic_api_fundamentals/README.md:4]()

## Messages Format

The Messages API is the standard way to interact with Claude models, providing a structured format for conversations.

### Messages Format Structure

```mermaid
graph TD
    A["Messages_Request"] --> B["system"]
    A --> C["messages[]"]
    
    C --> D["role: user/assistant"]
    C --> E["content[]"]
    
    E --> F["type: text"]
    E --> G["text: string"]
    
    E --> H["type: image"]
    H --> I["source: object"]
    
    A --> J["max_tokens: number"]
    A --> K["temperature: number"]
    A --> L["other_parameters"]
    
    M["Messages_Response"] --> N["content[]"]
    M --> O["model: string"]
    M --> P["stop_reason: string"]
    M --> Q["usage: object"]
```

This diagram illustrates the structure of requests and responses using the Messages format.

### Example Message Structure

| Component | Description | Example |
|-----------|-------------|---------|
| `system` | Optional system prompt that sets context | "You are a helpful AI assistant." |
| `messages` | Array of message objects in the conversation | `[{role: "user", content: [{type: "text", text: "Hello"}]}]` |
| `max_tokens` | Maximum number of tokens in the response | 1024 |
| `temperature` | Randomness parameter (0.0-1.0) | 0.7 |

Sources: [anthropic_api_fundamentals/README.md:5]()

## Models and Capabilities

The Claude model family includes different versions with varying capabilities, performance characteristics, and pricing.

### Claude Model Comparison

| Model | Speed | Reasoning | Context Length | Cost | Use Case |
|-------|-------|-----------|---------------|------|----------|
| Claude 3 Opus | Slower | Most capable | 200K tokens | Higher | Complex reasoning, expert tasks |
| Claude 3 Sonnet | Balanced | Strong capabilities | 200K tokens | Medium | General purpose tasks |
| Claude 3 Haiku | Fastest | Good capabilities | 200K tokens | Lower | Quick responses, simpler tasks |

Note: The course examples often use Claude 3 Haiku to keep API costs down for students, but you can substitute other Claude models as needed.

For an in-depth comparison of model capabilities and performance, see [Models and Capabilities](#2.2).

Sources: [README.md:11](), [anthropic_api_fundamentals/README.md:6]()

## Parameter Settings

Claude API requests support various parameters that control the model's behavior and output.

### Key Parameters

```mermaid
graph LR
    A["Claude_API_Parameters"] --> B["temperature"]
    A --> C["max_tokens"]
    A --> D["top_p"]
    A --> E["top_k"]
    A --> F["stop_sequences"]
    
    B --> B1["Controls randomness<br/>(0.0-1.0)"]
    C --> C1["Maximum response<br/>length"]
    D --> D1["Nucleus sampling<br/>threshold"]
    E --> E1["Number of most likely<br/>tokens to consider"]
    F --> F1["Sequences that stop<br/>generation"]
```

This diagram shows the key parameters available when making requests to the Claude API.

### Parameter Impact on Responses

| Parameter | Low Value Effect | High Value Effect | Default |
|-----------|------------------|-------------------|---------|
| `temperature` | Deterministic, focused | Random, creative | 0.7 |
| `max_tokens` | Short responses | Long responses (if needed) | 1024 |
| `top_p` | Consider fewer options | Consider more options | 0.9 |
| `top_k` | Limited vocabulary | Broader vocabulary | 40 |

Sources: [anthropic_api_fundamentals/README.md:7]()

## Streaming Responses

Streaming allows the API to return portions of the response as they are generated, rather than waiting for the complete response.

### Streaming Flow

```mermaid
sequenceDiagram
    participant C as "Client"
    participant A as "Anthropic_API"
    participant M as "Claude_Model"
    
    C->>A: Request with streaming=true
    A->>M: Process request
    loop Token Generation
        M->>A: Generate token
        A->>C: Stream token
        Note over C: Update UI progressively
    end
    A->>C: Send completion signal
```

This sequence diagram illustrates how streaming responses work with the Claude API.

### Streaming Benefits
- Faster perceived response time for users
- Ability to display responses incrementally
- Better user experience for long responses
- Potential for early stopping or redirection

Sources: [anthropic_api_fundamentals/README.md:8]()

## Vision Capabilities

Claude models support multimodal inputs, allowing you to send both text and images in your requests.

### Vision Request Structure

```mermaid
graph TD
    A["Vision_Request"] --> B["system: string"]
    A --> C["messages[]"]
    
    C --> D["role: user"]
    C --> E["content[]"]
    
    E --> F["type: text"]
    E --> G["type: image"]
    
    G --> H["source: object"]
    H --> I["type: base64"]
    H --> J["media_type: image/jpeg|png"]
    H --> K["data: base64_string"]
```

This diagram shows the structure of a vision request to the Claude API.

### Vision Use Cases
- Image analysis and description
- Text extraction from images
- Chart and diagram interpretation
- Visual reasoning tasks
- Document analysis with visual elements

For more detailed information about using vision capabilities, see [Vision Capabilities](#2.3).

Sources: [anthropic_api_fundamentals/README.md:9]()

## Complete API Request-Response Flow

```mermaid
flowchart TD
    A["Client_Application"] -->|"1. Construct Request"| B["Request_Object"]
    
    subgraph "Request_Components"
        B -->|"includes"| C["API_Key"]
        B -->|"includes"| D["Model_Selection"]
        B -->|"includes"| E["Messages_Format"]
        B -->|"includes"| F["Parameters"]
        B -->|"optional"| G["Images"]
        B -->|"optional"| H["Streaming=true"]
    end
    
    B -->|"2. Send Request"| I["Anthropic_API"]
    
    I -->|"3. Process"| J["Claude_Models"]
    
    J -->|"4. Generate Response"| K["Response_Object"]
    
    subgraph "Response_Components"
        K -->|"includes"| L["Generated_Text"]
        K -->|"includes"| M["Usage_Information"]
        K -->|"includes"| N["Model_Name"]
        K -->|"includes"| O["Stop_Reason"]
    end
    
    K -->|"5. Return Response"| P["Streaming_Handler"]
    K -->|"5. Return Response"| Q["Complete_Response"]
    
    P -->|"6a. Process Chunks"| A
    Q -->|"6b. Process Full Response"| A
```

This flowchart illustrates the complete process of making a request to the Claude API and processing the response, showing both streaming and non-streaming paths.

Sources: [anthropic_api_fundamentals/README.md:2-9]()

## Relation to Other Courses

The API Fundamentals course provides the technical foundation for interacting with Claude models. This knowledge is essential for effectively implementing the techniques covered in subsequent courses:

1. **API Fundamentals** (current): Technical foundation for Claude API interaction
2. [Prompt Engineering Interactive Tutorial](#3): Techniques for effective prompts 
3. [Real World Prompting](#5): Application of prompting in complex scenarios
4. [Prompt Evaluations](#4): Methods for measuring prompt quality
5. [Tool Use](#6): Implementing external tool capabilities with Claude

Understanding the API fundamentals is crucial for successfully applying the more advanced concepts in subsequent courses.

Sources: [README.md:3-9]()

---

