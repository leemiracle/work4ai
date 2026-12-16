# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/pr_lint.yml](.github/workflows/pr_lint.yml)
- [.gitignore](.gitignore)
- [AGENTS.md](AGENTS.md)
- [Makefile](Makefile)
- [README.md](README.md)
- [docs/.gitignore](docs/.gitignore)
- [libs/langgraph/README.md](libs/langgraph/README.md)
- [libs/sdk-js/README.md](libs/sdk-js/README.md)
- [libs/sdk-py/MIGRATION.md](libs/sdk-py/MIGRATION.md)
- [libs/sdk-py/README.md](libs/sdk-py/README.md)

</details>



## Purpose and Scope

LangGraph is a low-level orchestration framework for building, managing, and deploying long-running, stateful multi-actor applications and agents with Large Language Models (LLMs) [README.md:12-24](), [libs/langgraph/README.md:20-22](). Unlike high-level abstractions, LangGraph provides foundational infrastructure without abstracting prompts or core agent architecture, giving developers complete control over deterministic and agentic workflows, execution logic, and latency [libs/langgraph/README.md:20-24](). It is specifically designed to handle the unique challenges of long-running workflows, such as durable execution, state persistence, cycle management, streaming, and human intervention [README.md:22-43](), [libs/langgraph/README.md:20-22]().

### Core Capabilities

LangGraph provides foundational infrastructure for production-grade agentic systems:

| Capability | Description | Implementation Reference |
|------------|-------------|--------------------------|
| **Durable Execution** | Agents persist through failures and resume from exact states | Automatically resumes from exactly where execution left off [README.md:39]() |
| **Human-in-the-Loop** | Inspect and modify agent state at any execution point | Incorporate human oversight during execution [README.md:40]() |
| **Comprehensive Memory** | Short-term working memory and long-term persistent storage | Short-term working memory for reasoning and long-term persistent memory across sessions [README.md:41]() |

The framework is inspired by Pregel and Apache Beam, utilizing a Bulk Synchronous Parallel (BSP) execution model [README.md:82](), [libs/langgraph/README.md:46]().

Sources: [README.md:22-43](), [libs/langgraph/README.md:20-28](), [README.md:80-82](), [libs/langgraph/README.md:44-46]()

## Architectural Components

The LangGraph ecosystem is organized as a monorepo containing multiple specialized Python and JavaScript/TypeScript libraries [AGENTS.md:3-73]().

### High-Level System Architecture

```mermaid
graph TB
    subgraph "CoreExecution[libs/langgraph]"
        "StateGraph[StateGraph]"
        "Pregel[Pregel Engine]"
    end
    
    subgraph "Persistence[checkpoint libraries]"
        "BaseCheckpointSaver[BaseCheckpointSaver]"
        "PostgresSaver[checkpoint-postgres]"
        "SqliteSaver[checkpoint-sqlite]"
    end
    
    subgraph "ClientSDKs[sdk-py]"
        "LangGraphClient[LangGraphClient]"
    end
    
    subgraph "Prebuilt[prebuilt]"
        "create_react_agent[create_react_agent()]"
        "ToolNode[ToolNode]"
    end
    
    "StateGraph" -->|"compiles to"| "Pregel"
    "Pregel" -->|"persists via"| "BaseCheckpointSaver"
    "LangGraphClient" -->|"HTTP / SSE"| "Pregel"
    "create_react_agent" -->|"builds on"| "StateGraph"
    "ToolNode" -->|"used in"| "StateGraph"
```

**Code Entity Mapping:**

1. **Core Execution Engine**:
   - `StateGraph`: The primary declarative builder for defining stateful workflow graphs [libs/langgraph/README.md:24-28]().
   - `Pregel`: The underlying execution engine implementing task scheduling, channel orchestration, and step-by-step execution [README.md:82](), [AGENTS.md:27-30]().

2. **Persistence Layer**:
   - `BaseCheckpointSaver`: The base interface for saving and loading execution checkpoints [AGENTS.md:65]().
   - `checkpoint-postgres` & `checkpoint-sqlite`: Production and local database implementations for state persistence [AGENTS.md:66-67]().

3. **Client SDKs**:
   - Python and JavaScript SDKs for interacting with deployed LangGraph servers and APIs [AGENTS.md:71-72](), [libs/sdk-py/README.md:17-21]().

4. **Prebuilt Components**:
   - `prebuilt`: High-level prepackaged agent architectures (such as ReAct agents) and tool execution nodes [AGENTS.md:70]().

Sources: [README.md:80-82](), [AGENTS.md:27-73](), [libs/langgraph/README.md:20-28](), [libs/sdk-py/README.md:17-21]()

## Package Ecosystem

The repository is structured as a monorepo under `libs/` with clear dependency boundaries [AGENTS.md:3-96]().

```mermaid
graph LR
    "checkpoint[checkpoint]"
    "checkpoint_postgres[checkpoint-postgres]"
    "checkpoint_sqlite[checkpoint-sqlite]"
    "prebuilt[prebuilt]"
    "langgraph[langgraph]"
    "sdk_py[sdk-py]"
    "cli[cli]"

    "checkpoint" --> "checkpoint_postgres"
    "checkpoint" --> "checkpoint_sqlite"
    "checkpoint" --> "prebuilt"
    "checkpoint" --> "langgraph"
    "prebuilt" --> "langgraph"
    "sdk_py" --> "langgraph"
    "sdk_py" --> "cli"
```

**Library Overview & Dependency Map:**

| Library | Role / Description | Downstream Dependents |
|---|---|---|
| `checkpoint` | Base interfaces for checkpointers [AGENTS.md:65]() | `checkpoint-postgres`, `checkpoint-sqlite`, `prebuilt`, `langgraph` [AGENTS.md:80-84]() |
| `checkpoint-postgres` | PostgreSQL checkpointer implementation [AGENTS.md:66]() | — |
| `checkpoint-sqlite` | SQLite checkpointer implementation [AGENTS.md:67]() | — |
| `prebuilt` | High-level APIs for creating agents and tools [AGENTS.md:70]() | `langgraph` [AGENTS.md:86-87]() |
| `langgraph` | Core framework for stateful, multi-actor agents [AGENTS.md:69]() | — |
| `sdk-py` | Python SDK for the LangGraph Server API [AGENTS.md:72]() | `langgraph`, `cli` [AGENTS.md:89-91]() |
| `cli` | Official command-line interface for LangGraph [AGENTS.md:68]() | — |
| `sdk-js` | JavaScript/TypeScript SDK for LangGraph REST API [AGENTS.md:71]() | Standalone [AGENTS.md:93]() |

Sources: [AGENTS.md:60-96]()

## Child Pages Overview

For further details on specific areas of the repository and ecosystem, consult the following child pages:

- [Example Notebooks and Tutorials](#1.1) — Guide to the `examples/` directory: RAG variants, multi-agent patterns, LATS/reflexion/rewoo planning agents, human-in-the-loop, subgraphs, code assistant, and utility tools.
- [Documentation Site and Redirects](#1.2) — Document the `docs/` directory, `llms.txt`, redirect generation script, and GitHub Pages redirect deployment workflow.

Sources: [README.md:61-75]()

## Integration with Ecosystem

LangGraph integrates tightly with the broader LangChain ecosystem while remaining fully functional as an independent runtime engine [README.md:50-58](), [README.md:82](), [AGENTS.md:27-35]():
- **LangChain**: Provides composable components (models, prompt templates, tools) used inside graph nodes [README.md:55]().
- **LangSmith**: Provides tracing, observability, evaluation, and production monitoring for agent runs [README.md:42](), [README.md:56]().
- **LangSmith Deployment**: Purpose-built hosting platform for long-running, stateful LangGraph workloads [README.md:57]().

Sources: [README.md:42-58](), [README.md:82](), [AGENTS.md:27-35]()

---

## 1.1. Example Notebooks and Tutorials

For detailed walkthroughs, code samples, and architectural patterns, see [Example Notebooks and Tutorials](#1.1). This child page covers the contents of the `examples/` directory, including RAG implementations, multi-agent patterns, advanced planning architectures (LATS, Reflexion, ReWoo), human-in-the-loop interactions, nested subgraphs, code assistants, and delta-channel utility tools.

Sources: [README.md:71-74]()

## 1.2. Documentation Site and Redirects

For details on documentation infrastructure, see [Documentation Site and Redirects](#1.2). This child page documents the `docs/` directory, `llms.txt`, custom redirect generation scripts, and GitHub Pages workflows used for documentation publishing and routing.

Sources: [README.md:61-63]()

---

# Page: Example Notebooks and Tutorials

# Example Notebooks and Tutorials

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/chatbot-simulation-evaluation/agent-simulation-evaluation.ipynb](examples/chatbot-simulation-evaluation/agent-simulation-evaluation.ipynb)
- [examples/chatbot-simulation-evaluation/langsmith-agent-simulation-evaluation.ipynb](examples/chatbot-simulation-evaluation/langsmith-agent-simulation-evaluation.ipynb)
- [examples/chatbots/information-gather-prompting.ipynb](examples/chatbots/information-gather-prompting.ipynb)
- [examples/code_assistant/langgraph_code_assistant.ipynb](examples/code_assistant/langgraph_code_assistant.ipynb)
- [examples/code_assistant/langgraph_code_assistant_mistral.ipynb](examples/code_assistant/langgraph_code_assistant_mistral.ipynb)
- [examples/customer-support/customer-support.ipynb](examples/customer-support/customer-support.ipynb)
- [examples/delta-channel-dump/README.md](examples/delta-channel-dump/README.md)
- [examples/delta-channel-dump/dump.py](examples/delta-channel-dump/dump.py)
- [examples/extraction/retries.ipynb](examples/extraction/retries.ipynb)
- [examples/human_in_the_loop/wait-user-input.ipynb](examples/human_in_the_loop/wait-user-input.ipynb)
- [examples/lats/lats.ipynb](examples/lats/lats.ipynb)
- [examples/llm-compiler/LLMCompiler.ipynb](examples/llm-compiler/LLMCompiler.ipynb)
- [examples/multi_agent/hierarchical_agent_teams.ipynb](examples/multi_agent/hierarchical_agent_teams.ipynb)
- [examples/multi_agent/multi-agent-collaboration.ipynb](examples/multi_agent/multi-agent-collaboration.ipynb)
- [examples/plan-and-execute/plan-and-execute.ipynb](examples/plan-and-execute/plan-and-execute.ipynb)
- [examples/rag/langgraph_adaptive_rag.ipynb](examples/rag/langgraph_adaptive_rag.ipynb)
- [examples/rag/langgraph_adaptive_rag_cohere.ipynb](examples/rag/langgraph_adaptive_rag_cohere.ipynb)
- [examples/rag/langgraph_adaptive_rag_local.ipynb](examples/rag/langgraph_adaptive_rag_local.ipynb)
- [examples/rag/langgraph_agentic_rag.ipynb](examples/rag/langgraph_agentic_rag.ipynb)
- [examples/rag/langgraph_crag.ipynb](examples/rag/langgraph_crag.ipynb)
- [examples/rag/langgraph_crag_local.ipynb](examples/rag/langgraph_crag_local.ipynb)
- [examples/rag/langgraph_self_rag.ipynb](examples/rag/langgraph_self_rag.ipynb)
- [examples/rag/langgraph_self_rag_local.ipynb](examples/rag/langgraph_self_rag_local.ipynb)
- [examples/rag/langgraph_self_rag_pinecone_movies.ipynb](examples/rag/langgraph_self_rag_pinecone_movies.ipynb)
- [examples/react-agent-structured-output.ipynb](examples/react-agent-structured-output.ipynb)
- [examples/reflection/reflection.ipynb](examples/reflection/reflection.ipynb)
- [examples/reflexion/reflexion.ipynb](examples/reflexion/reflexion.ipynb)
- [examples/rewoo/rewoo.ipynb](examples/rewoo/rewoo.ipynb)
- [examples/subgraph.ipynb](examples/subgraph.ipynb)
- [examples/tutorials/sql-agent.ipynb](examples/tutorials/sql-agent.ipynb)
- [examples/tutorials/tnt-llm/tnt-llm.ipynb](examples/tutorials/tnt-llm/tnt-llm.ipynb)
- [examples/usaco/usaco.ipynb](examples/usaco/usaco.ipynb)
- [examples/web-navigation/web_voyager.ipynb](examples/web-navigation/web_voyager.ipynb)
- [libs/cli/examples/graphs/storm.py](libs/cli/examples/graphs/storm.py)
- [libs/cli/langgraph_cli/templates.py](libs/cli/langgraph_cli/templates.py)
- [libs/cli/tests/unit_tests/cli/test_templates.py](libs/cli/tests/unit_tests/cli/test_templates.py)

</details>



The purpose of this page is to serve as a comprehensive technical guide to the `examples/` directory within the LangGraph repository. It details reference implementations, advanced agent architectures (such as RAG variants, multi-agent collaborations, and planning agents like LATS, Reflexion, and ReWOO), human-in-the-loop patterns, subgraphs, code assistants, and utility tools like the delta-channel dump utility.

---

## 1. Structure of the Examples Directory

The `examples/` directory acts as a repository of canonical patterns, demonstration notebooks, and specialized utility scripts showing how to construct stateful, multi-actor applications using LangGraph. While many conceptual tutorials have migrated to the consolidated documentation site, the repository retains reference implementations and structural patterns that highlight advanced framework features.

```
examples/
├── rag/                          # RAG variants (Adaptive, Corrective, Self, Agentic)
├── multi_agent/                  # Multi-agent collaboration and hierarchical teams
├── lats/                         # Language Agent Tree Search (LATS)
├── reflexion/                    # Reflexion agent pattern
├── rewoo/                        # ReWOO planning agent pattern
├── plan-and-execute/             # Plan-and-execute architecture
├── code_assistant/               # Code generation and review assistants
├── human_in_the_loop/            # Pause, review, and resume patterns
└── delta-channel-dump/           # State inspection and delta-channel dump utility
```

### Sources
- `examples/rag/langgraph_agentic_rag.ipynb` [examples/rag/langgraph_agentic_rag.ipynb:1-547]()
- `examples/delta-channel-dump/dump.py` [examples/delta-channel-dump/dump.py:1-30]()

---

## 2. Retrieval-Augmented Generation (RAG) Variants

LangGraph enables sophisticated, cyclic RAG pipelines where generation quality can be evaluated, corrected, or routed dynamically. The repository features several advanced RAG implementations under `examples/rag/`:

* **Agentic RAG**: Combines a standard tool-calling agent with a retriever tool, allowing the LLM to autonomously decide when to search external indices [examples/rag/langgraph_agentic_rag.ipynb:16-22]().
* **Adaptive RAG**: Routes incoming queries to different retrieval strategies or direct generation based on complexity classification.
* **Corrective RAG (CRAG)**: Evaluates retrieved documents for relevance, triggers web fallback searches if documents are inadequate, and filters out noise.
* **Self-RAG**: Implements critique tokens and self-reflection loops where the model grades retrieved chunks and its own generation.

Title: RAG Architecture and Code Entities
```mermaid
graph TD
    subgraph "Natural Language Space"
      A["User Query"] --> B["Adaptive Router"]
      B -->|"Simple"| C["Direct LLM"]
      B -->|"Complex"| D["Retriever Tool"]
      D --> E["Document Grader"]
      E -->|"Relevant"| F["Generator"]
      E -->|"Irrelevant"| G["Web Search Fallback"]
    end
    
    subgraph "Code Entity Space"
      H["AgentState"] --> I["router_node"]
      I --> J["retriever_tool"]
      J --> K["grade_documents"]
      K --> L["generate_node"]
    end
    
    B -.-> I
    D -.-> J
    E -.-> K
    F -.-> L
```
*Sources:* `examples/rag/langgraph_agentic_rag.ipynb:1-548` [examples/rag/langgraph_agentic_rag.ipynb:1-547]()

---

## 3. Multi-Agent Patterns and Hierarchical Teams

Multi-agent architectures allow specialized LLMs to collaborate by passing messages or sharing state. The `examples/multi_agent/` directory provides examples of decoupled peer collaboration and structured supervision.

* **Multi-Agent Collaboration**: Implements peer-to-peer delegation where distinct agents (e.g., a research agent and a writing agent) share a common message state and take turns executing [examples/multi_agent/multi-agent-collaboration.ipynb:1-41]().
* **Hierarchical Agent Teams**: Introduces a supervisor agent that delegates tasks to sub-teams of specialist workers using nested subgraphs [examples/multi_agent/hierarchical_agent_teams.ipynb:1-41]().

Title: Multi-Agent Teams System and Code Entities
```mermaid
graph TD
    subgraph "Natural Language Space"
      Supervisor["Supervisor Agent"] -->|Route| ResearchTeam["Research Sub-Team"]
      Supervisor -->|Route| WritingTeam["Writing Sub-Team"]
      ResearchTeam --> Worker1["Web Researcher"]
      ResearchTeam --> Worker2["Data Extractor"]
      WritingTeam --> Worker3["Draft Writer"]
      WritingTeam --> Worker4["Editor"]
    end

    subgraph "Code Entity Space"
      SNode["supervisor_node"] -->|Command| RSub["research_graph"]
      SNode -->|Command| WSub["writing_graph"]
    end
    
    ResearchTeam -.-> RSub
    WritingTeam -.-> WSub
```
*Sources:* `examples/multi_agent/hierarchical_agent_teams.ipynb:1-42` [examples/multi_agent/hierarchical_agent_teams.ipynb:1-41](), `examples/multi_agent/multi-agent-collaboration.ipynb:1-42` [examples/multi_agent/multi-agent-collaboration.ipynb:1-41]()

---

## 4. Planning and Reasoning Agents (LATS, Reflexion, ReWOO)

Complex reasoning tasks require explicit planning, search, and self-correction loops. The examples provide blueprints for state-of-the-art agent architectures:

* **Language Agent Tree Search (LATS)**: Integrates Monte Carlo Tree Search (MCTS) with language models, allowing the agent to evaluate multiple reasoning paths, backtrack, and select optimal trajectories [examples/lats/lats.ipynb:1-41]().
* **Reflexion**: Implements trial-and-error problem solving where an actor generates a solution, an evaluator critiques it, and a self-reflection memory node stores verbal reinforcement for subsequent attempts [examples/reflexion/reflexion.ipynb:1-1]().
* **ReWOO (Reasoning Without Observation)**: Separates the planning phase from the execution phase, generating an entire dependency graph of tool calls upfront before executing them concurrently or sequentially [examples/rewoo/rewoo.ipynb:1-1]().

### Sources
- `examples/lats/lats.ipynb` [examples/lats/lats.ipynb:1-41]()
- `examples/reflexion/reflexion.ipynb` [examples/reflexion/reflexion.ipynb:1-1]()
- `examples/rewoo/rewoo.ipynb` [examples/rewoo/rewoo.ipynb:1-1]()

---

## 5. Human-in-the-Loop, Subgraphs, and Code Assistants

LangGraph natively supports human intervention, modular composition via subgraphs, and interactive programming workflows.

* **Human-in-the-Loop**: Demonstrates how to use `interrupt_before` and `interrupt_after` compilation flags or explicit `interrupt()` calls to pause execution, inspect checkpoints, and resume or modify state [examples/human_in_the_loop/wait-user-input.ipynb:1-1]().
* **Subgraphs**: Illustrates how independent state graphs can be nested as nodes within a parent graph, maintaining isolated state namespaces while participating in the broader execution flow [examples/subgraph.ipynb:1-40]().
* **Code Assistant**: Implements multi-file code editing, static analysis validation, and iterative test-driven repair loops [examples/code_assistant/langgraph_code_assistant.ipynb:1-41]().

### Sources
- `examples/subgraph.ipynb` [examples/subgraph.ipynb:1-40]()
- `examples/code_assistant/langgraph_code_assistant.ipynb` [examples/code_assistant/langgraph_code_assistant.ipynb:1-41]()

---

## 6. The Delta-Channel Dump Utility

Located at `examples/delta-channel-dump/dump.py`, this utility provides a mechanism for inspecting state updates and historical transitions across graph execution runs using delta channels.

Title: Delta Channel Dump Inspection Flow
```mermaid
graph TD
    subgraph "Execution Flow"
      CheckpointStore["Checkpoint Database"] -->|Fetch Tuples| DumpScript["dump.py"]
      DumpScript -->|Parse Delta Channels| DeltaAnalyzer["Delta Inspector"]
      DeltaAnalyzer -->|Output JSON/Text| Console["Inspection Output"]
    end
```
*Sources:* `examples/delta-channel-dump/dump.py` [examples/delta-channel-dump/dump.py:1-30]()

---

# Page: Documentation Site and Redirects

# Documentation Site and Redirects

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/_sdk_integration_test.yml](.github/workflows/_sdk_integration_test.yml)
- [.github/workflows/deploy-redirects.yml](.github/workflows/deploy-redirects.yml)
- [.github/workflows/reopen_on_assignment.yml](.github/workflows/reopen_on_assignment.yml)
- [.github/workflows/require_issue_link.yml](.github/workflows/require_issue_link.yml)
- [.github/workflows/tag-external-issues.yml](.github/workflows/tag-external-issues.yml)
- [.github/workflows/tag-external-prs.yml](.github/workflows/tag-external-prs.yml)
- [docs/generate_redirects.py](docs/generate_redirects.py)
- [docs/llms.txt](docs/llms.txt)
- [docs/redirects.json](docs/redirects.json)

</details>



## Purpose and Scope

This page documents the documentation infrastructure within the LangGraph repository, focusing on the `docs/` directory layout, the `llms.txt` integration, the automated redirect generation system (`docs/generate_redirects.py` and `docs/redirects.json`), and the GitHub Pages deployment workflow (`.github/workflows/deploy-redirects.yml`). This subsystem ensures that legacy documentation links seamlessly redirect users to updated URLs and that AI-readable documentation indexes remain synchronized.

Sources:
- `[.github/workflows/deploy-redirects.yml:1-53]()`
- `[docs/generate_redirects.py:1-192]()`
- `[docs/redirects.json:1-75]()`
- `[docs/llms.txt:1-49]()`

---

## Documentation Directory Layout and `llms.txt`

The `docs/` directory houses configuration files, static assets, and generation scripts for the documentation site. A critical component of this directory is `docs/llms.txt`, which provides a standardized summary and index of LangGraph documentation designed for consumption by Large Language Models (LLMs) and AI coding assistants (`[docs/llms.txt:1-49]()`).

Because `docs/llms.txt` and broader site assets may require synchronization with external upstream documentation sources (such as `docs.langchain.com`), the deployment pipeline periodically fetches and builds these artifacts using helper functions like `fetch_canonical_llms_txt()` and `is_allowed_llms_url()` in `[docs/generate_redirects.py:91-146]()`.

Title: LLMS Text Index Synchronization Architecture
```mermaid
graph TD
    ExternalSource["https://docs.langchain.com/oss/python/langgraph/llms.txt"] -->|FetchedBy| FetchFunc["fetch_canonical_llms_txt()"]
    FetchFunc -->|ValidatesAgainst| AllowedHost["ALLOWED_LLMS_HOST = docs.langchain.com"]
    AllowedHost -->|BundledInto| LocalLlms["docs/llms.txt"]
    LocalLlms -->|CopiedTo| SiteOutput["docs/_site"]
    SiteOutput -->|PublishedVia| GitHubPages["GitHub Pages Workflow"]

    subgraph CodeEntitySpace
        FetchFunc
        AllowedHost
        LocalLlms
        SiteOutput
        GitHubPages
    end

    subgraph NaturalLanguageSpace
        ExternalSource
    end
```

Sources:
- `[.github/workflows/deploy-redirects.yml:10-13]()`
- `[docs/llms.txt:1-49]()`
- `[docs/generate_redirects.py:91-146]()`

---

## Redirect Generation Architecture (`docs/redirects.json` & `docs/generate_redirects.py`)

To prevent broken links when documentation paths evolve, LangGraph maintains a redirect mapping file (`docs/redirects.json`) and a compilation script (`docs/generate_redirects.py`). 

### Data Flow and Implementation

1. **Mapping Definition**: `docs/redirects.json` defines source-to-destination URL pairs (`[docs/redirects.json:1-75]()`).
2. **Script Execution**: The python script `docs/generate_redirects.py` invokes `generate_redirects()` to read `docs/redirects.json`, utilizing templates such as `HTML_TEMPLATE`, `ROOT_HTML_TEMPLATE`, and `CATCHALL_404_TEMPLATE` (`[docs/generate_redirects.py:35-88](), [docs/generate_redirects.py:149-192]()`).
3. **Artifact Output**: The script generates static HTML redirect stubs into the output directory `docs/_site` (`[docs/generate_redirects.py:151]()`).

Title: Redirect Generation Data Flow
```mermaid
graph TD
    RedirectsJson["docs/redirects.json"] -->|ParsedBy| GenScript["docs/generate_redirects.py"]
    GenScript -->|Executes| GenFunc["generate_redirects()"]
    GenFunc -->|AppliesTemplates| HtmlTemplates["HTML_TEMPLATE / ROOT_HTML_TEMPLATE"]
    HtmlTemplates -->|OutputsHTMLStubs| SiteDir["docs/_site"]

    subgraph CodeEntitySpace
        RedirectsJson
        GenScript
        GenFunc
        HtmlTemplates
        SiteDir
    end
```

Sources:
- `[docs/generate_redirects.py:35-192]()`
- `[docs/redirects.json:1-75]()`
- `[.github/workflows/deploy-redirects.yml:40-42]()`

---

## GitHub Pages Redirect Deployment Workflow

The automated deployment of documentation redirects is managed by the GitHub Actions workflow defined in `[.github/workflows/deploy-redirects.yml:1-53]()`. 

### Trigger Conditions
The workflow executes under three distinct conditions:
1. **Push to Main**: Whenever changes are pushed to the `main` branch affecting the `docs/` directory or the workflow file itself (`[.github/workflows/deploy-redirects.yml:4-9]()`).
2. **Scheduled Cron**: Weekly execution (`17 6 * * 1`) to pick up upstream changes in `llms.txt` or external docs dependencies (`[.github/workflows/deploy-redirects.yml:10-13]()`).
3. **Manual Dispatch**: On-demand execution via `workflow_dispatch` (`[.github/workflows/deploy-redirects.yml:14]()`).

### Job Execution Steps

| Step Name | Action / Command | Description |
| :--- | :--- | :--- |
| **Checkout** | `actions/checkout@3d3c42e5aac` | Checks out the repository code (`[.github/workflows/deploy-redirects.yml:32-33]()`). |
| **Setup Python** | `actions/setup-python@6d4fd22b2046` | Sets up Python environment version `3.11` (`[.github/workflows/deploy-redirects.yml:35-39]()`). |
| **Generate Redirects** | `python docs/generate_redirects.py` | Executes the redirect generation script (`[.github/workflows/deploy-redirects.yml:40-41]()`). |
| **Setup Pages** | `actions/configure-pages@45bfe0192ca1` | Configures GitHub Pages environment (`[.github/workflows/deploy-redirects.yml:43-44]()`). |
| **Upload Artifact** | `actions/upload-pages-artifact@fc324d354710` | Uploads the compiled `docs/_site` directory as an artifact (`[.github/workflows/deploy-redirects.yml:46-49]()`). |
| **Deploy to Pages** | `actions/deploy-pages@368f82528645` | Deploys the artifact to GitHub Pages (`[.github/workflows/deploy-redirects.yml:51-53]()`). |

Title: GitHub Pages Deployment Workflow Pipeline
```mermaid
graph TD
    WorkflowFile[".github/workflows/deploy-redirects.yml"] -->|TriggersOnPushOrCron| Checkout["actions/checkout"]
    Checkout -->|SetsUpPython311| SetupPython["actions/setup-python"]
    SetupPython -->|ExecutesScript| GenScript["docs/generate_redirects.py"]
    GenScript -->|PopulatesArtifact| UploadArtifact["actions/upload-pages-artifact"]
    UploadArtifact -->|DeploysTo| DeployPages["actions/deploy-pages"]

    subgraph CodeEntitySpace
        WorkflowFile
        GenScript
        UploadArtifact
        DeployPages
    end
```

Sources:
- `[.github/workflows/deploy-redirects.yml:1-53]()`
- `[docs/generate_redirects.py:1-192]()`

---

# Page: Package Structure and Dependencies

# Package Structure and Dependencies

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/README.md](examples/README.md)
- [libs/checkpoint-conformance/langgraph/checkpoint/conformance/test_utils.py](libs/checkpoint-conformance/langgraph/checkpoint/conformance/test_utils.py)
- [libs/checkpoint-conformance/uv.lock](libs/checkpoint-conformance/uv.lock)
- [libs/checkpoint-postgres/README.md](libs/checkpoint-postgres/README.md)
- [libs/checkpoint-postgres/pyproject.toml](libs/checkpoint-postgres/pyproject.toml)
- [libs/checkpoint-postgres/tests/test_delta_plain_value_seed.py](libs/checkpoint-postgres/tests/test_delta_plain_value_seed.py)
- [libs/checkpoint-postgres/uv.lock](libs/checkpoint-postgres/uv.lock)
- [libs/checkpoint-sqlite/README.md](libs/checkpoint-sqlite/README.md)
- [libs/checkpoint-sqlite/pyproject.toml](libs/checkpoint-sqlite/pyproject.toml)
- [libs/checkpoint-sqlite/uv.lock](libs/checkpoint-sqlite/uv.lock)
- [libs/checkpoint/README.md](libs/checkpoint/README.md)
- [libs/checkpoint/pyproject.toml](libs/checkpoint/pyproject.toml)
- [libs/checkpoint/uv.lock](libs/checkpoint/uv.lock)
- [libs/cli/js-examples/README.md](libs/cli/js-examples/README.md)
- [libs/langgraph/pyproject.toml](libs/langgraph/pyproject.toml)
- [libs/langgraph/uv.lock](libs/langgraph/uv.lock)
- [libs/prebuilt/README.md](libs/prebuilt/README.md)
- [libs/prebuilt/pyproject.toml](libs/prebuilt/pyproject.toml)
- [libs/prebuilt/uv.lock](libs/prebuilt/uv.lock)
- [libs/sdk-py/uv.lock](libs/sdk-py/uv.lock)

</details>



This page provides an overview of the packages in the LangGraph monorepo, their respective responsibilities, and their inter-package dependency graph. All packages are organized under the `libs/` directory and managed as independent Python packages [libs/langgraph/pyproject.toml:83-89](), [libs/checkpoint/pyproject.toml:1-17]().

This is a parent page. For detailed documentation on the build system, workspace resolution, and Makefiles, see [Monorepo Structure and Build System](#2.1). For details on versioning and deprecation handling, see [Deprecation and Versioning Policy](#2.2).

---

## Repository Layout

The monorepo organizes all Python packages under the `libs/` directory. Each subdirectory is an independently installable Python package with its own `pyproject.toml` and `uv.lock` file.

```
libs/
├── langgraph/              # Core graph execution library
├── checkpoint/             # Base persistence interfaces
├── checkpoint-postgres/    # PostgreSQL checkpoint/store implementations
├── checkpoint-sqlite/      # SQLite checkpoint implementation
├── prebuilt/               # High-level agent APIs
├── sdk-py/                 # Python client SDK
├── cli/                    # langgraph CLI tool
└── checkpoint-conformance/ # Checkpointer conformance test suite
```

The root `Makefile` provides targets to orchestrate tasks across all packages, such as `lint`, `format`, and `test`.

Sources: [libs/langgraph/pyproject.toml:83-89](), [libs/checkpoint/pyproject.toml:1-17](), [libs/prebuilt/pyproject.toml:1-29]()

---

## Package Inventory

| Package Name | Directory | Current Version | Primary Role |
|---|---|---|---|
| `langgraph` | `libs/langgraph/` | 1.2.20 | Core graph construction and execution |
| `langgraph-checkpoint` | `libs/checkpoint/` | 4.3.1 | Abstract checkpoint and store interfaces |
| `langgraph-checkpoint-postgres` | `libs/checkpoint-postgres/` | 3.2.0 | PostgreSQL-backed checkpoint and store |
| `langgraph-checkpoint-sqlite` | `libs/checkpoint-sqlite/` | 3.1.3 | SQLite-backed checkpoint implementation |
| `langgraph-prebuilt` | `libs/prebuilt/` | 1.1.1 | Pre-built agent graphs (`create_react_agent`, `ToolNode`) |
| `langgraph-sdk` | `libs/sdk-py/` | 0.4.6 | Python client for the LangGraph API server |
| `langgraph-cli` | `libs/cli/` | — | `langgraph` CLI command group |

Sources: [libs/langgraph/pyproject.toml:6-33](), [libs/checkpoint/pyproject.toml:6-17](), [libs/checkpoint-postgres/pyproject.toml:6-19](), [libs/checkpoint-sqlite/pyproject.toml:6-18](), [libs/prebuilt/pyproject.toml:6-7]()

---

## Package Descriptions

### `langgraph`

The central user-facing library. It provides the `StateGraph` builder, the functional API (`@task`, `@entrypoint`), and the `Pregel` execution engine. It pulls in the SDK and prebuilt components as transitive dependencies to ensure a complete runtime environment.

**Runtime dependencies** declared in [libs/langgraph/pyproject.toml:26-33]():
- `langchain-core>=1.4.7,<2`
- `langgraph-checkpoint>=4.3.0,<5.0.0`
- `langgraph-sdk>=0.4.6,<0.5.0`
- `langgraph-prebuilt>=1.1.0,<1.2.0`
- `xxhash>=3.5.0`
- `pydantic>=2.7.4`

Sources: [libs/langgraph/pyproject.toml:26-33]()

---

### `langgraph-checkpoint`

The abstract persistence layer. It defines the base interfaces that all checkpointers must implement, such as `BaseCheckpointSaver`. It is kept minimal to avoid forcing specific database drivers on users.

**Runtime dependencies** declared in [libs/checkpoint/pyproject.toml:14-17]():
- `langchain-core>=0.2.38`
- `ormsgpack>=1.12.0` (Used for binary serialization via `JsonPlusSerializer`)

Sources: [libs/checkpoint/pyproject.toml:14-17]()

---

### `langgraph-checkpoint-postgres`

Implements persistence against PostgreSQL. It provides `PostgresSaver` and `PostgresStore` for state and cross-thread memory.

**Runtime dependencies** declared in [libs/checkpoint-postgres/pyproject.toml:14-19]():
- `langgraph-checkpoint>=4.3.0,<5.0.0`
- `orjson>=3.11.5`
- `psycopg>=3.2.0` (Async-capable PostgreSQL driver)
- `psycopg-pool>=3.2.0`

Sources: [libs/checkpoint-postgres/pyproject.toml:14-19]()

---

### `langgraph-checkpoint-sqlite`

Implements persistence against SQLite. It provides `SqliteSaver` for local development and lightweight production use cases.

**Runtime dependencies** declared in [libs/checkpoint-sqlite/pyproject.toml:14-18]():
- `langgraph-checkpoint>=4.3.1,<5.0.0`
- `aiosqlite>=0.20`
- `sqlite-vec>=0.1.6`

Sources: [libs/checkpoint-sqlite/pyproject.toml:14-18]()

---

### `langgraph-prebuilt`

Contains high-level agentic patterns like `create_react_agent` and infrastructure components like `ToolNode`.

**Runtime dependencies** declared in [libs/prebuilt/pyproject.toml:26-29]():
- `langgraph-checkpoint>=2.1.0,<5.0.0`
- `langchain-core>=1.3.1`

Note: `langgraph-prebuilt` does **not** depend on `langgraph` at runtime to avoid circularity. `langgraph` depends on `prebuilt`.

Sources: [libs/prebuilt/pyproject.toml:26-29]()

---

## Dependency Graph

Diagram: System Components to Code Entities
```mermaid
graph TD
    subgraph CoreExecution["libs/langgraph"]
        LG["langgraph"] --> Pregel["Pregel"]
        LG --> StateGraph["StateGraph"]
    end

    subgraph PersistenceInterfaces["libs/checkpoint"]
        LGC["langgraph-checkpoint"] --> BCS["BaseCheckpointSaver"]
        LGC --> BS["BaseStore"]
        LGC --> JPS["JsonPlusSerializer"]
    end

    subgraph Implementations
        CPP["langgraph-checkpoint-postgres"] --> PS["PostgresSaver"]
        CPS["langgraph-checkpoint-sqlite"] --> SS["SqliteSaver"]
    end

    subgraph HighLevelPatterns["libs/prebuilt"]
        PB["langgraph-prebuilt"] --> CRA["create_react_agent"]
        PB --> TN["ToolNode"]
    end

    LG --> LGC
    LG --> PB
    CPP --> LGC
    CPS --> LGC
    PB --> LGC
```

Sources: [libs/langgraph/pyproject.toml:26-33](), [libs/checkpoint/pyproject.toml:14-17](), [libs/prebuilt/pyproject.toml:26-29]()

---

## Development Dependency Management

During development, the monorepo uses `uv` workspace features to resolve internal dependencies to local file paths rather than PyPI versions.

Diagram: Local Path Resolution
```mermaid
graph LR
    subgraph ToolUVSources["libs/langgraph/pyproject.toml"]
        UV["[tool.uv.sources]"]
    end

    UV -->|"path = ../prebuilt"| P_DIR["libs/prebuilt/"]
    UV -->|"path = ../checkpoint"| C_DIR["libs/checkpoint/"]
    UV -->|"path = ../sdk-py"| S_DIR["libs/sdk-py/"]
    UV -->|"path = ../cli"| CL_DIR["libs/cli/"]
    UV -->|"path = ../checkpoint-sqlite"| CS_DIR["libs/checkpoint-sqlite/"]
    UV -->|"path = ../checkpoint-postgres"| CP_DIR["libs/checkpoint-postgres/"]
```

Sources: [libs/langgraph/pyproject.toml:83-89](), [libs/checkpoint-postgres/pyproject.toml:51-53](), [libs/prebuilt/pyproject.toml:64-68]()

---

## Python Version Support

All packages in the monorepo target Python `>=3.10`. The project is tested against CPython 3.10 through 3.13 and PyPy.

Sources: [libs/langgraph/pyproject.toml:10-25](), [libs/prebuilt/pyproject.toml:10-25](), [libs/checkpoint/pyproject.toml:10-10]()

---

## Related Child Pages

- **[Monorepo Structure and Build System](#2.1)**: Detailed coverage of the `libs/` file structure, `uv` workspace configurations, `hatchling` build backend settings, and Makefile build targets.
- **[Deprecation and Versioning Policy](#2.2)**: Detailed documentation on warning flags, `langgraph.warnings`, type-checking mechanisms, and the protocol for communicating breaking changes.

---

# Page: Monorepo Structure and Build System

# Monorepo Structure and Build System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [Makefile](Makefile)
- [docs/.gitignore](docs/.gitignore)
- [libs/checkpoint-conformance/langgraph/checkpoint/conformance/test_utils.py](libs/checkpoint-conformance/langgraph/checkpoint/conformance/test_utils.py)
- [libs/checkpoint-conformance/uv.lock](libs/checkpoint-conformance/uv.lock)
- [libs/checkpoint-postgres/pyproject.toml](libs/checkpoint-postgres/pyproject.toml)
- [libs/checkpoint-postgres/uv.lock](libs/checkpoint-postgres/uv.lock)
- [libs/checkpoint-sqlite/Makefile](libs/checkpoint-sqlite/Makefile)
- [libs/checkpoint-sqlite/pyproject.toml](libs/checkpoint-sqlite/pyproject.toml)
- [libs/checkpoint-sqlite/uv.lock](libs/checkpoint-sqlite/uv.lock)
- [libs/checkpoint/Makefile](libs/checkpoint/Makefile)
- [libs/checkpoint/pyproject.toml](libs/checkpoint/pyproject.toml)
- [libs/checkpoint/uv.lock](libs/checkpoint/uv.lock)
- [libs/cli/Makefile](libs/cli/Makefile)
- [libs/langgraph/Makefile](libs/langgraph/Makefile)
- [libs/langgraph/pyproject.toml](libs/langgraph/pyproject.toml)
- [libs/langgraph/tests/conftest.py](libs/langgraph/tests/conftest.py)
- [libs/langgraph/uv.lock](libs/langgraph/uv.lock)
- [libs/prebuilt/pyproject.toml](libs/prebuilt/pyproject.toml)
- [libs/prebuilt/uv.lock](libs/prebuilt/uv.lock)
- [libs/sdk-py/Makefile](libs/sdk-py/Makefile)
- [libs/sdk-py/uv.lock](libs/sdk-py/uv.lock)

</details>



This document describes the organization of the LangGraph repository as a Python monorepo, including the package structure, build system configuration, workspace dependency management, and the role of the `uv` package manager.

---

## Overview

The LangGraph repository is structured as a **monorepo** with multiple independent but related Python packages located in the `libs/` directory. Each package is independently versioned and published to PyPI, but they share a common development environment and build infrastructure. The monorepo uses `uv` as the package manager and supports editable workspace dependencies for efficient local development.

---

## Directory Structure

The repository organizes packages in a flat hierarchy under `libs/`:

**Monorepo Hierarchy and Code Entities**
```mermaid
graph TB
    [Root] --> [libs/]
    
    [libs/] --> [langgraph]
    [libs/] --> [checkpoint]
    [libs/] --> [checkpoint-postgres]
    [libs/] --> [checkpoint-sqlite]
    [libs/] --> [checkpoint-conformance]
    [libs/] --> [prebuilt]
    [libs/] --> [sdk-py]
    [libs/] --> [cli]
    
    subgraph "Core Execution"
    [langgraph]
    end

    subgraph "Persistence Layers"
    [checkpoint]
    [checkpoint-postgres]
    [checkpoint-sqlite]
    [checkpoint-conformance]
    end

    subgraph "Clients & Tooling"
    [sdk-py]
    [cli]
    [prebuilt]
    end
```

Sources: [libs/langgraph/pyproject.toml:5-7](), [libs/checkpoint/pyproject.toml:5-7](), [libs/checkpoint-postgres/pyproject.toml:5-7](), [libs/checkpoint-sqlite/pyproject.toml:5-7](), [libs/prebuilt/pyproject.toml:5-7]()

Each package directory contains:
- `pyproject.toml` — Package metadata, dependencies, and build configuration.
- `uv.lock` — Locked dependency versions (in packages with dev dependencies).
- Package source code in a subdirectory matching the package name (e.g., `libs/langgraph/langgraph`).
- `README.md` — Package-specific documentation.
- `Makefile` — Local task runner for linting, testing, and formatting.

---

## Makefile Build System

Each package ships a `Makefile` with a consistent set of targets. The repository root also has a `Makefile` that orchestrates targets across all packages.

### Root Makefile Orchestration

The root `Makefile` discovers all packages by globbing `libs/*` and delegates to each package's own `Makefile`.

**Root Makefile target dispatch**
```mermaid
graph TD
    RootMakefile["Makefile (root)"]
    LIBSDirs["LIBS_DIRS := $(wildcard libs/*)"]

    RootMakefile --> LIBSDirs

    LIBSDirs --> install_t["install\n— uv pip install -e <dir>"]
    LIBSDirs --> lint_t["lint\n— $(MAKE) -C <dir> lint"]
    LIBSDirs --> format_t["format\n— $(MAKE) -C <dir> format"]
    LIBSDirs --> lock_t["lock\n— cd <dir> && uv lock"]
    LIBSDirs --> lock_upgrade_t["lock-upgrade\n— cd <dir> && uv lock --upgrade"]
    LIBSDirs --> test_t["test\n— $(MAKE) -C <dir> test"]
```

- `install` — creates a virtual environment via `uv venv` and iterates every `libs/*/pyproject.toml` to run `uv pip install -e <dir>`, creating editable installs in the root virtual environment [libs/langgraph/Makefile:9-18]().
- `lock` — runs `uv lock` in each package directory to regenerate `uv.lock` against current constraints [libs/langgraph/Makefile:42-48]().
- `lock-upgrade` — same as `lock` but passes `--upgrade` to pull latest compatible versions [libs/langgraph/Makefile:52-58]().
- `lint`, `format`, `test` — delegates to each package's own `Makefile` via `$(MAKE) -C <dir> <target>` [libs/langgraph/Makefile:21-38](), [libs/langgraph/Makefile:61-67]().

Sources: [libs/langgraph/Makefile:1-157]()

### Per-Package Makefiles

Standard targets are maintained across per-package Makefiles to ensure a uniform developer experience.

| Target | What it runs | Notes |
|---|---|---|
| `lint` | `uv run ruff check .`, `uv run ruff format --diff`, `uv run ty` | Fails on any issue. [libs/langgraph/Makefile:121-127]() |
| `format` | `uv run ruff format`, `uv run ruff check --fix` | Modifies files in-place. [libs/langgraph/Makefile:131-133]() |
| `type` | `uv run ty langgraph` | Standalone type check using `ty`. [libs/langgraph/Makefile:128-129]() |
| `test` | `uv run pytest` | Orchestrates Docker services if available. [libs/langgraph/Makefile:61-74]() |
| `test_watch` | `uv run ptw` | Re-runs tests on file save using `pytest-watcher`. [libs/langgraph/Makefile:95-102]() |
| `integration_tests` | `uv run pytest integration_tests` | Long-running / external deps. [libs/langgraph/Makefile:85-86]() |
| `coverage` | `uv run pytest --cov` | Generates XML + terminal report. [libs/langgraph/Makefile:34-38]() |
| `spell_check` / `spell_fix` | `uv run codespell --toml pyproject.toml` | Typo detection. [libs/langgraph/Makefile:135-139]() |

Sources: [libs/langgraph/Makefile:1-157](), [libs/prebuilt/Makefile:1-83](), [libs/cli/Makefile:1-41](), [libs/sdk-py/Makefile:1-26]()

### Service Management for Tests

Packages whose tests require PostgreSQL or Redis include `start-services` and `stop-services` targets backed by Docker Compose files.

**Service lifecycle in `test` targets**
```mermaid
sequenceDiagram
    participant Dev as "Developer / CI"
    participant Make as "package Makefile"
    participant Docker as "docker compose"
    participant Pytest as "uv run pytest"

    Dev->>Make: make test
    Make->>Docker: "start-services (compose up --wait)"
    Make->>Pytest: "uv run pytest $(TEST)"
    Pytest-->>Make: "exit code"
    Make->>Docker: "stop-services (compose down -v)"
    Make-->>Dev: "exit $$EXIT_CODE"
```

Sources: [libs/langgraph/Makefile:40-44](), [libs/langgraph/Makefile:61-74]()

The `langgraph` package's `test` target also manages a local `langgraph dev` server during execution [libs/langgraph/Makefile:46-56](). The `NO_DOCKER` environment variable allows skipping external services when Docker is unavailable [libs/langgraph/Makefile:59-74]().

---

## Package Dependency Graph

The packages have a clear dependency hierarchy designed to minimize coupling:

**Dependency Flow and System Names**
```mermaid
graph TB
    subgraph "Published Packages"
        [langgraph]
        [langgraph-checkpoint]
        [langgraph-checkpoint-postgres]
        [langgraph-checkpoint-sqlite]
        [langgraph-prebuilt]
        [langgraph-sdk]
    end
    
    subgraph "External Dependencies"
        [langchain-core]
        [pydantic]
        [xxhash]
    end
    
    [langgraph] --> [langgraph-checkpoint]
    [langgraph] --> [langgraph-sdk]
    [langgraph] --> [langgraph-prebuilt]
    [langgraph] --> [langchain-core]
    [langgraph] --> [pydantic]
    [langgraph] --> [xxhash]
    
    [langgraph-prebuilt] --> [langgraph-checkpoint]
    [langgraph-prebuilt] --> [langchain-core]
    
    [langgraph-checkpoint-postgres] --> [langgraph-checkpoint]
    [langgraph-checkpoint-sqlite] --> [langgraph-checkpoint]
```

Sources: [libs/langgraph/pyproject.toml:26-33](), [libs/prebuilt/pyproject.toml:26-29](), [libs/checkpoint-postgres/pyproject.toml:15-19](), [libs/checkpoint-sqlite/pyproject.toml:15-18]()

### Dependency Constraints

Internal package dependencies use version ranges to allow flexibility:

| Package | Checkpoint Version | SDK Version | Prebuilt Version |
|---------|-------------------|-------------|------------------|
| `langgraph` | `>=4.3.0,<5.0.0` | `>=0.4.6,<0.5.0` | `>=1.1.0,<1.2.0` |
| `langgraph-prebuilt` | `>=2.1.0,<5.0.0` | - | - |
| `langgraph-checkpoint-postgres` | `>=4.3.0,<5.0.0` | - | - |
| `langgraph-checkpoint-sqlite` | `>=4.3.0,<5.0.0` | - | - |

Sources: [libs/langgraph/pyproject.toml:28-30](), [libs/prebuilt/pyproject.toml:27](), [libs/checkpoint-postgres/pyproject.toml:15](), [libs/checkpoint-sqlite/pyproject.toml:15]()

---

## Build System Architecture

### Build Backend: Hatchling

All packages use `hatchling` as their build backend, configured via `pyproject.toml`:

```mermaid
graph LR
    PyProjectToml["pyproject.toml"]
    BuildSystem["[build-system]<br/>requires=['hatchling']<br/>build-backend='hatchling.build'"]
    Hatchling["hatchling"]
    
    PyProjectToml --> BuildSystem
    BuildSystem --> Hatchling
    
    Hatchling --> Wheel["Build Wheel<br/>.whl"]
    Hatchling --> SDist["Build Source Dist<br/>.tar.gz"]
    
    Wheel --> PyPI["PyPI Publication"]
    SDist --> PyPI
```

Sources: [libs/langgraph/pyproject.toml:1-3](), [libs/prebuilt/pyproject.toml:1-3](), [libs/checkpoint/pyproject.toml:1-3]()

### Wheel Configuration

Each package specifies which directories to include in the built wheel. For example, `langgraph` includes the `langgraph` package [libs/langgraph/pyproject.toml:133-134](), while `langgraph-prebuilt` targets the `langgraph` namespace for inclusion [libs/prebuilt/pyproject.toml:70-71](). Checkpoint implementations similarly include the `langgraph` namespace [libs/checkpoint-postgres/pyproject.toml:55-56]().

---

## Package Manager: uv

The repository uses `uv` for fast dependency resolution and cross-platform lock files.

### UV Lock Files

Each package maintains a `uv.lock` file that pins exact versions of all transitive dependencies. These lock files include SHA256 hashes and platform-specific wheels to ensure reproducible environments. The `uv.lock` files include resolution markers for different Python versions [libs/langgraph/uv.lock:4-9]().

Sources: [libs/langgraph/uv.lock:1-9](), [libs/prebuilt/uv.lock:1-7](), [libs/sdk-py/uv.lock:1-7](), [libs/checkpoint-postgres/uv.lock:1-7]()

---

## Workspace Dependencies and Editable Installs

### Workspace Sources Configuration

For local development, packages reference each other as editable workspace dependencies using `[tool.uv.sources]`. This allows changes in a dependency (like `langgraph-checkpoint`) to be immediately reflected in a dependent package (like `langgraph`) without a re-install.

```toml
[tool.uv.sources]
langgraph-prebuilt = { path = "../prebuilt", editable = true }
langgraph-checkpoint = { path = "../checkpoint", editable = true }
langgraph-checkpoint-sqlite = { path = "../checkpoint-sqlite", editable = true }
langgraph-checkpoint-postgres = { path = "../checkpoint-postgres", editable = true }
langgraph-sdk = { path = "../sdk-py", editable = true }
langgraph-cli = { path = "../cli", editable = true }
```

Sources: [libs/langgraph/pyproject.toml:83-89](), [libs/prebuilt/pyproject.toml:64-68](), [libs/checkpoint-postgres/pyproject.toml:51-53]()

---

## Dependency Groups

Packages define sets of dependencies for various purposes using `[dependency-groups]`.

| Group | Purpose | Key Dependencies |
|-------|---------|------------------|
| `test` | Testing infrastructure | `pytest`, `pytest-cov`, `syrupy`, `httpx`, `pytest-xdist`, `langgraph-checkpoint-sqlite`, `langgraph-checkpoint-postgres` |
| `lint` | Code quality | `ruff`, `ty`, `types-requests` |
| `dev` | Complete environment | Includes `test` and `lint` groups, plus `jupyter` |

Sources: [libs/langgraph/pyproject.toml:45-80](), [libs/prebuilt/pyproject.toml:37-59](), [libs/checkpoint/pyproject.toml:25-46]()

---

## Development Tools Configuration

### Ruff (Linting and Formatting)

Linting rules are standardized across packages, selecting for errors (`E`), pyflakes (`F`), isort (`I`), tidy-imports (`TID251`), and pyupgrade (`UP`). Specific file ignores are applied for `import-outside-top-level` (`PLC0415`) in library code [libs/langgraph/pyproject.toml:97]().

Sources: [libs/langgraph/pyproject.toml:91-97](), [libs/prebuilt/pyproject.toml:78-84](), [libs/checkpoint/pyproject.toml:55-70]()

### Ty (Type Checking)

Type checking rules are managed via the `ty` tool, with extensive "ignore" rules for various invalid type forms to maintain build stability while migrating [libs/langgraph/pyproject.toml:106-124]().

Sources: [libs/langgraph/pyproject.toml:106-124](), [libs/prebuilt/pyproject.toml:86-97](), [libs/checkpoint/pyproject.toml:73-85]()

### Pytest Configuration

Test execution settings emphasize strict configuration and timing. `langgraph` uses `--full-trace` and `--durations=5` [libs/langgraph/pyproject.toml:136-137](). Checkpoint packages use `asyncio_mode = "auto"` [libs/checkpoint/pyproject.toml:51-53]().

Sources: [libs/langgraph/pyproject.toml:136-137](), [libs/prebuilt/pyproject.toml:73-75](), [libs/checkpoint/pyproject.toml:51-53]()

---

## Python Version Support

All packages require Python 3.10 or higher [libs/langgraph/pyproject.toml:10](), [libs/checkpoint/pyproject.toml:10]() and explicitly support Python 3.10 through 3.13 via classifiers [libs/langgraph/pyproject.toml:21-25](). `langgraph-cli` has specific markers to exclude it from Python 3.14+ environments in the current lock configuration [libs/langgraph/pyproject.toml:67-68]().

Sources: [libs/langgraph/pyproject.toml:10-25](), [libs/langgraph/pyproject.toml:67-68](), [libs/checkpoint/pyproject.toml:10]()

---

# Page: Deprecation and Versioning Policy

# Deprecation and Versioning Policy

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [libs/langgraph/langgraph/typing.py](libs/langgraph/langgraph/typing.py)
- [libs/langgraph/langgraph/warnings.py](libs/langgraph/langgraph/warnings.py)
- [libs/langgraph/tests/test_deprecation.py](libs/langgraph/tests/test_deprecation.py)
- [libs/langgraph/tests/test_type_checking.py](libs/langgraph/tests/test_type_checking.py)
- [libs/sdk-py/CHANGELOG.md](libs/sdk-py/CHANGELOG.md)
- [libs/sdk-py/langgraph_sdk/priority/__init__.py](libs/sdk-py/langgraph_sdk/priority/__init__.py)
- [libs/sdk-py/langgraph_sdk/priority/types.py](libs/sdk-py/langgraph_sdk/priority/types.py)
- [libs/sdk-py/tests/test_priority.py](libs/sdk-py/tests/test_priority.py)

</details>



## Purpose and Scope
This page documents the deprecation lifecycle, warning mechanisms, static typing infrastructure, type-checking test suites, and cross-package versioning policies used across the LangGraph monorepo. It explains how breaking changes are managed, how deprecations are signaled via custom warning classes in `langgraph.warnings`, how type variables in `langgraph.typing` preserve safety across graph compilations, and how test suites (`test_deprecation.py` and `test_type_checking.py`) enforce these contracts.

---

## 1. Deprecation Warning Infrastructure (`langgraph.warnings`)

LangGraph implements a structured deprecation warning system modeled after Pydantic's deprecation warnings [libs/langgraph/langgraph/warnings.py:21-23] (`PydanticDeprecationWarning`). All deprecations subclass `LangGraphDeprecationWarning` [libs/langgraph/langgraph/warnings.py:13], which tracks the version in which a feature was deprecated (`since`) and the target version for removal (`expected_removal`).

### Key Warning Classes
* `LangGraphDeprecationWarning`: Base class [libs/langgraph/langgraph/warnings.py:13] that automatically formats the warning message with the deprecation version and expected removal version [libs/langgraph/langgraph/warnings.py:43-48].
* `LangGraphDeprecatedSinceV05`: Subclass [libs/langgraph/langgraph/warnings.py:51-55] indicating deprecation in version `0.5` targeting removal in version `2.0`.
* `LangGraphDeprecatedSinceV10`: Subclass [libs/langgraph/langgraph/warnings.py:58-62] indicating deprecation in version `1.0` targeting removal in version `2.0`.
* `LangGraphDeprecatedSinceV11`: Subclass [libs/langgraph/langgraph/warnings.py:65-69] indicating deprecation in version `1.1` targeting removal in version `3.0`.

```mermaid
graph TD
    Base["DeprecationWarning"] --> SubBase["LangGraphDeprecationWarning\n[libs/langgraph/langgraph/warnings.py:13]"]
    SubBase --> V05["LangGraphDeprecatedSinceV05\nsince=(0, 5), removal=(2, 0)\n[libs/langgraph/langgraph/warnings.py:51]"]
    SubBase --> V10["LangGraphDeprecatedSinceV10\nsince=(1, 0), removal=(2, 0)\n[libs/langgraph/langgraph/warnings.py:58]"]
    SubBase --> V11["LangGraphDeprecatedSinceV11\nsince=(1, 1), removal=(3, 0)\n[libs/langgraph/langgraph/warnings.py:65]"]

    style Base fill:none,stroke:#333,stroke-width:2px
    style SubBase fill:none,stroke:#333,stroke-width:2px
    style V05 fill:none,stroke:#333,stroke-width:2px
    style V10 fill:none,stroke:#333,stroke-width:2px
    style V11 fill:none,stroke:#333,stroke-width:2px
```
*Figure 1: Warning Hierarchy bridging natural deprecation phases to `langgraph.warnings` classes.*

**Sources:**
- `libs/langgraph/langgraph/warnings.py:1-70`

---

## 2. Deprecation Testing & Enforcement (`tests/test_deprecation.py`)

To ensure that deprecated behaviors emit appropriate warnings before their scheduled removal, LangGraph maintains a comprehensive test suite in `libs/langgraph/tests/test_deprecation.py`. These tests use `pytest.warns` to verify that legacy signatures or import paths trigger the correct warning subclass and message matching.

### Tested Deprecation Patterns
1. **Argument Renaming**: 
   * `retry` replaced by `retry_policy` in `StateGraph.add_node`, `@task`, and `@entrypoint` [libs/langgraph/tests/test_deprecation.py:28-58].
   * `input` and `output` replaced by `input_schema` and `output_schema` [libs/langgraph/tests/test_deprecation.py:60-84].
   * `config_schema` replaced by `context_schema` [libs/langgraph/tests/test_deprecation.py:108-150].
2. **Module Reorganization**:
   * Importing `Send` or `Interrupt` from `langgraph.constants` [libs/langgraph/tests/test_deprecation.py:86-98].
   * Importing types from `langgraph.pregel.types` instead of `langgraph.types` [libs/langgraph/tests/test_deprecation.py:100-106].

```mermaid
sequenceDiagram
    participant Test as "test_deprecation.py\n[libs/langgraph/tests/test_deprecation.py:28]"
    participant Builder as "StateGraph\n[libs/langgraph/graph/state.py]"
    participant Warning as "LangGraphDeprecatedSinceV05\n[libs/langgraph/langgraph/warnings.py:51]"

    Test->>Builder: "add_node(..., retry=RetryPolicy())"
    Builder->>Warning: "warnings.warn(..., LangGraphDeprecatedSinceV05)"
    Warning-->>Test: "Captured via pytest.warns()"
```
*Figure 2: Deprecation warning flow during `StateGraph` method execution.*

**Sources:**
- `libs/langgraph/tests/test_deprecation.py:1-194`

---

## 3. Typing System and Generics (`langgraph.typing`)

The `libs/langgraph/langgraph/typing.py` module defines core `TypeVar` definitions used throughout the graph building and execution engine to provide strict static analysis for state schemas, inputs, outputs, and execution context.

### Core Type Variables
* `StateT`: Bounded by `StateLike`, representing the primary graph state [libs/langgraph/langgraph/typing.py:16-17].
* `ContextT`: Represents graph run-scoped context (defaulting to `None`) [libs/langgraph/langgraph/typing.py:23-27].
* `InputT` / `OutputT`: Bounded by `StateLike`, defaulting to `StateT` [libs/langgraph/langgraph/typing.py:33-43].
* `NodeInputT`: Type variable representing node inputs [libs/langgraph/langgraph/typing.py:45-46].

**Sources:**
- `libs/langgraph/langgraph/typing.py:1-49`

---

## 4. Type-Checking Tests & Static Compliance (`tests/test_type_checking.py`)

Static analysis guarantees are verified in `libs/langgraph/tests/test_type_checking.py`. This test file ensures that type checkers (such as `mypy` or `pyright`) correctly validate state definitions and node signatures.

### Supported State Containers
LangGraph supports three primary state container types, validated across `test_type_checking.py`:
1. **`TypedDict`**: Standard dictionary-based state definitions with `Annotated` reducers [libs/langgraph/tests/test_type_checking.py:14-17].
2. **Dataclasses**: Python `dataclass` objects with `Annotated` fields [libs/langgraph/tests/test_type_checking.py:38-41].
3. **Pydantic `BaseModel`**: Pydantic models with annotated fields [libs/langgraph/tests/test_type_checking.py:62-65].

Plain classes lacking structure annotations are explicitly rejected [libs/langgraph/tests/test_type_checking.py:85-90].

```mermaid
graph TD
    State["State Definition\n[libs/langgraph/tests/test_type_checking.py]"] --> TD["TypedDictState\n[libs/langgraph/tests/test_type_checking.py:14]"]
    State --> DC["DataclassState\n[libs/langgraph/tests/test_type_checking.py:38]"]
    State --> BM["PydanticState\n[libs/langgraph/tests/test_type_checking.py:62]"]
    
    TD --> Compile["StateGraph.compile()\n[libs/langgraph/graph/state.py]"]
    DC --> Compile
    BM --> Compile

    Compile --> Validate["Contravariance & Schema Checks\n[libs/langgraph/tests/test_type_checking.py:143]"]

    style State fill:none,stroke:#333,stroke-width:2px
    style TD fill:none,stroke:#333,stroke-width:2px
    style DC fill:none,stroke:#333,stroke-width:2px
    style BM fill:none,stroke:#333,stroke-width:2px
    style Compile fill:none,stroke:#333,stroke-width:2px
    style Validate fill:none,stroke:#333,stroke-width:2px
```
*Figure 3: Schema validation pathways for different state structures.*

### Contravariance Rules for Node Inputs
When explicitly specifying `input_schema` on `StateGraph.add_node()`, LangGraph enforces contravariance principles:
* An input schema that matches or is broader than the graph state is **allowed** [libs/langgraph/tests/test_type_checking.py:153-157].
* An input schema that is narrower than the node's expected state schema causes a type checking failure [libs/langgraph/tests/test_type_checking.py:158-161].

**Sources:**
- `libs/langgraph/tests/test_type_checking.py:1-162`

---

## 5. Cross-Package Versioning and Breaking Changes

LangGraph is maintained as a monorepo containing multiple decoupled packages (`langgraph`, `langgraph-checkpoint`, `langgraph-sdk`, `langgraph-cli`, `langgraph-prebuilt`). Breaking changes across these packages are coordinated via semantic versioning principles and explicit deprecation periods.

### Beta APIs and Feature Flags
Features introduced in experimental states (such as custom run priorities in the Python SDK) utilize dedicated warning mechanisms like `LangGraphBetaWarning` to notify users of potential future signature updates [libs/sdk-py/langgraph_sdk/priority/__init__.py:30-36].

**Sources:**
- `libs/sdk-py/CHANGELOG.md:1-66`
- `libs/sdk-py/langgraph_sdk/priority/__init__.py:1-156`

---

# Page: Core Execution System

# Core Execution System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [libs/langgraph/langgraph/func/__init__.py](libs/langgraph/langgraph/func/__init__.py)
- [libs/langgraph/langgraph/graph/state.py](libs/langgraph/langgraph/graph/state.py)
- [libs/langgraph/langgraph/pregel/__init__.py](libs/langgraph/langgraph/pregel/__init__.py)
- [libs/langgraph/langgraph/pregel/_checkpoint.py](libs/langgraph/langgraph/pregel/_checkpoint.py)
- [libs/langgraph/langgraph/pregel/_loop.py](libs/langgraph/langgraph/pregel/_loop.py)
- [libs/langgraph/langgraph/pregel/_task_status.py](libs/langgraph/langgraph/pregel/_task_status.py)
- [libs/langgraph/langgraph/pregel/main.py](libs/langgraph/langgraph/pregel/main.py)
- [libs/langgraph/langgraph/types.py](libs/langgraph/langgraph/types.py)
- [libs/langgraph/tests/__snapshots__/test_pregel.ambr](libs/langgraph/tests/__snapshots__/test_pregel.ambr)
- [libs/langgraph/tests/__snapshots__/test_pregel_async.ambr](libs/langgraph/tests/__snapshots__/test_pregel_async.ambr)
- [libs/langgraph/tests/memory_assert.py](libs/langgraph/tests/memory_assert.py)
- [libs/langgraph/tests/test_delta_channel_exit_mode.py](libs/langgraph/tests/test_delta_channel_exit_mode.py)
- [libs/langgraph/tests/test_delta_channel_fork.py](libs/langgraph/tests/test_delta_channel_fork.py)
- [libs/langgraph/tests/test_delta_channel_supersteps_bound.py](libs/langgraph/tests/test_delta_channel_supersteps_bound.py)
- [libs/langgraph/tests/test_delta_channel_to_plain.py](libs/langgraph/tests/test_delta_channel_to_plain.py)
- [libs/langgraph/tests/test_delta_channel_update_state.py](libs/langgraph/tests/test_delta_channel_update_state.py)
- [libs/langgraph/tests/test_interrupt_state.py](libs/langgraph/tests/test_interrupt_state.py)
- [libs/langgraph/tests/test_pregel.py](libs/langgraph/tests/test_pregel.py)
- [libs/langgraph/tests/test_pregel_async.py](libs/langgraph/tests/test_pregel_async.py)
- [libs/langgraph/tests/test_state.py](libs/langgraph/tests/test_state.py)

</details>



This page provides an overview of the core graph execution engine in LangGraph, covering the Pregel computational model, builder and functional API patterns, and how internal components orchestrate graph execution. 

As a PARENT page, this document keeps technical details high-level and links to dedicated child pages for deep-dive implementations:
- [StateGraph API](#3.1) — Declarative schema definitions, node/edge registration, and the compilation process.
- [Functional API (@task and @entrypoint)](#3.2) — Function-based orchestration using decorators.
- [Pregel Execution Engine](#3.3) — Superstep loops, scheduling, and task execution internals.
- [State Management and Channels](#3.4) — Channel types (`LastValue`, `Topic`, `DeltaChannel`, etc.) and reducers.
- [Control Flow Primitives](#3.5) — Dynamic routing via `Command`, `Send`, and conditional edges.
- [Graph Composition and Nested Graphs](#3.6) — Subgraphs, namespacing, and x-ray introspection.
- [Human-in-the-Loop and Interrupts](#3.7) — Interruption hooks (`interrupt()`, `interrupt_before`) and resumes.
- [Error Handling, Retries and Timeouts](#3.8) — Policies for retries, trace policies, and error propagation.
- [Runtime and Dependency Injection](#3.9) — Runtime contexts, `InjectedState`, and configuration.
- [Caching System](#3.10) — `CachePolicy`, cache key generation, and TTL implementations.
- [Streaming Architecture](#3.11) — Stream modes (`values`, `updates`, `messages`, etc.) and stream transformers.

---

## Computational Model & Execution Engine

LangGraph executes applications using the **Pregel / Bulk Synchronous Parallel (BSP)** computational model. Graphs consist of actors (nodes) communicating via shared state slots (channels). Execution advances in discrete **supersteps**, where all actor writes from one superstep become visible at the start of the next.

Each superstep consists of three sequential phases orchestrated by execution loop components:
1. **Plan**: `prepare_next_tasks()` evaluates updated channels and schedules eligible node tasks [libs/langgraph/langgraph/pregel/_algo.py:128-128]().
2. **Execute**: `PregelRunner` runs scheduled node tasks concurrently [libs/langgraph/langgraph/pregel/_runner.py:74-74]().
3. **Update**: `apply_writes()` commits node outputs back into the channel store, applying reducers [libs/langgraph/langgraph/pregel/_algo.py:126-126]().

**Diagram: Pregel Engine Code Entity Mapping**
```mermaid
graph TD
    Loop["SyncPregelLoop / AsyncPregelLoop\n(pregel/_loop.py)"] -->|"calls"| Plan["prepare_next_tasks()\n(pregel/_algo.py)"]
    Loop -->|"submits"| Runner["PregelRunner\n(pregel/_runner.py)"]
    Runner -->|"invokes"| Tasks["PregelExecutableTask\n(types.py)"]
    Loop -->|"commits"| Writes["apply_writes()\n(pregel/_algo.py)"]
    Writes -->|"updates"| Channels["BaseChannel / DeltaChannel\n(channels/)"]
```
Sources: [libs/langgraph/langgraph/pregel/_algo.py:126-128](), [libs/langgraph/langgraph/pregel/_runner.py:74-74](), [libs/langgraph/langgraph/pregel/_loop.py:73-73]()

---

## Graph Definition Patterns

Graphs can be defined using either the declarative builder or the functional decorator approach. Both compile down to a unified `Pregel` runtime [libs/langgraph/langgraph/pregel/main.py:1-3]().

**Diagram: Definition APIs to Code Entities (`Pregel`)**
```mermaid
graph TD
    SG["StateGraph\n(graph/state.py)"] -->|"compile()"| CSG["CompiledStateGraph\n(graph/state.py)"]
    CSG -->|"subclasses"| P["Pregel\n(pregel/main.py)"]
    FA["@entrypoint\n(func/__init__.py)"] -->|"builds"| P
```
Sources: [libs/langgraph/langgraph/graph/state.py:131-200](), [libs/langgraph/langgraph/func/__init__.py:56-56](), [libs/langgraph/langgraph/pregel/main.py:1-3]()

### Declarative API (`StateGraph`)
`StateGraph` allows users to declare state schemas (via `TypedDict`, `dataclasses`, or Pydantic), add nodes with `.add_node()`, and connect them with `.add_edge()` or `.add_conditional_edges()`. Calling `.compile()` validates the structure and returns a `CompiledStateGraph` [libs/langgraph/langgraph/graph/state.py:131-200](). For details, see [StateGraph API](#3.1).

### Functional API (`@task` and `@entrypoint`)
The functional API uses `@entrypoint` and `@task` decorators to define graph workflows procedurally in Python 3.11+, automatically mapping function calls and futures into underlying Pregel tasks [libs/langgraph/langgraph/func/__init__.py:144-190](). For details, see [Functional API (@task and @entrypoint)](#3.2).

Sources: [libs/langgraph/langgraph/graph/state.py:131-200](), [libs/langgraph/langgraph/func/__init__.py:144-190]()

---

## Core Subsystems Overview

### Pregel Execution Engine & Loops
Managed by `SyncPregelLoop` and `AsyncPregelLoop` [libs/langgraph/langgraph/pregel/_loop.py:73-73](), the execution loop orchestrates supersteps, recursion limits, and checkpointer synchronization. For details, see [Pregel Execution Engine](#3.3).

Sources: [libs/langgraph/langgraph/pregel/_loop.py:73-73]()

### State Management and Channels
Data flows across nodes via channel classes such as `LastValue`, `Topic`, `BinaryOperatorAggregate`, and `DeltaChannel` [libs/langgraph/langgraph/channels/last_value.py:55-55](), [libs/langgraph/langgraph/channels/binop.py:52-52](), [libs/langgraph/langgraph/channels/delta.py:15-15](). For details, see [State Management and Channels](#3.4).

Sources: [libs/langgraph/langgraph/graph/state.py:51-59]()

### Control Flow and Routing
Advanced routing and dynamic parallelism are enabled through `Command`, `Send`, and conditional edges [libs/langgraph/langgraph/types.py:89-90](). For details, see [Control Flow Primitives](#3.5).

Sources: [libs/langgraph/langgraph/types.py:89-90]()

### Composition and Subgraphs
Graphs can contain other compiled graphs as nodes, supporting checkpoint namespacing and x-ray introspection. For details, see [Graph Composition and Nested Graphs](#3.6).

Sources: [libs/langgraph/langgraph/pregel/main.py:1-200]()

### Human-in-the-Loop & Interrupts
Execution can pause before or after specific nodes, or via programmatic calls to `interrupt()`, waiting for resumption values [libs/langgraph/langgraph/types.py:88-92](). For details, see [Human-in-the-Loop and Interrupts](#3.7).

Sources: [libs/langgraph/langgraph/types.py:88-92]()

### Error Handling, Retries, and Timeouts
Granular error handling is configured using `RetryPolicy`, `TimeoutPolicy`, and `TracePolicy` [libs/langgraph/langgraph/types.py:79-82](). For details, see [Error Handling, Retries and Timeouts](#3.8).

Sources: [libs/langgraph/langgraph/types.py:79-82]()

### Runtime and Dependency Injection
The `Runtime` object provides access to immutable context schemas, stores, and configuration options [libs/langgraph/langgraph/runtime.py:171-177](). For details, see [Runtime and Dependency Injection](#3.9).

Sources: [libs/langgraph/langgraph/runtime.py:171-177]()

### Caching System
Task outputs can be memoized using `CachePolicy` and `BaseCache` implementations to skip redundant node executions [libs/langgraph/langgraph/cache/base.py](). For details, see [Caching System](#3.10).

Sources: [libs/langgraph/langgraph/cache/base.py]()

### Streaming Architecture
Real-time observation is handled via multiple `StreamMode` options (`values`, `updates`, `messages`, etc.) and stream transformers [libs/langgraph/langgraph/types.py:131-145](), [libs/langgraph/stream/transformers.py](). For details, see [Streaming Architecture](#3.11).

Sources: [libs/langgraph/langgraph/types.py:131-145]()

---

# Page: StateGraph API

# StateGraph API

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [libs/langgraph/langgraph/func/__init__.py](libs/langgraph/langgraph/func/__init__.py)
- [libs/langgraph/langgraph/graph/message.py](libs/langgraph/langgraph/graph/message.py)
- [libs/langgraph/langgraph/graph/state.py](libs/langgraph/langgraph/graph/state.py)
- [libs/langgraph/langgraph/graph/ui.py](libs/langgraph/langgraph/graph/ui.py)
- [libs/langgraph/langgraph/pregel/__init__.py](libs/langgraph/langgraph/pregel/__init__.py)
- [libs/langgraph/langgraph/pregel/_messages.py](libs/langgraph/langgraph/pregel/_messages.py)
- [libs/langgraph/langgraph/pregel/_tools.py](libs/langgraph/langgraph/pregel/_tools.py)
- [libs/langgraph/langgraph/stream/_convert.py](libs/langgraph/langgraph/stream/_convert.py)
- [libs/langgraph/langgraph/types.py](libs/langgraph/langgraph/types.py)
- [libs/langgraph/tests/__snapshots__/test_pregel.ambr](libs/langgraph/tests/__snapshots__/test_pregel.ambr)
- [libs/langgraph/tests/__snapshots__/test_pregel_async.ambr](libs/langgraph/tests/__snapshots__/test_pregel_async.ambr)
- [libs/langgraph/tests/test_delta_channel_id_stability.py](libs/langgraph/tests/test_delta_channel_id_stability.py)
- [libs/langgraph/tests/test_messages_state.py](libs/langgraph/tests/test_messages_state.py)
- [libs/langgraph/tests/test_pregel.py](libs/langgraph/tests/test_pregel.py)
- [libs/langgraph/tests/test_pregel_async.py](libs/langgraph/tests/test_pregel_async.py)
- [libs/langgraph/tests/test_state.py](libs/langgraph/tests/test_state.py)
- [libs/langgraph/tests/test_stream_namespaces.py](libs/langgraph/tests/test_stream_namespaces.py)
- [libs/langgraph/tests/test_tool_stream_handler.py](libs/langgraph/tests/test_tool_stream_handler.py)

</details>



The `StateGraph` API provides a declarative interface for defining workflows where nodes communicate through a shared state. Each node reads from and writes to state channels, with optional reducer functions controlling how updates are aggregated. This API is the primary entry point for building LangGraph applications.

For information about the compiled graph execution, see [Pregel Execution Engine](3.3). For control flow mechanisms like `Command` and `Send`, see [Control Flow Primitives](3.5). For the functional API alternative using `@task` and `@entrypoint` decorators, see [Functional API (@task and @entrypoint)](3.2).

## Overview

`StateGraph` is a builder class that constructs a graph by:
1. Defining a state schema with optional reducer functions [libs/langgraph/langgraph/graph/state.py:130-199]().
2. Adding nodes (computation units) that transform state via `add_node` [libs/langgraph/langgraph/graph/state.py:359-572]().
3. Adding edges (routing) between nodes via `add_edge` and `add_conditional_edges` [libs/langgraph/langgraph/graph/state.py:574-715]().
4. Compiling to a `CompiledStateGraph` (which wraps a `Pregel` instance) for execution [libs/langgraph/langgraph/graph/state.py:782-1107]().

The graph communicates through channels derived from the state schema, with each state key mapping to a `BaseChannel` implementation that handles value storage and updates [libs/langgraph/langgraph/graph/state.py:882-967]().

Sources: [libs/langgraph/langgraph/graph/state.py:130-199](), [libs/langgraph/langgraph/graph/state.py:782-1107]()

## StateGraph Lifecycle

The lifecycle involves transitioning from a builder state to an executable `Pregel` instance.

Title: "StateGraph construction and execution flow"
```mermaid
graph LR
    Define["StateGraph<br/>(state_schema, context_schema)"]
    AddNodes["StateGraph.add_node()"]
    AddEdges["StateGraph.add_edge() / add_conditional_edges()"]
    Compile["StateGraph.compile()<br/>(checkpointer, store)"]
    Execute["CompiledStateGraph.invoke() / stream() / astream()"]
    
    Define --> AddNodes
    AddNodes --> AddEdges
    AddEdges --> Compile
    Compile --> Execute
```
Sources: [libs/langgraph/langgraph/graph/state.py:115-687](), [libs/langgraph/tests/test_pregel.py:104-139]()

## State Schema and Channels

The state schema defines the structure of shared state and how updates are aggregated. Each key in the schema maps to a `BaseChannel` implementation:

| Channel Type | Usage | Reducer Behavior |
|-------------|-------|-----------------|
| `LastValue` | Single value keys without reducers | Replaces previous value [libs/langgraph/langgraph/channels/last_value.py:1-55]() |
| `BinaryOperatorAggregate` | Keys with reducers (e.g., `operator.add`) | Aggregates values using reducer [libs/langgraph/langgraph/channels/binop.py:1-57]() |
| `Topic` | Multi-writer channels | Accumulates updates in sequence [libs/langgraph/langgraph/channels/topic.py:1-62]() |
| `EphemeralValue` | Temporary data | Not persisted to checkpoints [libs/langgraph/langgraph/channels/ephemeral_value.py:1-60]() |
| `UntrackedValue` | Non-snapshot data | Excluded from state snapshots [libs/langgraph/langgraph/channels/untracked_value.py:1-63]() |

Title: "State schema to channel mapping"
```mermaid
graph TD
    Schema["TypedDict or Pydantic<br/>(state_schema)"]
    GetChannels["StateGraph._get_channels()"]
    LastValue["LastValue<br/>(no reducer)"]
    BinOp["BinaryOperatorAggregate<br/>(with reducer)"]
    Managed["ManagedValueSpec<br/>(is_managed_value)"]
    
    Schema --> GetChannels
    GetChannels --> LastValue
    GetChannels --> BinOp
    GetChannels --> Managed
    
    LastValue --> |"Stores in"| ChannelsDict["channels: dict[str, BaseChannel]"]
    BinOp --> ChannelsDict
    Managed --> |"Stores in"| ManagedDict["managed: dict[str, ManagedValueSpec]"]
```
Sources: [libs/langgraph/langgraph/graph/state.py:205-207](), [libs/langgraph/langgraph/graph/state.py:882-967]()

## Class Definition

The `StateGraph` class maintains internal registries for nodes, edges, and branches before they are finalized during compilation [libs/langgraph/langgraph/graph/state.py:130-250]().

```python
class StateGraph(Generic[StateT, ContextT, InputT, OutputT]):
    nodes: dict[str, StateNodeSpec[Any, ContextT]]
    edges: set[tuple[str, str]]
    branches: defaultdict[str, dict[str, BranchSpec]]
    channels: dict[str, BaseChannel]
    managed: dict[str, ManagedValueSpec]
    waiting_edges: set[tuple[tuple[str, ...], str]]
    
    def __init__(
        self,
        state_schema: type[StateT],
        context_schema: type[ContextT] | None = None,
        *,
        input_schema: type[InputT] | None = None,
        output_schema: type[OutputT] | None = None,
    )
```

**Type Parameters:**
- `StateT`: The state schema (TypedDict, Pydantic model, or dataclass) [libs/langgraph/langgraph/graph/state.py:211]()
- `ContextT`: Runtime context schema for run-scoped immutable data [libs/langgraph/langgraph/graph/state.py:212]()
- `InputT`: Input schema (defaults to `StateT`) [libs/langgraph/langgraph/graph/state.py:213]()
- `OutputT`: Output schema (defaults to `StateT`) [libs/langgraph/langgraph/graph/state.py:214]()

Sources: [libs/langgraph/langgraph/graph/state.py:130-250]()

## Adding Nodes

Nodes are computation units that receive state as input and return partial state updates. The `add_node` method handles registration of functions or `Runnable` objects into the graph's `nodes` dictionary [libs/langgraph/langgraph/graph/state.py:359-572]().

**Input Schema Inference:**
If a node function has type hints, `StateGraph` attempts to infer the input schema from the first parameter using `get_type_hints` [libs/langgraph/langgraph/graph/state.py:441-445]().

Title: "Node input schema resolution"
```mermaid
graph TD
    AddNode["StateGraph.add_node()"]
    HasInputSchema{input_schema<br/>provided?}
    HasTypeHints{Type hints<br/>on function?}
    InferSchema["get_type_hints()"]
    UseProvided["Use provided schema"]
    UseState["Use state_schema"]
    CreateSpec["StateNodeSpec"]
    
    AddNode --> HasInputSchema
    HasInputSchema -->|Yes| UseProvided
    HasInputSchema -->|No| HasTypeHints
    HasTypeHints -->|Yes| InferSchema
    HasTypeHints -->|No| UseState
    UseProvided --> CreateSpec
    InferSchema --> CreateSpec
    UseState --> CreateSpec
```
Sources: [libs/langgraph/langgraph/graph/state.py:359-572](), [libs/langgraph/tests/test_state.py:64-115]()

## Adding Edges

### Regular Edges
Regular edges define transitions between nodes. They are stored in the `edges` set or `waiting_edges` if multiple source nodes are provided [libs/langgraph/langgraph/graph/state.py:574-626]().

**Edge Constraints:**
- `START` and `END` are virtual nodes used to mark boundaries [libs/langgraph/langgraph/constants.py:60]().
- All referenced nodes must exist, which is validated during `compile()` [libs/langgraph/langgraph/graph/state.py:804-814]().

### Conditional Edges
Conditional edges enable dynamic routing based on state or node output. They use `BranchSpec` to manage routing logic [libs/langgraph/langgraph/graph/state.py:628-715]().

Sources: [libs/langgraph/langgraph/graph/state.py:574-715]()

## Compilation

The `compile` method transforms the builder into a `CompiledStateGraph`, which inherits from `Pregel` [libs/langgraph/langgraph/graph/state.py:782-1107]().

Title: "Compilation stages in Code Entity Space"
```mermaid
graph TD
    Validate["StateGraph.compile()"]
    CreateChannels["StateGraph._get_channels()"]
    WrapNodes["PregelNode"]
    CreateBranches["BranchSpec"]
    CreatePregelInstance["Pregel"]
    
    Validate --> CreateChannels
    CreateChannels --> WrapNodes
    WrapNodes --> CreateBranches
    CreateBranches --> CreatePregelInstance
    
    subgraph "Internal Logic"
        Validate
        CreateChannels
        WrapNodes
        CreateBranches
    end
```

**Compilation Parameters:**

| Parameter | Type | Description |
|-----------|------|-------------|
| `checkpointer` | `Checkpointer` | Enables state persistence (e.g., `InMemorySaver`) [libs/langgraph/langgraph/graph/state.py:793](). |
| `store` | `BaseStore` | Cross-thread persistent memory [libs/langgraph/langgraph/graph/state.py:794](). |
| `interrupt_before` | `list[str] \| All` | Nodes to interrupt before execution [libs/langgraph/langgraph/graph/state.py:795](). |
| `interrupt_after` | `list[str] \| All` | Nodes to interrupt after execution [libs/langgraph/langgraph/graph/state.py:796](). |

Sources: [libs/langgraph/langgraph/graph/state.py:782-1107](), [libs/langgraph/tests/test_pregel.py:104-139]()

## State Reducers

Reducers control how multiple updates to the same state key are aggregated. If a key is `Annotated` with a function, `StateGraph` creates a `BinaryOperatorAggregate` channel [libs/langgraph/langgraph/graph/state.py:882-967]().

**Special Reducers:**
- `add_messages`: Merges message lists, handling ID deduplication and `RemoveMessage` objects [libs/langgraph/langgraph/graph/message.py:68-186]().
- `operator.add`: Used for simple accumulation (e.g., list appending) [libs/langgraph/tests/test_pregel.py:225]().

Title: "Channel selection logic in Code Entity Space"
```mermaid
graph LR
    StateKey["State Schema Key"]
    HasAnnotated{Annotated?}
    IsManagedValue{is_managed_value?}
    
    LastValueChan["LastValue"]
    BinOpChan["BinaryOperatorAggregate"]
    ManagedSpec["ManagedValueSpec"]
    
    StateKey --> HasAnnotated
    HasAnnotated -->|No| IsManagedValue
    HasAnnotated -->|Yes| BinOpChan
    IsManagedValue -->|No| LastValueChan
    IsManagedValue -->|Yes| ManagedSpec
```
Sources: [libs/langgraph/langgraph/graph/state.py:882-967]()

## Graph Validation

Validation occurs during `compile()` to ensure structural integrity [libs/langgraph/langgraph/graph/state.py:782-860]().

Title: "Compilation validation flow"
```mermaid
graph TD
    CompileStart["StateGraph.compile()"]
    ValidateEdges["Validate Node Existence"]
    ValidateReducers["Validate Reducer Signatures"]
    ValidateManagedIO["Check Managed Channels"]
    BuildChannels["_get_channels()"]
    BuildNodes["PregelNode generation"]
    
    CompileStart --> ValidateEdges
    ValidateEdges --> ValidateReducers
    ValidateReducers --> ValidateManagedIO
    ValidateManagedIO --> BuildChannels
    BuildChannels --> BuildNodes
    
    ValidateEdges -->|Missing Node| RaiseValueError["ValueError"]
    ValidateReducers -->|Invalid Sig| RaiseValueError
```
Sources: [libs/langgraph/langgraph/graph/state.py:782-860](), [libs/langgraph/tests/test_pregel.py:104-139]()

## Graph Visualization

`CompiledStateGraph` provides visualization through the `get_graph()` method, which returns a `langchain_core.runnables.graph.Graph` object [libs/langgraph/langgraph/graph/state.py:1109-1193]().

- `draw_mermaid()`: Generates Mermaid string.
- `draw_mermaid_png()`: Generates PNG via Mermaid.
- `to_json()`: Returns JSON representation.

Sources: [libs/langgraph/langgraph/graph/state.py:1109-1193]()

---

# Page: Functional API (@task and @entrypoint)

# Functional API (@task and @entrypoint)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [libs/langgraph/langgraph/func/__init__.py](libs/langgraph/langgraph/func/__init__.py)
- [libs/langgraph/langgraph/graph/state.py](libs/langgraph/langgraph/graph/state.py)
- [libs/langgraph/langgraph/pregel/__init__.py](libs/langgraph/langgraph/pregel/__init__.py)
- [libs/langgraph/langgraph/pregel/_call.py](libs/langgraph/langgraph/pregel/_call.py)
- [libs/langgraph/langgraph/types.py](libs/langgraph/langgraph/types.py)
- [libs/langgraph/tests/__snapshots__/test_pregel.ambr](libs/langgraph/tests/__snapshots__/test_pregel.ambr)
- [libs/langgraph/tests/__snapshots__/test_pregel_async.ambr](libs/langgraph/tests/__snapshots__/test_pregel_async.ambr)
- [libs/langgraph/tests/test_pregel.py](libs/langgraph/tests/test_pregel.py)
- [libs/langgraph/tests/test_pregel_async.py](libs/langgraph/tests/test_pregel_async.py)
- [libs/langgraph/tests/test_state.py](libs/langgraph/tests/test_state.py)

</details>



This page documents the `@task` and `@entrypoint` decorators from `langgraph.func`, which allow composing LangGraph workflows entirely in Python without explicitly constructing a `StateGraph`. Like `StateGraph`, both decorators ultimately compile down to a `Pregel` instance—the same core execution engine that powers all LangGraph graphs.

For the explicit graph builder pattern, see [StateGraph API (3.1)](). For the Pregel execution engine that runs both models, see [Pregel Execution Engine (3.3)]().

---

## Overview

Both decorators are defined in `langgraph.func` [libs/langgraph/langgraph/func/__init__.py:56](). They provide a functional interface to the underlying Pregel orchestration system, enabling developers to use native Python control flow (loops, conditionals) while retaining LangGraph's persistence and parallelization features.

| Decorator | Role | Returns |
|-----------|------|---------|
| `@task` | Unit of work, schedulable as a concurrent future | `_TaskFunction[P, T]` wrapping a `SyncAsyncFuture[T]` [libs/langgraph/langgraph/func/__init__.py:59-86]() |
| `@entrypoint` | Top-level workflow; the graph's entry and exit point | `Pregel` instance [libs/langgraph/langgraph/func/__init__.py:471-492]() |

**Comparison with `StateGraph`:**

| Aspect | `StateGraph` | Functional API |
|--------|-------------|----------------|
| Structure definition | Explicit nodes + edges [libs/langgraph/langgraph/graph/state.py:201-207]() | Python control flow (loops, if/else) |
| State | Typed dict / schema channels [libs/langgraph/langgraph/graph/state.py:131-138]() | Function arguments and return values |
| Parallelism | Multiple nodes in same superstep | Multiple `@task` futures dispatched before `.result()` [libs/langgraph/langgraph/func/__init__.py:180-188]() |
| Default stream mode | `"updates"` [libs/langgraph/langgraph/types.py:125]() | `"updates"` [libs/langgraph/langgraph/types.py:125]() |
| Compilation | `builder.compile()` [libs/langgraph/langgraph/graph/state.py:93]() | Automatic via decorator [libs/langgraph/langgraph/func/__init__.py:471]() |

Sources: [libs/langgraph/langgraph/func/__init__.py:56-86](), [libs/langgraph/langgraph/graph/state.py:131-207](), [libs/langgraph/langgraph/types.py:120-132]()

---

## Key Code Entities

The functional API maps Python functions to `Pregel` nodes and channels.

### Class Relationships

```mermaid
classDiagram
    class entrypoint {
        +checkpointer: BaseCheckpointSaver
        +store: BaseStore
        +context_schema: type
        +__call__(func) Pregel
    }
    class final["entrypoint.final[R, S]"] {
        +value: R
        +save: S
    }
    class _TaskFunction {
        +func: Callable
        +retry_policy: Sequence[RetryPolicy]
        +cache_policy: CachePolicy
        +__call__(*args) SyncAsyncFuture
    }
    class SyncAsyncFuture {
        +result() T
    }
    class Pregel {
        +invoke()
        +ainvoke()
        +stream()
        +astream()
    }

    entrypoint --> final : "defines nested class"
    entrypoint ..> Pregel : "compiles via __call__"
    _TaskFunction ..> SyncAsyncFuture : "returns on call"
    Pregel ..> SyncAsyncFuture : "managed by PregelRunner"
```

Sources: [libs/langgraph/langgraph/func/__init__.py:47-492](), [libs/langgraph/langgraph/pregel/__init__.py:1-2](), [libs/langgraph/langgraph/pregel/_runner.py:59-60]()

---

## `@task` Decorator

**Source:** [libs/langgraph/langgraph/func/__init__.py:132-217]()

`@task` wraps a sync or async function in a `_TaskFunction`. Calling the wrapped function schedules execution within the current Pregel superstep and returns a `SyncAsyncFuture[T]`.

### Parameters

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `name` | `str \| None` | `None` | Override task name; defaults to `func.__name__` [libs/langgraph/langgraph/func/__init__.py:67-79]() |
| `retry_policy` | `RetryPolicy \| Sequence[RetryPolicy] \| None` | `None` | Retry configuration on failure [libs/langgraph/langgraph/func/__init__.py:160]() |
| `cache_policy` | `CachePolicy \| None` | `None` | Cache configuration for results [libs/langgraph/langgraph/func/__init__.py:161]() |
| `timeout` | `float \| timedelta \| TimeoutPolicy \| None` | `None` | Execution timeout; supported for async tasks [libs/langgraph/langgraph/func/__init__.py:162-168]() |

### Execution and Parallelism

Calling a task returns a future. To run tasks in parallel, dispatch them and then collect results:

```python
# Dispatched in parallel
futures = [my_task(i) for i in range(3)]
# Block/Await for results
results = [f.result() for f in futures] 
```

Tasks can only be called from inside an `@entrypoint` or a `StateGraph` node [libs/langgraph/langgraph/func/__init__.py:150-156]().

Sources: [libs/langgraph/langgraph/func/__init__.py:59-217]()

---

## `@entrypoint` Decorator

**Source:** [libs/langgraph/langgraph/func/__init__.py:228-492]()

The `@entrypoint` decorator transforms a Python function into a `Pregel` instance. It manages the lifecycle of the workflow, including checkpointing and dependency injection.

### Parameters

| Parameter | Type | Description |
|-----------|------|-------------|
| `checkpointer` | `Checkpointer` | Enables persistence across invocations [libs/langgraph/langgraph/func/__init__.py:255]() |
| `store` | `BaseStore \| None` | Cross-thread key-value store [libs/langgraph/langgraph/func/__init__.py:256]() |
| `context_schema` | `type[ContextT] \| None` | Schema for run-scoped context [libs/langgraph/langgraph/func/__init__.py:258]() |

### Runtime Injection and Special Arguments

Entrypoints can receive injected parameters by including them in the function signature:

- `config`: The `RunnableConfig` for the current run.
- `previous`: The return value from the prior invocation (requires a checkpointer) [libs/langgraph/langgraph/func/__init__.py:25]().
- `runtime`: A `Runtime` object containing `context`, `store`, and `stream_writer`.

Sources: [libs/langgraph/langgraph/func/__init__.py:228-310]()

---

## Compilation to Pregel

When `@entrypoint` is applied to a function, it compiles it into a `Pregel` object by mapping the function logic to a `PregelNode` and setting up appropriate channels.

### Compilation Flow

```mermaid
flowchart TD
    FUNC["UserFunction(@entrypoint)"] -->|"entrypoint.__call__"| GRFE["get_runnable_for_entrypoint\n[libs/langgraph/langgraph/pregel/_call.py:41]"]
    GRFE -->|"Wraps logic"| RUNNABLE["RunnableCallable"]
    RUNNABLE --> PN["PregelNode\n[libs/langgraph/langgraph/pregel/_read.py:74]"]
    PN --> PREGEL["Pregel\n[libs/langgraph/langgraph/pregel/main.py:1]"]
    
    subgraph Channels
        INPUT["EphemeralValue\n[libs/langgraph/langgraph/channels/ephemeral_value.py:1]"]
        PREV["LastValue(PREVIOUS)\n[libs/langgraph/langgraph/channels/last_value.py:1]"]
        OUTPUT["LastValue(Output)\n[libs/langgraph/langgraph/channels/last_value.py:1]"]
    end
    
    INPUT --> PREGEL
    PREV --> PREGEL
    OUTPUT --> PREGEL
```

Sources: [libs/langgraph/langgraph/func/__init__.py:471-492](), [libs/langgraph/langgraph/pregel/_call.py:41](), [libs/langgraph/langgraph/pregel/_read.py:74]()

### Task Scheduling Sequence

```mermaid
sequenceDiagram
    participant EP as "@entrypoint Function"
    participant TF as "_TaskFunction\n[libs/langgraph/langgraph/func/__init__.py:59]"
    participant CALL as "_call_with_options\n[libs/langgraph/langgraph/pregel/_call.py:40]"
    participant RUNNER as "PregelRunner\n[libs/langgraph/langgraph/pregel/_runner.py:59]"

    EP->>TF: my_task(data)
    TF->>CALL: call(func, args)
    CALL->>RUNNER: submit task
    CALL-->>EP: SyncAsyncFuture
    note over EP: Work continues...
    EP->>EP: future.result()
    RUNNER-->>EP: return T
```

Sources: [libs/langgraph/langgraph/func/__init__.py:86-94](), [libs/langgraph/langgraph/pregel/_runner.py:59-60](), [libs/langgraph/langgraph/pregel/_call.py:40]()

---

## State and Persistence

### `entrypoint.final`

To decouple the value returned to the user from the value saved for the next invocation (the `previous` parameter), use `entrypoint.final` [libs/langgraph/langgraph/func/__init__.py:430-469]().

| Field | Description |
|-------|-------------|
| `value` | The result returned by `invoke()` or `stream()` |
| `save` | The value persisted to the checkpoint as `PREVIOUS` |

### Channel Layout

The functional API uses a specific channel layout to mimic standard function behavior:

| Channel | Type | Role |
|---------|------|------|
| Input | `EphemeralValue` | Holds the input for the current superstep [libs/langgraph/langgraph/func/__init__.py:32]() |
| `PREVIOUS` | `LastValue` | Persists state across threads/checkpoints [libs/langgraph/langgraph/func/__init__.py:25]() |
| Output | `LastValue` | Captures the final return value [libs/langgraph/langgraph/func/__init__.py:33]() |

Sources: [libs/langgraph/langgraph/func/__init__.py:25-33](), [libs/langgraph/langgraph/channels/ephemeral_value.py:1-5](), [libs/langgraph/langgraph/channels/last_value.py:1-5]()

---

## Streaming and Interrupts

- **Streaming**: Functional API supports all `StreamMode` values. `"values"` mode emits the final result, while `"updates"` emits individual task results [libs/langgraph/langgraph/types.py:120-134]().
- **Interrupts**: The `interrupt()` function can be used within tasks or entrypoints to pause execution. Resuming triggers a replay of completed tasks from the checkpoint [libs/langgraph/langgraph/types.py:81](), [libs/langgraph/langgraph/func/__init__.py:312-325]().
- **Drain Requests**: The `RunControl.request_drain()` method can be used within an entrypoint to request a graceful stop while allowing currently scheduled tasks to finish [libs/langgraph/langgraph/runtime.py:75](). This allows inflight call scheduling to complete before the graph exits [libs/langgraph/tests/test_pregel.py:140-160]().

Sources: [libs/langgraph/langgraph/types.py:81-134](), [libs/langgraph/langgraph/func/__init__.py:312-325](), [libs/langgraph/tests/test_pregel.py:140-160]()

---

# Page: Pregel Execution Engine

# Pregel Execution Engine

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [libs/langgraph/langgraph/_internal/_constants.py](libs/langgraph/langgraph/_internal/_constants.py)
- [libs/langgraph/langgraph/_internal/_runnable.py](libs/langgraph/langgraph/_internal/_runnable.py)
- [libs/langgraph/langgraph/graph/_node.py](libs/langgraph/langgraph/graph/_node.py)
- [libs/langgraph/langgraph/pregel/_algo.py](libs/langgraph/langgraph/pregel/_algo.py)
- [libs/langgraph/langgraph/pregel/_checkpoint.py](libs/langgraph/langgraph/pregel/_checkpoint.py)
- [libs/langgraph/langgraph/pregel/_loop.py](libs/langgraph/langgraph/pregel/_loop.py)
- [libs/langgraph/langgraph/pregel/_read.py](libs/langgraph/langgraph/pregel/_read.py)
- [libs/langgraph/langgraph/pregel/_retry.py](libs/langgraph/langgraph/pregel/_retry.py)
- [libs/langgraph/langgraph/pregel/_runner.py](libs/langgraph/langgraph/pregel/_runner.py)
- [libs/langgraph/langgraph/pregel/_task_status.py](libs/langgraph/langgraph/pregel/_task_status.py)
- [libs/langgraph/langgraph/pregel/_utils.py](libs/langgraph/langgraph/pregel/_utils.py)
- [libs/langgraph/langgraph/pregel/main.py](libs/langgraph/langgraph/pregel/main.py)
- [libs/langgraph/tests/memory_assert.py](libs/langgraph/tests/memory_assert.py)
- [libs/langgraph/tests/test_algo.py](libs/langgraph/tests/test_algo.py)
- [libs/langgraph/tests/test_delta_channel_exit_mode.py](libs/langgraph/tests/test_delta_channel_exit_mode.py)
- [libs/langgraph/tests/test_delta_channel_fork.py](libs/langgraph/tests/test_delta_channel_fork.py)
- [libs/langgraph/tests/test_delta_channel_supersteps_bound.py](libs/langgraph/tests/test_delta_channel_supersteps_bound.py)
- [libs/langgraph/tests/test_delta_channel_to_plain.py](libs/langgraph/tests/test_delta_channel_to_plain.py)
- [libs/langgraph/tests/test_delta_channel_update_state.py](libs/langgraph/tests/test_delta_channel_update_state.py)
- [libs/langgraph/tests/test_interrupt_state.py](libs/langgraph/tests/test_interrupt_state.py)
- [libs/langgraph/tests/test_retry.py](libs/langgraph/tests/test_retry.py)
- [libs/langgraph/tests/test_runnable.py](libs/langgraph/tests/test_runnable.py)
- [libs/langgraph/tests/test_subgraph_detection.py](libs/langgraph/tests/test_subgraph_detection.py)
- [libs/langgraph/tests/test_trace_policy.py](libs/langgraph/tests/test_trace_policy.py)

</details>



## Purpose and Scope

The Pregel execution engine is the core runtime responsible for orchestrating stateful graph execution in LangGraph. It implements a Bulk Synchronous Parallel (BSP) model inspired by Google's Pregel architecture, managing step-by-step execution, concurrent task scheduling, state synchronization via channels, and checkpoint durability.

This page provides full technical documentation on the internal modules that comprise the engine:
- **`_loop.py`**: Controls the high-level execution loops (`SyncPregelLoop`, `AsyncPregelLoop`) and superstep lifecycle.
- **`_algo.py`**: Implements core graph algorithms including task preparation (`prepare_next_tasks`), state writes (`apply_writes`), and local reads (`local_read`).
- **`_runner.py`**: Manages concurrent execution batches via `PregelRunner` and `FuturesDict`.
- **`_executor.py`**: Provides background execution wrappers (`BackgroundExecutor`, `AsyncBackgroundExecutor`, `Submit`).
- **`_call.py`**: Handles runnable resolution and invocation binding for individual tasks (`get_runnable_for_task`).
- **`_read.py`**: Defines `PregelNode` bindings, input reading, and default node behaviors.

Sources: [libs/langgraph/langgraph/pregel/_loop.py:158-223](), [libs/langgraph/langgraph/pregel/_algo.py:92-120](), [libs/langgraph/langgraph/pregel/_runner.py:72-196](), [libs/langgraph/langgraph/pregel/_executor.py:1-117](), [libs/langgraph/langgraph/pregel/_call.py:1-131](), [libs/langgraph/langgraph/pregel/_read.py:1-158]()

---

## Execution Model and Code Entity Mapping

The engine operates on a discrete superstep cycle. Each superstep transitions the graph state through three distinct phases: **Plan**, **Execute**, and **Update**. 

The diagram below bridges natural language execution concepts to the underlying code entities across the engine modules.

### Pregel Execution Architecture and Code Mapping

```mermaid
graph TB
    subgraph "Phase1Plan["Phase 1: Plan (libs/langgraph/pregel/_algo.py)"]"
        PrepareTasks["prepare_next_tasks()"] --> BuildTasks["PregelExecutableTask"]
    end

    subgraph "Phase2Execute["Phase 2: Execute (libs/langgraph/pregel/_runner.py & _executor.py)"]"
        RunTick["PregelRunner.tick()"] --> Futures["FuturesDict"]
        Futures --> SubmitTask["Submit (BackgroundExecutor)"]
        SubmitTask --> BindTask["get_runnable_for_task() [libs/langgraph/langgraph/pregel/_call.py]"]
        BindTask --> NodeProc["PregelNode [libs/langgraph/langgraph/pregel/_read.py]"]
    end

    subgraph "Phase3Update["Phase 3: Update (libs/langgraph/pregel/_algo.py & _checkpoint.py)"]"
        ApplyWrites["apply_writes()"] --> CreateCP["create_checkpoint()"]
    end

    LoopOrch["SyncPregelLoop / AsyncPregelLoop [libs/langgraph/langgraph/pregel/_loop.py]"] --> PrepareTasks
    PrepareTasks --> RunTick
    RunTick --> ApplyWrites
    ApplyWrites --> LoopOrch
```
Sources: [libs/langgraph/langgraph/pregel/_loop.py:158-223](), [libs/langgraph/langgraph/pregel/_algo.py:92-120](), [libs/langgraph/langgraph/pregel/_runner.py:132-196](), [libs/langgraph/langgraph/pregel/_executor.py:1-117](), [libs/langgraph/langgraph/pregel/_call.py:1-131](), [libs/langgraph/langgraph/pregel/_read.py:97-148]()

---

## Module Orchestration and Data Flow

Execution is coordinated across primary internal files within `langgraph.pregel`. The interactions between these modules govern how nodes are triggered, how tasks are compiled into runnables, and how writes are applied back to channels.

### Module Relationship Diagram

```mermaid
graph LR
    subgraph "Orchestration"
        Loop["_loop.py<br/>(SyncPregelLoop, AsyncPregelLoop)"]
    end

    subgraph "Algorithm & State"
        Algo["_algo.py<br/>(prepare_next_tasks, apply_writes, local_read)"]
        Checkpoint["_checkpoint.py<br/>(create_checkpoint)"]
    end

    subgraph "Execution & Runner"
        Runner["_runner.py<br/>(PregelRunner, FuturesDict)"]
        Executor["_executor.py<br/>(BackgroundExecutor)"]
    end

    subgraph "Nodes & Callables"
        Read["_read.py<br/>(PregelNode)"]
        Call["_call.py<br/>(get_runnable_for_task)"]
    end

    Loop -->|Plans tasks| Algo
    Algo -->|Instantiates| Read
    Loop -->|Delegates execution| Runner
    Runner -->|Submits background work| Executor
    Runner -->|Resolves executables| Call
    Call -->|Wraps| Read
    Loop -->|Commits writes| Algo
    Algo -->|Persists via| Checkpoint
```
Sources: [libs/langgraph/langgraph/pregel/_loop.py:158-223](), [libs/langgraph/langgraph/pregel/_algo.py:92-222](), [libs/langgraph/langgraph/pregel/_runner.py:132-196](), [libs/langgraph/langgraph/pregel/_executor.py:1-117](), [libs/langgraph/langgraph/pregel/_call.py:1-131](), [libs/langgraph/langgraph/pregel/_read.py:97-148]()

---

## Task Scheduling and Preparation (`_algo.py`, `_read.py`, `_call.py`)

At the beginning of each superstep, `prepare_next_tasks` examines the current channel versions and states to determine which nodes should fire [libs/langgraph/langgraph/pregel/_algo.py:92-120]().

### Task Preparation Workflow
1. **Trigger Evaluation**: `prepare_next_tasks` checks which channels have been updated since the node was last executed. Nodes subscribed to these channels via `PregelNode` are targeted [libs/langgraph/langgraph/pregel/_read.py:97-148]().
2. **Task Instantiation**: For each triggered node, a `PregelExecutableTask` is created, encapsulating its unique ID, node name, input payload, and configuration [libs/langgraph/langgraph/pregel/_algo.py:111-119]().
3. **Runnable Binding**: `get_runnable_for_task` in `_call.py` binds the node's underlying runnable with the correct configuration context, injectors (`BaseStore`, `Runtime`), and stream writers [libs/langgraph/langgraph/pregel/_call.py:1-131]().
4. **Local Reading**: During execution, conditional edges use `local_read` from `_algo.py` to inspect state updates scoped specifically to the task's pending writes without polluting global channels [libs/langgraph/langgraph/pregel/_algo.py:189-222]().

Sources: [libs/langgraph/langgraph/pregel/_algo.py:92-222](), [libs/langgraph/langgraph/pregel/_call.py:1-131](), [libs/langgraph/langgraph/pregel/_read.py:97-148]()

---

## Execution and Concurrency Management (`_runner.py`, `_executor.py`, `_retry.py`)

Once tasks are prepared, `PregelRunner` coordinates their parallel execution [libs/langgraph/langgraph/pregel/_runner.py:132-196]().

- **`PregelRunner` and `FuturesDict`**: `PregelRunner.tick()` initializes a `FuturesDict` container that tracks asynchronous or thread-pooled task futures, registering completion callbacks to trigger state commits automatically [libs/langgraph/langgraph/pregel/_runner.py:72-196]().
- **Background Execution (`_executor.py`)**: `BackgroundExecutor` and `AsyncBackgroundExecutor` provide submission primitives (`Submit`) that allow tasks to execute concurrently in thread pools or event loops while respecting recursion limits and timeouts [libs/langgraph/langgraph/pregel/_executor.py:1-117]().
- **Retry Handling**: Failed node executions are intercepted by retry policies defined in `_retry.py`, managing exponential backoff, attempt scopes (`_TimedAttemptScope`), and timeout policies [libs/langgraph/langgraph/pregel/_retry.py:47-193]().

Sources: [libs/langgraph/langgraph/pregel/_runner.py:72-196](), [libs/langgraph/langgraph/pregel/_executor.py:1-117](), [libs/langgraph/langgraph/pregel/_retry.py:47-193]()

---

## State Updates and Channel Synchronization (`_algo.py`, `_checkpoint.py`, `_loop.py`)

When tasks complete, their output writes are gathered and committed back to the graph's channel state.

- **`apply_writes`**: Located in `_algo.py`, this function processes all pending writes produced by tasks during the superstep, updating channel values and bumping channel version counters [libs/langgraph/langgraph/pregel/_algo.py:126-130]().
- **Checkpointing (`_checkpoint.py`)**: `create_checkpoint` packages channel values, channel versions, and version-seen metadata into a new `Checkpoint` record, which is persisted via the configured `BaseCheckpointSaver` [libs/langgraph/langgraph/pregel/_checkpoint.py:45-54]().
- **DeltaChannel Optimization**: For reducer channels handling large histories (such as message lists), `DeltaChannel` avoids full serialization per step by storing delta snapshots and reconstructing state dynamically via ancestor walks [libs/langgraph/langgraph/channels/delta.py:25-158](), [libs/langgraph/langgraph/pregel/_checkpoint.py:90-117]().

Sources: [libs/langgraph/langgraph/pregel/_algo.py:126-130](), [libs/langgraph/langgraph/pregel/_checkpoint.py:45-54](), [libs/langgraph/langgraph/channels/delta.py:25-158]()

---

# Page: State Management and Channels

# State Management and Channels

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [libs/langgraph/langgraph/channels/__init__.py](libs/langgraph/langgraph/channels/__init__.py)
- [libs/langgraph/langgraph/channels/any_value.py](libs/langgraph/langgraph/channels/any_value.py)
- [libs/langgraph/langgraph/channels/base.py](libs/langgraph/langgraph/channels/base.py)
- [libs/langgraph/langgraph/channels/binop.py](libs/langgraph/langgraph/channels/binop.py)
- [libs/langgraph/langgraph/channels/delta.py](libs/langgraph/langgraph/channels/delta.py)
- [libs/langgraph/langgraph/channels/ephemeral_value.py](libs/langgraph/langgraph/channels/ephemeral_value.py)
- [libs/langgraph/langgraph/channels/last_value.py](libs/langgraph/langgraph/channels/last_value.py)
- [libs/langgraph/langgraph/channels/named_barrier_value.py](libs/langgraph/langgraph/channels/named_barrier_value.py)
- [libs/langgraph/langgraph/channels/topic.py](libs/langgraph/langgraph/channels/topic.py)
- [libs/langgraph/langgraph/channels/untracked_value.py](libs/langgraph/langgraph/channels/untracked_value.py)
- [libs/langgraph/langgraph/managed/base.py](libs/langgraph/langgraph/managed/base.py)
- [libs/langgraph/langgraph/managed/is_last_step.py](libs/langgraph/langgraph/managed/is_last_step.py)
- [libs/langgraph/tests/test_channels.py](libs/langgraph/tests/test_channels.py)

</details>



## Purpose and Scope

This document describes LangGraph's channel system, which provides the core state management primitives for graphs. Channels control how state flows between nodes, how concurrent updates are resolved, and how state persists across graph executions.

For information about the StateGraph API that uses channels, see [StateGraph API](3.1). For information about checkpointing and state persistence, see [Checkpointing Architecture](4.1). For control flow primitives that interact with state, see [Control Flow Primitives](3.5).

## Channel System Overview

Channels are the fundamental abstraction for state management in LangGraph. Each key in a graph's state schema maps to a channel that governs how that key's value is read, updated, and persisted.

### Channels in the Execution Architecture

The diagram below illustrates how state defined in a schema is transformed into runtime `BaseChannel` instances and managed by the `Pregel` loop, mapping system concepts directly to their code entities.

Title: "Channel Execution and Data Flow"

```mermaid
graph TB
    StateSchema["TypedDict State Schema"]
    ChannelMap["StateGraph.channels"]
    Channels["BaseChannel Instances<br/>(LastValue, BinaryOperatorAggregate, DeltaChannel)"]
    
    ChannelRead["read_channels()"]
    ChannelWrite["ChannelWrite.do_write()"]
    ChannelUpdate["BaseChannel.update()"]
    
    Checkpointer["BaseCheckpointSaver"]
    ChannelValues["Checkpoint.channel_values"]
    ChannelVersions["Checkpoint.channel_versions"]
    
    StateSchema -->|compiled by| ChannelMap
    ChannelMap -->|instantiates| Channels
    
    Channels -->|supplies input via| ChannelRead
    ChannelRead -->|input to node| NodeExecution["PregelNode"]
    NodeExecution -->|writes via| ChannelWrite
    ChannelWrite -->|invokes| ChannelUpdate
    
    ChannelUpdate -->|mutates state| Channels
    Channels -->|checkpoint()| ChannelValues
    Channels -->|versions tracked| ChannelVersions
    ChannelValues -->|persisted by| Checkpointer
    ChannelVersions -->|persisted by| Checkpointer
```

Sources: [libs/langgraph/langgraph/channels/base.py:19-121](), [libs/langgraph/langgraph/channels/binop.py:66-74](), [libs/langgraph/langgraph/channels/delta.py:25-66]()

### Channel Interface

All channels implement the `BaseChannel` interface, which defines the lifecycle of state within a single superstep and across checkpoints.

- **`update(values)`**: Applies a sequence of updates to the channel [libs/langgraph/langgraph/channels/base.py:90-99]().
- **`get()`**: Retrieves the current value [libs/langgraph/langgraph/channels/base.py:70-73]().
- **`checkpoint()`**: Returns a serializable representation [libs/langgraph/langgraph/channels/base.py:49-59]().
- **`from_checkpoint(checkpoint)`**: Restores a new channel instance from a checkpoint [libs/langgraph/langgraph/channels/base.py:61-65]().

Title: "Channel Class Hierarchy"

```mermaid
classDiagram
    class BaseChannel {
        <<interface>>
        +update(values: Sequence) bool
        +get() Value
        +checkpoint() Any
        +from_checkpoint(checkpoint) Self
        +consume() bool
        +finish() bool
    }
    
    class LastValue {
        -value: Any
        +update(values: Sequence) bool
    }
    
    class BinaryOperatorAggregate {
        -operator: Callable
        -value: Any
        +update(values: Sequence) bool
    }

    class DeltaChannel {
        -reducer: Callable
        -value: Any
        +update(values: Sequence) bool
        +replay_writes(writes)
    }
    
    class Topic {
        -accumulate: bool
        -values: list
        +update(values: Sequence) bool
    }
    
    class EphemeralValue {
        -guard: bool
        +update(values: Sequence) bool
    }
    
    class UntrackedValue {
        -guard: bool
        +update(values: Sequence) bool
    }

    class AnyValue {
        -value: Any
        +update(values: Sequence) bool
    }

    class NamedBarrierValue {
        -names: set
        -seen: set
        +update(values: Sequence) bool
    }

    BaseChannel <|-- LastValue
    BaseChannel <|-- BinaryOperatorAggregate
    BaseChannel <|-- DeltaChannel
    BaseChannel <|-- Topic
    BaseChannel <|-- EphemeralValue
    BaseChannel <|-- UntrackedValue
    BaseChannel <|-- AnyValue
    BaseChannel <|-- NamedBarrierValue
```

Sources: [libs/langgraph/langgraph/channels/base.py:19-121](), [libs/langgraph/langgraph/channels/last_value.py:20-27](), [libs/langgraph/langgraph/channels/binop.py:66-74](), [libs/langgraph/langgraph/channels/delta.py:25-66](), [libs/langgraph/langgraph/channels/topic.py:23-32](), [libs/langgraph/langgraph/channels/untracked_value.py:15-17](), [libs/langgraph/langgraph/channels/any_value.py:15-18](), [libs/langgraph/langgraph/channels/named_barrier_value.py:13-15]()

## State Schema to Channel Mapping

`StateGraph` automatically converts state schemas into channels during compilation. It analyzes type hints and annotations to determine which channel type to use for each field.

### Mapping Rules

| State Schema Type | Channel Type | Behavior |
|-------------------|--------------|----------|
| `str`, `int`, `SomeClass` | `LastValue` | Replaces value on each update. Multiple writes in one step cause an error [libs/langgraph/langgraph/channels/last_value.py:56-67](). |
| `Annotated[T, reducer]` | `BinaryOperatorAggregate` | Applies the reducer function to merge updates [libs/langgraph/langgraph/channels/binop.py:123-148](). |
| `list` without annotation | `LastValue` | Replaces entire list. |
| `Annotated[list, operator.add]` | `BinaryOperatorAggregate` | Appends to list using `operator.add` [libs/langgraph/langgraph/channels/binop.py:78-93](). |
| `Annotated[list, add_messages]` | `DeltaChannel` | Specialized channel for message history that optimizes persistence by storing deltas [libs/langgraph/langgraph/channels/delta.py:25-64](). |

Sources: [libs/langgraph/langgraph/channels/last_value.py:56-67](), [libs/langgraph/langgraph/channels/binop.py:78-148](), [libs/langgraph/langgraph/channels/delta.py:25-64]()

## Channel Types

### LastValue
Stores the most recent value. It raises an `InvalidUpdateError` if multiple nodes write to the same `LastValue` channel in a single step [libs/langgraph/langgraph/channels/last_value.py:59-64](). `LastValueAfterFinish` is a variant that only makes the value available after the graph step finishes [libs/langgraph/langgraph/channels/last_value.py:81-85]().

Sources: [libs/langgraph/langgraph/channels/last_value.py:20-85]()

### BinaryOperatorAggregate (Reducers)
Uses a binary operator to combine the current value with new updates. It supports the `Overwrite` primitive to bypass the reducer [libs/langgraph/langgraph/channels/binop.py:66-74](), [libs/langgraph/langgraph/channels/binop.py:134-148]().

Sources: [libs/langgraph/langgraph/channels/binop.py:66-148]()

### DeltaChannel
A specialized reducer channel designed for large state like message histories. Instead of storing the full value in every checkpoint, it stores a sentinel and reconstructs state by replaying ancestor writes through the reducer [libs/langgraph/langgraph/channels/delta.py:25-55](). It writes full `_DeltaSnapshot` blobs periodically based on `snapshot_frequency` or the system-wide `DELTA_MAX_SUPERSTEPS_SINCE_SNAPSHOT` bound [libs/langgraph/langgraph/channels/delta.py:50-55]().

Sources: [libs/langgraph/langgraph/channels/delta.py:25-137]()

### Topic
A PubSub topic that accumulates values received into a list. If `accumulate=False` (default), the channel is emptied after each step. If `accumulate=True`, it persists values across steps [libs/langgraph/langgraph/channels/topic.py:23-39]().

Sources: [libs/langgraph/langgraph/channels/topic.py:23-39]()

### EphemeralValue
Values are cleared after being consumed or after the superstep ends. It can be configured with a `guard` to prevent multiple updates in a single step [libs/langgraph/langgraph/channels/ephemeral_value.py:15-26]().

Sources: [libs/langgraph/langgraph/channels/ephemeral_value.py:15-26]()

### UntrackedValue
Stores the last value received but returns `MISSING` during `checkpoint()`, preventing persistence in the checkpointer [libs/langgraph/langgraph/channels/untracked_value.py:15-50]().

Sources: [libs/langgraph/langgraph/channels/untracked_value.py:15-50]()

### AnyValue
Stores the last value received, assuming that if multiple values are received, they are all equal [libs/langgraph/langgraph/channels/any_value.py:15-18]().

Sources: [libs/langgraph/langgraph/channels/any_value.py:15-18]()

### NamedBarrierValue
Specialized channel used for synchronization. `NamedBarrierValue` waits for a specific set of names to be provided before releasing the state, often used to implement "wait for all" logic in parallel execution branches [libs/langgraph/langgraph/channels/named_barrier_value.py:13-24](). `NamedBarrierValueAfterFinish` requires `finish()` to be called before making the value available [libs/langgraph/langgraph/channels/named_barrier_value.py:84-98]().

Sources: [libs/langgraph/langgraph/channels/named_barrier_value.py:13-98]()

## Concurrent Updates and Reducers

Channels handle concurrent updates based on their internal logic:

Title: "Concurrent Update Routing Logic"

```mermaid
graph TB
    MultipleWrites["Multiple Nodes Write to Same Channel"]
    CheckChannelType{"Channel Type?"}
    
    LastValuePath["LastValue / EphemeralValue"]
    InvalidError["Raise InvalidUpdateError"]
    
    ReducerPath["BinaryOperatorAggregate / DeltaChannel"]
    CheckOverwrite{"Is Overwrite?"}
    ApplyReducer["Apply Reducer Function<br/>(Value, Update) -> Value"]
    
    TopicPath["Topic"]
    Accumulate["Append to Sequence"]
    
    MultipleWrites --> CheckChannelType
    CheckChannelType -->|LastValue| LastValuePath
    LastValuePath --> InvalidError
    
    CheckChannelType -->|Reducer| ReducerPath
    ReducerPath --> CheckOverwrite
    CheckOverwrite -->|No| ApplyReducer
    CheckOverwrite -->|Yes| SetValue["Set to Overwrite Value"]
    
    CheckChannelType -->|Topic| TopicPath
    TopicPath --> Accumulate
```

Sources: [libs/langgraph/langgraph/channels/last_value.py:56-67](), [libs/langgraph/langgraph/channels/binop.py:134-148](), [libs/langgraph/langgraph/channels/delta.py:159-174]()

## The Overwrite Primitive

The `Overwrite` class allows a node to explicitly replace the state in a reducer-based channel, ignoring the reducer [libs/langgraph/langgraph/channels/binop.py:17-52]().

- **Recognition**: LangGraph recognizes the `Overwrite` dataclass, the sentinel-keyed `{"__overwrite__": value}` dict form, and the dataclass-erased `{"value": ..., "type": "__overwrite__"}` form that results from JSON-serialisation [libs/langgraph/langgraph/channels/binop.py:32-52]().
- **Validation**: Reducer channels like `BinaryOperatorAggregate` and `DeltaChannel` enforce that only one `Overwrite` value can be received per super-step [libs/langgraph/langgraph/channels/binop.py:134-144](), [libs/langgraph/langgraph/channels/delta.py:162-172]().

Sources: [libs/langgraph/langgraph/channels/binop.py:17-52](), [libs/langgraph/langgraph/channels/binop.py:134-144](), [libs/langgraph/langgraph/channels/delta.py:162-172]()

## Channel Versioning and State Propagation

LangGraph tracks state changes using versioning to orchestrate the Pregel execution loop.

- **`ManagedValue`**: In addition to standard channels, `ManagedValue` provides a way to inject system state (such as `IsLastStep` or `RemainingSteps` via `IsLastStepManager` and `RemainingStepsManager`) into nodes without persisting them as part of the graph state schema [libs/langgraph/langgraph/managed/base.py:18-21](), [libs/langgraph/langgraph/managed/is_last_step.py:9-24]().

Sources: [libs/langgraph/langgraph/managed/base.py:18-21](), [libs/langgraph/langgraph/managed/is_last_step.py:9-24]()

---

# Page: Control Flow Primitives

# Control Flow Primitives

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [libs/langgraph/langgraph/func/__init__.py](libs/langgraph/langgraph/func/__init__.py)
- [libs/langgraph/langgraph/graph/state.py](libs/langgraph/langgraph/graph/state.py)
- [libs/langgraph/langgraph/pregel/__init__.py](libs/langgraph/langgraph/pregel/__init__.py)
- [libs/langgraph/langgraph/pregel/_draw.py](libs/langgraph/langgraph/pregel/_draw.py)
- [libs/langgraph/langgraph/types.py](libs/langgraph/langgraph/types.py)
- [libs/langgraph/tests/__snapshots__/test_large_cases.ambr](libs/langgraph/tests/__snapshots__/test_large_cases.ambr)
- [libs/langgraph/tests/__snapshots__/test_pregel.ambr](libs/langgraph/tests/__snapshots__/test_pregel.ambr)
- [libs/langgraph/tests/__snapshots__/test_pregel_async.ambr](libs/langgraph/tests/__snapshots__/test_pregel_async.ambr)
- [libs/langgraph/tests/test_checkpoint_migration.py](libs/langgraph/tests/test_checkpoint_migration.py)
- [libs/langgraph/tests/test_large_cases.py](libs/langgraph/tests/test_large_cases.py)
- [libs/langgraph/tests/test_large_cases_async.py](libs/langgraph/tests/test_large_cases_async.py)
- [libs/langgraph/tests/test_pregel.py](libs/langgraph/tests/test_pregel.py)
- [libs/langgraph/tests/test_pregel_async.py](libs/langgraph/tests/test_pregel_async.py)
- [libs/langgraph/tests/test_state.py](libs/langgraph/tests/test_state.py)

</details>



This page documents the mechanisms that control execution order in LangGraph graphs: the `START` and `END` constants, static and conditional edges, the `Send` API for dynamic fan-out, and the `Command` type for combined routing and state updates. For how nodes are executed once routing is resolved, see [3.3 Pregel Execution Engine](). For human-in-the-loop patterns that use `interrupt()` and `Command(resume=...)`, see [3.7 Human-in-the-Loop and Interrupts]().

---

## START and END Constants

`START` and `END` are interned string sentinels representing the graph's virtual entry and exit points. They are never executed as physical nodes; instead, they serve as edge endpoints during graph compilation and graph validation.

| Constant | Value | Purpose |
|---|---|---|
| `START` | `"__start__"` | Virtual entry point; source of edges originating from graph input. |
| `END` | `"__end__"` | Virtual exit point; any edge terminating at `END` concludes that execution path. |

Nodes and edges are declared relative to these sentinels using `StateGraph` builder methods [libs/langgraph/langgraph/graph/state.py:131-195]().

Sources: [libs/langgraph/langgraph/constants.py:28-31](), [libs/langgraph/langgraph/graph/state.py:131-195]()

---

## Static Edges

`StateGraph.add_edge(source, dest)` declares an unconditional dependency: after `source` completes execution, `dest` is always scheduled. Multiple outgoing static edges from the same source node cause the target nodes to run concurrently within the same superstep (in parallel).

If multiple parallel nodes write to the exact same state key without an explicit reducer, an `InvalidUpdateError` is raised [libs/langgraph/langgraph/graph/state.py:136-137](). To handle concurrent writes cleanly, use a `BinaryOperatorAggregate` or `Topic` channel (see [3.4 State Management and Channels]()).

Sources: [libs/langgraph/langgraph/graph/state.py:201-208](), [libs/langgraph/langgraph/errors.py:90-99]()

---

## Conditional Edges

`StateGraph.add_conditional_edges(source, path, path_map=None)` allows routing decisions to be resolved dynamically at runtime based on the current state. The `path` parameter accepts a callable receiving the state (and optional config) and returning a node name string, a sequence of strings, a `Send` object, or a sequence of `Send` objects.

Diagram: Conditional Edge Resolution
```mermaid
flowchart TD
    NodeA["node_a"]
    PathFn["path_fn"]
    Decision["decision"]
    StrDest["str"]
    ListDest["list_str"]
    SendObj["send_obj"]
    PathMap["path_map"]

    NodeA --> PathFn
    PathFn --> Decision
    Decision -->|"str"| StrDest
    Decision -->|"list"| ListDest
    Decision -->|"Send"| SendObj
    PathFn --> PathMap
    PathMap -->|"remaps"| StrDest
```
Sources: [libs/langgraph/langgraph/graph/state.py:67-68](), [libs/langgraph/langgraph/types.py:80-81](), [libs/langgraph/tests/test_pregel.py:183-194]()

### Path Functions and Path Maps

The path function evaluates the graph state and returns a route identifier. `path_map` provides an optional mapping from the path function's return values to target node names.

`StateGraph.set_conditional_entry_point(path, path_map=None)` serves as a convenience wrapper for `add_conditional_edges(START, path, path_map)`.

Sources: [libs/langgraph/langgraph/graph/state.py:201-208]()

---

## The Send API

`Send` enables dynamic fan-out by allowing a conditional edge function to dispatch a target node with a custom state payload that differs from the main graph state.

| Attribute | Type | Description |
|---|---|---|
| `node` | `str` | Name of the target node to invoke. |
| `arg` | `Any` | Custom input payload passed directly to the node invocation. |

Diagram: Map-Reduce Fan-Out Architecture (`Send`, `StateGraph`, `START`)
```mermaid
flowchart TD
    START_NODE["START"]
    FANOUT_FN["fan_out_path"]
    WORKER_1["worker_node"]
    WORKER_2["worker_node"]
    WORKER_3["worker_node"]
    REDUCE_NODE["aggregate_node"]
    END_NODE["END"]

    START_NODE --> FANOUT_FN
    FANOUT_FN -->|"Send(node, arg)"| WORKER_1
    FANOUT_FN -->|"Send(node, arg)"| WORKER_2
    FANOUT_FN -->|"Send(node, arg)"| WORKER_3
    WORKER_1 --> REDUCE_NODE
    WORKER_2 --> REDUCE_NODE
    WORKER_3 --> REDUCE_NODE
    REDUCE_NODE --> END_NODE
```
Sources: [libs/langgraph/langgraph/types.py:80-81](), [libs/langgraph/tests/test_pregel.py:183-194]()

---

## The Command Type

`Command` is a unified control flow primitive that allows a node to simultaneously update the graph state and specify the next routing destination (`goto`), eliminating the need for a separate conditional edge.

| Field | Type | Description |
|---|---|---|
| `goto` | `str \| Send \| Sequence[str \| Send]` | Target node(s) or `Send` directives to schedule next. |
| `update` | `Any \| None` | State updates to commit to channels. |
| `resume` | `Any \| None` | Value to supply when resuming a paused `interrupt()`. |
| `graph` | `str \| None` | Target graph scope (`None` = current graph, `Command.PARENT` = parent graph). |

Diagram: Command Field Mechanics (`Command`, `ParentCommand`, `ChannelWrite`)
```mermaid
flowchart LR
    NodeReturn["Command"]
    GotoField["goto"]
    UpdateField["update"]
    ResumeField["resume"]
    GraphField["graph"]

    NodeReturn --> GotoField
    NodeReturn --> UpdateField
    NodeReturn --> ResumeField
    NodeReturn --> GraphField

    GotoField -->|"str/Send"| ScheduleNode["schedule"]
    UpdateField -->|"dict"| ChannelWrite["ChannelWrite"]
    ResumeField -->|"id"| InterruptResume["interrupt"]
    GraphField -->|"Command.PARENT"| ParentGraph["ParentCommand"]
```
Sources: [libs/langgraph/langgraph/types.py:463-546](), [libs/langgraph/langgraph/errors.py:64-65]()

---

## The Overwrite Type

`Overwrite` is a modifier used within state updates to bypass a channel's reducer (such as a `BinaryOperatorAggregate` or message reducer) and overwrite the channel value directly.

```python
from langgraph.types import Overwrite

def node_b(state: State):
    return {"messages": Overwrite(value=["b"])}
```
Sources: [libs/langgraph/langgraph/types.py:675-687]()

---

## Code Entity Association Summary

Diagram: Control Flow Architecture & Code Entities
```mermaid
flowchart TD
    subgraph "Builder API"
        SG["StateGraph"]
        AE["StateGraph.add_edge"]
        ACE["StateGraph.add_conditional_edges"]
        SCEP["StateGraph.set_conditional_entry_point"]
    end

    subgraph "Types and Protocols"
        SD["Send"]
        CM["Command"]
        OW["Overwrite"]
    end

    subgraph "Constants"
        ST["START"]
        EN["END"]
    end

    SG --> AE
    SG --> ACE
    SG --> SCEP
    ACE -->|"returns"| SD
    CM -->|"goto"| SD
    CM -->|"goto"| EN
    AE --> ST
    AE --> EN
```
Sources: [libs/langgraph/langgraph/constants.py:28-31](), [libs/langgraph/langgraph/types.py:80-82](), [libs/langgraph/langgraph/graph/state.py:201-208]()

---

# Page: Graph Composition and Nested Graphs

# Graph Composition and Nested Graphs

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [libs/langgraph/langgraph/pregel/_draw.py](libs/langgraph/langgraph/pregel/_draw.py)
- [libs/langgraph/langgraph/pregel/_utils.py](libs/langgraph/langgraph/pregel/_utils.py)
- [libs/langgraph/tests/__snapshots__/test_large_cases.ambr](libs/langgraph/tests/__snapshots__/test_large_cases.ambr)
- [libs/langgraph/tests/test_checkpoint_migration.py](libs/langgraph/tests/test_checkpoint_migration.py)
- [libs/langgraph/tests/test_large_cases.py](libs/langgraph/tests/test_large_cases.py)
- [libs/langgraph/tests/test_large_cases_async.py](libs/langgraph/tests/test_large_cases_async.py)
- [libs/langgraph/tests/test_subgraph_detection.py](libs/langgraph/tests/test_subgraph_detection.py)
- [libs/langgraph/tests/test_subgraph_persistence.py](libs/langgraph/tests/test_subgraph_persistence.py)
- [libs/langgraph/tests/test_subgraph_persistence_async.py](libs/langgraph/tests/test_subgraph_persistence_async.py)

</details>



This page covers how compiled LangGraph graphs can be embedded as nodes inside other graphs, how state is transferred between parent and child scopes, how checkpointing is namespaced for nested execution, how cross-graph commands operate, and how to inspect the hierarchical structure of composed graphs using X-ray mode.

For background on how the Pregel execution engine works, see [Pregel Execution Engine](#3.3). For the `StateGraph` builder API, see [StateGraph API](#3.1). For human-in-the-loop interrupt handling within nested graphs, see [Human-in-the-Loop and Interrupts](#3.7).

---

## Subgraph Basics

A `CompiledStateGraph` produced by `StateGraph.compile()` implements the `PregelProtocol` and can be passed directly as a node to `StateGraph.add_node()`. The parent graph then treats the subgraph as an opaque node: it calls the subgraph's `invoke`/`ainvoke` during execution, and the subgraph runs its own full `Pregel` loop [libs/langgraph/langgraph/graph/state.py:93-93](), [libs/langgraph/langgraph/graph/state.py:202-202](), [libs/langgraph/langgraph/pregel/main.py:101-105]().

**Basic pattern:**

```python
# Define and compile the child graph
child_graph = StateGraph(ChildState)
child_graph.add_node("child_node", ...)
compiled_child = child_graph.compile()

# Add it as a node in the parent graph
parent_graph = StateGraph(ParentState)
parent_graph.add_node("subgraph_node", compiled_child)
parent_graph.add_edge(START, "subgraph_node")
parent_graph.add_edge("subgraph_node", END)
parent = parent_graph.compile()
```

The subgraph name used in `add_node` becomes its node identifier in the parent's graph topology. When `get_graph()` is called on a parent, subgraph nodes are identified by their underlying `Pregel` implementation [libs/langgraph/langgraph/pregel/main.py:42-42](). Furthermore, subgraph auto-detection utilities in `langgraph.pregel._utils` (`find_subgraph_pregel()`) inspect captured closure variables and object attributes to locate nested `PregelProtocol` instances [libs/langgraph/langgraph/pregel/_utils.py:45-56]().

Title: Subgraph Architecture and Code Mapping
```mermaid
graph TD
    ParentNode["Parent StateGraphNode\n(StateGraph.add_node)"] -->|"Delegates via PregelProtocol"| ChildPregel["CompiledStateGraph / Pregel\n(libs/langgraph/langgraph/graph/state.py)"]
    ChildPregel -->|"Executes loop via"| PregelLoop["Pregel._run_step\n(libs/langgraph/langgraph/pregel/main.py)"]
    PregelLoop -->|"Introspected by"| SubgraphDetector["find_subgraph_pregel()\n(libs/langgraph/langgraph/pregel/_utils.py)"]
```
Sources: [libs/langgraph/langgraph/graph/state.py:93-93](), [libs/langgraph/langgraph/pregel/main.py:42-105](), [libs/langgraph/langgraph/pregel/_utils.py:45-56]()

---

## State Mapping Between Parent and Child

When the parent invokes the subgraph node, state is not passed as a whole; it is projected through schema matching.

- **Input projection (parent → child):** The parent passes a dict of all its current state keys that also appear in the subgraph's `input_schema` (or `state_schema` if no separate `input_schema` is defined).
- **Output application (child → parent):** The subgraph returns values from its `output_schema`. Each returned key is written back into the parent state using **the parent's** channel reducers.

This means the parent and child can have different reducer annotations for the same key. For example, a parent might use `operator.add` to accumulate messages, while the child treats the message list as a simple replacement field [libs/langgraph/tests/test_subgraph_persistence.py:85-144](), [libs/langgraph/langgraph/graph/state.py:130-199]().

Title: Parent-Child State Data Flow and Code Entities
```mermaid
graph TD
    subgraph ParentSystem ["Parent Pregel Execution (libs/langgraph/langgraph/pregel/main.py)"]
        PS["ParentState [TypedDict]\n(libs/langgraph/langgraph/graph/state.py)"]
        PN["parent_node"]
        SN["subgraph_node\n(CompiledStateGraph)"]
    end
    subgraph ChildSystem ["Child Pregel Execution (libs/langgraph/langgraph/graph/state.py)"]
        CS["ChildState [TypedDict]"]
        CN["child_node"]
    end
    PS -->|"_io.read_channels()\n(libs/langgraph/langgraph/pregel/_io.py)"| CS
    CS -->|"Pregel._run_step()"| CN
    CN -->|"Pregel._apply_writes()"| CS
    CS -->|"Pregel._apply_writes()"| PS
```
Sources: [libs/langgraph/langgraph/pregel/_io.py:28-28](), [libs/langgraph/langgraph/graph/state.py:130-199](), [libs/langgraph/tests/test_subgraph_persistence.py:85-144]()

---

## Checkpoint Namespacing

When a parent graph has a checkpointer enabled, each subgraph invocation gets its own checkpoint namespace (`checkpoint_ns`). This allows independent state history for each nested execution.

**Namespace format:**

```
{node_name}:{task_id}
```

For nested subgraphs (depth > 1):

```
{parent_node}:{parent_task_id}|{child_node}:{child_task_id}
```

The separator (`|`) is `NS_SEP` and the delimiter (`:`) is `NS_END`, both defined in `langgraph._internal._constants` [libs/langgraph/langgraph/_internal/_constants.py:38-39](), [libs/langgraph/langgraph/pregel/debug.py:156-166]().

All checkpoints for both the parent and all subgraphs share the same `thread_id` but differ in `checkpoint_ns`.

Title: Hierarchical Checkpoint Namespacing
```mermaid
graph TD
    R["root_checkpoint\ncheckpoint_ns = ''"]
    C1["subgraph_node_task\ncheckpoint_ns = 'subgraph_node:{task_id}'"]
    C2["nested_subgraph_task\ncheckpoint_ns = 'subgraph_node:{task_id}|nested:{task_id}'"]
    R -->|"NS_SEP (|)\n(langgraph._internal._constants.py)"| C1
    C1 -->|"NS_SEP (|)\n(langgraph._internal._constants.py)"| C2
```
Sources: [libs/langgraph/langgraph/pregel/debug.py:156-166](), [libs/langgraph/langgraph/_internal/_constants.py:38-39]()

---

## Subgraph Checkpointer Configuration

The `compile()` method accepts a `checkpointer` parameter of type `Checkpointer` (defined in `langgraph.types`) [libs/langgraph/langgraph/types.py:98-104]():

| Value | Behavior |
|-------|----------|
| `None` (default) | Inherit the parent graph's checkpointer. This is the "stateless" pattern where state resets each invocation but supports interrupts [libs/langgraph/tests/test_subgraph_persistence.py:3-9](). |
| `True` | Enable independent persistent checkpointing for this subgraph (stateful). |
| `False` | Disable checkpointing for this subgraph even if parent has one. |
| `BaseCheckpointSaver` instance | Use this specific saver for the subgraph. |

When `checkpointer=None`, the subgraph checkpoint writes go through the same `BaseCheckpointSaver` as the parent, distinguished by `checkpoint_ns`. This allows the subgraph to support `interrupt()` and resume via the parent's thread ID [libs/langgraph/tests/test_subgraph_persistence.py:43-69](), [libs/langgraph/tests/test_subgraph_persistence_async.py:43-69]().

Sources: [libs/langgraph/langgraph/types.py:98-104](), [libs/langgraph/tests/test_subgraph_persistence.py:30-39](), [libs/langgraph/tests/test_subgraph_persistence.py:43-69]()

---

## Accessing Subgraph State and X-Ray Mode

When a parent graph has checkpointing and a subgraph is interrupted or running, `get_state()` / `aget_state()` on the parent returns a `StateSnapshot` whose `tasks` field contains `PregelTask` instances.

For tasks that wrap a subgraph, `PregelTask.state` is set to a `RunnableConfig` pointing to the subgraph's checkpoint namespace [libs/langgraph/langgraph/types.py:200-203]():

```python
parent_snapshot = parent.get_state(config)
for task in parent_snapshot.tasks:
    if task.state is not None:
        # task.state is a RunnableConfig with checkpoint_ns set
        subgraph_snapshot = parent.get_state(task.state)
```

**X-Ray Mode:**
When calling `get_graph()`, passing `xray=True` (or an integer for depth) allows callers to see inside subgraphs. The engine recursively traverses the nested `Pregel` instances to build a unified graph representation [libs/langgraph/langgraph/pregel/main.py:410-415]() using `draw_graph()` (`libs/langgraph/langgraph/pregel/_draw.py`) [libs/langgraph/langgraph/pregel/_draw.py:42-54]().

Title: Cross-Namespace State Retrieval
```mermaid
sequenceDiagram
    participant C as "Caller"
    participant P as "Pregel.get_state(config)"
    participant CP as "BaseCheckpointSaver\n(checkpoint_ns='')"
    participant SCP as "BaseCheckpointSaver\n(checkpoint_ns='node:id')"
    C->>P: get_state(config)
    P->>CP: get_tuple(config)
    CP-->>P: CheckpointTuple
    P-->>C: StateSnapshot(tasks=[PregelTask(state=subgraph_config)])
    C->>P: get_state(task.state)
    P->>SCP: get_tuple(subgraph_config)
    SCP-->>P: CheckpointTuple
    P-->>C: subgraph StateSnapshot
```
Sources: [libs/langgraph/langgraph/types.py:200-203](), [libs/langgraph/langgraph/pregel/main.py:410-415](), [libs/langgraph/langgraph/pregel/_draw.py:42-54]()

---

## Interrupt Propagation

Interrupts raised inside a subgraph via `interrupt()` bubble up to the parent graph. The parent captures them and surfaces them in its own `StateSnapshot.interrupts` and in the relevant `PregelTask.interrupts` list [libs/langgraph/langgraph/types.py:73-81](), [libs/langgraph/langgraph/types.py:88-88](), [libs/langgraph/tests/test_subgraph_persistence.py:73-83]().

The parent does **not** need to know that the interrupt originated in a subgraph; it handles it identically to a top-level interrupt. Resumption is done by passing `Command(resume=value)` to the parent, which routes it down to the correct subgraph task via the checkpoint namespace.

```python
# Subgraph interrupt bubbles up to parent
result = parent.invoke({"input": "v"}, config)

# Resume by passing Command to parent
result = parent.invoke(Command(resume="my answer"), config)
```

Sources: [libs/langgraph/langgraph/types.py:73-81](), [libs/langgraph/tests/test_subgraph_persistence.py:30-39](), [libs/langgraph/tests/test_subgraph_persistence.py:73-83]()

---

## Cross-Graph Commands: `Command.PARENT`

A subgraph node can direct updates and routing decisions to its **parent** graph by returning a `Command` with `graph="parent"` [libs/langgraph/langgraph/types.py:79-79]().

```python
# Inside a node that is itself inside a subgraph
def my_subgraph_node(state: SubgraphState):
    return Command(
        graph="parent",  # Directing to parent
        update={"parent_key": "new_value"},
        goto="some_parent_node",
    )
```

Internally, the subgraph node raises a `ParentCommand` exception which the parent execution loop catches and processes as a `Command` against its own state and routing table [libs/langgraph/langgraph/errors.py:64-64]().

Title: Subgraph to Parent Command Routing
```mermaid
graph TD
    PN["parent_node"]
    SG["subgraph_node\n(CompiledStateGraph)"]
    SN["subgraph_internal_node"]
    PC["ParentCommand raised\n(libs/langgraph/langgraph/errors.py)"]
    PH["PregelLoop._run_tasks\ncatches ParentCommand"]
    PS["parent state update\n+ goto applied"]
    PN --> SG
    SG --> SN
    SN -->|"Command(graph='parent', ...)"| PC
    PC --> PH
    PH --> PS
```
Sources: [libs/langgraph/langgraph/types.py:79-79](), [libs/langgraph/langgraph/errors.py:64-64]()

---

## Summary Reference

| Concept | Type / Symbol | Location |
|---------|--------------|----------|
| Compiled subgraph type | `CompiledStateGraph` | `libs/langgraph/langgraph/graph/state.py` |
| Subgraph checkpointer config | `Checkpointer` | `libs/langgraph/langgraph/types.py` |
| Subgraph state in task | `PregelTask.state` | `libs/langgraph/langgraph/types.py` |
| Cross-graph command | `Command(graph='parent', ...)` | `libs/langgraph/langgraph/types.py` |
| Internal cross-graph exception | `ParentCommand` | `libs/langgraph/langgraph/errors.py` |
| Checkpoint namespace separator | `NS_SEP` (`|`) | `libs/langgraph/langgraph/_internal/_constants.py` |
| Checkpoint namespace task delimiter | `NS_END` (`:`) | `libs/langgraph/langgraph/_internal/_constants.py` |

Sources: [libs/langgraph/langgraph/graph/state.py:93-93](), [libs/langgraph/langgraph/types.py:98-104](), [libs/langgraph/langgraph/errors.py:64-64](), [libs/langgraph/langgraph/_internal/_constants.py:38-39]()

---

# Page: Human-in-the-Loop and Interrupts

# Human-in-the-Loop and Interrupts

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [libs/langgraph/langgraph/pregel/_checkpoint.py](libs/langgraph/langgraph/pregel/_checkpoint.py)
- [libs/langgraph/langgraph/pregel/_loop.py](libs/langgraph/langgraph/pregel/_loop.py)
- [libs/langgraph/langgraph/pregel/_task_status.py](libs/langgraph/langgraph/pregel/_task_status.py)
- [libs/langgraph/langgraph/pregel/main.py](libs/langgraph/langgraph/pregel/main.py)
- [libs/langgraph/tests/memory_assert.py](libs/langgraph/tests/memory_assert.py)
- [libs/langgraph/tests/test_delta_channel_exit_mode.py](libs/langgraph/tests/test_delta_channel_exit_mode.py)
- [libs/langgraph/tests/test_delta_channel_fork.py](libs/langgraph/tests/test_delta_channel_fork.py)
- [libs/langgraph/tests/test_delta_channel_supersteps_bound.py](libs/langgraph/tests/test_delta_channel_supersteps_bound.py)
- [libs/langgraph/tests/test_delta_channel_to_plain.py](libs/langgraph/tests/test_delta_channel_to_plain.py)
- [libs/langgraph/tests/test_delta_channel_update_state.py](libs/langgraph/tests/test_delta_channel_update_state.py)
- [libs/langgraph/tests/test_interrupt_state.py](libs/langgraph/tests/test_interrupt_state.py)
- [libs/langgraph/tests/test_strict_resume.py](libs/langgraph/tests/test_strict_resume.py)
- [libs/prebuilt/langgraph/prebuilt/interrupt.py](libs/prebuilt/langgraph/prebuilt/interrupt.py)

</details>



**Purpose**: Document the interrupt system, static interrupts (`interrupt_before` and `interrupt_after`), dynamic interrupts via the `interrupt()` function, prebuilt interrupt helpers, and resume mechanisms for human-in-the-loop workflows.

**Scope**: Explains how execution pauses at designated nodes or dynamically inside node logic, how states and pending interrupts are stored in checkpoints, and how execution resumes using `Command(resume=...)`, state updates, or strict resume validation.

---

## Overview

Interrupts enable human-in-the-loop workflows by pausing graph execution and surfacing data or prompts to users. LangGraph supports two primary interrupt mechanisms:

| Interrupt Type | Configuration / Function | Trigger Point | Resume Method |
|---------------|---------------------------|---------------|---------------|
| **Static** | `interrupt_before` / `interrupt_after` in `StateGraph.compile()` | Before or after specific nodes execute [libs/langgraph/langgraph/graph/state.py:834-855]() | Invoke with `None` or updated input |
| **Dynamic** | `interrupt()` function call | Within node execution logic [libs/langgraph/langgraph/types.py:420-543]() | `Command(resume=value)` [libs/langgraph/langgraph/types.py:289-323]() |

Both mechanisms require a checkpointer (`BaseCheckpointSaver`) to persist state and pending tasks across execution boundaries.

Sources: [libs/langgraph/langgraph/types.py:75-84](), [libs/langgraph/langgraph/graph/state.py:834-855](), [libs/langgraph/langgraph/types.py:420-543]()

---

## Static Interrupts (`interrupt_before` and `interrupt_after`)

Static interrupts pause execution at node boundaries without requiring explicit code calls inside nodes [libs/langgraph/tests/test_interruption.py:20-41](). They are configured during graph compilation:

```python
builder = StateGraph(State)
builder.add_node("step_1", logic)
graph = builder.compile(
    checkpointer=InMemorySaver(),
    interrupt_before=["step_1"],
    interrupt_after=["step_1"]
)
```

Setting these parameters to `"*"` (the `All` literal) causes the graph to interrupt on every node [libs/langgraph/langgraph/types.py:106-107]().

### Static Interrupt Mapping and Execution Flow

Diagram: Static Interrupt Flow bridging Natural Language Space to Code Entity Space.

```mermaid
graph TD
    subgraph "Code Entity Space [langgraph.graph.state]"
        StateGraphComp["StateGraph.compile(interrupt_before, interrupt_after)"]
    end

    subgraph "Execution Space [langgraph.pregel]"
        PregelObj["langgraph.pregel.main.Pregel"]
        Loop["langgraph.pregel._loop.PregelLoop"]
    end

    StateGraphComp -->|"Configures"| PregelObj
    PregelObj -->|"Evaluated in"| Loop

    Note["Checks node names against interrupt_before/interrupt_after during step execution"]
    Loop -.-> Note
```

Diagram: Static Interrupt Sequence.

```mermaid
sequenceDiagram
    participant User
    participant Loop as "PregelLoop"
    participant Checkpointer as "BaseCheckpointSaver"
    participant StateNode as "StateNode"

    User->>Loop: "invoke(input, config)"
    Loop->>Checkpointer: "get_tuple(config)"
    
    alt Node in interrupt_before
        Loop->>Checkpointer: "put(config, checkpoint, metadata)"
        Loop-->>User: "Return (Interrupted StateSnapshot)"
    else Proceed
        Loop->>StateNode: "Execute node logic"
        StateNode-->>Loop: "Return updates"
    end
    
    alt Node in interrupt_after
        Loop->>Checkpointer: "put(config, checkpoint, metadata)"
        Loop-->>User: "Return (Interrupted StateSnapshot)"
    end
```

Sources: [libs/langgraph/langgraph/graph/state.py:834-855](), [libs/langgraph/langgraph/types.py:106-107](), [libs/langgraph/tests/test_interruption.py:20-50](), [libs/langgraph/langgraph/pregel/_loop.py:1-100]()

---

## Dynamic Interrupts (`interrupt()`)

The `interrupt()` function allows nodes to pause execution dynamically and request user input [libs/langgraph/langgraph/types.py:420-543]().

```python
from langgraph.types import interrupt

def review_node(state):
    approval = interrupt({"question": "Approve changes?", "data": state["summary"]})
    return {"approved": approval}
```

### Dynamic Interrupt Architecture

Diagram: Dynamic Interrupt System bridging Natural Language Space to Code Entity Space.

```mermaid
graph TD
    subgraph "Code Entity Space [langgraph.types]"
        InterruptFunc["interrupt(value, response_schema)"]
        GraphInterruptEx["GraphInterrupt Exception"]
    end

    subgraph "Execution Space [langgraph.pregel]"
        GetConfig["get_runnable_config()"]
        CheckScratchpad["Check CONFIG_KEY_SCRATCHPAD for resume value"]
        Runner["langgraph.pregel._runner.PregelRunner"]
    end

    InterruptFunc --> GetConfig
    GetConfig --> CheckScratchpad
    
    CheckScratchpad -->|Resume Found| ReturnVal["Return resume value to node"]
    CheckScratchpad -->|No Resume| Raise["Raise GraphInterrupt"]
    
    Raise --> GraphInterruptEx
    GraphInterruptEx --> Runner
```

When `interrupt()` is called without a prior resume value in the scratchpad, it raises a `GraphInterrupt` exception [libs/langgraph/langgraph/types.py:483-485](). The Pregel runner catches this, records the interrupt data, and suspends execution [libs/langgraph/langgraph/graph/state.py:36-40]().

Sources: [libs/langgraph/langgraph/types.py:420-543](), [libs/langgraph/tests/test_pregel_async.py:568-716]()

---

## Prebuilt Interrupt Helpers

The `langgraph-prebuilt` package provides higher-level components and utilities that integrate with the interrupt system, such as pre-configured human approval wrappers and tool-node confirmation hooks [libs/prebuilt/langgraph/prebuilt/interrupt.py](). These helpers automatically wrap tool execution or agent steps with `interrupt()` calls when confirmation policies are enabled.

Data structures such as `HumanInterrupt`, `HumanInterruptConfig`, `ActionRequest`, and `HumanResponse` define the standard schemas for interacting with agent tool approvals and human feedback loops [libs/prebuilt/langgraph/prebuilt/interrupt.py:1-105]().

Sources: [libs/prebuilt/langgraph/prebuilt/interrupt.py:1-105]()

---

## Resuming Mechanisms, Data Structures, and Strict Validation

### The `Interrupt` Class

When an interrupt occurs, active interrupts are encapsulated in the `Interrupt` data structure stored within task payloads and state snapshots [libs/langgraph/langgraph/types.py:159-214]().

| Field | Type | Description |
|-------|------|-------------|
| `value` | `Any` | The payload passed to `interrupt()` (e.g. prompt, question, data). |
| `id` | `str` | Deterministic unique identifier for the interrupt instance [libs/langgraph/langgraph/types.py:465-475](). |
| `ns` | `list[str]` | Checkpoint namespace path where the interrupt was raised. |
| `response_schema` | `type \| dict \| None` | Optional validation schema for the expected resume response [libs/langgraph/tests/test_interruption.py:121-175](). |

Sources: [libs/langgraph/langgraph/types.py:159-214](), [libs/langgraph/tests/test_interruption.py:121-175]()

### Resuming with `Command`

Execution is resumed by invoking the compiled graph with a `Command` object containing the `resume` value [libs/langgraph/langgraph/types.py:289-323]().

```python
from langgraph.types import Command

# Resume execution providing the user response
result = graph.invoke(Command(resume={"approved": True}), config)
```

Diagram: Command Resume Flow.

```mermaid
sequenceDiagram
    participant User
    participant Loop as "PregelLoop"
    participant Runner as "PregelRunner"
    participant Node as "StateNode"

    User->>Loop: "invoke(Command(resume=value), config)"
    Loop->>Loop: "Load checkpoint and set scratchpad resume value"
    Loop->>Runner: "Resume task execution"
    Runner->>Node: "Re-execute node from start"
    Note over Node: "interrupt() reads resume value from scratchpad"
    Node-->>Runner: "Proceeds with execution"
    Runner-->>Loop: "Task completes successfully"
```

### Strict Resume and Error Handling (`UnknownInterruptError`)

When `CONFIG_KEY_STRICT_RESUME` is enabled (default behavior), attempting to resume with an unknown, already-consumed, or malformed interrupt ID raises an `UnknownInterruptError` [libs/langgraph/tests/test_strict_resume.py:32-164](). This prevents silent mis-routing of human feedback and ensures that every response maps exactly to an active pending interrupt.

Sources: [libs/langgraph/langgraph/types.py:289-323](), [libs/langgraph/tests/test_strict_resume.py:32-164](), [libs/langgraph/langgraph/pregel/_runner.py:1-60]()

---

# Page: Error Handling, Retries and Timeouts

# Error Handling, Retries and Timeouts

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [libs/langgraph/langgraph/_internal/_constants.py](libs/langgraph/langgraph/_internal/_constants.py)
- [libs/langgraph/langgraph/_internal/_runnable.py](libs/langgraph/langgraph/_internal/_runnable.py)
- [libs/langgraph/langgraph/constants.py](libs/langgraph/langgraph/constants.py)
- [libs/langgraph/langgraph/errors.py](libs/langgraph/langgraph/errors.py)
- [libs/langgraph/langgraph/graph/_node.py](libs/langgraph/langgraph/graph/_node.py)
- [libs/langgraph/langgraph/pregel/_algo.py](libs/langgraph/langgraph/pregel/_algo.py)
- [libs/langgraph/langgraph/pregel/_read.py](libs/langgraph/langgraph/pregel/_read.py)
- [libs/langgraph/langgraph/pregel/_retry.py](libs/langgraph/langgraph/pregel/_retry.py)
- [libs/langgraph/langgraph/pregel/_runner.py](libs/langgraph/langgraph/pregel/_runner.py)
- [libs/langgraph/langgraph/pregel/debug.py](libs/langgraph/langgraph/pregel/debug.py)
- [libs/langgraph/langgraph/pregel/protocol.py](libs/langgraph/langgraph/pregel/protocol.py)
- [libs/langgraph/langgraph/pregel/remote.py](libs/langgraph/langgraph/pregel/remote.py)
- [libs/langgraph/langgraph/pregel/types.py](libs/langgraph/langgraph/pregel/types.py)
- [libs/langgraph/tests/test_remote_graph.py](libs/langgraph/tests/test_remote_graph.py)
- [libs/langgraph/tests/test_retry.py](libs/langgraph/tests/test_retry.py)
- [libs/langgraph/tests/test_runnable.py](libs/langgraph/tests/test_runnable.py)
- [libs/langgraph/tests/test_trace_policy.py](libs/langgraph/tests/test_trace_policy.py)

</details>



## Purpose and Scope
This page details how LangGraph handles execution errors, configures retry behavior with exponential backoff and jitter, manages node timeouts, and propagates failures through the graph execution engine (`PregelRunner`). It covers `RetryPolicy`, `TimeoutPolicy`, error classes, node-level error handlers, attempt state isolation, and trace policies.

Sources: [libs/langgraph/langgraph/pregel/_retry.py](), [libs/langgraph/langgraph/pregel/_runner.py](), [libs/langgraph/langgraph/errors.py]()

---

## RetryPolicy Configuration & Exponential Backoff

`RetryPolicy` controls automatic retry behavior for graph nodes and functional tasks.

| Field | Type | Default | Description |
|---|---|---|---|
| `initial_interval` | `float` | `0.5` | Seconds to wait before the first retry. |
| `backoff_factor` | `float` | `2.0` | Multiplier applied to the interval after each retry. |
| `max_interval` | `float` | `128.0` | Maximum seconds between retries. |
| `max_attempts` | `int` | `3` | Total attempts, including the first. |
| `jitter` | `bool` | `True` | Adds random noise (`random.uniform(0, 1)`) to the computed interval. |
| `retry_on` | `type[Exception] | Sequence[type[Exception]] | Callable[[Exception], bool]` | `default_retry_on` | Filter determining which exceptions trigger a retry. |

The interval calculation for attempt `attempts` is implemented in `run_with_retry` [libs/langgraph/langgraph/pregel/_retry.py]() (referencing exponential backoff logic):

```python
interval = min(
    policy.max_interval,
    policy.initial_interval * (policy.backoff_factor ** (attempts - 1)),
)
if policy.jitter:
    sleep_time = interval + random.uniform(0, 1)
```

### `retry_on` and Exception Filtering

The `_should_retry_on` helper function evaluates whether an exception matches a `RetryPolicy` [libs/langgraph/langgraph/pregel/_retry.py:89-158](). By default (`default_retry_on`), transient errors like `ConnectionError` and network/server errors are retried, while standard programming errors (`ValueError`, `TypeError`) are not [libs/langgraph/tests/test_retry.py:181-192](). Control-flow exceptions like `GraphBubbleUp`, `GraphInterrupt`, and `ParentCommand` are never retried [libs/langgraph/langgraph/pregel/_retry.py]().

When multiple retry policies are supplied as a sequence, the execution runner checks them in order and applies the **first policy whose `retry_on` predicate matches the raised exception**.

Sources: [libs/langgraph/langgraph/pregel/_retry.py:89-320](), [libs/langgraph/tests/test_retry.py:89-192]()

---

## Attaching Retry Policies

Retry policies can be attached declaratively via graph node definitions or functionally via decorators.

### Diagram: RetryPolicy Code Entity Mapping

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        NS1["StateGraph Declarative Node Definition"]
        NS2["Functional Entrypoint and Task Decorators"]
    end

    subgraph "CodeEntitySpace"
        A["StateGraph.add_node(..., retry_policy=...)<br/>[libs/langgraph/langgraph/graph/state.py]()"]
        B["@task(retry_policy=...)<br/>[libs/langgraph/langgraph/func/__init__.py]()"]
        C["@entrypoint(retry_policy=...)<br/>[libs/langgraph/langgraph/func/__init__.py]()"]
        D["StateNodeSpec.retry_policy<br/>[libs/langgraph/langgraph/graph/_node.py]()"]
        E["PregelNode.retry_policy<br/>[libs/langgraph/langgraph/pregel/_read.py]()"]
        F["PregelExecutableTask.retry_policy<br/>[libs/langgraph/langgraph/types.py]()"]
        G["PregelRunner<br/>[libs/langgraph/langgraph/pregel/_runner.py]()"]
        H["run_with_retry()<br/>[libs/langgraph/langgraph/pregel/_retry.py]()"]
    end

    NS1 --> A
    NS2 --> B
    NS2 --> C
    A -->|"configures"| D
    B -->|"configures"| F
    C -->|"configures"| F
    D -->|"instantiates"| E
    E -->|"populates"| F
    F --> G
    G --> H
```
*Figure 1: Association between user-facing concepts, graph node specs, executable tasks, and retry execution functions (`run_with_retry`).*

Sources: [libs/langgraph/langgraph/graph/_node.py:89-96](), [libs/langgraph/langgraph/pregel/_read.py:122-123](), [libs/langgraph/langgraph/pregel/_runner.py:182](), [libs/langgraph/langgraph/pregel/_retry.py]()

---

## Retry Execution Mechanics and State Isolation

Task execution with retries is managed by `PregelRunner` invoking `run_with_retry` (synchronous) or `arun_with_retry` (asynchronous) [libs/langgraph/langgraph/pregel/_runner.py:207-213]().

### Diagram: Retry Decision Flow

```mermaid
flowchart TD
    A["run_with_retry() called"] --> B["task.proc.invoke()"]
    B -- "Success" --> C["Return Result"]
    B -- "Exception" --> D{"Is exception GraphBubbleUp or ParentCommand?"}
    D -->|"Yes"| E["Raise immediately (No Retry)"]
    D -->|"No"| F{"Does any policy match via _should_retry_on?"}
    F -->|"No"| G["Raise Exception"]
    F -->|"Yes"| H{"attempts < max_attempts?"}
    H -->|"No"| G
    H -->|"Yes"| I["attempts += 1"]
    I --> J["Calculate delay with backoff and optional jitter"]
    J --> K["time.sleep(delay)"]
    K --> L["task.writes.clear()"]
    L --> B
```
*Figure 2: Flowchart detailing the retry evaluation and backoff loop inside `run_with_retry`.*

### State Isolation
Before initiating a retry attempt, `run_with_retry` explicitly invokes `task.writes.clear()` [libs/langgraph/langgraph/pregel/_retry.py](). This guarantees that any partial writes or side-effect outputs from a failed attempt are discarded and do not pollute channel state during subsequent retries.

Sources: [libs/langgraph/langgraph/pregel/_runner.py:207-213](), [libs/langgraph/langgraph/pregel/_retry.py:265-343]()

---

## Error Handling, Propagation, and Node-Level Handlers

When a task exhausts all retry attempts, `PregelRunner` catches the exception and routes it via `self.commit(task, exception)` [libs/langgraph/langgraph/pregel/_runner.py]().

- **Error Recording**: The failure is recorded as a write to the reserved `ERROR` channel [libs/langgraph/langgraph/_internal/_constants.py:13](). Checkpointers store these in `pending_writes`, leaving checkpoint versions unadvanced so the superstep can be debugged or retried from the previous valid state.
- **Node-Level Error Handlers**: Nodes can register an error handler node via `StateGraph.add_node(..., error_handler="handler_node_name")` [libs/langgraph/langgraph/graph/_node.py:92](). When a failure occurs, the runner routes the error to the handler if configured [libs/langgraph/langgraph/pregel/_runner.py:171-174](). Handler functions receive error context by defining a parameter typed as `NodeError` [libs/langgraph/langgraph/errors.py:190-209]().

Sources: [libs/langgraph/langgraph/pregel/_runner.py:124-174](), [libs/langgraph/langgraph/graph/_node.py:92](), [libs/langgraph/langgraph/errors.py:190-209]()

---

## Timeouts (`TimeoutPolicy` and `_TimedAttemptScope`)

Async nodes support `TimeoutPolicy` [libs/langgraph/langgraph/types.py]() through two primary parameters:
- `run_timeout`: Maximum total execution duration allowed for the node.
- `idle_timeout`: Maximum duration allowed without the node making observable progress (such as emitting a stream event, task write, or runtime heartbeat).

If a timeout is breached, the engine raises a `NodeTimeoutError` [libs/langgraph/langgraph/errors.py](). Because `NodeTimeoutError` does not inherit from Python's built-in `TimeoutError` (which is a subclass of `OSError`), default `RetryPolicy` rules treat timeout failures as retryable.

### Diagram: Timeout Observation Code Mapping

```mermaid
sequenceDiagram
    participant Runner as "PregelRunner [pregel/_runner.py]"
    participant Scope as "_TimedAttemptScope [pregel/_retry.py]"
    participant Node as "User Node Task Proc"
    participant Obs as "TimedAttemptObserver"

    Runner->>Scope: "wrap_config(config)"
    Scope->>Obs: "emit('start')"
    Runner->>Node: "invoke(config)"
    loop Progress Tracking
        Node->>Scope: "touch() / stream write"
        Scope->>Obs: "emit('progress')"
    end
    Node-->>Runner: "Success / NodeTimeoutError"
    Scope->>Obs: "emit('finish')"
```
*Figure 3: Sequence diagram mapping timeout scope wrapping (`_TimedAttemptScope`), runner execution, and progress heartbeating.*

Sources: [libs/langgraph/langgraph/pregel/_retry.py:128-193](), [libs/langgraph/langgraph/errors.py]()

---

## Error Classes Reference

| Class | Definition | Description |
|---|---|---|
| `GraphRecursionError` | [libs/langgraph/langgraph/errors.py:69-89]() | Raised when superstep count exceeds `recursion_limit`. |
| `InvalidUpdateError` | [libs/langgraph/langgraph/errors.py:92-101]() | Raised when multiple nodes write concurrently to a channel without a reducer. |
| `NodeTimeoutError` | [libs/langgraph/langgraph/errors.py]() | Raised when a node breaches `run_timeout` or `idle_timeout`. |
| `ParentCommand` | [libs/langgraph/langgraph/errors.py:131-136]() | Bubble-up exception used to propagate a `Command` to a parent graph. |
| `NodeCancelledError` | [libs/langgraph/langgraph/errors.py:210-213]() | Raised when a node body raises `asyncio.CancelledError` directly, converted to a failure. |
| `GraphDrained` | [libs/langgraph/langgraph/errors.py:56-67]() | Raised when a graph run exits cooperatively early due to a drain request (e.g. SIGTERM). |
| `RemoteException` | [libs/langgraph/langgraph/pregel/remote.py:114-117]() | Exception raised when an error occurs inside a remote graph execution. |

Sources: [libs/langgraph/langgraph/errors.py](), [libs/langgraph/langgraph/pregel/remote.py]()

---

# Page: Runtime and Dependency Injection

# Runtime and Dependency Injection

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [libs/langgraph/langgraph/_internal/_config.py](libs/langgraph/langgraph/_internal/_config.py)
- [libs/langgraph/langgraph/_internal/_pydantic.py](libs/langgraph/langgraph/_internal/_pydantic.py)
- [libs/langgraph/langgraph/callbacks.py](libs/langgraph/langgraph/callbacks.py)
- [libs/langgraph/langgraph/config.py](libs/langgraph/langgraph/config.py)
- [libs/langgraph/langgraph/runtime.py](libs/langgraph/langgraph/runtime.py)
- [libs/langgraph/langgraph/utils/__init__.py](libs/langgraph/langgraph/utils/__init__.py)
- [libs/langgraph/langgraph/utils/config.py](libs/langgraph/langgraph/utils/config.py)
- [libs/langgraph/langgraph/utils/runnable.py](libs/langgraph/langgraph/utils/runnable.py)
- [libs/langgraph/tests/test_config_async.py](libs/langgraph/tests/test_config_async.py)
- [libs/langgraph/tests/test_graph_callbacks.py](libs/langgraph/tests/test_graph_callbacks.py)
- [libs/langgraph/tests/test_runtime.py](libs/langgraph/tests/test_runtime.py)
- [libs/langgraph/tests/test_tracing_interops.py](libs/langgraph/tests/test_tracing_interops.py)
- [libs/langgraph/tests/test_utils.py](libs/langgraph/tests/test_utils.py)
- [libs/sdk-py/integration/Dockerfile](libs/sdk-py/integration/Dockerfile)
- [libs/sdk-py/integration/docker-compose.yml](libs/sdk-py/integration/docker-compose.yml)
- [libs/sdk-py/integration/graph/factory_graph.py](libs/sdk-py/integration/graph/factory_graph.py)
- [libs/sdk-py/integration/langgraph.json](libs/sdk-py/integration/langgraph.json)
- [libs/sdk-py/tests/integration/conftest.py](libs/sdk-py/tests/integration/conftest.py)
- [libs/sdk-py/tests/integration/test_factory_graph.py](libs/sdk-py/tests/integration/test_factory_graph.py)

</details>



## Purpose and Scope

This document explains LangGraph's runtime dependency injection system (v0.6.0+). This system enables nodes and tools to receive execution-scoped dependencies—such as context, stores, stream writers, and execution metadata—without manual parameter passing. The `Runtime` class bundles these dependencies and makes them available to node functions through automatic parameter injection based on type annotations and function signatures. It also introduces `RunControl` for cooperative draining of graph runs and `ManagedValue` for automatic step-level state injection.

---

## Runtime Class Structure

The `Runtime` class is a generic dataclass that bundles run-scoped dependencies and utilities available to nodes during graph execution. It is designed to be injected into graph nodes and middleware.

### Runtime and Execution Entities

The following diagram associates the natural language concepts of execution context with the specific code entities used in the LangGraph runtime.

```mermaid
graph TB
    subgraph RuntimeEntities["RuntimeEntities"]
        RuntimeClass["Runtime[ContextT]"]
        ExecutionInfoClass["ExecutionInfo"]
        ServerInfoClass["ServerInfo"]
        RunControlClass["RunControl"]
    end

    subgraph RuntimeAttributes["RuntimeAttributes"]
        context["context: ContextT"]
        store["store: BaseStore | None"]
        stream_writer["stream_writer: StreamWriter"]
        exec_info["execution_info: ExecutionInfo"]
        server_info["server_info: ServerInfo | None"]
        control["control: RunControl | None"]
        heartbeat["heartbeat: Callable[[], None]"]
    end
    
    RuntimeClass --> context
    RuntimeClass --> store
    RuntimeClass --> stream_writer
    RuntimeClass --> exec_info
    RuntimeClass --> server_info
    RuntimeClass --> control
    RuntimeClass --> heartbeat
    
    exec_info --> ExecutionInfoClass
    server_info --> ServerInfoClass
    control --> RunControlClass
    
    get_runtime["get_runtime(context_schema)"]
    get_runtime -.->|returns| RuntimeClass
```

Sources: [libs/langgraph/langgraph/runtime.py:26-125](), [libs/langgraph/langgraph/runtime.py:198-223]()

### Runtime Attributes and Execution Info

| Attribute | Type | Purpose |
|-----------|------|---------|
| `context` | `ContextT` | Static context for the graph run (e.g., `user_id`, `db_conn`), defined by `context_schema`. [libs/langgraph/langgraph/runtime.py:198-201]() |
| `store` | `BaseStore \| None` | Key-value store for persistence and long-term memory. [libs/langgraph/langgraph/runtime.py:203-204]() |
| `stream_writer` | `StreamWriter` | Function for writing to the custom stream mode. [libs/langgraph/langgraph/runtime.py:206-207]() |
| `execution_info` | `ExecutionInfo` | Read-only metadata about the current execution (checkpoint IDs, task IDs). [libs/langgraph/langgraph/runtime.py:27-58]() |
| `server_info` | `ServerInfo \| None` | Metadata injected by LangGraph Server (assistant ID, graph ID, user). [libs/langgraph/langgraph/runtime.py:60-78]() |
| `control` | `RunControl \| None` | Surface for cooperative draining (e.g., shutdown signals). [libs/langgraph/langgraph/runtime.py:79-106]() |
| `heartbeat` | `Callable[[], None]` | Progress signal for `idle_timeout` monitoring. [libs/langgraph/langgraph/runtime.py:209-212]() |

The `ExecutionInfo` class provides specific tracking data for the current node execution:
*   `node_attempt`: Current node execution attempt number (1-indexed). [libs/langgraph/langgraph/runtime.py:49-50]()
*   `node_first_attempt_time`: Unix timestamp for when the first attempt started. [libs/langgraph/langgraph/runtime.py:52-53]()
*   `checkpoint_id` / `checkpoint_ns`: Identifiers for the current state snapshot. [libs/langgraph/langgraph/runtime.py:30-34]()
*   `task_id`: The specific task ID for the current execution. [libs/langgraph/langgraph/runtime.py:36-37]()

Sources: [libs/langgraph/langgraph/runtime.py:26-59](), [libs/langgraph/langgraph/runtime.py:198-223]()

---

## Injectable Dependencies

LangGraph supports automatic injection of multiple dependencies into node functions and tools. This is managed via the internal configuration and the `Runtime` dataclass.

### Injection Association Diagram

This diagram maps the internal configuration keys and the `Runtime` class to the parameters available in a user's node function.

```mermaid
graph LR
    subgraph InternalConfig["InternalConfig"]
        config_key["CONFIG_KEY_RUNTIME"]
        CONF_KEY["CONF"]
    end

    subgraph UserCode["UserCode"]
        func_node["def my_node(state, runtime: Runtime)"]
        p_runtime["runtime: Runtime"]
        p_store["store: BaseStore"]
    end

    config_key -.->|stored in| CONF_KEY
    CONF_KEY -.->|extracted for| p_runtime
    p_runtime -.->|provides| p_store
```

Sources: [libs/langgraph/langgraph/_internal/_constants.py:11](), [libs/langgraph/langgraph/runtime.py:125-141]()

### Supported Injectable Parameters

The system recognizes the following parameters in node signatures:

1.  **`runtime: Runtime[Context]`**: The complete runtime object, providing access to `execution_info`, `server_info`, and `context`. [libs/langgraph/langgraph/runtime.py:125-141]()
2.  **`store: BaseStore`**: Direct access to the cross-thread memory store (available via `runtime.store` or `get_store()`). [libs/langgraph/langgraph/runtime.py:203-204](), [libs/langgraph/langgraph/config.py:32-124]()
3.  **`writer: StreamWriter`**: Function for writing custom data to the stream (available via `runtime.stream_writer` or `get_stream_writer()`). [libs/langgraph/langgraph/runtime.py:206-207](), [libs/langgraph/langgraph/config.py:126-196]()
4.  **`config: RunnableConfig`**: The standard LangChain configuration object. [libs/langgraph/langgraph/runtime.py:131-135]()

Sources: [libs/langgraph/langgraph/runtime.py:125-141](), [libs/langgraph/langgraph/config.py:1-196]()

---

## Managed Values

Managed values are a specific type of dependency injection where values are computed dynamically by the Pregel engine based on the current execution state (the `PregelScratchpad`).

*   **`IsLastStep`**: Injects a boolean indicating if the current step is the last one allowed by the `recursion_limit`. [libs/langgraph/langgraph/managed/is_last_step.py:9-15]()
*   **`RemainingSteps`**: Injects an integer representing how many steps are left before reaching the `recursion_limit`. [libs/langgraph/langgraph/managed/is_last_step.py:18-24]()

Sources: [libs/langgraph/langgraph/managed/is_last_step.py:1-24]()

---

## Run Control and Draining

The `RunControl` class provides a mechanism for cooperative draining of a graph run. This is particularly useful for handling shutdown signals (e.g., `SIGTERM`) or pre-empting execution gracefully.

*   **`request_drain(reason)`**: Signals that the run should stop after the current step. [libs/langgraph/langgraph/runtime.py:95-96]()
*   **`drain_requested`**: A boolean flag checked by the execution engine between steps. [libs/langgraph/langgraph/runtime.py:99-100]()

If `request_drain()` is called during a node's execution, the graph will complete the current step and then raise a `GraphDrained` exception instead of proceeding to the next step. This allows for durability on exit where the state is saved so it can be resumed later. [libs/langgraph/tests/test_runtime.py:102-125](), [libs/langgraph/tests/test_runtime.py:172-203]()

Sources: [libs/langgraph/langgraph/runtime.py:79-106](), [libs/langgraph/tests/test_runtime.py:102-170]()

---

## Callbacks and Tracing Interop

LangGraph integrates tightly with LangChain callbacks and Langsmith tracing via context propagation and configuration merging utilities (`merge_configs`, `_merge_callbacks`). 

*   **`merge_configs`**: Combines multiple `RunnableConfig` objects while correctly merging metadata dictionaries, tags, and callback managers. [libs/langgraph/langgraph/_internal/_config.py:159-199]()
*   **Callback Propagation**: Ensures that user-bound callbacks (e.g., via `.with_config(callbacks=[...])`) survive graph invocation and stream event generation without being overwritten. [libs/langgraph/tests/test_config_async.py:39-54]()
*   **Tracing Interop**: Nested graph executions and traceable functions propagate run trees and run IDs accurately, maintaining parent-child relationships and consistent trace IDs across graph boundaries. [libs/langgraph/tests/test_tracing_interops.py:61-118]()

Sources: [libs/langgraph/langgraph/_internal/_config.py:131-199](), [libs/langgraph/tests/test_config_async.py:31-125](), [libs/langgraph/tests/test_tracing_interops.py:61-118]()

---

## Implementation Details

### Runtime Retrieval
While parameter injection is the preferred method, helper functions like `get_runtime` (or `get_config()`, `get_store()`, `get_stream_writer()`) allow retrieving execution state and dependencies from within a function context.

```python
def my_node(state: State, config: RunnableConfig):
    runtime = get_runtime(Context)
    # ...
```

Sources: [libs/langgraph/langgraph/runtime.py:22-23](), [libs/langgraph/langgraph/config.py:17-196]()

### Runtime Merging and Overriding
The `Runtime` class supports functional updates:
*   **`patch(**overrides)`**: Returns a new `Runtime` instance with specific fields updated. [libs/langgraph/langgraph/runtime.py:55-58]()
*   **`merge(other)`**: Combines two runtime objects, where non-falsy values take precedence. [libs/langgraph/tests/test_runtime.py:80-92]()

Sources: [libs/langgraph/langgraph/runtime.py:26-125](), [libs/langgraph/tests/test_runtime.py:70-101]()

---

## Configuration Summary

The runtime system relies on internal configuration keys to pass the `Runtime` object through the `RunnableConfig`.

| Constant | Value | Description |
|----------|-------|-------------|
| `CONFIG_KEY_RUNTIME` | `"__pregel_runtime"` | Key in `configurable` for the `Runtime` instance. [libs/langgraph/langgraph/_internal/_constants.py:11]() |
| `CONF` | `"configurable"` | The key in `RunnableConfig` containing the runtime metadata. [libs/langgraph/langgraph/_internal/_constants.py:11]() |

Sources: [libs/langgraph/langgraph/_internal/_constants.py:11](), [libs/langgraph/langgraph/runtime.py:11-12]()

---

# Page: Caching System

# Caching System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [libs/checkpoint-sqlite/langgraph/cache/sqlite/__init__.py](libs/checkpoint-sqlite/langgraph/cache/sqlite/__init__.py)
- [libs/checkpoint/langgraph/cache/base/__init__.py](libs/checkpoint/langgraph/cache/base/__init__.py)
- [libs/checkpoint/langgraph/cache/memory/__init__.py](libs/checkpoint/langgraph/cache/memory/__init__.py)

</details>



This page documents the LangGraph caching system, which provides result memoization for nodes and tasks to avoid redundant re-execution. It covers the `BaseCache` interface, cache key generation, TTL handling, and the memory and SQLite cache implementations.

---

## Overview

The caching system allows individual execution contexts to skip re-execution if their inputs and cache keys have been processed previously. 

| Component | Responsibility |
|:---|:---|
| **`BaseCache`** | Abstract base class for cache storage backends [libs/checkpoint/langgraph/cache/base/__init__.py:15-16](). |
| **`Namespace`** | A tuple of strings isolating cache entries [libs/checkpoint/langgraph/cache/base/__init__.py:11-11](). |
| **`FullKey`** | A composite identifier `(Namespace, str)` for cache lookups [libs/checkpoint/langgraph/cache/base/__init__.py:12-12](). |

Sources: [libs/checkpoint/langgraph/cache/base/__init__.py:11-16]()

---

## Cache Key Generation and Structure

The execution engine uses `FullKey` structures to perform lookups across namespaces.
* **`Namespace`**: `tuple[str, ...]` defining the context scope [libs/checkpoint/langgraph/cache/base/__init__.py:11-11]().
* **`FullKey`**: `tuple[Namespace, str]` uniquely identifying an item [libs/checkpoint/langgraph/cache/base/__init__.py:12-12]().
* **Serializer**: Uses `JsonPlusSerializer` (with `pickle_fallback=False`) by default via `BaseCache.serde` [libs/checkpoint/langgraph/cache/base/__init__.py:18-18]().

Sources: [libs/checkpoint/langgraph/cache/base/__init__.py:11-13](), [libs/checkpoint/langgraph/cache/base/__init__.py:18-18]()

---

## Cache Backend Interface (`BaseCache`)

All caching backends subclass `BaseCache`, an abstract base class (`ABC`) supporting both synchronous and asynchronous operations [libs/checkpoint/langgraph/cache/base/__init__.py:15-48]().

### Abstract Methods
* `get(keys: Sequence[FullKey]) -> dict[FullKey, ValueT]` [libs/checkpoint/langgraph/cache/base/__init__.py:25-27]()
* `aget(keys: Sequence[FullKey]) -> dict[FullKey, ValueT]` [libs/checkpoint/langgraph/cache/base/__init__.py:29-31]()
* `set(pairs: Mapping[FullKey, tuple[ValueT, int | None]]) -> None` [libs/checkpoint/langgraph/cache/base/__init__.py:33-35]()
* `aset(pairs: Mapping[FullKey, tuple[ValueT, int | None]]) -> None` [libs/checkpoint/langgraph/cache/base/__init__.py:37-39]()
* `clear(namespaces: Sequence[Namespace] | None = None) -> None` [libs/checkpoint/langgraph/cache/base/__init__.py:41-43]()
* `aclear(namespaces: Sequence[Namespace] | None = None) -> None` [libs/checkpoint/langgraph/cache/base/__init__.py:45-48]()

Sources: [libs/checkpoint/langgraph/cache/base/__init__.py:15-48]()

---

## Backend Implementations

### 1. InMemoryCache
`InMemoryCache` provides a thread-safe, non-persistent in-memory cache implementation [libs/checkpoint/langgraph/cache/memory/__init__.py:11-15]().
* **Storage Structure**: Nested dictionary `self._cache: dict[Namespace, dict[str, tuple[str, bytes, float | None]]]` [libs/checkpoint/langgraph/cache/memory/__init__.py:14-14]().
* **Concurrency**: Uses `threading.RLock` to ensure thread safety during reads, writes, and expirations [libs/checkpoint/langgraph/cache/memory/__init__.py:15-15]().
* **TTL Handling**: Checks current UTC timestamps against expiration floats during `.get()` calls, automatically deleting expired entries [libs/checkpoint/langgraph/cache/memory/__init__.py:22-31]().

Sources: [libs/checkpoint/langgraph/cache/memory/__init__.py:11-73]()

### 2. SqliteCache
`SqliteCache` provides a file-based persistent cache backed by SQLite [libs/checkpoint-sqlite/langgraph/cache/sqlite/__init__.py:13-15]().
* **Database Connection**: Configured with WAL (`journal_mode=WAL`) for concurrency and atomicity, along with a `threading.RLock` [libs/checkpoint-sqlite/langgraph/cache/sqlite/__init__.py:25-32]().
* **Schema**: A single `cache` table storing `ns`, `key`, `expiry`, `encoding`, and `val` [libs/checkpoint-sqlite/langgraph/cache/sqlite/__init__.py:35-42]().
* **TTL Purging**: Expired items are filtered and purged during `.get()` queries if `now > expiry` [libs/checkpoint-sqlite/langgraph/cache/sqlite/__init__.py:62-68]().

Sources: [libs/checkpoint-sqlite/langgraph/cache/sqlite/__init__.py:13-120]()

---

## Execution Integration

The following sequence diagram illustrates how execution components interact with `BaseCache` implementations to perform lookups and cache stores.

```mermaid
sequenceDiagram
    participant "Engine" as "Execution Engine"
    participant "Cache" as "BaseCache (InMemoryCache / SqliteCache)"
    participant "Serde" as "JsonPlusSerializer"

    "Engine"->>+ "Cache": "get([FullKey])"
    "Cache"->>+ "Serde": "loads_typed((encoding, raw))"
    "Serde"-->>- "Cache": "Deserialized ValueT"
    "Cache"-->>- "Engine": "dict[FullKey, ValueT]"
    
    alt "Cache Miss"
        "Engine"->>+ "Cache": "set({FullKey: (ValueT, ttl)})"
        "Cache"->>+ "Serde": "dumps_typed(ValueT)"
        "Serde"-->>- "Cache": "encoding, raw"
        "Cache"-->>- "Engine": "Stored"
    end
```
Sources: [libs/checkpoint/langgraph/cache/base/__init__.py:25-38](), [libs/checkpoint-sqlite/langgraph/cache/sqlite/__init__.py:46-92](), [libs/checkpoint/langgraph/cache/memory/__init__.py:17-53]()

---

## Code Entity Mapping

This diagram maps the natural language concepts of the caching system to the underlying python classes and files.

```mermaid
graph TD
    subgraph "Base Definitions"
        BC["BaseCache"] --> |"defined in"| BC_FILE["libs/checkpoint/langgraph/cache/base/__init__.py"]
        FK["FullKey / Namespace"] --> |"defined in"| BC_FILE
    end

    subgraph "Memory Implementation"
        IMC["InMemoryCache"] --> |"implements"| BC
        IMC --> |"defined in"| IMC_FILE["libs/checkpoint/langgraph/cache/memory/__init__.py"]
    end

    subgraph "SQLite Implementation"
        SQC["SqliteCache"] --> |"implements"| BC
        SQC --> |"defined in"| SQC_FILE["libs/checkpoint-sqlite/langgraph/cache/sqlite/__init__.py"]
    end
```
Sources: [libs/checkpoint/langgraph/cache/base/__init__.py:1-48](), [libs/checkpoint/langgraph/cache/memory/__init__.py:11-73](), [libs/checkpoint-sqlite/langgraph/cache/sqlite/__init__.py:13-120]()

---

## Key Functions and Classes Reference

### `BaseCache`
* **File**: `libs/checkpoint/langgraph/cache/base/__init__.py` [libs/checkpoint/langgraph/cache/base/__init__.py:15-15]()
* **Role**: Abstract interface defining synchronization, serialization (`serde`), and cache contract methods (`get`, `set`, `clear`, and their async counterparts).

### `InMemoryCache`
* **File**: `libs/checkpoint/langgraph/cache/memory/__init__.py` [libs/checkpoint/langgraph/cache/memory/__init__.py:11-11]()
* **Role**: In-memory dictionary store wrapped with `threading.RLock` and TTL expiration checks [libs/checkpoint/langgraph/cache/memory/__init__.py:14-31]().

### `SqliteCache`
* **File**: `libs/checkpoint-sqlite/langgraph/cache/sqlite/__init__.py` [libs/checkpoint-sqlite/langgraph/cache/sqlite/__init__.py:13-13]()
* **Role**: SQLite-backed persistent cache utilizing WAL mode, thread-safe locking, and table schema management for keys, namespaces, and expiration times [libs/checkpoint-sqlite/langgraph/cache/sqlite/__init__.py:25-42]().

Sources: [libs/checkpoint/langgraph/cache/base/__init__.py:15-48](), [libs/checkpoint/langgraph/cache/memory/__init__.py:11-73](), [libs/checkpoint-sqlite/langgraph/cache/sqlite/__init__.py:13-120]()

---

# Page: Streaming Architecture

# Streaming Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [libs/langgraph/langgraph/stream/__init__.py](libs/langgraph/langgraph/stream/__init__.py)
- [libs/langgraph/langgraph/stream/_mux.py](libs/langgraph/langgraph/stream/_mux.py)
- [libs/langgraph/langgraph/stream/_types.py](libs/langgraph/langgraph/stream/_types.py)
- [libs/langgraph/langgraph/stream/run_stream.py](libs/langgraph/langgraph/stream/run_stream.py)
- [libs/langgraph/langgraph/stream/stream_channel.py](libs/langgraph/langgraph/stream/stream_channel.py)
- [libs/langgraph/langgraph/stream/transformers.py](libs/langgraph/langgraph/stream/transformers.py)
- [libs/langgraph/tests/test_interleave_arrival_order.py](libs/langgraph/tests/test_interleave_arrival_order.py)
- [libs/langgraph/tests/test_pregel_stream_events_v3.py](libs/langgraph/tests/test_pregel_stream_events_v3.py)
- [libs/langgraph/tests/test_stream_before_builtins.py](libs/langgraph/tests/test_stream_before_builtins.py)
- [libs/langgraph/tests/test_stream_data_transformers.py](libs/langgraph/tests/test_stream_data_transformers.py)
- [libs/langgraph/tests/test_stream_events_v3.py](libs/langgraph/tests/test_stream_events_v3.py)
- [libs/langgraph/tests/test_stream_events_v3_kwarg_forwarding.py](libs/langgraph/tests/test_stream_events_v3_kwarg_forwarding.py)
- [libs/langgraph/tests/test_stream_lifecycle_transformer.py](libs/langgraph/tests/test_stream_lifecycle_transformer.py)
- [libs/langgraph/tests/test_stream_messages_transformer.py](libs/langgraph/tests/test_stream_messages_transformer.py)
- [libs/langgraph/tests/test_stream_subgraph_transformer.py](libs/langgraph/tests/test_stream_subgraph_transformer.py)
- [libs/prebuilt/langgraph/prebuilt/_tool_call_transformer.py](libs/prebuilt/langgraph/prebuilt/_tool_call_transformer.py)
- [libs/prebuilt/tests/test_tool_call_transformer.py](libs/prebuilt/tests/test_tool_call_transformer.py)

</details>



The streaming architecture in LangGraph (introduced in v3) implements a pull-based, reactive pipeline that transforms raw graph execution events into typed projections. Rather than relying on a fixed set of stream modes, the v3 subsystem uses a **Transformer-Mux** pattern, enabling extensible, nested, and granular streaming of state snapshots, model messages, tool execution deltas, and subgraph lifecycles.

Sources: [libs/langgraph/langgraph/stream/run_stream.py:1-75](), [libs/langgraph/langgraph/stream/_mux.py:26-46]()

---

## 1. Core Components

The streaming subsystem is organized around three primary primitives: `StreamMux`, `StreamTransformer`, and `StreamChannel`.

### StreamMux
`StreamMux` acts as the central event dispatcher for streaming operations. It owns the root event log (`StreamChannel[ProtocolEvent]`) and routes `ProtocolEvent` dicts through an ordered transformer pipeline [libs/langgraph/langgraph/stream/_mux.py:26-46]().

*   **Sequencing**: Assigns a monotonic sequence number (`seq`) to each event to establish a total order across concurrent stream modes [libs/langgraph/langgraph/stream/_mux.py:39-41]().
*   **Nesting**: Supports child mux creation via `_make_child(scope)`, maintaining correct namespace contexts for subgraphs [libs/langgraph/langgraph/stream/_mux.py:175-188]().
*   **Transformer Ordering**: Registers transformers with `before_builtins = True` ahead of standard built-ins (e.g., `MessagesTransformer`), allowing content mutations like PII redaction or filtering prior to snapshotting [libs/langgraph/langgraph/stream/_mux.py:123-148]().

### StreamTransformer
`StreamTransformer` is an abstract base class defining projection rules. Transformers can be marked native via `_native = True`, exposing their projection keys directly as attributes on the run stream handle [libs/langgraph/langgraph/stream/_types.py:44-52]().

Key hooks include:
*   `init()`: Returns the projection dictionary (e.g., `{"values": StreamChannel()}`) [libs/langgraph/langgraph/stream/_types.py:127-138]().
*   `process(event)`: Synchronously inspects or mutates protocol events [libs/langgraph/langgraph/stream/_types.py:148-161]().
*   `aprocess(event)`: Asynchronous counterpart for I/O-bound projections [libs/langgraph/langgraph/stream/_types.py:166-167]().

### StreamChannel
`StreamChannel` provides a drainable FIFO buffer supporting sync and async iteration. It can bind to a pull callback (`_request_more`), which invokes graph steps dynamically when consumers empty the buffer [libs/langgraph/langgraph/stream/stream_channel.py:1-20]().

Sources: [libs/langgraph/langgraph/stream/_mux.py:26-158](), [libs/langgraph/langgraph/stream/_types.py:44-140](), [libs/langgraph/langgraph/stream/stream_channel.py:1-20]()

---

## 2. Data Flow and Event Propagation

Raw outputs from the graph execution engine are converted into uniform protocol envelopes and routed through the transformer pipeline.

Title: "Event Propagation and Pipeline Architecture"
```mermaid
graph TD
    subgraph "Execution Engine"
        NodeExecution["Node Execution"] --> StreamChunk["StreamChunk (Tuple)"]
    end

    subgraph "Stream Infrastructure"
        StreamChunk --> Conv["convert_to_protocol_event"]
        Conv --> PE["ProtocolEvent TypedDict"]
        PE --> Mux["StreamMux.push()"]
        
        subgraph "StreamTransformer Pipeline"
            Mux --> VT["ValuesTransformer"]
            Mux --> MT["MessagesTransformer"]
            Mux --> UT["UpdatesTransformer"]
            Mux --> LT["LifecycleTransformer"]
        end
        
        VT --> VLog["run.values StreamChannel"]
        MT --> MLog["run.messages StreamChannel"]
        UT --> ULog["run.updates StreamChannel"]
        LT --> LLog["run.lifecycle StreamChannel"]
    end

    VLog --> UserLoop["User Loop: 'for val in run.values'"]
    UserLoop --> Pump["GraphRunStream._pump_next()"]
    Pump --> NodeExecution
```
Sources: [libs/langgraph/langgraph/stream/run_stream.py:123-147](), [libs/langgraph/langgraph/stream/_mux.py:230-250](), [libs/langgraph/langgraph/stream/transformers.py:28-154]()

---

## 3. StreamMode Transformers and Subgraph Streaming

Built-in transformers map directly to supported stream modes:

| Transformer Class | Stream Mode | Projection Attribute | Description |
| :--- | :--- | :--- | :--- |
| `ValuesTransformer` | `"values"` | `run.values` | Full state snapshots after each graph step [libs/langgraph/langgraph/stream/transformers.py:28-44]() |
| `UpdatesTransformer` | `"updates"` | `run.updates` | Dictionary of `{node_name: output}` for the current step [libs/langgraph/langgraph/stream/transformers.py:120-135]() |
| `MessagesTransformer` | `"messages"` | `run.messages` | Yields `ChatModelStream` objects per LLM invocation [libs/langgraph/langgraph/stream/transformers.py:155-182]() |
| `CustomTransformer` | `"custom"` | `run.custom` | Payloads emitted via `get_stream_writer()` [libs/langgraph/langgraph/stream/transformers.py:85-97]() |
| `LifecycleTransformer` | `"tasks"` | `run.lifecycle` | Emits `started`/`completed` events for graphs and subgraphs [libs/langgraph/langgraph/stream/transformers.py:441-455]() |
| `ToolCallTransformer` | `"tools"` | `run.tool_calls` | (Prebuilt) Projects tool events into `ToolCallStream` handles [libs/prebuilt/langgraph/prebuilt/_tool_call_transformer.py:44-64]() |

### Subgraph Architecture
When nested graphs execute, `SubgraphTransformer` listens to `"tasks"` events to discover subgraph boundaries. It uses `StreamMux._make_child(scope)` to instantiate child mini-muxes, supplying scoped run streams (`SubgraphRunStream`) exposing isolated `.values`, `.messages`, and other projections [libs/langgraph/langgraph/stream/transformers.py:315-340](), [libs/langgraph/langgraph/stream/run_stream.py:65-66]().

Sources: [libs/langgraph/langgraph/stream/transformers.py:28-182](), [libs/prebuilt/langgraph/prebuilt/_tool_call_transformer.py:44-64]()

---

## 4. The V3 Protocol and Run Streams

`GraphRunStream` implements a caller-driven, pull-based streaming model. Execution does not occur in a background thread; iteration over any projection acts as the execution pump [libs/langgraph/langgraph/stream/run_stream.py:57-75]().

Title: "Code Entity Association: Run Streams and Muxes"
```mermaid
classDiagram
    class Pregel {
        +stream_events(version="v3")
    }
    class GraphRunStream {
        +values: StreamChannel
        +messages: StreamChannel
        +lifecycle: StreamChannel
        +subgraphs: StreamChannel
        -_pump_next()
    }
    class StreamMux {
        +push(event: ProtocolEvent)
        +bind_pump(fn: Callable)
        +_make_child(scope)
    }
    class StreamChannel {
        +push(item)
        +__iter__()
    }
    class ProtocolEvent {
        +method: str
        +params: dict
        +seq: int
    }

    Pregel ..> GraphRunStream : "creates"
    GraphRunStream *-- StreamMux : "owns"
    StreamMux *-- StreamChannel : "manages"
    GraphRunStream --|> StreamChannel : "exposes as attrs"
    GraphRunStream ..> ProtocolEvent : "consumes"
```
Sources: [libs/langgraph/langgraph/stream/run_stream.py:37-98](), [libs/langgraph/langgraph/stream/_mux.py:26-46](), [libs/langgraph/langgraph/stream/stream_channel.py:22-40]()

### Pumping Lifecycle
1.  Consumer iterates over a projection (e.g., `for val in run.values:`).
2.  `StreamChannel.__iter__()` finds its internal buffer empty and invokes its `_request_more` callback [libs/langgraph/langgraph/stream/stream_channel.py:1-40]().
3.  The callback invokes `GraphRunStream._pump_next()`, advancing `self._graph_iter` by one step [libs/langgraph/langgraph/stream/run_stream.py:123-138]().
4.  The generated step chunk is converted via `convert_to_protocol_event()` and pushed to `StreamMux` [libs/langgraph/langgraph/stream/run_stream.py:134-137](), [libs/langgraph/langgraph/stream/_convert.py:1-30]().
5.  `StreamMux` dispatches the event to active transformers, populating projection buffers [libs/langgraph/langgraph/stream/_mux.py:230-245]().

Sources: [libs/langgraph/langgraph/stream/run_stream.py:123-172](), [libs/langgraph/langgraph/stream/stream_channel.py:1-50](), [libs/langgraph/langgraph/stream/_convert.py:1-30]()

---

## 5. Message and Tool Streaming Details

### MessagesTransformer
`MessagesTransformer` standardizes `run.messages` by processing two distinct inputs via `StreamMessagesHandler`: [libs/langgraph/langgraph/stream/transformers.py:155-182]()
1.  **Protocol Events**: Captures `"message-start"`, `"content-block-delta"`, and `"message-finish"` events emitted through the `on_stream_event` callback [libs/langgraph/langgraph/stream/transformers.py:167-171]().
2.  **Finalized Messages**: Captures complete `AIMessage` instances from `on_chain_end` when nodes return completed messages, replaying them via `message_to_events` [libs/langgraph/langgraph/stream/transformers.py:172-175]().

### ToolCallTransformer and StreamToolCallHandler
`ToolCallTransformer` (from `langgraph-prebuilt`) projects `"tools"` channel events into `ToolCallStream` handles exposed on `run.tool_calls` [libs/prebuilt/langgraph/prebuilt/_tool_call_transformer.py:44-52](). It handles `"tool-started"` events by initializing new streams, accumulates `"tool-output-delta"` payloads, and closes streams upon receiving `"tool-finished"` or `"tool-error"` [libs/prebuilt/langgraph/prebuilt/_tool_call_transformer.py:135-146](). Concurrently, `StreamToolCallHandler` intercepts callback events and coordinates with `ToolRuntime` context variables [libs/langgraph/langgraph/pregel/_tools.py:26-52]().

Sources: [libs/langgraph/langgraph/stream/transformers.py:155-268](), [libs/langgraph/langgraph/pregel/_messages.py:49-105](), [libs/langgraph/langgraph/pregel/_tools.py:26-120](), [libs/prebuilt/langgraph/prebuilt/_tool_call_transformer.py:44-165]()

---

# Page: Persistence and Memory

# Persistence and Memory

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/README.md](examples/README.md)
- [libs/checkpoint-conformance/langgraph/checkpoint/conformance/spec/_delta_fixtures.py](libs/checkpoint-conformance/langgraph/checkpoint/conformance/spec/_delta_fixtures.py)
- [libs/checkpoint-conformance/langgraph/checkpoint/conformance/spec/test_delta_channel_history.py](libs/checkpoint-conformance/langgraph/checkpoint/conformance/spec/test_delta_channel_history.py)
- [libs/checkpoint-postgres/README.md](libs/checkpoint-postgres/README.md)
- [libs/checkpoint-postgres/tests/test_delta_plain_value_seed.py](libs/checkpoint-postgres/tests/test_delta_plain_value_seed.py)
- [libs/checkpoint-sqlite/README.md](libs/checkpoint-sqlite/README.md)
- [libs/checkpoint/README.md](libs/checkpoint/README.md)
- [libs/checkpoint/langgraph/checkpoint/base/__init__.py](libs/checkpoint/langgraph/checkpoint/base/__init__.py)
- [libs/checkpoint/langgraph/checkpoint/memory/__init__.py](libs/checkpoint/langgraph/checkpoint/memory/__init__.py)
- [libs/checkpoint/tests/test_memory.py](libs/checkpoint/tests/test_memory.py)
- [libs/cli/js-examples/README.md](libs/cli/js-examples/README.md)
- [libs/langgraph/tests/test_delta_channel_migration.py](libs/langgraph/tests/test_delta_channel_migration.py)
- [libs/prebuilt/README.md](libs/prebuilt/README.md)

</details>



## Purpose and Scope
This page provides an overview of LangGraph's persistence and memory architecture, which is split into two distinct layers serving complementary purposes for stateful applications: checkpointers for per-thread execution state and durable workflows, and stores for cross-thread long-term memory. 

As a PARENT page, this section covers high-level concepts and links to child pages for implementation details.

| Layer | Interface | Scope | Primary Purpose |
|-------|-----------|-------|-----------------|
| **Checkpointer** | `BaseCheckpointSaver` | Per-thread | Durable execution, error recovery, and "Time Travel" (state replay) [libs/checkpoint/langgraph/checkpoint/base/__init__.py:182-192]() |
| **Store** | `BaseStore` | Cross-thread | Long-term memory, shared knowledge, user profiles, and global state |

Sources: [libs/checkpoint/langgraph/checkpoint/memory/__init__.py:33-46](), [libs/checkpoint/langgraph/checkpoint/base/__init__.py:176-180]()

### System Architecture

The following diagram illustrates how these two systems interact with graph execution threads.

**Persistence Architecture Overview**
```mermaid
graph TD
    subgraph "Execution_Contexts"
        [T1]Thread_A["Thread_A_(thread_id='A')"]
        [T2]Thread_B["Thread_B_(thread_id='B')"]
    end

    subgraph "Checkpointer_Layer_(Per-Thread)"
        [CP_A]CP_History_A["Checkpoint_History_for_A"]
        [CP_B]CP_History_B["Checkpoint_History_for_B"]
    end

    subgraph "Store_Layer_(Cross-Thread)"
        [NS_USER]NS_User_123["Namespace:_('users',_'123')"]
        [NS_GLOBAL]NS_Memories["Namespace:_('memories',)"]
    end

    [T1]Thread_A -->|"read/write"| [CP_A]CP_History_A
    [T2]Thread_B -->|"read/write"| [CP_B]CP_History_B
    
    [T1]Thread_A -->|"InjectedStore"| [NS_USER]NS_User_123
    [T2]Thread_B -->|"InjectedStore"| [NS_USER]NS_User_123
    [T1]Thread_A -->|"InjectedStore"| [NS_GLOBAL]NS_Memories

    [CP_A]CP_History_A -.["BaseCheckpointSaver"]-> [BACKEND_CP]Checkpointer_Impls["PostgresSaver\nSqliteSaver\nInMemorySaver"]
    [NS_USER]NS_User_123 -.["BaseStore"]-> [BACKEND_STORE]Store_Impls["PostgresStore\nSqliteStore"]
```
Sources: [libs/checkpoint/langgraph/checkpoint/memory/__init__.py:33-46](), [libs/checkpoint/langgraph/checkpoint/base/__init__.py:176-180]()

---

## 4.1. Checkpointing Architecture
The checkpointer subsystem revolves around the `BaseCheckpointSaver` interface, which defines methods for saving, retrieving, and listing checkpoints and pending writes. Key data models include `Checkpoint` (state snapshots), `CheckpointTuple` (bundles config, checkpoint, metadata, and pending writes), and `CheckpointMetadata` (source, step, parents, run_id).

For details on the interface contract, data models, and the checkpoint lifecycle, see [Checkpointing Architecture](#4.1).

Sources: [libs/checkpoint/langgraph/checkpoint/base/__init__.py:39-148]()

---

## 4.2. Checkpoint Implementations
LangGraph provides concrete checkpointer implementations across different backends:
- **`PostgresSaver` / `AsyncPostgresSaver`**: Production-ready storage backed by Postgres (`psycopg`).
- **`SqliteSaver` / `AsyncSqliteSaver`**: Lightweight and local development storage backed by SQLite and `aiosqlite`.
- **`InMemorySaver`**: Ephemeral storage using `defaultdict` for testing and debugging [libs/checkpoint/langgraph/checkpoint/memory/__init__.py:34-85]().
- **Shallow Savers & Delta Channels**: Optimized history tracking via `DeltaChannel` and delta-channel pruning [libs/checkpoint/langgraph/checkpoint/base/__init__.py:150-183]().

For details on database schemas, migrations, delta channel history, and pruning, see [Checkpoint Implementations](#4.2).

Sources: [libs/checkpoint/langgraph/checkpoint/memory/__init__.py:33-85](), [libs/checkpoint/langgraph/checkpoint/base/__init__.py:150-183]()

---

## 4.3. Store System
The `BaseStore` interface provides cross-thread persistent document storage. Unlike thread-scoped checkpointers, stores use hierarchical namespaces to let nodes read and write shared user state, memory profiles, or global knowledge bases across multiple independent threads.

For details on interface design, batching, embeddings, namespace scoping, and backend implementations, see [Store System](#4.3).

Sources: [libs/checkpoint/langgraph/checkpoint/base/__init__.py:176-180]()

---

## 4.4. Serialization
Serialization converts complex Python state objects into storable payloads. LangGraph provides:
- **`JsonPlusSerializer`**: The default high-performance serializer supporting Pydantic models, datetimes, and custom types via `ormsgpack` [libs/checkpoint/langgraph/checkpoint/serde/jsonplus.py:82-106]().
- **`EncryptedSerializer`**: An encryption wrapper providing at-rest data security using a `CipherProtocol` [libs/checkpoint/langgraph/checkpoint/base/__init__.py:20-20]().
- **Security Allow-lists**: Restricting deserialization via `LANGGRAPH_STRICT_MSGPACK=true` or explicit module allow-lists.

For details on serializers, encryption protocols, and security settings, see [Serialization](#4.4).

Sources: [libs/checkpoint/langgraph/checkpoint/serde/jsonplus.py:82-106](), [libs/checkpoint/langgraph/checkpoint/base/__init__.py:20-22]()

---

## 4.5. Time Travel and State Forking
Because every superstep produces an immutable checkpoint, LangGraph natively supports time-travel operations:
- **Replay**: Resuming graph execution from any prior `checkpoint_id`.
- **Forking**: Branching a new execution path by updating past state.
- **Migration**: Schema version migrations across checkpointer updates.

For details on replay, forking, `ReplayState`, and schema migrations, see [Time Travel and State Forking](#4.5).

Sources: [libs/checkpoint/langgraph/checkpoint/base/__init__.py:39-125]()

---

## 4.6. Checkpointer Conformance Test Suite
The `langgraph-checkpoint-conformance` package provides spec tests, capability declarations, and validation tooling to verify that third-party checkpointer implementations fully comply with the LangGraph runtime contract.

For details on conformance testing and spec requirements, see [Checkpointer Conformance Test Suite](#4.6).

Sources: [libs/checkpoint-conformance/langgraph/checkpoint/conformance/spec/test_delta_channel_history.py:1-35]()

---

## Summary of Core Entities

The following diagram maps the conceptual persistence entities to their specific code implementations.

**Entity to Code Mapping**
```mermaid
classDiagram
    class BaseCheckpointSaver {
        <<interface>>
        +get_tuple(config)
        +put(config, checkpoint, metadata, new_versions)
        +list(config, filter, before, limit)
    }
    class AsyncPostgresSaver {
        +conn AsyncConnection
        +pipe AsyncPipeline
        +setup()
        +aget_tuple(config)
    }
    class InMemorySaver {
        +storage defaultdict
        +writes defaultdict
        +blobs dict
    }
    class SerializerProtocol {
        <<interface>>
        +loads_typed(data)
        +dumps_typed(obj)
    }
    class JsonPlusSerializer {
        +pickle_fallback bool
        +allowed_msgpack_modules list
        +loads_typed(data)
        +dumps_typed(obj)
    }
    
    BaseCheckpointSaver <|-- AsyncPostgresSaver : libs/checkpoint-postgres/langgraph/checkpoint/postgres/aio.py
    BaseCheckpointSaver <|-- InMemorySaver : libs/checkpoint/langgraph/checkpoint/memory/__init__.py
    AsyncPostgresSaver o-- SerializerProtocol : uses_for_serde
    InMemorySaver o-- SerializerProtocol : uses_for_serde
    SerializerProtocol <|-- JsonPlusSerializer : libs/checkpoint/langgraph/checkpoint/serde/jsonplus.py
```
Sources: [libs/checkpoint-postgres/langgraph/checkpoint/postgres/aio.py:40-50](), [libs/checkpoint/langgraph/checkpoint/memory/__init__.py:33-46](), [libs/checkpoint/langgraph/checkpoint/base/__init__.py:176-200](), [libs/checkpoint/langgraph/checkpoint/serde/jsonplus.py:82-95]()

**Sources**:
- [libs/checkpoint/langgraph/checkpoint/base/__init__.py]()
- [libs/checkpoint/langgraph/checkpoint/memory/__init__.py]()
- [libs/checkpoint-postgres/langgraph/checkpoint/postgres/aio.py]()
- [libs/checkpoint-postgres/langgraph/checkpoint/postgres/base.py]()
- [libs/checkpoint-postgres/langgraph/checkpoint/postgres/shallow.py]()
- [libs/checkpoint-sqlite/langgraph/checkpoint/sqlite/aio.py]()
- [libs/checkpoint/langgraph/checkpoint/serde/jsonplus.py]()
- [libs/checkpoint-conformance/langgraph/checkpoint/conformance/spec/test_delta_channel_history.py]()

---

# Page: Checkpointing Architecture

# Checkpointing Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [libs/checkpoint-conformance/langgraph/checkpoint/conformance/spec/_delta_fixtures.py](libs/checkpoint-conformance/langgraph/checkpoint/conformance/spec/_delta_fixtures.py)
- [libs/checkpoint-conformance/langgraph/checkpoint/conformance/spec/test_delta_channel_history.py](libs/checkpoint-conformance/langgraph/checkpoint/conformance/spec/test_delta_channel_history.py)
- [libs/checkpoint/langgraph/checkpoint/base/__init__.py](libs/checkpoint/langgraph/checkpoint/base/__init__.py)
- [libs/checkpoint/langgraph/checkpoint/memory/__init__.py](libs/checkpoint/langgraph/checkpoint/memory/__init__.py)
- [libs/checkpoint/tests/test_memory.py](libs/checkpoint/tests/test_memory.py)
- [libs/langgraph/langgraph/pregel/_checkpoint.py](libs/langgraph/langgraph/pregel/_checkpoint.py)
- [libs/langgraph/langgraph/pregel/_loop.py](libs/langgraph/langgraph/pregel/_loop.py)
- [libs/langgraph/langgraph/pregel/_task_status.py](libs/langgraph/langgraph/pregel/_task_status.py)
- [libs/langgraph/langgraph/pregel/main.py](libs/langgraph/langgraph/pregel/main.py)
- [libs/langgraph/tests/memory_assert.py](libs/langgraph/tests/memory_assert.py)
- [libs/langgraph/tests/test_delta_channel_exit_mode.py](libs/langgraph/tests/test_delta_channel_exit_mode.py)
- [libs/langgraph/tests/test_delta_channel_fork.py](libs/langgraph/tests/test_delta_channel_fork.py)
- [libs/langgraph/tests/test_delta_channel_migration.py](libs/langgraph/tests/test_delta_channel_migration.py)
- [libs/langgraph/tests/test_delta_channel_supersteps_bound.py](libs/langgraph/tests/test_delta_channel_supersteps_bound.py)
- [libs/langgraph/tests/test_delta_channel_to_plain.py](libs/langgraph/tests/test_delta_channel_to_plain.py)
- [libs/langgraph/tests/test_delta_channel_update_state.py](libs/langgraph/tests/test_delta_channel_update_state.py)
- [libs/langgraph/tests/test_interrupt_state.py](libs/langgraph/tests/test_interrupt_state.py)

</details>



## Purpose and Scope

This document describes the checkpointing architecture that enables LangGraph's durable, stateful execution. Checkpoints capture the complete state of a graph at specific points in time, enabling persistence, resumability, time-travel debugging, and human-in-the-loop workflows.

This page covers the checkpoint data model (`Checkpoint`, `CheckpointTuple`, `CheckpointMetadata`, `DeltaChannelHistory`) [libs/checkpoint/langgraph/checkpoint/base/__init__.py:38-183](), the `BaseCheckpointSaver` abstract interface, and how the Pregel execution loop (`PregelLoop`) [libs/langgraph/langgraph/pregel/_loop.py:172]() interacts with the checkpointer. It also details the **DeltaChannel** storage optimization model, which persists incremental writes across supersteps and uses ancestor walks to reconstruct state.

---

## Core Data Structures

The checkpoint system relies on several key typed structures defined in the checkpoint monorepo package.

### Checkpoint TypedDict

The `Checkpoint` TypedDict [libs/checkpoint/langgraph/checkpoint/base/__init__.py:93-125]() represents a complete snapshot of graph state at a specific point in time.

**Diagram: Checkpoint Structure and Entity Mapping**
```mermaid
graph TB
    Checkpoint[""Checkpoint [libs/checkpoint/langgraph/checkpoint/base/__init__.py:93]""]
    
    Checkpoint --> v[""v: int<br/>Format version (currently 4 in _checkpoint.py)""]
    Checkpoint --> id[""id: str<br/>UUID v6 monotonically increasing""]
    Checkpoint --> ts[""ts: str<br/>ISO 8601 timestamp""]
    Checkpoint --> channel_values[""channel_values: dict[str, Any]<br/>Deserialized channel snapshot / _DeltaSnapshot""]
    Checkpoint --> channel_versions[""channel_versions: ChannelVersions<br/>dict[str, str | int | float]""]
    Checkpoint --> versions_seen[""versions_seen: dict[str, ChannelVersions]<br/>Node ID -> channel versions map""]
    Checkpoint --> updated_channels[""updated_channels: list[str] | None<br/>Channels modified in this checkpoint""]
```
Sources: [libs/checkpoint/langgraph/checkpoint/base/__init__.py:93-125](), [libs/langgraph/langgraph/pregel/_checkpoint.py:40-54]()

**Checkpoint Structure Fields**:

| Field | Type | Description |
|-------|------|-------------|
| `v` | `int` | Checkpoint format version (`4`) [libs/langgraph/langgraph/pregel/_checkpoint.py:40]() |
| `id` | `str` | Unique identifier generated via `uuid6`, monotonically increasing [libs/checkpoint/langgraph/checkpoint/base/__init__.py:98-102]() |
| `ts` | `str` | Creation timestamp in ISO 8601 format [libs/checkpoint/langgraph/checkpoint/base/__init__.py:103-104]() |
| `channel_values` | `dict[str, Any]` | Deserialized state values or `_DeltaSnapshot` markers indexed by channel name [libs/checkpoint/langgraph/checkpoint/base/__init__.py:105-109]() |
| `channel_versions` | `ChannelVersions` | Version identifier for each channel [libs/checkpoint/langgraph/checkpoint/base/__init__.py:110-115]() |
| `versions_seen` | `dict[str, ChannelVersions]` | Maps node ID to channel versions that node has processed [libs/checkpoint/langgraph/checkpoint/base/__init__.py:116-121]() |
| `updated_channels` | `list[str] \| None` | List of channel names modified in this checkpoint [libs/checkpoint/langgraph/checkpoint/base/__init__.py:122-124]() |

Sources: [libs/checkpoint/langgraph/checkpoint/base/__init__.py:93-125](), [libs/langgraph/langgraph/pregel/_checkpoint.py:40-54]()

### CheckpointTuple and Metadata

`CheckpointTuple` [libs/checkpoint/langgraph/checkpoint/base/__init__.py:140-148]() wraps a `Checkpoint` with its configuration, parent reference, pending writes, and metadata. `CheckpointMetadata` [libs/checkpoint/langgraph/checkpoint/base/__init__.py:39-89]() captures provenance information including `source` (`"input"`, `"loop"`, `"update"`, `"fork"`), execution `step`, and `counters_since_delta_snapshot`.

Sources: [libs/checkpoint/langgraph/checkpoint/base/__init__.py:39-148]()

---

## BaseCheckpointSaver Interface

The `BaseCheckpointSaver` abstract class defines the interface for saving and loading checkpoints.

**Diagram: BaseCheckpointSaver Interface and Methods**
```mermaid
graph TB
    subgraph "BaseCheckpointSaver [libs/checkpoint/langgraph/checkpoint/base/__init__.py]"
        Saver["BaseCheckpointSaver"]
        
        Saver --> get_tuple[""get_tuple(config: RunnableConfig) -> CheckpointTuple | None""]
        Saver --> aget_tuple[""aget_tuple(config: RunnableConfig) -> CheckpointTuple | None""]
        Saver --> list_method[""list(config: RunnableConfig | None, filter, before, limit) -> Iterator[CheckpointTuple]""]
        Saver --> alist_method[""alist(config: RunnableConfig | None, filter, before, limit) -> AsyncIterator[CheckpointTuple]""]
        Saver --> put[""put(config, checkpoint, metadata, new_versions) -> RunnableConfig""]
        Saver --> aput[""aput(config, checkpoint, metadata, new_versions) -> RunnableConfig""]
        Saver --> put_writes[""put_writes(config, writes, task_id, task_path) -> None""]
        Saver --> aput_writes[""aput_writes(config, writes, task_id, task_path) -> None""]
        Saver --> get_delta_history[""get_delta_channel_history(config, channels) -> Mapping[str, DeltaChannelHistory]""]
    end
```
Sources: [libs/checkpoint/langgraph/checkpoint/base/__init__.py]()

### DeltaChannel History and Ancestor Walks

For channels utilizing `DeltaChannel`, full state is not stored at every step. Instead, `get_delta_channel_history` walks the ancestor chain of checkpoints [libs/checkpoint/langgraph/checkpoint/memory/__init__.py:152-190](), collecting `PendingWrite` objects until it hits a `_DeltaSnapshot` blob or the root of the thread.

Sources: [libs/checkpoint/langgraph/checkpoint/base/__init__.py:150-183](), [libs/checkpoint/langgraph/checkpoint/memory/__init__.py:152-190]()

---

## PregelLoop Checkpoint Lifecycle

The execution loop `PregelLoop` [libs/langgraph/langgraph/pregel/_loop.py:172]() manages checkpoint creation, task execution scheduling, and persisting checkpoints via `aput`/`put` and `aput_writes`/`put_writes`.

**Diagram: PregelLoop Checkpoint Data Flow**
```mermaid
graph TD
    Loop[""PregelLoop._loop() / AsyncPregelLoop._loop() [libs/langgraph/langgraph/pregel/_loop.py]""] --> Load["Load CheckpointTuple via aget_tuple()"]
    Load --> Tasks["Execute PregelExecutableTask items"]
    Tasks --> Collect["Collect Task Writes and PendingWrites"]
    Collect --> Create["create_checkpoint() [libs/langgraph/langgraph/pregel/_checkpoint.py:45]"]
    Create --> Persist["Save Checkpoint and Writes via aput() / aput_writes()"]
    Persist --> Next["Advance Superstep"]
```
Sources: [libs/langgraph/langgraph/pregel/_loop.py:172](), [libs/langgraph/langgraph/pregel/_checkpoint.py:45-54]()

---

## Special Write Markers

When managing task outputs, errors, and interrupts, internal storage utilizes specific markers defined in `langgraph.checkpoint.serde.types`:

| Constant | Value | Role in Checkpoint Writes |
|----------|-------|---------------------------|
| `ERROR` | `-1` | Indicates node execution failure [libs/checkpoint/langgraph/checkpoint/serde/types.py:24]() |
| `SCHEDULED` | `-2` | Marks a task as scheduled [libs/checkpoint/langgraph/checkpoint/serde/types.py:27]() |
| `INTERRUPT` | `-3` | Stores an interrupt payload [libs/checkpoint/langgraph/checkpoint/serde/types.py:25]() |
| `RESUME` | `-4` | Stores resume payloads for interrupts [libs/checkpoint/langgraph/checkpoint/serde/types.py:26]() |

Sources: [libs/checkpoint/langgraph/checkpoint/serde/types.py:23-27]()

---

# Page: Checkpoint Implementations

# Checkpoint Implementations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [libs/checkpoint-postgres/Makefile](libs/checkpoint-postgres/Makefile)
- [libs/checkpoint-postgres/langgraph/checkpoint/postgres/__init__.py](libs/checkpoint-postgres/langgraph/checkpoint/postgres/__init__.py)
- [libs/checkpoint-postgres/langgraph/checkpoint/postgres/aio.py](libs/checkpoint-postgres/langgraph/checkpoint/postgres/aio.py)
- [libs/checkpoint-postgres/langgraph/checkpoint/postgres/base.py](libs/checkpoint-postgres/langgraph/checkpoint/postgres/base.py)
- [libs/checkpoint-postgres/langgraph/checkpoint/postgres/shallow.py](libs/checkpoint-postgres/langgraph/checkpoint/postgres/shallow.py)
- [libs/checkpoint-postgres/tests/compose-postgres.yml](libs/checkpoint-postgres/tests/compose-postgres.yml)
- [libs/checkpoint-postgres/tests/test_async.py](libs/checkpoint-postgres/tests/test_async.py)
- [libs/checkpoint-postgres/tests/test_delta_pagination.py](libs/checkpoint-postgres/tests/test_delta_pagination.py)
- [libs/checkpoint-postgres/tests/test_prune.py](libs/checkpoint-postgres/tests/test_prune.py)
- [libs/checkpoint-postgres/tests/test_sync.py](libs/checkpoint-postgres/tests/test_sync.py)
- [libs/checkpoint-sqlite/langgraph/checkpoint/sqlite/__init__.py](libs/checkpoint-sqlite/langgraph/checkpoint/sqlite/__init__.py)
- [libs/checkpoint-sqlite/langgraph/checkpoint/sqlite/_delta.py](libs/checkpoint-sqlite/langgraph/checkpoint/sqlite/_delta.py)
- [libs/checkpoint-sqlite/langgraph/checkpoint/sqlite/aio.py](libs/checkpoint-sqlite/langgraph/checkpoint/sqlite/aio.py)
- [libs/checkpoint-sqlite/langgraph/checkpoint/sqlite/utils.py](libs/checkpoint-sqlite/langgraph/checkpoint/sqlite/utils.py)
- [libs/checkpoint-sqlite/tests/test_aiosqlite.py](libs/checkpoint-sqlite/tests/test_aiosqlite.py)
- [libs/checkpoint-sqlite/tests/test_delta_channel_migration.py](libs/checkpoint-sqlite/tests/test_delta_channel_migration.py)
- [libs/checkpoint-sqlite/tests/test_delta_parent_walk.py](libs/checkpoint-sqlite/tests/test_delta_parent_walk.py)
- [libs/checkpoint-sqlite/tests/test_sqlite.py](libs/checkpoint-sqlite/tests/test_sqlite.py)
- [libs/langgraph/tests/compose-postgres.yml](libs/langgraph/tests/compose-postgres.yml)
- [libs/langgraph/tests/test_prune_postgres.py](libs/langgraph/tests/test_prune_postgres.py)

</details>



This page documents concrete implementations of the checkpoint persistence layer in LangGraph. These classes provide database backends for saving and restoring graph execution state, including PostgreSQL, SQLite, and in-memory options, alongside database migrations, delta channel history reconstruction, and thread pruning strategies.

---

## Overview of Checkpoint Implementations

LangGraph provides multiple checkpointer implementations inheriting from `BaseCheckpointSaver`:

| Implementation | Module | Async Support | Production Ready | Key Responsibilities |
|---|---|---|---|---|
| `PostgresSaver` / `AsyncPostgresSaver` | `langgraph.checkpoint.postgres` [libs/checkpoint-postgres/langgraph/checkpoint/postgres/__init__.py:45-46](), [libs/checkpoint-postgres/langgraph/checkpoint/postgres/aio.py:45-46]() | Yes | Yes | Full transaction history, connection pooling (`AsyncConnectionPool`), pipeline modes, delta channel walks, thread pruning |
| `SqliteSaver` / `AsyncSqliteSaver` | `langgraph.checkpoint.sqlite` [libs/checkpoint-sqlite/langgraph/checkpoint/sqlite/__init__.py:49-50](), [libs/checkpoint-sqlite/langgraph/checkpoint/sqlite/aio.py:42-43]() | Yes (`AsyncSqliteSaver`) | Limited (Local/Test) | Lightweight sync/async SQLite execution with `WAL` mode |
| `InMemorySaver` | `langgraph.checkpoint.memory` | Yes (native) | No | Transient in-memory dictionary storage for fast testing and debugging |
| `ShallowPostgresSaver` | `langgraph.checkpoint.postgres.shallow` [libs/checkpoint-postgres/langgraph/checkpoint/postgres/shallow.py:169-175]() | Yes | Deprecated | Single latest checkpoint storage per thread/namespace |

Sources: [libs/checkpoint-postgres/langgraph/checkpoint/postgres/__init__.py:45-46](), [libs/checkpoint-postgres/langgraph/checkpoint/postgres/aio.py:45-46](), [libs/checkpoint-sqlite/langgraph/checkpoint/sqlite/__init__.py:49-50](), [libs/checkpoint-sqlite/langgraph/checkpoint/sqlite/aio.py:42-43](), [libs/checkpoint-postgres/langgraph/checkpoint/postgres/shallow.py:169-175]()

---

## PostgreSQL Implementation

### Architecture and Class Hierarchy

The PostgreSQL saver subsystem bridges high-level persistence operations to `psycopg` database connections and asynchronous connection pools.

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
    direction TB
        BaseSaver["Base Checkpointer Interface"]
        AsyncPostgres["Async Postgres Saver"]
        SyncPostgres["Synchronous Postgres Saver"]
    end

    subgraph "CodeEntitySpace"
    direction TB
        BCS["BaseCheckpointSaver[V]"]
        BPS["BasePostgresSaver libs/checkpoint-postgres/langgraph/checkpoint/postgres/base.py:32"]
        APS["AsyncPostgresSaver libs/checkpoint-postgres/langgraph/checkpoint/postgres/aio.py:45"]
        PS["PostgresSaver libs/checkpoint-postgres/langgraph/checkpoint/postgres/__init__.py:45"]
        ACP["AsyncConnectionPool / AsyncConnection"]
        CP["ConnectionPool / Connection"]
    end

    BaseSaver --> BCS
    AsyncPostgres --> APS
    SyncPostgres --> PS
    BCS --> BPS
    BPS --> APS
    BPS --> PS
    APS --> ACP
    PS --> CP
```

Sources: [libs/checkpoint-postgres/langgraph/checkpoint/postgres/base.py:32-32](), [libs/checkpoint-postgres/langgraph/checkpoint/postgres/__init__.py:45-46](), [libs/checkpoint-postgres/langgraph/checkpoint/postgres/aio.py:45-46]()

### Database Schema and Migrations

`BasePostgresSaver` defines sequential SQL migration scripts in `MIGRATIONS` [libs/checkpoint-postgres/langgraph/checkpoint/postgres/base.py:46-94]() that maintain four core tables:

```mermaid
erDiagram
    "checkpoint_migrations" {
        INTEGER v PK "Migration version number"
    }
    
    "checkpoints" {
        TEXT thread_id PK "Thread identifier"
        TEXT checkpoint_ns PK "Checkpoint namespace"
        TEXT checkpoint_id PK "Unique checkpoint UUID"
        TEXT parent_checkpoint_id "Parent checkpoint UUID"
        TEXT type "Checkpoint type discriminator"
        JSONB checkpoint "Serialized checkpoint structure"
        JSONB metadata "Metadata dictionary"
    }
    
    "checkpoint_blobs" {
        TEXT thread_id PK
        TEXT checkpoint_ns PK
        TEXT channel PK "Channel name"
        TEXT version PK "Channel version"
        TEXT type "Serializer type"
        BYTEA blob "Binary payload data"
    }
    
    "checkpoint_writes" {
        TEXT thread_id PK
        TEXT checkpoint_ns PK
        TEXT checkpoint_id PK
        TEXT task_id PK "Task identifier"
        TEXT task_path "Execution task path"
        INTEGER idx PK "Write index"
        TEXT channel "Target channel"
        TEXT type "Serializer type"
        BYTEA blob "Binary write payload"
    }
    
    "checkpoints" ||--o{ "checkpoint_blobs" : "references"
    "checkpoints" ||--o{ "checkpoint_writes" : "references"
```

The `setup()` method queries `checkpoint_migrations` and applies pending migrations sequentially [libs/checkpoint-postgres/langgraph/checkpoint/postgres/__init__.py:90-116](), [libs/checkpoint-postgres/langgraph/checkpoint/postgres/aio.py:95-120]().

Sources: [libs/checkpoint-postgres/langgraph/checkpoint/postgres/base.py:46-94](), [libs/checkpoint-postgres/langgraph/checkpoint/postgres/__init__.py:90-116](), [libs/checkpoint-postgres/langgraph/checkpoint/postgres/aio.py:95-120]()

### Delta Channel History and Pruning

- **Delta Channel History**: `PostgresSaver` supports delta channel history reconstruction (`get_delta_channel_history` / `aget_delta_channel_history`) via staged paged scans (`_DELTA_PAGE_SIZE = 1024`) to traverse parent checkpoint chains [libs/checkpoint-postgres/langgraph/checkpoint/postgres/base.py:24-26]().
- **Thread Pruning**: Pruning utilities use `PRUNE_STRATEGIES` (`keep_latest`, `delete`) and `PRUNE_DELETE_THREADS_SQL` to clean up old or oversized thread history efficiently [libs/checkpoint-postgres/langgraph/checkpoint/postgres/base.py:165-185]().

Sources: [libs/checkpoint-postgres/langgraph/checkpoint/postgres/base.py:24-26](), [libs/checkpoint-postgres/langgraph/checkpoint/postgres/base.py:165-185]()

---

## SQLite Implementation

### Architecture and Class Hierarchy

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
    direction TB
        AsyncSqlite["Async SQLite Saver"]
        SyncSqlite["Synchronous SQLite Saver"]
        QueryUtils["SQL Query & Predicate Utilities"]
    end

    subgraph "CodeEntitySpace"
    direction TB
        AAS["AsyncSqliteSaver libs/checkpoint-sqlite/langgraph/checkpoint/sqlite/aio.py:42"]
        SS["SqliteSaver libs/checkpoint-sqlite/langgraph/checkpoint/sqlite/__init__.py:49"]
        AC["aiosqlite.Connection"]
        SC["sqlite3.Connection"]
        SW["search_where libs/checkpoint-sqlite/langgraph/checkpoint/sqlite/utils.py:77"]
        MP["_metadata_predicate libs/checkpoint-sqlite/langgraph/checkpoint/sqlite/utils.py:32"]
    end

    AsyncSqlite --> AAS
    SyncSqlite --> SS
    AAS --> AC
    SS --> SC
    QueryUtils --> SW
    QueryUtils --> MP
```

Sources: [libs/checkpoint-sqlite/langgraph/checkpoint/sqlite/__init__.py:49-50](), [libs/checkpoint-sqlite/langgraph/checkpoint/sqlite/aio.py:42-43](), [libs/checkpoint-sqlite/langgraph/checkpoint/sqlite/utils.py:32-117]()

### Schema and Query Utilities

`SqliteSaver` and `AsyncSqliteSaver` manage two tables (`checkpoints` and `writes`) under `WAL` journal mode [libs/checkpoint-sqlite/langgraph/checkpoint/sqlite/__init__.py:144-170](). 

- **`search_where`**: Constructs parameterized WHERE clauses combining thread IDs, namespaces, checkpoint IDs, and metadata filters [libs/checkpoint-sqlite/langgraph/checkpoint/sqlite/utils.py:77-117]().
- **`_metadata_predicate`**: Translates metadata filter dictionaries into `json_extract()` SQL expressions securely to prevent SQL injection [libs/checkpoint-sqlite/langgraph/checkpoint/sqlite/utils.py:32-74]().

Sources: [libs/checkpoint-sqlite/langgraph/checkpoint/sqlite/__init__.py:144-170](), [libs/checkpoint-sqlite/langgraph/checkpoint/sqlite/utils.py:32-117]()

---

## In-Memory Implementation

### InMemorySaver

`InMemorySaver` maintains thread state, blobs, and writes in process-local dictionaries (`storage`, `writes`, `blobs`). It provides native asynchronous checkpointer methods without external database dependencies, making it suitable for unit tests and local graph debugging.

Sources: [libs/checkpoint/langgraph/checkpoint/memory/__init__.py:33-35]()

---

## Shallow Savers and Deprecations

### ShallowPostgresSaver

`ShallowPostgresSaver` and `AsyncShallowPostgresSaver` retain only the single most recent checkpoint per thread and namespace [libs/checkpoint-postgres/langgraph/checkpoint/postgres/shallow.py:169-175]().

> [!WARNING]
> These classes are deprecated as of version 2.0.20 and will be removed in version 3.0.0. Users should use `PostgresSaver` with graph invocation durability settings (`durability='exit'`) instead [libs/checkpoint-postgres/langgraph/checkpoint/postgres/shallow.py:192-197]().

Sources: [libs/checkpoint-postgres/langgraph/checkpoint/postgres/shallow.py:169-197]()

---

# Page: Store System

# Store System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [libs/checkpoint-postgres/langgraph/store/postgres/aio.py](libs/checkpoint-postgres/langgraph/store/postgres/aio.py)
- [libs/checkpoint-postgres/langgraph/store/postgres/base.py](libs/checkpoint-postgres/langgraph/store/postgres/base.py)
- [libs/checkpoint-postgres/tests/conftest.py](libs/checkpoint-postgres/tests/conftest.py)
- [libs/checkpoint-postgres/tests/test_async_store.py](libs/checkpoint-postgres/tests/test_async_store.py)
- [libs/checkpoint-postgres/tests/test_store.py](libs/checkpoint-postgres/tests/test_store.py)
- [libs/checkpoint-sqlite/langgraph/store/sqlite/__init__.py](libs/checkpoint-sqlite/langgraph/store/sqlite/__init__.py)
- [libs/checkpoint-sqlite/langgraph/store/sqlite/aio.py](libs/checkpoint-sqlite/langgraph/store/sqlite/aio.py)
- [libs/checkpoint-sqlite/langgraph/store/sqlite/base.py](libs/checkpoint-sqlite/langgraph/store/sqlite/base.py)
- [libs/checkpoint-sqlite/tests/test_async_store.py](libs/checkpoint-sqlite/tests/test_async_store.py)
- [libs/checkpoint-sqlite/tests/test_store.py](libs/checkpoint-sqlite/tests/test_store.py)
- [libs/checkpoint-sqlite/tests/test_ttl.py](libs/checkpoint-sqlite/tests/test_ttl.py)
- [libs/checkpoint/langgraph/store/base/__init__.py](libs/checkpoint/langgraph/store/base/__init__.py)
- [libs/checkpoint/langgraph/store/base/batch.py](libs/checkpoint/langgraph/store/base/batch.py)
- [libs/checkpoint/langgraph/store/base/embed.py](libs/checkpoint/langgraph/store/base/embed.py)
- [libs/checkpoint/langgraph/store/memory/__init__.py](libs/checkpoint/langgraph/store/memory/__init__.py)
- [libs/checkpoint/tests/test_store.py](libs/checkpoint/tests/test_store.py)

</details>



## Purpose and Scope

The Store System provides persistent key-value storage with hierarchical namespaces for LangGraph applications. It enables long-term memory that persists across threads and conversations, supporting structured filters, optional vector search via `pgvector` or `sqlite-vec`, and TTL (time-to-live) expiration.

**Scope**: This page covers the `BaseStore` interface, batch operations, item data models, hierarchical namespaces, embedding configurations, TTL handling, and concrete implementations (`InMemoryStore`, `PostgresStore`, `AsyncPostgresStore`, `SqliteStore`, `AsyncSqliteStore`). For graph state persistence, see [Checkpointing Architecture](4.1). For serialization details, see [Serialization](4.4).

---

## Core Architecture

The Store System relies on an abstract base interface (`BaseStore`) implemented across memory and database backends, supporting synchronous and asynchronous execution.

### Store System Code Entity Mapping

```mermaid
graph TB
    subgraph "Natural Language Space"
        StoreInterface["Store Interface"]
        MemoryBackend["In-Memory Store"]
        PostgresBackend["PostgreSQL Store"]
        SqliteBackend["SQLite Store"]
        AsyncBatch["Async Batching"]
    end

    subgraph "Code Entity Space"
        BaseStore["BaseStore<br/>libs/checkpoint/langgraph/store/base/__init__.py"]
        InMemoryStore["InMemoryStore<br/>libs/checkpoint/langgraph/store/memory/__init__.py"]
        PostgresStore["PostgresStore & BasePostgresStore<br/>libs/checkpoint-postgres/langgraph/store/postgres/base.py"]
        AsyncPostgresStore["AsyncPostgresStore<br/>libs/checkpoint-postgres/langgraph/store/postgres/aio.py"]
        SqliteStore["SqliteStore & BaseSqliteStore<br/>libs/checkpoint-sqlite/langgraph/store/sqlite/base.py"]
        AsyncSqliteStore["AsyncSqliteStore<br/>libs/checkpoint-sqlite/langgraph/store/sqlite/aio.py"]
        AsyncBatchedBaseStore["AsyncBatchedBaseStore<br/>libs/checkpoint/langgraph/store/base/batch.py"]
    end

    StoreInterface --> BaseStore
    MemoryBackend --> InMemoryStore
    PostgresBackend --> PostgresStore
    PostgresBackend --> AsyncPostgresStore
    SqliteBackend --> SqliteStore
    SqliteBackend --> AsyncSqliteStore
    AsyncBatch --> AsyncBatchedBaseStore
```

Sources: [libs/checkpoint/langgraph/store/base/__init__.py](), [libs/checkpoint/langgraph/store/memory/__init__.py](), [libs/checkpoint-postgres/langgraph/store/postgres/base.py](), [libs/checkpoint-postgres/langgraph/store/postgres/aio.py](), [libs/checkpoint-sqlite/langgraph/store/sqlite/base.py](), [libs/checkpoint-sqlite/langgraph/store/sqlite/aio.py](), [libs/checkpoint/langgraph/store/base/batch.py]()

---

## Base Store Interface and Operations

### BaseStore Class

The `BaseStore` abstract base class defines methods for interacting with long-term memory:

| Method | Description | Returns |
|--------|-------------|---------|
| `batch(ops)` | Synchronous batch operation execution | `list[Result]` |
| `abatch(ops)` | Asynchronous batch operation execution | `list[Result]` |
| `get(namespace, key)` | Retrieve a single stored item | `Item \| None` |
| `put(namespace, key, value)` | Create or update a stored item | `None` |
| `search(namespace_prefix, ...)` | Query items by prefix, filters, or text/vector search | `list[SearchItem]` |
| `delete(namespace, key)` | Delete a stored item | `None` |
| `list_namespaces(...)` | List hierarchical namespaces matching prefix/suffix conditions | `list[tuple[str, ...]]` |

Sources: [libs/checkpoint/langgraph/store/base/__init__.py]()

### Item and SearchItem Data Models

Stored data is represented via `Item` and extended by `SearchItem` (which includes vector/similarity scores):

```mermaid
classDiagram
    class Item {
        +tuple[str, ...] namespace
        +str key
        +dict[str, Any] value
        +datetime created_at
        +datetime updated_at
        +dict() dict
    }
    
    class SearchItem {
        +float | None score
    }
    
    SearchItem --|> Item
```

Sources: [libs/checkpoint/langgraph/store/base/__init__.py:51-155]()

### Operation Types

Batch execution maps over a collection of operations (`Op`), defined as `NamedTuple` types:

```mermaid
graph LR
    Op["Op (Union)"]
    GetOp["GetOp<br/>namespace, key, refresh_ttl"]
    PutOp["PutOp<br/>namespace, key, value, index, ttl"]
    SearchOp["SearchOp<br/>namespace_prefix, filter, limit, offset, query, refresh_ttl"]
    ListNamespacesOp["ListNamespacesOp<br/>match_conditions, max_depth, limit, offset"]

    Op --> GetOp
    Op --> PutOp
    Op --> SearchOp
    Op --> ListNamespacesOp
```

Sources: [libs/checkpoint/langgraph/store/base/__init__.py:157-429]()

---

## Hierarchical Namespaces

Namespaces organize data hierarchically using tuples of strings, comparable to directory paths (e.g., `("users", "123", "preferences")`).

- Namespaces cannot be empty `()` [libs/checkpoint/langgraph/store/base/batch.py:141]().
- Individual path elements are checked for invalid formats or prohibited separator usage across backends [libs/checkpoint-postgres/langgraph/store/postgres/base.py:7](), [libs/checkpoint-sqlite/langgraph/store/sqlite/base.py:162-170]().

Sources: [libs/checkpoint/langgraph/store/base/__init__.py:57-59](), [libs/checkpoint/langgraph/store/base/batch.py:141]()

---

## Vector Search & Embeddings

Semantic search is supported by configuring an embedding function and dimension size.

```mermaid
graph TB
    subgraph "Index Configuration"
        IndexConfig["IndexConfig<br/>dims, embed, fields"]
        PostgresIndexConfig["PostgresIndexConfig<br/>ann_index_config (HNSW/IVFFlat), vector_type"]
        SqliteIndexConfig["SqliteIndexConfig<br/>sqlite-vec backing, cosine distance"]
    end

    IndexConfig --> PostgresIndexConfig
    IndexConfig --> SqliteIndexConfig
```

Sources: [libs/checkpoint/langgraph/store/base/__init__.py:570-698](), [libs/checkpoint-postgres/langgraph/store/postgres/base.py:177-212](), [libs/checkpoint-sqlite/langgraph/store/sqlite/base.py:90-95]()

---

## TTL Support

Time-to-live (TTL) configurations automate expiration and sweeping of stale items.

- `default_ttl`: Default expiration time in minutes.
- `refresh_on_read`: Whether reading/getting an item refreshes its TTL.
- `sweep_interval_minutes`: Frequency of background TTL sweeping.

Sources: [libs/checkpoint/langgraph/store/base/__init__.py:545-568]()

---

## Store Implementations

### InMemoryStore
Keeps items and vector indexes entirely in memory using standard Python dictionaries (`_data` and `_vectors`). Data does not persist across process restarts.

Sources: [libs/checkpoint/langgraph/store/memory/__init__.py:136-190]()

### PostgresStore & AsyncPostgresStore
Backs persistent storage with PostgreSQL, leveraging `psycopg` (sync) or `AsyncConnectionPool` / `AsyncPipeline` (async) alongside `pgvector` for ANN search.

Sources: [libs/checkpoint-postgres/langgraph/store/postgres/base.py:64-146](), [libs/checkpoint-postgres/langgraph/store/postgres/aio.py:42-161]()

### SqliteStore & AsyncSqliteStore
Backs persistent storage with SQLite (`sqlite3` or `aiosqlite`) using `sqlite-vec` for cosine similarity vector search.

Sources: [libs/checkpoint-sqlite/langgraph/store/sqlite/base.py:43-87](), [libs/checkpoint-sqlite/langgraph/store/sqlite/aio.py:41-122]()

---

## Batching and Async Processing

`AsyncBatchedBaseStore` coordinates asynchronous batching via an internal `asyncio.Queue` and background task runner (`_run`).

```mermaid
sequenceDiagram
    participant App as "Application Code"
    participant Store as "AsyncBatchedBaseStore"
    participant Queue as "asyncio.Queue"
    participant Task as "_run (Background Task)"
    participant DB as "Storage Backend"

    App->>Store: aget(ns, key)
    Store->>Queue: put_nowait(Future, GetOp)
    Task->>Queue: get_batch()
    Task->>DB: abatch([Ops...])
    DB-->>Task: [Results...]
    Task-->>App: resolve(Future)
```

Sources: [libs/checkpoint/langgraph/store/base/batch.py:59-103]()

---

## Database Schemas

### PostgreSQL Schema
- `store`: Main table storing `prefix`, `key`, `value` (JSONB), `created_at`, `updated_at`, `expires_at`, and `ttl_minutes` [libs/checkpoint-postgres/langgraph/store/postgres/base.py:64-90]().
- `store_vectors`: Table for storing `embedding` tensors linked via foreign key with CASCADE deletion [libs/checkpoint-postgres/langgraph/store/postgres/base.py:106-115]().

### SQLite Schema
- `store`: Table storing `prefix`, `key`, `value` (text), timestamps, and TTL columns [libs/checkpoint-sqlite/langgraph/store/sqlite/base.py:43-73]().
- `store_vectors`: Table storing vector blobs via `sqlite-vec` [libs/checkpoint-sqlite/langgraph/store/sqlite/base.py:76-88]().

Sources: [libs/checkpoint-postgres/langgraph/store/postgres/base.py:64-146](), [libs/checkpoint-sqlite/langgraph/store/sqlite/base.py:43-88]()

---

# Page: Serialization

# Serialization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [libs/checkpoint/langgraph/checkpoint/serde/base.py](libs/checkpoint/langgraph/checkpoint/serde/base.py)
- [libs/checkpoint/langgraph/checkpoint/serde/encrypted.py](libs/checkpoint/langgraph/checkpoint/serde/encrypted.py)
- [libs/checkpoint/langgraph/checkpoint/serde/jsonplus.py](libs/checkpoint/langgraph/checkpoint/serde/jsonplus.py)
- [libs/checkpoint/langgraph/checkpoint/serde/types.py](libs/checkpoint/langgraph/checkpoint/serde/types.py)
- [libs/checkpoint/tests/test_jsonplus.py](libs/checkpoint/tests/test_jsonplus.py)

</details>



This wiki page documents the serialization layer used by checkpointers and stores to encode and/or decode Python objects to and from bytes. The primary implementation is `JsonPlusSerializer`, which lives in `libs/checkpoint/langgraph/checkpoint/serde/`. This layer is internal to the persistence subsystem — for how checkpointers use it during the execution loop, see [libs/checkpoint/langgraph/checkpoint/base.py:1-100]() (and [4.1 Checkpointing Architecture]()). For how stores persist items, see [4.3 Store System]().

---

## Overview

Checkpointers must serialize arbitrary Python objects (graph state, channel values, metadata) to bytes for storage in SQLite, Postgres, or other backends. The serialization layer provides:

- A **protocol interface** (`SerializerProtocol`) that any serializer must implement [libs/checkpoint/langgraph/checkpoint/serde/base.py:15-27]().
- A **default implementation** (`JsonPlusSerializer`) backed by `ormsgpack` with a rich set of natively supported types and extension hooks [libs/checkpoint/langgraph/checkpoint/serde/jsonplus.py:104-148]().
- A **pickle fallback** for types not handled natively, disabled by default for security [libs/checkpoint/langgraph/checkpoint/serde/jsonplus.py:119-137]().
- A **security allowlist mechanism** (`allowed_msgpack_modules`) to restrict deserialization to known-safe types [libs/checkpoint/langgraph/checkpoint/serde/jsonplus.py:124-126]().
- An **encryption wrapper** (`EncryptedSerializer`) that transparently encrypts serialized bytes [libs/checkpoint/langgraph/checkpoint/serde/encrypted.py:8-15]().

Sources: [libs/checkpoint/langgraph/checkpoint/serde/base.py:15-27](), [libs/checkpoint/langgraph/checkpoint/serde/jsonplus.py:104-148](), [libs/checkpoint/langgraph/checkpoint/serde/encrypted.py:8-15]()

---

## Serializer Interfaces

**Module:** `libs/checkpoint/langgraph/checkpoint/serde/base.py`

### `SerializerProtocol`

The central protocol that all serializers must satisfy. It uses typed pairs `(type_tag: str, payload: bytes)` rather than raw bytes so that the deserializer can dispatch on format [libs/checkpoint/langgraph/checkpoint/serde/base.py:15-27]().

| Method | Signature | Description |
|---|---|---|
| `dumps_typed` | `(obj: Any) → tuple[str, bytes]` | Serialize an object; returns `(type_tag, bytes)` |
| `loads_typed` | `(data: tuple[str, bytes]) → Any` | Deserialize from `(type_tag, bytes)` |

### `UntypedSerializerProtocol`

A simpler protocol for legacy serializers with only `dumps(obj) → bytes` / `loads(data) → Any` [libs/checkpoint/langgraph/checkpoint/serde/base.py:6-12](). The adapter `SerializerCompat` wraps these to satisfy `SerializerProtocol` via `maybe_add_typed_methods()` [libs/checkpoint/langgraph/checkpoint/serde/base.py:29-48]().

### `CipherProtocol`

Protocol for encryption backends used by `EncryptedSerializer` [libs/checkpoint/langgraph/checkpoint/serde/base.py:51-64]().

| Method | Signature | Description |
|---|---|---|
| `encrypt` | `(plaintext: bytes) → tuple[str, bytes]` | Returns `(cipher_name, ciphertext)` |
| `decrypt` | `(ciphername: str, ciphertext: bytes) → bytes` | Returns decrypted plaintext |

---

**Protocol hierarchy diagram:**

```mermaid
classDiagram
    class SerializerProtocol {
        <<Protocol>>
        +dumps_typed(obj) tuple~str, bytes~
        +loads_typed(data) Any
    }
    class UntypedSerializerProtocol {
        <<Protocol>>
        +dumps(obj) bytes
        +loads(data) Any
    }
    class SerializerCompat {
        +serde: UntypedSerializerProtocol
        +dumps_typed(obj) tuple~str, bytes~
        +loads_typed(data) Any
    }
    class JsonPlusSerializer {
        +pickle_fallback: bool
        +_allowed_json_modules
        +_allowed_msgpack_modules
        +dumps_typed(obj) tuple~str, bytes~
        +loads_typed(data) Any
    }
    class EncryptedSerializer {
        +cipher: CipherProtocol
        +serde: SerializerProtocol
        +dumps_typed(obj) tuple~str, bytes~
        +loads_typed(data) Any
    }
    class CipherProtocol {
        <<Protocol>>
        +encrypt(plaintext) tuple~str, bytes~
        +decrypt(ciphername, ciphertext) bytes
    }

    SerializerCompat ..|> SerializerProtocol
    JsonPlusSerializer ..|> SerializerProtocol
    EncryptedSerializer ..|> SerializerProtocol
    SerializerCompat --> UntypedSerializerProtocol
    EncryptedSerializer --> CipherProtocol
    EncryptedSerializer --> SerializerProtocol
```
Sources: [libs/checkpoint/langgraph/checkpoint/serde/base.py:6-64](), [libs/checkpoint/langgraph/checkpoint/serde/jsonplus.py:104](), [libs/checkpoint/langgraph/checkpoint/serde/encrypted.py:8-36]()

---

## `JsonPlusSerializer`

**File:** `libs/checkpoint/langgraph/checkpoint/serde/jsonplus.py`

`JsonPlusSerializer` is the default serializer [libs/checkpoint/langgraph/checkpoint/serde/jsonplus.py:104](). It uses `ormsgpack` for performance and supports a wide variety of Python types via custom extension hooks and fallback mechanisms.

| Parameter | Type | Default | Description |
|---|---|---|---|
| `pickle_fallback` | `bool` | `False` | Enable `pickle` for types not otherwise supported |
| `allowed_json_modules` | `Iterable[tuple[str,...]] \| True \| None` | `None` | Allowlist for legacy JSON constructor deserialization |
| `allowed_msgpack_modules` | `AllowedMsgpackModules \| True \| None` | `_SENTINEL` | Allowlist for msgpack extension deserialization [libs/checkpoint/langgraph/checkpoint/serde/jsonplus.py:124-126]() |
| `__unpack_ext_hook__` | `Callable[[int, bytes], Any] \| None` | `None` | Custom unpack extension hook for msgpack |

It also provides the `with_msgpack_allowlist` method to extend the allowed msgpack modules at runtime [libs/checkpoint/langgraph/checkpoint/serde/jsonplus.py:150-180]().

Sources: [libs/checkpoint/langgraph/checkpoint/serde/jsonplus.py:119-180]()

---

## msgpack Extension Type System

`JsonPlusSerializer` uses `ormsgpack` extension codes (`_lg_msgpack`) to handle complex Python objects that msgpack does not support natively, such as Pydantic models (`BaseModel`), dataclasses, enums, UUIDs, datetimes, decimals, pathlib Paths, and `_DeltaSnapshot` [libs/checkpoint/langgraph/checkpoint/serde/types.py:19-33]().

Sources: [libs/checkpoint/langgraph/checkpoint/serde/jsonplus.py:30-47](), [libs/checkpoint/langgraph/checkpoint/serde/types.py:19-33]()

---

## Encoding / Decoding Flow

**Diagram: Data flow from Python Space to Serialized Space**

```mermaid
flowchart TD
    subgraph "NaturalLanguageSpace"
        obj["PythonObject MyPydanticUUID"]
    end

    subgraph "CodeEntitySpaceJsonPlusSerializer"
        dumps["JsonPlusSerializer.dumps_typed(obj)"]
        packb["ormsgpack.packb"]
        def_hook["_msgpack_default(obj)"]
        enc_func["_msgpack_enc(obj)"]
    end

    subgraph "StorageSpace"
        tagged["type_tag bytes_payload"]
    end

    obj --> dumps
    dumps --> packb
    packb -- "CustomTypeEncountered" --> def_hook
    def_hook -- "Calls" --> enc_func
    enc_func -- "ReturnsExtCodeData" --> packb
    packb --> tagged
```
Sources: [libs/checkpoint/langgraph/checkpoint/serde/jsonplus.py:104-195]()

---

## Security and Allowlists

Security is managed via strict checks and explicit allowlists [libs/checkpoint/langgraph/checkpoint/serde/jsonplus.py:119-148]().

### Deserialization Enforcement

During msgpack deserialization, the unpacking hook validates incoming extension data against safety rules. If strict mode is enabled via environment variables (`LANGGRAPH_STRICT_MSGPACK=true`) or explicit parameters, only safe types or those in `allowed_msgpack_modules` are permitted [libs/checkpoint/langgraph/checkpoint/serde/jsonplus.py:119-148](). If an unregistered or blocked type is encountered, a warning is emitted via `_warn_once` to prevent arbitrary code execution [libs/checkpoint/langgraph/checkpoint/serde/jsonplus.py:74-81](). The `_reconstruction_fallback` function handles objects that cannot be rebuilt by returning their serialized payload rather than failing silently [libs/checkpoint/langgraph/checkpoint/serde/jsonplus.py:83-101]().

Sources: [libs/checkpoint/langgraph/checkpoint/serde/jsonplus.py:74-148]()

---

## `EncryptedSerializer`

**File:** `libs/checkpoint/langgraph/checkpoint/serde/encrypted.py`

`EncryptedSerializer` wraps another serializer (typically `JsonPlusSerializer`) and a cipher to provide transparent at-rest encryption [libs/checkpoint/langgraph/checkpoint/serde/encrypted.py:8-15]().

**Diagram: Encrypted Data Flow**

```mermaid
flowchart LR
    subgraph "PythonSpace"
        obj["PythonObject"]
    end

    subgraph "CodeEntitySpaceEncryptedSerializer"
        ES_dump["EncryptedSerializer.dumps_typed"]
        inner_serde["JsonPlusSerializer.dumps_typed"]
        cipher["CipherProtocol.encrypt"]
    end

    subgraph "DatabaseSpace"
        db["typ+ciphername ciphertext"]
    end

    obj --> ES_dump
    ES_dump --> inner_serde
    inner_serde -- "typ data" --> cipher
    cipher -- "ciphername encrypted_data" --> ES_dump
    ES_dump --> db
```
Sources: [libs/checkpoint/langgraph/checkpoint/serde/encrypted.py:17-36](), [libs/checkpoint/langgraph/checkpoint/serde/base.py:51-64]()

### AES Implementation

The factory method `from_pycryptodome_aes` configures an AES cipher using the `pycryptodome` library [libs/checkpoint/langgraph/checkpoint/serde/encrypted.py:39-44](). 

- **Key Management:** Reads from `LANGGRAPH_AES_KEY` environment variable if not provided in kwargs [libs/checkpoint/langgraph/checkpoint/serde/encrypted.py:51-57](). The key length must be 16, 24, or 32 bytes [libs/checkpoint/langgraph/checkpoint/serde/encrypted.py:58-59]().
- **Format:** Uses `AES.MODE_EAX` by default [libs/checkpoint/langgraph/checkpoint/serde/encrypted.py:61-63](). The stored ciphertext format is `nonce + tag + actual_ciphertext` [libs/checkpoint/langgraph/checkpoint/serde/encrypted.py:66-69]().

Sources: [libs/checkpoint/langgraph/checkpoint/serde/encrypted.py:39-80]()

---

# Page: Time Travel and State Forking

# Time Travel and State Forking

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [libs/langgraph/langgraph/_internal/_replay.py](libs/langgraph/langgraph/_internal/_replay.py)
- [libs/langgraph/langgraph/pregel/_draw.py](libs/langgraph/langgraph/pregel/_draw.py)
- [libs/langgraph/tests/__snapshots__/test_large_cases.ambr](libs/langgraph/tests/__snapshots__/test_large_cases.ambr)
- [libs/langgraph/tests/test_checkpoint_migration.py](libs/langgraph/tests/test_checkpoint_migration.py)
- [libs/langgraph/tests/test_large_cases.py](libs/langgraph/tests/test_large_cases.py)
- [libs/langgraph/tests/test_large_cases_async.py](libs/langgraph/tests/test_large_cases_async.py)
- [libs/langgraph/tests/test_time_travel.py](libs/langgraph/tests/test_time_travel.py)
- [libs/langgraph/tests/test_time_travel_async.py](libs/langgraph/tests/test_time_travel_async.py)

</details>



This document details LangGraph's time travel and state forking capabilities, which enable replaying graph execution from historical checkpoints, creating alternate execution branches, and migrating checkpoints across schema versions.

**Scope**: This page covers the mechanics of replaying from checkpoints, forking execution state, using `ReplayState`, and handling checkpoint schema migrations. For information about checkpoint data structures and persistence, see [Checkpointing Architecture](4.1). For interrupt handling during execution, see [Human-in-the-Loop and Interrupts](3.7).

## Core Concepts

### Checkpoints and State History

Every step in a LangGraph execution creates a `Checkpoint` object capturing `channel_values` (state), `channel_versions`, `versions_seen`, and metadata. Checkpoints form a linked list through parent references (`parent_config`), creating an execution history. The `get_state_history` method (and its async counterpart `aget_state_history`) traverses this chain in reverse chronological order to yield `StateSnapshot` instances [libs/langgraph/tests/test_large_cases.py:130-150]().

Sources: [libs/langgraph/tests/test_large_cases.py:130-150]()

### Replay vs Fork

LangGraph supports two distinct time-travel operations defined by how they interact with the checkpointer:

| Operation | Mechanism | Checkpoint Lineage | Use Case |
|-----------|-----------|-------------------|----------|
| **Replay** | Invoke with `checkpoint_id` in `RunnableConfig` | Continues same lineage | Re-execute from a point; interrupts re-fire [libs/langgraph/tests/test_large_cases.py:91-111]() |
| **Fork** | `update_state()` or `aupdate_state()` then invoke | Creates a new branch | Explore alternative execution paths [libs/langgraph/tests/test_large_cases.py:175-180]() |

**Replay**: Re-executes nodes that come after the specified checkpoint. Nodes before the checkpoint are not re-run. Interrupts encountered during the original execution re-fire because pending tasks are recreated [libs/langgraph/tests/test_large_cases.py:91-111]().

**Fork**: Creates a new checkpoint via `update_state()` or `aupdate_state()` [libs/langgraph/tests/test_large_cases.py:175-180](). This new checkpoint has a `parent_config` pointing to the historical checkpoint, allowing a fresh execution branch to proceed without modifying the original path [libs/langgraph/tests/test_time_travel.py:143-181]().

Sources: [libs/langgraph/tests/test_large_cases.py:91-180](), [libs/langgraph/tests/test_time_travel.py:143-181]()

## Replay Mechanism and PregelLoop

### Basic Replay Flow

When executing an invocation with a specific `checkpoint_id` in the configuration, the underlying execution engine reads the designated checkpoint via the `BaseCheckpointSaver` rather than loading the latest graph head.

**Code Entity Space: Replay Data Flow**
```mermaid
graph TD
    A["Pregel.get_state_history()"] --> B["SelectStateSnapshot"]
    B --> C["ExtractConfigWithCheckpointID"]
    C --> D["Pregel.invoke(None, config)"]
    D --> E["PregelLoop._load_checkpoint()"]
    E --> F["BaseCheckpointSaver.get_tuple(config)"]
    F --> G["prepare_next_tasks()"]
    G --> H["Nodes after Checkpoint Re-execute"]
```
Sources: [libs/langgraph/tests/test_large_cases.py:91-111](), [libs/langgraph/tests/test_time_travel.py:69-110]()

### ReplayState for Subgraphs

When replaying a parent graph containing nested subgraphs, the `ReplayState` class (`langgraph._internal._replay`) ensures subgraphs load the correct checkpoints relative to the parent's replay point [libs/langgraph/langgraph/_internal/_replay.py:14-51]().

**Code Entity Space: Subgraph Checkpoint Resolution via ReplayState**
```mermaid
graph TD
    A["PregelLoop"] --> B["ReplayState.__init__(checkpoint_id)"]
    B --> C["SubgraphEntryPoint"]
    C --> D{"ReplayState._is_first_visit(checkpoint_ns)"}
    D -- "Yes" --> E["BaseCheckpointSaver.list(before=checkpoint_id, limit=1)"]
    D -- "No" --> F["BaseCheckpointSaver.get_tuple()"]
    E --> G["SubgraphExecutionEngine"]
    F --> G
```

The `ReplayState` class tracks visited namespaces using `_visited_ns` [libs/langgraph/langgraph/_internal/_replay.py:26-32](). On the first visit to a subgraph namespace during a replay, it uses `get_checkpoint()` to find the checkpoint immediately preceding the parent's replay point [libs/langgraph/langgraph/_internal/_replay.py:52-73](). Subsequent visits within the same replay fall back to normal latest-checkpoint loading via `checkpointer.get_tuple()` [libs/langgraph/langgraph/_internal/_replay.py:73-73]().

Sources: [libs/langgraph/langgraph/_internal/_replay.py:14-90]()

## State Forking

### Fork Creation with update_state

Forking creates a new checkpoint branch off any historical state. Calling `update_state()` or `aupdate_state()` records a new checkpoint whose `parent_config` points to the target historical checkpoint [libs/langgraph/tests/test_large_cases.py:121-124]().

```python
# Fork by updating state at a specific historical checkpoint
fork_config = graph.update_state(historical_config, {"value": ["x"]}, as_node="node_a")

# Then invoke - creates a new branch starting from the modified state
graph.invoke(None, fork_config)
```

Independent forks from the same historical checkpoint generate distinct branches that do not interfere with each other [libs/langgraph/tests/test_time_travel.py:182-212]().

Sources: [libs/langgraph/tests/test_large_cases.py:121-124](), [libs/langgraph/tests/test_time_travel.py:182-212]()

## Checkpoint Migration Across Schema Versions

### Schema Versions and Migration Architecture

LangGraph checkpoints evolve across schema versions. When loading checkpoints from older schema versions, migration utilities transform checkpoint payloads in memory before execution or state inspection.

Migration tests verify that historical state structures (such as older task result layouts or pending send registrations) correctly deserialize and adapt to current schema expectations without breaking time travel or history retrieval [libs/langgraph/tests/test_checkpoint_migration.py:26-112]().

Sources: [libs/langgraph/tests/test_checkpoint_migration.py:26-112]()

---

# Page: Checkpointer Conformance Test Suite

# Checkponer Conformance Test Suite

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/dependabot.yml](.github/dependabot.yml)
- [libs/checkpoint-conformance/Makefile](libs/checkpoint-conformance/Makefile)
- [libs/checkpoint-conformance/README.md](libs/checkpoint-conformance/README.md)
- [libs/checkpoint-conformance/langgraph/checkpoint/conformance/__init__.py](libs/checkpoint-conformance/langgraph/checkpoint/conformance/__init__.py)
- [libs/checkpoint-conformance/langgraph/checkpoint/conformance/capabilities.py](libs/checkpoint-conformance/langgraph/checkpoint/conformance/capabilities.py)
- [libs/checkpoint-conformance/langgraph/checkpoint/conformance/initializer.py](libs/checkpoint-conformance/langgraph/checkpoint/conformance/initializer.py)
- [libs/checkpoint-conformance/langgraph/checkpoint/conformance/report.py](libs/checkpoint-conformance/langgraph/checkpoint/conformance/report.py)
- [libs/checkpoint-conformance/langgraph/checkpoint/conformance/spec/__init__.py](libs/checkpoint-conformance/langgraph/checkpoint/conformance/spec/__init__.py)
- [libs/checkpoint-conformance/langgraph/checkpoint/conformance/spec/test_copy_thread.py](libs/checkpoint-conformance/langgraph/checkpoint/conformance/spec/test_copy_thread.py)
- [libs/checkpoint-conformance/langgraph/checkpoint/conformance/spec/test_delete_for_runs.py](libs/checkpoint-conformance/langgraph/checkpoint/conformance/spec/test_delete_for_runs.py)
- [libs/checkpoint-conformance/langgraph/checkpoint/conformance/spec/test_list.py](libs/checkpoint-conformance/langgraph/checkpoint/conformance/spec/test_list.py)
- [libs/checkpoint-conformance/langgraph/checkpoint/conformance/validate.py](libs/checkpoint-conformance/langgraph/checkpoint/conformance/validate.py)
- [libs/checkpoint-conformance/pyproject.toml](libs/checkpoint-conformance/pyproject.toml)
- [libs/checkpoint-sqlite/tests/test_conformance_delta.py](libs/checkpoint-sqlite/tests/test_conformance_delta.py)

</details>



The `langgraph-checkpoint-conformance` package provides a standardized test suite designed to validate that any `BaseCheckpointSaver` implementation correctly adheres to the LangGraph checkpointing contract [libs/checkpoint-conformance/pyproject.toml:6-8, libs/checkpoint-conformance/README.md:17-20]. This package ensures consistent behavior across built-in savers (such as `InMemorySaver`) and third-party relational or distributed backends (such as PostgreSQL, SQLite, or custom stores) regarding blob round-trips, metadata preservation, namespace isolation, pagination, and incremental channel updates.

---

## 1. Package Architecture and Conformance Scope

The conformance suite abstracts storage backend specifics by running a standardized suite of asynchronous tests against a yielded `BaseCheckpointSaver` instance [libs/checkpoint-conformance/README.md:33-38]. The package is organized around two primary classifications of features:

* **Base Capabilities**: Core methods that *every* checkpointer implementation must support (`put`, `put_writes`, `get_tuple`, `list`, `delete_thread`) [libs/checkpoint-conformance/README.md:68-74].
* **Extended Capabilities**: Optional advanced features (`delete_for_runs`, `copy_thread`, `prune`, `delta_channel_history`) that are automatically detected and tested only if implemented [libs/checkpoint-conformance/README.md:68-80].

```mermaid
graph TD
    subgraph "Natural Language Space: Conformance Suite"
        A["Checkpointer Implementation"] --> B["Capability Detection"]
        B --> C["Base Capabilities Suite"]
        B --> D["Extended Capabilities Suite"]
        C --> E["Report Generation"]
        D --> E
    end

    subgraph "Code Entity Space"
        F["BaseCheckpointSaver" / libs/checkpoint/langgraph/checkpoint/base/__init__.py] --> G["DetectedCapabilities.from_instance" / libs/checkpoint-conformance/langgraph/checkpoint/conformance/capabilities.py:67-87]
        G --> H["_CAPABILITY_METHOD_MAP" / libs/checkpoint-conformance/langgraph/checkpoint/conformance/capabilities.py:53-63]
        H --> I["spec/* (test_list.py, test_delta_channel_history.py)"]
        I --> J["validate() / report.py"]
    end

    A -.-> F
    B -.-> G
    C -.-> I
    E -.-> J
```
Sources: [libs/checkpoint-conformance/README.md:17-80](), [libs/checkpoint-conformance/langgraph/checkpoint/conformance/capabilities.py:53-87](), [libs/checkpoint/langgraph/checkpoint/base/__init__.py:1-40]()

---

## 2. Capability Detection and Method Mapping

To support optional features without forcing third-party checkpointers to implement stub methods, `langgraph-checkpoint-conformance` performs dynamic inspection via `DetectedCapabilities.from_instance` [libs/checkpoint-conformance/langgraph/checkpoint/conformance/capabilities.py:67-87].

### Capability Definitions

The `Capability` enum lists all recognized operations and maps them to their underlying asynchronous methods on `BaseCheckpointSaver` through `_CAPABILITY_METHOD_MAP` [libs/checkpoint-conformance/langgraph/checkpoint/conformance/capabilities.py:15-63]:

| Capability Name | Enum Member | Async Method | Required? |
| :--- | :--- | :--- | :--- |
| `put` | `Capability.PUT` | `aput` | Yes |
| `put_writes` | `Capability.PUT_WRITES` | `aput_writes` | Yes |
| `get_tuple` | `Capability.GET_TUPLE` | `aget_tuple` | Yes |
| `list` | `Capability.LIST` | `alist` | Yes |
| `delete_thread` | `Capability.DELETE_THREAD` | `adelete_thread` | Yes |
| `delete_for_runs` | `Capability.DELETE_FOR_RUNS` | `adelete_for_runs` | No |
| `copy_thread` | `Capability.COPY_THREAD` | `acopy_thread` | No |
| `prune` | `Capability.PRUNE` | `aprune` | No |
| `delta_channel_history` | `Capability.DELTA_CHANNEL_HISTORY` | `aget_delta_channel_history` | No |

### Detection Mechanism

The detector inspects whether a method on the checkpointer instance's concrete class differs from the default implementation provided by `BaseCheckpointSaver` [libs/checkpoint-conformance/langgraph/checkpoint/conformance/capabilities.py:90-96]:

```python
def _is_overridden(inner_type: type, method: str) -> bool:
    base = getattr(BaseCheckpointSaver, method, None)
    impl = getattr(inner_type, method, None)
    if base is None or impl is None:
        return impl is not None
    return impl is not base
```
[libs/checkpoint-conformance/langgraph/checkpoint/conformance/capabilities.py:90-96]

Sources: [libs/checkpoint-conformance/langgraph/checkpoint/conformance/capabilities.py:15-96]()

---

## 3. Specification Test Suites

The conformance suite contains modular test specifications under `langgraph/checkpoint/conformance/spec/` [libs/checkpoint-conformance/langgraph/checkpoint/conformance/spec/__init__.py:1-32]. Each spec module targets a specific capability contract.

### List Capability (`test_list.py`)

The list conformance tests verify that `alist` correctly handles thread isolation, namespace filtering, descending chronological ordering (newest first), and pagination parameters (`before` cursor and `limit`) [libs/checkpoint-conformance/langgraph/checkpoint/conformance/spec/test_list.py:43-182]:

* `test_list_all`: Validates that omitting filters returns all checkpoints within a thread [libs/checkpoint-conformance/langgraph/checkpoint/conformance/spec/test_list.py:43-53].
* `test_list_ordering`: Ensures checkpoints are returned in descending `checkpoint_id` order [libs/checkpoint-conformance/langgraph/checkpoint/conformance/spec/test_list.py:97-108].
* `test_list_before`: Verifies pagination cursor mechanics (`before` parameter) [libs/checkpoint-conformance/langgraph/checkpoint/conformance/spec/test_list.py:145-166].

### Delta Channel History Capability (`test_delta_channel_history.py`)

For savers supporting incremental delta channels, `aget_delta_channel_history` tests verify that ancestor parent-chain walks correctly accumulate deltas and locate the nearest snapshot seed [libs/checkpoint-conformance/langgraph/checkpoint/conformance/spec/test_delta_channel_history.py:17-59]:

* `test_history_returns_writes_oldest_first`: Asserts that unapplied writes along the parent path are returned oldest-to-newest [libs/checkpoint-conformance/langgraph/checkpoint/conformance/spec/test_delta_channel_history.py:17-33].
* `test_history_seed_is_nearest_snapshot`: Verifies walk termination at the nearest ancestor containing a populated `channel_values` snapshot or migration seed [libs/checkpoint-conformance/langgraph/checkpoint/conformance/spec/test_delta_channel_history.py:35-59].

Sources: [libs/checkpoint-conformance/langgraph/checkpoint/conformance/spec/test_list.py:43-182](), [libs/checkpoint-conformance/langgraph/checkpoint/conformance/spec/test_delta_channel_history.py:17-59]()

---

## 4. Validation and Reporting Tooling

Third-party library maintainers and core developers invoke the test suite using the `validate()` runner and `@checkpointer_test` fixture decorator [libs/checkpoint-conformance/README.md:25-63].

```mermaid
graph TD
    subgraph "Validation Flow"
        A["@checkpointer_test AsyncGenerator" / libs/checkpoint-conformance/langgraph/checkpoint/conformance/initializer.py:59-100] --> B["validate() Entrypoint" / libs/checkpoint-conformance/langgraph/checkpoint/conformance/validate.py:45-128]
        B --> C["DetectedCapabilities.from_instance" / libs/checkpoint-conformance/langgraph/checkpoint/conformance/capabilities.py:74-87]
        C --> D["Filter Capabilities & Skip Rules" / libs/checkpoint-conformance/langgraph/checkpoint/conformance/validate.py:67-76]
        D --> E["Execute Spec Test Modules" / libs/checkpoint-conformance/langgraph/checkpoint/conformance/validate.py:104-107]
        E --> F["Aggregate Test Results" / libs/checkpoint-conformance/langgraph/checkpoint/conformance/validate.py:112-118]
        F --> G["CapabilityReport Output" / libs/checkpoint-conformance/langgraph/checkpoint/conformance/report.py:1-40]
    end
```
Sources: [libs/checkpoint-conformance/README.md:25-63](), [libs/checkpoint-conformance/langgraph/checkpoint/conformance/capabilities.py:67-87](), [libs/checkpoint-conformance/langgraph/checkpoint/conformance/initializer.py:59-100](), [libs/checkpoint-conformance/langgraph/checkpoint/conformance/validate.py:45-128]()

### Running Validation Programmatically

A checkpointer package can integrate conformance testing directly into its pytest suite or an execution script:

```python
import pytest
from langgraph.checkpoint.conformance import checkpointer_test, validate
from my_package import MyCheckporter

@checkpointer_test(name="MyCheckpointer")
async def my_checkpointer():
    async with MyCheckporter(...) as saver:
        yield saver

@pytest.mark.asyncio
async def test_conformance():
    report = await validate(my_checkpointer)
    report.print_report()
    assert report.passed_all_base()
```
[libs/checkpoint-conformance/README.md:50-62]

Sources: [libs/checkpoint-conformance/README.md:25-125]()

---

## 5. Built-in Compliance and Self-Tests

The LangGraph repository uses the conformance suite to continuously verify its own checkpointer implementations, such as `InMemorySaver` and `AsyncSqliteSaver` [libs/checkpoint-sqlite/tests/test_conformance_delta.py:12-29].

### Memory Saver Self-Test

The `InMemorySaver` is validated against the complete base and extended capability test suite to prevent regressions in in-memory state tracking.

### SQLite Delta-Channel Conformance

Specialized capabilities like `delta_channel_history` are explicitly requested and validated against relational savers like `AsyncSqliteSaver` [libs/checkpoint-sqlite/tests/test_conformance_delta.py:12-29]:

```python
@pytest.mark.asyncio
async def test_delta_channel_conformance():
    @checkpointer_test(name="AsyncSqliteSaver")
    async def sqlite_saver():
        async with AsyncSqliteSaver.from_conn_string(":memory:") as saver:
            yield saver

    report = await validate(
        sqlite_saver,
        capabilities={
            "delta_channel_history",
        },
    )
    for cap, result in report.results.items():
        if result.passed is False:
            details = "\n".join(result.failures or [])
            pytest.fail(f"Capability {cap} failed:\n{details}")
```
[libs/checkpoint-sqlite/tests/test_conformance_delta.py:12-29]

Sources: [libs/checkpoint-sqlite/tests/test_conformance_delta.py:12-28]()

---

# Page: Client SDKs and Remote Execution

# Client SDKs and Remote Execution

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [libs/sdk-py/langgraph_sdk/__init__.py](libs/sdk-py/langgraph_sdk/__init__.py)
- [libs/sdk-py/langgraph_sdk/auth/__init__.py](libs/sdk-py/langgraph_sdk/auth/__init__.py)
- [libs/sdk-py/langgraph_sdk/auth/exceptions.py](libs/sdk-py/langgraph_sdk/auth/exceptions.py)
- [libs/sdk-py/langgraph_sdk/auth/types.py](libs/sdk-py/langgraph_sdk/auth/types.py)
- [libs/sdk-py/langgraph_sdk/client.py](libs/sdk-py/langgraph_sdk/client.py)
- [libs/sdk-py/langgraph_sdk/schema.py](libs/sdk-py/langgraph_sdk/schema.py)
- [libs/sdk-py/pyproject.toml](libs/sdk-py/pyproject.toml)
- [libs/sdk-py/tests/test_auth.py](libs/sdk-py/tests/test_auth.py)

</details>



## Purpose and Scope

This page provides a high-level overview of the client SDKs and remote execution capabilities for interacting with deployed LangGraph applications. The SDK layer enables programmatic access to remote graph deployments from Python and JavaScript/TypeScript applications, handling resource lifecycle management, real-time streaming, authentication, and remote graph composition.

For deep technical details, refer to the following child pages:
- [Python SDK](#5.1) — Detailed documentation for `LangGraphClient`, `SyncLangGraphClient`, factory functions, and resource clients (`AssistantsClient`, `ThreadsClient`, `RunsClient`, `CronClient`, `StoreClient`).
- [JavaScript/TypeScript SDK and JS Examples](#5.2) — Reference for the JS/TS SDK and integration testing projects (`js-examples`, `js-monorepo-example`).
- [HTTP Client and Streaming](#5.3) — Transports (`HttpClient`, SSE, WebSockets), stream controllers, decoders, and v3 thread-centric streaming projections.
- [Authentication, Authorization and Encryption](#5.4) — `Auth` class, `@auth.authenticate` / `@auth.on` decorators, `AuthContext`, handler precedence, and the `Encryption` API.
- [Data Models and Schemas](#5.5) — `TypedDict` schemas for Assistants, Threads, Runs, Cron, Item, StreamPart, and Command/Send structures (`langgraph_sdk.schema`).
- [RemoteGraph](#5.6) — The `RemoteGraph` class, `PregelProtocol` implementation, and using remote graphs as nodes.

For deployment tooling and server configurations, see [CLI and Deployment](#6) and [Server API](#7).

Sources: [libs/sdk-py/langgraph_sdk/client.py:1-8](), [libs/sdk-py/pyproject.toml:1-10]()

---

## Client Architecture Overview

The LangGraph SDK ecosystem provides multi-language client libraries that communicate with deployed LangGraph application servers over HTTP, Server-Sent Events (SSE), and WebSockets.

Title: Multi-Language Client Architecture and Code Mapping
```mermaid
graph TB
    subgraph NaturalLanguageSpace["Natural Language Space"]
        PythonApplication["Python Application Client"]
        JSApplication["JavaScript/TypeScript Application"]
        ReactUI["React UI Components"]
    end

    subgraph CodeEntitySpace["Code Entity Space"]
        subgraph PySDK["libs/sdk-py/langgraph_sdk"]
            GetClient["get_client() / get_sync_client()<br/>libs/sdk-py/langgraph_sdk/client.py:53"]
            LangGraphClientClass["LangGraphClient / SyncLangGraphClient<br/>libs/sdk-py/langgraph_sdk/client.py:16"]
            SubClients["AssistantsClient, ThreadsClient, RunsClient, CronClient, StoreClient<br/>libs/sdk-py/langgraph_sdk/client.py:12-21"]
            HttpClient["HttpClient / SyncHttpClient<br/>libs/sdk-py/langgraph_sdk/client.py:18"]
        end

        subgraph ProtocolSpace["Protocols & Serialization"]
            Orjson["orjson<br/>libs/sdk-py/pyproject.toml:16"]
            Httpx["httpx<br/>libs/sdk-py/pyproject.toml:15"]
            Websockets["websockets<br/>libs/sdk-py/pyproject.toml:19"]
        end
    end

    PythonApplication --> GetClient
    GetClient --> LangGraphClientClass
    LangGraphClientClass --> SubClients
    SubClients --> HttpClient
    HttpClient --> Httpx
    HttpClient --> Orjson
    HttpClient --> Websockets

    JSApplication --> JSClient
    ReactUI --> JSClient
```
Sources: [libs/sdk-py/langgraph_sdk/client.py:1-55](), [libs/sdk-py/pyproject.toml:14-20]()

---

## Python and JavaScript SDKs

The Python SDK (`langgraph-sdk`) exposes asynchronous and synchronous client factories—`get_client()` and `get_sync_client()`—which initialize the top-level `LangGraphClient` and `SyncLangGraphClient` classes [libs/sdk-py/langgraph_sdk/client.py:16-26](). These clients group operations into domain-specific resource clients: `assistants`, `threads`, `runs`, `cron`, and `store`.

Similarly, the JavaScript/TypeScript SDK provides isomorphic client structures for querying Assistants, managing Threads, launching Runs, scheduling Cron jobs, and interacting with the persistent Store. For details, see [Python SDK](#5.1) and [JavaScript/TypeScript SDK and JS Examples](#5.2).

Sources: [libs/sdk-py/langgraph_sdk/client.py:12-31](), [libs/sdk-py/pyproject.toml:5-20]()

---

## HTTP Transport and Streaming Subsystem

Communication relies on `HttpClient` (and `SyncHttpClient`) using `httpx` for standard REST calls, `websockets` for real-time channels, and Server-Sent Events (SSE) for streaming graph execution updates [libs/sdk-py/pyproject.toml:15-19](). 

The v3 thread-centric streaming subsystem (`client.threads.stream()`) multiplexes multiple typed consumers over a single persistent SSE connection. For details on decoders, multi-cursor buffering, and error handling, see [HTTP Client and Streaming](#5.3).

Sources: [libs/sdk-py/pyproject.toml:14-20](), [libs/sdk-py/langgraph_sdk/client.py:18]()

---

## Authentication, Authorization and Encryption

Server-side security is managed via the `Auth` class and `Encryption` utilities exposed by the SDK [libs/sdk-py/langgraph_sdk/__init__.py:1-5](). Developers define custom authentication via `@auth.authenticate` handlers and fine-grained authorization rules via `@auth.on` decorators [libs/sdk-py/langgraph_sdk/auth/__init__.py:13-94](). 

Incoming requests are evaluated against `AuthContext` policies, supporting resource filtering, namespace scoping, and integration with LangGraph Studio user models. For details, see [Authentication, Authorization and Encryption](#5.4).

Sources: [libs/sdk-py/langgraph_sdk/__init__.py:1-20](), [libs/sdk-py/langgraph_sdk/auth/__init__.py:13-107]()

---

## Data Models and Schemas

All payloads exchanged between client SDKs and the LangGraph API server conform to strict type definitions located in `langgraph_sdk.schema` [libs/sdk-py/langgraph_sdk/schema.py:1](). These include `TypedDict` schemas for Assistants, Threads, Runs, Cron jobs, store items (`Item`), stream event structures (`StreamPart`), and runtime commands (`Command`, `Send`). For details, see [Data Models and Schemas](#5.5).

Sources: [libs/sdk-py/langgraph_sdk/schema.py:1-10](), [libs/sdk-py/langgraph_sdk/schema.py:212-221]()

---

## RemoteGraph Abstraction

The `RemoteGraph` class implements the `PregelProtocol` interface, allowing a deployed remote graph to be invoked or streamed as if it were a local graph node. 

Title: RemoteGraph Execution and Pregel Protocol Integration
```mermaid
graph TB
    subgraph NaturalLanguage["Distributed Graph Architecture"]
        LocalEngine["Local Pregel Engine"]
        RemoteNodeRef["RemoteGraph Node"]
    end

    subgraph CodeEntities["Code Entity Space"]
        subgraph RemoteModule["langgraph.pregel.remote"]
            RemoteGraphClass["RemoteGraph<br/>libs/langgraph/pregel/remote.py"]
            PregelProto["PregelProtocol<br/>libs/langgraph/pregel/protocol.py"]
        end

        subgraph ClientSdk["langgraph_sdk"]
            RunsClient["RunsClient.stream()<br/>libs/sdk-py/langgraph_sdk/_async/runs.py"]
            AsyncClient["LangGraphClient<br/>libs/sdk-py/langgraph_sdk/client.py:16"]
        end
    end

    LocalEngine --> RemoteNodeRef
    RemoteNodeRef --> RemoteGraphClass
    RemoteGraphClass --> PregelProto
    RemoteGraphClass --> RunsClient
    RunsClient --> AsyncClient
```
Sources: [libs/sdk-py/langgraph_sdk/client.py:16](), [libs/sdk-py/langgraph_sdk/schema.py:51-63]()

For full implementation details on `RemoteGraph` and subgraph composition, see [RemoteGraph](#5.6).

---

# Page: Python SDK

# Python SDK

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/scripts/check_sdk_methods.py](.github/scripts/check_sdk_methods.py)
- [libs/sdk-py/langgraph_sdk/__init__.py](libs/sdk-py/langgraph_sdk/__init__.py)
- [libs/sdk-py/langgraph_sdk/_async/assistants.py](libs/sdk-py/langgraph_sdk/_async/assistants.py)
- [libs/sdk-py/langgraph_sdk/_async/client.py](libs/sdk-py/langgraph_sdk/_async/client.py)
- [libs/sdk-py/langgraph_sdk/_async/runs.py](libs/sdk-py/langgraph_sdk/_async/runs.py)
- [libs/sdk-py/langgraph_sdk/_async/store.py](libs/sdk-py/langgraph_sdk/_async/store.py)
- [libs/sdk-py/langgraph_sdk/_async/threads.py](libs/sdk-py/langgraph_sdk/_async/threads.py)
- [libs/sdk-py/langgraph_sdk/_sync/assistants.py](libs/sdk-py/langgraph_sdk/_sync/assistants.py)
- [libs/sdk-py/langgraph_sdk/_sync/client.py](libs/sdk-py/langgraph_sdk/_sync/client.py)
- [libs/sdk-py/langgraph_sdk/_sync/runs.py](libs/sdk-py/langgraph_sdk/_sync/runs.py)
- [libs/sdk-py/langgraph_sdk/_sync/store.py](libs/sdk-py/langgraph_sdk/_sync/store.py)
- [libs/sdk-py/langgraph_sdk/_sync/threads.py](libs/sdk-py/langgraph_sdk/_sync/threads.py)
- [libs/sdk-py/langgraph_sdk/auth/__init__.py](libs/sdk-py/langgraph_sdk/auth/__init__.py)
- [libs/sdk-py/langgraph_sdk/auth/exceptions.py](libs/sdk-py/langgraph_sdk/auth/exceptions.py)
- [libs/sdk-py/langgraph_sdk/auth/types.py](libs/sdk-py/langgraph_sdk/auth/types.py)
- [libs/sdk-py/langgraph_sdk/cache.py](libs/sdk-py/langgraph_sdk/cache.py)
- [libs/sdk-py/langgraph_sdk/client.py](libs/sdk-py/langgraph_sdk/client.py)
- [libs/sdk-py/langgraph_sdk/runtime.py](libs/sdk-py/langgraph_sdk/runtime.py)
- [libs/sdk-py/langgraph_sdk/schema.py](libs/sdk-py/langgraph_sdk/schema.py)
- [libs/sdk-py/pyproject.toml](libs/sdk-py/pyproject.toml)
- [libs/sdk-py/tests/test_api_parity.py](libs/sdk-py/tests/test_api_parity.py)
- [libs/sdk-py/tests/test_auth.py](libs/sdk-py/tests/test_auth.py)
- [libs/sdk-py/tests/test_cache.py](libs/sdk-py/tests/test_cache.py)
- [libs/sdk-py/tests/test_runs_client.py](libs/sdk-py/tests/test_runs_client.py)
- [libs/sdk-py/tests/test_skip_auto_load_api_key.py](libs/sdk-py/tests/test_skip_auto_load_api_key.py)
- [libs/sdk-py/tests/test_threads_client.py](libs/sdk-py/tests/test_threads_client.py)

</details>



## Purpose and Scope

The Python SDK (`langgraph-sdk`) provides asynchronous (`LangGraphClient`) and synchronous (`SyncLangGraphClient`) client libraries for interacting with deployed LangGraph API servers [libs/sdk-py/langgraph_sdk/client.py:1-8](). It abstracts HTTP and WebSocket communication, Server-Sent Events (SSE) streaming with reconnection validation, authentication configuration (`Auth`), and typed data models for core resources: Assistants, Threads, Runs, Cron jobs, and persistent Store documents [libs/sdk-py/langgraph_sdk/client.py:1-8]().

Sources: [libs/sdk-py/langgraph_sdk/client.py:1-8]()

---

## Package Structure and Dependencies

The SDK package is located in `libs/sdk-py` and uses `hatchling` as its build backend [libs/sdk-py/pyproject.toml:1-3]() and `uv` for dependency management [libs/sdk-py/pyproject.toml:61-62]().

### Dependencies & Build Config
- `requires-python = ">=3.10"` [libs/sdk-py/pyproject.toml:10-10]()
- `httpx>=0.25.2` for HTTP operations [libs/sdk-py/pyproject.toml:15-15]()
- `orjson>=3.11.5` for high-performance JSON serialization [libs/sdk-py/pyproject.toml:16-16]()
- `langchain-protocol>=0.0.15` and `langchain-core>=1.4.0,<2` [libs/sdk-py/pyproject.toml:17-18]()
- `websockets>=14` for real-time channels [libs/sdk-py/pyproject.toml:19-19]()

Sources: [libs/sdk-py/pyproject.toml:1-20]()

---

## Client Architecture and Factory Functions

The SDK provides parallel asynchronous and synchronous hierarchies rooted at factory functions `get_client` and `get_sync_client` [libs/sdk-py/langgraph_sdk/client.py:12-31]().

### Natural Language Space to Code Entity Space: SDK Client Initialization

Title: SDK Client Initialization Mapping
```mermaid
graph TB
    subgraph "NaturalLanguageSpace"
        GetAsyncClient["AsyncClientFactory"]
        GetSyncClient["SyncClientFactory"]
        RemoteApp["RemoteLangGraphServer"]
    end

    subgraph "CodeEntitySpace"
        FuncGetClient["langgraph_sdk.client.get_client()"]
        FuncGetSyncClient["langgraph_sdk.client.get_sync_client()"]
        ClassAsync["langgraph_sdk._async.client.LangGraphClient"]
        ClassSync["langgraph_sdk._sync.client.SyncLangGraphClient"]
        HttpAsync["langgraph_sdk._async.http.HttpClient"]
        HttpSync["langgraph_sdk._sync.http.SyncHttpClient"]
    end

    GetAsyncClient --> FuncGetClient
    GetSyncClient --> FuncGetSyncClient
    FuncGetClient --> ClassAsync
    FuncGetSyncClient --> ClassSync
    ClassAsync --> HttpAsync
    ClassSync --> HttpSync
    HttpAsync -- "httpx.AsyncClient" --> RemoteApp
    HttpSync -- "httpx.Client" --> RemoteApp
```
Sources: [libs/sdk-py/langgraph_sdk/client.py:12-31](), [libs/sdk-py/langgraph_sdk/_async/client.py](), [libs/sdk-py/langgraph_sdk/_sync/client.py]()

### Natural Language Space to Code Entity Space: Resource Sub-Clients Structure

Title: Resource Sub-Clients Structure Mapping
```mermaid
graph TB
    subgraph "NaturalLanguageSpace"
        AssistantsResource["AssistantsResource"]
        ThreadsResource["ThreadsResource"]
        RunsResource["RunsResource"]
        CronResource["CronResource"]
        StoreResource["StoreResource"]
    end

    subgraph "CodeEntitySpace"
        LGClient["LangGraphClient<br/>langgraph_sdk.client.LangGraphClient"]
        SyncLGClient["SyncLangGraphClient<br/>langgraph_sdk.client.SyncLangGraphClient"]
        
        AsstAsync["AssistantsClient<br/>langgraph_sdk._async.assistants.AssistantsClient"]
        ThrAsync["ThreadsClient<br/>langgraph_sdk._async.threads.ThreadsClient"]
        RunAsync["RunsClient<br/>langgraph_sdk._async.runs.RunsClient"]
        CrAsync["CronClient<br/>langgraph_sdk._async.cron.CronClient"]
        StAsync["StoreClient<br/>langgraph_sdk._async.store.StoreClient"]

        AsstSync["SyncAssistantsClient<br/>langgraph_sdk._sync.assistants.SyncAssistantsClient"]
        ThrSync["SyncThreadsClient<br/>langgraph_sdk._sync.threads.SyncThreadsClient"]
        RunSync["SyncRunsClient<br/>langgraph_sdk._sync.runs.SyncRunsClient"]
        CrSync["SyncCronClient<br/>langgraph_sdk._sync.cron.SyncCronClient"]
        StSync["SyncStoreClient<br/>langgraph_sdk._sync.store.SyncStoreClient"]
    end

    AssistantsResource --> AsstAsync
    AssistantsResource --> AsstSync
    ThreadsResource --> ThrAsync
    ThreadsResource --> ThrSync
    RunsResource --> RunAsync
    RunsResource --> RunSync
    CronResource --> CrAsync
    CronResource --> CrSync
    StoreResource --> StAsync
    StoreResource --> StSync

    LGClient --> AsstAsync
    LGClient --> ThrAsync
    LGClient --> RunAsync
    LGClient --> CrAsync
    LGClient --> StAsync

    SyncLGClient --> AsstSync
    SyncLGClient --> ThrSync
    SyncLGClient --> RunSync
    SyncLGClient --> CrSync
    SyncLGClient --> StSync
```
Sources: [libs/sdk-py/langgraph_sdk/client.py:12-31]()

---

## Resource Client APIs

### AssistantsClient / SyncAssistantsClient
Manages `Assistant` resources, linking `graph_id` configurations.
- `create(graph_id, ...)`: Creates an assistant [libs/sdk-py/langgraph_sdk/client.py:12-31]().
- `get(assistant_id)`: Retrieves assistant metadata [libs/sdk-py/langgraph_sdk/client.py:12-31]().
- `update(assistant_id, ...)`: Updates configuration [libs/sdk-py/langgraph_sdk/client.py:12-31]().
- `delete(assistant_id)`: Removes assistant [libs/sdk-py/langgraph_sdk/client.py:12-31]().
- `search(metadata=None, ...)`: Queries assistants [libs/sdk-py/langgraph_sdk/client.py:12-31]().
- `get_graph(assistant_id)`: Retrieves node/edge definitions [libs/sdk-py/langgraph_sdk/client.py:12-31]().
- `get_schemas(assistant_id)`: Fetches input/output/state schemas [libs/sdk-py/langgraph_sdk/client.py:12-31]().

Sources: [libs/sdk-py/langgraph_sdk/client.py:12-31]()

### ThreadsClient / SyncThreadsClient
Manages `Thread` state persistence across runs [libs/sdk-py/langgraph_sdk/_async/threads.py:31-44]().
- `create(...)`: Creates a thread with optional metadata, `thread_id`, `ttl`, and `supersteps` [libs/sdk-py/langgraph_sdk/_async/threads.py:102-113]().
- `get(thread_id, include=...)`: Fetches thread state and optional TTL [libs/sdk-py/langgraph_sdk/_async/threads.py:49-65]().
- `update(thread_id, metadata, ...)`: Updates thread metadata or TTL [libs/sdk-py/langgraph_sdk/_async/threads.py:180-201]().
- `get_state(thread_id, ...)`: Retrieves current thread state `ThreadState` [libs/sdk-py/langgraph_sdk/_async/threads.py:31-220]().
- `update_state(thread_id, values, ...)`: Manually patches state [libs/sdk-py/langgraph_sdk/_async/threads.py:31-220]().
- `get_history(thread_id, ...)`: Fetches checkpoint sequence history [libs/sdk-py/langgraph_sdk/_async/threads.py:31-220]().

Sources: [libs/sdk-py/langgraph_sdk/_async/threads.py:31-220](), [libs/sdk-py/langgraph_sdk/_sync/threads.py:31-205]()

### RunsClient / SyncRunsClient
Manages execution runs [libs/sdk-py/langgraph_sdk/_async/runs.py:56-61]().
- `create(thread_id, assistant_id, ...)`: Starts a background run, returning a `Run` object [libs/sdk-py/langgraph_sdk/_async/runs.py:56-68]().
- `wait(thread_id, assistant_id, ...)`: Blocks until run completes [libs/sdk-py/tests/test_runs_client.py:60-84]().
- `stream(thread_id, assistant_id, stream_mode=..., version=..., ...)`: Streams execution events via Server-Sent Events (SSE) with automatic v1 or v2 formatting options (`_wrap_stream_v2`, `_sse_to_v2_dict`) [libs/sdk-py/langgraph_sdk/_async/runs.py:46-54]().
- `cancel(thread_id, run_id, action=...)`: Cancels or rolls back execution [libs/sdk-py/langgraph_sdk/_async/runs.py:56-191]().

Sources: [libs/sdk-py/langgraph_sdk/_async/runs.py:46-191](), [libs/sdk-py/langgraph_sdk/_sync/runs.py:46-137](), [libs/sdk-py/tests/test_runs_client.py:60-84]()

### CronClient / SyncCronClient & StoreClient / SyncStoreClient
- `CronClient`: Schedules recurring runs (`create`, `create_for_thread`, `delete`, `search`) [libs/sdk-py/langgraph_sdk/client.py:12-31]().
- `StoreClient`: Manages persistent cross-thread key-value documents (`get`, `put`, `search`, `delete`) [libs/sdk-py/langgraph_sdk/client.py:12-31]().

Sources: [libs/sdk-py/langgraph_sdk/client.py:12-31]()

---

## Authentication and Authorization (`Auth`)

The `Auth` class in `langgraph_sdk.auth` provides server-side request authentication and authorization handlers registered via `langgraph.json` [libs/sdk-py/langgraph_sdk/auth/__init__.py:13-38]().

- `@auth.authenticate`: Executes first on every incoming request to verify tokens and return a `MinimalUserDict` [libs/sdk-py/langgraph_sdk/auth/__init__.py:49-60]().
- `@auth.on`: Defines authorization handlers with precedence rules (exact resource/action -> resource-wide -> global) [libs/sdk-py/langgraph_sdk/auth/__init__.py:96-106](). Handlers return `None`/`True` (allow), `False` (reject with 403), or `FilterType` (scoping/filtering data records) [libs/sdk-py/langgraph_sdk/auth/types.py:58-66]().

Sources: [libs/sdk-py/langgraph_sdk/auth/__init__.py:13-107](), [libs/sdk-py/langgraph_sdk/auth/types.py:58-143]()

---

## API Parity Testing

To ensure consistency between the asynchronous (`Async*Client`) and synchronous (`Sync*Client`) SDK implementations, LangGraph includes an automated API parity test suite (`tests/test_api_parity.py`) [libs/sdk-py/tests/test_api_parity.py:69-134]().

- **Method Parity**: Verifies that public method sets match across corresponding async and sync resource clients [libs/sdk-py/tests/test_api_parity.py:77-79]().
- **Signature Parity**: Inspects parameter names, parameter kinds (positional vs keyword-only), and default presence [libs/sdk-py/tests/test_api_parity.py:85-125]().
- **Return Type Parity**: Normalizes and compares return type annotations (converting `AsyncIterator` to `Iterator`, stripping class prefixes like `Async`/`Sync`) [libs/sdk-py/tests/test_api_parity.py:42-53,126-132]().
- **Overload Validation**: Uses `ast` parsing to verify that method overloads (such as stateless vs stateful runs in `RunsClient`) correctly cover implementation parameters [libs/sdk-py/tests/test_api_parity.py:145-174]().

Sources: [libs/sdk-py/tests/test_api_parity.py:1-174]()

---

# Page: JavaScript/TypeScript SDK and JS Examples

# JavaScript/TypeScript SDK and JS Examples

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [libs/cli/js-examples/package.json](libs/cli/js-examples/package.json)
- [libs/cli/js-examples/yarn.lock](libs/cli/js-examples/yarn.lock)
- [libs/cli/js-monorepo-example/apps/agent/package.json](libs/cli/js-monorepo-example/apps/agent/package.json)
- [libs/cli/js-monorepo-example/libs/shared/package.json](libs/cli/js-monorepo-example/libs/shared/package.json)
- [libs/cli/js-monorepo-example/package.json](libs/cli/js-monorepo-example/package.json)
- [libs/cli/js-monorepo-example/tsconfig.json](libs/cli/js-monorepo-example/tsconfig.json)
- [libs/cli/js-monorepo-example/yarn.lock](libs/cli/js-monorepo-example/yarn.lock)
- [libs/sdk-py/tests/streaming/test_lifecycle_namespace.py](libs/sdk-py/tests/streaming/test_lifecycle_namespace.py)

</details>



This page documents the JavaScript/TypeScript SDK reference, along with the `js-examples` and `js-monorepo-example` projects utilized for CLI integration testing and local development workflows.

For the Python counterpart to this SDK, see page [5.1](). For the HTTP transport and streaming internals shared across both SDKs, see page [5.3](). For the server-side data models that both SDKs operate on, see page [5.5]().

---

## Overview

The JS/TS SDK ecosystem provides robust clients for communicating with LangGraph API servers over HTTP and Server-Sent Events (SSE) [libs/cli/js-monorepo-example/yarn.lock:126-129](). It mirrors the resource sub-client architecture of the Python SDK, enabling seamless management of Assistants, Threads, Runs, and persistent Store layers from JavaScript and TypeScript environments [libs/cli/js-examples/package.json:23-26](). Furthermore, the repository includes specialized test and starter projects (`js-examples` and `js-monorepo-example`) to validate CLI behavior, hot-reloading, compilation, and monorepo workspace dependencies.

**Diagram: JS/TS SDK Ecosystem and Runtime Architecture**

```mermaid
graph TD
    subgraph "Client_Space"
        [Client]:::code -- "@langchain/langgraph-sdk" --> [HttpClient]:::code
        [UI_Application]:::code -- "React/Node.js" --> [Client]
    end

    subgraph "Server_Space"
        [API_Endpoint]:::code -- "REST / SSE" --> [HttpClient]
        [Pregel_Engine]:::code -- "Graph Execution" --> [API_Endpoint]
    end

    classDef code font-family:monospace,font-weight:bold;
```
Sources: [libs/cli/js-monorepo-example/yarn.lock:126-135](), [libs/cli/js-examples/package.json:23-26]()

---

## Package Structure and Dependencies

The JavaScript SDK and example packages rely on a clear dependency hierarchy involving core graph builders, protocol definitions, and package managers.

### Key Packages and Workspaces
- **`@langchain/langgraph`**: The primary library for defining graphs using declarative `StateGraph` builders [libs/cli/js-monorepo-example/yarn.lock:137-140]().
- **`@langchain/langgraph-sdk`**: The client library for connecting to self-hosted or managed LangGraph API servers [libs/cli/js-monorepo-example/yarn.lock:126-129]().
- **`@langchain/langgraph-checkpoint`**: Provides checkpointing interfaces and persistence primitives [libs/cli/js-monorepo-example/yarn.lock:119-122]().

### Dependency Graph

```mermaid
graph LR
    subgraph "langgraph-sdk"
        [Client]:::code --> [AssistantsClient]:::code
        [Client]:::code --> [ThreadsClient]:::code
        [Client]:::code --> [RunsClient]:::code
    end

    subgraph "langgraph-core"
        [StateGraph]:::code --> [Pregel]:::code
    end

    subgraph "External_Dependencies"
        [Client]:::code -- "uses" --> [uuid]:::code
        [Client]:::code -- "uses" --> [p-retry]:::code
    end

    classDef code font-family:monospace,font-weight:bold;
```
Sources: [libs/cli/js-monorepo-example/yarn.lock:126-147]()

---

## Client Structure

The JS/TS SDK exposes a top-level `Client` class. After initialization, the client provides strongly-typed resource sub-clients:

| Sub-Client | Role |
|---|---|
| `AssistantsClient` | Manage graph configurations, metadata, and deployment schemas. |
| `ThreadsClient` | Manage stateful execution sessions, history, and state snapshots. |
| `RunsClient` | Trigger graph execution, handle streaming, and issue run cancellations. |
| `StoreClient` | Cross-thread persistent storage for long-term memory and embeddings. |

Sources: [libs/cli/js-examples/package.json:1-10](), [libs/cli/js-monorepo-example/yarn.lock:126-135]()

---

## JS Examples and Monorepo Integration Projects

To support CLI integration testing and verify multi-package builds, the repository contains two reference projects under `libs/cli/`: `js-examples` and `js-monorepo-example` [libs/cli/js-examples/package.json:1-22](), [libs/cli/js-monorepo-example/package.json:1-18]().

### 1. `js-examples` Project
- **Purpose**: Acts as a starter template and testbed for single-package LangGraph workflows [libs/cli/js-examples/package.json:2-4]().
- **Configuration**: Uses ESM (`"type": "module"`) with `typescript` and `jest` for testing [libs/cli/js-examples/package.json:10-14]().
- **Validation Scripts**: Includes custom checks such as `lint:langgraph-json` which runs `scripts/checkLanggraphPaths.js` to verify path validity within `langgraph.json` [libs/cli/js-examples/package.json:19-19]().

### 2. `js-monorepo-example` Project
- **Purpose**: Demonstrates a monorepo workspace structure with `turbo` for integration testing of complex multi-package deployments [libs/cli/js-monorepo-example/package.json:1-20]().
- **Workspace Layout**: Manages local packages via workspace globs (`libs/*` and `apps/*`) [libs/cli/js-monorepo-example/package.json:7-10]().
- **Shared Libraries**: Uses `@js-monorepo-example/shared` (`libs/shared/package.json`) to share core logic, types, and utilities across agent applications [libs/cli/js-monorepo-example/libs/shared/package.json:1-10]().
- **Agent Apps**: The `@js-monorepo-example/agent` app consumes the shared workspace package and `@langchain/langgraph` [libs/cli/js-monorepo-example/apps/agent/package.json:2-14]().

**Diagram: CLI Test Project Code Entity Space**

```mermaid
graph TD
    subgraph "CLI_Integration_Projects"
        [js-examples]:::code --> [my_app/graph.ts]:::code
        [js-monorepo-example]:::code --> [apps/agent]:::code
        [js-monorepo-example]:::code --> [libs/shared]:::code
    end

    subgraph "Workspace_Dependencies"
        [apps/agent]:::code -- "depends on" --> [libs/shared]:::code
        [apps/agent]:::code -- "uses" --> [StateGraph]:::code
    end

    classDef code font-family:monospace,font-weight:bold;
```
Sources: [libs/cli/js-examples/package.json:1-10](), [libs/cli/js-monorepo-example/package.json:1-10](), [libs/cli/js-monorepo-example/libs/shared/package.json:1-10](), [libs/cli/js-monorepo-example/apps/agent/package.json:1-18]()

---

## Development and Tooling

Both example projects are configured with standardized build, test, and lint scripts to support CI and local CLI testing pipelines.

### Build and Test Commands
- `yarn build`: Compiles TypeScript sources using `tsc` or `turbo build` [libs/cli/js-examples/package.json:12-12](), [libs/cli/js-monorepo-example/package.json:13-13]().
- `yarn test`: Executes unit tests via `jest` with experimental VM module support [libs/cli/js-examples/package.json:14-14]().
- `yarn test:int`: Runs integration tests separately using pattern matching [libs/cli/js-examples/package.json:15-15]().
- `yarn lint`: Lints source files across packages using `eslint` and `prettier` [libs/cli/js-examples/package.json:16-18](), [libs/cli/js-monorepo-example/package.json:16-17]().

Sources: [libs/cli/js-examples/package.json:11-22](), [libs/cli/js-monorepo-example/package.json:12-18](), [libs/cli/js-monorepo-example/libs/shared/package.json:7-10]()

---

# Page: HTTP Client and Streaming

# HTTP Client and Streaming

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [libs/sdk-py/langgraph_sdk/_async/http.py](libs/sdk-py/langgraph_sdk/_async/http.py)
- [libs/sdk-py/langgraph_sdk/_async/stream.py](libs/sdk-py/langgraph_sdk/_async/stream.py)
- [libs/sdk-py/langgraph_sdk/_shared/utilities.py](libs/sdk-py/langgraph_sdk/_shared/utilities.py)
- [libs/sdk-py/langgraph_sdk/_sync/http.py](libs/sdk-py/langgraph_sdk/_sync/http.py)
- [libs/sdk-py/langgraph_sdk/_sync/stream.py](libs/sdk-py/langgraph_sdk/_sync/stream.py)
- [libs/sdk-py/langgraph_sdk/sse.py](libs/sdk-py/langgraph_sdk/sse.py)
- [libs/sdk-py/langgraph_sdk/stream/__init__.py](libs/sdk-py/langgraph_sdk/stream/__init__.py)
- [libs/sdk-py/langgraph_sdk/stream/controller.py](libs/sdk-py/langgraph_sdk/stream/controller.py)
- [libs/sdk-py/langgraph_sdk/stream/decoders.py](libs/sdk-py/langgraph_sdk/stream/decoders.py)
- [libs/sdk-py/langgraph_sdk/stream/errors.py](libs/sdk-py/langgraph_sdk/stream/errors.py)
- [libs/sdk-py/langgraph_sdk/stream/multi_cursor_buffer.py](libs/sdk-py/langgraph_sdk/stream/multi_cursor_buffer.py)
- [libs/sdk-py/langgraph_sdk/stream/sync_controller.py](libs/sdk-py/langgraph_sdk/stream/sync_controller.py)
- [libs/sdk-py/langgraph_sdk/stream/transport/__init__.py](libs/sdk-py/langgraph_sdk/stream/transport/__init__.py)
- [libs/sdk-py/langgraph_sdk/stream/transport/base.py](libs/sdk-py/langgraph_sdk/stream/transport/base.py)
- [libs/sdk-py/langgraph_sdk/stream/transport/http.py](libs/sdk-py/langgraph_sdk/stream/transport/http.py)
- [libs/sdk-py/langgraph_sdk/stream/transport/sync_http.py](libs/sdk-py/langgraph_sdk/stream/transport/sync_http.py)
- [libs/sdk-py/langgraph_sdk/stream/transport/sync_ws.py](libs/sdk-py/langgraph_sdk/stream/transport/sync_ws.py)
- [libs/sdk-py/langgraph_sdk/stream/transport/ws.py](libs/sdk-py/langgraph_sdk/stream/transport/ws.py)
- [libs/sdk-py/tests/conftest.py](libs/sdk-py/tests/conftest.py)
- [libs/sdk-py/tests/integration/test_assistants.py](libs/sdk-py/tests/integration/test_assistants.py)
- [libs/sdk-py/tests/integration/test_cancel.py](libs/sdk-py/tests/integration/test_cancel.py)
- [libs/sdk-py/tests/integration/test_crons.py](libs/sdk-py/tests/integration/test_crons.py)
- [libs/sdk-py/tests/integration/test_runs.py](libs/sdk-py/tests/integration/test_runs.py)
- [libs/sdk-py/tests/integration/test_store.py](libs/sdk-py/tests/integration/test_store.py)
- [libs/sdk-py/tests/integration/test_websocket.py](libs/sdk-py/tests/integration/test_websocket.py)
- [libs/sdk-py/tests/streaming/__init__.py](libs/sdk-py/tests/streaming/__init__.py)
- [libs/sdk-py/tests/streaming/_events.py](libs/sdk-py/tests/streaming/_events.py)
- [libs/sdk-py/tests/streaming/_fake_server.py](libs/sdk-py/tests/streaming/_fake_server.py)
- [libs/sdk-py/tests/streaming/_sync_fake_server.py](libs/sdk-py/tests/streaming/_sync_fake_server.py)
- [libs/sdk-py/tests/streaming/test_controller.py](libs/sdk-py/tests/streaming/test_controller.py)
- [libs/sdk-py/tests/streaming/test_decoders.py](libs/sdk-py/tests/streaming/test_decoders.py)
- [libs/sdk-py/tests/streaming/test_extensions_projection.py](libs/sdk-py/tests/streaming/test_extensions_projection.py)
- [libs/sdk-py/tests/streaming/test_lifecycle_watcher.py](libs/sdk-py/tests/streaming/test_lifecycle_watcher.py)
- [libs/sdk-py/tests/streaming/test_messages_projection.py](libs/sdk-py/tests/streaming/test_messages_projection.py)
- [libs/sdk-py/tests/streaming/test_scoped_handles.py](libs/sdk-py/tests/streaming/test_scoped_handles.py)
- [libs/sdk-py/tests/streaming/test_shared_stream.py](libs/sdk-py/tests/streaming/test_shared_stream.py)
- [libs/sdk-py/tests/streaming/test_stream_errors.py](libs/sdk-py/tests/streaming/test_stream_errors.py)
- [libs/sdk-py/tests/streaming/test_subscription.py](libs/sdk-py/tests/streaming/test_subscription.py)
- [libs/sdk-py/tests/streaming/test_sync_extensions_projection.py](libs/sdk-py/tests/streaming/test_sync_extensions_projection.py)
- [libs/sdk-py/tests/streaming/test_sync_projections.py](libs/sdk-py/tests/streaming/test_sync_projections.py)
- [libs/sdk-py/tests/streaming/test_sync_scoped_handles.py](libs/sdk-py/tests/streaming/test_sync_scoped_handles.py)
- [libs/sdk-py/tests/streaming/test_sync_shared_stream.py](libs/sdk-py/tests/streaming/test_sync_shared_stream.py)
- [libs/sdk-py/tests/streaming/test_sync_thread_stream.py](libs/sdk-py/tests/streaming/test_sync_thread_stream.py)
- [libs/sdk-py/tests/streaming/test_sync_transport_ws.py](libs/sdk-py/tests/streaming/test_sync_transport_ws.py)
- [libs/sdk-py/tests/streaming/test_thread_stream.py](libs/sdk-py/tests/streaming/test_thread_stream.py)
- [libs/sdk-py/tests/streaming/test_thread_stream_path_encoding.py](libs/sdk-py/tests/streaming/test_thread_stream_path_encoding.py)
- [libs/sdk-py/tests/streaming/test_tool_calls_projection.py](libs/sdk-py/tests/streaming/test_tool_calls_projection.py)
- [libs/sdk-py/tests/streaming/test_transport_http.py](libs/sdk-py/tests/streaming/test_transport_http.py)
- [libs/sdk-py/tests/streaming/test_transport_path_encoding.py](libs/sdk-py/tests/streaming/test_transport_path_encoding.py)
- [libs/sdk-py/tests/streaming/test_transport_ws.py](libs/sdk-py/tests/streaming/test_transport_ws.py)
- [libs/sdk-py/tests/test_client_stream.py](libs/sdk-py/tests/test_client_stream.py)

</details>



## Purpose and Scope

The HTTP and streaming subsystem handles all network communication between LangGraph SDK clients (`HttpClient`, `SyncHttpClient`) and deployed LangGraph backends. It provides robust error mapping, protocol-compliant SSE stream parsing, multi-subscription multiplexing via shared transports, and thread-centric real-time event projections (`values`, `messages`, `tools`, `lifecycle`, `extensions`).

Sources: [libs/sdk-py/langgraph_sdk/_async/http.py:1-40](), [libs/sdk-py/langgraph_sdk/_sync/http.py:1-40](), [libs/sdk-py/langgraph_sdk/_async/stream.py:1-12]()

---

## HTTP Client Architecture

The SDK implements two foundational HTTP clients: `HttpClient` for asynchronous execution (`httpx.AsyncClient`) and `SyncHttpClient` for synchronous operations (`httpx.Client`). These classes manage request serialization, header injection, response validation, and automatic reconnection on dropped connections.

### Natural Language to Code Entity Mapping: HTTP Transports

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        AsyncAPI["AsyncAPIClient"]
        SyncAPI["SyncAPIClient"]
        Reconnect["ReconnectionHandler"]
    end

    subgraph "CodeEntitySpace"
        HttpClient["HttpClient [libs/sdk-py/langgraph_sdk/_async/http.py:33-43]"]
        SyncHttpClient["SyncHttpClient [libs/sdk-py/langgraph_sdk/_sync/http.py:33-44]"]
        AsyncClient["httpx.AsyncClient"]
        SyncClient["httpx.Client"]
        
        HttpClient --> AsyncClient
        SyncHttpClient --> SyncClient
    end

    AsyncAPI -.-> HttpClient
    SyncAPI -.-> SyncHttpClient
    Reconnect -.-> HttpClient
    Reconnect -.-> SyncHttpClient
```
Sources: [libs/sdk-py/langgraph_sdk/_async/http.py:33-43](), [libs/sdk-py/langgraph_sdk/_sync/http.py:33-44]()

### Request Lifecycle and HTTP Methods

Both `HttpClient` and `SyncHttpClient` implement equivalent methods for executing REST operations against the backend API. Each method automatically invokes status checking (`_araise_for_status_typed` / `_raise_for_status_typed`) and JSON decoding.

| HTTP Method | Async Client Function | Sync Client Function | Purpose |
| :--- | :--- | :--- | :--- |
| `GET` | `HttpClient.get` [libs/sdk-py/langgraph_sdk/_async/http.py:46-59]() | `SyncHttpClient.get` [libs/sdk-py/langgraph_sdk/_sync/http.py:47-60]() | Fetch resources with query parameters and headers |
| `POST` | `HttpClient.post` [libs/sdk-py/langgraph_sdk/_async/http.py:61-84]() | `SyncHttpClient.post` [libs/sdk-py/langgraph_sdk/_sync/http.py:62-84]() | Create resources or execute commands |
| `PUT` | `HttpClient.put` [libs/sdk-py/langgraph_sdk/_async/http.py:86-105]() | `SyncHttpClient.put` [libs/sdk-py/langgraph_sdk/_sync/http.py:86-106]() | Replace existing resources |
| `PATCH` | `HttpClient.patch` [libs/sdk-py/langgraph_sdk/_async/http.py:107-126]() | `SyncHttpClient.patch` [libs/sdk-py/langgraph_sdk/_sync/http.py:108-127]() | Perform partial updates on resources |
| `DELETE` | `HttpClient.delete` [libs/sdk-py/langgraph_sdk/_async/http.py:128-143]() | `SyncHttpClient.delete` [libs/sdk-py/langgraph_sdk/_sync/http.py:129-144]() | Remove resources |

Sources: [libs/sdk-py/langgraph_sdk/_async/http.py:46-143](), [libs/sdk-py/langgraph_sdk/_sync/http.py:47-144]()

---

## Server-Sent Events (SSE) Protocol and Decoders

LangGraph relies on Server-Sent Events for streaming execution state, tool calls, and custom events. The SDK includes a robust, zero-dependency SSE parser implementation.

### BytesLineDecoder

`BytesLineDecoder` reads byte chunks incrementally and splits them into lines adhering to universal newline specifications (`\n`, `\r`, `\r\n`), maintaining internal buffers for partial line fragments across chunk boundaries [libs/sdk-py/langgraph_sdk/sse.py:17-63]().

### SSEDecoder and StreamPart

`SSEDecoder` parses individual SSE fields (`event`, `data`, `id`, `retry`) [libs/sdk-py/langgraph_sdk/sse.py:74-164](). When an empty line arrives, it finalizes the block, decodes the accumulated JSON data using `orjson`, and returns a `StreamPart` data structure [libs/sdk-py/langgraph_sdk/sse.py:106-136]().

Sources: [libs/sdk-py/langgraph_sdk/sse.py:17-164]()

---

## v3 Thread-Centric Streaming and Multiplexing

The v3 protocol centers around thread execution streams. Classes such as `AsyncThreadStream`, `SyncThreadStream`, and `SyncStreamController` manage shared SSE connections, allow concurrent subscriptions with union filtering, track run lifecycles, and dispatch client commands (`run.start`, `run.respond`).

### Natural Language to Code Entity Mapping: v3 Streaming Subsystem

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        ThreadStream["ThreadStreamManager"]
        FanoutController["EventMultiplexer"]
        LifecycleWatcher["LifecycleWatcher"]
    end

    subgraph "CodeEntitySpace"
        AsyncStream["AsyncThreadStream [libs/sdk-py/langgraph_sdk/_async/stream.py:3-12]"]
        SyncStream["SyncThreadStream [libs/sdk-py/langgraph_sdk/_sync/stream.py:3-11]"]
        SyncController["SyncStreamController [libs/sdk-py/langgraph_sdk/stream/sync_controller.py:66-78]"]
        SseTransport["ProtocolSseTransport [libs/sdk-py/langgraph_sdk/_async/stream.py:48-48]"]

        AsyncStream --> SseTransport
        SyncStream --> SyncController
        SyncController --> SseTransport
    end

    ThreadStream -.-> AsyncStream
    ThreadStream -.-> SyncStream
    FanoutController -.-> SyncController
    LifecycleWatcher -.-> AsyncStream
```
Sources: [libs/sdk-py/langgraph_sdk/_async/stream.py:1-12](), [libs/sdk-py/langgraph_sdk/_sync/stream.py:1-11](), [libs/sdk-py/langgraph_sdk/stream/sync_controller.py:66-78]()

### Subscription Multiplexing and Reconciliation

The stream controller coordinates multiple active subscriptions over a single underlying SSE connection:
- **Union Filtering**: Candidate subscription filters are merged into a shared subscription filter using `compute_union_filter` [libs/sdk-py/langgraph_sdk/stream/subscription.py:38-39](), [libs/sdk-py/langgraph_sdk/stream/sync_controller.py:135-140]().
- **Stream Rotation**: When subscriptions change such that the current shared stream no longer covers the required filters, the controller opens a new stream and spawns a background drain thread (`_drain_and_close`) to flush buffered events from the old stream before closing it [libs/sdk-py/langgraph_sdk/stream/sync_controller.py:123-150]().
- **Run Start Gate**: Subscriptions issued before `run.start` complete block on a synchronization gate (`_run_start_ready` / `_run_start_gate`) to ensure initial events are not missed [libs/sdk-py/langgraph_sdk/_async/stream.py:185-202](), [libs/sdk-py/langgraph_sdk/stream/sync_controller.py:124-128]().

Sources: [libs/sdk-py/langgraph_sdk/stream/sync_controller.py:66-180](), [libs/sdk-py/langgraph_sdk/_async/stream.py:185-205]()

---

## Error Handling and Reconnection

The SDK maps HTTP and protocol errors into a typed exception hierarchy and implements exponential backoff with jitter for resilient streaming.

### Exception Hierarchy

When HTTP responses return status codes $\ge 400$, the clients raise specific typed exceptions via `_araise_for_status_typed` / `_raise_for_status_typed` [libs/sdk-py/langgraph_sdk/errors.py:213-231]():
- `BadRequestError` (400) [libs/sdk-py/langgraph_sdk/errors.py:108-109]()
- `AuthenticationError` (401) [libs/sdk-py/langgraph_sdk/errors.py:112-113]()
- `PermissionDeniedError` (403) [libs/sdk-py/langgraph_sdk/errors.py:116-117]()
- `NotFoundError` (404) [libs/sdk-py/langgraph_sdk/errors.py:120-121]()
- `ConflictError` (409) [libs/sdk-py/langgraph_sdk/errors.py:124-125]()
- `UnprocessableEntityError` (422) [libs/sdk-py/langgraph_sdk/errors.py:128-129]()
- `RateLimitError` (429) [libs/sdk-py/langgraph_sdk/errors.py:132-133]()
- `InternalServerError` (5xx) [libs/sdk-py/langgraph_sdk/errors.py:136-137]()

### Stream Reconnection and Backoff

During network drops or server restarts, stream controllers utilize `_reconnect_delay` to calculate exponential backoff intervals with jitter [libs/sdk-py/langgraph_sdk/_shared/utilities.py:17](), [libs/sdk-py/langgraph_sdk/stream/sync_controller.py:94-96](). Event IDs are tracked to deduplicate events received across reconnection boundaries [libs/sdk-py/langgraph_sdk/stream/controller.py:28-35](), [libs/sdk-py/langgraph_sdk/stream/sync_controller.py:82]().

Sources: [libs/sdk-py/langgraph_sdk/errors.py:108-231](), [libs/sdk-py/langgraph_sdk/stream/sync_controller.py:66-180]()

---

# Page: Authentication, Authorization and Encryption

# Authentication, Authorization and Encryption

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [libs/sdk-py/CHANGELOG.md](libs/sdk-py/CHANGELOG.md)
- [libs/sdk-py/langgraph_sdk/__init__.py](libs/sdk-py/langgraph_sdk/__init__.py)
- [libs/sdk-py/langgraph_sdk/auth/__init__.py](libs/sdk-py/langgraph_sdk/auth/__init__.py)
- [libs/sdk-py/langgraph_sdk/auth/exceptions.py](libs/sdk-py/langgraph_sdk/auth/exceptions.py)
- [libs/sdk-py/langgraph_sdk/auth/types.py](libs/sdk-py/langgraph_sdk/auth/types.py)
- [libs/sdk-py/langgraph_sdk/client.py](libs/sdk-py/langgraph_sdk/client.py)
- [libs/sdk-py/langgraph_sdk/encryption/__init__.py](libs/sdk-py/langgraph_sdk/encryption/__init__.py)
- [libs/sdk-py/langgraph_sdk/encryption/types.py](libs/sdk-py/langgraph_sdk/encryption/types.py)
- [libs/sdk-py/langgraph_sdk/errors.py](libs/sdk-py/langgraph_sdk/errors.py)
- [libs/sdk-py/langgraph_sdk/priority/__init__.py](libs/sdk-py/langgraph_sdk/priority/__init__.py)
- [libs/sdk-py/langgraph_sdk/priority/types.py](libs/sdk-py/langgraph_sdk/priority/types.py)
- [libs/sdk-py/langgraph_sdk/schema.py](libs/sdk-py/langgraph_sdk/schema.py)
- [libs/sdk-py/pyproject.toml](libs/sdk-py/pyproject.toml)
- [libs/sdk-py/tests/test_auth.py](libs/sdk-py/tests/test_auth.py)
- [libs/sdk-py/tests/test_encryption.py](libs/sdk-py/tests/test_encryption.py)
- [libs/sdk-py/tests/test_errors.py](libs/sdk-py/tests/test_errors.py)
- [libs/sdk-py/tests/test_priority.py](libs/sdk-py/tests/test_priority.py)

</details>



## Purpose and Scope
This page documents the security, identity, and data protection subsystems in the LangGraph Python SDK (`langgraph-sdk`). It covers the `Auth` class, authentication verification via `@auth.authenticate`, authorization routing via `@auth.on`, `AuthContext` injection, handler precedence rules, SDK client-side error mapping (`langgraph_sdk.errors`), the priority scheduling API (`Priority`), and the `Encryption` framework for at-rest state and checkpoint security.

---

## 1. Authentication System (`Auth` and `@auth.authenticate`)

The `Auth` class acts as the primary registry for security handlers loaded server-side by the LangGraph API runtime (configured via `langgraph.json`) [libs/sdk-py/langgraph_sdk/auth/__init__.py:13-40](). 

Authentication runs on every incoming HTTP request before resource access is evaluated [libs/sdk-py/langgraph_sdk/auth/__init__.py:96-98](). Developers register a single asynchronous function using the `@auth.authenticate` decorator [libs/sdk-py/langgraph_sdk/auth/__init__.py:49-59]().

```python
from langgraph_sdk import Auth

my_auth = Auth()

@my_auth.authenticate
async def authenticate(authorization: str) -> Auth.types.MinimalUserDict:
    user = await verify_token(authorization)
    if not user:
        raise Auth.exceptions.HTTPException(status_code=401, detail="Unauthorized")
    return {"identity": user["id"], "permissions": user.get("permissions", [])}
```

The authenticator extracts parameters by name (e.g., `authorization`, headers, cookies) and must return an object satisfying `MinimalUser`, a `MinimalUserDict`, a string identity, or an ASGI-compatible user mapping [libs/sdk-py/langgraph_sdk/auth/types.py:151-217](). If validation fails, raising `Auth.exceptions.HTTPException` with status `401` terminates the request [libs/sdk-py/langgraph_sdk/auth/__init__.py:53-55]().

Sources: [libs/sdk-py/langgraph_sdk/auth/__init__.py:13-107](), [libs/sdk-py/langgraph_sdk/auth/types.py:151-217]()

---

## 2. Authorization System (`@auth.on` and Handler Precedence)

Authorization is handled through the `on` attribute of the `Auth` instance, which provides an `_On` routing builder [libs/sdk-py/langgraph_sdk/auth/__init__.py:130-143](). Handlers are categorized into three levels of specificity:
1. **Global Handlers**: Registered directly on `@auth.on`, catching any request without a more specific match [libs/sdk-py/langgraph_sdk/auth/__init__.py:157-160]().
2. **Resource-Level Handlers**: Registered on `@auth.on.<resource>` (e.g., `@auth.on.threads`), catching all actions on that resource [libs/sdk-py/langgraph_sdk/auth/__init__.py:166-170]().
3. **Resource and Action Handlers**: Registered on `@auth.on.<resource>.<action>` (e.g., `@auth.on.threads.delete`), providing fine-grained access control [libs/sdk-py/langgraph_sdk/auth/__init__.py:175-179]().

### Request Processing and Handler Precedence Flow

Title: "Auth Request Processing and Handler Precedence Flow"
```mermaid
flowchart TD
    Req["IncomingHTTPRequest"] --> AuthCheck["Auth._authenticate_handler(authorization)"]
    AuthCheck -->|"HTTPException(401)"| Err401["Return401Unauthorized"]
    AuthCheck -->|"Returns BaseUser"| Match["ResolveHandlerByPrecedence"]
    Match -->|"1. Specific Action"| Act["_handlers[(resource, action)]"]
    Match -->|"2. Resource Wildcard"| Res["_handlers[(resource, '*')]"]
    Match -->|"3. Global Fallback"| Glob["_global_handlers"]
    Match -->|"4. Unhandled"| Accept["AcceptByDefault"]
    Act & Res & Glob -->|"Returns False"| Err403["Return403Forbidden"]
    Act & Res & Glob -->|"Returns None/True"| Success["RequestAccepted"]
    Act & Res & Glob -->|"Returns FilterType"| Filter["ApplyFilterTypeToQuery"]
```
Sources: [libs/sdk-py/langgraph_sdk/auth/__init__.py:96-107](), [libs/sdk-py/langgraph_sdk/auth/__init__.py:130-182]()

---

## 3. AuthContext, FilterType, and User Protocols

Authorization handlers receive an `AuthContext` instance (`ctx`) and the operation payload (`value`) [libs/sdk-py/langgraph_sdk/auth/__init__.py:140-143]().

### `AuthContext` and Handler Return Options
- `ctx.user`: The authenticated user object conforming to `BaseUser` [libs/sdk-py/langgraph_sdk/auth/types.py:182-217]().
- `ctx.permissions`: Sequence of permission strings associated with the user.
- **Handler Results (`HandlerResult`)**:
  - `None` or `True`: Permit the operation [libs/sdk-py/langgraph_sdk/auth/types.py:138-143]().
  - `False`: Deny the operation, yielding a `403 Forbidden` response [libs/sdk-py/langgraph_sdk/auth/types.py:138-143]().
  - `FilterType`: Restricts database search queries dynamically [libs/sdk-py/langgraph_sdk/auth/types.py:58-66]().

### `FilterType` Query Operators
```python
# Exact match shorthand or explicit operator
filter_exact = {"owner": "user-123"}
filter_explicit = {"owner": {"$eq": "user-123"}}

# Contains operator (membership or subset containment)
filter_contains = {"participants": {"$contains": "user-123"}}
```

### Authorization Routing & Code Entities
Title: "Authorization Routing Code Mapping"
```mermaid
graph TD
    UserRequest["Incoming API Request"] --> AuthClass["Auth class (libs/sdk-py/langgraph_sdk/auth/__init__.py)"]
    AuthClass --> OnAttr["_On routing builder (Auth.on)"]
    OnAttr --> HandlersDict["_handlers & _global_handlers dict lookup"]
    HandlersDict --> ResHandler["Resource specific handler (e.g. @auth.on.threads.create)"]
    HandlersDict --> GlobHandler["Global fallback handler (@auth.on)"]
```
Sources: [libs/sdk-py/langgraph_sdk/auth/__init__.py:13-143](), [libs/sdk-py/langgraph_sdk/auth/types.py:58-143](), [libs/sdk-py/langgraph_sdk/auth/types.py:182-217]()

---

## 4. SDK Errors and HTTP Exception Handling

When server-side auth fails or HTTP requests encounter status errors, the Python SDK maps responses to typed exceptions defined in `langgraph_sdk.errors` [libs/sdk-py/langgraph_sdk/errors.py:1-211]().

### Server-Side Exceptions
- `Auth.exceptions.HTTPException`: Raised within auth handlers to customize status codes (default `401`), detail messages, and headers [libs/sdk-py/langgraph_sdk/auth/exceptions.py:9-57]().

### Client-Side Mapped Exceptions (`APIStatusError`)
| Status Code | Exception Class | Purpose |
|---|---|---|
| `400` | `BadRequestError` | Malformed request parameters |
| `401` | `AuthenticationError` | Missing or invalid credentials |
| `403` | `PermissionDeniedError` | Authorized user lacks required action permissions |
| `404` | `NotFoundError` | Resource or thread not found |
| `409` | `ConflictError` | Concurrency or state collision |
| `422` | `UnprocessableEntityError` | Schema validation error |
| `429` | `RateLimitError` | Throttling limits exceeded |
| `5xx` | `InternalServerError` | Server-side execution failure |

Sources: [libs/sdk-py/langgraph_sdk/auth/exceptions.py:9-57](), [libs/sdk-py/langgraph_sdk/errors.py:1-211]()

---

## 5. Priority API (`Priority`)

Introduced as a beta feature in recent SDK versions, the `Priority` class manages run scheduling priorities and fairness groups [libs/sdk-py/langgraph_sdk/__init__.py:5-6](), [libs/sdk-py/langgraph_sdk/priority/__init__.py:62-110]().

```python
from langgraph_sdk import Priority, PriorityContext, PrioritySettings

priority = Priority()

@priority.assign
async def assign(ctx: PriorityContext) -> PrioritySettings | None:
    return {
        "priority": -3 if "premium" in ctx.permissions else 0,
        "fairness_group": ctx.user["org_id"],
    }
```

When a run initiates on a thread lacking settings, the server evaluates the registered `@priority.assign` handler, persisting `PrioritySettings` (`priority` integer between -5 and 5) for subsequent scheduling decisions [libs/sdk-py/langgraph_sdk/priority/__init__.py:88-93](), [libs/sdk-py/langgraph_sdk/priority/types.py:48-69]().

### Priority Assignment Code Mapping
Title: "Priority Assignment Architecture"
```mermaid
graph TD
    RunInit["Run Initialization on Thread"] --> CheckSettings["Check Existing Thread PrioritySettings"]
    CheckSettings -->|"No Settings Found"| PriorityClass["Priority class (libs/sdk-py/langgraph_sdk/priority/__init__.py)"]
    PriorityClass --> AssignHandler["@priority.assign handler function"]
    AssignHandler --> PassContext["PriorityContext (libs/sdk-py/langgraph_sdk/priority/types.py)"]
    PassContext --> ReturnSettings["Returns PrioritySettings"]
    ReturnSettings --> Persist["Store settings on thread for future runs"]
```
Sources: [libs/sdk-py/langgraph_sdk/__init__.py:5-6](), [libs/sdk-py/langgraph_sdk/priority/__init__.py:62-155](), [libs/sdk-py/langgraph_sdk/priority/types.py:17-69]()

---

## 6. Encryption API for At-Rest Security

The `Encryption` class provides custom at-rest encryption hooks for opaque binary blobs (such as serialized checkpoints) and structured JSON payloads (such as state values and metadata) [libs/sdk-py/langgraph_sdk/encryption/__init__.py:1-220]().

### Encryption Data Flow and Component Architecture

Title: "Encryption Architecture and Handler Flow"
```mermaid
flowchart TD
    Data["RawDataBytesOrJSON"] --> EncStore["StoreOrCheckpointerSave"]
    EncStore --> EncHandler["Encryption.encrypt handlers\n(blob or json)"]
    EncHandler --> EncContext["EncryptionContext\n(model, field, metadata)"]
    EncContext --> Cipher["CipherProtocolImplementation\n(User Defined)"]
    Cipher --> EncryptedStorage["DatabaseAtRestStorage"]
    EncryptedStorage --> DecRetrieve["FetchFromStorage"]
    DecRetrieve --> DecHandler["Encryption.decrypt handlers\n(blob or json)"]
    DecHandler --> DecResult["DecryptResult\n(plaintext, replacement)"]
    DecResult --> AppRuntime["ApplicationMemoryState"]
```
Sources: [libs/sdk-py/langgraph_sdk/encryption/__init__.py:1-220](), [libs/sdk-py/langgraph_sdk/encryption/types.py:1-43]()

### Validation and Decorators
- **Decorators**: `@encryption.encrypt.blob`, `@encryption.decrypt.blob`, `@encryption.encrypt.json`, `@encryption.decrypt.json` [libs/sdk-py/langgraph_sdk/encryption/__init__.py:80-206]().
- **Signatures**: Handlers must be async and accept precisely two arguments: `(ctx: EncryptionContext, data)` [libs/sdk-py/tests/test_encryption.py:86-104]().
- **Duplicates**: Registering duplicate handlers for the same category raises `DuplicateHandlerError` [libs/sdk-py/tests/test_encryption.py:41-85]().

Sources: [libs/sdk-py/langgraph_sdk/encryption/__init__.py:1-220](), [libs/sdk-py/tests/test_encryption.py:1-104]()

---

# Page: Data Models and Schemas

# Data Models and Schemas

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [libs/sdk-py/langgraph_sdk/__init__.py](libs/sdk-py/langgraph_sdk/__init__.py)
- [libs/sdk-py/langgraph_sdk/auth/__init__.py](libs/sdk-py/langgraph_sdk/auth/__init__.py)
- [libs/sdk-py/langgraph_sdk/auth/exceptions.py](libs/sdk-py/langgraph_sdk/auth/exceptions.py)
- [libs/sdk-py/langgraph_sdk/auth/types.py](libs/sdk-py/langgraph_sdk/auth/types.py)
- [libs/sdk-py/langgraph_sdk/client.py](libs/sdk-py/langgraph_sdk/client.py)
- [libs/sdk-py/langgraph_sdk/schema.py](libs/sdk-py/langgraph_sdk/schema.py)
- [libs/sdk-py/pyproject.toml](libs/sdk-py/pyproject.toml)
- [libs/sdk-py/tests/test_auth.py](libs/sdk-py/tests/test_auth.py)

</details>



This document describes the data models and type definitions in the LangGraph SDK's schema and auth modules. These types define the contract between client and server, providing structured representations of resources (Assistants, Threads, Runs, Crons), execution state, requests/responses, streaming events, and security access controls.

---

## Overview

The schema module serves as the single source of truth for all data structures exchanged between the LangGraph SDK client and the LangGraph API server [libs/sdk-py/langgraph_sdk/schema.py:1-2](). It defines:

- **Resource types**: Persistent entities like `Assistant`, `Thread`, `Run`, `Cron` [libs/sdk-py/langgraph_sdk/schema.py:208-237]()
- **State types**: Execution state representations like `ThreadState`, `Checkpoint` [libs/sdk-py/langgraph_sdk/schema.py:208-219]()
- **Streaming types**: Real-time event representations and modes [libs/sdk-py/langgraph_sdk/schema.py:43-72]()
- **Type aliases**: Constrained values like `RunStatus`, `StreamMode`, `MultitaskStrategy`, `PruneStrategy`, `BulkCancelRunsStatus`, `Durability` [libs/sdk-py/langgraph_sdk/schema.py:23-149]()

All types are defined using Python's `TypedDict`, `NamedTuple`, or type literals, providing static type checking while maintaining JSON serialization compatibility [libs/sdk-py/pyproject.toml:14-20]().

Sources: [libs/sdk-py/langgraph_sdk/schema.py:1-21](), [libs/sdk-py/pyproject.toml:14-20]()

---

## Type System Architecture

### Natural Language to Code Entity Mapping: Core Resources
This diagram maps abstract system concepts to their specific `TypedDict` or `Literal` implementations in the codebase.

#### Core Resources Mapping Diagram
```mermaid
graph TB
    subgraph "Natural Language Concepts"
        [Concept_Agent] ["Agent Definition"]
        [Concept_Conversation] ["Conversation Context"]
        [Concept_Execution] ["Active Execution"]
        [Concept_Schedule] ["Recurring Task"]
        [Concept_Memory] ["Long-term Memory"]
    end

    subgraph "Code Entity Space (langgraph_sdk.schema)"
        [Assistant] ["Assistant (TypedDict)"]
        [Thread] ["Thread (TypedDict)"]
        [Run] ["Run (TypedDict)"]
        [Cron] ["Cron (TypedDict)"]
        [Item] ["Item (TypedDict)"]
    end

    [Concept_Agent] --> [Assistant]
    [Concept_Conversation] --> [Thread]
    [Concept_Execution] --> [Run]
    [Concept_Schedule] --> [Cron]
    [Concept_Memory] --> [Item]
```
Sources: [libs/sdk-py/langgraph_sdk/schema.py:208-237]()

### Natural Language to Code Entity Mapping: Streaming Protocol
This diagram maps real-time execution concepts to the protocol event channels and wire methods utilized by the streaming system.

#### Streaming Protocol Mapping Diagram
```mermaid
graph TB
    subgraph "Natural Language Concepts"
        [Concept_Lifecycle] ["Execution Lifecycle"]
        [Concept_State] ["State Snapshot"]
        [Concept_Delta] ["Incremental Updates"]
        [Concept_Generation] ["Model Generation"]
        [Concept_Tool] ["Tool Invocation"]
    end

    subgraph "Code Entity Space (Protocol Channels)"
        [Method_Lifecycle] ["lifecycle (Event Method)"]
        [Method_Values] ["values (Event Method)"]
        [Method_Updates] ["updates (Event Method)"]
        [Method_Messages] ["messages (Event Method)"]
        [Method_Tools] ["tools (Event Method)"]
    end

    [Concept_Lifecycle] --> [Method_Lifecycle]
    [Concept_State] --> [Method_Values]
    [Concept_Delta] --> [Method_Updates]
    [Concept_Generation] --> [Method_Messages]
    [Concept_Tool] --> [Method_Tools]
```
Sources: [libs/sdk-py/langgraph_sdk/schema.py:43-72]()

### Internal Data Flow
The following diagram illustrates how core data structures relate to one another during graph execution.

#### Data Structure Relationships Diagram
```mermaid
graph TB
    subgraph "Core Resources"
        [Assistant] ["Assistant (TypedDict)"]
        [Thread] ["Thread (TypedDict)"]
        [Run] ["Run (TypedDict)"]
        [Cron] ["Cron (TypedDict)"]
    end
    
    subgraph "Execution State"
        [ThreadState] ["ThreadState (TypedDict)"]
        [ThreadTask] ["ThreadTask (TypedDict)"]
        [Checkpoint] ["Checkpoint (TypedDict)"]
        [Interrupt] ["Interrupt (TypedDict)"]
    end
    
    subgraph "Store Models"
        [Item] ["Item (TypedDict)"]
        [SearchItem] ["SearchItem (TypedDict)"]
    end
    
    subgraph "Streaming"
        [StreamPart] ["StreamPart (NamedTuple)"]
        [StreamMode] ["StreamMode (Literal)"]
    end
    
    [Thread] -->|contains| [ThreadState]
    [Thread] -->|contains| [Interrupt]
    [ThreadState] -->|contains| [ThreadTask]
    [ThreadState] -->|contains| [Checkpoint]
    
    [Run] -->|uses| [RunStatus] ["RunStatus (Literal)"]
    [Thread] -->|uses| [ThreadStatus] ["ThreadStatus (Literal)"]
    [Run] -->|uses| [MultitaskStrategy] ["MultitaskStrategy (Literal)"]
    
    [SearchItem] -.->|extends| [Item]
```
Sources: [libs/sdk-py/langgraph_sdk/schema.py:23-235]()

---

## Core Resource Models

### Assistant
The `Assistant` type represents a versioned configuration for a graph. It encapsulates the graph to execute, runtime configuration, static context, and metadata [libs/sdk-py/langgraph_sdk/schema.py:185-206]().

Sources: [libs/sdk-py/langgraph_sdk/schema.py:185-206]()

### Thread
The `Thread` type represents a conversation or execution context. It maintains current status, execution values, and active interrupts [libs/sdk-py/langgraph_sdk/schema.py:34-41]().

Sources: [libs/sdk-py/langgraph_sdk/schema.py:20-41]()

### Run
The `Run` type represents a single execution of a graph on a thread. It tracks execution status via `RunStatus` and defines behavior for concurrent executions via `MultitaskStrategy` [libs/sdk-py/langgraph_sdk/schema.py:23-32](), [libs/sdk-py/langgraph_sdk/schema.py:81-88]().

Sources: [libs/sdk-py/langgraph_sdk/schema.py:23-32](), [libs/sdk-py/langgraph_sdk/schema.py:81-88]()

### Cron
The `Cron` type represents a scheduled task that creates runs at specified intervals, defined by a schedule expression and execution state [libs/sdk-py/langgraph_sdk/schema.py:166-174]().

Sources: [libs/sdk-py/langgraph_sdk/schema.py:166-174]()

---

## State and Execution Models

### ThreadState
The `ThreadState` type represents a snapshot of graph execution state at a specific point in time, detailing current values, pending node routing in `next`, associated checkpoints, and scheduled tasks [libs/sdk-py/langgraph_sdk/schema.py:208-219]().

Sources: [libs/sdk-py/langgraph_sdk/schema.py:208-219]()

### Checkpoint
Represents a specific point in the execution process, primarily used for persistence and time travel, storing `thread_id`, `checkpoint_ns`, `checkpoint_id`, and `checkpoint_map` [libs/sdk-py/langgraph_sdk/schema.py:208-219]().

Sources: [libs/sdk-py/langgraph_sdk/schema.py:208-219]()

---

## Authentication and Authorization Models

The authentication subsystem defines specialized schemas for users, handlers, and security filters under `langgraph_sdk.auth.types` [libs/sdk-py/langgraph_sdk/auth/types.py:1-9]().

### MinimalUserDict
The dictionary representation of an authenticated user entity within the system, requiring an `identity` and optionally supporting `display_name`, `is_authenticated`, and `permissions` [libs/sdk-py/langgraph_sdk/auth/types.py:164-179]().

Sources: [libs/sdk-py/langgraph_sdk/auth/types.py:164-179]()

### FilterType
Defines data structures for enforcing data isolation or multi-tenancy constraints via authorization filters using exact matches (`$eq`) and containment operators (`$contains`) [libs/sdk-py/langgraph_sdk/auth/types.py:58-109]().

Sources: [libs/sdk-py/langgraph_sdk/auth/types.py:58-109]()

---

## Streaming Models

### StreamPart
The `StreamPart` type represents a parsed single Server-Sent Event (SSE) packet received from a streaming run execution, consisting of an `event` name and arbitrary `data` [libs/sdk-py/langgraph_sdk/schema.py:51-72]().

Sources: [libs/sdk-py/langgraph_sdk/schema.py:51-72]()

### StreamMode
The `StreamMode` literal type defines available streaming granularities and subscription capabilities such as `"values"`, `"updates"`, `"messages"`, `"events"`, `"checkpoints"`, `"tasks"`, and `"debug"` [libs/sdk-py/langgraph_sdk/schema.py:51-72]().

Sources: [libs/sdk-py/langgraph_sdk/schema.py:51-72]()

---

## Summary of Schema Types

| Category | Key Types |
|----------|-----------|
| **Resources** | `Assistant`, `Thread`, `Run`, `Cron` [libs/sdk-py/langgraph_sdk/schema.py:208-237]() |
| **State** | `ThreadState`, `Checkpoint`, `ThreadTask`, `Interrupt` [libs/sdk-py/langgraph_sdk/schema.py:208-219]() |
| **Store** | `Item`, `SearchItem`, `ListNamespaceResponse` |
| **Streaming** | `StreamPart`, `StreamMode`, `ThreadStreamMode` [libs/sdk-py/langgraph_sdk/schema.py:43-72]() |
| **Security / Auth** | `MinimalUserDict`, `FilterType`, `AuthContext` [libs/sdk-py/langgraph_sdk/auth/types.py:58-179]() |
| **Literals** | `RunStatus`, `ThreadStatus`, `MultitaskStrategy`, `Durability` [libs/sdk-py/langgraph_sdk/schema.py:23-108]() |

Sources: [libs/sdk-py/langgraph_sdk/schema.py:1-235](), [libs/sdk-py/langgraph_sdk/auth/types.py:21-180]()

---

# Page: RemoteGraph

# RemoteGraph

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [libs/langgraph/langgraph/constants.py](libs/langgraph/langgraph/constants.py)
- [libs/langgraph/langgraph/errors.py](libs/langgraph/langgraph/errors.py)
- [libs/langgraph/langgraph/pregel/_remote_run_stream.py](libs/langgraph/langgraph/pregel/_remote_run_stream.py)
- [libs/langgraph/langgraph/pregel/debug.py](libs/langgraph/langgraph/pregel/debug.py)
- [libs/langgraph/langgraph/pregel/protocol.py](libs/langgraph/langgraph/pregel/protocol.py)
- [libs/langgraph/langgraph/pregel/remote.py](libs/langgraph/langgraph/pregel/remote.py)
- [libs/langgraph/langgraph/pregel/types.py](libs/langgraph/langgraph/pregel/types.py)
- [libs/langgraph/tests/test_remote_graph.py](libs/langgraph/tests/test_remote_graph.py)
- [libs/langgraph/tests/test_remote_graph_v3.py](libs/langgraph/tests/test_remote_graph_v3.py)
- [libs/sdk-py/tests/integration/test_remote_graph_v3.py](libs/sdk-py/tests/integration/test_remote_graph_v3.py)

</details>



## Purpose and Scope
`RemoteGraph` is a client implementation for calling remote LangGraph APIs conforming to the LangGraph Server API specification (such as LangSmith Deployments or self-hosted LangGraph servers). It implements the `PregelProtocol` interface [libs/langgraph/langgraph/pregel/protocol.py:25-216]() and behaves identically to a local `Graph` [libs/langgraph/langgraph/pregel/remote.py:120-129](), allowing remote graphs to be used seamlessly as nodes within another graph [libs/langgraph/langgraph/pregel/remote.py:161-164]().

Sources: [libs/langgraph/langgraph/pregel/remote.py:120-164](), [libs/langgraph/langgraph/pregel/protocol.py:25-216]()

---

## Class Structure and Protocol Implementation

The `RemoteGraph` class inherits from `PregelProtocol` [libs/langgraph/langgraph/pregel/remote.py:120]() and bridges local execution with remote deployment endpoints using the `langgraph_sdk` client libraries [libs/langgraph/langgraph/pregel/remote.py:26-31]().

### Entity Relationship Diagram
```mermaid
graph TB
    subgraph "Core_Protocols"
        PP["PregelProtocol"]
    end

    subgraph "Remote_Execution"
        RG["RemoteGraph"]
        RE["RemoteException"]
        RGS["_RemoteGraphRunStream"]
        ARGS["_AsyncRemoteGraphRunStream"]
    end

    subgraph "SDK_Clients"
        LGC["LangGraphClient"]
        SLGC["SyncLangGraphClient"]
        STS["SyncThreadStream"]
    end
    
    PP -->|implements| RG
    RG -->|uses| LGC
    RG -->|uses| SLGC
    RG -->|creates| RGS
    RG -->|creates| ARGS
    RGS -->|wraps| STS
    
    RG -->|"get_graph()"| GetGraph["AssistantsClient.get_graph()"]
    RG -->|"get_state()"| GetState["ThreadsClient.get_state()"]
    RG -->|"stream_events(version='v3')"| RunStream["RunsClient.threads.stream()"]
    
    LGC --> GetGraph
    LGC --> GetState
```
Sources: [libs/langgraph/langgraph/pregel/remote.py:26-31](), [libs/langgraph/langgraph/pregel/remote.py:59-73](), [libs/langgraph/langgraph/pregel/remote.py:120-180](), [libs/langgraph/langgraph/pregel/protocol.py:25-45]()

---

## Initialization and Configuration

The `RemoteGraph` constructor [libs/langgraph/langgraph/pregel/remote.py:134-181]() accepts either explicit client instances or connection parameters (`url`, `api_key`, `headers`) to initialize underlying async and sync SDK clients [libs/langgraph/langgraph/pregel/remote.py:148-181]().

### Constructor Parameters

| Parameter | Type | Description |
|-----------|------|-------------|
| `assistant_id` | `str` | The assistant ID or graph name of the remote graph [libs/langgraph/langgraph/pregel/remote.py:136]() |
| `url` | `str \| None` | The URL of the remote API server [libs/langgraph/langgraph/pregel/remote.py:139]() |
| `api_key` | `str \| None` | Authentication API key read from environment if omitted [libs/langgraph/langgraph/pregel/remote.py:140]() |
| `headers` | `dict[str, str] \| None` | Additional HTTP headers [libs/langgraph/langgraph/pregel/remote.py:141]() |
| `client` | `LangGraphClient \| None` | Pre-configured async client [libs/langgraph/langgraph/pregel/remote.py:142]() |
| `sync_client` | `SyncLangGraphClient \| None` | Pre-configured sync client [libs/langgraph/langgraph/pregel/remote.py:143]() |
| `config` | `RunnableConfig \| None` | Default configuration [libs/langgraph/langgraph/pregel/remote.py:144]() |
| `name` | `str \| None` | Human-readable name (defaults to `assistant_id`) [libs/langgraph/langgraph/pregel/remote.py:145]() |
| `distributed_tracing` | `bool` | Enable LangSmith distributed tracing headers [libs/langgraph/langgraph/pregel/remote.py:146]() |

Sources: [libs/langgraph/langgraph/pregel/remote.py:134-181]()

---

## Configuration Sanitization

Before communicating with remote endpoints, `RemoteGraph` sanitizes configuration objects to remove internal pregel tracking states and non-primitive values.

### Configuration Droplist
The constant `_CONF_DROPLIST` [libs/langgraph/langgraph/pregel/remote.py:79-87]() defines keys stripped from `config["configurable"]`:
- `CONFIG_KEY_CHECKPOINT_MAP` [libs/langgraph/langgraph/pregel/remote.py:81]()
- `CONFIG_KEY_CHECKPOINT_ID` [libs/langgraph/langgraph/pregel/remote.py:82]()
- `CONFIG_KEY_CHECKPOINT_NS` [libs/langgraph/langgraph/pregel/remote.py:83]()
- `CONFIG_KEY_TASK_ID` [libs/langgraph/langgraph/pregel/remote.py:84]()
- `CONFIG_KEY_STRICT_RESUME` [libs/langgraph/langgraph/pregel/remote.py:85]()

The `_sanitize_config_value()` helper [libs/langgraph/langgraph/pregel/remote.py:92-111]() ensures that configuration values contain only primitives (`str`, `int`, `float`, `bool`, `UUID`), dictionaries, and lists/tuples.

Sources: [libs/langgraph/langgraph/pregel/remote.py:79-111]()

---

## State Management

`RemoteGraph` provides methods to interact with thread state remotely by mapping SDK state responses into local `StateSnapshot` structures.
- `get_state()` / `aget_state()`: Delegates to thread state inspection methods on the underlying SDK client.
- `update_state()` / `aupdate_state()`: Calls remote thread update endpoints.

Sources: [libs/langgraph/langgraph/pregel/remote.py:120-181](), [libs/langgraph/langgraph/pregel/protocol.py:48-106]()

---

## V3 Streaming via `_RemoteGraphRunStream`

When invoking streaming methods with `version="v3"`, `RemoteGraph` instantiates `_RemoteGraphRunStream` or `_AsyncRemoteGraphRunStream` [libs/langgraph/langgraph/pregel/remote.py:59-62](), [libs/langgraph/langgraph/pregel/_remote_run_stream.py:126-173]().

### Subgraph Execution Data Flow (v3)

```mermaid
sequenceDiagram
    participant LocalNode as LocalGraphNode
    participant RG as RemoteGraph
    participant StreamAdapter as _RemoteGraphRunStream
    participant SDKThread as SyncThreadStream
    participant RemoteServer as RemoteAPIServer

    LocalNode->>RG: "stream_events(input, version='v3')"
    RG->>StreamAdapter: "__init__(sync_client, sdk_thread, input)"
    LocalNode->>StreamAdapter: "__enter__()"
    StreamAdapter->>SDKThread: "__enter__()"
    StreamAdapter->>SDKThread: "run.start(input)"
    SDKThread->>RemoteServer: "POST /threads/{id}/runs/stream"
    RemoteServer-->>SDKThread: "SSE Stream"
    
    LocalNode->>StreamAdapter: "stream.values"
    StreamAdapter->>SDKThread: ".values"
    SDKThread-->>LocalNode: "Decoded Values"
```
Sources: [libs/langgraph/langgraph/pregel/remote.py:59-62](), [libs/langgraph/langgraph/pregel/_remote_run_stream.py:126-173]()

### Key Components in V3 Streaming
- **`_translate_command_input`**: Converts local `Command(resume=...)` payloads into the wire format required by the v3 server [libs/langgraph/langgraph/pregel/_remote_run_stream.py:21-41]().
- **`_ProjectionRegistry`**: Maps standard wire channels (`values`, `messages`, `tool_calls`, `subgraphs`) to SDK typed projections and decodes un-typed channels [libs/langgraph/langgraph/pregel/_remote_run_stream.py:80-125]().
- **`_ChannelProjection`**: Decodes raw event data streams using `DataDecoder` to match local transformer outputs [libs/langgraph/langgraph/pregel/_remote_run_stream.py:44-78]().

Sources: [libs/langgraph/langgraph/pregel/_remote_run_stream.py:21-125]()

---

## Using Remote Graphs as Nodes

Because `RemoteGraph` implements `PregelProtocol` [libs/langgraph/langgraph/pregel/protocol.py:25-216](), it can be added directly into any local `StateGraph` using `graph.add_node()` [libs/langgraph/langgraph/pregel/remote.py:120-129]().

### Integration Behaviors
- **Interrupt Propagation**: Detects remote interruption states and propagates `GraphInterrupt` or handles resume tokens [libs/langgraph/langgraph/pregel/remote.py:58-62]().
- **Parent Command Support**: Translates commands targeting parent scopes [libs/langgraph/langgraph/pregel/remote.py:58]().
- **Distributed Tracing**: Injects trace headers when `distributed_tracing=True` [libs/langgraph/langgraph/pregel/remote.py:146]().

Sources: [libs/langgraph/langgraph/pregel/remote.py:58-62](), [libs/langgraph/langgraph/pregel/remote.py:120-164](), [libs/langgraph/langgraph/pregel/protocol.py:25-216]()

---

# Page: CLI and Deployment

# CLI and Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [libs/cli/README.md](libs/cli/README.md)
- [libs/cli/langgraph_cli/__init__.py](libs/cli/langgraph_cli/__init__.py)
- [libs/cli/langgraph_cli/cli.py](libs/cli/langgraph_cli/cli.py)
- [libs/cli/langgraph_cli/config.py](libs/cli/langgraph_cli/config.py)
- [libs/cli/langgraph_cli/deployment_metrics.py](libs/cli/langgraph_cli/deployment_metrics.py)
- [libs/cli/pyproject.toml](libs/cli/pyproject.toml)
- [libs/cli/tests/unit_tests/cli/test_cli.py](libs/cli/tests/unit_tests/cli/test_cli.py)
- [libs/cli/tests/unit_tests/cli/test_deploy_monitoring.py](libs/cli/tests/unit_tests/cli/test_deploy_monitoring.py)
- [libs/cli/tests/unit_tests/conftest.py](libs/cli/tests/unit_tests/conftest.py)
- [libs/cli/tests/unit_tests/deployment_metrics.json](libs/cli/tests/unit_tests/deployment_metrics.json)
- [libs/cli/tests/unit_tests/test_config.py](libs/cli/tests/unit_tests/test_config.py)
- [libs/cli/tests/unit_tests/test_deployment_metrics.py](libs/cli/tests/unit_tests/test_deployment_metrics.py)
- [libs/cli/uv.lock](libs/cli/uv.lock)

</details>



This page provides an overview of the `langgraph-cli` package (`libs/cli/`), which acts as the primary tool for developing, configuring, containerizing, and deploying LangGraph applications [libs/cli/pyproject.toml:5-8](). The CLI bridges local development environments with production backends, offering tools for local hot-reloading, Docker image generation, and remote deployment.

- For detailed documentation of each command, see [CLI Commands](#6.1).
- For schema and configuration options, see [Configuration System (langgraph.json)](#6.2).
- For containerization details, see [Docker Image Generation](#6.3).
- For local execution and orchestration, see [Local Development Server and Multi-Service Orchestration](#6.4).
- For test and integration projects, see [CLI Example Projects](#6.5).
- For remote deployment workflows, see [Remote Deployment and Host Backend](#6.6).

---

## Architectural Position

The CLI tool reads application configurations, validates dependencies, and coordinates execution either locally via `langgraph dev` or containerized via `langgraph up` [libs/cli/langgraph_cli/cli.py:17-21]().

Title: "CLI System Architecture"
```mermaid
graph TD
    user["Developer"]
    cfg["langgraph.json"]
    cli["langgraph_cli.cli:cli"]
    validator["langgraph_cli.config:validate_config"]
    docker_gen["langgraph_cli.docker:build_docker_image"]
    runner["langgraph_cli.exec:Runner"]
    deploy_mod["langgraph_cli.deploy:deploy"]
    docker["Docker / Docker Compose"]
    inmem["langgraph_api.cli:run_server"]
    backend["Host Backend / LangSmith"]

    user -->|"writes"| cfg
    user -->|"runs commands"| cli
    cli -->|"reads & validates"| validator
    validator -->|"validated Config"| docker_gen
    cli -->|"deploy command"| deploy_mod
    deploy_mod -->|"API requests"| backend
    docker_gen -->|"Docker API"| docker
    cli -->|"up command"| runner
    runner -->|"subp_exec"| docker
    cli -->|"dev command"| inmem
```
Sources: [libs/cli/langgraph_cli/cli.py:1-23](), [libs/cli/langgraph_cli/config.py:14-23](), [libs/cli/langgraph_cli/exec.py:19-20]()

---

## 6.1. CLI Commands

The `langgraph-cli` package exposes a suite of commands managed through a Click-based group structure defined in `libs/cli/langgraph_cli/cli.py` [libs/cli/langgraph_cli/cli.py:37](). These include tools to scaffold new projects (`new`), run local servers (`dev`, `up`), build images (`build`, `dockerfile`), validate configuration, and ship deployments (`deploy`) [libs/cli/langgraph_cli/cli.py:17-21]().

For detailed documentation of all CLI options, environment variables, and helper utilities, see [CLI Commands](#6.1).

Sources: [libs/cli/langgraph_cli/cli.py:17-21]()

---

## 6.2. Configuration System (`langgraph.json`)

LangGraph deployments rely on a `langgraph.json` configuration file that declares application dependencies, compiled graph pointers, environment variable sources, and Python/Node versions [libs/cli/langgraph_cli/cli.py:41-101](). The configuration system parses and validates these settings using `validate_config()` to guarantee compatibility before builds or container launches [libs/cli/langgraph_cli/config.py:12-22]().

For full schema validation rules, JSON schema generation, and `uv.lock` handling, see [Configuration System (langgraph.json)](#6.2).

Sources: [libs/cli/langgraph_cli/config.py:12-22](), [libs/cli/langgraph_cli/cli.py:41-101]()

---

## 6.3. Docker Image Generation

To prepare applications for containerized execution, the CLI dynamically generates Dockerfiles based on the `langgraph.json` parameters. It handles base image selection (e.g., Debian or Wolfi distributions), dependency injection for PyPI and local packages, and multi-platform build optimizations while stripping unnecessary build tools like `pip` and `setuptools` from final layers [libs/cli/langgraph_cli/config.py:146-194]().

For details on base images, dependency packaging, and multi-platform builds, see [Docker Image Generation](#6.3).

Sources: [libs/cli/langgraph_cli/config.py:146-194]()

---

## 6.4. Local Development Server and Multi-Service Orchestration

For local iteration, `langgraph dev` provides an in-memory development server with automatic hot reloading on file changes [libs/cli/langgraph_cli/cli.py:142](). For production-like multi-service testing, `langgraph up` orchestrates a Docker Compose stack incorporating Redis, Postgres (with pgvector), and the LangGraph API server, with support for custom `docker-compose.yml` extensions [libs/cli/langgraph_cli/cli.py:29-40, 126-141]().

For hot-reload mechanics and multi-service orchestration setups, see [Local Development Server and Multi-Service Orchestration](#6.4).

Sources: [libs/cli/langgraph_cli/cli.py:29-40, 142](), [libs/cli/tests/unit_tests/cli/test_cli.py:84-172]()

---

## 6.5. CLI Example Projects

The repository includes several example projects under test suites and integration CI (`examples/`, `uv-examples`, `python-monorepo-example`) that verify CLI behavior across diverse workspace layouts, monorepo structures, and prerelease dependency fixtures [libs/cli/tests/unit_tests/test_config.py:35-135]().

For documentation on example project layouts and fixture requirements, see [CLI Example Projects](#6.5).

Sources: [libs/cli/tests/unit_tests/test_config.py:35-135]()

---

## 6.6. Remote Deployment and Host Backend

The `langgraph deploy` command communicates with remote host backends (such as LangSmith) to package applications, upload archives, track deployment progress, and manage remote instances [libs/cli/langgraph_cli/cli.py:17](). It also provides monitoring metrics utilities via `compact_deployment_metrics` to summarize runtime statistics [libs/cli/langgraph_cli/deployment_metrics.py:35-43]().

For backend API interactions, progress tracking, deployment metrics, and deployment utilities, see [Remote Deployment and Host Backend](#6.6).

Sources: [libs/cli/langgraph_cli/cli.py:17](), [libs/cli/langgraph_cli/deployment_metrics.py:35-43]()

---

# Page: CLI Commands

# CLI Commands

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/tutorials/sql-agent.ipynb](examples/tutorials/sql-agent.ipynb)
- [examples/tutorials/tnt-llm/tnt-llm.ipynb](examples/tutorials/tnt-llm/tnt-llm.ipynb)
- [libs/cli/examples/graphs/storm.py](libs/cli/examples/graphs/storm.py)
- [libs/cli/langgraph_cli/__init__.py](libs/cli/langgraph_cli/__init__.py)
- [libs/cli/langgraph_cli/_ignore.py](libs/cli/langgraph_cli/_ignore.py)
- [libs/cli/langgraph_cli/analytics.py](libs/cli/langgraph_cli/analytics.py)
- [libs/cli/langgraph_cli/archive.py](libs/cli/langgraph_cli/archive.py)
- [libs/cli/langgraph_cli/cli.py](libs/cli/langgraph_cli/cli.py)
- [libs/cli/langgraph_cli/config.py](libs/cli/langgraph_cli/config.py)
- [libs/cli/langgraph_cli/constants.py](libs/cli/langgraph_cli/constants.py)
- [libs/cli/langgraph_cli/exec.py](libs/cli/langgraph_cli/exec.py)
- [libs/cli/langgraph_cli/image_reference.py](libs/cli/langgraph_cli/image_reference.py)
- [libs/cli/langgraph_cli/templates.py](libs/cli/langgraph_cli/templates.py)
- [libs/cli/langgraph_cli/version.py](libs/cli/langgraph_cli/version.py)
- [libs/cli/pyproject.toml](libs/cli/pyproject.toml)
- [libs/cli/tests/unit_tests/cli/test_cli.py](libs/cli/tests/unit_tests/cli/test_cli.py)
- [libs/cli/tests/unit_tests/cli/test_templates.py](libs/cli/tests/unit_tests/cli/test_templates.py)
- [libs/cli/tests/unit_tests/test_archive.py](libs/cli/tests/unit_tests/test_archive.py)
- [libs/cli/tests/unit_tests/test_config.py](libs/cli/tests/unit_tests/test_config.py)
- [libs/cli/tests/unit_tests/test_exec.py](libs/cli/tests/unit_tests/test_exec.py)
- [libs/cli/tests/unit_tests/test_image_reference.py](libs/cli/tests/unit_tests/test_image_reference.py)
- [libs/cli/uv.lock](libs/cli/uv.lock)

</details>



This page documents all commands provided by the `langgraph-cli` package, covering their options, arguments, internal implementations, data flow, key functions, and helper subsystems (`analytics`, `archive`, `exec`, `progress`). The CLI is the primary interface for running, building, scaffolding, and deploying LangGraph applications.

For the `langgraph.json` configuration format consumed by these commands, see page [6.2](). For how Docker images and Dockerfiles are generated from configuration, see page [6.3](). For local multi-service orchestration via Docker Compose, see page [6.4](). For CLI integration test fixtures and examples, see page [6.5](). For remote deployment backends, see page [6.6]().

---

## Overview and Architecture

The `langgraph` CLI is installed as an entry point script from the `langgraph-cli` package [libs/cli/pyproject.toml:36-37](). It is implemented as a Click command group defined in `langgraph_cli.cli:cli` [libs/cli/langgraph_cli/cli.py:37](). The CLI utilizes `click.Group` with a custom `NestedHelpGroup` class to format nested subcommands in top-level help output [libs/cli/langgraph_cli/cli.py:185-210]().

The CLI supports the following core commands:

| Command | Purpose | Code Symbol / Implementation |
|---|---|---|
| `langgraph new` | Scaffold a new project from a template | `langgraph_cli.templates:create_new` [libs/cli/langgraph_cli/templates.py:128-134]() |
| `langgraph dev` | Run API server locally with hot reloading (no Docker) | `langgraph_api.cli:run_server` [libs/cli/pyproject.toml:24-28]() |
| `langgraph up` | Launch full Docker Compose stack | `langgraph_cli.cli:prepare_args_and_stdin` [libs/cli/tests/unit_tests/cli/test_cli.py:55-174]() |
| `langgraph build` | Build a Docker image for deployment | `langgraph_cli.docker:build_docker_image` [libs/cli/langgraph_cli/docker.py]() |
| `langgraph dockerfile` | Write a Dockerfile (and compose config) to disk | `langgraph_cli.config:config_to_docker` [libs/cli/tests/unit_tests/test_config.py:12-23]() |
| `langgraph deploy` | Deploy project to LangGraph Cloud / Host Backend | `langgraph_cli.deploy:deploy` [libs/cli/langgraph_cli/deploy.py]() |

**Installation Extras:**
- `pip install langgraph-cli`: Installs standard CLI functionality for `up`, `build`, `dockerfile`, `new`, and `deploy`.
- `pip install "langgraph-cli[inmem]"`: Also installs `langgraph-api` and `langgraph-runtime-inmem` to support `langgraph dev` [libs/cli/pyproject.toml:24-28]().

Sources: [libs/cli/pyproject.toml:24-37](), [libs/cli/langgraph_cli/cli.py:37](), [libs/cli/langgraph_cli/cli.py:185-210](), [libs/cli/langgraph_cli/templates.py:128-134]()

---

## Command Dispatch and Execution Flow

The following diagram bridges the natural language concepts of CLI commands to their concrete Python functions and classes in the codebase.

### CLI Command to Code Mapping

```mermaid
graph TD
    CLI["langgraph (Click Group) \n [libs/cli/langgraph_cli/cli.py:37]"]
    
    CLI --> NewCmd["new \n [create_new()]"]
    CLI --> DevCmd["dev \n [run_server()]"]
    CLI --> UpCmd["up \n [prepare_args_and_stdin()]"]
    CLI --> BuildCmd["build \n [build_docker_image()]"]
    CLI --> DfCmd["dockerfile \n [config_to_docker()]"]
    CLI --> DeployCmd["deploy \n [deploy()]"]

    UpCmd --> DockerCompose["Docker Compose Stack \n [libs/cli/tests/unit_tests/cli/test_cli.py:84-133]"]
    BuildCmd --> DockerEngine["Docker Build Engine \n [langgraph_cli.docker]"]
    DeployCmd --> HostClient["HostBackendClient \n [libs/cli/langgraph_cli/host_backend.py]"]
    DevCmd --> InMemApi["langgraph-api server \n [langgraph_api.cli]"]

    subgraph "Helper Subsystems"
        Analytics["Analytics Logger \n [langgraph_cli.analytics:log_command]"]
        Archive["Archive / Tarball Builder \n [langgraph_cli.archive]"]
        Exec["Subprocess Runner \n [langgraph_cli.exec:subp_exec]"]
    end

    DeployCmd --> Archive
    CLI --> Analytics
    UpCmd --> Exec
```

Sources: [libs/cli/pyproject.toml:36-37](), [libs/cli/langgraph_cli/cli.py:37](), [libs/cli/langgraph_cli/analytics.py:86-105](), [libs/cli/tests/unit_tests/cli/test_cli.py:84-133]()

---

## Detailed Command Reference

### `langgraph new`
Scaffolds a new project directory from a predefined template.
- **Syntax:** `langgraph new [PATH] [--template TEMPLATE]`
- **Implementation:** Invokes `create_new()` from `langgraph_cli.templates` [libs/cli/langgraph_cli/templates.py:128-134](). It prompts the user for template selection if `--template` is omitted or displays template options using `TEMPLATE_HELP_STRING` [libs/cli/langgraph_cli/templates.py:37-40]().

### `langgraph dev`
Runs the LangGraph API server in-process without Docker containers, featuring hot reloading.
- **Syntax:** `langgraph dev [--config CONFIG] [--port PORT] [--watch]`
- **Behavior:**
  1. Validates the configuration file.
  2. Rejects JavaScript graphs if `node_version` is specified since the in-memory python server cannot execute JS graphs.
  3. Appends the current working directory and local dependencies to `sys.path`.
  4. Dynamically imports and executes `run_server` from `langgraph_api.cli`.

### `langgraph up`
Launches the full production-like container stack via Docker Compose.
- **Syntax:** `langgraph up [--config CONFIG] [--port PORT] [--watch] [--debugger-port PORT] [--postgres-uri URI]`
- **Implementation:**
  1. Parses options, invokes `validate_config()` [libs/cli/langgraph_cli/config.py](), and runs `prepare_args_and_stdin()` [libs/cli/tests/unit_tests/cli/test_cli.py:65-74]().
  2. Configures services for `langgraph-api`, `langgraph-postgres` (with `pgvector`), `langgraph-redis`, and optionally `langgraph-debugger` [libs/cli/tests/unit_tests/cli/test_cli.py:87-123]().
  3. Monitors healthchecks (`pg_isready`, `redis-cli ping`) before exposing the API endpoint [libs/cli/tests/unit_tests/cli/test_cli.py:90-112]().

### `langgraph build`
Builds a Docker image containing the compiled graphs and Python dependencies.
- **Syntax:** `langgraph build [--config CONFIG] [--tag TAG]`
- **Implementation:** Invokes `build_docker_image()` from `langgraph_cli.docker`, which handles multi-stage dependency staging, local package embedding, and `uv.lock` translation [libs/cli/uv_lock.py:1-10]().

### `langgraph dockerfile`
Writes the generated Dockerfile and Docker Compose configuration to disk without launching containers.
- **Syntax:** `langgraph dockerfile [--config CONFIG] [--output PATH]`
- **Implementation:** Calls `config_to_docker()` and `config_to_compose()` from `langgraph_cli.config` to serialize build instructions and service definitions [libs/cli/tests/unit_tests/test_config.py:12-23]().

### `langgraph deploy`
Deploys a project package or container image to a remote host backend (e.g., LangGraph Cloud).
- **Syntax:** `langgraph deploy [DEPLOYMENT_NAME] [--config CONFIG] [--api-key KEY]`
- **Implementation:** Managed by `deploy()` in `langgraph_cli.deploy` [libs/cli/langgraph_cli/deploy.py:17](). Resolves existing deployments via `HostBackendClient`, requests temporary push tokens, uploads source archives, or patches container URIs.

Sources: [libs/cli/pyproject.toml:24-28](), [libs/cli/langgraph_cli/templates.py:37-134](), [libs/cli/langgraph_cli/deploy.py:17](), [libs/cli/tests/unit_tests/cli/test_cli.py:55-174]()

---

## Configuration System and Validation (`validate`)

All commands accepting `--config` invoke `validate_config()` from `langgraph_cli.config` [libs/cli/langgraph_cli/config.py](). This enforces strict validation rules:

- **Python Version:** Must be `>=3.11` (defaults to `3.11`) [libs/cli/langgraph_cli/config.py:142-143]().
- **Node Version:** Must be specified as a major version string (e.g., `"20"`, defaults to `"20"`) [libs/cli/langgraph_cli/config.py:18-19]().
- **Image Distro:** Supports `debian` (default) and `wolfi` [libs/cli/langgraph_cli/config.py:145]().
- **Security Check:** If `image_distro` is not `wolfi`, a security warning is emitted via `warn_non_wolfi_distro()` [libs/cli/langgraph_cli/util.py]().
- **Build Command Sanitization:** Inspects build commands against disallowed characters and background execution operators (`&`) via `has_disallowed_build_command_content()` [libs/cli/langgraph_cli/config.py:77-83]().
- **Git Credentials Protection:** Rejects credential-bearing HTTP Git URLs in dependency definitions to prevent credential leakage into Docker image layers [libs/cli/langgraph_cli/config.py:95-110]().

Sources: [libs/cli/langgraph_cli/config.py:18-143](), [libs/cli/langgraph_cli/config.py:77-83]()

---

## CLI Helper Subsystems

### Analytics (`langgraph_cli.analytics`)
The analytics module logs CLI execution events to track usage metrics and command health. It exports `log_command` [libs/cli/langgraph_cli/analytics.py:86-105], which is hooked into command entry execution decorators. The logged data structure (`LogData`) captures OS, Python version, CLI version, command name, and anonymized parameters [libs/cli/langgraph_cli/analytics.py:20-27]().

### Archive (`langgraph_cli.archive`)
The archive subsystem builds compressed tarballs (`.tgz`) of project directories for remote deployments (`langgraph deploy`). It respects ignore patterns defined via `.gitignore` and `.langgraphignore` through `_ignore.py`.

### Execution (`langgraph_cli.exec`)
Provides subprocess execution utilities (`subp_exec`) [libs/cli/langgraph_cli/exec.py:37-45]() and command runners (`Runner`, `CommandRunner`) [libs/cli/langgraph_cli/exec.py:13-35]() used during local Docker Compose orchestration and docker build tasks.

### Progress (`langgraph_cli.progress`)
Implements progress reporting classes to display interactive spinners, step indicators, and status messages during builds, pushes, and remote deployments.

Sources: [libs/cli/langgraph_cli/analytics.py:20-105](), [libs/cli/langgraph_cli/exec.py:13-45]()

---

## Host Backend Integration (`HostBackendClient`)

Remote operations communicate with the LangGraph host backend via `HostBackendClient` defined in `langgraph_cli.host_backend`.

- **Endpoint Resolution:** `ControlPlaneEndpoints.resolve()` automatically determines control plane and dashboard URLs based on `host_url` or `langsmith_endpoint` settings.
- **Authentication & Headers:** Injects `X-Api-Key` and optional `X-Tenant-ID` headers into HTTP requests.
- **Error Handling:** Translates HTTP status errors and network faults into `HostBackendError` exceptions carrying status codes and detail strings.

### Host Backend Call Sequence

```mermaid
sequenceDiagram
    participant CLI as "langgraph deploy"
    participant HBC as "HostBackendClient [langgraph_cli.host_backend]"
    participant API as "Host Backend API [/v2/deployments]"

    CLI->>HBC: "create_deployment() or list_deployments()"
    HBC->>API: "GET /v2/deployments"
    API-->>HBC: "Deployment Resources JSON"
    HBC-->>CLI: "Deployment Metadata"
    
    CLI->>HBC: "request_push_token(deployment_id)"
    HBC->>API: "POST /v2/deployments/{id}/push-token"
    API-->>HBC: "Registry URL & Temporary Token"
    HBC-->>CLI: "Push Credentials"

    CLI->>HBC: "update_deployment(deployment_id, image_uri)"
    HBC->>API: "PATCH /v2/deployments/{id}"
    API-->>HBC: "Updated Status"
    HBC-->>CLI: "Success Response"
```

Sources: [libs/cli/langgraph_cli/deploy.py:17]()

---

# Page: Configuration System (langgraph.json)

# Configuration System (langgraph.json)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [libs/cli/examples/graphs/langgraph.json](libs/cli/examples/graphs/langgraph.json)
- [libs/cli/examples/graphs_reqs_a/langgraph.json](libs/cli/examples/graphs_reqs_a/langgraph.json)
- [libs/cli/examples/graphs_reqs_b/langgraph.json](libs/cli/examples/graphs_reqs_b/langgraph.json)
- [libs/cli/generate_schema.py](libs/cli/generate_schema.py)
- [libs/cli/js-examples/langgraph.json](libs/cli/js-examples/langgraph.json)
- [libs/cli/langgraph_cli/schemas.py](libs/cli/langgraph_cli/schemas.py)
- [libs/cli/langgraph_cli/uv_lock.py](libs/cli/langgraph_cli/uv_lock.py)
- [libs/cli/python-monorepo-example/apps/agent/langgraph.json](libs/cli/python-monorepo-example/apps/agent/langgraph.json)
- [libs/cli/schemas/schema.json](libs/cli/schemas/schema.json)
- [libs/cli/schemas/schema.v0.json](libs/cli/schemas/schema.v0.json)
- [libs/langgraph/tests/example_app/langgraph.json](libs/langgraph/tests/example_app/langgraph.json)

</details>



The `langgraph.json` configuration file is the central control mechanism for LangGraph CLI commands. It declares dependencies, graph definitions, runtime settings, and deployment parameters used by `langgraph build`, `langgraph up`, `langgraph dev`, and `langgraph deploy` to construct Docker images and configure the LangGraph API server.

For information about CLI commands that consume this configuration, see [libs/cli/langgraph_cli/cli.py:41-101](). For information about the Dockerfile generation process, see [libs/cli/langgraph_cli/config.py:151-194]().

---

## Configuration File Structure

The `langgraph.json` file uses a JSON structure with required and optional fields. The configuration is loaded and validated by the `validate_config_file()` and `validate_config()` functions in `libs/cli/langgraph_cli/config.py` [libs/cli/langgraph_cli/config.py:1-23]().

### Required Fields

| Field | Type | Description |
|-------|------|-------------|
| `dependencies` | `array[string]` | Package dependencies. Can be PyPI names (e.g., `"langchain_openai"`) or local paths starting with `"."` (e.g., `"./my_package"`). Required unless `source` is provided [libs/cli/langgraph_cli/cli.py:48-51](). |
| `graphs` | `object` | Mapping from graph ID to graph location. Values are strings in format `"./path/to/file.py:attribute"` or objects with a `path` key [libs/cli/langgraph_cli/cli.py:52-53](). |

### Optional Fields

| Field | Type | Default | Description |
|-------|------|---------|-------------|
| `python_version` | `string` | `"3.11"` | Python version: `"3.11"`, `"3.12"`, or `"3.13"`. Must be `major.minor` [libs/cli/langgraph_cli/config.py:142-143](). |
| `node_version` | `string` | `"20"` | Node.js major version (e.g., `"20"`). Detected if `.ts`/`.js` files are used [libs/cli/langgraph_cli/config.py:18-19](). |
| `pip_installer` | `string` | `"auto"` | Package installer: `"auto"`, `"pip"`, or `"uv"` [libs/cli/tests/unit_tests/test_config.py:151](). |
| `pip_config_file` | `string` | `null` | Path to pip configuration file [libs/cli/langgraph_cli/cli.py:56](). |
| `base_image` | `string` | `null` | Custom base Docker image [libs/cli/schemas/schema.json:66-76](). |
| `image_distro` | `string` | `"debian"` | Base image distribution: `"debian"`, `"wolfi"`, or `"bookworm"` [libs/cli/langgraph_cli/config.py:145](). |
| `dockerfile_lines` | `array[string]` | `[]` | Additional Dockerfile instructions [libs/cli/langgraph_cli/cli.py:57](). |
| `env` | `string \| object` | `{}` | Path to `.env` file or object mapping env vars [libs/cli/langgraph_cli/cli.py:54](). |
| `auth` | `object` | `null` | Authentication configuration [libs/cli/schemas/schema.json:55-65](). |
| `encryption` | `object` | `null` | Encryption configuration [libs/cli/schemas/schema.json:102-112](). |
| `checkpointer` | `object` | `null` | Checkpointer configuration [libs/cli/schemas/schema.json:77-87](). |
| `store` | `object` | `null` | Store configuration (TTL, indexing) [libs/cli/langgraph_cli/schemas.py:83-108](). |
| `http` | `object` | `null` | HTTP app configuration (custom routes, CORS) [libs/cli/langgraph_cli/schemas.py:228-232](). |
| `keep_pkg_tools` | `bool \| array` | `null` | Retain packaging tools (`pip`, `setuptools`, `wheel`) in final image [libs/cli/schemas/schema.json:167-183](). |

Sources: `libs/cli/langgraph_cli/config.py:1-155]`, `libs/cli/langgraph_cli/cli.py:41-101]`, `libs/cli/schemas/schema.json:12-195]`, `libs/cli/langgraph_cli/schemas.py:83-200`

---

## Configuration Loading and Validation Flow

The CLI validates the configuration to ensure compatibility with the LangGraph API server. This process is handled primarily by `validate_config()` which normalizes the input dictionary into a standard `Config` TypedDict defined in `libs/cli/langgraph_cli/schemas.py` [libs/cli/langgraph_cli/config.py:1-22]().

### Validation Sequence

Title: "Configuration Validation Data Flow"
```mermaid
graph TD
    ConfigFile["langgraph.json"] --> ValidateFile["validate_config_file()"]
    ValidateFile --> ValidateDict["validate_config()"]
    
    subgraph CodeEntitySpace["Code Entity Space"]
        ValidateDict --> CheckLang["_is_node_graph()"]
        CheckLang --> CheckVersions["_parse_version() / _parse_node_version()"]
        CheckVersions --> CheckDistro["image_distro validation"]
        CheckDistro --> CheckGit["_validate_git_http_url_userinfo()"]
        CheckGit --> Normalize["Config TypedDict normalization"]
    end
    
    Normalize --> ValidatedConfig["Validated Config Dict"]
```
Sources: `libs/cli/langgraph_cli/config.py:77-140]`, `libs/cli/langgraph_cli/config.py:20-22`

**Validation Rules:**
1. **Python Version:** Must be `major.minor` format and ≥ 3.11 [libs/cli/langgraph_cli/config.py:142-201]().
2. **Node Version:** Must be major version only (e.g., `"20"`) [libs/cli/langgraph_cli/config.py:18-19]().
3. **Git Credentials Security:** Git HTTP dependency URLs are inspected via `_validate_git_http_url_userinfo()` and `_validate_git_http_url_userinfo_files()` to reject credential-bearing URLs that could leak into Docker layers [libs/cli/langgraph_cli/config.py:86-126]().
4. **Language Detection:** If any graph path ends in `.ts`, `.js`, etc., via `_is_node_graph`, the `node_version` logic is triggered [libs/cli/langgraph_cli/config.py:18-19]().

Sources: `libs/cli/langgraph_cli/config.py:77-140]`, `libs/cli/tests/unit_tests/test_config.py:136-238`

---

## Dependency Management and uv_lock Handling

The `dependencies` field determines how local code and external packages are bundled into the container. When a project uses `uv` workspaces or includes a `uv.lock` file, the CLI parses and plans dependency installation through `libs/cli/langgraph_cli/uv_lock.py` [libs/cli/langgraph_cli/uv_lock.py:1-64]().

### Dependency Resolution and Workspace Planning

Title: "Dependency Resolution to Code Entities"
```mermaid
graph LR
    DepArray["dependencies: []"] --> PyPI["PyPI Package"]
    DepArray --> LocalReal["Local Package pyproject.toml"]
    DepArray --> LocalFaux["Local Directory Faux"]
    
    LocalReal --> UvLockParser["UvLockWorkspace / UvLockPackage"]
    UvLockParser --> UvLockPlan["UvLockPlan"]
    UvLockPlan --> DockerBuildPlan["DockerBuildPlan.render()"]
    
    subgraph CodeEntitySpace["Code Entity Space"]
        UvLockParser
        UvLockPlan
        DockerBuildPlan
    end
```
Sources: `libs/cli/langgraph_cli/uv_lock.py:23-64]`, `libs/cli/langgraph_cli/uv_lock.py:132-203`

- **`UvLockWorkspace` & `UvLockPackage`**: Classes representing workspace metadata parsed from `pyproject.toml` and `uv.lock` [libs/cli/langgraph_cli/uv_lock.py:31-51]().
- **`UvLockPlan`**: Coordinates the container root mapping, target package, and installation order for container builds [libs/cli/langgraph_cli/uv_lock.py:53-64]().
- **Path Validation**: Absolute paths and external paths outside `project_root` are strictly rejected by `_validate_uv_lock_source_entry()` [libs/cli/langgraph_cli/uv_lock.py:181-199]().

Sources: `libs/cli/langgraph_cli/uv_lock.py:1-1067]`, `libs/cli/langgraph_cli/config.py:128-140`

---

## Graph Specification

Graphs are the primary entry points for the application. The configuration maps a user-defined ID to a code entity.

### Code Entity Association

Title: "Graph ID to CompiledGraph Mapping"
```mermaid
graph TD
    JSON["langgraph.json"] --> Graphs["graphs mapping"]
    Graphs -- "ID: agent" --> EntityPath["./src/my_agent.py:graph"]
    
    subgraph CodeEntitySpace["Code Entity Space"]
        EntityPath --> ImportEntity["Imported via dynamic load"]
        ImportEntity --> CompiledGraph["langgraph.graph.graph.CompiledGraph"]
        ImportEntity --> EntryPoint["@entrypoint decorator"]
    end
```
Sources: `libs/cli/langgraph_cli/cli.py:52-53]`, `libs/cli/langgraph_cli/config.py:144-160`

**String Format:**
```json
{
  "graphs": {
    "agent": "./src/my_agent.py:graph"
  }
}
```

**Object Format:**
```json
{
  "graphs": {
    "agent": {
      "path": "./src/my_agent.py:graph",
      "description": "Multi-agent supervisor"
    }
  }
}
```

The format `<file_path>:<attribute>` allows the server to import the compiled `StateGraph` or `@entrypoint` object [libs/cli/langgraph_cli/cli.py:52-53]().

Sources: `libs/cli/langgraph_cli/config.py:144-160]`, `libs/cli/langgraph_cli/cli.py:41-92`

---

## JSON Schema Generation and IDE Support

The CLI includes a schema generator script `generate_schema.py` that produces `schema.json`. This script uses `msgspec` to introspect the `Config` TypedDict and its nested components, enabling IDE autocompletion and type-checking [libs/cli/generate_schema.py:1-145]().

### Configuration Entity Mapping

Title: "Schema Generation from TypedDicts"
```mermaid
graph TD
    ConfigClass["TypedDict: Config"] --> SchemaGen["generate_schema.py"]
    SchemaGen --> JSONSchema["schema.json"]
    
    subgraph CodeEntitySpace["Code Entity Space schemas.py"]
        StoreConfig["StoreConfig"]
        CheckpointerConfig["CheckpointerConfig"]
        AuthConfig["AuthConfig"]
        SerdeConfig["SerdeConfig"]
    end
    
    StoreConfig --> JSONSchema
    CheckpointerConfig --> JSONSchema
    SerdeConfig --> JSONSchema
```
Sources: `libs/cli/generate_schema.py:16-34]`, `libs/cli/generate_schema.py:137-148`

**Key Schema Definitions (`libs/cli/langgraph_cli/schemas.py`)**:
- **`StoreConfig`**: Configures long-term memory, including `IndexConfig` for semantic search and `TTLConfig` [libs/cli/langgraph_cli/schemas.py:9-108]().
- **`CheckpointerConfig`**: Configures state persistence and `SerdeConfig` for serialization [libs/cli/langgraph_cli/schemas.py:127-187]().
- **`HttpConfig`**: Configures custom routes and `CorsConfig` [libs/cli/langgraph_cli/schemas.py:228-232]().

Sources: `libs/cli/schemas/schema.json:1-195]`, `libs/cli/generate_schema.py:1-299]`, `libs/cli/langgraph_cli/schemas.py:9-232`

---

## Build Customization and Deployment Control

The configuration allows fine-grained control over the Docker build process and production image hardening.

### Build Tool Cleanup
By default, the CLI removes build dependencies (`pip`, `setuptools`, `wheel`) from the final image to minimize size and attack surface via `_get_pip_cleanup_lines()` [libs/cli/langgraph_cli/config.py:151-194]().
- **`keep_pkg_tools: true`**: Retains all packaging tools.
- **`keep_pkg_tools: ["pip"]`**: Retains only specified tools.

### Custom Docker Instructions
The `dockerfile_lines` array allows injecting raw Dockerfile commands (e.g., `RUN apt-get update && apt-get install -y ffmpeg`) immediately after the base image import [libs/cli/langgraph_cli/cli.py:57]().

Sources: `libs/cli/langgraph_cli/config.py:151-194]`, `libs/cli/langgraph_cli/cli.py:41-92`

---

# Page: Docker Image Generation

# Docker Image Generation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [libs/cli/examples/my_app.py](libs/cli/examples/my_app.py)
- [libs/cli/langgraph_cli/docker.py](libs/cli/langgraph_cli/docker.py)
- [libs/cli/langgraph_cli/exec.py](libs/cli/langgraph_cli/exec.py)
- [libs/cli/langgraph_cli/image_reference.py](libs/cli/langgraph_cli/image_reference.py)
- [libs/cli/tests/unit_tests/graphs/agent.py](libs/cli/tests/unit_tests/graphs/agent.py)
- [libs/cli/tests/unit_tests/test_config.json](libs/cli/tests/unit_tests/test_config.json)
- [libs/cli/tests/unit_tests/test_docker.py](libs/cli/tests/unit_tests/test_docker.py)
- [libs/cli/tests/unit_tests/test_exec.py](libs/cli/tests/unit_tests/test_exec.py)
- [libs/cli/tests/unit_tests/test_image_reference.py](libs/cli/tests/unit_tests/test_image_reference.py)

</details>



This document covers the Dockerfile generation system in the LangGraph CLI (`langgraph-cli`), which transforms a `langgraph.json` configuration into a deployable Docker image. The system analyzes local dependencies, generates appropriate build instructions, manages image references, and produces a Dockerfile used by commands like `langgraph build` or `langgraph dockerfile` [libs/cli/langgraph_cli/cli.py:18]().

For information about the overall CLI command structure, see [CLI Commands (6.1)](). For configuration schema and validation, see [Configuration System (6.2)](). For local development workflows, see [Local Development Server and Multi-Service Orchestration (6.4)]().

## Overview

The Docker image generation system converts declarative configuration into imperative Docker build instructions. It handles several complex scenarios:

- **Local dependency packaging**: Distinguishes between Python packages with metadata (`pyproject.toml`/`setup.py`) and directories without, generating minimal packaging metadata for the latter [libs/cli/langgraph_cli/config.py:128-140]().
- **Path rewriting**: Transforms host filesystem paths to container paths for graph definitions, authentication modules, and encryption handlers [libs/cli/langgraph_cli/config.py:487-722]().
- **Multi-context builds**: Manages Docker build contexts when dependencies exist outside the configuration directory [libs/cli/tests/unit_tests/cli/test_cli.py:144-147]().
- **Package installer selection**: Chooses between `pip` and `uv` based on base image capabilities and configuration settings [libs/cli/langgraph_cli/config.py:787-841]().
- **Cleanup optimization**: Removes build tools from final images to reduce size via `_get_pip_cleanup_lines()` [libs/cli/langgraph_cli/config.py:151-194]().
- **Image reference parsing**: Encapsulates container image naming, tag management, and repository digest matching via the `ImageReference` class [libs/cli/langgraph_cli/image_reference.py:12-35]().

Sources: [libs/cli/langgraph_cli/cli.py:18](), [libs/cli/langgraph_cli/config.py:128-194](), [libs/cli/langgraph_cli/config.py:487-722](), [libs/cli/langgraph_cli/image_reference.py:12-35]()

## Configuration-to-Dockerfile Flow

The following diagram maps the natural language requirements of a build process to the specific code entities responsible for execution within `langgraph_cli`.

### Logic Flow: Natural Language to Code Entity Space

```mermaid
graph TB
    subgraph "Natural Language Space"
        Input["User Configuration"]
        Analysis["Dependency Analysis"]
        Rewriting["Path Translation"]
        Generation["Dockerfile Construction"]
        References["Image Reference Management"]
    end

    subgraph "Code Entity Space"
        ConfigDict["langgraph_cli.schemas.Config"]
        ValidateFunc["validate_config()"]
        AssembleFunc["_assemble_local_deps()"]
        LocalDepsType["LocalDeps NamedTuple"]
        UpdateGraphs["_update_graph_paths()"]
        UpdateAuth["_update_auth_path()"]
        ConfigToDocker["config_to_docker()"]
        ImgRef["langgraph_cli.image_reference.ImageReference"]
    end

    Input -.-> ConfigDict
    ConfigDict --> ValidateFunc
    Analysis -.-> AssembleFunc
    AssembleFunc --> LocalDepsType
    Rewriting -.-> UpdateGraphs
    UpdateGraphs --> UpdateAuth
    Generation -.-> ConfigToDocker
    References -.-> ImgRef
    
    LocalDepsType --> ConfigToDocker
    UpdateAuth --> ConfigToDocker
```

Sources: [libs/cli/langgraph_cli/config.py:170-209](), [libs/cli/langgraph_cli/config.py:311-317](), [libs/cli/langgraph_cli/config.py:487-510](), [libs/cli/langgraph_cli/schemas.py:114-142](), [libs/cli/langgraph_cli/image_reference.py:12-35]()

## Local Dependency Classification

The system categorizes local dependencies (those starting with `.`) into three types:

| Type | Detection | Treatment | Container Path |
|------|-----------|-----------|----------------|
| **Real Package** | Contains `pyproject.toml` or `setup.py` | Direct pip install | `/deps/<name>` |
| **Faux Package** | No metadata files, has Python files | Generate minimal `pyproject.toml` | `/deps/outer-<name>/<name>` or `/deps/outer-<name>/src` |
| **Requirements File** | `requirements.txt` in faux package | Install before package | Copied alongside package |

### LocalDeps Structure

The `LocalDeps` structure encapsulates dependency analysis results:

```python
class LocalDeps(NamedTuple):
    pip_reqs: list[tuple[pathlib.Path, str]]  # (host_path, container_path)
    real_pkgs: dict[pathlib.Path, tuple[str, str]]  # host_path -> (dep_string, container_name)
    faux_pkgs: dict[pathlib.Path, tuple[str, str]]  # host_path -> (dep_string, container_path)
    working_dir: str | None  # If "." in dependencies
    additional_contexts: list[pathlib.Path]  # Dirs in parent directories
```

Sources: [libs/cli/langgraph_cli/config.py:311-317]()

### Real Package and Faux Package Handling

Real packages are copied directly and installed with `pip` or `uv` in editable mode. Faux packages require synthetic packaging metadata where the CLI generates a minimal `pyproject.toml` using `setuptools` as the build backend [libs/cli/langgraph_cli/config.py:441-483](), [libs/cli/langgraph_cli/config.py:913-922]().

Sources: [libs/cli/langgraph_cli/config.py:441-483](), [libs/cli/langgraph_cli/config.py:913-922]()

## Path Rewriting System

Host filesystem paths specified in `langgraph.json` must be translated to container paths so that the API server can locate code inside the container image.

### Path Translation Mapping

| Source Config Key | Transformation Function | Code Pointer |
|-------------------|-------------------------|--------------|
| `graphs` | `_update_graph_paths()` | [libs/cli/langgraph_cli/config.py:487]() |
| `auth` | `_update_auth_path()` | [libs/cli/langgraph_cli/config.py:587]() |
| `encryption` | `_update_encryption_path()` | [libs/cli/langgraph_cli/config.py:628]() |
| `http.app` | `_update_http_app_path()` | [libs/cli/langgraph_cli/config.py:671]() |

### Path Resolution Logic

```mermaid
graph LR
    HostPath["Host Path: ./agent/graph.py:agent"]
    Resolve["Resolve Absolute Path"]
    Match["Match against LocalDeps"]
    ContainerPath["Container Path: /deps/outer-agent/src/graph.py:agent"]

    HostPath --> Resolve
    Resolve --> Match
    Match --> ContainerPath
```

Sources: [libs/cli/langgraph_cli/config.py:487-722]()

## Package Installer Selection

The system supports `pip` and `uv` with automatic selection based on the base image version or explicit user configuration.

| Mode | Behavior |
|------|----------|
| `auto` | Use `uv` if base image version meets requirements, else `pip` [libs/cli/langgraph_cli/config.py:787-799](). |
| `pip` | Force traditional `pip` installer [libs/cli/langgraph_cli/config.py:829-841](). |
| `uv` | Force `uv` installer [libs/cli/langgraph_cli/config.py:829-841](). |

Sources: [libs/cli/langgraph_cli/config.py:787-799](), [libs/cli/langgraph_cli/config.py:829-841]()

## Build Tool Cleanup

To minimize image size, the system removes build dependencies (`pip`, `setuptools`, `wheel`) unless explicitly kept via `keep_pkg_tools`.

### Cleanup Implementation

The `_get_pip_cleanup_lines()` function generates the `RUN` commands for uninstallation, targeting standard Python site-packages as well as distribution-specific paths like Wolfi paths (`/usr/lib/python*/site-packages/`) [libs/cli/langgraph_cli/config.py:151-194]().

Sources: [libs/cli/langgraph_cli/config.py:151-194]()

## Multi-Platform and Distro Selection

The CLI supports generating images for different Linux distributions and Python versions:

- **Default Distro**: `debian` [libs/cli/langgraph_cli/config.py:145]()
- **Python Versions**: Supports `3.11`, `3.12`, and `3.13` [libs/cli/langgraph_cli/config.py:142]().
- **Architecture**: For non-`x86_64` machines, the CLI checks for Docker Buildx to cross-compile images for `linux/amd64` [libs/cli/langgraph_cli/docker.py:80-94]().

Sources: [libs/cli/langgraph_cli/config.py:142-145](), [libs/cli/langgraph_cli/docker.py:80-94]()

## Image Reference Parsing

The `ImageReference` class (`langgraph_cli.image_reference`) handles image naming, tag extraction, and digest validation [libs/cli/langgraph_cli/image_reference.py:12-35]() without relying on external Docker SDKs.

### ImageReference Methods

- `ImageReference.parse(reference: str)`: Splits a container reference string into a repository path and an optional tag, rejecting inputs containing digest markers (`@sha256:`) [libs/cli/langgraph_cli/image_reference.py:17-25]().
- `with_tag(tag: str)`: Returns a new `ImageReference` instance with an updated tag [libs/cli/langgraph_cli/image_reference.py:26-27]().
- `matches_digest(repo_digest: str)`: Validates whether a given repository digest matches the target repository [libs/cli/langgraph_cli/image_reference.py:29-30]().

Sources: [libs/cli/langgraph_cli/image_reference.py:12-35]()

## Docker Capabilities and Compose Generation

Before building or running containers, the CLI inspects local Docker daemon capabilities and orchestrates services via Docker Compose.

### Capability Detection and Orchestration

The `check_capabilities()` function queries `docker info` via `subp_exec()` to verify server availability and determine whether the Docker Compose plugin or standalone binary is present [libs/cli/langgraph_cli/docker.py:100-142](). The `compose_as_dict()` function builds the multi-container configuration (`langgraph-api`, `langgraph-postgres`, `langgraph-redis`, and optional `langgraph-debugger`) [libs/cli/langgraph_cli/docker.py:145-212]().

Sources: [libs/cli/langgraph_cli/docker.py:100-212]()

---

# Page: Local Development Server and Multi-Service Orchestration

# Local Development Server and Multi-Service Orchestration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [libs/cli/examples/my_app.py](libs/cli/examples/my_app.py)
- [libs/cli/langgraph_cli/__init__.py](libs/cli/langgraph_cli/__init__.py)
- [libs/cli/langgraph_cli/cli.py](libs/cli/langgraph_cli/cli.py)
- [libs/cli/langgraph_cli/config.py](libs/cli/langgraph_cli/config.py)
- [libs/cli/langgraph_cli/docker.py](libs/cli/langgraph_cli/docker.py)
- [libs/cli/pyproject.toml](libs/cli/pyproject.toml)
- [libs/cli/tests/unit_tests/cli/test_cli.py](libs/cli/tests/unit_tests/cli/test_cli.py)
- [libs/cli/tests/unit_tests/graphs/agent.py](libs/cli/tests/unit_tests/graphs/agent.py)
- [libs/cli/tests/unit_tests/test_config.json](libs/cli/tests/unit_tests/test_config.json)
- [libs/cli/tests/unit_tests/test_config.py](libs/cli/tests/unit_tests/test_config.py)
- [libs/cli/tests/unit_tests/test_docker.py](libs/cli/tests/unit_tests/test_docker.py)
- [libs/cli/uv.lock](libs/cli/uv.lock)

</details>



This page covers the local development workflows provided by `langgraph-cli`: rapid in-memory iteration via `langgraph dev` (hot reloading, remote debugging) and multi-service orchestration via `langgraph up` (Docker Compose integration, PostgreSQL, Redis, custom external services).

---

## 1. Local Development Server (`langgraph dev`)

`langgraph dev` starts the LangGraph API server as a native Python process in the current shell, loading graphs directly from source without requiring Docker. It uses an in-memory checkpointer and store, making it optimized for rapid local development.

### Installation and Dependencies

The dev server relies on optional packages declared in `libs/cli/pyproject.toml` under the `inmem` extras group [libs/cli/pyproject.toml:24-28]():

| Package | Minimum Version | Python Constraint | Role |
|---|---|---|---|
| `langgraph-api` | `>=0.5.35,<1.0.0` | `>= 3.11` | Provides `run_server` function and FastAPI HTTP API layer |
| `langgraph-runtime-inmem` | `>=0.7` | `>= 3.11` | Provides in-memory checkpointer and store implementations |
| `python-dotenv` | `>=0.8.0` | `>= 3.10` | Environment variable loading from `.env` |

Sources: [libs/cli/pyproject.toml:24-28](), [libs/cli/langgraph_cli/cli.py:703-736]()

### Execution Architecture

The following diagram maps natural language descriptions of the local development server to the underlying code entities in `langgraph-cli` and `langgraph-api`.

**Code Entity Mapping: Local Development Server**

```mermaid
graph TD
    UserShell["User Shell Execution"] -->|Calls CLI Command| CliDev["langgraph_cli.cli:dev"]
    CliDev -->|Validates Schema| ConfigVal["langgraph_cli.config:validate_config"]
    CliDev -->|Extends sys.path| SysPath["Python sys.path Injection"]
    CliDev -->|Invokes Server Runner| ApiServer["langgraph_api.cli:run_server"]
    ApiServer -->|Initializes Storage| InMemStore["langgraph-runtime-inmem\n(In-Memory Checkpointer & Store)"]
    ApiServer -->|Serves HTTP & Webhooks| FastApiApp["langgraph-api\n(FastAPI Application)"]

    style CliDev stroke-width:2px
    style ApiServer stroke-width:2px
```

Sources: [libs/cli/langgraph_cli/cli.py:698-768](), [libs/cli/langgraph_cli/config.py:136-238](), [libs/cli/pyproject.toml:24-28]()

### Hot Reloading and Remote Debugging

* **Hot Reloading:** Enabled by default (unless `--no-reload` is passed), `run_server` receives `reload=True`, leveraging file-watching utilities inside `langgraph-api` [libs/cli/langgraph_cli/cli.py:748-752]().
* **Remote Debugging:** When `--debug-port` is specified, `debugpy` listens on the designated port. Passing `--wait-for-client` pauses server execution during startup until a debugger attaches [libs/cli/langgraph_cli/cli.py:643-655](), [libs/cli/langgraph_cli/cli.py:754-755]().

Sources: [libs/cli/langgraph_cli/cli.py:643-655](), [libs/cli/langgraph_cli/cli.py:748-755]()

---

## 2. Multi-Service Orchestration (`langgraph up`)

`langgraph up` orchestrates containerized services via Docker Compose. It manages the LangGraph API worker, state storage (PostgreSQL with `pgvector`), message brokering (`Redis`), and LangGraph Studio (`langgraph-debugger`).

### Docker Compose Generation

The orchestration configuration is dynamically generated in `langgraph_cli/docker.py` via `compose_as_dict` [libs/cli/langgraph_cli/docker.py:190-212]() and rendered into YAML passed via stdin to `docker compose`.

The following diagram illustrates how the CLI orchestrates containers and integrates user-defined services.

**Code Entity Mapping: Multi-Service Orchestration (`langgraph up`)**

```mermaid
graph TD
    CLIUp["langgraph_cli.cli:up"] -->|Evaluates capabilities| DockerCaps["langgraph_cli.docker:check_capabilities"]
    CLIUp -->|Builds docker-compose spec| ComposeGen["langgraph_cli.docker:compose_as_dict"]
    ComposeGen -->|Appends debugger service| DebuggerService["langgraph_cli.docker:debugger_compose"]
    ComposeGen -->|Merges external compose file| CustomCompose["--docker-compose (-d)\ncustom docker-compose.yml"]
    CLIUp -->|Executes subprocess| SubprocessRunner["langgraph_cli.exec:subp_exec"]
    
    SubprocessRunner -->|Spawns containers| Containers["Docker Compose Runtime\n- langgraph-api\n- langgraph-postgres\n- langgraph-redis\n- langgraph-debugger\n- custom services"]

    style CLIUp stroke-width:2px
    style ComposeGen stroke-width:2px
    style Containers stroke-width:2px
```

Sources: [libs/cli/langgraph_cli/cli.py:29-40](), [libs/cli/langgraph_cli/docker.py:145-212](), [libs/cli/tests/unit_tests/cli/test_cli.py:65-83]()

### Integrating Additional Services (`--docker-compose`)

Users can supply a custom `docker-compose.yml` file using the `--docker-compose` (or `-d`) flag [libs/cli/langgraph_cli/cli.py:29-40](). The CLI merges this external file with the generated core orchestration spec (Redis, PostgreSQL, API server, and debugger) [libs/cli/tests/unit_tests/cli/test_cli.py:76-83]().

```python
OPT_DOCKER_COMPOSE = click.option(
    "--docker-compose",
    "-d",
    help="Advanced: Path to docker-compose.yml file with additional services to launch.",
    type=click.Path(exists=True, file_okay=True, dir_okay=False, resolve_path=True, path_type=pathlib.Path),
)
```

Sources: [libs/cli/langgraph_cli/cli.py:29-40](), [libs/cli/tests/unit_tests/cli/test_cli.py:65-83]()

### Service Dependencies and Healthchecks

Services declared in the generated compose spec enforce strict startup ordering using Docker healthcheck conditions [libs/cli/tests/unit_tests/cli/test_cli.py:84-142]():
* **`langgraph-redis`**: Uses `redis-cli ping` with a 5-second interval [libs/cli/tests/unit_tests/cli/test_cli.py:88-94]().
* **`langgraph-postgres`**: Uses `pg_isready -U postgres` with `pgvector` extension support enabled via `shared_preload_libraries=vector` [libs/cli/tests/unit_tests/cli/test_cli.py:95-115]().
* **`langgraph-debugger`**: Waits for `langgraph-postgres` to report healthy status before binding port `3968` [libs/cli/tests/unit_tests/cli/test_cli.py:116-125]().
* **`langgraph-api`**: Depends on both `langgraph-redis` and `langgraph-postgres` being healthy [libs/cli/tests/unit_tests/cli/test_cli.py:126-136]().

Sources: [libs/cli/tests/unit_tests/cli/test_cli.py:84-142]()

---

## 3. Comparison: `langgraph dev` vs `langgraph up`

| Feature | `langgraph dev` | `langgraph up` |
|---|---|---|
| **Execution Environment** | Native host Python process | Docker containers (`langgraph-api`, Postgres, Redis) |
| **Database & Persistence** | In-memory (`langgraph-runtime-inmem`) | PostgreSQL with `pgvector` |
| **Hot Reloading** | In-process reload via `run_server(reload=True)` | Docker Compose watch rules (`action: rebuild`) [libs/cli/tests/unit_tests/cli/test_cli.py:164-171]() |
| **Multi-Service Support** | Python app only | Supports arbitrary sidecars via `--docker-compose` [libs/cli/langgraph_cli/cli.py:29-40]() |
| **JS Graph Support** | Not supported (raises `UsageError`) | Fully supported via Node container runtimes |
| **Default Port** | `2024` | `8123` |

Sources: [libs/cli/langgraph_cli/cli.py:609-768](), [libs/cli/pyproject.toml:24-28](), [libs/cli/tests/unit_tests/cli/test_cli.py:65-172]()

---

# Page: CLI Example Projects

# CLI Example Projects

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/scripts/run_langgraph_cli_test.py](.github/scripts/run_langgraph_cli_test.py)
- [libs/cli/examples/Makefile](libs/cli/examples/Makefile)
- [libs/cli/examples/graph_prerelease_reqs/agent.py](libs/cli/examples/graph_prerelease_reqs/agent.py)
- [libs/cli/examples/graph_prerelease_reqs/deps/additional_deps/pyproject.toml](libs/cli/examples/graph_prerelease_reqs/deps/additional_deps/pyproject.toml)
- [libs/cli/examples/graph_prerelease_reqs/deps/zuper_deps/pyproject.toml](libs/cli/examples/graph_prerelease_reqs/deps/zuper_deps/pyproject.toml)
- [libs/cli/examples/graph_prerelease_reqs/langgraph.json](libs/cli/examples/graph_prerelease_reqs/langgraph.json)
- [libs/cli/examples/graph_prerelease_reqs/pyproject.toml](libs/cli/examples/graph_prerelease_reqs/pyproject.toml)
- [libs/cli/examples/graph_prerelease_reqs_fail/agent.py](libs/cli/examples/graph_prerelease_reqs_fail/agent.py)
- [libs/cli/examples/graph_prerelease_reqs_fail/langgraph.json](libs/cli/examples/graph_prerelease_reqs_fail/langgraph.json)
- [libs/cli/examples/graph_prerelease_reqs_fail/pyproject.toml](libs/cli/examples/graph_prerelease_reqs_fail/pyproject.toml)
- [libs/cli/examples/graphs/agent.py](libs/cli/examples/graphs/agent.py)
- [libs/cli/examples/graphs_reqs_a/graphs_submod/agent.py](libs/cli/examples/graphs_reqs_a/graphs_submod/agent.py)
- [libs/cli/examples/graphs_reqs_b/graphs_submod/agent.py](libs/cli/examples/graphs_reqs_b/graphs_submod/agent.py)
- [libs/cli/uv-examples/monorepo/apps/agent/pyproject.toml](libs/cli/uv-examples/monorepo/apps/agent/pyproject.toml)
- [libs/cli/uv-examples/monorepo/pyproject.toml](libs/cli/uv-examples/monorepo/pyproject.toml)
- [libs/cli/uv-examples/monorepo/uv.lock](libs/cli/uv-examples/monorepo/uv.lock)
- [libs/cli/uv-examples/simple/pyproject.toml](libs/cli/uv-examples/simple/pyproject.toml)
- [libs/cli/uv-examples/simple/uv.lock](libs/cli/uv-examples/simple/uv.lock)

</details>



The purpose of this page is to document the example projects, fixtures, and monorepo configurations located under `libs/cli/examples/` and `libs/cli/uv-examples/`. These projects serve as test fixtures for LangGraph CLI integration testing, Docker image building verification, dependency resolution checking (including prerelease requirements and `uv` workspaces), and local development orchestration.

---

## 1. Example Projects Matrix (`libs/cli/examples/`)

The `libs/cli/examples/` directory houses various minimal graph implementations and configuration fixtures used by unit and integration tests to validate CLI commands such as `langgraph dev`, `langgraph build`, and `langgraph up`.

### Standard and Prerelease Fixtures
- **`graph_prerelease_reqs`**: A test fixture designed to verify that the CLI correctly handles projects with prerelease dependencies enabled via `[tool.uv]` settings [libs/cli/examples/graph_prerelease_reqs/pyproject.toml:1-14](). It defines a state graph with tools and an OpenAI model [libs/cli/examples/graph_prerelease_reqs/agent.py:1-88](). Additional nested dependency directories like `deps/additional_deps/` and `deps/zuper_deps/` test multi-package requirement resolution [libs/cli/examples/graph_prerelease_reqs/deps/additional_deps/pyproject.toml:1-8]() [libs/cli/examples/graph_prerelease_reqs/deps/zuper_deps/pyproject.toml:1-9]().
- **`graph_prerelease_reqs_fail`**: A negative test fixture configured with incompatible prerelease constraints to test error reporting during dependency compilation and environment generation [libs/cli/examples/graph_prerelease_reqs_fail/pyproject.toml:1-11]().
- **`graphs_reqs_a` & `graphs_reqs_b`**: Multi-module graph fixtures testing submodule discovery, shared prompts, and context schema validation (`AgentContext`) across different directory structures [libs/cli/examples/graphs_reqs_b/graphs_submod/agent.py:1-100]() [libs/cli/examples/graphs_reqs_a/graphs_submod/agent.py:1-99]().

```mermaid
graph TD
    subgraph "Natural Language & Fixture Space"
        Root["libs/cli/examples/"] --> Prerelease["graph_prerelease_reqs/"]
        Root --> PrereleaseFail["graph_prerelease_reqs_fail/"]
        Root --> SubmodulesA["graphs_reqs_a/"]
        Root --> SubmodulesB["graphs_reqs_b/"]
    end

    subgraph "Code Entity Space"
        Prerelease --> PrereleasePy["libs/cli/examples/graph_prerelease_reqs/pyproject.toml"]
        Prerelease --> PrereleaseAgent["libs/cli/examples/graph_prerelease_reqs/agent.py"]
        Prerelease --> PrereleaseDeps["libs/cli/examples/graph_prerelease_reqs/deps/"]
        
        SubmodulesA --> SubAAgent["libs/cli/examples/graphs_reqs_a/graphs_submod/agent.py"]
        SubmodulesB --> SubBAgent["libs/cli/examples/graphs_reqs_b/graphs_submod/agent.py"]
    end

    classDef default fill:#fff,stroke:#000,stroke-width:1px;
```

Title: Example Project & Fixture Architecture

Sources: `[libs/cli/examples/graph_prerelease_reqs/pyproject.toml:1-14]()`, `[libs/cli/examples/graph_prerelease_reqs_fail/pyproject.toml:1-11]()`, `[libs/cli/examples/graph_prerelease_reqs/agent.py:1-88]()`, `[libs/cli/examples/graph_prerelease_reqs/deps/additional_deps/pyproject.toml:1-8]()`, `[libs/cli/examples/graph_prerelease_reqs/deps/zuper_deps/pyproject.toml:1-9]()`, `[libs/cli/examples/graphs_reqs_b/graphs_submod/agent.py:1-100]()`, `[libs/cli/examples/graphs_reqs_a/graphs_submod/agent.py:1-99]()`

---

## 2. UV Workspace and Monorepo Examples (`libs/cli/uv-examples/`)

To validate modern Python packaging workflows, the CLI test suite includes `uv-examples/` containing both simple scripts and complex multi-package monorepos managed by `uv` workspaces [libs/cli/uv-examples/monorepo/pyproject.toml:1-23]().

### Monorepo Structure
- **`uv-examples/monorepo/`**: Demonstrates a multi-package workspace configuration. Its root `pyproject.toml` defines workspace members (`apps/*`, `libs/*`) and shared source maps [libs/cli/uv-examples/monorepo/pyproject.toml:1-23]().
- **`uv.lock`**: The lockfiles at `libs/cli/uv-examples/monorepo/uv.lock` and `libs/cli/uv-examples/simple/uv.lock` enumerate workspace packages (`agent`, `shared`, `uv-monorepo-example`) along with external dependencies like `langchain-core` and `langgraph-checkpoint-postgres` [libs/cli/uv-examples/monorepo/uv.lock:1-30]() [libs/cli/uv-examples/simple/uv.lock:1-15]().

```mermaid
graph TD
    subgraph "Workspace Configuration"
        WorkspaceRoot["libs/cli/uv-examples/monorepo/pyproject.toml"] --> LockFile["libs/cli/uv-examples/monorepo/uv.lock"]
        WorkspaceRoot --> AppAgent["libs/cli/uv-examples/monorepo/apps/agent/"]
        WorkspaceRoot --> LibShared["libs/cli/uv-examples/monorepo/libs/shared/"]
    end

    subgraph "Resolved Packages"
        LockFile --> PkgAgent["package: agent"]
        LockFile --> PkgShared["package: shared"]
        LockFile --> PkgCore["package: langchain-core"]
    end

    classDef default fill:#fff,stroke:#000,stroke-width:1px;
```

Title: UV Workspace Structure

Sources: `[libs/cli/uv-examples/monorepo/pyproject.toml:1-23]()`, `[libs/cli/uv-examples/monorepo/uv.lock:1-30]()`, `[libs/cli/uv-examples/simple/uv.lock:1-15]()`

---

## 3. Integration Testing and CI Execution Pipeline

Integration tests execute these example projects within a containerized Docker Compose environment to ensure that the generated Dockerfiles, entrypoints, and configuration files (`langgraph.json`) build and run correctly.

### Test Runner Workflow
The script `[.github/scripts/run_langgraph_cli_test.py]()` orchestrates the integration test lifecycle:
1. **Config Validation**: Validates the provided configuration file via `langgraph_cli.config.validate_config_file()` [.github/scripts/run_langgraph_cli_test.py:27]().
2. **Docker Capability Check**: Inspects the runner environment using `langgraph_cli.docker.check_capabilities()` [.github/scripts/run_langgraph_cli_test.py:24]().
3. **Compose Argument Preparation**: Generates CLI arguments and stdin payloads through `prepare_args_and_stdin()` [.github/scripts/run_langgraph_cli_test.py:28-41]().
4. **Stack Startup**: Invokes `docker compose up --wait` with a configured timeout via `subp_exec()` [.github/scripts/run_langgraph_cli_test.py:44-59]().
5. **Health Checking**: Polls the `/ok` endpoint of the local server until a `200 OK` response is received [.github/scripts/run_langgraph_cli_test.py:101-124]().
6. **Teardown**: Guarantees cleanup by executing `docker compose down -v --remove-orphans` even if test assertions fail [.github/scripts/run_langgraph_cli_test.py:85-98]().

```mermaid
graph TD
    subgraph "Test Runner Script Space"
        Script[".github/scripts/run_langgraph_cli_test.py"] --> Validate["langgraph_cli.config.validate_config_file()"]
        Validate --> Caps["langgraph_cli.docker.check_capabilities()"]
        Caps --> Prep["langgraph_cli.cli.prepare_args_and_stdin()"]
    end

    subgraph "Execution & Verification Space"
        Prep --> RunnerExec["langgraph_cli.exec.Runner"]
        RunnerExec --> ComposeUp["docker compose up --wait"]
        ComposeUp --> HealthCheck["request.urlopen('/ok')"]
        HealthCheck --> TearDown["docker compose down -v"]
    end

    classDef default fill:#fff,stroke:#000,stroke-width:1px;
```

Title: Integration CI Execution Pipeline

Sources: `[.github/scripts/run_langgraph_cli_test.py:1-177]()`

---

# Page: Remote Deployment and Host Backend

# Remote Deployment and Host Backend

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [libs/cli/README.md](libs/cli/README.md)
- [libs/cli/langgraph_cli/deploy.py](libs/cli/langgraph_cli/deploy.py)
- [libs/cli/langgraph_cli/deployment_metrics.py](libs/cli/langgraph_cli/deployment_metrics.py)
- [libs/cli/langgraph_cli/host_backend.py](libs/cli/langgraph_cli/host_backend.py)
- [libs/cli/langgraph_cli/progress.py](libs/cli/langgraph_cli/progress.py)
- [libs/cli/langgraph_cli/util.py](libs/cli/langgraph_cli/util.py)
- [libs/cli/tests/unit_tests/cli/test_deploy_command.py](libs/cli/tests/unit_tests/cli/test_deploy_command.py)
- [libs/cli/tests/unit_tests/cli/test_deploy_monitoring.py](libs/cli/tests/unit_tests/cli/test_deploy_monitoring.py)
- [libs/cli/tests/unit_tests/conftest.py](libs/cli/tests/unit_tests/conftest.py)
- [libs/cli/tests/unit_tests/deployment_metrics.json](libs/cli/tests/unit_tests/deployment_metrics.json)
- [libs/cli/tests/unit_tests/test_deploy_agents.py](libs/cli/tests/unit_tests/test_deploy_agents.py)
- [libs/cli/tests/unit_tests/test_deploy_helpers.py](libs/cli/tests/unit_tests/test_deploy_helpers.py)
- [libs/cli/tests/unit_tests/test_deployment_metrics.py](libs/cli/tests/unit_tests/test_deployment_metrics.py)
- [libs/cli/tests/unit_tests/test_host_backend.py](libs/cli/tests/unit_tests/test_host_backend.py)
- [libs/cli/tests/unit_tests/test_util.py](libs/cli/tests/unit_tests/test_util.py)

</details>



This page details the remote deployment architecture, control plane communication, configuration security, progress reporting, and deployment metrics handling within the LangGraph CLI (`langgraph-cli`).

---

## 1. Host Backend Client and Endpoint Resolution

The host backend interaction layer provides a JSON-based HTTP client (`HostBackendClient`) and dynamic control plane endpoint resolution (`ControlPlaneEndpoints`) to target either LangGraph Cloud or self-hosted control plane backends [libs/cli/langgraph_cli/host_backend.py:1-198()].

`ControlPlaneEndpoints` inspects user-provided host URLs or Langsmith endpoints via `ControlPlaneEndpoints.resolve()` to determine appropriate base control plane URLs and dashboard links [libs/cli/langgraph_cli/host_backend.py:27-69()]. `HostBackendClient` manages authentication headers (`X-Api-Key`, `X-Tenant-ID`) via `httpx` and normalizes HTTP status errors or transport failures into `HostBackendError` exceptions [libs/cli/langgraph_cli/host_backend.py:104-185()].

```mermaid
graph TD
    A["User Input URL / Endpoint"] --> B["ControlPlaneEndpoints.resolve()" [libs/cli/langgraph_cli/host_backend.py:32]]
    B --> C["ControlPlaneEndpoints" [libs/cli/langgraph_cli/host_backend.py:27]]
    C --> D["HostBackendClient" [libs/cli/langgraph_cli/host_backend.py:127]]
    D --> E["HostBackendClient._request()" [libs/cli/langgraph_cli/host_backend.py:166]]
    E -->|Success| F["JSON Response Data" [libs/cli/langgraph_cli/host_backend.py:190]]
    E -->|HTTP/Transport Error| G["HostBackendError" [libs/cli/langgraph_cli/host_backend.py:104]]
```

Sources: [libs/cli/langgraph_cli/host_backend.py:27-198()]

---

## 2. Deployment Selectors, Build Results, and Placement

The deployment module (`langgraph_cli.deploy`) defines structured configurations and selectors to manage remote instances. Deployments can be targeted via `ById`, `ByName`, or `ByAgent` selectors united under the `DeploymentSelector` type alias [libs/cli/langgraph_cli/deploy.py:147-163()].

Furthermore, placement models dictate how code or container images reach specific target clusters through `Unplaced` or `OnListener` configurations [libs/cli/langgraph_cli/deploy.py:198-224()]. Target listeners are discovered and modeled via the `Listener` dataclass [libs/cli/langgraph_cli/deploy.py:166-191()]. The outcomes of remote or local builds are captured in `BuildResult` dataclasses, which parameterize shared wait loops and polling intervals [libs/cli/langgraph_cli/deploy.py:132-145()].

```mermaid
graph TD
    A["Deployment Arguments"] --> B["DeploymentSelector" [libs/cli/langgraph_cli/deploy.py:163]]
    B --> C["ById" [libs/cli/langgraph_cli/deploy.py:147]]
    B --> D["ByName" [libs/cli/langgraph_cli/deploy.py:153]]
    B --> E["ByAgent" [libs/cli/langgraph_cli/deploy.py:158]]
    
    F["Placement Target Configuration"] --> G["Unplaced" [libs/cli/langgraph_cli/deploy.py:198]]
    F --> H["OnListener" [libs/cli/langgraph_cli/deploy.py:208]]
    
    I["Build Subsystem"] --> J["BuildResult" [libs/cli/langgraph_cli/deploy.py:132]]
    K["Control Plane Resource"] --> L["Listener.from_resource()" [libs/cli/langgraph_cli/deploy.py:173]]
    L --> M["Listener" [libs/cli/langgraph_cli/deploy.py:166]]
```

Sources: [libs/cli/langgraph_cli/deploy.py:132-224()]

---

## 3. Environment Variable Security Validation

During deployment creation and updates, environment variables are validated and filtered against `RESERVED_ENV_VARS` [libs/cli/langgraph_cli/deploy.py:44-89()]. This prevents unauthorized overrides of internal control plane metrics, tracing endpoints, database URIs, platform tokens, and tenant scopes.

Sources: [libs/cli/langgraph_cli/deploy.py:44-89()]

---

## 4. Progress Reporting and Spinner Architecture

CLI progress reporting during long-running remote operations (such as pushing container images, uploading tarballs, or waiting for cluster convergence) is managed by the `Progress` context manager [libs/cli/langgraph_cli/progress.py:7-108()].

`Progress` runs a background thread executing `spinner_task()` [libs/cli/langgraph_cli/progress.py:46-71()], rendering an animated cursor (`spinning_cursor()`) [libs/cli/langgraph_cli/progress.py:11-14()] alongside dynamic status messages and optional elapsed time calculations (`_format_elapsed()`) [libs/cli/langgraph_cli/progress.py:40-44()].

```mermaid
graph TD
    A["Progress.__enter__()" [libs/cli/langgraph_cli/progress.py:72]] --> B{"Is TTY?"}
    B -->|Yes| C["threading.Thread(target=spinner_task)" [libs/cli/langgraph_cli/progress.py:77]]
    B -->|No| D["Stderr fallback message writer" [libs/cli/langgraph_cli/progress.py:89]]
    C --> E["Progress.spinner_task()" [libs/cli/langgraph_cli/progress.py:46]]
    E --> F["Progress.spinning_cursor()" [libs/cli/langgraph_cli/progress.py:11]]
    E --> G["Progress._format_elapsed()" [libs/cli/langgraph_cli/progress.py:40]]
    H["Progress.__exit__()" [libs/cli/langgraph_cli/progress.py:96]] --> I["Set _stop Event" [libs/cli/langgraph_cli/progress.py:101]]
    I --> J["Join background thread" [libs/cli/langgraph_cli/progress.py:103]]
```

Sources: [libs/cli/langgraph_cli/progress.py:7-108()]

---

## 5. Deployment Metrics and Reshaping Utilities

The `langgraph deploy metrics` command interacts with the host backend to fetch deployment monitoring time series through the LangSmith control plane [libs/cli/README.md:89-146()]. 

The response payload is processed by `compact_deployment_metrics()` [libs/cli/langgraph_cli/deployment_metrics.py:35-95()], which reshapes UI chart schemas into compact JSON structures containing grouped sections, statistical summaries (`latest`, `min`, `max`, `avg`), inferred units (`_unit()`), and timestamped data points while calculating step intervals (`step_seconds`) [libs/cli/langgraph_cli/deployment_metrics.py:10-95()].

Sources: [libs/cli/langgraph_cli/deployment_metrics.py:1-95()], [libs/cli/README.md:89-146()]

---

# Page: Server API

# Server API

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [libs/sdk-py/langgraph_sdk/__init__.py](libs/sdk-py/langgraph_sdk/__init__.py)
- [libs/sdk-py/langgraph_sdk/auth/__init__.py](libs/sdk-py/langgraph_sdk/auth/__init__.py)
- [libs/sdk-py/langgraph_sdk/auth/exceptions.py](libs/sdk-py/langgraph_sdk/auth/exceptions.py)
- [libs/sdk-py/langgraph_sdk/auth/types.py](libs/sdk-py/langgraph_sdk/auth/types.py)
- [libs/sdk-py/langgraph_sdk/client.py](libs/sdk-py/langgraph_sdk/client.py)
- [libs/sdk-py/langgraph_sdk/schema.py](libs/sdk-py/langgraph_sdk/schema.py)
- [libs/sdk-py/pyproject.toml](libs/sdk-py/pyproject.toml)
- [libs/sdk-py/tests/test_auth.py](libs/sdk-py/tests/test_auth.py)

</details>



The LangGraph Server API provides a structured interface for deploying, managing, and executing stateful multi-actor applications. It abstracts the underlying graph execution engine into a set of RESTful resources: **Assistants**, **Threads**, **Runs**, **Cron Jobs**, and a persistent **Store**.

This API is designed to handle the complexities of long-running agentic workflows, including state persistence, human-in-the-loop interactions, and background scheduling.

## API Resource Overview

The Server API is organized around five primary resource types, each managed by dedicated clients in the `langgraph_sdk` package [libs/sdk-py/langgraph_sdk/client.py:1-8]().

| Resource | Purpose | Code Entity |
| :--- | :--- | :--- |
| **Assistant** | Versioned configurations of a graph, including specific parameters and metadata. | `AssistantsClient` [libs/sdk-py/langgraph_sdk/client.py:12-12]() |
| **Thread** | Stateful sessions that persist the progress of a conversation or task across multiple runs. | `ThreadsClient` [libs/sdk-py/langgraph_sdk/client.py:21-21]() |
| **Run** | An individual execution of an Assistant on a Thread, supporting various streaming modes. | `RunsClient` [libs/sdk-py/langgraph_sdk/client.py:19-19]() |
| **Cron** | Scheduled triggers that initiate Runs based on a defined frequency. | `CronClient` [libs/sdk-py/langgraph_sdk/client.py:17-17]() |
| **Store** | A cross-thread persistent document store for long-term memory and shared state. | `StoreClient` [libs/sdk-py/langgraph_sdk/client.py:20-20]() |

Sources:
- [libs/sdk-py/langgraph_sdk/client.py:1-55]()
- [libs/sdk-py/langgraph_sdk/schema.py:1-109]()

## Lifecycle and Execution Flow

The following diagram illustrates how natural language interactions map to the underlying code entities and API resources during a typical execution lifecycle, bridging natural language intent to concrete runtime components.

### From Interaction to Execution
```mermaid
graph TD
    UserInteraction["UserInteraction"] -->|"POST /threads/{id}/runs"| RunsClientStream["RunsClient.stream()/.create()"]
    subgraph "Code Entity Space"
        RunsClientStream -->|"loads"| AssistantGraph["Assistant[GraphSchema]"]
        RunsClientStream -->|"binds to"| ThreadEntity["Thread[thread_id]"]
        AssistantGraph -->|"references"| PregelGraph["PregelGraph"]
    end
    PregelGraph -->|"executes step"| BaseSaver["BaseCheckpointSaver"]
    BaseSaver -->|"persists"| DB["DB[(State Storage)]"]
```
Sources:
- [libs/sdk-py/langgraph_sdk/client.py:12-31]()
- [libs/sdk-py/langgraph_sdk/schema.py:208-220]()

## Core Resources

### Assistants and Threads
**Assistants** act as templates or deployments. They wrap a specific `graph_id` with a set of `config` parameters and `metadata` [libs/sdk-py/langgraph_sdk/schema.py:208-220](). This allows developers to deploy multiple personalities or configurations of the same underlying graph.

**Threads** provide the context for stateful execution. A thread maintains a history of checkpoints, allowing an agent to remember previous interactions. The status of a thread can be `idle`, `busy`, `interrupted`, or `error` [libs/sdk-py/langgraph_sdk/schema.py:34-41]().

For details, see [Assistants and Threads](#7.1).

Sources:
- [libs/sdk-py/langgraph_sdk/client.py:12-31]()
- [libs/sdk-py/langgraph_sdk/schema.py:34-41]()

### Runs
A **Run** is the active execution of an assistant. The API supports both stateful runs (associated with a thread) and stateless runs. Execution can be monitored via streaming using various `StreamMode` options such as `values`, `updates`, `messages`, or `debug` [libs/sdk-py/langgraph_sdk/schema.py:51-72]().

Runs follow a status lifecycle: `pending` -> `running` -> `success`/`error`/`timeout`/`interrupted` [libs/sdk-py/langgraph_sdk/schema.py:23-32]().

For details, see [Runs](#7.2).

Sources:
- [libs/sdk-py/langgraph_sdk/schema.py:23-72]()

### Cron Jobs
**Cron Jobs** automate graph execution. They allow users to schedule runs on a specific thread or for a specific assistant using standard cron syntax. The `CronSortBy` enum defines how these resources can be organized, including `next_run_date` and `end_time` [libs/sdk-py/langgraph_sdk/schema.py:166-177]().

For details, see [Cron Jobs](#7.3).

Sources:
- [libs/sdk-py/langgraph_sdk/schema.py:166-177]()

### Store API
The **Store** is a specialized resource for persistent, cross-thread memory. Unlike Thread state, which is local to a specific conversation, the Store allows agents to persist information (like user preferences or global knowledge) that can be accessed across different threads and assistants via `StoreClient` [libs/sdk-py/langgraph_sdk/client.py:20-20]().

For details, see [Store API](#7.4).

Sources:
- [libs/sdk-py/langgraph_sdk/client.py:1-55]()

## Authentication and Security
The Server API includes a robust authentication and authorization system via the `Auth` class [libs/sdk-py/langgraph_sdk/auth/__init__.py:13-107](). Developers can register custom `@auth.authenticate` handlers [libs/sdk-py/langgraph_sdk/auth/__init__.py:49-60]() and fine-grained `@auth.on` authorization rules [libs/sdk-py/langgraph_sdk/auth/__init__.py:62-94]() to control access to resources based on user identity and permissions [libs/sdk-py/langgraph_sdk/auth/types.py:164-179](). The system supports `MinimalUser` protocols and `AuthContext` for request-level security [libs/sdk-py/langgraph_sdk/auth/types.py:151-162]().

Sources:
- [libs/sdk-py/langgraph_sdk/auth/__init__.py:13-107]()
- [libs/sdk-py/langgraph_sdk/auth/types.py:151-179]()

## System Architecture Mapping

The following diagram bridges high-level API concepts to the internal client components used to communicate with the server.

### API to System Mapping
```mermaid
graph LR
    subgraph "Natural Language Space"
        NLSchedule["Schedule['Every Monday at 9AM']"]
        NLMemory["Memory['Remember my name is Alice']"]
        NLTask["Task['Process this document']"]
    end

    subgraph "Code Entity Space"
        NLSchedule -->|"maps to"| SyncCronCreate["SyncCronClient.create(schedule='0 9 * * 1')"]
        NLMemory -->|"maps to"| SyncStorePut["SyncStoreClient.put(namespace, key, value)"]
        NLTask -->|"maps to"| SyncRunsCreate["SyncRunsClient.create(input={...})"]
        
        SyncCronCreate -->|"triggers"| SyncRunsCreate
        SyncRunsCreate -->|"executes on"| ThreadBinding["Thread[thread_id]"]
    end
```
Sources:
- [libs/sdk-py/langgraph_sdk/client.py:25-31]()
- [libs/sdk-py/langgraph_sdk/schema.py:166-178]()
- [libs/sdk-py/langgraph_sdk/schema.py:81-88]()
- [libs/sdk-py/langgraph_sdk/auth/types.py:111-120]()

---

# Page: Assistants and Threads

# Assistants and Threads

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [libs/sdk-py/langgraph_sdk/_async/assistants.py](libs/sdk-py/langgraph_sdk/_async/assistants.py)
- [libs/sdk-py/langgraph_sdk/_async/threads.py](libs/sdk-py/langgraph_sdk/_async/threads.py)
- [libs/sdk-py/langgraph_sdk/_sync/assistants.py](libs/sdk-py/langgraph_sdk/_sync/assistants.py)
- [libs/sdk-py/langgraph_sdk/_sync/threads.py](libs/sdk-py/langgraph_sdk/_sync/threads.py)
- [libs/sdk-py/tests/test_threads_client.py](libs/sdk-py/tests/test_threads_client.py)

</details>



The LangGraph API organizes stateful agentic workflows around two primary resources: **Assistants** and **Threads**. Assistants represent reusable, versioned configurations of a graph (including its logic and parameters), while Threads represent specific stateful sessions or conversations that persist over time.

---

## Assistants

An **Assistant** is a resource that binds a specific graph (identified by `graph_id`) with a set of configurations, metadata, and optional specialized instructions. In the LangGraph ecosystem, the Assistant is the primary entity configured for user interaction.

### Assistant Resource Structure
The `Assistant` object contains key fields defining its identity, underlying graph, configuration, and versioning [libs/sdk-py/langgraph_sdk/_async/assistants.py:29-41]().

### Managing Assistants
The `AssistantsClient` [libs/sdk-py/langgraph_sdk/_async/assistants.py:29-41]() (and its synchronous counterpart `SyncAssistantsClient` [libs/sdk-py/langgraph_sdk/_sync/assistants.py:29-40]()) provides methods to manage these resources:
- **Get/Search**: Retrieve assistant details or search based on metadata and graph IDs [libs/sdk-py/langgraph_sdk/_async/assistants.py:46-91]().
- **Graph Inspection**: Retrieve the visual representation of the graph using `get_graph`, with support for `xray` mode to inspect subgraphs [libs/sdk-py/langgraph_sdk/_async/assistants.py:93-151]().
- **Schema Access**: Retrieve the input, output, and state schemas defined for the graph via `get_schemas` [libs/sdk-py/langgraph_sdk/_async/assistants.py:153-202]().

### Assistant Logic Flow

**Assistant to Code Entity Mapping**
```mermaid
graph TD
    subgraph "Natural_Language_Space"
        User["User Request"]
    end

    subgraph "Code_Entity_Space"
        Client["LangGraphClient"]
        AsstClient["AssistantsClient"]
        AsstObj["Assistant_TypedDict"]
        GraphID["graph_id"]
        Config["Config"]
        
        Client --> AsstClient
        AsstClient -- "get(assistant_id)" --> AsstObj
        AsstObj --> GraphID
        AsstObj --> Config
    end

    User --> Client
```
Sources: [libs/sdk-py/langgraph_sdk/_async/assistants.py:29-91]()

---

## Threads

A **Thread** represents a stateful session. It is the primary mechanism for persistence, allowing a graph to maintain its state (via checkpoints) across multiple separate requests.

### Thread State and Status
Threads transition through various operational statuses during their lifecycle:
- `"idle"`: The thread is not currently processing any task.
- `"busy"`: The thread is actively processing a task.
- `"interrupted"`: The thread's execution was interrupted.
- `"error"`: An exception occurred during task processing.

### Thread Management Operations
The `ThreadsClient` [libs/sdk-py/langgraph_sdk/_async/threads.py:31-44]() (and `SyncThreadsClient` [libs/sdk-py/langgraph_sdk/_sync/threads.py:31-43]()) handles session lifecycles:
- **Creation**: Threads can be created with a specific `thread_id`, metadata, graph association, and `if_exists` conflict resolution rules [libs/sdk-py/langgraph_sdk/_async/threads.py:102-177]().
- **TTL (Time-to-Live)**: Threads can be configured with an optional TTL and strategy to automatically prune old state [libs/sdk-py/langgraph_sdk/_async/threads.py:125-174]().
- **Retrieval**: Fetch thread metadata and properties by ID [libs/sdk-py/langgraph_sdk/_async/threads.py:49-100]().

Sources: [libs/sdk-py/langgraph_sdk/_async/threads.py:31-177]()

---

## Checkpoint History and State Access

Every transition in a thread's state is captured as a checkpoint, enabling time-travel, replays, and history inspection.

- `get_state`: Retrieves the current state or state at a specific `checkpoint_id` [libs/sdk-py/tests/test_threads_client.py:70-108]().
- `get_history`: Returns an iterator or list of thread states representing the timeline of the thread [libs/sdk-py/tests/test_threads_client.py:111-129]().

**Thread Persistence and Checkpointing Mapping**
```mermaid
graph TD
    subgraph "Natural_Language_Space"
        Session["Conversation History"]
    end

    subgraph "Code_Entity_Space"
        TC["ThreadsClient"]
        State["ThreadState"]
        History["get_history"]
        Route["/threads/{thread_id}/state"]
        
        Session --> TC
        TC -- "get_state()" --> Route
        Route --> State
        TC -- "get_history()" --> History
        History --> State
    end
```
Sources: [libs/sdk-py/langgraph_sdk/_async/threads.py:49-100](), [libs/sdk-py/tests/test_threads_client.py:70-129]()

---

## Data Models and Schemas

The interaction between Assistants and Threads is governed by typed schemas exchanged over the API client.

| Class | Description | Key Fields |
| :--- | :--- | :--- |
| `Assistant` | Configured graph instance [libs/sdk-py/langgraph_sdk/_async/assistants.py:29-41]() | `assistant_id`, `graph_id`, `config`, `metadata` |
| `Thread` | Stateful session [libs/sdk-py/langgraph_sdk/_async/threads.py:31-44]() | `thread_id`, `status`, `metadata`, `created_at` |
| `ThreadState` | Snapshot of thread state [libs/sdk-py/tests/test_threads_client.py:70-108]() | `values`, `next`, `checkpoint_id`, `metadata` |
| `Checkpoint` | Internal persistence marker [libs/sdk-py/tests/test_threads_client.py:16-21]() | `thread_id`, `checkpoint_ns`, `checkpoint_id` |

Sources: [libs/sdk-py/langgraph_sdk/_async/assistants.py:29-41](), [libs/sdk-py/langgraph_sdk/_async/threads.py:31-44](), [libs/sdk-py/tests/test_threads_client.py:16-108]()

---

## Interaction Flow: Runs on Threads

While Assistants and Threads define configuration and session persistence, a **Run** executes the graph logic within a thread context:
1. **Selection**: The system loads assistant configuration [libs/sdk-py/langgraph_sdk/_async/assistants.py:46-91]().
2. **Context Resolution**: The thread provides the latest execution checkpoint [libs/sdk-py/tests/test_threads_client.py:70-108]().
3. **Execution**: The graph processes inputs and creates new states.

Sources: [libs/sdk-py/langgraph_sdk/_async/assistants.py:46-91](), [libs/sdk-py/langgraph_sdk/_async/threads.py:49-100]()

---

# Page: Runs

# Runs

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [libs/sdk-py/langgraph_sdk/_async/runs.py](libs/sdk-py/langgraph_sdk/_async/runs.py)
- [libs/sdk-py/langgraph_sdk/_sync/runs.py](libs/sdk-py/langgraph_sdk/_sync/runs.py)
- [libs/sdk-py/tests/test_api_parity.py](libs/sdk-py/tests/test_api_parity.py)
- [libs/sdk-py/tests/test_runs_client.py](libs/sdk-py/tests/test_runs_client.py)

</details>



This page documents the **Runs** resource in the LangGraph Server API and client SDKs (`RunsClient` and `SyncRunsClient`), covering execution semantics, streaming modes, run status lifecycles, cancellation handling, and multitask concurrency strategies.

## Overview of Run Execution

A **Run** represents a single invocation of a LangGraph assistant. It is the primary resource for executing graph logic, whether statefully (associated with a `Thread`) or statelessly. Runs provide the interface for streaming execution data, managing lifecycle states, and handling concurrent execution strategies.

Runs are managed via `RunsClient` (async) or `SyncRunsClient` (sync) [libs/sdk-py/langgraph_sdk/_async/runs.py:56-57](), [libs/sdk-py/langgraph_sdk/_sync/runs.py:56-68](). A run can be triggered as a background task, a blocking wait, or a streaming response. When created, it executes the graph associated with an `Assistant` using the provided input, configuration, and optional control commands.

**Run Initialization Flow**
```mermaid
graph TD
    Client["LangGraphClient"] -- "runs.create() / runs.stream()" --> RunsClient["RunsClient"]
    RunsClient -- "HTTP POST /threads/{id}/runs" --> API["LangGraph API Endpoint"]
    API -- "Validate Schema" --> RunCreate["RunCreate"]
    RunCreate -- "Initialize Task" --> Execution["Pregel Execution Engine"]
    Execution -- "Update Status" --> RunObj["Run"]
    
    subgraph "Code Entities"
        RunsClient["langgraph_sdk._async.runs.RunsClient"]
        RunCreate["langgraph_sdk.schema.RunCreate"]
        RunObj["langgraph_sdk.schema.Run"]
    end
```
Sources: [libs/sdk-py/langgraph_sdk/_async/runs.py:56-71](), [libs/sdk-py/langgraph_sdk/_sync/runs.py:56-68]()

## Streaming Modes and Protocol

LangGraph supports multiple streaming modes that determine what data is pushed to the client during execution. These are defined by the `StreamMode` type [libs/sdk-py/langgraph_sdk/_async/runs.py:39]().

| Mode | Description |
| :--- | :--- |
| `values` | Streams the full state of the graph after each step. |
| `updates` | Streams only the incremental updates applied to the state in the current step. |
| `messages` | Streams message objects, often used for chat interfaces. |
| `events` | Streams fine-grained events occurring during execution (v2 events). |
| `debug` | Streams detailed internal execution information for troubleshooting. |
| `custom` | Streams user-defined custom events. |

### SSE Protocol and v2 Wrapping
Streaming is implemented using Server-Sent Events (SSE). The SDK provides a `version="v2"` option in the `stream` method which wraps the raw SSE stream using `_wrap_stream_v2` (async) [libs/sdk-py/langgraph_sdk/_async/runs.py:46-54]() or `_wrap_stream_v2_sync` (sync) [libs/sdk-py/langgraph_sdk/_sync/runs.py:46-54]() to convert each event to a standardized v2 dictionary via `_sse_to_v2_dict`.

**Streaming Wrapper Logic**
```mermaid
graph TD
    RawStream["Iterator[StreamPart]"] -- "input" --> WrapSync["_wrap_stream_v2_sync"]
    AsyncRaw["AsyncIterator[StreamPart]"] -- "input" --> WrapAsync["_wrap_stream_v2"]
    WrapSync -- "_sse_to_v2_dict()" --> V2Sync["Iterator[StreamPartV2]"]
    WrapAsync -- "_sse_to_v2_dict()" --> V2Async["AsyncIterator[StreamPartV2]"]

    subgraph "Code Entities"
        WrapSync["langgraph_sdk._sync.runs._wrap_stream_v2_sync"]
        WrapAsync["langgraph_sdk._async.runs._wrap_stream_v2"]
    end
```
Sources: [libs/sdk-py/langgraph_sdk/_async/runs.py:46-54](), [libs/sdk-py/langgraph_sdk/_sync/runs.py:46-54]()

## Run Status Lifecycle and Cancellation

A run transitions through several statuses defined by the `RunStatus` literal [libs/sdk-py/langgraph_sdk/_async/runs.py:38]().

**Run State Transitions**
```mermaid
stateDiagram-v2
    [*] --> pending: Run Created
    pending --> running: Execution Starts
    running --> success: Execution Completes
    running --> error: Exception Raised
    running --> interrupted: Manual Stop / Breakpoint
    running --> timeout: Max Duration Exceeded
    interrupted --> running: Resume with Command
    error --> [*]
    success --> [*]
```

Runs can be cancelled or joined with robust reconnect and error handling. For instance, `wait()` handles connection drops mid-read or connection refusals by attempting reconnects with backoff, issuing a bodyless `GET` to the join URL [libs/sdk-py/tests/test_runs_client.py:18-69]().

Sources: [libs/sdk-py/langgraph_sdk/_async/runs.py:38](), [libs/sdk-py/tests/test_runs_client.py:18-69]()

## Multitask Strategies

When multiple runs are triggered on the same `Thread`, the server applies a `MultitaskStrategy` to handle the concurrency [libs/sdk-py/langgraph_sdk/_async/runs.py:31]().

| Strategy | Behavior |
| :--- | :--- |
| `reject` | Reject new tasks when the thread is busy. |
| `interrupt` | Interrupt current task to start the new one. |
| `rollback` | Roll back current task and start the new one. |
| `enqueue` | Queue the new task to run after the current one finishes. |

Sources: [libs/sdk-py/langgraph_sdk/_async/runs.py:31]()

## Key Classes and Methods

### `RunsClient` and `SyncRunsClient`
Defined in `langgraph_sdk._async.runs` [libs/sdk-py/langgraph_sdk/_async/runs.py:56-57]() and `langgraph_sdk._sync.runs` [libs/sdk-py/langgraph_sdk/_sync/runs.py:56-68](), these client classes provide identical public method signatures verified via API parity tests [libs/sdk-py/tests/test_api_parity.py:69-134]().
- `create`: Initiates a run and returns metadata.
- `stream`: Streams run output across multiple modes (`v1` or `v2`).
- `wait`: Blocks until completion, with automatic reconnection and error propagation support [libs/sdk-py/tests/test_runs_client.py:60-184]().
- `cancel`: Cancels an active run.

Sources: [libs/sdk-py/langgraph_sdk/_async/runs.py:56-71](), [libs/sdk-py/langgraph_sdk/_sync/runs.py:56-68](), [libs/sdk-py/tests/test_api_parity.py:69-134](), [libs/sdk-py/tests/test_runs_client.py:60-184]()

---

# Page: Cron Jobs

# Cron Jobs

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [libs/sdk-py/langgraph_sdk/_async/cron.py](libs/sdk-py/langgraph_sdk/_async/cron.py)
- [libs/sdk-py/langgraph_sdk/_sync/cron.py](libs/sdk-py/langgraph_sdk/_sync/cron.py)
- [libs/sdk-py/tests/test_crons_client.py](libs/sdk-py/tests/test_crons_client.py)

</details>



## Purpose and Scope

Cron jobs in LangGraph provide scheduled, recurring execution of assistants. This page documents the cron job data model, API operations, and SDK client methods for managing scheduled tasks via `CronClient` [libs/sdk-py/langgraph_sdk/_async/cron.py:34-57]() and `SyncCronClient` [libs/sdk-py/langgraph_sdk/_sync/cron.py:34-51](). Cron jobs allow for both stateful execution (within a persistent thread) and stateless execution (creating a new thread per run).

Sources: [libs/sdk-py/langgraph_sdk/_async/cron.py:34-57](), [libs/sdk-py/langgraph_sdk/_sync/cron.py:34-51]()

---

## Cron Data Model

The cron resource represents a scheduled task. Key fields managed by `CronClient` [libs/sdk-py/langgraph_sdk/_async/cron.py:34-57]() and `SyncCronClient` [libs/sdk-py/langgraph_sdk/_sync/cron.py:34-51]() include:

| Field | Type | Description |
|-------|------|-------------|
| `assistant_id` | `str` | ID of the assistant to execute [libs/sdk-py/langgraph_sdk/_async/cron.py:65-65](). |
| `thread_id` | `str \| None` | Optional thread ID for stateful execution [libs/sdk-py/tests/test_crons_client.py:23-23](). |
| `schedule` | `str` | Cron expression (e.g., `0 0 * * *`) defining the schedule [libs/sdk-py/langgraph_sdk/_async/cron.py:67-67](). |
| `input` | `Input \| None` | Run parameters passed to each execution [libs/sdk-py/langgraph_sdk/_async/cron.py:68-68](). |
| `end_time` | `datetime \| None` | Optional date to stop the recurring execution [libs/sdk-py/langgraph_sdk/_async/cron.py:108-108](). |
| `enabled` | `bool \| None` | Whether the cron job is currently active [libs/sdk-py/langgraph_sdk/_async/cron.py:109-109](). |
| `timezone` | `str \| tzinfo \| None` | IANA timezone or `tzinfo` for the cron schedule [libs/sdk-py/langgraph_sdk/_async/cron.py:110-110](). |
| `multitask_strategy` | `str \| None` | Strategy for handling concurrent tasks (`'reject'`, `'interrupt'`, `'rollback'`, `'enqueue'`) [libs/sdk-py/langgraph_sdk/_async/cron.py:106-107](). |

Sources: [libs/sdk-py/langgraph_sdk/_async/cron.py:62-117](), [libs/sdk-py/langgraph_sdk/_sync/cron.py:56-110](), [libs/sdk-py/tests/test_crons_client.py:19-30]()

---

## Cron Job Execution Model

The following diagram illustrates how the `CronClient` and `SyncCronClient` interact with HTTP transport to manage scheduled runs.

### Natural Language to Code Entity Space: Execution Flow

```mermaid
graph TB
    subgraph "ClientSpace[langgraph_sdk]"
        CC["CronClient"]
        SCC["SyncCronClient"]
        HC["HttpClient"]
        SHC["SyncHttpClient"]
    end

    subgraph "TransportSpace"
        ReqPost["POST_ThreadsCrons"]
        ReqPostGlobal["POST_RunsCrons"]
    end

    CC -->|".create_for_thread()"| HC
    CC -->|".create()"| HC
    SCC -->|".create_for_thread()"| SHC
    SCC -->|".create()"| SHC

    HC -->| "HTTP POST" | ReqPost
    HC -->| "HTTP POST" | ReqPostGlobal
    SHC -->| "HTTP POST" | ReqPost
    SHC -->| "HTTP POST" | ReqPostGlobal
```

Sources: [libs/sdk-py/langgraph_sdk/_async/cron.py:62-163](), [libs/sdk-py/langgraph_sdk/_sync/cron.py:56-163](), [libs/sdk-py/tests/test_crons_client.py:33-128]()

---

## Stateful vs Stateless Crons

### Stateful Crons
Stateful crons execute within a persistent thread.
- **`thread_id`**: Required and passed in the route path [libs/sdk-py/tests/test_crons_client.py:40-40]().
- **Method**: `CronClient.create_for_thread` [libs/sdk-py/langgraph_sdk/_async/cron.py:62-86]() or `SyncCronClient.create_for_thread` [libs/sdk-py/langgraph_sdk/_sync/cron.py:56-80]().

### Stateless Crons
Stateless crons trigger runs without requiring a pre-existing persistent thread identifier in the route path.
- **Method**: `CronClient.create` [libs/sdk-py/langgraph_sdk/_async/cron.py:100-125]() (or equivalent sync endpoint).

Sources: [libs/sdk-py/langgraph_sdk/_async/cron.py:62-86](), [libs/sdk-py/langgraph_sdk/_sync/cron.py:56-80](), [libs/sdk-py/tests/test_crons_client.py:40-40](), [libs/sdk-py/tests/test_crons_client.py:106-106]()

---

## Schedule and Timezone Management

The `schedule` string follows standard cron syntax [libs/sdk-py/langgraph_sdk/_async/cron.py:93-94](). Schedules are interpreted in UTC unless a `timezone` is specified [libs/sdk-py/langgraph_sdk/_async/cron.py:93-94](). The `timezone` parameter accepts strings (e.g. `'America/New_York'`) or `datetime.tzinfo` instances [libs/sdk-py/langgraph_sdk/_async/cron.py:110-110]().

Sources: [libs/sdk-py/langgraph_sdk/_async/cron.py:93-94](), [libs/sdk-py/langgraph_sdk/_async/cron.py:110-110](), [libs/sdk-py/langgraph_sdk/_async/cron.py:163-163]()

---

## CronClient SDK Interface

### Class Association Diagram

```mermaid
classDiagram
    class CronClient {
        +HttpClient http
        +create_for_thread(thread_id, assistant_id, schedule, ...) Run
    }
    class SyncCronClient {
        +SyncHttpClient http
        +create_for_thread(thread_id, assistant_id, schedule, ...) Run
    }
    class HttpClient {
        +post(url, json)
    }
    class SyncHttpClient {
        +post(url, json)
    }
    CronClient --> HttpClient : uses
    SyncCronClient --> SyncHttpClient : uses
```

Sources: [libs/sdk-py/langgraph_sdk/_async/cron.py:34-60](), [libs/sdk-py/langgraph_sdk/_sync/cron.py:34-54]()

### Key Methods and Examples

#### Create Cron for Thread (Async)
```python
cron_result = await cron_client.create_for_thread(
    thread_id="thread_123",
    assistant_id="asst_123",
    schedule="0 0 * * *",
    end_time=end_time
)
```
Sources: [libs/sdk-py/tests/test_crons_client.py:56-62](), [libs/sdk-py/tests/test_crons_client.py:89-96]()

#### Create Cron for Thread (Sync)
```python
cron_result = cron_client.create_for_thread(
    thread_id="thread_123",
    assistant_id="asst_123",
    schedule="0 0 * * *"
)
```
Sources: [libs/sdk-py/tests/test_crons_client.py:183-189]()

---

## Payload and Execution Control

Payload attributes include:
- **`input`**: Initial graph input [libs/sdk-py/langgraph_sdk/_async/cron.py:95-95]().
- **`config`**: Assistant configuration [libs/sdk-py/langgraph_sdk/_async/cron.py:97-97]().
- **`context`**: Static context [libs/sdk-py/langgraph_sdk/_async/cron.py:98-99]().
- **`durability`**: Level for the run (`'sync'`, `'async'`, or `'exit'`), replacing the deprecated `checkpoint_during` [libs/sdk-py/langgraph_sdk/_async/cron.py:114-117]().
- **`multitask_strategy`**: Multitask strategy (`'reject'`, `'interrupt'`, `'rollback'`, or `'enqueue'`) [libs/sdk-py/langgraph_sdk/_async/cron.py:106-107]().
- **`end_time`**: Stop time for recurring execution [libs/sdk-py/langgraph_sdk/_async/cron.py:108-108]().

Sources: [libs/sdk-py/langgraph_sdk/_async/cron.py:95-117](), [libs/sdk-py/langgraph_sdk/_sync/cron.py:89-109](), [libs/sdk-py/tests/test_crons_client.py:43-46]()

---

# Page: Store API

# Store API

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [libs/checkpoint-postgres/langgraph/store/postgres/aio.py](libs/checkpoint-postgres/langgraph/store/postgres/aio.py)
- [libs/checkpoint-postgres/langgraph/store/postgres/base.py](libs/checkpoint-postgres/langgraph/store/postgres/base.py)
- [libs/checkpoint-postgres/tests/conftest.py](libs/checkpoint-postgres/tests/conftest.py)
- [libs/checkpoint-postgres/tests/test_async_store.py](libs/checkpoint-postgres/tests/test_async_store.py)
- [libs/checkpoint-postgres/tests/test_store.py](libs/checkpoint-postgres/tests/test_store.py)
- [libs/checkpoint/langgraph/store/base/__init__.py](libs/checkpoint/langgraph/store/base/__init__.py)
- [libs/checkpoint/langgraph/store/base/batch.py](libs/checkpoint/langgraph/store/base/batch.py)
- [libs/checkpoint/langgraph/store/base/embed.py](libs/checkpoint/langgraph/store/base/embed.py)
- [libs/checkpoint/langgraph/store/memory/__init__.py](libs/checkpoint/langgraph/store/memory/__init__.py)
- [libs/checkpoint/tests/test_store.py](libs/checkpoint/tests/test_store.py)
- [libs/sdk-py/langgraph_sdk/_async/client.py](libs/sdk-py/langgraph_sdk/_async/client.py)
- [libs/sdk-py/langgraph_sdk/_async/store.py](libs/sdk-py/langgraph_sdk/_async/store.py)
- [libs/sdk-py/langgraph_sdk/_sync/client.py](libs/sdk-py/langgraph_sdk/_sync/client.py)
- [libs/sdk-py/langgraph_sdk/_sync/store.py](libs/sdk-py/langgraph_sdk/_sync/store.py)
- [libs/sdk-py/langgraph_sdk/cache.py](libs/sdk-py/langgraph_sdk/cache.py)
- [libs/sdk-py/langgraph_sdk/runtime.py](libs/sdk-py/langgraph_sdk/runtime.py)
- [libs/sdk-py/tests/test_cache.py](libs/sdk-py/tests/test_cache.py)

</details>



## Purpose and Scope

The Store API provides cross-thread persistent storage, long-term memory, hierarchical namespace scoping, and optional vector search capabilities across LangGraph applications [libs/checkpoint/langgraph/store/base/__init__.py:1-10](). This page documents the core `BaseStore` interface, asynchronous batching infrastructure, implementation backends (`InMemoryStore`, `AsyncPostgresStore`), data types (`Item`, `SearchItem`, `GetOp`, `PutOp`, `SearchOp`), vector embeddings integration, remote SDK clients, and server-side runtime authorization patterns [libs/checkpoint/langgraph/store/base/__init__.py:7-10](), [libs/checkpoint-postgres/langgraph/store/postgres/aio.py:42-43](), [libs/checkpoint/langgraph/store/memory/__init__.py:136-181]().

Sources: [libs/checkpoint/langgraph/store/base/__init__.py:1-10](), [libs/checkpoint-postgres/langgraph/store/postgres/aio.py:42-43](), [libs/checkpoint/langgraph/store/memory/__init__.py:136-181]()

---

## Architecture Overview and Class Hierarchy

The storage system is structured around an abstract base interface (`BaseStore`) which defines synchronous and asynchronous batch processing contracts (`batch` and `abatch`) [libs/checkpoint/langgraph/store/base/__init__.py:7-10](). Concrete subclasses implement specific backend storage mechanisms, such as `InMemoryStore` or database-backed adapters like `AsyncPostgresStore` [libs/checkpoint-postgres/langgraph/store/postgres/aio.py:42-43](), [libs/checkpoint/langgraph/store/memory/__init__.py:136-181](). The `AsyncBatchedBaseStore` middleware provides automatic background queueing and batching for asynchronous operations [libs/checkpoint/langgraph/store/base/batch.py:59-68]().

### Diagram: Store Class Hierarchy and Backend Mapping (Code Entity Space)

```mermaid
classDiagram
    direction LR
    class "BaseStore" as BS {
        <<interface>>
        +batch(ops: Iterable[Op]) list[Result]
        +abatch(ops: Iterable[Op]) list[Result]
    }
    class "AsyncBatchedBaseStore" as ABBS {
        -_loop: AbstractEventLoop
        -_aqueue: asyncio.Queue
        -_task: asyncio.Task
        +aget(namespace, key) Item
        +aput(namespace, key, value)
        +asearch(namespace_prefix)
    }
    class "InMemoryStore" as IMS {
        -_data: dict
        -_vectors: dict
        +batch(ops)
    }
    class "AsyncPostgresStore" as APS {
        +conn: AsyncConnectionPool
        +pipe: AsyncPipeline
        +abatch(ops)
    }

    BS <|-- ABBS
    ABBS <|-- IMS
    ABBS <|-- APS
```
Sources: [libs/checkpoint/langgraph/store/base/__init__.py:7-10](), [libs/checkpoint/langgraph/store/base/batch.py:58-68](), [libs/checkpoint/langgraph/store/memory/__init__.py:136-181](), [libs/checkpoint-postgres/langgraph/store/postgres/aio.py:42-43]()

---

## Namespace Model

Items stored within the Store API are organized into **namespaces** represented as tuples of strings `tuple[str, ...]` [libs/checkpoint/langgraph/store/base/__init__.py:57-59](). Namespaces provide hierarchical categorization [libs/checkpoint/langgraph/store/base/__init__.py:3-4](), ensuring logical isolation between different users, tenants, or application modules (e.g., `("documents", "user123")`) [libs/checkpoint/langgraph/store/base/__init__.py:59]().

| Concept | Python Type | Code Representation / Example |
|---|---|---|
| **Namespace** | `tuple[str, ...]` | `("users", "profile123")` [libs/checkpoint/langgraph/store/base/__init__.py:59]() |
| **Key** | `str` | `"preferences"` [libs/checkpoint/langgraph/store/base/__init__.py:56]() |
| **Item** | `Item` | Stored key-value container with metadata [libs/checkpoint/langgraph/store/base/__init__.py:51-62]() |

Namespaces prevent key collisions across distinct scopes and support prefix/suffix matching via `ListNamespacesOp` [libs/checkpoint/langgraph/store/base/batch.py:167-194]().

Sources: [libs/checkpoint/langgraph/store/base/__init__.py:51-115](), [libs/checkpoint/langgraph/store/base/batch.py:141-194]()

---

## Data Models

The Store API defines several key data models for representing items and operations:

- **`Item`**: Encapsulates a stored dictionary value (`value`), unique identifier (`key`), hierarchical path (`namespace`), creation timestamp (`created_at`), and update timestamp (`updated_at`) [libs/checkpoint/langgraph/store/base/__init__.py:51-89]().
- **`SearchItem`**: Extends `Item` with a `score` attribute representing relevance or similarity in vector search queries [libs/checkpoint/langgraph/store/base/__init__.py:118-149]().
- **`GetOp`**: A `NamedTuple` representing a point lookup by `namespace` and `key`, supporting TTL refresh configuration (`refresh_ttl`) [libs/checkpoint/langgraph/store/base/__init__.py:157-200]().
- **`SearchOp`**: A `NamedTuple` specifying a prefix search with optional filtering dictionary, text query, pagination limits, and offsets [libs/checkpoint/langgraph/store/base/__init__.py:203-231]().
- **`PutOp`**: Represents a write or delete operation. Setting `value=None` deletes the targeted item [libs/checkpoint/langgraph/store/base/batch.py:164]().

Sources: [libs/checkpoint/langgraph/store/base/__init__.py:51-231](), [libs/checkpoint/langgraph/store/base/batch.py:146-165]()

---

## Core Operations and Data Flow

Operations are batched via internal queues when using `AsyncBatchedBaseStore` (`aget`, `aput`, `asearch`), which coordinates background tasks (`_run`) to bundle concurrent calls into efficient batch executions [libs/checkpoint/langgraph/store/base/batch.py:59-155]().

### Diagram: Async Batched Operation Flow (Code Entity Space)

```mermaid
sequenceDiagram
    autonumber
    participant User as "UserCode"
    participant ABS as "AsyncBatchedBaseStore"
    participant Q as "asyncio.Queue"
    participant Task as "_run()"
    participant Store as "InMemoryStore"

    User->>ABS: "aget(namespace, key)"
    ABS->>ABS: "_ensure_task()"
    ABS->>Q: "put_nowait((fut, GetOp))"
    Note over ABS,Task: "Background event loop processes queued operations"
    Task->>Q: "get()"
    Task->>Store: "abatch([ops])"
    Store-->>Task: "[ResultItems]"
    Task-->>User: "fut.set_result(Item)"
```
Sources: [libs/checkpoint/langgraph/store/base/batch.py:58-155](), [libs/checkpoint/langgraph/store/memory/__init__.py:206-215]()

---

## Vector Search, Indexing, and Embeddings

Stores can optionally index stored JSON documents for semantic vector search [libs/checkpoint/langgraph/store/base/__init__.py:3-4](). 

- **`ensure_embeddings`**: Utility function that wraps arbitrary sync or async embedding functions into LangChain's `Embeddings` interface or provider strings (e.g., `"openai:text-embedding-3-small"`) [libs/checkpoint/langgraph/store/base/embed.py:34-106]().
- **`EmbeddingsLambda`**: Converts custom Python callables (`EmbeddingsFunc` or `AEmbeddingsFunc`) into fully compatible LangChain embedding objects [libs/checkpoint/langgraph/store/base/embed.py:19-31, 109-160]().
- **`InMemoryStore`**: Maintains point vectors under `_vectors` and executes cosine similarity searches across namespace collections [libs/checkpoint/langgraph/store/memory/__init__.py:136-215]().
- **`AsyncPostgresStore` / `BasePostgresStore`**: Leverages `pgvector` extensions with configurable index types (`hnsw`, `ivfflat`, `flat`) and vector storage formats (`vector`, `halfvec`) [libs/checkpoint-postgres/langgraph/store/postgres/base.py:93-212](), [libs/checkpoint-postgres/langgraph/store/postgres/aio.py:42-43]().

Sources: [libs/checkpoint/langgraph/store/base/embed.py:1-160](), [libs/checkpoint/langgraph/store/memory/__init__.py:136-215](), [libs/checkpoint-postgres/langgraph/store/postgres/base.py:93-212](), [libs/checkpoint-postgres/langgraph/store/postgres/aio.py:42-43]()

---

## Client SDKs and Remote Store Access

The `langgraph_sdk` package provides client implementations (`StoreClient` and `SyncStoreClient`) for interacting with a deployed LangGraph agent server's store over HTTP [libs/sdk-py/langgraph_sdk/_async/client.py:143-161]().

- **`put_item`**: HTTP `PUT` request to `/store/items` validating namespace labels (disallowing periods `.` in labels) and sending payloads with optional search indexing configuration and TTL [libs/sdk-py/langgraph_sdk/_async/client.py:143-161]().
- **`get_item`**: HTTP `GET` request to `/store/items` with query parameters for `namespace` and `key`.
- **`delete_item`**: HTTP `DELETE` request to `/store/items`.
- **`search_items`**: HTTP POST/GET search queries against namespace prefixes with filtering and pagination parameters.

Sources: [libs/sdk-py/langgraph_sdk/_async/client.py:143-161]()

---

## Server Runtime and Authorization Patterns

Server-side graph execution environments provide access to the Store via runtime configurations, allowing nodes to read and write cross-thread memory bound to the execution context.

- **Authorization Patterns**: Access contexts paired with user attributes enable secure multi-tenant isolation where namespaces can be scoped dynamically based on authenticated user identifiers.

Sources: [libs/sdk-py/langgraph_sdk/_async/client.py:143-161]()

---

## TTL (Time-to-Live) Management

The Store API supports expiration of items using TTL (Time-to-Live) settings:
1. **Setting TTL**: Passed via `put` or `aput` operations in minutes or seconds [libs/checkpoint/langgraph/store/base/batch.py:134-154]().
2. **Refreshing TTL**: Read operations (`GetOp`, `SearchOp`) support `refresh_ttl` booleans to extend item validity upon access [libs/checkpoint/langgraph/store/base/__init__.py:194-200]().

Sources: [libs/checkpoint/langgraph/store/base/__init__.py:194-200](), [libs/checkpoint/langgraph/store/base/batch.py:134-154]()

---

# Page: Prebuilt Components

# Prebuilt Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [libs/langgraph/langgraph/graph/__init__.py](libs/langgraph/langgraph/graph/__init__.py)
- [libs/prebuilt/langgraph/prebuilt/__init__.py](libs/prebuilt/langgraph/prebuilt/__init__.py)
- [libs/prebuilt/langgraph/prebuilt/chat_agent_executor.py](libs/prebuilt/langgraph/prebuilt/chat_agent_executor.py)
- [libs/prebuilt/langgraph/prebuilt/tool_node.py](libs/prebuilt/langgraph/prebuilt/tool_node.py)
- [libs/prebuilt/langgraph/prebuilt/tool_validator.py](libs/prebuilt/langgraph/prebuilt/tool_validator.py)
- [libs/prebuilt/tests/test_deprecation.py](libs/prebuilt/tests/test_deprecation.py)
- [libs/prebuilt/tests/test_on_tool_call.py](libs/prebuilt/tests/test_on_tool_call.py)
- [libs/prebuilt/tests/test_react_agent.py](libs/prebuilt/tests/test_react_agent.py)
- [libs/prebuilt/tests/test_tool_node.py](libs/prebuilt/tests/test_tool_node.py)
- [libs/prebuilt/tests/test_tool_node_interceptor_unregistered.py](libs/prebuilt/tests/test_tool_node_interceptor_unregistered.py)
- [libs/prebuilt/tests/test_tool_node_validation_error_filtering.py](libs/prebuilt/tests/test_tool_node_validation_error_filtering.py)

</details>



Prebuilt components provide high-level abstractions for common LangGraph patterns, primarily focusing on tool-using agents and tool execution infrastructure. These components abstract away graph construction details while remaining fully customizable through parameters and hooks.

For low-level graph construction APIs, see [StateGraph API](#3.1) and [Functional API (@task and @entrypoint)](#3.2). For deployment of prebuilt agents, see [CLI and Deployment](#6).

**Sources:** [libs/prebuilt/langgraph/prebuilt/__init__.py:1-23]()

## Overview

The prebuilt components module exports several key classes and utility functions from `langgraph-prebuilt`:

| Component | Status | Purpose |
|-----------|--------|---------|
| `ToolNode` | Active | Execute tool calls with parallel execution, error handling, and injection [libs/prebuilt/langgraph/prebuilt/tool_node.py:18-38]() |
| `tools_condition` | Active | Utility function for conditional routing based on tool calls [libs/prebuilt/langgraph/prebuilt/tool_node.py:23]() |
| `InjectedState` | Active | Annotation for injecting graph state into tools [libs/prebuilt/langgraph/prebuilt/tool_node.py:19]() |
| `InjectedStore` | Active | Annotation for injecting persistent store into tools [libs/prebuilt/langgraph/prebuilt/tool_node.py:20]() |
| `ToolRuntime` | Active | Bundle of runtime context for tools [libs/prebuilt/langgraph/prebuilt/tool_node.py:21-22]() |
| `create_react_agent` | **Deprecated** | Build ReAct agents — use `langchain.agents.create_agent` instead [libs/prebuilt/langgraph/prebuilt/chat_agent_executor.py:53-116]() |
| `ValidationNode` | **Deprecated** | Validate tool calls against schemas — use `create_agent` with custom error handling [libs/prebuilt/langgraph/prebuilt/tool_validator.py:43-47]() |

> **Migration note:** `create_react_agent` and several related types (`AgentState`, `AgentStatePydantic`, `AgentStateWithStructuredResponse`) were moved to the `langchain` package as of `LangGraphDeprecatedSinceV10`. [libs/prebuilt/langgraph/prebuilt/chat_agent_executor.py:53-116]()

**Sources:** [libs/prebuilt/langgraph/prebuilt/__init__.py:1-23](), [libs/prebuilt/langgraph/prebuilt/chat_agent_executor.py:53-116](), [libs/prebuilt/langgraph/prebuilt/tool_validator.py:43-47]()

## Architecture: Prebuilt Components in Execution Pipeline

The following diagram bridges the gap between natural language/high-level agent concepts and the underlying code entities in the execution engine by mapping prebuilt classes to their runtime execution entities.

**Natural Language Space to Code Entity Space: Prebuilt Architecture**
```mermaid
graph TB
    subgraph "NaturalLanguageSpace"
        AgentConcept[""ReActAgentConcept""]
        ToolExecutionConcept[""ToolExecutionConcept""]
        StateInjectionConcept[""StateInjectionConcept""]
    end

    subgraph "CodeEntitySpace"
        CreateReactAgent[""create_react_agent()"""]
        ToolNode[""ToolNode""]
        ToolsCondition[""tools_condition()""]
        InjectedTypes[""InjectedState / InjectedStore / ToolRuntime""]
        StateGraph[""StateGraph""]
        Pregel[""Pregel""]
    end

    AgentConcept -->|"implementedby"| CreateReactAgent
    ToolExecutionConcept -->|"implementedby"| ToolNode
    StateInjectionConcept -->|"implementedby"| InjectedTypes

    CreateReactAgent -->|"builds"| StateGraph
    StateGraph -->|"compilesinto"| Pregel
    ToolNode -->|"executesin"| Pregel
    ToolsCondition -->|"routesin"| Pregel
```

**Sources:** [libs/prebuilt/langgraph/prebuilt/chat_agent_executor.py:1-116](), [libs/prebuilt/langgraph/prebuilt/tool_node.py:1-38]()

## 8.1. ReAct Agent (create_react_agent)

The `create_react_agent` function constructs a preconfigured ReAct (Reasoning and Acting) agent graph. It wires together an LLM node with prompt handling, pre/post model hooks, and tool execution infrastructure. It supports both standard messaging states and structured response generation.

For details, see [ReAct Agent (create_react_agent)](#8.1).

**Sources:** [libs/prebuilt/langgraph/prebuilt/chat_agent_executor.py:274-320]()

## 8.2. ToolNode and Tool Execution

`ToolNode` provides a robust execution environment for executing tool calls generated by language models. It handles parallel execution, argument injection (`InjectedState`, `InjectedStore`, `ToolRuntime`), validation error filtering, and custom interceptors via `wrap_tool_call`.

For details, see [ToolNode and Tool Execution](#8.2).

**Sources:** [libs/prebuilt/langgraph/prebuilt/tool_node.py:18-38]()

## 8.3. UI Integration

LangGraph supports UI-specific messaging primitives (`UIMessage`, `RemoveUIMessage`) and streaming utilities (`ToolCallTransformer`) to facilitate front-end integration. These allow tools and agents to stream updates directly to client UIs without contaminating the main LLM conversation history.

For details, see [UI Integration](#8.3).

**Sources:** [libs/prebuilt/langgraph/prebuilt/tool_node.py:63-70](), [libs/prebuilt/langgraph/prebuilt/_tool_call_transformer.py:1-20]()

---

# Page: ReAct Agent (create_react_agent)

# ReAct Agent (create_react_agent)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [libs/langgraph/langgraph/graph/__init__.py](libs/langgraph/langgraph/graph/__init__.py)
- [libs/langgraph/tests/conftest_checkpointer.py](libs/langgraph/tests/conftest_checkpointer.py)
- [libs/prebuilt/Makefile](libs/prebuilt/Makefile)
- [libs/prebuilt/langgraph/prebuilt/__init__.py](libs/prebuilt/langgraph/prebuilt/__init__.py)
- [libs/prebuilt/langgraph/prebuilt/chat_agent_executor.py](libs/prebuilt/langgraph/prebuilt/chat_agent_executor.py)
- [libs/prebuilt/langgraph/prebuilt/tool_node.py](libs/prebuilt/langgraph/prebuilt/tool_node.py)
- [libs/prebuilt/langgraph/prebuilt/tool_validator.py](libs/prebuilt/langgraph/prebuilt/tool_validator.py)
- [libs/prebuilt/tests/any_str.py](libs/prebuilt/tests/any_str.py)
- [libs/prebuilt/tests/conftest.py](libs/prebuilt/tests/conftest.py)
- [libs/prebuilt/tests/memory_assert.py](libs/prebuilt/tests/memory_assert.py)
- [libs/prebuilt/tests/messages.py](libs/prebuilt/tests/messages.py)
- [libs/prebuilt/tests/test_deprecation.py](libs/prebuilt/tests/test_deprecation.py)
- [libs/prebuilt/tests/test_on_tool_call.py](libs/prebuilt/tests/test_on_tool_call.py)
- [libs/prebuilt/tests/test_react_agent.py](libs/prebuilt/tests/test_react_agent.py)
- [libs/prebuilt/tests/test_tool_node.py](libs/prebuilt/tests/test_tool_node.py)
- [libs/prebuilt/tests/test_tool_node_interceptor_unregistered.py](libs/prebuilt/tests/test_tool_node_interceptor_unregistered.py)
- [libs/prebuilt/tests/test_tool_node_validation_error_filtering.py](libs/prebuilt/tests/test_tool_node_validation_error_filtering.py)

</details>



This page documents the `create_react_agent` factory function, which constructs a prebuilt ReAct (Reasoning and Acting) agent graph. This function provides a high-level API for creating agents that loop between calling a language model and executing tools until a stopping condition is met.

**Scope**: This page covers the `create_react_agent` factory function, its parameters, the generated graph structure, and execution patterns. For details on tool execution mechanics, see [8.2 ToolNode and Tool Execution]().

**Note**: `create_react_agent` is part of the `langgraph-prebuilt` package. It utilizes the `StateGraph` API to orchestrate interactions between LLMs and tools. [libs/prebuilt/langgraph/prebuilt/chat_agent_executor.py:787-828]()

---

## Factory Function Overview

The `create_react_agent` function signature:

```python
def create_react_agent(
    model: LanguageModelLike | Callable,
    tools: Sequence[BaseTool | Callable] | ToolNode,
    *,
    prompt: Prompt | None = None,
    response_format: StructuredResponseSchema | tuple[str, StructuredResponseSchema] | None = None,
    pre_model_hook: RunnableLike | None = None,
    post_model_hook: RunnableLike | None = None,
    state_schema: StateSchemaType | None = None,
    context_schema: type[Any] | None = None,
    checkpointer: Checkpointer | None = None,
    store: BaseStore | None = None,
    interrupt_before: list[str] | None = None,
    interrupt_after: list[str] | None = None,
    debug: bool = False,
    version: Literal["v1", "v2"] = "v2",
    name: str | None = None,
) -> CompiledStateGraph
```

Sources: [libs/prebuilt/langgraph/prebuilt/chat_agent_executor.py:278-308]()

---

## Graph Architecture

### Basic Graph Structure and Code Entity Mapping

The `create_react_agent` function constructs a `StateGraph` with specific node names tied to internal functions within `chat_agent_executor.py`.

```mermaid
graph TB
    START(("START"))
    PRE["pre_model_hook<br/>(RunnableLike)"]
    AGENT["agent<br/>(call_model / acall_model)"]
    POST["post_model_hook<br/>(RunnableLike)"]
    TOOLS["tools<br/>(ToolNode)"]
    STRUCT["generate_structured_response<br/>(RunnableCallable)"]
    END_(("END"))
    
    START --> PRE
    PRE --> AGENT
    AGENT --> POST
    POST --> TOOLS
    TOOLS --> AGENT
    POST --> STRUCT
    STRUCT --> END_
    POST --> END_
    
    style AGENT fill:#f9f9f9
    style TOOLS fill:#f9f9f9
```

**Diagram: Generated Graph Node Structure and Code Mapping**

The actual edges depend on optional parameters:
- `pre_model_hook`: If provided, becomes the entry point; otherwise `agent` is the entry point. [libs/prebuilt/langgraph/prebuilt/chat_agent_executor.py:876-881]()
- `post_model_hook`: If provided, inserted after `agent` node. [libs/prebuilt/langgraph/prebuilt/chat_agent_executor.py:890-895]()
- `response_format`: If provided, adds `generate_structured_response` node as terminal node. [libs/prebuilt/langgraph/prebuilt/chat_agent_executor.py:898-910]()

Sources: [libs/prebuilt/langgraph/prebuilt/chat_agent_executor.py:787-828](), [libs/prebuilt/langgraph/prebuilt/chat_agent_executor.py:861-915]()

### Execution Flow with Conditionals

```mermaid
graph TB
    START(("START"))
    ENTRY{{"Entry Point"}}
    PRE["pre_model_hook"]
    AGENT["agent"]
    POST["post_model_hook"]
    COND{{"should_continue<br/>tools_condition"}}
    POST_COND{{"post_model_hook_router"}}
    TOOLS["tools (ToolNode)"]
    STRUCT["generate_structured_response"]
    END_(("END"))
    
    START --> ENTRY
    ENTRY -->|"pre_model_hook exists"| PRE
    ENTRY -->|"no pre_model_hook"| AGENT
    PRE --> AGENT
    AGENT --> COND
    COND -->|"tool_calls present<br/>version=v1"| TOOLS
    COND -->|"tool_calls present<br/>version=v2<br/>post_model_hook exists"| POST
    COND -->|"tool_calls present<br/>version=v2<br/>no post_model_hook"| TOOLS
    COND -->|"no tool_calls<br/>response_format exists"| STRUCT
    COND -->|"no tool_calls<br/>no response_format"| END_
    POST --> POST_COND
    POST_COND -->|"pending tool calls"| TOOLS
    POST_COND -->|"response_format exists"| STRUCT
    POST_COND -->|"otherwise"| END_
    TOOLS --> AGENT
    STRUCT --> END_
    
    style AGENT fill:#f9f9f9
    style TOOLS fill:#f9f9f9
```

**Diagram: ReAct Agent Execution Flow with Routing Logic**

The `should_continue` function routes execution based on the last message's `tool_calls` attribute:
- If tool calls exist → route to tools. [libs/prebuilt/langgraph/prebuilt/chat_agent_executor.py:843-859]()
- If no tool calls and `response_format` provided → route to structured response generation. [libs/prebuilt/langgraph/prebuilt/chat_agent_executor.py:837-839]()
- Otherwise → `END`. [libs/prebuilt/langgraph/prebuilt/chat_agent_executor.py:841]()

Sources: [libs/prebuilt/langgraph/prebuilt/chat_agent_executor.py:831-860](), [libs/prebuilt/langgraph/prebuilt/chat_agent_executor.py:917-943]()

---

## Agent State Schema

### Default State: AgentState

The default state schema used when `state_schema` is not provided:

```python
class AgentState(TypedDict):
    messages: Annotated[Sequence[BaseMessage], add_messages]
    remaining_steps: NotRequired[RemainingSteps]
```

- **`messages`**: Message list with `add_messages` reducer for automatic message aggregation. [libs/prebuilt/langgraph/prebuilt/chat_agent_executor.py:60]()
- **`remaining_steps`**: Managed channel that tracks remaining execution steps. [libs/prebuilt/langgraph/prebuilt/chat_agent_executor.py:62]()

Sources: [libs/prebuilt/langgraph/prebuilt/chat_agent_executor.py:53-62]()

### Custom State Schemas

Custom state schemas must include `messages` and `remaining_steps` keys. Both `TypedDict` and Pydantic `BaseModel` schemas are supported. [libs/prebuilt/langgraph/prebuilt/chat_agent_executor.py:538-552]()

```python
# TypedDict example
class CustomState(AgentState):
    user_id: str
    context: dict

# Pydantic example  
class CustomStatePydantic(AgentStatePydantic):
    user_id: str
    context: dict = {}
```

The function validates that required keys exist when `state_schema` is provided, raising `ValueError` if keys are missing. [libs/prebuilt/langgraph/prebuilt/chat_agent_executor.py:548-552]()

**InjectedState Handling**: When using `InjectedState` on tool parameters with `NotRequired` fields in a `TypedDict` state, `ToolNode` handles missing fields by injecting `None` instead of raising a `KeyError`.

Sources: [libs/prebuilt/langgraph/prebuilt/chat_agent_executor.py:538-552]()

---

## Model Configuration

### Static Model

A static model is provided directly as a `BaseChatModel` instance or string identifier. [libs/prebuilt/langgraph/prebuilt/chat_agent_executor.py:568-588]()

```python
# ChatModel instance
agent = create_react_agent(ChatOpenAI(model="gpt-4"), tools)

# String identifier (requires langchain package)
agent = create_react_agent("openai:gpt-4", tools)
```

The function automatically binds tools to the model unless already bound via `model.bind_tools()`. [libs/prebuilt/langgraph/prebuilt/chat_agent_executor.py:587-588]()

Sources: [libs/prebuilt/langgraph/prebuilt/chat_agent_executor.py:568-588]()

### Dynamic Model Selection

A callable can be provided that returns a model based on runtime state and context:

```python
def select_model(state: AgentState, runtime: Runtime[ModelContext]) -> BaseChatModel:
    model_name = runtime.context.model_name
    if model_name == "gpt-4":
        return ChatOpenAI(model="gpt-4").bind_tools(tools)
    else:
        return ChatOpenAI(model="gpt-3.5-turbo").bind_tools(tools)

agent = create_react_agent(select_model, tools, context_schema=ModelContext)
```

The callable receives `state` and `runtime`. [libs/prebuilt/langgraph/prebuilt/chat_agent_executor.py:563-567]() Both sync and async callables are supported. The function detects async callables via `inspect.iscoroutinefunction()` and uses appropriate async resolution. [libs/prebuilt/langgraph/prebuilt/chat_agent_executor.py:599-618]()

Sources: [libs/prebuilt/langgraph/prebuilt/chat_agent_executor.py:563-618]()

### Model Resolution Flow and Code Entities

```mermaid
graph TB
    INPUT{{"model parameter"}}
    STR["String identifier"]
    INIT["init_chat_model"]
    STATIC["Static ChatModel"]
    BIND["_should_bind_tools"]
    DYN["Dynamic callable"]
    DETECT{{"inspect.iscoroutinefunction"}}
    SYNC_RES["_resolve_model"]
    ASYNC_RES["_aresolve_model"]
    PROMPT["_get_prompt_runnable"]
    
    INPUT -->|"str"| STR
    INPUT -->|"ChatModel/Runnable"| STATIC
    INPUT -->|"callable"| DYN
    
    STR --> INIT
    INIT --> BIND
    STATIC --> BIND
    BIND --> PROMPT
    
    DYN --> DETECT
    DETECT -->|"Yes"| ASYNC_RES
    DETECT -->|"No"| SYNC_RES
    SYNC_RES --> PROMPT
    ASYNC_RES --> PROMPT
    
    style BIND fill:#f9f9f9
    style PROMPT fill:#f9f9f9
```

**Diagram: Model Resolution, Binding Process and Code Functions**

Sources: [libs/prebuilt/langgraph/prebuilt/chat_agent_executor.py:173-217](), [libs/prebuilt/langgraph/prebuilt/chat_agent_executor.py:599-618]()

---

## Prompt Configuration

The `prompt` parameter supports multiple formats:

### Prompt Format Types

| Format | Type | Behavior |
|--------|------|----------|
| `None` | Default | Passes `state["messages"]` directly to model. [libs/prebuilt/langgraph/prebuilt/chat_agent_executor.py:139-142]() |
| `str` | String | Converted to `SystemMessage` and prepended to messages. [libs/prebuilt/langgraph/prebuilt/chat_agent_executor.py:143-148]() |
| `SystemMessage` | Message | Prepended to messages list. [libs/prebuilt/langgraph/prebuilt/chat_agent_executor.py:149-153]() |
| `Callable` | Function | Called with state, returns `LanguageModelInput`. [libs/prebuilt/langgraph/prebuilt/chat_agent_executor.py:160-164]() |
| `Runnable` | Runnable | Invoked with state, returns `LanguageModelInput`. [libs/prebuilt/langgraph/prebuilt/chat_agent_executor.py:165-166]() |

Sources: [libs/prebuilt/langgraph/prebuilt/chat_agent_executor.py:119-127](), [libs/prebuilt/langgraph/prebuilt/chat_agent_executor.py:137-170]()

### Prompt with Store Access

Prompts can access the persistent store for user-specific context:

```python
def prompt_with_store(state, config, *, store):
    user_id = config["configurable"]["user_id"]
    user_data = store.get(("memories", user_id), "user_name")
    system_msg = SystemMessage(user_data.value["data"])
    return [system_msg] + state["messages"]

agent = create_react_agent(
    model,
    tools,
    prompt=prompt_with_store,
    store=InMemoryStore()
)
```

The store parameter is injected via runtime dependency injection when the prompt callable signature includes `store`.

Sources: [libs/prebuilt/tests/test_react_agent.py:207-251]()

---

## Agent Node Implementation

### call_model and acall_model Functions

The `agent` node executes one of two functions:

```mermaid
graph TB
    INVOKE{{"Invocation type"}}
    SYNC["call_model<br/>(sync)"]
    ASYNC["acall_model<br/>(async)"]
    CHECK_ASYNC{{"is_async_dynamic_model"}}
    ERROR["Raise RuntimeError"]
    GET_INPUT["_get_model_input_state"]
    VALIDATE["_validate_chat_history"]
    RESOLVE{{"is_dynamic_model"}}
    STATIC_INV["static_model.invoke"]
    DYN_INV["dynamic_model.invoke"]
    CHECK_STEPS["_are_more_steps_needed"]
    INSUFFICIENT{{"steps < threshold"}}
    ERR_MSG["Return 'need more steps'"]
    SUCCESS["Return messages update"]
    
    INVOKE -->|"sync"| SYNC
    INVOKE -->|"async"| ASYNC
    
    SYNC --> CHECK_ASYNC
    CHECK_ASYNC -->|"Yes"| ERROR
    CHECK_ASYNC -->|"No"| GET_INPUT
    
    ASYNC --> GET_INPUT
    
    GET_INPUT --> VALIDATE
    VALIDATE --> RESOLVE
    
    RESOLVE -->|"static"| STATIC_INV
    RESOLVE -->|"dynamic"| DYN_INV
    
    STATIC_INV --> CHECK_STEPS
    DYN_INV --> CHECK_STEPS
    
    CHECK_STEPS --> INSUFFICIENT
    INSUFFICIENT -->|"Yes"| ERR_MSG
    INSUFFICIENT -->|"No"| SUCCESS
    
    style GET_INPUT fill:#f9f9f9
    style VALIDATE fill:#f9f9f9
```

**Diagram: Agent Node Execution Logic**

The `call_model` function performs input validation via `_get_model_input_state` [libs/prebuilt/langgraph/prebuilt/chat_agent_executor.py:636-659]() and `_validate_chat_history`. [libs/prebuilt/langgraph/prebuilt/chat_agent_executor.py:672]() It then invokes the model and performs a step limit check via `_are_more_steps_needed`. [libs/prebuilt/langgraph/prebuilt/chat_agent_executor.py:684-692]()

Sources: [libs/prebuilt/langgraph/prebuilt/chat_agent_executor.py:661-721]()

### Message History Validation

The `_validate_chat_history` function ensures all tool calls have corresponding tool messages. [libs/prebuilt/langgraph/prebuilt/chat_agent_executor.py:243-271]()

Sources: [libs/prebuilt/langgraph/prebuilt/chat_agent_executor.py:243-271]()

### Remaining Steps Check

The `_are_more_steps_needed` function prevents infinite loops by checking `remaining_steps`. [libs/prebuilt/langgraph/prebuilt/chat_agent_executor.py:620-634]()

When remaining steps are insufficient, the agent returns a message: `"Sorry, need more steps to process this request."` [libs/prebuilt/langgraph/prebuilt/chat_agent_executor.py:688]()

Sources: [libs/prebuilt/langgraph/prebuilt/chat_agent_executor.py:620-634](), [libs/prebuilt/langgraph/prebuilt/chat_agent_executor.py:684-692]()

---

## Pre-Model and Post-Model Hooks

### Pre-Model Hook

The `pre_model_hook` executes before the agent node on every iteration. [libs/prebuilt/langgraph/prebuilt/chat_agent_executor.py:876-881]() Common use cases include message trimming or context injection. [libs/prebuilt/langgraph/prebuilt/chat_agent_executor.py:396-424]()

Sources: [libs/prebuilt/langgraph/prebuilt/chat_agent_executor.py:396-424](), [libs/prebuilt/langgraph/prebuilt/chat_agent_executor.py:724-742](), [libs/prebuilt/langgraph/prebuilt/chat_agent_executor.py:876-881]()

### Post-Model Hook

The `post_model_hook` executes after the agent node. [libs/prebuilt/langgraph/prebuilt/chat_agent_executor.py:890-895]() Use cases include human-in-the-loop approval or response validation. Available only with `version="v2"`. [libs/prebuilt/langgraph/prebuilt/chat_agent_executor.py:425-430]()

Sources: [libs/prebuilt/langgraph/prebuilt/chat_agent_executor.py:425-430](), [libs/prebuilt/langgraph/prebuilt/chat_agent_executor.py:890-895]()

### Hook Routing Logic

When `post_model_hook` is present, routing becomes more complex:

```mermaid
graph TB
    AGENT["agent node"]
    POST_HOOK{{"post_model_hook exists?"}}
    DIRECT_COND["Direct to should_continue"]
    POST_NODE["post_model_hook node"]
    POST_ROUTER["post_model_hook_router"]
    CHECK_PENDING{{"Pending tool calls?"}}
    CHECK_FORMAT{{"response_format exists?"}}
    TOOLS["tools"]
    STRUCT["generate_structured_response"]
    END_(("END"))
    
    AGENT --> POST_HOOK
    POST_HOOK -->|"No"| DIRECT_COND
    POST_HOOK -->|"Yes"| POST_NODE
    
    POST_NODE --> POST_ROUTER
    POST_ROUTER --> CHECK_PENDING
    
    CHECK_PENDING -->|"Yes"| TOOLS
    CHECK_PENDING -->|"No"| CHECK_FORMAT
    
    CHECK_FORMAT -->|"Yes"| STRUCT
    CHECK_FORMAT -->|"No"| END_
    
    TOOLS --> AGENT
    STRUCT --> END_
    
    style POST_NODE fill:#f9f9f9
    style POST_ROUTER fill:#f9f9f9
```

**Diagram: Post-Model Hook Routing Flow**

The `post_model_hook_router` checks for pending tool calls by comparing tool call IDs in AI messages against existing tool messages. [libs/prebuilt/langgraph/prebuilt/chat_agent_executor.py:917-943]()

Sources: [libs/prebuilt/langgraph/prebuilt/chat_agent_executor.py:917-943]()

---

## Structured Response Generation

When `response_format` is provided, the agent generates structured output after the agent loop completes. [libs/prebuilt/langgraph/prebuilt/chat_agent_executor.py:744-786]()

### Generation Process

The structured response is generated via `with_structured_output` on the resolved model and stored in `state["structured_response"]`. [libs/prebuilt/langgraph/prebuilt/chat_agent_executor.py:744-786](), [libs/prebuilt/langgraph/prebuilt/chat_agent_executor.py:898-910]()

Sources: [libs/prebuilt/langgraph/prebuilt/chat_agent_executor.py:744-786](), [libs/prebuilt/langgraph/prebuilt/chat_agent_executor.py:898-910]()

### State Schema Requirements

When using `response_format`, the state schema must include a `structured_response` key. [libs/prebuilt/langgraph/prebuilt/chat_agent_executor.py:538-552]()

Sources: [libs/prebuilt/langgraph/prebuilt/chat_agent_executor.py:88-91](), [libs/prebuilt/langgraph/prebuilt/chat_agent_executor.py:538-552]()

---

## Version Differences: v1 vs v2

### Version 1: Batch Tool Execution

In `version="v1"`, the `ToolNode` receives a single message containing all tool calls and executes them in parallel within one node invocation. [libs/prebuilt/langgraph/prebuilt/chat_agent_executor.py:844-845]()

Sources: [libs/prebuilt/langgraph/prebuilt/chat_agent_executor.py:844-845]()

### Version 2: Distributed Tool Execution

In `version="v2"`, each tool call is distributed to a separate `ToolNode` instance using the `Send` API. [libs/prebuilt/langgraph/prebuilt/chat_agent_executor.py:846-859]()

Sources: [libs/prebuilt/langgraph/prebuilt/chat_agent_executor.py:846-859]()

---

## Graph Construction Code Mapping

| Concept | Code Entity | Location |
|---------|-------------|----------|
| Factory function | `create_react_agent()` | [libs/prebuilt/langgraph/prebuilt/chat_agent_executor.py:278]() |
| Default state | `AgentState` TypedDict | [libs/prebuilt/langgraph/prebuilt/chat_agent_executor.py:57]() |
| Agent node function | `call_model()` / `acall_model()` | [libs/prebuilt/langgraph/prebuilt/chat_agent_executor.py:661]() |
| Tool routing | `should_continue()` | [libs/prebuilt/langgraph/prebuilt/chat_agent_executor.py:831]() |
| Prompt processing | `_get_prompt_runnable()` | [libs/prebuilt/langgraph/prebuilt/chat_agent_executor.py:137]() |
| Message validation | `_validate_chat_history()` | [libs/prebuilt/langgraph/prebuilt/chat_agent_executor.py:243]() |
| Step limit check | `_are_more_steps_needed()` | [libs/prebuilt/langgraph/prebuilt/chat_agent_executor.py:620]() |
| Structured output | `generate_structured_response()` | [libs/prebuilt/langgraph/prebuilt/chat_agent_executor.py:744]() |
| Graph builder | `StateGraph` | [libs/prebuilt/langgraph/prebuilt/chat_agent_executor.py:789]() |

Sources: [libs/prebuilt/langgraph/prebuilt/chat_agent_executor.py:1-943]()

---

# Page: ToolNode and Tool Execution

# ToolNode and Tool Execution

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [libs/langgraph/langgraph/graph/__init__.py](libs/langgraph/langgraph/graph/__init__.py)
- [libs/prebuilt/langgraph/prebuilt/__init__.py](libs/prebuilt/langgraph/prebuilt/__init__.py)
- [libs/prebuilt/langgraph/prebuilt/chat_agent_executor.py](libs/prebuilt/langgraph/prebuilt/chat_agent_executor.py)
- [libs/prebuilt/langgraph/prebuilt/interrupt.py](libs/prebuilt/langgraph/prebuilt/interrupt.py)
- [libs/prebuilt/langgraph/prebuilt/tool_node.py](libs/prebuilt/langgraph/prebuilt/tool_node.py)
- [libs/prebuilt/langgraph/prebuilt/tool_validator.py](libs/prebuilt/langgraph/prebuilt/tool_validator.py)
- [libs/prebuilt/tests/test_deprecation.py](libs/prebuilt/tests/test_deprecation.py)
- [libs/prebuilt/tests/test_on_tool_call.py](libs/prebuilt/tests/test_on_tool_call.py)
- [libs/prebuilt/tests/test_react_agent.py](libs/prebuilt/tests/test_react_agent.py)
- [libs/prebuilt/tests/test_tool_node.py](libs/prebuilt/tests/test_tool_node.py)
- [libs/prebuilt/tests/test_tool_node_interceptor_unregistered.py](libs/prebuilt/tests/test_tool_node_interceptor_unregistered.py)
- [libs/prebuilt/tests/test_tool_node_validation_error_filtering.py](libs/prebuilt/tests/test_tool_node_validation_error_filtering.py)

</details>



## Purpose and Scope

This page documents the `ToolNode` class and the tool execution system in LangGraph's prebuilt components (`langgraph-prebuilt`). `ToolNode` is a sophisticated execution engine that handles tool invocation, dependency injection, error handling, validation error filtering, tool call interceptors, and parallel execution for agent workflows.

`ToolNode` provides the low-level tool execution machinery used by higher-level components. For information about building complete ReAct-style agents that use `ToolNode` internally, see [ReAct Agent (create_react_agent)](8.1). For UI-related tool patterns, see [UI Integration](8.3).

Sources: [libs/prebuilt/langgraph/prebuilt/tool_node.py:1-38]()

---

## Core Components

### ToolNode Class

`ToolNode` extends `RunnableCallable` to execute tools in LangGraph workflows with parallel execution, dependency injection, and configurable error handling.

**Constructor signature:**
```python
ToolNode(
    tools: Sequence[BaseTool | Callable],
    name: str = "tools",
    tags: list[str] | None = None,
    handle_tool_errors: bool | str | Callable | type[Exception] | tuple = _default_handle_tool_errors,
    messages_key: str = "messages",
    wrap_tool_call: ToolCallWrapper | None = None,
    awrap_tool_call: AsyncToolCallWrapper | None = None,
)
```

**Key attributes:**
- `_tools_by_name: dict[str, BaseTool]` - Maps tool names to tool instances [libs/prebuilt/langgraph/prebuilt/tool_node.py:773-781]()
- `_injected_args: dict[str, _InjectedArgs]` - Cached injection metadata per tool [libs/prebuilt/langgraph/prebuilt/tool_node.py:773-781]()
- `_handle_tool_errors` - Error handling configuration [libs/prebuilt/langgraph/prebuilt/tool_node.py:769-769]()
- `_messages_key` - State key for message list (default: `"messages"`) [libs/prebuilt/langgraph/prebuilt/tool_node.py:770-770]()
- `_wrap_tool_call` / `_awrap_tool_call` - Optional interceptor functions [libs/prebuilt/langgraph/prebuilt/tool_node.py:771-772]()

**Key methods:**
- `_func(input, config, runtime)` - Synchronous execution entry point [libs/prebuilt/langgraph/prebuilt/tool_node.py:787-817]()
- `_afunc(input, config, runtime)` - Asynchronous execution entry point [libs/prebuilt/langgraph/prebuilt/tool_node.py:819-848]()
- `_parse_input(input)` - Extracts tool calls from input (dict/list/ToolCall[]) [libs/prebuilt/langgraph/prebuilt/tool_node.py:916-976]()
- `_run_one(call, input_type, tool_runtime)` - Executes single tool call [libs/prebuilt/langgraph/prebuilt/tool_node.py:978-1001]()
- `_execute_tool_call(request)` - Core execution logic with validation and injection [libs/prebuilt/langgraph/prebuilt/tool_node.py:1059-1130]()
- `_combine_tool_outputs(outputs, input_type)` - Formats results by input type [libs/prebuilt/langgraph/prebuilt/tool_node.py:850-914]()

Sources: [libs/prebuilt/langgraph/prebuilt/tool_node.py:616-1130]()

### ToolRuntime

`ToolRuntime` is a dataclass that bundles runtime context for injection into tools. It provides access to state, tool call metadata, and graph utilities.

Diagram: ToolRuntime and Code Entities

```mermaid
classDiagram
    class ToolRuntime {
        +Any state
        +str tool_call_id
        +RunnableConfig config
        +ContextT context
        +BaseStore store
        +StreamWriter stream_writer
    }
    class Runtime {
        +ContextT context
        +BaseStore store
        +StreamWriter stream_writer
    }
    class ToolNode {
        -_func(input, config, runtime)
        -_afunc(input, config, runtime)
        +ToolRuntime instances created per call
    }
    
    ToolNode ..> ToolRuntime : "instantiates"
    Runtime ..> ToolRuntime : "supplies store/context"
```

Sources: [libs/prebuilt/langgraph/prebuilt/tool_node.py:21-22](), [libs/prebuilt/langgraph/prebuilt/tool_node.py:796-808](), [libs/prebuilt/langgraph/prebuilt/tool_node.py:829-840]()

### Dependency Injection Annotations

Three primary annotations enable dependency injection into tool arguments:

| Annotation | Purpose | Example |
|------------|---------|---------|
| `InjectedState` | Inject entire state or specific field | `state: Annotated[dict, InjectedState]` |
| `InjectedStore` | Inject persistent store | `store: Annotated[BaseStore, InjectedStore()]` |
| `ToolRuntime` | Inject complete runtime bundle | `runtime: ToolRuntime` |

`InjectedState` also supports `NotRequired` fields in state schemas, injecting `None` instead of raising a `KeyError` if the field is missing.

Sources: [libs/prebuilt/langgraph/prebuilt/__init__.py:1-22](), [libs/prebuilt/langgraph/prebuilt/tool_node.py:562-614]()

### tools_condition

`tools_condition` is a utility function for conditional routing based on whether the last message contains tool calls. It returns `"tools"` if tool calls are present, otherwise `END`.

Sources: [libs/prebuilt/langgraph/prebuilt/tool_node.py:1230-1254]()

---

## Tool Execution Architecture

The following diagram illustrates how tool calls flow through the `ToolNode` execution pipeline, associating execution phases with precise code entities in `ToolNode`.

Diagram: ToolNode Execution Pipeline Code Mapping

```mermaid
graph TB
    Input["Input Data<br/>(dict, list, or ToolCall[])"]
    Parse["ToolNode._parse_input()<br/>Extracts tool_calls, input_type"]
    ConfigList["get_config_list(config, len)<br/>RunnableConfig per call"]
    CreateRuntime["ToolRuntime instances:<br/>state, tool_call_id, config"]
    Executor["get_executor_for_config()<br/>ThreadPoolExecutor or asyncio.gather"]
    CheckWrapper{"self._wrap_tool_call<br/>or _awrap_tool_call?"}
    DirectRun["ToolNode._run_one() or<br/>ToolNode._arun_one()"]
    WrapperCall["_wrap_tool_call(request, execute_fn)<br/>User interceptor logic"]
    ExecuteFn["execute_fn = lambda req:<br/>self._execute_tool_call(req)"]
    ValidateTool["Check tool_call[name]<br/>in self._tools_by_name"]
    ErrorInvalid["Return ToolMessage<br/>status=error, INVALID_TOOL_NAME"]
    GetInjected["injected_args =<br/>self._injected_args[tool.name]"]
    InjectArgs["_inject_tool_args(call[args],<br/>injected_args, tool_runtime, state)"]
    InvokeTool["tool.invoke(kwargs, config) or<br/>tool.ainvoke(kwargs, config)"]
    CatchException["Exception caught"]
    CheckBubbleUp{"GraphBubbleUp?"}
    Reraise["Re-raise"]
    HandleErr["_handle_tool_error(e, flag)<br/>Returns error content string"]
    CreateErrMsg["ToolMessage(content,<br/>tool_call_id, status=error)"]
    CheckCmd{"isinstance(result,<br/>Command)?"}
    CreateToolMsg["ToolMessage(msg_content_output(result),<br/>tool_call_id, name)"]
    CombineOutputs["ToolNode._combine_tool_outputs()<br/>Format by input_type"]
    Output["Dict or List output"]
    
    Input --> Parse
    Parse --> ConfigList
    ConfigList --> CreateRuntime
    CreateRuntime --> Executor
    Executor --> CheckWrapper
    CheckWrapper -->|"No"| DirectRun
    CheckWrapper -->|"Yes"| ExecuteFn
    ExecuteFn --> WrapperCall
    WrapperCall --> DirectRun
    DirectRun --> ValidateTool
    ValidateTool -->|"Invalid"| ErrorInvalid
    ValidateTool -->|"Valid"| GetInjected
    ErrorInvalid --> CombineOutputs
    GetInjected --> InjectArgs
    InjectArgs --> InvokeTool
    InvokeTool --> CatchException
    InvokeTool --> CheckCmd
    CatchException --> CheckBubbleUp
    CheckBubbleUp -->|"Yes"| Reraise
    CheckBubbleUp -->|"No"| HandleErr
    HandleErr --> CreateErrMsg
    CreateErrMsg --> CombineOutputs
    CheckCmd -->|"Yes"| CombineOutputs
    CheckCmd -->|"No"| CreateToolMsg
    CreateToolMsg --> CombineOutputs
    CombineOutputs --> Output
```

Sources: [libs/prebuilt/langgraph/prebuilt/tool_node.py:787-848](), [libs/prebuilt/langgraph/prebuilt/tool_node.py:916-1057]()

---

## Input and Output Formats

### Input Formats

`ToolNode` handles three primary input formats via `_parse_input()`:

1. **Graph State Dictionary:**
   ```python
   {
       "messages": [
           AIMessage("", tool_calls=[
               {"name": "tool1", "args": {"x": 1}, "id": "call_1"}
           ])
       ]
   }
   ```
2. **Message List:**
   ```python
   [
       AIMessage("", tool_calls=[
           {"name": "tool1", "args": {"x": 1}, "id": "call_1"}
       ])
   ]
   ```
3. **Direct Tool Calls:**
   ```python
   [
       {"name": "tool1", "args": {"x": 1}, "id": "call_1", "type": "tool_call"}
   ]
   ```

Sources: [libs/prebuilt/langgraph/prebuilt/tool_node.py:631-656](), [libs/prebuilt/langgraph/prebuilt/tool_node.py:916-976]()

### Output Formats

Output is formatted by `_combine_tool_outputs()` based on the detected `input_type`:
- **Dict input:** Returns `{"messages": [ToolMessage(...)]}` [libs/prebuilt/langgraph/prebuilt/tool_node.py:850-865]()
- **List input:** Returns `[ToolMessage(...)]` [libs/prebuilt/langgraph/prebuilt/tool_node.py:866-871]()
- **Command output:** If tools return `Command` objects, they are returned directly in the output collection [libs/prebuilt/langgraph/prebuilt/tool_node.py:850-914]()

Sources: [libs/prebuilt/langgraph/prebuilt/tool_node.py:850-914]()

---

## Dependency Injection System

### Architecture

The injection system analyzes tool signatures during initialization and stores metadata in `_injected_args`.

Diagram: Dependency Injection and Signature Analysis

```mermaid
graph TB
    ToolInit["ToolNode.__init__(tools)"]
    LoopTools["for tool in tools:"]
    ConvertTool["create_tool(tool) if not BaseTool<br/>else tool"]
    StoreToolRef["self._tools_by_name[tool.name] = tool"]
    AnalyzeInjection["_get_all_injected_args(tool)"]
    CheckSchema{"tool.args_schema<br/>exists?"}
    GetAnnotations["get_all_basemodel_annotations()<br/>from tool.args_schema"]
    ParseAnnotations["Check each field for:<br/>InjectedState, InjectedStore,<br/>ToolRuntime"]
    BuildInjectedArgs["_InjectedArgs(<br/>  state={field: key or None},<br/>  store=param_name or None,<br/>  runtime=param_name or None<br/>)"]
    CacheInjected["self._injected_args[tool.name]<br/>= _InjectedArgs"]
    
    Execution["ToolNode._run_one(call, input_type, tool_runtime)"]
    LookupTool["tool = self._tools_by_name[call[name]]"]
    LookupInjected["injected_args =<br/>self._injected_args.get(tool.name,<br/>  _InjectedArgs({}, None, None))"]
    ExtractState["state = tool_runtime.state"]
    CallInject["_inject_tool_args(<br/>  call[args],<br/>  injected_args,<br/>  tool_runtime,<br/>  state<br/>)"]
    BuildKwargs["kwargs = {<br/>  **call[args],  # LLM args<br/>  **injected_state_fields,<br/>  store: tool_runtime.store,<br/>  runtime: tool_runtime<br/>}"]
    InvokeTool["tool.invoke(kwargs, config) or<br/>tool.ainvoke(kwargs, config)"]
    
    ToolInit --> LoopTools
    LoopTools --> ConvertTool
    ConvertTool --> StoreToolRef
    StoreToolRef --> AnalyzeInjection
    AnalyzeInjection --> CheckSchema
    CheckSchema -->|"Yes"| GetAnnotations
    CheckSchema -->|"No"| BuildInjectedArgs
    GetAnnotations --> ParseAnnotations
    ParseAnnotations --> BuildInjectedArgs
    BuildInjectedArgs --> CacheInjected
    CacheInjected -.->|"cached mapping"| LookupInjected
    
    Execution --> LookupTool
    LookupTool --> LookupInjected
    LookupInjected --> ExtractState
    ExtractState --> CallInject
    CallInject --> BuildKwargs
    BuildKwargs --> InvokeTool
```

Sources: [libs/prebuilt/langgraph/prebuilt/tool_node.py:737-781](), [libs/prebuilt/langgraph/prebuilt/tool_node.py:1132-1228](), [libs/prebuilt/langgraph/prebuilt/tool_node.py:562-614](), [libs/prebuilt/langgraph/prebuilt/tool_node.py:1059-1130]()

### Validation Error Filtering

`ToolNode` implements `_filter_validation_errors()` to remove injected arguments from Pydantic `ValidationError` messages. This ensures the LLM only receives feedback about parameters it controls and is not confused by hidden system injection fields.

Sources: [libs/prebuilt/langgraph/prebuilt/tool_node.py:506-560](), [libs/prebuilt/tests/test_tool_node_validation_error_filtering.py:1-470]()

---

## Error Handling

### Configuration Strategies

The `handle_tool_errors` parameter supports several modes:
- **`True`**: Catches all exceptions and returns a default error template.
- **`str`**: Catches all exceptions and returns the provided string.
- **`Callable`**: Invokes the function with the exception and returns the result.
- **`type[Exception]`**: Only catches specific exception types.

Sources: [libs/prebuilt/langgraph/prebuilt/tool_node.py:379-438]()

---

## Tool Call Interceptors

### ToolCallRequest and Interceptors

Interceptors (`wrap_tool_call` / `awrap_tool_call`) allow wrapping tool execution with custom logic. They receive a `ToolCallRequest` which can be modified using `override()`.

Diagram: ToolCallRequest and Interceptor Code Entities

```mermaid
classDiagram
    class ToolCallRequest {
        +ToolCall tool_call
        +BaseTool|None tool
        +Any state
        +ToolRuntime runtime
        +override(**overrides) ToolCallRequest
    }
    class ToolCall {
        +str name
        +dict args
        +str id
        +str type
    }
    class ToolRuntime {
        +Any state
        +str tool_call_id
        +RunnableConfig config
        +BaseStore store
        +StreamWriter stream_writer
    }
    
    ToolCallRequest --> ToolCall
    ToolCallRequest --> ToolRuntime
```

Sources: [libs/prebuilt/langgraph/prebuilt/tool_node.py:128-196](), [libs/prebuilt/langgraph/prebuilt/tool_node.py:198-280]()

---

## Parallel Execution

`ToolNode` leverages Python's execution utilities (`get_executor_for_config()`) to execute multiple tool calls concurrently. When an `AIMessage` contains multiple tool calls, `ToolNode` distributes them across available threads (in synchronous mode) or concurrent tasks via `asyncio.gather` (in asynchronous mode), significantly reducing latency for I/O-bound tool invocations.

Sources: [libs/prebuilt/langgraph/prebuilt/tool_node.py:787-848]()

---

## Command-Based Control Flow

Tools can return `Command` objects to update state or route the graph. When returned, `ToolNode` yields or passes the `Command` directly to the execution engine rather than packing it solely inside a `ToolMessage`.

Sources: [libs/prebuilt/langgraph/prebuilt/tool_node.py:850-914](), [libs/prebuilt/langgraph/prebuilt/tool_node.py:1003-1057]()

---

## Integration with ReAct Agent

`create_react_agent` uses `ToolNode` to execute tool calls. In `version="v2"`, it uses `Send` to distribute tool calls to the `ToolNode` individually.

Sources: [libs/prebuilt/langgraph/prebuilt/chat_agent_executor.py:787-953](), [libs/prebuilt/langgraph/prebuilt/tool_node.py:282-303](), [libs/prebuilt/langgraph/prebuilt/tool_node.py:916-976]()

---

# Page: UI Integration

# UI Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [libs/langgraph/langgraph/graph/message.py](libs/langgraph/langgraph/graph/message.py)
- [libs/langgraph/langgraph/graph/ui.py](libs/langgraph/langgraph/graph/ui.py)
- [libs/langgraph/langgraph/pregel/_messages.py](libs/langgraph/langgraph/pregel/_messages.py)
- [libs/langgraph/langgraph/pregel/_tools.py](libs/langgraph/langgraph/pregel/_tools.py)
- [libs/langgraph/langgraph/stream/_convert.py](libs/langgraph/langgraph/stream/_convert.py)
- [libs/langgraph/langgraph/stream/transformers.py](libs/langgraph/langgraph/stream/transformers.py)
- [libs/langgraph/tests/test_delta_channel_id_stability.py](libs/langgraph/tests/test_delta_channel_id_stability.py)
- [libs/langgraph/tests/test_messages_state.py](libs/langgraph/tests/test_messages_state.py)
- [libs/langgraph/tests/test_stream_lifecycle_transformer.py](libs/langgraph/tests/test_stream_lifecycle_transformer.py)
- [libs/langgraph/tests/test_stream_messages_transformer.py](libs/langgraph/tests/test_stream_messages_transformer.py)
- [libs/langgraph/tests/test_stream_namespaces.py](libs/langgraph/tests/test_stream_namespaces.py)
- [libs/langgraph/tests/test_stream_subgraph_transformer.py](libs/langgraph/tests/test_stream_subgraph_transformer.py)
- [libs/langgraph/tests/test_tool_stream_handler.py](libs/langgraph/tests/test_tool_stream_handler.py)
- [libs/prebuilt/langgraph/prebuilt/_tool_call_transformer.py](libs/prebuilt/langgraph/prebuilt/_tool_call_transformer.py)
- [libs/prebuilt/tests/test_tool_call_transformer.py](libs/prebuilt/tests/test_tool_call_transformer.py)

</details>



This page documents the generative UI system in LangGraph: the server-side Python API for emitting UI component messages from within graph nodes (`push_ui_message`, `delete_ui_message`, `UIMessage`, `RemoveUIMessage`, `ui_message_reducer`), and the streaming utilities for handling tool call events (`ToolCallStream`, `ToolCallTransformer`). The JavaScript/TypeScript `useStream` React hook for consuming these messages on the frontend is documented in the JavaScript SDK page (see [5.2]()). For general streaming event modes, see [7.2]().

---

## Purpose

Generative UI allows graph nodes to emit structured UI component descriptors while they execute. The frontend consumes these descriptors in real time and renders React components. This enables patterns like streaming progress indicators, rich result cards, and interactive elements that update as the graph runs — without the frontend needing to know about the internal logic of the graph.

Sources: [libs/langgraph/langgraph/graph/ui.py:61-130]()

---

## Core Data Types

All types are defined in `libs/langgraph/langgraph/graph/ui.py` `[libs/langgraph/langgraph/graph/ui.py:1-58]()`.

### `UIMessage`

Represents a UI component that should be rendered.

`[libs/langgraph/langgraph/graph/ui.py:22-41]()`

| Field | Type | Description |
|---|---|---|
| `type` | `Literal["ui"]` | Discriminator field. Always `"ui"`. |
| `id` | `str` | Unique identifier for this UI message. Used for updates and deletion. |
| `name` | `str` | Name of the React component to render on the frontend. |
| `props` | `dict[str, Any]` | Properties passed to the component. |
| `metadata` | `dict[str, Any]` | Internal metadata: `run_id`, `tags`, `name`, `merge`, `message_id`. |

### `RemoveUIMessage`

Signals that a previously emitted UI component should be removed.

`[libs/langgraph/langgraph/graph/ui.py:43-56]()`

| Field | Type | Description |
|---|---|---|
| `type` | `Literal["remove-ui"]` | Discriminator field. Always `"remove-ui"`. |
| `id` | `str` | ID of the `UIMessage` to remove. |

### `AnyUIMessage`

A type alias: `UIMessage | RemoveUIMessage`.

`[libs/langgraph/langgraph/graph/ui.py:58]()`

Sources: `[libs/langgraph/langgraph/graph/ui.py:1-58]()`

---

## Backend API

### `push_ui_message`

`[libs/langgraph/langgraph/graph/ui.py:61-130]()`

Called from inside a graph node to emit a UI component. This function has two effects simultaneously:

1. **Streams** the `UIMessage` to connected clients via the current `StreamWriter` obtained from `get_stream_writer()` `[libs/langgraph/langgraph/graph/ui.py:101-126]()`.
2. **Updates** the graph state by injecting the `UIMessage` under `state_key` using the internal `CONFIG_KEY_SEND` mechanism `[libs/langgraph/langgraph/graph/ui.py:128-129]()`.

**Signature:**

```python
push_ui_message(
    name: str,
    props: dict[str, Any],
    *,
    id: str | None = None,
    metadata: dict[str, Any] | None = None,
    message: AnyMessage | None = None,
    state_key: str | None = "ui",
    merge: bool = False,
) -> UIMessage
```

**Parameters:**

| Parameter | Default | Description |
|---|---|---|
| `name` | required | The React component name to render on the frontend. |
| `props` | required | Props dictionary passed to the component. |
| `id` | `None` | Explicit ID. If `None`, a `uuid4()` is generated `[libs/langgraph/langgraph/graph/ui.py:113]()`. |
| `metadata` | `None` | Extra metadata merged into the message's `metadata` field. |
| `message` | `None` | An associated `AnyMessage`; its `.id` is recorded as `message_id` in metadata `[libs/langgraph/langgraph/graph/ui.py:105-123]()`. |
| `state_key` | `"ui"` | The graph state key under which the message is stored. Set to `None` to skip state update. |
| `merge` | `False` | If `True`, instructs the reducer to merge `props` with existing props rather than replace `[libs/langgraph/langgraph/graph/ui.py:117]()`. |

**Returns:** The created `UIMessage` dict `[libs/langgraph/langgraph/graph/ui.py:130]()`.

When `state_key` is `None`, the message is streamed to the client but **not** persisted into graph state `[libs/langgraph/langgraph/graph/ui.py:127-128]()`.

---

### `delete_ui_message`

`[libs/langgraph/langgraph/graph/ui.py:133-162]()`

Called from inside a graph node to remove a previously emitted UI component.

**Signature:**

```python
delete_ui_message(id: str, *, state_key: str = "ui") -> RemoveUIMessage
```

| Parameter | Default | Description |
|---|---|---|
| `id` | required | ID of the `UIMessage` to remove. |
| `state_key` | `"ui"` | The graph state key from which to remove the message. |

This function streams a `RemoveUIMessage` to clients via `writer(evt)` and applies the deletion to graph state via `CONFIG_KEY_SEND` `[libs/langgraph/langgraph/graph/ui.py:159-160]()`.

Sources: `[libs/langgraph/langgraph/graph/ui.py:61-162]()`

---

## Tool Call Streaming

For complex UI integrations, specifically those involving tool execution, LangGraph provides specialized transformers to project raw tool call events into structured streams.

### `ToolCallTransformer`
Located in `libs/prebuilt/langgraph/prebuilt/_tool_call_transformer.py`, this transformer captures `tools` channel events `[libs/prebuilt/langgraph/prebuilt/_tool_call_transformer.py:44-67]()`. It is a native transformer, meaning it exposes a direct `run.tool_calls` attribute on the stream handle.

### `ToolCallStream`
Each `tool-started` event spawns a `ToolCallStream`, pushed onto `run.tool_calls` `[libs/prebuilt/langgraph/prebuilt/_tool_call_transformer.py:127-134]()`. Subsequent `tool-output-delta` events append to that stream's deltas log, while `tool-finished` and `tool-error` close it `[libs/prebuilt/langgraph/prebuilt/_tool_call_transformer.py:135-147]()`.

Sources: `[libs/prebuilt/langgraph/prebuilt/_tool_call_transformer.py:44-165]()`

---

## State Integration

### `ui_message_reducer`

`[libs/langgraph/langgraph/graph/ui.py:165-227]()`

A reducer function used as the annotation for the `ui` field in a graph's `TypedDict` state schema. It handles both normal additions and `remove-ui` deletions.

```python
def ui_message_reducer(
    left: list[AnyUIMessage] | AnyUIMessage,
    right: list[AnyUIMessage] | AnyUIMessage,
) -> list[AnyUIMessage]
```

**Behavior:**

| Case | Action |
|---|---|
| `right` contains a new `UIMessage` (id not in `left`) | Appended to the list `[libs/langgraph/langgraph/graph/ui.py:224]()`. |
| `right` contains a `UIMessage` with an existing id, `merge=False` | Replaces the existing message `[libs/langgraph/langgraph/graph/ui.py:216]()`. |
| `right` contains a `UIMessage` with an existing id, `merge=True` | Merges `props` via `{**prev_props, **new_props}` `[libs/langgraph/langgraph/graph/ui.py:211-214]()`. |
| `right` contains a `RemoveUIMessage` with a known id | Removes the matching entry `[libs/langgraph/langgraph/graph/ui.py:206-207]()`. |
| `right` contains a `RemoveUIMessage` with an unknown id | Raises `ValueError` `[libs/langgraph/langgraph/graph/ui.py:219-221]()`. |

### The `state_key` Convention

The `state_key` parameter in `push_ui_message` and `delete_ui_message` names the graph state field where the reducer is applied. By default it is `"ui"`.

To store UI messages in graph state, declare the field in your state schema:

```python
from typing import Annotated, TypedDict
from langgraph.graph.ui import AnyUIMessage, ui_message_reducer

class MyState(TypedDict):
    messages: Annotated[list, add_messages]
    ui: Annotated[list[AnyUIMessage], ui_message_reducer]
```

Sources: `[libs/langgraph/langgraph/graph/ui.py:165-227]()`, `[libs/langgraph/langgraph/graph/message.py:30-36]()`

---

## Data Flow

The following diagram shows how a call to `push_ui_message` inside a node propagates in two directions simultaneously.

**Diagram: push_ui_message data flow**

```mermaid
flowchart TD
    node_function["node_function"] -->|"calls"| push_ui_message["push_ui_message"]
    push_ui_message -->|"get_stream_writer()"| get_stream_writer["get_stream_writer"]
    push_ui_message -->|"get_config"| CONFIG_KEY_SEND["CONFIG_KEY_SEND"]

    get_stream_writer -->|"writes UIMessage"| client_stream["client_stream"]

    CONFIG_KEY_SEND -->|"injects UIMessage"| ui_message_reducer["ui_message_reducer"]
    ui_message_reducer -->|"persisted in"| BaseCheckpointSaver["BaseCheckpointSaver"]
```

Sources: `[libs/langgraph/langgraph/graph/ui.py:61-130]()`

---

## Entity Map

**Diagram: UI integration code entities**

```mermaid
graph LR
    subgraph "libs/langgraph/langgraph/graph/ui.py"
        UIMessage["UIMessage"]
        RemoveUIMessage["RemoveUIMessage"]
        AnyUIMessage["AnyUIMessage"]
        push_ui_message["push_ui_message"]
        delete_ui_message["delete_ui_message"]
        ui_message_reducer["ui_message_reducer"]
    end

    subgraph "Graph State Schema"
        StateField["ui"]
    end

    subgraph "langgraph-sdk JS"
        useStream["useStream"]
    end

    push_ui_message -->|"produces"| UIMessage
    delete_ui_message -->|"produces"| RemoveUIMessage
    UIMessage --> AnyUIMessage
    RemoveUIMessage --> AnyUIMessage
    AnyUIMessage -->|"element type of"| StateField
    ui_message_reducer -->|"annotates"| StateField
    push_ui_message -->|"streams to"| useStream
    delete_ui_message -->|"streams to"| useStream
```

Sources: `[libs/langgraph/langgraph/graph/ui.py:1-58]`, `[libs/langgraph/langgraph/graph/ui.py:165-227]()`

---

## Lifecycle of a UI Message

The sequence below shows a full round-trip from node execution through frontend rendering and optional deletion.

**Diagram: Full UI message lifecycle**

```mermaid
sequenceDiagram
    participant node_function as "node_function"
    participant push_ui_message as "push_ui_message"
    participant StreamWriter as "StreamWriter"
    participant ui_message_reducer as "ui_message_reducer"
    participant useStream as "useStream"

    node_function->>push_ui_message: "push_ui_message(name='MyCard', props={...})"
    push_ui_message->>StreamWriter: "write UIMessage {id, name, props, metadata}"
    push_ui_message->>ui_message_reducer: "send UIMessage to ui_message_reducer"
    StreamWriter-->>useStream: "SSE event: UIMessage"
    useStream->>useStream: "render component"

    node_function->>push_ui_message: "push_ui_message(..., id=same_id, props={updated}, merge=True)"
    push_ui_message->>ui_message_reducer: "reducer merges props"
    StreamWriter-->>useStream: "SSE event: UIMessage (update)"
    useStream->>useStream: "re-render component with new props"

    node_function->>delete_ui_message: "delete_ui_message(id=same_id)"
    delete_ui_message->>StreamWriter: "write RemoveUIMessage"
    delete_ui_message->>ui_message_reducer: "reducer removes entry"
    StreamWriter-->>useStream: "SSE event: RemoveUIMessage"
    useStream->>useStream: "unmount component"
```

Sources: `[libs/langgraph/langgraph/graph/ui.py:61-162]`, `[libs/langgraph/langgraph/graph/ui.py:211-216]()`

---

## Frontend Consumption

The JavaScript SDK exposes a `useStream` React hook that parses the SSE stream and accumulates `UIMessage` events. For full documentation, see [5.2]().

Key behavior from the frontend perspective:
- The hook receives streamed `UIMessage` events keyed by `id`.
- When a `RemoveUIMessage` arrives, the component is removed from the rendered set.
- When `metadata.merge` is `true`, the hook can incrementally update `props` (e.g., for streaming text blocks).
- `metadata.message_id` allows UI components to be associated with specific LangChain messages `[libs/langgraph/langgraph/graph/ui.py:122-123]()`.

Sources: `[libs/langgraph/langgraph/graph/ui.py:111-124]()`

---

## Export Surface

`UIMessage`, `RemoveUIMessage`, `AnyUIMessage`, `push_ui_message`, `delete_ui_message`, and `ui_message_reducer` are all exported from `langgraph.graph.ui`:

`[libs/langgraph/langgraph/graph/ui.py:12-19]()`

The import path is:

```python
from langgraph.graph.ui import push_ui_message, delete_ui_message, ui_message_reducer
from langgraph.graph.ui import UIMessage, RemoveUIMessage, AnyUIMessage
```

Sources: `[libs/langgraph/langgraph/graph/ui.py:12-19]()`

---

# Page: Development Infrastructure

# Development Infrastructure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/_integration_test.yml](.github/workflows/_integration_test.yml)
- [.github/workflows/_lint.yml](.github/workflows/_lint.yml)
- [.github/workflows/_test.yml](.github/workflows/_test.yml)
- [.github/workflows/_test_langgraph.yml](.github/workflows/_test_langgraph.yml)
- [.github/workflows/_test_release.yml](.github/workflows/_test_release.yml)
- [.github/workflows/baseline.yml](.github/workflows/baseline.yml)
- [.github/workflows/bench.yml](.github/workflows/bench.yml)
- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [.github/workflows/release.yml](.github/workflows/release.yml)
- [.github/workflows/uv_lock_ugprade.yml](.github/workflows/uv_lock_ugprade.yml)
- [.gitignore](.gitignore)
- [Makefile](Makefile)
- [docs/.gitignore](docs/.gitignore)

</details>



This page provides a high-level overview of the testing infrastructure, continuous integration and deployment (CI/CD) workflows, benchmarking suites, and release automation for the LangGraph monorepo [/.github/workflows/ci.yml:1-198](), [/.github/workflows/release.yml:1-178](), [/.github/workflows/bench.yml:1-75](). 

As a PARENT page, this section summarizes core concepts and links to dedicated child pages for deep technical details.

For detailed information on individual topics, see:
- [Testing Infrastructure](#9.1) — Document pytest configuration, conftest fixtures, checkpointer fixtures, snapshot (`.ambr`) tests, assertion helpers, and integration test setups.
- [CI/CD Workflows](#9.2) — Document GitHub Actions workflows, change detection, lint/test matrices, integration tests, and PR automation.
- [Release Process](#9.3) — Document the release workflow, TestPyPI validation, trusted publishing to PyPI, GitHub release creation, and versioning strategy.
- [Benchmarking](#9.4) — Document the `bench/` suite and baseline/bench CI workflows.

---

## 9.1 Testing Infrastructure

The testing infrastructure ensures correctness across multiple storage backends, Python versions, and serialisation protocols [/.github/workflows/_test_langgraph.yml:14-54](). Tests are managed via `pytest` and configured per-package with shared fixtures for memory, SQLite, and Postgres checkpointers [libs/langgraph/pyproject.toml:58-60]().

**Testing Infrastructure Architecture**

```mermaid
graph TD
    subgraph "Natural Language Space"
        User["Developer / CI Runner"]
    end

    subgraph "Code Entity Space"
        Makefile["Makefile"]
        Pytest["pytest"]
        Conftest["conftest.py"]
        Checkpointers["InMemorySaver / SqliteSaver / PostgresSaver"]
        Snapshot["Syrupy Snapshot Tests (.ambr)"]
    end

    User -->|"make test"| Makefile
    Makefile -->|"uv run pytest"| Pytest
    Pytest --> Conftest
    Conftest --> Checkpointers
    Pytest --> Snapshot
```

Sources: [/.github/workflows/_test.yml:42-51](), [/.github/workflows/_test_langgraph.yml:44-46]()

For details, see [Testing Infrastructure](#9.1).

---

## 9.2 CI/CD Workflows

Continuous integration and deployment pipelines are orchestrated via GitHub Actions under `.github/workflows/` [/.github/workflows/ci.yml:1-198](). These workflows optimize resource utilization through path filtering, isolated lint matrices, and automated schema checks [/.github/workflows/ci.yml:26-157]().

**CI Pipeline Orchestration**

```mermaid
graph TD
    subgraph "Natural Language Space"
        PR["Pull Request / Push to Main"]
        ReleaseEvent["Manual Release Dispatch"]
    end

    subgraph "Code Entity Space"
        PathsFilter["dorny/paths-filter (.github/workflows/ci.yml)"]
        LintJob["_lint.yml"]
        TestJob["_test.yml"]
        IntegJob["_integration_test.yml"]
        ReleaseWorkflow["release.yml"]
    end

    PR --> PathsFilter
    PathsFilter -->|"libs/langgraph/**"| LintJob
    PathsFilter -->|"libs/cli/**"| IntegJob
    LintJob --> TestJob
    ReleaseEvent --> ReleaseWorkflow
```

Sources: [/.github/workflows/ci.yml:26-50](), [/.github/workflows/release.yml:1-10]()

For details, see [CI/CD Workflows](#9.2).

---

## 9.3 Release Process

Releases are handled via dedicated workflows supporting TestPyPI validation, trusted publishing via OIDC, and automated artifact upload [/.github/workflows/release.yml:1-178](), [/.github/workflows/_test_release.yml:1-97]().

- **Build Isolation**: Distribution packages are built using `uv build` in an isolated job to prevent credential leaks [/.github/workflows/release.yml:49-51]().
- **TestPyPI Validation**: Release candidates are pushed to TestPyPI and verified before official publishing [/.github/workflows/_test_release.yml:84-91]().
- **Trusted Publishing**: PyPI publishing uses short-lived OIDC tokens configured via `id-token: write` permissions [/.github/workflows/_test_release.yml:68-75]().

Sources: [/.github/workflows/release.yml:48-51](), [/.github/workflows/_test_release.yml:68-97]()

For details, see [Release Process](#9.3).

---

## 9.4 Benchmarking

Performance regression testing is executed via automated workflows comparing current commit metrics against a stored benchmark baseline [/.github/workflows/bench.yml:1-75](), [/.github/workflows/baseline.yml:1-37]().

- **Baseline Management**: Baseline data is saved and restored using GitHub Actions cache [/.github/workflows/bench.yml:32-40](), [/.github/workflows/baseline.yml:32-37]().
- **Execution**: Benchmarks run via `make benchmark-fast` and results are compared using `pyperf compare_to` [/.github/workflows/bench.yml:41-58]().

Sources: [/.github/workflows/bench.yml:32-58](), [/.github/workflows/baseline.yml:32-37]()

For details, see [Benchmarking](#9.4).

---

# Page: Testing Infrastructure

# Testing Infrastructure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [libs/checkpoint-sqlite/Makefile](libs/checkpoint-sqlite/Makefile)
- [libs/checkpoint/Makefile](libs/checkpoint/Makefile)
- [libs/cli/Makefile](libs/cli/Makefile)
- [libs/langgraph/Makefile](libs/langgraph/Makefile)
- [libs/langgraph/tests/any_str.py](libs/langgraph/tests/any_str.py)
- [libs/langgraph/tests/conftest.py](libs/langgraph/tests/conftest.py)
- [libs/langgraph/tests/conftest_checkpointer.py](libs/langgraph/tests/conftest_checkpointer.py)
- [libs/langgraph/tests/fake_chat.py](libs/langgraph/tests/fake_chat.py)
- [libs/langgraph/tests/test_pydantic.py](libs/langgraph/tests/test_pydantic.py)
- [libs/prebuilt/Makefile](libs/prebuilt/Makefile)
- [libs/prebuilt/tests/any_str.py](libs/prebuilt/tests/any_str.py)
- [libs/prebuilt/tests/conftest.py](libs/prebuilt/tests/conftest.py)
- [libs/prebuilt/tests/memory_assert.py](libs/prebuilt/tests/memory_assert.py)
- [libs/prebuilt/tests/messages.py](libs/prebuilt/tests/messages.py)
- [libs/sdk-py/Makefile](libs/sdk-py/Makefile)

</details>



This page documents the testing setup, pytest configuration, test matrices, assertion helpers (`any_str`, `fake_chat`, `memory_assert`), snapshot testing, and integration test setups used across the LangGraph monorepo. The infrastructure validates the core graph engine, persistence layers, and prebuilt components across multiple Python versions and database backends.

---

## Overview and Pytest Configuration

The test suite is structured around a parameterized pytest fixture system that executes tests against multiple backend implementations (in-memory, SQLite, PostgreSQL, and Redis). Pytest behavior and asynchronous event loops are configured via standard fixtures like `anyio_backend` [libs/langgraph/tests/conftest.py:43-44](). 

The core test environment is controlled by the `NO_DOCKER` environment variable, which dictates whether containerized backends are included in test collection [libs/langgraph/tests/conftest.py:39]().

```mermaid
graph TD
    subgraph "NaturalLanguageSpace [Test Environment Configuration]"
        A["ContainerizedBackends"]
        B["InProcessFallbacks"]
        C["AsyncEventLoop"]
    end

    subgraph "CodeEntitySpace [Pytest Configuration & Fixtures]"
        D["NO_DOCKER [libs/langgraph/tests/conftest.py:39]"]
        E["sync_checkpointer [libs/langgraph/tests/conftest.py:162]"]
        F["async_checkpointer [libs/langgraph/tests/conftest.py:206]"]
        G["anyio_backend [libs/langgraph/tests/conftest.py:43]"]
    end

    A --> D
    B --> D
    D --> E
    D --> F
    C --> G
```
Sources: [libs/langgraph/tests/conftest.py:39-44](), [libs/langgraph/tests/conftest.py:162-206]()

---

## Conftest Fixtures and Parameterization

The central test configuration resides in `libs/langgraph/tests/conftest.py`, which defines fixtures for checkpointers, stores, caches, durability levels, and deterministic UUID generation [libs/langgraph/tests/conftest.py:42-213]().

### Core Fixtures
- **`anyio_backend`**: Forces the asyncio backend for anyio-based async tests [libs/langgraph/tests/conftest.py:43-44]().
- **`deterministic_uuids`**: Mocks `uuid.uuid4` using `pytest_mock` to return a predictable sequence of UUIDs, stabilizing state snapshots [libs/langgraph/tests/conftest.py:48-52]().
- **`durability`**: Parameterizes durability levels across `"sync"`, `"async"`, and `"exit"` [libs/langgraph/tests/conftest.py:55-57]().
- **`cache`**: Parameterizes `BaseCache` implementations (`SqliteCache`, `InMemoryCache`, and `RedisCache`) [libs/langgraph/tests/conftest.py:60-89](). For `RedisCache`, worker-specific key prefixing (`test:cache:{worker_id}:`) isolates parallel tests run via `pytest-xdist` [libs/langgraph/tests/conftest.py:71-87]().

Sources: [libs/langgraph/tests/conftest.py:42-89]()

---

## Checkpointer and Store Fixtures Architecture

The testing framework uses factory functions defined in `libs/langgraph/tests/conftest_checkpointer.py` and `libs/langgraph/tests/conftest_store.py` to instantiate and tear down isolated database instances for every test function [libs/langgraph/tests/conftest.py:16-37]().

```mermaid
graph TD
    subgraph "Fixture_System [libs/langgraph/tests/conftest.py]"
        SC["sync_checkpointer [libs/langgraph/tests/conftest.py:162]"]
        AC["async_checkpointer [libs/langgraph/tests/conftest.py:206]"]
        SS["sync_store [libs/langgraph/tests/conftest.py:98]"]
        AS["async_store [libs/langgraph/tests/conftest.py:124]"]
    end

    subgraph "Checkpointer_Factories [libs/langgraph/tests/conftest_checkpointer.py]"
        CM["_checkpointer_memory [libs/langgraph/tests/conftest_checkpointer.py:44]"]
        CS["_checkpointer_sqlite [libs/langgraph/tests/conftest_checkpointer.py:60]"]
        CSA["_checkpointer_sqlite_aes [libs/langgraph/tests/conftest_checkpointer.py:67]"]
        CP["_checkpointer_postgres [libs/langgraph/tests/conftest_checkpointer.py:81]"]
        CPP["_checkpointer_postgres_pipe [libs/langgraph/tests/conftest_checkpointer.py:101]"]
        CPAIO["_checkpointer_postgres_aio [libs/langgraph/tests/conftest_checkpointer.py:152]"]
    end

    SC --> CM
    SC --> CS
    SC --> CSA
    SC --> CP
    SC --> CPP
    AC --> CPAIO
```
Sources: [libs/langgraph/tests/conftest.py:98-213](), [libs/langgraph/tests/conftest_checkpointer.py:44-196]()

---

## Snapshot (`.ambr`) Tests

Snapshot testing (via `syrupy`) is utilized across package test suites to verify that serialized structures, graph execution outputs, and API payloads remain stable across code changes. Snapshots are stored in `.ambr` files alongside test modules. When data models or graph schemas evolve intentionally, snapshots can be updated using pytest's `--snapshot-update` flag.

Sources: [libs/langgraph/tests/conftest.py:42-45]()

---

## Assertion Helpers (`any_str`, `fake_chat`, `memory_assert`)

LangGraph provides robust testing utility modules to handle dynamic outputs, LLM generation mocking, and state validation.

```mermaid
graph TD
    subgraph "NaturalLanguageSpace [Testing Utilities]"
        A["FlexibleStringMatching"]
        B["MockLLMResponses"]
        C["CheckpointerImmutability"]
    end

    subgraph "CodeEntitySpace [Test Assertion Helpers]"
        D["AnyStr [libs/langgraph/tests/any_str.py:33]"]
        E["FloatBetween [libs/langgraph/tests/any_str.py:13]"]
        F["FakeChatModel [libs/langgraph/tests/fake_chat.py:14]"]
        G["MemorySaverAssertImmutable [libs/langgraph/tests/conftest_checkpointer.py:18]"]
    end

    A --> D
    A --> E
    B --> F
    C --> G
```

### String and Object Matchers (`libs/langgraph/tests/any_str.py`)
To assert against values that contain dynamic fields (such as timestamps, UUIDs, or floating-point durations), `any_str.py` defines flexible comparison wrappers:
- **`AnyObject`**: Evaluates to `True` for any equality comparison [libs/langgraph/tests/any_str.py:8-10]().
- **`FloatBetween`**: Asserts that a float falls within a specified `[min_value, max_value]` range [libs/langgraph/tests/any_str.py:13-27]().
- **`AnyStr`**: Validates string prefixes or regular expression matches [libs/langgraph/tests/any_str.py:33-43]().
- **`AnyDict`**: Validates dictionary key-value correctness despite reordering [libs/langgraph/tests/any_str.py:49-63]().
- **`UnsortedSequence`**: Asserts sequence equality irrespective of element ordering [libs/langgraph/tests/any_str.py:77-86]().

### LLM Mocking (`libs/langgraph/tests/fake_chat.py`)
- **`FakeChatModel`**: Inherits from `GenericFakeChatModel` to simulate synchronous and asynchronous chat model generations and streaming chunks (`_generate`, `_stream`, `_astream`) [libs/langgraph/tests/fake_chat.py:14-157](). It supports tool binding (`bind_tools`) [libs/langgraph/tests/fake_chat.py:19-20]() and token-level streaming with whitespace preservation [libs/langgraph/tests/fake_chat.py:72-76]().

### Memory Assertions (`libs/langgraph/tests/conftest_checkpointer.py`)
- **`MemorySaverAssertImmutable`**: Ensures checkpoints stored in memory are not mutated post-write [libs/langgraph/tests/conftest_checkpointer.py:18]().
- **`MemorySaverNeedsPendingSendsMigration`**: Simulates legacy checkpoint structures to test automatic schema migrations for pending sends [libs/langgraph/tests/conftest_checkpointer.py:19]() [libs/langgraph/tests/conftest_checkpointer.py:53-56]().

Sources: [libs/langgraph/tests/any_str.py:8-92](), [libs/langgraph/tests/fake_chat.py:14-157](), [libs/langgraph/tests/conftest_checkpointer.py:15-20]()

---

## Integration Test Setups and Service Management

Integration tests require external services (PostgreSQL and Redis) which are orchestrated via Docker Compose configuration files.

| Service | Docker Image | Compose Configuration File |
|---|---|---|
| PostgreSQL | `pgvector/pgvector:pg16` | `libs/langgraph/tests/compose-postgres.yml` |
| Redis | `redis:alpine` | `libs/langgraph/tests/compose-redis.yml` |

The `Makefile` automates service lifecycle management for test runs:
- **`make start-services`**: Spawns Postgres and Redis containers, waiting for health checks to pass before test execution [libs/langgraph/Makefile:40-41]().
- **`make stop-services`**: Tears down containers and removes volumes [libs/langgraph/Makefile:43-44]().

Sources: [libs/langgraph/Makefile:40-45]()

---

# Page: CI/CD Workflows

# CI/CD Workflows

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/ISSUE_TEMPLATE/bug-report.yml](.github/ISSUE_TEMPLATE/bug-report.yml)
- [.github/ISSUE_TEMPLATE/config.yml](.github/ISSUE_TEMPLATE/config.yml)
- [.github/ISSUE_TEMPLATE/privileged.yml](.github/ISSUE_TEMPLATE/privileged.yml)
- [.github/PULL_REQUEST_TEMPLATE.md](.github/PULL_REQUEST_TEMPLATE.md)
- [.github/dependabot.yml](.github/dependabot.yml)
- [.github/workflows/_integration_test.yml](.github/workflows/_integration_test.yml)
- [.github/workflows/_lint.yml](.github/workflows/_lint.yml)
- [.github/workflows/_sdk_integration_test.yml](.github/workflows/_sdk_integration_test.yml)
- [.github/workflows/_test.yml](.github/workflows/_test.yml)
- [.github/workflows/_test_langgraph.yml](.github/workflows/_test_langgraph.yml)
- [.github/workflows/_test_release.yml](.github/workflows/_test_release.yml)
- [.github/workflows/baseline.yml](.github/workflows/baseline.yml)
- [.github/workflows/bench.yml](.github/workflows/bench.yml)
- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [.github/workflows/deploy-redirects.yml](.github/workflows/deploy-redirects.yml)
- [.github/workflows/release.yml](.github/workflows/release.yml)
- [.github/workflows/reopen_on_assignment.yml](.github/workflows/reopen_on_assignment.yml)
- [.github/workflows/require_issue_link.yml](.github/workflows/require_issue_link.yml)
- [.github/workflows/tag-external-issues.yml](.github/workflows/tag-external-issues.yml)
- [.github/workflows/tag-external-prs.yml](.github/workflows/tag-external-prs.yml)
- [.github/workflows/uv_lock_ugprade.yml](.github/workflows/uv_lock_ugprade.yml)
- [libs/checkpoint-conformance/Makefile](libs/checkpoint-conformance/Makefile)
- [libs/checkpoint-conformance/langgraph/checkpoint/conformance/__init__.py](libs/checkpoint-conformance/langgraph/checkpoint/conformance/__init__.py)
- [libs/checkpoint-conformance/langgraph/checkpoint/conformance/initializer.py](libs/checkpoint-conformance/langgraph/checkpoint/conformance/initializer.py)
- [libs/checkpoint-conformance/langgraph/checkpoint/conformance/report.py](libs/checkpoint-conformance/langgraph/checkpoint/conformance/report.py)
- [libs/checkpoint-conformance/langgraph/checkpoint/conformance/spec/test_copy_thread.py](libs/checkpoint-conformance/langgraph/checkpoint/conformance/spec/test_copy_thread.py)
- [libs/checkpoint-conformance/langgraph/checkpoint/conformance/spec/test_delete_for_runs.py](libs/checkpoint-conformance/langgraph/checkpoint/conformance/spec/test_delete_for_runs.py)

</details>



This page documents the GitHub Actions workflows, change-detection filters, lint/test matrices, integration test suites, issue/PR automation, and release pipelines governing the LangGraph monorepo codebase.

---

## Workflow Inventory & Repository Mapping

All workflow definitions reside under `.github/workflows/`. Workflows prefixed with an underscore (`_`) are modular, reusable job definitions invoked via `workflow_call` [.github/workflows/ci.yml:75](). 

| Workflow File | Logical System | Trigger Mechanism | Scope & Purpose |
|---|---|---|---|
| [.github/workflows/ci.yml]() | `ci` | `push` (main), `pull_request`, `workflow_dispatch` | Central pipeline orchestrating lint, test, schema verification, and integration tests [.github/workflows/ci.yml:2-10]() |
| [.github/workflows/_lint.yml]() | `lint` | `workflow_call` | Runs `ruff` and monorepo lint targets per package [/.github/workflows/_lint.yml:4-8]() |
| [.github/workflows/_test.yml]() | `test` | `workflow_call` | Executes package test suites across Python versions [/.github/workflows/_test.yml:4-10]() |
| [.github/workflows/_test_langgraph.yml]() | `test-langgraph` | `workflow_call` | Runs parallel test suites and strict msgpack tests for `libs/langgraph` [.github/workflows/_test_langgraph.yml:1-5]() |
| [.github/workflows/_integration_test.yml]() | `integration-test` | `workflow_call` | Builds Docker images and runs CLI integration tests [.github/workflows/_integration_test.yml:3-8]() |
| [.github/workflows/_sdk_integration_test.yml]() | `sdk-py-integration-test` | `workflow_call` | Exercises `libs/sdk-py` against containerized backends |
| [.github/workflows/bench.yml]() | `benchmark` | `pull_request` (libs/** paths) | Compares performance benchmarks against cached baseline |
| [.github/workflows/baseline.yml]() | `baseline` | `push` (main), `workflow_dispatch` | Generates and caches baseline benchmarks for `libs/langgraph` |
| [.github/workflows/uv_lock_ugprade.yml]() | `upgrade-dependencies` | Weekly cron (`0 0 * * 0`), `workflow_dispatch` | Upgrades dependency locks via `uv lock --upgrade` [/.github/workflows/uv_lock_ugprade.yml:4-8]() |
| [.github/workflows/release.yml]() | `release` | `workflow_dispatch` | Multi-stage release pipeline for package distribution [.github/workflows/release.yml:3-9]() |
| [.github/workflows/_test_release.yml]() | `test-release` | `workflow_call` | Publishes test distributions to TestPyPI [.github/workflows/_test_release.yml:3-10]() |
| [.github/workflows/deploy-redirects.yml]() | `deploy` | `push` (main on docs/**), Schedule | Compiles and deploys documentation redirects to GitHub Pages [.github/workflows/deploy-redirects.yml:3-14]() |

Sources: [.github/workflows/ci.yml:2-10](), [.github/workflows/_lint.yml:4-8](), [.github/workflows/_test.yml:4-10](), [.github/workflows/_test_langgraph.yml:1-5](), [.github/workflows/_integration_test.yml:3-8](), [.github/workflows/bench.yml:3-6](), [.github/workflows/baseline.yml:4-9](), [.github/workflows/uv_lock_ugprade.yml:4-8](), [.github/workflows/release.yml:3-9](), [.github/workflows/_test_release.yml:3-10](), [.github/workflows/deploy-redirects.yml:3-14]()

---

## Main CI Pipeline (`ci.yml`)

The primary continuous integration gate is defined in [.github/workflows/ci.yml](). 

### Concurrency and Path Filtering

To conserve runner capacity, [.github/workflows/ci.yml]() implements a concurrency group that cancels in-progress runs when a new commit is pushed to the same reference [.github/workflows/ci.yml:21-23](). 

The initial `changes` job evaluates changed files using `dorny/paths-filter` [.github/workflows/ci.yml:26-34]():
- `python`: Matches `libs/langgraph/**`, `libs/sdk-py/**`, `libs/cli/**`, `libs/checkpoint/**`, `libs/checkpoint-sqlite/**`, `libs/checkpoint-postgres/**`, `libs/checkpoint-conformance/**`, `libs/prebuilt/**` [.github/workflows/ci.yml:39-47]().
- `deps`: Matches `**/pyproject.toml` and `**/uv.lock` [.github/workflows/ci.yml:48-50]().
- `sdk_py`: Matches `libs/sdk-py/**` and `libs/langgraph/**` [.github/workflows/ci.yml:51-56]().

Title: "CI Workflow Architecture and Filtering"
```mermaid
graph TD
    Trigger["Push / PR Event"] --> ChangesJob["changes (.github/workflows/ci.yml)"]
    ChangesJob -->|python || deps| LintJob["lint (.github/workflows/_lint.yml)"]
    ChangesJob -->|python || deps| TestJob["test (.github/workflows/_test.yml)"]
    ChangesJob -->|python || deps| TestLangGraph["test-langgraph (.github/workflows/_test_langgraph.yml)"]
    ChangesJob -->|python| CheckMethods["check-sdk-methods (.github/scripts/check_sdk_methods.py)"]
    ChangesJob -->|python| CheckSchema["check-schema (libs/cli/generate_schema.py)"]
    ChangesJob -->|python || deps| IntegrationTest["integration-test (.github/workflows/_integration_test.yml)"]
    ChangesJob -->|sdk_py| SdkPyIntegration["sdk-py-integration-test (.github/workflows/_sdk_integration_test.yml)"]
    
    LintJob --> SuccessGate["ci_success (.github/workflows/ci.yml)"]
    TestJob --> SuccessGate
    TestLangGraph --> SuccessGate
    CheckMethods --> SuccessGate
    CheckSchema --> SuccessGate
    IntegrationTest --> SuccessGate
    SdkPyIntegration --> SuccessGate
```
Sources: [.github/workflows/ci.yml:21-57]()

### Gate Job (`ci_success`)

The `ci_success` job uses `always()` execution semantics to aggregate status outcomes from all parallel verification jobs [.github/workflows/ci.yml:173-187](). It fails if any upstream job has a status of `failure` or `cancelled`, providing a stable target for GitHub branch protection requirements [.github/workflows/ci.yml:191]().

Sources: [.github/workflows/ci.yml:173-198]()

---

## Reusable Workflows and Execution Matrices

### Linting (`_lint.yml`)

Package linting executes via [.github/workflows/_lint.yml]() on Python `3.12` [.github/workflows/_lint.yml:31](). It detects changed files within the target package path, installs lint dependencies via `uv sync --frozen --group lint`, and invokes `make lint_package` and `make lint_tests` [.github/workflows/_lint.yml:52-78](). Setting `RUFF_OUTPUT_FORMAT: github` produces inline code annotations on pull requests [.github/workflows/_lint.yml:16]().

Sources: [.github/workflows/_lint.yml:1-78]()

### Testing Matrices (`_test.yml` and `_test_langgraph.yml`)

Standard package tests run across Python `3.10`, `3.11`, `3.12`, `3.13`, and `3.14` via [.github/workflows/_test.yml]() [.github/workflows/_test.yml:19-24]().
- Dependencies are synchronized with `uv sync --frozen --group test --no-dev` [.github/workflows/_test.yml:45]().
- Test execution invokes `make test` [.github/workflows/_test.yml:50]().
- A working tree check verifies that tests leave no untracked modified files [.github/workflows/_test.yml:52-63]().

Core graph execution tests in `libs/langgraph` use [.github/workflows/_test_langgraph.yml](), invoking `make test_parallel` and running strict `msgpack` Pregel tests on Python `3.13` with `LANGGRAPH_STRICT_MSGPACK="true"` [.github/workflows/_test_langgraph.yml:46-53]().

Sources: [.github/workflows/_test.yml:1-63](), [.github/workflows/_test_langgraph.yml:1-65]()

### CLI Integration Tests (`_integration_test.yml`)

The CLI integration workflow ([.github/workflows/_integration_test.yml]()) tests container generation across multiple example application directories and Python versions (`3.10`, `3.14`) [.github/workflows/_integration_test.yml:17-32]().

Title: "CLI Integration Test Flow"
```mermaid
graph TD
    Checkout["actions/checkout"] --> SetupPython["uv_setup (Python 3.10 / 3.14)"]
    SetupPython --> InstallCli["pip install -e . (libs/cli)"]
    InstallCli --> BuildService["langgraph build -t langgraph-test-x"]
    BuildService --> RunTest["run_langgraph_cli_test.py (Timeout: 300s)"]
    BuildService --> BuildMonorepo["Build JS/Python Monorepos & Prerelease Fixtures"]
    BuildMonorepo --> TestMonorepo["Verify Python Version Constraints & Lock Versions"]
```
Sources: [.github/workflows/_integration_test.yml:39-132]()

The workflow tests standard graphs, JS and Python monorepo setups, and prerelease package requirements (verifying explicit package versions such as `langgraph==1.2.6` inside containers) [.github/workflows/_integration_test.yml:76-132]().

Sources: [.github/workflows/_integration_test.yml:1-163]()

---

## Schema and SDK Consistency Checks

- **SDK Method Matching:** [.github/workflows/ci.yml]() invokes `python .github/scripts/check_sdk_methods.py` to ensure client SDK method signatures remain synchronized with server capabilities [.github/workflows/ci.yml:121]().
- **Configuration Schema Verification:** [.github/workflows/ci.yml]() runs `uv run python generate_schema.py` inside `libs/cli` and checks for diffs against `schemas/schema.json` [.github/workflows/ci.yml:144-155]().

Sources: [.github/workflows/ci.yml:109-158]()

---

## Benchmarking Subsystem

Performance regression detection is handled by [.github/workflows/baseline.yml]() and [.github/workflows/bench.yml]() [.github/workflows/baseline.yml:1-37](), [.github/workflows/bench.yml:1-71]().

Title: "Benchmark Performance Regression Flow"
```mermaid
flowchart LR
    Baseline["baseline.yml (libs/langgraph/out/benchmark-baseline.json)"] -->|Cache Restore| BenchWorkflow["bench.yml (libs/langgraph)"]
    BenchWorkflow --> RunFast["make benchmark-fast (out/benchmark.json)"]
    RunFast --> Compare["pyperf compare_to out/main.json out/changes.json"]
    Compare --> Notice["actions/github-script core.notice()"]
```
Sources: [.github/workflows/baseline.yml:31-37](), [.github/workflows/bench.yml:33-71]()

- **Baseline Generation:** [.github/workflows/baseline.yml]() runs on pushes to `main`, executing `make benchmark` and caching results [.github/workflows/baseline.yml:3-37]().
- **PR Comparison:** [.github/workflows/bench.yml]() restores the baseline cache on pull requests, runs `make benchmark-fast`, and executes `pyperf compare_to` to post regression/improvement metrics as PR annotations [.github/workflows/bench.yml:33-71]().

Sources: [.github/workflows/baseline.yml:1-37](), [.github/workflows/bench.yml:1-71]()

---

## Dependency Automation & External Contributor Controls

- **Weekly Lock Upgrade:** [.github/workflows/uv_lock_ugprade.yml]() runs weekly via cron (`0 0 * * 0`), executing `make lock-upgrade` across all packages and opening an automated pull request via `peter-evans/create-pull-request` [.github/workflows/uv_lock_ugprade.yml:4-43]().
- **Issue Link Validation:** [.github/workflows/require_issue_link.yml]() enforces that external pull requests reference an approved issue, labeling and closing non-compliant PRs unless overridden by maintainers [.github/workflows/require_issue_link.yml:12-145]().
- **Issue Templates:** Contact links and bug report metadata are configured in [.github/ISSUE_TEMPLATE/config.yml]() and associated templates [.github/ISSUE_TEMPLATE/config.yml:1-15]().

Sources: [.github/workflows/uv_lock_ugprade.yml:1-43](), [.github/workflows/require_issue_link.yml:12-145](), [.github/ISSUE_TEMPLATE/config.yml:1-15]()

---

## Release Pipeline & Security Isolation

Managed by [.github/workflows/release.yml]() and [.github/workflows/_test_release.yml]() [.github/workflows/release.yml:1-318](), [.github/workflows/_test_release.yml:1-97]().

### Security Architecture

To prevent supply-chain escalation vulnerabilities (e.g., a compromised build dependency reading publication tokens), permissions and jobs are strictly segregated:
1. **Build Job:** Runs with `contents: read` permissions only [.github/workflows/release.yml:11-12](). Executes `uv build` and uploads distribution artifacts [.github/workflows/release.yml:50-57]().
2. **Publish Job:** Requires `id-token: write` permissions for PyPI trusted publishing [.github/workflows/_test_release.yml:68-75](). Consumes artifacts generated by the isolated build step [.github/workflows/_test_release.yml:79-82]().

Sources: [.github/workflows/release.yml:11-48](), [.github/workflows/_test_release.yml:68-82]()

### Version Resolution

The `Check Version` step parses `pyproject.toml` or falls back to package `__init__.py` files when dynamic versioning is configured, generating tags matching package naming conventions [.github/workflows/release.yml:59-81]().

Sources: [.github/workflows/release.yml:1-318]()

---

## Python Version Coverage Summary

| Workflow File | Supported Python Versions |
|---|---|
| [.github/workflows/_lint.yml]() | `3.12` [.github/workflows/_lint.yml:31]() |
| [.github/workflows/_test.yml]() | `3.10`, `3.11`, `3.12`, `3.13`, `3.14` [.github/workflows/_test.yml:20-24]() |
| [.github/workflows/_test_langgraph.yml]() | `3.10`, `3.11`, `3.12`, `3.13`, `3.14` [.github/workflows/_test_langgraph.yml:15-19]() |
| [.github/workflows/_integration_test.yml]() | `3.10`, `3.14` [.github/workflows/_integration_test.yml:17-19]() |
| [.github/workflows/bench.yml]() | `3.11` [.github/workflows/bench.yml:24]() |
| [.github/workflows/baseline.yml]() | `3.11` [.github/workflows/baseline.yml:22]() |
| [.github/workflows/release.yml]() | `3.11` [.github/workflows/release.yml:15]() |
| [.github/workflows/_test_release.yml]() | `3.10` [.github/workflows/_test_release.yml:12]() |
| [.github/workflows/uv_lock_ugprade.yml]() | `3.10` [.github/workflows/uv_lock_ugprade.yml:24]() |

Sources: [.github/workflows/_lint.yml:31](), [.github/workflows/_test.yml:20-24](), [.github/workflows/_test_langgraph.yml:15-19](), [.github/workflows/_integration_test.yml:17-19](), [.github/workflows/bench.yml:24](), [.github/workflows/baseline.yml:22](), [.github/workflows/release.yml:15](), [.github/workflows/_test_release.yml:12](), [.github/workflows/uv_lock_ugprade.yml:24]()

---

# Page: Release Process

# Release Process

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/_integration_test.yml](.github/workflows/_integration_test.yml)
- [.github/workflows/_lint.yml](.github/workflows/_lint.yml)
- [.github/workflows/_test.yml](.github/workflows/_test.yml)
- [.github/workflows/_test_langgraph.yml](.github/workflows/_test_langgraph.yml)
- [.github/workflows/_test_release.yml](.github/workflows/_test_release.yml)
- [.github/workflows/baseline.yml](.github/workflows/baseline.yml)
- [.github/workflows/bench.yml](.github/workflows/bench.yml)
- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [.github/workflows/release.yml](.github/workflows/release.yml)
- [.github/workflows/uv_lock_ugprade.yml](.github/workflows/uv_lock_ugprade.yml)

</details>



## Purpose and Scope

This document details the release automation workflow for LangGraph and its companion packages within the monorepo. It covers the manually-triggered GitHub Actions release pipeline ([.github/workflows/release.yml:1-318]()), TestPyPI validation procedures ([.github/workflows/_test_release.yml:1-97]()), trusted publishing using OpenID Connect (OIDC) to PyPI, git-based changelog generation, and versioning strategies across the ecosystem.

Sources: [.github/workflows/release.yml:1-318](), [.github/workflows/_test_release.yml:1-97]()

---

## Workflow Jobs

The release pipeline ([.github/workflows/release.yml:1-318]()) executes a sequence of jobs designed to isolate build privileges from release credentials, ensuring maximum supply-chain security.

| Job Name | Depends On | Purpose |
|----------|------------|---------|
| `build` | - | Builds distribution packages via `uv build` and extracts version/tag outputs [.github/workflows/release.yml:18-82]() |
| `release-notes` | `build` | Compares git tags and compiles a release body using `git log` [.github/workflows/release.yml:83-141]() |
| `pre-release-checks` | `build`, `release-notes` | Installs and tests the package artifacts [.github/workflows/release.yml:142-178]() |
| `publish` | `build`, `release-notes`, `pre-release-checks` | Publishes wheels and source distributions to PyPI via trusted publishing [.github/workflows/release.yml:243-285]() |
| `mark-release` | `build`, `release-notes`, `pre-release-checks`, `publish` | Creates a GitHub Release and attaches build artifacts [.github/workflows/release.yml:286-318]() |

Sources: [.github/workflows/release.yml:17-141](), [.github/workflows/release.yml:243-318]()

---

## Job Dependency Graph

Title: "GitHub Actions Release Job Dependencies"
```mermaid
graph TB
    Trigger["workflow_dispatch trigger<br/>inputs.working-directory"]
    
    Build["build job<br/>- uv build<br/>- upload-artifact: dist<br/>- outputs: pkg-name, version, tag"]
    
    ReleaseNotes["release-notes job<br/>- git tag --sort=-creatordate<br/>- git log PREV_TAG..HEAD<br/>- outputs: release-body"]
    
    PreCheck["pre-release-checks job<br/>- uv sync --frozen<br/>- import dist package"]
    
    Publish["publish job<br/>- permissions: id-token: write<br/>- download-artifact: dist<br/>- pypa/gh-action-pypi-publish"]
    
    MarkRelease["mark-release job<br/>- permissions: contents: write<br/>- ncipollo/release-action@v1<br/>- artifacts: dist/*"]
    
    Trigger --> Build
    Trigger --> ReleaseNotes
    
    Build --> PreCheck
    ReleaseNotes --> PreCheck
    
    Build --> Publish
    ReleaseNotes --> Publish
    PreCheck --> Publish
    
    Build --> MarkRelease
    ReleaseNotes --> MarkRelease
    PreCheck --> MarkRelease
    Publish --> MarkRelease
```

**Purpose**: Illustrates the dependency flow and parallel execution stages in [.github/workflows/release.yml:1-318]().

Sources: [.github/workflows/release.yml:1-141](), [.github/workflows/release.yml:243-318]()

---

## Trigger and Inputs

The release workflow is initiated manually through `workflow_dispatch` ([.github/workflows/release.yml:4-9]()). It accepts a single required parameter:

| Input | Type | Default | Description |
|-------|------|---------|-------------|
| `working-directory` | string | `libs/langgraph` | Target package directory within the repository |

Supported packages in the monorepo include `libs/langgraph`, `libs/checkpoint`, `libs/checkpoint-sqlite`, `libs/checkpoint-postgres`, `libs/prebuilt`, `libs/cli`, and `libs/sdk-py` ([.github/ci.yml:63-73]()).

Sources: [.github/workflows/release.yml:3-9](), [.github/ci.yml:63-73]()

---

## Build Stage

The `build` job runs on `ubuntu-latest` and handles compiling the package distribution ([.github/workflows/release.yml:18-82]()). 

### Version Detection & Tagging

Title: "Version Extraction and Tag Generation Logic"
```mermaid
graph TB
    CheckVersion["check-version step"]
    
    GrepName["grep '^name = ' pyproject.toml"]
    
    CheckDynamic{"grep 'dynamic.*version'<br/>in pyproject.toml?"}
    
    GrepVersion["grep '^version = '<br/>pyproject.toml"]
    GrepInit["grep '^__version__'<br/>DIR_NAME/__init__.py"]
    
    SedShort["sed -e 's/langgraph//g'<br/>-e 's/-//g'"]
    
    FormatTag{"SHORT_PKG_NAME<br/>empty?"}
    
    TagVersion["TAG=VERSION<br/>(for langgraph)"]
    TagPrefixed["TAG=SHORT_PKG_NAME==VERSION<br/>(e.g., checkpoint==4.0.1)"]
    
    SetOutputs["GITHUB_OUTPUT:<br/>pkg-name, short-pkg-name,<br/>version, tag"]
    
    CheckVersion --> GrepName
    GrepName --> CheckDynamic
    
    CheckDynamic -->|"No (static)"| GrepVersion
    CheckDynamic -->|"Yes (dynamic)"| GrepInit
    
    GrepVersion --> SedShort
    GrepInit --> SedShort
    
    SedShort --> FormatTag
    
    FormatTag -->|"Yes"| TagVersion
    FormatTag -->|"No"| TagPrefixed
    
    TagVersion --> SetOutputs
    TagPrefixed --> SetOutputs
```

**Purpose**: Describes how package names, versions, and git tags are parsed dynamically from `pyproject.toml` or module initializers ([.github/workflows/release.yml:60-81]()).

Sources: [.github/workflows/release.yml:60-81]()

---

## Release Notes Generation

The `release-notes` job queries git history to find the previous tag matching the package regex and aggregates all commit subjects between the previous tag and `HEAD` ([.github/workflows/release.yml:83-141]()).

Title: "Git Tag Comparison and Validation"
```mermaid
graph TB
    CheckTags["check-tags step"]
    
    TestEmpty{"SHORT_PKG_NAME<br/>empty?"}
    
    RegexCore["REGEX='^\\d+\\.\\d+\\.\\d+((a|b|rc)\\d+)?$'"]
    RegexPkg["REGEX='^$SHORT_PKG_NAME==\\d+\\.\\d+\\.\\d+((a|b|rc)\\d+)?$'"]
    
    GitTag["git tag --sort=-creatordate"]
    
    GrepP["grep -P $REGEX"]
    
    Head["head -1"]
    
    Compare{"TAG == PREV_TAG?"}
    
    ExitOne["exit 1<br/>'No new version to release'"]
    
    SetPrevTag["echo prev-tag=$PREV_TAG<br/>>> GITHUB_OUTPUT"]
    
    CheckTags --> TestEmpty
    
    TestEmpty -->|"Yes (langgraph)"| RegexCore
    TestEmpty -->|"No"| RegexPkg
    
    RegexCore --> GitTag
    RegexPkg --> GitTag
    
    GitTag --> GrepP
    GrepP --> Head
    Head --> Compare
    
    Compare -->|"Yes"| ExitOne
    Compare -->|"No"| SetPrevTag
```

**Purpose**: Visualizes tag filtering and duplicate release prevention logic ([.github/workflows/release.yml:98-120]()).

Sources: [.github/workflows/release.yml:98-120]()

---

## TestPyPI Validation & Pre-Release Checks

Before publishing to production PyPI, packages undergo pre-release validation. The reusable workflow `_test_release.yml` publishes packages to TestPyPI via OIDC trusted publishing ([.github/workflows/_test_release.yml:1-97]()).

Title: "TestPyPI Validation Flow"
```mermaid
graph TB
    TestRelease[".github/workflows/_test_release.yml"]
    
    BuildJob["build job:<br/>uv build"]
    
    UploadArtifact["actions/upload-artifact@v7<br/>name: test-dist"]
    
    PublishJob["publish job:<br/>permissions.id-token: write"]
    
    PyPIPublish["pypa/gh-action-pypi-publish@release/v1"]
    
    RepoURL["repository-url:<br/>https://test.pypi.org/legacy/"]
    
    SkipExisting["skip-existing: true"]
    
    TestRelease --> BuildJob
    BuildJob --> UploadArtifact
    UploadArtifact --> PublishJob
    
    PublishJob --> PyPIPublish
    PyPIPublish --> RepoURL
    PyPIPublish --> SkipExisting
```

**Purpose**: Outlines the TestPyPI staging workflow structure ([.github/workflows/_test_release.yml:1-97]()).

Sources: [.github/workflows/_test_release.yml:1-97]()

---

## PyPI Publishing

The production `publish` job uses Trusted Publishing (`id-token: write`) to securely exchange short-lived tokens with PyPI without storing static API keys ([.github/workflows/release.yml:243-285]()).

Title: "PyPI Production Release Workflow"
```mermaid
graph TB
    Publish["publish job<br/>needs: pre-release-checks"]
    
    Checkout["actions/checkout@v6"]
    
    SetupUV["./.github/actions/uv_setup<br/>python-version: 3.11"]
    
    DownloadArtifact["actions/download-artifact@v7<br/>name: dist"]
    
    PyPIAction["pypa/gh-action-pypi-publish@release/v1"]
    
    PackagesDir["packages-dir:<br/>$working-directory/dist/"]
    
    PyPIOrgLegacy["Publish to:<br/>pypi.org/legacy/"]
    
    Publish --> Checkout
    Checkout --> SetupUV
    SetupUV --> DownloadArtifact
    DownloadArtifact --> PyPIAction
    
    PyPIAction --> PackagesDir
    PyPIAction --> PyPIOrgLegacy
```

**Purpose**: Details the steps required to publish verified distribution packages to PyPI ([.github/workflows/release.yml:243-285]()).

Sources: [.github/workflows/release.yml:243-285]()

---

## GitHub Release Creation

The final `mark-release` job leverages `ncipollo/release-action@v1` to generate a GitHub release tagged with the appropriate version string and attaches all built wheels and source archives from the `dist/` artifact directory ([.github/workflows/release.yml:286-318]()).

Title: "GitHub Release and Artifact Attachment"
```mermaid
graph TB
    MarkRelease["mark-release job<br/>needs: publish"]
    
    Checkout["actions/checkout@v6"]
    
    DownloadArtifact["actions/download-artifact@v7<br/>name: dist"]
    
    CreateTag["ncipollo/release-action@v1"]
    
    Artifacts["artifacts: 'dist/*'"]
    
    TagFormat["tag: VERSION or SHORT_PKG_NAME==VERSION"]
    
    Body["body: release-notes output"]
    
    MarkRelease --> Checkout
    Checkout --> DownloadArtifact
    DownloadArtifact --> CreateTag
    
    CreateTag --> Artifacts
    CreateTag --> TagFormat
    CreateTag --> Body
```

**Purpose**: Summarizes GitHub release creation and asset attachment ([.github/workflows/release.yml:286-318]()).

Sources: [.github/workflows/release.yml:286-318]()

---

# Page: Benchmarking

# Benchmarking

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/_integration_test.yml](.github/workflows/_integration_test.yml)
- [.github/workflows/_lint.yml](.github/workflows/_lint.yml)
- [.github/workflows/_test.yml](.github/workflows/_test.yml)
- [.github/workflows/_test_langgraph.yml](.github/workflows/_test_langgraph.yml)
- [.github/workflows/_test_release.yml](.github/workflows/_test_release.yml)
- [.github/workflows/baseline.yml](.github/workflows/baseline.yml)
- [.github/workflows/bench.yml](.github/workflows/bench.yml)
- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [.github/workflows/release.yml](.github/workflows/release.yml)
- [.github/workflows/uv_lock_ugprade.yml](.github/workflows/uv_lock_ugprade.yml)
- [libs/langgraph/bench/__main__.py](libs/langgraph/bench/__main__.py)
- [libs/langgraph/bench/fanout_to_subgraph.py](libs/langgraph/bench/fanout_to_subgraph.py)
- [libs/langgraph/bench/pydantic_state.py](libs/langgraph/bench/pydantic_state.py)
- [libs/langgraph/bench/react_agent.py](libs/langgraph/bench/react_agent.py)
- [libs/langgraph/bench/sequential.py](libs/langgraph/bench/sequential.py)
- [libs/langgraph/bench/wide_dict.py](libs/langgraph/bench/wide_dict.py)
- [libs/langgraph/bench/wide_state.py](libs/langgraph/bench/wide_state.py)
- [libs/langgraph/tests/test_interruption.py](libs/langgraph/tests/test_interruption.py)

</details>



## Purpose and Scope
This page documents the benchmarking infrastructure for LangGraph, which measures execution overhead, streaming latency, serialization cost, and state-management performance across various graph topologies. It covers the performance test suite located in `libs/langgraph/bench/` and the continuous integration (CI) workflows that track performance regressions between pull requests and the `main` branch using `pyperf`.

---

## 1. Benchmarking Suite Architecture (`bench/`)

The performance benchmark suite is defined in `libs/langgraph/bench/` and executed via `libs/langgraph/bench/__main__.py`. It uses `pyperf` to measure precise execution times across different graph structures, state schemas, and checkpointer configurations.

The suite includes the following benchmark patterns:
- **Sequential (`bench/sequential.py`)**: Measures linear graph execution overhead through a chain of sequential nodes.
- **Fanout to Subgraph (`libs/langgraph/bench/fanout_to_subgraph.py`)**: Tests parallel task distribution (`Send` API) across multiple subgraphs, both with and without state persistence (`InMemorySaver`).
- **Wide State (`libs/langgraph/bench/wide_state.py`)**: Tests serialization and memory overhead when managing large, deeply nested dictionary or object states (e.g., `wide_state_25x300`, `wide_state_15x600`).
- **ReAct Agent (`libs/langgraph/bench/react_agent.py`)**: Simulates iterative reasoning and tool-calling loops (`create_react_agent`) over 10x and 100x iteration scales.
- **Pydantic State (`libs/langgraph/bench/pydantic_state.py`)**: Evaluates validation and overhead costs when graph state is backed by Pydantic models instead of standard `TypedDict`.

```mermaid
graph TD
    Main["libs/langgraph/bench/__main__.py"] --> Seq["bench/sequential.py"]
    Main --> Fan["libs/langgraph/bench/fanout_to_subgraph.py"]
    Main --> Wide["libs/langgraph/bench/wide_state.py"]
    Main --> React["libs/langgraph/bench/react_agent.py"]
    Main --> Pyd["libs/langgraph/bench/pydantic_state.py"]
    
    Fan --> SubGraph["StateGraph / Pregel"]
    Wide --> Checkpointer["InMemorySaver"]
    React --> PregelCore["Pregel Engine"]

    classDef default fill:#fff,stroke:#000,stroke-width:1px;
```
*Figure 1: Benchmark suite components and entry points.*

Sources: `libs/langgraph/bench/__main__.py:1-224`, `libs/langgraph/bench/fanout_to_subgraph.py:1-50`

---

## 2. Execution and Measurement Mechanics

The benchmarking harness sets up event loops using `uvloop` and executes asynchronous and synchronous streaming tests across graph compilation targets.

### Key Harness Functions
- `arun(graph: Pregel, input: dict)`: Asynchronously consumes all stream chunks from `graph.astream()` using `durability="exit"` and a high recursion limit (`libs/langgraph/bench/__main__.py:20-33`).
- `arun_first_event_latency(graph: Pregel, input: dict)`: Measures time-to-first-event by running `graph.astream()` until the first yielded item and immediately closing the stream (`libs/langgraph/bench/__main__.py:36-55`).
- `run(...)` / `run_first_event_latency(...)`: Synchronous equivalents using `graph.stream()` (`libs/langgraph/bench/__main__.py:57-92`).

```mermaid
sequenceDiagram
    participant Runner as "pyperf Runner"
    participant Main as "__main__.py:arun()"
    participant Pregel as "langgraph.pregel.Pregel"
    participant Saver as "langgraph.checkpoint.memory.InMemorySaver"

    Runner->>Main: "Execute benchmark iteration"
    Main->>Pregel: "astream(input, config, durability='exit')"
    loop Stream Consumption
        Pregel->>Saver: "Read / Write Checkpoint State"
        Pregel-->>Main: "Yield stream chunk"
    end
    Main-->>Runner: "Complete iteration"
```
*Figure 2: Execution flow during benchmark test runs.*

Sources: `libs/langgraph/bench/__main__.py:20-92`

---

## 3. CI Workflows and Regression Testing

Performance regressions are tracked automatically via two dedicated GitHub Actions workflows: `.github/workflows/baseline.yml` and `.github/workflows/bench.yml`.

### Baseline Generation (`baseline.yml`)
Triggered on pushes to `main` or via manual dispatch (`.github/workflows/baseline.yml:1-12`). It executes the benchmark suite, outputs performance metrics to `libs/langgraph/out/benchmark-baseline.json`, and stores the artifact in the GitHub Actions cache indexed by commit SHA (`.github/workflows/baseline.yml:30-38`).

### Pull Request Comparison (`bench.yml`)
Triggered on pull requests modifying `libs/**` (`.github/workflows/bench.yml:1-7`). It performs the following steps:
1. Sets up Python 3.11 with `uv` (`.github/workflows/bench.yml:24-31`).
2. Restores the cached baseline (`libs/langgraph/out/benchmark-baseline.json`) (`.github/workflows/bench.yml:32-40`).
3. Runs fast benchmarks via `make -s benchmark-fast` (`.github/workflows/bench.yml:41-48`).
4. Uses `pyperf compare_to` to generate a statistical comparison table between the baseline and the pull request changes (`.github/workflows/bench.yml:49-58`).
5. Posts benchmark notices as annotations on the pull request via `actions/github-script` (`.github/workflows/bench.yml:59-75`).

```mermaid
graph TD
    MainPush["Push to main / Dispatch"] --> BaseWF[".github/workflows/baseline.yml"]
    BaseWF --> MakeBench["make -s benchmark"]
    MakeBench --> SaveCache["Save benchmark-baseline.json to Cache"]

    PR["Pull Request to libs/**"] --> BenchWF[".github/workflows/bench.yml"]
    SaveCache -.-> RestoreCache["Restore baseline.json"]
    RestoreCache --> RunBench["make -s benchmark-fast"]
    RunBench --> Compare["pyperf compare_to main.json changes.json"]
    Compare --> Annotate["Post GitHub PR Notice Annotation"]

    classDef default fill:#fff,stroke:#000,stroke-width:1px;
```
*Figure 3: CI workflow separation for baseline tracking and pull request regression checks.*

Sources: `.github/workflows/baseline.yml:1-38`, `.github/workflows/bench.yml:1-76`

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [libs/cli/langgraph_cli/__init__.py](libs/cli/langgraph_cli/__init__.py)
- [libs/cli/langgraph_cli/cli.py](libs/cli/langgraph_cli/cli.py)
- [libs/cli/langgraph_cli/config.py](libs/cli/langgraph_cli/config.py)
- [libs/cli/pyproject.toml](libs/cli/pyproject.toml)
- [libs/cli/tests/unit_tests/cli/test_cli.py](libs/cli/tests/unit_tests/cli/test_cli.py)
- [libs/cli/tests/unit_tests/test_config.py](libs/cli/tests/unit_tests/test_config.py)
- [libs/cli/uv.lock](libs/cli/uv.lock)
- [libs/langgraph/langgraph/func/__init__.py](libs/langgraph/langgraph/func/__init__.py)
- [libs/langgraph/langgraph/graph/state.py](libs/langgraph/langgraph/graph/state.py)
- [libs/langgraph/langgraph/pregel/__init__.py](libs/langgraph/langgraph/pregel/__init__.py)
- [libs/langgraph/langgraph/pregel/_checkpoint.py](libs/langgraph/langgraph/pregel/_checkpoint.py)
- [libs/langgraph/langgraph/pregel/_loop.py](libs/langgraph/langgraph/pregel/_loop.py)
- [libs/langgraph/langgraph/pregel/_task_status.py](libs/langgraph/langgraph/pregel/_task_status.py)
- [libs/langgraph/langgraph/pregel/main.py](libs/langgraph/langgraph/pregel/main.py)
- [libs/langgraph/langgraph/types.py](libs/langgraph/langgraph/types.py)
- [libs/langgraph/tests/__snapshots__/test_pregel.ambr](libs/langgraph/tests/__snapshots__/test_pregel.ambr)
- [libs/langgraph/tests/__snapshots__/test_pregel_async.ambr](libs/langgraph/tests/__snapshots__/test_pregel_async.ambr)
- [libs/langgraph/tests/memory_assert.py](libs/langgraph/tests/memory_assert.py)
- [libs/langgraph/tests/test_delta_channel_exit_mode.py](libs/langgraph/tests/test_delta_channel_exit_mode.py)
- [libs/langgraph/tests/test_delta_channel_fork.py](libs/langgraph/tests/test_delta_channel_fork.py)
- [libs/langgraph/tests/test_delta_channel_supersteps_bound.py](libs/langgraph/tests/test_delta_channel_supersteps_bound.py)
- [libs/langgraph/tests/test_delta_channel_to_plain.py](libs/langgraph/tests/test_delta_channel_to_plain.py)
- [libs/langgraph/tests/test_delta_channel_update_state.py](libs/langgraph/tests/test_delta_channel_update_state.py)
- [libs/langgraph/tests/test_interrupt_state.py](libs/langgraph/tests/test_interrupt_state.py)
- [libs/langgraph/tests/test_pregel.py](libs/langgraph/tests/test_pregel.py)
- [libs/langgraph/tests/test_pregel_async.py](libs/langgraph/tests/test_pregel_async.py)
- [libs/langgraph/tests/test_state.py](libs/langgraph/tests/test_state.py)
- [libs/sdk-py/langgraph_sdk/__init__.py](libs/sdk-py/langgraph_sdk/__init__.py)
- [libs/sdk-py/langgraph_sdk/auth/__init__.py](libs/sdk-py/langgraph_sdk/auth/__init__.py)
- [libs/sdk-py/langgraph_sdk/auth/exceptions.py](libs/sdk-py/langgraph_sdk/auth/exceptions.py)
- [libs/sdk-py/langgraph_sdk/auth/types.py](libs/sdk-py/langgraph_sdk/auth/types.py)
- [libs/sdk-py/langgraph_sdk/client.py](libs/sdk-py/langgraph_sdk/client.py)
- [libs/sdk-py/langgraph_sdk/schema.py](libs/sdk-py/langgraph_sdk/schema.py)
- [libs/sdk-py/pyproject.toml](libs/sdk-py/pyproject.toml)
- [libs/sdk-py/tests/test_auth.py](libs/sdk-py/tests/test_auth.py)

</details>



This glossary defines codebase-specific terms, jargon, and domain concepts used throughout the LangGraph repository. It serves as a technical reference for onboarding engineers to understand the implementation details and data flow of the framework.

## Core Concepts

### Pregel
The underlying execution engine for LangGraph. It is based on the Pregel graph processing model, where nodes execute in "supersteps." In each step, nodes that have received updates (triggers) execute in parallel and write updates to shared state (channels), which then trigger subsequent nodes.

*   **Implementation**: The main loop is managed by `SyncPregelLoop` and `AsyncPregelLoop` in `[libs/langgraph/tests/test_pregel.py:73-73]()`.
*   **Task Orchestration**: `PregelRunner` handles the actual execution of node logic `[libs/langgraph/tests/test_pregel.py:74-74]()`.
*   **Entry Point**: The `Pregel` class is the compiled executable form of a graph `[libs/langgraph/langgraph/pregel/__init__.py:1-1]`.

Sources: `[libs/langgraph/tests/test_pregel.py:73-74]`, `[libs/langgraph/langgraph/pregel/__init__.py:1-1]`

### Channel
A state container within a graph. Channels are not just variables; they have specific behaviors for how they handle updates (e.g., overwriting, appending, or aggregating).

| Channel Type | Code Entity | Description |
| :--- | :--- | :--- |
| **LastValue** | `LastValue` `[libs/langgraph/tests/test_pregel.py:61-61]()` | Stores only the most recent value written to it. |
| **Topic** | `Topic` `[libs/langgraph/tests/test_pregel.py:62-62]()` | A queue-like channel that accumulates values until they are consumed. |
| **BinaryOperatorAggregate** | `BinaryOperatorAggregate` `[libs/langgraph/tests/test_pregel.py:58-58]()` | Applies a reducer function (e.g., `operator.add`) to aggregate new values with existing ones. |
| **EphemeralValue** | `EphemeralValue` `[libs/langgraph/tests/test_pregel.py:60-60]()` | Values that exist only for the duration of a single step. |
| **UntrackedValue** | `UntrackedValue` `[libs/langgraph/tests/test_pregel.py:63-63]()` | Values that are not tracked in checkpoints. |
| **DeltaChannel** | `DeltaChannel` `[libs/langgraph/tests/test_pregel.py:59-59]()` | Specialized channel for accumulating incremental updates. |

Sources: `[libs/langgraph/tests/test_pregel.py:58-63]()`

### Checkpoint
A persisted snapshot of the graph's state at a specific point in time (a "thread"). Checkpoints allow for "Time Travel," error recovery, and human-in-the-loop interactions.

*   **Data Model**: Defined by the `Checkpoint` TypedDict `[libs/langgraph/tests/test_pregel.py:44-44]()`.
*   **Interface**: All savers must implement `BaseCheckpointSaver` `[libs/langgraph/tests/test_pregel.py:42-43]()`.
*   **Validation**: The system ensures valid checkpointer types using `ensure_valid_checkpointer` `[libs/langgraph/langgraph/types.py:119-129]()`.

Sources: `[libs/langgraph/tests/test_pregel.py:42-44]`, `[libs/langgraph/langgraph/types.py:119-129]()`

### Thread
A unique identifier for a specific instance of a graph execution. All checkpoints within the same `thread_id` share a history.

Sources: `[libs/langgraph/langgraph/pregel/main.py:82-82]()`

### Reducer
A function used by a `BinaryOperatorAggregate` channel to combine a new update with the current state.
*   **Signature**: `(current_state, update) -> new_state`.
*   **Usage**: Defined via `Annotated[Type, reducer_function]` in a `TypedDict` state schema `[libs/langgraph/langgraph/graph/state.py:136-138]()`.

Sources: `[libs/langgraph/langgraph/graph/state.py:136-138]()`

---

## Control Flow Primitives

### Command
A control object returned by a node to dynamically influence graph execution. It can update state, route to a specific node, or trigger an interrupt.

*   **Definition**: `Command` class/dataclass `[libs/langgraph/langgraph/types.py:91-91]()`.
*   **Usage**: Used to specify `goto` targets and `update` state keys `[libs/langgraph/tests/test_pregel.py:184-187]()`.

Sources: `[libs/langgraph/langgraph/types.py:91-91]`, `[libs/langgraph/tests/test_pregel.py:184-187]()`

### Send
A primitive used for dynamic fan-out (map-reduce patterns). It allows a node to schedule multiple instances of another node with different inputs.

*   **Definition**: `Send` class `[libs/langgraph/langgraph/types.py:90-90]()`.
*   **Implementation**: Handled by the graph builder during compilation to manage branching `[libs/langgraph/langgraph/graph/state.py:86-86]()`.

Sources: `[libs/langgraph/langgraph/types.py:90-90]`, `[libs/langgraph/langgraph/graph/state.py:86-86]()`

### Interrupt
A mechanism to pause graph execution and wait for external input.

*   **Function**: `interrupt()` used within a node to halt and return a value to the caller `[libs/langgraph/langgraph/types.py:93-93]()`.
*   **Types**: Represented by the `Interrupt` dataclass `[libs/langgraph/langgraph/types.py:85-85]()`.

Sources: `[libs/langgraph/langgraph/types.py:85-93]()`

---

## Code Mapping Diagrams

### Execution Flow: From User Call to Pregel Loop
This diagram maps high-level API calls to the internal classes handling the Pregel execution loop, specifically showing the association between user-facing `StateGraph` and internal `Pregel` entities.

```mermaid
graph TD
    User["UserCode"] -- "graph.compile()" --> Compiled["CompiledStateGraph"]
    Compiled -- "inherits from" --> Pregel["Pregel libs/langgraph/langgraph/pregel/main.py"]
    
    subgraph "PregelEngine"
        Pregel -- "instantiates" --> Loop["SyncPregelLoop / AsyncPregelLoop libs/langgraph/langgraph/pregel/_loop.py"]
        Loop -- "manages steps via" --> Runner["PregelRunner libs/langgraph/langgraph/pregel/_runner.py"]
        Runner -- "executes tasks" --> ExecTask["PregelExecutableTask libs/langgraph/langgraph/types.py"]
    end
    
    subgraph "StatePersistence"
        Loop -- "reads/writes" --> Saver["BaseCheckpointSaver libs/langgraph/checkpoint/base.py"]
        ExecTask -- "updates" --> Channels["BaseChannel libs/langgraph/channels/base.py"]
    end

    style User stroke-dasharray: 5 5
```
Sources: `[libs/langgraph/langgraph/pregel/main.py:1-207]`, `[libs/langgraph/langgraph/graph/state.py:131-210]`

### Remote Execution: SDK to API Server
This diagram shows how the `LangGraphClient` interacts with remote resources and how the CLI facilitates local development of these services.

```mermaid
graph LR
    subgraph "ClientSDK libs/sdk-py/langgraph_sdk/"
        Client["LangGraphClient client.py"]
        Client --> Runs["RunsClient _async/runs.py"]
        Client --> Threads["ThreadsClient _async/threads.py"]
        Client --> Assistants["AssistantsClient _async/assistants.py"]
    end

    subgraph "RemoteInfrastructure"
        Runs -- "HTTPRequest" --> API["LangGraph Server API"]
        API -- "runs" --> Graph["Pregel Graph Instance"]
        Graph -- "persists to" --> DB["Postgres / SQLite Saver"]
    end

    subgraph "CLITool libs/cli/langgraph_cli/"
        CLI["langgraph cli.py"] -- "up / dev" --> API
        CLI -- "configures via" --> LGJson["langgraph.json config.py"]
    end
```
Sources: `[libs/sdk-py/langgraph_sdk/client.py:16-55]`, `[libs/cli/langgraph_cli/cli.py:1-205]`, `[libs/cli/langgraph_cli/config.py:1-201]`

---

## Technical Abbreviations & Jargon

| Term | Full Name | Context |
| :--- | :--- | :--- |
| **Durability** | Execution Durability | Controls when changes are persisted (`sync`, `async`, `exit`) `[libs/langgraph/langgraph/types.py:99-105]()`. |
| **StreamMode** | Streaming Mode | Determines output format (`values`, `updates`, `messages`, etc.) `[libs/langgraph/langgraph/types.py:132-146]()`. |
| **HIL** | Human-in-the-Loop | Patterns involving `interrupt` and state snapshots for manual approval `[libs/langgraph/langgraph/types.py:85-93]()`. |
| **Managed Value** | Managed Value | Values provided by the framework like `BaseStore` or `BaseCache` `[libs/langgraph/langgraph/graph/state.py:69-72]()`. |
| **Checkpointer** | Checkpoint Saver | Interface for persisting graph state across steps `[libs/langgraph/langgraph/types.py:110-116]()`. |

Sources: `[libs/langgraph/langgraph/types.py:85-146]`, `[libs/langgraph/langgraph/graph/state.py:69-72]`

## Deployment & CLI Jargon

*   **langgraph.json**: The primary configuration file for the LangGraph CLI, defining dependencies, graphs, and environment variables `[libs/cli/langgraph_cli/cli.py:41-101]()`.
*   **Functional API**: The `@task` and `@entrypoint` decorators used to define workflows without a class-based graph builder `[libs/langgraph/tests/test_pregel.py:66-66]()`.
*   **RemoteGraph**: A proxy class that allows interacting with a graph hosted on a remote LangGraph server as if it were a local graph `[libs/langgraph/langgraph/types.py:50-51]()`.

Sources: `[libs/cli/langgraph_cli/cli.py:41-101]`, `[libs/langgraph/tests/test_pregel.py:66-66]`, `[libs/langgraph/langgraph/types.py:50-51]`