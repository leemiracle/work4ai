<!-- source: DeepWiki mcp.deepwiki.com · repo NevaMind-AI/memU · page 10 Use Cases and Examples · fetched 2026-11-19 -->

# Use Cases and Examples

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/example_1_conversation_memory.py](examples/example_1_conversation_memory.py)
- [examples/example_2_skill_extraction.py](examples/example_2_skill_extraction.py)
- [examples/example_3_multimodal_memory.py](examples/example_3_multimodal_memory.py)
- [examples/proactive/memory/config.py](examples/proactive/memory/config.py)
- [examples/proactive/memory/local/__init__.py](examples/proactive/memory/local/__init__.py)
- [examples/proactive/memory/local/common.py](examples/proactive/memory/local/common.py)
- [examples/proactive/memory/local/memorize.py](examples/proactive/memory/local/memorize.py)
- [examples/proactive/memory/local/tools.py](examples/proactive/memory/local/tools.py)
- [examples/proactive/memory/platform/__init__.py](examples/proactive/memory/platform/__init__.py)
- [examples/proactive/memory/platform/memorize.py](examples/proactive/memory/platform/memorize.py)
- [examples/proactive/memory/platform/tools.py](examples/proactive/memory/platform/tools.py)
- [examples/proactive/proactive.py](examples/proactive/proactive.py)
- [src/memu/prompts/category_summary/category.py](src/memu/prompts/category_summary/category.py)
- [src/memu/prompts/memory_type/skill.py](src/memu/prompts/memory_type/skill.py)

</details>



This page provides practical, real-world examples demonstrating memU's capabilities across different use cases. Each example includes working code patterns, configuration snippets, and architectural diagrams that connect high-level concepts to specific code entities in the codebase.

