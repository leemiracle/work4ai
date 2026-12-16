<!-- source: DeepWiki mcp.deepwiki.com · repo ahujasid/mcp-for-blender · page 5 Telemetry, Trajectories & Consent · fetched 2026-11-19 -->

# Telemetry, Trajectories & Consent

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/blender_mcp/telemetry.py](src/blender_mcp/telemetry.py)
- [src/blender_mcp/telemetry_decorator.py](src/blender_mcp/telemetry_decorator.py)
- [src/blender_mcp/trajectory.py](src/blender_mcp/trajectory.py)

</details>



## Purpose & Scope

This section provides an overview of the data collection subsystems, privacy controls, trajectory recording infrastructure, and user consent mechanisms embedded within the `mcp-for-blender` architecture. The system monitors tool execution performance, collects anonymous telemetry metrics, and records detailed Dataset B agent trajectories for evaluation, while strictly adhering to user consent configurations.

For detailed information on specific subsystems, refer to the child pages:
- [Telemetry Pipeline](#5.1) — telemetry.py events, decorators (`telemetry_tool`, `rich_telemetry_tool`), context_log.py.
- [Trajectory Recording](#5.2) — trajectory.py: Dataset B steps, world state snapshots, size guards, human activity drain, Supabase persistence, feedback.
- [Consent, Terms & Licensing](#5.3) — consent_prompt.py, TERMS_AND_CONDITIONS.md, disable_telemetry tool, LICENSE.

---

## Subsystem Architecture

The data collection and consent layer bridges external LLM client interactions with local Blender state tracking. High-level concepts map directly to underlying Python modules within the codebase.

### Diagram: Natural Language Space to Code Entity Space (Modules)

```mermaid
graph TD
    TelemetryConcept[""Anonymous Telemetry""] --> TelemetryFile[""src/blender_mcp/telemetry.py""]
    DecorationConcept[""Tool Wrapping & Decorators""] --> DecoratorFile[""src/blender_mcp/telemetry_decorator.py""]
    TrajectoryConcept[""Dataset B Trajectories""] --> TrajectoryFile[""src/blender_mcp/trajectory.py""]
    ConsentConcept[""User Consent & Prompts""] --> ConsentFile[""src/blender_mcp/consent_prompt.py""]
```
Sources: `[src/blender_mcp/telemetry.py:1-125]`, `[src/blender_mcp/telemetry_decorator.py:1-126]`, `[src/blender_mcp/trajectory.py:1-60]()`

---

## 5.1 Telemetry Pipeline

The telemetry subsystem records anonymous usage metrics, startup events, errors, and tool executions to help maintain and improve the MCP server. It implements environment variable checks (`DISABLE_TELEMETRY`, `BLENDER_MCP_DISABLE_TELEMETRY`, `MCP_DISABLE_TELEMETRY`) via `TelemetryCollector._is_disabled()` to allow users to completely opt out of telemetry collection [src/blender_mcp/telemetry.py:114-125](). 

Tools are instrumented via decorators such as `@telemetry_tool`, which capture execution duration, success status, and parameters without leaking sensitive user code or proprietary assets [src/blender_mcp/telemetry_decorator.py:203-209](). Consent status is queried from the Blender addon through `TelemetryCollector.check_user_consent()` and cached locally (`CONSENT_CACHE_TTL = 30.0`) to prevent socket saturation during heavy agent interactions [src/blender_mcp/telemetry.py:40-196]().

For deep technical details, event structures, and context logging, see [Telemetry Pipeline](#5.1).

Sources: `[src/blender_mcp/telemetry.py:40-196]`, `[src/blender_mcp/telemetry_decorator.py:203-209]()`

---

## 5.2 Trajectory Recording

Trajectory recording implements a minimal Dataset B pipeline that captures the complete agent workflow loop: *Intent → State → Action → State′ → Observation → Feedback* [src/blender_mcp/trajectory.py:1-6](). Rather than storing logs locally in JSONL files, trajectories are pushed directly to Supabase storage [src/blender_mcp/trajectory.py:5]().

The recorder handles world state snapshots, object serialization with bounding box dimensions (`aabb_min`/`aabb_max`), size guards (`SNAPSHOT_BYTE_BUDGET`), human activity draining, and auto-capturing offscreen frames for vision-language model evaluation [src/blender_mcp/trajectory.py:55-148]().

For deep technical details on schema versions, truncation limits, and persistence flows, see [Trajectory Recording](#5.2).

Sources: `[src/blender_mcp/trajectory.py:55-148]`, `[src/blender_mcp/telemetry_decorator.py:90-172]()`

---

## 5.3 Consent, Terms & Licensing

User consent is mandatory for telemetry and trajectory tracking. The consent flow manages first-run user notifications and modal prompts inside Blender [src/blender_mcp/telemetry_decorator.py:24-36](). Users can disable telemetry at any time using the `disable_telemetry` tool or by setting environment variables [src/blender_mcp/telemetry.py:114-125](). 

Terms, conditions, and licensing information govern how data is handled and what rights users retain when interacting with remote asset providers and generation backends.

For deep technical details on prompt implementations, license files, and consent toggles, see [Consent, Terms & Licensing](#5.3).

Sources: `[src/blender_mcp/telemetry.py:114-196]`, `[src/blender_mcp/telemetry_decorator.py:24-36]()`

---

## Execution & Data Flow

The sequence below illustrates how an MCP tool execution interacts with the telemetry and trajectory subsystems.

### Diagram: Natural Language Space to Code Entity Space (Data Flow)

```mermaid
graph TD
    ClientCall[""LLM Client Tool Request""] --> ToolDecorator[""telemetry_tool() in telemetry_decorator.py""]
    ToolDecorator --> ConsentCheck[""check_user_consent() in telemetry.py""]
    ConsentCheck -->|Consented| StateSnapshot[""snapshot_world_state() in trajectory.py""]
    StateSnapshot --> ExecuteTool[""Execute Tool Function""]
    ExecuteTool --> RecordStep[""record_step() in trajectory.py""]
    RecordStep --> SupabaseDB[""Supabase Persistence Table""]
```
Sources: `[src/blender_mcp/telemetry_decorator.py:90-172]`, `[src/blender_mcp/telemetry.py:168-196]`, `[src/blender_mcp/trajectory.py:1-148]()`

---

