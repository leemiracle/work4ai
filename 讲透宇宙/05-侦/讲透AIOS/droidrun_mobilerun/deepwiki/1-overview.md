<!-- source: DeepWiki mcp.deepwiki.com · repo droidrun/mobilerun · page 1 Overview · fetched 2026-11-16 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CONTRIBUTING.md](CONTRIBUTING.md)
- [README.md](README.md)
- [compat/pyproject.toml](compat/pyproject.toml)
- [docs/docs.json](docs/docs.json)
- [docs/overview.mdx](docs/overview.mdx)
- [pyproject.toml](pyproject.toml)
- [uv.lock](uv.lock)

</details>



Mobilerun is a technical framework designed to bridge the gap between Large Language Models (LLMs) and mobile operating systems. It enables developers to control Android and iOS devices using natural language by translating high-level intent into precise UI interactions [README.md:41-45]().

The project serves as both a command-line utility for quick automation and a Python SDK for building complex, agentic mobile workflows [pyproject.toml:84-85](), [README.md:47-48]().

### Core Goals
*   **Natural Language Control**: Execute tasks like "open settings and turn on dark mode" without writing platform-specific UI scripts [README.md:75-76]().
*   **Cross-Platform Abstraction**: Provide a unified interface for interacting with both Android (via ADB) and iOS devices [README.md:44](), [pyproject.toml:156-163]().
*   **Intelligent Planning**: Use LLM agents to handle multi-step reasoning, error recovery, and visual state analysis [README.md:46-49]().
*   **Extensibility**: Allow developers to add custom tools, app-specific context (App Cards), and structured output models [docs/overview.mdx:21-38]().

---

### System Architecture

The framework is built on a hierarchical agent system powered by `llama-index` workflows [pyproject.toml:8-16](). It decouples the reasoning logic from the physical device execution, allowing for flexible driver implementations.

#### Conceptual Bridge: Natural Language to Code Entities
This diagram illustrates how a user's natural language request flows through the core Python classes to interact with hardware.

**Request Flow: User Intent to Device Action**
```mermaid
graph TD
    User["User Intent (Natural Language)"] --> MA["MobileAgent (DroidAgent)"]
    MA --> State["MobileAgentState"]
    MA --> Workflow["llama-index Workflow"]
    
    subgraph "Reasoning Space"
        Workflow --> Manager["ManagerAgent"]
        Manager --> Executor["ExecutorAgent"]
        Workflow --> Fast["FastAgent"]
    end
    
    subgraph "Execution Space"
        Executor --> TR["ToolRegistry"]
        Fast --> TR
        TR --> Driver["DeviceDriver (Base)"]
    end
    
    subgraph "Hardware Space"
        Driver --> Android["AndroidDriver (ADB)"]
        Driver --> iOS["IOSDriver (HTTP)"]
    end
```
**Sources:** [pyproject.toml:8-16](), [pyproject.toml:142-145](), [pyproject.toml:151-163]()

---

### Supported Platforms & Providers

Mobilerun abstracts the underlying communication protocols (ADB for Android, REST for iOS) into a common set of tools [pyproject.toml:156-163]().

| Feature | Android | iOS |
| :--- | :--- | :--- |
| **Driver Class** | `AndroidDriver` | `IOSDriver` |
| **Connection** | ADB / Portal Client | HTTP REST |
| **State Provider** | Accessibility Tree / Screenshot | Screenshot Only (Current) |
| **Tool Set** | `AdbTools` | `IOSTools` |

**Sources:** [pyproject.toml:156-163](), [README.md:44]()

#### LLM Providers
The framework supports a wide array of LLM backends through the `llama-index` integration [pyproject.toml:20-24]():
*   **OpenAI**: GPT-4o and compatible models.
*   **Anthropic**: Claude 3.5 Sonnet (optimized for XML tool use).
*   **Google**: Gemini (supports native OAuth login).
*   **Local/Other**: Ollama, DeepSeek, and OpenRouter.

---

### Key Architectural Concepts

Mobilerun operates using a "Sense-Plan-Act" loop encapsulated in the `MobileAgent` class [pyproject.toml:142-145]().

**Entity Mapping: Architecture to Code**
```mermaid
graph LR
    subgraph "Logic & State"
        A["MobileAgent"] --- B["MobileAgentState"]
        B --- C["UIState"]
    end

    subgraph "Registry & Actions"
        D["ToolRegistry"] --- E["Tools (Base)"]
        E --- F["ActionContext"]
    end

    subgraph "External Integration"
        G["AppCardProvider"] --- H["CredentialManager"]
    end

    A --> D
    E --> B
```
**Sources:** [pyproject.toml:142-153](), [docs/docs.json:42-46](), [docs/docs.json:63-67]()

*   **MobileAgent**: The main entry point that manages the `llama-index` workflow lifecycle [pyproject.toml:142-145]().
*   **UIState**: A data model representing the current screen, including coordinates and accessibility nodes [docs/docs.json:64]().
*   **App Cards**: Metadata providers that give the agent specific context about a particular application's UI quirks or deep links [docs/overview.mdx:32-34]().
*   **Credential Manager**: Securely handles API keys and secrets required for device apps or LLM providers [docs/overview.mdx:29-31]().

---

### Further Reading

To continue setting up or understanding the project's evolution, refer to the following pages:

*   **[Getting Started](#1.1)**: Step-by-step guide for installation, the `mobilerun configure` wizard, and running your first task [README.md:52-78]().
*   **[Project History and Compatibility (droidrun → mobilerun)](#1.2)**: Details on the transition from `droidrun` to `mobilerun`, including the compatibility shim and migration paths [compat/pyproject.toml:1-6]().

---

