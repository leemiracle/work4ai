<!-- source: DeepWiki mcp.deepwiki.com · repo onyx-dot-app/onyx · page 5 AI Assistants and Personas · fetched 2026-11-19 -->

# AI Assistants and Personas

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [backend/ee/onyx/db/persona.py](backend/ee/onyx/db/persona.py)
- [backend/onyx/db/persona.py](backend/onyx/db/persona.py)
- [backend/onyx/server/features/persona/api.py](backend/onyx/server/features/persona/api.py)
- [backend/onyx/server/features/persona/models.py](backend/onyx/server/features/persona/models.py)
- [backend/onyx/server/features/tool/api.py](backend/onyx/server/features/tool/api.py)
- [backend/onyx/server/features/tool/models.py](backend/onyx/server/features/tool/models.py)
- [backend/tests/external_dependency_unit/db/test_agent_sharing_groups.py](backend/tests/external_dependency_unit/db/test_agent_sharing_groups.py)
- [backend/tests/integration/common_utils/managers/persona.py](backend/tests/integration/common_utils/managers/persona.py)
- [backend/tests/unit/onyx/db/test_persona_display_priority.py](backend/tests/unit/onyx/db/test_persona_display_priority.py)

</details>



**Purpose**: This page documents the AI Assistant (Persona) system in Onyx, which allows administrators and users to configure specialized AI agents with custom behaviors, knowledge sources, tools, and model settings. Personas are the primary mechanism for tailoring AI responses to specific use cases and user needs.

For information about how personas are used in chat message processing, see [Chat and Conversation System](#4). For LLM provider configuration, see [LLM Provider Management](#6).

---

## Overview

In Onyx, an **AI Assistant** (internally called a `Persona`) is a configurable entity that defines the behavioral logic and resource access for an LLM session. It serves as a blueprint for the `ChatSession`, determining how the model should act and what data it can access.

The system includes a `DEFAULT_PERSONA_ID` (typically `0`) which represents the standard system behavior [backend/onyx/configs/constants.py:15-15] and `get_default_behavior_persona()` [backend/onyx/db/persona.py:72-84](). Assistants are managed through the `persona` database module in the backend [backend/onyx/db/persona.py:32-32]() and various API endpoints that handle "agents" nomenclature for user-facing resources [backend/onyx/server/features/persona/api.py:155-157]().

Sources: [backend/onyx/configs/constants.py:15-15](), [backend/onyx/db/persona.py:32-32](), [backend/onyx/db/persona.py:72-84](), [backend/onyx/server/features/persona/api.py:155-157]()

---

## Assistant Configuration

The `Persona` model represents the assistant configuration stored in the database [backend/onyx/db/models.py:32-32](). Assistants are managed via the `PersonaUpsertRequest` payload which handles creation and updates, specifying attributes like names, descriptions, prompt contents, and associated tools [backend/onyx/server/features/persona/models.py:159-199](). Complex access control logic evaluates whether users can view or edit specific assistants based on public status, user group memberships, and explicit ownership shares enforced by `_add_user_filters` [backend/onyx/db/persona.py:93-173]().

For detailed information on persona model fields, access controls, and the agent editor UI, see [Assistant Configuration](#5.1).

Sources: [backend/onyx/db/models.py:32-32](), [backend/onyx/server/features/persona/models.py:159-199](), [backend/onyx/db/persona.py:93-173]()

---

## Prompt Engineering

Onyx constructs the final LLM input by layering the assistant's custom prompt with system-wide defaults and contextual history. The `PromptSnapshot` class encapsulates these prompt-related fields for an assistant [backend/onyx/server/features/persona/models.py:125-148](). Prompts combine system instructions (`system_prompt`), task-specific guidance (`task_prompt`), and dynamic metadata parameters like temporal awareness (`datetime_aware`) [backend/onyx/server/features/persona/models.py:193-197]().

For detailed information regarding system prompts, task prompts, reminder messages, and context integration, see [Prompt Engineering](#5.2).

Sources: [backend/onyx/server/features/persona/models.py:125-148](), [backend/onyx/server/features/persona/models.py:193-197]()

---

## Tool Integration

Assistants can be granted execution capabilities through built-in tools or custom OpenAPI/MCP integrations. Tool definitions are mapped via the `Tool` table [backend/onyx/db/models.py:38-38]() and exposed to the frontend through visibility configurations [backend/onyx/server/features/tool/tool_visibility.py:62-86](). During chat execution, tools are resolved and evaluated dynamically within the orchestration loops.

### Tool Selection and Execution: Natural Language to Code Entity Space

The following diagram bridges the natural language concept of agent tools to their underlying code implementations and execution routines.

Title: "Assistant Tool Integration Architecture"
```mermaid
graph TD
    UserSelection[""User-Selected Assistant Tool""] -->|MapsTo| UpsertReq[""PersonaUpsertRequest (backend/onyx/server/features/persona/models.py:172)""]
    UpsertReq -->|PersistsTo| ToolModel[""Tool Model (backend/onyx/db/models.py:38)""]
    ToolModel -->|ExposesVia| ToolSnap[""ToolSnapshot (backend/onyx/server/features/tool/models.py:30)""]
    ToolSnap -->|Enforces| VisConfig[""should_expose_tool_to_fe (backend/onyx/server/features/tool/tool_visibility.py:28)""]
    VisConfig -->|ExecutesIn| LLMLoop[""run_llm_loop / Chat Orchestration""]
```
Sources: [backend/onyx/server/features/persona/models.py:172-172](), [backend/onyx/db/models.py:38-38](), [backend/onyx/server/features/tool/models.py:30-86](), [backend/onyx/server/features/tool/tool_visibility.py:28-65]()

For detailed information on available tools (`SearchTool`, `WebSearchTool`, `PythonTool`, `FileReaderTool`, MCP tools) and their execution, see [Tool Integration](#5.3).

---

## Knowledge Sources

Assistants can be scoped to specific knowledge domains to ensure contextual relevance and security compliance, referencing Document Sets, Hierarchy Nodes, pinned documents, or user-uploaded files [backend/onyx/server/features/persona/models.py:162-191](). Strict knowledge validation rules ensure that vector-dependent data sources are appropriately rejected if vector search is disabled globally via `_validate_vector_db_knowledge` [backend/onyx/server/features/persona/api.py:115-148]().

### Knowledge Scoping and Access: Natural Language to Code Entity Space

The following diagram illustrates how user-facing knowledge attachments map to backend security checks and validation logic.

Title: "Knowledge Scoping and Access Enforcement"
```mermaid
graph TD
    AgentKnowledge[""User Knowledge Selection""] -->|ConfiguredIn| PersonaReq[""PersonaUpsertRequest (backend/onyx/server/features/persona/models.py:162)""]
    PersonaReq -->|ValidatedBy| VectorCheck[""Vector DB Check _validate_vector_db_knowledge (backend/onyx/server/features/persona/api.py:115)""]
    PersonaReq -->|FilteredBy| UserFilters[""Access Filter _add_user_filters (backend/onyx/db/persona.py:93)""]
    UserFilters -->|StoredIn| PersonaDB[""Persona Table (backend/onyx/db/models.py:32)""]
```
Sources: [backend/onyx/server/features/persona/models.py:162-191](), [backend/onyx/server/features/persona/api.py:115-148](), [backend/onyx/db/persona.py:93-173](), [backend/onyx/db/models.py:32-32]()

For detailed information on how Personas reference DocumentSets, Projects, user files, and search filtering, see [Knowledge Sources](#5.4).

---

