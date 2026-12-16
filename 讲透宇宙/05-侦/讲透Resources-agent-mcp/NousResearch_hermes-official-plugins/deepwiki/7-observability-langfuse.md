<!-- source: DeepWiki mcp.deepwiki.com · repo NousResearch/hermes-official-plugins · page 7 Observability: Langfuse · fetched 2026-11-16 -->

# Observability: Langfuse

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [langfuse/README.md](langfuse/README.md)
- [langfuse/__init__.py](langfuse/__init__.py)
- [langfuse/tests/test_langfuse_attribution.py](langfuse/tests/test_langfuse_attribution.py)
- [langfuse/tests/test_langfuse_plugin.py](langfuse/tests/test_langfuse_plugin.py)
- [langfuse/tests/test_langfuse_reasoning_usage.py](langfuse/tests/test_langfuse_reasoning_usage.py)

</details>



## Purpose and Scope

The `langfuse` plugin is an official first-party Hermes Agent integration that exports telemetry—including agent turns, LLM calls, tool invocations, and subagent executions—to [Langfuse](https://langfuse.com) [langfuse/__init__.py:1-10](), [langfuse/README.md:7-14](). It operates on a fail-open design: missing SDKs, unconfigured credentials, or transient network failures degrade gracefully to a safe no-op without interrupting the underlying agent loop [langfuse/README.md:15-17]().

This page serves as a high-level overview of the Langfuse plugin architecture. Detailed technical mechanics are documented in the child pages:
- For hook lifecycles and state management, see [Tracing Hooks and Trace State](#7.1).
- For payload sanitization, token cost mapping, and configuration parameters, see [Capture Modes, Usage and Cost](#7.2).

```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Agent Turn"] --> B["LLM Generation"]
        B --> C["Tool Execution"]
        B --> D["Subagent Delegation"]
    end

    subgraph "Code Entity Space"
        E["langfuse/__init__.py:register()"] --> F["TraceState dataclass"]
        F --> G["langfuse.Langfuse Client"]
        G --> H["Langfuse Cloud API"]
    end

    A -.-> E
    B -.-> F
    C -.-> F
    D -.-> F
    F -.-> G
    G -.-> H

    classDef default stroke:#333,fill:none;
```
*Diagram 1: Mapping high-level observability concepts to core code entities in the Langfuse plugin.*

Sources: `langfuse/__init__.py:1-55`, `langfuse/README.md:7-17`

---

## Plugin Architecture Overview

The plugin initializes via the standard `register(ctx)` entry point, subscribing to agent lifecycle events [langfuse/__init__.py:1-10](), [langfuse/tests/test_langfuse_plugin.py:46-63](). Credentials are securely fetched through the profile secret scope (`agent.secret_scope.get_secret`) to prevent token leakage across multi-tenant profiles [langfuse/__init__.py:128-135]().

```mermaid
graph TD
    Start["Plugin Activation"] --> CheckCreds{"Credentials Valid?"}
    CheckCreds -->|Yes| InitClient["Initialize Langfuse SDK Client"]
    CheckCreds -->|No| FailOpen["Log Warning & Fail Open (No-op)"]
    InitClient --> RegisterHooks["Register Hooks via ctx.register_hook()"]
    RegisterHooks --> AgentLoop["Hermes Agent Loop Execution"]

    classDef default stroke:#333,fill:none;
```
*Diagram 2: Initialization flow and fail-open validation logic in `langfuse/__init__.py`.*

Sources: `langfuse/__init__.py:30-135`, `langfuse/tests/test_langfuse_plugin.py:46-115`

---

## 7.1 Tracing Hooks and Trace State

The Langfuse plugin hooks into various stages of execution—such as `pre_api_request`, `post_api_request`, `pre_tool_call`, and `subagent_start`—to construct a hierarchical observability tree [langfuse/README.md:83-92](). 

State is tracked per turn using the `TraceState` dataclass, which maintains references to root spans, active generations, tool mappings, and subagent sessions [langfuse/__init__.py:38-55](). Bounded cleanup and eviction queues prevent memory leaks over long-running sessions [langfuse/__init__.py:57-62]().

For detailed information on hook registrations, TraceState lifecycle management, cross-thread handling, and state eviction, see [Tracing Hooks and Trace State](#7.1).

Sources: `langfuse/__init__.py:38-62`, `langfuse/README.md:83-104`

---

## 7.2 Capture Modes, Usage and Cost

Token counts and cost estimations are aligned with Hermes' internal accounting [langfuse/README.md:10-14](). Reasoning tokens are explicitly parsed and separated into `output_reasoning_tokens` to ensure accurate bucket accumulation and cost calculation [langfuse/__init__.py:101-122](), [langfuse/tests/test_langfuse_reasoning_usage.py:1-70]().

Payload contents are managed through configurable capture modes (`metadata`, `sanitized`, and `full`), ensuring sensitive parameters or large data URIs undergo strict redaction and truncation before export [langfuse/__init__.py:1-10](), [langfuse/README.md:105-122]().

For detailed documentation on capture modes, secret validation, canonical usage mapping, and cost settings, see [Capture Modes, Usage and Cost](#7.2).

Sources: `langfuse/__init__.py:1-122`, `langfuse/README.md:105-122`, `langfuse/tests/test_langfuse_reasoning_usage.py:1-84`

---

