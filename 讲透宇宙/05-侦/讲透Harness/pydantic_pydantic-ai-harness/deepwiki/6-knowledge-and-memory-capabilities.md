<!-- source: DeepWiki mcp.deepwiki.com · repo pydantic/pydantic-ai-harness · page 6 Knowledge and Memory Capabilities · fetched 2026-11-13 -->

# Knowledge and Memory Capabilities

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/memory.md](docs/memory.md)
- [docs/skills.md](docs/skills.md)
- [pydantic_ai_harness/memory/README.md](pydantic_ai_harness/memory/README.md)
- [pydantic_ai_harness/memory/_capability.py](pydantic_ai_harness/memory/_capability.py)
- [pydantic_ai_harness/skills/README.md](pydantic_ai_harness/skills/README.md)
- [pydantic_ai_harness/skills/__init__.py](pydantic_ai_harness/skills/__init__.py)
- [pydantic_ai_harness/skills/_capability.py](pydantic_ai_harness/skills/_capability.py)
- [pydantic_ai_harness/skills/_loader.py](pydantic_ai_harness/skills/_loader.py)
- [tests/memory/test_memory.py](tests/memory/test_memory.py)

</details>



This section provides an overview of how the agent in `pydantic-ai-harness` manages and utilizes information. It covers persistent memory, the integration of skills and repository context, documentation lookup, and system reminders designed to maintain instruction fidelity. These capabilities collectively enable the agent to operate effectively by providing it with relevant context and the ability to learn and adapt across runs.

## Memory Capability

The `Memory` capability provides agents with a persistent notebook, allowing them to store, retrieve, and update information across different runs. This notebook is structured using Markdown files, with `MEMORY.md` serving as the main file for bounded, automatically injected context. Other files can hold longer notes, which the agent can access on demand using dedicated tools. The `Memory` capability offers tools such as `write_memory`, `read_memory`, `delete_memory`, and `search_memory` to interact with this persistent storage. It supports various store backends, including in-memory, file-based, SQLite, and PostgreSQL, each offering different persistence and concurrency guarantees.

For details, see [Memory Capability](#6.1).

Sources:
- [pydantic_ai_harness/memory/README.md:1-14]()
- [pydantic_ai_harness/memory/README.md:15-22]()
- [pydantic_ai_harness/memory/README.md:73-78]()

## Skills and Repo Context

The `Skills` capability allows agents to dynamically load specialized instructions, known as Agent Skills, on demand. These skills are defined in `SKILL.md` files within designated skill libraries. The agent initially sees only the skill's name and description, and can use a `load_capability` tool to inject the full instructions into its context when needed. This mechanism prevents the agent's initial prompt from becoming overly long while still providing access to a broad range of specialized knowledge.

Additionally, the agent can leverage repository context, such as `AGENTS.md` or `CLAUDE.md` files, and the overall repository structure at the start of a run. The Pydantic AI Docs lookup capability further enhances the agent's ability to access relevant documentation.

For details, see [Skills and Repo Context](#6.2).

Sources:
- [pydantic_ai_harness/skills/README.md:1-9]()
- [pydantic_ai_harness/skills/README.md:70-79]()

### Agent Skill Loading Process

```mermaid
graph TD
    A[Agent Initialization] --> B{Skills Capability `pydantic_ai_harness.skills.Skills`};
    B --> C[Scan Skill Libraries `pydantic_ai_harness.skills._loader.load_skill_libraries`];
    C --> D{For each `SKILL.md`};
    D --> E[Extract Frontmatter `_extract_frontmatter`];
    E --> F[Parse Frontmatter `_parse_frontmatter`];
    F --> G[Validate Skill Definition `_validate_name`];
    G --> H[Create Deferred Capability `_to_capability`];
    H --> I[Agent's Capability Catalog];
    I --> J{Model needs skill?};
    J -- Yes --> K[Call `load_capability` tool];
    K --> L[Inject Skill Instructions into Prompt];
    L --> M[Agent Executes with Skill Context];
    J -- No --> I;
```

Sources:
- [pydantic_ai_harness/skills/_capability.py:70-81]()
- [pydantic_ai_harness/skills/_loader.py:63-80]()
- [pydantic_ai_harness/skills/_loader.py:82-113]()
- [pydantic_ai_harness/skills/_loader.py:145-160]()
- [pydantic_ai_harness/skills/_capability.py:141-149]()

## System Reminders

System reminders are a mechanism to re-inject crucial guidance into the agent's context mid-run, effectively countering "instruction fade" where initial instructions might be pushed out of the context window by subsequent interactions. This capability ensures that core directives and constraints remain salient to the agent throughout its operation. It also interacts with prompt caching mechanisms to ensure that these reminders are safely and efficiently managed without unnecessarily busting the cache.

For details, see [System Reminders](#6.3).

---

