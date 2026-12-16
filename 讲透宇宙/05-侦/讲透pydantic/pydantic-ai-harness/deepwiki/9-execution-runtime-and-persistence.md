<!-- source: DeepWiki mcp.deepwiki.com · repo pydantic/pydantic-ai-harness · page 9 Execution Runtime and Persistence · fetched 2026-11-25 -->

# Execution Runtime and Persistence

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/step-persistence.md](docs/step-persistence.md)
- [pydantic_ai_harness/aws_lambda/_bridge.py](pydantic_ai_harness/aws_lambda/_bridge.py)
- [pydantic_ai_harness/code_mode/_eager.py](pydantic_ai_harness/code_mode/_eager.py)
- [pydantic_ai_harness/code_mode/_streaming.py](pydantic_ai_harness/code_mode/_streaming.py)
- [pydantic_ai_harness/step_persistence/README.md](pydantic_ai_harness/step_persistence/README.md)
- [pydantic_ai_harness/step_persistence/_capability.py](pydantic_ai_harness/step_persistence/_capability.py)
- [tests/aws_lambda/test_aws_lambda.py](tests/aws_lambda/test_aws_lambda.py)
- [tests/code_mode/test_eager.py](tests/code_mode/test_eager.py)

</details>



This section provides a high-level overview of the components and subsystems that surround the core agent run loop in production environments within the `pydantic-ai-harness` codebase. It highlights how agent runs are made durable, resumable, and observable across failure boundaries and long-lived workflows, as well as how media content is managed, editor integrations are supported experimentally, and prompt management with observability is coordinated. Each described topic corresponds to a major sub-capability, for which detailed technical documentation is available in dedicated child pages.

---

## 9.1 Step Persistence

### Purpose and Scope

Step Persistence is the foundational mechanism for recording everything an agent does at key execution boundaries during its run, including run start and end, model requests, tool calls, failures, and snapshots. It enables saving *continuable snapshots* of the run state, allowing the agent to resume or fork its execution reliably after interruptions or crashes.

The key ideas include:

- **Append-only step event logs:** All significant run lifecycle events are recorded, ensuring no intermediate progress is lost even on mid-tool failures.
- **Continuable snapshots:** Snapshots capture the settled agent state at node boundaries, distinguishing between `complete` (fully resolved) and `interrupted` (in-progress on tool calls) states.
- **Tool-effect ledger:** Tool call lifecycles are tracked to determine which calls completed successfully, which failed, and which have uncertain effects due to crashes.
- **Lineage metadata:** Identifiers like `conversation_id`, `run_id`, and `parent_run_id` support reconstructing the execution history and orchestration patterns.

This capability supports orchestrators managing sub-agent delegation, enabling resumption or complex run forking while maintaining durable provenance.

### How Step Persistence Works in Production

- It integrates with the agent graph via lifecycle hooks to record detailed `StepEvent`, `ContinuableSnapshot`, and `ToolEffectRecord` entries at each run progression stage.
- The `run_id` uniquely identifies each agent run invocation, while `conversation_id` groups related logical turns. `parent_run_id` captures hierarchical delegation between runs.
- Idempotency keys and journaled timestamps ensure durability operations (run registration, event append, snapshot save, tool effect start/completion) are recorded safely and can be replayed or retried without loss.
- Default stores include in-memory, file-based, SQLite, and MongoDB backends, facilitating flexible persistence choices suitable for tests or production.

### Usage Example

```python
from pydantic_ai import Agent
from pydantic_ai_harness import StepPersistence
from pydantic_ai_harness.step_persistence import InMemoryStepStore

store = InMemoryStepStore()
agent = Agent(
    'openai:gpt-5',
    capabilities=[StepPersistence(store=store, agent_name='code_librarian')],
)
await agent.run('Find ThinkingPartDelta and confirm the callable allowance')
```

The above attaches `StepPersistence` to an agent for run-level event logging and snapshotting, enabling durable operation and investigation of the agent's step-wise execution.

### Relationship to Durable Execution

`StepPersistence` is designed to compose with durable execution capabilities that orchestrate long-lived or serverless function environments. It provides the persistent substrate tracking state changes the durable runtime depends upon.

