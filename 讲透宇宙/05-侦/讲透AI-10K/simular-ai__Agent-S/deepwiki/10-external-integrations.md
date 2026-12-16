<!-- source: DeepWiki mcp.deepwiki.com · repo simular-ai/Agent-S · page 10 External Integrations · fetched 2026-11-19 -->

# External Integrations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [gui_agents/s1/utils/query_perplexica.py](gui_agents/s1/utils/query_perplexica.py)
- [gui_agents/s2/utils/query_perplexica.py](gui_agents/s2/utils/query_perplexica.py)
- [integrations/openclaw/README.md](integrations/openclaw/README.md)
- [integrations/openclaw/SKILL.md](integrations/openclaw/SKILL.md)
- [integrations/openclaw/agent_s_task](integrations/openclaw/agent_s_task)
- [integrations/openclaw/agent_s_wrapper.py](integrations/openclaw/agent_s_wrapper.py)
- [requirements.txt](requirements.txt)

</details>



This document covers the external service integrations used by the Agent-S framework. These integrations extend the agents' capabilities beyond local desktop automation by providing access to web-based knowledge retrieval, optical character recognition, search capabilities, and third-party agent frameworks.

For information about LLM provider integrations (OpenAI, Anthropic, Gemini, etc.), see page 2.2. For details about the knowledge systems that utilize these external integrations, see page 6.4.

## Overview

The Agent-S framework integrates with external services to enhance agent capabilities across multiple domains:

| Integration Type | Service | Purpose | Key Dependencies |
|------------------|---------|---------|------------------|
| Web Search & Knowledge | Perplexica | Real-time web search and information retrieval | `requests` |
| Optical Character Recognition | PaddleOCR | Advanced OCR with support for multiple languages | `paddleocr`, `paddlepaddle` |
| Optical Character Recognition | Tesseract OCR | Traditional OCR engine via pytesseract | `pytesseract` |
| Embedding Engines | OpenAI/Gemini/Azure | Semantic similarity search in knowledge bases | `openai`, `google-genai` |
| Third-party Frameworks | OpenClaw | Integration for the OpenClaw agent framework | `gui-agents` |

Sources: [requirements.txt:4-18](), [integrations/openclaw/README.md:1-25]()

## Perplexica Web Search Integration

Perplexica is an external web search service that provides real-time knowledge retrieval capabilities to both AgentS1 and AgentS2. The integration allows agents to query web information when local knowledge is insufficient for task completion.

### Integration Architecture

```mermaid
graph TB
    subgraph "Agent-S Framework"
        MGR["Manager Agent"]
        GS["GraphSearchAgent"]
    end
    
    subgraph "Perplexica Integration Layer"
        S1_QUERY["gui_agents/s1/utils/query_perplexica.py"]
        S2_QUERY["gui_agents/s2/utils/query_perplexica.py"]
        FUNC["query_to_perplexica()"]
        
        S1_QUERY --> FUNC
        S2_QUERY --> FUNC
    end
    
    subgraph "External Service"
        PERPLEXICA_API["Perplexica API"]
        ENDPOINT["/api/search"]
        
        PERPLEXICA_API --> ENDPOINT
    end
    
    subgraph "Environment Configuration"
        ENV_VAR["os.getenv('PERPLEXICA_URL')"]
        URL_FORMAT["http://localhost:{port}/api/search"]
        
        ENV_VAR --> URL_FORMAT
    end
    
    MGR --> S2_QUERY
    GS --> S1_QUERY
    
    FUNC --> PERPLEXICA_API
    FUNC --> ENV_VAR
```

Sources: [gui_agents/s1/utils/query_perplexica.py:5-11](), [gui_agents/s2/utils/query_perplexica.py:5-11]()

### Configuration and Implementation
The integration relies on the `PERPLEXICA_URL` environment variable [gui_agents/s2/utils/query_perplexica.py:7-11](). The implementation uses a POST request to the `webSearch` focus mode, passing the query and history as a JSON payload [gui_agents/s2/utils/query_perplexica.py:14-16]().

For details, see [Perplexica Search Integration](#10.1).

## OCR Services

Agent-S supports multiple OCR engines for text detection and grounding. These services are essential for identifying UI elements that lack accessibility metadata.

- **PaddleOCR**: Used for advanced multi-language support and high-accuracy text detection [requirements.txt:8-9]().
- **Tesseract**: Provided via `pytesseract`, used as a standard OCR engine for text extraction [requirements.txt:17]().

For details, see [OCR Services](#10.2).

## Embedding Engines

Embedding engines are utilized for semantic similarity search within the Knowledge Base systems of AgentS2 and AgentS3. The framework supports several providers:
- **OpenAI**: Standard embedding models via the `openai` package.
- **Gemini**: Google's generative AI embeddings via `google-genai`.
- **Azure**: Enterprise-grade embedding services via Azure OpenAI integrations.

For details, see [Embedding Engines](#10.3).

## OpenClaw Integration

The OpenClaw integration enables the [OpenClaw](https://github.com/openclaw/openclaw) agent framework to use Agent-S as a specialized skill for autonomous GUI automation tasks [integrations/openclaw/README.md:3-7]().

### Integration Components

```mermaid
graph LR
    subgraph "OpenClaw Environment"
        OC_AGENT["OpenClaw Agent"]
        BASH_TOOL["Bash Tool"]
    end

    subgraph "Integration Wrapper"
        TASK_SH["agent_s_task (bash script)"]
        WRAPPER_PY["agent_s_wrapper.py"]
    end

    subgraph "Agent-S Core"
        CLI["agent_s CLI"]
        WORKER["AgentS3 Worker"]
    end

    OC_AGENT --> BASH_TOOL
    BASH_TOOL --> TASK_SH
    TASK_SH --> WRAPPER_PY
    WRAPPER_PY --> CLI
    CLI --> WORKER
```

Sources: [integrations/openclaw/agent_s_task:1-15](), [integrations/openclaw/agent_s_wrapper.py:17-48]()

### Key Features
- **Skill Interface**: Defined in `SKILL.md`, allowing OpenClaw agents to understand when and how to invoke Agent-S [integrations/openclaw/SKILL.md:1-45]().
- **Wrapper Script**: `agent_s_wrapper.py` handles the translation of natural language tasks into Agent-S CLI commands, including model selection (defaulting to Claude 3.5 Sonnet) and grounding configuration [integrations/openclaw/agent_s_wrapper.py:41-67]().
- **Execution**: The `agent_s_task` bash script serves as the entry point for OpenClaw's bash tool [integrations/openclaw/agent_s_task:5-15]().

For details, see [OpenClaw Integration](#10.4).

Sources: [integrations/openclaw/README.md:1-125](), [integrations/openclaw/agent_s_wrapper.py:1-181](), [integrations/openclaw/SKILL.md:1-103]()

---

