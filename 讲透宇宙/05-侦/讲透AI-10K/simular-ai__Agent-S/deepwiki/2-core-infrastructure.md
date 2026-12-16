<!-- source: DeepWiki mcp.deepwiki.com · repo simular-ai/Agent-S · page 2 Core Infrastructure · fetched 2026-11-19 -->

# Core Infrastructure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [gui_agents/s2/core/engine.py](gui_agents/s2/core/engine.py)
- [gui_agents/s2/core/mllm.py](gui_agents/s2/core/mllm.py)
- [gui_agents/s3/core/engine.py](gui_agents/s3/core/engine.py)
- [gui_agents/s3/core/mllm.py](gui_agents/s3/core/mllm.py)
- [tests/test_providers.py](tests/test_providers.py)

</details>



The Core Infrastructure consists of shared components used across all Agent-S versions (S1, S2, S2.5, S3). These components provide abstraction layers for Large Multimodal Model (LMM) integration, GUI grounding and action execution, memory management, and external service integration. The infrastructure enables agent implementations to remain independent of specific LMM providers, operating system platforms, and external service implementations.

## Infrastructure Overview

The core infrastructure is organized into four primary subsystems:

| Subsystem | Primary Components | Purpose |
|-----------|-------------------|---------|
| **LMM Infrastructure** | `LMMEngine`, `LMMAgent` | Unified interface for multiple LMM providers with message management |
| **Grounding Infrastructure** | `ACI`, `OSWorldACI` | Platform-agnostic GUI element detection and action execution |
| **Memory Infrastructure** | `KnowledgeBase`, `ProceduralMemory` | Experience storage and retrieval across agent versions |
| **External Services** | Perplexica, OCR, Embeddings | Web search, text extraction, and semantic similarity |

```mermaid
graph TB
    subgraph "Agent Implementations"
        S1["AgentS1"]
        S2["AgentS2"]
        S2_5["AgentS2_5"]
        S3["AgentS3"]
    end
    
    subgraph "Core Infrastructure"
        direction TB
        
        subgraph "LMM Infrastructure"
            LMMAgent["LMMAgent<br/>Message Management"]
            LMMEngine["LMMEngine<br/>Provider Abstraction"]
        end
        
        subgraph "Grounding Infrastructure"
            ACI["ACI Base Class"]
            OSWorldACI["OSWorldACI<br/>Visual + Text Grounding"]
        end
        
        subgraph "Memory Infrastructure"
            KB["KnowledgeBase"]
            ProcMem["PROCEDURAL_MEMORY"]
        end
        
        subgraph "External Services"
            Perplexica["Perplexica Search"]
            OCR["PaddleOCR"]
            Embeddings["Embedding Engines"]
        end
    end
    
    subgraph "Provider APIs"
        OpenAI["OpenAI"]
        Anthropic["Anthropic"]
        Gemini["Gemini"]
        Azure["Azure"]
        vLLM["vLLM"]
        HF["HuggingFace"]
        OR["OpenRouter"]
        Parasail["Parasail"]
        Ollama["Ollama"]
        DeepSeek["DeepSeek"]
        Qwen["Qwen"]
    end
    
    S1 --> LMMAgent
    S2 --> LMMAgent
    S2_5 --> LMMAgent
    S3 --> LMMAgent
    
    S1 --> ACI
    S2 --> OSWorldACI
    S2_5 --> OSWorldACI
    S3 --> OSWorldACI
    
    S2 --> KB
    S2_5 --> ProcMem
    S3 --> ProcMem
    
    LMMAgent --> LMMEngine
    LMMEngine --> OpenAI
    LMMEngine --> Anthropic
    LMMEngine --> Gemini
    LMMEngine --> Azure
    LMMEngine --> vLLM
    LMMEngine --> HF
    LMMEngine --> OR
    LMMEngine --> Parasail
    LMMEngine --> Ollama
    LMMEngine --> DeepSeek
    LMMEngine --> Qwen
    
    OSWorldACI --> LMMAgent
    OSWorldACI --> OCR
    
    KB --> Embeddings
    KB --> Perplexica
```

Sources: [gui_agents/s2/core/engine.py:1-486](), [gui_agents/s3/core/mllm.py:17-102](), [gui_agents/s2/agents/grounding.py:1-601]()

