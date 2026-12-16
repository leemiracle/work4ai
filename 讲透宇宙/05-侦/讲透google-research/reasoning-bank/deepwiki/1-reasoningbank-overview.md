<!-- source: DeepWiki mcp.deepwiki.com · repo google-research/reasoning-bank · page 1 ReasoningBank: Overview · fetched 2026-11-24 -->

# ReasoningBank: Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [LICENSE](LICENSE)
- [README.md](README.md)
- [WebArena/webarena_patch.py](WebArena/webarena_patch.py)
- [assets/method.png](assets/method.png)
- [assets/reasoningbank.png](assets/reasoningbank.png)

</details>



ReasoningBank is a framework designed to scale autonomous agent performance through **Reasoning Memory**. Unlike traditional agent systems that rely solely on state-action logs, ReasoningBank extracts and stores structured reasoning from both successful and failed trajectories. This allows agents to "self-evolve" by learning from past experiences and enables a new dimension of performance improvement: **memory-aware test-time scaling**.

The project provides integrated support for two challenging domains: **WebArena** (complex web-based tasks) and **SWE-Bench** (software engineering and code repair).

## Core Architecture & Concepts

ReasoningBank operates on a self-evolving feedback loop where agent experience is transformed into reusable knowledge.

### The Self-Evolving Loop
The system follows a four-stage lifecycle:
1.  **Trajectory Generation**: Agents attempt tasks across supported benchmarks.
2.  **Evaluation**: Trajectories are assessed (often via LLM-as-a-judge) to determine success or failure.
3.  **Memory Induction**: A "reasoner" LLM analyzes the trajectories to induce memory items (insights, pitfalls, or workflows).
4.  **Memory-Augmented Inference**: During future tasks, relevant memories are retrieved via embedding similarity to guide the agent.

### Memory-Aware Test-Time Scaling
ReasoningBank introduces a scaling dimension beyond standard compute scaling [README.md:16-19](). By generating multiple trajectories for a single task and performing "self-contrast" or "Action Workflow Modeling" (AWM), the system induces higher-quality memories that significantly boost success rates in subsequent attempts.

For a deep dive into these mechanics, see [Core Concepts: Reasoning Memory & Self-Evolving Loop](#1.2).

## System Design: From Language to Code

The following diagram maps the high-level ReasoningBank concepts to the specific code entities that implement them.

### Entity Mapping: Memory & Induction
| Concept | Code Entity | Role |
| :--- | :--- | :--- |
| **Memory Item** | `MemoryItem` | Dataclass representing a single unit of reasoning. |
| **Induction Engine** | `induce_memory.py` | Orchestrates the transformation of logs into memory [README.md:87-87](). |
| **Induction Prompts** | `SUCCESSFUL_SI`, `FAILED_SI` | Templates for reflecting on single outcomes. |
| **Scaling Prompts** | `PARALLEL_SI`, `AWM_INSTRUCTION` | Templates for multi-trajectory reasoning. |
| **Retrieval** | `select_memory` | Function to find relevant memories via embeddings. |

### Workflow Diagram: The Reasoning Loop
This diagram illustrates how the system transitions from task execution to memory persistence, identifying key files and processes.

```mermaid
graph TD
    subgraph "Execution Space"
        Task["Task Config"] --> Agent["Agent (GenericAgent / DefaultAgent)"]
        Agent --> Traj["Trajectory (.jsonl / .txt)"]
    end

    subgraph "Reasoning Space"
        Traj --> Eval["evaluate_trajectory.py"]
        Eval --> Signal["Success/Failure Signal"]
        Signal --> Inducer["induce_memory.py"]
        Inducer --> MemItem["MemoryItem Object"]
    end

    subgraph "Persistence Space"
        MemItem --> MemFile["Reasoning Memory (.jsonl)"]
        MemFile --> Embedder["Gemini/Qwen Embeddings"]
    end

    Embedder -.->|"Context Injection"| Agent
```
**Sources:** [README.md:9-19](), [README.md:59-63](), [README.md:86-87]()

## Supported Domains

ReasoningBank is implemented across two distinct environments, each with its own specialized agent architecture and execution logic.

### 1. WebArena (Web Browsing)
Focused on navigating and interacting with web environments (e.g., e-commerce, forums) via `browsergym` [README.md:48-50]().
*   **Key Files**: Located in the `WebArena/` directory [README.md:59-63]().
*   **Agents**: Includes implementations for web agents integrating with browsergym [README.md:59-59]().
*   **Evaluation**: Uses an LLM-as-a-judge for obtaining correctness signals from trajectories [README.md:60-60]().
*   **Patching**: Ships a patched `webarena` tree at `third_party/webarena/` for more robust environment interactions [README.md:72-73]().

### 2. SWE-Bench (Software Engineering)
Focused on resolving GitHub issues in real-world Python repositories.
*   **Key Files**: Located in the `SWE-Bench/` directory [README.md:89-90]().
*   **Framework**: Built upon `mini-swe-agent` [README.md:89-89]().
*   **Environment**: Utilizes Docker for isolated execution of software engineering tasks [README.md:52-55]().

## LLM Backends

The framework supports multiple model families through a unified configuration approach [README.md:28-29]().

| Provider | Supported Models | Configuration Requirement |
| :--- | :--- | :--- |
| **OpenAI** | `gpt-3.5-turbo`, `gpt-4`, `gpt-4o` | `OPENAI_API_KEY` [README.md:30-33]() |
| **Google** | `gemini-2.5-flash`, `gemini-2.5-pro` | `gcloud auth application-default login` [README.md:35-39]() |
| **Anthropic** | `claude-3-7-sonnet@20250219` | Vertex AI Configuration [README.md:35-45]() |

For setup instructions, including API keys and Docker requirements, see [Getting Started & Configuration](#1.1).

## Project Structure

```bash
.
├── WebArena/               # Web browsing domain implementation
│   ├── agents/             # Agent logic and memory management
│   ├── autoeval/           # LLM-as-a-judge evaluation scripts
│   ├── config_files/       # Data processing for WebArena tasks
│   ├── prompt/             # Instructions used across the implementation
│   └── run.py              # Main execution entry point
├── SWE-Bench/              # Software engineering domain implementation
│   └── run.sh              # Batch execution script
├── third_party/            # Vendored dependencies (webarena, mini-swe-agent)
├── requirements.txt        # Core dependencies
└── README.md               # High-level documentation
```
**Sources:** [README.md:57-80](), [README.md:89-91]()

---
**Sources:**
- [README.md:1-20]() (Overview and method)
- [README.md:28-45]() (LLM Configuration)
- [README.md:57-63]() (WebArena Directory Structure)
- [README.md:86-87]() (Scaling pipeline references)
- [README.md:89-91]() (SWE-Bench setup)

---

