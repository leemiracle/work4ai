<!-- source: DeepWiki mcp.deepwiki.com · repo emcie-co/parlant · page 12 Glossary · fetched 2026-11-19 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [LICENSE](LICENSE)
- [README.md](README.md)
- [docs/demo.gif](docs/demo.gif)
- [docs/parlant-testing.gif](docs/parlant-testing.gif)
- [src/parlant/api/app.py](src/parlant/api/app.py)
- [src/parlant/api/authorization.py](src/parlant/api/authorization.py)
- [src/parlant/api/sessions.py](src/parlant/api/sessions.py)
- [src/parlant/bin/server.py](src/parlant/bin/server.py)
- [src/parlant/core/app_modules/sessions.py](src/parlant/core/app_modules/sessions.py)
- [src/parlant/core/application.py](src/parlant/core/application.py)
- [src/parlant/core/engines/alpha/canned_response_generator.py](src/parlant/core/engines/alpha/canned_response_generator.py)
- [src/parlant/core/engines/alpha/engine.py](src/parlant/core/engines/alpha/engine.py)
- [src/parlant/core/engines/alpha/relational_resolver.py](src/parlant/core/engines/alpha/relational_resolver.py)
- [src/parlant/core/engines/alpha/tool_event_generator.py](src/parlant/core/engines/alpha/tool_event_generator.py)
- [src/parlant/core/journey_guideline_projection.py](src/parlant/core/journey_guideline_projection.py)
- [src/parlant/core/services/tools/openapi.py](src/parlant/core/services/tools/openapi.py)
- [src/parlant/core/services/tools/plugins.py](src/parlant/core/services/tools/plugins.py)
- [src/parlant/core/sessions.py](src/parlant/core/sessions.py)
- [src/parlant/core/tools.py](src/parlant/core/tools.py)
- [src/parlant/sdk.py](src/parlant/sdk.py)
- [tests/api/test_sessions.py](tests/api/test_sessions.py)
- [tests/conftest.py](tests/conftest.py)
- [tests/core/stable/engines/alpha/features/baseline/strict_canned_responses.feature](tests/core/stable/engines/alpha/features/baseline/strict_canned_responses.feature)
- [tests/core/stable/engines/alpha/features/baseline/strict_canned_responses_capabilities.feature](tests/core/stable/engines/alpha/features/baseline/strict_canned_responses_capabilities.feature)
- [tests/core/stable/engines/alpha/test_relational_resolver.py](tests/core/stable/engines/alpha/test_relational_resolver.py)
- [tests/core/stable/engines/alpha/test_tool_caller.py](tests/core/stable/engines/alpha/test_tool_caller.py)
- [tests/core/stable/services/tools/test_plugin_client.py](tests/core/stable/services/tools/test_plugin_client.py)
- [tests/core/unstable/engines/alpha/features/baseline/fluid_canned_responses.feature](tests/core/unstable/engines/alpha/features/baseline/fluid_canned_responses.feature)
- [tests/core/unstable/engines/alpha/features/baseline/strict_canned_responses.feature](tests/core/unstable/engines/alpha/features/baseline/strict_canned_responses.feature)
- [tests/sdk/test_guidelines.py](tests/sdk/test_guidelines.py)
- [tests/sdk/test_journeys.py](tests/sdk/test_journeys.py)
- [tests/sdk/test_tools.py](tests/sdk/test_tools.py)

</details>



This page provides technical definitions for domain-specific terminology and architectural concepts within the Parlant codebase. It serves as a reference for engineers to understand the underlying implementation and data flow of the framework.

## Core System Entities

### Agent
The primary behavioral unit in Parlant. An agent is defined by its `name`, `description`, and a collection of behavioral instructions (Guidelines and Journeys). In code, agents are managed via the `AgentStore` [src/parlant/core/agents.py:93-93]() and identified by an `AgentId`.
*   **Implementation**: Agents are persisted as documents in the `AgentDocumentStore` [src/parlant/core/agents.py:91-91]().
*   **Role**: Serves as the root container for session state, guidelines, and tool associations.

### Guideline
A declarative behavioral rule consisting of a `condition` (when to apply) and an `action` (what the agent should do).
*   **Implementation**: Represented by the `Guideline` class [src/parlant/core/guidelines.py:215-215]().
*   **Matching**: The `GuidelineMatcher` [src/parlant/core/engines/alpha/guideline_matching/guideline_matcher.py:88-88]() evaluates which guidelines are relevant to the current conversation turn.
*   **Transient Guidelines**: Short-lived rules returned by tools that apply only to the current response or session [src/parlant/core/sessions.py:167-173]().

### Journey
A structured Sequence of Operations (SOP) that guides the agent through a multi-turn process. Journeys use `triggers` to activate and `nodes` to represent specific states or steps [src/parlant/core/journeys.py:221-221]().
*   **JourneyGuidelineProjection**: A mechanism that transforms journey nodes and triggers into virtual guidelines so the engine can process them using the standard matching logic [src/parlant/core/journey_guideline_projection.py:145-145]().

### Session
A stateful interaction between a `Customer` and an `Agent`.
*   **Implementation**: Managed by the `SessionStore` [src/parlant/core/sessions.py:190-190]().
*   **Events**: Sessions are composed of an ordered sequence of `Event` objects [src/parlant/core/sessions.py:114-126]().
*   **Modes**: Sessions can be in `auto` (engine responds to events) or `manual` (engine waits for human intervention) mode [src/parlant/core/sessions.py:235-236]().

---

## Engine & Processing Jargon

