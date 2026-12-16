<!-- source: DeepWiki mcp.deepwiki.com · repo ai-boost/awesome-harness-engineering · page 6 Glossary · fetched 2026-11-13 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [AGENTS.md](AGENTS.md)
- [README.md](README.md)
- [templates/AGENTS.md](templates/AGENTS.md)
- [templates/HARNESS_CHECKLIST.md](templates/HARNESS_CHECKLIST.md)
- [templates/IMPLEMENT.md](templates/IMPLEMENT.md)
- [templates/PLAN.md](templates/PLAN.md)
- [verify_urls.py](verify_urls.py)

</details>



This glossary defines the technical terms, jargon, and domain-specific concepts used within the `awesome-harness-engineering` repository. These terms represent the building blocks of **Harness Engineering**: the discipline of designing the scaffolding—context, tools, planning, and verification—that surrounds an AI model to ensure reliable task execution [README.md:26-28]().

---

## Core Concepts

### Harness Engineering
The discipline of designing the scaffolding — context delivery, tool interfaces, planning artifacts, verification loops, memory systems, and sandboxes — that surrounds an AI agent [README.md:26-28](). The "harness not the model" philosophy posits that the environment determines success or failure on real tasks [README.md:28-29]().

### Agent Loop
The fundamental execution cycle of an agent, typically following the ReAct (Thought/Action/Observation) pattern [README.md:36-36](). The harness provides the infrastructure for each step of this loop, including tool execution and observation parsing [README.md:66-66]().

### Context Compaction
Strategies for managing the finite context window of a model by reducing token usage without losing critical information [README.md:38-38](). This includes autonomous compression and progressive compaction stages [README.md:20-21]().

### Model Context Protocol (MCP)
An open standard for connecting AI models to data sources and tools [README.md:40-40](). It allows for standardized tool registration and interoperability across different agent frameworks [README.md:21-21]().

### Verification Loop
A system of deterministic controls (linters, tests) and inferential controls (LLM-as-judge) used to validate agent outputs [README.md:44-44](). In a robust harness, agents are expected to run their own verification commands before marking a task as complete [templates/AGENTS.md:69-77]().

---

## Harness Artifacts (Templates)

The repository provides standardized templates for managing agent state and behavior.

| Artifact | File Path | Purpose |
| :--- | :--- | :--- |
| **AGENTS.md** | [templates/AGENTS.md:1-81]() | Project-level instructions and permission boundaries for agents. |
| **PLAN.md** | [templates/PLAN.md:1-51]() | A living document for task decomposition, milestones, and verification gates. |
| **IMPLEMENT.md** | [templates/IMPLEMENT.md:1-53]() | An append-only log capturing decisions, deviations, and resolved questions. |
| **Checklist** | [templates/HARNESS_CHECKLIST.md:1-63]() | A pre-production review tool for validating harness design. |

**Sources:** [templates/AGENTS.md:1-5](), [templates/PLAN.md:1-5](), [templates/IMPLEMENT.md:1-4](), [templates/HARNESS_CHECKLIST.md:1-4]().

---

## Technical Tooling

### URL Verification Pipeline
The repository includes a Python-based utility `verify_urls.py` to ensure the integrity of curated resources using an asynchronous pipeline [verify_urls.py:1-16]().

**Diagram: URL Verification Data Flow**
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["README.md"] -- "Contains Markdown Links" --> B["URLValidator.extract_urls()"]
    end

    subgraph "Code Entity Space"
        B -- "List[str]" --> C["URLValidator.split_urls()"]
        D["url_verification_cache.json"] -- "Dict[str, URLResult]" --> C
        C -- "to_check: List[str]" --> E["URLValidator.check_all()"]
        E -- "async aiohttp" --> F["URLValidator.check_one()"]
        F -- "Semaphore Control" --> G["Network Request"]
        G -- "URLStatus Enum" --> H["URLResult Dataclass"]
        H -- "JSON Serialization" --> I["print_summary()"]
    end
```
**Sources:** [verify_urls.py:30-46](), [verify_urls.py:48-59](), [verify_urls.py:60-70](), [verify_urls.py:94-110](), [verify_urls.py:112-145]().

---

## Domain Jargon

### Entropy Management
The practice of using periodic agents to repair documentation drift and maintain the "health" of the harness environment [README.md:75-75]().

### Progressive Compaction
A multi-stage strategy for reducing context as a session grows, moving from simple message pruning to autonomous summarization [README.md:38-38]().

### Verification Gate
A specific command or check (e.g., `npm test`, `flake8`) defined in a `PLAN.md` that must pass before a milestone is considered complete [templates/PLAN.md:20-25]().

### Permission Tiers
A three-tier model for tool safety defined in `AGENTS.md` [templates/AGENTS.md:45-48]():
1.  **Allowed**: Tasks the agent can perform autonomously [templates/AGENTS.md:50-54]().
2.  **Restricted**: Tasks requiring human-in-the-loop (HITL) confirmation or escalation [templates/AGENTS.md:55-59]().
3.  **Not Allowed**: Explicitly forbidden actions like modifying CI/CD pipelines [templates/AGENTS.md:60-63]().

---

## Harness-to-Code Mapping

This diagram bridges the conceptual harness primitives to their implementation within the repository's templates and scripts.

**Diagram: Harness Primitive Mapping**
```mermaid
graph LR
    subgraph "Harness Primitives"
        P1["Permissions & Safety"]
        P2["Task Decomposition"]
        P3["State Persistence"]
        P4["Resource Integrity"]
    end

    subgraph "Code Entities"
        C1["templates/AGENTS.md"]
        C2["templates/PLAN.md"]
        C3["templates/IMPLEMENT.md"]
        C4["verify_urls.py"]
    end

    P1 --> C1
    P2 --> C2
    P3 --> C3
    P4 --> C4

    C1 -- "Defines" --> D1["## Tool permissions"]
    C2 -- "Defines" --> D2["## Milestones"]
    C3 -- "Defines" --> D3["## Log (Append-only)"]
    C4 -- "Uses" --> D4["class URLValidator"]
```
**Sources:** [templates/AGENTS.md:45-48](), [templates/PLAN.md:18-25](), [templates/IMPLEMENT.md:12-30](), [verify_urls.py:48-48]().