For API reference documentation, see [Python SDK Reference](#4). For deployment patterns, see [Server Deployment](#6). For architectural deep-dives, see [Advanced Topics](#7).

---

## Overview of Example Patterns

memU supports multiple integration patterns depending on your deployment model and use case:

| Pattern | Use Case | Key Files | Deployment |
|---------|----------|-----------|------------|
| **Local SDK** | Direct Python integration | `MemoryService` class | Self-hosted |
| **Cloud API** | HTTP-based integration | `/api/v3/memory/*` endpoints | memU Cloud |
| **Proactive Agent** | 24/7 background learning | Background task + MCP tools | Both |
| **Batch Processing** | Bulk memory ingestion | Async workflows | Both |

**Architecture: Example Integration Patterns**

```mermaid
graph TB
    subgraph "Pattern 1: Local SDK Direct Integration"
        APP1["Application Code"]
        MS1["MemoryService<br/>memorize/retrieve"]
        DB1["SQLite/PostgreSQL"]
        
        APP1 -->|"await memorize()"| MS1
        APP1 -->|"await retrieve()"| MS1
        MS1 --> DB1
    end
    
    subgraph "Pattern 2: Cloud API Integration"
        APP2["Application Code"]
        HTTP["HTTP Client<br/>aiohttp/requests"]
        CLOUD["api.memu.so<br/>POST /api/v3/memory/memorize"]
        
        APP2 --> HTTP
        HTTP --> CLOUD
    end
    
    subgraph "Pattern 3: Proactive Background Agent"
        AGENT["Main Agent Loop"]
        BG["Background Task<br/>asyncio.create_task"]
        MCP["MCP Tools<br/>memu_memory/memu_todos"]
        MS3["MemoryService"]
        
        AGENT -->|"trigger every N messages"| BG
        BG --> MS3
        AGENT -->|"call tools"| MCP
        MCP --> MS3
    end
    
    subgraph "Pattern 4: Multi-modal Batch"
        BATCH["Batch Processor"]
        FS["File System<br/>images/videos/docs"]
        MEMO["memorize pipeline<br/>7 steps"]
        VEC["Vector Store"]
        
        BATCH -->|"for file in files"| FS
        FS --> MEMO
        MEMO --> VEC
    end
    
    style MS1 fill:#f9f9f9,stroke:#333,stroke-width:2px
    style CLOUD fill:#f9f9f9,stroke:#333,stroke-width:2px
    style MS3 fill:#f9f9f9,stroke:#333,stroke-width:2px
    style MEMO fill:#f9f9f9,stroke:#333,stroke-width:2px
```

**Sources:** [examples/proactive/proactive.py:1-199](), [examples/proactive/memory/local/memorize.py:1-39](), [examples/proactive/memory/platform/memorize.py:1-32]()

---

## Basic Memorization Examples

### Simple Conversation Memory

The most common use case is memorizing chat conversations to build user profiles and preferences. This example processes multiple conversation files and generates structured memory categories.

For details, see [Conversation Memory](#10.1).

**Code Pattern:**

```python
from memu.app import MemoryService

# Initialize service with OpenAI profile
service = MemoryService(
    llm_profiles={
        "default": {
            "api_key": "your-openai-key",
            "chat_model": "gpt-4o-mini",
        }
    }
)

# Memorize a conversation resource
result = await service.memorize(
    resource_url="examples/resources/conversations/conv1.json",
    modality="conversation"
)
```

**Data Flow: Conversation → Memory Items**

```mermaid
flowchart LR
    JSON["conv1.json<br/>{role, content, timestamp}"]
    INGEST["ingest_resource"]
    PREPROCESS["preprocess_multimodal"]
    EXTRACT["extract_items<br/>LLM: profile/event/skill"]
    ITEMS["MemoryItems<br/>embedding + salience"]
    CATS["Categories<br/>summary updates"]
    
    JSON --> INGEST
    INGEST --> PREPROCESS
    PREPROCESS --> EXTRACT
    EXTRACT --> ITEMS
    ITEMS --> CATS
    
    style EXTRACT fill:#f9f9f9,stroke:#333,stroke-width:2px
    style ITEMS fill:#f9f9f9,stroke:#333,stroke-width:2px
```

**Sources:** [examples/example_1_conversation_memory.py:51-117](), [examples/proactive/memory/local/memorize.py:13-38]()

---

### Skill Extraction from Logs

Extracting technical skills and lessons learned from agent execution logs. This pattern uses incremental learning where each log file updates the existing memory state.

For details, see [Skill Extraction from Logs](#10.2).

```python
# Custom config for skill extraction
skill_categories = [
    {"name": "deployment_execution", "description": "Deployment actions"},
    {"name": "lessons_learned", "description": "Key reflections"}
]

service = MemoryService(
    llm_profiles={"default": {"api_key": api_key, "chat_model": "gpt-4o-mini"}},
    memorize_config={
        "memory_types": ["skill"],
        "memory_categories": skill_categories,
    }
)

# Incremental update per log file
result = await service.memorize(resource_url="logs/deploy_v1.log", modality="document")
```

**Sources:** [examples/example_2_skill_extraction.py:134-214]()

---

### Multi-modal Content Processing

Processing images, videos, and documents with vision APIs to generate a unified memory category file.

For details, see [Multi-modal Content Processing](#10.3).

```python
resources = [
    ("docs/manual.pdf", "document"),
    ("images/diagram.png", "image"),
]

for resource_file, modality in resources:
    await service.memorize(resource_url=resource_file, modality=modality)
```

**Sources:** [examples/example_3_multimodal_memory.py:58-137]()

---

## Proactive Agent Pattern

Building a 24/7 proactive agent that predicts intent and pre-fetches context using a background task pattern.

For details, see [Proactive Agent Pattern](#10.4).

**Sequence: Proactive Task Management**

```mermaid
sequenceDiagram
    participant User
    participant MainLoop as "proactive.py<br/>ClaudeSDKClient"
    participant MemTask as "asyncio.create_task"
    participant MemU as "MemoryService<br/>memorize()"
    participant MCP as "tools.py<br/>memu_todos"
    
    User->>MainLoop: "Ask about task"
    MainLoop->>MainLoop: "Process request"
    
    Note over MainLoop,MemTask: Threshold Reached (N=2)
    MainLoop->>MemTask: "trigger_memorize()"
    MemTask->>MemU: "memorize()"
    
    MainLoop->>MCP: "get_todos()"
    MCP->>MemU: "list_memory_categories()"
    MemU-->>MainLoop: "Pending tasks: [Todo]"
```

**Sources:** [examples/proactive/proactive.py:1-199](), [examples/proactive/memory/local/tools.py:1-43]()

---

## Custom Memory Types and Categories

Guide for defining custom memory types (e.g., "record") beyond the defaults and configuring custom categories with specialized summarization prompts.

For details, see [Custom Memory Types and Categories](#10.5).

```python
# examples/proactive/memory/config.py
memorize_config = {
    "memory_types": ["record"],
    "memory_type_prompts": {
        "record": {
            "objective": {"ordinal": 10, "prompt": "Extract planned/done records"},
            "workflow": {"ordinal": 20, "prompt": "Focus on user asks and agent suggestions"}
        }
    }
}
```

**Sources:** [examples/proactive/memory/config.py:1-50]()

---

## OpenRouter and Multi-Provider Setup

Example using OpenRouter for LLM access and switching between different providers like Grok or Doubao for specific memory tasks.

For details, see [OpenRouter and Multi-Provider Setup](#10.6).

```python
service = MemoryService(
    llm_profiles={
        "default": {
            "backend": "openrouter",
            "base_url": "https://openrouter.ai/api/v1",
            "api_key": "sk-or-...",
            "chat_model": "anthropic/claude-3-5-sonnet"
        }
    }
)
```

**Sources:** [examples/proactive/memory/local/common.py:11-31](), [examples/proactive/memory/platform/tools.py:6-23]()

---