This page provides an overview of the core infrastructure. For detailed documentation on specific subsystems, see:
- **LMM System**: [LMM Engine Architecture](#2.1), [LMM Provider Integration](#2.2), [LMMAgent Message Management](#2.3)
- **Grounding System**: [Agent-Computer Interface (ACI)](#4), [OSWorldACI Implementation](#4.1), [Visual and Text Grounding](#4.2)
- **Memory System**: [Memory Systems and Knowledge Base](#6.4), [Procedural Memory and Prompts](#3.6)
- **External Services**: [Perplexica Search Integration](#10.1), [OCR Services](#10.2), [Embedding Engines](#10.3)

## LMM Infrastructure

The LMM Infrastructure provides a two-layer architecture for Large Multimodal Model integration with provider abstraction and unified conversation management. This enables all agent versions to interact with 10+ LMM providers through a single interface.

### Architecture Layers

```mermaid
graph TB
    subgraph "Application Layer"
        AS25["AgentS2_5"]
        AS2["AgentS2"]  
        AS1["AgentS1"]
        WORKER["Worker"]
        MANAGER["Manager"]
    end
    
    subgraph "Conversation Management Layer"
        LMM_AGENT["LMMAgent<br/>Unified Interface"]
        MESSAGES["messages[]<br/>Conversation History"]
        FACTORY["Engine Factory<br/>engine_type selection"]
    end
    
    subgraph "Engine Abstraction Layer"
        BASE_ENGINE["LMMEngine<br/>Abstract Base Class"]
        
        subgraph "Generation Engines"
            OPENAI_GEN["LMMEngineOpenAI"]
            ANTHROPIC_GEN["LMMEngineAnthropic"]
            AZURE_GEN["LMMEngineAzureOpenAI"]
            GEMINI_GEN["LMMEngineGemini"]
            VLLM_GEN["LMMEnginevLLM"]
            HF_GEN["LMMEngineHuggingFace"]
            OR_GEN["LMMEngineOpenRouter"]
            PARASAIL_GEN["LMMEngineParasail"]
        end
        
        subgraph "Embedding Engines"
            OPENAI_EMB["OpenAIEmbeddingEngine"]
            GEMINI_EMB["GeminiEmbeddingEngine"]
            AZURE_EMB["AzureOpenAIEmbeddingEngine"]
        end
    end
    
    subgraph "Provider APIs"
        OPENAI_API["OpenAI API"]
        ANTHROPIC_API["Anthropic API"]
        GOOGLE_API["Google Gemini API"]
        AZURE_API["Azure OpenAI"]
        VLLM_API["vLLM Server"]
        HF_API["HuggingFace Inference"]
        OR_API["OpenRouter API"]
        PARASAIL_API["Parasail API"]
        OLLAMA_API["Ollama (OpenAI-compatible)"]
        DEEPSEEK_API["DeepSeek (OpenAI-compatible)"]
    end
    
    AS25 --> LMM_AGENT
    AS2 --> LMM_AGENT
    AS1 --> LMM_AGENT
    WORKER --> LMM_AGENT
    MANAGER --> LMM_AGENT
    
    LMM_AGENT --> FACTORY
    LMM_AGENT --> MESSAGES
    FACTORY --> BASE_ENGINE
    
    BASE_ENGINE --> OPENAI_GEN
    BASE_ENGINE --> ANTHROPIC_GEN
    BASE_ENGINE --> AZURE_GEN
    BASE_ENGINE --> GEMINI_GEN
    BASE_ENGINE --> VLLM_GEN
    BASE_ENGINE --> HF_GEN
    BASE_ENGINE --> OR_GEN
    BASE_ENGINE --> PARASAIL_GEN
    
    BASE_ENGINE --> OPENAI_EMB
    BASE_ENGINE --> GEMINI_EMB
    BASE_ENGINE --> AZURE_EMB
    
    OPENAI_GEN --> OPENAI_API
    ANTHROPIC_GEN --> ANTHROPIC_API
    GEMINI_GEN --> GOOGLE_API
    AZURE_GEN --> AZURE_API
    VLLM_GEN --> VLLM_API
    HF_GEN --> HF_API
    OR_GEN --> OR_API
    PARASAIL_GEN --> PARASAIL_API
    
    OPENAI_EMB --> OPENAI_API
    GEMINI_EMB --> GOOGLE_API
    AZURE_EMB --> AZURE_API
```

Sources: [gui_agents/s3/core/engine.py:15-16](), [gui_agents/s3/core/mllm.py:17-106]()

### Engine Class Hierarchy

The `LMMEngine` class serves as the abstract base class for all provider implementations. Each concrete engine implements the `generate()` method for text generation, and specialized embedding engines implement `get_embeddings()`:

```mermaid
classDiagram
    class LMMEngine {
        <<abstract>>
    }
    
    class LMMEngineOpenAI {
        +model: str
        +base_url: str
        +api_key: str
        +llm_client: OpenAI
        +generate(messages, temperature, max_new_tokens) str
    }
    
    class LMMEngineAnthropic {
        +model: str
        +thinking: bool
        +api_key: str
        +llm_client: Anthropic
        +generate(messages, temperature, max_new_tokens) str
        +generate_with_thinking(messages, ...) str
    }
    
    class LMMEngineAzureOpenAI {
        +model: str
        +azure_endpoint: str
        +api_version: str
        +api_key: str
        +generate(messages, temperature, max_new_tokens) str
    }
    
    class OpenAIEmbeddingEngine {
        +model: str
        +api_key: str
        +get_embeddings(text) ndarray
    }
    
    LMMEngine <|-- LMMEngineOpenAI
    LMMEngine <|-- LMMEngineAnthropic
    LMMEngine <|-- LMMEngineAzureOpenAI
    LMMEngine <|-- OpenAIEmbeddingEngine
    LMMEngine <|-- GeminiEmbeddingEngine
    LMMEngine <|-- LMMEngineGemini
    LMMEngine <|-- LMMEnginevLLM
    LMMEngine <|-- LMMEngineHuggingFace
    LMMEngine <|-- LMMEngineOpenRouter
    LMMEngine <|-- LMMEngineParasail
    LMMEngine <|-- AzureOpenAIEmbeddingEngine
```

Sources: [gui_agents/s3/core/engine.py:15-16](), [gui_agents/s2/core/engine.py:22-54](), [gui_agents/s3/core/engine.py:19-68](), [gui_agents/s3/core/engine.py:71-152]()

### Conversation Management with LMMAgent

The `LMMAgent` class provides the unified interface for conversation management and engine selection. It handles provider-specific message formatting and maintains conversation history. Recent updates to `LMMAgent` in S3 include specific logic for **Ollama**, **DeepSeek**, and **Qwen** by wrapping `LMMEngineOpenAI` with custom endpoints [gui_agents/s3/core/mllm.py:38-100]().

| Method | Purpose | Key Parameters |
|--------|---------|----------------|
| `__init__()` | Initialize with engine and system prompt | `engine_params`, `system_prompt`, `engine` |
| `add_message()` | Add user/assistant message with optional images | `text_content`, `image_content`, `role` |
| `get_response()` | Generate response from current conversation | `temperature`, `max_new_tokens` |
| `reset()` | Clear conversation history except system prompt | None |
| `encode_image()` | Convert image to base64 for API calls | `image_content` |

The engine selection uses a factory pattern based on `engine_type` [gui_agents/s3/core/mllm.py:21-102]().

```mermaid
graph LR
    subgraph "LMMAgent Factory Pattern"
        INIT["LMMAgent.__init__()"]
        ENGINE_PARAMS["engine_params<br/>{'engine_type': str}"]
        
        subgraph "Engine Type Selection"
            OPENAI_TYPE["'openai'"]
            ANTHROPIC_TYPE["'anthropic'"]
            OLLAMA_TYPE["'ollama'"]
            DEEPSEEK_TYPE["'deepseek'"]
            QWEN_TYPE["'qwen'"]
        end
        
        subgraph "Engine Instantiation"
            OPENAI_ENGINE["LMMEngineOpenAI"]
            ANTHROPIC_ENGINE["LMMEngineAnthropic"]
            OLLAMA_WRAP["OpenAI Wrapper (OLLAMA_HOST)"]
            DEEPSEEK_WRAP["OpenAI Wrapper (DEEPSEEK_ENDPOINT)"]
            QWEN_WRAP["OpenAI Wrapper (QWEN_ENDPOINT)"]
        end
    end
    
    INIT --> ENGINE_PARAMS
    ENGINE_PARAMS --> OPENAI_TYPE
    ENGINE_PARAMS --> ANTHROPIC_TYPE
    ENGINE_PARAMS --> OLLAMA_TYPE
    ENGINE_PARAMS --> DEEPSEEK_TYPE
    ENGINE_PARAMS --> QWEN_TYPE
    
    OPENAI_TYPE --> OPENAI_ENGINE
    ANTHROPIC_TYPE --> ANTHROPIC_ENGINE
    OLLAMA_TYPE --> OLLAMA_WRAP
    DEEPSEEK_TYPE --> DEEPSEEK_WRAP
    QWEN_TYPE --> QWEN_WRAP
```

Sources: [gui_agents/s3/core/mllm.py:17-102](), [gui_agents/s3/core/mllm.py:175-276](), [tests/test_providers.py:22-70]()

For detailed information on LMM engines and message formatting, see [LMM Engine Architecture](#2.1), [LMM Provider Integration](#2.2), and [LMMAgent Message Management](#2.3).

## Grounding Infrastructure

The Grounding Infrastructure provides platform-agnostic GUI interaction through the Agent-Computer Interface (ACI). The `OSWorldACI` class implements visual and text grounding strategies to translate natural language descriptions into executable coordinates and actions.

### ACI Components

| Component | Location | Purpose |
|-----------|----------|---------|
| `ACI` base class | [gui_agents/s2/agents/grounding.py:19-22]() | Abstract interface for platform-specific implementations |
| `OSWorldACI` | [gui_agents/s2/agents/grounding.py:159-601]() | Cross-platform grounding with visual and text strategies |
| `@agent_action` decorator | [gui_agents/s2/agents/grounding.py:25-27]() | Marks executable agent actions |
| Visual grounding | [gui_agents/s2/agents/grounding.py:194-210]() | LMM-based coordinate generation from descriptions |
| Text grounding | [gui_agents/s2/agents/grounding.py:250-291]() | OCR-based coordinate generation from text phrases |

### Dual Grounding Strategy

The `OSWorldACI` uses two complementary grounding approaches:

**Visual Grounding** ([gui_agents/s2/agents/grounding.py:194-210]()): Uses an LMM to identify GUI elements from natural language descriptions. The `generate_coords()` method sends the screenshot and description to the grounding model, which returns (x, y) coordinates.

**Text Grounding** ([gui_agents/s2/agents/grounding.py:250-291]()): Uses OCR (pytesseract) to detect word-level bounding boxes, then uses an LMM to identify the target phrase. The `generate_text_coords()` method supports alignment (`start`, `end`, or `center`) for precise text selection.

Sources: [gui_agents/s2/agents/grounding.py:159-174](), [gui_agents/s2/agents/grounding.py:397-408](), [gui_agents/s2/agents/grounding.py:30-47]()

For detailed documentation on the grounding system, see [Agent-Computer Interface (ACI)](#4), [Visual and Text Grounding](#4.2), and [Agent Action Primitives](#4.3).

## Memory Infrastructure

The Memory Infrastructure provides experience storage and retrieval mechanisms. Agent versions S2, S2.5, and S3 use the `PROCEDURAL_MEMORY` class to store prompts for different agent roles, while S2 additionally uses a `KnowledgeBase` for episodic and narrative memory.

### Procedural Memory

The `PROCEDURAL_MEMORY` class contains static prompt templates for:
- **Worker prompts**: Action generation instructions used by Worker agents in all versions.
- **Manager prompts**: Task decomposition and planning used by Manager agents in S2.
- **Reflection prompts**: Self-evaluation and critique used by Reflection agents in S2, S2.5, and S3.
- **Evaluation prompts**: Trajectory scoring used by comparative judges in S3.

### KnowledgeBase (S2 Only)

The `KnowledgeBase` class in S2 maintains two types of memory:
- **Episodic Memory**: Stores successful action sequences with screenshots and outcomes.
- **Narrative Memory**: Stores high-level task summaries and insights.

For detailed documentation on memory systems, see [Memory Systems and Knowledge Base](#6.4) and [Procedural Memory and Prompts](#3.6).

## External Service Integration

The Core Infrastructure integrates with external services for enhanced capabilities:

### OCR Services

- **PaddleOCR Server**: Remote OCR service for text extraction from screenshots.
- **Tesseract (pytesseract)**: Local OCR for word-level bounding box generation [gui_agents/s2/agents/grounding.py:213-247]().

### Embedding Engines

Three embedding engine implementations for semantic similarity search in memory retrieval:

| Engine | Class | Environment Variable |
|--------|-------|---------------------|
| OpenAI | `OpenAIEmbeddingEngine` | `OPENAI_API_KEY` |
| Gemini | `GeminiEmbeddingEngine` | `GEMINI_API_KEY` |
| Azure | `AzureOpenAIEmbeddingEngine` | `AZURE_OPENAI_API_KEY`, `OPENAI_API_VERSION`, `AZURE_OPENAI_ENDPOINT` |

Sources: [gui_agents/s2/core/engine.py:22-148](), [gui_agents/s2/agents/grounding.py:213-247]()

## Message Format Handling

The `LMMAgent` handles provider-specific message formatting within the `add_message()` method. Each provider requires different formats for multimodal content. S3's `LMMAgent` includes specialized handling for Anthropic's `thinking` mode [gui_agents/s3/core/engine.py:100-110]() and OpenAI's role alternation requirements [gui_agents/s3/core/mllm.py:183-228]().

For detailed provider-specific message format handling, see [LMMAgent Message Management](#2.3).

## Error Handling and Resilience

### Retry Mechanisms

All engine implementations use `@backoff.on_exception` decorators for resilient API calls. The retry mechanism handles common API errors such as `APIConnectionError`, `APIError`, and `RateLimitError` [gui_agents/s3/core/engine.py:39-41](), [gui_agents/s3/core/engine.py:88-90]().

Configuration parameters are resolved with fallback to environment variables:

```python
# Pattern used in LMMEngineOpenAI
api_key = self.api_key or os.getenv("OPENAI_API_KEY")
if api_key is None:
    raise ValueError("An API Key needs to be provided...")
```

Sources: [gui_agents/s3/core/engine.py:43-47](), [gui_agents/s3/core/engine.py:92-96]()

For detailed configuration, see [Configuration Parameters](#5.3).

---

