# Page: ReasoningBank: Overview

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

# Page: Getting Started & Configuration

# Getting Started & Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [pyproject.toml](pyproject.toml)
- [third_party/pyproject.toml](third_party/pyproject.toml)
- [uv.lock](uv.lock)

</details>



This page provides a technical guide for setting up the ReasoningBank environment, including dependency management, Large Language Model (LLM) provider configuration, and domain-specific prerequisites for WebArena and SWE-Bench.

## Prerequisites & Installation

ReasoningBank requires Python 3.13 or higher [pyproject.toml:6-6](). The project is divided into two primary domains, each with its own set of dependencies and execution environments.

### Core Dependencies
To install the base requirements for the repository, run:
```bash
pip install -r requirements.txt
```
The project utilizes `browsergym` (v0.14.1) for web-based tasks and standard LLM SDKs including `anthropic`, `google-cloud-aiplatform`, `google-genai`, and `openai` [pyproject.toml:9-23]().

Sources: [README.md:26-26](), [pyproject.toml:6-26]()

### Third-Party: mini-swe-agent
The SWE-Bench domain relies on a modified version of `mini-swe-agent`. This must be installed in editable mode from the `third_party` directory to ensure the `mini-extra` and `mini` CLI tools are available [third_party/pyproject.toml:74-78]().

```bash
cd ./third_party
pip install -e .
```
Sources: [README.md:90-90](), [third_party/pyproject.toml:6-17](), [third_party/pyproject.toml:74-78]()

## LLM Configuration

ReasoningBank supports multiple model families through environment variables. These configurations are consumed by internal client abstractions to facilitate reasoning memory induction and agent inference.

### OpenAI (GPT Models)
Set the standard API key for accessing `gpt-4o`, `gpt-4`, or `gpt-3.5-turbo`.
```bash
export OPENAI_API_KEY="your-openai-api-key"
```
Sources: [README.md:30-33]()

### Vertex AI (Gemini & Claude)
Gemini models (e.g., `gemini-2.5-flash`) and Claude models (e.g., `claude-3-7-sonnet@20250219`) are accessed via Google Cloud's Vertex AI [README.md:35-35]().

1. **Authentication**:
   Install the Google Cloud CLI and set up Application Default Credentials (ADC):
   ```bash
   gcloud auth application-default login
   ```
2. **Environment Variables**:
   These variables are required for the clients to route requests correctly [README.md:40-45]().
   ```bash
   export GOOGLE_CLOUD_PROJECT="your-project-id"
   export GOOGLE_CLOUD_LOCATION="your-region"
   export GOOGLE_GENAI_USE_VERTEXAI="True"
   ```
Sources: [README.md:35-45]()

## WebArena Setup

WebArena requires infrastructure involving `browsergym` and local Docker containers for the target websites.

### Docker and Environment Setup
The agent interacts with several localized services. Users must install `browsergym` and configure the Docker environment for WebArena following ServiceNow's official documentation and specific setup tutorials [README.md:50-55]().

### Data Preprocessing & Vendored Code
Before running experiments, task configuration files must be generated from raw test data.
1. Place `test.raw.json` in `config_files` [README.md:66-66]().
2. Execute the generator `generate_config_files.py` to process raw test data [README.md:68-68]().
3. **Important**: ReasoningBank uses a patched version of the WebArena harness located in `third_party/webarena/`. This must be added to your `PYTHONPATH` to shadow standard installations:
   ```bash
   export PYTHONPATH="$(pwd)/third_party:$PYTHONPATH"
   ```
Sources: [README.md:50-78]()

## SWE-Bench Setup

The SWE-Bench domain uses Docker to create isolated environments for software engineering tasks.

### Environment Configuration
The `mini-swe-agent` framework handles the lifecycle of these containers. The execution is typically orchestrated via the `mini-extra` entry point [third_party/pyproject.toml:77-77]().

**Data Flow: Configuration to Execution**
Title: "SWE-Bench Configuration to Docker Execution"
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Task Description (GitHub Issue)"] --> B["Agent Prompting (Jinja2 Templates)"]
    end

    subgraph "Code Entity Space"
        B --> C["minisweagent.run.mini_extra:main"]
        C --> D["minisweagent.run.swebench:app"]
        D --> E["minisweagent.environment.docker.DockerEnvironment"]
        E --> F["docker exec commands"]
    end
```
Sources: [README.md:90-97](), [third_party/pyproject.toml:74-78](), [third_party/pyproject.toml:34-46]()

## Execution Workflows

The following diagram illustrates how configuration variables and dependencies bridge the gap between high-level task descriptions and low-level code execution.

Title: "ReasoningBank System Initialization"
```mermaid
graph LR
    subgraph "Environment Configuration"
        ENV["Env Vars (OPENAI_API_KEY, GOOGLE_CLOUD_PROJECT)"]
        PATH["PYTHONPATH (third_party shadowing)"]
    end

    subgraph "Execution Layer"
        RUN_WA["WebArena run.sh"]
        RUN_SWE["SWE-Bench run.sh"]
    end

    subgraph "Logic Layer"
        WA_PIPE["WebArena/pipeline_memory.py"]
        SWE_EXTRA["mini-extra (minisweagent.run.mini_extra:main)"]
    end

    ENV --> RUN_WA
    ENV --> RUN_SWE
    PATH --> RUN_WA
    
    RUN_WA --> WA_PIPE
    RUN_SWE --> SWE_EXTRA
```
Sources: [README.md:72-84](), [README.md:90-94](), [third_party/pyproject.toml:77-77]()

### Running WebArena
Experiments are initiated via `run.sh` or directly through the pipeline scripts. For scaling experiments, refer to the scaling-specific pipelines [README.md:83-88]().
```bash
# Example execution logic
python pipeline_memory.py --website shopping --memory_mode reasoning
```
Sources: [README.md:83-88]()

### Running SWE-Bench
To execute the agent on SWE-Bench tasks, use the `run.sh` script in the `SWE-Bench` directory, which utilizes the `mini-extra` CLI [README.md:92-94]().
```bash
# Example command routed via mini-extra
mini-extra swebench --model gemini-2.5-flash --subset verified
```
Sources: [README.md:92-96](), [third_party/pyproject.toml:77-77]()

---

# Page: Core Concepts: Reasoning Memory & Self-Evolving Loop

# Core Concepts: Reasoning Memory & Self-Evolving Loop

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [WebArena/induce_memory.py](WebArena/induce_memory.py)
- [WebArena/prompts/memory_instruction.py](WebArena/prompts/memory_instruction.py)
- [main.py](main.py)
- [third_party/src/minisweagent/memory/induce_memory.py](third_party/src/minisweagent/memory/induce_memory.py)

</details>



This page provides a deep technical explanation of the **Reasoning Memory** architecture and the **Self-Evolving Loop** that powers ReasoningBank. Unlike traditional agent logs that merely record state-action pairs, ReasoningBank extracts high-level, generalizable insights from both successful and failed trajectories. This experience is then used to augment future inference and enable a new dimension of performance: **memory-aware test-time scaling**.

## 1. What is Reasoning Memory?

Reasoning Memory is a structured repository of "Memory Items" induced from raw agent trajectories. It serves as a persistent knowledge base that captures the "why" behind an agent's performance rather than just the "what."

### Memory Item Structure
A standard Memory Item consists of three primary components defined in the induction prompts [WebArena/prompts/memory_instruction.py:31-37]():
*   **Title**: A concise identifier for the insight.
*   **Description**: A one-sentence summary describing when or when NOT to use the memory item.
*   **Content**: 1-3 sentences describing actionable insights or strategies learned to successfully accomplish similar tasks in the future.

### Differentiation from State-Action Logs
| Feature | Simple Logs / Trajectories | Reasoning Memory |
| :--- | :--- | :--- |
| **Content** | Raw observations, HTML/AXTree, specific actions. | Abstracted reasoning, strategies, and "lessons learned." |
| **Generalization** | Highly specific to a single task/URL. | Explicitly stripped of specific IDs or strings to be transferable [WebArena/prompts/memory_instruction.py:26-26](). |
| **Feedback** | Passive history. | Active guidance for future planning. |
| **Induction** | Recorded during execution. | Synthesized post-hoc via LLM-as-a-judge reflection [WebArena/induce_memory.py:163-166](). |

**Sources:** [README.md:9-10](), [WebArena/prompts/memory_instruction.py:31-37](), [WebArena/induce_memory.py:159-167]()

---

## 2. The Self-Evolving Loop

The core engine of ReasoningBank is a four-stage cyclic process that allows the agent to improve autonomously over time.

### Data Flow Diagram: The Self-Evolving Loop
The following diagram illustrates how raw execution data transitions into structured memory and back into the inference engine.

```mermaid
graph TD
    subgraph "Inference & Execution"
        A["Agent (GenericAgent/DefaultAgent)"] -- "Executes Task" --> B["Trajectory (pkl.gz / experiment.log)"]
    end

    subgraph "Evaluation & Reflection"
        B --> C["Evaluator (evaluate_trajectory.py)"]
        C -- "Success/Failure Signal (reward)" --> D["Induction Engine (induce_memory.py)"]
        D -- "Uses SUCCESSFUL_SI / FAILED_SI" --> E["Memory Item (Markdown)"]
    end

    subgraph "Memory Management"
        E --> F["Vector Store (embeddings.jsonl)"]
        F -- "Gemini/Qwen Embeddings" --> G["Retrieval (select_memory)"]
    end

    G -- "selected_memory injection" --> A
```
**Sources:** [WebArena/induce_memory.py:124-136](), [WebArena/induce_memory.py:159-175](), [third_party/src/minisweagent/memory/induce_memory.py:26-32](), [WebArena/prompts/memory_instruction.py:15-61]()

### Stage 1: Trajectory Generation
The agent interacts with the environment (e.g., `browsergym` for WebArena or `DockerEnvironment` for SWE-Bench). Every step, including the `<action>...</action>` string format. |
| `SUCCESSFUL_SI` | [WebArena/prompts/memory_instruction.py:15-37]() | System prompt for distilling success into memory items. |
| `FAILED_SI` | [WebArena/prompts/memory_instruction.py:39-61]() | System prompt for distilling failure into preventative strategies. |
| `AWM_INSTRUCTION` | [WebArena/prompts/memory_instruction.py:144-147]() | Instruction for Action Workflow Modeling (extracting repetitive sub-routines). |
| `select_memory` | [third_party/src/minisweagent/memory/induce_memory.py:26-26]() | Utility to retrieve memories during the agent loop. |

**Sources:** [WebArena/induce_memory.py:47-76](), [WebArena/prompts/memory_instruction.py:15-147](), [third_party/src/minisweagent/memory/induce_memory.py:26-26]()

---

# Page: WebArena Domain

# WebArena Domain

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [README.md](README.md)
- [WebArena/config_files/generate_config_files.py](WebArena/config_files/generate_config_files.py)
- [WebArena/run.sh](WebArena/run.sh)
- [WebArena/webarena_patch.py](WebArena/webarena_patch.py)

</details>



The **WebArena Domain** in ReasoningBank provides a robust framework for evaluating and improving autonomous web-browsing agents. It integrates the [WebArena benchmark](https://webarena.dev/) with the ReasoningBank self-evolving memory loop, allowing agents to learn from past trajectories to solve complex, multi-step tasks across realistic web environments like GitLab, Map, and E-commerce sites.

### Environment & Topology

The WebArena implementation relies on `browsergym` to provide a standardized interface between the LLM-based agents and the web browser [README.md:48-50](). The environment is typically hosted locally via Docker containers to ensure reproducibility and safety.

The system topology consists of several local services mapped to specific environment variables, which are injected into the task configurations during runtime. Note that the repo ships a patched `webarena` harness at `third_party/webarena/` to improve evaluation stability [README.md:71-76]().

| Service | Local URL | Environment Variable |
| :--- | :--- | :--- |
| **Shopping** | `http://127.0.0.1:8082` | `WA_SHOPPING` |
| **Shopping Admin** | `http://127.0.0.1:8020/admin` | `WA_SHOPPING_ADMIN` |
| **Reddit** | `http://127.0.0.1:8030` | `WA_REDDIT` |
| **GitLab** | `http://127.0.0.1:8040` | `WA_GITLAB` |
| **Wikipedia** | `http://127.0.0.1:8060/...` | `WA_WIKIPEDIA` |
| **Map** | `http://127.0.0.1:8086` | `WA_MAP` |

**Sources:**
* [WebArena/run.sh:22-28]() (Environment variable exports)
* [WebArena/config_files/generate_config_files.py:25-30]() (Placeholder replacement logic)
* [README.md:71-76]() (Vendored webarena tree details)

### The ReasoningBank Memory Loop

The core value proposition of the WebArena domain is the application of the **Reasoning Memory** loop. Instead of treating every task as a "cold start," the system orchestrates a pipeline that generates trajectories, evaluates them, and induces high-level reasoning insights (memories) that are retrieved for future attempts [README.md:9-14]().

#### High-Level Orchestration
The primary entry point for this loop is `pipeline_memory.py`, which sequences the following operations [WebArena/run.sh:31-31]():
1.  **Run:** Execute the agent on a set of tasks using `run.py`.
2.  **Evaluate:** Determine success/failure using `evaluate_trajectory.py`.
3.  **Induce:** Extract reasoning "lessons" from successful or failed attempts using `induce_memory.py`.
4.  **Retrieve:** Use `select_memory` during subsequent runs to augment the agent's prompt with relevant past experiences.

#### Entity Relationship Diagram
This diagram illustrates how code entities interact to move from a raw web task to a memory-augmented agent execution.

```mermaid
graph TD
    subgraph "Natural Language Space"
        TaskIntent["Task Intent (e.g., 'Find a product')"]
        MemoryItem["Reasoning Memory (.jsonl / .txt)"]
    end

    subgraph "Code Entity Space"
        RunScript["WebArena/run.py"]
        MemSelect["memory_management.py: select_memory()"]
        GenericAgent["agents/legacy/agent.py: GenericAgent"]
        BrowserGym["browsergym.experiments: ExpArgs"]
    end

    TaskIntent -->|Loaded from config| RunScript
    RunScript -->|Queries| MemSelect
    MemoryItem -->|Retrieved by| MemSelect
    MemSelect -->|Injected into| GenericAgent
    GenericAgent -->|Executes via| BrowserGym
    BrowserGym -->|Interacts with| LocalServices["Local Web Services (WA_SHOPPING, etc)"]
```

**Sources:**
* [WebArena/run.sh:31-31]() (Pipeline execution orchestration)
* [README.md:59-63]() (Directory structure and component roles)

### Core Components

The WebArena domain is divided into several specialized subsystems. For detailed technical documentation, refer to the following child pages:

#### [WebArena Agents](#2.1)
Covers the implementation of `GenericAgent` and `DemoAgent`. These agents process complex observations—including Accessibility Trees (AXTree), DOM, and screenshots—and map them to actions like `bid` (element ID-based clicking) or `coord` (coordinate-based clicking).
*   **Key Files:** `WebArena/agents/`

#### [Memory Pipeline (WebArena)](#2.2)
Documents the lifecycle of memory: how trajectories are parsed, how embeddings are used for RAG (Retrieval-Augmented Generation), and the specific format of the `.jsonl` memory files stored in `memories_reasoningbank/`.
*   **Key Files:** `WebArena/pipeline_memory.py`, `WebArena/memory_management.py`, `.gitignore:7-7`

#### [Trajectory Evaluation (WebArena)](#2.3)
Details the LLM-as-a-judge system that determines if an agent successfully completed a task. It uses vision-capable models to inspect final screenshots and text logs against the original intent.
*   **Key Files:** `WebArena/autoeval/`, `WebArena/evaluate_trajectory.py`

#### [WebArena Utilities & Configuration](#2.4)
Explains the infrastructure required to run experiments, including the `clients.py` LLM abstraction, task configuration generation from `test.raw.json`, and the `run.py` CLI arguments.
*   **Key Files:** `WebArena/run.py`, `WebArena/config_files/generate_config_files.py`, `WebArena/webarena_patch.py`

### Execution Workflow

The standard execution flow for a WebArena experiment is managed via `run.py`. For scaling experiments involving multiple trials and self-contrast reasoning, `pipeline_scaling.py` and `induce_scaling.py` are used [README.md:86-87]().

```mermaid
sequenceDiagram
    participant CLI as WebArena/run.py
    participant MS as memory_management:select_memory
    participant BG as browsergym:ExpArgs
    participant AG as GenericAgent

    CLI->>MS: Get relevant memories for task_name
    MS-->>CLI: Return mem_items (Title/Content)
    CLI->>CLI: Write memories to temporary memory_path
    CLI->>BG: Initialize environment (headless, slow_mo)
    CLI->>AG: Initialize agent with memory_path
    AG->>AG: Construct prompt with past reasoning
```

**Sources:**
* [WebArena/run.sh:18-31]() (Environment setup and execution command)
* [README.md:81-87]() (Instructions for running standard vs scaling pipelines)
* [WebArena/config_files/generate_config_files.py:22-38]() (Config generation workflow)

---

# Page: WebArena Agents

# WebArena Agents

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [WebArena/agents/__init__.py](WebArena/agents/__init__.py)
- [WebArena/agents/basic/__init__.py](WebArena/agents/basic/__init__.py)
- [WebArena/agents/basic/agent.py](WebArena/agents/basic/agent.py)
- [WebArena/agents/legacy/__init__.py](WebArena/agents/legacy/__init__.py)
- [WebArena/agents/legacy/agent.py](WebArena/agents/legacy/agent.py)
- [WebArena/run.py](WebArena/run.py)

</details>



This page documents the agent architectures used within the WebArena domain of ReasoningBank. The system supports two primary agent implementations: a simplified `DemoAgent` for baseline demonstrations and a highly configurable `GenericAgent` (legacy) that supports advanced features like multi-modal observations, dynamic prompting, and retry logic.

Both agents are built upon the `browsergym` framework and interact with the environment by processing observations (accessibility trees, DOM, screenshots) and emitting high-level actions.

## Agent Architectures

The codebase provides two distinct agent classes, each serving different complexity requirements.

### DemoAgent (Basic)
The `DemoAgent` is a streamlined implementation designed to demonstrate core functionality using the OpenAI API [WebArena/agents/basic/agent.py:24-25](). It utilizes a simplified observation preprocessor that converts the browser's accessibility tree into a flat string.

