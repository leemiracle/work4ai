<!-- source: DeepWiki mcp.deepwiki.com · repo mytechnotalent/Reverse-Engineering · page 9 Advanced Topics · fetched 2026-11-16 -->

# Advanced Topics

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE](LICENSE)
- [README.md](README.md)

</details>



## Purpose and Scope

This page provides a high-level overview of the advanced reverse engineering topics covered in the repository. These topics represent the intersection of traditional reverse engineering and modern Artificial Intelligence (AI). The curriculum transitions from low-level architecture analysis to the security of machine learning models and autonomous agents.

This is a **PARENT** page. For detailed technical breakdowns, please refer to the following child pages:
- **[Neural Network Hacking](#9.1)**: Analysis of model weights, architectures, and the `RE-GPT` project.
- **[Agentic AI Security](#9.2)**: Security research into the Model Context Protocol (MCP) and autonomous agent threat modeling.

## Learning Path Progression

The repository follows a structured progression that leads from basic assembly to advanced AI security.

```mermaid
graph TD
    subgraph "Foundational Architecture"
        A["x86 / x64"] --> B["ARM-32 / ARM-64"]
        B --> C["RISC-V / AVR"]
    end

    subgraph "Platform & Language"
        D["Windows API"] --> E["Embedded Rust / Go"]
        E --> F["WebAssembly (Wasm)"]
    end

    subgraph "Advanced AI Security"
        G["Neural Network Hacking (HNN)"]
        H["Agentic AI Security (MCP)"]
    end

    C --> G
    F --> G
    G --> H
```
Sources: [README.md:3-3]() [README.md:67-94]()

## Neural Network Hacking

Neural Network Hacking focuses on the reverse engineering of machine learning models to understand their internal logic, modify behavior, or extract sensitive data. This section bridges the gap between binary analysis and "Code Entity Space" in AI models.

### Key Projects
*   **Hacking Neural Networks (HNN):** Techniques for analyzing model architectures and weights.
*   **RE-GPT:** Specifically focuses on the reverse engineering of Large Language Models (LLMs) and their prompt/response lifecycle.

### AI Entity Mapping
The following diagram maps high-level AI concepts to the security research entities explored in the repository.

```mermaid
flowchart LR
    subgraph "Natural Language Space"
        "User Prompt"
        "Model Response"
        "System Instructions"
    end

    subgraph "Code Entity Space"
        "RE-GPT"["RE-GPT Analysis"]
        "HNN"["HNN Weight Extraction"]
        "Tokenizer"["Tokenizer Logic"]
    end

    "User Prompt" --> "Tokenizer"
    "System Instructions" --> "RE-GPT"
    "RE-GPT" --> "HNN"
    "HNN" --> "Model Response"
```
Sources: [README.md:13-17]()

For details, see [Neural Network Hacking](#9.1).

## Agentic AI Security

Agentic AI Security focuses on autonomous systems that use the **Model Context Protocol (MCP)** to interact with external tools and data. This section explores how these agents can be subverted or secured.

### Core Components
*   **MalwareBazaar_MCP:** An implementation that allows AI agents to interact with malware repositories for automated analysis.
*   **RAG_MCP:** Retrieval-Augmented Generation (RAG) security, focusing on how external data sources can be used to influence agent decisions.

### Agentic Security Architecture
This diagram illustrates the relationship between the AI agent and the security tools provided in the repository.

```mermaid
graph TD
    subgraph "Agentic Framework"
        "AI_Agent"["AI Agent"]
        "MCP_Server"["MCP Server"]
    end

    subgraph "Security Tools"
        "Turbo_Scanner"["turbo-scanner"]
        "Turbo_Attack"["turbo-attack"]
        "MalwareBazaar"["MalwareBazaar_MCP"]
    end

    "AI_Agent" -- "Protocol" --> "MCP_Server"
    "MCP_Server" -- "Execution" --> "Turbo_Scanner"
    "MCP_Server" -- "Execution" --> "Turbo_Attack"
    "MCP_Server" -- "Data Retrieval" --> "MalwareBazaar"
```
Sources: [README.md:29-30]() [README.md:35-37]()

For details, see [Agentic AI Security](#9.2).

## Relationship to CTF Challenges

Advanced topics are often tested via the **DC540 Hacking Challenges**. These challenges range from simple binary analysis to "Unknown" categories that may involve advanced AI or protocol-based exploitation.

| Challenge | Focus Area | Relevant Files/Links |
| :--- | :--- | :--- |
| 0x00002 | MicroPython / Embedded | [README.md:48-48]() |
| 0x00006 | Unknown / Advanced | [README.md:53-53]() |
| 0x00009 | Windows Internals | [README.md:56-56]() |

Sources: [README.md:47-56]()

---