_For details, see the [Step Persistence](#9.1) child page._

---

## 9.2 AWS Lambda Durability

### Purpose and Scope

The AWS Lambda Durability capability adapts the serverless function model to host pydantic-ai agents in a fault-tolerant, persistent manner using AWS Durable Execution SDK patterns.

### Key Concepts

- **Step checkpointing:** Each model request and tool call is checkpointed as an individual durable Lambda step, enabling automatic retry and recovery.
- **Operation backend:** Infrastructure for persisting the agent’s state and step execution results is integrated via the Durable Execution SDK.
- **Variants:** Dynamic and Managed Checkpoint Pattern (MCP) variants support different operational modes and resiliency tradeoffs.
- **Test harness and handler:** Provides a robust async agent handler decorator and run loop integration that ensure steps are executed on the handler thread, progress is recorded, and failures propagate properly.

### How It Works

- The durable Lambda handler routes each step synchronously but executes the async agent run loop in a dedicated background thread with a queue bridging the two.
- The invariant of exactly-once step resolution is enforced by blocking on step results with periodic liveness polling.
- Steps share a single background event loop per warm Lambda container instance to maintain provider resource caches efficiently.
- Cancellation and retirement of stale loops are managed to avoid resource leaks.

### Usage Example

An example durable Lambda handler wrapping an agent’s run method:

```python
from pydantic_ai_harness.aws_lambda import durable_agent_handler

@durable_agent_handler
async def handler(event: dict[str, str], context) -> str:
    result = await agent.run(event['prompt'])
    return result.output
```

_For details, see the [AWS Lambda Durability](#9.2) child page._

---

## 9.3 Media Handling

### Purpose and Scope

The media capability supports handling large binary or multimodal content attached to messages in agent histories. It externalizes media data to scalable storage backends and references them in step persistence to optimize storage and retrieval.

### Key Features

- **Media walking:** Large media blobs embedded in histories are recursively discovered and managed.
- **Mongo-backed storage:** The capability provides storage backends that interface with MongoDB for efficient media persistence.
- **Integration with StepPersistence:** Media content is externalized but maintains associations with step persistence records, preserving run continuity.

This abstraction allows agents to store and operate on rich media without bloating step event storage and facilitates later retrieval and processing.

_For details, see the [Media Handling](#9.3) child page._

---

## 9.4 ACP Adapter (Experimental)

### Purpose and Scope

The Agent Client Protocol (ACP) adapter is an experimental subpackage providing a conventional protocol interface for editors to interact with the harness agent as a language server or client.

### Highlights

- It supports session management, allowing multiple concurrent and interactive sessions with the agent.
- Client-provided toolsets permit the editor to customize agent capabilities dynamically.
- The ACP adapter composes with other environment capabilities such as the FileSystem capability for filesystem access.
- It enables tight integration with advanced text editors like Zed, improving developer workflows.

This experimental approach paves the way for rich, editor-embedded AI assistant experiences with the pydantic-ai-harness.

_For details, see the [ACP Adapter (Experimental)](#9.4) child page._

---

## 9.5 Logfire Managed Prompts and Observability

### Purpose and Scope

The Logfire subpackage provides enhanced tracing and observability for agent executions, managing prompts as first-class observability entities with lifecycle and variable management.

### Features

- **Logfire-managed prompts:** Instructions and prompt templates backed by Logfire, enabling centralized prompt versioning and management.
- **Variable injection:** Dynamic variables can be tracked and substituted within prompts for observability.
- **Tracing conventions:** The package encourages best practices such as attaching spans to the run context tracer (`ctx.tracer`), using low-cardinality names, and gating trace content inclusion with `trace_include_content`.
- It integrates with step persistence and durable execution capabilities to provide a comprehensive observability story.

These facilities offer insight into run-time instruction contexts for debugging, analysis, and auditing.

_For details, see the [Logfire Managed Prompts and Observability](#9.5) child page._

---

## Conceptual Diagram: Agent Run with Persistence and Durability

```mermaid
flowchart TB
  subgraph Natural_Language_Space
    A["User Input & Conversation State"]
    B["Agent Run Loop"]
    C["Tool Calls (e.g., run_code, search)"]
  end

  subgraph Code_Entity_Space
    SP[StepPersistence Capability<br/>(StepEvent, Snapshot, ToolEffectRecord)]
    AL[Agent Loop (pydantic_ai.Agent.run)]
    DL[AWSLambdaDurability<br/>(_bridge, run_durable)]
    MS[Media Capability<br/>(media stores, media walking)]
    ACP[ACP Adapter (Experimental)]
    LF[Logfire Observability<br/>(Managed prompts, tracing)]
    EM[Execution Modules (CodeMode, Toolsets, Models)]
  end

  A -->|Input messages| AL
  AL -->|Calls tools| C
  C -->|Effect logs| SP
  AL -->|Durability checkpoint| DL
  AL -->|Media externalization| MS
  AL -->|Observability spans| LF
  AL -->|Editor protocol interaction| ACP

  click SP "pydantic_ai_harness.step_persistence._capability.py:40-150" "StepPersistence implementation"
  click DL "pydantic_ai_harness.aws_lambda._bridge.py:1-159" "AWS Lambda durability bridge"
  click MS "pydantic_ai_harness.media" "Media handling module"
  click ACP "pydantic_ai_harness.acp" "ACP adapter experimental code"
  click LF "pydantic_ai_harness.logfire" "Logfire observability subpackage"
  click AL "pydantic_ai.Agent" "Agent main loop"
```

---

## Interrelation and Usage Considerations

These runtime and persistence capabilities collectively ensure that:

- Agent runs are recorded systematically for replayability, diagnostics, and resumption.
- Agents can execute reliably in serverless or short-lived compute hosts by checkpointing work in durable backends.
- Large media and complex binary data do not compromise message history size or performance.
- Experimental editor integrations provide interactive workflows aligned with harness tooling.
- Observability enables prompt inspection and distributed tracing to correlate instructions, tool calls, and results.

When deploying in production, these subsystems compose around the base agent loop to provide durability, observability, media handling, and client integration.

---

### Further Reading

- [Step Persistence](#9.1) — detailed design of event recording, snapshots, tool effect ledger, and durable stores.
- [AWS Lambda Durability](#9.2) — adapter and handler for hosting durable agents on AWS Lambda.
- [Media Handling](#9.3) — managing large binary/multimodal messages with external storage.
- [ACP Adapter (Experimental)](#9.4) — editor integration protocol and session management.
- [Logfire Managed Prompts and Observability](#9.5) — prompts as observability primitives and tracing best practices.

---

Sources:  
- `pydantic_ai_harness/step_persistence/_capability.py:40-150`  
- `docs/step-persistence.md:1-146`  
- `pydantic_ai_harness/aws_lambda/_bridge.py:1-159`  
- `pydantic_ai_harness/media` *[media backend modules referenced]*  
- `pydantic_ai_harness/acp` *[experimental ACP adapter]*  
- `pydantic_ai_harness/logfire` *[observability and prompt management]*

---