*   **Action Space:** Configured via `HighLevelActionSet`, typically restricted to `chat` and `bid` (element ID) actions [WebArena/agents/basic/agent.py:27-33]().
*   **Observation:** Focuses on the `goal` and a text-based representation of the accessibility tree (`axtree_txt`) [WebArena/agents/basic/agent.py:37-41]().
*   **Prompting:** Uses a static system message and a user prompt containing the action space description and a one-shot Chain-of-Thought example [WebArena/agents/basic/agent.py:52-73]().

### GenericAgent (Legacy)
The `GenericAgent` is a more sophisticated agent used for research experiments. It supports complex state tracking, vision-language models, and a robust retry mechanism for parsing LLM outputs [WebArena/agents/legacy/agent.py:46-180]().

*   **State Tracking:** Maintains history for observations (`obs_history`), actions (`actions`), memories (`memories`), and thoughts (`thoughts`) [WebArena/agents/legacy/agent.py:98-101]().
*   **Vision Support:** Can incorporate screenshots if the underlying `ChatModelArgs` indicates vision capabilities [WebArena/agents/legacy/agent.py:87-95]().
*   **Retry Logic:** Implements a `retry` loop that catches `ParseError` exceptions, allowing the model to correct its formatting over multiple attempts (default `max_retry=6`) [WebArena/agents/legacy/agent.py:38, 150-170]().

| Feature | DemoAgent | GenericAgent |
| :--- | :--- | :--- |
| **Class Name** | `DemoAgent` [WebArena/agents/basic/agent.py:24]() | `GenericAgent` [WebArena/agents/legacy/agent.py:46]() |
| **Primary Input** | AXTree (Text) | AXTree, DOM, Screenshots, History |
| **Action Space** | `bid`, `chat` | `bid`, `coord`, `nav`, `chat` |
| **Token Management** | None | `fit_tokens` (Dynamic) |
| **Memory Injection** | No | Yes (via `memory_path`) |

**Sources:** [WebArena/agents/basic/agent.py:24-102](), [WebArena/agents/legacy/agent.py:34-180]()

## Observation Preprocessing

Before being sent to the LLM, raw browser observations are transformed into structured text or visual formats. This logic is encapsulated in the `obs_preprocessor` method of each agent.

### Textual Representations
*   **AXTree:** The Accessibility Tree is flattened to a string using `flatten_axtree_to_str`. The `GenericAgent` can toggle the inclusion of visibility tags and coordinates (center or bounding box) based on `Flags` [WebArena/agents/legacy/agent.py:62-68]().
*   **DOM:** The raw HTML DOM is flattened via `flatten_dom_to_str` and optionally pruned using `prune_html` to remove redundant nodes and reduce token count [WebArena/agents/legacy/agent.py:55-69]().

### Visual Representations
If `use_screenshot` is enabled in `Flags`, the agent incorporates the browser viewport's image into the prompt. The system verifies model compatibility before enabling this feature [WebArena/agents/legacy/agent.py:87-95]().

**Sources:** [WebArena/agents/legacy/agent.py:48-71](), [WebArena/agents/basic/agent.py:37-41]()

## Configuration & Dataclasses

Agents are initialized using specialized dataclasses that inherit from `AbstractAgentArgs`. This separation ensures that agent configurations can be serialized and logged without capturing the internal state of the active agent instance.

### Agent Configuration Flow

```mermaid
graph TD
    subgraph "Configuration Layer"
        GAArgs["GenericAgentArgs"] -- "contains" --> Flags["dynamic_prompting.Flags"]
        GAArgs -- "contains" --> CMArgs["ChatModelArgs"]
    end

    subgraph "Instantiation"
        GAArgs -- "make_agent()" --> GA["GenericAgent"]
    end

    subgraph "Execution Loop"
        GA -- "get_action(obs)" --> MP["MainPrompt"]
        MP -- "fit_tokens()" --> Prompt["Final Prompt String"]
        Prompt -- "chat_llm.invoke()" --> Action["Parsed Action"]
    end

    style GAArgs stroke-width:2px
    style GA stroke-width:2px
```

*   **`GenericAgentArgs`**: Stores `ChatModelArgs`, `Flags`, and `max_retry` settings [WebArena/agents/legacy/agent.py:35-39]().
*   **`Flags`**: A central configuration object for the dynamic prompting system, controlling observation detail, action space subsets, and token budgets [WebArena/agents/legacy/dynamic_prompting.py:1]().

**Sources:** [WebArena/agents/legacy/agent.py:35-45](), [WebArena/agents/legacy/__init__.py:15-17](), [WebArena/run.py:208-218]()

## Prompt Construction

The `GenericAgent` uses a dynamic prompting engine to manage the context window.

1.  **MainPrompt Composition:** The agent assembles the `MainPrompt` using the current observation and the trajectory history [WebArena/agents/legacy/agent.py:107-113]().
2.  **Token Fitting:** To prevent context overflow, `dynamic_prompting.fit_tokens` is called. It calculates the minimum allowed tokens based on model limits and `Flags.max_prompt_tokens`, then truncates history as needed [WebArena/agents/legacy/agent.py:124-128]().
3.  **Memory Injection:** If a `memory_path` is provided in the `Flags`, the agent reads accumulated "memory items" and appends them to the system message, instructing the model to explicitly discuss these items before acting [WebArena/agents/legacy/agent.py:132-137]().

