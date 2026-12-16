<!-- source: DeepWiki mcp.deepwiki.com · repo ashishpatel26/500-AI-Agents-Projects · page 8 Glossary · fetched 2026-11-13 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/dco.yml](.github/workflows/dco.yml)
- [.github/workflows/jekyll-gh-pages.yml](.github/workflows/jekyll-gh-pages.yml)
- [CONTRIBUTION.md](CONTRIBUTION.md)
- [README.md](README.md)
- [agents/21-pii-sanitization-agent/README.md](agents/21-pii-sanitization-agent/README.md)
- [agents/21-pii-sanitization-agent/agent.py](agents/21-pii-sanitization-agent/agent.py)
- [crewai_mcp_course/README.md](crewai_mcp_course/README.md)
- [web/src/content.js](web/src/content.js)

</details>



This page defines codebase-specific terms, jargon, abbreviations, and domain concepts essential for engineers working on the **500-AI-Agents-Projects** repository. It covers agentic architecture, framework-specific abstractions, repository conventions, and security patterns used in the local agent implementations.

## Core Agentic Concepts

| Term | Definition | Code Reference |
|:---|:---|:---|
| **Agentic Workflow** | A stateful process where an LLM controls the flow of execution, often involving planning, tool use, and self-correction. | [README.md:73-83]() |
| **Multi-Agent System (MAS)** | A design pattern where multiple specialized agents collaborate to solve a task (e.g., Researcher + Writer). | [crewai_mcp_course/README.md:38-53]() |
| **Tool/Action** | A function or interface provided to an agent to interact with the external world (e.g., web search, API call). | [web/src/content.js:10-14]() |
| **Orchestrator** | The component (like `Crew` or `StateGraph`) that manages the execution order and state sharing between agents. | [README.md:71-77]() |
| **RAG (Retrieval-Augmented Generation)** | A technique connecting LLMs to external data sources to provide grounded answers. | [README.md:73-83]() |

### Mapping Natural Language to Code Entities (Orchestration)
The following diagram bridges the conceptual "Agent Workflow" to the specific classes and files found in the repository.

```mermaid
graph LR
    subgraph "Natural Language Space"
        A["'Role-based Team'"]
        B["'Stateful Graph'"]
        C["'Autonomous Tool Use'"]
    end

    subgraph "Code Entity Space"
        A --> D["Crew (crewai)"]
        B --> E["StateGraph (langgraph)"]
        C --> F["FastMCP (FastMCP Server)"]
        
        D -.-> G["agents/NN-agent-name/agent.py"]
        E -.-> G
        F -.-> H["crewai_mcp_course/lesson_03/mcp_server.py"]
    end
```
**Sources:** [README.md:71-83](), [crewai_mcp_course/README.md:77-80](), [CONTRIBUTION.md:27-32]()

---

## Framework-Specific Terminology

### CrewAI
*   **Crew**: The container for agents and tasks that defines the strategy for execution (sequential, hierarchical) [README.md:74]().
*   **Task**: A specific assignment given to an agent with a clear description and expected output [crewai_mcp_course/README.md:14-15]().

### LangGraph
*   **StateGraph**: A graph structure where nodes represent functions and edges represent transitions, maintaining a persistent `State` object [README.md:73]().

### Agno (formerly Phidata)
*   **Assistant**: The primary class used to define a single agent with built-in tool and knowledge base support [README.md:76]().

### MCP (Model Context Protocol)
*   **FastMCP**: A high-level framework for building MCP servers that provide tools and resources to agents [crewai_mcp_course/README.md:1-5]().
*   **MCP Server**: A standardized service that exposes local or remote tools to an LLM agent [crewai_mcp_course/README.md:24-28]().

---

## Repository Conventions

### Agent Standard Layout
Every agent in the `agents/` directory must adhere to a "Five-File Layout" to ensure reproducibility and compatibility with the React Atlas frontend [CONTRIBUTION.md:25-36]().

