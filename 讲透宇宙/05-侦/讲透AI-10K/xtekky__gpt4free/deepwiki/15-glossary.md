<!-- source: DeepWiki mcp.deepwiki.com · repo xtekky/gpt4free · page 15 Glossary · fetched 2026-11-19 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [README.md](README.md)
- [etc/unittest/mcp.py](etc/unittest/mcp.py)
- [g4f/Provider/Copilot.py](g4f/Provider/Copilot.py)
- [g4f/Provider/CopilotSession.py](g4f/Provider/CopilotSession.py)
- [g4f/Provider/DeepInfra.py](g4f/Provider/DeepInfra.py)
- [g4f/Provider/__init__.py](g4f/Provider/__init__.py)
- [g4f/Provider/needs_auth/CopilotAccount.py](g4f/Provider/needs_auth/CopilotAccount.py)
- [g4f/Provider/needs_auth/Gemini.py](g4f/Provider/needs_auth/Gemini.py)
- [g4f/Provider/needs_auth/OpenaiChat.py](g4f/Provider/needs_auth/OpenaiChat.py)
- [g4f/Provider/needs_auth/__init__.py](g4f/Provider/needs_auth/__init__.py)
- [g4f/Provider/openai/har_file.py](g4f/Provider/openai/har_file.py)
- [g4f/Provider/openai/proofofwork.py](g4f/Provider/openai/proofofwork.py)
- [g4f/__init__.py](g4f/__init__.py)
- [g4f/client/service.py](g4f/client/service.py)
- [g4f/gui/server/internet.py](g4f/gui/server/internet.py)
- [g4f/mcp/__init__.py](g4f/mcp/__init__.py)
- [g4f/mcp/pa_provider.py](g4f/mcp/pa_provider.py)
- [g4f/mcp/server.py](g4f/mcp/server.py)
- [g4f/mcp/tools.py](g4f/mcp/tools.py)
- [g4f/models.py](g4f/models.py)
- [g4f/providers/any_model_map.py](g4f/providers/any_model_map.py)
- [g4f/providers/any_provider.py](g4f/providers/any_provider.py)
- [g4f/requests/__init__.py](g4f/requests/__init__.py)
- [requirements-slim.txt](requirements-slim.txt)
- [requirements.txt](requirements.txt)
- [setup.py](setup.py)

</details>



This page provides definitions for codebase-specific terms, architectural patterns, and domain concepts used throughout the `g4f` project. It serves as a reference for onboarding engineers to quickly understand g4f terminology, classes, and architectural abstractions.

## Core Concepts

### Provider
A **Provider** is a class implementation that interfaces with a specific AI service (e.g., OpenAI, Google Gemini, or a community-hosted endpoint). Providers inherit from `BaseProvider` and implement methods to generate text or images.
*   **Base Class**: `BaseProvider` [g4f/Provider/__init__.py:5-5]()
*   **Async Implementation**: `AsyncGeneratorProvider` [g4f/Provider/__init__.py:7-7]()
*   **Resolution**: The project resolves provider strings to classes via `ProviderLoader.from_name` [g4f/Provider/__init__.py:119-144]().

### Model Registry
The **Model Registry** is a centralized system for discovering and managing AI models. It maps model names (e.g., `gpt-4o`) to their respective `Model` objects, which contain information about the preferred provider to use for that specific model.
*   **Implementation**: `ModelRegistry` class [g4f/models.py:10-69]()
*   **Registration**: Models are auto-registered via `ModelRegistry.register` during `__post_init__` upon instantiation [g4f/models.py:91-95]()

### IterListProvider
A core routing entity that attempts a sequence of providers until one succeeds. It is the primary mechanism for the `best_provider` logic in models.
*   **Implementation**: `IterListProvider` [g4f/Provider/__init__.py:6-6]()
*   **Usage**: Defined for default model routing [g4f/models.py:119-140]() and specific models like `gpt-4` [g4f/models.py:170-174]().

Sources: [g4f/Provider/__init__.py:5-7](), [g4f/Provider/__init__.py:119-144](), [g4f/models.py:10-69](), [g4f/models.py:91-95](), [g4f/models.py:119-140](), [g4f/models.py:170-174]()

---

## Technical Jargon & Abbreviations