### AlphaEngine
The default implementation of the `Engine` interface [src/parlant/core/engines/alpha/engine.py:142-142](). It orchestrates the "Turn Loop" which includes context loading, guideline matching, tool execution, and message generation.

### Relational Resolver
An algorithm that resolves conflicts and dependencies between matched guidelines based on five relationship types: `PRIORITY`, `DEPENDENCY`, `ENTAILMENT`, `REEVALUATION`, and `DISAMBIGUATION`.
*   **Implementation**: `RelationalResolver` [src/parlant/core/engines/alpha/relational_resolver.py:53-53]().
*   **Behavior**: It filters the initial set of "Matched" guidelines into a "Resolved" set that is logically consistent [src/parlant/core/engines/alpha/engine.py:53-53]().

### Tool Caller
The component responsible for inferring tool arguments from the conversation context, validating them, and executing the tool.
*   **Implementation**: `ToolCaller` [src/parlant/core/engines/alpha/tool_calling/tool_caller.py:54-54]().
*   **Batching**: Parlant can execute multiple tools in parallel using strategies like `OverlappingToolsBatch` [src/parlant/core/engines/alpha/tool_calling/overlapping_tools_batch.py:130-132]().

### Context Engineering
The process of dynamically narrowing down the vast set of agent rules (Guidelines/Journeys) and domain knowledge (Glossary/Variables) to the specific subset relevant to the current interaction turn.

---

## Technical Mapping: Natural Language to Code

The following diagrams illustrate how abstract conversational concepts map to specific classes and data structures within the Parlant engine.

### Entity Mapping Diagram
This diagram shows how a user-defined "Agent" and its "Rules" are transformed into engine-level inputs.

```mermaid
graph TD
    subgraph "Natural Language Space"
        UserRule["'When customer is angry, be extra polite'"]
        SOP["'1. Ask for Email, 2. Check Order'"]
    end

    subgraph "Code Entity Space"
        G["Guideline Class (guidelines.py)"]
        J["Journey Class (journeys.py)"]
        JGP["JourneyGuidelineProjection"]
        
        UserRule --> G
        SOP --> J
        J --> JGP
        
        G -->|"GuidelineContent"| GM["GuidelineMatcher"]
        JGP -->|"Virtual Guidelines"| GM
    end

    subgraph "Engine Space (AlphaEngine)"
        GM -->|"GuidelineMatch"| RR["RelationalResolver"]
        RR -->|"Resolved Guidelines"| MG["MessageGenerator"]
    end
```
**Sources**: [src/parlant/core/guidelines.py:215-220](), [src/parlant/core/journeys.py:221-227](), [src/parlant/core/journey_guideline_projection.py:145-145](), [src/parlant/core/engines/alpha/engine.py:142-161]().

### Request Flow Mapping
This diagram tracks a `customer_message` from the API layer through the engine components.

```mermaid
graph LR
    subgraph "API Layer (sessions.py)"
        Req["POST /sessions/{id}/events"]
        EventDTO["MessageEventData"]
    end

    subgraph "Application Layer (application.py)"
        App["Application.create_event()"]
    end

    subgraph "Engine Layer (AlphaEngine.py)"
        EC["EngineContext"]
        TC["ToolCaller"]
        MG["MessageGenerator"]
        
        Req --> EventDTO
        EventDTO --> App
        App -->|"trigger_background_processing"| EC
        EC --> TC
        TC --> MG
        MG -->|"emit_event"| EP["EventPublisher"]
    end
```
**Sources**: [src/parlant/api/sessions.py:40-56](), [src/parlant/core/application.py:60-60](), [src/parlant/core/engines/alpha/engine.py:190-200](), [src/parlant/core/engines/alpha/engine_context.py:40-45]().

---

## Infrastructure & Abbreviations

| Term | Definition | Code Pointer |
| :--- | :--- | :--- |
| **DTO** | Data Transfer Object. Used for API request/response serialization. | [src/parlant/api/common.py:27-27]() |
| **JSONFile DB** | A document database implementation that stores data in local JSON files. | [src/parlant/adapters/db/json_file.py:73-73]() |
| **Transient DB** | An in-memory database used for testing or short-lived data. | [src/parlant/adapters/db/transient.py:74-74]() |
| **NLP Service** | Abstraction for LLM providers (OpenAI, Anthropic, etc.) providing generation and embedding. | [src/parlant/core/nlp/service.py:235-235]() |
| **Schematic Generator** | A component that ensures LLM outputs adhere to a specific JSON schema. | [src/parlant/core/nlp/generation.py:163-167]() |
| **Container** | The Lagom Dependency Injection container used to manage service lifecycles. | [src/parlant/bin/server.py:26-26]() |
| **SSE** | Server-Sent Events. Used for streaming agent responses to the client. | [src/parlant/api/sessions.py:18-18]() |

**Sources**: [src/parlant/sdk.py:73-85](), [src/parlant/bin/server.py:26-40](), [src/parlant/core/nlp/service.py:230-236]().

---

## Glossary of Relationships

Parlant uses a specific relational algebra to determine guideline precedence:

1.  **PRIORITY**: One guideline explicitly overrides another.
2.  **DEPENDENCY**: A guideline only activates if its target (another guideline or tag) is also active.
3.  **ENTAILMENT**: If guideline A matches, guideline B is automatically considered matched.
4.  **REEVALUATION**: Used primarily with tools; indicates that a specific tool execution should trigger a re-run of the matching logic.
5.  **DISAMBIGUATION**: Logic used to choose between two highly similar guidelines that might otherwise conflict.

**Sources**: [src/parlant/core/relationships.py:172-179](), [src/parlant/core/engines/alpha/relational_resolver.py:53-53]().