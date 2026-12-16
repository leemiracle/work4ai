<!-- source: DeepWiki mcp.deepwiki.com · repo QwenLM/Qwen-Image · page 3 Prompt Enhancement · fetched 2026-11-18 -->

# Prompt Enhancement

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [src/examples/tools/prompt_utils.py](src/examples/tools/prompt_utils.py)

</details>



This document covers the prompt enhancement system in Qwen-Image, which automatically optimizes user prompts for improved image generation quality. The system leverages the Qwen-Plus language model via DashScope API to rewrite and enhance prompts with better descriptions, context, and technical specifications.

For detailed information about language-specific processing, see [Language Detection and Processing](#3.1). For API configuration and error handling, see [API Integration](#3.2).

## Purpose and Architecture

The prompt enhancement system transforms basic user prompts into detailed, optimized descriptions that produce higher-quality images. The system operates through a multi-stage pipeline that detects input language, applies language-specific optimization strategies, and appends quality enhancement suffixes.

### System Architecture

```mermaid
graph TB
    subgraph "User Input Layer"
        A[input_prompt] --> B["rewrite()"]
    end
    
    subgraph "Language Detection"
        B --> C["get_caption_language()"]
        C --> D{Language Detection}
        D -->|"Chinese chars detected"| E["polish_prompt_zh()"]
        D -->|"No Chinese chars"| F["polish_prompt_en()"]
    end
    
    subgraph "API Processing Layer"
        E --> G["api() with qwen-plus model"]
        F --> G
        G --> H["DashScope API Call"]
        H --> I{API Success?}
        I -->|"Retry on failure"| H
        I -->|"Success"| J["Text Processing"]
    end
    
    subgraph "Enhancement Layer"
        J --> K["Add Magic Prompt"]
        K --> L["超清，4K，电影级构图"]
        K --> M["Ultra HD, 4K, cinematic composition"]
    end
    
    subgraph "Output"
        L --> N["Enhanced Chinese Prompt"]
        M --> O["Enhanced English Prompt"]
    end
    
    style B fill:#f9f,stroke:#333,stroke-width:2px
    style G fill:#bbf,stroke:#333,stroke-width:2px
    style K fill:#bfb,stroke:#333,stroke-width:2px
```

Sources: [src/examples/tools/prompt_utils.py:1-129](), [README.md:118-134]()

## Core Components

### Main Entry Point

The `rewrite()` function serves as the primary interface for prompt enhancement, orchestrating the entire optimization pipeline:

| Function | Purpose | Location |
|----------|---------|----------|
| `rewrite()` | Main entry point for prompt enhancement | [src/examples/tools/prompt_utils.py:122-129]() |
| `get_caption_language()` | Detects Chinese characters in input | [src/examples/tools/prompt_utils.py:30-39]() |
| `polish_prompt_zh()` | Chinese prompt optimization | [src/examples/tools/prompt_utils.py:74-119]() |
| `polish_prompt_en()` | English prompt optimization | [src/examples/tools/prompt_utils.py:41-72]() |
| `api()` | DashScope API integration | [src/examples/tools/prompt_utils.py:3-27]() |

### Language Detection Mechanism

The system uses Unicode range analysis to determine prompt language:

```mermaid
flowchart TD
    A["Input: prompt string"] --> B["get_caption_language()"]
    B --> C["Scan characters"]
    C --> D{"char in range \\u4e00-\\u9fff?"}
    D -->|"Yes"| E["return 'zh'"]
    D -->|"No"| F["Continue scanning"]
    F --> G{"More characters?"}
    G -->|"Yes"| C
    G -->|"No"| H["return 'en'"]
    
    style B fill:#f9f,stroke:#333,stroke-width:2px
    style E fill:#bfb,stroke:#333,stroke-width:2px
    style H fill:#bfb,stroke:#333,stroke-width:2px
```

Sources: [src/examples/tools/prompt_utils.py:30-39]()

## Prompt Optimization Strategies

### Chinese Prompt Enhancement

The Chinese optimization system (`polish_prompt_zh`) implements comprehensive prompt rewriting with specific focus on:

- **Content Preservation**: Maintains original meaning while adding descriptive details
- **Text Rendering**: Preserves exact text content in quotes with position specifications
- **Cultural Context**: Emphasizes Chinese traditional elements for appropriate content
- **Style Matching**: Applies culturally appropriate artistic styles

The system uses an extensive system prompt with detailed examples and constraints to ensure high-quality output.

### English Prompt Enhancement

The English optimization system (`polish_prompt_en`) focuses on:

- **Visual Completeness**: Expands brief inputs with inferred details
- **Technical Specifications**: Adds composition, lighting, and style details
- **Text Preservation**: Maintains quoted text content without translation
- **Style Precision**: Matches prompts to specific artistic styles

### Magic Prompt Suffixes

Both language paths append quality enhancement suffixes:

| Language | Magic Prompt | Purpose |
|----------|-------------|---------|
| Chinese | `"超清，4K，电影级构图"` | High definition, cinematic quality |
| English | `"Ultra HD, 4K, cinematic composition"` | Technical quality specifications |

Sources: [src/examples/tools/prompt_utils.py:62](), [src/examples/tools/prompt_utils.py:109]()

## API Integration and Error Handling

### DashScope Integration

```mermaid
sequenceDiagram
    participant User
    participant rewrite as "rewrite()"
    participant api as "api()"
    participant DashScope as "DashScope API"
    
    User->>rewrite: input_prompt
    rewrite->>api: enhanced_prompt_request
    
    loop "Retry on failure"
        api->>DashScope: POST request with messages
        DashScope-->>api: response
        alt "status_code == 200"
            api-->>rewrite: polished_prompt
        else "API failure"
            api->>api: retry
        end
    end
    
    rewrite->>rewrite: add_magic_prompt
    rewrite-->>User: final_enhanced_prompt
```

Sources: [src/examples/tools/prompt_utils.py:3-27](), [src/examples/tools/prompt_utils.py:64-72](), [src/examples/tools/prompt_utils.py:110-119]()

### Configuration Requirements

The system requires the `DASHSCOPE_API_KEY` environment variable for API authentication. The API integration supports multiple Qwen models:

- `qwen-plus`
- `qwen-max` 
- `qwen-plus-latest`
- `qwen-max-latest`

### Error Handling Strategy

The enhancement functions implement persistent retry logic with error logging, ensuring robustness against temporary API failures while maintaining the original prompt if enhancement fails.

Sources: [src/examples/tools/prompt_utils.py:5-8](), [src/examples/tools/prompt_utils.py:70-71](), [src/examples/tools/prompt_utils.py:117-118]()

## Usage Integration

The prompt enhancement system integrates into the Qwen-Image pipeline through multiple interfaces:

1. **Direct Import**: `from tools.prompt_utils import rewrite`
2. **Command Line**: Via example scripts with API key configuration
3. **Web Interface**: Integrated into the multi-GPU demo server

The system operates transparently, accepting raw user prompts and returning optimized versions ready for the DiffusionPipeline.

Sources: [README.md:122-132]()

---

