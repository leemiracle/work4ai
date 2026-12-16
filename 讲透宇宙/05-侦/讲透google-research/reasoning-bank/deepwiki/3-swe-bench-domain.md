<!-- source: DeepWiki mcp.deepwiki.com · repo google-research/reasoning-bank · page 3 SWE-Bench Domain · fetched 2026-11-24 -->

# SWE-Bench Domain

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [SWE-Bench/compute_stats.py](SWE-Bench/compute_stats.py)
- [SWE-Bench/run.sh](SWE-Bench/run.sh)

</details>



The SWE-Bench domain in ReasoningBank focuses on autonomous software engineering tasks, specifically code-repair and issue resolution within large-scale GitHub repositories. This integration utilizes the `mini-swe-agent` framework as its primary execution engine, enabling agents to interact with real-world codebases, execute bash commands, and verify fixes within isolated environments [README.md:89-91]().

ReasoningBank extends this framework by applying a self-evolving memory loop: successful and failed trajectories are analyzed to induce "Reasoning Memory," which is then retrieved and injected into the agent's context for future tasks to improve success rates and efficiency [README.md:9-14]().

### Architecture Overview

The system is built on a modular architecture where the agent logic, execution environment, and language model are decoupled via protocols.

Title: SWE-Bench Domain Architecture
```mermaid
graph TD
    subgraph "Natural Language Space"
        [Task_Description] --> [DefaultAgent]
        [Reasoning_Memory] -- "Injected via selected_memory" --> [DefaultAgent]
        [DefaultAgent] -- "Trajectory" --> [Memory_Induction]
    end

    subgraph "Code Entity Space"
        [DefaultAgent] -- "execute()" --> [DockerEnvironment]
        [DockerEnvironment] -- "docker exec" --> [Repo_Container]
        [Repo_Container] -- "Stdout/Stderr" --> [DockerEnvironment]
        [DockerEnvironment] -- "get_observation()" --> [DefaultAgent]
    end

    subgraph "Model Layer"
        [DefaultAgent] -- "query()" --> [LitellmModel]
        [LitellmModel] -- "API Call" --> [VertexAI_Claude/Gemini]
    end

    [Memory_Induction] -- "Store" --> [Memory_Management]
    [Memory_Management] -- "Retrieve" --> [Reasoning_Memory]
```
Sources: [README.md:9-19](), [SWE-Bench/run.sh:26-31]()

Title: ReasoningBank to mini-swe-agent Code Mapping
```mermaid
graph LR
    subgraph "ReasoningBank Concepts"
        [Reasoning_Memory]
        [Self_Evolving_Loop]
        [Test_Time_Scaling]
    end

    subgraph "mini-swe-agent Entities"
        [DefaultAgent]
        [DockerEnvironment]
        [LitellmModel]
        [mini_extra]
    end

    [Reasoning_Memory] -.-> [DefaultAgent]
    [Self_Evolving_Loop] -.-> [mini_extra]
    [DefaultAgent] --> [DockerEnvironment]
    [DefaultAgent] --> [LitellmModel]
```
Sources: [README.md:22-24](), [README.md:89-97]()

### Key Components

| Component | Responsibility |
| :--- | :--- |
| **Agent Loop** | Manages the CoT (Chain of Thought) process, parsing bash actions, and handling environment feedback. |
| **Environments** | Provides isolation for code execution using Docker or local shells. |
| **Model Abstraction** | Unified interface for Vertex AI (Gemini/Claude) and other providers via LiteLLM. |
| **Memory System** | Induces insights from trajectories and retrieves relevant memories via embeddings. |
| **CLI & Entrypoints** | Orchestrates batch runs across SWE-Bench subsets (e.g., `verified`, `lite`) via `mini-extra`. |

Sources: [README.md:89-97](), [SWE-Bench/run.sh:26-31]()

### Configuration and Vertex AI
The SWE-Bench integration is frequently used with Vertex AI models like `gemini-2.5-flash`. Users must configure environment variables for Google Cloud integration before launching batch runs [README.md:35-45]().

```bash
# Example Vertex AI Configuration
export GOOGLE_CLOUD_PROJECT="your-project-id"
export GOOGLE_CLOUD_LOCATION="us-central1"
export GOOGLE_GENAI_USE_VERTEXAI="true"

# Launching a SWE-Bench run using the mini-extra CLI
mini-extra swebench \
    --model gemini-2.5-flash \
    --subset verified \
    --split test \
    --workers 1 \
    --output ./results_memory_flash
```
Sources: [SWE-Bench/run.sh:18-31](), [README.md:35-45]()

### Performance and Statistics
The domain includes utilities to process results and calculate operational metrics, such as API call volume across experimental runs [SWE-Bench/compute_stats.py:36-40]().

### Child Pages

*   **[mini-swe-agent: Agent & Execution Loop](#3.1)**
    Details the `DefaultAgent` class, its state machine, and how it processes bash-style actions and handles errors like `FormatError` or `ExecutionTimeoutError`.
*   **[mini-swe-agent: Environments](#3.2)**
    Covers the `DockerEnvironment` and other execution backends that provide the agent with a filesystem and shell access.
*   **[mini-swe-agent: Models & LLM Abstraction](#3.3)**
    Explains the `LitellmModel` and `AnthropicModel` implementations, including cost tracking and retry logic via `tenacity`.
*   **[mini-swe-agent: Memory System (SWE-Bench)](#3.4)**
    Describes how ReasoningBank induces memory from code-repair trajectories and uses embedding-based retrieval to augment the agent's context.
*   **[mini-swe-agent: Run Entrypoints & CLI](#3.5)**
    Documentation for `mini-extra`, `swebench.py`, and other scripts used to manage experiments and batch processing.
*   **[mini-swe-agent: Configuration System](#3.6)**
    Overview of the YAML-based configuration layer that composes agents, models, and environments.

Sources: [README.md:89-97](), [SWE-Bench/compute_stats.py:16-40](), [SWE-Bench/run.sh:26-31]()

---

