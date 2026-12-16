<!-- source: DeepWiki mcp.deepwiki.com · repo meta-llama/llama-models · page 8 Prompt Formats · fetched 2026-11-26 -->

# Prompt Formats

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [models/llama3_3/LICENSE](models/llama3_3/LICENSE)
- [models/llama3_3/MODEL_CARD.md](models/llama3_3/MODEL_CARD.md)
- [models/llama3_3/USE_POLICY.md](models/llama3_3/USE_POLICY.md)
- [models/llama3_3/prompt_format.md](models/llama3_3/prompt_format.md)
- [models/llama4/prompt_format.md](models/llama4/prompt_format.md)

</details>



This document specifies the prompt formatting requirements and conventions for different Llama model versions. It covers special token usage, message structure, role definitions, and interaction patterns for text conversations, tool calling, and multimodal inputs.

For information about tokenization processes and encoding schemes, see [Tokenization System](#4). For details about tool integration and function calling mechanics, see [Tool Integration](#9).

## Overview

The Llama prompt format system uses special tokens to structure conversations and define message boundaries. Each model version implements specific token vocabularies and formatting conventions that enable different capabilities such as multi-turn conversations, tool calling, and multimodal processing.

```mermaid
graph TD
    subgraph "Prompt Format System"
        ST["Special Tokens"] --> MF["Message Formatting"]
        ROLES["Role Definitions"] --> MF
        MF --> CF["Conversation Flows"]
        CF --> TC["Tool Calling"]
        CF --> MM["Multimodal Input"]
    end
    
    subgraph "Model Versions"
        L33["Llama 3.3<br/>text + tools"]
        L4["Llama 4<br/>multimodal + tools"]
    end
    
    ST --> L33
    ST --> L4
    ROLES --> L33
    ROLES --> L4
    TC --> L33
    TC --> L4
    MM --> L4
```

**Diagram: Prompt Format System Architecture**

Sources: [models/llama3_3/prompt_format.md:1-480](), [models/llama4/prompt_format.md:1-119]()

## Special Tokens Reference

### Llama 3.3 Tokens

| Token | Purpose | Usage Context |
|-------|---------|---------------|
| `<|begin_of_text|>` | Prompt start marker | All conversations |
| `<|end_of_text|>` | Generation termination | Base models only |
| `<|start_header_id|>` / `<|end_header_id|>` | Role enclosure | Message headers |
| `<|eot_id|>` | End of turn | Conversation completion |
| `<|eom_id|>` | End of message | Tool interaction continuation |
| `<|python_tag|>` | Tool call marker | Built-in tool responses |
| `<|finetune_right_pad_id|>` | Padding token | Batch processing |

### Llama 4 Tokens

| Token | Purpose | Usage Context |
|-------|---------|---------------|
| `<|begin_of_text|>` | Prompt start marker | All conversations |
| `<|end_of_text|>` | Generation termination | Base models only |
| `<|header_start|>` / `<|header_end|>` | Role enclosure | Message headers |
| `<|eot|>` | End of turn | Conversation completion |
| `<|image_start|>` / `<|image_end|>` | Image data boundaries | Multimodal input |
| `<|patch|>` | Image tile piece | Vision processing |
| `<|tile_x_separator|>` / `<|tile_y_separator|>` | Image tile separators | Large image processing |
| `<|image|>` | Image scale separator | Full/downscaled image boundary |

```mermaid
graph LR
    subgraph "Token Structure Flow"
        BOT["<|begin_of_text|>"] --> HS["Header Start"]
        HS --> ROLE["Role Content"]
        ROLE --> HE["Header End"]
        HE --> MSG["Message Content"]
        MSG --> EOT["End Token"]
    end
    
    subgraph "Llama 3.3"
        HS33["<|start_header_id|>"] --> HE33["<|end_header_id|>"]
        HE33 --> EOT33["<|eot_id|>"]
    end
    
    subgraph "Llama 4"
        HS4["<|header_start|>"] --> HE4["<|header_end|>"]
        HE4 --> EOT4["<|eot|>"]
    end
    
    HS --> HS33
    HS --> HS4
    HE --> HE33
    HE --> HE4
    EOT --> EOT33
    EOT --> EOT4
```

**Diagram: Token Structure Patterns by Model Version**

Sources: [models/llama3_3/prompt_format.md:4-15](), [models/llama4/prompt_format.md:4-16]()

## Message Structure and Roles

### Supported Roles

**Llama 3.3 Roles:**
- `system`: Context and guidelines for model behavior
- `user`: Human input and queries
- `assistant`: Model-generated responses
- `tool`: Tool execution results (new in 3.3)

**Llama 4 Roles:**
- `system`: Context and guidelines for model behavior  
- `user`: Human input and queries
- `assistant`: Model-generated responses

### Basic Conversation Format

#### Llama 3.3 Format

```
<|begin_of_text|><|start_header_id|>system<|end_header_id|>

You are a helpful assistant<|eot_id|><|start_header_id|>user<|end_header_id|>

Answer who are you in the form of jeopardy?<|eot_id|><|start_header_id|>assistant<|end_header_id|>

```

#### Llama 4 Format

```
<|begin_of_text|><|header_start|>system<|header_end|>

You are a helpful assistant<|eot|><|header_start|>user<|header_end|>

Answer who are you in the form of jeopardy?<|eot|><|header_start|>assistant<|header_end|>

```

```mermaid
graph TD
    subgraph "Message Flow Structure"
        START["<|begin_of_text|>"] --> SYS_H["System Header"]
        SYS_H --> SYS_C["System Content"]
        SYS_C --> SYS_E["System End"]
        SYS_E --> USR_H["User Header"]
        USR_H --> USR_C["User Content"]
        USR_C --> USR_E["User End"]
        USR_E --> AST_H["Assistant Header"]
        AST_H --> AST_C["Assistant Response"]
        AST_C --> AST_E["Assistant End"]
    end
    
    subgraph "Multi-turn Extension"
        AST_E --> USR_H2["Next User Turn"]
        USR_H2 --> CONT["...conversation continues"]
    end
```

**Diagram: Multi-turn Conversation Structure**

Sources: [models/llama3_3/prompt_format.md:46-66](), [models/llama4/prompt_format.md:26-45]()

## Tool Calling Formats

### Zero-shot Function Calling (Llama 3.3)

The zero-shot approach allows function definitions in system or user messages with bracket-notation outputs:

```
<|begin_of_text|><|start_header_id|>system<|end_header_id|>

You are an expert in composing functions. You are given a question and a set of possible functions.
Based on the question, you will need to make one or more function/tool calls to achieve the purpose.

[func_name1(params_name1=params_value1, params_name2=params_value2...), func_name2(params)]

Here is a list of functions in JSON format that you can invoke.

[
    {
        "name": "get_weather",
        "description": "Get weather info for places",
        "parameters": {
            "type": "dict",
            "required": ["city"],
            "properties": {
                "city": {
                    "type": "string",
                    "description": "The name of the city to get the weather for"
                }
            }
        }
    }
]<|eot_id|>
```

### Built-in Tool Calling (Llama 3.3)

Built-in tools (`brave_search`, `wolfram_alpha`, code interpreter) use the `Environment: ipython` system prompt:

```
<|begin_of_text|><|start_header_id|>system<|end_header_id|>

Environment: ipython
Tools: brave_search, wolfram_alpha
Cutting Knowledge Date: December 2023
Today Date: 21 September 2024

You are a helpful assistant.
<|eot_id|>
```

Model responses use `<|python_tag|>` prefix and `<|eom_id|>` termination:

```
<|python_tag|>brave_search.call(query="latest price of 1oz gold")<|eom_id|>
```

```mermaid
graph LR
    subgraph "Tool Calling Flow"
        USR["User Request"] --> MODEL["Model Processing"]
        MODEL --> TC["Tool Call Generation"]
        TC --> EXEC["Tool Execution"]
        EXEC --> RESP["Tool Response"]
        RESP --> MODEL2["Model Integration"]
        MODEL2 --> FINAL["Final Response"]
    end
    
    subgraph "Token Patterns"
        TC --> PTAG["<|python_tag|>"]
        PTAG --> TCALL["tool.call(...)"]
        TCALL --> EOM["<|eom_id|>"]
        RESP --> TROLE["tool role message"]
        TROLE --> EOT["<|eot_id|>"]
    end
```

**Diagram: Tool Calling Execution Flow**

Sources: [models/llama3_3/prompt_format.md:73-343]()

## Image Processing (Llama 4)

Llama 4 supports multimodal input through specialized image tokens that structure visual data into processable tiles.

### Small Image Format

For images smaller than tile size:

```
<|image_start|><|image|><|patch|><|patch|>...<|patch|><|image_end|>
```

### Large Image Format

For images requiring tiling with separators:

```
<|image_start|><|patch|>...<|patch|><|tile_x_separator|><|patch|>...<|patch|><|tile_y_separator|><|patch|>...<|patch|><|image|><|patch|>...<|patch|><|image_end|>
```

The `<|image|>` token separates full-resolution tiles from a downscaled version that fits in a single tile.

### Multiple Images

Each image requires separate `<|image_start|>` and `<|image_end|>` boundaries:

```
<|image_start|>...first image patches...<|image_end|><|image_start|>...second image patches...<|image_end|>
```

```mermaid
graph TD
    subgraph "Image Processing Pipeline"
        IMG["Raw Image"] --> SIZE_CHECK["Size Analysis"]
        SIZE_CHECK --> SMALL["Small Image<br/>Single Tile"]
        SIZE_CHECK --> LARGE["Large Image<br/>Multi-tile"]
        
        SMALL --> SIMPLE["<|image|><|patch|>..."]
        LARGE --> TILING["Tile Generation"]
        TILING --> SEPARATORS["Add Separators"]
        SEPARATORS --> DOWNSCALE["Generate Downscaled"]
        DOWNSCALE --> COMPLEX["<|patch|>...<|tile_x_separator|>...<|image|>..."]
    end
    
    subgraph "Token Structure"
        START_IMG["<|image_start|>"] --> PATCHES["Patch Tokens"]
        PATCHES --> END_IMG["<|image_end|>"]
    end
```

**Diagram: Image Processing and Token Structure**

Sources: [models/llama4/prompt_format.md:51-102]()

## Version-Specific Differences

### Token Naming Conventions

| Concept | Llama 3.3 | Llama 4 |
|---------|-----------|---------|
| Header start | `<|start_header_id|>` | `<|header_start|>` |
| Header end | `<|end_header_id|>` | `<|header_end|>` |
| Turn end | `<|eot_id|>` | `<|eot|>` |
| Message end | `<|eom_id|>` | N/A |

### Capability Differences

```mermaid
graph TB
    subgraph "Llama 3.3 Capabilities"
        L33_TEXT["Text Conversations"]
        L33_TOOLS["Built-in Tools<br/>brave_search, wolfram_alpha"]
        L33_CODE["Code Interpreter"]
        L33_ZERO["Zero-shot Functions"]
        L33_JSON["JSON Tool Calls"]
    end
    
    subgraph "Llama 4 Capabilities"
        L4_TEXT["Text Conversations"]
        L4_IMG["Image Processing"]
        L4_MULTI["Multiple Images"]
        L4_TILES["Image Tiling"]
    end
    
    subgraph "Shared Features"
        MULTI_TURN["Multi-turn Conversations"]
        ROLES["Role-based Messages"]
        SPECIAL["Special Tokens"]
    end
    
    L33_TEXT --> MULTI_TURN
    L4_TEXT --> MULTI_TURN
    L33_TEXT --> ROLES
    L4_TEXT --> ROLES
```

**Diagram: Model Version Capability Comparison**

### Tool Integration Patterns

**Llama 3.3 supports:**
- Built-in tools with `Environment: ipython`
- Zero-shot function calling with bracket notation
- JSON-based tool definitions
- Custom function formats with `<function>` tags

**Llama 4 focus:**
- Multimodal conversation capabilities
- Advanced image processing with tiling
- Visual understanding tasks

Sources: [models/llama3_3/prompt_format.md:1-480](), [models/llama4/prompt_format.md:1-119](), [models/llama3_3/MODEL_CARD.md:1-146]()

---