*   `agent.py`: The entrypoint script [CONTRIBUTION.md:32]().
*   `metadata.yaml`: Structured data for the web catalog [CONTRIBUTION.md:36]().
*   `README.md`: Documentation and sample output [CONTRIBUTION.md:31]().
*   `requirements.txt`: Pinned dependencies [CONTRIBUTION.md:34]().
*   `.env.example`: Template for required environment variables [CONTRIBUTION.md:35]().

### Metadata Schema
The `metadata.yaml` file uses specific enumerated values to drive the UI filters in `web/src/content.js`.

| Field | Expected Values |
|:---|:---|
| `framework` | `langgraph`, `crewai`, `autogen`, `agno`, `llamaindex` [CONTRIBUTION.md:50]() |
| `difficulty` | `beginner`, `intermediate`, `advanced` [CONTRIBUTION.md:53]() |
| `llm` | e.g., `gpt-4o-mini`, `claude-3-5-sonnet` [CONTRIBUTION.md:54]() |

### Code vs. Use Case
*   **Runnable Agent**: A self-contained project in `agents/` that can be executed locally [README.md:58]().
*   **Use Case**: A reference to an external repository or implementation listed in the `README.md` tables [README.md:91-108]().

---

## Security & Compliance Jargon

### PII Sanitization
The process of detecting and redacting Personally Identifiable Information (PII) before data is sent to an LLM [agents/21-pii-sanitization-agent/README.md:3-4]().

*   **Fail-Closed**: A security posture where, if the sanitization service fails, the agent redacts everything rather than risking a leak of raw PII [agents/21-pii-sanitization-agent/agent.py:54-60]().
*   **Context Modes**: Specific PII detection profiles such as `financial`, `medical`, or `legal` [agents/21-pii-sanitization-agent/agent.py:42-45]().
*   **DCO (Developer Certificate of Origin)**: A requirement for contributors to sign off on commits to certify they have the right to submit the code under the MIT license [CONTRIBUTION.md:117-145]().

### PII Agent Data Flow
This diagram illustrates the "Fail-Closed" logic implemented in the sanitization agent.

```mermaid
graph TD
    subgraph "agents/21-pii-sanitization-agent/agent.py"
        Input["Raw Text Input"] --> Call["sanitize() function"]
        Call --> Req["requests.post(ENDPOINT)"]
        
        Req -- "200 OK" --> Success["Return JSON Data"]
        Req -- "RequestException" --> FailClosed["[REDACTED — service unreachable]"]
        Req -- "402 Payment" --> PayReq["[REDACTED — payment required]"]
        
        Success --> Output["Sanitized Content"]
        FailClosed --> Output
        PayReq --> Output
    end
```
**Sources:** [agents/21-pii-sanitization-agent/agent.py:37-81]()

---

## Technical Infrastructure

### React Atlas
The Single Page Application (SPA) located in `web/` that serves as the visual catalog for the repository [web/src/content.js:3-5]().

*   **import.meta.glob**: A Vite-specific feature used to dynamically import all agent `metadata.yaml` and `README.md` files at build time [web/src/content.js:7-20]().
*   **slugify**: A utility function in `web/src/content.js` that converts titles into URL-friendly strings for hash-based routing [web/src/content.js:32-41]().
*   **content.js**: The data processing layer that parses the root `README.md` markdown tables into JSON objects for the UI [web/src/content.js:131-234]().

### CI/CD Terms
*   **jekyll-gh-pages.yml**: The GitHub Action responsible for building the React app and deploying it to GitHub Pages [ .github/workflows/jekyll-gh-pages.yml:1-5]().
*   **DCO Check**: A workflow that ensures every commit includes a `Signed-off-by` line [ .github/workflows/dco.yml:1-5]().

**Sources:** [web/src/content.js:7-41](), [web/src/content.js:131-234](), [ .github/workflows/jekyll-gh-pages.yml:1-5](), [ .github/workflows/dco.yml:1-5]()