<!-- source: DeepWiki mcp.deepwiki.com · repo protectai/llm-guard · page 5 Integration & Usage · fetched 2026-11-28 -->

# Integration & Usage

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Makefile](Makefile)
- [README.md](README.md)
- [docs/index.md](docs/index.md)
- [docs/tutorials/litellm.md](docs/tutorials/litellm.md)
- [mkdocs.yml](mkdocs.yml)
- [pyproject.toml](pyproject.toml)

</details>



This page explains how to integrate LLM Guard into your applications, covering both direct Python library usage and API-based integration patterns. It also describes how LLM Guard fits into common LLM workflows, and how to connect it with popular frameworks and proxies. This document is intended for developers and architects seeking to add LLM security, content moderation, and policy enforcement to their LLM-powered systems.

- For details on the Python API and scanner interfaces, see [Python Library Usage](#5.1).
- For HTTP API usage and endpoints, see [API Client Integration](#5.2).
- For LiteLLM proxy integration, see [LiteLLM Integration](#5.3).
- For framework-specific guides (Langchain, LlamaIndex, OpenAI SDK), see [Framework Integrations](#5.4).

For information about the scanner framework, scanner catalog, or model infrastructure, see the following pages:
- [Scanner Framework](#2.1)
- [Scanner Catalog](#2.3)
- [Model Infrastructure](#2.2)

---

## Purpose and Scope

This document covers:
- Integration patterns for LLM Guard (library and API)
- How to connect LLM Guard to LLM providers and frameworks
- The relationship between LLM Guard system components and code entities
- Typical usage scenarios and supported workflows

It does **not** cover:
- Scanner implementation details (see [Scanner Framework](#2.1))
- API endpoint reference (see [API Endpoints](#4.1))
- Deployment and configuration (see [API Service (llm-guard-api)](#4))

---

## Integration Patterns Overview

LLM Guard supports two primary integration patterns:

| Pattern                   | Description                                                                 | Typical Use Cases                        |
|---------------------------|-----------------------------------------------------------------------------|------------------------------------------|
| Direct Python Library     | Import `llm_guard` in Python, use scanner classes and methods directly      | Custom apps, fine-grained control        |
| API-Based Integration     | Use `llm-guard-api` via HTTP (REST), language-agnostic                      | Polyglot stacks, proxies, microservices  |

**Framework integrations** (Langchain, LlamaIndex, OpenAI SDK) and **proxy integrations** (LiteLLM) are built on top of these patterns.

Sources:  
[README.md:17-47](), [docs/index.md:9-38](), [docs/tutorials/litellm.md:1-173]()

---

### Diagram: Integration Ecosystem and Code Entities

```mermaid
graph TB
    subgraph "Natural Language Space"
        User["User/Application"]
        LLMProvider["LLM Provider (OpenAI, Anthropic, etc.)"]
        Langchain["Langchain"]
        LlamaIndex["LlamaIndex"]
        LiteLLM["LiteLLM Proxy"]
    end

    subgraph "LLM Guard Integration Layer"
        DirectPython["import llm_guard"]
        APIService["llm-guard-api (FastAPI)"]
    end

    subgraph "Code Entity Space"
        ScannerClass["llm_guard.scanners.Scanner"]
        ScanMethod["Scanner.scan()"]
        APIRouteAnalyzePrompt["/analyze/prompt"]
        APIRouteScanPrompt["/scan/prompt"]
        APIRouteAnalyzeOutput["/analyze/output"]
        APIRouteScanOutput["/scan/output"]
        ConfigYML["scanners.yml"]
    end

    User -->|calls| DirectPython
    User -->|calls| APIService
    DirectPython -->|uses| ScannerClass
    ScannerClass -->|calls| ScanMethod
    APIService -->|exposes| APIRouteAnalyzePrompt
    APIService -->|exposes| APIRouteScanPrompt
    APIService -->|exposes| APIRouteAnalyzeOutput
    APIService -->|exposes| APIRouteScanOutput
    APIService -->|reads| ConfigYML
    Langchain -->|integrates| DirectPython
    LlamaIndex -->|integrates| DirectPython
    LiteLLM -->|calls| APIService
    LLMProvider -->|receives| User
```

Sources:  
[README.md:17-47](), [docs/tutorials/litellm.md:1-173]()

---

## Typical Integration Workflows

LLM Guard can be inserted at various points in the LLM application stack:

1. **Pre-LLM (Input Protection):**  
   Scan and sanitize user prompts before sending to the LLM.
2. **Post-LLM (Output Validation):**  
   Scan and validate LLM responses before returning to the user.
3. **Proxy/Framework Integration:**  
   Moderate requests and responses transparently via proxies (e.g., LiteLLM) or frameworks (e.g., Langchain).

### Table: Integration Points

| Integration Point         | Code Entity / API Route                | Description                                 |
|--------------------------|----------------------------------------|---------------------------------------------|
| Input Scanning           | `Scanner.scan()`<br>`/analyze/prompt`<br>`/scan/prompt` | Validates and sanitizes prompts             |
| Output Scanning          | `Scanner.scan()`<br>`/analyze/output`<br>`/scan/output` | Validates and sanitizes LLM responses       |
| Proxy Moderation         | `llmguard_moderations` (LiteLLM)       | Moderates via API callback                  |
| Framework Integration    | Custom Chains/Callbacks                | Integrates with Langchain, LlamaIndex, etc. |

Sources:  
[README.md:17-47](), [docs/tutorials/litellm.md:1-173]()

---

### Diagram: Data Flow from User to LLM Guard Code Entities

```mermaid
sequenceDiagram
    participant "User" as User
    participant "App/Proxy" as AppProxy
    participant "llm_guard.scanners.Scanner" as ScannerClass
    participant "llm-guard-api" as APIService
    participant "LLM Provider" as LLMProvider

    User->>AppProxy: "Prompt/Request"
    AppProxy->>ScannerClass: "scan(prompt)" (if direct)
    AppProxy->>APIService: "POST /analyze/prompt" (if API)
    APIService->>ScannerClass: "Scanner.scan()"
    ScannerClass-->>APIService: "sanitized_text, is_valid, risk_score"
    APIService-->>AppProxy: "sanitized_text, is_valid, risk_score"
    AppProxy->>LLMProvider: "sanitized_text" (if is_valid)
    LLMProvider-->>AppProxy: "LLM response"
    AppProxy->>ScannerClass: "scan(response)" (output scan, if direct)
    AppProxy->>APIService: "POST /analyze/output" (output scan, if API)
    APIService->>ScannerClass: "Scanner.scan()"
    ScannerClass-->>APIService: "sanitized_text, is_valid, risk_score"
    APIService-->>AppProxy: "sanitized_text, is_valid, risk_score"
    AppProxy-->>User: "sanitized_text" (if is_valid)
```

Sources:  
[README.md:17-47](), [docs/tutorials/litellm.md:1-173]()

---

## Supported Integration Scenarios

LLM Guard is designed to be flexible and fit into a variety of LLM application architectures:

| Scenario                        | Integration Pattern         | Example Stack/Frameworks         |
|----------------------------------|----------------------------|----------------------------------|
| Python LLM App                   | Direct Library             | Custom Python, OpenAI SDK        |
| API Gateway / Microservice       | API-Based                  | FastAPI, Flask, Node.js, etc.    |
| Proxy Moderation (100+ LLMs)     | API via Proxy              | LiteLLM Proxy                    |
| RAG/Agent Frameworks             | Direct Library             | Langchain, LlamaIndex            |
| Language-Agnostic Applications   | API-Based                  | Curl, HTTP clients, Java, Go     |

Sources:  
[README.md:17-47](), [docs/tutorials/litellm.md:1-173]()

---

## Integration with LiteLLM Proxy

LLM Guard can be used as a moderation backend for [LiteLLM Proxy](https://github.com/BerriAI/litellm), enabling content moderation and security checks across 100+ LLM providers. This is achieved by configuring the `llmguard_moderations` callback in LiteLLM, which routes moderation requests to the `llm-guard-api` service.

**Key integration points:**
- Set `LLM_GUARD_API_BASE` to your deployed API endpoint.
- Add `llmguard_moderations` to `callbacks` in LiteLLM config.
- Enable/disable moderation per API key or per request.

**Relevant code/config entities:**
- `llmguard_moderations` callback (LiteLLM)
- `llm-guard-api` endpoints (`/analyze/prompt`, `/analyze/output`)
- LiteLLM `config.yaml` (for callback and key settings)

Sources:  
[docs/tutorials/litellm.md:1-173]()

---

### Table: LiteLLM Integration Modes

| Mode                | How to Enable                        | Use Case                                 |
|---------------------|--------------------------------------|------------------------------------------|
| Global              | `callbacks: ["llmguard_moderations"]`| Moderate all requests                    |
| Per-Key             | `llm_guard_mode: "key-specific"`     | Enable moderation for specific API keys  |
| Per-Request         | `llm_guard_mode: "request-specific"` | Enable moderation per request            |

Sources:  
[docs/tutorials/litellm.md:1-173]()

---

## Mapping Integration Patterns to Code Entities

The following table maps integration patterns to the main code entities and configuration files involved:

| Integration Pattern         | Main Code Entities / Files                                 |
|----------------------------|------------------------------------------------------------|
| Direct Python Library       | `llm_guard.scanners.Scanner`, `scan()`                     |
| API-Based                   | `llm_guard_api/`, FastAPI app, `/analyze/prompt`, etc.     |
| LiteLLM Proxy               | `llmguard_moderations` (LiteLLM), `llm-guard-api`          |
| Frameworks (Langchain, etc) | Custom chains/callbacks using `llm_guard`                  |
| Configuration               | `scanners.yml` (API), Python dicts (library)               |

Sources:  
[README.md:17-47](), [docs/tutorials/litellm.md:1-173]()

---

### Diagram: Code Entity Mapping for Integration

```mermaid
flowchart TD
    subgraph "Direct Python"
        A["llm_guard.scanners.Scanner"]
        B["scan()"]
    end
    subgraph "API Service"
        C["llm_guard_api/"]
        D["/analyze/prompt"]
        E["/scan/prompt"]
        F["/analyze/output"]
        G["/scan/output"]
        H["scanners.yml"]
    end
    subgraph "LiteLLM Proxy"
        I["llmguard_moderations"]
        J["config.yaml"]
    end
    subgraph "Frameworks"
        K["Langchain Custom Chain"]
        L["LlamaIndex Callback"]
    end

    A --> B
    C --> D
    C --> E
    C --> F
    C --> G
    D --> H
    E --> H
    F --> H
    G --> H
    I --> D
    I --> F
    J --> I
    K --> A
    L --> A
```

Sources:  
[README.md:17-47](), [docs/tutorials/litellm.md:1-173]()

---

## Further Reading

- [Python Library Usage](#5.1): How to use the `llm_guard` library directly in Python.
- [API Client Integration](#5.2): How to call the `llm-guard-api` service from any language.
- [LiteLLM Integration](#5.3): Step-by-step guide for LiteLLM proxy integration.
- [Framework Integrations](#5.4): Details on using LLM Guard with Langchain, LlamaIndex, and OpenAI SDK.

For scanner details, see [Scanner Catalog](#2.3). For deployment and configuration, see [API Service (llm-guard-api)](#4).

---

**Sources:**  
[README.md:17-47](), [docs/index.md:9-38](), [docs/tutorials/litellm.md:1-173]()

---