| Term | Definition | Code Pointer |
| :--- | :--- | :--- |
| **HAR File** | HTTP Archive format used to capture browser sessions for authentication replay. | [g4f/Provider/openai/har_file.py:1-30]() |
| **Arkose** | A third-party CAPTCHA/bot protection service (FunCaptcha) encountered in OpenAI requests. | [g4f/Provider/needs_auth/OpenaiChat.py:61-64]() |
| **PoW** | Proof-of-Work. A computational challenge (sentinel token) required by backends like OpenAI to prevent abuse. | [g4f/Provider/openai/proofofwork.py:1-40]() |
| **Interference API** | The OpenAI-compatible FastAPI server provided by `g4f`. | [setup.py:74-74]() |
| **AnyProvider** | A dynamic routing provider that uses a comprehensive model map to select working providers. | [g4f/providers/any_provider.py:1-20]() |
| **nodriver / zendriver** | A high-performance, asynchronous browser automation library used to bypass bot detection. | [g4f/requests/__init__.py:129-150]() |
| **Bucket** | A storage concept for file uploads and context injection for AI models. | [g4f/Provider/Copilot.py:26-41]() |

Sources: [g4f/Provider/openai/har_file.py:1-30](), [g4f/Provider/needs_auth/OpenaiChat.py:61-64](), [g4f/Provider/openai/proofofwork.py:1-40](), [setup.py:74-74](), [g4f/providers/any_provider.py:1-20](), [g4f/requests/__init__.py:129-150](), [g4f/Provider/Copilot.py:26-41]()

---

## Data Flow & Architecture Diagrams

### Model to Provider Resolution Flow
This diagram bridges the natural language model request to the internal code entities responsible for provider selection.

Title: Model to Provider Resolution Flow
```mermaid
graph TD
    User["UserRequest(model='gpt-4')"] --> CC["ChatCompletion.create"]
    CC --> CP["ChatCompletion._prepare_request"]
    CP --> GMP["get_model_and_provider"]
    GMP --> MR["ModelRegistry.get"]
    MR --> MOBJ["ModelEntity(gpt_4)"]
    MOBJ --> ILP["IterListProvider"]
    ILP --> P1["Provider(OpenaiChat)"]

    subgraph "Code Entity Space"
    CC["g4f/__init__.py:ChatCompletion"]
    CP["g4f/__init__.py:ChatCompletion._prepare_request"]
    GMP["g4f/client/service.py:get_model_and_provider"]
    MR["g4f/models.py:ModelRegistry"]
    MOBJ["g4f/models.py:Model"]
    ILP["g4f/Provider/__init__.py:IterListProvider"]
    P1["g4f/Provider/needs_auth/OpenaiChat.py:OpenaiChat"]
    end
```
Sources: [g4f/__init__.py:29-92](), [g4f/client/service.py:1-30](), [g4f/models.py:10-101](), [g4f/Provider/__init__.py:6-6]()

### Provider Loading & Initialization Pipeline
This diagram illustrates how dynamic string identifiers are resolved into executable provider classes via `ProviderLoader`.

Title: Provider Loading Pipeline
```mermaid
graph TD
    Req["Provider Name String"] --> PL["ProviderLoader.from_name"]
    PL --> Check["Check Loaded Cache"]
    Check -->|Miss| Load["ProviderLoader._load"]
    Load --> Import["Dynamic Import Module"]
    Import --> Return["Provider Class"]

    subgraph "Code Entity Space"
    PL["g4f/Provider/__init__.py:ProviderLoader.from_name"]
    Load["g4f/Provider/__init__.py:ProviderLoader._load"]
    end
```
Sources: [g4f/Provider/__init__.py:118-144]()

---

## Provider Implementation Concepts

### Retry & Rotation Strategies
Specialized providers that manage failover and load balancing.
*   **`RotatedProvider`**: Rotates through providers, advancing to the next one upon failure to distribute load [g4f/Provider/__init__.py:6-6]().
*   **`IterListProvider`**: The standard failover list that tries providers in order (or shuffled) until one works [g4f/Provider/__init__.py:6-6]().

### OpenaiTemplate System
A reusable base class for providers that implement an OpenAI-compatible API.
*   **`OpenaiTemplate`**: Handles standard headers, model fetching from `/models`, and streaming via Server-Sent Events (SSE) [g4f/Provider/__init__.py:97-97]().

### Image & Media Handling
Providers often need to process or cache media before sending a chat request.
*   **Image Cache**: Global dictionaries (e.g., `ImagesCache`) prevent re-uploading the same file by hashing content [g4f/Provider/needs_auth/OpenaiChat.py:161-161]().

Sources: [g4f/Provider/__init__.py:6-6](), [g4f/Provider/__init__.py:97-97](), [g4f/Provider/needs_auth/OpenaiChat.py:161-161]()

---

## Setup & Dependencies

### Extra Requirements
The `setup.py` defines groups of dependencies for different execution profiles.
*   **`all`**: Full installation including browser automation, GUI (`flask`), and API (`fastapi`) [setup.py:20-46]().
*   **`slim`**: Lightweight version with essential file processing support (`pypdf2`, `python-docx`) [setup.py:47-68]().
*   **`api`**: Minimal dependencies required to run the Interference API [setup.py:74-74]().

Sources: [setup.py:20-74]()