For details on the token management and the shrinking logic, see [Dynamic Prompting System](#2.1.1).

**Sources:** [WebArena/agents/legacy/agent.py:103-149]()

## Action Spaces

The agents interact with the environment using a structured action space defined by `browsergym`.

### Action Mapping

```mermaid
graph LR
    subgraph "LLM Output Space"
        COT["Chain of Thought / Thoughts"]
        ACT_STR["Action String (e.g., click('12'))"]
    end

    subgraph "Code Entity Space"
        AS["HighLevelActionSet / AbstractActionSet"]
        Parser["_parse_answer()"]
    end

    ACT_STR -- "Parsed by" --> Parser
    Parser -- "Validated against" --> AS
    AS -- "Executes via" --> BGYM["BrowserGym Environment"]
```

*   **bid:** Interaction based on Backend IDs (e.g., `click("12")`) [WebArena/agents/basic/agent.py:28]().
*   **coord:** Interaction based on X, Y coordinates [WebArena/agents/basic/agent.py:29]().
*   **nav:** Navigation actions like `go_back()`, `go_forward()`, or `goto(url)` [WebArena/run.py:120]().
*   **chat:** Used for providing the final answer to the user goal [WebArena/agents/basic/agent.py:28]().

**Sources:** [WebArena/agents/basic/agent.py:27-33](), [WebArena/agents/legacy/agent.py:84](), [WebArena/run.py:117-122]()

---

# Page: Dynamic Prompting System

# Dynamic Prompting System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [WebArena/agents/legacy/dynamic_prompting.py](WebArena/agents/legacy/dynamic_prompting.py)
- [WebArena/agents/legacy/utils/__init__.py](WebArena/agents/legacy/utils/__init__.py)
- [WebArena/agents/legacy/utils/chat_api.py](WebArena/agents/legacy/utils/chat_api.py)
- [WebArena/agents/legacy/utils/llm_utils.py](WebArena/agents/legacy/utils/llm_utils.py)
- [WebArena/agents/legacy/utils/prompt_templates.py](WebArena/agents/legacy/utils/prompt_templates.py)

</details>



The Dynamic Prompting System is the core engine used by the legacy WebArena agents to construct, manage, and optimize LLM prompts in real-time. It provides a structured way to handle large observations (like HTML or Accessibility Trees) by implementing a "shrinkable" pattern that ensures prompts stay within the model's token limits while preserving critical task information.

## Core Architecture: Shrinkable & Trunkater

The system is built on a hierarchy of classes that allow prompt components to be dynamically resized.

### PromptElement
The base class `PromptElement` [WebArena/agents/legacy/dynamic_prompting.py:90-96]() defines the visibility and example-providing capabilities of a prompt segment. It allows elements to be toggled based on the `Flags` configuration through the `is_visible` property [WebArena/agents/legacy/dynamic_prompting.py:140-145](). It provides standard interfaces for returning the `prompt`, `abstract_ex`, and `concrete_ex` strings, which are automatically hidden (returned as empty strings) if the element is not active [WebArena/agents/legacy/dynamic_prompting.py:115-138]().

### Shrinkable Interface
The `Shrinkable` abstract class [WebArena/agents/legacy/dynamic_prompting.py:161-172]() defines a `shrink()` method. Any prompt component that might exceed token budgets (e.g., a long history or a massive DOM tree) implements this interface to progressively reduce its size.

### Trunkater Pattern
`Trunkater` [WebArena/agents/legacy/dynamic_prompting.py:174-192]() is a concrete implementation of `Shrinkable`. It uses a `shrink_speed` strategy to delete lines from the `_prompt` once a certain number of shrink iterations (`start_trunkate_iteration`) have been reached. This is typically used for text-heavy observations like logs or historical actions.

### Token Management Flow
The `fit_tokens` utility [WebArena/agents/legacy/dynamic_prompting.py:194-210]() orchestrates the shrinking process. It calculates the current token count using `tiktoken` (via `count_tokens` in `llm_utils.py` [WebArena/agents/legacy/utils/llm_utils.py:179-185]()) and repeatedly calls `shrink()` on the `Shrinkable` element until the prompt fits the `max_prompt_tokens` budget or reaches `max_iterations`.

**Prompt Optimization Logic**
```mermaid
graph TD
    A["MainPrompt Object"] --> B["fit_tokens()"]
    B --> C{"Tokens > Max?"}
    C -- "Yes" --> D["Shrinkable.shrink()"]
    D --> E["Recalculate Tokens"]
    E --> C
    C -- "No" --> F["Final Prompt String"]
    
    subgraph "Code Entities"
    D -.-> D1["Trunkater.shrink()"]
    D -.-> D2["Observation.shrink()"]
    B -.-> B1["llm_utils.count_tokens()"]
    end
```
Sources: [WebArena/agents/legacy/dynamic_prompting.py:161-192](), [WebArena/agents/legacy/dynamic_prompting.py:194-210](), [WebArena/agents/legacy/utils/llm_utils.py:179-185]()

## Flags Configuration

The `Flags` dataclass [WebArena/agents/legacy/dynamic_prompting.py:42-71]() acts as the central configuration hub for the prompting engine. It determines which modalities and features are active during prompt construction.

| Flag | Description |
| :--- | :--- |
| `use_html` | Whether to include the raw or pruned HTML in the prompt [WebArena/agents/legacy/dynamic_prompting.py:44](). |
| `use_ax_tree` | Enables the inclusion of the Accessibility Tree [WebArena/agents/legacy/dynamic_prompting.py:45](). |
| `use_history` | Includes previous turns in the conversation [WebArena/agents/legacy/dynamic_prompting.py:50](). |
| `use_diff` | Enables differential observation (showing what changed since the last step) [WebArena/agents/legacy/dynamic_prompting.py:53](). |
| `use_screenshot` | Controls multi-modal injection of images [WebArena/agents/legacy/dynamic_prompting.py:63](). |
| `action_space` | Defines the allowed syntax (e.g., `bid`, `coord`, `nav`) [WebArena/agents/legacy/dynamic_prompting.py:58-60](). |
| `max_prompt_tokens` | The hard limit for the `fit_tokens` utility [WebArena/agents/legacy/dynamic_prompting.py:65](). |

Sources: [WebArena/agents/legacy/dynamic_prompting.py:42-71]()

## MainPrompt Composition

The `MainPrompt` class (and its variants) aggregates multiple `PromptElement` objects into a single cohesive message. It typically includes:

1.  **System Instructions**: High-level goals and constraints.
2.  **Examples**: Abstract or concrete examples defined in `PromptElement._abstract_ex` or `_concrete_ex` [WebArena/agents/legacy/dynamic_prompting.py:120-137]().
3.  **Observations**: The current state of the web page (HTML, AXTree).
4.  **Differential Logs**: Generated via `difflib` to show changes [WebArena/agents/legacy/dynamic_prompting.py:20-21]().

### Differential Observations (Diff/ndiff)
When `use_diff` is enabled [WebArena/agents/legacy/dynamic_prompting.py:53](), the system uses `difflib` to compare the previous state with the current state. This allows the LLM to focus on the effects of its last action rather than re-processing the entire page state.

Sources: [WebArena/agents/legacy/dynamic_prompting.py:20-21](), [WebArena/agents/legacy/dynamic_prompting.py:53]()

## Multi-modal Screenshot Injection

For models with vision capabilities (detected via `ChatModelArgs.has_vision()` [WebArena/agents/legacy/utils/chat_api.py:137-143]()), the system injects screenshots directly into the message stream.

1.  **Image Processing**: Screenshots are converted to JPEG and then to Base64 strings using `image_to_jpg_base64_url` [WebArena/agents/legacy/utils/llm_utils.py:37-38]().
2.  **Message Formatting**: The `ChatOpenAI`, `ChatGemini`, or `ChatClaude` clients in `chat_api.py` wrap these strings into the appropriate structure for the specific API [WebArena/agents/legacy/utils/chat_api.py:92-112]().

**Data Flow: Observation to LLM Message**
```mermaid
graph LR
    subgraph "Natural Language Space"
    Task["'Find the price'"]
    Obs["Current Page State"]
    end

    subgraph "Code Entity Space"
    Browser["BrowserGym Observation"] --> HTML["html_type: pruned_html"]
    Browser --> SS["Screenshot (bytes)"]
    HTML --> PE["PromptElement (AXTree/HTML)"]
    SS --> LLU["llm_utils.image_to_jpg_base64_url"]
    PE --> MP["MainPrompt"]
    MP --> FIT["fit_tokens()"]
    FIT --> CMA["ChatModelArgs.make_chat_model()"]
    LLU --> CMA
    CMA --> MSG["HumanMessage / SystemMessage"]
    end
```
Sources: [WebArena/agents/legacy/utils/llm_utils.py:34-38](), [WebArena/agents/legacy/utils/chat_api.py:92-124](), [WebArena/agents/legacy/dynamic_prompting.py:44-63]()

## Retry and Parsing Logic

The system includes robust retry mechanisms to handle malformed LLM outputs or API rate limits.

*   **`retry` function**: Queries the model using `chat.invoke(messages)` [WebArena/agents/legacy/utils/llm_utils.py:90]() and uses a provided `parser` function [WebArena/agents/legacy/utils/llm_utils.py:105](). If parsing fails, it appends a `retry_message` to the conversation and tries again up to `n_retry` times [WebArena/agents/legacy/utils/llm_utils.py:113-115]().
*   **`retry_parallel`**: Similar to `retry`, but handles models that generate multiple completions in parallel via `chat.generate([messages])` [WebArena/agents/legacy/utils/llm_utils.py:148](), selecting the best valid answer based on a score [WebArena/agents/legacy/utils/llm_utils.py:162-169]().
*   **Rate Limit Handling**: `_extract_wait_time` [WebArena/agents/legacy/utils/llm_utils.py:40-45]() parses OpenAI `RateLimitError` messages to determine how long to sleep before retrying [WebArena/agents/legacy/utils/llm_utils.py:91-95]().

Sources: [WebArena/agents/legacy/utils/llm_utils.py:48-115](), [WebArena/agents/legacy/utils/llm_utils.py:118-176]()

---

# Page: Memory Pipeline (WebArena)

# Memory Pipeline (WebArena)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [WebArena/induce_memory.py](WebArena/induce_memory.py)
- [WebArena/memory_management.py](WebArena/memory_management.py)
- [WebArena/pipeline_memory.py](WebArena/pipeline_memory.py)
- [WebArena/prompts/memory_instruction.py](WebArena/prompts/memory_instruction.py)
- [third_party/src/minisweagent/memory/induce_memory.py](third_party/src/minisweagent/memory/induce_memory.py)

</details>



The WebArena Memory Pipeline manages the end-to-end lifecycle of Reasoning Memory within the web-browsing domain. It orchestrates a continuous loop of agent inference, automated evaluation of trajectories, and the induction of generalizable insights into a persistent memory bank. This system enables agents to learn from both successful and failed attempts to improve performance on future tasks.

## Pipeline Orchestration

The central entry point for the memory lifecycle is `pipeline_memory.py`. This script automates the transition between task execution and memory generation across different WebArena categories (e.g., shopping, gitlab, reddit).

The orchestration follows a three-step sequence for each task ID:
1.  **Inference**: Executes `run.py` to generate a task trajectory using the current memory bank [WebArena/pipeline_memory.py:53-62]().
2.  **Evaluation**: Calls `autoeval.evaluate_trajectory` to determine if the task was successful based on the trajectory logs [WebArena/pipeline_memory.py:65-71]().
3.  **Induction**: Runs `induce_memory.py` to extract new insights from the trajectory, using the evaluation result as a correctness signal [WebArena/pipeline_memory.py:77-86]().

### Memory Lifecycle Flow
The following diagram illustrates how the orchestration script moves data through the system components.

**WebArena Memory Lifecycle**
```mermaid
graph TD
    subgraph "Orchestration (pipeline_memory.py)"
        START["Start Task Loop"] --> RUN["run.py (Inference)"]
        RUN --> EVAL["evaluate_trajectory.py (Auto-Eval)"]
        EVAL --> INDUCE["induce_memory.py (Induction)"]
        INDUCE --> NEXT["Next Task"]
        NEXT --> START
    end

    subgraph "Data Entities"
        CONFIG[("Task Configs (.json)")]
        TRAJ[("experiment.log / .pkl.gz")]
        EVAL_RES[("autoeval.json")]
        MEM_BANK[("memories.jsonl / .txt")]
    end

    CONFIG -.-> RUN
    RUN -.-> TRAJ
    TRAJ -.-> EVAL
    EVAL -.-> EVAL_RES
    EVAL_RES -.-> INDUCE
    TRAJ -.-> INDUCE
    INDUCE -.-> MEM_BANK
    MEM_BANK -.-> RUN
```
**Sources:** [WebArena/pipeline_memory.py:47-88](), [WebArena/induce_memory.py:126-136]()

---

## Memory Induction

Memory induction is the process of transforming raw action trajectories into structured "Memory Items." This logic is contained within `induce_memory.py`.

### Trajectory Parsing
The system extracts `<think>` and `<action>` blocks. In the primary `induce_memory.py`, this is done by loading `step_N.pkl.gz` files and extracting agent info [WebArena/induce_memory.py:47-68](). In the third-party variant, it parses the `experiment.log` file [third_party/src/minisweagent/memory/induce_memory.py:69-103](). It can filter out invalid steps to ensure the induction prompt receives a clean sequence [third_party/src/minisweagent/memory/induce_memory.py:48-67]().

### Induction Strategies
Depending on the `memory_mode`, different prompt templates from `prompts/memory_instruction.py` are used:
*   **ReasoningBank Mode**: Uses `SUCCESSFUL_SI` or `FAILED_SI` to generate 1-3 generalizable insights. It often appends `autoeval_thoughts` to the trajectory so the induction LLM understands the failure context [WebArena/induce_memory.py:159-166]().
*   **AWM (Action Workflow Modeling)**: Uses `AWM_INSTRUCTION` and `AWM_EXAMPLE` to extract repetitive sub-routines as reusable workflows [WebArena/induce_memory.py:168-170]().
*   **Synapse**: Stores the raw successful trajectory as the memory item [WebArena/induce_memory.py:172-174]().

**Sources:** [WebArena/induce_memory.py:141-174](), [WebArena/prompts/memory_instruction.py:15-61](), [third_party/src/minisweagent/memory/induce_memory.py:69-103]()

---

## Retrieval and Management

Memory retrieval is handled by `memory_management.py`, which implements embedding-based search to find relevant past experiences for a new task.

### Embedding Generation
The system supports two primary embedding backends:
*   **Gemini**: Uses `gemini-embedding-001` via `genai.Client` or `vertexai` for 3072-dimensional vectors [WebArena/memory_management.py:41-54](), [WebArena/memory_management.py:78-90]().
*   **Qwen**: Uses `Qwen/Qwen3-Embedding-8B` for local embedding generation [WebArena/memory_management.py:59-75]().

### Retrieval Logic
The `select_memory` function retrieves the top-N most relevant memory items by comparing the current task query against a cached bank of embeddings [WebArena/memory_management.py:138-170]().
1.  **Screening**: The `screening` function embeds the current query and compares it against `cache_emb` (loaded from JSONL) using cosine similarity [WebArena/memory_management.py:172-194]().
2.  **Caching**: New query embeddings are recorded in the cache to avoid re-computation [WebArena/memory_management.py:189-194]().

**Sources:** [WebArena/memory_management.py:41-90](), [WebArena/memory_management.py:138-194]()

---

## Data Formats

The pipeline interacts with two primary memory formats:

| Format | File Extension | Purpose |
| :--- | :--- | :--- |
| **JSONL** | `.jsonl` | Stores raw memory objects, including `id`, `text` (query/content), and `embedding` vectors [WebArena/memory_management.py:93-120](). |
| **Text** | `.txt` | Human-readable summaries of induced insights (Title, Description, Content) used for injection into agent prompts [WebArena/prompts/memory_instruction.py:31-36](). |

### System Mapping: Code to Logic
The following diagram bridges the conceptual "Natural Language Space" of user queries and reasoning to the "Code Entity Space" of the retrieval system.

**Retrieval System Mapping**
```mermaid
graph LR
    subgraph "Natural Language Space"
        QUERY["User Intent (Query)"]
        INSIGHT["Reasoning Insight"]
    end

    subgraph "Code Entity Space"
        EMBED_FUNC["get_embeddings() / embed_query_with_gemini()"]
        CACHE_FILE["embeddings.jsonl"]
        SELECT_FUNC["select_memory()"]
        SCREEN_FUNC["screening()"]
    end

    QUERY --> EMBED_FUNC
    EMBED_FUNC --> SCREEN_FUNC
    SCREEN_FUNC --> CACHE_FILE
    CACHE_FILE --> SELECT_FUNC
    INSIGHT --> SELECT_FUNC
```
**Sources:** [WebArena/memory_management.py:41-54](), [WebArena/memory_management.py:138-154](), [WebArena/memory_management.py:172-180]()

---

## Child Pages

For specialized implementations of the memory pipeline, see the following child pages:

*   **[Test-Time Scaling Pipeline (WebArena)](#2.2.1)**: Details the `pipeline_scaling.py` workflow, which uses multi-trial trajectories and contrastive induction (`PARALLEL_SI`) to scale agent performance at test-time.

---

# Page: Test-Time Scaling Pipeline (WebArena)

# Test-Time Scaling Pipeline (WebArena)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [WebArena/induce_memory.py](WebArena/induce_memory.py)
- [WebArena/induce_scaling.py](WebArena/induce_scaling.py)
- [WebArena/pipeline_scaling.py](WebArena/pipeline_scaling.py)
- [third_party/src/minisweagent/memory/induce_memory.py](third_party/src/minisweagent/memory/induce_memory.py)

</details>



The Test-Time Scaling Pipeline provides a specialized infrastructure for executing multiple parallel trials of WebArena tasks and inducing collective reasoning memories from the resulting set of trajectories. Unlike the standard memory pipeline which typically processes single trajectories, the scaling pipeline focuses on **Self-Contrast Reasoning** and **Action Workflow Modeling (AWM)** by comparing successful and failed attempts across N-parallel trials.

## Pipeline Orchestration

The scaling experiment is managed by `pipeline_scaling.py`, which automates the lifecycle of parallel execution and subsequent memory induction. It iterates through task IDs defined in `config_files` and launches multiple asynchronous agent instances for each task.

### Multi-Trial Execution
For every task, the pipeline spawns `num_trials` subprocesses. To avoid environment interference during parallel execution, it dynamically assigns different ports to the WebArena services (e.g., `WA_SHOPPING`, `WA_GITLAB`) using a `start_port` offset [WebArena/pipeline_scaling.py:43-61]().

### Data Flow Diagram
The following diagram illustrates how `pipeline_scaling.py` coordinates the parallel execution and the flow of trajectory data into the induction engine.

**Scaling Pipeline Execution Flow**
```mermaid
graph TD
    subgraph "Orchestrator: pipeline_scaling.py"
        A["load_config_files"] --> B["Iterate task_ids"]
        B --> C["Spawn N Trials (Popen)"]
        C --> D["Wait for exit_codes"]
        D --> E["Call induce_scaling.py"]
    end

    subgraph "Trial Execution (run.py)"
        C1["Trial 0 (Port 8010)"]
        C2["Trial 1 (Port 8011)"]
        CN["Trial N (Port 8010+N)"]
    end

    subgraph "Induction (induce_scaling.py)"
        E --> F["load_trajectory (all trials)"]
        F --> G["LLM: PARALLEL_SI / PARALLEL_AWM_SI"]
        G --> H["Save to memories_scaling/"]
    end

    C1 & C2 & CN -->|Results Dir| D
```
Sources: [WebArena/pipeline_scaling.py:24-78](), [WebArena/induce_scaling.py:164-199]()

---

## Memory Induction from Multiple Trajectories

The `induce_scaling.py` script is responsible for processing the output of the N trials. It extracts "thinking" blocks and "action" sequences from the agent logs to build a comprehensive view of the task attempts.

### Key Induction Functions
*   `load_trajectory(folder)`: Scans the result directory for compressed step files (`step_*.pkl.gz`), extracts the agent's chat messages, and reconstructs the sequence of thoughts [WebArena/induce_scaling.py:73-85]().
*   `extract_think_and_action(path)`: Parses raw log files to pair `browsergym.experiments.loop` INFO logs (thinking) with the subsequent `action:` blocks [WebArena/induce_scaling.py:87-121]().
*   `get_info(f, status)`: Aggregates the task intent (query) from the JSON config and the reconstructed trajectory into a dictionary for the LLM prompt [WebArena/induce_scaling.py:145-162]().
*   `format_trajectory(think_list, action_list)`: Formats the extracted thought and action pairs into a structured XML-like string using `<think>` and `<action>` tags for LLM consumption [WebArena/induce_scaling.py:123-129]().

### Induction Strategies
The pipeline supports different induction modes via specific system prompts:

| Prompt Constant | Strategy Name | Description |
| :--- | :--- | :--- |
| `PARALLEL_SI` | Self-Contrast Reasoning | Compares successful vs. failed trajectories to identify patterns that consistently lead to success and mistakes to avoid [WebArena/induce_scaling.py:29](), [WebArena/induce_scaling.py:196](). |
| `PARALLEL_AWM_SI` | Action Workflow Modeling | Identifies repetitive subsets of actions across multiple tasks to extract reusable sub-routines (workflows) [WebArena/induce_scaling.py:29](). |

**Induction Code Entity Mapping**
```mermaid
graph LR
    subgraph "Code Entity Space"
        P_SI["PARALLEL_SI (Prompt)"]
        P_AWM["PARALLEL_AWM_SI (Prompt)"]
        CLI["CLIENT_DICT (Client)"]
        IND["main() in induce_scaling.py"]
    end

    subgraph "Natural Language Reasoning"
        SC["Self-Contrast Reasoning"]
        WF["Workflow Extraction"]
        FB["Cross-Trajectory Feedback"]
    end

    IND -->|uses| P_SI
    IND -->|uses| P_AWM
    P_SI -.->|implements| SC
    P_AWM -.->|implements| WF
    SC -.-> FB
```
Sources: [WebArena/induce_scaling.py:193-197](), [WebArena/induce_scaling.py:29-30]()

---

## Scaling vs. Standard Memory Pipeline

The scaling pipeline differs from the standard `pipeline_memory.py` in its handling of evidence and storage. While the standard pipeline uses `induce_memory.py` to reflect on a single outcome, `induce_scaling.py` aggregates data across `num_samples` to generate more robust memory items.

### Comparative Table

| Feature | Standard Pipeline (`pipeline_memory.py`) | Scaling Pipeline (`pipeline_scaling.py`) |
| :--- | :--- | :--- |
| **Input** | Single trajectory (Success or Failure) | Multiple trajectories (Mixed outcomes) |
| **Induction Mode** | `SUCCESSFUL_SI` or `FAILED_SI` | `PARALLEL_SI` or `PARALLEL_AWM_SI` |
| **Storage** | `memories/` directory | `memories_scaling/` directory |
| **Goal** | Individual task reflection | Discovering generalizable strategies across trials |
| **Parallelism** | Sequential tasks | Parallel trials per task |

### Directory Structure: `memories_scaling/`
The scaling pipeline organizes induced memories by website category rather than task ID, facilitating broader retrieval:
*   `memories_scaling/{website}.jsonl`: Contains the raw JSON objects of induced memory items, including the query and the LLM-generated insights [WebArena/pipeline_scaling.py:74]().
*   `memories_scaling/{website}.txt`: Stores the human-readable or formatted version of the memories used for injection during inference [WebArena/pipeline_scaling.py:58]().

### Reward Criteria
Both `induce_memory.py` and `induce_scaling.py` support two methods for determining task success during induction:
1.  **Ground Truth (`gt`)**: Uses the environment's `cum_reward` from `summary_info.json` [WebArena/induce_memory.py:124-125](), [WebArena/induce_scaling.py:174-175]().
2.  **Automated Evaluation (`autoeval`)**: Uses the reward model (`rm`) score from the LLM-as-a-judge output [WebArena/induce_memory.py:126-127](), [WebArena/induce_scaling.py:176-177]().

Sources: [WebArena/pipeline_scaling.py:58-74](), [WebArena/induce_scaling.py:199-200](), [WebArena/induce_memory.py:123-135]()

---

# Page: Trajectory Evaluation (WebArena)

# Trajectory Evaluation (WebArena)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.python-version](.python-version)
- [WebArena/autoeval/clients.py](WebArena/autoeval/clients.py)
- [WebArena/autoeval/evaluate_trajectory.py](WebArena/autoeval/evaluate_trajectory.py)
- [WebArena/autoeval/evaluator.py](WebArena/autoeval/evaluator.py)
- [WebArena/autoeval/prompts.py](WebArena/autoeval/prompts.py)
- [WebArena/prompts/autoeval_prompts.py](WebArena/prompts/autoeval_prompts.py)
- [WebArena/reeval_memevol_prompt.py](WebArena/reeval_memevol_prompt.py)
- [WebArena/utils/evaluate_trajectory.py](WebArena/utils/evaluate_trajectory.py)
- [WebArena/utils/evaluator.py](WebArena/utils/evaluator.py)

</details>



This page documents the LLM-as-a-judge evaluation subsystem for WebArena. This system is responsible for parsing raw execution logs, reconstructing agent trajectories, and utilizing powerful LLMs (e.g., GPT-4o, Gemini 2.5 Flash) to determine task success or failure based on visual and textual evidence.

## Overview of the Evaluation Pipeline

The evaluation process transforms raw browser logs and screenshots into a structured success/fail judgment. It supports both a **text** mode (evaluating based on AXTree/captions) and a **vision** mode (evaluating based on screenshots).

### Data Flow: From Log to Judgment

The following diagram illustrates how raw execution artifacts are processed by the evaluation subsystem.

**Trajectory Evaluation Data Flow**
```mermaid
graph TD
    subgraph "Execution Artifacts"
        LOG["experiment.log / step_*.pkl.gz"]
        IMG["screenshot_step_*.jpg"]
        SUM["summary_info.json"]
    end

    subgraph "evaluate_trajectory.py"
        PARSE["extract_think_and_action()"]
        IMG_SORT["Sort image_paths"]
        PROC["process_sample()"]
    end

    subgraph "Evaluator Class"
        EVAL_CALL["Evaluator.__call__()"]
        EVAL_TEXT["eval_text()"]
        EVAL_VIS["eval_vision()"]
    end

    subgraph "autoeval/prompts.py"
        P_TEXT["build_text_eval_prompt()"]
        P_VIS["build_vision_eval_prompt()"]
    end

    LOG --> PARSE
    IMG --> IMG_SORT
    PARSE --> PROC
    IMG_SORT --> PROC
    SUM --> PROC

    PROC --> EVAL_CALL
    EVAL_CALL -- "version='text'" --> EVAL_TEXT
    EVAL_CALL -- "version='vision'" --> EVAL_VIS

    EVAL_TEXT --> P_TEXT
    EVAL_VIS --> P_VIS
    
    P_TEXT --> LLM["LLM Client (GPT/Gemini/Claude)"]
    P_VIS --> LLM
    
    LLM --> OUT["{model}_autoeval.json"]
```
**Sources:** [WebArena/autoeval/evaluate_trajectory.py:114-164](), [WebArena/autoeval/evaluator.py:26-34]()

---

## Core Components

### 1. Log Parsing and Reconstruction
The entry point for evaluation is `evaluate_trajectory.py`. It reconstructs the agent's journey using two distinct methods depending on the log format:

*   **Legacy Log Parsing:** Extracts thoughts from `browsergym.experiments.loop - INFO -` and actions from blocks starting with `action:` in `experiment.log` [WebArena/utils/evaluate_trajectory.py:88-103]().
*   **Step-based Pickle Parsing:** Iterates through `step_*.pkl.gz` files, extracting the agent's internal `think` state and the resulting `action` from the `agent_info` object [WebArena/autoeval/evaluate_trajectory.py:45-71]().
*   **Observation Reconstruction:** For `text` evaluation, the system extracts the accessibility tree (`axtree_txt`) from the step observations to provide the evaluator with the actual page content [WebArena/autoeval/evaluate_trajectory.py:65-68]().
*   **Screenshot Ordering:** Screenshots are discovered via globbing `screenshot_step_*.jpg` and sorted numerically to ensure chronological order [WebArena/autoeval/evaluate_trajectory.py:127-131]().

### 2. The Evaluator Class
The `Evaluator` class abstracts interaction with LLM clients defined in `CLIENT_DICT` [WebArena/autoeval/clients.py:165-172]().

| Mode | Function | Input Data | Prompt Builder |
| :--- | :--- | :--- | :--- |
| **Text** | `eval_text` | Action history, final AXTree(s), intent, and response. | `build_text_eval_prompt` |
| **Vision** | `eval_vision` | Action history, final screenshot, intent, and response. | `build_vision_eval_prompt` |

In `text` mode, the evaluator uses the last 5 observations to avoid false negatives on multi-page tasks where the final state alone might be insufficient [WebArena/autoeval/evaluator.py:83-89]().

**Sources:** [WebArena/autoeval/evaluator.py:21-119](), [WebArena/autoeval/evaluate_trajectory.py:136-138]()

### 3. Automated Evaluation Prompts
The logic for judgment resides in `WebArena/autoeval/prompts.py`. The system instructs the LLM to act as an "expert in evaluating the performance of a web navigation agent" [WebArena/autoeval/prompts.py:114]().

#### Task Categories
The evaluator distinguishes between three task types:
1.  **Information Seeking:** The response must contain the requested info. The judge checks for completeness and action sufficiency (e.g., proper sorting) [WebArena/autoeval/prompts.py:116-117]().
2.  **Site Navigation:** Success is determined by the final page state. The agent's text response is secondary [WebArena/autoeval/prompts.py:117-118]().
3.  **Content Modification:** Success depends on whether the agent correctly altered the environment (e.g., posting a comment) [WebArena/autoeval/prompts.py:118-119]().

**Sources:** [WebArena/autoeval/prompts.py:110-132]()

---

## Implementation Detail: LLM-as-a-Judge

The following diagram maps the high-level evaluation concepts to the specific code entities that implement them.

**Evaluation Logic Mapping**
```mermaid
classDiagram
    class Evaluator {
        +lm_clients: dict
        +log_save_path: str
        +eval_text(info, client)
        +eval_vision(info, client)
    }

    class AutoevalPrompts {
        +build_text_eval_prompt()
        +build_vision_eval_prompt()
        +extract_content(text, tag)
    }

    class EvaluateTrajectory {
        +extract_think_and_action(folder)
        +process_sample(idx, traj_info)
        +main()
    }

    class CLIENT_DICT {
        <<Interface>>
        +LM_Client
        +GPT4V_Client
        +GEMINI_Client
    }

    EvaluateTrajectory ..> Evaluator : uses
    Evaluator ..> AutoevalPrompts : uses
    Evaluator ..> CLIENT_DICT : calls one_step_chat()
```
**Sources:** [WebArena/autoeval/evaluator.py:21-24](), [WebArena/autoeval/prompts.py:111-133](), [WebArena/autoeval/evaluate_trajectory.py:78-85]()

### Output Format
The evaluation results are saved into a JSON file (usually `{model}_autoeval.json`). The structure includes:
*   **idx:** The task ID [WebArena/autoeval/evaluate_trajectory.py:90]().
*   **gt:** Ground truth reward from the environment `summary_info.json` [WebArena/autoeval/evaluate_trajectory.py:91]().
*   **rm:** The "Reasoning Model" result (Boolean success/fail) [WebArena/autoeval/evaluate_trajectory.py:92]().
*   **thoughts:** The step-by-step reasoning provided by the evaluator LLM [WebArena/autoeval/evaluate_trajectory.py:93]().

### Naive vs. Expert Prompts
The codebase contains two tiers of prompts:
*   **Naive Prompts:** `build_naive_last_frame_eval_prompt` and `build_naive_multi_frame_eval_prompt`. These use a three-tier status: `task-possible-bot-success`, `task-possible-bot-fail`, and `task-impossible` [WebArena/autoeval/prompts.py:47-51]().
*   **Expert Prompts:** `build_text_eval_prompt` and `build_vision_eval_prompt`. These use a binary `success` or `failure` status and enforce strict rules for completeness and grounding [WebArena/autoeval/prompts.py:120-132]().

### MemEvol Fuzzy Matching
For tasks requiring string comparisons, `reeval_memevol_prompt.py` provides a more lenient evaluation logic. It monkey-patches the standard WebArena `llm_fuzzy_match` with a containment-based check, ensuring that correct answers are not penalized for minor formatting differences [WebArena/reeval_memevol_prompt.py:1-6](), [WebArena/reeval_memevol_prompt.py:92-124]().

**Sources:** [WebArena/autoeval/prompts.py:31-88](), [WebArena/autoeval/evaluator.py:70-119](), [WebArena/reeval_memevol_prompt.py:35-40]()

---

# Page: WebArena Utilities & Configuration

# WebArena Utilities & Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [WebArena/config_files/generate_config_files.py](WebArena/config_files/generate_config_files.py)
- [WebArena/run.py](WebArena/run.py)
- [WebArena/run.sh](WebArena/run.sh)
- [WebArena/utils/clients.py](WebArena/utils/clients.py)
- [WebArena/utils/gemini_retry.py](WebArena/utils/gemini_retry.py)
- [third_party/webarena/agent/__init__.py](third_party/webarena/agent/__init__.py)
- [third_party/webarena/agent/agent.py](third_party/webarena/agent/agent.py)
- [third_party/webarena/browser_env/__init__.py](third_party/webarena/browser_env/__init__.py)
- [third_party/webarena/browser_env/actions.py](third_party/webarena/browser_env/actions.py)
- [third_party/webarena/browser_env/envs.py](third_party/webarena/browser_env/envs.py)
- [third_party/webarena/evaluation_harness/evaluators.py](third_party/webarena/evaluation_harness/evaluators.py)
- [third_party/webarena/evaluation_harness/helper_functions.py](third_party/webarena/evaluation_harness/helper_functions.py)
- [third_party/webarena/test.raw.json](third_party/webarena/test.raw.json)

</details>



This page covers the supporting infrastructure for the WebArena domain, including the LLM client abstraction layer, task configuration generation, and the primary experiment orchestration entry point.

## LLM Client Abstraction Layer

The `clients.py` module provides a unified interface for interacting with various Large Language Model (LLM) providers, including OpenAI, Google (Gemini), and Anthropic (Claude). This abstraction allows the rest of the codebase to remain model-agnostic.

### Client Implementations

Each client class implements a `chat` or `one_step_chat` method to handle request formatting and response parsing specific to the provider's API.

| Class | Provider | Key Dependencies | Features |
| :--- | :--- | :--- | :--- |
| `GPT_Client` | OpenAI | `openai.OpenAI` | Supports JSON mode and standard chat completions. [WebArena/utils/clients.py:30-60]() |
| `CLAUDE_Client` | Anthropic | `anthropic.AnthropicVertex` | Interfaces via Vertex AI; requires project and location env vars. [WebArena/utils/clients.py:62-90]() |
| `GPT4V_Client` | OpenAI | `openai.OpenAI`, `PIL` | Handles base64 image encoding for multi-modal vision tasks. [WebArena/utils/clients.py:92-124]() |
| `GEMINI_Client` | Google | `google.genai` | Uses `system_instruction` config for system prompts. [WebArena/utils/clients.py:126-157]() |

### Exponential Backoff Retry

The `gemini_retry.py` module provides a monkey-patch for the `google.genai` library. It wraps core methods like `generate_content` and `embed_content` with exponential backoff logic to handle rate limits (`RESOURCE_EXHAUSTED`) and transient server errors. [WebArena/utils/gemini_retry.py:1-115]()

### Global Client Registry

The `CLIENT_DICT` maps model string identifiers to their respective client classes, facilitating dynamic model selection during runtime.

Title: Client Mapping and Natural Language to Entity Space
```mermaid
graph TD
    subgraph "Natural Language Space"
        UserQuery["User Intent / Task Prompt"]
    end

    subgraph "Code Entity Space (clients.py)"
        CD["CLIENT_DICT (Registry)"]
        GC["GPT_Client"]
        GMC["GEMINI_Client"]
        CLC["CLAUDE_Client"]
        G4VC["GPT4V_Client"]
    end

    UserQuery --> CD
    CD -- "gpt-4o" --> G4VC
    CD -- "gemini-2.5-flash" --> GMC
    CD -- "claude-3-7-sonnet@20250219" --> CLC
    CD -- "gpt-4" --> GC
```

**Sources:**
* `CLIENT_DICT` definition: [WebArena/utils/clients.py:159-166]()
* Client class definitions: [WebArena/utils/clients.py:30-157]()
* Retry logic: [WebArena/utils/gemini_retry.py:1-115]()

---

## Task Configuration & Environment Injection

WebArena tasks require specific environment URLs (e.g., GitLab, Reddit, Shopping). These are managed through a template-based configuration system that injects local environment variables into task definitions.

### Environment Variable Normalization
The `run.py` script and `run.sh` entry point normalize environment variables prefixed with `WA_` (e.g., `WA_SHOPPING`) into standard variables used by the underlying WebArena and BrowserGym frameworks. [WebArena/run.py:29-31](), [WebArena/run.sh:22-28]()

### `generate_config_files.py`

This utility processes a raw JSON file containing task templates (like `test.raw.json`) and replaces placeholder tokens with actual service URLs from the environment.

1.  **Placeholder Replacement**: Replaces tokens like `__GITLAB__` or `__SHOPPING__` using `os.environ.get()`. [WebArena/config_files/generate_config_files.py:25-30]()
2.  **File Splitting**: The combined `test.json` is split into individual numbered JSON files (e.g., `0.json`, `1.json`) to allow the runner to target specific tasks by ID. [WebArena/config_files/generate_config_files.py:33-37]()

| Placeholder | Environment Variable | Purpose |
| :--- | :--- | :--- |
| `__GITLAB__` | `GITLAB` | URL for the local GitLab instance |
| `__REDDIT__` | `REDDIT` | URL for the local Reddit/Postmill instance |
| `__SHOPPING__` | `SHOPPING` | URL for the local E-commerce store |
| `__MAP__` | `MAP` | URL for the OpenStreetMap instance |

**Sources:**
* Configuration generation logic: [WebArena/config_files/generate_config_files.py:22-37]()
* Raw task templates: [third_party/webarena/test.raw.json:1-124]()
* Env var normalization: [WebArena/run.py:29-31]()

---

## Experiment Orchestration (`run.py`)

The `run.py` script serves as the main entry point for executing WebArena experiments. It integrates memory retrieval, agent configuration, and the BrowserGym environment.

### Execution Flow

The script follows a structured pipeline to prepare the agent with relevant memories before starting the browser session:

1.  **Argument Parsing**: Uses `argparse` to configure model names, task IDs, and observation space settings (HTML, AXTree, Screenshots). [WebArena/run.py:63-154]()
2.  **Memory Retrieval**: 
    *   Loads the `reasoning_bank` from `.jsonl` files. [WebArena/run.py:172-173]()
    *   Extracts the current task's `intent` from the generated config files. [WebArena/run.py:175]()
    *   Calls `select_memory` using the task's `intent` as the query. [WebArena/run.py:177-182]()
    *   Writes retrieved memory items to a temporary file specified by `--memory_path`. [WebArena/run.py:192-193]()
3.  **Environment Setup**: Initializes `browsergym.experiments.EnvArgs` with parameters like `max_steps`, `headless` mode, and `viewport` dimensions. [WebArena/run.py:195-202]()
4.  **Agent Initialization**: Configures `GenericAgentArgs` including `ChatModelArgs` (tokens, temperature) and `Flags` (feature toggles). [WebArena/run.py:208-218]()

### Component Interaction Diagram

Title: Run Entry Point and Code Entity Interaction
```mermaid
graph TD
    subgraph "Execution Entry"
        RUN["run.py: main()"]
        SH["run.sh (Shell Wrapper)"]
    end

    subgraph "Memory Subsystem"
        SM["select_memory() (memory_management.py)"]
        MEM_BANK[".jsonl Memory Bank"]
    end

    subgraph "Configuration"
        GEN["generate_config_files.py"]
        ENV_VARS["OS Environment Variables"]
    end

    subgraph "Agent & Environment"
        GA["GenericAgent (agents/legacy/agent.py)"]
        BG["BrowserGym (EnvArgs)"]
    end

    SH --> RUN
    ENV_VARS --> GEN
    GEN -- "Produces" --> TASK_JSON["config_files/{id}.json"]
    
    RUN --> TASK_JSON
    TASK_JSON -- "intent" --> SM
    MEM_BANK --> SM
    SM -- "memory_items" --> RUN
    
    RUN -- "GenericAgentArgs" --> GA
    RUN -- "EnvArgs" --> BG
    GA <--> BG
```

### Key Functions

*   `ensure_file(path)`: Utility to create parent directories and initialize empty files if they do not exist, preventing I/O errors during result logging. [WebArena/run.py:54-61]()
*   `parse_args()`: Defines the CLI interface, including critical toggles like `--use_thinking` (Chain-of-Thought) and `--action_space` (e.g., `bid`, `coord`). [WebArena/run.py:63-154]()
*   `main()`: Orchestrates the memory selection and environment execution. [WebArena/run.py:157-218]()

**Sources:**
* Argument definitions: [WebArena/run.py:64-154]()
* Memory selection logic: [WebArena/run.py:161-193]()
* BrowserGym integration: [WebArena/run.py:195-202]()
* Shell execution: [WebArena/run.sh:16-31]()

---

# Page: SWE-Bench Domain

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

# Page: mini-swe-agent: Agent & Execution Loop

# mini-swe-agent: Agent & Execution Loop

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [third_party/src/minisweagent/agents/README.md](third_party/src/minisweagent/agents/README.md)
- [third_party/src/minisweagent/agents/__init__.py](third_party/src/minisweagent/agents/__init__.py)
- [third_party/src/minisweagent/agents/default.py](third_party/src/minisweagent/agents/default.py)
- [third_party/src/minisweagent/agents/interactive.py](third_party/src/minisweagent/agents/interactive.py)
- [third_party/src/minisweagent/agents/interactive_textual.py](third_party/src/minisweagent/agents/interactive_textual.py)

</details>



This page provides a detailed technical breakdown of the `DefaultAgent` class and the execution loop that governs how the agent interacts with software engineering environments. The system is designed around a synchronous query-execute-observe loop with robust exception handling for various runtime conditions.

## The DefaultAgent Class

The `DefaultAgent` is the core class responsible for managing the conversation state, interacting with the Language Model (LM), and executing actions within the provided environment. It maintains a history of messages and uses Jinja2 templates for prompt construction.

### Key Components and Data Flow

The agent operates by transforming a high-level task into a series of shell commands. It manages the transition between "Natural Language Space" (LLM reasoning) and "Code Entity Space" (bash execution).

#### Agent Execution Lifecycle
The diagram below illustrates the flow of the `run()` method and its interaction with internal methods and external entities.

**Agent Control Flow**
```mermaid
graph TD
    subgraph "Natural-Language-Space"
        START["DefaultAgent.run(task)"] --> INIT["Initialize Messages & Templates"]
        INIT --> SYS_MSG["Add System Message<br/>(with optional selected_memory)"]
        SYS_MSG --> USR_MSG["Add User Message<br/>(instance_template)"]
        USR_MSG --> LOOP{"Execution Loop"}
        LOOP --> QUERY["DefaultAgent.query()"]
        QUERY -- "model.query(messages)" --> LM["Model.query()"]
        LM -- "response" --> PARSE["DefaultAgent.parse_action()"]
    end

    subgraph "Code-Entity-Space"
        PARSE -- "regex: bash blocks" --> EXEC["DefaultAgent.execute_action()"]
        EXEC -- "env.execute(cmd)" --> ENV["Environment.execute()"]
        ENV -- "stdout/stderr" --> OBS["DefaultAgent.get_observation()"]
    end

    OBS --> LOOP
    
    %% Exception Handling
    EXEC -.-> |"subprocess.TimeoutExpired"| EX_TO["ExecutionTimeoutError"]
    PARSE -.-> |"No/Multiple Blocks"| EX_FMT["FormatError"]
    EXEC -.-> |"COMPLETE_TASK..."| EX_SUB["Submitted"]
    QUERY -.-> |"Step/Cost Limit"| EX_LIM["LimitsExceeded"]

    EX_TO -.-> LOOP
    EX_FMT -.-> LOOP
    EX_SUB --> END["Return Status & Result"]
    EX_LIM --> END
```
Sources: [third_party/src/minisweagent/agents/default.py:56-136]()

### Implementation Details

| Method | Role | Implementation Notes |
| :--- | :--- | :--- |
| `run` | Entry point | Initializes `messages`, injects `selected_memory` if provided, and starts the `while True` loop. [third_party/src/minisweagent/agents/default.py:71-90]() |
| `step` | Loop Iteration | Orchestrates a single turn: `get_observation(query())`. [third_party/src/minisweagent/agents/default.py:92-94]() |
| `query` | LM Interaction | Checks limits (`step_limit`, `cost_limit`) before calling `model.query`. [third_party/src/minisweagent/agents/default.py:96-102]() |
| `parse_action` | Action Extraction | Uses `re.findall` to extract content within ` ```bash ` blocks. [third_party/src/minisweagent/agents/default.py:111-116]() |
| `execute_action` | Execution | Forwards the command to `self.env.execute`. Handles `subprocess.TimeoutExpired`. [third_party/src/minisweagent/agents/default.py:118-129]() |
| `render_template` | Prompt Building | Merges `AgentConfig`, `Environment`, and `Model` variables into Jinja2 templates. [third_party/src/minisweagent/agents/default.py:64-66]() |

Sources: [third_party/src/minisweagent/agents/default.py:56-136]()

---

## AgentConfig & Templates

The behavior of the agent is heavily influenced by `AgentConfig`. It defines the templates used at different stages of the loop.

*   **`system_template`**: The base instructions for the agent. Defaults to a generic assistant prompt. [third_party/src/minisweagent/agents/default.py:16-16]()
*   **`instance_template`**: Formats the specific task for the user message. It instructs the agent to use triple backticks for shell commands. [third_party/src/minisweagent/agents/default.py:17-20]()
*   **`timeout_template`**: Used when a command exceeds the execution timeout. It feeds the partial output back to the agent. [third_party/src/minisweagent/agents/default.py:21-25]()
*   **`format_error_template`**: Triggered when the agent fails to provide exactly one bash block. [third_party/src/minisweagent/agents/default.py:26-26]()
*   **`action_observation_template`**: Wraps the environment output (stdout/stderr) before adding it to the message history. [third_party/src/minisweagent/agents/default.py:27-27]()

Sources: [third_party/src/minisweagent/agents/default.py:14-30]()

---

## Exception Hierarchy & Termination

The agent uses a custom exception hierarchy to manage the control flow within the `run` loop.

### Exception Types
1.  **`NonTerminatingException`**: Conditions the agent can recover from by receiving an error message as a new "user" observation.
    *   `FormatError`: Raised by `parse_action` if the LM output is malformed. [third_party/src/minisweagent/agents/default.py:36-37]()
    *   `ExecutionTimeoutError`: Raised by `execute_action` if the command times out. [third_party/src/minisweagent/agents/default.py:40-41]()
2.  **`TerminatingException`**: Conditions that end the agent's execution.
    *   `Submitted`: Raised by `has_finished` when the command output contains `COMPLETE_TASK_AND_SUBMIT_FINAL_OUTPUT` or `MINI_SWE_AGENT_FINAL_OUTPUT`. [third_party/src/minisweagent/agents/default.py:48-49](), [third_party/src/minisweagent/agents/default.py:134-135]()
    *   `LimitsExceeded`: Raised by `query` if `step_limit` or `cost_limit` is reached. [third_party/src/minisweagent/agents/default.py:52-53]()

**Exception Flow Mapping**
```mermaid
graph LR
    subgraph "Agent-Internal-Methods"
        P["DefaultAgent.parse_action()"]
        E["DefaultAgent.execute_action()"]
        Q["DefaultAgent.query()"]
        H["DefaultAgent.has_finished()"]
    end

    subgraph "Exception-Handlers-in-run"
        NT_H["Catch NonTerminatingException"]
        T_H["Catch TerminatingException"]
    end

    P -- "Invalid Format" --> FE["FormatError"]
    E -- "Timeout" --> ETE["ExecutionTimeoutError"]
    Q -- "Budget Spent" --> LE["LimitsExceeded"]
    H -- "Found Token" --> S["Submitted"]

    FE & ETE --> NT_H
    LE & S --> T_H

    NT_H -- "Add Error to Messages" --> LOOP["Continue Loop"]
    T_H -- "Return Exit Status" --> EXIT["End Execution"]
```
Sources: [third_party/src/minisweagent/agents/default.py:32-54](), [third_party/src/minisweagent/agents/default.py:83-90]()

---

## Memory Injection via selected_memory

The `DefaultAgent.run` method supports a `selected_memory` parameter. This is a critical component of the ReasoningBank "self-evolving" loop.

If `selected_memory` is provided:
1.  The agent appends a specific instruction to the system prompt. [third_party/src/minisweagent/agents/default.py:75-77]()
2.  The instruction forces the agent to "explicitly discuss if you want to use each memory item" before taking an action. [third_party/src/minisweagent/agents/default.py:77-77]()
3.  The memory content is rendered directly into the initial system message using the `system_template`. [third_party/src/minisweagent/agents/default.py:77-79]()

Sources: [third_party/src/minisweagent/agents/default.py:75-77]()

---

## Interactive Extensions

The codebase provides two specialized versions of the agent for human-in-the-loop debugging and interaction:

1.  **`InteractiveAgent`**: A CLI-based agent using `prompt_toolkit`. It supports modes like `confirm` (ask before every action), `yolo` (no confirmation), and `human` (user types the commands). It overrides `query`, `step`, and `execute_action` to insert user prompts. [third_party/src/minisweagent/agents/interactive.py:35-138]()
2.  **`_TextualAgent`**: A TUI-based agent implementation that connects the `DefaultAgent` logic to a `Textual` application. It manages state transitions between the agent thread and the UI thread, handling user interruptions and multi-line input requests via a `SmartInputContainer`. [third_party/src/minisweagent/agents/interactive_textual.py:40-99](), [third_party/src/minisweagent/agents/interactive_textual.py:125-175]()

Sources: [third_party/src/minisweagent/agents/interactive.py:1-7](), [third_party/src/minisweagent/agents/interactive_textual.py:1-5]()

---

# Page: mini-swe-agent: Environments

# mini-swe-agent: Environments

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [third_party/src/minisweagent/environments/README.md](third_party/src/minisweagent/environments/README.md)
- [third_party/src/minisweagent/environments/__init__.py](third_party/src/minisweagent/environments/__init__.py)
- [third_party/src/minisweagent/environments/docker.py](third_party/src/minisweagent/environments/docker.py)
- [third_party/src/minisweagent/environments/extra/__init__.py](third_party/src/minisweagent/environments/extra/__init__.py)
- [third_party/src/minisweagent/environments/extra/bubblewrap.py](third_party/src/minisweagent/environments/extra/bubblewrap.py)
- [third_party/src/minisweagent/environments/extra/swerex_docker.py](third_party/src/minisweagent/environments/extra/swerex_docker.py)
- [third_party/src/minisweagent/environments/local.py](third_party/src/minisweagent/environments/local.py)
- [third_party/src/minisweagent/environments/singularity.py](third_party/src/minisweagent/environments/singularity.py)

</details>



The `mini-swe-agent` execution layer is built around a flexible environment abstraction that decouples the agent's logic from the underlying operating system or containerization technology. This allows the same agent to run tasks locally, in Docker containers, or via high-performance computing (HPC) runtimes like Singularity.

### Environment Abstraction Overview

All environment implementations follow a common interface, typically exposing an `execute` method for running bash commands and a `cleanup` method for resource teardown [third_party/src/minisweagent/environments/__init__.py:8-14](). The `get_environment` factory function handles the instantiation of these classes based on a configuration dictionary [third_party/src/minisweagent/environments/__init__.py:28-31]().

| Environment Type | Class Name | Backend | Use Case |
| :--- | :--- | :--- | :--- |
| `docker` | `DockerEnvironment` | Docker / Podman CLI | Standard containerized execution. |
| `local` | `LocalEnvironment` | `subprocess.run` | Debugging or trusted local tasks. |
| `singularity` | `SingularityEnvironment` | Singularity / Apptainer | HPC environments with sandbox builds. |
| `swerex_docker` | `SwerexDockerEnvironment` | [SWE-ReX](https://github.com/swe-agent/swe-rex) | Advanced sandboxing via the SWE-ReX library. |
| `bubblewrap` | `BubblewrapEnvironment` | Bubblewrap (bwrap) | Experimental Linux-native unprivileged sandboxing. |

**Sources:** [third_party/src/minisweagent/environments/__init__.py:8-14](), [third_party/src/minisweagent/environments/README.md:1-11]()

---

### DockerEnvironment

The `DockerEnvironment` is the primary execution engine for SWE-Bench tasks. It manages the lifecycle of a Docker container, from startup to command execution and eventual cleanup.

#### Configuration (DockerEnvironmentConfig)
The behavior of the environment is governed by `DockerEnvironmentConfig` [third_party/src/minisweagent/environments/docker.py:11-33]():
*   **`image`**: The Docker image to use.
*   **`executable`**: Defaults to the `MSWEA_DOCKER_EXECUTABLE` environment variable or `"docker"` [third_party/src/minisweagent/environments/docker.py:24]().
*   **`env` / `forward_env`**: `env` sets specific variables in the container, while `forward_env` pulls variables from the host if they exist [third_party/src/minisweagent/environments/docker.py:15-21]().
*   **`run_args`**: Arguments for the `docker run` command, defaulting to `["--rm"]` [third_party/src/minisweagent/environments/docker.py:26-29]().
*   **`container_timeout`**: Max duration for the container to stay alive (default `"2h"`), enforced via a `sleep` command [third_party/src/minisweagent/environments/docker.py:30-31]().
*   **`pull_timeout`**: Timeout in seconds for pulling images, defaulting to 120 [third_party/src/minisweagent/environments/docker.py:32-33]().

#### Lifecycle and Execution Flow
1.  **Initialization**: `_start_container` is called during `__init__`. It generates a unique container name using `uuid.uuid4().hex[:8]` and runs the container in detached mode (`-d`) [third_party/src/minisweagent/environments/docker.py:49-64]().
2.  **Command Execution**: The `execute` method uses `docker exec` to run commands inside the active container [third_party/src/minisweagent/environments/docker.py:81](). It forwards environment variables using `-e` flags and sets the working directory (`-w`) [third_party/src/minisweagent/environments/docker.py:82-87](). Commands are executed via `bash -lc` to ensure login shell profiles are loaded [third_party/src/minisweagent/environments/docker.py:87]().
3.  **Cleanup**: The `cleanup` method attempts to stop the container using a 60-second timeout. If it fails, it force-removes it (`rm -f`). This is triggered automatically by the `__del__` destructor [third_party/src/minisweagent/environments/docker.py:100-108]().

#### Data Flow: Command Execution
The following diagram illustrates how a command moves from the Agent through the `DockerEnvironment` to the container.

```mermaid
graph TD
    subgraph "Natural Language Space (Agent Logic)"
        A["DefaultAgent.step()"] -- "bash command string" --> B["DockerEnvironment.execute()"]
    end

    subgraph "Code Entity Space (Execution)"
        B -- "os.getenv(MSWEA_DOCKER_EXECUTABLE)" --> C["subprocess.run(['docker', 'exec', ...])"]
        C -- "STDOUT/STDERR" --> D["Result Dict {'output': str, 'returncode': int}"]
        D --> A
    end

    subgraph "Container Space"
        C -- "executes in" --> E["Docker Container (container_id)"]
    end
```
**Sources:** [third_party/src/minisweagent/environments/docker.py:36-108](), [third_party/src/minisweagent/environments/docker.py:24]()

---

### Alternative Environments

#### LocalEnvironment
Executes commands directly on the host machine using `subprocess.run` with `shell=True` [third_party/src/minisweagent/environments/local.py:23-24](). It merges the host's `os.environ` with the provided config environment [third_party/src/minisweagent/environments/local.py:28]().
**Sources:** [third_party/src/minisweagent/environments/local.py:15-35]()

#### SingularityEnvironment
Designed for HPC systems where Docker is unavailable.
*   **Sandbox Build**: It builds a writable sandbox directory from the image during initialization, with a retry mechanism (`sandbox_build_retries`) [third_party/src/minisweagent/environments/singularity.py:37-58]().
*   **Isolation**: Uses `--contain` and `--cleanenv` to prevent host environment leakage [third_party/src/minisweagent/environments/singularity.py:68]().
*   **Execution**: Commands are run via `singularity exec --writable` [third_party/src/minisweagent/environments/singularity.py:80]().
**Sources:** [third_party/src/minisweagent/environments/singularity.py:30-90]()

#### SwerexDockerEnvironment
A wrapper around the `swerex` library's `DockerDeployment`. It uses `asyncio.run` to bridge the asynchronous SWE-ReX API with the synchronous `mini-swe-agent` environment interface [third_party/src/minisweagent/environments/extra/swerex_docker.py:21-44]().
**Sources:** [third_party/src/minisweagent/environments/extra/swerex_docker.py:20-48]()

#### BubblewrapEnvironment
An experimental Linux-only sandbox using `bwrap`. It creates a temporary working directory and binds essential system paths (`/usr`, `/bin`, `/lib`, etc.) as read-only, while providing a writable `--tmpfs` for `/tmp` [third_party/src/minisweagent/environments/extra/bubblewrap.py:35-64]().
**Sources:** [third_party/src/minisweagent/environments/extra/bubblewrap.py:68-113]()

---

### Environment Class Mapping
The `get_environment_class` function resolves string identifiers to their respective class implementations using a internal mapping dictionary [third_party/src/minisweagent/environments/__init__.py:8-18]().

```mermaid
graph LR
    subgraph "Natural Language Mapping"
        "docker" --> DE["DockerEnvironment"]
        "singularity" --> SE["SingularityEnvironment"]
        "local" --> LE["LocalEnvironment"]
        "swerex_docker" --> SDE["SwerexDockerEnvironment"]
        "bubblewrap" --> BE["BubblewrapEnvironment"]
    end

    subgraph "Code Entity Space (Classes)"
        DE --- F1["minisweagent.environments.docker.DockerEnvironment"]
        SE --- F2["minisweagent.environments.singularity.SingularityEnvironment"]
        LE --- F3["minisweagent.environments.local.LocalEnvironment"]
        SDE --- F4["minisweagent.environments.extra.swerex_docker.SwerexDockerEnvironment"]
        BE --- F5["minisweagent.environments.extra.bubblewrap.BubblewrapEnvironment"]
    end
```
**Sources:** [third_party/src/minisweagent/environments/__init__.py:8-25]()

---

# Page: mini-swe-agent: Models & LLM Abstraction

# mini-swe-agent: Models & LLM Abstraction

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [third_party/src/minisweagent/models/README.md](third_party/src/minisweagent/models/README.md)
- [third_party/src/minisweagent/models/__init__.py](third_party/src/minisweagent/models/__init__.py)
- [third_party/src/minisweagent/models/anthropic.py](third_party/src/minisweagent/models/anthropic.py)
- [third_party/src/minisweagent/models/extra/__init__.py](third_party/src/minisweagent/models/extra/__init__.py)
- [third_party/src/minisweagent/models/extra/roulette.py](third_party/src/minisweagent/models/extra/roulette.py)
- [third_party/src/minisweagent/models/litellm_model.py](third_party/src/minisweagent/models/litellm_model.py)
- [third_party/src/minisweagent/models/test_models.py](third_party/src/minisweagent/models/test_models.py)

</details>



The model layer in `mini-swe-agent` provides a unified interface for interacting with various Large Language Model (LLM) providers. It abstracts provider-specific logic, handles robust error recovery through retries, tracks global and local usage statistics (costs and call counts), and includes specialized utilities for prompt caching and load balancing.

## Model Architecture & Abstraction Layer

The core of the abstraction is the `Model` protocol (implicitly followed by classes) which requires a `query` method. The system primarily relies on `LitellmModel` for multi-provider support, while providing specialized subclasses like `AnthropicModel` for specific provider requirements such as ephemeral caching.

### Key Classes and Components

| Class | Responsibility |
| :--- | :--- |
| `LitellmModel` | Primary wrapper for the LiteLLM library, providing access to 100+ LLMs with unified retry logic. |
| `AnthropicModel` | Subclass of `LitellmModel` that injects `cache_control` headers and manages per-thread API keys. |
| `RouletteModel` | A meta-model that randomly selects from a pool of configured models for each query. |
| `InterleavingModel` | A meta-model that rotates through a sequence of models to distribute load or compare outputs. |
| `DeterministicModel` | A mock model used for testing that returns a predefined sequence of strings. |

### Model Initialization Flow

The following diagram illustrates how the `get_model` factory function resolves configuration into a concrete model instance.

**Model Resolution and Factory Pattern**
```mermaid
graph TD
    subgraph "Natural Language / Config Space"
        InputName["input_model_name (string)"]
        ConfigDict["config (dict)"]
    end

    subgraph "Code Entity Space: minisweagent.models"
        GetModel["get_model()"]
        GetModelName["get_model_name()"]
        GetModelClass["get_model_class()"]
        Mapping["_MODEL_CLASS_MAPPING"]
    end

    InputName --> GetModel
    ConfigDict --> GetModel
    GetModel --> GetModelName
    GetModelName --> GetModelClass
    GetModelClass --> Mapping
    
    Mapping -- "anthropic" --> AnthropicModel["AnthropicModel"]
    Mapping -- "litellm" --> LitellmModel["LitellmModel"]
    Mapping -- "deterministic" --> DeterministicModel["DeterministicModel"]
```
Sources: `[third_party/src/minisweagent/models/__init__.py:45-107]()`, `[third_party/src/minisweagent/models/README.md:1-6]()`

## LitellmModel: The Core Provider

`LitellmModel` serves as the base implementation for most LLM interactions. It utilizes the `litellm` library to normalize inputs/outputs across providers like OpenAI, Google (Vertex AI), and Anthropic.

### Retry Logic and Error Handling
The `_query` method is decorated with `tenacity.retry` to handle transient API failures. It is configured to:
* **Stop after 10 attempts** `[third_party/src/minisweagent/models/litellm_model.py:38-38]()`.
* **Exponential backoff**: Starts at 4s, maxes at 60s `[third_party/src/minisweagent/models/litellm_model.py:39-39]()`.
* **Exception Filtering**: It does *not* retry on fatal errors like `UnsupportedParamsError`, `NotFoundError`, `PermissionDeniedError`, `ContextWindowExceededError`, `APIError`, or `AuthenticationError` `[third_party/src/minisweagent/models/litellm_model.py:41-51]()`.

### Usage Tracking
Every successful query updates:
1. **Local Stats**: `self.cost` and `self.n_calls` within the instance `[third_party/src/minisweagent/models/litellm_model.py:73-74]()`.
2. **Global Stats**: The `GLOBAL_MODEL_STATS` singleton `[third_party/src/minisweagent/models/litellm_model.py:75-75]()`.

Sources: `[third_party/src/minisweagent/models/litellm_model.py:29-82]()`

## Specialized Models

### AnthropicModel & Cache Control
The `AnthropicModel` extends `LitellmModel` to support Anthropic's prompt caching feature. It uses the `set_cache_control` utility to inject cache marks into the messages before sending the query `[third_party/src/minisweagent/models/anthropic.py:15-19]()`.

**Cache Control and Key Rotation**
Because break points for caching are limited per API key, `AnthropicModel` supports rotating through multiple keys provided via the `ANTHROPIC_API_KEYS` environment variable (delimited by `::`) using `get_key_per_thread` `[third_party/src/minisweagent/models/anthropic.py:17-19]()`.

### Roulette & Interleaving Models
These "meta-models" allow for sophisticated execution strategies by wrapping multiple underlying model instances:
* **RouletteModel**: Randomly selects a model from the `models` list for every call to `query` `[third_party/src/minisweagent/models/extra/roulette.py:33-40]()`.
* **InterleavingModel**: Alternates between models in a specific `sequence` (e.g., `[0, 0, 1]`) based on the current `n_calls` count `[third_party/src/minisweagent/models/extra/roulette.py:57-62]()`.

Sources: `[third_party/src/minisweagent/models/anthropic.py:8-20]()`, `[third_party/src/minisweagent/models/extra/roulette.py:16-63]()`

## Global Statistics and Limits

The `GlobalModelStats` class provides a thread-safe way to monitor total resource consumption across all active agents using a `threading.Lock` `[third_party/src/minisweagent/models/__init__.py:13-19]()`.

**Global Stats Flow**
```mermaid
sequenceDiagram
    participant Agent
    participant Model as "LitellmModel/AnthropicModel"
    participant GMS as "GLOBAL_MODEL_STATS"

    Agent->>Model: query(messages)
    Model->>Model: _query() (with tenacity retries)
    Model->>GMS: add(cost)
    Note over GMS: Lock & Update _cost, _n_calls
    Note over GMS: Check MSWEA_GLOBAL_COST_LIMIT
    Note over GMS: Check MSWEA_GLOBAL_CALL_LIMIT
    GMS-->>Model: (Raise RuntimeError if exceeded)
    Model-->>Agent: response dict
```

* **Environment Variables**:
    * `MSWEA_GLOBAL_COST_LIMIT`: Maximum dollar amount allowed before the process terminates `[third_party/src/minisweagent/models/__init__.py:20-20]()`.
    * `MSWEA_GLOBAL_CALL_LIMIT`: Maximum number of API calls allowed `[third_party/src/minisweagent/models/__init__.py:21-21]()`.

Sources: `[third_party/src/minisweagent/models/__init__.py:13-42]()`

## Utilities

### Test Models
The `DeterministicModel` is used for internal testing. It is initialized with a list of `outputs` and returns them in sequence `[third_party/src/minisweagent/models/test_models.py:16-28]()`. It supports special command strings within the output:
* `/sleep[seconds]`: Triggers a `time.sleep` call before proceeding to the next index `[third_party/src/minisweagent/models/test_models.py:29-32]()`.
* `/warning[message]`: Logs a warning before proceeding `[third_party/src/minisweagent/models/test_models.py:33-35]()`.

### Model Registry
`LitellmModel` can load custom model definitions from a JSON file via the `litellm_model_registry` config field, which defaults to the `LITELLM_MODEL_REGISTRY_PATH` environment variable `[third_party/src/minisweagent/models/litellm_model.py:23-26]()`. If present, it calls `litellm.utils.register_model` during initialization `[third_party/src/minisweagent/models/litellm_model.py:34-35]()`.

Sources: `[third_party/src/minisweagent/models/test_models.py:1-43]()`, `[third_party/src/minisweagent/models/litellm_model.py:22-35]()`

---

# Page: mini-swe-agent: Memory System (SWE-Bench)

# mini-swe-agent: Memory System (SWE-Bench)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [WebArena/induce_memory.py](WebArena/induce_memory.py)
- [third_party/src/minisweagent/memory/__init__.py](third_party/src/minisweagent/memory/__init__.py)
- [third_party/src/minisweagent/memory/induce_memory.py](third_party/src/minisweagent/memory/induce_memory.py)
- [third_party/src/minisweagent/memory/instruction.py](third_party/src/minisweagent/memory/instruction.py)
- [third_party/src/minisweagent/memory/memory_management.py](third_party/src/minisweagent/memory/memory_management.py)

</details>



The SWE-Bench memory subsystem provides the mechanisms for transforming agent trajectories into reusable "Reasoning Memory," managing the storage and retrieval of these insights, and defining the linguistic structure of the memory items. This system allows the agent to learn from both successful and failed attempts at resolving software engineering issues.

## Memory Induction Pipeline

The induction process is orchestrated by `induce_memory.py`, which converts raw execution logs into structured memory items. The pipeline extracts the agent's internal thought process and actions to create a concise summary of "lessons learned."

### Trajectory Extraction and Formatting
The system parses logs to reconstruct the agent's interaction history. Key functions include:
*   `extract_think_and_action`: Scans log files to pair `browsergym.experiments.loop` INFO messages (thoughts) with subsequent `action:` blocks [third_party/src/minisweagent/memory/induce_memory.py:69-103]().
*   `format_trajectory`: Wraps the extracted thoughts and actions in `<think>` and `<action>` XML-style tags for model consumption [third_party/src/minisweagent/memory/induce_memory.py:105-111]().
*   `get_info`: Retrieves task metadata (intent/query) from the task configuration and combines it with the parsed trajectory and success status [third_party/src/minisweagent/memory/induce_memory.py:147-167]().

### Reward Criteria and Status Assignment
Memory induction is triggered based on a reward signal. The system supports two criteria:
1.  **GT (Ground Truth)**: Uses `cum_reward` from `summary_info.json` [third_party/src/minisweagent/memory/induce_memory.py:175-176]().
2.  **Autoeval**: Uses the reward model (`rm`) score from an LLM-as-a-judge evaluation [third_party/src/minisweagent/memory/induce_memory.py:178-179]().

A reward of `1` is interpreted as success, while other values indicate failure [third_party/src/minisweagent/memory/induce_memory.py:183-186]().

### LLM-Based Induction
The `llm_generate` function sends the formatted trajectory to a model (typically Gemini) using specific system instructions [third_party/src/minisweagent/memory/induce_memory.py:130-145](). Depending on the trajectory status, it uses either `SUCCESSFUL_SI` or `FAILED_SI` to guide the model in extracting at most three generalizable memory items [third_party/src/minisweagent/memory/instruction.py:16-62]().

**Sources:**
*   [third_party/src/minisweagent/memory/induce_memory.py:69-186]()
*   [third_party/src/minisweagent/memory/instruction.py:16-62]()

---

## Memory Management and Retrieval

The `memory_management.py` module handles the embedding, caching, and similarity-based retrieval of memory items. It supports multiple embedding backends to ensure high-quality matching between current tasks and historical experiences.

### Embedding Backends
The system provides two primary methods for vectorizing queries and memory items:
*   **Gemini Embeddings**: Uses `gemini-embedding-001` via Vertex AI/Google GenAI API, typically with a dimensionality of 3072 [third_party/src/minisweagent/memory/memory_management.py:37-50](), [third_party/src/minisweagent/memory/memory_management.py:74-86]().
*   **Qwen Embeddings**: A local alternative using the `Qwen/Qwen3-Embedding-8B` model, which performs average pooling over hidden states [third_party/src/minisweagent/memory/memory_management.py:55-71]().

### Retrieval Flow (`select_memory`)
The `select_memory` function is the main entry point for the agent to find relevant past experiences [third_party/src/minisweagent/memory/memory_management.py:134-166](). It relies on `screening` to compute cosine similarity between the current query embedding and the cached memory embeddings [third_party/src/minisweagent/memory/memory_management.py:168-196]().

### Data Flow: Query to Memory Retrieval
The following diagram illustrates how a task query is processed to retrieve relevant memory items from the JSONL cache.

**Trajectory-to-Memory Data Flow**
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Task Intent (Query)"]
        B["Agent Trajectory (Thoughts/Actions)"]
    end

    subgraph "Code Entity Space: induce_memory.py"
        C["get_info()"]
        D["llm_generate()"]
        E["SUCCESSFUL_SI / FAILED_SI"]
    end

    subgraph "Code Entity Space: memory_management.py"
        F["embed_query_with_gemini()"]
        G["load_cached_embeddings()"]
        H["screening()"]
        I["JSONL Cache (embeddings.jsonl)"]
        J["select_memory()"]
    end

    A --> C
    B --> C
    C --> D
    E --> D
    D -- "Structured Memory Item" --> I
    A --> F
    F --> H
    I --> G
    G --> H
    H --> J
    J -- "Top-N Memories" --> K["Agent Context"]
```
**Sources:**
*   [third_party/src/minisweagent/memory/memory_management.py:37-196]()
*   [third_party/src/minisweagent/memory/induce_memory.py:130-167]()

---

## Memory Schema and Templates

The structure of the Reasoning Memory is strictly defined in `instruction.py`. Each memory item consists of a Title, Description, and Content.

### Memory Item Format
Memory items are generated in Markdown format to ensure they are easily parsable by both the agent and the induction scripts [third_party/src/minisweagent/memory/instruction.py:29-38]().

| Field | Description | Constraints |
| :--- | :--- | :--- |
| **Title** | Short identifier for the insight. | None |
| **Description** | One-sentence summary. | Concise |
| **Content** | Detailed insights for future resolution. | 1-3 sentences |

### Instruction-Aware Search
The system utilizes "detailed instructions" to improve retrieval quality by prefixing queries with task-specific context via `get_detailed_instruct` [third_party/src/minisweagent/memory/memory_management.py:123-124]().

### Memory System Component Interaction
This diagram shows the relationship between the prompt templates, the induction logic, and the storage layer.

**Memory System Architecture**
```mermaid
graph LR
    subgraph "instruction.py"
        SSI["SUCCESSFUL_SI"]
        FSI["FAILED_SI"]
    end

    subgraph "induce_memory.py"
        LM["llm_generate"]
        FT["format_trajectory"]
    end

    subgraph "memory_management.py"
        SM["select_memory"]
        SCR["screening"]
        LCE["load_cached_embeddings"]
        DB[("embeddings.jsonl")]
    end

    SSI --> LM
    FSI --> LM
    FT --> LM
    LM -- "New Memory Item" --> DB
    SM --> SCR
    SCR --> LCE
    LCE --> DB
```

**Sources:**
*   [third_party/src/minisweagent/memory/instruction.py:16-62]()
*   [third_party/src/minisweagent/memory/memory_management.py:89-124]()
*   [third_party/src/minisweagent/memory/induce_memory.py:105-145]()

---

# Page: mini-swe-agent: Run Entrypoints & CLI

# mini-swe-agent: Run Entrypoints & CLI

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [third_party/src/minisweagent/__init__.py](third_party/src/minisweagent/__init__.py)
- [third_party/src/minisweagent/__main__.py](third_party/src/minisweagent/__main__.py)

</details>



This page documents the execution layer of the `mini-swe-agent` framework. It covers the command-line interface (CLI) dispatching, batch execution logic for SWE-bench, single-instance utilities, and trajectory inspection tools.

## Command Dispatcher: mini-extra

The `mini-extra` script serves as the central entry point for specialized agent tasks. It uses a dynamic subcommand routing system to delegate execution to specific modules.

### Subcommand Routing
The dispatcher maps aliases to internal module paths [third_party/src/minisweagent/run/extra/config.py:9-14](). When a command like `mini-extra gh` is invoked, the `main` function imports the corresponding module and passes the remaining arguments to its `typer` application [third_party/src/minisweagent/run/mini_extra.py:36-38]().

| Alias | Module Path | Description |
| :--- | :--- | :--- |
| `config` | `minisweagent.run.extra.config` | Global configuration management |
| `inspect`, `i`, `inspector` | `minisweagent.run.inspector` | Trajectory browsing TUI |
| `github-issue`, `gh` | `minisweagent.run.github_issue` | GitHub issue repair |
| `swebench` | `minisweagent.run.extra.swebench` | Batch SWE-bench evaluation |
| `swebench-single` | `minisweagent.run.extra.swebench_single` | Single-instance SWE-bench evaluation |

### Global Configuration Utility
The `config.py` module manages the `.env` file located at `global_config_file` [third_party/src/minisweagent/run/extra/config.py:17-24]().
*   **`setup()`**: An interactive wizard for setting `MSWEA_MODEL_NAME` and API keys [third_party/src/minisweagent/run/extra/config.py:57-81]().
*   **`set/unset/edit`**: Commands to manually modify the global configuration [third_party/src/minisweagent/run/extra/config.py:84-110]().

**Sources:** [third_party/src/minisweagent/run/mini_extra.py:1-45](), [third_party/src/minisweagent/run/extra/config.py:1-113]()

---

## SWE-bench Batch Execution

The `swebench.py` script handles large-scale evaluation across SWE-bench datasets (Lite, Verified, etc.) using parallel execution.

### Parallelism and Progress Tracking
Batch execution is orchestrated using a `ThreadPoolExecutor` [third_party/src/minisweagent/run/extra/swebench.py:21](). To manage the UI during parallel runs, the system uses:
1.  **`ProgressTrackingAgent`**: A subclass of `DefaultAgent` that updates a progress manager after every `step()` [third_party/src/minisweagent/run/extra/swebench.py:76-89]().
2.  **`RunBatchProgressManager`**: A `rich`-based UI that renders an overall progress bar, individual task spinners, and an exit status table [third_party/src/minisweagent/run/extra/utils/batch_progress.py:36-82]().

### Environment and Image Naming
For SWE-bench, the agent must run in a specific Docker environment corresponding to the instance.
*   **`get_swebench_docker_image_name`**: Generates a compatible image string (e.g., `swebench/sweb.eval.x86_64.django_1776_12345:latest`) [third_party/src/minisweagent/run/extra/swebench.py:92-100]().
*   **`get_sb_environment`**: Initializes the `Environment` (Docker or Singularity) and executes optional `env_startup_command` templates [third_party/src/minisweagent/run/extra/swebench.py:103-117]().

### Data Flow: Predictions and Trajectories
As instances complete, results are persisted in two ways:
*   **`preds.json`**: A summary file containing the `model_patch` for each `instance_id`, protected by `_OUTPUT_FILE_LOCK` to prevent corruption during parallel writes [third_party/src/minisweagent/run/extra/swebench.py:120-131]().
*   **Trajectory Files**: Detailed `.traj.json` logs saved via `save_traj` [third_party/src/minisweagent/run/utils/save.py:22-77]().

**SWE-bench Batch Execution Flow**
```mermaid
graph TD
    subgraph "CLI Layer"
        A["swebench.py: main()"] --> B["load_dataset()"]
    end
    subgraph "Execution Layer"
        B --> C["ThreadPoolExecutor"]
        C --> D["process_instance()"]
        D --> E["get_sb_environment()"]
        D --> F["ProgressTrackingAgent"]
    end
    subgraph "State Management"
        F --> G["RunBatchProgressManager"]
        D --> H["update_preds_file()"]
        H --> I["preds.json"]
        D --> J["save_traj()"]
    end
```
**Sources:** [third_party/src/minisweagent/run/extra/swebench.py:1-140](), [third_party/src/minisweagent/run/extra/utils/batch_progress.py:1-179](), [third_party/src/minisweagent/run/utils/save.py:1-77]()

---

## Interactive Entrypoints

### mini.py (The Standard CLI)
The `mini` command is the primary interface for local environment tasks. It is also the default entrypoint when running the package via `python -m minisweagent` [third_party/src/minisweagent/__main__.py:1-8]().
*   **UI Modes**: Supports a simple REPL or a "visual" mode using `TextualAgent` [third_party/src/minisweagent/run/mini.py:84-88]().
*   **History**: Uses `PromptSession` with `FileHistory` to allow searching through previous tasks via `Ctrl+R` [third_party/src/minisweagent/run/mini.py:32-73]().
*   **Execution**: Connects a `LocalEnvironment` to the selected agent class [third_party/src/minisweagent/run/mini.py:81-88]().

### github_issue.py
A specialized script for resolving issues directly from a URL.
1.  **`fetch_github_issue`**: Uses the GitHub API to retrieve the issue title and body [third_party/src/minisweagent/run/github_issue.py:22-37]().
2.  **Setup**: Clones the target repository into the agent's `/testbed` directory within a `DockerEnvironment` [third_party/src/minisweagent/run/github_issue.py:57-67]().

**Sources:** [third_party/src/minisweagent/run/mini.py:1-103](), [third_party/src/minisweagent/run/github_issue.py:1-81](), [third_party/src/minisweagent/__main__.py:1-8]()

---

## Trajectory Inspector

The `inspector.py` module provides a `Textual`-based TUI for post-mortem analysis of agent runs.

### Implementation Details
*   **`TrajectoryInspector` Class**: An `App` that manages state for the current trajectory file and the current step within that trajectory [third_party/src/minisweagent/run/inspector.py:26-54]().
*   **Navigation**: Bindings for moving between steps (`left`/`right`) and between different trajectory files (`H`/`L`) [third_party/src/minisweagent/run/inspector.py:27-37]().
*   **Content Rendering**: Uses `_messages_to_steps` to group raw LLM messages into logical agent steps, displaying the role (e.g., "MINI-SWE-AGENT") and the content [third_party/src/minisweagent/run/inspector.py:136-161]().

**Inspector Data Mapping**
```mermaid
graph LR
    subgraph "Disk Space"
        T1[".traj.json file"]
    end
    subgraph "Inspector Entity Space"
        T1 --> L["_load_current_trajectory()"]
        L --> M["self.messages (raw list)"]
        M --> S["_messages_to_steps()"]
        S --> ST["self.steps (grouped)"]
        ST --> U["update_content()"]
        U --> V["Vertical Container"]
    end
```
**Sources:** [third_party/src/minisweagent/run/inspector.py:1-191]()

---

## Utilities

### Trajectory Persistence (`save.py`)
The `save_traj` function standardizes how agent runs are recorded. It captures:
*   **Metadata**: Version, exit status, and submission result [third_party/src/minisweagent/run/utils/save.py:45-57]().
*   **Stats**: Instance cost and total API calls from the model [third_party/src/minisweagent/run/utils/save.py:59-61]().
*   **Config Snapshots**: Serialized versions of the `AgentConfig`, `ModelConfig`, and `EnvironmentConfig` used for the run [third_party/src/minisweagent/run/utils/save.py:62-69]().

### Protocols and Global Settings
The core package defines `Protocol` classes for `Agent`, `Model`, and `Environment` to ensure consistent interfaces across different entrypoints [third_party/src/minisweagent/__init__.py:41-72](). It also manages `global_config_dir` and `global_config_file` paths for cross-session persistence [third_party/src/minisweagent/__init__.py:25-27]().

### Hello World
A minimal example (`hello_world.py`) demonstrates the instantiation of a `DefaultAgent` with a `LitellmModel` and `LocalEnvironment` for quick testing [third_party/src/minisweagent/run/hello_world.py:15-32]().

**Sources:** [third_party/src/minisweagent/run/utils/save.py:1-77](), [third_party/src/minisweagent/run/hello_world.py:1-37](), [third_party/src/minisweagent/__init__.py:1-83]()

---

# Page: mini-swe-agent: Configuration System

# mini-swe-agent: Configuration System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [third_party/src/minisweagent/config/README.md](third_party/src/minisweagent/config/README.md)
- [third_party/src/minisweagent/config/__init__.py](third_party/src/minisweagent/config/__init__.py)
- [third_party/src/minisweagent/config/default.yaml](third_party/src/minisweagent/config/default.yaml)
- [third_party/src/minisweagent/config/extra/__init__.py](third_party/src/minisweagent/config/extra/__init__.py)
- [third_party/src/minisweagent/config/extra/swebench.yaml](third_party/src/minisweagent/config/extra/swebench.yaml)
- [third_party/src/minisweagent/config/extra/swebench_roulette.yaml](third_party/src/minisweagent/config/extra/swebench_roulette.yaml)
- [third_party/src/minisweagent/config/github_issue.yaml](third_party/src/minisweagent/config/github_issue.yaml)
- [third_party/src/minisweagent/config/mini.tcss](third_party/src/minisweagent/config/mini.tcss)
- [third_party/src/minisweagent/config/mini.yaml](third_party/src/minisweagent/config/mini.yaml)
- [third_party/src/minisweagent/config/mini_no_temp.yaml](third_party/src/minisweagent/config/mini_no_temp.yaml)

</details>



The `mini-swe-agent` configuration system is a YAML-based framework designed to decouple agent behavior, environment settings, and model parameters from the core execution logic. It allows for the composition of `AgentConfig`, `ModelConfig`, and `EnvironmentConfig` objects through a hierarchical loading mechanism that supports both built-in defaults and user-defined overrides.

## Configuration Loader

The configuration system is managed by the `minisweagent.config` module. It provides a centralized utility to locate and resolve YAML configuration files across multiple search paths.

### get_config_path
The `get_config_path` function is the primary entry point for resolving configuration specifications [third_party/src/minisweagent/config/__init__.py:9-24](). It automatically appends the `.yaml` suffix if missing [third_party/src/minisweagent/config/__init__.py:12-13]() and searches for files in the following order of priority:
1. The literal path provided in `config_spec` [third_party/src/minisweagent/config/__init__.py:15]().
2. A directory specified by the `MSWEA_CONFIG_DIR` environment variable [third_party/src/minisweagent/config/__init__.py:16]().
3. The built-in configuration directory `builtin_config_dir` [third_party/src/minisweagent/config/__init__.py:17]().
4. The `extra/` subdirectory within the built-in configuration directory [third_party/src/minisweagent/config/__init__.py:18]().

### Data Flow: Configuration Resolution
The following diagram illustrates how a configuration string is resolved to a physical file path and subsequently loaded into the agent components.

**Configuration Loading Pipeline**
```mermaid
graph TD
    "CLI_Argument" -- "config_spec" --> "get_config_path()"
    "get_config_path()" -- "Check" --> "Local_Path"
    "get_config_path()" -- "Check" --> "MSWEA_CONFIG_DIR"
    "get_config_path()" -- "Check" --> "builtin_config_dir"
    "get_config_path()" -- "Check" --> "builtin_config_dir/extra"
    "builtin_config_dir" -- "Found" --> "YAML_File"
    "YAML_File" -- "Parse" --> "AgentConfig"
    "YAML_File" -- "Parse" --> "EnvironmentConfig"
    "YAML_File" -- "Parse" --> "ModelConfig"
    "AgentConfig" --> "DefaultAgent"
```
**Sources:** [third_party/src/minisweagent/config/__init__.py:9-24](), [third_party/src/minisweagent/config/README.md:1-11]()

## Core Configuration Files

The system includes several pre-defined YAML files tailored for different execution modes and benchmarks.

| File Name | Purpose | Key Characteristics |
| :--- | :--- | :--- |
| `default.yaml` | Base configuration for standard agents. | Sets `temperature: 0.0` and basic shell env [third_party/src/minisweagent/config/default.yaml:1-157](). |
| `mini.yaml` | Default for interactive TUI and CLI. | Includes `cost_limit: 3.0` and `mode: confirm` [third_party/src/minisweagent/config/mini.yaml:146-147](). |
| `mini_no_temp.yaml` | Variation of `mini.yaml`. | Identical but removes the explicit `temperature: 0.0` setting [third_party/src/minisweagent/config/mini_no_temp.yaml:1-158](). |
| `github_issue.yaml` | Config for GitHub-based tasks. | Uses `python:3.11` image and specific `instance_template` [third_party/src/minisweagent/config/github_issue.yaml:20-135](). |
| `swebench.yaml` | Batch SWE-Bench execution. | Optimized for `/testbed` and contains critical requirements for bash blocks [third_party/src/minisweagent/config/extra/swebench.yaml:39-81](). |
| `swebench_roulette.yaml` | Load-balanced SWE-Bench. | Supports dynamic `working_dir` variables [third_party/src/minisweagent/config/extra/swebench_roulette.yaml:39](). |

**Sources:** [third_party/src/minisweagent/config/README.md:3-10](), [third_party/src/minisweagent/config/mini.yaml:1-158](), [third_party/src/minisweagent/config/extra/swebench.yaml:1-196](), [third_party/src/minisweagent/config/github_issue.yaml:1-146]()

## Configuration Structure

Each YAML file is structured into three primary sections that map to internal dataclasses.

### 1. Agent Configuration (`agent`)
Defines the templates used for prompting and the operational constraints.
*   **system_template**: The high-level persona and formatting rules. It requires exactly ONE bash code block and a `THOUGHT` section [third_party/src/minisweagent/config/default.yaml:2-17]().
*   **instance_template**: The task-specific prompt that injects the issue description via `{{task}}` and provides a recommended workflow [third_party/src/minisweagent/config/default.yaml:18-45]().
*   **action_observation_template**: Defines how shell outputs are returned. It includes logic to elide output if it exceeds 10,000 characters [third_party/src/minisweagent/config/default.yaml:104-128]().
*   **format_error_template**: The prompt sent to the model when it fails to produce a valid bash block, reminding it of the triple backtick requirement [third_party/src/minisweagent/config/default.yaml:129-144]().

### 2. Environment Configuration (`environment`)
Sets up the execution context for the shell.
*   **env**: A dictionary of environment variables. Common defaults include `PAGER: cat`, `MANPAGER: cat`, and `PIP_PROGRESS_BAR: 'off'` to ensure non-interactive, parseable output [third_party/src/minisweagent/config/default.yaml:148-153]().
*   **image**: Specifies the Docker image to use for the environment (e.g., `python:3.11`) [third_party/src/minisweagent/config/github_issue.yaml:135]().
*   **cwd**: Sets the initial working directory (e.g., `/testbed`) [third_party/src/minisweagent/config/github_issue.yaml:136]().

### 3. Model Configuration (`model`)
Parameters passed to the LLM backend.
*   **model_kwargs**: Includes `temperature` and `drop_params: true` (to ensure compatibility by removing unsupported parameters before API calls) [third_party/src/minisweagent/config/default.yaml:155-157]().

**Sources:** [third_party/src/minisweagent/config/default.yaml:1-157](), [third_party/src/minisweagent/config/mini.yaml:1-158](), [third_party/src/minisweagent/config/github_issue.yaml:134-146]()

## TUI Styling (mini.tcss)

For the interactive Textual-based TUI (`mini -v`), the configuration system includes a Textual CSS (`.tcss`) file. This file defines the visual layout and component styling.

**Key UI Components defined in `mini.tcss`:**
*   **Screen Layout**: Uses a grid with three rows: `auto`, `1fr`, and `auto` [third_party/src/minisweagent/config/mini.tcss:1-5]().
*   **.message-container**: Styled blocks with `$surface` background for displaying LLM `THOUGHT` sections and shell outputs [third_party/src/minisweagent/config/mini.tcss:49-55]().
*   **.smart-input-container**: Area for user input with a maximum height of 20 lines [third_party/src/minisweagent/config/mini.tcss:23-34]().
*   **Header.running**: A visual indicator with an `$error` (red) background when the agent is actively processing [third_party/src/minisweagent/config/mini.tcss:73-75]().

**Sources:** [third_party/src/minisweagent/config/mini.tcss:1-86]()

## Entity Mapping: Config to Code

The YAML structure maps directly to the initialization of Python objects within the agent and environment layers.

**Configuration Entity Mapping**
```mermaid
classDiagram
    class YAML_File {
        +agent_section
        +environment_section
        +model_section
    }
    class AgentConfig {
        +system_template
        +instance_template
        +action_observation_template
        +format_error_template
        +step_limit
        +cost_limit
    }
    class EnvironmentConfig {
        +env_vars
        +image_name
        +work_dir
    }
    class ModelConfig {
        +temperature
        +drop_params
    }

    YAML_File --> AgentConfig : "Parses 'agent'"
    YAML_File --> EnvironmentConfig : "Parses 'environment'"
    YAML_File --> ModelConfig : "Parses 'model'"

    AgentConfig --* "DefaultAgent" : "Controls Prompts & Limits"
    EnvironmentConfig --* "DockerEnvironment" : "Configures Container Context"
    ModelConfig --* "LitellmModel" : "Sets LLM Hyperparameters"
```
**Sources:** [third_party/src/minisweagent/config/default.yaml:1-157](), [third_party/src/minisweagent/config/mini.yaml:1-158](), [third_party/src/minisweagent/config/__init__.py:1-27]()

---

# Page: Prompt Engineering Reference

# Prompt Engineering Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [WebArena/induce_memory.py](WebArena/induce_memory.py)
- [WebArena/prompts/autoeval_prompts.py](WebArena/prompts/autoeval_prompts.py)
- [WebArena/prompts/memory_instruction.py](WebArena/prompts/memory_instruction.py)
- [third_party/src/minisweagent/memory/induce_memory.py](third_party/src/minisweagent/memory/induce_memory.py)
- [third_party/src/minisweagent/memory/instruction.py](third_party/src/minisweagent/memory/instruction.py)

</details>



This page provides a consolidated reference for the prompt templates used throughout ReasoningBank. These templates drive the core "Self-Evolving" loop by defining how trajectories are evaluated, how memories are induced from those evaluations, and how agents interact with the environment.

The prompting system is divided into three primary categories:
1.  **Memory Induction**: Prompts used to transform raw trajectories into structured reasoning insights.
2.  **Automated Evaluation**: Prompts used by the LLM-as-a-judge to determine task success/failure.
3.  **Agent Interaction**: Legacy and modern templates for structuring agent observations and actions.

### Prompt System Architecture

The following diagrams illustrate how different prompt entities interact within the ReasoningBank pipeline to bridge the gap between execution data and structured knowledge.

**Memory Loop Prompt Flow**
```mermaid
graph TD
    subgraph "Execution Phase"
        A["Agent (Legacy/Default)"] -- "Uses" --> B["PromptTemplate"]
    end

    subgraph "Evaluation Phase"
        C["Trajectory Log"] --> D["build_text_eval_prompt"]
        C --> E["build_vision_eval_prompt"]
        D & E --> F["LLM Evaluator"]
    end

    subgraph "Induction Phase"
        F -- "Success" --> G["SUCCESSFUL_SI"]
        F -- "Failure" --> H["FAILED_SI"]
        F -- "Multiple Runs" --> I["PARALLEL_SI / PARALLEL_AWM_SI"]
        G & H & I --> J["Memory Item (.jsonl)"]
    end

    J -- "Retrieval via select_memory" --> A
```
Sources: [WebArena/prompts/autoeval_prompts.py:110-143](), [WebArena/prompts/memory_instruction.py:15-130](), [third_party/src/minisweagent/memory/induce_memory.py:26-32]()

**Code Entity Mapping: Induction Logic**
```mermaid
graph LR
    subgraph "Natural Language Prompts"
        S1["SUCCESSFUL_SI"]
        F1["FAILED_SI"]
        A1["AWM_INSTRUCTION"]
    end

    subgraph "Code Entities"
        I1["induce_memory.py"]
        L1["llm_client.one_step_chat"]
        E1["extract_think_and_action"]
    end

    I1 --> E1
    E1 -- "Formats Trajectory" --> L1
    S1 & F1 & A1 -- "Passed as system_msg" --> L1
```
Sources: [WebArena/induce_memory.py:25-47](), [WebArena/induce_memory.py:160-175](), [third_party/src/minisweagent/memory/induce_memory.py:69-111]()

---

### Memory Induction Prompts

Memory induction is the process of extracting generalizable insights from agent trajectories. The system uses different templates depending on the outcome of the task and whether it is analyzing a single trajectory or a batch of trajectories (scaling).

*   **Single Trajectory Reflection**: Uses `SUCCESSFUL_SI` to extract "how-to" insights and `FAILED_SI` to derive "preventative" strategies [WebArena/prompts/memory_instruction.py:15-61]().
*   **Self-Contrast Reasoning**: `PARALLEL_SI` is used when multiple trajectories for the same task are available, allowing the model to compare successful vs. failed paths to identify critical decision points [WebArena/prompts/memory_instruction.py:63-90]().
*   **Action Workflow Modeling (AWM)**: `PARALLEL_AWM_SI` and `AWM_INSTRUCTION` focus on extracting reusable sub-routines (e.g., "Find all orders") rather than high-level reasoning [WebArena/prompts/memory_instruction.py:92-147]().
*   **Runtime Verification**: `SEQUENTIAL_PROMPT` is used during test-time scaling to force the agent to re-examine its own trajectory and correct inconsistencies [WebArena/prompts/memory_instruction.py:132-137]().
*   **SWE-Bench Variants**: The coding domain uses tailored versions of `SUCCESSFUL_SI` and `FAILED_SI` that focus on repository-level issue resolution [third_party/src/minisweagent/memory/instruction.py:16-62]().

For details on the specific Markdown output formats and induction logic, see [Memory Induction Prompts](#4.1).

**Sources**: [WebArena/prompts/memory_instruction.py:15-147](), [third_party/src/minisweagent/memory/instruction.py:16-62](), [WebArena/induce_memory.py:159-175]()

---

### Automated Evaluation Prompts

The autoeval system replaces manual labeling by using an LLM to judge the final state of a trajectory. It categorizes tasks into three types: **Information seeking**, **Site navigation**, and **Content modification** [WebArena/prompts/autoeval_prompts.py:115-118]().

The evaluation prompts are designed to output a three-tier status schema:
*   `task-possible-bot-success`: The goal was met.
*   `task-possible-bot-fail`: The goal was not met, but was achievable.
*   `task-impossible`: The environment or query prevented success (e.g., product out of stock) [WebArena/prompts/autoeval_prompts.py:47-50]().

Key functions include:
*   `build_text_eval_prompt`: Evaluates based on AXTree/DOM text and action history [WebArena/prompts/autoeval_prompts.py:110-138]().
*   `build_vision_eval_prompt`: Evaluates using screenshots and visual context [WebArena/prompts/autoeval_prompts.py:141-145]().
*   `build_naive_last_frame_eval_prompt`: A simplified evaluator that only looks at the final state [WebArena/prompts/autoeval_prompts.py:30-57]().
*   `extract_content`: A utility to parse specific tags like "Info:" from evaluator responses [WebArena/prompts/autoeval_prompts.py:90-107]().

For details on the evaluation logic and the task categories, see [Automated Evaluation Prompts](#4.2).

**Sources**: [WebArena/prompts/autoeval_prompts.py:30-145]()

---

### Legacy Agent Prompt Templates

The legacy WebArena agents use a structured `PromptTemplate` class to manage chat-based interactions across different models. This system ensures that `SystemMessage`, `HumanMessage`, and `AIMessage` objects are formatted correctly for specific model requirements (e.g., StarChat's `<|system|>` tokens).

**Legacy Template Mapping**
| Model Prefix | Template Type | Syntax Example |
| :--- | :--- | :--- |
| `starcoder` | `STARCHAT_PROMPT_TEMPLATE` | `<|user|>\n{input}<|end|>` |
| `starchat` | `STARCHAT_PROMPT_TEMPLATE` | `<|assistant|>\n{input}<|end|>` |

The `PromptTemplate.construct_prompt` method handles the concatenation of message history and ensures the `prompt_end` string (e.g., `<|assistant|>`) is appended to trigger the model's response.

**Sources**: [WebArena/agents/legacy/utils/prompt_templates.py:27-102]()

---

# Page: Memory Induction Prompts

# Memory Induction Prompts

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [WebArena/induce_memory.py](WebArena/induce_memory.py)
- [WebArena/induce_scaling.py](WebArena/induce_scaling.py)
- [WebArena/prompts/memory_instruction.py](WebArena/prompts/memory_instruction.py)
- [third_party/src/minisweagent/memory/induce_memory.py](third_party/src/minisweagent/memory/induce_memory.py)
- [third_party/src/minisweagent/memory/instruction.py](third_party/src/minisweagent/memory/instruction.py)

</details>



The Memory Induction Prompt system is the core mechanism by which ReasoningBank transforms raw execution trajectories (logs of thoughts, actions, and observations) into structured, generalizable knowledge. These prompts guide LLMs to perform self-reflection, self-contrast, and workflow modeling to populate the Reasoning Memory.

## Single-Trajectory Reflection

The most basic form of memory induction occurs after a single task attempt. Depending on the outcome of the task (as determined by the automated evaluation system), one of two prompt templates is used to extract insights. In the WebArena domain, `induce_memory.py` uses the `args.criteria` (either `gt` for ground truth or `autoeval`) to determine the task status and select the appropriate prompt [WebArena/induce_memory.py:124-136]().

### SUCCESSFUL_SI
Used when an agent successfully completes a task. It directs the model to identify the specific reasoning patterns or action sequences that led to success.

*   **Constraint:** Maximum of 3 memory items per trajectory [WebArena/prompts/memory_instruction.py:24-24]().
*   **Focus:** Why the trajectory was successful and how to replicate that success in similar future tasks [third_party/src/minisweagent/memory/instruction.py:23-25]().

### FAILED_SI
Used when an agent fails a task. It directs the model to perform post-mortem analysis to identify the root cause of failure.

*   **Constraint:** Maximum of 3 memory items per trajectory [WebArena/prompts/memory_instruction.py:48-48]().
*   **Focus:** Lessons learned and preventative strategies to avoid similar failures in the future [third_party/src/minisweagent/memory/instruction.py:47-48]().

### Memory Item Format
Both single-trajectory prompts enforce a strict Markdown output format to ensure compatibility with the memory parsing logic:

| Field | Description |
| :--- | :--- |
| `Title` | A concise name for the insight. |
| `Description` | A one-sentence summary describing when or when NOT to use the memory item. |
| `Content` | 1-3 sentences describing the insights learned to successfully accomplish similar tasks in the future. |

**Sources:** [WebArena/prompts/memory_instruction.py:15-61](), [third_party/src/minisweagent/memory/instruction.py:16-62](), [WebArena/induce_memory.py:159-166]()

---

## Multi-Trajectory & Scaling Prompts

For test-time scaling and complex task analysis, ReasoningBank uses prompts that handle multiple trajectories simultaneously. This is orchestrated by `induce_scaling.py`, which aggregates trajectories from multiple samples of the same task [WebArena/induce_scaling.py:168-191]().

### PARALLEL_SI (Self-Contrast)
This prompt provides the LLM with a user query and multiple trajectories. The model identifies patterns that consistently lead to success and distinguishes them from inefficiencies or mistakes found in failed attempts [WebArena/prompts/memory_instruction.py:63-73]().

*   **Constraint:** Maximum of 5 memory items across all trajectories [WebArena/prompts/memory_instruction.py:76-76]().
*   **Key Logic:** "Think first: Why did some trajectories succeed while others failed?" [WebArena/prompts/memory_instruction.py:75-75]().

### Action Workflow Modeling (AWM)
AWM prompts focus on extracting reusable sub-routines (sequences of actions) rather than high-level strategic insights.

*   **PARALLEL_AWM_SI:** Extracts common workflows from multiple trajectories. Each workflow must have at least 2 steps (think/action pairs) [WebArena/prompts/memory_instruction.py:92-107]().
*   **AWM_INSTRUCTION:** A specialized prompt for generating workflows where repetitive subsets of actions across multiple tasks are extracted as sub-routines [WebArena/prompts/memory_instruction.py:144-148]().

**Sources:** [WebArena/prompts/memory_instruction.py:63-148](), [WebArena/induce_scaling.py:193-196]()

---

## Runtime Verification Prompts

These prompts are used during the inference loop (test-time) rather than the induction loop (training-time) to allow the agent to self-correct before committing to a final answer.

### SEQUENTIAL_PROMPT
Forces the agent to re-examine its previous trajectory and reasoning steps. It specifically asks the agent to check if it used the correct elements and if the response addresses the user query [WebArena/prompts/memory_instruction.py:132-136]().

### SEQUENTIAL_FOLLOWING_PROMPT
A shorter follow-up prompt used to maintain the agent's focus on the `<action></action>` format during multi-step verification [WebArena/prompts/memory_instruction.py:139-142]().

**Sources:** [WebArena/prompts/memory_instruction.py:132-143]()

---

## Data Flow: From Trajectory to Memory

The following diagram illustrates how raw trajectory data (extracted from `step_*.pkl.gz` files or `experiment.log`) is processed by the induction prompts to become structured memory items.

### Induction Pipeline Flow
```mermaid
graph TD
    subgraph "Execution Space"
        T1["Trajectory (Success)"]
        T2["Trajectory (Failure)"]
        T3["Trajectory (Mixed)"]
    end

    subgraph "Induction Engine (induce_memory.py / induce_scaling.py)"
        SSI["SUCCESSFUL_SI Prompt"]
        FSI["FAILED_SI Prompt"]
        PSI["PARALLEL_SI Prompt"]
        AWM["AWM_INSTRUCTION Prompt"]
    end

    subgraph "Memory Store"
        MI["Memory Item (Title/Desc/Content)"]
        WF["Workflow (think/action pairs)"]
    end

    T1 --> SSI
    T2 --> FSI
    T3 --> PSI
    T1 --> AWM
    
    SSI --> MI
    FSI --> MI
    PSI --> MI
    AWM --> WF
```
**Sources:** [WebArena/prompts/memory_instruction.py:15-107](), [WebArena/induce_memory.py:159-170](), [WebArena/induce_scaling.py:193-196]()

---

## Code Entity Mapping

This diagram bridges the natural language prompt definitions to the specific code entities that utilize them within the induction pipelines and runtime agents.

### Prompt Usage Mapping
```mermaid
graph LR
    subgraph "WebArena/prompts/memory_instruction.py"
        S_SI["SUCCESSFUL_SI"]
        F_SI["FAILED_SI"]
        P_SI["PARALLEL_SI"]
        P_AWM["PARALLEL_AWM_SI"]
        SEQ["SEQUENTIAL_PROMPT"]
    end

    subgraph "WebArena Logic"
        IM_WA["induce_memory.py"]
        IS_WA["induce_scaling.py"]
    end

    subgraph "mini-swe-agent Logic"
        IM_SWE["memory/induce_memory.py"]
    end

    S_SI --> IM_WA
    F_SI --> IM_WA
    S_SI --> IM_SWE
    F_SI --> IM_SWE
    P_SI --> IS_WA
    P_AWM --> IS_WA
    
    IM_WA -- "Writes to" --> WA_JSONL[".jsonl memory file"]
    IM_SWE -- "Writes to" --> SWE_JSONL[".jsonl memory file"]
```
**Sources:** [WebArena/prompts/memory_instruction.py:15-136](), [WebArena/induce_memory.py:25-25](), [WebArena/induce_scaling.py:29-29](), [third_party/src/minisweagent/memory/induce_memory.py:32-32]()

---

# Page: Automated Evaluation Prompts

# Automated Evaluation Prompts

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.python-version](.python-version)
- [WebArena/autoeval/evaluator.py](WebArena/autoeval/evaluator.py)
- [WebArena/autoeval/prompts.py](WebArena/autoeval/prompts.py)
- [WebArena/prompts/autoeval_prompts.py](WebArena/prompts/autoeval_prompts.py)
- [WebArena/reeval_memevol_prompt.py](WebArena/reeval_memevol_prompt.py)

</details>



The Automated Evaluation (autoeval) system in ReasoningBank provides a framework for using LLMs as judges to determine the success or failure of an agent's trajectory. This system replaces or augments hard-coded environment rewards with semantic evaluation of the agent's actions, final state, and response against the user's original intent.

## System Overview

The evaluation logic is centered in `WebArena/autoeval/evaluator.py` and supported by a library of prompt templates in `WebArena/prompts/autoeval_prompts.py` (and its duplicate `WebArena/autoeval/prompts.py`). The system supports both text-based evaluation (using accessibility tree captions) and vision-based evaluation (using screenshots).

### Data Flow and Code Entity Space

The following diagram illustrates how the evaluation request flows from raw trajectory data through the `Evaluator` class to the specific prompt builders and LLM clients.

**Evaluation Data Flow**
```mermaid
graph TD
    subgraph "Trajectory Data"
        T["Trajectory Info (dict)"]
    end

    subgraph "Code Entity Space: Evaluator Logic"
        E["Evaluator.__call__"]
        ET["Evaluator.eval_text"]
        EV["Evaluator.eval_vision"]
    end

    subgraph "Code Entity Space: Prompt Builders"
        BTP["build_text_eval_prompt"]
        BVP["build_vision_eval_prompt"]
        BNL["build_naive_last_frame_eval_prompt"]
        BNM["build_naive_multi_frame_eval_prompt"]
    end

    T --> E
    E -- "version='text'" --> ET
    E -- "version='vision'" --> EV
    
    ET --> BTP
    EV --> BVP
    
    BTP -- "Returns (Prompt, SysMsg)" --> ET
    BVP -- "Returns (Prompt, SysMsg)" --> EV

    ET --> LC["LLM Client (one_step_chat)"]
    EV --> LC
    
    LC -- "Raw String" --> EC["extract_content"]
    EC --> RES["Evaluation Result (Status/Thoughts)"]
```
**Sources**: [WebArena/autoeval/evaluator.py:26-34](), [WebArena/autoeval/evaluator.py:70-98](), [WebArena/autoeval/evaluator.py:100-119]()

---

## Task Categories

The autoeval system classifies WebArena tasks into three distinct categories to refine the success criteria for the LLM judge [WebArena/prompts/autoeval_prompts.py:115-118]():

| Category | Description | Success Criteria |
| :--- | :--- | :--- |
| **Information Seeking** | User wants specific info (e.g., product reviews, map routes). | Response must contain the info or state unavailability. Failure if error content is returned [WebArena/prompts/autoeval_prompts.py:116](). |
| **Site Navigation** | User wants to reach a specific page or URL. | Determined by action history and final webpage state; bot response is secondary [WebArena/prompts/autoeval_prompts.py:117](). |
| **Content Modification** | User wants to change data (e.g., post a comment, change settings). | Determined by action history and final state confirming the change [WebArena/prompts/autoeval_prompts.py:118](). |

**Sources**: [WebArena/prompts/autoeval_prompts.py:110-125](), [WebArena/autoeval/prompts.py:111-126]()

---

## Status Schemas

The system utilizes two different status schemas depending on the prompt version used.

### Three-Tier Schema (Naive Prompts)
Used by `build_naive_last_frame_eval_prompt` and `build_naive_multi_frame_eval_prompt`.
*   **`task-possible-bot-success`**: The bot successfully executed the task [WebArena/prompts/autoeval_prompts.py:48]().
*   **`task-possible-bot-fail`**: The bot failed to complete a feasible task [WebArena/prompts/autoeval_prompts.py:49]().
*   **`task-impossible`**: The task cannot be completed due to environment constraints (e.g., buying a non-existent product) [WebArena/prompts/autoeval_prompts.py:50]().

### Binary Schema (Expert Prompts)
Used by `build_text_eval_prompt` and `build_vision_eval_prompt`.
*   **`success`**: Task completed according to category-specific rules [WebArena/prompts/autoeval_prompts.py:131]().
*   **`failure`**: Task not completed [WebArena/prompts/autoeval_prompts.py:131]().

**Sources**: [WebArena/prompts/autoeval_prompts.py:47-56](), [WebArena/prompts/autoeval_prompts.py:128-132]()

---

## Key Prompt Builders

### 1. Naive Evaluation
These prompts provide the LLM with captions and responses without an explicit "Expert" persona.
*   **`build_naive_last_frame_eval_prompt`**: Evaluates based only on the final observation caption and the bot's response [WebArena/prompts/autoeval_prompts.py:30-57]().
*   **`build_naive_multi_frame_eval_prompt`**: Provides the last three observation captions to give the judge temporal context of the agent's progress [WebArena/prompts/autoeval_prompts.py:60-87]().

### 2. Expert Evaluation
These prompts assign an "Expert" persona and include detailed action histories.
*   **`build_text_eval_prompt`**: Uses the full action history and the final accessibility tree (caption) of the webpage. It combines the last 5 captions to avoid false negatives on multi-page tasks [WebArena/autoeval/evaluator.py:84-92]().
*   **`build_vision_eval_prompt`**: Designed for multimodal models. It accepts the user intent, response, and action history, and is paired with the final screenshot [WebArena/autoeval/evaluator.py:105-112]().

**Sources**: [WebArena/prompts/autoeval_prompts.py:30-155](), [WebArena/autoeval/evaluator.py:83-112]()

---

## Parsing and Extraction

The system uses a standardized parsing utility to convert LLM text output into structured data.

### `extract_content`
This function parses the raw LLM response by looking for specific tags (e.g., `Status:` or `Thoughts:`) and extracting the following text on that line [WebArena/prompts/autoeval_prompts.py:90-107]().

**Entity Mapping: Parser to Output**
```mermaid
graph LR
    subgraph "LLM Output String"
        S1["Thoughts: The agent navigated to the cart..."]
        S2["Status: success"]
    end

    subgraph "Code Entity Space: extract_content"
        P1["extract_content(text, 'Thoughts:')"]
        P2["extract_content(text, 'Status:')"]
    end

    subgraph "Evaluator Output Dictionary"
        D["msg_dict"]
        D1["'thoughts': 'The agent navigated...'"]
        D2["'status': 'success'"]
    end

    S1 --> P1
    S2 --> P2
    P1 --> D1
    P2 --> D2
    D1 --> D
    D2 --> D
```
**Sources**: [WebArena/prompts/autoeval_prompts.py:90-107](), [WebArena/autoeval/evaluator.py:95-97]()

---

## Evaluator Class Implementation

The `Evaluator` class in `WebArena/autoeval/evaluator.py` manages the orchestration of these prompts.

### Key Methods
*   **`__init__(self, lm_clients, log_save_path)`**: Initializes with a dictionary of LLM clients (e.g., GPT-4, Gemini) and an optional path for logging evaluation results [WebArena/autoeval/evaluator.py:21-24]().
*   **`eval_text(self, info, client)`**: 
    1. Constructs action history from `info["actions"]` and `info["thinks"]` [WebArena/autoeval/evaluator.py:74-82]().
    2. Combines the last 5 observation captions [WebArena/autoeval/evaluator.py:84-89]().
    3. Calls `build_text_eval_prompt` [WebArena/autoeval/evaluator.py:90-92]().
    4. Executes chat via `lm_client.one_step_chat` [WebArena/autoeval/evaluator.py:93]().
    5. Parses the result into a dictionary using `extract_content` [WebArena/autoeval/evaluator.py:94-97]().
*   **`eval_vision(self, info, client)`**:
    1. Similar to `eval_text` but requires a vision-capable client (e.g., `gpt-4v` or `gpt-4o`) [WebArena/autoeval/evaluator.py:101]().
    2. Passes the final image from `info["images"][-1]` to the client [WebArena/autoeval/evaluator.py:108-112]().

**Sources**: [WebArena/autoeval/evaluator.py:21-119]()

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [WebArena/agents/legacy/agent.py](WebArena/agents/legacy/agent.py)
- [WebArena/autoeval/evaluator.py](WebArena/autoeval/evaluator.py)
- [WebArena/induce_memory.py](WebArena/induce_memory.py)
- [WebArena/memory_management.py](WebArena/memory_management.py)
- [WebArena/prompts/memory_instruction.py](WebArena/prompts/memory_instruction.py)
- [third_party/src/minisweagent/agents/default.py](third_party/src/minisweagent/agents/default.py)
- [third_party/src/minisweagent/memory/induce_memory.py](third_party/src/minisweagent/memory/induce_memory.py)
- [third_party/src/minisweagent/models/litellm_model.py](third_party/src/minisweagent/models/litellm_model.py)

</details>



This page provides definitions for codebase-specific terms, abbreviations, and domain concepts used in ReasoningBank. It serves as a technical reference for engineers to understand the implementation details and data flow across the `WebArena` and `SWE-Bench` domains.

## Core Concepts

### Reasoning Memory
A structured storage mechanism that captures insights from agent trajectories. Unlike simple action logs, Reasoning Memory contains high-level reflections on why certain actions succeeded or failed. In the codebase, this is often represented as a collection of "Memory Items" containing a Title, Description, and Content [WebArena/prompts/memory_instruction.py:32-36]().

### Self-Evolving Loop
The iterative process where an agent:
1. Generates a trajectory (a sequence of observations and actions) [WebArena/induce_memory.py:47-68]().
2. Evaluates the trajectory using an LLM-as-a-judge [WebArena/autoeval/evaluator.py:26-34]().
3. Induces memory items from the trajectory based on the evaluation result [WebArena/induce_memory.py:159-175]().
4. Uses retrieved memories to inform future task execution by injecting them into the system prompt [third_party/src/minisweagent/agents/default.py:75-82]().

### Memory-Aware Test-Time Scaling
An extension of the self-evolving loop where multiple trajectories are generated for a single task. The system then uses "self-contrast reasoning" to compare successful and failed attempts, inducing more robust memories (e.g., `PARALLEL_SI`) or complex action workflows (`PARALLEL_AWM_SI`) [WebArena/prompts/memory_instruction.py:63-130]().

---

## Technical Terms & Components

### Agent Implementation
| Term | Definition | Code Pointer |
| :--- | :--- | :--- |
| `DefaultAgent` | The base class for SWE-Bench agents, managing the `query` -> `parse_action` -> `execute_action` loop. | [third_party/src/minisweagent/agents/default.py:56]() |
| `GenericAgent` | A legacy agent for WebArena that uses a complex dynamic prompting system and supports vision. | [WebArena/agents/legacy/agent.py:46]() |
| `Action Space` | The set of allowed actions (e.g., `bid` for element IDs, `coord` for mouse coordinates). | [WebArena/agents/legacy/agent.py:84]() |
| `Trajectory` | A record of agent reasoning (`<think>`) and actions (`<action>`) extracted from step files or logs. | [WebArena/induce_memory.py:70-76]() |

### Memory Management
| Term | Definition | Code Pointer |
| :--- | :--- | :--- |
| `select_memory` | Function that retrieves top-N relevant memories from a bank based on embedding similarity. | [WebArena/memory_management.py:138]() |
| `screening` | The process of computing similarity between a task query and cached embeddings (Gemini or Qwen). | [WebArena/memory_management.py:172]() |
| `Memory Induction` | The process of transforming a raw trajectory into structured "Memory Items" using specific prompts. | [WebArena/induce_memory.py:159-166]() |
| `get_embeddings` | Utility to generate vector representations for memory items using `gemini-embedding-001`. | [WebArena/memory_management.py:41]() |

### Evaluation & Infrastructure
| Term | Definition | Code Pointer |
| :--- | :--- | :--- |
| `Evaluator` | Orchestrates trajectory evaluation using text or vision-based LLM clients. | [WebArena/autoeval/evaluator.py:21]() |
| `LitellmModel` | A provider-agnostic wrapper (using `litellm.completion`) for LLM calls with cost tracking and retries. | [third_party/src/minisweagent/models/litellm_model.py:29]() |
| `one_step_chat` | Standardized method in LLM clients to perform a single turn of interaction with a system message. | [WebArena/induce_memory.py:164]() |

---

## System Architecture Diagrams

### From Task to Memory: Code Entity Space
This diagram maps the flow of data from a raw task statement to the final induced memory stored in the Reasoning Bank.

```mermaid
graph TD
    subgraph "Task Execution (SWE-Bench)"
        A["Task Query"] --> B["DefaultAgent.run()"]
        B --> C["DefaultAgent.step()"]
        C --> D["LitellmModel.query()"]
        C --> E["Environment.execute()"]
    end

    subgraph "Memory Induction (induce_memory.py)"
        F["Trajectory (Log/PKL)"] --> G["extract_think_and_action()"]
        G --> H["format_trajectory()"]
        H --> I["llm_generate() / one_step_chat()"]
        I -- "Uses SUCCESSFUL_SI / FAILED_SI" --> J["Memory Item"]
    end

    subgraph "Storage & Retrieval"
        J --> K["reasoning_bank (.jsonl)"]
        K --> L["embeddings.jsonl"]
        L -- "select_memory()" --> B
    end

    E --> F
    D --> F
```
**Sources:** [third_party/src/minisweagent/agents/default.py:71-109](), [WebArena/induce_memory.py:47-76](), [WebArena/memory_management.py:138-170]()

### WebArena Autoeval Data Flow
This diagram illustrates how the `Evaluator` processes trajectories to determine task status.

```mermaid
graph LR
    subgraph "Data Preparation"
        Traj["Trajectory Folder"] --> Ext["extract_think_and_action()"]
        Ext --> Hist["Action History String"]
    end

    subgraph "Evaluator.__call__"
        Hist --> Judge["eval_text() / eval_vision()"]
        Intent["config['intent']"] --> Judge
        Judge --> Prompt["build_text_eval_prompt()"]
    end

    subgraph "LLM Judgment"
        Prompt --> LLM["one_step_chat()"]
        LLM --> Out["Raw Response"]
        Out --> Status["extract_content()"]
    end

    subgraph "Results"
        Status --> S1["msg_dict['status']"]
        Status --> S2["msg_dict['thoughts']"]
    end
```
**Sources:** [WebArena/autoeval/evaluator.py:26-98](), [WebArena/induce_memory.py:47-68]()

---

## Prompt Template Reference

The system relies on specialized instructions to guide the LLM through different phases of the self-evolving loop.

| Prompt Constant | Purpose | Implementation |
| :--- | :--- | :--- |
| `SUCCESSFUL_SI` | Summarizes insights from a successful task (max 3 items). | [WebArena/prompts/memory_instruction.py:15]() |
| `FAILED_SI` | Reflects on mistakes and lessons learned from failures. | [WebArena/prompts/memory_instruction.py:39]() |
| `PARALLEL_SI` | Performs "self-contrast reasoning" across multiple trials. | [WebArena/prompts/memory_instruction.py:63]() |
| `PARALLEL_AWM_SI` | Extracts multi-step "Action Workflows" from multiple trajectories. | [WebArena/prompts/memory_instruction.py:92]() |
| `SEQUENTIAL_PROMPT` | Triggers the agent to re-examine its previous trajectory for errors. | [WebArena/prompts/memory_instruction.py:132]() |
| `AWM_INSTRUCTION` | Instructions for general Action Workflow Modeling. | [WebArena/prompts/memory_instruction.py:144]() |

**Sources:** [WebArena/prompts/memory_instruction.py:15-144]()

---

## Agent Configuration & State

### DefaultAgent State
*   `messages`: A list of message dictionaries (role/content) representing the conversation history [third_party/src/minisweagent/agents/default.py:59]().
*   `extra_template_vars`: Dictionary used for Jinja2 template rendering, including the current task and retrieved memory [third_party/src/minisweagent/agents/default.py:62]().

### GenericAgent (WebArena) Components
*   `obs_preprocessor`: Augments raw observations with `dom_txt` and `axtree_txt` representations [WebArena/agents/legacy/agent.py:48-71]().
*   `fit_tokens`: A utility used to ensure the `MainPrompt` fits within the model's token budget [WebArena/agents/legacy/agent.py:124-128]().
*   `max_retry`: The number of times the agent will attempt to recover from `ParseError` during action selection [WebArena/agents/legacy/agent.py:38]().

**Sources:** [third_party/src/minisweagent/agents/default.py:56-82](), [WebArena/agents/legacy/agent.py:34-128]()